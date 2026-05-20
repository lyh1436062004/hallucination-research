## (i) 记忆方法（13种记忆系统baseline）
### A. 文本记忆（Textual Memory, 8种）
1. **Full Memory (Text)**：把历史对话（含图像信息的文本化表示）尽量全塞进上下文/记忆。
2. **FIFO (First-in-first-out)**：固定容量窗口，按先进先出淘汰旧信息。
    
3. **NaiveRAG**：向量化存储 + 相似度Top-K检索 + 拼接生成。
    
4. **Generative Agents**（Park et al., 2023）：把经历/对话整理成“记忆条目”，再做检索与反思式整合。
    
5. **Reflexion**（Shinn et al., 2023）：引入自我反思/总结来更新记忆与后续行为。
    
6. **MemGPT**（Packer et al., 2023）：把“工作记忆/外部记忆”显式化，用路由与读写策略管理上下文。
    
7. **A-Mem**（Xu et al., 2025）：更偏“agentic maintenance”，强调记忆的组织、选择与维护。
    
8. **MemoryOS**（Kang et al., 2025）：把记忆当作“操作系统”式组件，做更系统化的组织/检索/维护。
### B. 多模态记忆（Multimodal Memory, 5种）
1. **Full Memory (Multimodal)**：尽量原样保留多模态历史（图+文）并用于推理/生成。
    
2. **MuRAG**（Chen et al., 2022）：典型的多模态RAG范式，显式保留视觉表示并检索使用。
    
3. **UniversalRAG**（Yeo et al., 2025）：面向多模态的通用检索增强生成。
    
4. **NGM (Neural Graph Memory)**（Fisher, 2025）：用图结构组织多模态记忆，强调结构化关联。
    
5. **AUGUSTUS**（Jain et al., 2025）：更复杂的多模态记忆组织/使用机制。
## (ii) 问题分类（3个维度 × 每个3个子任务）
### 维度 I：Memory Extraction & Adaptation（记忆抽取与适应）
1. **FR — Factual Retrieval（事实检索）**：从历史对话中找“明确事实型信息”并回答。图1里类似“某人朋友的猫叫什么”这类记忆回忆题
    
2. **VS — Visual-centric Search（以视觉为中心的搜索）**：要求模型定位/返回与问题相关的**图片证据**（例如返回 image_id）
    
3. **TTL — Test-Time Learning（测试时学习/适应）**：对话过程中给出一组视觉示例，测试时要**基于示例归纳概念并泛化**。论文case study明确描述了这种“看示例 → 学概念 → 推断类别”的设置
    
### 维度 II：Memory Reasoning（基于记忆的推理）
4. **TR — Temporal Reasoning（时序推理）**：跨时间线索综合推断（“什么时候发生的？”等）。图1示例中就有“在哪一天遇到某只狗”这种时间点回忆
5. **VR — Visual-centric Reasoning（视觉中心推理）**：要把检索到的历史线索与当前图像联合推理（例如根据记忆里的宠物品种，与当前图片比对判断）
6. **MER — Multi-entity Reasoning（多实体推理）**：涉及多个实体（可文本/可视觉）同时约束的推理
### 维度 III：Memory Knowledge Management（记忆知识管理）⚠️⚠️⚠️幻觉高发区
7. **KR — Knowledge Resolution（知识更新/消解）**：对话里出现新信息推翻旧信息时，能否更新存储并保持一致
8. **CD — Conflict Detection（冲突检测）**：能否检测新信息与既有记忆是否冲突
9. **AR — Answer Refusal（拒答）**：当对话历史**没有支持证据**时，能否拒答/ abstain，而不是编造

## (iii) 测评指标（2+1+2）
### A) 问答质量指标（Performance Metrics）
- **F1 / BLEU-1 / EM**：传统QA自动指标；附录给出了F1、EM、BLEU-1的计算定义（token overlap、exact match、unigram precision）
- **LLM-as-a-Judge**：用 **Qwen-2.5-72B-Instruct** 做裁判，按 {0, 0.25, 0.5, 0.75, 1} 打分并给理由；附录给了rubric与打分prompt结构
### B) 检索指标（Retrieval Metrics）
- **Recall@K / Precision@K / Hit@K**
    论文还展示了一个关键现象：多模态检索（如 MuRAG / UniversalRAG）Recall 往往更高，但随着 K 增大 Precision 可能快速下降，引入噪声，导致“检索变多但回答不一定更好”
### C) 效率指标（Efficiency Metrics）
1. **Information Memorization Time**：交互过程中处理并写入记忆的累计耗时。
2. **Memory Retrieval and Answer Generation Time**：评测时检索记忆 + 生成答案的耗时。