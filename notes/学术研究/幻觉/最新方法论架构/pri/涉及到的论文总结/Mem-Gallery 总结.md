# 论文本身方法
## (i) 记忆方法（13种记忆系统baseline）
### A. 文本记忆（Textual Memory, 8种）
1. **Full Memory (Text)**：把历史对话（含图像信息的文本化表示）尽量全塞进上下文/记忆。
2. **FIFO (First-in-first-out)**：固定容量窗口，按先进先出淘汰旧信息。
    
3. **NaiveRAG**：向量化存储 + 相似度Top-K检索 + 拼接生成。
    
4. **Generative Agents**（Park et al., 2023）：把经历/对话整理成“记忆条目”，再做检索与反思式整合。
    
5. **Reflexion**（Shinn et al., 2023）：引入自我反思/总结来更新记忆与后续行为。
    
6. **MemGPT**（Packer et al., 2023）：把“工作记忆/外部记忆”显式化，用路由与读写策略管理上下文。
    
7. **A-Mem**（Xu et al., 2025）：更偏“agentic maintenance”，强调记忆的组织、选择与维护。
    
8. **MemoryOS**（Kang et al., 2025）：把记忆当作“操作系统”式组件，做更系统化的组织/检索/维护。**自导向函数调用**当大模型觉得“内存”里的信息不够回答用户问题时，它会主动调用函数去“硬盘”里把数据调出来（Paging In）。当“内存”快满时，它会主动把不重要的信息踢出去（Eviction），或者把重要信息归档到“硬盘”。
### B. 多模态记忆（Multimodal Memory, 5种）
1. **Full Memory (Multimodal)**：尽量原样保留多模态历史（图+文）并用于推理/生成。
    
2. **MuRAG**（Chen et al., 2022）：典型的多模态RAG范式，显式保留视觉表示并检索使用。embbding，然后算max内积
    
3. **UniversalRAG**（Yeo et al., 2025）：面向多模态的通用检索增强生成。不同类型的问题需要不同类型的知识库，=带了分流器的 MuRAG
    
4. **NGM (Neural Graph Memory)**（Fisher, 2025）：用图结构组织多模态记忆，强调结构化关联。确实保留了节点（Nodes）和边（Edges）。节点代表实体或记忆片段，边代表它们之间的关系（如时间顺序、因果关系）。它的节点里存的不是简单的文本字符串，而是**Vector Embeddings（高维向量）**。这使得它既有图的**结构性**（知道谁连着谁），又有神经网络的**泛化性**（能通过语义相似度进行模糊检索）。缺点：更新做的很不好，只是加新节点，不剪枝，图越来越大
    
5. **AUGUSTUS**（Jain et al., 2025）：更复杂的多模态记忆组织/使用机制。
## (ii) 测评能力分类（3个维度 × 每个3个子任务）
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
## (iv) LLM与13种记忆方法的关系
LLM的记忆是固定的参数，它定格于它出厂的瞬间，它本身是“失忆”的，我们在 ChatGPT 里聊天时，之所以觉得它记得上一句，是因为程序把你们的整个对话历史（History）作为每一次新提问的前缀，重新发给了 LLM。而**这13种记忆系统是怎么“插”进去的**？“插进去”的过程其实就是Prompt（提示词）的拼接过程：
具体流程如下，你的研究重点在 **Step 2**：
- **Step 1: 用户提问**
    - User: “莉娜那张照片里的狗叫什么？”
        
- **Step 2: 记忆方法工作 (Memory Method)** <--- **这就是你在测的东西**
    - 不同的方法在这里会有不同的算法：
        - _NaiveRAG_：简单算一下余弦相似度，捞出 Top-K 条记录。
        - _Your Method (你的抗幻觉模型)_：先做冲突检测 (CD)，把旧信息剔除，只捞出最新的那条记录。
    - **产出**：一段上下文文本（Context），比如 `Found: [Image_Vector_01, Text: "She named it Oreo."]`
        
- **Step 3: 拼接 (Context Injection)**
    - 系统把 **Step 2 找出的东西** 和 **Step 1 的问题** 拼在一起，变成最终的 Prompt。
    - Prompt: `基于以下信息：[Image_Vector_01, Text: "She named it Oreo."]，请回答：莉娜那张照片里的狗叫什么？`
        
- **Step 4: 骨干模型工作 (Backbone)**
    - 把这个拼好的 Prompt 喂给 GPT-4o（Backbone）。
    - Backbone 只要负责读懂 Prompt 并生成句子即可。

# 涉及到的问题
0.现在的领域现状是，看得清的（多模态）理不清逻辑，理得清逻辑的（文本）看不清图。你要做的，就是一个既能看清图，又能理清逻辑的“多模态记忆管理者”。
多模态方法（MuRAG 等）保留了原始图片，能看到所有细节，但它们缺乏**处理时间与状态变更的逻辑模块**。
虽然 MemGPT 这种“操作系统”机制很先进，但在这篇论文的评测中，为了让它能处理图片，研究者必须先把图片转成文字描述（Caption）。而转成描述的过程中，信息会丢失，导致根本看不见冲突.
1.此外，仅保留多模态信息而不采用结构化记忆 组织的MuRAG和UniversalRAG，其性能表现优于复杂的多模态记忆系统。除了关注记忆架构本身外，如何有效保留多模态信息以最大化记忆架构的效用，仍是亟待解决的开放性挑战。
2.现有多模态方法仍缺乏A-Mem和MemoryOS这类智能维护策略，这也制约了其性能表现。
3.模态记忆方法仍主要聚焦于多模态信息的存储与检索，然而如何在记忆中有效推理多模态内容仍 largely 未被探索。
4.这表明未来方法需要在检索相 关信息与区分过时及冲突信息之间取得平衡， 以构建安全且无幻觉的记忆系统。
5.这表明设计支持动态冲突检测和记忆校正的记忆系统仍是重要方向。

# 或许我能用上的
 1.**Reflexion**