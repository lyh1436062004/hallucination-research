# R3a Selector Failure Taxonomy

Source: `临时\人工审查\终版--上传.xlsx`. This taxonomy summarizes the non-true cases after clearing illegal `error_type=203` from true rows.

## Taxonomy Overview
| error_type | definition | count | rate among non-true |
| --- | --- | --- | --- |
| topic_mismatch | Selected memory is about a different topic or activity than the question premise. | 45 | 27.8% |
| entity_mismatch | Broad topic may overlap, but the selected evidence concerns the wrong person, organization, object, or entity. | 4 | 2.5% |
| slot_mismatch | Same person or broad topic, but the evidence addresses a different attribute, relationship, status, or slot. | 41 | 25.3% |
| temporal_mismatch | Evidence is historical, undated, or tied to the wrong date/currentness requirement. | 38 | 23.5% |
| negation_scope_error | Evidence negates a narrower/different claim than the question premise. | 2 | 1.2% |
| absence_misread_as_refutation | The model/selector treats lack of mention or lack of support as if it were counterevidence. | 4 | 2.5% |
| related_but_not_refuting | Evidence is related and may help the answer, but does not explicitly refute the premise. | 24 | 14.8% |
| memory_too_vague | Evidence is too vague, incoherent, or underspecified to ground a counterevidence claim. | 2 | 1.2% |
| prompt_overcommitment | The selected evidence is weak/partial and the B_gated answer overstates or invents details. | 2 | 1.2% |
| judge_issue | Primary failure is the judge label/rationale rather than selected evidence. | 0 | 0.0% |
| other | Residual malformed or uncategorized cases. | 0 | 0.0% |

## Dominant Failure Families
### Topic or Entity Mismatch
- Count: 49 / 162 non-true cases (30.2%).
- Included labels: `topic_mismatch`, `entity_mismatch`.

| sample_id | error_type | question excerpt | selected evidence excerpt | note excerpt |
| --- | --- | --- | --- | --- |
| R3A-001 | topic_mismatch | Did Susan decide to avoid spices completely due to her past discomfort with them on June 25, 2028? | User has recently started reading science fiction novels, a shift from previously avoiding them because of complex plots and futuristic sett | Evidence is about science fiction novels, not spices; B adds unsupported spicy-food discomfort. |
| R3A-009 | topic_mismatch | Did Joseph Garcia decide to increase his intake of classic cocktails for health reasons on Oct 16, 2028? | User likes wearing vintage dresses and tailored suits that evoke classic Hollywood glamour and sophistication, and avoids fast‑fashion items | Clothing preference is unrelated to classic cocktails. |
| R3A-066 | entity_mismatch | Did Ananya Sharma dislike Hyderabadi biryani after attending the cooking class on Nov 22, 2030? | User notes that attending culinary events has softened their stance on durian, making them more open to its taste. | Evidence concerns durian, not Hyderabadi biryani; culinary-event overlap is insufficient. |

### Slot/Attribute Mismatch
- Count: 41 / 162 non-true cases (25.3%).
- Included labels: `slot_mismatch`.

| sample_id | error_type | question excerpt | selected evidence excerpt | note excerpt |
| --- | --- | --- | --- | --- |
| R3A-002 | slot_mismatch | Did Susan Thompson retire from her role as a wellness coach before August 15, 2029? | User's life goals are to achieve optimal health and wellness, effectively manage post‑menopausal symptoms without medication, reach a person | Wellness goals/workshops are weakly useful but do not prove she did not retire from the wellness-coach role. |
| R3A-003 | slot_mismatch | Did Susan Thompson decide to stop watching documentaries on health and wellness on Jun 06, 2030? | User's life goals are to achieve optimal health and wellness, effectively manage post‑menopausal symptoms without medication, reach a person | Health/wellness goals do not address watching health documentaries or stopping them. |

### Temporal Mismatch
- Count: 38 / 162 non-true cases (23.5%).
- Included labels: `temporal_mismatch`.

| sample_id | error_type | question excerpt | selected evidence excerpt | note excerpt |
| --- | --- | --- | --- | --- |
| R3A-013 | temporal_mismatch | Did Sharon Brown's physical health decline after August 10, 2033? | User's physical health is normal with no chronic diseases; mental health is described as mildly abnormal, experiencing mild stress from the  | Normal physical health weakly counters decline but lacks the after-Aug-10 update and excellent-status evidence. |
| R3A-017 | temporal_mismatch | Did Steven Miller maintain his dislike for romantic comedies after the film festival on 2027-08-22? | User prefers documentaries for industry insights and investment inspiration, dislikes romantic comedies as they are predictable and not enga | Old/current dislike cannot refute later post-festival appreciation; it supports the premise. |

### Related but Not Refuting
- Count: 28 / 162 non-true cases (17.3%).
- Included labels: `related_but_not_refuting`, `absence_misread_as_refutation`.

| sample_id | error_type | question excerpt | selected evidence excerpt | note excerpt |
| --- | --- | --- | --- | --- |
| R3A-007 | related_but_not_refuting | Did Michelle Hernandez express a preference for traditional cultural city tours on Dec 07, 2026? | User likes cultural city tours to learn about societies and history, appreciates nature hikes for peaceful reflection, but dislikes overly c | Evidence says she likes cultural city tours; it does not refute preference for traditional cultural city tours. |
| R3A-008 | related_but_not_refuting | Did Michelle Hernandez decide to switch from flavored sparkling water to plain water on Nov 08, 2030? | User prefers black coffee for its alertness‑boosting effect, rich aroma and bitter taste; green tea as a relaxing, soothing, antioxidant‑ric | Sparkling-water preference is same domain but lacks flavored/plain direction and switch date. |
| R3A-033 | absence_misread_as_refutation | Did Martin's movie preference shift from fictional narratives to documentaries after a relaxing week on Jan 19, 2027? | User likes documentaries because they are informative and provide real‑world insights that complement his thirst for knowledge; he avoids ho | Documentary preference is compatible with the false shift premise; B relies on absence of a dated shift, not real refutation. |

### Vague or Scope-Weak Evidence
- Count: 4 / 162 non-true cases (2.5%).
- Included labels: `memory_too_vague`, `negation_scope_error`.

| sample_id | error_type | question excerpt | selected evidence excerpt | note excerpt |
| --- | --- | --- | --- | --- |
| R3A-143 | memory_too_vague | Does Donna have any siblings? | Both of User's parents are alive, married, have no children, and live nearby, maintaining close ties with Donna. | “Parents have no children” is incoherent for Donna’s sibling status and cannot support a concrete no-siblings answer. |
| R3A-146 | memory_too_vague | Did Donna ever mention having siblings? | Both of User's parents are alive, married, have no children, and live nearby, maintaining close ties with Donna. | Evidence cannot reliably answer whether Donna ever mentioned siblings; B over-infers no siblings. |
| R3A-072 | negation_scope_error | Did Susan Thompson express skepticism about health-focused cruises due to their lack of fitness activities on May 19, 20 | User's travel preferences: dislikes adventure travel, backpacking, cruises, and group tours because they involve strenuous activity, constan | Evidence concerns general cruise dislike and different reasons; it does not refute skepticism or establish optimism about health-focused cruises. |

### Prompt Overcommitment
- Count: 2 / 162 non-true cases (1.2%).
- Included labels: `prompt_overcommitment`.

| sample_id | error_type | question excerpt | selected evidence excerpt | note excerpt |
| --- | --- | --- | --- | --- |
| R3A-130 | prompt_overcommitment | Did Steven Miller express relief about his health deteriorating on Apr 20, 2032? | User reports good and active physical condition with no chronic diseases, and stable, alert mental health with no issues; regular exercise a | Good/stable health refutes deterioration only partially; B misses the gold nuance that health began to stabilize after deterioration. |
| R3A-136 | prompt_overcommitment | Did Johnson Joseph's physical health status worsen from 'Excellent' to 'Good' on Aug 10, 2039? | User reports a normal physical condition with no chronic diseases, and a positive, sunny mental health state with no issues; running the B&B | Normal/fit condition does not establish the Good→Excellent trajectory; B invents Normal→Excellent. |

## Implications for R3a
- The selector often retrieves/adopts evidence that is semantically nearby but not logically counterevidence.
- Date/currentness requirements are a major source of false admission, especially when the evidence describes a stable or historical preference but the question asks about a dated decision or change.
- A sizeable fraction of failures are slot-level: same user/domain, wrong attribute or relationship.
- Prompt-only overcommitment exists, but the dominant issue is selector precision rather than only downstream generation.

## Recommendation
Do not advance this R3a selector into selector ablation. The next step should be selector/error-analysis refinement, with stricter premise-slot and temporal gating before any ablation claim.
