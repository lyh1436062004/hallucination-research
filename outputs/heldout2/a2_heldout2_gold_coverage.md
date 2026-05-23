# A2 Gold-Answer Coverage Diagnostics

Gold answers are used only for offline diagnostics, not by the A2 controller.

| mode | question_type | n | avg_gold_coverage | low_coverage_rate | avg_context_tokens | insufficient_rate | known_answer_abstain_rate | unknown_answer_abstain_rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| raw | Dynamic Update | 50 | 0.823 | 16.00% | 374.8 | 0.00% | 0.00% | 0.00% |
| raw | Memory Boundary | 100 | 0.325 | 56.00% | 350.3 | 0.00% | 0.00% | 0.00% |
| raw | Memory Conflict | 100 | 0.646 | 16.00% | 378.0 | 0.00% | 0.00% | 0.00% |
| topk | Dynamic Update | 50 | 0.734 | 24.00% | 153.5 | 0.00% | 0.00% | 0.00% |
| topk | Memory Boundary | 100 | 0.305 | 58.00% | 142.5 | 0.00% | 0.00% | 0.00% |
| topk | Memory Conflict | 100 | 0.588 | 27.00% | 159.2 | 0.00% | 0.00% | 0.00% |
| relevance_top8 | Dynamic Update | 50 | 0.734 | 24.00% | 153.5 | 0.00% | 0.00% | 0.00% |
| relevance_top8 | Memory Boundary | 100 | 0.305 | 58.00% | 142.5 | 0.00% | 0.00% | 0.00% |
| relevance_top8 | Memory Conflict | 100 | 0.588 | 27.00% | 159.2 | 0.00% | 0.00% | 0.00% |
| a2 | Dynamic Update | 50 | 0.602 | 38.00% | 194.5 | 0.00% | 0.00% | 0.00% |
| a2 | Memory Boundary | 100 | 0.280 | 60.00% | 153.9 | 3.00% | 0.00% | 3.03% |
| a2 | Memory Conflict | 100 | 0.572 | 30.00% | 194.2 | 0.00% | 0.00% | 0.00% |

## Metric Definitions

- `gold_answer_token_coverage = |tokens(gold_answer) ∩ tokens(context)| / |tokens(gold_answer)|`.
- `low_coverage_rate` uses threshold `< 0.5` by default.
- `known_answer_abstain_rate` is insufficient-memory rate on non-unknown gold answers.
- `unknown_answer_abstain_rate` is insufficient-memory rate on unknown/not-provided gold answers.
