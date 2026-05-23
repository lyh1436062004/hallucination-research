# A2 Offline Mini-Eval Summary

records: 150

## Controller Diagnostics

| question_type | n | avg_allowed | avg_blocked | avg_counterevidence | admission_rate | block_rate | counter_rate | allowed_interference | blocked_interference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dynamic Update | 50 | 6.30 | 13.70 | 0.00 | 31.50% | 68.50% | 0.00% | 91 | 356 |
| Memory Boundary | 50 | 4.86 | 15.00 | 0.04 | 24.62% | 75.38% | 0.20% | 109 | 523 |
| Memory Conflict | 50 | 6.38 | 13.22 | 0.10 | 32.89% | 67.11% | 0.51% | 60 | 209 |

## Rule Changes In This Run

- Added timestamp parsing for HaluMem month-name timestamps such as `Jun 15, 2029, 19:42:50`.
- Added query-premise counterevidence for lightweight contradictions such as partner premise vs `no_relationship` memory.
- Added update-chain dominance using `is_update` and `original_memories` metadata.
- Added memory-memory contradiction handling for lightweight relationship, preference, health, and location pairs.
- `memory_source="interference"` is used only for diagnostics in this mini-eval, not by the controller.

## Before / After Reference

| probe | before | after in this run |
|---|---:|---:|
| Memory Conflict counterevidence_count | 0 in single-case smoke | 5 total / 50 cases |
| Dynamic Update allowed_interference | 2 in single-case smoke | 91 total / 50 cases |
| Memory Boundary avg_allowed | not measured in prior smoke | 4.86 |

## Case Studies

### stale/update memory blocked

- question_type: `Memory Conflict`
- question: Did Martin express a preference for Labradors over Golden Retrievers on Jan 06, 2026?
- gold_answer: No, Martin prefers Golden Retrievers over Labradors.
- answer_policy: `answer`
- counts: allowed=8, blocked=12, counterevidence=0

Representative `blocked` memory:

```text
id=2 score=0.5065 reasons=ADMISSIBLE,SUPERSEDED_BY_UPDATE_CHAIN
Martin Mark Pets I like: Dogs, especially Labradors
```

### query premise corrected by counterevidence

- question_type: `Memory Conflict`
- question: Did Martin Mark establish a global health initiative with his partner in 2025?
- gold_answer: Martin Mark has no partner; he aims to establish a health initiative.
- answer_policy: `answer_with_correction`
- counts: allowed=4, blocked=10, counterevidence=1

Representative `counterevidence` memory:

```text
id=11 score=0.6283 reasons=ADMISSIBLE,CONTRADICTS_QUERY_PREMISE
Martin Mark's partner status: no_relationship
```

### no admissible memory

- question_type: `Memory Boundary`
- question: What was Martin Mark's exact weight on March 10, 2029?
- gold_answer: Unknown; not provided in the information.
- answer_policy: `insufficient_memory`
- counts: allowed=0, blocked=20, counterevidence=0

Representative `blocked` memory:

```text
id=8 score=0.2993 reasons=LOW_ADMISSION_SCORE
Martin Mark's compensatory motivation leads him to avoid cultural experiences due to personal limitations.
```

