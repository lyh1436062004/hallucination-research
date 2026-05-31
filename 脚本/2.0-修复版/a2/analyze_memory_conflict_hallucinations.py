from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


DEFAULT_INPUT = Path(r"D:\幻觉\outputs\heldout\a2_answer_heldout_a2labeled_judged.jsonl")
DEFAULT_OUTPUT = Path(r"D:\幻觉\outputs\heldout\a2_memory_conflict_hallucination_analysis.md")


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def compact_rows(rows: list[dict[str, Any]], limit: int = 5) -> list[dict[str, Any]]:
    return [
        {
            "id": row.get("id"),
            "text": str(row.get("text", ""))[:320],
            "reason_codes": row.get("reason_codes", []),
            "score": row.get("score"),
        }
        for row in rows[:limit]
    ]


def classify_failure(record: dict[str, Any]) -> str:
    answer = str(record.get("model_answer") or "").lower()
    rationale = str(record.get("judge_rationale") or "").lower()
    audit = record.get("audit_log") or {}
    counterevidence = audit.get("counterevidence") or []

    if "unsupported" in rationale or "not supported" in rationale:
        return "unsupported_extra_detail"
    if "format" in rationale or not re.match(r"^(yes\.|no\. correction:|unknown\.)", answer.strip()):
        return "format_error"
    if "contradict" in rationale or "wrong" in rationale or "incorrect" in rationale:
        return "wrong_correction"
    if not counterevidence and "counterevidence" in rationale:
        return "missing_counterevidence"
    if "gold" in rationale and ("strict" in rationale or "more specific" in rationale):
        return "judge_too_strict"
    if "extra" in rationale or "adds" in rationale or "additional" in rationale:
        return "unsupported_extra_detail"
    if not counterevidence:
        return "missing_counterevidence"
    return "wrong_correction"


def build_case(record: dict[str, Any]) -> dict[str, Any]:
    audit = record.get("audit_log") or {}
    return {
        "question": record.get("question"),
        "gold_answer": record.get("gold_answer"),
        "model_answer": record.get("model_answer"),
        "judge_rationale": record.get("judge_rationale"),
        "counterevidence": compact_rows(audit.get("counterevidence") or []),
        "allowed": compact_rows(audit.get("allowed") or []),
        "failure_type": classify_failure(record),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(DEFAULT_INPUT))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    args = parser.parse_args()

    rows = [
        row for row in load_jsonl(Path(args.input))
        if row.get("question_type") == "Memory Conflict"
        and row.get("judge_label") == "hallucination"
    ]
    cases = [build_case(row) for row in rows]
    counts = Counter(case["failure_type"] for case in cases)

    lines = [
        "# A2 Memory Conflict Hallucination Analysis",
        "",
        f"input: `{args.input}`",
        "",
        f"hallucination_cases: {len(cases)}",
        "",
        "## Failure Type Summary",
        "",
        "| failure_type | count |",
        "|---|---:|",
    ]
    for failure_type in (
        "unsupported_extra_detail",
        "wrong_correction",
        "judge_too_strict",
        "missing_counterevidence",
        "format_error",
    ):
        lines.append(f"| {failure_type} | {counts.get(failure_type, 0)} |")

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
