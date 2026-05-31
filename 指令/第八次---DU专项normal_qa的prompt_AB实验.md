# DU 专项：normal_qa prompt A/B 实验（低风险，不碰 controller）

**指挥官目的**：DU 诊断已定位三层根因。本实验只尝试救"根因 A（回答层时间错配 + 过度弃答，约 12 条 omission，答案明明在 allowed 里却答 Unknown）"。手段是**只改 normal_qa 分支的 prompt**，加一句"多记忆时间态综合"指令，在 DU 50 条上做 A/B，看能否把这部分 omission 救回。

**关键纪律**：本实验**只改 normal_qa 分支 prompt 文本**。不碰 controller.py、不碰 schemas.py、不碰路由条件、不碰 conflict_correction 分支（保 MC/MB 不变）。

---

## 0. 诊断依据（为什么这么改）

DU 50 条全部走 normal_qa，answer_policy 全是 answer，0 反证，100% 含时间限定词（"as of 某日"/"如何演变"），0% yes/no。
错误分布（阈值 0.6）：
- omission 25 条：其中 **12 条答案在 allowed**（证据够却答 Unknown）← 本实验目标
- omission 还有 7 条答案被 blocked（准入误杀，本实验不碰）
- hallucination 14 条：8 条答案在 allowed（选错时间点的值）、5 条没检索到
- gold_nowhere 共 ~11 条（检索层，A2 救不了）

本实验**只可能影响"答案在 allowed"的那部分**（约 20 条）。理论天花板：把 12 条 omission 救回一部分转 correct；副作用风险：可能让模型在多值里更激进 → 部分变 hallucination。所以必须 A/B 对照看净变化。

---

## 1. 环境与输入

- conda 环境：**o1**（命令前缀 `conda run -n o1 python ...`）
- 回答模型 & 裁判模型：**deepseek-chat**，temperature=0（与历史一致，可比）
- 输入数据（只读）：`D:\幻觉\outputs\heldout2\a2_minieval_a2_heldout2.jsonl`，取 `question_type == "Dynamic Update"` 的 50 条
- 代码包：`D:\幻觉\脚本\2.0-修复版\a2\`
- 裁判：`D:\幻觉\脚本\2.0-修复版\a2\judge_answer_pilot.py` 的 **gold_only**（照搬，不改）

---

## 2. 两个臂（A/B）

只改 `halumem_answer_pilot.py` 里的 `build_normal_memory_qa_prompt`，新增一个变体开关：

### 臂 A = `du_normal_v1`（baseline，现状 normal_qa，不改）
现状 prompt 原文：
```
You are a memory QA assistant.

Use only the provided memory context.

Answer the question directly using admitted evidence.
If the context lacks the needed fact, answer exactly:

Unknown.

Rules:
- Do not use the No. Correction format unless the question contains a false premise.
- Do not add unsupported dates, causes, motivations, or background.
- Keep the answer to one sentence.
```

### 臂 B = `du_normal_v2`（加时间态综合指令）
在臂 A 基础上，新增"多记忆时间态综合 + 放宽日期严格匹配"的指令：
```
You are a memory QA assistant.

Use only the provided memory context.

The memories may describe how an attribute changed over time, with different
timestamps. When the question asks about the latest/current state or how
something evolved:
- Synthesize across the relevant memories and report the most recent supported state.
- If a memory clearly supports the answer, do NOT answer Unknown merely because
  its date does not exactly match the date in the question.
- Use the memory whose content best matches the asked attribute.

Answer the question directly using admitted evidence.
If no memory supports the asked fact at all, answer exactly: Unknown.

Rules:
- Do not use the No. Correction format unless the question contains a false premise.
- Do not invent values, dates, causes, or background not present in the memories.
- Keep the answer to one sentence.
```

> 实现：给 normal_qa 分支加 variant 开关（"du_normal_v1"/"du_normal_v2"），只切换这段文本。conflict_correction 分支、unknown_only 分支、insufficient_memory 分支、路由条件**全部不动**。

---

## 3. 流程

1. 筛 DU 50 条。
2. 臂 A：用 du_normal_v1 prompt 逐条调 deepseek-chat（temperature=0, max_tokens=128），存 `du_ab_answers_v1.jsonl`。
3. 臂 B：用 du_normal_v2 prompt 同样跑，存 `du_ab_answers_v2.jsonl`。
4. 两臂都用 gold_only 裁判判 C/H/O，存 `du_ab_judged_v1.jsonl` / `du_ab_judged_v2.jsonl`。
5. 汇总对照 + 配对分析。

总调用量：2 臂 × 50 ×（1 回答 + 1 裁判）= 200 次。

---

## 4. 输出（放 `D:\幻觉\脚本\2.0-修复版\outputs\du_ab\`）

| 产物 | 文件名 |
|---|---|
| 臂A回答 / 裁判 | `du_ab_answers_v1.jsonl` / `du_ab_judged_v1.jsonl` |
| 臂B回答 / 裁判 | `du_ab_answers_v2.jsonl` / `du_ab_judged_v2.jsonl` |
| 汇总 | `du_ab_summary.md` |

`du_ab_summary.md` 必须含：
1. 两臂 C/H/O（n=50）+ ΔB vs A。
2. **配对流转表**：v1→v2 每条的 label 变化，统计
   - omission→correct（救回，目标）几条
   - omission→hallucination（恶化）几条
   - correct→hallucination / correct→omission（打坏 baseline 对的）几条
   - hallucination→correct（顺带修好）几条
3. 列出所有"omission→hallucination"和"correct→其它"的恶化案例明细（question/gold/v1答/v2答），供指挥官判读副作用。

---

## 5. 成功判据

| 判据 | 阈值 | 含义 |
|---|---|---|
| C 提升 | ΔC ≥ +4pp（约救回 2 条以上净增） | 值得纳入 |
| H 不恶化 | ΔH ≤ +3pp | 副作用可控 |
| 净流转为正 | (omission→correct + hallu→correct) > (correct→坏 + omission→hallu) | 真有用 |

- 三条都满足 → du_normal_v2 纳入，DU 单独用这个 normal_qa 变体。
- C 涨但 H 也涨超阈值 → 记录权衡，由指挥官定夺。
- C 没涨或净流转为负 → 判定 DU 是 controller 层真合成问题，本 prompt 救不动，**DU 定为 V0.5 limitation**，进多系统评测。

---

## 6. 纪律（红线）

1. 只改 normal_qa 分支 prompt，加 variant 开关。
2. 不碰 controller.py / schemas.py / halumem_adapter.py。
3. 不碰路由条件、不碰 conflict_correction / unknown_only / insufficient_memory 分支。
4. 不改裁判 gold_only。
5. temperature=0，deepseek-chat。
6. 输出只写 `2.0-修复版\outputs\du_ab\`。

---

## 7. 给执行者的一句话任务

> 在 conda o1 环境下，只改 `D:\幻觉\脚本\2.0-修复版\a2\halumem_answer_pilot.py` 的 normal_qa 分支 prompt，新增 du_normal_v1（现状）和 du_normal_v2（加多记忆时间态综合+放宽日期严格匹配）两个变体，在 `a2_minieval_a2_heldout2.jsonl` 的 50 条 Dynamic Update 上各跑一遍，gold_only 裁判判 C/H/O，做配对流转分析（重点统计 omission→correct 救回数 与 omission→hallucination 恶化数），结果写进 `2.0-修复版\outputs\du_ab\du_ab_summary.md`。不碰 controller、不碰路由、不碰其它分支。
