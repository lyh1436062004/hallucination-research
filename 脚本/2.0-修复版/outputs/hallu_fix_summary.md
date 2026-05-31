# A2 Hallucination-Fix Summary (Memory Conflict, gold_only judge)

Model deepseek-chat, temperature=0. Only the conflict_correction prompt text differs across variants; routing and controller unchanged.

| variant | n | C (acc) | H (halluc) | O (omission) | ΔC vs V0 | ΔH vs V0 | ΔO vs V0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| V0 | 100 | 66.00 | 19.00 | 15.00 | +0.00 | +0.00 | +0.00 |
| V1 | 100 | 71.00 | 8.00 | 21.00 | +5.00 | -11.00 | +6.00 |
| V2 | 100 | 41.00 | 6.00 | 53.00 | -25.00 | -13.00 | +38.00 |
| V3 | 100 | 53.00 | 29.00 | 18.00 | -13.00 | +10.00 | +3.00 |

## Success criteria vs V0 (H target <=8, C red line: drop <=3pp)

- V1: H=8.00 (target<=8 -> PASS), ΔC=+5.00pp (red line drop<=3 -> PASS) => RECOMMEND-CANDIDATE
- V2: H=6.00 (target<=8 -> PASS), ΔC=-25.00pp (red line drop<=3 -> FAIL) => REJECT (C dropped >3pp)
- V3: H=29.00 (target<=8 -> MISS), ΔC=-13.00pp (red line drop<=3 -> FAIL) => REJECT (C dropped >3pp)
