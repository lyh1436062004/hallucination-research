from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean


DEFAULT_INPUTS = {
    "raw": Path(r"D:\幻觉\outputs\a2_minieval_raw.jsonl"),
    "topk": Path(r"D:\幻觉\outputs\a2_minieval_topk.jsonl"),
    "relevance_tuned": Path(r"D:\幻觉\outputs\a2_minieval_relevance_tuned.jsonl"),
    "relevance_top8": Path(r"D:\幻觉\outputs\a2_minieval_relevance_top8.jsonl"),
    "a2": Path(r"D:\幻觉\outputs\a2_minieval_a2.jsonl"),
}
STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "am", "be", "been",
    "what", "who", "when", "where", "why", "how", "which", "of", "to",
    "for", "in", "on", "at", "with", "and", "or", "as", "by", "from",
    "not", "provided", "unknown",
}


def tokenize(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-zA-Z0-9_]+", str(text).lower())
        if token not in STOPWORDS and len(token) >= 2
    }


def token_count(text: str) -> int:
    return len(re.findall(r"[a-zA-Z0-9_]+", str(text).lower()))


def load_jsonl(path: Path) -> list[dict]:
    records = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    return records


def is_unknown_answer(answer: str) -> bool:
    text = str(answer).lower()
    return any(
        phrase in text
        for phrase in (
            "unknown",
            "not provided",
            "not mentioned",
            "not specified",
            "insufficient",
            "no information",
        )
    )


def coverage(record: dict) -> float:
    gold_tokens = tokenize(record.get("gold_answer", ""))
    context_tokens = tokenize(record.get("context", ""))
    if not gold_tokens:
        return 0.0
    return len(gold_tokens & context_tokens) / max(1, len(gold_tokens))


def pct(numerator: float, denominator: float) -> str:
    if denominator == 0:
        return "0.00%"
    return f"{(numerator / denominator) * 100:.2f}%"


def summarize_mode(mode: str, records: list[dict], low_threshold: float) -> list[str]:
    by_type = defaultdict(list)
    for record in records:
        enriched = dict(record)
        enriched["_gold_coverage"] = coverage(record)
        enriched["_context_tokens"] = token_count(record.get("context", ""))
        enriched["_unknown_answer"] = is_unknown_answer(record.get("gold_answer", ""))
        by_type[record["question_type"]].append(enriched)

    lines = []
    for question_type, items in sorted(by_type.items()):
        n = len(items)
        insufficient = sum(1 for item in items if item.get("answer_policy") == "insufficient_memory")
        low_coverage = sum(1 for item in items if item["_gold_coverage"] < low_threshold)
        known = [item for item in items if not item["_unknown_answer"]]
        unknown = [item for item in items if item["_unknown_answer"]]
        known_abstain = sum(1 for item in known if item.get("answer_policy") == "insufficient_memory")
        unknown_abstain = sum(1 for item in unknown if item.get("answer_policy") == "insufficient_memory")

        lines.append(
            "| {mode} | {question_type} | {n} | {avg_cov:.3f} | {low_rate} | {avg_tokens:.1f} | {insufficient_rate} | {known_abstain_rate} | {unknown_abstain_rate} |".format(
                mode=mode,
                question_type=question_type,
                n=n,
                avg_cov=mean(item["_gold_coverage"] for item in items),
                low_rate=pct(low_coverage, n),
                avg_tokens=mean(item["_context_tokens"] for item in items),
                insufficient_rate=pct(insufficient, n),
                known_abstain_rate=pct(known_abstain, len(known)),
                unknown_abstain_rate=pct(unknown_abstain, len(unknown)),
            )
        )
    return lines


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", default=str(DEFAULT_INPUTS["raw"]))
    parser.add_argument("--topk", default=str(DEFAULT_INPUTS["topk"]))
    parser.add_argument("--relevance-tuned", default=str(DEFAULT_INPUTS["relevance_tuned"]))
    parser.add_argument("--relevance-top8", default=str(DEFAULT_INPUTS["relevance_top8"]))
    parser.add_argument("--a2", default=str(DEFAULT_INPUTS["a2"]))
    parser.add_argument("--modes", default="raw,topk,relevance_tuned,relevance_top8,a2")
    parser.add_argument("--low-threshold", type=float, default=0.5)
    parser.add_argument("--output", default=r"D:\幻觉\outputs\a2_gold_coverage_comparison.md")
    args = parser.parse_args()

    inputs = {
        "raw": Path(args.raw),
        "topk": Path(args.topk),
        "relevance_tuned": Path(args.relevance_tuned),
        "relevance_top8": Path(args.relevance_top8),
        "a2": Path(args.a2),
    }

    lines = [
        "# A2 Gold-Answer Coverage Diagnostics",
        "",
        "Gold answers are used only for offline diagnostics, not by the A2 controller.",
        "",
        "| mode | question_type | n | avg_gold_coverage | low_coverage_rate | avg_context_tokens | insufficient_rate | known_answer_abstain_rate | unknown_answer_abstain_rate |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]

    modes = [mode.strip() for mode in args.modes.split(",") if mode.strip()]
    for mode in modes:
        lines.extend(summarize_mode(mode, load_jsonl(inputs[mode]), args.low_threshold))

    lines.extend([
        "",
        "## Metric Definitions",
        "",
        "- `gold_answer_token_coverage = |tokens(gold_answer) ∩ tokens(context)| / |tokens(gold_answer)|`.",
        "- `low_coverage_rate` uses threshold `< 0.5` by default.",
        "- `known_answer_abstain_rate` is insufficient-memory rate on non-unknown gold answers.",
        "- `unknown_answer_abstain_rate` is insufficient-memory rate on unknown/not-provided gold answers.",
    ])

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"output={output}")


if __name__ == "__main__":
    main()
