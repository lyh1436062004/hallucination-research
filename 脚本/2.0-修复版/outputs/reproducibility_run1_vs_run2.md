# A2 Hallucination-Fix Reproducibility: Run1 vs Run2

Two independent runs of the identical experiment (Memory Conflict n=100, deepseek-chat,
temperature=0, gold_only judge; only the conflict_correction prompt text differs across
V0-V3). Purpose: check stability under deepseek-chat's residual non-determinism.

- Run1 outputs: `outputs\hallu_fix_*_<variant>.jsonl`
- Run2 outputs: `outputs\run2\hallu_fix_*_<variant>.jsonl`

## Raw C / H / O per run

| variant | run1 C | run1 H | run1 O | run2 C | run2 H | run2 O | mean C | mean H | mean O | max|Δ| |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V0 | 66 | 19 | 15 | 68 | 17 | 15 | 67.0 | 18.0 | 15.0 | 2 |
| V1 | 71 | 8  | 21 | 73 | 5  | 22 | 72.0 | 6.5  | 21.5 | 3 |
| V2 | 41 | 6  | 53 | 39 | 6  | 55 | 40.0 | 6.0  | 54.0 | 2 |
| V3 | 53 | 29 | 18 | 52 | 31 | 17 | 52.5 | 30.0 | 17.5 | 2 |

## ΔC / ΔH vs V0 per run

| variant | run1 ΔC | run2 ΔC | run1 ΔH | run2 ΔH |
|---|---:|---:|---:|---:|
| V1 | +5.00 | +5.00 | -11.00 | -12.00 |
| V2 | -25.00 | -29.00 | -13.00 | -11.00 |
| V3 | -13.00 | -16.00 | +10.00 | +14.00 |

## Verdicts (identical in both runs)

| variant | run1 | run2 | stable? |
|---|---|---|---|
| V1 | RECOMMEND (H<=8, C +5pp) | RECOMMEND (H<=8, C +5pp) | yes |
| V2 | REJECT (C dropped >3pp) | REJECT (C dropped >3pp) | yes |
| V3 | REJECT (H worse, C dropped) | REJECT (H worse, C dropped) | yes |

## Conclusion

- **Reproducible.** Per-cell run-to-run variation is <=3pp on every metric; the variant
  ranking and all pass/reject verdicts are identical across the two runs.
- **V1 is the robust recommended fix.** In both runs it cuts H roughly in half (V0 ~18 ->
  V1 ~6.5) while C *rises* +5pp, well inside the -3pp red line. This confirms the core
  claim: the Memory Conflict hallucinations come from the answer-policy's forced-value
  pressure, not the controller; relaxing "must give a specific correction / cannot say
  Unknown" removes the fabrication without costing accuracy.
- **V2 and V3 are reproducibly bad.** V2 collapses C (-25/-29pp) by over-deferring to
  Unknown; V3 (the V1+V2 combo) reproducibly *raises* H (+10/+14pp) and drops C.
- **V0 baseline note:** measured V0 = 66/19/15 (run1) and 68/17/15 (run2), mean 67/18/15,
  slightly below the historical 71.67/15.00/13.33. The gap is run-level noise + judge
  variance; because every variant is compared against its own same-run V0, the before/after
  deltas are internally consistent and the conclusions hold. For the paper, fixing the
  baseline at the 2-run mean (or running V0 a 3rd time) is advisable.
