# A2 Mini-Eval Mode Comparison

| mode | question_type | n | avg_allowed | avg_blocked | avg_counterevidence | admission_rate | allowed_interference | blocked_interference | insufficient_rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| raw | Dynamic Update | 50 | 20.00 | 0.00 | 0.00 | 100.00% | 447 | 0 | 0.00% |
| raw | Memory Boundary | 50 | 19.90 | 0.00 | 0.00 | 100.00% | 634 | 0 | 0.00% |
| raw | Memory Conflict | 50 | 19.70 | 0.00 | 0.00 | 100.00% | 269 | 0 | 0.00% |
| topk | Dynamic Update | 50 | 8.00 | 0.00 | 0.00 | 40.00% | 147 | 0 | 0.00% |
| topk | Memory Boundary | 50 | 8.00 | 0.00 | 0.00 | 40.20% | 244 | 0 | 0.00% |
| topk | Memory Conflict | 50 | 8.00 | 0.00 | 0.00 | 40.61% | 85 | 0 | 0.00% |
| relevance_tuned | Dynamic Update | 50 | 10.94 | 9.06 | 0.00 | 54.70% | 134 | 313 | 4.00% |
| relevance_tuned | Memory Boundary | 50 | 6.64 | 13.26 | 0.00 | 33.37% | 163 | 471 | 16.00% |
| relevance_tuned | Memory Conflict | 50 | 4.26 | 15.44 | 0.00 | 21.62% | 24 | 245 | 10.00% |
| relevance_top8 | Dynamic Update | 50 | 8.00 | 12.00 | 0.00 | 40.00% | 147 | 300 | 0.00% |
| relevance_top8 | Memory Boundary | 50 | 8.00 | 11.90 | 0.00 | 40.20% | 244 | 390 | 0.00% |
| relevance_top8 | Memory Conflict | 50 | 8.00 | 11.70 | 0.00 | 40.61% | 85 | 184 | 0.00% |
| a2 | Dynamic Update | 50 | 5.56 | 14.44 | 0.00 | 27.80% | 84 | 363 | 0.00% |
| a2 | Memory Boundary | 50 | 4.82 | 15.04 | 0.04 | 24.42% | 107 | 525 | 2.00% |
| a2 | Memory Conflict | 50 | 6.20 | 13.40 | 0.10 | 31.98% | 59 | 210 | 0.00% |

## Notes

- `raw` admits all proxy top-20 retrieved memories.
- `topk` admits only the proxy top-8 retrieved memories.
- `relevance_tuned` uses only retrieval-proxy relevance thresholding, tuned to admit roughly the same number of memories as A2.
- `relevance_top8` applies the relevance threshold and then caps the context at 8 memories.
- `a2` uses the A2 admission controller and may emit counterevidence or insufficient-memory policies.
- `memory_source="interference"` is used only for diagnostics, not as an A2 inference feature.
