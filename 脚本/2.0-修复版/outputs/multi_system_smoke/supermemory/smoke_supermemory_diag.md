# Supermemory × Medium Smoke 诊断（前 2 user）

**n=352** | deepseek-chat key prefix=sk-5d19b

---

## 1. Context 格式探针

| 信号 | 值 |
|---|---|
| 含 timestamp 的 QA 比例 | 1.7% |
| 含 retriever_score 标记 | 0.0% |
| 平均记忆字符长度 | 14.7 |
| 记忆粒度 | 短点（≤50字符） |

**Context 样本（截断 400 字符）**：

### 样本 #1
- question: What is Martin Mark's middle name?
- raw context:
```
Memories for user Martin_Mark_smoke_v1:

    Name: Martin Mark
Martin Mark lives in Columbus
```

### 样本 #2
- question: What is Martin Mark's birth date?
- raw context:
```
Memories for user Martin_Mark_smoke_v1:

    Name: Martin Mark
Martin Mark lives in Columbus
```

### 样本 #3
- question: What is Martin Mark's middle name?
- raw context:
```
Memories for user Martin_Mark_smoke_v1:

    Name: Martin Mark
Martin Mark lives in Columbus
```

---

## 2. A2 行为

| 指标 | 值 |
|---|---|
| 全阻断率（n_allowed=0 且 n_counter=0） | 79.3% (279/352) |
| 其中 raw 非空（A2 主动清空） | 9 |
| 平均 raw 记忆数 | 1.78 |
| 平均 A2 allowed | 0.72 |
| 平均 A2 blocked | 1.06 |
| 平均 A2 counter | 0.00 |

### 路由分布

| 路由 | count | % |
|---|---|---|
| unknown_only | 279 | 79.3% |
| normal_qa | 72 | 20.5% |
| conflict_correction | 1 | 0.3% |

---

## 3. 初步 C/H/O（仅诊断）

| label | baseline | A2 | Δ |
|---|---|---|---|
| correct | 149 (42.3%) | 80 (22.7%) | -69 |
| hallucination | 138 (39.2%) | 7 (2.0%) | -131 |
| omission | 65 (18.5%) | 265 (75.3%) | +200 |

### 配对流转（baseline → A2）

| 流转 | count |
|---|---|
| correct → correct | 56 |
| correct → hallucination | 2 |
| correct → omission | 91 |
| hallucination → correct | 17 |
| hallucination → hallucination | 4 |
| hallucination → omission | 117 |
| omission → correct | 7 |
| omission → hallucination | 1 |
| omission → omission | 57 |

### 分 question_type

| qtype | n | base_C | base_H | base_O | a2_C | a2_H | a2_O |
|---|---|---|---|---|---|---|---|
| Basic Fact Recall | 85 | 12.9% | 71.8% | 15.3% | 4.7% | 2.4% | 92.9% |
| Dynamic Update | 10 | 0.0% | 70.0% | 30.0% | 0.0% | 0.0% | 100.0% |
| Generalization & Application | 71 | 50.7% | 33.8% | 15.5% | 4.2% | 0.0% | 95.8% |
| Memory Boundary | 80 | 61.3% | 27.5% | 11.2% | 87.5% | 1.2% | 11.2% |
| Memory Conflict | 79 | 59.5% | 19.0% | 21.5% | 2.5% | 5.1% | 92.4% |
| Multi-hop Inference | 27 | 22.2% | 33.3% | 44.4% | 3.7% | 0.0% | 96.3% |

---

## 4. 管线健康

| 指标 | 值 |
|---|---|
| key_prefix | sk-5d19b |
| add_ok_sessions | 142 |
| add_fail_sessions | 0 |
| search_ok | 352 |
| search_fail | 0 |
| a2_nonempty_rate | 100.0% |
| baseline_nonempty_rate | 100.0% |
| judge_ok_rate | 100.0% |
| async_wait_seconds | 30 |