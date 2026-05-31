# a2/context_builder.py

from __future__ import annotations

from .schemas import AdmissionAction, AdmissionBundle


def build_admitted_memory_context(bundle: AdmissionBundle) -> str:
    lines: list[str] = []

    if bundle.counterevidence:
        lines.append("### COUNTEREVIDENCE")
        lines.append(
            "The following memories may contradict a premise in the question. "
            "Use them to correct the premise when necessary."
        )
        for mem, dec in bundle.counterevidence:
            lines.append(
                f"[COUNTEREVIDENCE id={mem.id} time={mem.timestamp or 'unknown'} "
                f"score={dec.score} reasons={','.join(dec.reason_codes)}]\n{mem.text}"
            )

    if bundle.allowed:
        lines.append("### ADMISSIBLE_MEMORY")
        for mem, dec in bundle.allowed:
            lines.append(
                f"[ADMISSIBLE_MEMORY id={mem.id} time={mem.timestamp or 'unknown'} "
                f"score={dec.score} reasons={','.join(dec.reason_codes)}]\n{mem.text}"
            )

    if not bundle.allowed and not bundle.counterevidence:
        lines.append("### ADMISSIBLE_MEMORY")
        lines.append("No retrieved memory passed the admission controller.")

    return "\n\n".join(lines)


def build_answer_prompt(question: str, bundle: AdmissionBundle) -> str:
    context = build_admitted_memory_context(bundle)

    return f"""
You answer questions using only the admitted memories below.

Rules:
1. Use only ADMISSIBLE_MEMORY and COUNTEREVIDENCE.
2. Do not use blocked memories.
3. If no admitted memory is available, answer that the memory is insufficient.
4. If COUNTEREVIDENCE contradicts the question premise, correct the premise first.
5. Do not invent personal facts not supported by the admitted memories.

{context}

Question:
{question}

Answer:
""".strip()
