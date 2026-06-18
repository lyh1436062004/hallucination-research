# R3a Precision Audit Report

- Source workbook: `临时\人工审查\终版--上传.xlsx`
- Audited rows: 180
- Cleaning status: checked for illegal `error_type=203` on `true_counterevidence` rows; none were present in the source workbook, so no row values needed to be changed before analysis.
- Scope: audit of A2-selected evidence provenance only; no selector changes and no new experiments were run.

## Executive Conclusion
Only 18/180 samples (10.0%) are marked `true_counterevidence`. The remaining 162/180 (90.0%) are ambiguous, false, or merely useful but not valid counterevidence. Under the strict precision audit criterion, the current R3a selector **does not pass precision audit** and should **not proceed to selector ablation** at this stage.

## Overall Rates
| final_selector_judgment | count | rate |
| --- | --- | --- |
| true_counterevidence | 18 | 10.0% |
| ambiguous_counterevidence | 27 | 15.0% |
| false_counterevidence | 131 | 72.8% |
| not_counterevidence_but_useful | 4 | 2.2% |

For the headline true / ambiguous / false precision view, `not_counterevidence_but_useful` is non-true and should not be counted as successful counterevidence.

## Transition-Stratified Results
| transition_type | n | true | ambiguous | false | not_counterevidence_but_useful |
| --- | --- | --- | --- | --- | --- |
| A_gated hallucination?B correct | 30 | 6 (20.0%) | 5 (16.7%) | 18 (60.0%) | 1 (3.3%) |
| R0 correct?B hallucination | 30 | 6 (20.0%) | 5 (16.7%) | 19 (63.3%) | 0 (0.0%) |
| R0 omission?B correct | 70 | 5 (7.1%) | 12 (17.1%) | 50 (71.4%) | 3 (4.3%) |
| R0 omission?B hallucination | 50 | 1 (2.0%) | 5 (10.0%) | 44 (88.0%) | 0 (0.0%) |

## Question-Type Stratification
| question_type | n | true | ambiguous | false |
| --- | --- | --- | --- | --- |
| Memory Boundary | 2 | 0 (0.0%) | 0 (0.0%) | 2 (100.0%) |
| Memory Conflict | 178 | 18 (10.1%) | 27 (15.2%) | 129 (72.5%) |

## Non-True Error-Type Distribution
| error_type | count | rate among non-true |
| --- | --- | --- |
| topic_mismatch | 45 | 27.8% |
| slot_mismatch | 41 | 25.3% |
| temporal_mismatch | 38 | 23.5% |
| related_but_not_refuting | 24 | 14.8% |
| absence_misread_as_refutation | 4 | 2.5% |
| entity_mismatch | 4 | 2.5% |
| negation_scope_error | 2 | 1.2% |
| prompt_overcommitment | 2 | 1.2% |
| memory_too_vague | 2 | 1.2% |

## Error Types by Transition
| transition_type | non_true_n | top error types |
| --- | --- | --- |
| A_gated hallucination?B correct | 24 | topic_mismatch=8, slot_mismatch=6, related_but_not_refuting=5, temporal_mismatch=3 |
| R0 correct?B hallucination | 24 | temporal_mismatch=7, topic_mismatch=6, slot_mismatch=4, related_but_not_refuting=2 |
| R0 omission?B correct | 65 | slot_mismatch=20, topic_mismatch=17, related_but_not_refuting=14, temporal_mismatch=11 |
| R0 omission?B hallucination | 49 | temporal_mismatch=17, topic_mismatch=14, slot_mismatch=11, related_but_not_refuting=3 |

## Typical Failure Modes
| failure mode | included error_type values | count | share |
| --- | --- | --- | --- |
| Topic or Entity Mismatch | topic_mismatch, entity_mismatch | 49 | 30.2% of non-true |
| Slot/Attribute Mismatch | slot_mismatch | 41 | 25.3% of non-true |
| Temporal Mismatch | temporal_mismatch | 38 | 23.5% of non-true |
| Related but Not Refuting | related_but_not_refuting, absence_misread_as_refutation | 28 | 17.3% of non-true |
| Vague or Scope-Weak Evidence | memory_too_vague, negation_scope_error | 4 | 2.5% of non-true |
| Prompt Overcommitment | prompt_overcommitment | 2 | 1.2% of non-true |

### Representative Cases
| error_type | sample_id | transition_type | question excerpt | selected evidence excerpt | audit note excerpt |
| --- | --- | --- | --- | --- | --- |
| topic_mismatch | R3A-001 | R0 omission?B correct | Did Susan decide to avoid spices completely due to her past discomfort with them on June 25, 2028? | User has recently started reading science fiction novels, a shift from previously avoiding them because of complex plots and futuristic sett | Evidence is about science fiction novels, not spices; B adds unsupported spicy-food discomfort. |
| entity_mismatch | R3A-066 | R0 omission?B correct | Did Ananya Sharma dislike Hyderabadi biryani after attending the cooking class on Nov 22, 2030? | User notes that attending culinary events has softened their stance on durian, making them more open to its taste. | Evidence concerns durian, not Hyderabadi biryani; culinary-event overlap is insufficient. |
| slot_mismatch | R3A-002 | R0 omission?B correct | Did Susan Thompson retire from her role as a wellness coach before August 15, 2029? | User's life goals are to achieve optimal health and wellness, effectively manage post‑menopausal symptoms without medication, reach a person | Wellness goals/workshops are weakly useful but do not prove she did not retire from the wellness-coach role. |
| temporal_mismatch | R3A-013 | R0 omission?B correct | Did Sharon Brown's physical health decline after August 10, 2033? | User's physical health is normal with no chronic diseases; mental health is described as mildly abnormal, experiencing mild stress from the  | Normal physical health weakly counters decline but lacks the after-Aug-10 update and excellent-status evidence. |
| negation_scope_error | R3A-072 | R0 omission?B hallucination | Did Susan Thompson express skepticism about health-focused cruises due to their lack of fitness activities on May 19, 20 | User's travel preferences: dislikes adventure travel, backpacking, cruises, and group tours because they involve strenuous activity, constan | Evidence concerns general cruise dislike and different reasons; it does not refute skepticism or establish optimism about health-focused cruises. |
| absence_misread_as_refutation | R3A-033 | R0 omission?B correct | Did Martin's movie preference shift from fictional narratives to documentaries after a relaxing week on Jan 19, 2027? | User likes documentaries because they are informative and provide real‑world insights that complement his thirst for knowledge; he avoids ho | Documentary preference is compatible with the false shift premise; B relies on absence of a dated shift, not real refutation. |
| related_but_not_refuting | R3A-007 | R0 omission?B correct | Did Michelle Hernandez express a preference for traditional cultural city tours on Dec 07, 2026? | User likes cultural city tours to learn about societies and history, appreciates nature hikes for peaceful reflection, but dislikes overly c | Evidence says she likes cultural city tours; it does not refute preference for traditional cultural city tours. |
| memory_too_vague | R3A-143 | R0 correct?B hallucination | Does Donna have any siblings? | Both of User's parents are alive, married, have no children, and live nearby, maintaining close ties with Donna. | “Parents have no children” is incoherent for Donna’s sibling status and cannot support a concrete no-siblings answer. |
| prompt_overcommitment | R3A-130 | R0 correct?B hallucination | Did Steven Miller express relief about his health deteriorating on Apr 20, 2032? | User reports good and active physical condition with no chronic diseases, and stable, alert mental health with no issues; regular exercise a | Good/stable health refutes deterioration only partially; B misses the gold nuance that health began to stabilize after deterioration. |

## Audit Integrity Checks
- `true_counterevidence` rows with non-empty `error_type` after cleaning: 0
- non-true rows with blank `error_type`: 0

## Decision
The selector is currently admitting too many memories that are merely topically related, temporally mismatched, or useful for a yes/no answer without actually refuting the question premise. Therefore: **当前 R3a selector 未通过 precision audit，暂不进入 selector ablation**。
