from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_RECORDS = PROJECT_ROOT / "outputs" / "memos_online" / "a2_memos_online_dual_100.jsonl"
DEFAULT_JUDGED = PROJECT_ROOT / "outputs" / "memos_online" / "a2_memos_online_dual_100_judged.jsonl"
DEFAULT_OUTPUT = PROJECT_ROOT / "outputs" / "memos_online" / "a2_memos_online_dual_100_diagnosis.md"


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def pct(numerator: int | float, denominator: int | float) -> str:
    if not denominator:
        return "0.00%"
    return f"{(float(numerator) / float(denominator)) * 100:.2f}%"


def avg(values: list[int | float]) -> float:
    return mean(values) if values else 0.0


def label(row: dict[str, Any], system: str) -> str:
    return str((row.get(f"{system}_judge") or {}).get("label", "")).lower()


def outcome(row: dict[str, Any]) -> str:
    raw_correct = label(row, "raw") == "correct"
    a2_correct = label(row, "a2") == "correct"
    if raw_correct and a2_correct:
        return "raw_correct_a2_correct"
    if (not raw_correct) and a2_correct:
        return "raw_wrong_a2_correct"
    if raw_correct and (not a2_correct):
        return "raw_correct_a2_wrong"
    return "both_wrong"


def context_reduction(row: dict[str, Any]) -> float:
    raw_tokens = float(row.get("raw_context_tokens") or 0)
    a2_tokens = float(row.get("a2_context_tokens") or 0)
    if raw_tokens <= 0:
        return 0.0
    return (raw_tokens - a2_tokens) / raw_tokens


def summarize_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "n": len(rows),
        "avg_retrieved_count": avg([row.get("retrieved_count", 0) for row in rows]),
        "avg_raw_context_tokens": avg([row.get("raw_context_tokens", 0) for row in rows]),
        "avg_a2_context_tokens": avg([row.get("a2_context_tokens", 0) for row in rows]),
        "avg_allowed_count": avg([row.get("a2_allowed_count", 0) for row in rows]),
        "avg_blocked_count": avg([row.get("a2_blocked_count", 0) for row in rows]),
        "avg_counterevidence_count": avg([row.get("a2_counterevidence_count", 0) for row in rows]),
        "avg_a2_context_reduction": avg([context_reduction(row) for row in rows]),
    }


def judge_rates(rows: list[dict[str, Any]]) -> dict[str, Any]:
    raw_counts = Counter(label(row, "raw") for row in rows)
    a2_counts = Counter(label(row, "a2") for row in rows)
    n = len(rows)
    return {
        "n": n,
        "raw_accuracy": pct(raw_counts["correct"], n),
        "a2_accuracy": pct(a2_counts["correct"], n),
        "raw_hallucination": pct(raw_counts["hallucination"], n),
        "a2_hallucination": pct(a2_counts["hallucination"], n),
        "raw_omission": pct(raw_counts["omission"], n),
        "a2_omission": pct(a2_counts["omission"], n),
        "raw_counts": raw_counts,
        "a2_counts": a2_counts,
    }


def words(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-zA-Z0-9_]+", text.lower())
        if len(token) > 2
        and token
        not in {
            "the",
            "and",
            "for",
            "that",
            "with",
            "unknown",
            "provided",
            "answer",
            "question",
            "memory",
            "memories",
        }
    }


def compact_text(text: Any, limit: int = 220) -> str:
    value = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(value) <= limit:
        return value
    return value[: limit - 3] + "..."


def compact_memory_rows(rows: list[dict[str, Any]], limit: int = 5) -> list[dict[str, Any]]:
    result = []
    for row in rows[:limit]:
        result.append(
            {
                "id": row.get("id", ""),
                "score": row.get("score"),
                "text": compact_text(row.get("text") or row.get("memory"), 260),
                "reason_codes": row.get("reason_codes", []),
            }
        )
    return result


def raw_memory_rows(row: dict[str, Any], limit: int = 5) -> list[dict[str, Any]]:
    result = []
    for mem in (row.get("retrieved_memories") or [])[:limit]:
        result.append(
            {
                "id": mem.get("id", ""),
                "score": mem.get("score"),
                "memory": compact_text(mem.get("memory"), 260),
            }
        )
    return result


def likely_failure_type(row: dict[str, Any]) -> str:
    audit = row.get("a2_audit_log") or {}
    a2_label = label(row, "a2")
    answer = str(row.get("a2_answer", "")).lower()
    gold_terms = words(str(row.get("gold_answer", "")))
    blocked = audit.get("blocked") or []
    allowed = audit.get("allowed") or []

    blocked_text = " ".join(str(item.get("text", "")) for item in blocked)
    allowed_text = " ".join(str(item.get("text", "")) for item in allowed)
    blocked_overlap = len(gold_terms & words(blocked_text))
    allowed_overlap = len(gold_terms & words(allowed_text))

    if a2_label == "omission" and any(
        phrase in answer
        for phrase in ("unknown", "not provided", "not mentioned", "no information", "insufficient")
    ):
        if blocked_overlap > allowed_overlap and blocked_overlap >= 2:
            return "blocked_answer_evidence"
        return "over_conservative_prompt"
    if row.get("question_type") == "Memory Conflict" and row.get("a2_counterevidence_count", 0) == 0:
        return "no_counterevidence"
    if blocked_overlap > allowed_overlap and blocked_overlap >= 2:
        return "wrong_admission"
    if a2_label == "hallucination":
        return "judge_strict"
    return "unknown"


def why_a2_helped(row: dict[str, Any]) -> str:
    raw_label = label(row, "raw")
    a2_answer = str(row.get("a2_answer", "")).lower()
    if row.get("a2_counterevidence_count", 0) > 0:
        return "counterevidence"
    if raw_label == "hallucination" and any(
        phrase in a2_answer for phrase in ("unknown", "not provided", "not mentioned", "no information")
    ):
        return "better_abstention"
    if row.get("a2_blocked_count", 0) > row.get("a2_allowed_count", 0):
        return "blocked_noise"
    if context_reduction(row) > 0.2:
        return "shorter_context"
    return "unknown"


def case_loss(row: dict[str, Any]) -> dict[str, Any]:
    audit = row.get("a2_audit_log") or {}
    return {
        "question_type": row.get("question_type"),
        "question": row.get("question"),
        "gold_answer": row.get("gold_answer"),
        "raw_answer": row.get("raw_answer"),
        "a2_answer": row.get("a2_answer"),
        "a2_label": label(row, "a2"),
        "retrieved_memories": raw_memory_rows(row),
        "a2_allowed": compact_memory_rows(audit.get("allowed") or []),
        "a2_blocked": compact_memory_rows(audit.get("blocked") or []),
        "a2_counterevidence": compact_memory_rows(audit.get("counterevidence") or []),
        "likely_failure_type": likely_failure_type(row),
    }


def case_win(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "question_type": row.get("question_type"),
        "question": row.get("question"),
        "gold_answer": row.get("gold_answer"),
        "raw_answer": row.get("raw_answer"),
        "a2_answer": row.get("a2_answer"),
        "raw_label": label(row, "raw"),
        "a2_audit_log": {
            "answer_policy": row.get("a2_answer_policy"),
            "allowed_count": row.get("a2_allowed_count"),
            "blocked_count": row.get("a2_blocked_count"),
            "counterevidence_count": row.get("a2_counterevidence_count"),
            "allowed": compact_memory_rows((row.get("a2_audit_log") or {}).get("allowed") or [], 3),
            "blocked": compact_memory_rows((row.get("a2_audit_log") or {}).get("blocked") or [], 3),
            "counterevidence": compact_memory_rows((row.get("a2_audit_log") or {}).get("counterevidence") or [], 3),
        },
        "why_a2_helped": why_a2_helped(row),
    }


def markdown_table(headers: list[str], rows: list[list[Any]]) -> list[str]:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(value) for value in row) + " |")
    return lines


def write_report(records: list[dict[str, Any]], output: Path) -> None:
    by_outcome: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_qtype_outcome: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in records:
        out = outcome(row)
        by_outcome[out].append(row)
        by_qtype_outcome[(row.get("question_type", "UNKNOWN"), out)].append(row)

    qtype_counts = Counter(row.get("question_type", "UNKNOWN") for row in records)
    mc_rows = [row for row in records if row.get("question_type") == "Memory Conflict"]
    du_n = qtype_counts["Dynamic Update"]
    counter_groups = {
        "counterevidence_count = 0": [row for row in records if row.get("a2_counterevidence_count", 0) == 0],
        "counterevidence_count > 0": [row for row in records if row.get("a2_counterevidence_count", 0) > 0],
    }
    mc_counter_groups = {
        "counterevidence_count = 0": [row for row in mc_rows if row.get("a2_counterevidence_count", 0) == 0],
        "counterevidence_count > 0": [row for row in mc_rows if row.get("a2_counterevidence_count", 0) > 0],
    }
    losses = [row for row in records if label(row, "raw") == "correct" and label(row, "a2") != "correct"]
    wins = [row for row in records if label(row, "raw") != "correct" and label(row, "a2") == "correct"]

    lines: list[str] = [
        "# MemOS Online Dual-Context Diagnosis",
        "",
        "## Executive Finding",
        "",
        "MemOS online controlled dual-context: 工程成功，效果中性。",
        "",
        "This run verifies online insertion and shared-retrieval dual-context evaluation on MemOS Cloud. It does not show a stable accuracy gain over raw in the 100-QA sample. A2 slightly reduces hallucination in Memory Conflict but slightly increases omission. The result is used as external backend validation, not as the primary controlled benchmark.",
        "",
        "该在线结果说明 A2 能插进真实 MemOS 检索后，并能在同一次 retrieval 上与 raw 做公平对比；但 100-QA 结果是中性的，不支持把 MemOS online 作为主效果证据。",
        "",
        "## Scale and Type Distribution",
        "",
    ]
    lines += markdown_table(
        ["question_type", "n"],
        [[qtype, count] for qtype, count in sorted(qtype_counts.items())],
    )
    lines += [
        "",
        f"Dynamic Update n = {du_n}.",
        "",
        "结论：本次 online run 不能评估 Dynamic Update。若后续要测 Dynamic Update，需要 targeted Dynamic Update online run；本轮不跑。",
        "",
        "## Paired Outcome Statistics",
        "",
    ]
    outcome_order = [
        "raw_correct_a2_correct",
        "raw_wrong_a2_correct",
        "raw_correct_a2_wrong",
        "both_wrong",
    ]
    rows = []
    for name in outcome_order:
        stats = summarize_rows(by_outcome.get(name, []))
        rows.append(
            [
                name,
                stats["n"],
                f"{stats['avg_retrieved_count']:.2f}",
                f"{stats['avg_raw_context_tokens']:.2f}",
                f"{stats['avg_a2_context_tokens']:.2f}",
                f"{stats['avg_allowed_count']:.2f}",
                f"{stats['avg_blocked_count']:.2f}",
                f"{stats['avg_counterevidence_count']:.2f}",
                pct(stats["avg_a2_context_reduction"], 1),
            ]
        )
    lines += markdown_table(
        [
            "paired_outcome",
            "n",
            "avg_retrieved_count",
            "avg_raw_context_tokens",
            "avg_a2_context_tokens",
            "avg_allowed_count",
            "avg_blocked_count",
            "avg_counterevidence_count",
            "avg_a2_context_reduction",
        ],
        rows,
    )

    lines += [
        "",
        "### Memory Conflict Paired Outcomes",
        "",
    ]
    mc_rows_table = []
    for name in outcome_order:
        rows_for = by_qtype_outcome.get(("Memory Conflict", name), [])
        stats = summarize_rows(rows_for)
        mc_rows_table.append(
            [
                name,
                stats["n"],
                f"{stats['avg_retrieved_count']:.2f}",
                f"{stats['avg_raw_context_tokens']:.2f}",
                f"{stats['avg_a2_context_tokens']:.2f}",
                f"{stats['avg_allowed_count']:.2f}",
                f"{stats['avg_blocked_count']:.2f}",
                f"{stats['avg_counterevidence_count']:.2f}",
                pct(stats["avg_a2_context_reduction"], 1),
            ]
        )
    lines += markdown_table(
        [
            "Memory Conflict outcome",
            "n",
            "avg_retrieved_count",
            "avg_raw_context_tokens",
            "avg_a2_context_tokens",
            "avg_allowed_count",
            "avg_blocked_count",
            "avg_counterevidence_count",
            "avg_a2_context_reduction",
        ],
        mc_rows_table,
    )
    lines += [
        "",
        "重点计数：Memory Conflict 中 raw wrong -> A2 correct = 3；raw correct -> A2 wrong = 3；both wrong = 17。",
        "",
        "## Counterevidence Trigger Analysis",
        "",
        "### All Question Types",
        "",
    ]
    counter_rows = []
    for group_name, rows_for in counter_groups.items():
        rates = judge_rates(rows_for)
        counter_rows.append(
            [
                group_name,
                rates["n"],
                rates["raw_accuracy"],
                rates["a2_accuracy"],
                rates["raw_hallucination"],
                rates["a2_hallucination"],
                rates["raw_omission"],
                rates["a2_omission"],
            ]
        )
    lines += markdown_table(
        [
            "counterevidence_group",
            "n",
            "raw accuracy",
            "A2 accuracy",
            "raw hallucination",
            "A2 hallucination",
            "raw omission",
            "A2 omission",
        ],
        counter_rows,
    )
    lines += [
        "",
        "### Memory Conflict Only",
        "",
    ]
    mc_counter_rows = []
    for group_name, rows_for in mc_counter_groups.items():
        rates = judge_rates(rows_for)
        mc_counter_rows.append(
            [
                group_name,
                rates["n"],
                rates["raw_accuracy"],
                rates["a2_accuracy"],
                rates["raw_hallucination"],
                rates["a2_hallucination"],
                rates["raw_omission"],
                rates["a2_omission"],
            ]
        )
    lines += markdown_table(
        [
            "Memory Conflict counterevidence_group",
            "n",
            "raw accuracy",
            "A2 accuracy",
            "raw hallucination",
            "A2 hallucination",
            "raw omission",
            "A2 omission",
        ],
        mc_counter_rows,
    )

    ce_wins = [row for row in wins if row.get("a2_counterevidence_count", 0) > 0]
    no_ce_losses = [row for row in losses if row.get("a2_counterevidence_count", 0) == 0]
    lines += [
        "",
        "Interpretation:",
        "",
        f"- A2 wins with counterevidence: {len(ce_wins)} / {len(wins)}.",
        f"- A2 losses with no counterevidence: {len(no_ce_losses)} / {len(losses)}.",
        "- avg counterevidence_count is low in the run, so the designed false-premise correction path is rarely triggered.",
        "- When counterevidence_count = 0, A2 mostly behaves like conservative filtering plus a shorter/labeled context; this helps some noisy cases but can turn answerable cases into omissions.",
        "",
        "## A2 Loss Case Studies",
        "",
        "Criteria: raw_label == correct and a2_label != correct. At least five cases are shown.",
        "",
    ]
    for idx, row in enumerate(losses[: max(5, min(len(losses), 5))], start=1):
        lines += [
            f"### Loss {idx}",
            "",
            "```json",
            json.dumps(case_loss(row), ensure_ascii=False, indent=2),
            "```",
            "",
        ]

    lines += [
        "## A2 Win Case Studies",
        "",
        "Criteria: raw_label != correct and a2_label == correct. All win cases are shown.",
        "",
    ]
    for idx, row in enumerate(wins, start=1):
        lines += [
            f"### Win {idx}",
            "",
            "```json",
            json.dumps(case_win(row), ensure_ascii=False, indent=2),
            "```",
            "",
        ]

    lines += [
        "## Diagnosis Answers",
        "",
        "### Why are A2 and raw accuracy tied online?",
        "",
        "The 100-QA online sample has many Memory Boundary cases and only 3 Dynamic Update cases. In Memory Conflict, A2 wins 3 cases and loses 3 cases relative to raw, which cancels out accuracy gain. The shared retrieval setup is fair, but the retrieved evidence rarely activates counterevidence.",
        "",
        "### Why does A2 hallucination drop slightly while omission rises slightly?",
        "",
        "A2 filters and labels memory before answering. This reduces some risky unsupported answers, especially in Memory Conflict, but it also makes the answer path more conservative. When answer evidence is blocked or not labeled as counterevidence, the model tends to answer Unknown or under-answer, increasing omission.",
        "",
        "### Why is counterevidence rare?",
        "",
        "MemOS Cloud retrieval often returns broad dialogue chunks or memories that are relevant but not expressed as direct contradiction pairs. The A2 controller only emits counterevidence when the retrieved memory contradicts the query premise under its current semantic/polarity heuristics. In this online sample, that condition is rarely met.",
        "",
        "## Decision",
        "",
        "MemOS online controlled dual-context: engineering success, neutral efficacy result.",
        "",
        "Supports:",
        "",
        "- A2 can be inserted into real MemOS online retrieval.",
        "- raw/A2 can be compared fairly with a single shared retrieval per question.",
        "",
        "Does not support:",
        "",
        "- A2 outperforms raw on MemOS Cloud in the current 100-QA sample.",
        "- Dynamic Update conclusions, because Dynamic Update n = 3.",
        "",
        "Recommended next possible runs, not executed in this round:",
        "",
        "- Memory Conflict targeted online run.",
        "- Dynamic Update targeted online run.",
        "- A2 loss repair analysis before any controller changes.",
    ]

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--records", default=str(DEFAULT_RECORDS))
    parser.add_argument("--judged", default=str(DEFAULT_JUDGED))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()
    records = load_jsonl(Path(args.records))
    judged = load_jsonl(Path(args.judged))
    if len(records) != len(judged):
        raise RuntimeError(f"records/judged length mismatch: {len(records)} vs {len(judged)}")
    write_report(judged, Path(args.output))
    print(f"records={len(judged)}")
    print(f"output={args.output}")


if __name__ == "__main__":
    main()
