G是咋来的：A1,D→不让模型在“没材料”的情况下乱猜.但是默认了一个前提：只要材料在，模型就会用对。这个前提在很多真实任务里是不成立的。
            C  →解决的是：一个信念能不能被写入 / 被复用。它没有回答：  这个信念本身，是不是被证据真正决定的。
 所以，  真正的结构幻觉，不仅是“没证据”，还有是“证据在，但对当前结论不起决定作用”。
 所以，  即使结构健康、信念分层，agent 依然可能在“有证据在场”的情况下给出不被证据决定的答案。用RI + II Gate，用结构级因果介入去判断：  一个结论是否真的依赖它声称的证据。
## G Idea：RI²-Mem —— “可验证引用”的多模态记忆（Referential-Integrity + Influence-Integrity Memory）

### 简述

把多模态长程记忆当成**数据库 + 证据图**：  
**任何一条记忆更新、任何一句回答都必须携带可检验的“证据谱系”，并通过两类硬约束：引用完整性（RI）+ 因果影响完整性（II）**。  
做不到就**不允许写入/不允许回答**，或触发**结构修复。在定义上就“消灭”结构幻觉**。
🔪**RI Gate（引用完整性）**=资格审查，引用不能是悬空的：每一个 claim，必须能指回某个具体证据原子，否则不承认这是“有依据的陈述”。
🔪**II Gate（因果介入）**：有引用 ≠ 引用真的有用。如果只动结构—比如遮挡一个图像 region、或临时移除一个引用边，而不改语言模型参数，输出结论却不变，那说明这个证据从来没有真正参与决定。
G可以→区分“被证据决定的结论”和“被模型偏好决定的结论”。

---

## 1) 要解决的“结构幻觉”定义

结构幻觉 = **结构层面的虚构/错配**，不讨论内容真假：

- **悬空引用**：回答/记忆引用了不存在的段落、图像、时间片、track id、memory id（dangling pointer）。
- **错绑锚点**：文本记忆绑定到了错误的图像 region / 视频片段 / 对象轨迹（cross-modal mis-binding）。
- **非法连接**：把不该相连的类型连接（例如 Event→Event 用 Entity-coref 边，或时间顺序边形成环）。
- **伪证据链**：声称“根据 X”但 X 对生成几乎没有因果贡献（spurious attribution）。
- **时间线结构错误**：跨 session 的更新顺序、先后关系在结构里自相矛盾（temporal inconsistency）。

HaluMem 已经指出：记忆系统会在**抽取/更新**阶段出现 fabricated/erroneous/conflicting/missing 记忆点，并在生成阶段放大；并且它把评测下沉到 operation-level（抽取、更新、QA），尤其 QA 会出现“incorrect references or fabricated content”。可以把这段当作“结构幻觉”评测落点的背书。

---

## 2) Contribution

### 贡献 1：**结构幻觉 = 完整性违规的形式化 + 可操作指标

提出**结构幻觉的可检验定义**：
- **RI（Referential Integrity）**：所有引用/边必须指向存在的节点；边类型必须符合 schema；关键约束（时间无环、cardinality）必须满足。
- **II（Influence Integrity）**：任何“证据→结论”的 supports 边都必须通过 **因果介入影响检验**（下面会讲怎么做，且完全是 structure-only）。

输出一套指标：
- **Dangling Reference Rate (DRR)**：悬空引用比例
- **Schema Violation Rate (SVR)**：类型/约束违规比例
- **Provenance Coverage (PCov)**：回答中 claim units 的可追溯覆盖率
- **Causal Grounding Score (CGS)**：通过介入测得的最小影响分数
- **Repair Cost (RCost)**：结构修复需要的最小编辑次数/代价（可做帕累托）
### 贡献 2：RI²-Mem 框架：**“证明携带式（proof-carrying）”多模态记忆**

每次写入/更新/回答都必须产出一个**Provenance IR**（中间表示），类似数据库事务日志 + 证据图。  
通过就 commit；不通过就 repair 或 refuse。  
这与 A-MEM 这类“agentic memory”不同：A-MEM 更像构建/维护机制，而我给出的是**可验证的结构正确性契约**。

### 贡献 3：严格的 **structure-only intervention** 实验范式

直接把“结构”做成因果变量：

- **保持内容 tokens 不变**（同一批图像/文本片段），只改动结构：交换锚点、打断 supports 边、打乱时间边、制造悬空引用
- 看下游 QA/记忆更新的变化 + 系统的 repair 能否恢复  
    这比“相关性曲线”硬一个量级。
---

## 3) 系统全框架

### 3.1 记忆表示：**多模态锚点化的证据图 + 数据库式 schema**
把记忆拆成两类节点：
#### (A) 原子证据节点 `Atom`

不可编辑（immutable），只负责“指向原始观察”：

- `atom_id`
    
- `modality ∈ {text, image, video, audio, embodied}`
    
- **anchor**：
    
    - image：`(image_id, bbox)`
        
    - video：`(video_id, t_start, t_end, [bbox/track])`
        
    - audio：`(audio_id, t_start, t_end)`
        
    - text：`(dialog_turn_id, span_start, span_end)`
        
- `embedding`（用于检索/相似度）
    

#### (B) 派生结构节点 `Derived`

可编辑（editable），但**必须带 provenance**：

- `Entity`：对应对象/人物/概念（可以跨模态绑定 track）
    
- `Event`：跨 session 的事件片段（带时间区间）
    
- `Claim`：一句可引用的陈述（最终回答要拆成 claim units）
    
- `Summary`：层级摘要（可选）

每个派生节点都带：

- `prov_set ⊆ {Atom}`（谱系：它来自哪些原子证据）
    
- `prov_edges`：原子证据之间的结构关系子图（可选，但更强）
#### 边类型（全部 typed）

- `supports(Atom → Claim)**杀“无证据陈述”**`
    
- `refers_to(Claim → Entity/Event)`
    
- `coref(Entity ↔ Entity)声明：两个实体，在当前上下文里，是同一对象。杀“实体漂移”`
    
- `temporal_before(Event → Event)强制系统对时间顺序负责。杀“叙事型幻觉”，语言是通的，时间线是编的`（必须无环）
    
- `part_of(Event → Event)声明：这是一个大事件里的子过程。杀“事件膨胀幻觉”`
    
- `anchored_to(Entity/Event → Atom)`（跨模态锚点）

一句话强调：**“内容在 Atom，结构在图；我只修结构，不修内容。”**

---
### 3.2 关键机制：两道闸门（Gate）把结构幻觉“定义上封死”

#### Gate 1：RI Gate（引用完整性 / schema 完整性）

对任何事务（write/update/answer）检查：

- 所有 id 必须存在（无 dangling）
    
- edge 类型合法（schema）
    
- temporal graph 无环
    
- cardinality：例如一个 `track_id` 同一时刻不能绑定到两个 Entity；一个 Atom 不能同时属于互斥的 Event（自己设约束）
    
- provenance 非空：Derived 节点不能“无中生有”

**过不了就不 commit**。
#### Gate 2：II Gate（因果影响完整性：证据不是“装饰引用”）

**验证的不是“证据是否真实”，而是“证据是否真的被模型用到了”**，纯结构问题。

对每条 `supports(a → c)`（原子证据 a 支持 claim c）做 intervention：

- 令 `ctx` 为当前工作上下文（包含 query、检索到的子图、对话历史等）
- 计算 claim 的对数似然（或答案 span 的对数似然）：
    - `L_full = log pθ(c | ctx ⊕ a ⊕ rest)`
        
    - `L_mask = log pθ(c | ctx ⊕ mask(a) ⊕ rest)`
- 定义影响分数：
    - `IG(a→c) = L_full - L_mask`
        
- 设阈值 `τ`：若 `IG < τ`，则该 supports 边被判为**伪证据链（structural hallucination）** → 触发 repair（换锚点/换证据/拒答）。

**多模态 mask**
- image：mask 对应 bbox 的视觉 token / patch embedding（或在视觉 encoder 输入中遮挡 bbox 区域）
- video：mask 对应时间段特征（或删掉该 segment token）
- audio：mask 对应 time span 特征
- text：   mask span

> 注意：始终只做“移除/遮挡证据 token”的结构介入，不改内容，不做事实核验。

**因为只有多模态才有“region/time-span/track”可做精确介入**。

---
### 3.3 结构修复（Repair）：最小编辑使其通过两道 Gate

当事务失败，不让 LLM 自由重写，而是做**最小结构编辑（minimum edit repair）**，这是约束满足范式。

定义修复算子（全是结构操作）：

- `ReAnchor(entity/event/claim, atom')`：换锚点
    
- `ReLink(u,v, type')`：换边或换类型
    
- `Split(entity/event)`：当绑定冲突时拆分
    
- `Merge(entity/event)`：当重复节点时合并
    
- `Prune(edge/node)`：删掉导致违规的边/节点
    
- `ReOrder(temporal edges)`：调整时间先后（必须无环）
    

目标：最小化  ![[Pasted image 20260204141624.png]]
Δ：不是“模型参数的改动”，  是“对当前回答/结构做的最小修补方案”。
#edits：惩罚为了修幻觉，对原回答/结构做了多少修改
#RI-violations：惩罚引用完整性违规
#II-fail：惩罚因果失败（伪证据）
λ2​≫λ3​≫λ1​

---
### 3.4 回答生成：把输出拆成 **Claim Units + 可验证引用**

强制输出格式（用 function-call / JSON IR）：

- Step 1：LLM 先输出 `claims = [{claim_id, text_span, refs:[atom_id/...], entity/event refs...}]`
    
- Step 2：系统对每个 claim 做 RI + II 检查
    
- Step 3：只把通过的 claims verbalize 成自然语言，并附上引用（或在内部保留）
    

如果某个 claim 无法通过 II Gate（找不到真正影响它的证据），**要么触发 repair（换证据）要么拒答该 claim**（但可以仍回答其他通过的部分）。

直接对应 Mem-Gallery 的“Answer Refusal / Conflict Detection / Knowledge Resolution”这类管理能力维度（可以把它当 evaluation 的自然落点）。Mem-Gallery 把评测拆成 extraction/adaptation、reasoning、knowledge management 三大维度，并覆盖 temporal reasoning、visual-centric reasoning、multi-entity reasoning、conflict detection、answer refusal 等子任务。

---

## 4) 优点

1. **问题定义封闭**：给出“结构幻觉”的可检验定义（RI/II），把 scope 锁死，不会被带跑去讨论事实真伪。
    
2. **可验证性**：不是“感觉更稳”，而是“每条引用都必须通过因果介入检验”。
    
3. **多模态不可替代**：II Gate 依赖 region/time-span/track 级别介入，文本-only 做不出同等粒度。
    
4. **证伪型实验天然**：structure-only intervention 是强因果实验范式
    
5. **可落地**：不用训练新大模型；用现成 MLLM 做几次 forward pass 即可（成本可以做帕累托曲线）。
    

---

## 5) 实验设计

### 实验 A：Structure-only Intervention（核心证伪）

- 固定同一批检索到的 Atom（内容不变）
    
- 人为施加结构扰动（只改边/锚点）：
    
    - swap anchors（把 bbox/segment 对调）
    - drop supports edges（断链）
    - introduce dangling refs（悬空）
    - create temporal cycles（时间环）    
- 比较：
    - baseline（NaiveRAG/普通 memory）
    - 仅 RI Gate
    - RI + II Gate（完整 RI²-Mem）
    - RI + II + Repair（完整 + 修复）

指标：DRR/SVR/PCov/CGS + 下游 QA。

### 实验 B：HaluMem operation-level 定位结构幻觉

HaluMem 提供 operation-level 框架（抽取、更新、QA），并明确 QA 中会出现“incorrect references”。可以把“incorrect references”进一步细分为定义的 RI/II 违规类型，做更细粒度归因。

### 实验 C：Mem-Gallery 多模态长程

Mem-Gallery 是多模态 multi-session 长对话记忆 benchmark，作者给出了系统化维度评测和数据规模（240 multi-session dialogues、3962 rounds、1003 images、1711 QA 等）。用它能证明“不是玩具”。  
并且它强调多模态 + 跨 session 引用与演化，这是结构问题高发区。

---


## 6)骨架

- **Intro**：结构幻觉是 memory agent 可靠性的瓶颈；现有 work 多做 end-to-end QA，不可定位；HaluMem/ Mem-Gallery 显示 operation-level 和 multimodal long-term 是空白/难点。
    
- **Problem**：定义结构幻觉 + RI/II 两类完整性
    
- **Method**：schema + provenance IR + RI Gate + II Gate + minimal repair
    
- **Theory**：若 II Gate 通过，则每个 claim 至少存在一条经介入验证的 evidence 依赖（“可验证引用”性质）
    
- **Experiments**：HaluMem operation-level + Mem-Gallery multimodal long-term + structure-only intervention
    
- **Ablation**：去掉 II / 去掉 repair / 去掉 schema / 只做 entropy pruning 等对比
    
- **Limitations**：不保证事实真伪；阈值敏感；高成本场景的近似策略




