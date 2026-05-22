from a2.controller import RetrievedMemoryAdmissionController
from a2.context_builder import build_answer_prompt
from a2.schemas import MemoryItem

controller = RetrievedMemoryAdmissionController()

raw_retrieved = memory_backend.retrieve_memory(
    user_id=user_id,
    query=question,
    top_k=20,
)

memories = [
    MemoryItem(
        id=str(x.get("id", f"rank_{rank}")),
        text=x.get("text") or x.get("memory") or x.get("content", ""),
        rank=rank,
        retriever_score=x.get("score"),
        timestamp=x.get("timestamp") or x.get("created_at") or x.get("updated_at"),
        metadata=x,
    )
    for rank, x in enumerate(raw_retrieved)
]

bundle = controller.admit(question, memories)
prompt = build_answer_prompt(question, bundle)
answer = answer_llm(prompt)

log_admission_trace(user_id, question, bundle, answer)
