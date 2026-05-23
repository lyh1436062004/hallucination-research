# A2 Gold-Answer Coverage Diagnostics

Gold answers are used only for offline diagnostics, not by the A2 controller.

| mode | question_type | n | avg_gold_coverage | low_coverage_rate | avg_context_tokens | insufficient_rate | known_answer_abstain_rate | unknown_answer_abstain_rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| raw | Dynamic Update | 80 | 0.790 | 20.00% | 375.4 | 0.00% | 0.00% | 0.00% |
| raw | Memory Boundary | 80 | 0.165 | 78.75% | 362.5 | 0.00% | 0.00% | 0.00% |
| raw | Memory Conflict | 80 | 0.681 | 12.50% | 377.9 | 0.00% | 0.00% | 0.00% |
| topk | Dynamic Update | 80 | 0.657 | 33.75% | 153.4 | 0.00% | 0.00% | 0.00% |
| topk | Memory Boundary | 80 | 0.152 | 78.75% | 146.5 | 0.00% | 0.00% | 0.00% |
| topk | Memory Conflict | 80 | 0.620 | 21.25% | 159.1 | 0.00% | 0.00% | 0.00% |
| relevance_top8 | Dynamic Update | 80 | 0.657 | 33.75% | 153.4 | 0.00% | 0.00% | 0.00% |
| relevance_top8 | Memory Boundary | 80 | 0.152 | 78.75% | 146.5 | 0.00% | 0.00% | 0.00% |
| relevance_top8 | Memory Conflict | 80 | 0.620 | 21.25% | 159.1 | 0.00% | 0.00% | 0.00% |
| a2 | Dynamic Update | 80 | 0.615 | 38.75% | 181.1 | 0.00% | 0.00% | 0.00% |
| a2 | Memory Boundary | 80 | 0.146 | 78.75% | 164.7 | 0.00% | 0.00% | 0.00% |
| a2 | Memory Conflict | 80 | 0.598 | 27.50% | 213.6 | 0.00% | 0.00% | 0.00% |

## Metric Definitions

- `gold_answer_token_coverage = |tokens(gold_answer) ∩ tokens(context)| / |tokens(gold_answer)|`.
- `low_coverage_rate` uses threshold `< 0.5` by default.
- `known_answer_abstain_rate` is insufficient-memory rate on non-unknown gold answers.
- `unknown_answer_abstain_rate` is insufficient-memory rate on unknown/not-provided gold answers.
