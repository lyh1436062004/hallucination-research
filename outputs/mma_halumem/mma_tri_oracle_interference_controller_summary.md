# MMA-HaluMem Controller Summary

| mode | question_type | n | avg_allowed | avg_blocked | admission_rate | insufficient_rate | allowed_interference | blocked_interference | avg_context_tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| mma_tri_oracle_interference | Dynamic Update | 50 | 8.00 | 8.82 | 40.00% | 0.00% | 20 | 324 | 286.4 |
| mma_tri_oracle_interference | Memory Boundary | 100 | 8.00 | 6.72 | 40.30% | 0.00% | 456 | 557 | 277.2 |
| mma_tri_oracle_interference | Memory Conflict | 100 | 8.00 | 8.48 | 40.20% | 0.00% | 15 | 508 | 291.1 |

## Notes

- `source_mode=neutral` does not use HaluMem `memory_source=interference` as an inference feature.
- `source_mode=oracle_interference` is diagnostic only and must not be reported as a fair baseline.
- This adapter keeps the retrieved set fixed and only applies MMA-style Source/Time/Consensus reliability scoring.
