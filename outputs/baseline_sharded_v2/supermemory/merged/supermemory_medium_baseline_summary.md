# Supermemory Medium Baseline Summary

- dataset: medium
- namespace: per-key `_supermemory_medium_keyNN_base_v2`
- records: 164
- model: deepseek-chat, temperature=0
- judge: gold_only

## C/H/O

| label | count | rate |
|---|---:|---:|
| correct | 57 | 34.76% |
| hallucination | 73 | 44.51% |
| omission | 34 | 20.73% |

## By Question Type

| question_type | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| Basic Fact Recall | 40 | 15.00% | 75.00% | 10.00% |
| Dynamic Update | 6 | 0.00% | 66.67% | 33.33% |
| Generalization & Application | 31 | 51.61% | 35.48% | 12.90% |
| Memory Boundary | 39 | 28.21% | 41.03% | 30.77% |
| Memory Conflict | 39 | 56.41% | 12.82% | 30.77% |
| Multi-hop Inference | 9 | 22.22% | 77.78% | 0.00% |

## Pipeline Health

| metric | value |
|---|---:|
| add success rate | 4.69% (65/1387) |
| search success rate | 20.12% |
| baseline nonempty rate | 100.00% |
| judge success rate | 100.00% |
