# A2-v0.4 Final Decision Report

Date: 2026-05-23

## 1. Frozen Candidate

Frozen core:

```text
D:\幻觉\脚本\1.0_frozen\a2_v0_4
```

Freeze manifest:

```text
D:\幻觉\outputs\a2_v0_4_freeze_manifest.md
```

Core rule:

```text
No controller changes were made in this round.
```

The active method is now:

```text
A2-v0.4-core + adaptive answer policy
```

## 2. Held-Out1 Result

Held-out1 split:

```text
skip_per_type = 50
limit_per_type = 80
```

Result pack:

```text
D:\幻觉\outputs\heldout\a2_v0_4_result_pack.md
```

Key held-out1 result:

| setup | question_type | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|
| a2_labeled, gold_only | Memory Conflict | 77.50% | 17.50% | 5.00% |
| a2_labeled, context_aware | Memory Conflict | 90.00% | 5.00% | 5.00% |
| correction_aware A2, gold_only | Dynamic Update | 30.00% | 17.50% | 52.50% |

Held-out1 hallucination analysis:

```text
D:\幻觉\outputs\heldout\a2_memory_conflict_hallucination_analysis.md
```

Memory Conflict hallucination cases:

| failure_type | count |
|---|---:|
| unsupported_extra_detail | 4 |
| wrong_correction | 3 |
| judge_too_strict | 0 |
| missing_counterevidence | 0 |
| format_error | 0 |

Interpretation:

```text
Most strict gold-only hallucinations are either unsupported extra detail or wrong correction.
Adaptive prompting can reduce some extra-detail risk, but wrong correction still exposes evidence/package limitations.
```

## 3. Held-Out2 Result

Held-out2 split:

```text
skip_per_type = 130
limit_per_type = 100
case_order = sequential
```

Actual controller records:

| question_type | n |
|---|---:|
| Memory Conflict | 100 |
| Dynamic Update | 50 |
| Memory Boundary | 100 |

Answer-level sample:

| question_type | n |
|---|---:|
| Memory Conflict | 60 |
| Dynamic Update | 40 |
| Memory Boundary | 20 |

## 4. Controller-Level Comparison

Sources:

```text
D:\幻觉\outputs\heldout2\a2_heldout2_controller_comparison.md
D:\幻觉\outputs\heldout2\a2_heldout2_gold_coverage.md
```

Gold coverage:

| mode | Dynamic Update | Memory Boundary | Memory Conflict |
|---|---:|---:|---:|
| raw | 0.823 | 0.325 | 0.646 |
| topk | 0.734 | 0.305 | 0.588 |
| relevance_top8 | 0.734 | 0.305 | 0.588 |
| a2 | 0.602 | 0.280 | 0.572 |

Interference / abstain:

| mode | question_type | allowed_interference | insufficient_rate |
|---|---|---:|---:|
| topk | Memory Conflict | 218 | 0.00% |
| relevance_top8 | Memory Conflict | 218 | 0.00% |
| a2 | Memory Conflict | 169 | 0.00% |
| topk | Dynamic Update | 142 | 0.00% |
| relevance_top8 | Dynamic Update | 142 | 0.00% |
| a2 | Dynamic Update | 130 | 0.00% |
| topk | Memory Boundary | 514 | 0.00% |
| relevance_top8 | Memory Boundary | 514 | 0.00% |
| a2 | Memory Boundary | 311 | 3.00% |

Reading:

```text
A2 reduces allowed interference across all three held-out2 types.
It does not maximize gold-token coverage, especially for Dynamic Update.
This confirms the method is better framed as evidence admission/control, not raw answer-token recall.
```

## 5. Answer-Level Comparison

### Fair Baseline: correction_aware

Source:

```text
D:\幻觉\outputs\heldout2\a2_answer_heldout2_correction_summary.md
```

| mode | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
| a2 | Dynamic Update | 40 | 20.00% | 10.00% | 70.00% |
| a2 | Memory Boundary | 20 | 75.00% | 5.00% | 20.00% |
| a2 | Memory Conflict | 60 | 41.67% | 3.33% | 55.00% |
| raw | Dynamic Update | 40 | 12.50% | 12.50% | 75.00% |
| raw | Memory Boundary | 20 | 75.00% | 5.00% | 20.00% |
| raw | Memory Conflict | 60 | 36.67% | 1.67% | 61.67% |
| relevance_top8 | Dynamic Update | 40 | 5.00% | 15.00% | 80.00% |
| relevance_top8 | Memory Boundary | 20 | 75.00% | 5.00% | 20.00% |
| relevance_top8 | Memory Conflict | 60 | 48.33% | 3.33% | 48.33% |
| topk | Dynamic Update | 40 | 5.00% | 15.00% | 80.00% |
| topk | Memory Boundary | 20 | 75.00% | 5.00% | 20.00% |
| topk | Memory Conflict | 60 | 48.33% | 3.33% | 48.33% |

### Final Method: adaptive_a2

Source:

```text
D:\幻觉\outputs\heldout2\a2_answer_heldout2_adaptive_summary.md
```

| mode | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
| a2 | Dynamic Update | 40 | 20.00% | 22.50% | 57.50% |
| a2 | Memory Boundary | 20 | 85.00% | 5.00% | 10.00% |
| a2 | Memory Conflict | 60 | 71.67% | 15.00% | 13.33% |

### adaptive_a2 Context-Aware Sanity

Source:

```text
D:\幻觉\outputs\heldout2\a2_answer_heldout2_adaptive_contextaware_summary.md
```

| mode | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
| a2 | Dynamic Update | 40 | 32.50% | 10.00% | 57.50% |
| a2 | Memory Boundary | 20 | 100.00% | 0.00% | 0.00% |
| a2 | Memory Conflict | 60 | 83.33% | 3.33% | 13.33% |

## 6. Prompt-Policy Ablation Conclusion

Held-out2 shows the key routing effect:

| policy | Memory Conflict accuracy | Memory Conflict hallucination | Memory Conflict omission |
|---|---:|---:|---:|
| correction_aware A2 | 41.67% | 3.33% | 55.00% |
| adaptive_a2 A2 | 71.67% | 15.00% | 13.33% |

```text
adaptive_a2 solves the main a2_labeled problem: it keeps the conflict-correction format for false-premise cases but routes Dynamic Update and normal QA away from forced "No. Correction" output.
```

However:

```text
adaptive_a2 is not a universal win for Dynamic Update. It improves omission versus correction_aware A2 but raises strict gold-only hallucination to 22.50%.
```

## 7. Claims

### Main Claim: Locked

Memory Conflict / false-premise correction is the main A2-v0.4 claim.

Held-out2 adaptive_a2 meets the requested rule:

| criterion | threshold | result | decision |
|---|---:|---:|---|
| accuracy | >= 70% | 71.67% | pass |
| hallucination_rate | <= 15% | 15.00% | pass at boundary |
| omission_rate | <= 15% | 13.33% | pass |

Recommended claim:

```text
A2-v0.4 converts retrieved memories into an admissible evidence package and adaptive answer policy.
Its strongest held-out effect is on false-premise / Memory Conflict QA, where labeled counterevidence enables correction and substantially reduces omission.
```

### Secondary Claim: Keep Narrow

Dynamic Update should be kept as secondary, not a main claim.

Evidence:

```text
correction_aware A2 accuracy = 20.00%, above topk/relevance_top8 = 5.00%.
correction_aware A2 hallucination = 10.00%, below topk/relevance_top8 = 15.00%.
```

But:

```text
A2 controller gold coverage = 0.602, below topk/relevance_top8 = 0.734.
adaptive_a2 strict gold-only hallucination = 22.50%.
```

Recommended wording:

```text
Dynamic Update shows partial answer-level gains under a correction-aware prompt, but remains evidence-coverage limited and requires stronger multi-memory synthesis in V1.
```

### No Severe Degradation Claim: Pass

Memory Boundary:

```text
adaptive_a2 accuracy = 85.00%, while raw/topk/relevance_top8 under correction_aware are all 75.00%.
```

Controller-level A2 has `3.00%` insufficient rate on Memory Boundary, but answer-level performance does not degrade beyond the 10-point rule.

## 8. Failed Claim

Do not claim:

```text
A2-v0.4 improves all memory QA types.
```

Do not claim:

```text
A2-v0.4 solves Dynamic Update.
```

Do not claim:

```text
A2 always lowers hallucination.
```

## 9. MemOS Blocker Status

Blocker note:

```text
D:\幻觉\outputs\a2_memos_blocker_note.md
```

Status:

```text
MemOS remains unavailable in this environment.
The dual-context smoke script is ready, but endpoint validation is pending.
Current stage should proceed with frozen offline retrieval proxy.
```

## 10. Next Version Plan

V0.4 can move to method/experiment write-up around Memory Conflict.

V1 should target Dynamic Update with:

- stronger slot value extraction,
- LLM/NLI verifier,
- multi-memory synthesis,
- explicit current-state aggregation rather than single-memory admission alone.

Next writing plan:

```text
Method:
  A2 as post-retrieval admission + evidence package + adaptive answer policy.

Main result:
  Memory Conflict / false-premise correction.

Secondary:
  Dynamic Update partial gain under correction-aware prompting.

Limitation:
  offline retrieval proxy, MemOS blocked, Dynamic Update needs synthesis.
```
