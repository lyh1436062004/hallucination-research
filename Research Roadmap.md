# A2 研究路线图

_项目：智能体记忆幻觉中的 post-retrieval usage control；更新时间：2026-05-21。_

---

## 研究定位

本项目当前从泛化的“智能体幻觉”收敛到一个更窄、更可实验验证的方向：在不改动 memory store 和 retriever 的前提下，给已检索出的记忆条目加一层使用前控制器，判断它们是否允许进入推理上下文。

核心命题是：

> 存在一个可单独建模的记忆幻觉子集：问题不在于“没有检索到”，而在于 retrieved memory 在进入 reasoning 前缺少 admissibility control。A2 关注的正是这个 retrieved memory 到 reasoning context 的交接层。

关键区分：

| 概念 | 含义 | A2 如何使用 |
|---|---|---|
| `relevance` | 记忆与当前问题是否语义相关 | 由原 retriever 负责，不作为 A2 主要贡献 |
| `reliability` | 记忆内容本身是否可信 | 可作为判断信号，但不是唯一目标 |
| `admissibility` | 这条记忆在当前任务中能不能被当作推理前提 | A2 的核心控制对象 |
| `usage control` | 对 retrieved memory 的 accept / downweight / quarantine 等动作 | A2 的方法输出 |

---

## 总体路线

```mermaid
flowchart LR
    accTitle: A2 Research Route
    accDescr: This diagram shows the project route from literature mapping to benchmark selection, method design, implementation, experiments, and paper writing.

    literature["文献与近邻排雷"] --> benchmark["数据集与 baseline 决策"]
    benchmark --> method["A2 方法定稿"]
    method --> implementation["HaluMem 插件实现"]
    implementation --> experiments["实验与消融"]
    experiments --> writing["论文写作与投稿"]

    literature --> risk_map["威胁地图"]
    risk_map --> method

    classDef done fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef active fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a5f
    classDef pending fill:#fef9c3,stroke:#ca8a04,stroke-width:2px,color:#713f12

    class literature,risk_map done
    class benchmark,method,implementation active
    class experiments,writing pending
```

当前判断：文献排雷基本完成，立题没有被近邻工作击穿；现在应从“继续读更多”转向“把 HaluMem 实验跑通”。

---

## 阶段 1：文献地图与近邻排雷

状态：基本完成。

目标：

- 明确 A2 与现有 memory / agent hallucination 工作的边界
- 找出必须正面对比的 baseline
- 避免把别人已经做过的方向重新包装
- 形成 related work 的分组逻辑

已完成内容：

| 类别 | 代表工作 | 对 A2 的判断 |
|---|---|---|
| 写入端控制 | A-MAC、Memory-R1、LightMem | 解决“存什么 / 怎么存”，与 A2 的“检索后怎么用”错开 |
| 检索时控制 | MemR3、Multi-Layered Memory、MAGMA | 控制“是否继续检索 / 从哪层检索 / 怎么遍历图”，不是 per-memory usage control |
| post-retrieval reliability | MMA | 最危险近邻，必须正面对比 |
| 结构化记忆系统 | MIRIX、G-Memory、AUGUSTUS、HiAgent、ACE | 可作宿主或背景，但大多不做幻觉专项评测 |
| latent / parametric memory | MemGen、MemVerse | 与 A2 的外部可读 memory 层级不同 |
| 综述 | Memory in the Age of AI Agents、Mitigating Hallucination Survey | 可支撑 post-retrieval 位置重要，但没有覆盖 A2 的 admissibility 空白 |

交付物：

- `GitHub论文总结.xlsx`：309 条论文/方法清单，6 个 sheet
- 近邻威胁地图：MMA 最高，Memory-R1 在 LoCoMo 上必须作为 baseline，其他多为互补或背景
- 引用话术：围绕“承认贡献、限定范围、指出正交空白、说明可组合性”

后续只保留两类阅读：

- 为实验直接服务的 baseline 论文
- 写作中必须引用的 related work

---

## 阶段 2：数据集与 benchmark 决策

状态：进行中，主路线已定。

核心选择：

| 数据集 | 角色 | 原因 | 工程风险 |
|---|---|---|---|
| HaluMem | 主实验 | `memory_source="interference"` 可直接作为幻觉 GT；Memory Conflict / Dynamic Update 与 A2 高度匹配 | 低 |
| LoCoMo 原版 | 扩展实验 / 泛化验证 | 有长期对话、多跳、时序、对抗问题；与 Memory-R1、MemR3、MIRIX 等重叠 | 中 |
| LoCoMo-Plus | 可选文本扩展 | Cognitive 类问题可测试语义断连记忆，但不是多模态 | 低 |
| Mem-Gallery | camera-ready 加分项 | 多模态故事强，结构失败案例丰富 | 高 |
| WebArena / ALFWorld / SWE-bench / AgentBench / OSWorld | 暂不作为主线 | 更偏泛 agent 轨迹，不直接提供 memory hallucination GT | 中到高 |

当前决策：

- 第一篇论文以 HaluMem 为主，不把 WebArena / OSWorld 这类泛 benchmark 作为主战场
- LoCoMo 用于证明 A2 不只吃 HaluMem 标签红利
- Mem-Gallery 暂不作为 6 月底前主实验，避免被环境和多模态标注拖住

交付物：

- HaluMem 数据字段核查
- Memory Conflict / Dynamic Update 子集抽取脚本
- LoCoMo 是否纳入首版的决策记录

---

## 阶段 3：A2 方法定稿

状态：进行中，v0.1 草案已形成。

H1 采用弱化版：

> 在特定记忆冲突与动态更新场景中，memory hallucination 并不完全来自 retrieval miss，而是来自 retrieved memory 的使用许可缺失。A2 目标是建模并控制这一子集，而不是宣称所有长期记忆错误都由 utilization 主导。

第一版方法先做三步：

1. Evidence Check：利用 HaluMem 字段识别记忆来源、干扰记忆、更新链和可验证证据
2. Conflict Detection：用规则和轻量 embedding 检查 retrieved memories 之间的显式冲突
3. Usage Gating：按状态决定是否注入 context

MCU 状态机：

```mermaid
stateDiagram-v2
    accTitle: MCU Status Machine
    accDescr: The state machine maps each retrieved memory item into active, conflicted, deprecated, or unverifiable status before usage gating.

    [*] --> active: 默认检索命中
    active --> conflicted: 与干扰记忆或同批记忆冲突
    active --> deprecated: 被更新链标记为旧版本
    active --> unverifiable: 缺少证据链接
    conflicted --> quarantine
    deprecated --> quarantine
    unverifiable --> downweight
    active --> accept
```

第一版动作：

| 动作 | 触发条件 | 处理方式 |
|---|---|---|
| `accept` | `status = active` | 正常注入 context |
| `downweight` | `status = unverifiable` | 低权重注入，并带不确定标签 |
| `quarantine` | `status = conflicted / deprecated` | 不注入推理上下文 |

暂缓内容：

- `escalate` 和 `abstain` 放到 discussion 或 v2
- 不做 PyTorch 训练
- 不改 memory store 和 retriever
- 不把多模态作为第一版核心贡献

---

## 阶段 4：实现与评估框架

状态：即将开始。

主实现位置：

- 仓库：`D:\幻觉\github\HaluMem\`
- 插入点：`eval_memos.py` 中 `search_memory()` 返回 memories 后、拼接 `context` 前
- 预计工程量：100-200 行 Python

最小 pipeline：

```mermaid
sequenceDiagram
    accTitle: A2 Evaluation Pipeline
    accDescr: The sequence shows how A2 wraps the existing HaluMem retrieval pipeline without changing the store or retriever.

    participant query as 用户问题
    participant retriever as 原始检索器
    participant a2 as A2 控制器
    participant context as 推理上下文
    participant judge as 评测器

    query->>retriever: search_memory(query)
    retriever-->>a2: retrieved memories
    a2->>a2: evidence check
    a2->>a2: conflict detection
    a2->>context: accept / downweight / quarantine
    context->>judge: 生成答案并评测
    judge-->>a2: 幻觉率 / 采纳率 / 拒答率
```

需要实现的文件或模块：

| 模块 | 功能 | 第一版实现 |
|---|---|---|
| `a2_status.py` | 给每条 memory 打 `active / conflicted / deprecated / unverifiable` | 规则驱动 |
| `a2_conflict.py` | 检测同批 retrieved memories 的显式冲突 | sentence-transformers + negation cues |
| `a2_gate.py` | 根据 status 生成 context | 三动作策略 |
| `eval_a2.py` | 跑 no-gate / MMA-like / A2 对比 | 复用 HaluMem 评测逻辑 |
| `judge_adoption.py` | 计算 Soft Adoption Score | DeepSeek-v4 或 OpenAI-compatible judge |

模型与 API 决策：

- GPT-4o-mini 已下架时，使用 DeepSeek-v4 的 OpenAI-compatible API
- 本地只跑 embedding，不跑 vllm，不做 fine-tune
- 若 DeepSeek judge 不稳定，保留 SiliconFlow / 其他兼容接口作为备份

---

## 阶段 5：实验设计

状态：未开始，依赖阶段 4 跑通。

主对比：

| 实验组 | 作用 |
|---|---|
| No gate | 原始 HaluMem baseline |
| Relevance-only / retriever score | 证明相关性不等于可用性 |
| MMA-like reliability baseline | 正面对比最危险近邻 |
| A2 三动作版本 | 主方法 |
| A2 without conflict detection | 消融 Step 2 |
| A2 accept/quarantine only | 消融 downweight 是否必要 |

主指标：

| 指标 | 含义 |
|---|---|
| Hallucination rate | 最终答案是否被干扰记忆污染 |
| Soft Adoption Score | 答案是否采纳了幻觉 memory，而不是只看文本相似度 |
| Correctness / task score | 答案是否仍然正确，避免过度过滤 |
| Quarantine precision | 被隔离的 memory 中有多少确实是干扰或旧版本 |
| Context budget change | A2 是否显著减少上下文噪声 |
| Refusal / abstention proxy | 第一版不实现 abstain，但记录 answer failure 或无法回答比例 |

优先实验子集：

1. HaluMem Memory Conflict
2. HaluMem Dynamic Update
3. LoCoMo Adversarial
4. LoCoMo Temporal
5. LoCoMo Multi-Hop

---

## 阶段 6：论文写作

状态：未开始，但结构已清楚。

拟定论文故事：

1. 现有长期记忆系统默认“检索到即可使用”
2. 但 retrieved memory 的相关性、可靠性、当前可用性不是同一件事
3. MMA 等方法关注 reliability，MemR3 等方法关注 evidence sufficiency，Memory-R1 等方法关注 write-side policy
4. A2 专门处理 retrieved memory 到 reasoning context 的使用许可问题
5. 在 HaluMem 的干扰记忆和动态更新场景中，A2 能减少幻觉传播，同时保持回答正确性

建议结构：

| 章节 | 要点 |
|---|---|
| Introduction | retrieval 不是终点，usage control 是缺失层 |
| Related Work | 写入端、检索端、结构记忆、post-retrieval reliability、A2 空白 |
| Problem Setup | 固定 store + 固定 retriever；定义 admissibility |
| Method | MCU 状态机 + 三步流程 + 三动作门控 |
| Experiments | HaluMem 主表，LoCoMo 泛化，MMA baseline |
| Analysis | 子集分析、错误案例、Soft Adoption Score |
| Limitations | 规则依赖、DeepSeek judge、未做多模态、未实现 escalate / abstain |

---

## 时间规划

_路线图从 2026-05-21 到 2026-06-30，目标是在 6 月底前形成可投稿初稿。_

```mermaid
gantt
    accTitle: A2 Research Timeline
    accDescr: A six-week roadmap from method freeze through implementation, experiments, analysis, and paper drafting before the end of June 2026.

    title A2 研究推进时间表
    dateFormat YYYY-MM-DD
    axisFormat %m/%d

    section 文献与决策
        近邻排雷收口           :done, lit_close, 2026-05-19, 3d
        HaluMem 字段核查        :active, data_check, 2026-05-21, 2d
        方法 v0.1 定稿          :active, method_freeze, 2026-05-22, 2d

    section 实现
        A2 状态机与门控         :crit, gate_impl, 2026-05-24, 4d
        HaluMem 评测接入        :crit, eval_impl, after gate_impl, 4d
        DeepSeek judge 适配     :judge_impl, 2026-05-24, 3d

    section 实验
        HaluMem 主实验          :crit, halumem_exp, after eval_impl, 5d
        消融实验                :ablation, after halumem_exp, 4d
        LoCoMo 可选扩展         :locomo_exp, 2026-06-08, 7d

    section 写作
        Introduction 和 Related Work :writing1, 2026-06-01, 7d
        Method 和 Experiment         :crit, writing2, 2026-06-09, 8d
        Analysis 和 Limitations      :writing3, 2026-06-17, 5d
        初稿整合与图表               :crit, draft, 2026-06-22, 6d
        投稿前检查                   :milestone, submit_check, 2026-06-30, 0d
```

---

## 当前瓶颈

| 瓶颈 | 具体表现 | 处理策略 |
|---|---|---|
| 方法边界需要钉死 | `admissibility` 与 `reliability` 容易被审稿人混为一谈 | 在 Problem Setup 中给出定义和反例 |
| Soft Score 旧公式有漏洞 | 相似度不等于采纳 | 改成 LLM judge 的 Soft Adoption Score |
| MMA baseline 必须正面对比 | MMA 是最危险近邻 | 在 HaluMem 上实现 MMA-like baseline |
| LoCoMo 标签不足 | 无显式 hallucination GT | 第一版只做 QA/F1 或 Adversarial 子集代理，必要时手工补标 |
| API 模型变化 | GPT-4o-mini 下架 | 改用 DeepSeek-v4 的 OpenAI-compatible 接口 |
| 时间紧 | 6 月底前要看到论文形状 | 不再扩大 benchmark，先跑 HaluMem 主闭环 |

---

## 立即下一步

1. 配置 HaluMem 评测的 `.env`，将 judge 模型换成 DeepSeek-v4 的 OpenAI-compatible API
2. 抽查 `HaluMem-Medium.jsonl` 或当前已下载数据的 3 个 user 样本，确认 `memory_source`、`original_memories`、timestamp 等字段名
3. 写 `a2_status.py`，先用规则把 memory 标成 `active / conflicted / deprecated / unverifiable`
4. 写 `a2_gate.py`，把三动作门控接到 context 拼接前
5. 跑一个最小样本：no-gate vs A2，看干扰记忆是否确实被隔离
6. 再考虑 MMA-like baseline，不要在第一天就陷进完整复现

---

## 资料入口

| 类型 | 路径 |
|---|---|
| 项目规则 | `D:\幻觉\CLAUDE.md` |
| 最新交接 | `D:\幻觉\Claude code\A2研究_工作交接.md` |
| 原始推进记录 | `D:\幻觉\notes\学术研究\之前对话.md` |
| 论文总表 | `D:\幻觉\notes\学术研究\幻觉\GitHub论文总结.xlsx` |
| HaluMem 仓库 | `D:\幻觉\github\HaluMem\` |
| 论文 PDF | `D:\幻觉\Paper\` |
| 研究笔记 | `D:\幻觉\notes\学术研究\幻觉\` |
