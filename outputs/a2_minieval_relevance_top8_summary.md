# A2 Offline Mini-Eval Summary

records: 150

## Controller Diagnostics

| question_type | n | avg_allowed | avg_blocked | avg_counterevidence | admission_rate | block_rate | counter_rate | allowed_interference | blocked_interference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dynamic Update | 50 | 8.00 | 12.00 | 0.00 | 40.00% | 60.00% | 0.00% | 147 | 300 |
| Memory Boundary | 50 | 8.00 | 11.90 | 0.00 | 40.20% | 59.80% | 0.00% | 244 | 390 |
| Memory Conflict | 50 | 8.00 | 11.70 | 0.00 | 40.61% | 59.39% | 0.00% | 85 | 184 |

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
| Dynamic Update allowed_interference | 2 in single-case smoke | 147 total / 50 cases |
| Memory Boundary avg_allowed | not measured in prior smoke | 8.00 |

## Case Studies

### stale/update memory blocked

Not found in this sampled run.

### query premise corrected by counterevidence

Not found in this sampled run.

### no admissible memory

Not found in this sampled run.

