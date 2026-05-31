from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


DEFAULT_INPUTS = {
    "generic": Path(r"D:\幻觉\outputs\a2_answer_pilot_v3_generic_judged.jsonl"),
    "correction_aware": Path(r"D:\幻觉\outputs\a2_answer_pilot_v3_correction_judged.jsonl"),
    "a2_labeled": Path(r"D:\幻觉\outputs\a2_answer_pilot_v3_a2labeled_judged.jsonl"),
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def pct(count: int, total: int) -> str:
    if total == 0:
        return "0.00%"
    return f"{(count / total) * 100:.2f}%"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--generic", default=str(DEFAULT_INPUTS["generic"]))
    parser.add_argument("--correction-aware", default=str(DEFAULT_INPUTS["correction_aware"]))
    parser.add_argument("--a2-labeled", default=str(DEFAULT_INPUTS["a2_labeled"]))
    parser.add_argument("--output", default=r"D:\幻觉\outputs\a2_prompt_policy_comparison.md")
    args = parser.parse_args()

    inputs = {
        "generic": Path(args.generic),
        "correction_aware": Path(args.correction_aware),
        "a2_labeled": Path(args.a2_labeled),
    }

    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for fallback_policy, path in inputs.items():
        for row in load_jsonl(path):
            policy = str(row.get("prompt_policy") or fallback_policy)
            groups[(policy, str(row["mode"]), str(row["question_type"]))].append(row)

    lines = [
        "# A2 Prompt Policy Comparison",
        "",
        "| prompt_policy | mode | question_type | n | accuracy | hallucination_rate | omission_rate |",
        "|---|---|---|---:|---:|---:|---:|",
    ]

    for (policy, mode, qtype), rows in sorted(groups.items()):
        counts = Counter(row.get("judge_label") for row in rows)
        n = len(rows)
        lines.append(
            f"| {policy} | {mode} | {qtype} | {n} | {pct(counts['correct'], n)} | {pct(counts['hallucination'], n)} | {pct(counts['omission'], n)} |"
        )

    lines.extend([
        "",
        "## Notes",
        "",
        "- `generic`: all modes use the old concise Unknown-oriented prompt.",
        "- `correction_aware`: all modes may correct false premises using their supplied context.",
        "- `a2_labeled`: A2 uses ADMISSIBLE_MEMORY / COUNTEREVIDENCE labels with a strict output format; non-A2 modes use correction-aware prompting.",
    ])

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"output={output}")


if __name__ == "__main__":
    main()
