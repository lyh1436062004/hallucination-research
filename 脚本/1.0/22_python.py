M_retrieved = Retriever(q, Store)
M_admitted, trace = A2(q, M_retrieved)
y = LLM(q, ContextBuilder(M_admitted, trace))
