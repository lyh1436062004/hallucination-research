# 第十五次指令 — 完整 Context 资产采集（A2 离线拦截基础设施）

**指挥官目的**：A2 是 post-retrieval 控制器，只吃"检索回来的 context"，**不参与 add/search**。因此只要把每个后端的"每题 question + 完整结构化 context + baseline 回答 + gold"一次性落盘成**资产**，之后 A2 无论怎么迭代（自适应v1/v2、未来双时态、任何新规则）都只需离线读资产→喂A2→裁判，**零 add、零 search、零限流**。本轮就是建这份资产，把最贵最慢的 add/search 阶段一次性固化。

**这是基础设施任务，不出 A2 成绩。** 目标是产出可永久复用的 context 资产文件。

---

## 0. 与第十四次的并发隔离（重要，第十四次正在跑）

第十四次（A2自适应阶段1）正在运行，会碰 Memobase/MemOS/Supermemory 的库和 deepseek key。本轮必须避免踩踏：
- **本轮只做 add+search+baseline 采集，不跑 A2、不跑裁判**（裁判留给离线阶段），因此**不与第十四次争 A2/裁判逻辑**。
- **key 隔离**：本轮采集如需 LLM（仅 baseline 回答用），**换用与第十四次不同的 key**，或**错峰**：等第十四次的某后端跑完再采集该后端。建议优先采集第十四次已经跑完的后端。
- **库隔离**：若需重新 add 全量（见 §2 范围决策），**用不同的 user 命名空间/集合**（如后缀 `_asset_v1`），不要污染第十四次正在用的 `_smoke_v1` 库。
- 执行者开工前先 `list` 一下第十四次进度，协调先后，避免两进程同时对同一后端高频打 API。

---

## 1. 资产格式（关键：完整 + 结构化 + 不截断）

每后端产出 `修正V3\context_assets\<system>_assets.jsonl`，每行一题：

```json
{
  "uuid": "...", "user_name": "...",
  "question": "...", "question_type": "...",   // gold字段仅作存档/报表，禁止回流影响A2
  "gold_answer": "...", "evidence": [...], "difficulty": "...",
  "raw_memories": [ {后端返回的每条记忆原始dict, 一字不改} , ... ],   // ★核心：结构化，不是拼接字符串
  "context_str_full": "...",        // 后端拼好的完整context, 不截断
  "baseline_response": "...",       // 不挂A2的回答(用该后端原PROMPT), 复用永久
  "search_meta": {"n_raw": N, "has_ts": bool, "has_score": bool, "avg_mem_len": ...}
}
```

**三条铁律（吸取 smoke 的教训）**：
1. **绝不截断**：`context_str_full` 和 `raw_memories` 都存完整，不要 `[:400]`。
2. **存结构化 raw_memories**：后端 search 返回什么 dict 就原样存什么（含每条的 timestamp/score/id 等字段），不要只存拼接好的字符串——否则 A2 未来想用 timestamp/score 抽不出来。
3. **baseline 一起存**：baseline 只依赖 context，存一次永久复用，省掉未来每次重算。

---

## 2. 范围决策（执行者按此分两档产出）

- **档A（先做，立即给自适应用）**：各后端**前2 user 全题**的完整资产（修掉 smoke 的截断问题）。这一步让第十四次/后续 A2 迭代立刻有完整 context 可用。已建库的 Memobase/MemOS/Supermemory 直接复用 `_smoke_v1` 库，只重新 search 拿完整结果 + 重存结构化。
- **档B（随后做，全量资产）**：各后端**全量 20 user** add+search+baseline 落盘。这是最终全量评测的基础设施。Mem0×Long 已有现成全量资产（见 §3），其余后端需全量 add+search。

**先交档A，再交档B。** 档A 几乎零新增 add 成本（库已建），主要是重新 search + 存全。

---

## 3. Mem0×Long 现成资产复用

`D:\幻觉\github\HaluMem\eval\results\memzero-long\memzero_eval_results.jsonl` 已含全量：每题有 `context`(字符串)、`system_response`(baseline)、`question_type`、`gold`、`evidence`。
- 直接转换成 §1 格式即可，**无需重跑 Mem0**。
- 注意：它的 `context` 是拼接字符串、无独立结构化 raw_memories。转换时 `context_str_full`=它的context，`raw_memories`=用 A2 现有 adapter 从字符串解析出的列表（尽力而为，标注 source="parsed_from_str"）。这是已知局限，记录即可，不重跑。

---

## 4. 各后端 search 确定性核查（轻量）
采集前对任一后端做个小核查：同一 query 连续 search 2 次，确认召回的 raw_memories 基本一致（确定性）。若高度随机，需在资产里记录"search 不确定性"警告（影响离线拦截的可复现性）。HaluMem 这些后端预期是确定性的，核查通过即可。

---

## 5. 纪律红线
1. **gold 字段（question_type/answer/evidence/difficulty）只存档、只用于报表，禁止回流影响任何 A2 决策**（与第十四次 §0 同源红线）。
2. 不改 a2 包任何 .py。
3. **不与第十四次争用同后端高频 API**（§0 协调）；重新 add 用独立命名空间，不污染 smoke 库。
4. 完整存储，绝不截断；存结构化 raw_memories。
5. temperature=0，deepseek-chat；baseline 用各后端原 PROMPT。
6. 出错记录后继续，不全停。
7. 产物写 `修正V3\context_assets\`，各后端独立文件。

---

## 6. 给执行者的一句话任务
> 读 `D:\幻觉\指令\第十五次---完整Context资产采集（离线拦截基础设施）.md`，建 A2 离线拦截资产：为各后端把"question+完整结构化raw_memories(不截断)+完整context_str+baseline回答+gold存档"落盘到 `修正V3\context_assets\<system>_assets.jsonl`。先交档A(各后端前2user全题, 复用已建smoke库只重search)，再交档B(全量)，Mem0×Long直接转换现成结果不重跑。注意与正在跑的第十四次错峰/换key/独立命名空间，不要踩踏；gold字段只存档不回流影响A2。
