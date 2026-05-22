retrieved = memory_backend.retrieve_memory(user_id=user_id, query=question, top_k=20)
answer = answer_llm(question, retrieved)
