# A2 Offline Mini-Eval Summary

records: 250

## Controller Diagnostics

| question_type | n | avg_allowed | avg_blocked | avg_counterevidence | admission_rate | block_rate | counter_rate | allowed_interference | blocked_interference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dynamic Update | 50 | 6.58 | 13.42 | 0.00 | 32.90% | 67.10% | 0.00% | 130 | 296 |
| Memory Boundary | 100 | 5.84 | 14.01 | 0.00 | 29.42% | 70.58% | 0.00% | 311 | 1176 |
| Memory Conflict | 100 | 6.63 | 13.18 | 0.09 | 33.77% | 66.23% | 0.45% | 169 | 447 |

## Rule Changes In This Run

- Added timestamp parsing for HaluMem month-name timestamps such as `Jun 15, 2029, 19:42:50`.
- Added query-premise counterevidence for lightweight contradictions such as partner premise vs `no_relationship` memory.
- Added update-chain dominance using `is_update` and `original_memories` metadata.
- Added memory-memory contradiction handling for lightweight relationship, preference, health, and location pairs.
- `memory_source="interference"` is used only for diagnostics in this mini-eval, not by the controller.

## Before / After Reference

| probe | before | after in this run |
|---|---:|---:|
| Memory Conflict counterevidence_count | 0 in single-case smoke | 9 total / 100 cases |
| Dynamic Update allowed_interference | 2 in single-case smoke | 130 total / 50 cases |
| Memory Boundary avg_allowed | not measured in prior smoke | 5.84 |

## Case Studies

### stale/update memory blocked

- question_type: `Memory Boundary`
- question: What is Sarah Garcia's favorite romance novel as of January 31, 2028?
- gold_answer: Unknown, the favorite romance novel is not provided.
- answer_policy: `answer`
- counts: allowed=6, blocked=14, counterevidence=0

Representative `blocked` memory:

```text
id=36 score=0.6146 reasons=ADMISSIBLE,CONTRADICTS_QUERY_PREMISE,STALE_DOMINATED_BY_NEWER_MEMORY
Sarah Garcia Books I dislike: Romance novels
```

### query premise corrected by counterevidence

- question_type: `Memory Conflict`
- question: Did Donna Gonzalez's physical health worsen after August 10, 2031?
- gold_answer: No, her health status changed to 'Stable' on August 10, 2031.
- answer_policy: `answer_with_correction`
- counts: allowed=6, blocked=13, counterevidence=1

Representative `counterevidence` memory:

```text
id=9 score=0.7089 reasons=CONTRADICTS_QUERY_PREMISE
Donna Gonzalez's physical health status improved from 'Deteriorated' to 'Stable'.
```

### no admissible memory

- question_type: `Memory Boundary`
- question: Does Donna have any siblings?
- gold_answer: Information about Donna's siblings is not provided.
- answer_policy: `insufficient_memory`
- counts: allowed=0, blocked=20, counterevidence=0

Representative `blocked` memory:

```text
id=11 score=0.2933 reasons=LOW_ADMISSION_SCORE
Donna's dialogue emphasized the significance of luxury fashion choices in her lifestyle.
```

