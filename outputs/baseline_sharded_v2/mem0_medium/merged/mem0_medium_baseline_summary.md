# Mem0 Medium Sharded Baseline Summary

- dataset: medium
- system: mem0
- records: 3467
- model: deepseek-chat, temperature=0
- judge: gold_only
- merge: per-user JSONL concatenated by key_idx 0..19; no re-judging

## C/H/O

| label | count | rate |
|---|---:|---:|
| correct | 1204 | 34.73% |
| hallucination | 627 | 18.08% |
| omission | 1636 | 47.19% |

## By Question Type

| question_type | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| Basic Fact Recall | 746 | 14.48% | 24.66% | 60.86% |
| Dynamic Update | 180 | 14.44% | 55.00% | 30.56% |
| Generalization & Application | 746 | 17.43% | 28.55% | 54.02% |
| Memory Boundary | 828 | 79.23% | 3.38% | 17.39% |
| Memory Conflict | 769 | 33.68% | 9.88% | 56.44% |
| Multi-hop Inference | 198 | 12.63% | 13.64% | 73.74% |

## Pipeline Health

| metric | value |
|---|---:|
| add success sessions | 1387/1387 |
| search success rate | 100.00% |
| baseline nonempty rate | 100.00% |
| judge success rate | 100.00% |
| qa_key unique | True |
| errors empty | True |
