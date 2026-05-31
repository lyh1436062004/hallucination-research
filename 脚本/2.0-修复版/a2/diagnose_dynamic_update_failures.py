from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


DEFAULT_A2 = Path(r"D:\幻觉\outputs\a2_minieval_a2.jsonl")
DEFAULT_TOPK = Path(r"D:\幻觉\outputs\a2_minieval_topk.jsonl")
DEFAULT_RELEVANCE_TUNED = Path(r"D:\幻觉\outputs\a2_minieval_relevance_tuned.jsonl")
STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "am", "be", "been",
    "what", "who", "when", "where", "why", "how", "which", "of", "to",
    "for", "in", "on", "at", "with", "and", "or", "as", "by", "from",
    "not", "provided", "unknown",
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def case_key(row: dict[str, Any]) -> tuple[Any, Any, Any]:
    return (row.get("uuid"), row.get("session_id"), row.get("question_id"))


def tokenize(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-zA-Z0-9_]+", str(text).lower())
        if token not in STOPWORDS and len(token) >= 2
    }


def coverage(gold_answer: str, context: str) -> float:
    gold_tokens = tokenize(gold_answer)
    context_tokens = tokenize(context)
    if not gold_tokens:
        return 0.0
    return len(gold_tokens & context_tokens) / max(1, len(gold_tokens))


def row_gold_overlap(gold_answer: str, text: str) -> float:
    gold_tokens = tokenize(gold_answer)
    text_tokens = tokenize(text)
    if not gold_tokens:
        return 0.0
    return len(gold_tokens & text_tokens) / max(1, len(gold_tokens))


def compact_memory(row: dict[str, Any], gold_answer: str) -> dict[str, Any]:
    initial_reasons = list(row.get("reason_codes", []))
    compact = {
        "text": str(row.get("text", ""))[:500],
        "reason_codes": initial_reasons,
        "initial_reason_codes": initial_reasons,
        "score": row.get("score"),
        "gold_overlap": round(row_gold_overlap(gold_answer, str(row.get("text", ""))), 3),
    }
    if row.get("action") == "block":
        terminal_reasons = [
            reason for reason in initial_reasons
            if reason != "ADMISSIBLE"
        ]
        if not terminal_reasons:
            terminal_reasons = ["NO_TERMINAL_BLOCK_REASON"]
        compact["terminal_block_reasons"] = terminal_reasons
    return compact


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--a2", default=str(DEFAULT_A2))
    parser.add_argument("--topk", default=str(DEFAULT_TOPK))
    parser.add_argument("--relevance-tuned", default=str(DEFAULT_RELEVANCE_TUNED))
    parser.add_argument("--comparator", default=None)
    parser.add_argument("--comparator-name", default="relevance_tuned")
    parser.add_argument("--low-threshold", type=float, default=0.5)
    parser.add_argument("--gold-like-threshold", type=float, default=0.25)
    parser.add_argument("--output", default=r"D:\幻觉\outputs\a2_dynamic_update_failure_analysis.md")
    args = parser.parse_args()

    a2_rows = [row for row in load_jsonl(Path(args.a2)) if row.get("question_type") == "Dynamic Update"]
    topk_by_key = {case_key(row): row for row in load_jsonl(Path(args.topk))}
    comparator_path = Path(args.comparator) if args.comparator else Path(args.relevance_tuned)
    comparator_by_key = {case_key(row): row for row in load_jsonl(comparator_path)}

    cases: list[dict[str, Any]] = []
    reason_counts: Counter[str] = Counter()

    for row in a2_rows:
        key = case_key(row)
        topk = topk_by_key.get(key)
        comparator = comparator_by_key.get(key)
        if not topk or not comparator:
            continue

        gold = str(row.get("gold_answer") or "")
        a2_cov = coverage(gold, str(row.get("context") or ""))
        topk_cov = coverage(gold, str(topk.get("context") or ""))
        comparator_cov = coverage(gold, str(comparator.get("context") or ""))

        if not (a2_cov < args.low_threshold and (topk_cov >= args.low_threshold or comparator_cov >= args.low_threshold)):
            continue

        gold_tokens = tokenize(gold)
        context_tokens = tokenize(str(row.get("context") or ""))
        missing = sorted(gold_tokens - context_tokens)
        blocked_gold_like = []
        for blocked in (row.get("audit_log") or {}).get("blocked", []):
            overlap = row_gold_overlap(gold, str(blocked.get("text", "")))
            if overlap < args.gold_like_threshold:
                continue
            compact = compact_memory(blocked, gold)
            blocked_gold_like.append(compact)
            for reason in compact["terminal_block_reasons"]:
                reason_counts[reason] += 1

        cases.append({
            "question": row.get("question"),
            "gold_answer": gold,
            "a2_gold_coverage": round(a2_cov, 3),
            "topk_gold_coverage": round(topk_cov, 3),
            f"{args.comparator_name}_gold_coverage": round(comparator_cov, 3),
            "missing_gold_tokens": missing,
            "allowed": [
                compact_memory(allowed, gold)
                for allowed in (row.get("audit_log") or {}).get("allowed", [])[:5]
            ],
            "blocked_gold_like_memories": blocked_gold_like[:8],
        })

    lines = [
        "# A2 Dynamic Update Failure Analysis",
        "",
        f"Selection rule: Dynamic Update cases where A2 gold coverage is below threshold while topk or {args.comparator_name} coverage is not.",
        "",
        f"selected_cases: {len(cases)}",
        "",
        "## Blocked Gold-Like Terminal Block Reason Distribution",
        "",
        "| terminal_block_reason | count among blocked_gold_like_memories |",
        "|---|---:|",
    ]
    for reason, count in reason_counts.most_common():
        lines.append(f"| {reason} | {count} |")

    lines.extend(["", "## Cases", ""])
    for idx, case in enumerate(cases, 1):
        lines.extend([
            f"### Case {idx}",
            "",
            "```json",
            json.dumps(case, ensure_ascii=False, indent=2),
            "```",
            "",
        ])

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"cases={len(cases)}")
    print(f"output={output}")


if __name__ == "__main__":
    main()
