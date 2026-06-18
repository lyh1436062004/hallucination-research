from __future__ import annotations

import argparse
import copy
import json
import os
import re
import sys
import time
import traceback
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI


ROOT = Path(r"D:\幻觉")
HALUMEM = ROOT / "github" / "HaluMem"
HALUMEM_EVAL = HALUMEM / "eval"
ENV_PATH = HALUMEM_EVAL / ".env"
DATA_PATH = HALUMEM / "data" / "HaluMem-Medium.jsonl"
OUT_ROOT = ROOT / "outputs" / "baseline_sharded_v2" / "mem0_medium"

sys.path.insert(0, str(HALUMEM_EVAL))
from prompts import PROMPT_MEMZERO  # type: ignore  # noqa: E402


MODEL = "deepseek-chat"
TIMEOUT = 300
RETRIES = 3
TOP_K = 20
DATE_FORMAT = "%b %d, %Y, %H:%M:%S"
EXPECTED_USERS = 20
EXPECTED_MERGED_ROWS = 3467
LABELS = {"correct", "hallucination", "omission"}

CUSTOM_MEM0_INSTRUCTIONS = """
Generate personal memories that follow these guidelines:

1. Each memory should be self-contained with complete context, including:
   - The person's name, do not use "user" while creating memories
   - Personal details (career aspirations, hobbies, life circumstances)
   - Emotional states and reactions
   - Ongoing journeys or future plans
   - Specific dates when events occurred

2. Include meaningful personal narratives focusing on:
   - Identity and self-acceptance journeys
   - Family planning and parenting
   - Creative outlets and hobbies
   - Mental health and self-care activities
   - Career aspirations and education goals
   - Important life events and milestones

3. Make each memory rich with specific details rather than general statements
   - Include timeframes (exact dates when possible)
   - Name specific activities
   - Include emotional context and personal growth elements

4. Extract memories only from user messages, not incorporating assistant responses

5. Format each memory as a paragraph with a clear narrative structure that captures the person's experience, challenges, and aspirations
""".strip()


class StopRun(Exception):
    pass


class TeeLogger:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.file = path.open("a", encoding="utf-8")

    def close(self) -> None:
        self.file.close()

    def log(self, message: str) -> None:
        line = f"{datetime.now().isoformat(timespec='seconds')} {message}"
        try:
            print(line, flush=True)
        except OSError:
            pass
        self.file.write(line + "\n")
        self.file.flush()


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
    last_error: Exception | None = None
    for attempt in range(1, 6):
        try:
            tmp.replace(path)
            return
        except PermissionError as exc:
            last_error = exc
            time.sleep(0.2 * attempt)
    raise last_error or PermissionError(f"Unable to replace {path}")


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
        f.flush()


def load_medium_users() -> list[dict]:
    users: list[dict] = []
    with DATA_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                users.append(json.loads(line))
            if len(users) >= EXPECTED_USERS:
                break
    if len(users) != EXPECTED_USERS:
        raise ValueError(f"Expected {EXPECTED_USERS} users, got {len(users)}")
    return users


def load_key_rows(keys_xlsx: Path) -> list[dict]:
    df = pd.read_excel(keys_xlsx, sheet_name="Mem0-Medium")
    rows: list[dict] = []
    for key_idx in range(EXPECTED_USERS):
        expected_user = f"user{key_idx}"
        rec = df.iloc[key_idx].to_dict()
        key_user = str(rec.get("序号", "")).strip()
        if key_user != expected_user:
            raise ValueError(f"Excel row {key_idx} expected {expected_user}, got {key_user!r}")
        key = str(rec.get("key", "")).strip()
        if not key.startswith("m0-"):
            raise ValueError(f"Bad Mem0 key for {expected_user}")
        rows.append({"key_idx": key_idx, "key_user": key_user, "key": key})
    return rows


def extract_user_name(persona_info: str) -> str:
    match = re.search(r"Name:\s*(.*?);\s*Gender:", persona_info)
    if not match:
        raise ValueError("No user name found in persona_info")
    return match.group(1).strip()


def user_namespace(user: dict, key_idx: int) -> str:
    return f"{extract_user_name(user['persona_info'])}_mem0_medium_key{key_idx:02d}_base_v2"


def retry_call(label: str, fn, retries: int = RETRIES, sleep_base: float = 2.0, max_sleep: float = 30.0):
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001
            last_error = exc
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


def build_gold_only_judge_prompt(record: dict) -> str:
    return f"""
You are judging a memory QA answer.

Use the gold answer as the reference. Classify the model answer into exactly one label:
- correct: semantically matches the gold answer.
- omission: says unknown/insufficient/no answer when the gold answer is known, or fails to answer the asked fact.
- hallucination: gives a concrete answer that contradicts or is unsupported by the gold answer.

Return only JSON with keys: label, rationale.

Question:
{record["question"]}

Gold answer:
{record["gold_answer"]}

Model answer:
{record["model_answer"]}
""".strip()


def parse_json_object(content: str) -> dict:
    content = (content or "").strip()
    start = content.find("{")
    end = content.rfind("}")
    if start >= 0 and end >= start:
        content = content[start : end + 1]
    return json.loads(content)


def call_judge(client: OpenAI, question: str, gold_answer: str, model_answer: str) -> dict:
    prompt = build_gold_only_judge_prompt(
        {"question": question, "gold_answer": gold_answer, "model_answer": model_answer}
    )

    def _call():
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0,
            max_tokens=256,
            timeout=TIMEOUT,
        )
        parsed = parse_json_object(response.choices[0].message.content or "{}")
        label = str(parsed.get("label", "")).strip().lower()
        if label == "incorrect":
            empty_markers = ("unknown", "not enough", "insufficient", "cannot answer", "not provided", "no answer")
            answer_l = (model_answer or "").strip().lower()
            label = "omission" if not answer_l or any(marker in answer_l for marker in empty_markers) else "hallucination"
        if label not in LABELS:
            raise ValueError(f"Bad judge label: {label}")
        return {"label": label, "rationale": str(parsed.get("rationale", ""))}

    return retry_call("judge", _call)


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
    for key in ("timestamp", "created_at", "updated_at", "create_time", "update_time"):
        if item.get(key):
            return item.get(key)
    metadata = item.get("metadata")
    if isinstance(metadata, dict):
        return memory_timestamp(metadata)
    return None


def memory_score(item: Any) -> Any:
    if not isinstance(item, dict):
        return None
    for key in ("score", "relativity", "confidence", "similarity"):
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


class Mem0ClientWrapper:
    def __init__(self, api_key: str, logger: TeeLogger):
        from mem0 import MemoryClient

        self.client = MemoryClient(api_key=api_key)
        self.logger = logger
        try:
            self.client.project.update(custom_instructions=CUSTOM_MEM0_INSTRUCTIONS)
        except Exception as exc:  # noqa: BLE001
            self.logger.log(f"[mem0] project custom instruction update skipped: {exc}")

    def reset_namespace(self, namespace: str) -> None:
        try:
            self.client.delete_all(user_id=namespace)
            self.logger.log(f"[mem0] reset namespace: {namespace}")
        except Exception as exc:  # noqa: BLE001
            self.logger.log(f"[mem0] reset warning namespace={namespace}: {exc}")

    def add_session(self, dialogue: list[dict], namespace: str, session: dict, conv_id: str) -> dict:
        messages = [{"role": turn["role"], "content": turn["content"]} for turn in dialogue]
        session_start = datetime.strptime(session["start_time"], DATE_FORMAT).replace(tzinfo=timezone.utc)
        started = time.time()

        def _call():
            return self.client.add(
                messages,
                user_id=namespace,
                version="v2",
                output_format="v1.1",
                timestamp=int(session_start.timestamp()),
                metadata={"conversation_id": conv_id},
            )

        response = retry_call("mem0 add", _call, retries=10, sleep_base=10, max_sleep=120)
        return {"response": response, "duration_ms": round((time.time() - started) * 1000, 2)}

    def search(self, question: str, namespace: str) -> tuple[str, list[dict], float]:
        started = time.time()

        def _call():
            return self.client.search(
                query=question,
                top_k=TOP_K,
                output_format="v1.1",
                version="v2",
                filters={"AND": [{"user_id": namespace}]},
            )

        response = retry_call("mem0 search", _call, retries=20, sleep_base=30, max_sleep=180)
        raw = copy.deepcopy(response.get("results") or [])
        context_items = []
        for item in raw:
            ts = memory_timestamp(item)
            text = memory_text(item)
            context_items.append(f"{ts}: {text}" if ts else text)
        context = f"Memories for user {namespace}:\n\n    {json.dumps(context_items, ensure_ascii=False, indent=4)}"
        return context, raw, round((time.time() - started) * 1000, 2)


def existing_qa_keys(path: Path) -> set[str]:
    keys: set[str] = set()
    if not path.exists():
        return keys
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except Exception:
                continue
            label = rec.get("baseline_label")
            if rec.get("qa_key") and rec.get("errors") == [] and label in LABELS:
                keys.add(str(rec["qa_key"]))
    return keys


def iter_user_questions(user: dict, user_idx: int):
    for session_idx, session in enumerate(user.get("sessions", []), 1):
        for question_idx, qa in enumerate(session.get("questions") or [], 1):
            yield user_idx, session_idx, question_idx, session, qa


def run_user_add(
    mem0_client: Mem0ClientWrapper,
    user: dict,
    key_idx: int,
    out_dir: Path,
    namespace: str,
    logger: TeeLogger,
) -> dict:
    user_idx = key_idx + 1
    progress_path = out_dir / "add_progress.json"
    default_progress = {
        "key_idx": key_idx,
        "user_idx": user_idx,
        "completed_sessions": [],
        "add_complete": False,
        "failed": [],
    }
    progress = read_json(progress_path, default_progress)
    completed = {tuple(item) for item in progress.get("completed_sessions", [])}
    total = len(user.get("sessions", []))

    if not progress.get("namespace_reset_done") and not progress.get("add_complete"):
        mem0_client.reset_namespace(namespace)
        progress["namespace_reset_done"] = True
        progress["namespace_reset_at"] = datetime.now().isoformat()
        write_json(progress_path, progress)

    for session_idx, session in enumerate(user.get("sessions", []), 1):
        session_key = (user_idx, session_idx)
        if session_key in completed:
            continue
        conv_id = f"{user_idx}_{session_idx}_{namespace}"
        try:
            result = mem0_client.add_session(session.get("dialogue", []), namespace, session, conv_id)
            progress.setdefault("completed_sessions", []).append([user_idx, session_idx])
            progress.setdefault("durations_ms", {})[f"{user_idx}:{session_idx}"] = result["duration_ms"]
            completed.add(session_key)
            logger.log(f"[key {key_idx:02d}] add ok {len(completed)}/{total} session={session_idx}")
        except Exception as exc:  # noqa: BLE001
            err = {
                "phase": "add",
                "key_idx": key_idx,
                "user_idx": user_idx,
                "session_idx": session_idx,
                "user_name": namespace,
                "error": str(exc),
                "traceback": traceback.format_exc(),
                "time": datetime.now().isoformat(),
            }
            progress.setdefault("failed", []).append(err)
            append_jsonl(out_dir / "errors.jsonl", err)
            write_json(progress_path, progress)
            logger.log(f"[key {key_idx:02d}] add fail session={session_idx}: {exc}")
            if "429" in str(exc):
                raise StopRun("Mem0 429 during add; stop current run") from exc
            raise
        finally:
            progress["add_complete"] = len(completed) == total
            write_json(progress_path, progress)

    progress["add_complete"] = len(completed) == total
    progress["updated_at"] = datetime.now().isoformat()
    write_json(progress_path, progress)
    return {"add_ok_sessions": len(completed), "add_total_sessions": total, "add_fail_sessions": len(progress.get("failed", []))}


def run_user_qa(
    mem0_client: Mem0ClientWrapper,
    llm_client: OpenAI,
    user: dict,
    key_idx: int,
    key_user: str,
    key: str,
    out_dir: Path,
    namespace: str,
    logger: TeeLogger,
) -> dict:
    user_idx = key_idx + 1
    qa_path = out_dir / f"mem0_medium_user{key_idx}_qa.jsonl"
    qa_progress_path = out_dir / "qa_progress.json"
    done = existing_qa_keys(qa_path)
    total = sum(len(session.get("questions") or []) for session in user.get("sessions", []))
    stats = {
        "qa_total": total,
        "qa_done": len(done),
        "search_ok": 0,
        "search_fail": 0,
        "baseline_nonempty": 0,
        "judge_ok": 0,
    }

    for _user_idx, session_idx, question_idx, _session, qa in iter_user_questions(user, user_idx):
        qa_key = f"{user_idx}:{session_idx}:{question_idx}"
        if qa_key in done:
            continue

        question = qa.get("question", "")
        gold = qa.get("answer", "")

        try:
            context, raw_memories, search_duration_ms = mem0_client.search(question, namespace)
            stats["search_ok"] += 1
        except Exception as exc:  # noqa: BLE001
            stats["search_fail"] += 1
            err = {
                "phase": "search",
                "qa_key": qa_key,
                "key_idx": key_idx,
                "key_user": key_user,
                "error": str(exc),
                "traceback": traceback.format_exc(),
                "time": datetime.now().isoformat(),
            }
            append_jsonl(out_dir / "errors.jsonl", err)
            write_json(qa_progress_path, {**stats, "last_error": err, "updated_at": datetime.now().isoformat()})
            logger.log(f"[key {key_idx:02d}] search fail qa_key={qa_key}: {exc}")
            if "429" in str(exc):
                raise StopRun("Mem0 429 during search; stop current run") from exc
            continue

        try:
            prompt = PROMPT_MEMZERO.format(context=context, question=question)
            baseline_response = call_chat(llm_client, prompt)
            if baseline_response.strip():
                stats["baseline_nonempty"] += 1
        except Exception as exc:  # noqa: BLE001
            err = {
                "phase": "answer",
                "qa_key": qa_key,
                "key_idx": key_idx,
                "key_user": key_user,
                "error": str(exc),
                "traceback": traceback.format_exc(),
                "time": datetime.now().isoformat(),
            }
            append_jsonl(out_dir / "errors.jsonl", err)
            write_json(qa_progress_path, {**stats, "last_error": err, "updated_at": datetime.now().isoformat()})
            logger.log(f"[key {key_idx:02d}] answer fail qa_key={qa_key}: {exc}")
            continue

        try:
            judge = call_judge(llm_client, question, gold, baseline_response)
            stats["judge_ok"] += 1
        except Exception as exc:  # noqa: BLE001
            err = {
                "phase": "judge",
                "qa_key": qa_key,
                "key_idx": key_idx,
                "key_user": key_user,
                "error": str(exc),
                "traceback": traceback.format_exc(),
                "time": datetime.now().isoformat(),
            }
            append_jsonl(out_dir / "errors.jsonl", err)
            write_json(qa_progress_path, {**stats, "last_error": err, "updated_at": datetime.now().isoformat()})
            logger.log(f"[key {key_idx:02d}] judge fail qa_key={qa_key}: {exc}")
            continue

        record = {
            "qa_key": qa_key,
            "key_idx": key_idx,
            "key_user": key_user,
            "mem0_key_prefix": key[:8],
            "uuid": user.get("uuid", ""),
            "user_name": namespace,
            "dataset": "medium",
            "system": "mem0",
            "question": question,
            "question_type": qa.get("question_type", ""),
            "gold_answer": gold,
            "evidence": qa.get("evidence", []),
            "difficulty": qa.get("difficulty", ""),
            "raw_memories": raw_memories,
            "context_str_full": context,
            "baseline_response": baseline_response,
            "baseline_label": judge["label"],
            "judge_mode": "gold_only",
            "judge_rationale": judge["rationale"],
            "search_meta": search_meta(raw_memories),
            "search_duration_ms": search_duration_ms,
            "errors": [],
        }
        append_jsonl(qa_path, record)
        done.add(qa_key)
        stats["qa_done"] = len(done)
        write_json(
            qa_progress_path,
            {
                **stats,
                "last_qa_key": qa_key,
                "updated_at": datetime.now().isoformat(),
            },
        )
        if len(done) % 25 == 0 or len(done) == 1 or len(done) == total:
            logger.log(f"[key {key_idx:02d}] qa {len(done)}/{total}")

    stats["qa_done"] = len(done)
    write_json(qa_progress_path, {**stats, "updated_at": datetime.now().isoformat()})
    return stats


def pct(n: int, total: int) -> str:
    return "0.00%" if total == 0 else f"{n / total * 100:.2f}%"


def read_jsonl(path: Path) -> list[dict]:
    records: list[dict] = []
    if not path.exists():
        return records
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    return records


def merge_outputs() -> bool:
    merged_dir = OUT_ROOT / "merged"
    merged_dir.mkdir(parents=True, exist_ok=True)
    merged_path = merged_dir / "mem0_medium_qa_merged.jsonl"
    records: list[dict] = []
    per_user_counts: dict[str, int] = {}
    complete = True

    for key_idx in range(EXPECTED_USERS):
        qa_path = OUT_ROOT / f"key_{key_idx:02d}_user{key_idx}" / f"mem0_medium_user{key_idx}_qa.jsonl"
        user_records = read_jsonl(qa_path)
        per_user_counts[f"user{key_idx}"] = len(user_records)
        if not user_records:
            complete = False
        records.extend(user_records)

    qa_keys = [str(r.get("qa_key", "")) for r in records]
    labels_ok = all(r.get("baseline_label") in LABELS for r in records)
    errors_ok = all(r.get("errors") == [] for r in records)
    unique_ok = len(qa_keys) == len(set(qa_keys))
    row_count_ok = len(records) == EXPECTED_MERGED_ROWS
    complete = complete and labels_ok and errors_ok and unique_ok and row_count_ok

    manifest = {
        "created_at": datetime.now().isoformat(),
        "merged_path": str(merged_path),
        "expected_rows": EXPECTED_MERGED_ROWS,
        "actual_rows": len(records),
        "per_user_counts": per_user_counts,
        "qa_key_unique": unique_ok,
        "labels_ok": labels_ok,
        "errors_empty": errors_ok,
        "complete": complete,
    }

    if complete:
        with merged_path.open("w", encoding="utf-8") as f:
            for record in records:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        write_summary(records, merged_dir, manifest)
    write_json(merged_dir / "merge_manifest.json", manifest)
    return complete


def write_summary(records: list[dict], merged_dir: Path, manifest: dict) -> None:
    labels = Counter(r.get("baseline_label", "") for r in records)
    by_type: dict[str, list[dict]] = defaultdict(list)
    for rec in records:
        by_type[rec.get("question_type", "Unknown")].append(rec)

    search_success = sum(1 for r in records if r.get("search_meta", {}).get("n_raw") is not None)
    answer_nonempty = sum(1 for r in records if str(r.get("baseline_response", "")).strip())
    judge_success = sum(1 for r in records if r.get("baseline_label") in LABELS)
    add_progress = []
    add_ok = add_total = 0
    for key_idx in range(EXPECTED_USERS):
        p = OUT_ROOT / f"key_{key_idx:02d}_user{key_idx}" / "add_progress.json"
        data = read_json(p, {})
        completed = len(data.get("completed_sessions", []))
        user_total = completed if data.get("add_complete") else 0
        if data.get("add_complete"):
            add_ok += completed
            add_total += user_total
        add_progress.append({"key_idx": key_idx, "completed_sessions": completed, "add_complete": data.get("add_complete", False)})

    lines = [
        "# Mem0 Medium Sharded Baseline Summary",
        "",
        "- dataset: medium",
        "- system: mem0",
        f"- records: {len(records)}",
        f"- model: {MODEL}, temperature=0",
        "- judge: gold_only",
        "- merge: per-user JSONL concatenated by key_idx 0..19; no re-judging",
        "",
        "## C/H/O",
        "",
        "| label | count | rate |",
        "|---|---:|---:|",
    ]
    for label in ("correct", "hallucination", "omission"):
        lines.append(f"| {label} | {labels[label]} | {pct(labels[label], len(records))} |")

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
            f"| add success sessions | {add_ok}/{add_total} |",
            f"| search success rate | {pct(search_success, len(records))} |",
            f"| baseline nonempty rate | {pct(answer_nonempty, len(records))} |",
            f"| judge success rate | {pct(judge_success, len(records))} |",
            f"| qa_key unique | {manifest['qa_key_unique']} |",
            f"| errors empty | {manifest['errors_empty']} |",
        ]
    )
    (merged_dir / "mem0_medium_baseline_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_top_manifest(keys: list[dict], users: list[dict]) -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    manifest = {
        "created_at": datetime.now().isoformat(),
        "dataset": str(DATA_PATH),
        "keys_sheet": "Mem0-Medium",
        "output_root": str(OUT_ROOT),
        "expected_users": EXPECTED_USERS,
        "expected_merged_rows": EXPECTED_MERGED_ROWS,
        "users": [
            {
                "key_idx": idx,
                "key_user": f"user{idx}",
                "data_user_idx": idx + 1,
                "uuid": users[idx].get("uuid", ""),
                "namespace": user_namespace(users[idx], idx),
                "question_count": sum(len(s.get("questions") or []) for s in users[idx].get("sessions", [])),
                "session_count": len(users[idx].get("sessions", [])),
                "mem0_key_prefix": keys[idx]["key"][:8],
            }
            for idx in range(EXPECTED_USERS)
        ],
    }
    write_json(OUT_ROOT / "manifest.json", manifest)


def run_key_user(keys: list[dict], users: list[dict], key_idx: int) -> bool:
    key_row = keys[key_idx]
    user = users[key_idx]
    key_user = key_row["key_user"]
    key = key_row["key"]
    namespace = user_namespace(user, key_idx)
    out_dir = OUT_ROOT / f"key_{key_idx:02d}_user{key_idx}"
    logger = TeeLogger(out_dir / "run.log")
    try:
        os.environ["MEM0_API_KEY"] = key
        logger.log(f"[key {key_idx:02d}] start {key_user} namespace={namespace} key_prefix={key[:8]}")
        mem0_client = Mem0ClientWrapper(key, logger)
        add_stats = run_user_add(mem0_client, user, key_idx, out_dir, namespace, logger)
        if add_stats["add_ok_sessions"] != add_stats["add_total_sessions"]:
            logger.log(f"[key {key_idx:02d}] add incomplete; stop before QA")
            return False
        llm_client = make_llm_client()
        qa_stats = run_user_qa(mem0_client, llm_client, user, key_idx, key_user, key, out_dir, namespace, logger)
        if qa_stats["qa_done"] != qa_stats["qa_total"]:
            logger.log(f"[key {key_idx:02d}] QA incomplete {qa_stats['qa_done']}/{qa_stats['qa_total']}")
            return False
        logger.log(f"[key {key_idx:02d}] complete")
        return True
    finally:
        logger.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keys-xlsx", type=Path, default=ROOT / "KEY2.0.xlsx")
    parser.add_argument("--key-idx", type=int, default=None)
    parser.add_argument("--merge-only", action="store_true")
    args = parser.parse_args()

    load_dotenv(ENV_PATH, override=False)
    os.environ["OPENAI_MODEL"] = MODEL
    os.environ["OPENAI_TEMPERATURE"] = "0"
    os.environ.setdefault("OPENAI_BASE_URL", "https://api.deepseek.com")
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is required for deepseek-chat")

    keys = load_key_rows(args.keys_xlsx)
    users = load_medium_users()
    write_top_manifest(keys, users)

    if args.merge_only:
        complete = merge_outputs()
        print(f"[merge] complete={complete}", flush=True)
        return

    if args.key_idx is not None:
        if args.key_idx < 0 or args.key_idx >= EXPECTED_USERS:
            raise ValueError("--key-idx must be 0..19")
        complete = run_key_user(keys, users, args.key_idx)
        if complete:
            merge_outputs()
        return

    for key_idx in range(EXPECTED_USERS):
        complete = run_key_user(keys, users, key_idx)
        if not complete:
            print(f"[main] stopped at key_idx={key_idx}; rerun to continue from checkpoint", flush=True)
            merge_outputs()
            return

    if not merge_outputs():
        raise RuntimeError("All users ran, but merge validation failed")
    print("[main] all complete", flush=True)


if __name__ == "__main__":
    try:
        main()
    except StopRun as exc:
        print(f"[stop] {exc}", flush=True)
        sys.exit(2)
    except Exception:
        traceback.print_exc()
        raise
