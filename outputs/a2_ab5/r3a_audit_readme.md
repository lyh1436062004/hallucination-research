# R3a Human Audit Annotation Package

This package was generated from the existing `r3a_audit_candidate_pool.jsonl` and `mem0_medium_ab5.jsonl`. No automatic human-label fields were filled, no selector was changed, and no new experiment was run.

## Files

- `r3a_audit_sample.jsonl`: sampled audit cases with model outputs, labels, judge rationales, and blank annotation fields.
- `r3a_audit_annotations_template.csv`: spreadsheet-friendly annotation template with the same sampled cases.
- `r3a_audit_readme.md`: this guide.

## Sampling

- Random seed: `20260617`.
- Sampling was stratified by transition type. Rows within each stratum were sampled without replacement, except the 30-case stratum which was included in full.

| transition | available | requested | selected |
|---|---:|---:|---:|
| R0 omission?B correct | 151 | 70 | 70 |
| R0 omission?B hallucination | 66 | 50 | 50 |
| R0 correct?B hallucination | 30 | 30 | 30 |
| A_gated hallucination?B correct | 58 | 30 | 30 |
| **Total** |  |  | **180** |

## Case Fields

Each sample includes `qa_key`, `transition_type`, `question`, `question_type`, `gold_answer`, A2 selected evidence `id/text/relation`, R0/A_gated/B_gated responses and labels, plus judge rationales from the original AB5 output.

## Annotation Fields

`same_topic` has been filled by comparing `question` against `a2_selected_evidence_text` using yes / partial / no. The remaining annotation fields are intentionally left blank until further human review.

- `same_topic`
- `refutes_premise`
- `current_enough`
- `sufficient_for_answer`
- `llm_overcommitment`
- `judge_issue`
- `final_selector_judgment`
- `error_type`
- `notes`

## Important Limitation

The upstream AB5 jsonl does not contain the full `raw_memories` array. It contains `n_raw` and the A2-selected evidence (`memory_id`, `memory_text`, `relation`). Therefore this package supports audit of selected-evidence provenance, but not full retriever-context inspection from these files alone.
