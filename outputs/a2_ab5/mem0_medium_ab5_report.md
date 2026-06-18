# Mem0 Medium Five-Route Offline A/B Report

## Setup

- records: 3467
- A2 evidence gate: 410 (11.83%)
- Oracle diagnostic gate: 640 (18.46%)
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
| All | 3467 | 410 | 11.83% | 640 | 18.46% |
| MC+DU | 949 | 406 | 42.78% | 639 | 67.33% |
| Memory Conflict | 769 | 406 | 52.80% | 639 | 83.09% |
| Dynamic Update | 180 | 0 | 0.00% | 0 | 0.00% |
| MC R0-omission | 434 | 223 | 51.38% | 367 | 84.56% |
| MC+DU R0-omission | 489 | 223 | 45.60% | 367 | 75.05% |
| Non-MC+DU | 2518 | 4 | 0.16% | 1 | 0.04% |

## All Records - Five Routes

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 3467 | 1204 (34.73%) | 627 (18.08%) | 1636 (47.19%) |
| A_all prompt-only all | 3467 | 1245 (35.91%) | 524 (15.11%) | 1698 (48.98%) |
| A_gated prompt-only same gate | 3467 | 1268 (36.57%) | 730 (21.06%) | 1469 (42.37%) |
| B_gated A2 evidence | 3467 | 1339 (38.62%) | 709 (20.45%) | 1419 (40.93%) |
| O_oracle diagnostic | 3467 | 1361 (39.26%) | 805 (23.22%) | 1301 (37.53%) |

| delta vs R0 | A_all | A_gated | B_gated | Oracle |
|---|---:|---:|---:|---:|
| Delta correct | +41 (+1.18 pp) | +64 (+1.85 pp) | +135 (+3.89 pp) | +157 (+4.53 pp) |
| Delta hallucination | -103 (-2.97 pp) | +103 (+2.97 pp) | +82 (+2.37 pp) | +178 (+5.13 pp) |
| Delta omission | +62 (+1.79 pp) | -167 (-4.82 pp) | -217 (-6.26 pp) | -335 (-9.66 pp) |

## Direct A/B Test on A2-Gated Subset

This is the clean comparison. A_gated and B_gated use the same gate; the only difference is whether A2 selects and admits explicit counterevidence.

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 410 | 147 (35.85%) | 40 (9.76%) | 223 (54.39%) |
| A_gated prompt-only | 410 | 211 (51.46%) | 143 (34.88%) | 56 (13.66%) |
| B_gated A2 evidence | 410 | 282 (68.78%) | 122 (29.76%) | 6 (1.46%) |
| O_oracle diagnostic | 410 | 232 (56.59%) | 138 (33.66%) | 40 (9.76%) |

| delta B_gated vs A_gated | count | pp |
|---|---:|---:|
| Delta correct | +71 | +17.32 pp |
| Delta hallucination | -21 | -5.12 pp |
| Delta omission | -50 | -12.20 pp |

| delta O_oracle vs B_gated | count | pp |
|---|---:|---:|
| Delta correct | -50 | -12.20 pp |
| Delta hallucination | +16 | +3.90 pp |
| Delta omission | +34 | +8.29 pp |

## Non-Gated Subset

A_all shows the cost of global prompt-only correction. A_gated and B_gated are no-op and equal R0 here.

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 3057 | 1057 (34.58%) | 587 (19.20%) | 1413 (46.22%) |
| A_all prompt-only all | 3057 | 1034 (33.82%) | 381 (12.46%) | 1642 (53.71%) |
| A_gated = B_gated = R0 | 3057 | 1057 (34.58%) | 587 (19.20%) | 1413 (46.22%) |

| delta vs R0 | A_all |
|---|---:|
| Delta correct | -23 (-0.75 pp) |
| Delta hallucination | -206 (-6.74 pp) |
| Delta omission | +229 (+7.49 pp) |

## MC+DU Focus

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 949 | 285 (30.03%) | 175 (18.44%) | 489 (51.53%) |
| A_all prompt-only all | 949 | 410 (43.20%) | 275 (28.98%) | 264 (27.82%) |
| A_gated prompt-only same gate | 949 | 352 (37.09%) | 276 (29.08%) | 321 (33.83%) |
| B_gated A2 evidence | 949 | 422 (44.47%) | 255 (26.87%) | 272 (28.66%) |
| O_oracle diagnostic | 949 | 442 (46.58%) | 353 (37.20%) | 154 (16.23%) |

| delta vs R0 | A_all | A_gated | B_gated | Oracle |
|---|---:|---:|---:|---:|
| Delta correct | +125 (+13.17 pp) | +67 (+7.06 pp) | +137 (+14.44 pp) | +157 (+16.54 pp) |
| Delta hallucination | +100 (+10.54 pp) | +101 (+10.64 pp) | +80 (+8.43 pp) | +178 (+18.76 pp) |
| Delta omission | -225 (-23.71 pp) | -168 (-17.70 pp) | -217 (-22.87 pp) | -335 (-35.30 pp) |

## Memory Conflict

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 769 | 259 (33.68%) | 76 (9.88%) | 434 (56.44%) |
| A_all prompt-only all | 769 | 397 (51.63%) | 248 (32.25%) | 124 (16.12%) |
| A_gated prompt-only same gate | 769 | 326 (42.39%) | 177 (23.02%) | 266 (34.59%) |
| B_gated A2 evidence | 769 | 396 (51.50%) | 156 (20.29%) | 217 (28.22%) |
| O_oracle diagnostic | 769 | 416 (54.10%) | 254 (33.03%) | 99 (12.87%) |

## Dynamic Update

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 180 | 26 (14.44%) | 99 (55.00%) | 55 (30.56%) |
| A_all prompt-only all | 180 | 13 (7.22%) | 27 (15.00%) | 140 (77.78%) |
| A_gated prompt-only same gate | 180 | 26 (14.44%) | 99 (55.00%) | 55 (30.56%) |
| B_gated A2 evidence | 180 | 26 (14.44%) | 99 (55.00%) | 55 (30.56%) |
| O_oracle diagnostic | 180 | 26 (14.44%) | 99 (55.00%) | 55 (30.56%) |

## MC R0-Omission Subset

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 434 | 0 (0.00%) | 0 (0.00%) | 434 (100.00%) |
| A_all prompt-only all | 434 | 178 (41.01%) | 139 (32.03%) | 117 (26.96%) |
| A_gated prompt-only same gate | 434 | 89 (20.51%) | 81 (18.66%) | 264 (60.83%) |
| B_gated A2 evidence | 434 | 151 (34.79%) | 66 (15.21%) | 217 (50.00%) |
| O_oracle diagnostic | 434 | 191 (44.01%) | 145 (33.41%) | 98 (22.58%) |

## All Question Types

### Basic Fact Recall

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 746 | 108 (14.48%) | 184 (24.66%) | 454 (60.86%) |
| A_all prompt-only all | 746 | 76 (10.19%) | 93 (12.47%) | 577 (77.35%) |
| A_gated prompt-only same gate | 746 | 108 (14.48%) | 184 (24.66%) | 454 (60.86%) |
| B_gated A2 evidence | 746 | 108 (14.48%) | 184 (24.66%) | 454 (60.86%) |
| O_oracle diagnostic | 746 | 108 (14.48%) | 184 (24.66%) | 454 (60.86%) |

### Dynamic Update

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 180 | 26 (14.44%) | 99 (55.00%) | 55 (30.56%) |
| A_all prompt-only all | 180 | 13 (7.22%) | 27 (15.00%) | 140 (77.78%) |
| A_gated prompt-only same gate | 180 | 26 (14.44%) | 99 (55.00%) | 55 (30.56%) |
| B_gated A2 evidence | 180 | 26 (14.44%) | 99 (55.00%) | 55 (30.56%) |
| O_oracle diagnostic | 180 | 26 (14.44%) | 99 (55.00%) | 55 (30.56%) |

### Generalization & Application

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 746 | 130 (17.43%) | 213 (28.55%) | 403 (54.02%) |
| A_all prompt-only all | 746 | 55 (7.37%) | 113 (15.15%) | 578 (77.48%) |
| A_gated prompt-only same gate | 746 | 130 (17.43%) | 213 (28.55%) | 403 (54.02%) |
| B_gated A2 evidence | 746 | 130 (17.43%) | 213 (28.55%) | 403 (54.02%) |
| O_oracle diagnostic | 746 | 130 (17.43%) | 213 (28.55%) | 403 (54.02%) |

### Memory Boundary

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 828 | 656 (79.23%) | 28 (3.38%) | 144 (17.39%) |
| A_all prompt-only all | 828 | 695 (83.94%) | 26 (3.14%) | 107 (12.92%) |
| A_gated prompt-only same gate | 828 | 653 (78.86%) | 30 (3.62%) | 145 (17.51%) |
| B_gated A2 evidence | 828 | 654 (78.99%) | 30 (3.62%) | 144 (17.39%) |
| O_oracle diagnostic | 828 | 656 (79.23%) | 28 (3.38%) | 144 (17.39%) |

### Memory Conflict

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 769 | 259 (33.68%) | 76 (9.88%) | 434 (56.44%) |
| A_all prompt-only all | 769 | 397 (51.63%) | 248 (32.25%) | 124 (16.12%) |
| A_gated prompt-only same gate | 769 | 326 (42.39%) | 177 (23.02%) | 266 (34.59%) |
| B_gated A2 evidence | 769 | 396 (51.50%) | 156 (20.29%) | 217 (28.22%) |
| O_oracle diagnostic | 769 | 416 (54.10%) | 254 (33.03%) | 99 (12.87%) |

### Multi-hop Inference

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 198 | 25 (12.63%) | 27 (13.64%) | 146 (73.74%) |
| A_all prompt-only all | 198 | 9 (4.55%) | 17 (8.59%) | 172 (86.87%) |
| A_gated prompt-only same gate | 198 | 25 (12.63%) | 27 (13.64%) | 146 (73.74%) |
| B_gated A2 evidence | 198 | 25 (12.63%) | 27 (13.64%) | 146 (73.74%) |
| O_oracle diagnostic | 198 | 25 (12.63%) | 27 (13.64%) | 146 (73.74%) |

## Paired Flows

### All

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 205 | 290 | 43 | 87 |
| R0->A_gated | 2 | 89 | 8 | 31 |
| R0->B_gated | 0 | 151 | 14 | 30 |
| A_gated->B_gated | 0 | 38 | 58 | 25 |
| B_gated->Oracle | 29 | 88 | 27 | 64 |

### A2-gated

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 2 | 89 | 8 | 31 |
| R0->A_gated | 2 | 89 | 8 | 31 |
| R0->B_gated | 0 | 151 | 14 | 30 |
| A_gated->B_gated | 0 | 38 | 58 | 25 |
| B_gated->Oracle | 28 | 1 | 24 | 47 |

### Non-gated

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 203 | 201 | 35 | 56 |
| R0->A_gated | 0 | 0 | 0 | 0 |
| R0->B_gated | 0 | 0 | 0 | 0 |
| A_gated->B_gated | 0 | 0 | 0 | 0 |
| B_gated->Oracle | 1 | 87 | 3 | 17 |

### MC+DU

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 13 | 178 | 13 | 53 |
| R0->A_gated | 1 | 89 | 8 | 29 |
| R0->B_gated | 0 | 151 | 14 | 28 |
| A_gated->B_gated | 0 | 37 | 58 | 25 |
| B_gated->Oracle | 29 | 88 | 25 | 64 |

### Memory Conflict

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 4 | 178 | 13 | 49 |
| R0->A_gated | 1 | 89 | 8 | 29 |
| R0->B_gated | 0 | 151 | 14 | 28 |
| A_gated->B_gated | 0 | 37 | 58 | 25 |
| B_gated->Oracle | 29 | 88 | 25 | 64 |

### MC R0-omission

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 0 | 178 | 0 | 0 |
| R0->A_gated | 0 | 89 | 0 | 0 |
| R0->B_gated | 0 | 151 | 0 | 0 |
| A_gated->B_gated | 0 | 36 | 40 | 14 |
| B_gated->Oracle | 28 | 88 | 10 | 30 |

### Dynamic Update

| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---:|---:|---:|---:|
| R0->A_all | 9 | 0 | 0 | 4 |
| R0->A_gated | 0 | 0 | 0 | 0 |
| R0->B_gated | 0 | 0 | 0 | 0 |
| A_gated->B_gated | 0 | 0 | 0 | 0 |
| B_gated->Oracle | 0 | 0 | 0 | 0 |

