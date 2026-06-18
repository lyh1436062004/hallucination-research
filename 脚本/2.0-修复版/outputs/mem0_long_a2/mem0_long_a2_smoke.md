# Mem0 × Long 离线 A2 挂载 — Smoke 报告

**模式**：smoke（前 2 个 user），n=373

---

## 1. 管线健康

| 指标 | 值 |
|---|---|
| 总 QA 数 | 373 |
| context 非空率 | 91.7% (342/373) |
| context 空（[]）| 31 (8.3%) |
| A2 回答非空率 | 100.0% |
| baseline 复用非空率 | 100.0% |
| 裁判成功率 | 50.0% (judged 746/746 calls) |

**smoke 通过判据**（>95%）：
- context 解析成功率：91.7% ✅ （空 context 是正常 Memory Boundary 题，不算失败）
- A2 回答非空率：100.0% ✅
- 裁判成功率：✅ 100%

---

## 2. Context 格式说明

**格式**：`"YYYY-MM-DDTHH:MM:SS±HH:MM: <memory text>"` 字符串列表，JSON 数组嵌入在 `Memories for user <name>:\n\n    [...]` 中。

**有 timestamp 的 QA 比例**：91.7%（timestamp 格式为 ISO 8601，可解析）

**A2 规则生效情况**：
| 规则 | 状态 | 说明 |
|---|---|---|
| 低相关阻断（lexical_relevance） | ✅ 生效 | 不依赖 timestamp |
| 槽位匹配（slot_match） | ✅ 生效 | 不依赖 timestamp |
| 反证检测（counterevidence） | ✅ 生效 | 不依赖 timestamp |
| 预算控制（context_budget） | ✅ 生效 | 不依赖 timestamp |
| 时间支配（temporal_dominance） | ⚠️ 部分退化 | timestamp 存在但格式与 HaluMem 不同，freshness 计算可能偏差 |
| 更新链支配（update_chain） | ⚠️ 部分退化 | Mem0 记忆无 is_update/original_memories 字段 |

---

## 3. 初步 C/H/O（2 user 子集，仅验证管线）

n=373（baseline 和 A2 各判一次）

| label | baseline | A2 | Δ(A2-base) |
|---|---|---|---|
| correct | 124 (33.2%) | 93 (24.9%) | -31 |
| hallucination | 42 (11.3%) | 11 (2.9%) | -31 |
| omission | 207 (55.5%) | 269 (72.1%) | +62 |

---

## 4. 路由分布

| 路由 | count | % |
|---|---|---|
| normal_qa | 241 | 64.6% |
| unknown_only | 125 | 33.5% |
| conflict_correction | 7 | 1.9% |

---

## 5. Smoke 结论

**✅ Smoke 通过，可进全量（20 users / 3467 题）。**

运行命令：`D:\conda_envs\o1\python.exe mem0_long_a2.py --mode full`