# MemOS Online Dual-Context Summary

## Result Stance

This MemOS Cloud run evaluates whether A2 works when inserted after a real online memory search.
Because each question uses a single shared MemOS retrieval for raw and A2, the raw/A2 difference isolates the post-retrieval context policy within each query.
However, because the memory backend is online and stateful, this run is treated as external backend validation rather than the primary controlled benchmark.

这次在线实验是更真实的 external backend validation；它比之前 smoke 更强；但仍不是替代 held-out2 offline proxy 的主实验。

## Scale

- records: 20
- users_seen: 1
- sessions_added: 15
- memos_api_style: cloud

## Question Types

| question_type | n |
|---|---:|
| Memory Boundary | 12 |
| Memory Conflict | 8 |

## Add/Search Health

| metric | value |
|---|---:|
| add success | 15 |
| add fail | 0 |
| add success rate | 100.00% |
| search success | 20 |
| search fail | 0 |
| search success rate | 100.00% |

## Retrieval Statistics

| metric | value |
|---|---:|
| avg retrieved_count | 7.90 |
| min retrieved_count | 1 |
| max retrieved_count | 13 |
| avg raw_context_tokens | 1089.95 |
| avg a2_context_tokens | 924.95 |
| avg A2 allowed | 2.25 |
| avg A2 blocked | 5.60 |
| avg A2 counterevidence | 0.05 |

## Retry Distribution

| search_retry_count | n |
|---:|---:|
| 0 | 20 |

## Answer/Hash Health

| metric | value | rate |
|---|---:|---:|
| raw_answer nonempty | 20/20 | 100.00% |
| a2_answer nonempty | 20/20 | 100.00% |
| raw/A2 search_response_hash same | 20/20 | 100.00% |

## Judge Health

| metric | value | rate |
|---|---:|---:|
| judge success | 20/20 | 100.00% |

## Answer-Level Result

| system | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
| a2 | Memory Boundary | 12 | 91.67% | 8.33% | 0.00% |
| a2 | Memory Conflict | 8 | 87.50% | 0.00% | 12.50% |
| raw | Memory Boundary | 12 | 91.67% | 8.33% | 0.00% |
| raw | Memory Conflict | 8 | 75.00% | 0.00% | 25.00% |

## Paired Comparison

| question_type | raw_correct_a2_correct | raw_wrong_a2_correct | raw_correct_a2_wrong | both_wrong |
|---|---:|---:|---:|---:|
| Memory Boundary | 11 | 0 | 0 | 1 |
| Memory Conflict | 5 | 2 | 1 | 0 |
