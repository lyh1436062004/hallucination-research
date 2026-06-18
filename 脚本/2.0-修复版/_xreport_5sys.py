# -*- coding: utf-8 -*-
"""指挥官轻量核验：五系统 smoke judged 统一口径统计。只读不写库。"""
import json
from pathlib import Path

BASE = Path(r"D:\幻觉\脚本\2.0-修复版\outputs")
FILES = {
    "MemOS":       BASE / "multi_system_smoke/memos/smoke_memos_judged.jsonl",
    "Supermemory": BASE / "multi_system_smoke/supermemory/smoke_supermemory_judged.jsonl",
    "Memobase":    BASE / "multi_system_smoke/memobase/smoke_memobase_judged.jsonl",
    "Zep":         BASE / "multi_system_smoke/zep/smoke_zep_judged.jsonl",
    "Mem0xLong":   BASE / "mem0_long_a2/smoke_judged.jsonl",
}

def load(p):
    rows = []
    for line in Path(p).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
    return rows

def lab(o, k):
    # 兼容不同字段命名
    for key in (k, k.replace("_label", "")):
        if key in o:
            return o[key]
    return None

def geti(o, *keys):
    for k in keys:
        if k in o and o[k] is not None:
            try:
                return int(o[k])
            except Exception:
                return 0
    return 0

print("system | n | base C/H/O | A2 C/H/O | fullblock% | rawvoid | ts% | avg_raw | routes")
for name, p in FILES.items():
    if not Path(p).exists():
        print(f"{name}: NO FILE {p}")
        continue
    rows = load(p)
    n = len(rows)
    bC=bH=bO=aC=aH=aO=0
    fb=0; rawvoid=0; ts=0; rawsum=0
    routes={}
    keyset=set()
    for o in rows:
        keyset.update(o.keys())
        bl=lab(o,"baseline_label"); al=lab(o,"a2_label")
        if bl=="correct":bC+=1
        elif bl=="hallucination":bH+=1
        elif bl=="omission":bO+=1
        if al=="correct":aC+=1
        elif al=="hallucination":aH+=1
        elif al=="omission":aO+=1
        na=geti(o,"n_allowed"); nc=geti(o,"n_counter"); nr=geti(o,"n_raw_mems")
        rawsum+=nr
        if na==0 and nc==0:
            fb+=1
            if nr>0: rawvoid+=1
        if o.get("ctx_has_timestamp"): ts+=1
        r=o.get("route") or o.get("answer_policy") or "<none>"
        routes[r]=routes.get(r,0)+1
    def pc(x): return f"{round(100*x/n)}%" if n else "0%"
    rstr=", ".join(f"{k}={v}" for k,v in sorted(routes.items(), key=lambda kv:-kv[1]))
    print(f"\n=== {name} (n={n}) ===")
    print(f"  baseline C/H/O = {bC}/{bH}/{bO}  ({pc(bC)}/{pc(bH)}/{pc(bO)})")
    print(f"  A2       C/H/O = {aC}/{aH}/{aO}  ({pc(aC)}/{pc(aH)}/{pc(aO)})")
    print(f"  full_block = {fb} ({round(100*fb/n,1) if n else 0}%)  raw非空被清空={rawvoid}")
    print(f"  ctx_has_timestamp = {ts}/{n} ({pc(ts)})   avg_raw_mems={round(rawsum/n,2) if n else 0}")
    print(f"  routes: {rstr}")
    if name=="Zep":
        print(f"  [Zep keys] {sorted(keyset)}")
