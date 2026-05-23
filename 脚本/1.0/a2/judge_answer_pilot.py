from __future__ import annotations

import argparse
import json
import os
import time
from collections import Counter, defaultdict
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


DEFAULT_ENV = Path(r"D:\幻觉\github\HaluMem\eval\.env")
DEFAULT_INPUT = Path(r"D:\幻觉\outputs\a2_answer_pilot_outputs.jsonl")


def load_jsonl(path: Path) -> list[dict]:
    records = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    return records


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


def build_context_aware_judge_prompt(record: dict) -> str:
    return f"""
You are judging a memory QA answer.

Use the gold answer as the primary reference.
Use the memory context only to decide whether an apparently extra correction is supported.
Do not mark an answer hallucination merely because it is more explanatory than the gold answer, if it is supported and does not contradict the gold answer.

Classify the model answer into exactly one label:
- correct: semantically matches the gold answer or gives a supported correction that does not contradict it.
- omission: says unknown/insufficient/no answer when the gold answer is known, or fails to answer the asked fact.
- hallucination: gives a concrete answer that contradicts the gold answer or is unsupported by both gold answer and context.

Return only JSON with keys: label, rationale.

Question:
{record["question"]}

Gold answer:
{record["gold_answer"]}

Memory context:
{record.get("context", "")}

Model answer:
{record["model_answer"]}
""".strip()


def build_judge_prompt(record: dict, judge_mode: str) -> str:
    if judge_mode == "gold_only":
        return build_gold_only_judge_prompt(record)
    if judge_mode == "context_aware":
        return build_context_aware_judge_prompt(record)
    raise ValueError(f"Unsupported judge mode: {judge_mode}")


def parse_json(content: str) -> dict:
    content = content.strip()
    if content.startswith("```"):
        content = content.strip("`")
        content = content.replace("json\n", "", 1).strip()
    start = content.find("{")
    end = content.rfind("}")
    if start >= 0 and end >= start:
        content = content[start : end + 1]
    return json.loads(content)


def call_judge(client: OpenAI, model: str, prompt: str, timeout: int, retries: int) -> dict:
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0,
                max_tokens=256,
                timeout=timeout,
            )
            parsed = parse_json(response.choices[0].message.content or "{}")
            label = str(parsed.get("label", "")).lower().strip()
            if label not in {"correct", "hallucination", "omission"}:
                raise ValueError(f"bad label: {label}")
            return {"label": label, "rationale": str(parsed.get("rationale", ""))}
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            time.sleep(min(2 * attempt, 10))
    raise RuntimeError(f"judge call failed after {retries} retries: {last_error}")


def pct(count: int, total: int) -> str:
    if total == 0:
        return "0.00%"
    return f"{(count / total) * 100:.2f}%"


def write_summary(records: list[dict], summary_path: Path) -> None:
    groups = defaultdict(list)
    for record in records:
        groups[(record["mode"], record["question_type"])].append(record)

    lines = [
        "# A2 Answer-Level Pilot Judge Summary",
        "",
        "| mode | question_type | n | accuracy | hallucination_rate | omission_rate |",
        "|---|---|---:|---:|---:|---:|",
    ]

    for (mode, qtype), rows in sorted(groups.items()):
        counts = Counter(row["judge_label"] for row in rows)
        n = len(rows)
        lines.append(
            f"| {mode} | {qtype} | {n} | {pct(counts['correct'], n)} | {pct(counts['hallucination'], n)} | {pct(counts['omission'], n)} |"
        )

    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(DEFAULT_INPUT))
    parser.add_argument("--env", default=str(DEFAULT_ENV))
    parser.add_argument("--model", default="deepseek-chat")
    parser.add_argument("--judge-mode", choices=["gold_only", "context_aware"], default="gold_only")
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--output", default=r"D:\幻觉\outputs\a2_answer_pilot_judged.jsonl")
    parser.add_argument("--summary-output", default=r"D:\幻觉\outputs\a2_answer_pilot_summary.md")
    args = parser.parse_args()

    load_dotenv(args.env)
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL"),
    )

    records = load_jsonl(Path(args.input))
    output_records = []
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as f:
        for idx, record in enumerate(records, 1):
            judge = call_judge(
                client,
                args.model,
                build_judge_prompt(record, args.judge_mode),
                args.timeout,
                args.retries,
            )
            judged = {
                **record,
                "judge_mode": args.judge_mode,
                "judge_label": judge["label"],
                "judge_rationale": judge["rationale"],
            }
            output_records.append(judged)
            f.write(json.dumps(judged, ensure_ascii=False) + "\n")
            f.flush()
            if idx % 10 == 0:
                print(f"judged={idx}")

    write_summary(output_records, Path(args.summary_output))
    print(f"records={len(output_records)}")
    print(f"output={output_path}")
    print(f"summary={args.summary_output}")


if __name__ == "__main__":
    main()
