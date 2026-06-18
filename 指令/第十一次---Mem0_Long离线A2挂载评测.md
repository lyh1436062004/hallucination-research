# 多系统评测 第一步：Mem0 × Long 离线 A2 挂载（先 smoke 后全量）

**指挥官目的**：用 Mem0×Long 已跑好的结果文件（含每题 context + baseline system_response），离线挂载 A2，做 "baseline(不挂A2) vs +A2" 的 QA 三指标对照。零 add、零 search 成本，只花 A2 版回答的 LLM 调用。

**关键纪律**：先 smoke（2 个 user）验证管线，确认无误后再全量（20 users / 3467 题）。

---

## 0. 为什么能这么做（原理）

- A2 是 post-retrieval 控制器，输入就是"检索到的记忆"。
- Mem0×Long 结果文件里每个 QA 已存 `context`（Mem0 检索召回的记忆）和 `system_response`（baseline 回答）。
- 所以：读 `context` → 喂 A2 准入控制器 → 生成 A2 证据包 → 用 V1 回答策略生成 A2 版回答。baseline 直接用文件里的 `system_response`。两者共享同一次 Mem0 检索，绝对公平。
- 空 context（占 6.9%）：A2 走 insufficient_memory → 答 "Unknown."，baseline 也基本是 Unknown，对照公平。

---

## 1. 环境与输入

- conda 环境：**o1**。**重要**：conda run 对多行 `-c` 会报错，所有 Python 逻辑写成脚本文件，用 `D:\conda_envs\o1\python.exe 脚本路径` 直接运行。
- 输入（只读，不改）：`D:\幻觉\github\HaluMem\eval\results\memzero-long\memzero_eval_results.jsonl`（78MB，20 users，3467 QA）
- A2 代码包：`D:\幻觉\脚本\2.0-修复版\a2\`（含 controller.py / halumem_adapter.py / schemas.py / halumem_answer_pilot.py，**全部已封版，不许改**）
- V1 回答策略：`halumem_answer_pilot.py` 里 V1 的 adaptive 路由（conflict_correction 用 V1 版 prompt）
- 裁判：HaluMem 的 `evaluation_for_question`（gold_only 口径，C/H/O），或复用 `2.0-修复版\a2\judge_answer_pilot.py` 的 gold_only。**两者口径必须和之前一致，照搬不改。**
- 回答模型 & 裁判模型：**deepseek-chat**，temperature=0
- 输出目录：`D:\幻觉\脚本\2.0-修复版\outputs\mem0_long_a2\`

---

## 2. context 字段格式（已由指挥官验证）

`context` 是字符串，形如：
```
Memories for user <name>:

    <memory line 1>
    <memory line 2>
    ...
```
空时是 `Memories for user <name>:\n\n    []`。

**⚠️ smoke 阶段必须先验证的关键技术点（决定 A2 能否完整工作）**：
1. dump 出 2-3 条**非空** context，看清楚里面的记忆是**怎么分隔的**（换行？逗号？编号？），确定解析规则。
2. **确认这些记忆有没有 timestamp 和 score**。Mem0 的 context 很可能是纯文本记忆，**没有 timestamp/retriever_score**。
   - 如果没有 timestamp：A2 的 `_apply_temporal_dominance`（时间支配）和 `_apply_update_chain_dominance` 会**退化失效**（freshness 全 0.5，时间比较无效），但**低相关阻断、槽位匹配、反证检测、预算控制仍然有效**。
   - 这是真实的能力限制，**不是 bug**。smoke 报告里必须如实说明 A2 在 Mem0 context 上哪些规则生效、哪些退化。
3. 把每条记忆用 `halumem_adapter.normalize_halumem_memory` 包成 MemoryItem（text 必填，timestamp/score 缺失就留空），喂给 `RetrievedMemoryAdmissionController.admit()`。

---

## 3. 流程

### 3.1 SMOKE（先做，2 个 user）

1. 取前 2 个 user 的所有 QA（约 350-400 题）。
2. 对每个 QA：
   - 解析 context 字符串 → 记忆列表 → MemoryItem 列表。
   - 跑 A2 `admit()` → 得证据包 + answer_policy。
   - 用 V1 adaptive 策略生成 A2 版回答（deepseek-chat, temp=0）。
   - baseline 回答 = 文件里现成的 `system_response`（不重新生成）。
3. 两边都用 gold_only 裁判判 C/H/O。
4. 产出 smoke 报告 `mem0_long_a2_smoke.md`，必须包含：
   - **管线健康**：成功解析 context 的比例、A2 admit 成功率、A2 回答非空率、裁判成功率。
   - **context 格式说明**：记忆分隔方式、有无 timestamp/score、A2 哪些规则生效/退化（见 §2 关键点）。
   - **初步 C/H/O**：baseline vs A2（2 user 子集，仅验证管线，不作结论）。
   - **路由分布**：conflict_correction / normal_qa / unknown_only 各多少。
5. **smoke 通过判据**：context 解析成功率 >95%、A2 回答非空率 >95%、裁判成功率 >95%、baseline 复用正确。通过才进全量。

### 3.2 全量（smoke 通过后）

20 users / 3467 QA 全跑，流程同上。产出：
- `mem0_long_a2_answers.jsonl`（每题：question, qtype, gold, baseline_response, a2_response, answer_policy, branch, context_token_len, a2_context_token_len, allowed/blocked/counter 数）
- `mem0_long_a2_judged.jsonl`（baseline 和 a2 各一个 judge_label）
- `mem0_long_a2_summary.md`（见 §4）

---

## 4. 汇总报告格式（mem0_long_a2_summary.md）

1. **总表**（n=3467）：baseline vs A2 的 C/H/O + ΔC/ΔH/ΔO。
2. **分问题类型表**（6 类各一行）：每类 baseline vs A2 的 C/H/O。
   > 重点：A2 的准入规则在 MC/DU/MB 上调过，Multi-hop/Generalization/Basic Fact Recall 没专门处理，分类型看才能讲清 A2 在哪类有效、哪类中性。
3. **成本指标**：平均 context token（baseline）vs 平均 A2 context token，Token Reduction %。
4. **路由分布**：6 类各自的 conflict_correction/normal_qa/unknown_only 占比。
5. **A2 规则生效情况**：基于 §2 验证结果，说明在 Mem0 context（可能无 timestamp）下哪些 A2 规则生效、哪些退化。

---

## 5. 成功判据（指挥官判读用）

| 判据 | 阈值 | 含义 |
|---|---|---|
| 整体 ΔH | ≤ 0（不升更好） | A2 不增加幻觉 |
| MC 类 ΔC | > 0 | A2 在主战场有效 |
| Token Reduction | 报告即可 | 效率指标 |
| 分类型诚实报告 | 必须 | Multi-hop/Gen 中性或负向都如实写 |

> 注意：这是单系统（Mem0）单数据集（Long）的第一个数字，不下"A2 普适有效"的总结论，只验证"离线挂载管线成立 + Mem0×Long 上的真实效果"。

---

## 6. 纪律（红线）

1. 不改 a2 包任何代码（controller/adapter/schemas/answer_pilot 全封版）。
2. 不改裁判 gold_only 口径。
3. 不重新 add、不重新 search，只读已有结果文件。
4. baseline 回答用文件里现成的 system_response，不重新生成（省钱且保真）。
5. temperature=0，deepseek-chat。
6. 输出只写 `2.0-修复版\outputs\mem0_long_a2\`。
7. 多行 Python 写成脚本文件，用 `D:\conda_envs\o1\python.exe` 跑，不用 conda run -c。
8. **smoke 不通过不准进全量。**

---

## 7. 给执行者的一句话任务

> 在 conda o1 下，写离线 A2 挂载脚本（放 `2.0-修复版\`），读 `memzero-long\memzero_eval_results.jsonl` 每题的 context，解析成记忆喂给 A2 准入控制器（halumem_adapter+controller，封版不改），用 V1 adaptive 策略生成 A2 版回答，baseline 复用文件里的 system_response，gold_only 裁判判 C/H/O。**先只跑前 2 个 user 出 smoke 报告**（必须说明 context 有无 timestamp、A2 哪些规则生效/退化、管线健康度），smoke 通过后再全量 3467 题，结果写 `2.0-修复版\outputs\mem0_long_a2\`。
