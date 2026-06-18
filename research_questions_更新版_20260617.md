# A2 研究问题

_项目方向：智能体长期记忆中的检索后使用资格控制；当前主线：Router + 3 active modules；当前已验证模块：R3a / Counterevidence Admission；更新日期：2026-06-17。_

---

## 总问题

在不改动记忆库和检索器的前提下，能否通过一层检索后使用资格控制，判断已检索记忆如何参与当前回答，从而缓解长期记忆问答中的遗漏与幻觉？

当前答案：

> **可以，但目前实证主要成立在 Memory Conflict / false-premise yes-no 场景。当前已验证的是 R3a：Counterevidence Admission。Dynamic Update 和 Boundary 仍需要独立子模块。**

---

## 问题 1：A2 现在到底是什么？

### 研究问题

A2 是检索器、重排器、prompt 工程，还是准入控制器？

### 当前回答

A2 是：

> **post-retrieval use-eligibility controller。**

它不决定“检索哪些记忆”，而是决定：

```text
已检索记忆在当前问题中是否具备使用资格；
如果具备，应以什么证据身份使用。
```

当前架构：

```text
A2 = Router + 3 active modules + default no-op
```

其中：

| 组件 | 作用 |
|---|---|
| Router | 判断是否存在 active evidence relation |
| R3a | `REFUTES_PREMISE`，反证准入 |
| R3b | `TEMPORALLY_SUPERSEDES`，当前值准入 |
| R3c | `INSUFFICIENT_SUPPORT`，证据不足控制 |
| No-op | 无明确 active relation 时不干预 |

### 当前边界

A2 不做：

```text
重新检索
扩展候选池
相关性重排
按 similarity threshold 过滤
按低 lexical 阻断
使用 gold_answer
使用 question_type 路由
使用 baseline_label 路由
```

---

## 问题 2：A2 与普通相关性过滤有什么区别？

### 研究问题

A2 是否只是另一个 top-k / reranker？

### 当前回答

不是。

相关性过滤问：

```text
这条记忆和问题像不像？
```

A2 问：

```text
这条已检索记忆在当前问题中是否有资格作为证据使用？
```

以 R3a 为例，A2 不问“哪条记忆最相关”，而问：

```text
这条记忆是否明确反驳了问题前提？
它是否有资格作为 counterevidence？
```

因此，A2 的对象是：

```text
evidence relation
```

不是：

```text
retrieval relevance
```

---

## 问题 3：当前 A2 已验证的是哪个子模块？

### 研究问题

当前实验验证的是完整 A2，还是某个子模块？

### 当前回答

当前验证的是：

```text
R3a = REFUTES_PREMISE / Counterevidence Admission
```

不是完整 A2。

R3a 的定义：

> 当问题包含一个可验证前提，且已检索记忆中存在明确反驳该前提的记忆时，A2 将该记忆准入为 A2-admitted counterevidence，并前置给 LLM。

主要覆盖：

```text
Memory Conflict
yes/no false-premise questions
```

当前不覆盖：

```text
Dynamic Update
非 yes/no 的 current-value 问题
Generalization
Multi-hop
```

---

## 问题 4：A2 如何“识别”被前置的证据？

### 研究问题

A2 前置的是“正确记忆”吗？它凭什么知道哪条是正确的？

### 当前回答

A2 不识别“正确记忆”。

更准确的说法是：

> **A2 识别一条已检索记忆是否具备作为当前问题前提反证的资格。**

R3a 的 selector 基于：

```text
同主题
明确否定 / 停止 / 改变 / 取消 / 替代等 cue
问题前提与记忆陈述之间的 refutation relation
高置信门控
```

A2 不使用：

```text
gold_answer
question_type
baseline_label
```

因此，不能写：

```text
correct memory selection
前置正确记忆
```

应写：

```text
A2-admitted counterevidence
counterevidence eligibility admission
claim-conditioned counterevidence admission
```

最终是否正确由 gold-only judge 事后评估。

---

## 问题 5：R3a 是否优于 prompt-only correction？

### 研究问题

如果只改 prompt，让 LLM 自己检查反证，是否已经足够？A2 是否有独立价值？

### 当前回答

Mem0 Medium 五路 A/B 显示：在同一个 A2 gate 上，B_gated 明显优于 A_gated。

实验路由：

| Route | 含义 |
|---|---|
| R0 | 原始 baseline |
| A_all | 全量 prompt-only correction |
| A_gated | 同一 A2 gate 上的 prompt-only correction |
| B_gated | 同一 A2 gate 上的 A2-selected evidence admission |
| O_oracle | gold-keyword diagnostic，不作为正式方法结果 |

A2-gated subset：

| route | n | C | H | O |
|---|---:|---:|---:|---:|
| R0 | 410 | 35.85% | 9.76% | 54.39% |
| A_gated | 410 | 51.46% | 34.88% | 13.66% |
| B_gated | 410 | 68.78% | 29.76% | 1.46% |

B_gated vs A_gated：

```text
C +17.32 pp
H -5.12 pp
O -12.20 pp
```

结论：

> **A2-selected counterevidence admission 在目标样本上有独立价值，不只是 prompt-only correction。**

---

## 问题 6：为什么不能只用 A_all 全局 prompt？

### 研究问题

既然 prompt-only 能救一部分 MC，为什么还要 A2 gate？

### 当前回答

A_all 不够干净。

全量上，A_all 的提升有限：

```text
R0:    C 34.73%, H 18.08%, O 47.19%
A_all: C 35.91%, H 15.11%, O 48.98%
```

非门控样本上，A_all 引入 off-target omission 成本：

```text
R0:    C 34.58%, H 19.20%, O 46.22%
A_all: C 33.82%, H 12.46%, O 53.71%
```

因此，A2 gate 的价值是：

```text
只在存在明确 active evidence relation 时干预；
其他样本 no-op，避免全局 prompt 副作用。
```

---

## 问题 7：当前结果的主要风险是什么？

### 风险 1：H 上升

全量上，B_gated 相比 R0：

```text
C +3.89 pp
H +2.37 pp
O -6.26 pp
```

这说明 B_gated 让模型更敢答，其中一部分变成 hallucination。必须通过 precision audit 和 selector ablation 控制。

### 风险 2：Selector 是否真在选 counterevidence

需要证明增益不是来自：

```text
随便前置一条 topic-overlap memory
前置 top-ranked memory
只增加 context salience
```

必须做 selector ablation：

```text
B_selected
B_top_rank
B_random_topic
B_no_relation
```

### 风险 3：Gate recall 不够

当前 gate 覆盖：

```text
MC: 406 / 769 = 52.80%
MC R0-omission: 223 / 434 = 51.38%
```

还有大量 MC omission 没被捕捉。

### 风险 4：Dynamic Update 完全未覆盖

当前：

```text
Dynamic Update gate = 0 / 180
R0 = B_gated
```

说明 R3a 不能解决 DU。

---

## 问题 8：A2 能否解决 Dynamic Update？

### 研究问题

当前 A2 是否能解决当前状态 / 动态更新问题？

### 当前回答

当前 R3a 不能。

Dynamic Update 需要另一个 relation：

```text
TEMPORALLY_SUPERSEDES
```

也就是：

```text
同一实体 + 同一槽位 + 新旧状态
新记忆取代旧记忆
问题问 now/current/latest/recently
```

对应子模块：

```text
R3b = Current-Value Admission
```

R3b 的目标不是反证问题前提，而是：

```text
准入当前值记忆为 current evidence
将旧值记忆降级为 historical/background
```

因此，DU 不能再作为 R3a 的 claim。应明确写成下一步。

---

## 问题 9：A2 是否适用于非 yes/no 问题？

### 研究问题

如果不是 yes/no false-premise，R3a 是否还能用？

### 当前回答

R3a 基本不能直接使用。

非 yes/no 问题需要不同资格关系：

| 问题类型 | 需要的 relation | 子模块 |
|---|---|---|
| current / now / latest 问题 | `TEMPORALLY_SUPERSEDES` | R3b |
| 无证据边界问题 | `INSUFFICIENT_SUPPORT` | R3c |
| 普通事实召回 | `DIRECT_SUPPORT` | no-op |
| 泛化应用 | `SOFT_APPLICATION_SUPPORT` | no-op |
| 多跳推理 | `COMPOSITIONAL_SUPPORT` | no-op |

因此，A2 的完整路线不是把 R3a 强行泛化，而是：

```text
统一原则：使用资格控制
多个 relation-specific 子模块
```

---

## 问题 10：如何评价 A2？

### 回答级指标

| 指标 | 含义 |
|---|---|
| C / correct | 回答与 gold answer 语义一致 |
| H / hallucination | 给出与 gold 矛盾或不支持的具体答案 |
| O / omission | 有可回答事实时回答 Unknown 或遗漏关键事实 |

### 路由级指标

| 指标 | 含义 |
|---|---|
| gate rate | A2 触发比例 |
| gate coverage | 在目标子集中的覆盖 |
| non-target trigger rate | 非目标样本误触发率 |
| no-op rate | 不干预比例 |

### 证据选择指标

| 指标 | 含义 |
|---|---|
| counterevidence precision | A2-selected evidence 是否真反驳问题前提 |
| false-positive evidence rate | 前置证据是否误导 |
| selector recall | 有反证时是否能选出 |
| selected-vs-top-rank gain | 证明不是简单前置 top-ranked memory |

### 配对流转

必须报告：

```text
omission→correct
omission→hallucination
correct→hallucination
correct→omission
hallucination→correct
```

不能只看总 C/H/O。

---

## 问题 11：下一步最重要的问题是什么？

当前优先级：

1. **R3a precision audit**  
   证明 A2-selected evidence 的 counterevidence precision 足够高。

2. **R3a selector ablation**  
   证明不是任意前置记忆都有效。

3. **R3a gate recall 改进**  
   提高 MC R0-omission 覆盖率。

4. **跨系统复现**  
   Mem0 Medium 只是第一系统，至少要跑 MemOS Medium、Mem0 Long、Memobase Medium。

5. **R3b 设计**  
   为 Dynamic Update 单独建立 current-value admission。

暂缓：

```text
R3c Boundary
Generalization / Multi-hop 主动控制
学习式 verifier
LoCoMo / 多模态
端到端训练
修改检索器
```

---

## 当前非目标

当前阶段不关注：

- 图像生成幻觉；
- 泛智能体工具调用幻觉；
- 多模态记忆主实验；
- LoCoMo / Mem-Gallery 扩展；
- 端到端训练；
- 修改记忆库或检索器；
- 声称 A2 是通用记忆真伪判定器；
- 把 A2 写成第二检索器；
- 把 R3a 包装成完整 A2。

---

## 一句话研究问题

A2 当前研究的问题是：

> **当记忆已经被检索出来时，系统能否在不改记忆库和检索器的条件下，判断已检索记忆相对于当前问题的使用资格；并在 false-premise 场景中，将高置信反证记忆准入为可用证据，从而优于 prompt-only correction？**
