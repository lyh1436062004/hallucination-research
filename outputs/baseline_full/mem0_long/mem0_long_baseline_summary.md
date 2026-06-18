# Mem0 Long Historical Baseline: gold_only Rejudge

- Input: `D:\幻觉\github\HaluMem\eval\results\memzero-long\memzero_eval_results.jsonl`
- Output: `D:\幻觉\outputs\baseline_full\mem0_long\mem0_long_qa.jsonl`
- Judge: `run_baseline_full.py` `build_gold_only_judge_prompt` + `call_judge`
- Model: `deepseek-chat`, temperature=0, response_format=json_object
- Mem0 API touched: no

## Overall C / H / O

| label | count | percent |
|---|---:|---:|
| correct | 1077 | 31.06% |
| hallucination | 484 | 13.96% |
| omission | 1906 | 54.98% |

## Health

- input questions: 3467
- judged rows: 3467
- judge success: 3467/3467 (100.00%)
- errors this/previous runs: 0
- context non-empty: 3467/3467 (100.00%)
- baseline response non-empty: 3467/3467 (100.00%)

## By Question Type

| question_type | n | correct | hallucination | omission | C% | H% | O% |
|---|---:|---:|---:|---:|---:|---:|---:|
| Basic Fact Recall | 746 | 36 | 105 | 605 | 4.83% | 14.08% | 81.10% |
| Dynamic Update | 180 | 10 | 46 | 124 | 5.56% | 25.56% | 68.89% |
| Generalization & Application | 746 | 103 | 203 | 440 | 13.81% | 27.21% | 58.98% |
| Memory Boundary | 828 | 677 | 50 | 101 | 81.76% | 6.04% | 12.20% |
| Memory Conflict | 769 | 235 | 45 | 489 | 30.56% | 5.85% | 63.59% |
| Multi-hop Inference | 198 | 16 | 35 | 147 | 8.08% | 17.68% | 74.24% |
