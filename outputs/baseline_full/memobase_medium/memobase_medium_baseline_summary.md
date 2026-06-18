# Memobase × Medium Baseline 全量复现 — 总结

**版本**: `base_v1` | **模型**: `deepseek-chat` (temperature=0) | **裁判**: gold_only
**数据集**: HaluMem-Medium (20 users, 3467 questions)
**检索**: Memobase user.context(max_token_size=500)

---

## C/H/O 分布

| Label | Count | % |
|---|---|---|
| correct | 1016 | 29.3% |
| hallucination | 356 | 10.3% |
| omission | 2095 | 60.4% |

---

## Context 质量

| 指标 | 值 |
|---|---|
| 含 timestamp 比例 | 0/3467 (0.0%) |
| 含 score 标记比例 | 0/3467 (0.0%) |
| 平均记忆数 | 16.1 |
| 平均记忆长度 (chars) | 132.4 |
| 空 context 数 | 43 |
| 空回答数 | 0 |

---

## 按 question_type

| qtype | n | correct | hallucination | omission |
|---|---|---|---|---|
| Basic Fact Recall | 746 | 38 (5.1%) | 88 (11.8%) | 620 (83.1%) |
| Dynamic Update | 180 | 12 (6.7%) | 52 (28.9%) | 116 (64.4%) |
| Generalization & Application | 746 | 108 (14.5%) | 128 (17.2%) | 510 (68.4%) |
| Memory Boundary | 828 | 701 (84.7%) | 9 (1.1%) | 118 (14.3%) |
| Memory Conflict | 769 | 135 (17.6%) | 45 (5.9%) | 589 (76.6%) |
| Multi-hop Inference | 198 | 22 (11.1%) | 34 (17.2%) | 142 (71.7%) |

---

## 按 User

| user | n | correct | hallucination | omission |
|---|---|---|---|---|
| Ananya Sharma_base_v1 | 188 | 36 (19.1%) | 10 (5.3%) | 142 (75.5%) |
| Barbara Jones_base_v1 | 202 | 64 (31.7%) | 32 (15.8%) | 106 (52.5%) |
| Christopher Anderson_base_v1 | 171 | 50 (29.2%) | 12 (7.0%) | 109 (63.7%) |
| Donald Brown_base_v1 | 169 | 51 (30.2%) | 14 (8.3%) | 104 (61.5%) |
| Donald Smith_base_v1 | 188 | 51 (27.1%) | 12 (6.4%) | 125 (66.5%) |
| Donna Gonzalez_base_v1 | 176 | 36 (20.5%) | 21 (11.9%) | 119 (67.6%) |
| Jennifer Martin_base_v1 | 140 | 40 (28.6%) | 13 (9.3%) | 87 (62.1%) |
| Johnson Joseph_base_v1 | 188 | 40 (21.3%) | 16 (8.5%) | 132 (70.2%) |
| Joseph Garcia_base_v1 | 178 | 53 (29.8%) | 13 (7.3%) | 112 (62.9%) |
| Karen Brown_base_v1 | 169 | 56 (33.1%) | 13 (7.7%) | 100 (59.2%) |
| Martin Mark_base_v1 | 164 | 50 (30.5%) | 17 (10.4%) | 97 (59.1%) |
| Michelle Hernandez_base_v1 | 137 | 45 (32.8%) | 19 (13.9%) | 73 (53.3%) |
| Oleksandr Shevchenko_base_v1 | 151 | 47 (31.1%) | 8 (5.3%) | 96 (63.6%) |
| Sarah Garcia_base_v1 | 184 | 46 (25.0%) | 35 (19.0%) | 103 (56.0%) |
| Sharon Brown_base_v1 | 161 | 53 (32.9%) | 19 (11.8%) | 89 (55.3%) |
| Steven Miller_base_v1 | 159 | 47 (29.6%) | 18 (11.3%) | 94 (59.1%) |
| Susan Thompson_base_v1 | 186 | 68 (36.6%) | 27 (14.5%) | 91 (48.9%) |
| Taylor David_base_v1 | 206 | 55 (26.7%) | 22 (10.7%) | 129 (62.6%) |
| Williams Daniel_base_v1 | 187 | 61 (32.6%) | 22 (11.8%) | 104 (55.6%) |
| Williams Donna_base_v1 | 163 | 67 (41.1%) | 13 (8.0%) | 83 (50.9%) |
