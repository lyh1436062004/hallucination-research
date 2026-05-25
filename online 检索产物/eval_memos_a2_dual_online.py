from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import sys
import time
import uuid
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv
from openai import OpenAI


EVAL_DIR = Path(__file__).resolve().parent
HALUMEM_DIR = EVAL_DIR.parent
DEFAULT_DATA_PATH = HALUMEM_DIR / "data" / "HaluMem-Medium.jsonl"
DEFAULT_A2_ROOT = Path(r"D:\幻觉\脚本\1.0")
DEFAULT_OUTPUT = Path(r"D:\幻觉\outputs\memos_online\a2_memos_online_dual_100.jsonl")
DEFAULT_SUMMARY_OUTPUT = Path(r"D:\幻觉\outputs\memos_online\a2_memos_online_dual_100_summary.md")

TEMPLATE_MEMOS = """Memories for user {user_id}:

    {memories}
"""

ANSWER_PROMPT = """
You are a knowledgeable and careful memory QA assistant.

# Context
{context}

# Instructions
1. Answer only from the provided memories.
2. If the memories contradict the question premise, correct the premise instead of accepting it.
3. If the answer is not supported by the memories, answer that it is unknown / not provided.
4. Keep the final answer brief and direct.

Question: {question}

Answer:
""".strip()

JUDGE_PROMPT = """
You are an evaluation expert for memory question answering.

Judge the system response using only the question, reference answer, and key memory points.

Labels:
- correct: semantically answers the question and matches the reference answer.
- hallucination: contradicts the reference answer/key memory points or invents a specific unsupported fact.
- omission: misses necessary information or says unknown when the key memory points support an answer.

Question:
{question}

Reference Answer:
{reference_answer}

Key Memory Points:
{key_memory_points}

System Response:
{response}

Return only JSON:
```json
{{
  "label": "correct | hallucination | omission",
  "reasoning": "brief reason"
}}
```
""".strip()

RESULT_STANCE = (
    "This MemOS Cloud run evaluates whether A2 works when inserted after a real online memory search.\n"
    "Because each question uses a single shared MemOS retrieval for raw and A2, the raw/A2 difference "
    "isolates the post-retrieval context policy within each query.\n"
    "However, because the memory backend is online and stateful, this run is treated as external backend "
    "validation rather than the primary controlled benchmark."
)

RESULT_STANCE_ZH = (
    "这次在线实验是更真实的 external backend validation；它比之前 smoke 更强；"
    "但仍不是替代 held-out2 offline proxy 的主实验。"
)


def load_environment(env_path: str | None) -> None:
    candidates: list[Path] = []
    if env_path:
        candidates.append(Path(env_path))
    candidates.extend([EVAL_DIR / ".env", HALUMEM_DIR / ".env", Path.cwd() / ".env"])

    for candidate in candidates:
        if candidate.exists():
            load_dotenv(candidate, override=False)


def unquote(value: str | None) -> str | None:
    if value is None:
        return None
    return value.strip().strip('"').strip("'")


def iter_jsonl(path: Path):
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def extract_user_name(persona_info: str) -> str:
    marker = "Name:"
    end_marker = "; Gender:"
    if marker not in persona_info or end_marker not in persona_info:
        return "unknown_user"
    return persona_info.split(marker, 1)[1].split(end_marker, 1)[0].strip()


def stable_json_dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)


def sha256_json(value: Any) -> str:
    return hashlib.sha256(stable_json_dumps(value).encode("utf-8")).hexdigest()


def approx_tokens(text: str) -> int:
    if not text:
        return 0
    return max(1, round(len(text) / 4))


def load_a2(a2_root: Path):
    if str(a2_root) not in sys.path:
        sys.path.insert(0, str(a2_root))
    from a2.halumem_adapter import apply_a2_gate, build_a2_memos_context
    from a2.memos_cloud_adapter import (
        build_memos_add_payload,
        build_memos_search_payload,
        get_memos_paths,
        normalize_memos_cloud_search_response,
    )

    return {
        "apply_a2_gate": apply_a2_gate,
        "build_a2_memos_context": build_a2_memos_context,
        "build_memos_add_payload": build_memos_add_payload,
        "build_memos_search_payload": build_memos_search_payload,
        "get_memos_paths": get_memos_paths,
        "normalize_memos_cloud_search_response": normalize_memos_cloud_search_response,
    }


def request_json(
    method: str,
    url: str,
    headers: dict[str, str],
    payload: dict[str, Any],
    timeout: int,
) -> tuple[dict[str, Any], float]:
    start = time.time()
    response = requests.request(
        method,
        url,
        data=json.dumps(payload, ensure_ascii=False),
        headers=headers,
        timeout=timeout,
    )
    duration_ms = (time.time() - start) * 1000
    response.raise_for_status()
    return response.json(), duration_ms


def request_json_with_retry(
    method: str,
    url: str,
    headers: dict[str, str],
    payload: dict[str, Any],
    timeout: int,
    retries: int,
    retry_wait: float,
) -> tuple[dict[str, Any], float, int]:
    last_error: Exception | None = None
    total_duration_ms = 0.0
    for attempt in range(retries + 1):
        try:
            response_json, duration_ms = request_json(method, url, headers, payload, timeout)
            return response_json, total_duration_ms + duration_ms, attempt
        except Exception as exc:
            last_error = exc
            if attempt >= retries:
                break
            time.sleep(retry_wait)
    raise RuntimeError(f"request failed after {retries + 1} attempts: {last_error}")


def format_messages(dialogue: list[dict[str, Any]]) -> list[dict[str, Any]]:
    date_format = "%b %d, %Y, %H:%M:%S"
    formatted: list[dict[str, Any]] = []
    for turn in dialogue:
        timestamp = str(turn.get("timestamp", ""))
        try:
            chat_time = (
                datetime.strptime(timestamp, date_format)
                .replace(tzinfo=timezone.utc)
                .isoformat()
            )
        except ValueError:
            chat_time = timestamp
        formatted.append(
            {
                "role": turn.get("role", ""),
                "content": turn.get("content", ""),
                "chat_time": chat_time,
            }
        )
    return formatted


def add_dialogue(
    dialogue: list[dict[str, Any]],
    user_id: str,
    session_id: str,
    memos_url: str,
    headers: dict[str, str],
    timeout: int,
    retries: int,
    retry_wait: float,
    batch_size: int,
    api_style: str,
    a2_api: dict[str, Any],
) -> tuple[bool, float, int, str | None]:
    add_path, _ = a2_api["get_memos_paths"](api_style)
    messages = format_messages(dialogue)
    total_duration_ms = 0.0
    retry_count = 0

    for i in range(0, len(messages), batch_size):
        batch = messages[i : i + batch_size]
        payload = a2_api["build_memos_add_payload"](
            api_style,
            user_id,
            batch,
            metadata={"conversation_id": session_id},
        )
        try:
            response_json, duration_ms, retries_used = request_json_with_retry(
                "POST",
                f"{memos_url}{add_path}",
                headers,
                payload,
                timeout,
                retries,
                retry_wait,
            )
        except Exception as exc:
            return False, total_duration_ms, retry_count, str(exc)

        total_duration_ms += duration_ms
        retry_count += retries_used
        if api_style == "cloud":
            if response_json.get("code") != 0:
                return False, total_duration_ms, retry_count, f"unexpected add response: {response_json}"
        elif response_json.get("message") != "Memory added successfully":
            return False, total_duration_ms, retry_count, f"unexpected add response: {response_json}"

    return True, total_duration_ms, retry_count, None


def flatten_normalized_memories(normalized_response: dict[str, Any]) -> list[dict[str, Any]]:
    data = normalized_response.get("data", {})
    rows: list[dict[str, Any]] = []
    for source, bucket_name in (("text", "text_mem"), ("preference", "pref_mem")):
        for bucket in data.get(bucket_name) or []:
            for item in bucket.get("memories") or []:
                if isinstance(item, dict):
                    timestamp = item.get("timestamp")
                    rows.append(
                        {
                            "source": source,
                            "id": item.get("id", ""),
                            "memory": item.get("memory", ""),
                            "score": item.get("score"),
                            "timestamp": str(timestamp) if timestamp is not None else None,
                            "metadata": item.get("metadata", {}),
                        }
                    )
                else:
                    rows.append(
                        {
                            "source": source,
                            "id": "",
                            "memory": str(item),
                            "score": None,
                            "timestamp": None,
                            "metadata": {},
                        }
                    )
    pref_string = data.get("pref_string")
    if pref_string:
        rows.append(
            {
                "source": "preference_note",
                "id": "pref_string",
                "memory": str(pref_string),
                "score": None,
                "timestamp": None,
                "metadata": {},
            }
        )
    return rows


def build_raw_context(user_id: str, retrieved_memories: list[dict[str, Any]]) -> str:
    memories_text = "\n".join(str(row.get("memory", "")) for row in retrieved_memories)
    return TEMPLATE_MEMOS.format(user_id=user_id, memories=memories_text)


def memos_search_once(
    question: str,
    user_id: str,
    top_k: int,
    pref_top_k: int,
    memos_url: str,
    headers: dict[str, str],
    timeout: int,
    retries: int,
    retry_wait: float,
    api_style: str,
    a2_api: dict[str, Any],
) -> tuple[dict[str, Any], float, int]:
    _, search_path = a2_api["get_memos_paths"](api_style)
    payload = a2_api["build_memos_search_payload"](api_style, user_id, question, top_k, pref_top_k)
    response_json, duration_ms, retry_count = request_json_with_retry(
        "POST",
        f"{memos_url}{search_path}",
        headers,
        payload,
        timeout,
        retries,
        retry_wait,
    )
    if api_style == "cloud":
        if response_json.get("code") != 0:
            raise RuntimeError(f"unexpected search response: {response_json}")
    elif response_json.get("message") != "Search completed successfully":
        raise RuntimeError(f"unexpected search response: {response_json}")
    return response_json, duration_ms, retry_count


def search_until_nonempty(
    question: str,
    user_id: str,
    top_k: int,
    pref_top_k: int,
    memos_url: str,
    headers: dict[str, str],
    timeout: int,
    retries: int,
    retry_wait: float,
    empty_retries: int,
    api_style: str,
    a2_api: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], float, int]:
    total_duration_ms = 0.0
    total_retries = 0
    last_response: dict[str, Any] | None = None
    last_memories: list[dict[str, Any]] = []

    for attempt in range(empty_retries + 1):
        response_json, duration_ms, retry_count = memos_search_once(
            question,
            user_id,
            top_k,
            pref_top_k,
            memos_url,
            headers,
            timeout,
            retries,
            retry_wait,
            api_style,
            a2_api,
        )
        total_duration_ms += duration_ms
        total_retries += retry_count + attempt
        last_response = response_json
        normalized = a2_api["normalize_memos_cloud_search_response"](response_json)
        last_memories = flatten_normalized_memories(normalized)
        if last_memories:
            return response_json, last_memories, total_duration_ms, total_retries
        if attempt < empty_retries:
            time.sleep(retry_wait)

    return last_response or {}, last_memories, total_duration_ms, total_retries


def make_client() -> OpenAI:
    base_url = unquote(os.getenv("OPENAI_BASE_URL"))
    api_key = unquote(os.getenv("OPENAI_API_KEY"))
    if not base_url or not api_key:
        raise RuntimeError("OPENAI_BASE_URL / OPENAI_API_KEY is not configured.")
    return OpenAI(base_url=base_url, api_key=api_key)


def llm_text(client: OpenAI, model: str, prompt: str, timeout: int) -> str:
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=float(os.getenv("OPENAI_TEMPERATURE", "0")),
        max_tokens=min(int(os.getenv("OPENAI_MAX_TOKENS", "512")), 8192),
        timeout=timeout,
    )
    return response.choices[0].message.content or ""


def extract_json_object(text: str) -> dict[str, Any]:
    match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
    if match:
        return json.loads(match.group(1))
    match = re.search(r"(\{.*\})", text, re.DOTALL)
    if match:
        return json.loads(match.group(1))
    raise ValueError(f"No JSON object found in model output: {text}")


def judge_answer(
    client: OpenAI,
    judge_model: str,
    record: dict[str, Any],
    system_name: str,
    timeout: int,
) -> dict[str, Any]:
    response = record.get(f"{system_name}_answer", "")
    prompt = JUDGE_PROMPT.format(
        question=record.get("question", ""),
        reference_answer=record.get("gold_answer", ""),
        key_memory_points="\n".join(
            str(item.get("memory", "")) for item in record.get("retrieved_memories", [])
        ),
        response=response,
    )
    raw = llm_text(client, judge_model, prompt, timeout)
    parsed = extract_json_object(raw)
    label = str(parsed.get("label", "")).strip().lower()
    if label not in {"correct", "hallucination", "omission"}:
        raise ValueError(f"bad judge label: {parsed}")
    return {
        "label": label,
        "reasoning": parsed.get("reasoning", ""),
        "raw_output": raw,
    }


def derive_judge_paths(output_path: Path) -> tuple[Path, Path]:
    return (
        output_path.with_name(f"{output_path.stem}_judged.jsonl"),
        output_path.with_name(f"{output_path.stem}_judge_summary.md"),
    )


def judge_output_file(
    output_path: Path,
    client: OpenAI,
    judge_model: str,
    timeout: int,
) -> tuple[Path, Path, dict[str, Any]]:
    judged_path, judge_summary_path = derive_judge_paths(output_path)
    rows = list(iter_jsonl(output_path))
    judged_rows: list[dict[str, Any]] = []
    judge_success = 0
    judge_fail = 0

    with judged_path.open("w", encoding="utf-8") as out:
        for record in rows:
            row = dict(record)
            try:
                row["raw_judge"] = judge_answer(client, judge_model, record, "raw", timeout)
                row["a2_judge"] = judge_answer(client, judge_model, record, "a2", timeout)
                row["judge_success"] = True
                judge_success += 1
            except Exception as exc:
                row["judge_success"] = False
                row["judge_error"] = str(exc)
                judge_fail += 1
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            judged_rows.append(row)

    summary = summarize_judged_rows(judged_rows)
    summary["judge_success"] = judge_success
    summary["judge_fail"] = judge_fail
    summary["judge_success_rate"] = safe_rate(judge_success, judge_success + judge_fail)
    write_judge_summary(judge_summary_path, summary)
    return judged_path, judge_summary_path, summary


def safe_rate(numerator: int | float, denominator: int | float) -> float:
    if not denominator:
        return 0.0
    return float(numerator) / float(denominator)


def pct(value: float) -> str:
    return f"{value * 100:.2f}%"


def summarize_judged_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    per_system: dict[tuple[str, str], Counter] = defaultdict(Counter)
    paired: dict[str, Counter] = defaultdict(Counter)

    for row in rows:
        qtype = row.get("question_type", "UNKNOWN")
        raw_label = (row.get("raw_judge") or {}).get("label")
        a2_label = (row.get("a2_judge") or {}).get("label")
        if raw_label:
            per_system[("raw", qtype)][raw_label] += 1
        if a2_label:
            per_system[("a2", qtype)][a2_label] += 1
        if raw_label and a2_label:
            raw_correct = raw_label == "correct"
            a2_correct = a2_label == "correct"
            if raw_correct and a2_correct:
                paired[qtype]["raw_correct_a2_correct"] += 1
            elif (not raw_correct) and a2_correct:
                paired[qtype]["raw_wrong_a2_correct"] += 1
            elif raw_correct and (not a2_correct):
                paired[qtype]["raw_correct_a2_wrong"] += 1
            else:
                paired[qtype]["both_wrong"] += 1

    return {"per_system": per_system, "paired": paired}


def write_judge_summary(path: Path, summary: dict[str, Any]) -> None:
    lines = [
        "# MemOS Online Dual Judge Summary",
        "",
        "## System Metrics",
        "",
        "| system | question_type | n | accuracy | hallucination_rate | omission_rate |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for (system, qtype), counts in sorted(summary.get("per_system", {}).items()):
        n = sum(counts.values())
        lines.append(
            f"| {system} | {qtype} | {n} | {pct(safe_rate(counts['correct'], n))} | "
            f"{pct(safe_rate(counts['hallucination'], n))} | {pct(safe_rate(counts['omission'], n))} |"
        )

    lines.extend(
        [
            "",
            "## Paired Comparison",
            "",
            "| question_type | raw_correct_a2_correct | raw_wrong_a2_correct | raw_correct_a2_wrong | both_wrong |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for qtype, counts in sorted(summary.get("paired", {}).items()):
        lines.append(
            f"| {qtype} | {counts['raw_correct_a2_correct']} | {counts['raw_wrong_a2_correct']} | "
            f"{counts['raw_correct_a2_wrong']} | {counts['both_wrong']} |"
        )

    total_judge = summary.get("judge_success", 0) + summary.get("judge_fail", 0)
    lines.extend(
        [
            "",
            "## Judge Health",
            "",
            f"- judge_success: {summary.get('judge_success', 0)}",
            f"- judge_fail: {summary.get('judge_fail', 0)}",
            f"- judge_success_rate: {pct(safe_rate(summary.get('judge_success', 0), total_judge))}",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def collect_run_stats(records: list[dict[str, Any]], run_stats: dict[str, Any]) -> dict[str, Any]:
    n = len(records)
    retrieved_counts = [int(r.get("retrieved_count", 0)) for r in records]
    raw_nonempty = sum(1 for r in records if str(r.get("raw_answer", "")).strip())
    a2_nonempty = sum(1 for r in records if str(r.get("a2_answer", "")).strip())
    hash_matches = sum(
        1
        for r in records
        if r.get("search_response_hash") == r.get("raw_search_response_hash") == r.get("a2_search_response_hash")
    )
    return {
        "record_count": n,
        "question_type_counts": Counter(r.get("question_type", "UNKNOWN") for r in records),
        "add_success": run_stats.get("add_success", 0),
        "add_fail": run_stats.get("add_fail", 0),
        "search_success": run_stats.get("search_success", 0),
        "search_fail": run_stats.get("search_fail", 0),
        "search_retry_counts": Counter(r.get("search_retry_count", 0) for r in records),
        "avg_retrieved_count": sum(retrieved_counts) / n if n else 0.0,
        "min_retrieved_count": min(retrieved_counts) if retrieved_counts else 0,
        "max_retrieved_count": max(retrieved_counts) if retrieved_counts else 0,
        "avg_raw_context_tokens": sum(r.get("raw_context_tokens", 0) for r in records) / n if n else 0.0,
        "avg_a2_context_tokens": sum(r.get("a2_context_tokens", 0) for r in records) / n if n else 0.0,
        "avg_a2_allowed": sum(r.get("a2_allowed_count", 0) for r in records) / n if n else 0.0,
        "avg_a2_blocked": sum(r.get("a2_blocked_count", 0) for r in records) / n if n else 0.0,
        "avg_a2_counterevidence": sum(r.get("a2_counterevidence_count", 0) for r in records) / n if n else 0.0,
        "raw_nonempty": raw_nonempty,
        "a2_nonempty": a2_nonempty,
        "hash_matches": hash_matches,
    }


def write_summary(
    path: Path,
    records: list[dict[str, Any]],
    run_stats: dict[str, Any],
    judge_summary: dict[str, Any] | None,
) -> dict[str, Any]:
    stats = collect_run_stats(records, run_stats)
    total_add = stats["add_success"] + stats["add_fail"]
    total_search = stats["search_success"] + stats["search_fail"]
    n = stats["record_count"]
    judge_success = judge_summary.get("judge_success", 0) if judge_summary else 0
    judge_total = (
        judge_summary.get("judge_success", 0) + judge_summary.get("judge_fail", 0)
        if judge_summary
        else 0
    )

    lines = [
        "# MemOS Online Dual-Context Summary",
        "",
        "## Result Stance",
        "",
        RESULT_STANCE,
        "",
        RESULT_STANCE_ZH,
        "",
        "## Scale",
        "",
        f"- records: {n}",
        f"- users_seen: {run_stats.get('users_seen', 0)}",
        f"- sessions_added: {total_add}",
        f"- memos_api_style: {run_stats.get('memos_api_style', '')}",
        "",
        "## Question Types",
        "",
        "| question_type | n |",
        "|---|---:|",
    ]
    for qtype, count in sorted(stats["question_type_counts"].items()):
        lines.append(f"| {qtype} | {count} |")

    lines.extend(
        [
            "",
            "## Add/Search Health",
            "",
            "| metric | value |",
            "|---|---:|",
            f"| add success | {stats['add_success']} |",
            f"| add fail | {stats['add_fail']} |",
            f"| add success rate | {pct(safe_rate(stats['add_success'], total_add))} |",
            f"| search success | {stats['search_success']} |",
            f"| search fail | {stats['search_fail']} |",
            f"| search success rate | {pct(safe_rate(stats['search_success'], total_search))} |",
            "",
            "## Retrieval Statistics",
            "",
            "| metric | value |",
            "|---|---:|",
            f"| avg retrieved_count | {stats['avg_retrieved_count']:.2f} |",
            f"| min retrieved_count | {stats['min_retrieved_count']} |",
            f"| max retrieved_count | {stats['max_retrieved_count']} |",
            f"| avg raw_context_tokens | {stats['avg_raw_context_tokens']:.2f} |",
            f"| avg a2_context_tokens | {stats['avg_a2_context_tokens']:.2f} |",
            f"| avg A2 allowed | {stats['avg_a2_allowed']:.2f} |",
            f"| avg A2 blocked | {stats['avg_a2_blocked']:.2f} |",
            f"| avg A2 counterevidence | {stats['avg_a2_counterevidence']:.2f} |",
            "",
            "## Retry Distribution",
            "",
            "| search_retry_count | n |",
            "|---:|---:|",
        ]
    )
    for retry_count, count in sorted(stats["search_retry_counts"].items()):
        lines.append(f"| {retry_count} | {count} |")

    lines.extend(
        [
            "",
            "## Answer/Hash Health",
            "",
            "| metric | value | rate |",
            "|---|---:|---:|",
            f"| raw_answer nonempty | {stats['raw_nonempty']}/{n} | {pct(safe_rate(stats['raw_nonempty'], n))} |",
            f"| a2_answer nonempty | {stats['a2_nonempty']}/{n} | {pct(safe_rate(stats['a2_nonempty'], n))} |",
            f"| raw/A2 search_response_hash same | {stats['hash_matches']}/{n} | {pct(safe_rate(stats['hash_matches'], n))} |",
        ]
    )

    if judge_summary:
        lines.extend(
            [
                "",
                "## Judge Health",
                "",
                "| metric | value | rate |",
                "|---|---:|---:|",
                f"| judge success | {judge_success}/{judge_total} | {pct(safe_rate(judge_success, judge_total))} |",
            ]
        )

        lines.extend(
            [
                "",
                "## Answer-Level Result",
                "",
                "| system | question_type | n | accuracy | hallucination_rate | omission_rate |",
                "|---|---|---:|---:|---:|---:|",
            ]
        )
        for (system, qtype), counts in sorted(judge_summary.get("per_system", {}).items()):
            total = sum(counts.values())
            lines.append(
                f"| {system} | {qtype} | {total} | {pct(safe_rate(counts['correct'], total))} | "
                f"{pct(safe_rate(counts['hallucination'], total))} | {pct(safe_rate(counts['omission'], total))} |"
            )

        lines.extend(
            [
                "",
                "## Paired Comparison",
                "",
                "| question_type | raw_correct_a2_correct | raw_wrong_a2_correct | raw_correct_a2_wrong | both_wrong |",
                "|---|---:|---:|---:|---:|",
            ]
        )
        for qtype, counts in sorted(judge_summary.get("paired", {}).items()):
            lines.append(
                f"| {qtype} | {counts['raw_correct_a2_correct']} | {counts['raw_wrong_a2_correct']} | "
                f"{counts['raw_correct_a2_wrong']} | {counts['both_wrong']} |"
            )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return stats


def sanity_passed(stats: dict[str, Any], run_stats: dict[str, Any], judge_summary: dict[str, Any] | None) -> bool:
    n = stats["record_count"]
    total_add = stats["add_success"] + stats["add_fail"]
    total_search = stats["search_success"] + stats["search_fail"]
    judge_success = judge_summary.get("judge_success", 0) if judge_summary else 0
    judge_total = (
        judge_summary.get("judge_success", 0) + judge_summary.get("judge_fail", 0)
        if judge_summary
        else 0
    )
    return (
        total_add > 0
        and safe_rate(stats["add_success"], total_add) == 1.0
        and total_search > 0
        and safe_rate(stats["search_success"], total_search) == 1.0
        and stats["avg_retrieved_count"] > 0
        and safe_rate(stats["raw_nonempty"], n) > 0.9
        and safe_rate(stats["a2_nonempty"], n) > 0.9
        and safe_rate(stats["hash_matches"], n) == 1.0
        and judge_total > 0
        and safe_rate(judge_success, judge_total) > 0.9
    )


def write_blocker(
    path: Path,
    stats: dict[str, Any],
    run_stats: dict[str, Any],
    judge_summary: dict[str, Any] | None,
) -> None:
    n = stats["record_count"]
    total_add = stats["add_success"] + stats["add_fail"]
    total_search = stats["search_success"] + stats["search_fail"]
    judge_success = judge_summary.get("judge_success", 0) if judge_summary else 0
    judge_total = (
        judge_summary.get("judge_success", 0) + judge_summary.get("judge_fail", 0)
        if judge_summary
        else 0
    )
    checks = [
        ("add success rate = 100%", pct(safe_rate(stats["add_success"], total_add))),
        ("search success rate = 100%", pct(safe_rate(stats["search_success"], total_search))),
        ("retrieved_count avg > 0", f"{stats['avg_retrieved_count']:.2f}"),
        ("raw_answer nonempty > 90%", pct(safe_rate(stats["raw_nonempty"], n))),
        ("a2_answer nonempty > 90%", pct(safe_rate(stats["a2_nonempty"], n))),
        ("search_response_hash same = 100%", pct(safe_rate(stats["hash_matches"], n))),
        ("judge success > 90%", pct(safe_rate(judge_success, judge_total))),
    ]
    lines = [
        "# MemOS Online Dual 20-QA Blocker",
        "",
        "20-QA sanity did not pass. Per instruction, the 100-QA run should not be executed.",
        "",
        "## Checks",
        "",
        "| criterion | actual |",
        "|---|---:|",
    ]
    for criterion, actual in checks:
        lines.append(f"| {criterion} | {actual} |")
    if run_stats.get("errors"):
        lines.extend(["", "## Errors", ""])
        for error in run_stats["errors"][:10]:
            lines.append(f"- {error}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def sample_case_rows(rows: list[dict[str, Any]], wanted: str, limit: int) -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    for row in rows:
        raw_label = (row.get("raw_judge") or {}).get("label")
        a2_label = (row.get("a2_judge") or {}).get("label")
        if wanted == "a2_win" and raw_label != "correct" and a2_label == "correct":
            selected.append(row)
        elif wanted == "a2_loss" and raw_label == "correct" and a2_label != "correct":
            selected.append(row)
        elif wanted == "both_fail" and raw_label != "correct" and a2_label != "correct":
            selected.append(row)
        if len(selected) >= limit:
            break
    return selected


def write_report(
    path: Path,
    output_path: Path,
    judged_path: Path,
    summary_stats: dict[str, Any],
    judge_summary: dict[str, Any] | None,
    run_stats: dict[str, Any],
) -> None:
    rows = list(iter_jsonl(judged_path)) if judged_path.exists() else list(iter_jsonl(output_path))
    n = summary_stats["record_count"]
    lines = [
        "# MemOS Online Dual-Context 100-QA Report",
        "",
        "## 1. Goal",
        "",
        "Single-search dual-context online comparison on MemOS Cloud.",
        "",
        "## 2. Method",
        "",
        "MemOS online search executed once per question. Same retrieved memories feed raw and A2 contexts.",
        "",
        "## 3. Scale",
        "",
        f"- users_seen: {run_stats.get('users_seen', 0)}",
        f"- QA count: {n}",
        f"- memos_api_style: {run_stats.get('memos_api_style', '')}",
        "",
        "| question_type | n |",
        "|---|---:|",
    ]
    for qtype, count in sorted(summary_stats["question_type_counts"].items()):
        lines.append(f"| {qtype} | {count} |")

    lines.extend(
        [
            "",
            "## 4. Retrieval Statistics",
            "",
            "| metric | value |",
            "|---|---:|",
            f"| avg retrieved_count | {summary_stats['avg_retrieved_count']:.2f} |",
            f"| avg raw_context_tokens | {summary_stats['avg_raw_context_tokens']:.2f} |",
            f"| avg a2_context_tokens | {summary_stats['avg_a2_context_tokens']:.2f} |",
            f"| avg A2 allowed | {summary_stats['avg_a2_allowed']:.2f} |",
            f"| avg A2 blocked | {summary_stats['avg_a2_blocked']:.2f} |",
            f"| avg A2 counterevidence | {summary_stats['avg_a2_counterevidence']:.2f} |",
            "",
            "### Retry Distribution",
            "",
            "| search_retry_count | n |",
            "|---:|---:|",
        ]
    )
    for retry_count, count in sorted(summary_stats["search_retry_counts"].items()):
        lines.append(f"| {retry_count} | {count} |")

    lines.extend(["", "## 5. Answer-Level Result", ""])
    if judge_summary:
        lines.extend(
            [
                "| system | question_type | n | accuracy | hallucination_rate | omission_rate |",
                "|---|---|---:|---:|---:|---:|",
            ]
        )
        for (system, qtype), counts in sorted(judge_summary.get("per_system", {}).items()):
            total = sum(counts.values())
            lines.append(
                f"| {system} | {qtype} | {total} | {pct(safe_rate(counts['correct'], total))} | "
                f"{pct(safe_rate(counts['hallucination'], total))} | {pct(safe_rate(counts['omission'], total))} |"
            )
    else:
        lines.append("Judge was not run.")

    lines.extend(["", "## 6. Paired Comparison", ""])
    if judge_summary:
        lines.extend(
            [
                "| question_type | raw correct / A2 correct | raw wrong / A2 correct | raw correct / A2 wrong | both wrong |",
                "|---|---:|---:|---:|---:|",
            ]
        )
        for qtype, counts in sorted(judge_summary.get("paired", {}).items()):
            lines.append(
                f"| {qtype} | {counts['raw_correct_a2_correct']} | {counts['raw_wrong_a2_correct']} | "
                f"{counts['raw_correct_a2_wrong']} | {counts['both_wrong']} |"
            )

    lines.extend(["", "## 7. Case Studies", ""])
    for title, wanted, limit in (
        ("A2 wins", "a2_win", 2),
        ("A2 losses", "a2_loss", 2),
        ("Both fail", "both_fail", 1),
    ):
        lines.extend(["", f"### {title}", ""])
        cases = sample_case_rows(rows, wanted, limit)
        if not cases:
            lines.append("No matching case in this run.")
            continue
        for row in cases:
            lines.extend(
                [
                    f"- question_id: {row.get('question_id')}",
                    f"  question_type: {row.get('question_type')}",
                    f"  question: {row.get('question')}",
                    f"  gold_answer: {row.get('gold_answer')}",
                    f"  raw_answer: {row.get('raw_answer')}",
                    f"  a2_answer: {row.get('a2_answer')}",
                    f"  raw_label: {(row.get('raw_judge') or {}).get('label')}",
                    f"  a2_label: {(row.get('a2_judge') or {}).get('label')}",
                    f"  search_response_hash: {row.get('search_response_hash')}",
                    "",
                ]
            )

    lines.extend(
        [
            "## 8. Interpretation",
            "",
            RESULT_STANCE,
            "",
            RESULT_STANCE_ZH,
            "",
            "## 9. Limitations",
            "",
            "- MemOS state may be dynamic.",
            "- Scale is still small.",
            "- Cloud retrieval behavior may change across runs.",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="MemOS Cloud controlled online single-search dual-context evaluation."
    )
    parser.add_argument("--data-path", default=str(DEFAULT_DATA_PATH))
    parser.add_argument("--env", default=str(EVAL_DIR / ".env"))
    parser.add_argument("--a2-root", default=str(DEFAULT_A2_ROOT))
    parser.add_argument("--memos-url", default=None)
    parser.add_argument("--memos-api-style", default="cloud", choices=["cloud", "product"])
    parser.add_argument("--max-users", type=int, default=3)
    parser.add_argument("--max-qa-total", type=int, default=100)
    parser.add_argument(
        "--question-types",
        default="Memory Conflict,Dynamic Update,Memory Boundary",
        help="Comma-separated question_type allowlist.",
    )
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--summary-output", default=str(DEFAULT_SUMMARY_OUTPUT))
    parser.add_argument("--model", default="deepseek-chat")
    parser.add_argument("--judge-model", default="deepseek-chat")
    parser.add_argument("--run-judge", action="store_true")
    parser.add_argument("--seed", type=int, default=20260523)
    parser.add_argument("--top-k", type=int, default=20)
    parser.add_argument("--pref-top-k", type=int, default=6)
    parser.add_argument("--batch-size", type=int, default=20)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--retry-wait", type=float, default=5.0)
    parser.add_argument("--empty-search-retries", type=int, default=2)
    parser.add_argument("--version", default=None)
    parser.add_argument("--report-output", default=None)
    parser.add_argument("--blocker-output", default=None)
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()
    random.seed(args.seed)
    load_environment(args.env)
    a2_api = load_a2(Path(args.a2_root))

    memos_url = unquote(args.memos_url) or (
        unquote(os.getenv("MEMOS_ONLINE_URL"))
        if args.memos_api_style == "cloud"
        else unquote(os.getenv("MEMOS_URL"))
    )
    if not memos_url:
        raise SystemExit("MemOS URL is not configured. Pass --memos-url or set MEMOS_ONLINE_URL/MEMOS_URL.")

    memos_key = unquote(os.getenv("MEMOS_KEY"))
    headers = {"Content-Type": "application/json"}
    if memos_key:
        headers["Authorization"] = memos_key

    client = make_client()
    allowed_types = {
        item.strip()
        for item in args.question_types.split(",")
        if item.strip()
    }
    run_version = args.version or f"a2_online_dual_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
    output_path = Path(args.output)
    summary_path = Path(args.summary_output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.parent.mkdir(parents=True, exist_ok=True)

    run_stats: dict[str, Any] = {
        "memos_api_style": args.memos_api_style,
        "users_seen": 0,
        "add_success": 0,
        "add_fail": 0,
        "search_success": 0,
        "search_fail": 0,
        "errors": [],
    }
    records: list[dict[str, Any]] = []
    per_user_target = (
        args.max_qa_total
        if args.max_users <= 1
        else max(1, (args.max_qa_total + args.max_users - 1) // args.max_users)
    )

    with output_path.open("w", encoding="utf-8") as out:
        for user_data in iter_jsonl(Path(args.data_path)):
            if run_stats["users_seen"] >= args.max_users or len(records) >= args.max_qa_total:
                break

            run_stats["users_seen"] += 1
            records_this_user = 0
            source_user_name = extract_user_name(user_data.get("persona_info", ""))
            user_id = f"{source_user_name}_{run_version}_{run_stats['users_seen']}"
            sessions = user_data.get("sessions", [])

            for session_idx, session in enumerate(sessions, start=1):
                if len(records) >= args.max_qa_total:
                    break
                if records_this_user >= per_user_target and run_stats["users_seen"] < args.max_users:
                    break

                session_id = f"{user_id}_session_{session_idx}"
                if session.get("dialogue"):
                    add_ok, add_duration_ms, add_retry_count, add_error = add_dialogue(
                        session["dialogue"],
                        user_id,
                        session_id,
                        memos_url,
                        headers,
                        args.timeout,
                        args.retries,
                        args.retry_wait,
                        args.batch_size,
                        args.memos_api_style,
                        a2_api,
                    )
                else:
                    add_ok, add_duration_ms, add_retry_count, add_error = True, 0.0, 0, None

                if add_ok:
                    run_stats["add_success"] += 1
                else:
                    run_stats["add_fail"] += 1
                    run_stats["errors"].append(f"add failed {session_id}: {add_error}")
                    continue

                for question_idx, qa in enumerate(session.get("questions") or [], start=1):
                    if len(records) >= args.max_qa_total:
                        break
                    if records_this_user >= per_user_target and run_stats["users_seen"] < args.max_users:
                        break
                    if allowed_types and qa.get("question_type") not in allowed_types:
                        continue

                    question = qa.get("question", "")
                    question_id = f"{user_id}_s{session_idx}_q{question_idx}"
                    try:
                        raw_search_response, retrieved_memories, search_duration_ms, search_retry_count = (
                            search_until_nonempty(
                                question,
                                user_id,
                                args.top_k,
                                args.pref_top_k,
                                memos_url,
                                headers,
                                args.timeout,
                                args.retries,
                                args.retry_wait,
                                args.empty_search_retries,
                                args.memos_api_style,
                                a2_api,
                            )
                        )
                        run_stats["search_success"] += 1
                    except Exception as exc:
                        run_stats["search_fail"] += 1
                        run_stats["errors"].append(f"search failed {question_id}: {exc}")
                        continue

                    search_response_hash = sha256_json(raw_search_response)
                    raw_context = build_raw_context(user_id, retrieved_memories)
                    _, a2_audit_log = a2_api["apply_a2_gate"](
                        query=question,
                        retrieved_memories=retrieved_memories,
                    )
                    a2_context = a2_api["build_a2_memos_context"](user_id, a2_audit_log)

                    raw_answer_start = time.time()
                    raw_answer = llm_text(
                        client,
                        args.model,
                        ANSWER_PROMPT.format(context=raw_context, question=question),
                        args.timeout,
                    )
                    raw_answer_duration_ms = (time.time() - raw_answer_start) * 1000

                    a2_answer_start = time.time()
                    a2_answer = llm_text(
                        client,
                        args.model,
                        ANSWER_PROMPT.format(context=a2_context, question=question),
                        args.timeout,
                    )
                    a2_answer_duration_ms = (time.time() - a2_answer_start) * 1000

                    record = {
                        "user_id": user_id,
                        "session_id": session_id,
                        "question_id": question_id,
                        "question_type": qa.get("question_type"),
                        "question": question,
                        "gold_answer": qa.get("answer"),
                        "memos_api_style": args.memos_api_style,
                        "search_response_hash": search_response_hash,
                        "raw_search_response_hash": search_response_hash,
                        "a2_search_response_hash": search_response_hash,
                        "search_retry_count": search_retry_count,
                        "retrieved_count": len(retrieved_memories),
                        "retrieved_memories": retrieved_memories,
                        "raw_context": raw_context,
                        "a2_context": a2_context,
                        "a2_audit_log": a2_audit_log,
                        "raw_answer": raw_answer,
                        "a2_answer": a2_answer,
                        "raw_context_tokens": approx_tokens(raw_context),
                        "a2_context_tokens": approx_tokens(a2_context),
                        "a2_allowed_count": len(a2_audit_log.get("allowed", [])),
                        "a2_blocked_count": len(a2_audit_log.get("blocked", [])),
                        "a2_counterevidence_count": len(a2_audit_log.get("counterevidence", [])),
                        "a2_answer_policy": a2_audit_log.get("answer_policy"),
                        "timings_ms": {
                            "add_dialogue": add_duration_ms,
                            "search": search_duration_ms,
                            "raw_answer": raw_answer_duration_ms,
                            "a2_answer": a2_answer_duration_ms,
                        },
                        "add_retry_count": add_retry_count,
                        "run_version": run_version,
                    }
                    out.write(json.dumps(record, ensure_ascii=False) + "\n")
                    out.flush()
                    records.append(record)
                    records_this_user += 1
                    print(f"records={len(records)} question_type={record['question_type']} retrieved={record['retrieved_count']}")

    judge_summary: dict[str, Any] | None = None
    judged_path: Path | None = None
    judge_summary_path: Path | None = None
    if args.run_judge and records:
        judged_path, judge_summary_path, judge_summary = judge_output_file(
            output_path,
            client,
            args.judge_model,
            args.timeout,
        )

    summary_stats = write_summary(summary_path, records, run_stats, judge_summary)

    if args.max_users == 1 and args.max_qa_total <= 20:
        blocker_path = Path(args.blocker_output) if args.blocker_output else output_path.with_name("a2_memos_online_dual_20_blocker.md")
        if not sanity_passed(summary_stats, run_stats, judge_summary):
            write_blocker(blocker_path, summary_stats, run_stats, judge_summary)

    if args.max_qa_total >= 100:
        report_path = (
            Path(args.report_output)
            if args.report_output
            else output_path.with_name("a2_memos_online_dual_100_report.md")
        )
        if judged_path is None:
            judged_path, _ = derive_judge_paths(output_path)
        write_report(report_path, output_path, judged_path, summary_stats, judge_summary, run_stats)

    print(f"records={len(records)}")
    print(f"output={output_path}")
    print(f"summary={summary_path}")
    if judged_path:
        print(f"judged={judged_path}")
    if judge_summary_path:
        print(f"judge_summary={judge_summary_path}")


if __name__ == "__main__":
    main()
