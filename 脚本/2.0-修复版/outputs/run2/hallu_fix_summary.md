# A2 Hallucination-Fix Summary (Memory Conflict, gold_only judge)

Model deepseek-chat, temperature=0. Only the conflict_correction prompt text differs across variants; routing and controller unchanged.

| variant | n | C (acc) | H (halluc) | O (omission) | ΔC vs V0 | ΔH vs V0 | ΔO vs V0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| V0 | 100 | 68.00 | 17.00 | 15.00 | +0.00 | +0.00 | +0.00 |
| V1 | 100 | 73.00 | 5.00 | 22.00 | +5.00 | -12.00 | +7.00 |
| V2 | 100 | 39.00 | 6.00 | 55.00 | -29.00 | -11.00 | +40.00 |
| V3 | 100 | 52.00 | 31.00 | 17.00 | -16.00 | +14.00 | +2.00 |

## Success criteria vs V0 (H target <=8, C red line: drop <=3pp)

- V1: H=5.00 (target<=8 -> PASS), ΔC=+5.00pp (red line drop<=3 -> PASS) => RECOMMEND-CANDIDATE
- V2: H=6.00 (target<=8 -> PASS), ΔC=-29.00pp (red line drop<=3 -> FAIL) => REJECT (C dropped >3pp)
- V3: H=31.00 (target<=8 -> MISS), ΔC=-16.00pp (red line drop<=3 -> FAIL) => REJECT (C dropped >3pp)
