# MMA-HaluMem Controller Summary

| mode | question_type | n | avg_allowed | avg_blocked | admission_rate | insufficient_rate | allowed_interference | blocked_interference | avg_context_tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| mma_st_neutral | Dynamic Update | 50 | 8.00 | 5.76 | 40.00% | 0.00% | 194 | 100 | 303.9 |
| mma_st_neutral | Memory Boundary | 100 | 8.00 | 4.49 | 40.30% | 0.00% | 561 | 272 | 281.8 |
| mma_st_neutral | Memory Conflict | 100 | 8.00 | 6.39 | 40.20% | 0.00% | 234 | 198 | 298.1 |

## Notes

- `source_mode=neutral` does not use HaluMem `memory_source=interference` as an inference feature.
- `source_mode=oracle_interference` is diagnostic only and must not be reported as a fair baseline.
- This adapter keeps the retrieved set fixed and only applies MMA-style Source/Time/Consensus reliability scoring.
