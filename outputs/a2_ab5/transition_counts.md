# R3a Transition Counts

Only A2-gated / B_gated triggered records are included in these pools. No manual labels were added.

## Four Audit Pools

| transition | n | evidence id present | evidence text present | relation present | raw_memories present |
|---|---:|---:|---:|---:|---:|
| R0 omission ? B_gated correct | 151 | 151 | 151 | 151 | 0 |
| R0 omission ? B_gated hallucination | 66 | 66 | 66 | 66 | 0 |
| R0 correct ? B_gated hallucination | 30 | 30 | 30 | 30 | 0 |
| A_gated hallucination ? B_gated correct | 58 | 58 | 58 | 58 | 0 |

## Core Report Recalculation

| metric | recomputed | expected/report | match |
|---|---:|---:|---|
| all | 3467 | 3467 | yes |
| a2_gate | 410 | 410 | yes |
| memory_conflict_gate | 406 | 406 | yes |
| memory_conflict_total | 769 | 769 | yes |
| dynamic_update_gate | 0 | 0 | yes |
| dynamic_update_total | 180 | 180 | yes |
| mc_r0_omission_gate | 223 | 223 | yes |
| mc_r0_omission_total | 434 | 434 | yes |
