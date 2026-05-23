# A2 Mini-Eval Mode Comparison

| mode | question_type | n | avg_allowed | avg_blocked | avg_counterevidence | admission_rate | allowed_interference | blocked_interference | insufficient_rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| raw | Dynamic Update | 50 | 20.00 | 0.00 | 0.00 | 100.00% | 426 | 0 | 0.00% |
| raw | Memory Boundary | 100 | 19.85 | 0.00 | 0.00 | 100.00% | 1487 | 0 | 0.00% |
| raw | Memory Conflict | 100 | 19.90 | 0.00 | 0.00 | 100.00% | 620 | 0 | 0.00% |
| topk | Dynamic Update | 50 | 8.00 | 0.00 | 0.00 | 40.00% | 142 | 0 | 0.00% |
| topk | Memory Boundary | 100 | 8.00 | 0.00 | 0.00 | 40.30% | 514 | 0 | 0.00% |
| topk | Memory Conflict | 100 | 8.00 | 0.00 | 0.00 | 40.20% | 218 | 0 | 0.00% |
| relevance_top8 | Dynamic Update | 50 | 8.00 | 12.00 | 0.00 | 40.00% | 142 | 284 | 0.00% |
| relevance_top8 | Memory Boundary | 100 | 8.00 | 11.85 | 0.00 | 40.30% | 514 | 973 | 0.00% |
| relevance_top8 | Memory Conflict | 100 | 8.00 | 11.90 | 0.00 | 40.20% | 218 | 402 | 0.00% |
| a2 | Dynamic Update | 50 | 6.58 | 13.42 | 0.00 | 32.90% | 130 | 296 | 0.00% |
| a2 | Memory Boundary | 100 | 5.84 | 14.01 | 0.00 | 29.42% | 311 | 1176 | 3.00% |
| a2 | Memory Conflict | 100 | 6.63 | 13.18 | 0.09 | 33.77% | 169 | 447 | 0.00% |

## Notes

- `raw` admits all proxy top-20 retrieved memories.
- `topk` admits only the proxy top-8 retrieved memories.
- `relevance_tuned` uses only retrieval-proxy relevance thresholding, tuned to admit roughly the same number of memories as A2.
- `relevance_top8` applies the relevance threshold and then caps the context at 8 memories.
- `a2` uses the A2 admission controller and may emit counterevidence or insufficient-memory policies.
- `memory_source="interference"` is used only for diagnostics, not as an A2 inference feature.
