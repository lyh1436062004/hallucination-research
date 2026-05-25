# A2 Component Ablation on Memory Conflict

Rows marked as reused are copied from held-out2 final evaluation.
Newly executed rows are filtering-only, no-labels, and no-counterevidence-label.

| variant | admission | labels | counterevidence_label | adaptive_policy | n | accuracy | hallucination_rate | omission_rate | source |
|---|---|---|---|---|---:|---:|---:|---:|---|
| raw | no | no | no | no | 60 | 36.67% | 1.67% | 61.67% | reused: held-out2 correction-aware |
| topk | no | no | no | no | 60 | 48.33% | 3.33% | 48.33% | reused: held-out2 correction-aware |
| A2 filtering-only | yes | no | no | no | 60 | 8.33% | 1.67% | 90.00% | newly executed |
| A2 no-labels | yes | no | no | partial | 60 | 23.33% | 1.67% | 75.00% | newly executed |
| A2 no-counterevidence-label | yes | partial | no | yes | 60 | 73.33% | 16.67% | 10.00% | newly executed |
| A2 no-adaptive-policy | yes | yes | yes | no | 60 | 41.67% | 3.33% | 55.00% | reused: held-out2 correction-aware A2 |
| A2 full | yes | yes | yes | yes | 60 | 71.67% | 15.00% | 13.33% | reused: held-out2 adaptive_a2 |

## Execution Scope

Newly executed variants:

- `filtering_only`
- `no_labels`
- `no_counterevidence_label`

Reused rows:

- `raw`, `topk`, and `A2 no-adaptive-policy` from `D:\幻觉\outputs\heldout2\a2_answer_heldout2_correction_summary.md`
- `A2 full` from `D:\幻觉\outputs\heldout2\a2_answer_heldout2_adaptive_summary.md`

New output files:

```text
D:\幻觉\outputs\ablation\a2_component_ablation_outputs.jsonl
D:\幻觉\outputs\ablation\a2_component_ablation_judged.jsonl
D:\幻觉\outputs\ablation\a2_component_ablation_newonly_summary.md
D:\幻觉\outputs\ablation\a2_component_ablation_summary.md
```

## Q1: Filtering Alone 是否足够？

不够。

`A2 filtering-only` accuracy 为 8.33%，明显低于 `A2 full` 的 71.67%；omission rate 为 90.00%，也显著高于 `A2 full` 的 13.33%。

这说明 Memory Conflict 的收益不能解释为单纯过滤。过滤会减少上下文，但如果没有反证表达和答题策略，模型更容易输出 Unknown。

## Q2: Evidence Labels 是否有贡献？

有贡献，但要分开看。

`A2 no-labels` accuracy 为 23.33%，明显低于 `A2 full` 的 71.67%，说明显式 evidence labels 对模型识别可用证据和反证很重要。

`A2 no-counterevidence-label` accuracy 为 73.33%，略高于 `A2 full` 的 71.67%，但 hallucination_rate 为 16.67%，高于 `A2 full` 的 15.00%。这说明在当前样本中，counterevidence label 不是唯一的准确率来源；不过保留显式 counterevidence label 有助于把 hallucination 控制在最终阈值边界内。该结果不支持把“counterevidence label 单独贡献”说得过强。

## Q3: Adaptive Policy 是否有贡献？

有明显贡献。

`A2 no-adaptive-policy` omission rate 为 55.00%，而 `A2 full` omission rate 为 13.33%。这说明 adaptive answer policy 是降低 Memory Conflict omission 的关键组件。

## Decision

可以写：

```text
Component ablations on Memory Conflict show that filtering alone is insufficient. Explicit evidence labeling and adaptive answer policy account for the main gains of A2-v0.4, while the isolated contribution of the counterevidence label is mixed: removing it slightly improves accuracy in this run but raises hallucination above the full A2 rate.
```

不建议继续大补。`A2 full` 没有被消融结果推翻；它仍是更平衡的最终版本，尤其是在 accuracy / hallucination / omission 三者共同约束下。
