# DU 诊断汇总报告

**输入**：`hallu_fix_du_judged_v1.jsonl`，共 **50** 条 DU

---

## 1. 基础分布

### 1.1 路由分支（branch）

| branch | count | % |
|---|---|---|
| normal_qa | 50 | 100.0% |

### 1.2 judge_label 分布

| label | count | % |
|---|---|---|
| omission | 25 | 50.0% |
| hallucination | 14 | 28.0% |
| correct | 11 | 22.0% |

### 1.3 answer_policy 分布

| answer_policy | count | % |
|---|---|---|
| answer | 50 | 100.0% |

### 1.4 准入层记忆数量统计

| 类型 | 均值 | 最小 | 最大 |
|---|---|---|---|
| allowed | 6.58 | 2 | 8 |
| blocked | 13.42 | 12 | 18 |
| counterevidence | 0.0 | 0 | 0 |

---

## 2. 核心诊断：gold 答案位置 × judge_label 交叉表

> token 覆盖率近似分桶（实词集合，停用词过滤，长度≥3）
> - gold_in_allowed：allowed 记忆中存在覆盖率≥阈值的条目
> - gold_in_blocked：blocked 记忆中存在覆盖率≥阈值（allowed 中无）
> - gold_nowhere：两者均无覆盖率≥阈值的条目

### 2.1 阈值 = 0.4

| label | gold_in_allowed | gold_in_blocked | gold_nowhere | total |
|---|---|---|---|---|
| correct | 9 | 1 | 1 | 11 |
| hallucination | 8 | 1 | 5 | 14 |
| omission | 12 | 9 | 4 | 25 |
| unknown | 0 | 0 | 0 | 0 |
| **total** | 29 | 11 | 10 | 50 |

### 2.2 阈值 = 0.6（主参考）

| label | gold_in_allowed | gold_in_blocked | gold_nowhere | total |
|---|---|---|---|---|
| correct | 8 | 1 | 2 | 11 |
| hallucination | 8 | 1 | 5 | 14 |
| omission | 12 | 7 | 6 | 25 |
| unknown | 0 | 0 | 0 | 0 |
| **total** | 28 | 9 | 13 | 50 |

### 2.3 阈值 = 0.8

| label | gold_in_allowed | gold_in_blocked | gold_nowhere | total |
|---|---|---|---|---|
| correct | 8 | 1 | 2 | 11 |
| hallucination | 7 | 1 | 6 | 14 |
| omission | 10 | 7 | 8 | 25 |
| unknown | 0 | 0 | 0 | 0 |
| **total** | 25 | 9 | 16 | 50 |

---

## 3. 问题形态统计

| 特征 | count | % |
|---|---|---|
| 含时间限定词 | 50 | 100.0% |
| yes/no 问句 | 0 | 0.0% |

---

## 4. Hallucination 专项：model_answer 是否被 allowed 记忆覆盖

H 总数：14

| 情况 | count | % |
|---|---|---|
| model_answer 实词与 allowed 记忆有≥0.3 覆盖（可能被带偏） | 14 | 100.0% |
| model_answer 与 allowed 无明显覆盖（可能凭空编造） | 0 | 0.0% |

---

## 5. 诊断解读提示

- **omission + gold_in_allowed 多** → 回答层问题（证据够却弃答 / answer_policy=insufficient_memory 误判）
- **任意 label + gold_in_blocked 多** → 准入层误杀（controller 把含答案的记忆 block 掉）
- **gold_nowhere 多** → 检索层问题（答案根本没检索进来，不是 A2 的锅）
- **H + model_answer 被 allowed 覆盖** → 被 allowed 里的干扰记忆带偏
- **H + model_answer 无覆盖** → 模型凭空编造

> 以上为 token 近似分桶，语义结论请结合 `du_cases_export.md` 人工判读。