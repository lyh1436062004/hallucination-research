# A2-v0.4 Methodology

Date: 2026-05-23

## 1. Problem Formulation

A2-v0.4 targets memory-based QA after retrieval has already happened.

The problem is not to build a new memory store, train a new retriever, or maximize raw recall. The problem is to decide how retrieved memories should be admitted into the answer context, how counterevidence should be exposed, and which answer policy should be used for the question.

The v0.4 scope is strongest for:

```text
Memory Conflict / false-premise correction
```

Dynamic Update is retained as a secondary, partially successful setting and a failure-analysis target for V1.

## 2. A2 Boundary

Let:

```text
S = memory store
R = retriever
q = question
M = retrieved memories
C = A2 admission controller
A = admission decisions and audit trace
E = evidence package
p = answer policy
y = final answer
```

The v0.4 pipeline is:

```text
M = R(q, S)
A = C(q, M)
E = BuildEvidencePackage(M, A)
p = SelectAnswerPolicy(q, A)
y = LLM(q, E, p)
```

The boundary is explicit:

```text
S and R are frozen.
Only C, E, and p are introduced by A2.
```

Therefore, A2-v0.4 is a post-retrieval evidence admission and context-policy controller. It is inserted after retrieval and before context construction / answer generation.

In HaluMem-style evaluation, the insertion point is:

```text
search_memory() returns retrieved memories
  -> A2 admission/controller
  -> TEMPLATE_MEMOS / evidence package construction
  -> answer generation
```

## 3. Retrieved-Memory Admission

The admission controller `C(q, M)` assigns each retrieved memory one of:

```text
ALLOW
BLOCK
COUNTEREVIDENCE
```

The controller separates:

- relevance,
- reliability-like consistency checks,
- admissibility for the current question.

It logs reason codes and feature values for each memory. These logs are used for diagnosis and reporting, not as hidden gold supervision.

Important v0.4 behaviors:

- retain memories that are admissible for the question;
- block memories that are low relevance, stale, superseded, contradicted, or over budget;
- preserve answer-bearing slot values where a newer dominance candidate lacks an equally specific answer value;
- emit counterevidence when a relevant memory contradicts a false premise in the question.

The controller is not an answer generator. It builds an auditable decision layer over retrieved memories.

## 4. Evidence Package Construction

`BuildEvidencePackage(M, A)` converts admission decisions into a structured context.

The package includes:

```text
COUNTEREVIDENCE
ADMISSIBLE_MEMORY
```

Counterevidence is placed explicitly because false-premise questions require the answer model to correct the premise rather than omit the answer.

A simplified evidence package has the shape:

```text
Memories for user <user_id>:

### COUNTEREVIDENCE
[COUNTEREVIDENCE id=... score=... reasons=...]
...

### ADMISSIBLE_MEMORY
[ADMISSIBLE_MEMORY id=... score=... reasons=...]
...
```

This package is intentionally more than top-k filtering. It exposes why a memory is available and whether it should be treated as ordinary support or premise-correcting evidence.

## 5. Adaptive Answer Policy

`SelectAnswerPolicy(q, A)` chooses the answer prompt behavior after seeing the audit trace.

The v0.4 adaptive policy is:

```text
if answer_policy == insufficient_memory:
    unknown_only
elif has_counterevidence or yes_no_question or answer_policy == answer_with_correction:
    conflict_correction
else:
    normal_memory_qa
```

### unknown_only

Used when the controller found no sufficient admitted evidence.

Output requirement:

```text
Unknown.
```

### conflict_correction

Used for false-premise or yes/no conflict cases.

Allowed formats:

```text
Yes. <supported fact>
No. Correction: <supported corrected fact>
Unknown.
```

The policy forbids unsupported dates, causes, motivations, or background.

### normal_memory_qa

Used for ordinary factual QA and Dynamic Update-style questions when no false-premise routing is required.

The answer should directly use admitted evidence, or return:

```text
Unknown.
```

It avoids forcing `No. Correction` onto non-conflict questions.

## 6. Logging and Audit Trace

Every A2 record stores:

- the original question,
- retrieved memory count,
- allowed / blocked / counterevidence counts,
- answer policy,
- context,
- audit log.

Each audit row contains:

- memory id,
- memory text,
- action,
- score,
- reason codes,
- explanation,
- feature values,
- original metadata.

This audit trace supports:

- failure analysis,
- reason-code distribution,
- hallucination case analysis,
- reproducible held-out reporting.

## 7. Why Memory Store and Retriever Remain Frozen

A2-v0.4 freezes `S` and `R` for methodological clarity.

If the memory store or retriever changes, improvements could come from better retrieval rather than better post-retrieval usage control. Freezing them isolates the contribution of:

```text
C = admission controller
E = evidence package
p = adaptive answer policy
```

This also makes the method portable across backends. A2 only requires a retrieved-memory list with text, score/rank, optional timestamp, and metadata.

## 8. Difference from Top-K and Relevance-Only Filtering

Top-k filtering:

```text
keeps the first k retrieved memories
```

Relevance-only filtering:

```text
keeps memories above a retrieval-score threshold, optionally capped by budget
```

A2 differs because it:

- reasons about admissibility, not only rank or score;
- distinguishes counterevidence from normal evidence;
- blocks stale, superseded, contradicted, or low-admission memories;
- exposes audit reason codes;
- selects an answer policy based on the evidence package.

A2 can reduce admitted interference while preserving enough evidence for the targeted false-premise / Memory Conflict task.

## 9. External Backend Note: MemOS Cloud

A2 is backend-decoupled.

The controller itself does not depend on HaluMem internals or MemOS internals. It consumes normalized retrieved memories and produces an evidence package.

MemOS Cloud smoke was used only to validate that this online pipeline can run:

```text
retrieval -> evidence package -> answer generation
```

The Cloud smoke confirms feasibility of the dual-context path:

```text
same retrieval
  -> raw_context / raw_answer
  -> a2_context / a2_answer
```

It does not replace the held-out offline retrieval proxy as the formal experiment. The smoke accuracy is a pipeline sanity check, not a main efficacy result.
