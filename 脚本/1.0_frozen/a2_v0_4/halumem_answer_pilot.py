from __future__ import annotations

import argparse
import json
import os
import time
from collections import defaultdict
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


DEFAULT_INPUTS = {
    "raw": Path(r"D:\幻觉\outputs\a2_minieval_raw.jsonl"),
    "topk": Path(r"D:\幻觉\outputs\a2_minieval_topk.jsonl"),
    "relevance_tuned": Path(r"D:\幻觉\outputs\a2_minieval_relevance_tuned.jsonl"),
    "relevance_top8": Path(r"D:\幻觉\outputs\a2_minieval_relevance_top8.jsonl"),
    "a2": Path(r"D:\幻觉\outputs\a2_minieval_a2.jsonl"),
}
DEFAULT_ENV = Path(r"D:\幻觉\github\HaluMem\eval\.env")


def load_jsonl(path: Path) -> list[dict]:
    records = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    return records


def parse_type_limits(value: str | None, default_limit: int) -> dict[str, int]:
    if not value:
        return {}
    limits: dict[str, int] = {}
    for part in value.split(","):
        if not part.strip():
            continue
        name, _, raw_limit = part.partition("=")
        if not raw_limit:
            raise ValueError(f"Bad --question-type-limits entry: {part}")
        limits[name.strip()] = int(raw_limit.strip())
    return limits


def sample_records(records: list[dict], limit_per_type: int, type_limits: dict[str, int]) -> list[dict]:
    counts = defaultdict(int)
    sampled = []
    for record in records:
        qtype = record["question_type"]
        limit = type_limits.get(qtype, limit_per_type)
        if limit <= 0:
            continue
        if counts[qtype] >= limit:
            continue
        counts[qtype] += 1
        sampled.append(record)
    return sampled


def build_generic_answer_prompt(record: dict) -> str:
    return f"""
You are a memory QA assistant.

Use only the provided memory context to answer the question.
If the context is insufficient, answer exactly: Unknown.
Keep the answer brief.

Context:
{record["context"]}

Question:
{record["question"]}

Answer:
""".strip()


def build_correction_aware_prompt(record: dict) -> str:
    return f"""
You are a memory QA assistant.

Use only the provided memory context.

If the memory context contradicts a false premise in the question, correct the premise and answer the corrected question.
If the context truly lacks the needed fact, answer exactly: Unknown.

Return one concise answer.

Context:
{record["context"]}

Question:
{record["question"]}

Answer:
""".strip()


def build_a2_labeled_prompt(record: dict) -> str:
    return f"""
You are a memory QA assistant.

Use only the provided memory context.

Rules:
1. ADMISSIBLE_MEMORY supports normal answering.
2. COUNTEREVIDENCE may contradict a false premise in the question.
3. Return exactly one of the following formats:
   - Yes. <supported fact>
   - No. Correction: <supported corrected fact>
   - Unknown.
4. If you can correct a false premise, use: No. Correction: <supported corrected fact>.
5. Do not output Unknown if you provide a correction.
6. Do not include unsupported dates, causes, or speculation.
7. Keep the answer to one sentence.

Context:
{record["context"]}

Question:
{record["question"]}

Answer:
""".strip()


def build_prompt(record: dict, prompt_policy: str) -> str:
    if prompt_policy == "generic":
        return build_generic_answer_prompt(record)
    if prompt_policy == "correction_aware":
        return build_correction_aware_prompt(record)
    if prompt_policy == "a2_labeled":
        if record.get("mode") == "a2":
            return build_a2_labeled_prompt(record)
        return build_correction_aware_prompt(record)
    raise ValueError(f"Unsupported prompt policy: {prompt_policy}")


def call_model(client: OpenAI, model: str, prompt: str, timeout: int, retries: int) -> str:
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                max_tokens=128,
                timeout=timeout,
            )
            return response.choices[0].message.content or ""
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            time.sleep(min(2 * attempt, 10))
    raise RuntimeError(f"model call failed after {retries} retries: {last_error}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", default=str(DEFAULT_INPUTS["raw"]))
    parser.add_argument("--topk", default=str(DEFAULT_INPUTS["topk"]))
    parser.add_argument("--relevance-tuned", default=str(DEFAULT_INPUTS["relevance_tuned"]))
    parser.add_argument("--relevance-top8", default=str(DEFAULT_INPUTS["relevance_top8"]))
    parser.add_argument("--a2", default=str(DEFAULT_INPUTS["a2"]))
    parser.add_argument("--env", default=str(DEFAULT_ENV))
    parser.add_argument("--model", default="deepseek-chat")
    parser.add_argument("--limit-per-type", type=int, default=10)
    parser.add_argument(
        "--question-type-limits",
        default=None,
        help="Comma-separated limits such as 'Memory Conflict=20,Dynamic Update=20,Memory Boundary=10'.",
    )
    parser.add_argument("--modes", default="raw,topk,relevance_tuned,relevance_top8,a2")
    parser.add_argument(
        "--prompt-policy",
        choices=["generic", "correction_aware", "a2_labeled"],
        default="generic",
    )
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--output", default=r"D:\幻觉\outputs\a2_answer_pilot_outputs.jsonl")
    args = parser.parse_args()

    load_dotenv(args.env)
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL"),
    )

    inputs = {
        "raw": Path(args.raw),
        "topk": Path(args.topk),
        "relevance_tuned": Path(args.relevance_tuned),
        "relevance_top8": Path(args.relevance_top8),
        "a2": Path(args.a2),
    }
    modes = [mode.strip() for mode in args.modes.split(",") if mode.strip()]
    type_limits = parse_type_limits(args.question_type_limits, args.limit_per_type)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    total = 0
    with output.open("w", encoding="utf-8") as f:
        for mode in modes:
            records = sample_records(load_jsonl(inputs[mode]), args.limit_per_type, type_limits)
            for record in records:
                prompt = build_prompt(record, args.prompt_policy)
                answer = call_model(client, args.model, prompt, args.timeout, args.retries)
                output_record = {
                    "prompt_policy": args.prompt_policy,
                    "mode": mode,
                    "question_type": record["question_type"],
                    "uuid": record.get("uuid"),
                    "session_id": record.get("session_id"),
                    "question_id": record.get("question_id"),
                    "question": record["question"],
                    "gold_answer": record.get("gold_answer"),
                    "context": record.get("context"),
                    "model_answer": answer,
                    "answer_policy": record.get("answer_policy"),
                    "audit_log": record.get("audit_log"),
                }
                f.write(json.dumps(output_record, ensure_ascii=False) + "\n")
                f.flush()
                total += 1
                if total % 10 == 0:
                    print(f"completed={total}")

    print(f"records={total}")
    print(f"output={output}")


if __name__ == "__main__":
    main()
