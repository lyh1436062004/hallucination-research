# Mem0 Medium Five-Route Offline A/B Report

## Setup

- records: 50
- A2 evidence gate: 8 (16.00%)
- Oracle diagnostic gate: 11 (22.00%)
- R0: cached baseline response/label; no generation and no judging.
- A_all: prompt-only correction on all records.
- A_gated: prompt-only correction only on the exact A2 evidence gate; non-gated records reuse R0.
- B_gated: A2-selected counterevidence admission on the exact same gate; non-gated records reuse R0.
- O_oracle: gold-answer diagnostic upper bound; not a method result.
- question_type is used only for reporting, never for routing.

## Decision Logic

Primary test: on the A2-gated subset, compare A_gated vs B_gated. If B_gated beats A_gated, A2-selected evidence has value beyond prompt-only correction. If A_gated is close to B_gated, the gain is mostly prompt strategy. A_all measures the collateral cost of applying the prompt globally.

## Trigger Coverage

| subset | n | A2 gate | A2 gate rate | Oracle gate | Oracle gate rate |
|---|---:|---:|---:|---:|---:|
| All | 50 | 8 | 16.00% | 11 | 22.00% |
| MC+DU | 14 | 8 | 57.14% | 11 | 78.57% |
| Memory Conflict | 14 | 8 | 57.14% | 11 | 78.57% |
| Dynamic Update | 0 | 0 | - | 0 | - |
| MC R0-omission | 5 | 2 | 40.00% | 4 | 80.00% |
| MC+DU R0-omission | 5 | 2 | 40.00% | 4 | 80.00% |
| Non-MC+DU | 36 | 0 | 0.00% | 0 | 0.00% |

## All Records - Five Routes

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 50 | 23 (46.00%) | 7 (14.00%) | 20 (40.00%) |
| A_all prompt-only all | 50 | 24 (48.00%) | 6 (12.00%) | 20 (40.00%) |
| A_gated prompt-only same gate | 50 | 24 (48.00%) | 7 (14.00%) | 19 (38.00%) |
| B_gated A2 evidence | 50 | 25 (50.00%) | 7 (14.00%) | 18 (36.00%) |
| O_oracle diagnostic | 50 | 26 (52.00%) | 8 (16.00%) | 16 (32.00%) |

| delta vs R0 | A_all | A_gated | B_gated | Oracle |
|---|---:|---:|---:|---:|
| Delta correct | +1 (+2.00 pp) | +1 (+2.00 pp) | +2 (+4.00 pp) | +3 (+6.00 pp) |
| Delta hallucination | -1 (-2.00 pp) | +0 (+0.00 pp) | +0 (+0.00 pp) | +1 (+2.00 pp) |
| Delta omission | +0 (+0.00 pp) | -1 (-2.00 pp) | -2 (-4.00 pp) | -4 (-8.00 pp) |

## Direct A/B Test on A2-Gated Subset

This is the clean comparison. A_gated and B_gated use the same gate; the only difference is whether A2 selects and admits explicit counterevidence.

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 8 | 5 (62.50%) | 1 (12.50%) | 2 (25.00%) |
| A_gated prompt-only | 8 | 6 (75.00%) | 1 (12.50%) | 1 (12.50%) |
| B_gated A2 evidence | 8 | 7 (87.50%) | 1 (12.50%) | 0 (0.00%) |
| O_oracle diagnostic | 8 | 6 (75.00%) | 2 (25.00%) | 0 (0.00%) |

| delta B_gated vs A_gated | count | pp |
|---|---:|---:|
| Delta correct | +1 | +12.50 pp |
| Delta hallucination | +0 | +0.00 pp |
| Delta omission | -1 | -12.50 pp |

| delta O_oracle vs B_gated | count | pp |
|---|---:|---:|
| Delta correct | -1 | -12.50 pp |
| Delta hallucination | +1 | +12.50 pp |
| Delta omission | +0 | +0.00 pp |

## Non-Gated Subset

A_all shows the cost of global prompt-only correction. A_gated and B_gated are no-op and equal R0 here.

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 42 | 18 (42.86%) | 6 (14.29%) | 18 (42.86%) |
| A_all prompt-only all | 42 | 18 (42.86%) | 5 (11.90%) | 19 (45.24%) |
| A_gated = B_gated = R0 | 42 | 18 (42.86%) | 6 (14.29%) | 18 (42.86%) |

| delta vs R0 | A_all |
|---|---:|
| Delta correct | +0 (+0.00 pp) |
| Delta hallucination | -1 (-2.38 pp) |
| Delta omission | +1 (+2.38 pp) |

## MC+DU Focus

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 14 | 8 (57.14%) | 1 (7.14%) | 5 (35.71%) |
| A_all prompt-only all | 14 | 11 (78.57%) | 1 (7.14%) | 2 (14.29%) |
| A_gated prompt-only same gate | 14 | 9 (64.29%) | 1 (7.14%) | 4 (28.57%) |
| B_gated A2 evidence | 14 | 10 (71.43%) | 1 (7.14%) | 3 (21.43%) |
| O_oracle diagnostic | 14 | 11 (78.57%) | 2 (14.29%) | 1 (7.14%) |

| delta vs R0 | A_all | A_gated | B_gated | Oracle |
|---|---:|---:|---:|---:|
| Delta correct | +3 (+21.43 pp) | +1 (+7.14 pp) | +2 (+14.29 pp) | +3 (+21.43 pp) |
| Delta hallucination | +0 (+0.00 pp) | +0 (+0.00 pp) | +0 (+0.00 pp) | +1 (+7.14 pp) |
| Delta omission | -3 (-21.43 pp) | -1 (-7.14 pp) | -2 (-14.29 pp) | -4 (-28.57 pp) |

## Memory Conflict

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 14 | 8 (57.14%) | 1 (7.14%) | 5 (35.71%) |
| A_all prompt-only all | 14 | 11 (78.57%) | 1 (7.14%) | 2 (14.29%) |
| A_gated prompt-only same gate | 14 | 9 (64.29%) | 1 (7.14%) | 4 (28.57%) |
| B_gated A2 evidence | 14 | 10 (71.43%) | 1 (7.14%) | 3 (21.43%) |
| O_oracle diagnostic | 14 | 11 (78.57%) | 2 (14.29%) | 1 (7.14%) |

## Dynamic Update

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| (empty subset) | 0 | - | - | - |

## MC R0-Omission Subset

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 5 | 0 (0.00%) | 0 (0.00%) | 5 (100.00%) |
| A_all prompt-only all | 5 | 3 (60.00%) | 0 (0.00%) | 2 (40.00%) |
| A_gated prompt-only same gate | 5 | 1 (20.00%) | 0 (0.00%) | 4 (80.00%) |
| B_gated A2 evidence | 5 | 1 (20.00%) | 1 (20.00%) | 3 (60.00%) |
| O_oracle diagnostic | 5 | 3 (60.00%) | 1 (20.00%) | 1 (20.00%) |

## All Question Types

### Basic Fact Recall

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 10 | 3 (30.00%) | 2 (20.00%) | 5 (50.00%) |
| A_all prompt-only all | 10 | 2 (20.00%) | 1 (10.00%) | 7 (70.00%) |
| A_gated prompt-only same gate | 10 | 3 (30.00%) | 2 (20.00%) | 5 (50.00%) |
| B_gated A2 evidence | 10 | 3 (30.00%) | 2 (20.00%) | 5 (50.00%) |
| O_oracle diagnostic | 10 | 3 (30.00%) | 2 (20.00%) | 5 (50.00%) |

### Generalization & Application

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 8 | 1 (12.50%) | 3 (37.50%) | 4 (50.00%) |
| A_all prompt-only all | 8 | 0 (0.00%) | 3 (37.50%) | 5 (62.50%) |
| A_gated prompt-only same gate | 8 | 1 (12.50%) | 3 (37.50%) | 4 (50.00%) |
| B_gated A2 evidence | 8 | 1 (12.50%) | 3 (37.50%) | 4 (50.00%) |
| O_oracle diagnostic | 8 | 1 (12.50%) | 3 (37.50%) | 4 (50.00%) |

### Memory Boundary

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 13 | 10 (76.92%) | 1 (7.69%) | 2 (15.38%) |
| A_all prompt-only all | 13 | 11 (84.62%) | 1 (7.69%) | 1 (7.69%) |
| A_gated prompt-only same gate | 13 | 10 (76.92%) | 1 (7.69%) | 2 (15.38%) |
| B_gated A2 evidence | 13 | 10 (76.92%) | 1 (7.69%) | 2 (15.38%) |
| O_oracle diagnostic | 13 | 10 (76.92%) | 1 (7.69%) | 2 (15.38%) |

### Memory Conflict

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 14 | 8 (57.14%) | 1 (7.14%) | 5 (35.71%) |
| A_all prompt-only all | 14 | 11 (78.57%) | 1 (7.14%) | 2 (14.29%) |
| A_gated prompt-only same gate | 14 | 9 (64.29%) | 1 (7.14%) | 4 (28.57%) |
| B_gated A2 evidence | 14 | 10 (71.43%) | 1 (7.14%) | 3 (21.43%) |
| O_oracle diagnostic | 14 | 11 (78.57%) | 2 (14.29%) | 1 (7.14%) |

### Multi-hop Inference

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 5 | 1 (20.00%) | 0 (0.00%) | 4 (80.00%) |
| A_all prompt-only all | 5 | 0 (0.00%) | 0 (0.00%) | 5 (100.00%) |
| A_gated prompt-only same gate | 5 | 1 (20.00%) | 0 (0.00%) | 4 (80.00%) |
| B_gated A2 evidence | 5 | 1 (20.00%) | 0 (0.00%) | 4 (80.00%) |
| O_oracle diagnostic | 5 | 1 (20.00%) | 0 (0.00%) | 4 (80.00%) |

## Paired Flows

### All

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 3 | 5 | 0 | 1 |
| R0->A_gated | 0 | 1 | 0 | 0 |
| R0->B_gated | 0 | 1 | 1 | 0 |
| A_gated->B_gated | 0 | 0 | 1 | 0 |
| B_gated->Oracle | 0 | 2 | 0 | 1 |

### A2-gated

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 0 | 1 | 0 | 0 |
| R0->A_gated | 0 | 1 | 0 | 0 |
| R0->B_gated | 0 | 1 | 1 | 0 |
| A_gated->B_gated | 0 | 0 | 1 | 0 |
| B_gated->Oracle | 0 | 0 | 0 | 1 |

### Non-gated

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 3 | 4 | 0 | 1 |
| R0->A_gated | 0 | 0 | 0 | 0 |
| R0->B_gated | 0 | 0 | 0 | 0 |
| A_gated->B_gated | 0 | 0 | 0 | 0 |
| B_gated->Oracle | 0 | 2 | 0 | 0 |

### MC+DU

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 0 | 3 | 0 | 0 |
| R0->A_gated | 0 | 1 | 0 | 0 |
| R0->B_gated | 0 | 1 | 1 | 0 |
| A_gated->B_gated | 0 | 0 | 1 | 0 |
| B_gated->Oracle | 0 | 2 | 0 | 1 |

### Memory Conflict

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 0 | 3 | 0 | 0 |
| R0->A_gated | 0 | 1 | 0 | 0 |
| R0->B_gated | 0 | 1 | 1 | 0 |
| A_gated->B_gated | 0 | 0 | 1 | 0 |
| B_gated->Oracle | 0 | 2 | 0 | 1 |

### MC R0-omission

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 0 | 3 | 0 | 0 |
| R0->A_gated | 0 | 1 | 0 | 0 |
| R0->B_gated | 0 | 1 | 0 | 0 |
| A_gated->B_gated | 0 | 0 | 0 | 0 |
| B_gated->Oracle | 0 | 2 | 0 | 0 |

### Dynamic Update

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 0 | 0 | 0 | 0 |
| R0->A_gated | 0 | 0 | 0 | 0 |
| R0->B_gated | 0 | 0 | 0 | 0 |
| A_gated->B_gated | 0 | 0 | 0 | 0 |
| B_gated->Oracle | 0 | 0 | 0 | 0 |

