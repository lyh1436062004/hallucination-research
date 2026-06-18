# -*- coding: utf-8 -*-
"""盘点：4系统×2数据集 baseline 复现矩阵的当前覆盖情况。
判断每份资产对应哪个数据集(Medium/Long)：用 user_name/uuid 比对两个数据集文件。"""
import json
from pathlib import Path

DATA = Path(r"D:\幻觉\github\HaluMem\data")
def load_uuids(fn):
    s=set(); names=set()
    p=DATA/fn
    if not p.exists(): return s,names
    for l in p.read_text(encoding="utf-8").splitlines():
        if l.strip():
            o=json.loads(l)
            s.add(o.get("uuid"))
            names.add(o.get("persona_info","")[:0])  # placeholder
    return s,names

med_uuids,_ = load_uuids("HaluMem-Medium.jsonl")
long_uuids,_ = load_uuids("HaluMem-Long.jsonl")
print(f"Medium uuids={len(med_uuids)}  Long uuids={len(long_uuids)}  overlap={len(med_uuids&long_uuids)}")

v3 = Path(r"D:\幻觉\修正V3\context_assets")
print("\n=== 各资产文件归属数据集判定 ===")
for f in sorted(v3.glob("*_assets.jsonl")):
    rows=[json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    n=len(rows)
    uu=set(o.get("uuid") for o in rows)
    in_med=len(uu & med_uuids); in_long=len(uu & long_uuids)
    n_users=len(uu)
    # baseline 非空率
    base_ne=sum(1 for o in rows if str(o.get("baseline_response","")).strip())
    print(f"  {f.name}: {n}行 | {n_users}个uuid | 命中Medium={in_med} Long={in_long} | baseline非空={base_ne}/{n}")

print("\n=== 4系统×2数据集 baseline 矩阵 (8格, 除Zep) ===")
print("  Mem0×Medium / Mem0×Long / MemOS×Medium / MemOS×Long")
print("  Supermemory×Medium / Supermemory×Long / Memobase×Medium / Memobase×Long")
