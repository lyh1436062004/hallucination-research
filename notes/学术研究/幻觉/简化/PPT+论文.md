## PPT 文件夹综合发现

**两份独立汇报**:
- **材料 A**:`Slides(1).pdf` — **HKU Data Science 组**(2026.05.10)Agent 架构汇报,自研 nanobot/CLI-Anything/OpenSpace,**不做 hallucination,但 OpenSpace 是个 A2 潜在 host system 候选**
- **材料 B**:7 张微信图片(2026.05.08)— **记忆管理综述汇报**,逐一介绍 7 个系统

## 🚨 材料 B 暴露出 3 篇关键漏网论文(Paper/ 里都没有)

| 系统            | 机构         | 风险等级      | 必须确认的事                                                                            |
| ------------- | ---------- | --------- | --------------------------------------------------------------------------------- |
| **Memory R1** | LMU Munich | **🔥 最高** | RL 训练 LLM **主动管理显式记忆**,双智能体协作(记忆写入+回答),Exact Match 奖励 — **是否做 admissibility?**    |
| **LightMem**  | 浙大         | **🔥 高**  | 三阶段(Sensory→STM→LTM),**soft insert** — "soft insert" 听起来像某种 admissibility 形式      |
| **MemGen**    | NUS        | 中         | Latent Memory,Reasoner→Judge→Weaver 三模块,**有 Judge 模块** — 是 admissibility judge 吗? |

**这三篇都是 2025-2026 年最新工作,且 PPT 汇报特意挑出来讲,意味着是组里关注的方向**。如果 Memory R1 真的做 admissibility,A2 立题可能受冲击。**必须补读才能确认 A2 是否站得住**。

## 其他材料 B 系统判断

- **M3-Agent**(已读) ✅ — RL 是检索策略,非 admissibility
- **Mem0 2.0** — 写入端优化(ADD-only + 混合检索),非 A2 位置
- **MemoraX AI** — 商业产品,有"归因机制",但学术价值待考
- **大模型记忆管理综述总结** — 三类分法(工作流驱动外挂记忆 / 学习驱动外挂记忆 / 模型内化记忆),A2 写 related work 时可借鉴这个分类框架

## 材料 A(HKU)的额外发现

- **OpenSpace 的 Context Stack** 设计(Rules Memory + Relevant Recall + Session Memory + Auto Memory)是个**清晰的 A2 接入点**,如果不想用 HaluMem/MIRIX 当 host,OpenSpace 也是选项
- **隐患**:HKU 组如果后续给 OpenSpace 加 admissibility 模块,会和 A2 直接撞车 — 需关注 `github.com/HKUDS/OpenSpace` 后续动态

## 阶段一资源吃完了吗?

| 资源 | 状态 |
|---|---|
| 用户笔记(对话+组会+方法论架构+秘塔) | ✅ 全部读完 |
| Paper/ 文件夹 18 篇 | ✅ 13/18 读完,5/18 跳过/不引 |
| HaluMem 仓库 | ✅ 读完,可行性确认 |
| Mem-Gallery 仓库 | ✅ 读完,降级到 camera-ready |
| 4 个 Awesome list | ✅ 系统扫描完成,发现 3 个新近邻 |
| 5 个新近邻论文 | ✅ MemR3/SSGM/Multi-Layered Memory/LoCoMo/LoCoMo-Plus |
| PPT 文件夹 | ✅ 读完,暴露 3 篇漏网论文 |
| **Memory R1 / LightMem / MemGen** | **❌ 未读,可能影响 A2 立题** |

---

**陆含,请回**:

**a. 立刻派 paper-analyst 补读 Memory R1 + LightMem + MemGen 3 篇?**(强烈推荐 — 这是阶段一最后一块拼图,如果不读,A2 论文可能漏掉关键 prior art)

**b. 或者跳过这 3 篇,直接进入阶段二(细化方法论 / 修笔记 / 输出阶段一总结)?**

我推荐 **a 立刻补读**,3 篇并行 20-30 分钟搞完。


---
| 维度 | 结果 |
|---|---|
| 关系 | **写入端 RL,不是 A2 的 prior art** —— 但是 LoCoMo 上必须做的 baseline |
| 介入位置 | Memory Manager(写入端 ADD/UPDATE/DELETE/NOOP)+ Answer Agent(检索后相关性过滤) |
| Hallucination 研究 | **零** —— 全文无 "hallucination" 一词,无可信度评估 |
| Memory Distillation | 过滤"**不相关**"条目,**不是过滤"不可靠"** —— 这是关键切割 |
| LoCoMo 数据 | **训练+测试主集** —— A2 用 LoCoMo 必须做 baseline,F1 45.02 vs Mem0 30.41(+48%)是个硬数字 |
| 代码 | **未开源**(截至 2026.01 v5),复现 PPO+GRPO 成本高 |
| 数据集重合 | LoCoMo / MSC / LongMemEval 主战场;**HaluMem / Mem-Gallery 不在** |

**🎯 A2 在 LoCoMo 上的 baseline 阶梯更新**:
```
Full-Context 87.52% > MIRIX 85.38% > Memory-R1 (F1 45.02, ~62% Judge) > 其他
```

**关键战略调整建议**(agent 提的):**Memory-R1 + A2 能 stack** —— Memory-R1 管写入,A2 管使用,合在一起是"完整的记忆可信度生命周期"。这是个**比 Memory-R1 单独跑更强的实验设计**,可以作为 A2 的"complementary"论证。

**差异化话术核心**(agent 给的):
> Memory-R1 advances **write-side** memory management with RL; A2 operates **downstream** of Memory-R1's scope—governing what retrieved entries are permitted to enter reasoning. Memory-R1 could improve what enters the store, while A2 governs what retrieved entries are permitted to enter the reasoning context.

**当前进度**:3 个后台 agent 完成 1/3(Memory-R1 ✅),剩 2 个(LightMem / MemGen)。Memory-R1 解除威胁,核心拷问通过 1/3。继续等。

---
| 维度 | 结果 |
|---|---|
| 关系 | **不是 A2 的 prior art** —— 整个干预在写入端(Sensory 过滤 + STM 压缩 + LTM 无条件 append) |
| "soft insert" 真相 | **不是 admissibility** —— 只是"append 而非 overwrite"(对应 hard update = 覆写),无任何写入门控 |
| 数据集 | **LongMemEval-S only** —— 单数据集,LoCoMo / HaluMem / Mem-Gallery **都没用** |
| Hallucination | **零** |
| 代码 | `zjunlp/LightMem` 声明开源但"future release",截至论文提交未实际开放 |

## 🚨 PPT 汇报数字颠倒(用户研究素材的准确性提醒)

PPT 上的两个数字**全部出错**:

| PPT 声明 | 论文真实数据 |
|---|---|
| "LongMemEval-S 1605k vs A-MEM 1153k" | **LightMem 30.81k vs A-MEM 1605.81k**(数字反了,LightMem 比 A-MEM 省 52 倍)|
| "LoCoMo 1693k vs Mem0 80k" | **LightMem 论文根本没用 LoCoMo**,数字来源不明 |

**含义**:PPT 汇报本身可能有 bug,**直接信 PPT 数字写进 A2 论文会出事**。**所有从 PPT 转过来的论文数据都要回原 paper 核实一遍**。这是一条新增的研究素材使用准则。

## A2 立题正面 ok

**差异化话术核心**(可直接用):
> LightMem 通过三阶段压缩解决了 token 效率问题,但其 LTM **无选择性写入门控**,也不评估检索后记忆的可信度 —— agent 仍可能将低质量记忆作为推理依据产生幻觉。A2 在固定 store + retriever 的前提下,专注于 post-retrieval admissibility gate,是 LightMem 的**互补**工作。

**LightMem 反而提供了 A2 motivation 的金句**(agent 提出):
> LTM 全量写入 → 噪声累积 → 检索出低质量记忆 → 下游幻觉 —— 这正是 A2 admissibility 的动机入口

**当前进度**:3 个后台 agent 完成 2/3(Memory-R1 ✅ + LightMem ✅),都解除威胁。剩 1 个 MemGen —— **MemGen 的 Judge 模块是最后一个未确认的 admissibility 风险点**。继续等。

---
陆含,**MemGen 报告回来 — 不是 prior art,但 PPT 又一次失真**:

|维度|结果|
|---|---|
|关系|**不是 A2 的 prior art** —— latent memory 体系内根本没有 admissibility 概念|
|PPT 误读|**PPT 写的"Reasoner → Judge → Weaver 三模块"是汇报人重新包装**,论文原本**只有 Trigger + Weaver 两个模块**(没有 Reasoner,没有 Judge)|
|Memory Trigger 真相|决策的是 **timing(generation-time 何时生成 latent memory)**,**不是 admissibility**|
|Memory 形式|$M_t \in \mathbb{R}^{K \times d_{\text{model}}}$ — **连续向量矩阵,不可读文本**,A2 操作的 token-level external memory 完全不同分类|
|数据集|ALFWorld/GSM8K/GPQA/KodCode/TriviaQA,**HaluMem/LoCoMo/Mem-Gallery 都不在**|
|代码|部分开源 KANABOON1/MemGen,GRPO 脚本未发布|

**A2 切割点最清晰**:A2 做 **token-level readable memory 的 admissibility**,MemGen 做 **latent vector memory 的 generation timing** — **两者在 memory taxonomy 上不在同一层**,完全正交。

## 🚨 第二次发现 PPT 汇报失真(系统性问题)

|PPT 失真|真实|
|---|---|
|LightMem 数字|PPT 数字颠倒(LightMem 实际比 A-MEM 省 52 倍,不是更多)|
|MemGen 模块|PPT "Reasoner/Judge/Weaver" 是二次包装;实际只有 Trigger + Weaver|

**研究素材使用准则更新**:所有从 PPT 转过来的论文数据/模块名,**必须回原 paper 核实**。这是 2 次独立验证的失真。

---

# 🎉 阶段一全部完成

**3 个漏网论文全部解除威胁** —— A2 立题完全站得住:

|论文|拦截层|与 A2 的关系|
|---|---|---|
|**Memory-R1**|写入端 RL|LoCoMo 上必做 baseline,数字硬,**Memory-R1 + A2 可 stack**|
|**LightMem**|写入端 token 效率|写入侧,不冲突|
|**MemGen**|latent memory generation timing|完全不同 memory 分类,正交|

## 阶段一所有威胁通过

**A2 立题的全景近邻地图**:

- 写入端:A-MAC / Memory-R1 / LightMem
- 检索-时(retrieval-time):MMA(reliability)/ MemR3(sufficiency)/ Multi-Layered Memory(softmax)/ SSGM(纯概念)/ MAGMA(intent routing)
- 推理时:ActMem / MemGen(latent generation timing)
- 投毒防御:A-MemGuard
- 整套系统:AMA / MIRIX / G-Memory / AUGUSTUS / HiAgent / ACE
- **post-retrieval admissibility(A2 位置)**:**仍然空白**