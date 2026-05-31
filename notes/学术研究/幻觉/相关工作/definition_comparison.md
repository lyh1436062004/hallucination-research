# 定义对照 (definition_comparison)

_维护者：literature_reviewer + taxonomy_builder。_
_目的：标记跨论文同名异义的概念，防止 A2 在写作中被 reviewer 指"概念撞车"。_
_最近更新：2026-05-29。_

---

## 概念 1：adaptive memory use / "何时用记忆"

| 论文 | 定义 | 决策对象 | 决策形式 | 是否学习 |
|---|---|---|---|---|
| Mem-π | 学习"何时生成"指导，生成无益时弃权 | 整段 agent 上下文（一个 query 一次决策） | 二元 GENERATE / ABSTAIN | 是（GRPO 强化） |
| A2 | 判断每条已检索记忆是否有资格进入推理上下文 | 单条记忆 | 三元 ALLOW / BLOCK / COUNTEREVIDENCE | 否（纯规则） |

**结论**：同名"自适应使用记忆"，但 Mem-π 决策的是"要不要造一段新记忆"，A2 决策的是"已有的这条记忆能不能用、是不是反证"。粒度（整段 vs 单条）、形式（二元 vs 三元）、是否学习均不同。

---

## 概念 2：abstention / 弃权

| 论文 | 含义 | 触发 |
|---|---|---|
| Mem-π | 不生成记忆，agent 用原始上下文 | 学习到生成无益时 |
| A2 | ① BLOCK：单条记忆不进上下文；② unknown_only 回答策略：证据不足时强制回答 "Unknown." | 规则判定（低相关/过时/被覆盖/矛盾/超预算；或证据不足） |

**结论**：Mem-π 的 abstain 是"整体不干预"；A2 的"弃权"分两层——记忆级阻断 + 回答级 Unknown。不是同一层次的东西。

---

## 概念 3：decision-content 解耦

| 论文 | 决策侧 | 内容侧 |
|---|---|---|
| Mem-π | decision token d（何时生成），用 Δ-gating 单独给 credit | 生成的指导文本 m（生成什么） |
| A2 | 准入判定（每条记忆 allow/block/counter） | 证据包 E 的构建（COUNTEREVIDENCE 段 + ADMISSIBLE_MEMORY 段） |

**结论**：叙述层面像，但 Mem-π 是在一个生成模型内部对 token 做 credit assignment；A2 是控制器对外部记忆条目做分类 + 打包。必须在论文里显式撇清，否则会被读成"换壳"。

---

## 概念 4：counterevidence / 反证（A2 独有）

| 论文 | 是否有 |
|---|---|
| Mem-π | 无。只有 generate/abstain |
| MMA | 无。连续可靠性重排 |
| A2 | 有。把与"问题前提"冲突的高相关记忆标为反证，路由到纠错式回答 |

**结论**：反证标注是 A2 区别于所有当前近邻的护城河。但注意：A2 自己的 component ablation 显示"去掉反证标签反而准确率 +1 题、幻觉 +1 题"，所以论文措辞应为"反证标签 + adaptive policy 联合作用、反证单独贡献是幻觉控制而非 accuracy 提升"，不可声称反证是唯一决定性组件。

---

## 概念 5：冻结对象（frozen components）

| 论文 | 冻结 | 在训 |
|---|---|---|
| Mem-π | 下游 agent | 记忆模型 π_mem |
| A2 | 记忆库 S + 检索器 R（全冻结） | 无（纯规则控制器） |

**结论**：两者冻结的东西正好相反。这是区分"A2 不是 Mem-π 换壳"的最硬证据之一。
