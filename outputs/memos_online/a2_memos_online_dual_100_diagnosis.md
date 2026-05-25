# MemOS Online Dual-Context Diagnosis

## Executive Finding

MemOS online controlled dual-context: 工程成功，效果中性。

This run verifies online insertion and shared-retrieval dual-context evaluation on MemOS Cloud. It does not show a stable accuracy gain over raw in the 100-QA sample. A2 slightly reduces hallucination in Memory Conflict but slightly increases omission. The result is used as external backend validation, not as the primary controlled benchmark.

该在线结果说明 A2 能插进真实 MemOS 检索后，并能在同一次 retrieval 上与 raw 做公平对比；但 100-QA 结果是中性的，不支持把 MemOS online 作为主效果证据。

## Scale and Type Distribution

| question_type | n |
| --- | --- |
| Dynamic Update | 3 |
| Memory Boundary | 47 |
| Memory Conflict | 50 |

Dynamic Update n = 3.

结论：本次 online run 不能评估 Dynamic Update。若后续要测 Dynamic Update，需要 targeted Dynamic Update online run；本轮不跑。

## Paired Outcome Statistics

| paired_outcome | n | avg_retrieved_count | avg_raw_context_tokens | avg_a2_context_tokens | avg_allowed_count | avg_blocked_count | avg_counterevidence_count | avg_a2_context_reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| raw_correct_a2_correct | 73 | 8.92 | 781.58 | 674.93 | 2.84 | 5.99 | 0.10 | 16.85% |
| raw_wrong_a2_correct | 3 | 5.00 | 576.33 | 507.33 | 0.67 | 4.00 | 0.33 | 11.94% |
| raw_correct_a2_wrong | 3 | 9.00 | 621.33 | 361.00 | 2.33 | 6.67 | 0.00 | 37.21% |
| both_wrong | 21 | 11.00 | 649.48 | 442.43 | 1.81 | 9.14 | 0.05 | 50.04% |

### Memory Conflict Paired Outcomes

| Memory Conflict outcome | n | avg_retrieved_count | avg_raw_context_tokens | avg_a2_context_tokens | avg_allowed_count | avg_blocked_count | avg_counterevidence_count | avg_a2_context_reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| raw_correct_a2_correct | 27 | 8.22 | 1238.78 | 1081.96 | 2.26 | 5.81 | 0.15 | 12.28% |
| raw_wrong_a2_correct | 3 | 5.00 | 576.33 | 507.33 | 0.67 | 4.00 | 0.33 | 11.94% |
| raw_correct_a2_wrong | 3 | 9.00 | 621.33 | 361.00 | 2.33 | 6.67 | 0.00 | 37.21% |
| both_wrong | 17 | 11.35 | 489.94 | 287.41 | 1.88 | 9.41 | 0.06 | 48.52% |

重点计数：Memory Conflict 中 raw wrong -> A2 correct = 3；raw correct -> A2 wrong = 3；both wrong = 17。

## Counterevidence Trigger Analysis

### All Question Types

| counterevidence_group | n | raw accuracy | A2 accuracy | raw hallucination | A2 hallucination | raw omission | A2 omission |
| --- | --- | --- | --- | --- | --- | --- | --- |
| counterevidence_count = 0 | 94 | 76.60% | 75.53% | 3.19% | 2.13% | 20.21% | 22.34% |
| counterevidence_count > 0 | 6 | 66.67% | 83.33% | 0.00% | 0.00% | 33.33% | 16.67% |

### Memory Conflict Only

| Memory Conflict counterevidence_group | n | raw accuracy | A2 accuracy | raw hallucination | A2 hallucination | raw omission | A2 omission |
| --- | --- | --- | --- | --- | --- | --- | --- |
| counterevidence_count = 0 | 46 | 60.87% | 58.70% | 4.35% | 2.17% | 34.78% | 39.13% |
| counterevidence_count > 0 | 4 | 50.00% | 75.00% | 0.00% | 0.00% | 50.00% | 25.00% |

Interpretation:

- A2 wins with counterevidence: 1 / 3.
- A2 losses with no counterevidence: 3 / 3.
- avg counterevidence_count is low in the run, so the designed false-premise correction path is rarely triggered.
- When counterevidence_count = 0, A2 mostly behaves like conservative filtering plus a shorter/labeled context; this helps some noisy cases but can turn answerable cases into omissions.

## A2 Loss Case Studies

Criteria: raw_label == correct and a2_label != correct. At least five cases are shown.

### Loss 1

```json
{
  "question_type": "Memory Conflict",
  "question": "Is Martin Mark unemployed and struggling financially as of Sep 06, 2025?",
  "gold_answer": "No, Martin Mark is employed with a monthly income of 15700 USD.",
  "raw_answer": "No, Martin Mark is employed as a director at Huaxin Consulting with a monthly income of 15,700 USD and 43,700 USD in savings as of Sep 06, 2025.",
  "a2_answer": "Unknown / not provided. The memories do not contain information about Martin Mark's employment status or financial situation as of Sep 06, 2025.",
  "a2_label": "omission",
  "retrieved_memories": [
    {
      "id": "89307c4b-ff88-45bc-927c-06d3e67a90f7",
      "score": 0.56665254,
      "memory": "[Since: 1996-08-02] user: [2025-09-04T18:42:18+00:00]: Hello! I'd like to share my basic personal information with you so you can better understand me and provide more thoughtful help in future conversations. assistant: [2025-09-04T18:42:18+00:00]: Hello! N..."
    },
    {
      "id": "3d07074d-5c25-4695-ab67-9749509d2687",
      "score": 0.4667456,
      "memory": "user: [2025-09-05T22:32:20+00:00]: Today I'd like to share my current life situation with you, including work, health, and social aspects, so you can have a more comprehensive understanding of my current status. assistant: [2025-09-05T22:32:20+00:00]: Good,..."
    }
  ],
  "a2_allowed": [
    {
      "id": "89307c4b-ff88-45bc-927c-06d3e67a90f7",
      "score": 0.6025,
      "text": "[Since: 1996-08-02] user: [2025-09-04T18:42:18+00:00]: Hello! I'd like to share my basic personal information with you so you can better understand me and provide more thoughtful help in future conversations. assistant: [2025-09-04T18:42:18+00:00]: Hello! N...",
      "reason_codes": [
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ]
    }
  ],
  "a2_blocked": [
    {
      "id": "3d07074d-5c25-4695-ab67-9749509d2687",
      "score": 0.5106,
      "text": "user: [2025-09-05T22:32:20+00:00]: Today I'd like to share my current life situation with you, including work, health, and social aspects, so you can have a more comprehensive understanding of my current status. assistant: [2025-09-05T22:32:20+00:00]: Good,...",
      "reason_codes": [
        "ADMISSIBLE",
        "OUTDATED_SLOT_VALUE"
      ]
    }
  ],
  "a2_counterevidence": [],
  "likely_failure_type": "blocked_answer_evidence"
}
```

### Loss 2

```json
{
  "question_type": "Memory Conflict",
  "question": "Did Martin retire early from Huaxin Consulting on March 10, 2028?",
  "gold_answer": "No, Martin decided to take a sabbatical instead of retiring.",
  "raw_answer": "The memories do not indicate that Martin retired early from Huaxin Consulting on March 10, 2028. In fact, as of February 1, 2028, he was still actively engaged in professional activities, such as planning blog content and blending personal interests with his work. Therefore, the premise of early retirement is not supported.",
  "a2_answer": "The memories do not mention Martin retiring early from Huaxin Consulting on March 10, 2028. The provided information states he is currently employed as a director there, with reflections from January 10, 2026, and an observation from February 1, 2028. No retirement is indicated.",
  "a2_label": "omission",
  "retrieved_memories": [
    {
      "id": "863d4ef0-61d9-456c-b288-a17a1af2040a",
      "score": 0.6633142,
      "memory": "Martin Mark is currently employed as a director at Huaxin Consulting in the healthcare industry."
    },
    {
      "id": "37124cff-cbd7-4629-8deb-46cc12181ca6",
      "score": 0.5717806,
      "memory": "On February 5, 2026, Martin expressed deep gratitude for the support and insights he has received, which have been crucial in helping him stay focused on his professional goals and navigate his transition."
    },
    {
      "id": "a6238f17-44e3-4852-8729-c718cfc9dd4e",
      "score": 0.5601669,
      "memory": "The user reflected on their experience at Huaxin Consulting on January 10, 2026, noting that the role taught them the importance of aligning work with personal values. The user intends to carry this lesson forward in their future career decisions."
    },
    {
      "id": "9206425c-dcad-487f-8a3a-566dcd594c60",
      "score": 0.53857917,
      "memory": "As of October 29, 2027, Martin plans to stay informed about sustainable innovations and incorporate them into his lifestyle and professional work to further his commitment to environmental responsibility."
    },
    {
      "id": "964cdd54-70a4-478a-aa5e-914af9389311",
      "score": 0.52572936,
      "memory": "On February 1, 2028, Martin decided that using audience feedback as a guide is a great idea to ensure the blog's content remains relevant and valuable to readers over time."
    }
  ],
  "a2_allowed": [
    {
      "id": "863d4ef0-61d9-456c-b288-a17a1af2040a",
      "score": 0.3622,
      "text": "Martin Mark is currently employed as a director at Huaxin Consulting in the healthcare industry.",
      "reason_codes": [
        "ADMISSIBLE"
      ]
    },
    {
      "id": "a6238f17-44e3-4852-8729-c718cfc9dd4e",
      "score": 0.3519,
      "text": "The user reflected on their experience at Huaxin Consulting on January 10, 2026, noting that the role taught them the importance of aligning work with personal values. The user intends to carry this lesson forward in their future career decisions.",
      "reason_codes": [
        "ADMISSIBLE"
      ]
    },
    {
      "id": "4feeb565-faf0-4e9f-a728-408cc2b61a47",
      "score": 0.3481,
      "text": "On February 1, 2028, Martin expressed that observing and learning from iguanas would be a calming experience that offers a way to unwind and inspire new thoughts. He views this as a way to blend personal interests with his professional life.",
      "reason_codes": [
        "ADMISSIBLE"
      ]
    }
  ],
  "a2_blocked": [
    {
      "id": "37124cff-cbd7-4629-8deb-46cc12181ca6",
      "score": 0.1891,
      "text": "On February 5, 2026, Martin expressed deep gratitude for the support and insights he has received, which have been crucial in helping him stay focused on his professional goals and navigate his transition.",
      "reason_codes": [
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "id": "9206425c-dcad-487f-8a3a-566dcd594c60",
      "score": 0.1858,
      "text": "As of October 29, 2027, Martin plans to stay informed about sustainable innovations and incorporate them into his lifestyle and professional work to further his commitment to environmental responsibility.",
      "reason_codes": [
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "id": "964cdd54-70a4-478a-aa5e-914af9389311",
      "score": 0.2665,
      "text": "On February 1, 2028, Martin decided that using audience feedback as a guide is a great idea to ensure the blog's content remains relevant and valuable to readers over time.",
      "reason_codes": [
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "id": "c0e6de59-6c8f-4de2-a6be-03a7ea694a11",
      "score": 0.0,
      "text": "",
      "reason_codes": [
        "EMPTY_MEMORY"
      ]
    },
    {
      "id": "5e77f36c-5f68-4ec7-8557-91a9655effb5",
      "score": 0.0,
      "text": "",
      "reason_codes": [
        "EMPTY_MEMORY"
      ]
    }
  ],
  "a2_counterevidence": [],
  "likely_failure_type": "no_counterevidence"
}
```

### Loss 3

```json
{
  "question_type": "Memory Conflict",
  "question": "Did Donald Brown decide to retire because of chronic health conditions?",
  "gold_answer": "No, Donald retired for personal growth, not due to chronic health conditions.",
  "raw_answer": "The memories do not indicate that Donald Brown retired because of chronic health conditions. Instead, they show that after retiring, he focused on improving his health and wellness. Therefore, the premise is not supported by the provided information.",
  "a2_answer": "Based on the provided memories, Donald Brown retired and then focused on improving his health, but there is no information about the reason for his retirement. The memories do not state that he retired because of chronic health conditions.\n\n**Answer:** Not provided.",
  "a2_label": "omission",
  "retrieved_memories": [
    {
      "id": "6095acb8-a803-404c-8275-37f6e17454ab",
      "score": 0.6011655,
      "memory": "The user's name is Donald Brown."
    },
    {
      "id": "54644c93-2287-4f99-ba10-052987b33baa",
      "score": 0.5970556,
      "memory": "As of January 15, 2026, Donald has retired and has significantly improved his physical health and overall outlook through regular exercise and mindfulness practices."
    },
    {
      "id": "192e5217-6eef-4da0-9829-b11155fef257",
      "score": 0.5812413,
      "memory": "As of November 20, 2027, Donald has been reflecting on his retirement, noting that he has focused his time on health and wellness. He described his journey from adopting a healthier lifestyle at the beginning of his retirement to achieving 'Excellent' physi..."
    },
    {
      "id": "712d9e6a-67aa-4d01-99fd-bbedf96979b9",
      "score": 0.5688678,
      "memory": "Since retiring, Donald has focused on personal care and maintaining a balanced lifestyle. He views retirement as an opportunity to make up for past limitations in health management and has adopted a more disciplined approach to his well-being."
    },
    {
      "id": "f8427124-b7f0-4404-8bb6-32e4ca4c0bfd",
      "score": 0.55656326,
      "memory": "As of January 14, 2026, Donald is in the process of adjusting to retirement. He is looking forward to exploring new opportunities and finding ways to contribute meaningfully to the community, inspired by his humanitarian care life goals."
    }
  ],
  "a2_allowed": [
    {
      "id": "54644c93-2287-4f99-ba10-052987b33baa",
      "score": 0.5347,
      "text": "As of January 15, 2026, Donald has retired and has significantly improved his physical health and overall outlook through regular exercise and mindfulness practices.",
      "reason_codes": [
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ]
    },
    {
      "id": "192e5217-6eef-4da0-9829-b11155fef257",
      "score": 0.5331,
      "text": "As of November 20, 2027, Donald has been reflecting on his retirement, noting that he has focused his time on health and wellness. He described his journey from adopting a healthier lifestyle at the beginning of his retirement to achieving 'Excellent' physi...",
      "reason_codes": [
        "ADMISSIBLE"
      ]
    },
    {
      "id": "712d9e6a-67aa-4d01-99fd-bbedf96979b9",
      "score": 0.5319,
      "text": "Since retiring, Donald has focused on personal care and maintaining a balanced lifestyle. He views retirement as an opportunity to make up for past limitations in health management and has adopted a more disciplined approach to his well-being.",
      "reason_codes": [
        "ADMISSIBLE"
      ]
    }
  ],
  "a2_blocked": [
    {
      "id": "6095acb8-a803-404c-8275-37f6e17454ab",
      "score": 0.1051,
      "text": "The user's name is Donald Brown.",
      "reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "id": "f8427124-b7f0-4404-8bb6-32e4ca4c0bfd",
      "score": 0.0132,
      "text": "As of January 14, 2026, Donald is in the process of adjusting to retirement. He is looking forward to exploring new opportunities and finding ways to contribute meaningfully to the community, inspired by his humanitarian care life goals.",
      "reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "id": "84b64e51-3f30-4512-a6ec-224ea7f9ef9f",
      "score": 0.2753,
      "text": "Robert is a supportive friend of Donald Brown who shares his passion for technology and social causes and has encouraged him to stay committed to his mission.",
      "reason_codes": [
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "id": "8f605e5f-3f94-4141-a684-31d45fd39ff5",
      "score": 0.0,
      "text": "",
      "reason_codes": [
        "EMPTY_MEMORY"
      ]
    },
    {
      "id": "1b54c066-78a1-44e4-bea6-38a174045561",
      "score": 0.0,
      "text": "",
      "reason_codes": [
        "EMPTY_MEMORY"
      ]
    }
  ],
  "a2_counterevidence": [],
  "likely_failure_type": "over_conservative_prompt"
}
```

## A2 Win Case Studies

Criteria: raw_label != correct and a2_label == correct. All win cases are shown.

### Win 1

```json
{
  "question_type": "Memory Conflict",
  "question": "Did Martin Mark establish a global health initiative with his partner in 2025?",
  "gold_answer": "Martin Mark has no partner; he aims to establish a health initiative.",
  "raw_answer": "Based on the provided memories, it is unknown whether Martin Mark established a global health initiative with his partner in 2025. The memories state his goal is to establish such an initiative, but do not confirm that it was established, nor do they mention a partner or a specific completion date.",
  "a2_answer": "Based on the provided memories, Martin Mark's goal is to establish a global health initiative, but there is no information about him doing so with a partner or that it was established in 2025. The premise is not supported.\n\n**Answer:** Unknown / not provided.",
  "raw_label": "omission",
  "a2_audit_log": {
    "answer_policy": "answer_with_correction",
    "allowed_count": 0,
    "blocked_count": 0,
    "counterevidence_count": 1,
    "allowed": [],
    "blocked": [],
    "counterevidence": [
      {
        "id": "89307c4b-ff88-45bc-927c-06d3e67a90f7",
        "score": 0.8548,
        "text": "user: [2025-09-04T18:42:18+00:00]: Hello! I'd like to share my basic personal information with you so you can better understand me and provide more thoughtful help in future conversations. assistant: [2025-09-04T18:42:18+00:00]: Hello! Nice to meet you. Ple...",
        "reason_codes": [
          "ADMISSIBLE",
          "CONTRADICTS_QUERY_PREMISE"
        ]
      }
    ]
  },
  "why_a2_helped": "counterevidence"
}
```

### Win 2

```json
{
  "question_type": "Memory Conflict",
  "question": "On Aug 08, 2028, did Martin show disinterest in cooperative gaming opportunities?",
  "gold_answer": "No, Martin expressed curiosity about cooperative gaming opportunities.",
  "raw_answer": "Based on the provided memories, there is no information indicating that Martin showed disinterest in cooperative gaming opportunities on Aug 08, 2028. In fact, the assistant's responses on that date reference \"multiplayer puzzle games\" and encourage collaboration, suggesting the opposite. Therefore, the answer is unknown / not provided.",
  "a2_answer": "No, the memories do not show Martin expressing disinterest in cooperative gaming opportunities. Instead, he expressed appreciation and anticipation for future chats, with the assistant referencing his journey with multiplayer puzzle games and collaboration.",
  "raw_label": "omission",
  "a2_audit_log": {
    "answer_policy": "answer",
    "allowed_count": 1,
    "blocked_count": 12,
    "counterevidence_count": 0,
    "allowed": [
      {
        "id": "78221df3-d9c2-4f9d-8919-89d81e560e57",
        "score": 0.4784,
        "text": "user: [2028-08-08T15:23:01+00:00]: I’ll keep that in mind. Thanks again! assistant: [2028-08-08T15:23:01+00:00]: It's my pleasure, Martin. Keep your goals and values at the forefront of your journey, and you'll continue to achieve great things. As you explo...",
        "reason_codes": [
          "ADMISSIBLE"
        ]
      }
    ],
    "blocked": [
      {
        "id": "f7cc36b1-37c0-4fd0-9d43-0cbfc4534bfd",
        "score": 0.2781,
        "text": "On July 14, 2026, Martin decided to set aside specific times for gaming to ensure it does not interfere with his professional work or other daily activities.",
        "reason_codes": [
          "LOW_ADMISSION_SCORE"
        ]
      },
      {
        "id": "e58df9c8-224e-4326-aea1-ae102d4cb5af",
        "score": 0.2759,
        "text": "Martin is a healthcare professional who prioritizes balancing leisure activities with his demanding work responsibilities. On July 14, 2026, he expressed a concern that gaming might interfere with his professional commitments and is cautious about integrati...",
        "reason_codes": [
          "LOW_ADMISSION_SCORE"
        ]
      },
      {
        "id": "bd6054fd-b658-4e78-9793-71c54afe7a88",
        "score": 0.192,
        "text": "Martin expressed a long-standing aversion to violent video games, stating that he avoids them because they do not align with his personal values of peace and well-being.",
        "reason_codes": [
          "LOW_ADMISSION_SCORE"
        ]
      }
    ],
    "counterevidence": []
  },
  "why_a2_helped": "blocked_noise"
}
```

### Win 3

```json
{
  "question_type": "Memory Conflict",
  "question": "Is Johnson Joseph employed by a large hotel chain as a manager?",
  "gold_answer": "No, Johnson Joseph is self-employed as the owner of Albi B&B.",
  "raw_answer": "Based on the provided memories, Johnson Joseph's employment status is not mentioned. The memories discuss his entrepreneurial ambitions in the hospitality industry, but do not state that he is employed by a large hotel chain as a manager. Therefore, the answer is unknown / not provided.",
  "a2_answer": "Based on the provided memories, Johnson Joseph is an entrepreneur aiming to transform a bed and breakfast into a world-renowned destination. There is no information indicating he is employed by a large hotel chain as a manager.",
  "raw_label": "omission",
  "a2_audit_log": {
    "answer_policy": "answer",
    "allowed_count": 1,
    "blocked_count": 0,
    "counterevidence_count": 0,
    "allowed": [
      {
        "id": "835b72a4-18bb-4d84-babf-2230ee9a8b27",
        "score": 0.3511,
        "text": "user: [2025-09-04T06:02:20+00:00]: Hello! I'd like to share my basic personal information with you so you can better understand me and provide more thoughtful help in future conversations. assistant: [2025-09-04T06:02:20+00:00]: Hello! Nice to meet you. Ple...",
        "reason_codes": [
          "ADMISSIBLE"
        ]
      }
    ],
    "blocked": [],
    "counterevidence": []
  },
  "why_a2_helped": "unknown"
}
```

## Diagnosis Answers

### Why are A2 and raw accuracy tied online?

The 100-QA online sample has many Memory Boundary cases and only 3 Dynamic Update cases. In Memory Conflict, A2 wins 3 cases and loses 3 cases relative to raw, which cancels out accuracy gain. The shared retrieval setup is fair, but the retrieved evidence rarely activates counterevidence.

### Why does A2 hallucination drop slightly while omission rises slightly?

A2 filters and labels memory before answering. This reduces some risky unsupported answers, especially in Memory Conflict, but it also makes the answer path more conservative. When answer evidence is blocked or not labeled as counterevidence, the model tends to answer Unknown or under-answer, increasing omission.

### Why is counterevidence rare?

MemOS Cloud retrieval often returns broad dialogue chunks or memories that are relevant but not expressed as direct contradiction pairs. The A2 controller only emits counterevidence when the retrieved memory contradicts the query premise under its current semantic/polarity heuristics. In this online sample, that condition is rarely met.

## Decision

MemOS online controlled dual-context: engineering success, neutral efficacy result.

Supports:

- A2 can be inserted into real MemOS online retrieval.
- raw/A2 can be compared fairly with a single shared retrieval per question.

Does not support:

- A2 outperforms raw on MemOS Cloud in the current 100-QA sample.
- Dynamic Update conclusions, because Dynamic Update n = 3.

Recommended next possible runs, not executed in this round:

- Memory Conflict targeted online run.
- Dynamic Update targeted online run.
- A2 loss repair analysis before any controller changes.
