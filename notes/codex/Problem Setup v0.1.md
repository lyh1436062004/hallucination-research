# Problem Setup v0.1

_项目：A2 plug-in for memory hallucination mitigation；用途：阶段 0 研究问题冻结稿；日期：2026-05-22。_

---

## 1. 研究问题

本研究关注智能体长期记忆系统中的一种特定幻觉来源：**检索到的记忆并不一定适合被当前推理过程使用**。

第一版研究问题定义为：

> 在固定 memory store 和固定 retriever 的前提下，能否通过一个 post-retrieval usage control plug-in，在 retrieved memories 进入 reasoning context 之前判断其可用性，从而降低记忆幻觉传播？

这个问题刻意不问“如何检索得更准”，也不问“如何训练一个更强的底座模型”。A2 只处理检索完成后的交接环节：retriever 已经返回一批候选记忆，agent 准备把它们放进上下文进行推理，此时需要判断哪些记忆可以用、哪些应该降权、哪些必须隔离。

---

## 2. 核心观察

现有 memory-augmented agent 通常默认：

1. retriever 返回的内容是有用的
2. 语义相关的记忆可以直接进入 context
3. LLM 能在推理时自行处理冲突、过时或错误记忆

A2 的出发点是：这些默认假设在 memory conflict 和 dynamic update 场景下并不稳定。

典型失败链条如下：

```text
query
  -> retriever returns relevant but problematic memory
  -> memory enters reasoning context without usage control
  -> LLM treats it as usable evidence
  -> answer adopts outdated / conflicting / interference memory
  -> memory hallucination propagates into final response
```

A2 要阻断的是第三步：**retrieved memory 到 reasoning context 的无条件注入**。

---

## 3. 关键概念

| 概念 | 定义 | A2 中的角色 |
|---|---|---|
| `relevance` | 记忆与当前 query 是否语义相关 | 由原始 retriever 主要负责，不是 A2 的核心贡献 |
| `reliability` | 记忆内容本身是否可信、是否与事实或证据一致 | A2 的重要判断信号之一 |
| `admissibility` | 记忆在当前任务中是否允许作为推理前提使用 | A2 的核心控制对象 |
| `usage control` | 对 retrieved memory 采取 accept / downweight / quarantine 等处置 | A2 的直接输出 |
| `memory hallucination` | agent 因错误、冲突、过时或不可验证记忆而生成不可靠回答 | A2 要缓解的目标现象 |

最重要的区分是：

```text
relevant does not mean reliable
reliable does not always mean admissible
retrieved does not mean usable
```

举例：

| 情况 | relevance | reliability | admissibility | A2 动作 |
|---|---|---|---|---|
| 当前事实的正确记忆 | 高 | 高 | 高 | `accept` |
| 语义相关但来自干扰源 | 高 | 低 | 低 | `quarantine` |
| 可能有用但缺少证据 | 中到高 | 不确定 | 中到低 | `downweight` |
| 旧版本记忆被新记忆替代 | 高 | 历史上曾可靠 | 当前不可用 | `quarantine` |

---

## 4. 系统设定

第一版 A2 采用最小侵入式设定：

| 组件 | 设定 |
|---|---|
| memory store | 固定，不修改写入逻辑 |
| retriever | 固定，不修改检索算法 |
| LLM backbone | 固定，优先走 API |
| A2 plug-in | 插在 retrieval 之后、context construction 之前 |
| 数据集 | 首版使用单模态 HaluMem |
| 训练 | 首版不做 PyTorch 训练 |

A2 的作用位置：

```text
query
  -> search_memory(query)
  -> retrieved_memories
  -> A2 usage control
  -> gated_context
  -> LLM answer
  -> evaluation
```

不把 A2 插在以下位置：

| 位置 | 为什么第一版不做 |
|---|---|
| memory 写入前 | 会变成 write-side control，容易与 Memory-R1 / A-MAC 混淆 |
| retriever 内部 | 会变成 retrieval optimization，容易与 MemR3 / MAGMA 混淆 |
| LLM 解码内部 | 会变成 decoding intervention，容易与 SENTINEL / VASparse / TruthPrInt 混淆 |
| answer 生成之后 | 会变成 post-hoc correction，容易与 Woodpecker / Volcano 混淆 |

---

## 5. 首版假设

### H1：弱化版主假设

> 存在一个可单独建模的 memory hallucination 子集，其中错误并非主要来自 retrieval miss，而是来自 retrieved memory 在进入 reasoning context 前缺少 admissibility control。

这个假设不声称所有长期记忆错误都由 utilization 造成，也不否认 retrieval 在总体错误中可能是主瓶颈。A2 只锁定 retrieved memory 已经出现、但其使用资格没有被显式判断的子问题。

### H2：HaluMem 子集假设

> 在 HaluMem 的 Memory Conflict 和 Dynamic Update 场景中，A2 的 usage control 能降低干扰记忆或旧记忆进入 context 的比例。

### H3：效果假设

> 相比 no-gate baseline，A2 能降低答案对 problematic memory 的采纳率，同时不显著损害回答正确性。

---

## 6. 输入与输出

### 输入

A2 接收：

| 输入 | 说明 |
|---|---|
| `query` | 当前问题或任务请求 |
| `retrieved_memories` | 原始 retriever 返回的候选记忆 |
| `metadata` | 记忆来源、时间、更新链、证据链接等字段 |

HaluMem 首版优先使用的字段：

| 字段或信号 | 用途 |
|---|---|
| `memory_source="interference"` | 标记干扰记忆，触发 `conflicted` |
| update / original memory 相关字段 | 标记旧版本记忆，触发 `deprecated` |
| timestamp / session 信息 | 支持 recency 和 dynamic update 判断 |
| memory text | 用于简单冲突检测和 context 构造 |

字段名以明天代码核查结果为准，本文件只冻结逻辑，不冻结具体字段拼写。

### 输出

A2 输出：

| 输出 | 说明 |
|---|---|
| `gated_memories` | 允许进入 context 的记忆 |
| `audit_log` | 每条记忆的 status、action、reason |
| `gated_context` | 拼接给 LLM 的最终上下文 |

---

## 7. A2 v0.1 方法

第一版方法分三步：

```text
Step 1: status labeling
Step 2: conflict detection
Step 3: usage gating
```

### Step 1：status labeling

为每条 retrieved memory 标记状态：

| 状态 | 含义 |
|---|---|
| `active` | 当前可用，默认状态 |
| `conflicted` | 来自干扰源，或与其他记忆 / 证据冲突 |
| `deprecated` | 被更新链替代的旧版本记忆 |
| `unverifiable` | 缺少足够证据，无法确认可靠性 |

### Step 2：conflict detection

第一版优先规则驱动：

1. 如果 HaluMem 字段已经标记为 interference，则直接判为 `conflicted`
2. 如果是 dynamic update 中的旧版本，则判为 `deprecated`
3. 如果同批 retrieved memories 语义高度相近但存在明显否定、时间、实体冲突，则判为 `conflicted`
4. 无证据但未发现冲突的记忆标记为 `unverifiable`

### Step 3：usage gating

| status | action | context 处理 |
|---|---|---|
| `active` | `accept` | 正常注入 |
| `unverifiable` | `downweight` | 低权重注入，附带不确定提示 |
| `conflicted` | `quarantine` | 不注入 |
| `deprecated` | `quarantine` | 不注入 |

第一版不实现 `escalate` 和 `abstain`，只在讨论和后续版本中保留。

---

## 8. Baseline 与对比

首版最低对比：

| 方法 | 说明 |
|---|---|
| `no_gate` | 原始 retrieved memories 全部进入 context |
| `a2_gate` | A2 处理后进入 context |

优先扩展对比：

| 方法 | 说明 |
|---|---|
| `relevance_only` | 只按检索分数或相似度过滤，验证 relevance 不等于 admissibility |
| `mma_like` | 模拟 reliability scoring baseline，正面对比 MMA 类思路 |

消融：

| 消融 | 目的 |
|---|---|
| `a2_without_conflict_detection` | 验证冲突检测是否贡献效果 |
| `a2_without_downweight` | 验证三动作是否优于二动作 |
| `field_only` vs `field_plus_semantic_rule` | 区分标签利用和通用冲突检测能力 |

---

## 9. 评测指标

第一版重点指标：

| 指标 | 含义 |
|---|---|
| problematic memory entry rate | 干扰 / 旧记忆进入 context 的比例 |
| hallucinated memory adoption rate | 答案是否采纳 problematic memory |
| correctness / F1 | 答案正确性 |
| quarantine precision | 被隔离的记忆中有多少确实 problematic |
| context token change | A2 是否减少上下文噪声 |

旧的相似度式 Soft Score 不作为主指标。新的采纳指标定义为：

> 给 judge 看到 query、answer、problematic memory，判断 answer 是否在语义上采纳了该 problematic memory。

这称为 `Soft Adoption Score` 或 `adoption rate`，避免“文本相似不等于采纳”的问题。

---

## 10. 预期贡献

第一版 A2 的贡献不在于复杂模型，而在于问题位置和可验证机制：

1. 明确区分 `relevance / reliability / admissibility`
2. 将 memory hallucination 的一类失败定位到 retrieved memory 到 reasoning context 的使用许可环节
3. 提出一个 inference-time plug-in，不改变 store、retriever 和 LLM backbone
4. 在 HaluMem Memory Conflict / Dynamic Update 场景中验证 usage control 能降低幻觉记忆采纳
5. 给出可解释的 audit log，说明每条 memory 为什么被 accept、downweight 或 quarantine

---

## 11. 当前不做什么

为了两日内形成闭环，第一版明确不做：

| 不做 | 原因 |
|---|---|
| 多模态主实验 | Mem-Gallery / MIRIX 工程成本过高 |
| PyTorch 训练 | 时间不够，且会改变 plug-in 定位 |
| 重写 retriever | 会把问题变成 retrieval optimization |
| 完整 Memory-R1 复现 | RL 成本高，不适合两日目标 |
| 完整 MMA 复现 | 可先做 `mma_like` baseline |
| `escalate / abstain` | 第一版动作过多会拖慢实验 |

---

## 12. 明天代码任务接口草案

建议最小函数签名：

```python
def apply_a2_gate(query: str, retrieved_memories: list[dict]) -> tuple[list[dict], list[dict]]:
    """
    Return gated memories and an audit log.
    Each audit item should include memory id/text, status, action, and reason.
    """
```

建议 audit log 字段：

| 字段 | 说明 |
|---|---|
| `memory_id` | 原始 memory 标识，如果存在 |
| `memory_text` | 原始记忆文本 |
| `status` | `active / conflicted / deprecated / unverifiable` |
| `action` | `accept / downweight / quarantine` |
| `reason` | 规则触发原因 |
| `source_fields` | 使用到的原始字段 |

最小输出示例：

```json
{
  "memory_id": "m_001",
  "status": "conflicted",
  "action": "quarantine",
  "reason": "memory_source is interference",
  "source_fields": {
    "memory_source": "interference"
  }
}
```

---

## 13. 成功标准

明晚前，如果能回答下面 5 个问题，就说明阶段 0 到阶段 3 的核心已经真正落地：

1. A2 插在 HaluMem 哪个函数之后、哪个 context 拼接之前？
2. HaluMem 哪些字段能直接支持 status labeling？
3. A2 是否降低 problematic memory 进入 context 的比例？
4. A2 是否降低答案采纳 problematic memory 的比例？
5. A2 是否没有明显损害 correctness / F1？

这 5 个问题就是接下来所有工程和实验的北极星。

