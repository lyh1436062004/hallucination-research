**HiAgent 是一套“面向长时序任务的工作记忆（working memory）管理方法**
**把“工作记忆”从线性日志，提升为“子目标层级结构”**
## 解决的问题
在 long-horizon agent 任务中，把所有历史 action–observation 对直接塞进上下文，会导致：
1上下文极长、冗余严重2LLM 难以保持策略一致性3行为逐步退化
HiAgent解决的是in-trial / working memory 的“冗余与失控”问题
**目标是：在单次任务执行过程中，用层级化的子目标来压缩上下文、提高规划稳定性，而不是一个长期记忆系统，更不是一个为记忆幻觉设计的系统。（与ACE有连接）

## 架构：Subgoal = Memory Chunk

复杂任务
   ↓
子目标（subgoals）
   ↓
每个子目标 = 一个 memory chunk

把agent 的 working memory
从mt​=(g0​,s0​,…,gn−1​,sn−1​,gn​,an,0​,on,1​,…)
           ↓
（g0, s0), (g1, s1), ..., (gk, current detailed trajectory)
`mt​`：在时间步 t，传给 LLM 的上下文序列
`gi`：第 i 个子目标
`si`：该子目标完成后的 **摘要观察**
`an,0​`：当前子目标下的第 0 个 action
`on,1`：执行动作 an,k−1​ 后获得的环境反馈
## 关键机制
### 1 子目标生成（Subgoal Planning）
在每个阶段，LLM 会被 prompt 去判断：
- 当前子目标是否完成？
- 是否需要生成一个新子目标？
**先规划子目标，再生成动作，而不是一步一步盲走。**
### 2 子目标级摘要（Observation Summarization）
当一个子目标完成后：
- 对该子目标内的 action–observation 序列进行总结
- 用一个 `si` 替换原始详细轨迹
- 原始轨迹被“遮蔽”，但仍可存储在外部
**用“子目标完成态”来替代完整历史轨迹**，**只要子目标完成，就主动抹除其细粒度轨迹，只保留摘要**，让 **agent 主动决定：哪些信息不值得继续占用 working memory**
### 3 Trajectory Retrieval（按需回溯）
HiAgent 并不是完全丢弃细节：
- 当 agent 判断“需要细节”时
- 可以调用 retrieval，把某个子目标的完整轨迹重新放回上下文
**on-demand recall机制** 


**HiAgent 并没有真的“删除”细粒度轨迹。**  它只是把这些轨迹**从 LLM 的当前上下文（working context）中移除**，  但仍然**保存在外部的 trajectory store 里**，以便之后按需检索。


## 三层
① LLM 的当前上下文：**HiAgent 主要优化**
② 外部轨迹存储
③ 摘要（Summary）只是一个“索引 / 代理”