# 第十四次指令 — A2 后端信号自适应（阶段1：纯 ControllerConfig，零改封版本体）

**指挥官目的**：五系统 smoke 证明 A2 现状版（固定 min_score=0.30）在真实后端大面积误杀（Supermemory 全阻断79%、Memobase 36%、Mem0×Long 33%）。本轮做**后端信号自适应阈值**——runner 探测每个后端检索回来的 context 的可观测信号，据此构造不同的 ControllerConfig 传给 A2，**不改 a2 包任何代码**。这是"自适应"的第一阶段，先验证纯阈值自适应能否把四后端 QA 的 ΔC（vs baseline）转正。

**本轮不出最终成绩，目的是选定自适应阈值规则 + 拿到四后端真实对照数据，决定是否需要进阶段2（碰本体）。**

---

## 0. 最高优先级红线（违反即作废，必须机器可验证）

**A2 的任何自适应决策，绝对禁止依赖数据集自带的 gold 标签。** 具体：
- `question_type`、`answer`、`evidence`、`difficulty` 这些数据集字段，**禁止出现在**：config 构造逻辑、min_score/阈值计算、任何门控/bypass 分支条件里。
- 这些 gold 字段**只允许**用于最后裁判分类后**按题型拆分报表展示**（看 A2 在各题型上的表现），不允许回流影响 A2 的任何运行时决策。
- 自适应的输入**只能是推理时可得的信号**（见 §2），即从 question 文本 + 检索回来的 context 本身算出的量。

**可验证证明要求**：产物 diag 里必须附一段"无标签自查"：
1. 贴出自适应 config 构造函数的完整源码段。
2. 对该函数源码 grep `question_type|gold|evidence|difficulty|answer`，证明这些词不出现在决策逻辑里（出现在变量注释/报表区不算）。
3. 明确列出自适应实际用到的输入信号清单，逐项标注"来自 question 文本"还是"来自 context"。

---

## 1. 环境与输入

- conda 环境 **o1**，多行 Python 写成脚本文件用 `D:\conda_envs\o1\python.exe 脚本` 跑。
- A2 包：`D:\幻觉\脚本\2.0-修复版\a2\`（**controller/schemas/adapter/answer_pilot 全部封版，禁改逻辑**。本轮只通过传入 ControllerConfig 调参，不改任何 .py）。
- 已有 5 份 judged（复用，不重跑 add）：
  - `outputs\multi_system_smoke\{memos,supermemory,memobase}\smoke_*_judged.jsonl`
  - `outputs\multi_system_smoke\zep\smoke_zep_judged.jsonl`（仅8条有效，账户配额耗尽，**本轮不用 Zep**）
  - `outputs\mem0_long_a2\smoke_judged.jsonl`
- 裁判：gold_only，口径不变，temperature=0，模型 deepseek-chat。
- 4 个独立 deepseek key 沿用第十三次分配（脚本内 set，打印前8位）。

---

## 2. 自适应阈值规则（只用 context/question 信号，禁用标签）

runner 在每题 search 拿到 context 后，探测以下**后端信号**（全部推理时可得）：
- `n_raw`：检索回来的记忆条数
- `avg_mem_len`：记忆平均字符长度
- `has_score`：context 是否提供 retriever_score（五后端目前全 False）
- `has_ts`：context 是否含可解析 timestamp
- 记忆粒度：`avg_mem_len < 50` → 短点；否则 → 长句

据此构造 ControllerConfig（候选规则，具体阈值由 §4 离线投影选定，不要拍脑袋写死）：
- **无 retriever_score 时**：放宽 `min_score`（因为 score 公式里 0.10 retriever 权重恒为缺省 rank 分，把可用记忆系统性压低）。
- **短点后端**（如 Supermemory，avg_mem_len 极小）：用更低的 `min_score` 和 `min_lexical_relevance`（短点 token 少，lexical 天然低，不应按长句标准卡）。
- **长句后端**：用中等 `min_score`。
- `max_allowed` 可按 n_raw 适当放宽（长句多记忆后端如 Memobase avg 28 条，预算可大些）。

> 注意：以上分档依据全是 context 的可观测属性（长度/条数/有无score），**不是题型**。这是合规的核心。

---

## 3. held-out 划分（防 cherry-picking，按后端不按题型）

- **调参集**：Memobase + Mem0×Long（长句后端，定长句档参数）
- **验证集**：Supermemory（短点后端，验证短点档参数对极端粒度泛化）
- **最终 test**：MemOS（全程不参与调参，最后只跑一次确认泛化）

参数标定理由必须是"按后端可观测粒度信号定的、在 held-out 后端验证"，**禁止**"看哪类题/哪个后端 C 高就调成那样"。

---

## 4. 执行步骤

### 步骤1：离线投影选参数（零 API，优先）
- 写 `修正V3\adaptive_threshold_proj.py`：对调参集（Memobase+Mem0）的 judged，**用已有的 raw context 重新过 A2 controller**（传入不同 ControllerConfig 候选），重算 allowed/blocked/answer_policy。
  - ⚠️ 注意：judged 里的 `raw_context_str` 被截断到400字符，**不可用于重算**。必须从原始 search 结果或重新 search 拿完整 context。若 smoke 脚本没存完整 context，则本步改为：在调参集上重新 search（复用已建库，只 search 不 add）拿完整 context 再过 A2。
  - 对每个 ControllerConfig 候选，输出 allowed 数、全阻断率。**注意**：阈值变化只影响"哪些记忆进 context"，最终 C/H/O 需要 LLM 重新回答+裁判，这步 API 不可省——所以离线只能投影"全阻断率/allowed数"，C/H/O 要进步骤2。
- 用全阻断率把候选缩小到 2-3 个最优 config（全阻断率显著下降且不为0的）。

### 步骤2：调参集真实验证（API，仅调参集2后端）
- 对 Memobase + Mem0×Long 的前2 user，用步骤1选出的 2-3 个 config 候选，跑 search→A2→baseline→裁判，出 C/H/O 和配对流转。
- 选出在调参集上 ΔC 最优且 ΔH≤0 的**单一** config 规则。

### 步骤3：held-out 验证（API）
- 用步骤2定稿的同一套规则（不再调），跑 Supermemory（验证集）+ MemOS（最终test）前2 user。
- 看规则是否泛化（ΔC 是否仍为正、全阻断率是否回落）。

### 步骤4：产出
`修正V3\` 下：
- `adaptive_stage1_runner.py`：自适应 runner（含 §0 要求的无标签 config 构造函数）
- `adaptive_stage1_结果.md`：四后端（Memobase/Mem0/Supermemory/MemOS）baseline vs 自适应A2 的 C/H/O + 全阻断率前后对比 + 配对流转 + §0 无标签自查段
- judged 文件各后端独立存

---

## 5. 纪律红线（汇总）
1. **禁用一切 gold 标签做自适应决策**（§0），机器可验证。
2. 不改 a2 包任何 .py（只传 ControllerConfig）。
3. 裁判 gold_only 口径不变，temperature=0，deepseek-chat。
4. 复用已建库，**不重新 add**（省钱核心）；只在需要完整 context 时重新 search。
5. held-out 按后端划分，参数在调参集定、验证集和test集只验不调。
6. 4 key 脚本内 set 不写共享 .env。
7. 出错记录后继续，不全停。
8. 本轮只跑各后端前2 user（与 smoke 同口径，可对照）。

---

## 6. 给执行者的一句话任务
> 读 `D:\幻觉\指令\第十四次---A2后端信号自适应阶段1（纯config零改本体）.md`，在 conda o1 下实现 A2 后端信号自适应阶段1：runner 探测每后端 context 的可观测信号（记忆条数/平均长度/有无score/有无timestamp）构造不同 ControllerConfig 传给 A2（**绝不读 question_type 等任何 gold 标签**，需附机器可验证的无标签自查），先离线投影全阻断率缩小 config 候选，再按 held-out（Memobase+Mem0调参 / Supermemory验证 / MemOS最终test）跑真实 C/H/O 对照，复用已建库不重新 add，产物写 `修正V3\`。
