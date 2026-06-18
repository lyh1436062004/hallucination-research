# memos Medium Baseline Summary

- dataset: medium
- namespace suffix: `_base_v1`
- records: 3467
- model: deepseek-chat, temperature=0
- judge: gold_only

## C/H/O

| label | count | rate |
|---|---:|---:|
| correct | 2270 | 65.47% |
| hallucination | 848 | 24.46% |
| omission | 349 | 10.07% |

## By Question Type

| question_type | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| Basic Fact Recall | 746 | 50.54% | 34.32% | 15.15% |
| Dynamic Update | 180 | 43.33% | 43.89% | 12.78% |
| Generalization & Application | 746 | 59.92% | 37.27% | 2.82% |
| Memory Boundary | 828 | 74.88% | 7.49% | 17.63% |
| Memory Conflict | 769 | 84.53% | 13.91% | 1.56% |
| Multi-hop Inference | 198 | 49.49% | 33.33% | 17.17% |

## Pipeline Health

| metric | value |
|---|---:|
| add success sessions | 1387/1387 |
| add failed sessions | 0 |
| search success rate | 100.00% |
| baseline nonempty rate | 100.00% |
| judge success rate | 100.00% |
| qa done | 3467/3467 |
