# -*- coding: utf-8 -*-
"""核验 Mem0 medium 分片每个 user 的题数是否完整（对比数据集应有题数）。
若某 user 实际题数 < 应有题数 => 该 key retrieval 配额耗尽导致残缺。"""
import json, os
from collections import Counter
from pathlib import Path

DATA = Path(r"D:\幻觉\github\HaluMem\data\HaluMem-Medium.jsonl")
SHARD = Path(r"D:\幻觉\outputs\baseline_sharded_v2\mem0_medium")

# 数据集每个 user 应有题数
users = [json.loads(l) for l in DATA.open(encoding="utf-8") if l.strip()]
expected = {}
for i, u in enumerate(users):
    nq = sum(len(s.get("questions", [])) for s in u["sessions"])
    expected[i] = nq

print(f"{'user':>5} {'应有':>5} {'实际':>5} {'空ctx':>6} {'状态'}")
print("-"*45)
total_exp = total_act = 0
bad = []
for i in range(20):
    f = SHARD / f"key_{i:02d}_user{i}" / "mem0_medium_user{}_qa.jsonl".format(i)
    if not f.exists():
        # 试其他命名
        cands = list((SHARD).glob(f"key_{i:02d}_user{i}/*.jsonl"))
        f = cands[0] if cands else None
    if not f or not f.exists():
        print(f"{i:>5} {expected[i]:>5} {'缺失':>5}")
        bad.append(i); continue
    rows = [json.loads(l) for l in f.open(encoding="utf-8") if l.strip()]
    act = len(rows)
    empty = sum(1 for r in rows if not r.get("raw_memories"))
    status = "✅完整" if act >= expected[i] else f"⚠️残缺(差{expected[i]-act})"
    if act < expected[i]: bad.append(i)
    total_exp += expected[i]; total_act += act
    print(f"{i:>5} {expected[i]:>5} {act:>5} {empty:>6} {status}")

print("-"*45)
print(f"合计应有={total_exp} 实际={total_act} 差={total_exp-total_act}")
print(f"残缺/缺失的user: {bad if bad else '无,全部完整'}")
