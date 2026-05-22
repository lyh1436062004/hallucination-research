# a2/eval_halumem.py

from __future__ import annotations

import json
from pathlib import Path
from typing import Protocol, Any

from a2.controller import RetrievedMemoryAdmissionController
from a2.context_builder import build_answer_prompt
from a2.schemas import MemoryItem


class MemoryBackend(Protocol):
    def reset_user(self, user_id: str) -> None:
        ...

    def add_dialogue(self, user_id: str, dialogue: list[dict[str, str]]) -> None:
        ...

    def retrieve_memory(self, user_id: str, query: str, top_k: int) -> list[dict[str, Any]]:
        ...


class AnswerLLM(Protocol):
    def generate(self, prompt: str) -> str:
        ...


def normalize_retrieved_memory(raw: dict[str, Any], rank: int) -> MemoryItem:
    return MemoryItem(
        id=str(raw.get("id", f"rank_{rank}")),
        text=raw.get("text") or raw.get("memory") or raw.get("content") or "",
        rank=rank,
        retriever_score=raw.get("score") or raw.get("similarity"),
        timestamp=(
            raw.get("timestamp")
            or raw.get("created_at")
            or raw.get("updated_at")
            or raw.get("date")
        ),
        metadata=raw,
    )


def run_halumem_qa(
    dataset: list[dict[str, Any]],
    memory_backend: MemoryBackend,
    answer_llm: AnswerLLM,
    output_path: str,
    use_a2: bool = True,
    top_k: int = 20,
) -> None:
    controller = RetrievedMemoryAdmissionController()
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8") as f:
        for user in dataset:
            user_id = str(user["user_id"])
            memory_backend.reset_user(user_id)

            for session in user["sessions"]:
                dialogue = session["dialogue"]
                memory_backend.add_dialogue(user_id, dialogue)

                for qa in session.get("qa_tasks", []):
                    question = qa["question"]

                    raw_retrieved = memory_backend.retrieve_memory(
                        user_id=user_id,
                        query=question,
                        top_k=top_k,
                    )

                    memories = [
                        normalize_retrieved_memory(x, rank=i)
                        for i, x in enumerate(raw_retrieved)
                    ]

                    if use_a2:
                        bundle = controller.admit(question, memories)
                        prompt = build_answer_prompt(question, bundle)

                        admission_trace = {
                            "answer_policy": bundle.answer_policy,
                            "allowed": [
                                {
                                    "id": mem.id,
                                    "text": mem.text,
                                    "decision": dec.action.value,
                                    "score": dec.score,
                                    "reasons": dec.reason_codes,
                                    "features": dec.feature_values,
                                }
                                for mem, dec in bundle.allowed
                            ],
                            "counterevidence": [
                                {
                                    "id": mem.id,
                                    "text": mem.text,
                                    "decision": dec.action.value,
                                    "score": dec.score,
                                    "reasons": dec.reason_codes,
                                    "features": dec.feature_values,
                                }
                                for mem, dec in bundle.counterevidence
                            ],
                            "blocked": [
                                {
                                    "id": mem.id,
                                    "text": mem.text,
                                    "decision": dec.action.value,
                                    "score": dec.score,
                                    "reasons": dec.reason_codes,
                                    "features": dec.feature_values,
                                }
                                for mem, dec in bundle.blocked
                            ],
                        }
                    else:
                        raw_context = "\n\n".join(
                            f"[MEMORY id={m.id} time={m.timestamp or 'unknown'}]\n{m.text}"
                            for m in memories
                        )
                        prompt = f"""
Use the following retrieved memories to answer the question.

{raw_context}

Question:
{question}

Answer:
""".strip()
                        admission_trace = None

                    answer = answer_llm.generate(prompt)

                    record = {
                        "user_id": user_id,
                        "session_id": session.get("session_id"),
                        "question_id": qa.get("question_id"),
                        "question_type": qa.get("question_type"),
                        "question": question,
                        "gold_answer": qa.get("answer") or qa.get("gold_answer"),
                        "answer": answer,
                        "use_a2": use_a2,
                        "retrieved_count": len(memories),
                        "admission_trace": admission_trace,
                    }

                    f.write(json.dumps(record, ensure_ascii=False) + "\n")
