# Mem0 Medium 3-Way Offline A2 Control Report

## Setup

- input: `D:\幻觉\data\mem0\medium\mem0_medium_qa.jsonl`
- output jsonl: `D:\幻觉\outputs\a2_3way\mem0_medium_3way.jsonl`
- records: 3467
- MC+DU focus subset: 949
- conflict_detected by controller counterevidence: 158 (4.56%)
- R0: reused cached `baseline_response` / `baseline_label`; no regeneration and no rejudge.
- R1: all memories retained; counterevidence memories annotated `[possibly stale][contradicts question premise]`; answer regenerated.
- R2: memory text unchanged; conflict cases get a global conflict notice and regenerated answer; non-conflict cases reuse baseline.
- Judge: same gold-only rubric as `run_baseline_full.py`; DeepSeek `deepseek-chat`, temperature=0.
- Decision guardrail: `question_type` is used only for reporting subsets, never for R1/R2 routing.

## MC+DU Core Result

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 949 | 285 (30.03%) | 175 (18.44%) | 489 (51.53%) |
| R1 annotate+regen | 949 | 92 (9.69%) | 47 (4.95%) | 810 (85.35%) |
| R2 global-conflict/no-op | 949 | 268 (28.24%) | 172 (18.12%) | 509 (53.64%) |

| delta vs R0 | R1 | R2 |
|---|---:|---:|
| Delta C | -193 (-20.34 pp) | -17 (-1.79 pp) |
| Delta H | -128 (-13.49 pp) | -3 (-0.32 pp) |
| Delta O | +321 (+33.83 pp) | +20 (+2.11 pp) |

Known destructive full-A2 reference for Mem0 medium MC+DU: N/A in this local report pack.

## Memory Conflict

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 769 | 259 (33.68%) | 76 (9.88%) | 434 (56.44%) |
| R1 annotate+regen | 769 | 84 (10.92%) | 36 (4.68%) | 649 (84.40%) |
| R2 global-conflict/no-op | 769 | 242 (31.47%) | 73 (9.49%) | 454 (59.04%) |

## Dynamic Update

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 180 | 26 (14.44%) | 99 (55.00%) | 55 (30.56%) |
| R1 annotate+regen | 180 | 8 (4.44%) | 11 (6.11%) | 161 (89.44%) |
| R2 global-conflict/no-op | 180 | 26 (14.44%) | 99 (55.00%) | 55 (30.56%) |

## All Question Types

### Basic Fact Recall

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 746 | 108 (14.48%) | 184 (24.66%) | 454 (60.86%) |
| R1 annotate+regen | 746 | 68 (9.12%) | 55 (7.37%) | 623 (83.51%) |
| R2 global-conflict/no-op | 746 | 107 (14.34%) | 184 (24.66%) | 455 (60.99%) |

### Dynamic Update

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 180 | 26 (14.44%) | 99 (55.00%) | 55 (30.56%) |
| R1 annotate+regen | 180 | 8 (4.44%) | 11 (6.11%) | 161 (89.44%) |
| R2 global-conflict/no-op | 180 | 26 (14.44%) | 99 (55.00%) | 55 (30.56%) |

### Generalization & Application

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 746 | 130 (17.43%) | 213 (28.55%) | 403 (54.02%) |
| R1 annotate+regen | 746 | 48 (6.43%) | 73 (9.79%) | 625 (83.78%) |
| R2 global-conflict/no-op | 746 | 128 (17.16%) | 214 (28.69%) | 404 (54.16%) |

### Memory Boundary

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 828 | 656 (79.23%) | 28 (3.38%) | 144 (17.39%) |
| R1 annotate+regen | 828 | 715 (86.35%) | 19 (2.29%) | 94 (11.35%) |
| R2 global-conflict/no-op | 828 | 662 (79.95%) | 25 (3.02%) | 141 (17.03%) |

### Memory Conflict

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 769 | 259 (33.68%) | 76 (9.88%) | 434 (56.44%) |
| R1 annotate+regen | 769 | 84 (10.92%) | 36 (4.68%) | 649 (84.40%) |
| R2 global-conflict/no-op | 769 | 242 (31.47%) | 73 (9.49%) | 454 (59.04%) |

### Multi-hop Inference

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 198 | 25 (12.63%) | 27 (13.64%) | 146 (73.74%) |
| R1 annotate+regen | 198 | 3 (1.52%) | 9 (4.55%) | 186 (93.94%) |
| R2 global-conflict/no-op | 198 | 24 (12.12%) | 27 (13.64%) | 147 (74.24%) |

## Paired Flows

| subset | route | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---|---:|---:|---:|---:|
| MC+DU | R0->R1 | 188 | 0 | 6 | 11 |
| MC+DU | R0->R2 | 15 | 0 | 0 | 2 |
| All | R0->R1 | 385 | 112 | 34 | 39 |
| All | R0->R2 | 19 | 5 | 2 | 3 |
| Memory Conflict | R0->R1 | 171 | 0 | 5 | 9 |
| Memory Conflict | R0->R2 | 15 | 0 | 0 | 2 |
| Dynamic Update | R0->R1 | 17 | 0 | 1 | 2 |
| Dynamic Update | R0->R2 | 0 | 0 | 0 | 0 |

