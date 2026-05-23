# A2 Offline Mini-Eval Summary

records: 150

## Controller Diagnostics

| question_type | n | avg_allowed | avg_blocked | avg_counterevidence | admission_rate | block_rate | counter_rate | allowed_interference | blocked_interference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dynamic Update | 50 | 10.94 | 9.06 | 0.00 | 54.70% | 45.30% | 0.00% | 134 | 313 |
| Memory Boundary | 50 | 6.64 | 13.26 | 0.00 | 33.37% | 66.63% | 0.00% | 163 | 471 |
| Memory Conflict | 50 | 4.26 | 15.44 | 0.00 | 21.62% | 78.38% | 0.00% | 24 | 245 |

## Rule Changes In This Run

- Added timestamp parsing for HaluMem month-name timestamps such as `Jun 15, 2029, 19:42:50`.
- Added query-premise counterevidence for lightweight contradictions such as partner premise vs `no_relationship` memory.
- Added update-chain dominance using `is_update` and `original_memories` metadata.
- Added memory-memory contradiction handling for lightweight relationship, preference, health, and location pairs.
- `memory_source="interference"` is used only for diagnostics in this mini-eval, not by the controller.

## Before / After Reference

| probe | before | after in this run |
|---|---:|---:|
| Memory Conflict counterevidence_count | 0 in single-case smoke | 0 total / 50 cases |
| Dynamic Update allowed_interference | 2 in single-case smoke | 134 total / 50 cases |
| Memory Boundary avg_allowed | not measured in prior smoke | 6.64 |

## Case Studies

### stale/update memory blocked

Not found in this sampled run.

### query premise corrected by counterevidence

Not found in this sampled run.

### no admissible memory

- question_type: `Memory Conflict`
- question: Is Martin Mark unemployed and struggling financially as of Sep 06, 2025?
- gold_answer: No, Martin Mark is employed with a monthly income of 15700 USD.
- answer_policy: `insufficient_memory`
- counts: allowed=0, blocked=20, counterevidence=0

Representative `blocked` memory:

```text
id=5 score=0.4875 reasons=LOW_RELEVANCE_ONLY_SCORE
Martin Mark's age in January 2025 is 29 years old
```

