# Mem0 Medium 3-Way Offline A2 Control Report

## Setup

- input: `D:\幻觉\data\mem0\medium\mem0_medium_qa.jsonl`
- output jsonl: `D:\幻觉\outputs\a2_3way\mem0_medium_3way.jsonl`
- records: 2
- MC+DU focus subset: 0
- conflict_detected by controller counterevidence: 0 (0.00%)
- R0: reused cached `baseline_response` / `baseline_label`; no regeneration and no rejudge.
- R1: all memories retained; counterevidence memories annotated `[可能过时][与问题前提矛盾]`; answer regenerated.
- R2: memory text unchanged; conflict cases get a global conflict notice and regenerated answer; non-conflict cases reuse baseline.
- Judge: same gold-only rubric as `run_baseline_full.py`; DeepSeek `deepseek-chat`, temperature=0.
- Decision guardrail: `question_type` is used only for reporting subsets, never for R1/R2 routing.

## MC+DU Core Result

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 0 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| R1 annotate+regen | 0 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| R2 global-conflict/no-op | 0 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

| delta vs R0 | R1 | R2 |
|---|---:|---:|
| ΔC | +0 (+0.00 pp) | +0 (+0.00 pp) |
| ΔH | +0 (+0.00 pp) | +0 (+0.00 pp) |
| ΔO | +0 (+0.00 pp) | +0 (+0.00 pp) |

Known destructive full-A2 reference for Mem0 medium MC+DU: N/A in this local report pack.

## Memory Conflict

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 0 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| R1 annotate+regen | 0 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| R2 global-conflict/no-op | 0 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

## Dynamic Update

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 0 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| R1 annotate+regen | 0 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| R2 global-conflict/no-op | 0 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

## All Question Types

### Basic Fact Recall

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) |
| R1 annotate+regen | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) |
| R2 global-conflict/no-op | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) |

### Memory Boundary

| route | n | correct | hallucination | omission |
|---|---:|---:|---:|---:|
| R0 baseline | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) |
| R1 annotate+regen | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) |
| R2 global-conflict/no-op | 1 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) |

## Paired Flows

| subset | route | correct->omission | omission->correct | hallucination->correct | correct->hallucination |
|---|---|---:|---:|---:|---:|
| MC+DU | R0->R1 | 0 | 0 | 0 | 0 |
| MC+DU | R0->R2 | 0 | 0 | 0 | 0 |
| All | R0->R1 | 0 | 0 | 0 | 0 |
| All | R0->R2 | 0 | 0 | 0 | 0 |
| Memory Conflict | R0->R1 | 0 | 0 | 0 | 0 |
| Memory Conflict | R0->R2 | 0 | 0 | 0 | 0 |
| Dynamic Update | R0->R1 | 0 | 0 | 0 | 0 |
| Dynamic Update | R0->R2 | 0 | 0 | 0 | 0 |
