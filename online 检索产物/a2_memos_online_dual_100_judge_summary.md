# MemOS Online Dual Judge Summary

## System Metrics

| system | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---:|---:|---:|---:|---:|
| a2 | Dynamic Update | 3 | 0.00% | 0.00% | 100.00% |
| a2 | Memory Boundary | 47 | 97.87% | 2.13% | 0.00% |
| a2 | Memory Conflict | 50 | 60.00% | 2.00% | 38.00% |
| raw | Dynamic Update | 3 | 0.00% | 0.00% | 100.00% |
| raw | Memory Boundary | 47 | 97.87% | 2.13% | 0.00% |
| raw | Memory Conflict | 50 | 60.00% | 4.00% | 36.00% |

## Paired Comparison

| question_type | raw_correct_a2_correct | raw_wrong_a2_correct | raw_correct_a2_wrong | both_wrong |
|---|---:|---:|---:|---:|
| Dynamic Update | 0 | 0 | 0 | 3 |
| Memory Boundary | 46 | 0 | 0 | 1 |
| Memory Conflict | 27 | 3 | 3 | 17 |

## Judge Health

- judge_success: 100
- judge_fail: 0
- judge_success_rate: 100.00%
