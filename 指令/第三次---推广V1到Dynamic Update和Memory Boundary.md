# A2 Hallucination 修复推广 · DU + MB 验证指令

_目标：用 V1 改好的 conflict_correction prompt，在 Dynamic Update（50 条）和 Memory Boundary（100 条）上各跑一遍，验证 V1 的修复在其他 question_type 上是否稳定（尤其 MB 不能退化）。_
_本轮所有产物都放在 `D:\幻觉\脚本\2.0-修复版\outputs\`。_

---

## 0. 背景

- 前轮 MC（Memory Conflict, 100 条）上，V1 修复成功：H 从 15% 降到 5%，C 从 71% 升到 73%（+5pp，守住红线）。
- 现在需要验证 V1 在其他 question_type 上是否也稳定：
  - **Dynamic Update（DU, 50 条）**：记忆动态更新场景，考察模型是否能识别新信息覆盖旧信息。
  - **Memory Boundary（MB, 100 条）**：记忆边界场景，考察模型是否能识别超出记忆范围的问题。
- 红线：**MB 的 C 不能下降超过 3pp**（安全性检查）。如果 MB 崩，需要对 MB 走 type-specific 策略。

---

## 1. 环境

- conda 环境：**o1**
- 回答模型 & 裁判模型：**deepseek-chat**，temperature=0
- 运行命令前缀：`conda run -n o1 python ...`

---

## 2. 用到的文件（输入）

| 用途 | 路径 |
|---|---|
| 输入数据（250 条，含 MC/DU/MB） | `D:\幻觉\outputs\heldout2\a2_minieval_a2_heldout2.jsonl` |
| 代码包（已改好 V1） | `D:\幻觉\脚本\2.0-修复版\a2\` |
| 回答脚本（已改好 V1 prompt） | `D:\幻觉\脚本\2.0-修复版\a2\halumem_answer_pilot.py` |
| 裁判脚本（gold_only） | `D:\幻觉\脚本\2.0-修复版\a2\judge_answer_pilot.py` |
| 环境变量 | `D:\幻觉\github\HaluMem\eval\.env` |

---

## 3. 输出文件（全部放 `D:\幻觉\脚本\2.0-修复版\outputs\`）

| 产物 | 文件名 |
|---|---|
| DU 回答原始输出 | `hallu_fix_du_answers_v1.jsonl` |
| DU 裁判结果 | `hallu_fix_du_judged_v1.jsonl` |
| MB 回答原始输出 | `hallu_fix_mb_answers_v1.jsonl` |
| MB 裁判结果 | `hallu_fix_mb_judged_v1.jsonl` |
| 汇总对照表 | `hallu_fix_du_mb_summary.md` |

---

## 4. 怎么跑（流程）

### 4.1 Dynamic Update（DU, 50 条）

1. **筛 DU 50 条**：从 `a2_minieval_a2_heldout2.jsonl` 里取 `question_type == "Dynamic Update"`。
2. **生成回答**：用 V1 的 conflict_correction prompt（已在 `halumem_answer_pilot.py` 里改好），对每条调 deepseek-chat（temperature=0, max_tokens=128），存 `hallu_fix_du_answers_v1.jsonl`。
3. **裁判**：用 `judge_answer_pilot.py` 的 gold_only prompt 判 C/H/O，存 `hallu_fix_du_judged_v1.jsonl`。
4. **统计**：计算 DU 的 C/H/O（n=50）。

### 4.2 Memory Boundary（MB, 100 条）

1. **筛 MB 100 条**：从 `a2_minieval_a2_heldout2.jsonl` 里取 `question_type == "Memory Boundary"`。
2. **生成回答**：用 V1 的 conflict_correction prompt，对每条调 deepseek-chat（temperature=0, max_tokens=128），存 `hallu_fix_mb_answers_v1.jsonl`。
3. **裁判**：用 `judge_answer_pilot.py` 的 gold_only prompt 判 C/H/O，存 `hallu_fix_mb_judged_v1.jsonl`。
4. **统计**：计算 MB 的 C/H/O（n=100）。

### 4.3 汇总

生成 `hallu_fix_du_mb_summary.md`，包含：

1. **DU 结果表**（n=50）：
   - C / H / O 百分比
   - 路由分支分布（conflict_correction / normal_qa / unknown_only 各多少条）
   - 与 MC 的对比（如果 DU 的 H 也下降了，说明 V1 修复有通用性）

2. **MB 结果表**（n=100）：
   - C / H / O 百分比
   - 路由分支分布
   - **红线检查**：MB 的 C 相对 MC 的 C 是否下降超过 3pp？
     - 如果 MB_C ≥ MC_C - 3pp → 守住红线 ✅
     - 如果 MB_C < MC_C - 3pp → 红线崩 ❌（需要 type-specific 策略）

3. **结论**：
   - V1 在 DU/MB 上是否稳定？
   - 是否可以定版？
   - 如果 MB 崩，需要什么后续行动？

---

## 5. 路由分支分布（重要）

在每个 question_type 的结果里，统计回答时走了哪个分支：

- **conflict_correction**：`has_counterevidence or is_yes_no_question(question) or answer_policy == "answer_with_correction"` 触发
- **normal_qa**：普通问答，直接从记忆里提取答案
- **unknown_only**：记忆不足，只能说 Unknown

对 DU 和 MB 分别统计，看看路由分布是否合理。例如：
- DU 应该有一定比例的 conflict_correction（因为有新旧信息冲突）
- MB 应该有较高比例的 unknown_only（因为问题超出记忆范围）

---

## 6. 成功判据

| 判据 | 阈值 | 含义 |
|---|---|---|
| **MB 红线** | **C 下降 ≤ 3pp** | 安全性检查，不能退化 |
| DU 稳定性 | H 不明显上升 | 修复有通用性 |
| 路由合理性 | 分支分布符合预期 | 没有异常路由 |

- 如果 MB 守住红线 → V1 可定版，进入多系统评测设计。
- 如果 MB 崩（C 下降 > 3pp）→ 需要对 MB 走 type-specific 策略（可能需要 V1 的变体）。

---

## 7. 纪律

1. 只用 V1 的 conflict_correction prompt（已在 `halumem_answer_pilot.py` 里改好）。
2. 不改 controller.py、schemas.py、judge_answer_pilot.py。
3. temperature=0，模型 deepseek-chat。
4. 所有输出写 `2.0-修复版\outputs\`。
5. 统计时记录路由分支分布。

---

## 8. 给新窗口的一句话任务

> 在 conda o1 环境下，用 V1 的 conflict_correction prompt（已在 `D:\幻觉\脚本\2.0-修复版\a2\halumem_answer_pilot.py` 里改好），在 `a2_minieval_a2_heldout2.jsonl` 的 Dynamic Update（50 条）和 Memory Boundary（100 条）上各跑一遍，用 `judge_answer_pilot.py` 的 gold_only 裁判判 C/H/O，统计路由分支分布，结果写进 `2.0-修复版\outputs\hallu_fix_du_mb_summary.md`，并检验 MB 的 C 是否守住红线（下降≤3pp）。

