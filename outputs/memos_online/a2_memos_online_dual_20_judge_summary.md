# MemOS Online Dual Judge Summary

## System Metrics

| system | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---:|---:|---:|---:|---:|
| a2 | Memory Boundary | 12 | 91.67% | 8.33% | 0.00% |
| a2 | Memory Conflict | 8 | 87.50% | 0.00% | 12.50% |
| raw | Memory Boundary | 12 | 91.67% | 8.33% | 0.00% |
| raw | Memory Conflict | 8 | 75.00% | 0.00% | 25.00% |

## Paired Comparison

| question_type | raw_correct_a2_correct | raw_wrong_a2_correct | raw_correct_a2_wrong | both_wrong |
|---|---:|---:|---:|---:|
| Memory Boundary | 11 | 0 | 0 | 1 |
| Memory Conflict | 5 | 2 | 1 | 0 |

## Judge Health

- judge_success: 20
- judge_fail: 0
- judge_success_rate: 100.00%
