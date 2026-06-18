# Supermemory Medium Baseline Summary

- dataset: medium
- namespace: per-key `_supermemory_medium_keyNN_base_v2`
- records: 3467
- model: deepseek-chat, temperature=0
- judge: gold_only

## C/H/O

| label | count | rate |
|---|---:|---:|
| correct | 1339 | 38.62% |
| hallucination | 1641 | 47.33% |
| omission | 487 | 14.05% |

## By Question Type

| question_type | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| Basic Fact Recall | 746 | 14.08% | 77.75% | 8.18% |
| Dynamic Update | 180 | 9.44% | 67.22% | 23.33% |
| Generalization & Application | 746 | 44.37% | 48.53% | 7.10% |
| Memory Boundary | 828 | 44.32% | 34.06% | 21.62% |
| Memory Conflict | 769 | 58.78% | 25.10% | 16.12% |
| Multi-hop Inference | 198 | 33.84% | 52.02% | 14.14% |

## Pipeline Health

| metric | value |
|---|---:|
| add success rate | 100.00% (1387/1387) |
| search success rate | 13.67% |
| baseline nonempty rate | 100.00% |
| judge success rate | 100.00% |
