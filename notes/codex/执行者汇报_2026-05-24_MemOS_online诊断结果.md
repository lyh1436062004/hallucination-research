# 执行者汇报：MemOS online dual-context 诊断结果

时间：2026-05-24  
任务：诊断 MemOS online dual-context 结果，不改 A2

## 1. 执行边界

本轮只做离线诊断，未跑新的 online full run。

未执行：

- 300-QA
- 1000-QA
- 全量 MemOS
- Dynamic Update targeted run
- Memory Conflict targeted run

未修改：

```text
D:\幻觉\脚本\1.0\a2\controller.py
D:\幻觉\github\HaluMem\eval\eval_memos.py
D:\幻觉\github\HaluMem\eval\eval_memos_a2_dual_online.py
```

## 2. 新增脚本与输出

新增脚本：

```text
D:\幻觉\脚本\1.0\a2\analyze_memos_online_dual.py
```

输入：

```text
D:\幻觉\outputs\memos_online\a2_memos_online_dual_100.jsonl
D:\幻觉\outputs\memos_online\a2_memos_online_dual_100_judged.jsonl
```

输出：

```text
D:\幻觉\outputs\memos_online\a2_memos_online_dual_100_diagnosis.md
```

## 3. Paired outcome 诊断

全体 100-QA：

| paired_outcome | n | avg_retrieved_count | avg_raw_context_tokens | avg_a2_context_tokens | avg_allowed_count | avg_blocked_count | avg_counterevidence_count | avg_a2_context_reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| raw_correct_a2_correct | 73 | 8.92 | 781.58 | 674.93 | 2.84 | 5.99 | 0.10 | 16.85% |
| raw_wrong_a2_correct | 3 | 5.00 | 576.33 | 507.33 | 0.67 | 4.00 | 0.33 | 11.94% |
| raw_correct_a2_wrong | 3 | 9.00 | 621.33 | 361.00 | 2.33 | 6.67 | 0.00 | 37.21% |
| both_wrong | 21 | 11.00 | 649.48 | 442.43 | 1.81 | 9.14 | 0.05 | 50.04% |

Memory Conflict：

| outcome | n |
|---|---:|
| raw_correct_a2_correct | 27 |
| raw_wrong_a2_correct | 3 |
| raw_correct_a2_wrong | 3 |
| both_wrong | 17 |

## 4. Counterevidence 诊断

全体问题：

| group | n | raw accuracy | A2 accuracy | raw hallucination | A2 hallucination | raw omission | A2 omission |
|---|---:|---:|---:|---:|---:|---:|---:|
| counterevidence_count = 0 | 94 | 76.60% | 75.53% | 3.19% | 2.13% | 20.21% | 22.34% |
| counterevidence_count > 0 | 6 | 66.67% | 83.33% | 0.00% | 0.00% | 33.33% | 16.67% |

Memory Conflict：

| group | n | raw accuracy | A2 accuracy | raw hallucination | A2 hallucination | raw omission | A2 omission |
|---|---:|---:|---:|---:|---:|---:|---:|
| counterevidence_count = 0 | 46 | 60.87% | 58.70% | 4.35% | 2.17% | 34.78% | 39.13% |
| counterevidence_count > 0 | 4 | 50.00% | 75.00% | 0.00% | 0.00% | 50.00% | 25.00% |

判断：

- A2 有 counterevidence 时更容易赢，但样本只有 6 条，全体中 A2 accuracy 为 83.33%。
- A2 没有 counterevidence 时主要变成 conservative filtering，A2 accuracy 与 raw 持平或略低，omission 略高。
- 当前 avg counterevidence_count 只有 0.09，A2 的核心 false-premise correction 路径没有被充分触发。

## 5. A2 losses / wins

已在诊断报告中输出：

- A2 loss case studies：至少 5 个
- A2 win case studies：全部 3 个

loss 的主要模式：

- answer evidence 被 block 后，A2 走向 Unknown
- 没有 counterevidence 时，A2 更像保守过滤器
- context 缩短明显的 both-wrong / loss case 更容易 omission

win 的主要模式：

- 部分来自 blocked noise / shorter context
- 少数来自 counterevidence
- A2 的 wins 与 losses 在 Memory Conflict 上各 3 个，互相抵消 accuracy gain

## 6. Dynamic Update 分布问题

```text
Dynamic Update n = 3
```

结论：

```text
本次 online run 不能评估 Dynamic Update。
```

如果后续要测 Dynamic Update，需要 targeted Dynamic Update online run；本轮没有跑。

## 7. 更新文件

已更新：

```text
D:\幻觉\outputs\a2_v0_4_result_pack_final.md
D:\幻觉\outputs\a2_v0_4_tables_for_paper.md
```

新增章节：

```text
MemOS Cloud Controlled Online Dual-Context Evaluation
```

## 8. 当前决策

```text
MemOS online controlled dual-context: 工程成功，效果中性。
```

它支持：

```text
A2 can be inserted into real MemOS online retrieval.
```

它不支持：

```text
A2 outperforms raw on MemOS Cloud in the current sample.
```

建议下一步不是盲目扩大样本，而是先决定是否需要 Memory Conflict targeted online run、Dynamic Update targeted online run，或先做 A2 loss 修复分析。
