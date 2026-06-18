# MemOS × Medium Smoke 诊断（前 2 user）

**n=352** | deepseek-chat key prefix=sk-02e6c

---

## 1. Context 格式探针

| 信号 | 值 |
|---|---|
| 含 timestamp 的 QA 比例 | 29.5% |
| 含 retriever_score 标记 | 0.0% |
| 平均记忆字符长度 | 160.9 |
| 记忆粒度 | 长句（>50字符） |

**Context 样本（截断 400 字符）**：

### 样本 #1
- question: What is Martin Mark's middle name?
- raw context:
```
Memories for user Martin Mark_smoke_v1:

    The user's name is Martin Mark.
Martin Mark was born on August 2, 1996, and is 29 years old as of September 4, 2025.

# Note:
Fact memory are summaries of facts, while preference memory are summaries of user preferences.
Your response must not violate any of the user's preferences, whether explicit or implicit, and briefly explain why you answer this wa
```

### 样本 #2
- question: What is Martin Mark's birth date?
- raw context:
```
Memories for user Martin Mark_smoke_v1:

    Martin Mark was born on August 2, 1996, and is 29 years old as of September 4, 2025.
The user's name is Martin Mark.
Martin Mark's father, born on August 2, 1963, is a retired doctor. His mother, also born on August 2, 1963, is a nurse passionate about community health. Both parents are alive and there are no children in the family.
Martin Mark currentl
```

### 样本 #3
- question: Did Martin Mark establish a global health initiative with his partner in 2025?
- raw context:
```
Memories for user Martin Mark_smoke_v1:

    [Time: 2025-09-04] Martin Mark has a life goal to establish a global health initiative, aiming to provide healthcare access to 1 million people in underserved areas.
On May 1, 2035, Martin reported that he recently added a GlobalPartner to the Global Health Initiative. He considers this addition crucial for the initiative's success due to the GlobalPart
```

---

## 2. A2 行为

| 指标 | 值 |
|---|---|
| 全阻断率（n_allowed=0 且 n_counter=0） | 2.6% (9/352) |
| 其中 raw 非空（A2 主动清空） | 7 |
| 平均 raw 记忆数 | 5.68 |
| 平均 A2 allowed | 3.34 |
| 平均 A2 blocked | 2.32 |
| 平均 A2 counter | 0.03 |

### 路由分布

| 路由 | count | % |
|---|---|---|
| normal_qa | 334 | 94.9% |
| unknown_only | 9 | 2.6% |
| conflict_correction | 9 | 2.6% |

---

## 3. 初步 C/H/O（仅诊断）

| label | baseline | A2 | Δ |
|---|---|---|---|
| correct | 221 (62.8%) | 184 (52.3%) | -37 |
| hallucination | 95 (27.0%) | 37 (10.5%) | -58 |
| omission | 36 (10.2%) | 131 (37.2%) | +95 |

### 配对流转（baseline → A2）

| 流转 | count |
|---|---|
| correct → correct | 152 |
| correct → hallucination | 14 |
| correct → omission | 55 |
| hallucination → correct | 18 |
| hallucination → hallucination | 22 |
| hallucination → omission | 55 |
| omission → correct | 14 |
| omission → hallucination | 1 |
| omission → omission | 21 |

### 分 question_type

| qtype | n | base_C | base_H | base_O | a2_C | a2_H | a2_O |
|---|---|---|---|---|---|---|---|
| Basic Fact Recall | 85 | 55.3% | 30.6% | 14.1% | 38.8% | 15.3% | 45.9% |
| Dynamic Update | 10 | 30.0% | 70.0% | 0.0% | 0.0% | 10.0% | 90.0% |
| Generalization & Application | 71 | 53.5% | 42.3% | 4.2% | 32.4% | 15.5% | 52.1% |
| Memory Boundary | 80 | 68.8% | 11.2% | 20.0% | 87.5% | 0.0% | 12.5% |
| Memory Conflict | 79 | 87.3% | 10.1% | 2.5% | 69.6% | 11.4% | 19.0% |
| Multi-hop Inference | 27 | 33.3% | 55.6% | 11.1% | 11.1% | 11.1% | 77.8% |

---

## 4. 管线健康

| 指标 | 值 |
|---|---|
| key_prefix | sk-02e6c |
| add_ok_sessions | 140 |
| add_fail_sessions | 2 |
| search_ok | 350 |
| search_fail | 2 |
| a2_nonempty_rate | 100.0% |
| baseline_nonempty_rate | 100.0% |
| judge_ok_rate | 100.0% |