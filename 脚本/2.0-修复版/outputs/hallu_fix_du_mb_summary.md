# A2 V1-Fix Generalization: Dynamic Update + Memory Boundary

V1 conflict_correction prompt (only the conflict branch text differs; routing & controller unchanged). Model deepseek-chat, temperature=0, gold_only judge.

## C / H / O

| question_type | n | C (acc) | H (halluc) | O (omission) |
|---|---:|---:|---:|---:|
| Dynamic Update | 50 | 22.00 | 28.00 | 50.00 |
| Memory Boundary | 100 | 83.00 | 2.00 | 15.00 |

### MC V1 reference (prior round, same prompt)

| run | n | C | H | O |
|---|---:|---:|---:|---:|
| MC run1 | 100 | 71.00 | 8.00 | 21.00 |
| MC run2 | 100 | 73.00 | 5.00 | 22.00 |

## Routing branch distribution (records per branch)

| question_type | n | conflict_correction | normal_qa | unknown_only |
|---|---:|---:|---:|---:|
| Dynamic Update | 50 | 0 | 50 | 0 |
| Memory Boundary | 100 | 2 | 95 | 3 |

## MB red-line check (C must not drop >3pp vs MC V1 C)

- MC V1 C (ref=run1) = 71.00; MB V1 C = 83.00; ΔC = +12.00pp (threshold: MB_C >= MC_C - 3) => HELD (red line OK)

## Conclusion

- DU V1: H=28.00 (MC V1 H ref=8.00); H notably higher -> watch DU.
- MB red line HELD -> V1 can be frozen, proceed to multi-system eval.
