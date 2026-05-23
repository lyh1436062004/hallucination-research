# A2 Mini-Eval Mode Comparison

| mode | question_type | n | avg_allowed | avg_blocked | avg_counterevidence | admission_rate | allowed_interference | blocked_interference | insufficient_rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| raw | Dynamic Update | 80 | 20.00 | 0.00 | 0.00 | 100.00% | 630 | 0 | 0.00% |
| raw | Memory Boundary | 80 | 20.00 | 0.00 | 0.00 | 100.00% | 1059 | 0 | 0.00% |
| raw | Memory Conflict | 80 | 19.81 | 0.00 | 0.00 | 100.00% | 428 | 0 | 0.00% |
| topk | Dynamic Update | 80 | 8.00 | 0.00 | 0.00 | 40.00% | 243 | 0 | 0.00% |
| topk | Memory Boundary | 80 | 8.00 | 0.00 | 0.00 | 40.00% | 436 | 0 | 0.00% |
| topk | Memory Conflict | 80 | 8.00 | 0.00 | 0.00 | 40.38% | 144 | 0 | 0.00% |
| relevance_top8 | Dynamic Update | 80 | 8.00 | 12.00 | 0.00 | 40.00% | 243 | 387 | 0.00% |
| relevance_top8 | Memory Boundary | 80 | 8.00 | 12.00 | 0.00 | 40.00% | 436 | 623 | 0.00% |
| relevance_top8 | Memory Conflict | 80 | 8.00 | 11.81 | 0.00 | 40.38% | 144 | 284 | 0.00% |
| a2 | Dynamic Update | 80 | 6.04 | 13.96 | 0.00 | 30.19% | 137 | 493 | 0.00% |
| a2 | Memory Boundary | 80 | 6.04 | 13.95 | 0.01 | 30.25% | 296 | 763 | 0.00% |
| a2 | Memory Conflict | 80 | 7.19 | 12.41 | 0.21 | 37.35% | 123 | 303 | 0.00% |

## Notes

- `raw` admits all proxy top-20 retrieved memories.
- `topk` admits only the proxy top-8 retrieved memories.
- `relevance_tuned` uses only retrieval-proxy relevance thresholding, tuned to admit roughly the same number of memories as A2.
- `relevance_top8` applies the relevance threshold and then caps the context at 8 memories.
- `a2` uses the A2 admission controller and may emit counterevidence or insufficient-memory policies.
- `memory_source="interference"` is used only for diagnostics, not as an A2 inference feature.
