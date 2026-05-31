from __future__ import annotations

import argparse
import json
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


def load_jsonl(path: Path) -> list[dict]:
    records = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    return records


def pct(numerator: float, denominator: float) -> str:
    if denominator == 0:
        return "0.00%"
    return f"{(numerator / denominator) * 100:.2f}%"


def summarize_mode(mode: str, records: list[dict]) -> list[str]:
    by_type = defaultdict(list)
    for record in records:
        by_type[record["question_type"]].append(record)

    rows = []
    for question_type, items in sorted(by_type.items()):
        n = len(items)
        retrieved = sum(item["retrieved_count"] for item in items)
        allowed = sum(item["allowed_count"] for item in items)
        blocked = sum(item["blocked_count"] for item in items)
        counter = sum(item["counterevidence_count"] for item in items)
        insufficient = sum(1 for item in items if item.get("answer_policy") == "insufficient_memory")
        rows.append(
            "| {mode} | {question_type} | {n} | {avg_allowed:.2f} | {avg_blocked:.2f} | {avg_counter:.2f} | {admission} | {allowed_i} | {blocked_i} | {insufficient_rate} |".format(
                mode=mode,
                question_type=question_type,
                n=n,
                avg_allowed=mean(item["allowed_count"] for item in items),
                avg_blocked=mean(item["blocked_count"] for item in items),
                avg_counter=mean(item["counterevidence_count"] for item in items),
                admission=pct(allowed + counter, retrieved),
                allowed_i=sum(item["allowed_interference"] for item in items),
                blocked_i=sum(item["blocked_interference"] for item in items),
                insufficient_rate=pct(insufficient, n),
            )
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", default=str(DEFAULT_INPUTS["raw"]))
    parser.add_argument("--topk", default=str(DEFAULT_INPUTS["topk"]))
    parser.add_argument("--relevance-tuned", default=str(DEFAULT_INPUTS["relevance_tuned"]))
    parser.add_argument("--relevance-top8", default=str(DEFAULT_INPUTS["relevance_top8"]))
    parser.add_argument("--a2", default=str(DEFAULT_INPUTS["a2"]))
    parser.add_argument("--modes", default="raw,topk,relevance_tuned,relevance_top8,a2")
    parser.add_argument("--output", default=r"D:\幻觉\outputs\a2_minieval_mode_comparison.md")
    args = parser.parse_args()

    inputs = {
        "raw": Path(args.raw),
        "topk": Path(args.topk),
        "relevance_tuned": Path(args.relevance_tuned),
        "relevance_top8": Path(args.relevance_top8),
        "a2": Path(args.a2),
    }

    lines = [
        "# A2 Mini-Eval Mode Comparison",
        "",
        "| mode | question_type | n | avg_allowed | avg_blocked | avg_counterevidence | admission_rate | allowed_interference | blocked_interference | insufficient_rate |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    modes = [mode.strip() for mode in args.modes.split(",") if mode.strip()]
    for mode in modes:
        lines.extend(summarize_mode(mode, load_jsonl(inputs[mode])))

    lines.extend([
        "",
        "## Notes",
        "",
        "- `raw` admits all proxy top-20 retrieved memories.",
        "- `topk` admits only the proxy top-8 retrieved memories.",
        "- `relevance_tuned` uses only retrieval-proxy relevance thresholding, tuned to admit roughly the same number of memories as A2.",
        "- `relevance_top8` applies the relevance threshold and then caps the context at 8 memories.",
        "- `a2` uses the A2 admission controller and may emit counterevidence or insufficient-memory policies.",
        "- `memory_source=\"interference\"` is used only for diagnostics, not as an A2 inference feature.",
    ])

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"output={output}")


if __name__ == "__main__":
    main()
