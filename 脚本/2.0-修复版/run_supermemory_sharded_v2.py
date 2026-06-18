# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import traceback
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI
from supermemory import Supermemory


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parents[1]
HALUMEM = ROOT / "github" / "HaluMem"
HALUMEM_EVAL = HALUMEM / "eval"
ENV_PATH = HALUMEM_EVAL / ".env"
OUT_ROOT = ROOT / "outputs" / "baseline_sharded_v2" / "supermemory"

sys.path.insert(0, str(HALUMEM_EVAL))
sys.path.insert(0, str(SCRIPT_DIR))

from prompts import PROMPT_MEMOS  # type: ignore  # noqa: E402
from run_baseline_full import call_judge  # type: ignore  # noqa: E402


DATA_PATHS = {
    "medium": HALUMEM / "data" / "HaluMem-Medium.jsonl",
    "long": HALUMEM / "data" / "HaluMem-Long.jsonl",
}
KEY_SHEETS = {
    "medium": "Supermemory-Medium",
    "long": "Supermemory-Long",
}
MODEL = "deepseek-chat"
TIMEOUT = 300
RETRIES = 3
TOP_K = 20
ADD_BATCH = 20
SESSION_SLEEP_SECONDS = 1.5
POST_ADD_WAIT_SECONDS = 60
LABELS = {"correct", "hallucination", "omission"}


def read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
        f.flush()


def load_users(dataset: str) -> list[dict]:
    with DATA_PATHS[dataset].open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def extract_user_name(persona_info: str) -> str:
    match = re.search(r"Name:\s*(.*?);\s*Gender:", persona_info)
    if not match:
        raise ValueError("No user name found in persona_info")
    return match.group(1).strip()


def normalize_user(value: Any) -> str:
    text = str(value).strip()
    if not re.fullmatch(r"user\d+", text):
        raise ValueError(f"Bad user id in key sheet: {value!r}")
    return text


def load_and_validate_keys(keys_xlsx: Path, datasets: list[str]) -> list[dict]:
    frames: dict[str, pd.DataFrame] = {}
    for dataset in datasets:
        sheet = KEY_SHEETS[dataset]
        df = pd.read_excel(keys_xlsx, sheet_name=sheet)
        if "key" not in df.columns:
            raise ValueError(f"Sheet {sheet} has no key column")
        user_col = "序号"
        if user_col not in df.columns:
            raise ValueError(f"Sheet {sheet} has no user column")
        df = df[[user_col, "key"]].dropna(subset=["key"]).copy()
        df[user_col] = df[user_col].map(normalize_user)
        df["key"] = df["key"].astype(str).str.strip()
        frames[dataset] = df

    rows: list[dict] = []
    for idx in range(20):
        user = f"user{idx}"
        values: dict[str, str] = {}
        for dataset in datasets:
            found = frames[dataset].loc[frames[dataset]["序号"] == user, "key"].tolist()
            if len(found) != 1:
                raise ValueError(f"Expected exactly one {dataset} key for {user}; found={len(found)}")
            values[dataset] = found[0]
        if "medium" in values and "long" in values and values["medium"] != values["long"]:
            raise ValueError(f"Key mismatch for {user}: medium={values['medium']} long={values['long']}")
        rows.append({"key_idx": idx, "key_user": user, "keys": values, "key": values[datasets[0]]})
    return rows


def _find_user_column(df: pd.DataFrame, sheet: str) -> str:
    for column in df.columns:
        values = {str(value).strip() for value in df[column].dropna().head(25)}
        if "user0" in values and "user19" in values:
            return str(column)
    raise ValueError(f"Sheet {sheet} has no user column")


def load_and_validate_keys(keys_xlsx: Path, datasets: list[str]) -> list[dict]:
    frames: dict[str, pd.DataFrame] = {}
    user_cols: dict[str, str] = {}
    for dataset in datasets:
        sheet = KEY_SHEETS[dataset]
        df = pd.read_excel(keys_xlsx, sheet_name=sheet)
        if "key" not in df.columns:
            raise ValueError(f"Sheet {sheet} has no key column")
        user_col = _find_user_column(df, sheet)
        df = df[[user_col, "key"]].dropna(subset=["key"]).copy()
        df[user_col] = df[user_col].map(normalize_user)
        df["key"] = df["key"].astype(str).str.strip()
        frames[dataset] = df
        user_cols[dataset] = user_col

    rows: list[dict] = []
    for idx in range(20):
        user = f"user{idx}"
        values: dict[str, str] = {}
        for dataset in datasets:
            user_col = user_cols[dataset]
            found = frames[dataset].loc[frames[dataset][user_col] == user, "key"].tolist()
            if len(found) != 1:
                raise ValueError(f"Expected exactly one {dataset} key for {user}; found={len(found)}")
            values[dataset] = found[0]
        if "medium" in values and "long" in values and values["medium"] != values["long"]:
            raise ValueError(f"Key mismatch for {user}: medium={values['medium']} long={values['long']}")
        rows.append({"key_idx": idx, "key_user": user, "keys": values, "key": values[datasets[0]]})
    return rows


def dataset_dir(key_idx: int, key_user: str, dataset: str) -> Path:
    return OUT_ROOT / f"key_{key_idx:02d}_{key_user}" / dataset


def qa_path(key_idx: int, key_user: str, dataset: str) -> Path:
    return dataset_dir(key_idx, key_user, dataset) / f"supermemory_{dataset}_{key_user}_qa.jsonl"


def container_tag(user: dict, dataset: str, key_idx: int) -> str:
    name = extract_user_name(user["persona_info"]).replace(" ", "_")
    return f"{name}_supermemory_{dataset}_key{key_idx:02d}_base_v2"


def is_limit_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(token in msg for token in ("402", "429", "quota", "limit", "credits", "run out", "too many"))


def retry_call(label: str, fn, retries: int = RETRIES, sleep_base: float = 2.0, max_sleep: float = 30.0):
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            if is_limit_error(exc):
                raise
            if attempt < retries:
                time.sleep(min(sleep_base * attempt, max_sleep))
    raise RuntimeError(f"{label} failed after {retries} retries: {last_error}")


def make_llm_client() -> OpenAI:
    return OpenAI(
        api_key=os.environ["OPENAI_API_KEY"],
        base_url=os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com"),
    )


def call_chat(client: OpenAI, prompt: str, max_tokens: int = 128) -> str:
    def _call():
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=max_tokens,
            timeout=TIMEOUT,
        )
        return response.choices[0].message.content or ""

    return retry_call("chat", _call)


def memory_text(item: Any) -> str:
    if isinstance(item, str):
        return item
    if not isinstance(item, dict):
        return ""
    for key in ("memory", "memory_value", "memory_key", "content", "text"):
        value = item.get(key)
        if isinstance(value, str) and value.strip():
            return value
    metadata = item.get("metadata")
    if isinstance(metadata, dict):
        return memory_text(metadata)
    return ""


def memory_timestamp(item: Any) -> Any:
    if not isinstance(item, dict):
        return None
    for key in ("timestamp", "created_at", "updated_at", "createdAt", "updatedAt"):
        if item.get(key):
            return item.get(key)
    metadata = item.get("metadata")
    if isinstance(metadata, dict):
        return memory_timestamp(metadata)
    return None


def memory_score(item: Any) -> Any:
    if not isinstance(item, dict):
        return None
    for key in ("score", "similarity", "relativity", "confidence"):
        if item.get(key) is not None:
            return item.get(key)
    metadata = item.get("metadata")
    if isinstance(metadata, dict):
        return memory_score(metadata)
    return None


def search_meta(raw_memories: list[Any]) -> dict:
    lengths = [len(memory_text(item)) for item in raw_memories if memory_text(item)]
    return {
        "n_raw": len(raw_memories),
        "has_ts": any(memory_timestamp(item) for item in raw_memories),
        "has_score": any(memory_score(item) is not None for item in raw_memories),
        "avg_mem_len": round(sum(lengths) / len(lengths), 2) if lengths else 0.0,
    }


def existing_qa_keys(path: Path) -> set[str]:
    done: set[str] = set()
    if not path.exists():
        return done
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except Exception:
                continue
            if rec.get("qa_key"):
                done.add(str(rec["qa_key"]))
    return done


def iter_questions(user: dict, key_idx: int):
    for session_idx, session in enumerate(user.get("sessions", []), 1):
        for question_idx, qa in enumerate(session.get("questions") or [], 1):
            yield key_idx, session_idx, question_idx, session, qa


def run_add_phase(sm: Supermemory, user: dict, key_idx: int, key_user: str, dataset: str, out_dir: Path) -> dict:
    progress_path = out_dir / "add_progress.json"
    progress = read_json(
        progress_path,
        {
            "key_idx": key_idx,
            "user_idx": key_idx + 1,
            "key_user": key_user,
            "dataset": dataset,
            "completed_sessions": [],
            "add_complete": False,
            "failed": [],
        },
    )
    completed = {tuple(item) for item in progress.get("completed_sessions", [])}
    tag = container_tag(user, dataset, key_idx)
    sessions = user.get("sessions", [])
    total = len(sessions)

    for session_idx, session in enumerate(sessions, 1):
        session_key = (key_idx + 1, session_idx)
        if session_key in completed:
            continue
        conv_id = f"{session_idx}_{tag}"
        try:
            dialogue = session.get("dialogue", [])
            for batch_idx in range(0, len(dialogue), ADD_BATCH):
                content = "\n".join(
                    f"[{turn['timestamp']}]{turn['role']}: {turn['content']}"
                    for turn in dialogue[batch_idx : batch_idx + ADD_BATCH]
                )
                retry_call(
                    "supermemory add",
                    lambda content=content: sm.add(
                        content=content,
                        container_tag=tag,
                        metadata={"conv_id": conv_id},
                    ),
                    retries=2,
                    sleep_base=3.0,
                )
            completed.add(session_key)
            progress["completed_sessions"] = sorted([list(item) for item in completed])
            progress["add_complete"] = len(completed) == total
            write_json(progress_path, progress)
            print(f"[add] {dataset} {key_user} {len(completed)}/{total}", flush=True)
            time.sleep(SESSION_SLEEP_SECONDS)
        except Exception as exc:  # noqa: BLE001
            err = {
                "phase": "add",
                "key_idx": key_idx,
                "key_user": key_user,
                "dataset": dataset,
                "session_idx": session_idx,
                "error": str(exc),
                "traceback": traceback.format_exc(),
                "time": datetime.now().isoformat(),
            }
            progress.setdefault("failed", []).append(err)
            write_json(progress_path, progress)
            append_jsonl(out_dir / "errors.jsonl", err)
            if is_limit_error(exc):
                raise RuntimeError(f"Supermemory limit at add {key_user} {dataset} session {session_idx}: {exc}") from exc
            print(f"[add] non-limit failure retained for retry: {key_user} {dataset} session={session_idx}: {exc}", flush=True)

    progress["add_complete"] = len(completed) == total
    write_json(progress_path, progress)
    if progress["add_complete"]:
        print(f"[add] complete {key_user} {dataset}; waiting {POST_ADD_WAIT_SECONDS}s for indexing", flush=True)
        time.sleep(POST_ADD_WAIT_SECONDS)
    return {"add_ok_sessions": len(completed), "add_total_sessions": total, "add_failed": len(progress.get("failed", []))}


def search_supermemory(sm: Supermemory, question: str, tag: str) -> tuple[str, list[dict]]:
    response = retry_call(
        "supermemory search",
        lambda: sm.search.memories(
            q=question,
            limit=TOP_K,
            rerank=True,
            rewrite_query=True,
            container_tag=tag,
            threshold=0.7,
        ),
        retries=2,
        sleep_base=3.0,
    )
    raw = response.model_dump().get("results", [])
    lines = [memory_text(item) for item in raw if memory_text(item)]
    context = f"Memories for user {tag}:\n\n    " + "\n".join(lines)
    return context, raw


def run_qa_phase(sm: Supermemory, llm: OpenAI, user: dict, key_idx: int, key_user: str, dataset: str, out_dir: Path) -> dict:
    path = qa_path(key_idx, key_user, dataset)
    done = existing_qa_keys(path)
    total = sum(len(session.get("questions") or []) for session in user.get("sessions", []))
    tag = container_tag(user, dataset, key_idx)
    qa_progress_path = out_dir / "qa_progress.json"
    for _, session_idx, question_idx, _session, qa in iter_questions(user, key_idx):
        key = f"{key_idx}:{session_idx}:{question_idx}"
        if key in done:
            continue
        question = qa.get("question", "")
        gold = qa.get("answer", "")
        try:
            context, raw_memories = search_supermemory(sm, question, tag)
            baseline_response = call_chat(llm, PROMPT_MEMOS.format(context=context, question=question))
            judge = call_judge(llm, question, gold, baseline_response)
            label = judge["label"]
            if label not in LABELS:
                raise ValueError(f"Bad judge label: {label}")
            rec = {
                "qa_key": key,
                "key_idx": key_idx,
                "key_user": key_user,
                "supermemory_key_prefix": os.environ.get("SUPERMEMORY_API_KEY", "")[:12],
                "uuid": user.get("uuid", ""),
                "user_name": tag,
                "dataset": dataset,
                "system": "supermemory",
                "question": question,
                "question_type": qa.get("question_type", ""),
                "gold_answer": gold,
                "evidence": qa.get("evidence", []),
                "difficulty": qa.get("difficulty", ""),
                "raw_memories": raw_memories,
                "context_str_full": context,
                "baseline_response": baseline_response,
                "baseline_label": label,
                "judge_mode": "gold_only",
                "judge_rationale": judge.get("rationale", ""),
                "search_meta": search_meta(raw_memories),
                "errors": [],
            }
            append_jsonl(path, rec)
            done.add(key)
            write_json(
                qa_progress_path,
                {
                    "key_idx": key_idx,
                    "user_idx": key_idx + 1,
                    "key_user": key_user,
                    "dataset": dataset,
                    "completed": len(done),
                    "total": total,
                    "last_qa_key": key,
                    "updated_at": datetime.now().isoformat(),
                },
            )
            if len(done) % 25 == 0 or len(done) == total:
                print(f"[qa] {dataset} {key_user} {len(done)}/{total}", flush=True)
        except Exception as exc:  # noqa: BLE001
            err = {
                "phase": "qa",
                "qa_key": key,
                "key_idx": key_idx,
                "key_user": key_user,
                "dataset": dataset,
                "error": str(exc),
                "traceback": traceback.format_exc(),
                "time": datetime.now().isoformat(),
            }
            append_jsonl(out_dir / "errors.jsonl", err)
            if is_limit_error(exc):
                raise RuntimeError(f"Stop at {key_user} {dataset} qa_key={key}: {exc}") from exc
            print(f"[qa] failure retained for retry: {key_user} {dataset} qa_key={key}: {exc}", flush=True)

    return {"qa_done": len(done), "qa_total": total}


def load_qa_records(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def pct(n: int, total: int) -> str:
    return "0.00%" if total == 0 else f"{n / total * 100:.2f}%"


def validate_record(record: dict) -> list[str]:
    errors: list[str] = []
    if record.get("errors") != []:
        errors.append("errors_not_empty")
    if record.get("baseline_label") not in LABELS:
        errors.append("bad_label")
    if not isinstance(record.get("raw_memories"), list) or any(not isinstance(item, dict) for item in record.get("raw_memories", [])):
        errors.append("raw_memories_not_structured_list")
    if "context_str_full" not in record or not isinstance(record.get("context_str_full"), str):
        errors.append("bad_context")
    return errors


def write_summary(dataset: str, merged_path: Path, summary_path: Path, add_stats: dict) -> dict:
    records = load_qa_records(merged_path)
    n = len(records)
    labels = Counter(row.get("baseline_label", "") for row in records)
    by_type: dict[str, list[dict]] = defaultdict(list)
    for row in records:
        by_type[row.get("question_type", "Unknown")].append(row)

    search_success = sum(1 for row in records if row.get("search_meta", {}).get("n_raw", 0) > 0)
    baseline_nonempty = sum(1 for row in records if str(row.get("baseline_response", "")).strip())
    judge_success = sum(1 for row in records if row.get("baseline_label") in LABELS)
    add_ok = add_stats.get(dataset, {}).get("add_ok_sessions", 0)
    add_total = add_stats.get(dataset, {}).get("add_total_sessions", 0)

    lines = [
        f"# Supermemory {dataset.title()} Baseline Summary",
        "",
        f"- dataset: {dataset}",
        f"- namespace: per-key `_supermemory_{dataset}_keyNN_base_v2`",
        f"- records: {n}",
        f"- model: {MODEL}, temperature=0",
        "- judge: gold_only",
        "",
        "## C/H/O",
        "",
        "| label | count | rate |",
        "|---|---:|---:|",
    ]
    for label in ("correct", "hallucination", "omission"):
        lines.append(f"| {label} | {labels[label]} | {pct(labels[label], n)} |")
    lines.extend(["", "## By Question Type", "", "| question_type | n | correct | hallucination | omission |", "|---|---:|---:|---:|---:|"])
    for qtype, rows in sorted(by_type.items()):
        counts = Counter(row.get("baseline_label", "") for row in rows)
        total = len(rows)
        lines.append(
            f"| {qtype} | {total} | {pct(counts['correct'], total)} | "
            f"{pct(counts['hallucination'], total)} | {pct(counts['omission'], total)} |"
        )
    lines.extend(
        [
            "",
            "## Pipeline Health",
            "",
            "| metric | value |",
            "|---|---:|",
            f"| add success rate | {pct(add_ok, add_total)} ({add_ok}/{add_total}) |",
            f"| search success rate | {pct(search_success, n)} |",
            f"| baseline nonempty rate | {pct(baseline_nonempty, n)} |",
            f"| judge success rate | {pct(judge_success, n)} |",
        ]
    )
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "records": n,
        "labels": dict(labels),
        "search_success": search_success,
        "baseline_nonempty": baseline_nonempty,
        "judge_success": judge_success,
    }


def merge_outputs(keys: list[dict], add_stats: dict, datasets: list[str]) -> dict:
    merged_dir = OUT_ROOT / "merged"
    merged_dir.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, Any] = {"created_at": datetime.now().isoformat(), "datasets": {}}
    for dataset in datasets:
        merged_path = merged_dir / f"supermemory_{dataset}_qa_merged.jsonl"
        rows: list[dict] = []
        sources = []
        for item in keys:
            path = qa_path(item["key_idx"], item["key_user"], dataset)
            records = load_qa_records(path)
            rows.extend(records)
            sources.append({"path": str(path), "records": len(records)})
        with merged_path.open("w", encoding="utf-8") as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

        qa_keys = [row.get("qa_key") for row in rows]
        validation_errors = []
        for line_no, row in enumerate(rows, 1):
            errs = validate_record(row)
            if errs:
                validation_errors.append({"line": line_no, "qa_key": row.get("qa_key"), "errors": errs})
                if len(validation_errors) >= 20:
                    break
        duplicate_count = len(qa_keys) - len(set(qa_keys))
        expected_rows = 3467
        valid = len(rows) == expected_rows and duplicate_count == 0 and not validation_errors
        summary = write_summary(
            dataset,
            merged_path,
            merged_dir / f"supermemory_{dataset}_baseline_summary.md",
            add_stats,
        )
        manifest["datasets"][dataset] = {
            "merged_path": str(merged_path),
            "sources": sources,
            "expected_rows": expected_rows,
            "actual_rows": len(rows),
            "duplicate_qa_keys": duplicate_count,
            "validation_errors_sample": validation_errors,
            "valid": valid,
            "summary": summary,
        }
    write_json(merged_dir / "merge_manifest.json", manifest)
    return manifest


def collect_add_stats(keys: list[dict], datasets: list[str]) -> dict:
    stats: dict[str, dict[str, int]] = {
        dataset: {"add_ok_sessions": 0, "add_total_sessions": 0}
        for dataset in datasets
    }
    for dataset in datasets:
        users = load_users(dataset)
        for item in keys:
            user = users[item["key_idx"]]
            total = len(user.get("sessions", []))
            progress = read_json(dataset_dir(item["key_idx"], item["key_user"], dataset) / "add_progress.json", {})
            completed = progress.get("completed_sessions") or []
            stats[dataset]["add_ok_sessions"] += len(completed)
            stats[dataset]["add_total_sessions"] += total
    return stats


def write_manifest(keys: list[dict], args: argparse.Namespace, datasets: list[str]) -> None:
    args_json = {key: str(value) if isinstance(value, Path) else value for key, value in vars(args).items()}
    data = {
        "created_at": datetime.now().isoformat(),
        "script": str(Path(__file__).resolve()),
        "out_root": str(OUT_ROOT),
        "datasets": datasets,
        "key_order": [
            {
                "key_idx": k["key_idx"],
                "key_user": k["key_user"],
                "key_prefixes": {dataset: k["keys"][dataset][:12] for dataset in datasets},
            }
            for k in keys
        ],
        "args": args_json,
    }
    write_json(OUT_ROOT / "manifest.json", data)


def build_override_keys(key_idx: int, dataset: str, supermemory_key: str) -> list[dict]:
    rows: list[dict] = []
    for idx in range(20):
        user = f"user{idx}"
        key = supermemory_key.strip() if idx == key_idx else ""
        rows.append({"key_idx": idx, "key_user": user, "keys": {dataset: key}, "key": key})
    return rows


def run_dataset(keys: list[dict], dataset: str, key_idx: int, llm: OpenAI) -> dict:
    item = keys[key_idx]
    key_user = item["key_user"]
    users = load_users(dataset)
    user = users[key_idx]
    out_dir = dataset_dir(key_idx, key_user, dataset)
    out_dir.mkdir(parents=True, exist_ok=True)
    key = item["keys"][dataset]
    os.environ["SUPERMEMORY_API_KEY"] = key
    sm = Supermemory(api_key=key)
    print(f"[run] key={key_idx:02d} {key_user} dataset={dataset} sm={key[:12]}", flush=True)
    add_stats = run_add_phase(sm, user, key_idx, key_user, dataset, out_dir)
    if add_stats["add_ok_sessions"] != add_stats["add_total_sessions"]:
        print(f"[run] add incomplete; QA skipped for {key_user} {dataset}", flush=True)
        return {"add": add_stats, "qa": {"qa_done": 0, "qa_total": 0}}
    qa_stats = run_qa_phase(sm, llm, user, key_idx, key_user, dataset, out_dir)
    return {"add": add_stats, "qa": qa_stats}


def main() -> None:
    global OUT_ROOT
    parser = argparse.ArgumentParser()
    parser.add_argument("--keys-xlsx", type=Path, default=ROOT / "KEY2.0.xlsx")
    parser.add_argument("--key-idx", type=int, default=None)
    parser.add_argument("--dataset", choices=["medium", "long"], default=None)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--supermemory-key", default=None)
    parser.add_argument("--merge-only", action="store_true")
    parser.add_argument("--deepseek-key", default=os.getenv("OPENAI_API_KEY"))
    args = parser.parse_args()
    OUT_ROOT = args.out_root

    load_dotenv(ENV_PATH, override=False)
    if args.deepseek_key:
        os.environ["OPENAI_API_KEY"] = args.deepseek_key
    os.environ.setdefault("OPENAI_BASE_URL", "https://api.deepseek.com")
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is required for deepseek answer/judge")

    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    datasets = [args.dataset] if args.dataset else ["medium", "long"]
    if args.supermemory_key:
        if args.key_idx is None or args.dataset is None:
            raise ValueError("--supermemory-key requires --key-idx and --dataset")
        keys = build_override_keys(args.key_idx, args.dataset, args.supermemory_key)
    else:
        keys = load_and_validate_keys(args.keys_xlsx, datasets)
    write_manifest(keys, args, datasets)

    if not args.merge_only:
        llm = make_llm_client()
        key_indices = [args.key_idx] if args.key_idx is not None else list(range(20))
        for key_idx in key_indices:
            if key_idx is None or key_idx < 0 or key_idx >= 20:
                raise ValueError(f"Bad --key-idx: {key_idx}")
            for dataset in datasets:
                run_dataset(keys, dataset, key_idx, llm)

    add_stats = collect_add_stats(keys, datasets)
    manifest = merge_outputs(keys, add_stats, datasets)
    for dataset, data in manifest["datasets"].items():
        print(
            f"[merge] {dataset}: rows={data['actual_rows']}/{data['expected_rows']} "
            f"dup={data['duplicate_qa_keys']} valid={data['valid']}",
            flush=True,
        )


if __name__ == "__main__":
    main()
