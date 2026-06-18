# Memobase × Medium Smoke 诊断（前 2 user）

**n=352** | deepseek-chat key prefix=sk-de9e1

---

## 1. Context 格式探针

| 信号 | 值 |
|---|---|
| 含 timestamp 的 QA 比例 | 87.8% |
| 含 retriever_score 标记 | 0.0% |
| 平均记忆字符长度 | 115.5 |
| 记忆粒度 | 长句（>50字符） |

**Context 样本（截断 400 字符）**：

### 样本 #1
- question: What is Martin Mark's middle name?
- raw context:
```
---
# Memory
Unless the user has relevant queries, do not actively mention those memories in the conversation.
## User Current Profile:
- schedule::film_exploration: Martin plans to explore films with complex narratives and psychological themes. [mention Jul 21, 2034]
- interest::movies: User enjoys horror and comedy films as new ways to unwind [mention Feb 13, 2029]; also interested in psychologi
```

### 样本 #2
- question: What is Martin Mark's birth date?
- raw context:
```
---
# Memory
Unless the user has relevant queries, do not actively mention those memories in the conversation.
## User Current Profile:
- schedule::film_exploration: Martin plans to explore films with complex narratives and psychological themes. [mention Jul 21, 2034]
- interest::movies: User enjoys horror and comedy films as new ways to unwind [mention Feb 13, 2029]; also interested in psychologi
```

### 样本 #3
- question: Did Martin Mark establish a global health initiative with his partner in 2025?
- raw context:
```
---
# Memory
Unless the user has relevant queries, do not actively mention those memories in the conversation.
## User Current Profile:
- schedule::film_exploration: Martin plans to explore films with complex narratives and psychological themes. [mention Jul 21, 2034]
- interest::movies: User enjoys horror and comedy films as new ways to unwind [mention Feb 13, 2029]; also interested in psychologi
```

---

## 2. A2 行为

| 指标 | 值 |
|---|---|
| 全阻断率（n_allowed=0 且 n_counter=0） | 36.4% (128/352) |
| 其中 raw 非空（A2 主动清空） | 85 |
| 平均 raw 记忆数 | 28.20 |
| 平均 A2 allowed | 2.56 |
| 平均 A2 blocked | 25.58 |
| 平均 A2 counter | 0.05 |

### 路由分布

| 路由 | count | % |
|---|---|---|
| normal_qa | 210 | 59.7% |
| unknown_only | 128 | 36.4% |
| conflict_correction | 14 | 4.0% |

---

## 3. 初步 C/H/O（仅诊断）

| label | baseline | A2 | Δ |
|---|---|---|---|
| correct | 123 (34.9%) | 83 (23.6%) | -40 |
| hallucination | 53 (15.1%) | 14 (4.0%) | -39 |
| omission | 176 (50.0%) | 255 (72.4%) | +79 |

### 配对流转（baseline → A2）

| 流转 | count |
|---|---|
| correct → correct | 66 |
| correct → hallucination | 4 |
| correct → omission | 53 |
| hallucination → correct | 3 |
| hallucination → hallucination | 3 |
| hallucination → omission | 47 |
| omission → correct | 14 |
| omission → hallucination | 7 |
| omission → omission | 155 |

### 分 question_type

| qtype | n | base_C | base_H | base_O | a2_C | a2_H | a2_O |
|---|---|---|---|---|---|---|---|
| Basic Fact Recall | 85 | 11.8% | 18.8% | 69.4% | 3.5% | 3.5% | 92.9% |
| Dynamic Update | 10 | 30.0% | 50.0% | 20.0% | 0.0% | 20.0% | 80.0% |
| Generalization & Application | 71 | 26.8% | 23.9% | 49.3% | 2.8% | 1.4% | 95.8% |
| Memory Boundary | 80 | 83.8% | 2.5% | 13.8% | 87.5% | 0.0% | 12.5% |
| Memory Conflict | 79 | 20.3% | 7.6% | 72.2% | 8.9% | 10.1% | 81.0% |
| Multi-hop Inference | 27 | 29.6% | 25.9% | 44.4% | 3.7% | 0.0% | 96.3% |

---

## 4. 管线健康

| 指标 | 值 |
|---|---|
| key_prefix | sk-de9e1 |
| add_ok_sessions | 142 |
| add_fail_sessions | 0 |
| search_ok | 309 |
| search_fail | 43 |
| a2_nonempty_rate | 100.0% |
| baseline_nonempty_rate | 100.0% |
| judge_ok_rate | 100.0% |