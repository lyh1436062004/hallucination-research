它是一篇**上下文工程（context engineering）论文**
### 问题聚焦
它解决的问题是：“上下文如何能长期演化，而不被自己吃掉？”[[A-MEM总结|语义漂移幻觉]]
**核心目标是：让上下文在不断自我改写中不坍缩，并能持续积累有效策略。**
	==**ACE 解决的是“上下文不会越来越空”，==  
	==但它没有解决“上下文是不是越来越错”。==

ACE 在解决的幻觉是**结构性幻觉**（上下文不再承载足够信息，导致行为退化）
而HaluMem / Mem-Gallery 讨论的幻觉是**语义性幻觉**，错误信息被写入→ 被当作事实反复使用→ 新推理建立在错误前提上→ 越来越自信、越来越错


### ACE 的核心框架
**1 三角色架构（Generator / Reflector / Curator）（结构性创新**）
     把“生成、反思、维护”拆给不同角色，而不是让一个 LLM 全干。[[MAGMA总结#一、MAGMA 里的“多图”各自是什么]]与其类似，都是分功能
	Generator——执行任务、生成轨迹
	Reflector——从成功/失败中总结“可复用洞察”
	Curator——把洞察整合进上下文
 **2.Context 表示：Itemized Bullets（条目化上下文）（关键机制**）
	 ACE **明确拒绝**把上下文当成一整段文本
	 而是上下文 = 一组 bullets（条目）；每个 bullet 包含 内容（策略 / 经验 / 规则）+ 元数据（ID、helpful/harmful 计数）+Metadata（任务类型/domain/工具相关）
 **3. 增量更新**
	 ACE 的核心操作不是重写整个上下文，而是生成一小组 delta bullets，只修改相关部分
  **4. 增长 + 精炼 Grow-and-Refine**
	  ACE 并不是无限增长上下文，而是
	      新知识 → grow（追加）
	       冗余 / 低价值 → refine（去重 / 合并）
	  refine 通过- embedding 相似度/ 计数器/轻量规则
	  轻量规则：只看helpful / harmful
	           低价值长期不使用 → 淘汰
	           高度相似 bullets → 合并
	           多次误导 → 降权
### 改进
1.三角色改进，给它的三个角色加“责任约束”。
	Generator——Interaction / Perception Agent
	Reflector——Evidence-aware Memory Analyzer
	Curator——Hallucination-aware Memory Controller
2.把 bullet 设计成“带证据的 memory item”，直接对齐HaluMem的操作级
	memory item包含Claim，**Modality Evidence**，Confidence（置信度），Status（适用/冲突/已弃用）
3.把“轻量规则”升级成“幻觉感知规则”
	     无证据 bullet 禁止长期保留
	     跨模态冲突 → 降权而非合并
	     被用户纠正 → 直接冻结
	     低置信度 + 高频出现 → 危险
	不解决 **“在更新阶段避免幻觉写入”，它是 “即便幻觉已经被写入，也不让它被当作稳定记忆反复使用”


==站在分叉路口：==
###### 1做结构性幻觉
**多模态 agent 的上下文会随着反复总结、压缩、迭代而退化，模型不是“不知道事实”，而是因为上下文退化/错配而推理失败**。---偏多模态，我要解决的是“怎么用 context”，而不是“context 里的东西对不对”。
**优点**：正统继承ACE，难度低， 能很快形成完整 story
**缺点**：它更像是memory 的外围工程，如果未来想做更基础的 memory 研究，会有点“偏
**能做的原因**：很多 agent 长对话论文，解决的是“如何在 token budget 有限的情况下，让 agent 不因为上下文过长而迷失”。它们默认了一个危险前提：被压缩 / 总结 / 保留下来的内容是正确的。没有一篇论文解决“上下文结构是否语义退化的问题”
****
###### 2做语义性幻觉
**多模态 agent 的幻觉不是出在推理阶段，而是出在记忆被错误地写入、更新、并反复使用**。我要解决的是：- 阻断幻觉在后续使用中的传播与累积
**优点**：是当前 agent/memory 的硬问题，上限高，reviewer 会非常买账
**缺点**：系统复杂度高，很容易 scope 爆炸，如果 story 不清楚，会显得杂
**能做的原因**：当前做记忆检索的论文做的是阻断的是“错误检索”，但没有阻断“错误被合理化使用”。
它们做的是尽量只拿对的记忆出来，也是默认一个危险前提：只要检索对了，LLM 会正确使用这些信息。它们做的是memory store → retrieval → reasoning，而memory store → retrieval → **usage filtering** → reasoning。**usage filtering**是**整个领域的系统性空白**


这两个都是做小点