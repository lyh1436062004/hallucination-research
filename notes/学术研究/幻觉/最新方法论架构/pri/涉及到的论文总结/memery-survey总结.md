
| Section 1 | 为什么“智能体记忆”现在很重要                                  |
| --------- | ------------------------------------------------ |
| Section 2 | 什么是 Agent？什么是 Agent Memory？和 RAG/LLM memory 有啥区别 |
| Section 3 | **Forms：记忆长什么样（存在哪里）**                           |
| Section 4 | **Functions：记忆干什么用**                             |
| Section 5 | **Dynamics：记忆如何写入、更新、检索**                        |
| Section 6 | 数据集、benchmark、开源框架                               |
| Section 7 | 未来方向（多模态、RL、可信性等）                                |
***Section 2:什么是 Agent？什么是 Agent Memory？和 RAG/LLM memory 有啥区别***
         反对分为长期记忆And短期记忆（这是根据use划分）→**Token-level / Parametric / Latent**（根据architecture划分）
         作者提出Memory 的三大“生命周期操作”：**Memory Formation/Memory Evolution/Memory Retrieval**
         **RAG VS Agent** :RAG 是“查资料”，Agent Memory 是“记住经历”。
         **Context Engineering VS Agent**:Context Engineering 是“如何把信息塞进一次输入里”，Agent Memory 是“哪些信息应该被长期保留并持续影响决策”。
         **LLM VS Agent**:LLM Memory 是“模型被训练成什么样”，Agent Memory 是“主体在行动中记住了什么”。
***Section 3:Forms：记忆长什么样（存在哪里）**
          分为**Token-level / Parametric / Latent**（根据architecture划分）
          **Token-level**：记忆以“可见的离散单元”存在（文本片段- 图片描述- 向量 embedding- 图结构节点），又分为1D,2D,3D
         **Parametric Memory**：存进模型参数里
        Latent Memory：存在于模型的隐状态里（- 长上下文- recurrent state- MemoryLLM 一类）
***Section 4:Forms：Functions：记忆干什么用**
         把功能分成三类：Factual Memory/ Experiential Memory/Working Memory
         Factual Memory:事实记忆,记“世界是什么样”(- 用户喜好- 物体属性- 之前说过的事实)📌 幻觉问题最直接相关的就是这里
         Experiential Memory（经验记忆）:记“我以前是怎么做成功/失败的”
         Working Memory（工作记忆）:任务进行中临时用的工作区**(- 当前子目标- 中间推理结果- 当前状态摘要)
***Section 5:Dynamics：记忆如何写入、更新、检索***
         作者提出Memory 的三大“生命周期操作”：**Memory Formation/Memory Evolution/Memory Retrieval**
         Memory Formation:不是所有信息都值得存**
         Memory Evolution:- 合并重复- 删除无用- 更新冲突-结构重组（层级化)📌 未来做“减少幻觉”的黄金切入口
        Memory Retrieval:不是全量检索,而是任务相关+受上下文控制
***Section 7:未来方向（多模态、RL、可信性等）***
          明确指出：幻觉不是 retrieval 的问题，而是 memory dynamics 的问题。没有 evolution / conflict handling 的 memory  ≠ 可信 memory
          - 多模态 memory 仍然薄弱
          - 记忆可信性（trustworthiness）是核心难题
         - 很少方法把 **evidence / provenance** 做进 memory
![[Pasted image 20260124134548.png]]
![[架构1.png]]
