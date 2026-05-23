# A2 Dynamic Update Failure Analysis

Selection rule: Dynamic Update cases where A2 gold coverage is below threshold while topk or relevance_tuned coverage is not.

selected_cases: 7

## Blocked Gold-Like Reason Distribution

| reason_code | count among blocked_gold_like_memories |
|---|---:|
| ADMISSIBLE | 11 |
| SUPERSEDED_BY_UPDATE_CHAIN | 4 |
| OUTDATED_SLOT_VALUE | 3 |
| CONTEXT_BUDGET_EXCEEDED | 3 |
| STALE_DOMINATED_BY_NEWER_MEMORY | 1 |

## Cases

### Case 1

```json
{
  "question": "What is Martin Mark's latest physical health status as of May 10, 2033?",
  "gold_answer": "Excellent",
  "a2_gold_coverage": 0.0,
  "topk_gold_coverage": 1.0,
  "relevance_tuned_gold_coverage": 1.0,
  "missing_gold_tokens": [
    "excellent"
  ],
  "allowed": [
    {
      "text": "Martin Mark's improved health has positively influenced his work performance, leading to increased teamwork and collaboration as Executive Director.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.699,
      "gold_overlap": 0.0
    },
    {
      "text": "Martin Mark Travel styles I like Wellness retreats reason: I love wellness retreats because they offer relaxation and activities that promote physical and mental health, aligning with my lifestyle.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.4303,
      "gold_overlap": 0.0
    },
    {
      "text": "Martin Mark's health status changed due to intensified demands of his new role, leading to increased stress impacting his mental well-being.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.4303,
      "gold_overlap": 0.0
    },
    {
      "text": "Martin Mark's financial stability has allowed him to invest in activities that improve his physical and mental health.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.4303,
      "gold_overlap": 0.0
    },
    {
      "text": "Martin Mark prefers running and cycling over yoga and meditation to manage stress and maintain mental health.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.3371,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Martin Mark's physical health status changed from 'Normal' to 'Excellent'.",
      "reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.766,
      "gold_overlap": 1.0
    },
    {
      "text": "Martin Mark's physical health status changed from \"Improved\" to \"Excellent\".",
      "reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.7635,
      "gold_overlap": 1.0
    }
  ]
}
```

### Case 2

```json
{
  "question": "What is the latest health status of Johnson Joseph as of December 20, 2035?",
  "gold_answer": "Poor",
  "a2_gold_coverage": 0.0,
  "topk_gold_coverage": 1.0,
  "relevance_tuned_gold_coverage": 1.0,
  "missing_gold_tokens": [
    "poor"
  ],
  "allowed": [
    {
      "text": "Johnson Joseph's health status changed, reason: Health deterioration due to chronic fatigue and business demands has prompted a shift to retirement planning.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "score": 0.4575,
      "gold_overlap": 0.0
    },
    {
      "text": "Johnson Joseph's mental health status changed from \"Positive and Sunny\" to \"Highly Positive\".",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE",
        "ANSWER_VALUE_PRESERVED",
        "DOMINANCE_WINNER_LACKS_SLOT_VALUE"
      ],
      "score": 0.4575,
      "gold_overlap": 0.0
    },
    {
      "text": "Johnson Joseph expressed determination to prioritize expansion of Albi B&B while maintaining strategic oversight of his health recovery.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.3575,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Johnson Joseph's physical health status changed from \"Excellent\" to \"Poor\".",
      "reason_codes": [
        "ADMISSIBLE",
        "OUTDATED_SLOT_VALUE"
      ],
      "score": 0.7375,
      "gold_overlap": 1.0
    }
  ]
}
```

### Case 3

```json
{
  "question": "What is the latest change in Donald Brown's health status by March 15, 2034?",
  "gold_answer": "Stable with improved focus and creativity",
  "a2_gold_coverage": 0.25,
  "topk_gold_coverage": 0.5,
  "relevance_tuned_gold_coverage": 0.5,
  "missing_gold_tokens": [
    "creativity",
    "focus",
    "improved"
  ],
  "allowed": [
    {
      "text": "Donald Brown's physical health status changed from 'Excellent' to 'Stable'.",
      "reason_codes": [
        "ADMISSIBLE",
        "ANSWER_VALUE_PRESERVED",
        "DOMINANCE_WINNER_LACKS_SLOT_VALUE",
        "SLOT_TOP1_PRESERVED"
      ],
      "score": 0.7064,
      "gold_overlap": 0.25
    },
    {
      "text": "Donald Brown began implementing changes to improve his mental health while maintaining professional responsibilities.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.3342,
      "gold_overlap": 0.0
    },
    {
      "text": "Donald Brown expressed concern over his deteriorating emotional health and stress levels.",
      "reason_codes": [
        "NO_HEALTH_STATUS_SIGNAL",
        "ADMISSIBLE"
      ],
      "score": 0.3342,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Donald Brown's physical health status changed from 'Excellent' to 'Stable'",
      "reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.7089,
      "gold_overlap": 0.25
    },
    {
      "text": "Donald Brown's physical health status changed from 'Improved' to 'Excellent' due to his commitment to regular exercise and mindfulness practices.",
      "reason_codes": [
        "ADMISSIBLE",
        "OUTDATED_SLOT_VALUE"
      ],
      "score": 0.7064,
      "gold_overlap": 0.25
    },
    {
      "text": "Donald Brown's physical health status changed from 'Normal' to 'Improved' after retirement due to regular exercise and mindfulness.",
      "reason_codes": [
        "ADMISSIBLE",
        "OUTDATED_SLOT_VALUE"
      ],
      "score": 0.7064,
      "gold_overlap": 0.25
    },
    {
      "text": "Donald Brown's health status improved because retirement allowed him more time for personal care, consistent exercise, and mindfulness, maintaining a positive outlook.",
      "reason_codes": [
        "ADMISSIBLE",
        "SUPERSEDED_BY_UPDATE_CHAIN"
      ],
      "score": 0.7064,
      "gold_overlap": 0.25
    }
  ]
}
```

### Case 4

```json
{
  "question": "What is Donald Brown's latest focus in his community involvement as of January 05, 2036?",
  "gold_answer": "Volunteer network involvement",
  "a2_gold_coverage": 0.333,
  "topk_gold_coverage": 0.333,
  "relevance_tuned_gold_coverage": 1.0,
  "missing_gold_tokens": [
    "network",
    "volunteer"
  ],
  "allowed": [
    {
      "text": "Donald Brown's involvement in community events has led to a decline in his personal interests, causing him to feel disconnected from his goals.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4667,
      "gold_overlap": 0.333
    },
    {
      "text": "Donald Brown decided to retire permanently to focus on community service and personal interests, aligning with his humanitarian goals.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4642,
      "gold_overlap": 0.0
    },
    {
      "text": "Donald Brown's retirement has allowed him to focus more on personal interests and community engagement, enhancing his overall well-being.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4642,
      "gold_overlap": 0.0
    },
    {
      "text": "Donald Brown's community involvement aligns with his life goal of humanitarian care.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4642,
      "gold_overlap": 0.333
    },
    {
      "text": "Donald Brown expressed gratitude for the support from friends and community during his transition to expanded community involvement.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4642,
      "gold_overlap": 0.333
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Donald Brown became actively involved in a volunteer network, dedicating his time to support various community projects and initiatives.",
      "reason_codes": [
        "ADMISSIBLE",
        "CONTEXT_BUDGET_EXCEEDED"
      ],
      "score": 0.3744,
      "gold_overlap": 0.667
    }
  ]
}
```

### Case 5

```json
{
  "question": "What significant change did Sarah Garcia implement in her organization by October 01, 2033?",
  "gold_answer": "Strategic changes to enhance community impact",
  "a2_gold_coverage": 0.2,
  "topk_gold_coverage": 0.2,
  "relevance_tuned_gold_coverage": 1.0,
  "missing_gold_tokens": [
    "changes",
    "community",
    "enhance",
    "strategic"
  ],
  "allowed": [
    {
      "text": "Sarah Garcia's reputation and influence in the social impact sector were significantly enhanced by her innovative workshops introduced on Aug 01, 2029.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4418,
      "gold_overlap": 0.2
    },
    {
      "text": "Sarah Garcia faced challenges balancing expanded responsibilities with personal well-being during the organization's transformation, supported by her team and social network.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4393,
      "gold_overlap": 0.0
    },
    {
      "text": "Sarah Garcia expressed excitement about driving social change through her role as Head of Social Initiatives, inspired by Shirley Franco's work.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4393,
      "gold_overlap": 0.0
    },
    {
      "text": "Sarah Garcia's decision to change careers was inspired by Shirley Franco's dedication to social justice and her own life goal of impacting 1 million lives positively.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4393,
      "gold_overlap": 0.0
    },
    {
      "text": "Sarah Garcia's creative motivation helped her overcome creative blocks and inspire change within her organization.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4393,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Sarah Garcia led her non-profit organization through a transformative phase, implementing strategic changes to enhance community impact.",
      "reason_codes": [
        "ADMISSIBLE",
        "CONTEXT_BUDGET_EXCEEDED"
      ],
      "score": 0.3555,
      "gold_overlap": 1.0
    }
  ]
}
```

### Case 6

```json
{
  "question": "What is Sarah Garcia's emotional state regarding her advocacy efforts as of January 7, 2042?",
  "gold_answer": "Fulfillment and determination",
  "a2_gold_coverage": 0.0,
  "topk_gold_coverage": 0.0,
  "relevance_tuned_gold_coverage": 0.5,
  "missing_gold_tokens": [
    "determination",
    "fulfillment"
  ],
  "allowed": [
    {
      "text": "Sarah Garcia's emotional motivation was evident as she sought empathetic interactions and support during her advocacy efforts.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.5295,
      "gold_overlap": 0.0
    },
    {
      "text": "Sarah Garcia evaluated the impact of her global advocacy efforts on Jan 07, 2042, confirming substantial global impact but minimal regional impact.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4895,
      "gold_overlap": 0.0
    },
    {
      "text": "Sarah Garcia's emotional state was one of frustration and indecision as she navigated her evolving food preferences.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.485,
      "gold_overlap": 0.0
    },
    {
      "text": "Sarah Garcia's emotional state was one of skepticism and doubt as she navigated her evolving beverage preferences.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.485,
      "gold_overlap": 0.0
    },
    {
      "text": "Sarah Garcia's emotional state was one of curiosity and openness as she navigated her evolving clothing preferences.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.4825,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Sarah Garcia's emotional state was one of inspiration and determination while discussing her reading preferences, aligning with her goal of impacting social change.",
      "reason_codes": [
        "ADMISSIBLE",
        "CONTEXT_BUDGET_EXCEEDED"
      ],
      "score": 0.4425,
      "gold_overlap": 0.5
    }
  ]
}
```

### Case 7

```json
{
  "question": "What is Donna Gonzalez's current job title as of 2029-10-15?",
  "gold_answer": "Creative Director at Atmospheric Sounds Inc.",
  "a2_gold_coverage": 0.4,
  "topk_gold_coverage": 1.0,
  "relevance_tuned_gold_coverage": 0.6,
  "missing_gold_tokens": [
    "atmospheric",
    "inc",
    "sounds"
  ],
  "allowed": [
    {
      "text": "Donna Gonzalez is committed to using her role as Creative Director to promote classical music in modern films.",
      "reason_codes": [
        "ADMISSIBLE",
        "SLOT_TOP1_PRESERVED"
      ],
      "score": 0.6225,
      "gold_overlap": 0.4
    },
    {
      "text": "Donna Gonzalez reflected on overcoming career challenges, including financial difficulties, which strengthened her resolve.",
      "reason_codes": [
        "ADMISSIBLE"
      ],
      "score": 0.535,
      "gold_overlap": 0.0
    }
  ],
  "blocked_gold_like_memories": [
    {
      "text": "Donna Gonzalez's career status updated job title from 'Film Score Producer' to 'Lead Composer' at Atmospheric Sounds Inc.",
      "reason_codes": [
        "ADMISSIBLE",
        "STALE_DOMINATED_BY_NEWER_MEMORY"
      ],
      "score": 0.7375,
      "gold_overlap": 0.6
    }
  ]
}
```
