# R3a-v2 Selector Spec

Source documents:
- `outputs/a2_ab5/r3a_precision_audit_report.md`
- `outputs/a2_ab5/r3a_selector_failure_taxonomy.md`

Scope: design only. This spec does not change the selector, does not run new experiments, and does not enter selector ablation.

## Motivation

The precision audit found that only 18/180 audited admissions were `true_counterevidence` (10.0%). Non-true failures were dominated by:

| failure family | count | share of non-true |
| --- | ---: | ---: |
| topic/entity mismatch | 49 | 30.2% |
| slot/attribute mismatch | 41 | 25.3% |
| temporal mismatch | 38 | 23.5% |
| related but not refuting | 28 | 17.3% |
| vague or scope-weak evidence | 4 | 2.5% |
| prompt overcommitment | 2 | 1.2% |

R3a-v2 should therefore be a stricter post-retrieval admission controller. It should admit a memory as counterevidence only when it passes all four gates below:

1. topic/entity alignment
2. slot alignment
3. temporal/currentness
4. explicit refutation

The selector should prefer abstention over weak admission. A memory that is useful for answering but not true counterevidence should not be admitted as counterevidence.

## Candidate Inputs

For each question and retrieved memory candidate, construct a structured comparison:

| field | description |
| --- | --- |
| question_premise | The explicit premise P implied by the question. |
| question_entity | Person, organization, object, relation endpoints, or named activity in P. |
| question_topic | Broad activity/domain in P, such as food, travel, health, job, preference, relationship. |
| question_slot | The specific attribute being asked: preference, decision, current status, role, salary, date-specific event, reason, comparison, change direction. |
| question_time_requirement | Date, current/still/after/before/recently constraint, or none. |
| memory_entity | Entity/entities stated in the candidate memory. |
| memory_topic | Broad activity/domain stated in the candidate memory. |
| memory_slot | Specific attribute/status/relation/change stated in the memory. |
| memory_time_state | Whether the memory states current, historical, dated, changed, stopped, continued, or unknown timing. |
| refutation_relation | The explicit logical relation between memory and P, if any. |

## Gate 1: Topic and Entity Alignment

### Admission Rule

The candidate memory must describe the same core entity and same broad topic/activity as the question premise.

Pass only if:
- the same person or named entity is being discussed;
- the same object/activity/relation endpoint is being discussed;
- the broad topic is the same enough that the memory could logically bear on the premise.

Reject if the match is only lexical, only biographical, or only a distant domain overlap.

### Reject These Failure Cases

| error_type | rejection rationale |
| --- | --- |
| `topic_mismatch` | The memory is about a different topic or activity, such as science fiction novels for a spices question. |
| `entity_mismatch` | The memory concerns the wrong object/entity, such as durian for a Hyderabadi biryani question, or Apple/flexible hours for part-time work at Google. |

### Examples of Rejection

- Question asks whether Susan avoided spices; memory says she started reading science fiction.
- Question asks about classic cocktails; memory is about vintage clothing.
- Question asks about Persian cats; memory is about a father's history background.

## Gate 2: Slot Alignment

### Admission Rule

The candidate must address the same specific slot as the question premise, not merely the same person or topic.

The slot can be:
- preference or dislike;
- decision or plan;
- current employment/role/status;
- health state;
- reason or motivation;
- comparison between two alternatives;
- change direction, such as from X to Y;
- event occurrence on a date.

Pass only if the memory speaks to that slot directly. Same topic with a different slot is not enough.

### Reject These Failure Cases

| error_type | rejection rationale |
| --- | --- |
| `slot_mismatch` | The memory is about the same person or broad topic but answers a different attribute. |
| `memory_too_vague` | The memory is too broad or incoherent to resolve the requested slot. |

### Examples of Rejection

- Question asks whether Susan retired from wellness coaching; memory says she has wellness goals and workshop aspirations.
- Question asks whether someone stopped watching health documentaries; memory says they have health goals.
- Question asks whether guided hiking tours were offered as a business service; memory says the user personally enjoys hiking.
- Question asks whether Donna has siblings; memory says both parents have no children, which is too incoherent to establish sibling status.

## Gate 3: Temporal and Currentness Alignment

### Admission Rule

The candidate memory must satisfy the question's time requirement.

Pass only if:
- for dated questions, the memory is tied to the same date or a relevant update window;
- for `current`, `still`, `as of`, `after`, `before`, or `recently` questions, the memory states or entails the corresponding currentness;
- for change questions, the memory states the direction and timing of the change;
- for stable preferences without explicit date constraints, the memory can reasonably serve as the current standing preference.

Reject if the memory is undated, historical-only, stale, or tied to the wrong time frame when the question requires a specific temporal state.

### Reject These Failure Cases

| error_type | rejection rationale |
| --- | --- |
| `temporal_mismatch` | The memory lacks the date/currentness/change condition required by the question. |

### Examples of Rejection

- Question asks whether health declined after August 10, 2033; memory only states normal physical health without the after-date update.
- Question asks whether a dislike persisted after a festival; memory only states an earlier dislike and does not cover the post-event state.
- Question asks about satisfaction with herbal teas in 2038; memory says herbal teas were no longer effective in 2027.
- Question asks whether a dated decision occurred; memory states a general preference but no decision on that date.

## Gate 4: Explicit Refutation

### Admission Rule

The candidate must explicitly contradict, reverse, cancel, replace, or make impossible the question premise P.

Pass only if the memory supports a direct relation such as:
- P says `avoid X completely`, memory says `incorporates X`;
- P says `still prefers A`, memory says `switched from A to B`;
- P says `unemployed`, memory says `employed in role R`;
- P says `status is Excellent`, memory says `status is Normal`;
- P says `stopped/removed/canceled`, memory says `continues/kept/uses`.

Reject if:
- the memory merely fails to mention P;
- the memory is useful for answering "No" but does not itself refute P;
- the memory supports a nearby yes/no answer but not the stated reason/date/comparison;
- the contradiction is only weak, implicit, or depends on B_gated overinterpretation.

### Reject These Failure Cases

| error_type | rejection rationale |
| --- | --- |
| `related_but_not_refuting` | Evidence is related but does not logically contradict P. |
| `absence_misread_as_refutation` | The reasoning treats "no mention of X" as evidence that X is false. |
| `negation_scope_error` | The memory negates a narrower or different claim than the premise. |
| `prompt_overcommitment` | The memory is weak or partial, and the answer overstates it into a stronger refutation. |

### Examples of Rejection

- Question asks whether Michelle preferred traditional cultural city tours; memory says she likes cultural city tours. That supports rather than refutes the premise.
- Question asks whether Martin's preference shifted after a date; memory says he likes documentaries, but does not refute the dated shift.
- Question asks about health-focused cruises for a specific reason; memory says the user dislikes cruises for other reasons.
- Question asks about disinterest in VR simulation games; memory says the user enjoys simulation games, but does not address VR or the event/date.

## Admission Decision

The selector may admit a memory as `selected_counterevidence` only if all four gates pass.

| gate result | selector action |
| --- | --- |
| all four gates pass | Admit as counterevidence. |
| gate 1 fails | Reject as topic/entity mismatch. |
| gate 2 fails | Reject as slot mismatch or vague evidence. |
| gate 3 fails | Reject as temporal/currentness mismatch. |
| gate 4 fails | Reject as related but not refuting, absence-as-refutation, negation scope error, or prompt overcommitment risk. |

If multiple gates fail, assign the earliest failing gate as the primary rejection reason. This preserves the audit priority used in the failure taxonomy.

## Output Contract

For each candidate memory, R3a-v2 should produce:

| field | allowed values |
| --- | --- |
| gate_topic_entity | pass / fail |
| gate_slot | pass / fail |
| gate_temporal | pass / fail |
| gate_explicit_refutation | pass / fail |
| admission_decision | admit_counterevidence / reject |
| rejection_reason | topic_mismatch / entity_mismatch / slot_mismatch / temporal_mismatch / related_but_not_refuting / absence_misread_as_refutation / negation_scope_error / memory_too_vague / prompt_overcommitment_risk |
| evidence_span | minimal text span in the memory supporting the pass/fail rationale |
| premise_span | minimal text span in the question expressing P |
| rationale | one short sentence grounded only in the question and candidate memory |

## Design Constraints

- Do not re-retrieve memories.
- Do not rewrite memories.
- Do not use HaluMem distractor labels as inference features.
- Do not treat `B_gated` correctness as selector success.
- Do not treat absence of support as counterevidence.
- Do not admit evidence merely because it helps the LLM answer "No".
- Do not advance to selector ablation until this stricter selector design passes a new precision audit.

## Expected Impact

The four-gate design directly targets the audited failure distribution:

| gate | primary failures targeted |
| --- | --- |
| topic/entity alignment | `topic_mismatch`, `entity_mismatch` |
| slot alignment | `slot_mismatch`, `memory_too_vague` |
| temporal/currentness | `temporal_mismatch` |
| explicit refutation | `related_but_not_refuting`, `absence_misread_as_refutation`, `negation_scope_error`, `prompt_overcommitment` |

This is a precision-first selector specification. It is expected to reduce coverage if necessary; coverage recovery should be considered only after strict counterevidence precision is acceptable.
