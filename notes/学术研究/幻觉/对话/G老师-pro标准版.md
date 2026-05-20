我已经把你这 3 个 PDF 的核心内容（尤其与你现在要做的“**多模态 + 层级储存结构来降低记忆幻觉**”最相关的部分）读了一遍，并把它们连成一条可落地的架构路线给你。

---

## 1) 三个文件给你的“设计约束”到底是什么

### A. HaluMem 告诉你：幻觉主要不是“答题阶段”，而是“写入/更新阶段”出了问题

- HaluMem把“记忆幻觉”明确成：在**记忆抽取（extraction）/记忆更新（updating）**里出现**编造、错误、冲突、遗漏**，这些上游错误会在生成阶段被放大并诱发更严重的生成幻觉。
    
- 实证结论也很直接：现有系统的幻觉往往**在抽取与更新阶段产生并累积**，然后传播到 QA 阶段；未来研究应做“**可解释、可约束（constrained）的记忆操作机制**”来系统性抑制幻觉。
    
- HaluMem还把指标拆到操作级：抽取看 recall/accuracy/FMR，更新看 wrong/omission，QA 看 wrong/omission……这对你做“新架构”非常关键，因为你可以把贡献点放在 **write/update 的机制创新** 上，而不是只做更强 backbone。
    

> 你的新架构如果只是“检索更准/模型更大”，不一定打中要害；你要把 **写入、更新** 做成“受约束的、可审计的”。

---

### B. Memory in the Age of AI Agents 告诉你：什么叫“层级记忆”，以及它天然适合多模态

- 它把 token-level memory 定义得很宽：**不止 text token，也包括 visual tokens、audio frames 等任何可写入/可检索/可重组的离散单元**。
    
- 它把 token-level memory 的组织方式分成：Flat(1D)、Planar(2D)、Hierarchical(3D)；其中 Hierarchical 的关键是：**多层结构 + 跨层链接（inter-layer links）**。
    
- 以及一个与你“层级储存结构”最贴近的点：在层级存储形态下，系统需要能自动决定“该访问哪一层/哪一种记忆源”（retrieval intent/intent routing）。
    
- 它还明确提到层级路由（coarse-to-fine）能从 domain→episode 逐层缩小搜索空间，提升精度并缓解信息过载。
    

> 所以“多模态层级结构”不是一句空话：**你必须设计跨层链接 + 路由策略**，否则只是分文件夹而已。

---

### C. Mem-Gallery 告诉你：多模态记忆的瓶颈在“组织/维护”，而不是“能不能存图”

Mem-Gallery非常关键，因为它在实验里直接把你要做的事点名成 open problem：

- 长程多模态推理的瓶颈主要不在 backbone，而在**多模态信息如何被结构化、链接、联合推理**；“组织与维护”仍是开放方向。
    
- **视觉信息 token 消耗更狠**，如果不做组织与维护，“把所有多模态内容一股脑塞进上下文”会引入视觉噪声、挤掉关键信息，导致 Full(MM) 甚至比 Full(Text) 更差。
    
- 检索也有铁律：K 增大时 Recall/Hit 上升，但 Precision 系统性下降，噪声变大，导致“检索指标变好但下游任务不一定变好”。  
    甚至文中直接说：MuRAG/UniversalRAG 这类方法 Recall 随 K 上升，但 Precision “drops sharply”，噪声显著增加；而更结构化/有过滤的组织有助于平衡 coverage 与 noise。
    
- 在知识管理任务（knowledge resolution / conflict detection / answer refusal）上，提升 backbone 的收益很有限，更依赖**显式记忆状态跟踪、冲突意识、决策策略**。
    

> 这等于在帮你选题：你应该做的不是“多模态化存储”，而是**多模态记忆的层级组织 + 冲突/更新/拒答策略**——正好呼应你师兄说的“方法论创新”。

---

## 2) 你真正需要的“多模态层级结构”——我给你一个可写成论文的新架构

下面给你一个我认为最适合你现在方向的架构原型：**Evidence–Episode–Semantic 的层级多模态记忆**，核心思想是 **“证据驱动 + 分层提纯 + 受约束更新”**。

我先给总览图（文本版）：

```
                ┌────────────────────────────┐
                │ L3: Semantic Memory (精炼事实层) │
                │ - entity/profile/preferences │
                │ - versioning + validity      │
                └───────────▲────────────────┘
                            │ promote / consolidate
                ┌───────────┴────────────────┐
                │ L2: Episodic Memory (事件层) │
                │ - session/event summaries     │
                │ - links: entity ↔ evidence    │
                └───────────▲────────────────┘
                            │ derived-from
                ┌───────────┴────────────────┐
                │ L1: Perceptual Index (感知索引层)│
                │ - captions / objects / OCR    │
                │ - multimodal embeddings       │
                └───────────▲────────────────┘
                            │ immutable pointer
                ┌───────────┴────────────────┐
                │ L0: Evidence Vault (证据层/冷存) │
                │ - raw images/audio/tool logs  │
                │ - raw dialogue spans          │
                └────────────────────────────┘

 Sidecar: Memory Controller
 - constrained write/update (transactions)
 - conflict detection + refusal policy
 - hierarchical routing (coarse-to-fine)
```

这套结构的关键不是“分 4 层”，而是两件事：

1. **每一条“可被模型当成事实用”的记忆，都必须能追溯到证据**（跨层链接）。
    
2. **写入/更新必须走“受约束操作”**（像数据库事务），避免模型凭空改档案。
    

这正好对齐 HaluMem 强调的“可解释、可约束的记忆操作机制”。

---

## 3) 每一层到底存什么：给你可直接实现的数据结构

### L0 Evidence Vault（证据层，immutable）

存“不会被模型改写”的原始材料：

- 对话原文片段（带 turn_id、speaker、timestamp）
    
- 图像/截图/环境观测（image_id、uri/hash、timestamp）
    
- 工具调用日志（web/DB/OS 输出）
    

**重要：这一层只追加，不更新。**  
因为更新是幻觉高发区，把原始证据设成不可变，后面所有“事实层”的改动都必须引用证据指针。

---

### L1 Perceptual Index（感知索引层，可再生）

给 L0 做可检索的索引（不把它当事实，只当“索引特征”）：

- 图像 caption（可多版本）
    
- objects/tags/scene graph/OCR
    
- 多模态 embedding（例如 text embedding + vision-language embedding）
    

这层是为了解决 Mem-Gallery 的痛点：视觉 token 太贵，不能每次都塞图；你要存“可检索的视觉线索”，需要时再回查证据。

---

### L2 Episodic Memory（事件层，warm）

把多轮交互按 session/事件切块（episode），每个 episode 存：

- `episode_summary`（短文本）
    
- `episode_embedding`
    
- `evidence_ids[]`（指向 L0）
    
- `entities[]`（人/物/地点等）
    
- `claims[]`（结构化断言，见下面）
    

事件层的作用：给层级路由提供“中间层”，让检索能 coarse-to-fine 缩小范围，降低噪声与信息过载（与 survey 提到的层级路由一致）。

---

### L3 Semantic Memory（事实层，hot，小而精）

只存“高置信、长期稳定、可用于回答”的东西（persona、偏好、关系、长期事实等），并且必须：

- **带版本**（versioning）
    
- **带有效期/时间窗**（valid_from / valid_to）
    
- **带证据追溯**（supporting_claim_ids / evidence_ids）
    
- **带冲突标记**（conflict_set_id 或 competing_versions）
    

Mem-Gallery 明确指出知识管理（冲突检测、知识修正、拒答）更依赖显式状态跟踪/冲突意识/决策策略，而不是更强模型。

---

## 4) 你论文里最该“创新”的部分：受约束的写入/更新（把幻觉掐死在上游）

HaluMem 的结论是：幻觉主要在 extraction/update 产生并传播。  
所以你的新架构应该把“写/改记忆”变成一个**可审计、可拒绝、可回滚**的流程。

我建议你引入一个 **Memory Transaction DSL**（事务式记忆操作语言）：

### 4.1 写入（Extraction）= 只允许输出“操作”，不允许输出自由文本记忆

模型只能输出类似：

- `PROPOSE_CLAIM(subject, relation, object, evidence_ptrs, confidence, status)`
    
- `REJECT_AS_DISTRACTOR(turn_span_id)`（对应 HaluMem 的 FMR：抵抗干扰记忆）
    
- `ASK_USER_CONFIRM(claim)`（把低置信的“推断”变成交互确认）
    

这样做的好处：

- **可解释**：每条记忆怎么来的，有证据指针
    
- **可约束**：没有证据/未确认就不能晋升到 L3
    
- **能评测**：直接用 HaluMem 的 extraction 指标（recall/accuracy/FMR）对齐优化目标。
    

### 4.2 更新（Updating）= 必须走“冲突检测 → 版本化 → 决策”

HaluMem把更新幻觉分成：错误修改、遗漏新信息、版本冲突/自相矛盾，并有对应指标。

因此更新操作只允许：

- `MARK_OUTDATED(old_fact_id, reason, evidence_ptr)`
    
- `ADD_VERSION(entity, slot, value, valid_from, evidence_ptr)`
    
- `OPEN_CONFLICT_SET({fact_ids...})`
    
- `RESOLVE_CONFLICT(conflict_set_id, policy=recency|user_confirm|source_trust)`
    

**关键点：永远不要“覆盖式更新”**，而是“追加新版本 + 标记旧版本失效”。  
覆盖式更新最容易被模型胡改。

---

## 5) 层级检索怎么写成“算法点”而不是工程细节（对齐 Mem-Gallery 的 K-噪声问题）

Mem-Gallery的检索分析告诉你：K 变大时 Recall 上升但 Precision 下降，噪声伤害下游推理。  
所以你的层级检索要做成 **“少而高质量（less but high-quality）”** 的策略（文中也强调 selective retrieval）。

我建议的 **coarse-to-fine 层级检索流程**：

1. **Intent Router（检索意图路由）**
    
    - 问偏好/人设 → 优先查 L3
        
    - 问“那张图/某个视觉线索” → L1/L0
        
    - 问“发生在什么时候/多轮事件关系” → L2  
        这与 survey 里“在层级存储中决定访问哪个记忆源”的问题完全一致。
        
2. **L3 → L2 → L0 的逐层下钻**
    
    - 先从 L3 找到候选实体/槽位
        
    - 再定位相关 episodes（L2）
        
    - 最后只在必要时取证据（L0），避免视觉 token 轰炸
        
3. **Post-retrieval Filtering（后过滤）**
    
    - 去重、冲突集优先、时间窗过滤
        
    - 只把“能支持回答的证据包”交给生成器
        

这样做的目标就是：在 K 不需要很大时就拿到高 precision 证据，避免 Mem-Gallery 说的“更高 recall 不等于更好利用，反而 distract 推理”。

---

## 6) 你可以怎么把它写成“论文贡献点”（而不是系统拼装）

给你一个我认为很像顶会风格的贡献拆法（你可以直接拿去写 introduction/approach）：

### 贡献 1：Evidence-anchored Hierarchical Multimodal Memory（证据锚定的多模态层级记忆）

- token-level 覆盖多模态（visual tokens 等）
    
- hierarchical 多层 + 跨层链接
    
- 解决 Mem-Gallery 指出的“结构化/链接/联合推理”瓶颈
    

### 贡献 2：Constrained Memory Transactions（受约束记忆事务）用于抑制写入/更新幻觉

- 直接对齐 HaluMem：幻觉在 extraction/update 产生并传播
    
- 用事务 DSL 把“改记忆”变成可审计动作，避免自由生成式改档案
    

### 贡献 3：Coarse-to-fine Selective Retrieval（层级选择性检索）缓解 K-噪声矛盾

- 针对 Mem-Gallery 的“Recall↑ Precision↓ 噪声↑”现象
    
- 让检索策略真正变成算法点，而不是调 K
    

---

## 7) 实验怎么做，才能一眼看出“你确实降低了幻觉”

### 主实验 1：HaluMem（测“写入/更新幻觉”你是否真的压下来了）

直接报告：

- extraction：recall/accuracy/FMR
    
- updating：hallucination/omission（wrong-upd/missed-upd）
    
- QA：wrong-qa/missed-qa
    

你的系统如果能在 **updating hallucination rate** 明显下降，故事就很完整：你做的是“上游可靠记忆操作”。

### 主实验 2：Mem-Gallery（测“多模态 + 知识管理”）

重点看 KR/CD/AR 三个任务（知识修正、冲突检测、拒答），因为 Mem-Gallery 明确说这些更依赖显式状态跟踪/冲突意识/决策策略。  
此外，你还要展示：在相近 recall 下，你的 precision 更高、下游 QA 更稳，证明你解决了 K-噪声问题。

---

## 8) 你现在卡住的点：如何“层级化多模态”——一句话破局

> **不要把“多模态层级化”理解成“不同模态分不同库”。**  
> 正确理解是：**同一条“记忆事实”在不同抽象层有不同形态，并且这些形态通过证据指针跨层绑定**。

- L0：原图/原文（证据）
    
- L1：图像索引（caption/embedding/objects）
    
- L2：事件（这张图出现在什么情境里）
    
- L3：稳定事实（用户的偏好/实体属性），并能回溯到 L0
    

这样你就同时解决了：

- 视觉 token 太贵（Mem-Gallery）
    
- K 大带来噪声（Mem-Gallery）
    
- 写入/更新幻觉是源头（HaluMem）
    

---

## 附：你上传的文件（方便你随时点开对照）

- HaluMem--V3.pdf
    
- Memory in the Age of AI Agents.pdf
    
- Mem-Gallery.pdf
    

---

如果你愿意，我下一步可以直接按这套架构，帮你把 **“Memory Transaction DSL” 的 schema + 伪代码 + 训练/不训练两种实现路线（纯规则/带轻量学习）+ 消融实验表格**都写出来，让你可以开始动手实现并写方法章节。