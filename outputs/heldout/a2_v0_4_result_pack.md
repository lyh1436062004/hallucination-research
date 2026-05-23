# A2-v0.4 Held-Out Result Pack

Date: 2026-05-23

## Candidate

Frozen candidate:

```text
D:\幻觉\脚本\1.0_frozen\a2_v0_4
```

Freeze manifest:

```text
D:\幻觉\outputs\a2_v0_4_freeze_manifest.md
```

Held-out split:

```text
question_type in Memory Conflict, Dynamic Update, Memory Boundary
skip_per_type = 50
limit_per_type = 80
case_order = sequential
split = heldout
```

## Controller-Level Held-Out

Sources:

```text
D:\幻觉\outputs\heldout\a2_heldout_controller_comparison.md
D:\幻觉\outputs\heldout\a2_heldout_gold_coverage.md
```

### Gold Coverage

| mode | Dynamic Update | Memory Boundary | Memory Conflict |
|---|---:|---:|---:|
| raw | 0.790 | 0.165 | 0.681 |
| topk | 0.657 | 0.152 | 0.620 |
| relevance_top8 | 0.657 | 0.152 | 0.620 |
| a2 | 0.615 | 0.146 | 0.598 |

### Interference / Abstain

| mode | question_type | allowed_interference | insufficient_rate |
|---|---|---:|---:|
| topk | Memory Conflict | 144 | 0.00% |
| relevance_top8 | Memory Conflict | 144 | 0.00% |
| a2 | Memory Conflict | 123 | 0.00% |
| topk | Dynamic Update | 243 | 0.00% |
| relevance_top8 | Dynamic Update | 243 | 0.00% |
| a2 | Dynamic Update | 137 | 0.00% |
| topk | Memory Boundary | 436 | 0.00% |
| relevance_top8 | Memory Boundary | 436 | 0.00% |
| a2 | Memory Boundary | 296 | 0.00% |

Controller-level acceptance reading:

- Dynamic Update A2 held-out gold coverage is `0.615`, above the `0.55` reference line, but below topk/relevance_top8 at `0.657`.
- Memory Conflict A2 allowed_interference is `123`, lower than topk/relevance_top8 at `144`.
- Memory Boundary insufficient rate remains `0.00%`; no abstain collapse.

## Answer-Level Held-Out

### correction_aware, gold_only

Source:

```text
D:\幻觉\outputs\heldout\a2_answer_heldout_correction_summary.md
```

| mode | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
| a2 | Dynamic Update | 40 | 30.00% | 17.50% | 52.50% |
| a2 | Memory Boundary | 20 | 80.00% | 5.00% | 15.00% |
| a2 | Memory Conflict | 40 | 47.50% | 0.00% | 52.50% |
| raw | Dynamic Update | 40 | 12.50% | 12.50% | 75.00% |
| raw | Memory Boundary | 20 | 85.00% | 0.00% | 15.00% |
| raw | Memory Conflict | 40 | 45.00% | 5.00% | 50.00% |
| relevance_top8 | Dynamic Update | 40 | 12.50% | 15.00% | 72.50% |
| relevance_top8 | Memory Boundary | 20 | 85.00% | 5.00% | 10.00% |
| relevance_top8 | Memory Conflict | 40 | 57.50% | 5.00% | 37.50% |
| topk | Dynamic Update | 40 | 12.50% | 12.50% | 75.00% |
| topk | Memory Boundary | 20 | 85.00% | 5.00% | 10.00% |
| topk | Memory Conflict | 40 | 57.50% | 2.50% | 40.00% |

### a2_labeled, gold_only

Source:

```text
D:\幻觉\outputs\heldout\a2_answer_heldout_a2labeled_summary.md
```

| mode | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
| a2 | Dynamic Update | 40 | 12.50% | 20.00% | 67.50% |
| a2 | Memory Boundary | 20 | 85.00% | 10.00% | 5.00% |
| a2 | Memory Conflict | 40 | 77.50% | 17.50% | 5.00% |

### a2_labeled, context_aware sanity

Source:

```text
D:\幻觉\outputs\heldout\a2_answer_heldout_a2labeled_contextaware_summary.md
```

| mode | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
| a2 | Dynamic Update | 40 | 30.00% | 2.50% | 67.50% |
| a2 | Memory Boundary | 20 | 90.00% | 10.00% | 0.00% |
| a2 | Memory Conflict | 40 | 90.00% | 5.00% | 5.00% |

## Failure Analysis

Source:

```text
D:\幻觉\outputs\heldout\a2_dynamic_update_failure_analysis_heldout.md
```

Dynamic Update held-out selected cases:

```text
selected_cases = 9
```

Terminal block reason distribution:

| terminal_block_reason | count |
|---|---:|
| LOW_ADMISSION_SCORE | 12 |
| SUPERSEDED_BY_UPDATE_CHAIN | 10 |
| NO_RECOGNIZED_MEMORY_SLOT | 7 |
| NO_HEALTH_STATUS_SIGNAL | 5 |
| STALE_DOMINATED_BY_NEWER_MEMORY | 4 |
| OUTDATED_SLOT_VALUE | 4 |
| CONTEXT_BUDGET_EXCEEDED | 3 |

`ADMISSIBLE` is no longer counted as a terminal failure reason.

## Decision

Memory Conflict:

```text
A2-labeled held-out reaches accuracy 77.50% and omission 5.00%.
Hallucination is 17.50%, slightly above the requested 15% line.
Context-aware sanity is strong: accuracy 90.00%, hallucination 5.00%, omission 5.00%.
```

This supports a cautious V0 main claim:

```text
A2-v0.4 is strongest for false-premise / memory-conflict QA when the answer prompt uses labeled A2 evidence.
The claim should mention that strict gold-only hallucination is slightly above the target and needs one more safety pass before being stated as fully closed.
```

Dynamic Update:

```text
correction_aware A2 accuracy 30.00% is above topk/relevance_top8 at 12.50%.
But controller gold coverage is lower than topk/relevance_top8, and a2_labeled collapses to 12.50%.
```

Decision:

```text
Keep Dynamic Update as secondary result plus failure analysis.
Do not tune v0.4 further on this held-out run.
Plan V1 around stronger slot extraction, NLI/verifier, or multi-memory synthesis.
```

Memory Boundary:

```text
A2 is not materially worse than raw/topk at answer level.
No controller-level abstain collapse was observed.
```

MemOS:

```text
External-backend validation remains blocked by endpoint availability.
Proceed with frozen offline retrieval proxy for the current stage.
```
