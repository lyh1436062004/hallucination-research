# MemOS Online Dual-Context Summary

## Result Stance

This MemOS Cloud run evaluates whether A2 works when inserted after a real online memory search.
Because each question uses a single shared MemOS retrieval for raw and A2, the raw/A2 difference isolates the post-retrieval context policy within each query.
However, because the memory backend is online and stateful, this run is treated as external backend validation rather than the primary controlled benchmark.

这次在线实验是更真实的 external backend validation；它比之前 smoke 更强；但仍不是替代 held-out2 offline proxy 的主实验。

## Scale

- records: 100
- users_seen: 3
- sessions_added: 88
- memos_api_style: cloud

## Question Types

| question_type | n |
|---|---:|
| Dynamic Update | 3 |
| Memory Boundary | 47 |
| Memory Conflict | 50 |

## Add/Search Health

| metric | value |
|---|---:|
| add success | 88 |
| add fail | 0 |
| add success rate | 100.00% |
| search success | 100 |
| search fail | 0 |
| search success rate | 100.00% |

## Retrieval Statistics

| metric | value |
|---|---:|
| avg retrieved_count | 9.24 |
| min retrieved_count | 1 |
| max retrieved_count | 13 |
| avg raw_context_tokens | 742.87 |
| avg a2_context_tokens | 611.66 |
| avg A2 allowed | 2.54 |
| avg A2 blocked | 6.61 |
| avg A2 counterevidence | 0.09 |

## Retry Distribution

| search_retry_count | n |
|---:|---:|
| 0 | 100 |

## Answer/Hash Health

| metric | value | rate |
|---|---:|---:|
| raw_answer nonempty | 100/100 | 100.00% |
| a2_answer nonempty | 100/100 | 100.00% |
| raw/A2 search_response_hash same | 100/100 | 100.00% |

## Judge Health

| metric | value | rate |
|---|---:|---:|
| judge success | 100/100 | 100.00% |

## Answer-Level Result

| system | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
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
