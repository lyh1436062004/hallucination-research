# R3a Auditability Check

Read-only audit of `mem0_medium_ab5.jsonl` and `mem0_medium_ab5_report.md`. I did not perform manual annotation, change the selector, rerun retrieval, or run a new experiment.

## Result

PASS: every B_gated triggered case can be located to A2-selected evidence by `a2_evidence[].memory_id` and `a2_evidence[].memory_text`. The relation statement is also present as `a2_evidence[].relation` for every triggered case.

PARTIAL LIMITATION: the full `raw_memories` array is not present in the AB5 jsonl. The file only stores `n_raw` plus selected evidence. Therefore this audit can verify selected-evidence provenance, but cannot inspect the complete retrieved memory set without another source file.

## Required Fields

| requested item | status | details |
|---|---|---|
| qa_key / id | present | `qa_key` present for 3467/3467; candidate pool also mirrors it as `id`. |
| question | present | 3467/3467 |
| question_type | present | 3467/3467 |
| gold_answer | present | 3467/3467 |
| raw_memories | missing in AB5 output | `raw_memories` absent for 3467/3467; `n_raw` present for 3467/3467. |
| R0 response / label | present | `r0_response`, `r0_label` present for 3467/3467. |
| A_gated response / label | present | `a_gated_response`, `a_gated_label` present for 3467/3467. |
| B_gated response / label | present | `b_gated_response`, `b_gated_label` present for 3467/3467. |
| A2 gate ???? | present | `a2_gate` present for 3467/3467; true for 410. |
| A2 selected evidence id | present for triggered | `a2_evidence[].memory_id` present for 410/410 triggered cases. |
| A2 selected evidence text | present for triggered | `a2_evidence[].memory_text` present for 410/410 triggered cases. |
| A2 relation statement | present for triggered | `a2_evidence[].relation` present for 410/410 triggered cases. |

## Triggered Case Auditability

| check | count | denominator | rate |
|---|---:|---:|---:|
| A2 gate true | 410 | 3467 | 11.83% |
| B_gated triggered mode | 410 | 3467 | 11.83% |
| triggered with nonempty selected evidence | 410 | 410 | 100.00% |
| triggered with selected evidence id | 410 | 410 | 100.00% |
| triggered with selected evidence text | 410 | 410 | 100.00% |
| triggered with relation statement | 410 | 410 | 100.00% |
| triggered with full raw_memories | 0 | 410 | 0.00% |

## Core Number Recalculation

| claim | recomputed | report target | match |
|---|---:|---:|---|
| all | 3467 | 3467 | yes |
| A2 gate | 410 | 410 | yes |
| Memory Conflict gate | 406 | 406 | yes |
| Memory Conflict total | 769 | 769 | yes |
| Dynamic Update gate | 0 | 0 | yes |
| Dynamic Update total | 180 | 180 | yes |
| MC R0-omission gate | 223 | 223 | yes |
| MC R0-omission total | 434 | 434 | yes |

## Audit Candidate Pool

| transition | n |
|---|---:|
| R0 omission ? B_gated correct | 151 |
| R0 omission ? B_gated hallucination | 66 |
| R0 correct ? B_gated hallucination | 30 |
| A_gated hallucination ? B_gated correct | 58 |

Outputs written: `r3a_auditability_check.md`, `r3a_audit_candidate_pool.jsonl`, `field_schema_summary.json`, `transition_counts.md`.
