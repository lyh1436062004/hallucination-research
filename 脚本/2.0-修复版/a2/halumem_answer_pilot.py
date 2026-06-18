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


def build_unknown_only_prompt(record: dict) -> str:
    return f"""
You are a memory QA assistant.

Use only the provided memory context.

The admission controller found no sufficient admitted evidence.
Answer exactly:

Unknown.

Context:
{record["context"]}

Question:
{record["question"]}

Answer:
""".strip()


CONFLICT_CORRECTION_BODIES = {
    "v0": """Return exactly one of the following formats:

1. Yes. <supported fact>
2. No. Correction: <supported corrected fact>
3. Unknown.

Rules:
- If COUNTEREVIDENCE or admitted memory contradicts a false premise in the question, use format 2.
- Do not output Unknown if you provide a correction.
- Do not add unsupported dates, causes, motivations, or background.
- Keep the answer to one sentence.""",
    "v1": """Return exactly one of:
1. Yes. <supported fact>
2. No. <briefly state the premise is wrong; add a correction ONLY if the memory clearly supports a specific corrected value>
3. Unknown.

Rules:
- Reject a false premise even if you cannot supply the exact corrected value.
- Do NOT invent a specific corrected value that is not directly supported by the memory.
- Do not add unsupported dates, causes, motivations, or background.
- Keep the answer to one sentence.""",
    "v2": """Return exactly one of:
1. Yes. <supported fact>
2. No. Correction: <supported corrected fact>
3. No. The premise appears wrong, but the memory does not support a specific corrected value.
4. Unknown.

Rules:
- Use format 2 ONLY when the memory clearly supports a specific corrected value.
- If the premise is wrong but no specific corrected value is supported, use format 3.
- Do not add unsupported dates, causes, motivations, or background.
- Keep the answer to one sentence.""",
    "v3": """Return exactly one of:
1. Yes. <supported fact>
2. No. Correction: <supported corrected fact>   (ONLY if memory clearly supports a specific value)
3. No. The premise is wrong, but the exact value is not supported by the memory.
4. Unknown.

Rules:
- Reject a false premise when the memory contradicts it.
- NEVER invent a specific corrected value, date, cause, or background not directly in the memory.
- Prefer format 3 over guessing.
- Keep the answer to one sentence.""",
}


def build_conflict_correction_prompt(record: dict, variant: str = "v0") -> str:
    body = CONFLICT_CORRECTION_BODIES[variant]
    return f"""
You are a memory QA assistant.

Use only the provided memory context.

{body}

Context:
{record["context"]}

Question:
{record["question"]}

Answer:
""".strip()


NORMAL_QA_BODIES = {
    "du_normal_v1": """\
Answer the question directly using admitted evidence.
If the context lacks the needed fact, answer exactly:

Unknown.

Rules:
- Do not use the No. Correction format unless the question contains a false premise.
- Do not add unsupported dates, causes, motivations, or background.
- Keep the answer to one sentence.""",
    "du_normal_v2": """\
The memories may describe how an attribute changed over time, with different
timestamps. When the question asks about the latest/current state or how
something evolved:
- Synthesize across the relevant memories and report the most recent supported state.
- If a memory clearly supports the answer, do NOT answer Unknown merely because
  its date does not exactly match the date in the question.
- Use the memory whose content best matches the asked attribute.

Answer the question directly using admitted evidence.
If no memory supports the asked fact at all, answer exactly: Unknown.

Rules:
- Do not use the No. Correction format unless the question contains a false premise.
- Do not invent values, dates, causes, or background not present in the memories.
- Keep the answer to one sentence.""",
}


def build_normal_memory_qa_prompt(record: dict, variant: str = "du_normal_v1") -> str:
    body = NORMAL_QA_BODIES.get(variant, NORMAL_QA_BODIES["du_normal_v1"])
    return f"""
You are a memory QA assistant.

Use only the provided memory context.

{body}

Context:
{record["context"]}

Question:
{record["question"]}

Answer:
""".strip()


def is_yes_no_question(question: str) -> bool:
    return question.strip().lower().startswith((
        "did ", "does ", "do ", "is ", "are ", "was ", "were ",
        "has ", "have ", "can ", "could ", "would ", "should ",
    ))


def build_adaptive_a2_prompt(record: dict, variant: str = "v0", normal_qa_variant: str = "du_normal_v1") -> str:
    audit = record.get("audit_log") or {}
    question = record.get("question", "")
    answer_policy = record.get("answer_policy")
    has_counterevidence = bool(audit.get("counterevidence"))

    if answer_policy == "insufficient_memory":
        return build_unknown_only_prompt(record)

    if has_counterevidence or is_yes_no_question(question) or answer_policy == "answer_with_correction":
        return build_conflict_correction_prompt(record, variant)

    return build_normal_memory_qa_prompt(record, normal_qa_variant)


def build_prompt(record: dict, prompt_policy: str) -> str:
    if prompt_policy == "generic":
        return build_generic_answer_prompt(record)
    if prompt_policy == "correction_aware":
        return build_correction_aware_prompt(record)
    if prompt_policy == "a2_labeled":
        if record.get("mode") == "a2":
            return build_a2_labeled_prompt(record)
        return build_correction_aware_prompt(record)
    if prompt_policy == "adaptive_a2":
        if record.get("mode") == "a2":
            return build_adaptive_a2_prompt(record)
        return build_correction_aware_prompt(record)
    raise ValueError(f"Unsupported prompt policy: {prompt_policy}")


def input_path_for_mode(inputs_dir: Path, mode: str) -> Path:
    candidates = [
        inputs_dir / f"a2_minieval_{mode}_heldout.jsonl",
        inputs_dir / f"a2_minieval_{mode}_heldout2.jsonl",
        inputs_dir / f"a2_minieval_{mode}.jsonl",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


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
    parser.add_argument(
        "--inputs-dir",
        default=None,
        help="Directory containing a2_minieval_<mode>_heldout.jsonl files.",
    )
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
        choices=["generic", "correction_aware", "a2_labeled", "adaptive_a2"],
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

    if args.inputs_dir:
        inputs_dir = Path(args.inputs_dir)
        inputs = {
            "raw": input_path_for_mode(inputs_dir, "raw"),
            "topk": input_path_for_mode(inputs_dir, "topk"),
            "relevance_tuned": input_path_for_mode(inputs_dir, "relevance_tuned"),
            "relevance_top8": input_path_for_mode(inputs_dir, "relevance_top8"),
            "a2": input_path_for_mode(inputs_dir, "a2"),
        }
    else:
        inputs = {
            "raw": Path(args.raw),
            "topk": Path(args.topk),
            "relevance_tuned": Path(args.relevance_tuned),
            "relevance_top8": Path(args.relevance_top8),
            "a2": Path(args.a2),
        }
    modes = [mode.strip() for mode in args.modes.split(",") if mode.strip()]
    if args.inputs_dir:
        for mode in modes:
            if mode not in inputs:
                inputs[mode] = input_path_for_mode(Path(args.inputs_dir), mode)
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
                    "case_index_within_type": record.get("case_index_within_type"),
                    "split": record.get("split"),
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
