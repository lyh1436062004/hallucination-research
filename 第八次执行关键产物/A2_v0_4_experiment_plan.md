# A2-v0.4 Experiment Plan

Date: 2026-05-23

## 1. Dataset: HaluMem-Medium

Primary dataset:

```text
D:\幻觉\github\HaluMem\data\HaluMem-Medium.jsonl
```

The experiment uses HaluMem-Medium as a memory-QA benchmark with:

- user sessions,
- dialogue-derived memory points,
- question-answer pairs,
- question types such as Memory Conflict, Dynamic Update, and Memory Boundary,
- interference memories marked through metadata such as `memory_source`.

The current v0.4 formal result is based on an offline retrieval proxy, not a full MemOS backend run.

## 2. Splits

The experiment uses type-wise sequential splits to avoid continuing to tune on the same examples.

| split | rule | role |
|---|---|---|
| dev first-50 | first 50 cases per question type | controller and prompt development |
| held-out1 skip-50 | skip first 50, then evaluate | first generalization check |
| held-out2 skip-130 | skip first 130, then evaluate | final verification slice |

Held-out2 setting:

```text
skip_per_type = 130
limit_per_type = 100
```

Actual held-out2 controller count:

| question_type | n |
|---|---:|
| Memory Conflict | 100 |
| Dynamic Update | 50 |
| Memory Boundary | 100 |

Dynamic Update has fewer held-out2 examples because its total available count is smaller.

## 3. Baselines

The controller-level baselines are:

### raw

```text
Use the proxy top-20 retrieved memories without admission control.
```

### topk

```text
Use the proxy top-8 retrieved memories.
```

### relevance_top8

```text
Apply relevance-threshold filtering and cap the admitted context at 8 memories.
```

These baselines test whether A2 adds value beyond rank-only and relevance-only context construction.

## 4. A2 Variants

### correction_aware A2

Uses the A2 evidence package but a common correction-aware prompt.

Purpose:

```text
Fair answer-level comparison against raw/topk/relevance_top8 under the same correction-aware answer instruction.
```

### adaptive_a2

Uses the A2 evidence package plus routing by audit trace and answer policy.

Routing:

```text
insufficient_memory -> unknown_only
counterevidence / yes-no / answer_with_correction -> conflict_correction
otherwise -> normal_memory_qa
```

Purpose:

```text
Final A2-v0.4 method for Memory Conflict / false-premise correction.
```

## 5. Metrics

### Accuracy

Answer-level fraction judged correct.

### Hallucination Rate

Answer-level fraction judged hallucination:

```text
concrete answer contradicts or is unsupported by the gold answer
```

### Omission Rate

Answer-level fraction judged omission:

```text
answer says Unknown / insufficient / no answer, or fails to answer a known fact
```

### Gold Coverage

Controller-level diagnostic:

```text
|tokens(gold_answer) ∩ tokens(context)| / |tokens(gold_answer)|
```

Gold answers are used only for offline diagnostics, not by the A2 controller.

### Allowed Interference

Controller-level diagnostic:

```text
count of admitted memories whose metadata indicates memory_source == interference
```

This measures how much known distractor material enters the final context.

### Insufficient Rate

Fraction of records whose A2 answer policy is:

```text
insufficient_memory
```

This checks whether A2 collapses into excessive abstention.

## 6. Judge

### Main Judge: gold-only

The main answer-level judge uses the gold answer as the reference and returns:

```text
correct
omission
hallucination
```

Gold-only is the main result because it keeps the evaluation conservative and comparable.

### Sanity Judge: context-aware

The context-aware judge uses the gold answer as primary reference but can inspect the memory context to decide whether an extra correction is supported.

Context-aware results are sanity checks only.

They should not replace gold-only as the main experimental table.

## 7. Claims and Limitations

### Main Claim

```text
A2-v0.4 is strongest for Memory Conflict / false-premise correction.
```

Final held-out2 adaptive_a2 result:

| question_type | accuracy | hallucination_rate | omission_rate |
|---|---:|---:|---:|
| Memory Conflict | 71.67% | 15.00% | 13.33% |

This meets the final decision rule:

```text
accuracy >= 70%
hallucination <= 15%
omission <= 15%
```

### Secondary Claim

```text
Dynamic Update has partial gains under correction-aware prompting.
```

Held-out2 correction-aware result:

| mode | Dynamic Update accuracy | hallucination_rate | omission_rate |
|---|---:|---:|---:|
| topk | 5.00% | 15.00% | 80.00% |
| relevance_top8 | 5.00% | 15.00% | 80.00% |
| A2 | 20.00% | 10.00% | 70.00% |

### No Severe Degradation

Memory Boundary does not show severe answer-level degradation:

| setup | Memory Boundary accuracy | hallucination_rate | omission_rate |
|---|---:|---:|---:|
| adaptive_a2 | 85.00% | 5.00% | 10.00% |
| raw correction-aware | 75.00% | 5.00% | 20.00% |
| topk correction-aware | 75.00% | 5.00% | 20.00% |
| relevance_top8 correction-aware | 75.00% | 5.00% | 20.00% |

### Limitations

Do not claim:

```text
A2-v0.4 improves all memory QA types.
A2-v0.4 solves Dynamic Update.
A2 always lowers hallucination.
```

Known limitations:

- formal experiment uses an offline retrieval proxy;
- MemOS Cloud smoke is pipeline validation, not formal efficacy evaluation;
- Dynamic Update requires stronger multi-memory synthesis and current-state aggregation;
- strict gold-only hallucination for Memory Conflict passes only at the boundary of 15.00%.

## 8. External Backend Smoke

MemOS Cloud smoke is included as external backend validation.

Scale:

```text
1-user / 20-QA
```

Smoke confirms:

- add success rate: 100%;
- search success rate: 100%;
- average retrieved memories: 8.3;
- raw answer non-empty rate: 100%;
- A2 answer non-empty rate: 100%;
- smoke judge raw accuracy: 80%;
- smoke judge A2 accuracy: 80%.

This is not a formal main result.

It only verifies that an online backend can support:

```text
retrieval -> evidence package -> answer generation
```
