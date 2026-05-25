# A2-v0.4 Final Result Pack

Date: 2026-05-23

## Executive Decision

Main claim:

```text
Memory Conflict / false-premise correction
```

Secondary claim:

```text
Dynamic Update partial gain under correction-aware prompting
```

No severe degradation:

```text
Memory Boundary
```

Failed claims:

```text
A2 does not improve all QA types.
A2 does not solve Dynamic Update.
A2 does not always lower hallucination.
```

## 1. Frozen Candidate

Frozen core:

```text
D:\幻觉\脚本\1.0_frozen\a2_v0_4
```

Freeze manifest source:

```text
D:\幻觉\outputs\a2_v0_4_freeze_manifest.md
```

Frozen files:

- `controller.py`
- `halumem_adapter.py`
- `halumem_offline_minieval.py`
- `halumem_answer_pilot.py`
- `judge_answer_pilot.py`

Freeze rule:

```text
Do not modify controller.py again for v0.4.
```

The final v0.4 method is:

```text
A2-v0.4-core + adaptive answer policy
```

## 2. Final Held-Out Decision

Decision report source:

```text
D:\幻觉\outputs\heldout2\a2_v0_4_final_decision_report.md
```

Held-out2 controller records:

| question_type | n |
|---|---:|
| Memory Conflict | 100 |
| Dynamic Update | 50 |
| Memory Boundary | 100 |

Held-out2 answer sample:

| question_type | n |
|---|---:|
| Memory Conflict | 60 |
| Dynamic Update | 40 |
| Memory Boundary | 20 |

## 3. Controller-Level Result

Gold-answer coverage:

| mode | Dynamic Update | Memory Boundary | Memory Conflict |
|---|---:|---:|---:|
| raw | 0.823 | 0.325 | 0.646 |
| topk | 0.734 | 0.305 | 0.588 |
| relevance_top8 | 0.734 | 0.305 | 0.588 |
| a2 | 0.602 | 0.280 | 0.572 |

Allowed interference:

| mode | Dynamic Update | Memory Boundary | Memory Conflict |
|---|---:|---:|---:|
| topk | 142 | 514 | 218 |
| relevance_top8 | 142 | 514 | 218 |
| a2 | 130 | 311 | 169 |

Interpretation:

```text
A2 lowers admitted interference but does not maximize gold-token coverage.
This is consistent with A2 as evidence admission/control, not a pure recall maximizer.
```

## 4. Answer-Level Result

### Correction-Aware Fair Comparison

Source:

```text
D:\幻觉\outputs\heldout2\a2_answer_heldout2_correction_summary.md
```

| mode | question_type | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|
| raw | Dynamic Update | 12.50% | 12.50% | 75.00% |
| topk | Dynamic Update | 5.00% | 15.00% | 80.00% |
| relevance_top8 | Dynamic Update | 5.00% | 15.00% | 80.00% |
| a2 | Dynamic Update | 20.00% | 10.00% | 70.00% |
| raw | Memory Conflict | 36.67% | 1.67% | 61.67% |
| topk | Memory Conflict | 48.33% | 3.33% | 48.33% |
| relevance_top8 | Memory Conflict | 48.33% | 3.33% | 48.33% |
| a2 | Memory Conflict | 41.67% | 3.33% | 55.00% |

### Adaptive A2 Final Result

Source:

```text
D:\幻觉\outputs\heldout2\a2_answer_heldout2_adaptive_summary.md
```

| mode | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
| a2 | Dynamic Update | 40 | 20.00% | 22.50% | 57.50% |
| a2 | Memory Boundary | 20 | 85.00% | 5.00% | 10.00% |
| a2 | Memory Conflict | 60 | 71.67% | 15.00% | 13.33% |

### Adaptive A2 Context-Aware Sanity

Source:

```text
D:\幻觉\outputs\heldout2\a2_answer_heldout2_adaptive_contextaware_summary.md
```

| mode | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
| a2 | Dynamic Update | 40 | 32.50% | 10.00% | 57.50% |
| a2 | Memory Boundary | 20 | 100.00% | 0.00% | 0.00% |
| a2 | Memory Conflict | 60 | 83.33% | 3.33% | 13.33% |

## 5. Main Claim Evidence

Memory Conflict final criterion:

| criterion | threshold | result | decision |
|---|---:|---:|---|
| accuracy | >= 70% | 71.67% | pass |
| hallucination_rate | <= 15% | 15.00% | pass at boundary |
| omission_rate | <= 15% | 13.33% | pass |

Claim wording:

```text
A2-v0.4 converts retrieved memories into an admissible evidence package and adaptive answer policy.
Its strongest held-out effect is on false-premise / Memory Conflict QA, where labeled counterevidence enables correction and substantially reduces omission.
```

## 6. Secondary Claim Evidence

Dynamic Update is not solved, but correction-aware A2 has a limited answer-level gain:

| mode | Dynamic Update accuracy | hallucination_rate | omission_rate |
|---|---:|---:|---:|
| topk | 5.00% | 15.00% | 80.00% |
| relevance_top8 | 5.00% | 15.00% | 80.00% |
| correction_aware A2 | 20.00% | 10.00% | 70.00% |

Limit:

```text
A2 Dynamic Update gold coverage is 0.602, below topk/relevance_top8 at 0.734.
adaptive_a2 raises strict gold-only hallucination to 22.50%.
```

Claim wording:

```text
Dynamic Update shows partial answer-level gains under correction-aware prompting, but remains evidence-coverage limited and requires stronger multi-memory synthesis in V1.
```

## 7. Memory Conflict Hallucination Analysis

Source:

```text
D:\幻觉\outputs\heldout\a2_memory_conflict_hallucination_analysis.md
```

| failure_type | count |
|---|---:|
| unsupported_extra_detail | 4 |
| wrong_correction | 3 |
| judge_too_strict | 0 |
| missing_counterevidence | 0 |
| format_error | 0 |

Interpretation:

```text
The remaining strict gold-only hallucinations are not primarily format failures.
They come from unsupported extra detail and wrong correction, which should be handled by safety prompting and, later, stronger evidence verification.
```

## 8. Component Ablation on Memory Conflict

Source:

```text
D:\幻觉\outputs\ablation\a2_component_ablation_summary.md
```

| variant | admission | labels | counterevidence_label | adaptive_policy | n | accuracy | hallucination_rate | omission_rate |
|---|---|---|---|---|---:|---:|---:|---:|
| raw | no | no | no | no | 60 | 36.67% | 1.67% | 61.67% |
| topk | no | no | no | no | 60 | 48.33% | 3.33% | 48.33% |
| A2 filtering-only | yes | no | no | no | 60 | 8.33% | 1.67% | 90.00% |
| A2 no-labels | yes | no | no | partial | 60 | 23.33% | 1.67% | 75.00% |
| A2 no-counterevidence-label | yes | partial | no | yes | 60 | 73.33% | 16.67% | 10.00% |
| A2 no-adaptive-policy | yes | yes | yes | no | 60 | 41.67% | 3.33% | 55.00% |
| A2 full | yes | yes | yes | yes | 60 | 71.67% | 15.00% | 13.33% |

Interpretation:

```text
Filtering alone is insufficient for Memory Conflict. Removing all evidence labels sharply increases omission. The adaptive answer policy is the main omission reducer. The isolated counterevidence-label result is mixed: removing the label slightly improves accuracy in this run but raises hallucination above the full A2 rate.
```

Claim boundary:

```text
Component ablations support the claim that A2-v0.4 gains come from evidence packaging plus adaptive answer policy, not from filtering alone. They do not support an over-strong claim that the counterevidence label alone is always the decisive component.
```

## 9. External Backend Smoke (MemOS Cloud)

Sources:

```text
D:\幻觉\outputs\a2_memos_cloud_api_contract.md
D:\幻觉\outputs\a2_memos_cloud_smoke_summary.md
D:\幻觉\outputs\a2_memos_cloud_smoke_dual_judge_summary.md
D:\幻觉\outputs\a2_memos_cloud_raw_response_sample.json
```

Status:

```text
MemOS Cloud add/search has been validated on a small online smoke.
This replaces the earlier local-endpoint blocker for purposes of pipeline feasibility, but it is not a formal full experiment.
```

### Cloud API Contract

MemOS Cloud endpoint:

```text
https://memos.memtensor.cn/api/openmem/v1
```

Cloud add/search paths:

```text
POST /add/message
POST /search/memory
```

Key difference from HaluMem product API:

| dimension | HaluMem product API | MemOS Cloud API |
|---|---|---|
| add path | `/product/add` | `/add/message` |
| search path | `/product/search` | `/search/memory` |
| add success | `message == "Memory added successfully"` | `code == 0` |
| search success | `message == "Search completed successfully"` | `code == 0` |
| memory text | `memory` | `memory_value` |
| relevance score | `score` | `relativity` |
| timestamp | `timestamp` | `create_time` |

The Cloud response is normalized into the HaluMem-compatible shape before A2 is applied.

### Dual-Context Smoke

Implemented pipeline:

```text
same retrieval
  -> raw_context / raw_answer
  -> a2_context / a2_answer
```

Smoke scale:

```text
1-user / 20-QA
```

Smoke sanity:

| metric | value |
|---|---:|
| add success rate | 100% |
| search success rate | 100% |
| avg retrieved memories | 8.3 |
| raw answer non-empty rate | 100% |
| a2 answer non-empty rate | 100% |
| avg A2 allowed | 2.9 |
| avg A2 blocked | 5.4 |
| avg A2 counterevidence | 0.1 |

Smoke judge:

| system | accuracy |
|---|---:|
| raw | 80% |
| a2 | 80% |

Important caveat:

```text
This smoke only validates that the online retrieval -> evidence package -> answer generation pipeline can run.
It is not a formal main experiment and should not be used as a primary efficacy claim.
```

## 10. MemOS Cloud Controlled Online Dual-Context Evaluation

Source:

```text
D:\幻觉\outputs\memos_online\a2_memos_online_dual_100_diagnosis.md
```

Method:

```text
single MemOS online search
  -> same retrieved memories
    -> raw_context -> raw_answer
    -> A2_context  -> A2_answer
```

Scale:

| metric | value |
|---|---:|
| records | 100 |
| users | 3 |
| Dynamic Update | 3 |
| Memory Boundary | 47 |
| Memory Conflict | 50 |
| add success rate | 100% |
| search success rate | 100% |
| raw/A2 shared search_response_hash | 100/100 |
| avg retrieved_count | 9.24 |
| avg A2 counterevidence_count | 0.09 |

Answer-level result:

| question_type | n | raw accuracy | A2 accuracy | raw hallucination | A2 hallucination | raw omission | A2 omission |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dynamic Update | 3 | 0.00% | 0.00% | 0.00% | 0.00% | 100.00% | 100.00% |
| Memory Boundary | 47 | 97.87% | 97.87% | 2.13% | 2.13% | 0.00% | 0.00% |
| Memory Conflict | 50 | 60.00% | 60.00% | 4.00% | 2.00% | 36.00% | 38.00% |

Memory Conflict paired outcome:

| paired_outcome | n |
|---|---:|
| raw_correct_a2_correct | 27 |
| raw_wrong_a2_correct | 3 |
| raw_correct_a2_wrong | 3 |
| both_wrong | 17 |

Counterevidence diagnosis:

| group | n | raw accuracy | A2 accuracy | raw hallucination | A2 hallucination | raw omission | A2 omission |
|---|---:|---:|---:|---:|---:|---:|---:|
| counterevidence_count = 0 | 94 | 76.60% | 75.53% | 3.19% | 2.13% | 20.21% | 22.34% |
| counterevidence_count > 0 | 6 | 66.67% | 83.33% | 0.00% | 0.00% | 33.33% | 16.67% |

Interpretation:

```text
This run verifies online insertion and shared-retrieval dual-context evaluation on MemOS Cloud.
It does not show a stable accuracy gain over raw in the 100-QA sample.
A2 slightly reduces hallucination in Memory Conflict but slightly increases omission.
The result is used as external backend validation, not as the primary controlled benchmark.
```

Chinese interpretation:

```text
该在线结果说明 A2 能插进真实 MemOS 检索后，并能在同一次 retrieval 上与 raw 做公平对比；但 100-QA 结果是中性的，不支持把 MemOS online 作为主效果证据。
```

Decision:

```text
MemOS online controlled dual-context: engineering success, neutral efficacy result.
Dynamic Update n = 3, so this online run cannot evaluate Dynamic Update.
```

## 11. MemOS Blocker Reconciliation

Earlier blocker note:

```text
D:\幻觉\outputs\a2_memos_blocker_note.md
```

Current reconciled status:

```text
Local self-hosted MemOS product API remains unavailable.
MemOS Cloud API has passed a small online smoke.
Therefore, external-backend feasibility is now partially validated through Cloud, while formal experiments remain based on the frozen offline retrieval proxy.
```

## 12. Final Positioning

A2-v0.4 should be written as:

```text
post-retrieval evidence admission for memory-conflict hallucination mitigation
```

Recommended writing path:

```text
Abstract
Introduction
Method
Experiments
Limitations
```

Recommended V1 path:

```text
LLM/NLI verifier
current-state aggregator
multi-memory synthesis
stronger slot-value extraction
```
