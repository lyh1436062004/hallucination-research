from __future__ import annotations

from typing import Any

from .controller import RetrievedMemoryAdmissionController
from .schemas import AdmissionBundle, MemoryItem


TEXT_KEYS = ("memory", "memory_content", "text", "content")
SCORE_KEYS = ("score", "similarity", "retriever_score")
TIME_KEYS = ("timestamp", "created_at", "updated_at", "date")


def normalize_halumem_memory(raw: Any, rank: int) -> MemoryItem:
    if isinstance(raw, str):
        return MemoryItem(id=f"rank_{rank}", text=raw, rank=rank, metadata={"raw": raw})

    if not isinstance(raw, dict):
        return MemoryItem(
            id=f"rank_{rank}",
            text=str(raw),
            rank=rank,
            metadata={"raw": raw},
        )

    text = next((raw.get(key) for key in TEXT_KEYS if raw.get(key)), "")
    score = next((raw.get(key) for key in SCORE_KEYS if raw.get(key) is not None), None)
    timestamp = next((raw.get(key) for key in TIME_KEYS if raw.get(key)), None)

    return MemoryItem(
        id=str(raw.get("id") or raw.get("index") or f"rank_{rank}"),
        text=str(text),
        rank=rank,
        retriever_score=score,
        timestamp=timestamp,
        metadata=raw,
    )


def serialize_admission_bundle(bundle: AdmissionBundle) -> dict[str, Any]:
    def rows(items):
        return [
            {
                "id": mem.id,
                "text": mem.text,
                "action": dec.action.value,
                "score": dec.score,
                "reason_codes": dec.reason_codes,
                "explanation": dec.explanation,
                "features": dec.feature_values,
                "metadata": mem.metadata,
            }
            for mem, dec in items
        ]

    return {
        "question": bundle.question,
        "answer_policy": bundle.answer_policy,
        "allowed": rows(bundle.allowed),
        "counterevidence": rows(bundle.counterevidence),
        "blocked": rows(bundle.blocked),
    }


def apply_a2_gate(
    query: str,
    retrieved_memories: list[Any],
    controller: RetrievedMemoryAdmissionController | None = None,
) -> tuple[list[str], dict[str, Any]]:
    controller = controller or RetrievedMemoryAdmissionController()
    memories = [
        normalize_halumem_memory(raw, rank)
        for rank, raw in enumerate(retrieved_memories)
    ]
    bundle = controller.admit(query, memories)
    gated_memories = [
        mem.text
        for mem, _ in [*bundle.counterevidence, *bundle.allowed]
    ]
    return gated_memories, serialize_admission_bundle(bundle)


def build_a2_memos_context(user_id: str, audit_log: dict[str, Any]) -> str:
    lines = [f"Memories for user {user_id}:"]

    if audit_log.get("counterevidence"):
        lines.append("")
        lines.append("### COUNTEREVIDENCE")
        lines.append(
            "The following memories may contradict a premise in the question. "
            "Use them to correct the premise when necessary."
        )
        for row in audit_log["counterevidence"]:
            reasons = ",".join(row.get("reason_codes", []))
            lines.append(
                f"[COUNTEREVIDENCE id={row['id']} score={row['score']} "
                f"reasons={reasons}]\n{row['text']}"
            )

    if audit_log.get("allowed"):
        lines.append("")
        lines.append("### ADMISSIBLE_MEMORY")
        for row in audit_log["allowed"]:
            reasons = ",".join(row.get("reason_codes", []))
            lines.append(
                f"[ADMISSIBLE_MEMORY id={row['id']} score={row['score']} "
                f"reasons={reasons}]\n{row['text']}"
            )

    if not audit_log.get("allowed") and not audit_log.get("counterevidence"):
        lines.append("")
        lines.append("### ADMISSIBLE_MEMORY")
        lines.append("No retrieved memory passed the admission controller.")

    return "\n\n".join(lines)
