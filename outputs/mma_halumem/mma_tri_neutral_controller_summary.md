# MMA-HaluMem Controller Summary

| mode | question_type | n | avg_allowed | avg_blocked | admission_rate | insufficient_rate | allowed_interference | blocked_interference | avg_context_tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| mma_tri_neutral | Dynamic Update | 50 | 8.00 | 6.64 | 40.00% | 0.00% | 158 | 156 | 296.1 |
| mma_tri_neutral | Memory Boundary | 100 | 8.00 | 6.59 | 40.30% | 0.00% | 565 | 466 | 282.0 |
| mma_tri_neutral | Memory Conflict | 100 | 8.00 | 6.92 | 40.20% | 0.00% | 204 | 266 | 291.5 |

## Notes

- `source_mode=neutral` does not use HaluMem `memory_source=interference` as an inference feature.
- `source_mode=oracle_interference` is diagnostic only and must not be reported as a fair baseline.
- This adapter keeps the retrieved set fixed and only applies MMA-style Source/Time/Consensus reliability scoring.
