# A2 Dynamic Update Failure Analysis

Selection rule: Dynamic Update cases where A2 gold coverage is below threshold while topk or relevance_top8 coverage is not.

selected_cases: 9

## Blocked Gold-Like Terminal Block Reason Distribution

| terminal_block_reason | count among blocked_gold_like_memories |
|---|---:|
| LOW_ADMISSION_SCORE | 12 |
| SUPERSEDED_BY_UPDATE_CHAIN | 10 |
| NO_RECOGNIZED_MEMORY_SLOT | 7 |
| NO_HEALTH_STATUS_SIGNAL | 5 |
| STALE_DOMINATED_BY_NEWER_MEMORY | 4 |
| OUTDATED_SLOT_VALUE | 4 |
| CONTEXT_BUDGET_EXCEEDED | 3 |

## Cases

### Case 1

```json
{
  "question": "What is the current focus of Donna's professional efforts as of April 20, 2028?",
  "gold_answer": "Maintaining international operations momentum",
  "a2_gold_coverage": 0.0,
  "topk_gold_coverage": 0.5,
  "relevance_top8_gold_coverage": 0.5,
  "missing_gold_tokens": [
    "international",
    "maintaining",
    "momentum",
    "operations"
  ],
  "allowed": [
    {
      "text": "Donna's clothing preferences reflect her identity and professional role as CEO, emphasizing eco-friendly materials.",
      "reason_codes": [
        "ADMISSIBLE",
        "ANSWER_VALUE_PRESERVED",
        "DOMINANCE_WINNER_LACKS_SLOT_VALUE",
        "SLOT_TOP1_PRESERVED"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "ANSWER_VALUE_PRESERVED",
        "DOMINANCE_WINNER_LACKS_SLOT_VALUE",
        "SLOT_TOP1_PRESERVED"
      ],
      "score": 0.62,
      "gold_overlap": 0.0
    },
    {
      "text": "Donna's health challenges led to a deeper reliance on her professional network, resulting in strengthened relationships and support systems.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.5325,
      "gold_overlap": 0.0
    },
    {
      "text": "Donna experiences a mix of nostalgia and excitement as she shifts focus from documentaries to practical learning methods.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.37,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "As CEO of International Operations at ReviveTech Solutions, Donna guides global expansion efforts and ensures sustainability goals are achieved worldwide.",
      "reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "initial_reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "score": 0.19,
      "gold_overlap": 0.5,
      "terminal_block_reasons": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "text": "Donna's promotion to CEO of International Operations reflects her commitment to expanding ReviveTech Solutions' market share in the consumer electronics sector.",
      "reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "initial_reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "score": 0.0025,
      "gold_overlap": 0.5,
      "terminal_block_reasons": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ]
    }
  ]
}
```

### Case 2

```json
{
  "question": "What is Taylor David's current career goal as of September 14, 2043?",
  "gold_answer": "Revolutionizing children's nutrition worldwide.",
  "a2_gold_coverage": 0.25,
  "topk_gold_coverage": 1.0,
  "relevance_top8_gold_coverage": 1.0,
  "missing_gold_tokens": [
    "children",
    "revolutionizing",
    "worldwide"
  ],
  "allowed": [
    {
      "text": "Taylor David's career status changed from 'International Nutrition Advocate' to 'Unemployed' due to an unexpected layoff.",
      "reason_codes": [
        "ADMISSIBLE",
        "ANSWER_VALUE_PRESERVED",
        "DOMINANCE_WINNER_LACKS_SLOT_VALUE",
        "SLOT_VALUE_TOP1_PRESERVED"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "ANSWER_VALUE_PRESERVED",
        "DOMINANCE_WINNER_LACKS_SLOT_VALUE",
        "SLOT_VALUE_TOP1_PRESERVED"
      ],
      "score": 0.635,
      "gold_overlap": 0.25
    },
    {
      "text": "Taylor David's social relationships increased to include Maria, a nutritionist and career coach who provided dietary advice and career guidance.",
      "reason_codes": [
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "score": 0.635,
      "gold_overlap": 0.0
    },
    {
      "text": "Taylor David reached out to his network, including his mentor Michael and policy maker ChenLi, for support and guidance during his career transition.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.635,
      "gold_overlap": 0.0
    },
    {
      "text": "Taylor David seeks emotional resonance through AI interactions, which helps him feel less alone and provides companionship and empathetic support during his career transition.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.635,
      "gold_overlap": 0.0
    },
    {
      "text": "Taylor David expressed feelings of uncertainty but optimism during his career transition.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.635,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Taylor David's dialogue concluded with a commitment to exploring new culinary techniques that support his goal of revolutionizing children's nutrition globally.",
      "reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "initial_reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "score": 0.2075,
      "gold_overlap": 0.75,
      "terminal_block_reasons": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "text": "Taylor David's career description updated to \"As the Lead Nutrition Advocate, I spearhead initiatives to improve children's nutrition globally, leveraging strategic partnerships and innovative solutions to drive impactful change.\"",
      "reason_codes": [
        "ADMISSIBLE",
        "STALE_DOMINATED_BY_NEWER_MEMORY"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "STALE_DOMINATED_BY_NEWER_MEMORY"
      ],
      "score": 0.7225,
      "gold_overlap": 0.5,
      "terminal_block_reasons": [
        "STALE_DOMINATED_BY_NEWER_MEMORY"
      ]
    },
    {
      "text": "Taylor David is committed to embracing diverse narratives that support his goal of revolutionizing children's nutrition globally.",
      "reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "initial_reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "score": 0.205,
      "gold_overlap": 0.75,
      "terminal_block_reasons": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "text": "Taylor David discussed the emotional resonance of adopting a flexible dietary approach, aligning with his goal of promoting sustainable nutrition.",
      "reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "initial_reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "score": 0.205,
      "gold_overlap": 0.25,
      "terminal_block_reasons": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "text": "Taylor David's life goal statement: To revolutionize children's nutrition globally by developing comprehensive meal plans that are adopted by 10,000 hospitals worldwide.",
      "reason_codes": [
        "ADMISSIBLE",
        "CONTEXT_BUDGET_EXCEEDED"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "CONTEXT_BUDGET_EXCEEDED"
      ],
      "score": 0.385,
      "gold_overlap": 0.75,
      "terminal_block_reasons": [
        "CONTEXT_BUDGET_EXCEEDED"
      ]
    },
    {
      "text": "Taylor David expressed satisfaction with incorporating whole grain cereals into his diet and meal plans, aligning with his goal of promoting healthier eating habits in children.",
      "reason_codes": [
        "ADMISSIBLE",
        "CONTEXT_BUDGET_EXCEEDED"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "CONTEXT_BUDGET_EXCEEDED"
      ],
      "score": 0.385,
      "gold_overlap": 0.25,
      "terminal_block_reasons": [
        "CONTEXT_BUDGET_EXCEEDED"
      ]
    },
    {
      "text": "Taylor David's consultancy opened doors for strategic partnerships that further his goal of revolutionizing pediatric nutrition.",
      "reason_codes": [
        "ADMISSIBLE",
        "CONTEXT_BUDGET_EXCEEDED"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "CONTEXT_BUDGET_EXCEEDED"
      ],
      "score": 0.385,
      "gold_overlap": 0.5,
      "terminal_block_reasons": [
        "CONTEXT_BUDGET_EXCEEDED"
      ]
    }
  ]
}
```

### Case 3

```json
{
  "question": "What is Ananya Sharma's current monthly income as of Dec 17, 2025?",
  "gold_answer": "$20,000",
  "a2_gold_coverage": 0.0,
  "topk_gold_coverage": 1.0,
  "relevance_top8_gold_coverage": 1.0,
  "missing_gold_tokens": [
    "000",
    "20"
  ],
  "allowed": [
    {
      "text": "Ananya Sharma's monthly income is 15000 USD",
      "reason_codes": [
        "ADMISSIBLE",
        "ANSWER_VALUE_PRESERVED",
        "DOMINANCE_WINNER_LACKS_SLOT_VALUE",
        "SLOT_TOP1_PRESERVED"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "ANSWER_VALUE_PRESERVED",
        "DOMINANCE_WINNER_LACKS_SLOT_VALUE",
        "SLOT_TOP1_PRESERVED"
      ],
      "score": 0.7375,
      "gold_overlap": 0.0
    },
    {
      "text": "Ananya Sharma's recent salary increase has led her to invest in a personal library of Indian cinema classics, enhancing her knowledge and appreciation of the genre.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.535,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Ananya Sharma's monthly income increased to $20,000.",
      "reason_codes": [
        "ADMISSIBLE",
        "OUTDATED_SLOT_VALUE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "OUTDATED_SLOT_VALUE"
      ],
      "score": 0.7375,
      "gold_overlap": 1.0,
      "terminal_block_reasons": [
        "OUTDATED_SLOT_VALUE"
      ]
    }
  ]
}
```

### Case 4

```json
{
  "question": "What are Ananya Sharma's current plans to promote Indian cinema globally as of Sep 01, 2026?",
  "gold_answer": "Collaborate on projects and deepen industry connections",
  "a2_gold_coverage": 0.4,
  "topk_gold_coverage": 1.0,
  "relevance_top8_gold_coverage": 1.0,
  "missing_gold_tokens": [
    "collaborate",
    "connections",
    "deepen"
  ],
  "allowed": [
    {
      "text": "Ananya Sharma discussed plans to contribute to more major film festivals to increase her influence in the film industry and promote diverse narratives.",
      "reason_codes": [
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "score": 0.671,
      "gold_overlap": 0.2
    },
    {
      "text": "Ananya Sharma plans to leverage her increased financial stability to invest in independent film projects outside of the film industry.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.5876,
      "gold_overlap": 0.4
    },
    {
      "text": "Ananya Sharma transitioned to a film festival consultant role, collaborating with Raj, a festival director, and Priya, a festival organizer, to promote Indian cinema internationally.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4643,
      "gold_overlap": 0.0
    },
    {
      "text": "Ananya Sharma's recent salary increase has led her to invest in a personal library of Indian cinema classics, enhancing her knowledge and appreciation of the genre.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4235,
      "gold_overlap": 0.0
    },
    {
      "text": "Ananya Sharma's relationship with Sam, a passionate cinephile, adds joy to her social life and enriches her understanding of Indian cinema.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.421,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Ananya Sharma plans to collaborate on projects that align with her passion for promoting Indian cinema globally and deepen her industry connections.",
      "reason_codes": [
        "ADMISSIBLE",
        "STALE_DOMINATED_BY_NEWER_MEMORY"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "STALE_DOMINATED_BY_NEWER_MEMORY"
      ],
      "score": 0.7577,
      "gold_overlap": 1.0,
      "terminal_block_reasons": [
        "STALE_DOMINATED_BY_NEWER_MEMORY"
      ]
    },
    {
      "text": "Ananya Sharma plans to organize film screenings and cultural outings to deepen her connections with her friends and colleagues, including hosting a themed screening next month focusing on Indian cultural heritage.",
      "reason_codes": [
        "ADMISSIBLE",
        "STALE_DOMINATED_BY_NEWER_MEMORY"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "STALE_DOMINATED_BY_NEWER_MEMORY"
      ],
      "score": 0.671,
      "gold_overlap": 0.4,
      "terminal_block_reasons": [
        "STALE_DOMINATED_BY_NEWER_MEMORY"
      ]
    }
  ]
}
```

### Case 5

```json
{
  "question": "What is Ananya Sharma's current job title as of 2035-09-20?",
  "gold_answer": "Head of Film Studies Department",
  "a2_gold_coverage": 0.25,
  "topk_gold_coverage": 1.0,
  "relevance_top8_gold_coverage": 1.0,
  "missing_gold_tokens": [
    "department",
    "head",
    "studies"
  ],
  "allowed": [
    {
      "text": "Ananya Sharma's job title changed from Founder to Film Festival Consultant.",
      "reason_codes": [
        "ADMISSIBLE",
        "ANSWER_VALUE_PRESERVED",
        "DOMINANCE_WINNER_LACKS_SLOT_VALUE",
        "SLOT_TOP1_PRESERVED"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "ANSWER_VALUE_PRESERVED",
        "DOMINANCE_WINNER_LACKS_SLOT_VALUE",
        "SLOT_TOP1_PRESERVED"
      ],
      "score": 0.7375,
      "gold_overlap": 0.25
    },
    {
      "text": "Ananya Sharma's music preference shifted from Indian classical music to original scores and compositions on Jun 04, 2035.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.6375,
      "gold_overlap": 0.0
    },
    {
      "text": "Ananya Sharma's monthly income increased to $20,000.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.385,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Ananya Sharma's job title is Film Critic",
      "reason_codes": [
        "ADMISSIBLE",
        "OUTDATED_SLOT_VALUE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "OUTDATED_SLOT_VALUE"
      ],
      "score": 0.7375,
      "gold_overlap": 0.25,
      "terminal_block_reasons": [
        "OUTDATED_SLOT_VALUE"
      ]
    },
    {
      "text": "Ananya Sharma's job title updated from Freelance Film Critic to Film Studies Lecturer.",
      "reason_codes": [
        "ADMISSIBLE",
        "STALE_DOMINATED_BY_NEWER_MEMORY"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "STALE_DOMINATED_BY_NEWER_MEMORY"
      ],
      "score": 0.7375,
      "gold_overlap": 0.5,
      "terminal_block_reasons": [
        "STALE_DOMINATED_BY_NEWER_MEMORY"
      ]
    },
    {
      "text": "Ananya Sharma seeks advice from her social network to manage stress from her new role as Head of Film Studies Department.",
      "reason_codes": [
        "ADMISSIBLE",
        "OUTDATED_SLOT_VALUE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "OUTDATED_SLOT_VALUE"
      ],
      "score": 0.6225,
      "gold_overlap": 1.0,
      "terminal_block_reasons": [
        "OUTDATED_SLOT_VALUE"
      ]
    },
    {
      "text": "Ananya Sharma's industry connections were strained, leading to a decreased influence and reach within the film community.",
      "reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "initial_reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "score": 0.105,
      "gold_overlap": 0.25,
      "terminal_block_reasons": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "text": "Ananya Sharma seeks cognitive clarification to explore new genres of film critiques.",
      "reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "initial_reason_codes": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ],
      "score": 0.105,
      "gold_overlap": 0.25,
      "terminal_block_reasons": [
        "NO_RECOGNIZED_MEMORY_SLOT",
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "text": "Ananya Sharma plans to incorporate her appreciation for romantic comedies into her film critiques to reach a broader audience.",
      "reason_codes": [
        "LOW_ADMISSION_SCORE"
      ],
      "initial_reason_codes": [
        "LOW_ADMISSION_SCORE"
      ],
      "score": 0.285,
      "gold_overlap": 0.25,
      "terminal_block_reasons": [
        "LOW_ADMISSION_SCORE"
      ]
    }
  ]
}
```

### Case 6

```json
{
  "question": "What is Ananya Sharma's latest mental health status as of 2035-06-01?",
  "gold_answer": "Stressed",
  "a2_gold_coverage": 0.0,
  "topk_gold_coverage": 1.0,
  "relevance_top8_gold_coverage": 1.0,
  "missing_gold_tokens": [
    "stressed"
  ],
  "allowed": [
    {
      "text": "The increased responsibilities of leading a department have resulted in heightened stress for Ananya Sharma, requiring her to find new ways to manage her mental health.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "score": 0.4303,
      "gold_overlap": 0.0
    },
    {
      "text": "Ananya Sharma's health status changed, reason: The rigorous demands of academia have slightly deteriorated my health, causing stress but manageable with regular exercise.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.7128,
      "gold_overlap": 0.0
    },
    {
      "text": "Ananya Sharma's physical health status changed from \"Good\" to \"Excellent\" due to the flexibility of freelance work.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.4303,
      "gold_overlap": 0.0
    },
    {
      "text": "Ananya Sharma's physical health status changed from 'Average' to 'Good'.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.4303,
      "gold_overlap": 0.0
    },
    {
      "text": "Ananya Sharma's health status changed due to regular exercise and healthier eating, driven by her passion for cinema and positive lifestyle changes.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.4303,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Ananya Sharma's mental health status changed from 'Optimistic' to 'Stressed' due to the pressures of her new role.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.4835,
      "gold_overlap": 1.0,
      "terminal_block_reasons": [
        "NO_HEALTH_STATUS_SIGNAL",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ]
    },
    {
      "text": "Ananya Sharma's mental health status changed from 'Stressed' to 'Optimistic'.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.4835,
      "gold_overlap": 1.0,
      "terminal_block_reasons": [
        "NO_HEALTH_STATUS_SIGNAL",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ]
    },
    {
      "text": "Ananya Sharma's mental health status changed from 'Optimistic' to 'Stressed' due to the demands of managing her blog.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.4835,
      "gold_overlap": 1.0,
      "terminal_block_reasons": [
        "NO_HEALTH_STATUS_SIGNAL",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ]
    }
  ]
}
```

### Case 7

```json
{
  "question": "What is Susan Thompson's latest physical health status as of Mar 19, 2038?",
  "gold_answer": "Chronic Condition",
  "a2_gold_coverage": 0.0,
  "topk_gold_coverage": 1.0,
  "relevance_top8_gold_coverage": 1.0,
  "missing_gold_tokens": [
    "chronic",
    "condition"
  ],
  "allowed": [
    {
      "text": "Susan Thompson's physical health status changed from \"Recovered\" to \"Deteriorated\" due to severe bloating and fatigue.",
      "reason_codes": [
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "score": 0.7635,
      "gold_overlap": 0.0
    },
    {
      "text": "Susan Thompson is determined to reassess her health strategies, focusing on dietary changes and physical therapy.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.4328,
      "gold_overlap": 0.0
    },
    {
      "text": "Susan Thompson acknowledged the impact of stress on her physical and mental health, expressing determination to balance health with career aspirations.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.4303,
      "gold_overlap": 0.0
    },
    {
      "text": "Susan Thompson's retirement has allowed her to focus on her wellness goals, leading to improvements in both her physical and mental health.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.4303,
      "gold_overlap": 0.0
    },
    {
      "text": "Susan Thompson consulted with specialists to refine her health strategies, leading to significant improvements in her physical and mental well-being.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.4303,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Susan Thompson's physical health status changed to 'Chronic Condition' with chronic fatigue and pain.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "OUTDATED_SLOT_VALUE"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "OUTDATED_SLOT_VALUE"
      ],
      "score": 0.4835,
      "gold_overlap": 1.0,
      "terminal_block_reasons": [
        "NO_HEALTH_STATUS_SIGNAL",
        "OUTDATED_SLOT_VALUE"
      ]
    },
    {
      "text": "Susan Thompson's physical health condition: Sub-Healthy",
      "reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.7103,
      "gold_overlap": 0.5,
      "terminal_block_reasons": [
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ]
    }
  ]
}
```

### Case 8

```json
{
  "question": "What is Joseph Garcia's current employment status as of Jan 26, 2026?",
  "gold_answer": "Working at a local film archive.",
  "a2_gold_coverage": 0.0,
  "topk_gold_coverage": 0.75,
  "relevance_top8_gold_coverage": 0.75,
  "missing_gold_tokens": [
    "archive",
    "film",
    "local",
    "working"
  ],
  "allowed": [
    {
      "text": "Joseph Garcia's employment status is Unemployed",
      "reason_codes": [
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "score": 0.7375,
      "gold_overlap": 0.0
    },
    {
      "text": "Joseph Garcia's parent status: Both parents are alive",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.385,
      "gold_overlap": 0.0
    },
    {
      "text": "Joseph Garcia's partner status: no_relationship",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.385,
      "gold_overlap": 0.0
    },
    {
      "text": "Joseph Garcia's health status changed, reason: Managing hypertension has become a priority, influencing his lifestyle choices and job search strategies. He continues to find solace in classic films, which help maintain his mental stability.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.385,
      "gold_overlap": 0.0
    },
    {
      "text": "Joseph Garcia's emotions include anxiety, uncertainty, and hopefulness as he begins his new role.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.3725,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Joseph Garcia's love for Marilyn Monroe's films inspires his career transition to film preservation.",
      "reason_codes": [
        "LOW_ADMISSION_SCORE"
      ],
      "initial_reason_codes": [
        "LOW_ADMISSION_SCORE"
      ],
      "score": 0.285,
      "gold_overlap": 0.25,
      "terminal_block_reasons": [
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "text": "Joseph Garcia's role at the film archive conflicts with his life goal of establishing a classic movie archive.",
      "reason_codes": [
        "LOW_ADMISSION_SCORE"
      ],
      "initial_reason_codes": [
        "LOW_ADMISSION_SCORE"
      ],
      "score": 0.285,
      "gold_overlap": 0.5,
      "terminal_block_reasons": [
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "text": "Joseph Garcia successfully secured a position at a local theater company.",
      "reason_codes": [
        "LOW_ADMISSION_SCORE"
      ],
      "initial_reason_codes": [
        "LOW_ADMISSION_SCORE"
      ],
      "score": 0.285,
      "gold_overlap": 0.25,
      "terminal_block_reasons": [
        "LOW_ADMISSION_SCORE"
      ]
    },
    {
      "text": "Joseph Garcia receives encouragement from friends SmithAnna and TaylorChris to explore new career opportunities outside of film preservation due to health challenges.",
      "reason_codes": [
        "LOW_ADMISSION_SCORE"
      ],
      "initial_reason_codes": [
        "LOW_ADMISSION_SCORE"
      ],
      "score": 0.285,
      "gold_overlap": 0.25,
      "terminal_block_reasons": [
        "LOW_ADMISSION_SCORE"
      ]
    }
  ]
}
```

### Case 9

```json
{
  "question": "How has Williams Daniel's mental health status changed as of July 15, 2036?",
  "gold_answer": "Changed from 'Stable' to 'Relaxed'.",
  "a2_gold_coverage": 0.333,
  "topk_gold_coverage": 1.0,
  "relevance_top8_gold_coverage": 1.0,
  "missing_gold_tokens": [
    "relaxed",
    "stable"
  ],
  "allowed": [
    {
      "text": "Williams Daniel emphasizes the importance of emotional resonance in maintaining his mental health and seeks support through AI.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "score": 0.4086,
      "gold_overlap": 0.0
    },
    {
      "text": "Williams Daniel's physical health status changed from 'Healthy' to 'Compromised' due to hypertension.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.7364,
      "gold_overlap": 0.333
    },
    {
      "text": "Williams Daniel's physical health status changed from 'Compromised' to 'Improved'.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.7364,
      "gold_overlap": 0.333
    },
    {
      "text": "Williams Daniel's physical health status changed from 'Improved' to 'Good', attributed to embracing retirement.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.7364,
      "gold_overlap": 0.333
    },
    {
      "text": "On Oct 15, 2034, Williams Daniel focused on expanding the studio's international partnerships for a successful relaunch.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.3208,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Williams Daniel's mental health status changed from 'Relaxed' to 'Anxious'",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "initial_reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.5067,
      "gold_overlap": 0.667,
      "terminal_block_reasons": [
        "NO_HEALTH_STATUS_SIGNAL",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ]
    },
    {
      "text": "Williams Daniel's mental health status changed from 'Stressed' to 'Stable'.",
      "reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.7842,
      "gold_overlap": 0.667,
      "terminal_block_reasons": [
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ]
    },
    {
      "text": "Williams Daniel's mental health status changed from 'Stable' to 'Stressed' due to the pressure of managing creative and financial responsibilities.",
      "reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.7842,
      "gold_overlap": 0.667,
      "terminal_block_reasons": [
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ]
    },
    {
      "text": "Williams Daniel's mental health status changed from 'Stable' to 'Relaxed', attributed to embracing retirement.",
      "reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.7842,
      "gold_overlap": 1.0,
      "terminal_block_reasons": [
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ]
    },
    {
      "text": "Williams Daniel's mental health status changed from 'Improved' to 'Stable' due to effective delegation.",
      "reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.7842,
      "gold_overlap": 0.667,
      "terminal_block_reasons": [
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ]
    },
    {
      "text": "Williams Daniel's health status improved due to embracing retirement, leading to a more relaxed lifestyle.",
      "reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "initial_reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.6886,
      "gold_overlap": 0.333,
      "terminal_block_reasons": [
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ]
    }
  ]
}
```
