# A2 项目进度汇总（供对外咨询）

_整理日期：2026-06-03。本文件汇总当前数据资产、A2 方法论、离线评测可行性、遇到的问题与解决思路、后续规划，供向外部专家咨询建议。_

---

## 0. 一句话背景

**A2 是一个"检索后、推理前"的记忆准入控制器**——记忆系统已检索出若干记忆条目，A2 在它们进入大模型推理上下文之前，逐条判断：**允许进入 / 阻断进入 / 作为反证进入**。A2 **不改记忆库、不改检索器、不重新检索、纯规则零训练**。评测基准是 HaluMem（操作级记忆幻觉 benchmark），指标是 QA 三分类 **C(正确)/H(幻觉)/O(遗漏)**，三者互斥、和为 100%。

---

## 1. 当前数据资产（位置 + 规模 + 质量）

所有 baseline（**不挂 A2** 的原始系统表现）数据已归集到 `D:\幻觉\data\<系统>\<数据集>\`，每份含 `<sys>_<ds>_qa.jsonl`（每题一条记录）+ `meta.json`。

HaluMem 两个数据集：**Medium**（20 users，3467 题）、**Long**（20 users，3467 题，每 user 对话更长）。问题分 6 类：Memory Boundary / Basic Fact Recall / Memory Conflict / Generalization & Application / Multi-hop Inference / Dynamic Update。

### 1.1 数据总览（baseline，gold_only 裁判，deepseek-chat，temp=0）

| 系统 | 数据集 | 题数 | users | C / H / O | raw_memories 非空率 | 状态 |
|---|---|---|---|---|---|---|
| MemOS | medium | 3467 | 20 | 2270 / 848 / 349 (65.5/24.5/10.1%) | 100% | ✅ 完整可用 |
| MemOS | long | 3467 | 20 | 2258 / 850 / 359 (65.1/24.5/10.4%) | 100% | ✅ 完整可用 |
| Memobase | medium | 3467 | 20 | 1016 / 356 / 2095 (29.3/10.3/60.4%) | 99% | ✅ 完整可用 |
| Memobase | long | 3467 | 20 | 892 / 231 / 2344 (25.7/6.7/67.6%) | 99% | ✅ 完整可用 |
| Mem0 | medium | 3467 | 20 | 1204 / 627 / 1636 (34.7/18.1/47.2%) | 100% | ✅ 完整可用 |
| Mem0 | long | 3467 | 20 | 1077 / 484 / 1906 (31.1/14.0/55.0%) | 93% | ✅ 完整可用 |
| Supermemory | medium | 3467 | 20 | 1339 / 1641 / 487 (38.6/47.3/14.1%) | **14%** | ⚠️ 数据质量存疑（见 §4.1） |
| Supermemory | long | — | — | — | — | ❌ 未跑 |

> **每条记录字段**：question, question_type, gold_answer, evidence, difficulty, **raw_memories（检索回的结构化记忆列表，不截断）**, context_str_full（完整拼接 context）, baseline_response（系统原始回答）, baseline_label（C/H/O）。
> raw_memories 完整是关键——它让 A2 任何版本可**离线复用**（见 §3）。

### 1.2 各系统数据来源差异（重要，影响可比性）

- **MemOS / Memobase**：本轮集中跑（一个 key 跑全部 20 user），从 add 建库到 QA 完整复现。
- **Mem0 medium**：因 Mem0 免费版 retrieval 配额限制（见 §4.2），采用**一 user 一 key（20 个独立 key）**分片跑后合并。
- **Mem0 long**：用早先完整跑出的历史预跑文件（含每题 context + system_response），本轮用**与其他系统完全相同的 gold_only 裁判统一重判**，保证口径一致。
- **Supermemory medium**：一 user 一 key 分片跑，但 threshold 配置导致检索大面积失败（见 §4.1）。

---

## 2. A2 方法论（当前 v0.4，纯规则零 LLM 零训练）

### 2.1 定位与流水线

```
用户问题 → 固定记忆库 → 固定检索器 → 已检索记忆
  → 【A2：检索后准入控制】→ 准入后的记忆(允许/反证) → LLM 生成回答
```

A2 **只接收 question + 检索回的记忆列表**，输出每条记忆的动作：ALLOW（允许）/ BLOCK（阻断）/ COUNTEREVIDENCE（作为反证）。**全程纯 Python 规则，不调用 LLM，不依赖任何数据集标签（question_type 等）**——这是为保证换数据集也能工作。

### 2.2 准入打分（每条记忆）

```
score = 0.40·lexical + 0.25·slot_match + 0.15·entity_overlap + 0.10·retriever_score + 0.10·freshness
```
- `lexical`：问题词与记忆词的覆盖率
- `slot_match`：问题槽位（job/health/location/preference 等）与记忆槽位是否匹配
- `entity_overlap`：实体重叠
- `retriever_score`：检索器给的相似度（**多数真实后端不提供，缺省用 rank 兜底**）
- `freshness`：时间新鲜度（**无 timestamp 时返回 0.5**）
- 阈值：`min_score=0.30`，低于则 BLOCK；`max_allowed=8`（预算上限）

### 2.3 规则流水线（打分后的使用资格判断）

按顺序：query 反证检测 → update 链支配 → 矛盾对检测 → 槽位值合并 → 时间支配（新值压旧值）→ 槽位 top1 保护 → 预算裁剪。

**反证语义只认 4 类对**：关系有/无伴侣、偏好喜欢/不喜欢、健康正常/异常、位置旧/新。

### 2.4 回答策略（3 种，由准入结果触发，不读标签）

- 若有 counterevidence 或问句是 yes/no 或 answer_policy=纠错 → **conflict_correction**（纠错格式："No. Correction: ..."）
- 若准入为空（insufficient_memory）→ **unknown_only**（答 Unknown）
- 否则 → **normal_qa**（正常回答）

### 2.5 当前最稳结论（来自 proxy held-out2 数据）

在 HaluMem **记忆冲突 / 错误前提纠正** 子集上，A2（准入+反证标注+自适应回答）比可靠性重排基线（MMA）更强：A2 记忆冲突准确率 70% vs MMA 36-43%。**A2 的优势来自显式反证建模，不是简单 top-k 截断。**

---

## 3. A2 离线评测可行性（已实测验证，关键基础设施）

### 3.1 核心原理

A2 是 post-retrieval，输入就是"检索回的记忆"。因此只要 baseline 阶段把每题的 **完整结构化 raw_memories 存盘**，之后 A2 的任何版本（v1/v2/自适应…）都可以**离线读盘复用**，不再触碰记忆系统。

### 3.2 QA 阶段烧两种 API，离线只省其一（实测确认）

| 步骤 | 调用 | 离线复用能否省 |
|---|---|---|
| 1. 检索 context | 记忆系统 retrieval API | ✅ 省（读盘，不再检索） |
| 2. A2 处理 | 纯 Python 脚本 | 本就零成本 |
| 3. 生成回答 | deepseek LLM | ❌ 省不掉（每版 A2 都要重新生成答案） |
| 4. 裁判 C/H/O | deepseek LLM | ❌ 省不掉 |

**实测铁证**：把 Mem0 user0 的 raw_memories 存盘后离线跑 A2，Mem0 仪表盘 retrieval 消耗**纹丝不动**（停在 35%）；在线 A2 与离线 A2 的 C/H/O 结果一致（59/7/98 vs 60/6/98）。

**结论**：离线复用省掉的是**稀缺的记忆系统额度**（Mem0/Supermemory 这种几把 key 就烧穿的付费墙），省不掉 deepseek（但 deepseek 是自有 key、便宜、非瓶颈）。**这让 A2 可以低成本反复迭代。**

### 3.3 各系统离线复用的价值不同

- **Mem0**：retrieval 是硬瓶颈（每轮 user-QA 约 16-19%，一把 key 约只够 5 轮），离线复用**省命**。
- **Supermemory**：search 几乎不耗额度，离线复用**省时间**（search 带 rerank 慢）。
- **MemOS / Memobase**：自有/本地，无硬额度墙，离线复用**省时间 + 服务负载**。

---

## 4. 遇到的问题 + 当前解决思路

### 4.1 【待决】Supermemory threshold=0.7 导致检索大面积失败

- **现象**：Supermemory×Medium 3467 题里只有 14% 真正检索到记忆，86% 空 context；baseline 被迫瞎编，幻觉率高达 47.3%（异常，官方榜单只有 22%）。
- **根因（已用实证定位）**：Supermemory 检索的相似度阈值 `threshold=0.7` 太严。抽查发现：**简单事实题能召回，但 Memory Conflict（带错误前提）和带时间限定的题全被卡成 0 召回**——因为这类题"问句措辞"与"记忆原文措辞"相反/不同，相似度算低被丢弃（false negative）。降到 0.3 即可召回。
- **注意**：`threshold=0.7` 是 **HaluMem 官方 eval 脚本的默认值**，我们没有偏离官方口径——但官方这个默认值本身可能就是 Supermemory 榜单表现的成因之一。
- **当前争议点（正在咨询）**：见 §6 的核心问题。

### 4.2 【已解决】Mem0 免费版 retrieval 配额封顶

- **现象**：Mem0 免费版 retrieval（search+get）配额仅 1000 次/key，跑到一半收到"quota exceeded"邮件。
- **解决**：① 一 user 一 key（20 个独立 key，每 key 只需 ~150-200 次 search，在配额内）；② baseline 阶段存盘 raw_memories，A2 离线复用不再触碰 Mem0。Medium 已用此法跑完，Long 用历史文件重判。

### 4.3 【已解决】API key 账户隔离导致跨 key 数据碎片化

- **现象**：早期想"一把 key 额度用尽就换下一把继续灌同一批数据"，结果发现 Supermemory/Mem0 不同 key = **完全独立账户，数据不互通**（实测：key1 能搜到的记忆，key2/key3 搜到 0 条）。跨 key 灌的数据碎成几块，无法合并检索。
- **解决**：改为"一 user 一 key"——每个 user 的库完整待在自己 key 的账户里，不跨账户。因 HaluMem 本身按 user 隔离检索、指标逐题计算，**分账户与单账户观测等价**，最后**池化**（合并所有题算一次 C/H/O，不是平均各 user 百分比）。

### 4.4 【已定 V0.5】双时态（bi-temporal）问题

- A2 现在只用记忆的单一 timestamp（陈述时间）做"新压旧"判断，但真实场景有两个时间维度：**事件发生时间**（valid time）vs **陈述/记录时间**（transaction time）。当问句锚定某事件时间、但有更晚的陈述去更正它时，A2 现有逻辑会撞对撞错全凭运气。**已决定 V0.4 不碰，归 V0.5**。

### 4.5 【已知】A2 全开在真实后端上负贡献

- 五系统 smoke 诊断发现：A2 现状版（对所有题型全开）在所有真实后端上 **C 下降、H 大降、O 暴涨**（净负贡献）。
- 原因：① `min_score=0.30` 阈值过拟合早期 proxy 短记忆，在真实后端长句/短点记忆上大面积误杀；② A2 不该处理 Generalization/Multi-hop 这类**推理题**（答案不在记忆里逐字存在，过滤反而删掉发挥素材）。
- 注：A2 在 proxy 数据的记忆冲突子集上是正贡献（§2.5），问题出在"全题型全开"和"真实后端记忆格式适配"。

---

## 5. 后续规划

1. **补齐 baseline 矩阵**：Supermemory×Medium 重搜（待 §6 检索口径决策）+ Supermemory×Long 跑。其余 7 格已完整。
2. **A2 自适应重设计（核心）**：让 A2 不依赖标签、从 question+context 的可观测信号自适应；只在合适的题型/后端介入，不在推理题上帮倒忙。**目标是把"全开负贡献"修成"该出手时才出手"。**
3. **离线挂 A2 全量评测**：基于已存盘的 raw_memories，对每个系统跑 baseline vs +A2 的 C/H/O 对照（离线、低成本、可反复迭代）。
4. **定位答辩材料**：用 ablation 证明 A2 的价值来自"使用资格判断（反证/冲突/时间）"而非"相关性过滤（避免被当成重排器）"。

---

## 6. 正在纠结、想请教的核心问题（最希望得到建议）

**问题：A2 定位是"检索后、使用前"的准入控制器，明确不是检索器/重排器。那么"检索阈值"该怎么设，才能既让检索正常工作、又不让 A2 越界去干检索器的活？**

具体两难：

- **检索阈值设高（如官方 threshold=0.7）**：检索对"措辞不匹配但语义相关"的题（尤其记忆冲突题）大面积漏召（false negative），baseline 拿空 context 瞎编，A2 也无米下锅 → 两边都坏。
- **检索阈值设低（如 0.3）或用 top-k 不设阈值**：检索返回更多候选，但 A2 用它的"lexical 相关度(占打分 40%) + min_score"把低相关的剔掉——**这部分本质上是在做相关性过滤，看起来像 A2 替检索器又做了一遍检索/重排**，违反"A2 不是检索器"的定位。

**我们目前倾向的思路（想请专家评判是否合理）**：
1. 检索口径统一为 **top_k=20、不设相似度阈值**（与 Mem0/MemOS 一致；baseline 和 +A2 用完全相同的检索输入）；
2. A2 的 headline 贡献明确为**使用资格判断**（反证标注、冲突解决、时间支配），相关性过滤降级为辅助 guard；
3. 用 ablation（关掉 A2 的相关性 block、只留使用资格规则）证明：A2 在记忆冲突上的增益**不来自相关性过滤**，从而守住"A2 不是重排器"的定位。

**想请教**：
- 上述"top_k 不设阈值 + A2 只做使用资格 + ablation 守定位"的思路，方法论上站得住吗？
- 检索阈值这种"系统检索配置"的选择，在论文里怎么交代才不被质疑为"为 A2 量身定做检索"？
- A2 打分里的相关性成分（lexical/min_score）该保留还是彻底剥离，才能让"A2 是准入控制器而非重排器"的定位最干净？

---

## 附：关键文件路径

| 用途 | 路径 |
|---|---|
| 归集后的 baseline 数据 | `D:\幻觉\data\<系统>\<medium\|long>\` |
| A2 代码包（封版） | `D:\幻觉\脚本\2.0-修复版\a2\`（controller.py 等） |
| 项目主文档 | `D:\幻觉\README.md`、`research_questions.md`、`Research Roadmap.md` |
| HaluMem 数据集 | `D:\幻觉\github\HaluMem\data\HaluMem-{Medium,Long}.jsonl` |
| 五系统 smoke 横向对比 | `D:\幻觉\脚本\2.0-修复版\outputs\multi_system_smoke\五系统横向对比_诊断汇总.md` |
