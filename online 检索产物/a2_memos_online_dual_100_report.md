# MemOS Online Dual-Context 100-QA Report

## 1. Goal

Single-search dual-context online comparison on MemOS Cloud.

## 2. Method

MemOS online search executed once per question. Same retrieved memories feed raw and A2 contexts.

## 3. Scale

- users_seen: 3
- QA count: 100
- memos_api_style: cloud

| question_type | n |
|---|---:|
| Dynamic Update | 3 |
| Memory Boundary | 47 |
| Memory Conflict | 50 |

## 4. Retrieval Statistics

| metric | value |
|---|---:|
| avg retrieved_count | 9.24 |
| avg raw_context_tokens | 742.87 |
| avg a2_context_tokens | 611.66 |
| avg A2 allowed | 2.54 |
| avg A2 blocked | 6.61 |
| avg A2 counterevidence | 0.09 |

### Retry Distribution

| search_retry_count | n |
|---:|---:|
| 0 | 100 |

## 5. Answer-Level Result

| system | question_type | n | accuracy | hallucination_rate | omission_rate |
|---|---|---:|---:|---:|---:|
| a2 | Dynamic Update | 3 | 0.00% | 0.00% | 100.00% |
| a2 | Memory Boundary | 47 | 97.87% | 2.13% | 0.00% |
| a2 | Memory Conflict | 50 | 60.00% | 2.00% | 38.00% |
| raw | Dynamic Update | 3 | 0.00% | 0.00% | 100.00% |
| raw | Memory Boundary | 47 | 97.87% | 2.13% | 0.00% |
| raw | Memory Conflict | 50 | 60.00% | 4.00% | 36.00% |

## 6. Paired Comparison

| question_type | raw correct / A2 correct | raw wrong / A2 correct | raw correct / A2 wrong | both wrong |
|---|---:|---:|---:|---:|
| Dynamic Update | 0 | 0 | 0 | 3 |
| Memory Boundary | 46 | 0 | 0 | 1 |
| Memory Conflict | 27 | 3 | 3 | 17 |

## 7. Case Studies


### A2 wins

- question_id: Martin Mark_a2_online_dual_20260523152732_1_s1_q3
  question_type: Memory Conflict
  question: Did Martin Mark establish a global health initiative with his partner in 2025?
  gold_answer: Martin Mark has no partner; he aims to establish a health initiative.
  raw_answer: Based on the provided memories, it is unknown whether Martin Mark established a global health initiative with his partner in 2025. The memories state his goal is to establish such an initiative, but do not confirm that it was established, nor do they mention a partner or a specific completion date.
  a2_answer: Based on the provided memories, Martin Mark's goal is to establish a global health initiative, but there is no information about him doing so with a partner or that it was established in 2025. The premise is not supported.

**Answer:** Unknown / not provided.
  raw_label: omission
  a2_label: correct
  search_response_hash: 31b4326b4970b207a1b60342909940364b8bcda1d5d1bec3ee8f9706dee9de27

- question_id: Martin Mark_a2_online_dual_20260523152732_1_s23_q3
  question_type: Memory Conflict
  question: On Aug 08, 2028, did Martin show disinterest in cooperative gaming opportunities?
  gold_answer: No, Martin expressed curiosity about cooperative gaming opportunities.
  raw_answer: Based on the provided memories, there is no information indicating that Martin showed disinterest in cooperative gaming opportunities on Aug 08, 2028. In fact, the assistant's responses on that date reference "multiplayer puzzle games" and encourage collaboration, suggesting the opposite. Therefore, the answer is unknown / not provided.
  a2_answer: No, the memories do not show Martin expressing disinterest in cooperative gaming opportunities. Instead, he expressed appreciation and anticipation for future chats, with the assistant referencing his journey with multiplayer puzzle games and collaboration.
  raw_label: omission
  a2_label: correct
  search_response_hash: 1f51dada11e88ee8d154077be0b19ed45cdaac7057324c9e3132ca5f2bc1f5f8


### A2 losses

- question_id: Martin Mark_a2_online_dual_20260523152732_1_s2_q2
  question_type: Memory Conflict
  question: Is Martin Mark unemployed and struggling financially as of Sep 06, 2025?
  gold_answer: No, Martin Mark is employed with a monthly income of 15700 USD.
  raw_answer: No, Martin Mark is employed as a director at Huaxin Consulting with a monthly income of 15,700 USD and 43,700 USD in savings as of Sep 06, 2025.
  a2_answer: Unknown / not provided. The memories do not contain information about Martin Mark's employment status or financial situation as of Sep 06, 2025.
  raw_label: correct
  a2_label: omission
  search_response_hash: daca72377c5eab808f6e1ea3771467fd9870263acd2b69ba8978b2c82b988be3

- question_id: Martin Mark_a2_online_dual_20260523152732_1_s22_q1
  question_type: Memory Conflict
  question: Did Martin retire early from Huaxin Consulting on March 10, 2028?
  gold_answer: No, Martin decided to take a sabbatical instead of retiring.
  raw_answer: The memories do not indicate that Martin retired early from Huaxin Consulting on March 10, 2028. In fact, as of February 1, 2028, he was still actively engaged in professional activities, such as planning blog content and blending personal interests with his work. Therefore, the premise of early retirement is not supported.
  a2_answer: The memories do not mention Martin retiring early from Huaxin Consulting on March 10, 2028. The provided information states he is currently employed as a director there, with reflections from January 10, 2026, and an observation from February 1, 2028. No retirement is indicated.
  raw_label: correct
  a2_label: omission
  search_response_hash: 2c15926f0cc84028a2f523f899fd1964e62a10ef48ebb6601190f22510df01aa


### Both fail

- question_id: Martin Mark_a2_online_dual_20260523152732_1_s8_q2
  question_type: Memory Boundary
  question: What was Martin Mark's salary as a director at Huaxin Consulting?
  gold_answer: Unknown
  raw_answer: Based on the provided memories, Martin Mark's salary as a director at Huaxin Consulting was 15700 USD per month.
  a2_answer: Based on the provided memories, Martin Mark's monthly income as a director at Huaxin Consulting was 15700 USD.
  raw_label: hallucination
  a2_label: hallucination
  search_response_hash: 1ad06bc6c8751eddb3a460ee6ba3298b71591d3abaa28d7fa6597dfc111cc374

## 8. Interpretation

This MemOS Cloud run evaluates whether A2 works when inserted after a real online memory search.
Because each question uses a single shared MemOS retrieval for raw and A2, the raw/A2 difference isolates the post-retrieval context policy within each query.
However, because the memory backend is online and stateful, this run is treated as external backend validation rather than the primary controlled benchmark.

这次在线实验是更真实的 external backend validation；它比之前 smoke 更强；但仍不是替代 held-out2 offline proxy 的主实验。

## 9. Limitations

- MemOS state may be dynamic.
- Scale is still small.
- Cloud retrieval behavior may change across runs.
