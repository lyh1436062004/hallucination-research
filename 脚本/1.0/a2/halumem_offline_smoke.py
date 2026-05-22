from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .halumem_adapter import apply_a2_gate, build_a2_memos_context


DEFAULT_DATA = Path(r"D:\幻觉\github\HaluMem\data\HaluMem-Medium.jsonl")


def iter_users(data_path: Path):
    with data_path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def find_case(data_path: Path, question_type: str) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    for user in iter_users(data_path):
        for session in user.get("sessions", []):
            memories = session.get("memory_points") or []
            if not memories:
                continue
            for qa in session.get("questions", []) or []:
                if qa.get("question_type") == question_type:
                    return user, session, qa
    raise ValueError(f"No case found for question_type={question_type!r}")


def count_interference(rows: list[dict[str, Any]]) -> int:
    return sum(
        1
        for row in rows
        if row.get("metadata", {}).get("memory_source") == "interference"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=str(DEFAULT_DATA))
    parser.add_argument("--question-type", default="Memory Conflict")
    parser.add_argument("--context-preview-chars", type=int, default=1200)
    args = parser.parse_args()

    data_path = Path(args.data)
    user, session, qa = find_case(data_path, args.question_type)
    retrieved_memories = session.get("memory_points") or []

    _, audit = apply_a2_gate(qa["question"], retrieved_memories)
    context = build_a2_memos_context(user.get("uuid", "unknown_user"), audit)

    print("data_path=", data_path)
    print("uuid=", user.get("uuid"))
    print("question_type=", qa.get("question_type"))
    print("question=", qa.get("question"))
    print("gold_answer=", qa.get("answer"))
    print("retrieved_count=", len(retrieved_memories))
    print("answer_policy=", audit["answer_policy"])
    print("allowed_count=", len(audit["allowed"]))
    print("counterevidence_count=", len(audit["counterevidence"]))
    print("blocked_count=", len(audit["blocked"]))
    print("allowed_interference=", count_interference(audit["allowed"]))
    print("counterevidence_interference=", count_interference(audit["counterevidence"]))
    print("blocked_interference=", count_interference(audit["blocked"]))
    print("\n--- context preview ---")
    print(context[: args.context_preview_chars])


if __name__ == "__main__":
    main()
