# Memobase × Long Baseline 全量复现 — 总结

**版本**: `long_base_v1` | **模型**: `deepseek-chat` (temperature=0) | **裁判**: gold_only
**数据集**: HaluMem-Long (20 users, 3467 questions)
**检索**: Memobase user.context(max_token_size=500)

---

## C/H/O 分布

| Label | Count | % |
|---|---|---|
| correct | 892 | 25.7% |
| hallucination | 231 | 6.7% |
| omission | 2344 | 67.6% |

---

## Context 质量

| 指标 | 值 |
|---|---|
| 含 timestamp 比例 | 0/3467 (0.0%) |
| 含 score 标记比例 | 0/3467 (0.0%) |
| 平均记忆数 | 17.0 |
| 平均记忆长度 (chars) | 117.8 |
| 空 context 数 | 43 |
| 空回答数 | 0 |

---

## 按 question_type

| qtype | n | correct | hallucination | omission |
|---|---|---|---|---|
| Basic Fact Recall | 746 | 25 (3.4%) | 65 (8.7%) | 656 (87.9%) |
| Dynamic Update | 180 | 6 (3.3%) | 26 (14.4%) | 148 (82.2%) |
| Generalization & Application | 746 | 65 (8.7%) | 92 (12.3%) | 589 (79.0%) |
| Memory Boundary | 828 | 686 (82.9%) | 5 (0.6%) | 137 (16.5%) |
| Memory Conflict | 769 | 101 (13.1%) | 23 (3.0%) | 645 (83.9%) |
| Multi-hop Inference | 198 | 9 (4.5%) | 20 (10.1%) | 169 (85.4%) |

---

## 按 User

| user | n | correct | hallucination | omission |
|---|---|---|---|---|
| Ananya Sharma_long_base_v1 | 188 | 49 (26.1%) | 12 (6.4%) | 127 (67.6%) |
| Barbara Jones_long_base_v1 | 202 | 49 (24.3%) | 19 (9.4%) | 134 (66.3%) |
| Christopher Anderson_long_base_v1 | 171 | 42 (24.6%) | 4 (2.3%) | 125 (73.1%) |
| Donald Brown_long_base_v1 | 169 | 32 (18.9%) | 6 (3.6%) | 131 (77.5%) |
| Donald Smith_long_base_v1 | 188 | 46 (24.5%) | 18 (9.6%) | 124 (66.0%) |
| Donna Gonzalez_long_base_v1 | 176 | 39 (22.2%) | 12 (6.8%) | 125 (71.0%) |
| Jennifer Martin_long_base_v1 | 140 | 27 (19.3%) | 4 (2.9%) | 109 (77.9%) |
| Johnson Joseph_long_base_v1 | 188 | 34 (18.1%) | 8 (4.3%) | 146 (77.7%) |
| Joseph Garcia_long_base_v1 | 178 | 59 (33.1%) | 20 (11.2%) | 99 (55.6%) |
| Karen Brown_long_base_v1 | 169 | 55 (32.5%) | 18 (10.7%) | 96 (56.8%) |
| Martin Mark_long_base_v1 | 164 | 50 (30.5%) | 4 (2.4%) | 110 (67.1%) |
| Michelle Hernandez_long_base_v1 | 137 | 39 (28.5%) | 13 (9.5%) | 85 (62.0%) |
| Oleksandr Shevchenko_long_base_v1 | 151 | 38 (25.2%) | 1 (0.7%) | 112 (74.2%) |
| Sarah Garcia_long_base_v1 | 184 | 40 (21.7%) | 30 (16.3%) | 114 (62.0%) |
| Sharon Brown_long_base_v1 | 161 | 45 (28.0%) | 11 (6.8%) | 105 (65.2%) |
| Steven Miller_long_base_v1 | 159 | 41 (25.8%) | 22 (13.8%) | 96 (60.4%) |
| Susan Thompson_long_base_v1 | 186 | 67 (36.0%) | 14 (7.5%) | 105 (56.5%) |
| Taylor David_long_base_v1 | 206 | 38 (18.4%) | 3 (1.5%) | 165 (80.1%) |
| Williams Daniel_long_base_v1 | 187 | 47 (25.1%) | 8 (4.3%) | 132 (70.6%) |
| Williams Donna_long_base_v1 | 163 | 55 (33.7%) | 4 (2.5%) | 104 (63.8%) |
