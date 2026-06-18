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

import requests
from dotenv import load_dotenv
from openai import OpenAI


ROOT = Path(r"D:\幻觉")
HALUMEM = ROOT / "github" / "HaluMem"
HALUMEM_EVAL = HALUMEM / "eval"
ENV_PATH = HALUMEM_EVAL / ".env"
OUT_ROOT = ROOT / "outputs" / "baseline_full"

sys.path.insert(0, str(HALUMEM_EVAL))
from prompts import PROMPT_MEMOS, PROMPT_MEMZERO  # type: ignore  # noqa: E402


MODEL = "deepseek-chat"
TIMEOUT = 300
RETRIES = 3
TOP_K = 20
PREF_TOP_K = 6
DATE_FORMAT = "%b %d, %Y, %H:%M:%S"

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


DATA_PATHS = {
    "medium": HALUMEM / "data" / "HaluMem-Medium.jsonl",
    "long": HALUMEM / "data" / "HaluMem-Long.jsonl",
}


def load_users(data_path: Path, max_users: int | None = None) -> list[dict]:
    users: list[dict] = []
    with data_path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                users.append(json.loads(line))
                if max_users and len(users) >= max_users:
                    break
    return users


def extract_user_name(persona_info: str) -> str:
    match = re.search(r"Name:\s*(.*?);\s*Gender:", persona_info)
    if not match:
        raise ValueError("No user name found in persona_info")
    return match.group(1).strip()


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
        if label not in {"correct", "hallucination", "omission"}:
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


class Mem0Backend:
    name = "mem0"

    def __init__(self):
        from mem0 import MemoryClient

        self.client = MemoryClient(api_key=os.getenv("MEM0_API_KEY"))
        try:
            self.client.project.update(custom_instructions=CUSTOM_MEM0_INSTRUCTIONS)
        except Exception as exc:  # noqa: BLE001
            print(f"[mem0] project custom instruction update skipped: {exc}", flush=True)

    def reset_user(self, user_id: str) -> None:
        try:
            self.client.delete_all(user_id=user_id)
            print(f"[mem0] reset user namespace: {user_id}", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"[mem0] reset skipped for {user_id}: {exc}", flush=True)

    def add_session(self, dialogue: list[dict], user_id: str, session: dict, conv_id: str) -> dict:
        messages = [{"role": turn["role"], "content": turn["content"]} for turn in dialogue]
        dt = datetime.strptime(session["start_time"], DATE_FORMAT).replace(tzinfo=timezone.utc)
        started = time.time()

        def _call():
            return self.client.add(
                messages,
                user_id=user_id,
                version="v2",
                output_format="v1.1",
                timestamp=int(dt.timestamp()),
                metadata={"conversation_id": conv_id},
            )

        response = retry_call("mem0 add", _call, retries=10, sleep_base=10)
        return {"response": response, "duration_ms": round((time.time() - started) * 1000, 2)}

    def search(self, question: str, user_id: str) -> tuple[str, list[dict], float]:
        started = time.time()

        def _call():
            return self.client.search(
                query=question,
                top_k=TOP_K,
                output_format="v1.1",
                version="v2",
                filters={"AND": [{"user_id": user_id}]},
            )

        response = retry_call("mem0 search", _call, retries=20, sleep_base=30, max_sleep=180)
        raw = copy.deepcopy(response.get("results") or [])
        context_items = []
        for item in raw:
            ts = memory_timestamp(item)
            text = memory_text(item)
            context_items.append(f"{ts}: {text}" if ts else text)
        context = f"Memories for user {user_id}:\n\n    {json.dumps(context_items, ensure_ascii=False, indent=4)}"
        return context, raw, round((time.time() - started) * 1000, 2)

    def prompt(self, context: str, question: str) -> str:
        return PROMPT_MEMZERO.format(context=context, question=question)


class MemOSBackend:
    name = "memos"

    def __init__(self):
        self.base_url = os.getenv("MEMOS_ONLINE_URL", "https://memos.memtensor.cn/api/openmem/v1").rstrip("/")
        self.headers = {"Content-Type": "application/json", "Authorization": os.getenv("MEMOS_KEY", "")}

    def reset_user(self, user_id: str) -> None:
        print(f"[memos] fresh namespace by user_id: {user_id}", flush=True)

    def _post(self, path: str, payload: dict, timeout: int = 180) -> dict:
        def _call():
            response = requests.post(
                f"{self.base_url}{path}",
                data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                headers=self.headers,
                timeout=timeout,
            )
            response.raise_for_status()
            data = response.json()
            if data.get("code") not in (0, None):
                raise RuntimeError(data)
            return data

        return retry_call(f"memos {path}", _call, retries=10, sleep_base=5)

    def add_session(self, dialogue: list[dict], user_id: str, session: dict, conv_id: str) -> dict:
        formatted = [
            {
                "role": turn["role"],
                "content": turn["content"],
                "chat_time": datetime.strptime(turn["timestamp"], DATE_FORMAT)
                .replace(tzinfo=timezone.utc)
                .isoformat(),
            }
            for turn in dialogue
        ]
        started = time.time()
        responses = []
        batch_size = 20
        for idx in range(0, len(formatted), batch_size):
            payload = {
                "user_id": user_id,
                "conversation_id": conv_id,
                "messages": formatted[idx : idx + batch_size],
            }
            responses.append(self._post("/add/message", payload))
        return {"response": responses, "duration_ms": round((time.time() - started) * 1000, 2)}

    def search(self, question: str, user_id: str) -> tuple[str, list[dict], float]:
        started = time.time()
        payload = {"query": question, "user_id": user_id, "conversation_id": ""}
        response = self._post("/search/memory", payload)
        data = response.get("data") or {}
        raw = copy.deepcopy(data.get("memory_detail_list") or [])
        raw.extend(copy.deepcopy(data.get("preference_detail_list") or []))
        pref_note = data.get("preference_note") or ""
        lines = [memory_text(item) for item in raw if memory_text(item)]
        if pref_note:
            lines.append(pref_note)
        context = f"Memories for user {user_id}:\n\n    " + "\n".join(lines)
        return context, raw, round((time.time() - started) * 1000, 2)

    def prompt(self, context: str, question: str) -> str:
        return PROMPT_MEMOS.format(context=context, question=question)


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
            keys.add(str(rec.get("qa_key", "")))
    return keys


def is_successful_record(record: dict) -> bool:
    required = [
        "raw_memories",
        "context_str_full",
        "baseline_response",
        "baseline_label",
    ]
    if any(key not in record for key in required):
        return False
    if record.get("errors"):
        return False
    if record.get("baseline_label") not in {"correct", "hallucination", "omission"}:
        return False
    return True


def compact_successful_qa(path: Path) -> dict:
    if not path.exists():
        return {"kept": 0, "removed": 0}
    kept: list[str] = []
    removed: list[str] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except Exception:
                removed.append(line)
                continue
            if is_successful_record(record):
                kept.append(json.dumps(record, ensure_ascii=False) + "\n")
            else:
                removed.append(line)
    if not removed:
        return {"kept": len(kept), "removed": 0}
    backup = path.with_name(path.stem + f"_removed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl")
    backup.write_text("".join(removed), encoding="utf-8")
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text("".join(kept), encoding="utf-8")
    tmp.replace(path)
    return {"kept": len(kept), "removed": len(removed), "backup": str(backup)}


def iter_questions(users: list[dict]):
    for user_idx, user in enumerate(users, 1):
        for session_idx, session in enumerate(user.get("sessions", []), 1):
            for question_idx, qa in enumerate(session.get("questions") or [], 1):
                yield user_idx, session_idx, question_idx, user, session, qa


def run_add_phase(backend, users: list[dict], out_dir: Path, namespace_suffix: str) -> dict:
    progress_path = out_dir / "add_progress.json"
    progress = read_json(progress_path, {"completed": [], "failed": [], "reset_users": []})
    completed = {tuple(item) for item in progress.get("completed", [])}
    reset_users = set(progress.get("reset_users", []))

    ok = len(completed)
    fail = len(progress.get("failed", []))
    total = sum(len(user.get("sessions", [])) for user in users)

    for user_idx, user in enumerate(users, 1):
        user_name = extract_user_name(user["persona_info"]) + namespace_suffix
        if user_name not in reset_users:
            backend.reset_user(user_name)
            reset_users.add(user_name)
            progress["reset_users"] = sorted(reset_users)
            write_json(progress_path, progress)

        for session_idx, session in enumerate(user.get("sessions", []), 1):
            key = (user_idx, session_idx)
            if key in completed:
                continue
            conv_id = f"{session_idx}_{user_name}"
            try:
                result = backend.add_session(session.get("dialogue", []), user_name, session, conv_id)
                progress.setdefault("completed", []).append([user_idx, session_idx])
                progress.setdefault("durations_ms", {})[f"{user_idx}:{session_idx}"] = result["duration_ms"]
                completed.add(key)
                ok += 1
                print(f"[{backend.name}] add ok {ok}/{total} user={user_idx} session={session_idx}", flush=True)
            except Exception as exc:  # noqa: BLE001
                fail += 1
                err = {
                    "user_idx": user_idx,
                    "session_idx": session_idx,
                    "user_name": user_name,
                    "error": str(exc),
                    "traceback": traceback.format_exc(),
                    "time": datetime.now().isoformat(),
                }
                progress.setdefault("failed", []).append(err)
                append_jsonl(out_dir / "errors.jsonl", {"phase": "add", **err})
                print(f"[{backend.name}] add fail user={user_idx} session={session_idx}: {exc}", flush=True)
            finally:
                write_json(progress_path, progress)

    progress["add_complete"] = len(completed) == total
    write_json(progress_path, progress)
    return {"add_ok_sessions": len(completed), "add_fail_sessions": fail, "add_total_sessions": total}


def run_qa_phase(backend, users: list[dict], out_dir: Path, dataset: str, namespace_suffix: str) -> dict:
    qa_path = out_dir / f"{backend.name}_{dataset}_qa.jsonl"
    qa_progress_path = out_dir / "qa_progress.json"
    compact_stats = compact_successful_qa(qa_path)
    if compact_stats["removed"]:
        print(f"[{backend.name}] compacted QA file: {compact_stats}", flush=True)
    done = existing_qa_keys(qa_path)
    llm_client = make_llm_client()

    total = sum(len(session.get("questions") or []) for user in users for session in user.get("sessions", []))
    search_ok = search_fail = baseline_nonempty = judge_ok = 0
    answered_now = 0

    for user_idx, session_idx, question_idx, user, _session, qa in iter_questions(users):
        qa_key = f"{user_idx}:{session_idx}:{question_idx}"
        if qa_key in done:
            continue

        user_name = extract_user_name(user["persona_info"]) + namespace_suffix
        question = qa.get("question", "")
        gold = qa.get("answer", "")
        raw_memories: list[dict] = []
        context = ""
        search_duration_ms = 0.0
        baseline_response = ""
        label = "omission"
        judge_rationale = ""
        errors: list[dict] = []

        try:
            context, raw_memories, search_duration_ms = backend.search(question, user_name)
            search_ok += 1
        except Exception as exc:  # noqa: BLE001
            search_fail += 1
            errors.append({"phase": "search", "error": str(exc), "traceback": traceback.format_exc()})
            append_jsonl(out_dir / "errors.jsonl", {"phase": "search", "qa_key": qa_key, "error": str(exc)})
            print(f"[{backend.name}] search failed; will retry on next run qa_key={qa_key}: {exc}", flush=True)
            if backend.name == "mem0" and "429" in str(exc):
                print(f"[{backend.name}] rate limited; stopping to preserve quota", flush=True)
                break
            continue

        try:
            baseline_response = call_chat(llm_client, backend.prompt(context, question))
            if baseline_response.strip():
                baseline_nonempty += 1
        except Exception as exc:  # noqa: BLE001
            errors.append({"phase": "answer", "error": str(exc), "traceback": traceback.format_exc()})
            append_jsonl(out_dir / "errors.jsonl", {"phase": "answer", "qa_key": qa_key, "error": str(exc)})
            print(f"[{backend.name}] answer failed; will retry on next run qa_key={qa_key}: {exc}", flush=True)
            continue

        try:
            judge = call_judge(llm_client, question, gold, baseline_response)
            label = judge["label"]
            judge_rationale = judge["rationale"]
            judge_ok += 1
        except Exception as exc:  # noqa: BLE001
            errors.append({"phase": "judge", "error": str(exc), "traceback": traceback.format_exc()})
            append_jsonl(out_dir / "errors.jsonl", {"phase": "judge", "qa_key": qa_key, "error": str(exc)})
            print(f"[{backend.name}] judge failed; will retry on next run qa_key={qa_key}: {exc}", flush=True)
            continue

        rec = {
            "qa_key": qa_key,
            "uuid": user.get("uuid", ""),
            "user_name": user_name,
            "dataset": dataset,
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
            "judge_rationale": judge_rationale,
            "search_duration_ms": search_duration_ms,
            "search_meta": search_meta(raw_memories),
            "errors": errors,
        }
        append_jsonl(qa_path, rec)
        done.add(qa_key)
        answered_now += 1
        write_json(
            qa_progress_path,
            {
                "completed": len(done),
                "total": total,
                "last_qa_key": qa_key,
                "updated_at": datetime.now().isoformat(),
            },
        )
        if len(done) % 25 == 0 or answered_now == 1:
            print(f"[{backend.name}] qa {len(done)}/{total}", flush=True)

    return {
        "qa_total": total,
        "qa_done": len(done),
        "search_ok_new": search_ok,
        "search_fail_new": search_fail,
        "baseline_nonempty_new": baseline_nonempty,
        "judge_ok_new": judge_ok,
    }


def load_qa_records(path: Path) -> list[dict]:
    records = []
    if not path.exists():
        return records
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    return records


def pct(n: int, total: int) -> str:
    return "0.00%" if total == 0 else f"{n / total * 100:.2f}%"


def write_summary(system: str, out_dir: Path, dataset: str, namespace_suffix: str, add_stats: dict, qa_stats: dict) -> Path:
    qa_path = out_dir / f"{system}_{dataset}_qa.jsonl"
    records = load_qa_records(qa_path)
    n = len(records)
    labels = Counter(r.get("baseline_label", "") for r in records)
    by_type: dict[str, list[dict]] = defaultdict(list)
    for rec in records:
        by_type[rec.get("question_type", "Unknown")].append(rec)

    search_success = sum(1 for r in records if not any(e.get("phase") == "search" for e in r.get("errors", [])))
    answer_nonempty = sum(1 for r in records if str(r.get("baseline_response", "")).strip())
    judge_success = sum(1 for r in records if r.get("baseline_label") in {"correct", "hallucination", "omission"})

    lines = [
        f"# {system} {dataset.title()} Baseline Summary",
        "",
        f"- dataset: {dataset}",
        f"- namespace suffix: `{namespace_suffix}`",
        f"- records: {n}",
        f"- model: {MODEL}, temperature=0",
        f"- judge: gold_only",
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
            f"| add success sessions | {add_stats.get('add_ok_sessions', 0)}/{add_stats.get('add_total_sessions', 0)} |",
            f"| add failed sessions | {add_stats.get('add_fail_sessions', 0)} |",
            f"| search success rate | {pct(search_success, n)} |",
            f"| baseline nonempty rate | {pct(answer_nonempty, n)} |",
            f"| judge success rate | {pct(judge_success, n)} |",
            f"| qa done | {qa_stats.get('qa_done', n)}/{qa_stats.get('qa_total', n)} |",
        ]
    )

    path = out_dir / f"{system}_{dataset}_baseline_summary.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--system", choices=["mem0", "memos"], required=True)
    parser.add_argument("--dataset", choices=["medium", "long"], default="medium")
    parser.add_argument("--deepseek-key", default=os.getenv("OPENAI_API_KEY"))
    parser.add_argument("--max-users", type=int, default=None)
    args = parser.parse_args()

    load_dotenv(ENV_PATH, override=False)
    if args.deepseek_key:
        os.environ["OPENAI_API_KEY"] = args.deepseek_key
    os.environ["OPENAI_MODEL"] = MODEL
    os.environ["OPENAI_TEMPERATURE"] = "0"
    os.environ.setdefault("OPENAI_BASE_URL", "https://api.deepseek.com")

    print(f"[{args.system}] OPENAI_API_KEY prefix = {os.environ.get('OPENAI_API_KEY', '')[:8]}", flush=True)

    data_path = DATA_PATHS[args.dataset]
    namespace_suffix = f"_{args.dataset}_base_v1"
    out_dir = OUT_ROOT / f"{args.system}_{args.dataset}"
    out_dir.mkdir(parents=True, exist_ok=True)
    users = load_users(data_path, args.max_users)
    backend = Mem0Backend() if args.system == "mem0" else MemOSBackend()

    started = time.time()
    add_stats = run_add_phase(backend, users, out_dir, namespace_suffix)
    if add_stats.get("add_ok_sessions", 0) != add_stats.get("add_total_sessions", 0):
        print(
            f"[{args.system}] add incomplete; QA not started. "
            f"ok={add_stats.get('add_ok_sessions', 0)}/"
            f"{add_stats.get('add_total_sessions', 0)} "
            f"failed={add_stats.get('add_fail_sessions', 0)}",
            flush=True,
        )
        return
    qa_stats = run_qa_phase(backend, users, out_dir, args.dataset, namespace_suffix)
    if qa_stats.get("qa_done", 0) != qa_stats.get("qa_total", 0):
        print(
            f"[{args.system}] QA incomplete; summary not written. "
            f"done={qa_stats.get('qa_done', 0)}/{qa_stats.get('qa_total', 0)}",
            flush=True,
        )
        return
    summary_path = write_summary(args.system, out_dir, args.dataset, namespace_suffix, add_stats, qa_stats)
    elapsed = round(time.time() - started, 2)
    print(f"[{args.system}] done elapsed_s={elapsed}", flush=True)
    print(f"[{args.system}] summary={summary_path}", flush=True)


if __name__ == "__main__":
    main()
