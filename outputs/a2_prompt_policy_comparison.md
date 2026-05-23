# A2 Prompt Policy Comparison

| prompt_policy | mode | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---|---:|---:|---:|---:|
| a2_labeled | a2 | Dynamic Update | 30 | 30.00% | 6.67% | 63.33% |
| a2_labeled | a2 | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| a2_labeled | a2 | Memory Conflict | 30 | 83.33% | 10.00% | 6.67% |
| a2_labeled | raw | Dynamic Update | 30 | 16.67% | 13.33% | 70.00% |
| a2_labeled | raw | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| a2_labeled | raw | Memory Conflict | 30 | 26.67% | 3.33% | 70.00% |
| a2_labeled | relevance_top8 | Dynamic Update | 30 | 20.00% | 23.33% | 56.67% |
| a2_labeled | relevance_top8 | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| a2_labeled | relevance_top8 | Memory Conflict | 30 | 26.67% | 0.00% | 73.33% |
| a2_labeled | relevance_tuned | Dynamic Update | 30 | 16.67% | 20.00% | 63.33% |
| a2_labeled | relevance_tuned | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| a2_labeled | relevance_tuned | Memory Conflict | 30 | 30.00% | 6.67% | 63.33% |
| a2_labeled | topk | Dynamic Update | 30 | 16.67% | 26.67% | 56.67% |
| a2_labeled | topk | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| a2_labeled | topk | Memory Conflict | 30 | 26.67% | 0.00% | 73.33% |
| correction_aware | a2 | Dynamic Update | 30 | 36.67% | 3.33% | 60.00% |
| correction_aware | a2 | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| correction_aware | a2 | Memory Conflict | 30 | 36.67% | 3.33% | 60.00% |
| correction_aware | raw | Dynamic Update | 30 | 16.67% | 13.33% | 70.00% |
| correction_aware | raw | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| correction_aware | raw | Memory Conflict | 30 | 26.67% | 3.33% | 70.00% |
| correction_aware | relevance_top8 | Dynamic Update | 30 | 16.67% | 26.67% | 56.67% |
| correction_aware | relevance_top8 | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| correction_aware | relevance_top8 | Memory Conflict | 30 | 26.67% | 3.33% | 70.00% |
| correction_aware | relevance_tuned | Dynamic Update | 30 | 16.67% | 20.00% | 63.33% |
| correction_aware | relevance_tuned | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| correction_aware | relevance_tuned | Memory Conflict | 30 | 30.00% | 6.67% | 63.33% |
| correction_aware | topk | Dynamic Update | 30 | 13.33% | 26.67% | 60.00% |
| correction_aware | topk | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| correction_aware | topk | Memory Conflict | 30 | 26.67% | 0.00% | 73.33% |
| generic | a2 | Dynamic Update | 30 | 30.00% | 3.33% | 66.67% |
| generic | a2 | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| generic | a2 | Memory Conflict | 30 | 0.00% | 3.33% | 96.67% |
| generic | raw | Dynamic Update | 30 | 13.33% | 13.33% | 73.33% |
| generic | raw | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| generic | raw | Memory Conflict | 30 | 0.00% | 0.00% | 100.00% |
| generic | relevance_top8 | Dynamic Update | 30 | 20.00% | 16.67% | 63.33% |
| generic | relevance_top8 | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| generic | relevance_top8 | Memory Conflict | 30 | 0.00% | 0.00% | 100.00% |
| generic | relevance_tuned | Dynamic Update | 30 | 13.33% | 16.67% | 70.00% |
| generic | relevance_tuned | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| generic | relevance_tuned | Memory Conflict | 30 | 0.00% | 0.00% | 100.00% |
| generic | topk | Dynamic Update | 30 | 20.00% | 16.67% | 63.33% |
| generic | topk | Memory Boundary | 10 | 90.00% | 0.00% | 10.00% |
| generic | topk | Memory Conflict | 30 | 0.00% | 0.00% | 100.00% |

## Notes

- `generic`: all modes use the old concise Unknown-oriented prompt.
- `correction_aware`: all modes may correct false premises using their supplied context.
- `a2_labeled`: A2 uses ADMISSIBLE_MEMORY / COUNTEREVIDENCE labels with a strict output format; non-A2 modes use correction-aware prompting.
