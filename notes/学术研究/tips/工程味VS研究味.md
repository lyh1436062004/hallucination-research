**所谓“工程味”，不是系统复杂、模块多，  
而是：审稿人无法从你的方法中抽象出一个可迁移、可复用、可推广的“研究原则”。**
# 5种情况下的工程味
## 1️⃣ 方法被描述为「条件 + 规则 + 阈值」### 稿人看到什么？

> IF 没证据 THEN 不用  
> IF 冲突 THEN 拒答  
> IF 置信度 < 0.6 THEN 降权

哪怕这些规则**是对的、是必要的**，  
**第一眼信号就是：**

> “这是一组人为设计的 safety heuristics。
## 2️⃣ 模块是“为这个问题定制”的，而不是“问题的抽象实例”
### 工程味的典型描述

> “We add a conflict detector.”  
> “We add a refusal module.”  
> “We add a hallucination filter.”
这在工程上完全合理，但在学术上：

> 它们看起来像 **patches for known failure cases**。### 审稿人想要的不是 patch，而是 principle
## 3️⃣ 方法的动机是「修 bug」，而不是「发现缺失能力」**最致命的一条**
### 工程味动机（危险）我在修系统

> “LLM agents hallucinate, so we fix it.”
### 研究味动机（安全）我在发现 agent 的能力缺口

> **“LLM agents lack the ability to reason about the reliability of their own memories.”**

## 4️⃣ 实验回答的是「有没有用」，而不是「学到了什么」
### 工程味实验
- 成功率 ↑
- hallucination rate ↓
### 研究味实验
- agent 在什么时候选择不信记忆？
- 哪些信号主导了 trust decision？
- 没有该能力时，错误如何累积？
**审稿人喜欢“行为变化的解释”，  而不仅是指标变化。**
## 5️⃣ 复杂性“在系统外部”，而不是 agent 内部
### 工程味
- system enforced rules
- hard constraints
- external controller
### 研究味
- agent reasons
- agent decides
- agent learns

**复杂性只要“看起来像 agent 在思考”，  就不会被嫌工程味。**


- 工程味论文在 **ACL / EMNLP / AAAI / IJCAI**  
    → 完全没问题，甚至很受欢迎
    
- 但在 **NeurIPS / ICLR**  
    → 你必须额外证明“这是一个研究抽象”
