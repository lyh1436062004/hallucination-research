# A2-v0.4 Tables for Paper

Date: 2026-05-23

## Table 1: Controller-Level Held-Out2 Comparison

Purpose:

```text
Show that A2 reduces admitted interference but is not a raw recall maximizer.
```

| mode | Dynamic Update gold coverage | Memory Conflict gold coverage | Dynamic Update allowed interference | Memory Conflict allowed interference |
|---|---:|---:|---:|---:|
| raw | 0.823 | 0.646 | 426 | 620 |
| topk | 0.734 | 0.588 | 142 | 218 |
| relevance_top8 | 0.734 | 0.588 | 142 | 218 |
| A2 | 0.602 | 0.572 | 130 | 169 |

Takeaway:

```text
A2 admits less interference than top-k/relevance-only, especially in Memory Conflict, but gives up some gold-token coverage.
```

## Table 2: Answer-Level Correction-Aware Fair Comparison

Purpose:

```text
Compare all modes under the same correction-aware answer instruction.
```

| mode | Dynamic Update accuracy | Dynamic Update hallucination | Memory Conflict accuracy | Memory Conflict omission |
|---|---:|---:|---:|---:|
| raw | 12.50% | 12.50% | 36.67% | 61.67% |
| topk | 5.00% | 15.00% | 48.33% | 48.33% |
| relevance_top8 | 5.00% | 15.00% | 48.33% | 48.33% |
| A2 | 20.00% | 10.00% | 41.67% | 55.00% |

Takeaway:

```text
Under a shared prompt, A2 gives a Dynamic Update answer-level gain but does not solve Memory Conflict without adaptive evidence-policy routing.
```

## Table 3: adaptive_a2 Final Result

Purpose:

```text
Report the final A2-v0.4 method.
```

| question_type | n | accuracy | hallucination_rate | omission_rate | decision |
|---|---:|---:|---:|---:|---|
| Memory Conflict | 60 | 71.67% | 15.00% | 13.33% | main claim |
| Dynamic Update | 40 | 20.00% | 22.50% | 57.50% | failure / secondary only |
| Memory Boundary | 20 | 85.00% | 5.00% | 10.00% | no severe degradation |

Takeaway:

```text
adaptive_a2 clears the final Memory Conflict threshold but should not be presented as a universal QA improvement.
```

## Table 4: Memory Conflict Hallucination Failure Analysis

Purpose:

```text
Explain why strict gold-only hallucination remains at the boundary.
```

| failure_type | count | implication |
|---|---:|---|
| unsupported_extra_detail | 4 | safety prompting can help |
| wrong_correction | 3 | evidence verification / retrieval still matters |
| judge_too_strict | 0 | not mainly a judge artifact |
| missing_counterevidence | 0 | not mainly absent counterevidence labels |
| format_error | 0 | not mainly output-format failure |

Takeaway:

```text
Residual errors are content-grounding errors, not format errors. V1 should add verifier or stronger evidence checks rather than more output formatting.
```

## Optional Table 5: MemOS Cloud Smoke Sanity

Purpose:

```text
Show external backend feasibility without treating smoke as formal efficacy evidence.
```

| metric | value |
|---|---:|
| smoke scale | 1-user / 20-QA |
| add success rate | 100% |
| search success rate | 100% |
| average retrieved memories | 8.3 |
| raw answer non-empty rate | 100% |
| A2 answer non-empty rate | 100% |
| raw smoke judge accuracy | 80% |
| A2 smoke judge accuracy | 80% |

Takeaway:

```text
MemOS Cloud smoke validates online pipeline closure only; it is not a main experiment result.
```
