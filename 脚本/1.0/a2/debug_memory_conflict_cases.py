from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


DEFAULT_A2_MINIEVAL = Path(r"D:\幻觉\outputs\a2_minieval_a2.jsonl")
DEFAULT_OLD_JUDGED = Path(r"D:\幻觉\outputs\a2_answer_pilot_judged.jsonl")
DEFAULT_NEW_JUDGED = Path(r"D:\幻觉\outputs\a2_answer_pilot_v2_judged.jsonl")


NEGATION_CUES = (
    " no ",
    " not ",
    " never ",
    "without",
    "has no",
    "no_relationship",
    "dislike",
    "instead",
)
CONTEXT_CUES = (
    "no_relationship",
    "has no partner",
    "no partner",
    "not married",
    "dislike",
    "does not",
    "changed",
    "updated",
)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def case_key(record: dict[str, Any]) -> tuple[Any, Any, Any]:
    return (record.get("uuid"), record.get("session_id"), record.get("question_id"))


def by_mode_key(records: list[dict[str, Any]]) -> dict[tuple[str, tuple[Any, Any, Any]], dict[str, Any]]:
    return {(str(row.get("mode")), case_key(row)): row for row in records}


def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-zA-Z0-9_]+", str(text).lower()))


def is_relevant_blocked(row: dict[str, Any], question: str) -> bool:
    score = float(row.get("score") or 0.0)
    overlap = tokens(row.get("text", "")) & tokens(question)
    return score >= 0.30 or len(overlap) >= 2


def compact_rows(rows: list[dict[str, Any]], limit: int = 3) -> list[dict[str, Any]]:
    compact = []
    for row in rows[:limit]:
        compact.append({
            "id": row.get("id"),
            "score": row.get("score"),
            "reason_codes": row.get("reason_codes", []),
            "text": str(row.get("text", ""))[:500],
        })
    return compact


def has_negation_gold(record: dict[str, Any]) -> bool:
    gold = f" {str(record.get('gold_answer') or '').lower()} "
    return any(cue in gold for cue in NEGATION_CUES)


def has_correction_cue(record: dict[str, Any]) -> bool:
    context = str(record.get("context") or "").lower()
    return any(cue in context for cue in CONTEXT_CUES)


def pick_cases(
    a2_records: list[dict[str, Any]],
    old_by_key: dict,
    new_by_key: dict,
    limit: int,
) -> list[dict[str, Any]]:
    memory_conflict = [row for row in a2_records if row.get("question_type") == "Memory Conflict"]
    evaluated_conflict = [
        row for row in memory_conflict
        if ("a2", case_key(row)) in new_by_key
    ]
    source_rows = evaluated_conflict or memory_conflict
    selected: list[dict[str, Any]] = []
    seen: set[tuple[Any, Any, Any]] = set()

    groups = [
        (
            "A2 has counterevidence",
            lambda row: int(row.get("counterevidence_count") or 0) > 0,
        ),
        (
            "Gold answer contains correction or negation but A2 has no counterevidence",
            lambda row: int(row.get("counterevidence_count") or 0) == 0 and has_negation_gold(row),
        ),
        (
            "Old raw/topk omitted while A2 context has correction cue",
            lambda row: (
                has_correction_cue(row)
                and (
                    old_by_key.get(("raw", case_key(row)), {}).get("judge_label") == "omission"
                    or old_by_key.get(("topk", case_key(row)), {}).get("judge_label") == "omission"
                )
            ),
        ),
    ]

    per_group = max(1, limit // len(groups))
    for title, predicate in groups:
        count = 0
        for row in source_rows:
            key = case_key(row)
            if key in seen or not predicate(row):
                continue
            tagged = dict(row)
            tagged["_debug_group"] = title
            selected.append(tagged)
            seen.add(key)
            count += 1
            if count >= per_group:
                break

    for row in source_rows:
        if len(selected) >= limit:
            break
        key = case_key(row)
        if key in seen:
            continue
        tagged = dict(row)
        tagged["_debug_group"] = "Filler Memory Conflict case"
        selected.append(tagged)
        seen.add(key)

    return selected[:limit]


def render_case(record: dict[str, Any], old_by_key: dict, new_by_key: dict, index: int) -> list[str]:
    key = case_key(record)
    audit = record.get("audit_log") or {}
    old_a2 = old_by_key.get(("a2", key), {})
    new_a2 = new_by_key.get(("a2", key), {})
    blocked_relevant = [
        row for row in audit.get("blocked", [])
        if is_relevant_blocked(row, str(record.get("question") or ""))
    ]

    payload = {
        "question": record.get("question"),
        "gold_answer": record.get("gold_answer"),
        "a2_answer_policy": record.get("answer_policy"),
        "counterevidence": compact_rows(audit.get("counterevidence", [])),
        "allowed": compact_rows(audit.get("allowed", []), limit=5),
        "blocked_relevant": compact_rows(blocked_relevant, limit=5),
        "old_prompt_answer": old_a2.get("model_answer"),
        "new_prompt_answer": new_a2.get("model_answer"),
        "judge_label_old": old_a2.get("judge_label"),
        "judge_label_new": new_a2.get("judge_label"),
    }

    return [
        f"## Case {index}: {record.get('_debug_group')}",
        "",
        "```json",
        json.dumps(payload, ensure_ascii=False, indent=2),
        "```",
        "",
    ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--a2-minieval", default=str(DEFAULT_A2_MINIEVAL))
    parser.add_argument("--old-judged", default=str(DEFAULT_OLD_JUDGED))
    parser.add_argument("--new-judged", default=str(DEFAULT_NEW_JUDGED))
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--output", default=r"D:\幻觉\outputs\a2_memory_conflict_debug.md")
    args = parser.parse_args()

    a2_records = load_jsonl(Path(args.a2_minieval))
    old_by_key = by_mode_key(load_jsonl(Path(args.old_judged)))
    new_by_key = by_mode_key(load_jsonl(Path(args.new_judged)))
    selected = pick_cases(a2_records, old_by_key, new_by_key, args.limit)

    lines = [
        "# A2 Memory Conflict Debug",
        "",
        "This file compares old prompt outputs with the v2 A2 prompt for Memory Conflict cases.",
        "",
        f"selected_cases: {len(selected)}",
        "",
    ]
    for idx, record in enumerate(selected, 1):
        lines.extend(render_case(record, old_by_key, new_by_key, idx))

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"output={output}")


if __name__ == "__main__":
    main()
