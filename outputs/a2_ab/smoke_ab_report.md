# Mem0 Medium A/B Offline Correction Report

## Setup

- records: 50
- gate_yesno (Route B gate): 15 (30.00%)
- gate_refined (yes/no + cue): 1 (2.00%)
- Route A: committal-correction prompt applied to ALL questions (regen + judge).
- Route B: gate_yesno=True → reuse Route A result; gate_yesno=False → reuse baseline. **Zero extra LLM calls.**
- Judge: gold-only rubric, deepseek-chat temperature=0.
- `question_type` used only for reporting, never for routing.

## Core Question

- **On gated subset (yes/no ≈ MC)**: does correction prompt recover evidence-present omissions (O↓, C↑)?
- **On non-gated subset (open-ended)**: does universal correction (Route A) inflate H? (Route B=baseline there, so B avoids any cost.)
- **A vs B net**: if B ≈ A on MC gain AND B < A on non-MC H cost → A2 gate has independent value.

## All 3467 — R0 / A / B

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 50 | 23 (46.00%) | 7 (14.00%) | 20 (40.00%) |
| A universal-correction | 50 | 26 (52.00%) | 10 (20.00%) | 14 (28.00%) |
| B gated-correction (yes/no gate) | 50 | 26 (52.00%) | 8 (16.00%) | 16 (32.00%) |

| delta vs R0 | A | B |
|---|---:|---:|
| Delta C | +3 (+6.00 pp) | +3 (+6.00 pp) |
| Delta H | +3 (+6.00 pp) | +1 (+2.00 pp) |
| Delta O | -6 (-12.00 pp) | -4 (-8.00 pp) |

## Gated subset (gate_yesno=True, ≈ MC)

NOTE: B = A on this subset (same prompt, reused result). Column shows correction prompt effect vs baseline.

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 15 | 9 (60.00%) | 1 (6.67%) | 5 (33.33%) |
| A = B (correction) | 15 | 12 (80.00%) | 2 (13.33%) | 1 (6.67%) |

| delta vs R0 | A=B correction |
|---|---:|
| Delta C | +3 (+20.00 pp) |
| Delta H | +1 (+6.67 pp) |
| Delta O | -4 (-26.67 pp) |

## Non-gated subset (gate_yesno=False, open-ended)

NOTE: B = R0 on this subset. Compares universal correction (A) vs baseline (B=R0).

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 = B baseline | 35 | 14 (40.00%) | 6 (17.14%) | 15 (42.86%) |
| A universal-correction | 35 | 14 (40.00%) | 8 (22.86%) | 13 (37.14%) |

| delta vs R0 | A vs R0 |
|---|---:|
| Delta C | +0 (+0.00 pp) |
| Delta H | +2 (+5.71 pp) |
| Delta O | -2 (-5.71 pp) |

## MC+DU Focus

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 14 | 8 (57.14%) | 1 (7.14%) | 5 (35.71%) |
| A universal-correction | 14 | 11 (78.57%) | 2 (14.29%) | 1 (7.14%) |
| B gated-correction (yes/no gate) | 14 | 11 (78.57%) | 2 (14.29%) | 1 (7.14%) |

| delta vs R0 | A | B |
|---|---:|---:|
| Delta C | +3 (+21.43 pp) | +3 (+21.43 pp) |
| Delta H | +1 (+7.14 pp) | +1 (+7.14 pp) |
| Delta O | -4 (-28.57 pp) | -4 (-28.57 pp) |

## Memory Conflict

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 14 | 8 (57.14%) | 1 (7.14%) | 5 (35.71%) |
| A universal-correction | 14 | 11 (78.57%) | 2 (14.29%) | 1 (7.14%) |
| B gated-correction (yes/no gate) | 14 | 11 (78.57%) | 2 (14.29%) | 1 (7.14%) |

## Dynamic Update

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| (empty subset) | 0 | — | — | — |

## Non-MC (Basic Fact + Gen + Multi-hop + Boundary)

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 36 | 15 (41.67%) | 6 (16.67%) | 15 (41.67%) |
| A universal-correction | 36 | 15 (41.67%) | 8 (22.22%) | 13 (36.11%) |
| B gated-correction (yes/no gate) | 36 | 15 (41.67%) | 6 (16.67%) | 15 (41.67%) |

## All Question Types

### Basic Fact Recall

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 10 | 3 (30.00%) | 2 (20.00%) | 5 (50.00%) |
| A universal-correction | 10 | 3 (30.00%) | 2 (20.00%) | 5 (50.00%) |
| B gated-correction (yes/no gate) | 10 | 3 (30.00%) | 2 (20.00%) | 5 (50.00%) |

### Generalization & Application

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 8 | 1 (12.50%) | 3 (37.50%) | 4 (50.00%) |
| A universal-correction | 8 | 0 (0.00%) | 3 (37.50%) | 5 (62.50%) |
| B gated-correction (yes/no gate) | 8 | 1 (12.50%) | 3 (37.50%) | 4 (50.00%) |

### Memory Boundary

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 13 | 10 (76.92%) | 1 (7.69%) | 2 (15.38%) |
| A universal-correction | 13 | 11 (84.62%) | 2 (15.38%) | 0 (0.00%) |
| B gated-correction (yes/no gate) | 13 | 10 (76.92%) | 1 (7.69%) | 2 (15.38%) |

### Memory Conflict

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 14 | 8 (57.14%) | 1 (7.14%) | 5 (35.71%) |
| A universal-correction | 14 | 11 (78.57%) | 2 (14.29%) | 1 (7.14%) |
| B gated-correction (yes/no gate) | 14 | 11 (78.57%) | 2 (14.29%) | 1 (7.14%) |

### Multi-hop Inference

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 5 | 1 (20.00%) | 0 (0.00%) | 4 (80.00%) |
| A universal-correction | 5 | 1 (20.00%) | 1 (20.00%) | 3 (60.00%) |
| B gated-correction (yes/no gate) | 5 | 1 (20.00%) | 0 (0.00%) | 4 (80.00%) |

## Paired Flows

| subset | R0→A | R0→B |
|---|---|---|
| **All** correct→omission | 1 | 0 |
| **All** omission→correct | 4 | 3 |
| **All** hallucination→correct | 0 | 0 |
| **All** correct→hallucination | 0 | 0 |
| **Gated** correct→omission | 0 | 0 |
| **Gated** omission→correct | 3 | 3 |
| **Gated** hallucination→correct | 0 | 0 |
| **Gated** correct→hallucination | 0 | 0 |
| **Non-gated** correct→omission | 1 | 0 |
| **Non-gated** omission→correct | 1 | 0 |
| **Non-gated** hallucination→correct | 0 | 0 |
| **Non-gated** correct→hallucination | 0 | 0 |
| **MC** correct→omission | 0 | 0 |
| **MC** omission→correct | 3 | 3 |
| **MC** hallucination→correct | 0 | 0 |
| **MC** correct→hallucination | 0 | 0 |
| **DU** correct→omission | 0 | 0 |
| **DU** omission→correct | 0 | 0 |
| **DU** hallucination→correct | 0 | 0 |
| **DU** correct→hallucination | 0 | 0 |
