# DU A/B 实验汇总

**输入**：`a2_minieval_a2_heldout2.jsonl` Dynamic Update，n=50
**模型**：deepseek-chat，temperature=0
**裁判**：gold_only

---

## 1. 两臂 C/H/O 分布

| label | v1 (baseline) | v2 (时间态综合) | Δ(v2-v1) |
|---|---|---|---|
| correct | 12 (24.0%) | 19 (38.0%) | +7 (+14.0%) |
| hallucination | 13 (26.0%) | 22 (44.0%) | +9 (+18.0%) |
| omission | 25 (50.0%) | 9 (18.0%) | -16 (32.0%) |

---

## 2. 配对流转表（v1 → v2）

| v1 \ v2 | correct | hallucination | omission | total |
|---|---|---|---|---|
| correct | 11 | 1 | 0 | 12 |
| hallucination | 0 | 13 | 0 | 13 |
| omission | 8 | 8 | 9 | 25 |
| **total** | 19 | 22 | 9 | 50 |

### 关键流转

| 流转 | 条数 | 含义 |
|---|---|---|
| omission→correct | **8** | 目标：救回 |
| omission→hallucination | **8** | 恶化：弃答变幻觉 |
| hallucination→correct | **0** | 顺带修好 |
| correct→hallucination | **1** | 打坏 baseline |
| correct→omission | **0** | 打坏 baseline |
| **净流转** | **-1** | (救回) - (恶化) |

---

## 3. 成功判据评估

| 判据 | 阈值 | 实际 | 结论 |
|---|---|---|---|
| ΔC | ≥+4pp | 7 (14.0%) | ✅ 达标 |
| ΔH | ≤+3pp | +9 (18.0%) | ❌ 超阈值 |
| 净流转 | >0 | -1 | ❌ 负向 |

---

## 4. 恶化案例明细（omission→hallucination 和 correct→其它）

### 恶化案例 #1  [omission→hallucination]

- **question**: What is Steven Miller's current physical health status as of April 01, 2029?
- **gold_answer**: Good and Restored
- **v1 answer**: Unknown.
- **v2 answer**: Steven Miller's physical health status as of April 01, 2029, is "Moderate and Stressed" due to increased job responsibilities.

### 恶化案例 #2  [omission→hallucination]

- **question**: What are Oleksandr Shevchenko's latest strategies for health management as of May 20, 2032?
- **gold_answer**: Structured routine and increased focus on health management
- **v1 answer**: Unknown.
- **v2 answer**: Oleksandr's latest strategy as of May 09, 2032, was to reduce medical care in his routine to focus more on professional responsibilities.

### 恶化案例 #3  [omission→hallucination]

- **question**: What is Donald Smith's emotional motivation related to his AI assistant as of Nov 20, 2029?
- **gold_answer**: Emotional fulfillment and gratitude
- **v1 answer**: Unknown.
- **v2 answer**: Donald Smith receives emotional support and companionship from his AI assistant, aiding in navigating consulting career complexities as of Apr 20, 2028.

### 恶化案例 #4  [omission→hallucination]

- **question**: What strategic change did Donald Smith plan by Sep 25, 2030?
- **gold_answer**: Developed a strategic plan for future growth
- **v1 answer**: Unknown.
- **v2 answer**: Donald Smith developed a strategic plan for future growth and continued support of his relative's political career.

### 恶化案例 #5  [omission→hallucination]

- **question**: What change in Donald Smith's career focus occurred by Jan 10, 2030?
- **gold_answer**: Focus on leveraging his position to drive meaningful change
- **v1 answer**: Unknown.
- **v2 answer**: Donald Smith transitioned from a senior developer role in technology to political consulting, driven by a desire to support a relative's political career.

### 恶化案例 #6  [omission→hallucination]

- **question**: How has Donald Smith's leadership role evolved by January 5, 2042?
- **gold_answer**: Driving meaningful change and enhancing influence.
- **v1 answer**: Unknown.
- **v2 answer**: Donald Smith's leadership role has evolved to enhance his influence within political circles, support his relative's political career and legacy, and expand his political network, with pride expressed in its success as of November 25, 2041.

### 恶化案例 #7  [omission→hallucination]

- **question**: What was Barbara Jones's monthly income as of Jul 01, 2027?
- **gold_answer**: 9500
- **v1 answer**: Unknown.
- **v2 answer**: Barbara Jones's monthly income as of Jul 01, 2027, was 6930 USD.

### 恶化案例 #8  [omission→hallucination]

- **question**: How has Barbara Jones's monthly income changed as of September 21, 2029?
- **gold_answer**: Increased from $9,500 to $11,000
- **v1 answer**: Unknown.
- **v2 answer**: Barbara Jones's monthly income is 6930 USD.

### 恶化案例 #9  [correct→hallucination]

- **question**: What is Oleksandr Shevchenko's current job title as of Sep 10, 2029?
- **gold_answer**: Head of Human Rights Advocacy
- **v1 answer**: Oleksandr Shevchenko's job title is Head of Human Rights Advocacy at Kyiv Regional Law Firm.
- **v2 answer**: Oleksandr Shevchenko's current job title is Chief Legal Officer at a Corporate Firm.

---

## 5. 结论

**→ C 提升但 H 超阈值，存在权衡，由指挥官定夺。**