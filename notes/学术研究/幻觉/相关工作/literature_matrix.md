# 相关工作矩阵 (literature_matrix)

_维护者：literature_reviewer。视角：智能体记忆中的幻觉抑制；A2-v0.4 的近邻排雷。_
_最近更新：2026-05-29。_

---

## 矩阵字段说明

- **problem**：论文解决的问题定义
- **method**：核心方法
- **benchmark**：评测数据集
- **metrics**：主要指标
- **limitations**：作者自述或可观察的局限
- **与 A2 的关系**：是否近邻、撞车程度、必须对比/引用与否

---

## 条目

### Mem-π (Adaptive Memory through Learning When and What to Generate)

- **来源**：arXiv:2605.21463v1，2026-05-20，ServiceNow AI Research / Mila 等。
- **problem**：记忆增强 agent 依赖相似度检索，返回的静态条目常与当前查询语境不匹配；且无条件生成式记忆在弱接地/分布外语境下会把幻觉线索传进 agent 行为。
- **method**：把记忆建模为生成式策略 π_mem（独立参数、与下游 agent 分离）。两阶段：①经验蒸馏（SFT 把离线经验库压进参数）；②适应蒸馏（GRPO 强化，以下游任务成功率为奖励）。输出空间加决策 token d∈{GENERATE, ABSTAIN}，并用 decision-content 解耦目标 + 结构化反事实 rollout + Δ-gating 分别学"何时生成"和"生成什么"。
- **benchmark**：WebArena、WorkArena、LifelongAgentBench (DB/OS)、ALFWorld。
- **metrics**：任务成功率 SR（非事实性指标）。平均相对基线 +20%，WebArena 接近 +50%。
- **baselines**：Base agent、RAG、Mem0、Memory-R1、MemRL。
- **limitations**：存在回归区（生成把已验证流程顺序改错，Region 110/010）；全失败区为工具级限制；记忆模型需训练（Qwen2.5-7B，8×H100）；只评 agent 任务成功率，不评记忆事实性/幻觉。
- **与 A2 的关系**：**危险近邻（与 MMA 并列）。表面撞 framing，实质机制相反。**
  - 撞点：①"记忆可能有害"动机；②"决策 vs 内容"二分；③弃权概念；④反对 top-k。
  - 实质差异：Mem-π 用**生成取代检索**、要**训练**、冻结的是**下游 agent**、决策是**整段上下文的二元 generate/abstain**、评 **agent 任务成功率**、**无反证机制**；A2 **不生成不训练**、冻结**记忆库+检索器**、决策是**每条记忆的离散三元 allow/block/counter**、评 **HaluMem 事实性（幻觉/遗漏/准确）**、**有反证标注**。
  - 时间线：早 A2 封版 8 天 → 已是 prior work，不是 concurrent。抢走了"自适应决定何时用记忆 + 弃权防有害记忆"的高层 framing 新颖性。
  - 处理：必须在 related work 正面引用并显式区分；A2 主张收窄为"检索后、不改检索器的离散反证级准入"。
  - 留缝证据：Mem-π 自述所有检索式工作"改进的是何时/如何访问已存条目，但内容写入时已固定"——A2 做的正是它忽略的"检索后使用资格控制 + 反证重标"那一层。

### MMA (头号近邻，已完成正面对比)

- **problem**：记忆可靠性排序。
- **method**：Source / Time / Consensus 三信号可靠性重排（连续式）。
- **benchmark**：本项目自适配到 HaluMem raw retrieved memories。
- **metrics**：经 A2 同口径 answer-level（准确/幻觉/遗漏）。
- **与 A2 的关系**：最危险近邻。已完成 held-out2 对比（A2 adaptive 在记忆冲突 70% vs MMA-TRI 36.67% / MMA-ST 43.33%）。差异：MMA 连续重排无显式反证；A2 离散准入 + 反证。
- **待补**：MMA source 在主实验被设为 neutral（等于削掉一条腿），需补一个非 oracle source credibility 的公平对照（V0.5）。

---

## 待补条目（占位，后续 literature_reviewer 轮次填充）

- Memory-R1 / Mem-α：写入端 + 学习式记忆管理（learned memory operations）。
- MemRL：Q-value 式 utility-aware 检索。
- ReasoningBank / AutoGuide：离线轨迹蒸馏成可检索指导。
- ParamMem / MemGen / SEAM / R3Mem：生成式 / 参数化记忆（与 Mem-π 同族）。
- MemR3 / MAGMA：检索时控制。
- MIRIX / A-MEM / Zep / MemOS / Supermemory：结构化记忆系统（宿主/背景）。
