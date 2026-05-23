# A2 Gold-Answer Coverage Diagnostics

Gold answers are used only for offline diagnostics, not by the A2 controller.

| mode | question_type | n | avg_gold_coverage | low_coverage_rate | avg_context_tokens | insufficient_rate | known_answer_abstain_rate | unknown_answer_abstain_rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| raw | Dynamic Update | 50 | 0.736 | 20.00% | 364.5 | 0.00% | 0.00% | 0.00% |
| raw | Memory Boundary | 50 | 0.328 | 54.00% | 325.0 | 0.00% | 0.00% | 0.00% |
| raw | Memory Conflict | 50 | 0.710 | 6.00% | 345.2 | 0.00% | 0.00% | 0.00% |
| topk | Dynamic Update | 50 | 0.620 | 34.00% | 149.3 | 0.00% | 0.00% | 0.00% |
| topk | Memory Boundary | 50 | 0.288 | 60.00% | 133.5 | 0.00% | 0.00% | 0.00% |
| topk | Memory Conflict | 50 | 0.672 | 12.00% | 145.4 | 0.00% | 0.00% | 0.00% |
| relevance_tuned | Dynamic Update | 50 | 0.654 | 28.00% | 204.1 | 4.00% | 4.00% | 0.00% |
| relevance_tuned | Memory Boundary | 50 | 0.242 | 66.00% | 111.0 | 16.00% | 0.00% | 16.00% |
| relevance_tuned | Memory Conflict | 50 | 0.551 | 32.00% | 89.2 | 10.00% | 10.00% | 0.00% |
| relevance_top8 | Dynamic Update | 50 | 0.620 | 34.00% | 149.3 | 0.00% | 0.00% | 0.00% |
| relevance_top8 | Memory Boundary | 50 | 0.288 | 60.00% | 133.5 | 0.00% | 0.00% | 0.00% |
| relevance_top8 | Memory Conflict | 50 | 0.672 | 12.00% | 145.4 | 0.00% | 0.00% | 0.00% |
| a2 | Dynamic Update | 50 | 0.510 | 46.00% | 157.7 | 0.00% | 0.00% | 0.00% |
| a2 | Memory Boundary | 50 | 0.262 | 62.00% | 125.7 | 2.00% | 0.00% | 2.00% |
| a2 | Memory Conflict | 50 | 0.613 | 20.00% | 175.9 | 0.00% | 0.00% | 0.00% |

## Metric Definitions

- `gold_answer_token_coverage = |tokens(gold_answer) ∩ tokens(context)| / |tokens(gold_answer)|`.
- `low_coverage_rate` uses threshold `< 0.5` by default.
- `known_answer_abstain_rate` is insufficient-memory rate on non-unknown gold answers.
- `unknown_answer_abstain_rate` is insufficient-memory rate on unknown/not-provided gold answers.
