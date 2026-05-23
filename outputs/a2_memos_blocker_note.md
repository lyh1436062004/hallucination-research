# MemOS Blocker Note

Date: 2026-05-23

## Status

MemOS is currently a blocked external-backend validation item, not a mainline blocker for the A2-v0.4 held-out evaluation.

## Confirmed Blockers

- Local MemOS is not listening on `127.0.0.1:8001`.
- HTTP access to `http://127.0.0.1:8001` fails in the current environment.
- The configured online endpoint `https://memos.memtensor.cn/api/openmem/v1` is also unreachable from the current environment.

## Prepared Asset

The dual-context smoke script is already prepared:

```text
D:\幻觉\github\HaluMem\eval\eval_memos_a2_smoke.py
```

It does not modify the original:

```text
D:\幻觉\github\HaluMem\eval\eval_memos.py
```

The script performs one retrieval and emits both raw and A2 variants:

- `raw_context`
- `a2_context`
- `raw_answer`
- `a2_answer`
- `retrieved_memories`
- `a2_audit_log`

## Ready-To-Run Command

Once the user provides a reachable `MEMOS_URL` / `MEMOS_KEY`, or starts the local service, run:

```powershell
cd D:\幻觉\github\HaluMem\eval
& D:\conda_envs\o1\python.exe .\eval_memos_a2_smoke.py `
  --max-users 1 `
  --max-qa-total 20 `
  --question-types "Memory Conflict,Dynamic Update,Memory Boundary" `
  --output D:\幻觉\outputs\a2_memos_tiny_smoke.jsonl
```

## Decision

Until a reachable MemOS endpoint is available, MemOS should not consume mainline execution time. The current phase proceeds with the frozen offline retrieval proxy and keeps MemOS as pending external-backend validation.
