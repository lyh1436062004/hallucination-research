from __future__ import annotations

import argparse
import json
import os
import random
import time
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_INPUT = PROJECT_ROOT / "outputs" / "heldout2" / "a2_minieval_a2_heldout2.jsonl"
DEFAULT_OUTPUT = PROJECT_ROOT / "outputs" / "ablation" / "a2_component_ablation_outputs.jsonl"
DEFAULT_ENV = PROJECT_ROOT / "github" / "HaluMem" / "eval" / ".env"

VARIANT_CONFIGS = {
    "full_a2": {
        "label": "A2 full",
        "admission": True,
        "labels": True,
        "counterevidence": True,
        "counterevidence_label": True,
        "adaptive_policy": True,
    },
    "filtering_only": {
        "label": "A2 filtering-only",
        "admission": True,
        "labels": False,
        "counterevidence": False,
        "counterevidence_label": False,
        "adaptive_policy": False,
    },
    "no_labels": {
        "label": "A2 no-labels",
        "admission": True,
        "labels": False,
        "counterevidence": True,
        "counterevidence_label": False,
        "adaptive_policy": "partial",
    },
    "no_counterevidence_label": {
        "label": "A2 no-counterevidence-label",
        "admission": True,
        "labels": "partial",
        "counterevidence": True,
        "counterevidence_label": False,
        "adaptive_policy": True,
    },
    "no_adaptive_policy": {
        "label": "A2 no-adaptive-policy",
        "admission": True,
        "labels": True,
        "counterevidence": True,
        "counterevidence_label": True,
        "adaptive_policy": False,
    },
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def select_records(records: list[dict[str, Any]], question_type: str, limit: int) -> list[dict[str, Any]]:
    selected = [row for row in records if row.get("question_type") == question_type]
    return selected[:limit]


def admission_rows(audit_log: dict[str, Any], key: str) -> list[dict[str, Any]]:
    rows = audit_log.get(key) or []
    return [row for row in rows if isinstance(row, dict)]


def format_plain_memory(row: dict[str, Any]) -> str:
    return f"[MEMORY id={row.get('id', '')}]\n{row.get('text', '')}"


def format_admissible(row: dict[str, Any]) -> str:
    reasons = ",".join(row.get("reason_codes", []))
    return (
        f"[ADMISSIBLE_MEMORY id={row.get('id', '')} score={row.get('score', '')} "
        f"reasons={reasons}]\n{row.get('text', '')}"
    )


def format_counterevidence(row: dict[str, Any]) -> str:
    reasons = ",".join(row.get("reason_codes", []))
    return (
        f"[COUNTEREVIDENCE id={row.get('id', '')} score={row.get('score', '')} "
        f"reasons={reasons}]\n{row.get('text', '')}"
    )


def build_filtering_only_context(record: dict[str, Any]) -> str:
    audit = record.get("audit_log") or {}
    rows = admission_rows(audit, "allowed")
    lines = ["Memories:"]
    if rows:
        lines.extend(format_plain_memory(row) for row in rows)
    else:
        lines.append("No admitted memories.")
    return "\n\n".join(lines)


def build_no_labels_context(record: dict[str, Any]) -> str:
    audit = record.get("audit_log") or {}
    rows = admission_rows(audit, "counterevidence") + admission_rows(audit, "allowed")
    lines = ["Memories:"]
    if rows:
        lines.extend(format_plain_memory(row) for row in rows)
    else:
        lines.append("No admitted memories.")
    return "\n\n".join(lines)


def build_no_counterevidence_label_context(record: dict[str, Any]) -> str:
    audit = record.get("audit_log") or {}
    rows = admission_rows(audit, "counterevidence") + admission_rows(audit, "allowed")
    lines = [f"Memories for user {record.get('uuid', 'unknown_user')}:", "", "### ADMISSIBLE_MEMORY"]
    if rows:
        lines.extend(format_admissible(row) for row in rows)
    else:
        lines.append("No admitted memories.")
    return "\n\n".join(lines)


def build_full_a2_context(record: dict[str, Any]) -> str:
    return str(record.get("context", ""))


def build_context(record: dict[str, Any], variant: str) -> str:
    if variant == "filtering_only":
        return build_filtering_only_context(record)
    if variant == "no_labels":
        return build_no_labels_context(record)
    if variant == "no_counterevidence_label":
        return build_no_counterevidence_label_context(record)
    if variant in {"full_a2", "no_adaptive_policy"}:
        return build_full_a2_context(record)
    raise ValueError(f"Unsupported variant: {variant}")


def filtering_only_prompt(context: str, question: str) -> str:
    return f"""
Use only the provided memory context.
Answer the question directly.
If the context lacks the needed fact, answer exactly: Unknown.
Keep the answer to one sentence.
Do not add unsupported dates, causes, motivations, or background.

Context:
{context}

Question:
{question}

Answer:
""".strip()


def no_labels_prompt(context: str, question: str) -> str:
    return f"""
Use only the provided memory context.

If the memory context contradicts a false premise in the question, correct the premise and answer the corrected question.
If the context truly lacks the needed fact, answer exactly: Unknown.

Return one concise answer.
Do not add unsupported dates, causes, motivations, or background.

Context:
{context}

Question:
{question}

Answer:
""".strip()


def no_counterevidence_label_prompt(context: str, question: str) -> str:
    return f"""
You are a memory QA assistant.

Use only the provided memory context.

Return exactly one of the following formats:

1. Yes. <supported fact>
2. No. Correction: <supported corrected fact>
3. Unknown.

Rules:
- If admitted memory contradicts a false premise in the question, use format 2.
- Do not output Unknown if you provide a correction.
- Do not add unsupported dates, causes, motivations, or background.
- Keep the answer to one sentence.

Context:
{context}

Question:
{question}

Answer:
""".strip()


def full_a2_prompt(context: str, question: str, answer_policy: str | None, has_counterevidence: bool) -> str:
    if answer_policy == "insufficient_memory":
        return f"""
You are a memory QA assistant.

Use only the provided memory context.

The admission controller found no sufficient admitted evidence.
Answer exactly:

Unknown.

Context:
{context}

Question:
{question}

Answer:
""".strip()

    if has_counterevidence or answer_policy == "answer_with_correction" or is_yes_no_question(question):
        return f"""
You are a memory QA assistant.

Use only the provided memory context.

Return exactly one of the following formats:

1. Yes. <supported fact>
2. No. Correction: <supported corrected fact>
3. Unknown.

Rules:
- If COUNTEREVIDENCE or admitted memory contradicts a false premise in the question, use format 2.
- Do not output Unknown if you provide a correction.
- Do not add unsupported dates, causes, motivations, or background.
- Keep the answer to one sentence.

Context:
{context}

Question:
{question}

Answer:
""".strip()

    return f"""
You are a memory QA assistant.

Use only the provided memory context.

Answer the question directly using admitted evidence.
If the context lacks the needed fact, answer exactly:

Unknown.

Rules:
- Do not use the No. Correction format unless the question contains a false premise.
- Do not add unsupported dates, causes, motivations, or background.
- Keep the answer to one sentence.

Context:
{context}

Question:
{question}

Answer:
""".strip()


def no_adaptive_policy_prompt(context: str, question: str) -> str:
    return f"""
You are a memory QA assistant.

Use only the provided memory context.

If the memory context contradicts a false premise in the question, correct the premise and answer the corrected question.
If the context truly lacks the needed fact, answer exactly: Unknown.

Return one concise answer.

Context:
{context}

Question:
{question}

Answer:
""".strip()


def is_yes_no_question(question: str) -> bool:
    return question.strip().lower().startswith(
        (
            "did ",
            "does ",
            "do ",
            "is ",
            "are ",
            "was ",
            "were ",
            "has ",
            "have ",
            "can ",
            "could ",
            "would ",
            "should ",
        )
    )


def build_prompt(record: dict[str, Any], variant: str, context: str) -> str:
    question = str(record.get("question", ""))
    audit = record.get("audit_log") or {}
    has_counterevidence = bool(audit.get("counterevidence"))
    answer_policy = record.get("answer_policy")

    if variant == "filtering_only":
        return filtering_only_prompt(context, question)
    if variant == "no_labels":
        return no_labels_prompt(context, question)
    if variant == "no_counterevidence_label":
        return no_counterevidence_label_prompt(context, question)
    if variant == "full_a2":
        return full_a2_prompt(context, question, answer_policy, has_counterevidence)
    if variant == "no_adaptive_policy":
        return no_adaptive_policy_prompt(context, question)
    raise ValueError(f"Unsupported variant: {variant}")


def call_model(client: OpenAI, model: str, prompt: str, timeout: int, retries: int) -> str:
    last_error: Exception | None = None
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


def run_ablation(args: argparse.Namespace) -> None:
    load_dotenv(args.env)
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL"),
    )

    random.seed(args.seed)
    variants = [v.strip() for v in args.variants.split(",") if v.strip()]
    for variant in variants:
        if variant not in VARIANT_CONFIGS:
            raise ValueError(f"Unsupported variant: {variant}")

    records = select_records(load_jsonl(Path(args.input)), args.question_type, args.limit)
    if len(records) < args.limit:
        raise RuntimeError(f"Only found {len(records)} records for {args.question_type}; required {args.limit}.")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    total = 0
    with output.open("w", encoding="utf-8") as f:
        for variant in variants:
            for source in records:
                context = build_context(source, variant)
                prompt = build_prompt(source, variant, context)
                answer = call_model(client, args.model, prompt, args.timeout, args.retries)
                config = dict(VARIANT_CONFIGS[variant])
                output_record = {
                    "variant": variant,
                    "mode": variant,
                    "variant_label": config["label"],
                    "question_type": source.get("question_type"),
                    "uuid": source.get("uuid"),
                    "session_id": source.get("session_id"),
                    "question_id": source.get("question_id"),
                    "case_index_within_type": source.get("case_index_within_type"),
                    "split": source.get("split"),
                    "question": source.get("question"),
                    "gold_answer": source.get("gold_answer"),
                    "context": context,
                    "model_answer": answer,
                    "answer_policy": source.get("answer_policy"),
                    "audit_log": source.get("audit_log"),
                    "ablation_config": {
                        "admission": config["admission"],
                        "labels": config["labels"],
                        "counterevidence": config["counterevidence"],
                        "counterevidence_label": config["counterevidence_label"],
                        "adaptive_policy": config["adaptive_policy"],
                    },
                    "source_mode": source.get("mode"),
                    "model": args.model,
                    "seed": args.seed,
                }
                f.write(json.dumps(output_record, ensure_ascii=False) + "\n")
                f.flush()
                total += 1
                if total % 10 == 0:
                    print(f"completed={total}")

    print(f"records={total}")
    print(f"output={output}")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(DEFAULT_INPUT))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    parser.add_argument(
        "--variants",
        default="filtering_only,no_labels,no_counterevidence_label",
        help="Comma-separated variants.",
    )
    parser.add_argument("--question-type", default="Memory Conflict")
    parser.add_argument("--limit", type=int, default=60)
    parser.add_argument("--model", default="deepseek-chat")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--env", default=str(DEFAULT_ENV))
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--retries", type=int, default=3)
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()
    run_ablation(args)


if __name__ == "__main__":
    main()
