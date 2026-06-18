# memos Long Baseline Summary

- dataset: long
- namespace suffix: `_long_base_v1`
- records: 3467
- model: deepseek-chat, temperature=0
- judge: gold_only

## C/H/O

| label | count | rate |
|---|---:|---:|
| correct | 2258 | 65.13% |
| hallucination | 850 | 24.52% |
| omission | 359 | 10.35% |

## By Question Type

| question_type | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| Basic Fact Recall | 746 | 51.21% | 33.78% | 15.01% |
| Dynamic Update | 180 | 42.78% | 48.89% | 8.33% |
| Generalization & Application | 746 | 58.18% | 37.53% | 4.29% |
| Memory Boundary | 828 | 74.52% | 5.92% | 19.57% |
| Memory Conflict | 769 | 84.53% | 14.30% | 1.17% |
| Multi-hop Inference | 198 | 49.49% | 35.86% | 14.65% |

## Pipeline Health

| metric | value |
|---|---:|
| add success sessions | 2417/2417 |
| add failed sessions | 0 |
| search success rate | 100.00% |
| baseline nonempty rate | 100.00% |
| judge success rate | 100.00% |
| qa done | 3467/3467 |
