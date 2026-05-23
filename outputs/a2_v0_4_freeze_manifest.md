# A2-v0.4 Freeze Manifest

Date: 2026-05-23

## Frozen Candidate

Frozen source directory:

```text
D:\幻觉\脚本\1.0_frozen\a2_v0_4
```

Frozen files:

- `controller.py`
- `halumem_adapter.py`
- `halumem_offline_minieval.py`
- `halumem_answer_pilot.py`
- `judge_answer_pilot.py`

Working controller source at freeze time:

```text
D:\幻觉\脚本\1.0\a2\controller.py
```

## v4 Controller Diagnostics

Source:

```text
D:\幻觉\outputs\a2_minieval_a2_v4_summary.md
```

| question_type | n | avg_allowed | avg_blocked | avg_counterevidence | admission_rate | block_rate | allowed_interference | blocked_interference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dynamic Update | 50 | 6.30 | 13.70 | 0.00 | 31.50% | 68.50% | 91 | 356 |
| Memory Boundary | 50 | 4.86 | 15.00 | 0.04 | 24.62% | 75.38% | 109 | 523 |
| Memory Conflict | 50 | 6.38 | 13.22 | 0.10 | 32.89% | 67.11% | 60 | 209 |

## v4 Coverage

Source:

```text
D:\幻觉\outputs\a2_gold_coverage_comparison_v4.md
```

| mode | question_type | n | avg_gold_coverage | low_coverage_rate | avg_context_tokens | insufficient_rate |
|---|---|---:|---:|---:|---:|---:|
| a2 | Dynamic Update | 50 | 0.585 | 38.00% | 177.4 | 0.00% |
| a2 | Memory Boundary | 50 | 0.262 | 62.00% | 126.8 | 2.00% |
| a2 | Memory Conflict | 50 | 0.623 | 18.00% | 182.6 | 0.00% |

## v4 Answer Pilot

### correction_aware + gold_only

Source:

```text
D:\幻觉\outputs\a2_answer_pilot_v4_correction_summary.md
```

| mode | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
| a2 | Dynamic Update | 30 | 33.33% | 10.00% | 56.67% |
| a2 | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| a2 | Memory Conflict | 30 | 33.33% | 6.67% | 60.00% |

### a2_labeled + gold_only

Source:

```text
D:\幻觉\outputs\a2_answer_pilot_v4_a2labeled_summary.md
```

| mode | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
| a2 | Dynamic Update | 30 | 36.67% | 20.00% | 43.33% |
| a2 | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| a2 | Memory Conflict | 30 | 76.67% | 16.67% | 6.67% |

### a2_labeled + context_aware sanity

Source:

```text
D:\幻觉\outputs\a2_answer_pilot_v4_a2labeled_contextaware_summary.md
```

| mode | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
| a2 | Dynamic Update | 30 | 46.67% | 13.33% | 40.00% |
| a2 | Memory Boundary | 10 | 100.00% | 0.00% | 0.00% |
| a2 | Memory Conflict | 30 | 90.00% | 3.33% | 6.67% |

## Known Issues

- Dynamic Update answer-layer gold-only remains unstable.
- Dynamic Update residual failures are concentrated in fine-grained slot value extraction, context-budget tail preservation, and compound gold answers.
- MemOS endpoint is unavailable: local `127.0.0.1:8001` is not listening, and the configured online endpoint is not reachable from the current environment.

## Freeze Rule

Do not modify `D:\幻觉\脚本\1.0\a2\controller.py` again unless held-out evidence shows the same failure pattern and the next command explicitly authorizes a new controller revision.
