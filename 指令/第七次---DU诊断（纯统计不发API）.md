# Dynamic Update 失败根因诊断（纯统计，不发 API）

**指挥官目的**：定位 DU（C=22/H=28/O=50）差的根因，到底卡在 ① 准入层（证据被误杀）② 回答层（normal_qa 分支过度弃答/被干扰带偏）③ 还是检索层（答案根本没进来）。

**关键纪律**：本诊断**不调用任何 LLM、不发 API**。只做机械统计 + 数据导出。语义判读由指挥官完成。

---

## 1. 环境与输入

- conda 环境：**o1**（命令前缀 `conda run -n o1 python ...`）
- 输入文件（已存在，只读，不许改）：
  - `D:\幻觉\脚本\2.0-修复版\outputs\hallu_fix_du_judged_v1.jsonl`（50 条 DU，含 judge_label + audit_log）
- 输出目录：`D:\幻觉\脚本\2.0-修复版\outputs\du_diagnosis\`

---

## 2. 要产出的统计（全部纯 Python，无 API）

在 `D:\幻觉\脚本\2.0-修复版\` 下建 `diagnose_du.py`，对 50 条 DU 逐条计算并汇总：

### 2.1 基础分布
- **路由分支分布**：统计每条的 `branch` 字段（复核是否真的全是 normal_qa）。
- **judge_label 分布**：correct / hallucination / omission 各多少条。
- **answer_policy 分布**：统计 audit_log.answer_policy（answer / answer_with_correction / insufficient_memory）各多少条。
- **每条的 allowed / blocked / counterevidence 数量**：报均值、最小、最大。

### 2.2 核心诊断：gold 答案到底在哪（用 token 重叠近似，不发 API）
对每条样本，做如下近似判断（用于分桶，不追求语义精确，精确判读由指挥官读导出明细完成）：

定义 `gold_tokens` = gold_answer 去停用词后的实词集合（小写，长度≥3）。
对每条记忆文本同样取实词集合，计算与 gold_tokens 的**覆盖率** = |gold_tokens ∩ mem_tokens| / |gold_tokens|。

- **gold_in_allowed**：allowed 记忆里是否存在某条覆盖率 ≥ 0.6 的记忆（视为"答案进了准入上下文"）。
- **gold_in_blocked**：blocked 记忆里是否存在覆盖率 ≥ 0.6 的记忆（视为"答案被准入误杀"）。
- **gold_nowhere**：allowed 和 blocked 都没有 ≥0.6 的（视为"答案根本没检索进来"）。

按 judge_label × (gold_in_allowed / gold_in_blocked / gold_nowhere) 做交叉表。
**这张交叉表是本诊断的核心产物**，它能区分：
- omission 且 gold_in_allowed 多 → 回答层问题（证据够却弃答）
- 任意 label 且 gold_in_blocked 多 → 准入层误杀（controller 问题）
- gold_nowhere 多 → 检索层问题（不是 A2 的锅）

阈值 0.6 是近似，**额外再用 0.4 和 0.8 各算一遍**，报三档下的交叉表，避免单一阈值误导。

### 2.3 问题形态统计
- 含**时间限定词**的比例（"as of" / "by " / "on " / 含年份 20xx / "evolved" / "current" / "now" / "updated" 等）。
- yes/no 问句比例（以 did/does/do/is/are/was/were/has/have/can/could/would/should 开头）。
- 这两项用于判断"为什么 DU 全走 normal_qa 而不走 conflict_correction"。

### 2.4 hallucination 专项
对每条 judge_label=hallucination：
- 统计 model_answer 的实词与 allowed 记忆的覆盖情况（H 是"被 allowed 里的干扰记忆带偏"还是"凭空编造"）。
- 全部导出明细（见下）。

---

## 3. 必须导出的明细（供指挥官人工语义判读）

生成 `du_cases_export.md`，把**全部 H 和 O 案例**（预计 ~39 条）逐条列出，每条包含：
```
### [judge_label] uuid / qid
- question:
- gold_answer:
- model_answer:
- answer_policy / branch:
- gold_in_allowed/blocked/nowhere (0.6档):
- allowed 记忆文本列表（只列 text，带 reason_codes）:
- blocked 记忆文本列表（只列 text，带 reason_codes，便于看误杀）:
```
correct 案例不用导出明细，只计数。

---

## 4. 输出文件

放 `D:\幻觉\脚本\2.0-修复版\outputs\du_diagnosis\`：

| 产物 | 文件名 |
|---|---|
| 诊断汇总（所有统计表 + 交叉表三档） | `du_diagnosis_summary.md` |
| 全部 H/O 案例明细导出 | `du_cases_export.md` |

---

## 5. 纪律（红线）

1. **不发任何 API、不调 LLM**——纯 Python 统计。
2. 只读 `hallu_fix_du_judged_v1.jsonl`，不改任何已有文件。
3. 不改 controller.py / schemas.py / a2 包任何代码。
4. 新建脚本放 `2.0-修复版\`，输出放 `2.0-修复版\outputs\du_diagnosis\`。
5. token 重叠是近似分桶手段，三档阈值(0.4/0.6/0.8)都报，不下语义结论——语义结论由指挥官读 `du_cases_export.md` 给出。

---

## 6. 给执行者的一句话任务

> 在 conda o1 环境下，写一个纯统计脚本（不发 API）读 `D:\幻觉\脚本\2.0-修复版\outputs\hallu_fix_du_judged_v1.jsonl` 的 50 条 DU，统计路由分布、judge_label 分布、answer_policy 分布，并用 gold 答案与 allowed/blocked 记忆的 token 覆盖率（阈值 0.4/0.6/0.8 三档）做 "label × gold在allowed/blocked/nowhere" 交叉表，再导出全部 H/O 案例明细（question/gold/model/allowed文本/blocked文本），结果写进 `2.0-修复版\outputs\du_diagnosis\du_diagnosis_summary.md` 和 `du_cases_export.md`。
