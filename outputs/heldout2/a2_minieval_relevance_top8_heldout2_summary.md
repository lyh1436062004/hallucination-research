# A2 Offline Mini-Eval Summary

records: 250

## Controller Diagnostics

| question_type | n | avg_allowed | avg_blocked | avg_counterevidence | admission_rate | block_rate | counter_rate | allowed_interference | blocked_interference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dynamic Update | 50 | 8.00 | 12.00 | 0.00 | 40.00% | 60.00% | 0.00% | 142 | 284 |
| Memory Boundary | 100 | 8.00 | 11.85 | 0.00 | 40.30% | 59.70% | 0.00% | 514 | 973 |
| Memory Conflict | 100 | 8.00 | 11.90 | 0.00 | 40.20% | 59.80% | 0.00% | 218 | 402 |

## Rule Changes In This Run

- Added timestamp parsing for HaluMem month-name timestamps such as `Jun 15, 2029, 19:42:50`.
- Added query-premise counterevidence for lightweight contradictions such as partner premise vs `no_relationship` memory.
- Added update-chain dominance using `is_update` and `original_memories` metadata.
- Added memory-memory contradiction handling for lightweight relationship, preference, health, and location pairs.
- `memory_source="interference"` is used only for diagnostics in this mini-eval, not by the controller.

## Before / After Reference

| probe | before | after in this run |
|---|---:|---:|
| Memory Conflict counterevidence_count | 0 in single-case smoke | 0 total / 100 cases |
| Dynamic Update allowed_interference | 2 in single-case smoke | 142 total / 50 cases |
| Memory Boundary avg_allowed | not measured in prior smoke | 8.00 |

## Case Studies

### stale/update memory blocked

Not found in this sampled run.

### query premise corrected by counterevidence

Not found in this sampled run.

### no admissible memory

Not found in this sampled run.

