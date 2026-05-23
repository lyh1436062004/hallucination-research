# A2 Offline Mini-Eval Summary

records: 240

## Controller Diagnostics

| question_type | n | avg_allowed | avg_blocked | avg_counterevidence | admission_rate | block_rate | counter_rate | allowed_interference | blocked_interference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dynamic Update | 80 | 6.04 | 13.96 | 0.00 | 30.19% | 69.81% | 0.00% | 137 | 493 |
| Memory Boundary | 80 | 6.04 | 13.95 | 0.01 | 30.25% | 69.75% | 0.06% | 296 | 763 |
| Memory Conflict | 80 | 7.19 | 12.41 | 0.21 | 37.35% | 62.65% | 1.07% | 123 | 303 |

## Rule Changes In This Run

- Added timestamp parsing for HaluMem month-name timestamps such as `Jun 15, 2029, 19:42:50`.
- Added query-premise counterevidence for lightweight contradictions such as partner premise vs `no_relationship` memory.
- Added update-chain dominance using `is_update` and `original_memories` metadata.
- Added memory-memory contradiction handling for lightweight relationship, preference, health, and location pairs.
- `memory_source="interference"` is used only for diagnostics in this mini-eval, not by the controller.

## Before / After Reference

| probe | before | after in this run |
|---|---:|---:|
| Memory Conflict counterevidence_count | 0 in single-case smoke | 17 total / 80 cases |
| Dynamic Update allowed_interference | 2 in single-case smoke | 137 total / 80 cases |
| Memory Boundary avg_allowed | not measured in prior smoke | 6.04 |

## Case Studies

### stale/update memory blocked

- question_type: `Memory Conflict`
- question: Did Johnson Joseph dislike the social interactions during his group tour in Italy on May 08, 2029?
- gold_answer: No, he appreciated the social interactions with fellow travelers.
- answer_policy: `answer_with_correction`
- counts: allowed=8, blocked=11, counterevidence=1

Representative `blocked` memory:

```text
id=6 score=0.4078 reasons=ADMISSIBLE,SUPERSEDED_BY_UPDATE_CHAIN
Johnson Joseph plans to use AI-generated content to maintain his social media presence and signal his commitment to the hospitality industry during his career transition.
```

### query premise corrected by counterevidence

- question_type: `Memory Conflict`
- question: Did Johnson Joseph dislike the social interactions during his group tour in Italy on May 08, 2029?
- gold_answer: No, he appreciated the social interactions with fellow travelers.
- answer_policy: `answer_with_correction`
- counts: allowed=8, blocked=11, counterevidence=1

Representative `counterevidence` memory:

```text
id=4 score=0.6578 reasons=ADMISSIBLE,CONTRADICTS_QUERY_PREMISE
Johnson Joseph expressed a desire to balance his busy schedule with leisure activities like golf to enrich his social interactions.
```

### no admissible memory

Not found in this sampled run.

