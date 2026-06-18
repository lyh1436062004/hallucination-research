# A2 研究路线图

_项目：检索后记忆使用资格控制；当前主线：Router + 3 active modules；当前已验证模块：R3a / Counterevidence Admission；更新日期：2026-06-17。_

---

## 0. 当前阶段总览

项目已经从早期的 **A2-v0.4 destructive admission controller** 转向一个更清晰的框架：

> **A2 是检索后、推理前的 use-eligibility controller。它不重新检索、不重排、不按相关性过滤；它只判断已检索记忆在当前问题中是否具备使用资格。**

当前最重要的结构性决策：

```text
A2 = Router + 3 active modules + default no-op
```

其中：

1. **Router**：判断 question + retrieved memories 之间是否存在需要主动干预的 evidence relation。
2. **R3a / REFUTES_PREMISE / Counterevidence Admission**：当前正在做、已有全量正结果。
3. **R3b / TEMPORALLY_SUPERSEDES / Current-Value Admission**：下一步做，目标是 Dynamic Update。
4. **R3c / INSUFFICIENT_SUPPORT / Boundary Sufficiency Guard**：后置谨慎做，目标是 Memory Boundary。
5. **No-op**：无明确 active relation 时不干预，直接复用 baseline。

当前最稳结论已经改变：

> **A2 目前不是通用记忆问答增强器。当前可主张的是：在 Memory Conflict / false-premise yes-no 场景中，A2 的反证准入模块能显著优于 prompt-only correction。**

---

## 1. 当前研究定位

### 1.1 核心命题

长期记忆问答中的一类错误并不来自“没有检索到记忆”，而来自：

```text
记忆已经被检索出来，
但模型没有正确判断这条记忆在当前问题中应如何使用。
```

A2 处理的是：

```text
检索后、推理前的记忆使用资格
```

而不是：

```text
记忆写入阶段
记忆库结构设计
检索召回
相关性重排
模型参数训练
```

### 1.2 与旧 A2-v0.4 的区别

旧 A2-v0.4 的动作是：

```text
ALLOW / BLOCK / COUNTEREVIDENCE
```

并包含：

- 相关性打分；
- `min_score` 阈值；
- 阻断；
- 捞回；
- 预算裁剪；
- 负面标注；
- 回答策略切换。

真实后端实验表明，这一路线容易出现：

```text
过度阻断 → omission 暴涨 → C 下降
```

因此当前主线不再强调 “删掉坏记忆”，而是强调：

> **把已检索记忆中具备特定证据资格的记忆正向准入为可用证据。**

---

## 2. 当前架构：Router + 3 active modules

### 2.1 总体流程

```text
Question + retrieved memories
        ↓
A2 Router: 是否存在 active evidence relation?
        ↓
若无 active relation → no-op
        ↓
若有 active relation → 分发给对应子模块
        ├─ REFUTES_PREMISE → R3a Counterevidence Admission
        ├─ TEMPORALLY_SUPERSEDES → R3b Current-Value Admission
        └─ INSUFFICIENT_SUPPORT → R3c Boundary Sufficiency Guard
```

### 2.2 路由原则

Router 不读：

```text
question_type
gold_answer
evidence field
difficulty
baseline_label
```

Router 只读：

```text
question
raw_memories
memory text / metadata 中可观测的实体、槽位、否定、时间、更新、冲突信号
```

这是最高红线。A2 不能依赖 HaluMem 标签，否则不可迁移。

### 2.3 Active relations

| relation | 中文 | 子模块 | 当前状态 | 主要目标 |
|---|---|---|---|---|
| `REFUTES_PREMISE` | 问句前提被记忆反驳 | R3a Counterevidence Admission | 已有正结果 | Memory Conflict / false-premise |
| `TEMPORALLY_SUPERSEDES` | 新记忆取代旧记忆 | R3b Current-Value Admission | 下一步 | Dynamic Update |
| `INSUFFICIENT_SUPPORT` | 检索记忆不足以支持回答 | R3c Boundary Sufficiency Guard | 后续谨慎做 | Memory Boundary |

### 2.4 No-op relations

以下 relation 不触发主动干预：

| relation | 典型场景 | 动作 |
|---|---|---|
| `DIRECT_SUPPORT` | Basic Fact Recall | no-op |
| `SOFT_APPLICATION_SUPPORT` | Generalization & Application | no-op |
| `COMPOSITIONAL_SUPPORT` | Multi-hop Inference | no-op |

No-op 不是失败，而是安全性设计：A2 只有在明确存在使用资格冲突时才干预。

---

## 3. 当前已完成：R3a / Counterevidence Admission

### 3.1 研究问题

在 false-premise yes/no 问题中，LLM 即使看到反证记忆，也经常回答 Unknown。R3a 检验：

> **A2 显式挑出已检索记忆中的反证证据并前置，是否比 prompt-only correction 更有效？**

### 3.2 五路实验设计

数据：Mem0 Medium，3467 题。

五路：

| Route | 含义 |
|---|---|
| `R0` | 原始 baseline，复用缓存回答和标签 |
| `A_all` | prompt-only correction，全量启用 |
| `A_gated` | 只在 A2 gate 命中的样本上启用 prompt-only |
| `B_gated` | 同一 gate 上，A2 选择 counterevidence 并前置 |
| `O_oracle` | gold-keyword diagnostic，不作为正式方法结果 |

核心比较：

```text
A_gated vs B_gated
```

两者使用同一个 gate，唯一区别是 B 由 A2 前置被选中的反证证据。

### 3.3 关键结果

A2 evidence gate：

```text
All: 410 / 3467 = 11.83%
Memory Conflict: 406 / 769 = 52.80%
MC R0-omission: 223 / 434 = 51.38%
Dynamic Update: 0 / 180 = 0.00%
```

A2-gated subset 上：

| route | n | C | H | O |
|---|---:|---:|---:|---:|
| R0 | 410 | 35.85% | 9.76% | 54.39% |
| A_gated | 410 | 51.46% | 34.88% | 13.66% |
| B_gated | 410 | 68.78% | 29.76% | 1.46% |

B_gated 相比 A_gated：

```text
C +17.32 pp
H -5.12 pp
O -12.20 pp
```

结论：

> **在同一 gate 上，A2-selected counterevidence admission 明显优于 prompt-only correction。**

### 3.4 当前可主张

可以主张：

- R3a 在 Memory Conflict / false-premise 场景中有实证正结果；
- A2 选证据不是 prompt-only 可完全替代；
- A2 的价值是 use-eligibility admission，不是相关性过滤；
- B_gated 的 no-op 设计避免了 A_all 在非目标样本上的 off-target 成本。

不能主张：

- A2 已解决 Dynamic Update；
- A2 是通用记忆问答增强器；
- A2 能无风险降低所有幻觉；
- `O_oracle` 是真正 upper bound；
- A2 前置的是“正确记忆”。

必须使用的术语：

```text
A2-admitted counterevidence
counterevidence eligibility admission
claim-conditioned counterevidence admission
```

禁止使用：

```text
correct memory selection
前置正确记忆
答案抽取
```

---

## 4. 已完成但路线被否定的实验

### 4.1 R1：非破坏逐条负面标注

设计：

```text
保留所有记忆
给可疑记忆贴 [possibly stale] / [contradicts question premise]
重新生成回答
```

结果：

```text
MC+DU:
R0 C 30.03%, H 18.44%, O 51.53%
R1 C 9.69%,  H 4.95%,  O 85.35%
```

结论：

> **负面标注会把模型推向 Unknown，路线失败。**

### 4.2 R2：全局冲突提示

设计：

```text
不改记忆集合、不改顺序，只在检测到冲突时加全局提示
```

结果：

```text
MC+DU:
R2 C 28.24%, H 18.12%, O 53.64%
```

结论：

> **太弱，接近 no-op。**

### 4.3 A_all：全量 prompt-only correction

全量上：

```text
R0 C 34.73%, H 18.08%, O 47.19%
A_all C 35.91%, H 15.11%, O 48.98%
```

非门控子集上：

```text
R0 C 34.58%, H 19.20%, O 46.22%
A_all C 33.82%, H 12.46%, O 53.71%
```

结论：

> **全局 prompt-only 不够干净。它有时救 MC，但在非目标样本上引入 omission 成本。**

---

## 5. 下一阶段：R3a 收尾与 R3b 启动

### 5.1 R3a 收尾任务

必须完成：

1. **Precision audit**  
   抽样 B_gated triggered cases，标注 A2-selected evidence 是否真是 counterevidence。

2. **Selector ablation**  
   对比：
   - `B_selected`
   - `B_top_rank`
   - `B_random_topic`
   - `B_no_relation`

   用于证明增益来自 counterevidence relation selection，而不是“随便前置一条记忆”。

3. **提高 gate recall**  
   当前 MC R0-omission gate 只有 51.38%，目标是在不明显增加 H 的前提下提升到 65–70%。

4. **跨系统复现**  
   至少跑：
   - MemOS Medium
   - Mem0 Long
   - Memobase Medium

### 5.2 R3b 启动任务

R3b 目标：

```text
TEMPORALLY_SUPERSEDES / Current-Value Admission
```

处理 Dynamic Update：

```text
同一实体 + 同一槽位 + 新旧状态
问题问 current / now / latest / recently / changed / switched
```

动作：

```text
准入最新/当前值记忆为 current evidence
旧记忆降级为 historical/background
```

当前原因：

```text
R3a 对 Dynamic Update gate = 0，完全未覆盖。
```

因此 DU 不能再靠 R3a 或 prompt-only 强行解决，必须设计独立子模块。

### 5.3 R3c 后置

R3c 目标：

```text
INSUFFICIENT_SUPPORT / Boundary Sufficiency Guard
```

该模块风险很高。任何保守化机制都可能制造 O，因此必须在 R3a/R3b 稳定后再做。

---

## 6. 当前论文主线建议

### 6.1 标题方向

当前更适合的标题方向：

```text
Post-Retrieval Use-Eligibility Control for Long-Term Memory QA
```

或更窄：

```text
Counterevidence Admission for False-Premise Memory Questions
```

### 6.2 主张范围

论文当前主张应为：

> **A2 is a post-retrieval use-eligibility controller. In its R3a instantiation, A2 performs claim-conditioned counterevidence admission: when a retrieved memory explicitly refutes a premise in the question, A2 admits that memory as counterevidence and presents it as usable evidence to the LLM.**

中文：

> **A2 是检索后使用资格控制器。当前 R3a 实例中，A2 做命题条件化反证准入：当已检索记忆明确反驳问题前提时，A2 将该记忆准入为可用反证并前置给 LLM。**

### 6.3 推荐论文结构

```text
1. Introduction
2. Related Work
3. Problem Formulation
   3.1 Retrieved memory use eligibility
   3.2 Evidence relations
4. Method
   4.1 A2 overview: router + active evidence relations
   4.2 R3a: counterevidence admission
   4.3 No-op policy and safety boundary
5. Experiments
   5.1 HaluMem and memory systems
   5.2 Five-route A/B design
   5.3 Main result: A_gated vs B_gated
   5.4 Trigger coverage
   5.5 Paired flow analysis
   5.6 Ablations
6. Error Analysis
   6.1 False positive counterevidence
   6.2 Gate miss cases
   6.3 Dynamic Update failure
7. Limitations
8. Conclusion
```

---

## 7. 当前最高风险

### 风险 1：A2 被质疑为答案抽取器

防御：

```text
A2 不输出答案，只输出 evidence relation。
A2 不使用 gold。
A2 不使用 question_type。
A2 不重新检索。
A2 不按相关性重排。
```

### 风险 2：H 上升

事实：

```text
全量 B_gated 相比 R0:
C +3.89 pp
H +2.37 pp
O -6.26 pp
```

必须承认 B 让模型更敢答，其中一部分变成 hallucination。需要 precision audit 和 selector ablation 控制风险。

### 风险 3：Dynamic Update 未覆盖

事实：

```text
Dynamic Update:
R0 = B_gated = C 14.44%, H 55.00%, O 30.56%
A2 gate = 0
```

处理：

```text
明确写为 R3a limitation。
用 R3b 单独解决，不在 R3a 里硬补。
```

### 风险 4：实验只在 Mem0 Medium

必须跨系统复现。否则只能写 system-specific result。

---

## 8. 当前优先级

### 立即做

1. R3a precision audit；
2. R3a selector ablation；
3. R3a gate recall 改进；
4. R3a 跨系统复现；
5. R3b 设计文档；
6. 更新论文主线和相关文档。

### 暂缓

1. R3c Boundary；
2. Generalization / Multi-hop 主动控制；
3. 学习式 verifier；
4. 多模态；
5. LoCoMo；
6. 端到端训练；
7. 改记忆系统检索器。

---

## 9. 当前最终判断

A2 的研究主线已经从“删掉坏记忆”转为：

> **判断已检索记忆相对于当前问题的使用资格，并在明确 evidence relation 下正向准入可用证据。**

当前已经完成的最强结果是：

> **R3a / Counterevidence Admission 在 Memory Conflict / false-premise yes-no 问题上显著优于 prompt-only correction。**

下一步必须证明：

1. A2-selected evidence 的 precision 足够高；
2. 增益不是简单前置 top-ranked memory；
3. 结果跨系统复现；
4. Dynamic Update 可由独立 R3b 模块处理。
