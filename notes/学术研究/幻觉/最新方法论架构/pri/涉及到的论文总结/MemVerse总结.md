## 解决的痛点：解决“长期、多模态、持续学习”场景下的记忆可扩展性与效率问题。
MemVerse 的不是目标是减少幻觉本身
## 架构：双通路 + 分层记忆

![[Pasted image 20260124194639.png]]
***双通路***：
+ **快通路Parametric Memory**，用一个轻量语言模型的权重来存“被压缩后的关键知识”，好处是**立即、可微、推理时延低**。
+ **慢通路Hierarchical Retrieval-based Memory（分层检索式记忆）**，负责持续累积与组织多模态经历，把它们抽象、结构化，形成可检索的长期记忆，好处是**存得全、结构清晰、可追溯**。
+ 快通路里的权重是通过**周期性蒸馏**从长期记忆里抽取“精华”再写回这个轻量模型，从而实现快速 recall
+ 两条通路之间由一个**Memory Orchestrator（记忆编排器）** 统一调度：它用规则控制逻辑管理“写入/更新/删除/检索”等操作，在 parametric memory 与层级检索式记忆之间做路由与协同
(快) Parametric Memory  ←—— periodic distillation ——  Long-term Memory (慢)
          ↑                                          ↑
          └——————— orchestrator 调度检索/写入/更新 —————┘
***分层记忆***：
1) **按时间尺度分层：Short-term vs Long-term**
- Short-Term Memory（STM）：缓存最近对话/交互状态，避免频繁去更新或检索长期存储；论文用滑动窗口保留最近 K 轮 query
- Long-Term Memory（LTM）：持久存储，面向长期、多次交互的累积知识。
1) **按功能/内容类型分类：Core / Episodic / Semantic（三类长期记忆）**
- Core memory：用户相关、较稳定的事实与偏好（用于 personalization）
- Episodic memory：按时间顺序记录的事件型经历（experience log）
- Semantic memory：抽象、可泛化的实体与关系知识（structured knowledge）
- 三种记忆类型，每种对应一个知识图子图，LTM 在形式化上被定义为一个“子图集合 + 原始文本块”的配对结构：每类记忆一个图 Gk​，同时保留原始对话 chunk C 作为可追溯底座。
3) **“层级化”的结构化方式：用知识图做索引，并保留证据指针**
- 直接存原始 chunk 会低效且易检索错，于是先把 chunk 压缩成 salient description，再抽取实体与类型关系，构建 Multimodal Knowledge Graph；更关键的是，每个节点/边都保留指向支持它的原始 chunk 的引用，并可链接回对应的多模态数据，从而支持可追溯与多跳推理。

## 对多模态的处理
MemVerse 并不是把图/音/视频以原生形式直接存进记忆，而是先把多模态输入对齐到文本，再在文本上做抽象与结构化（KG 化），同时保留回指到原始多模态证据的指针。
### 第一步：多模态 → “对齐文本块” S



##  **解决了什么幻觉**、**没解决什么幻觉**
### **主要缓解的是**检索噪声型幻觉
（1）因 context 太长导致的遗漏
（2）因 retrieval 噪声导致的错误引用
但其实，**MemVerse 并没有把“幻觉”作为一等问题建模。**
### 没有解决的幻觉
***(1) 记忆写入阶段的幻觉**
entity 抽取错了怎么办？image → text 本身就 hallucinate 怎么办？
**(2)记忆更新冲突的幻觉**
**(3)证据级可追溯幻觉****

它主要就不是解决幻觉的