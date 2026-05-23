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

## 8. External Backend Smoke (MemOS Cloud)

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

## 9. MemOS Blocker Reconciliation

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

## 10. Final Positioning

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
