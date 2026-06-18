# -*- coding: utf-8 -*-
import json, glob, os
from pathlib import Path
v3 = Path(r'D:\幻觉\修正V3')

print("=== 所有 *adaptive*judged*.jsonl ===")
for f in sorted(v3.glob("*adaptive*judged*.jsonl")):
    n = sum(1 for l in f.read_text(encoding='utf-8').splitlines() if l.strip())
    print(f"  {f.name}: {n} 行")

print("\n=== 是否有 stage1 结果报告 / memos / memobase 自适应 ===")
for pat in ["*结果*", "*stage1*", "*memos_adaptive*", "*memobase_adaptive*"]:
    hits = list(v3.glob(pat))
    for h in hits:
        print(f"  {h.name}")

print("\n=== 各 adaptive_judged 的 C/H/O + 用到哪些后端/config ===")
def L(o,k):
    for key in (k,k.replace("_label","")):
        if key in o: return o[key]
    return None
for f in sorted(v3.glob("*adaptive*judged*.jsonl")):
    rows=[json.loads(l) for l in f.read_text(encoding='utf-8').splitlines() if l.strip()]
    n=len(rows)
    bC=bH=bO=aC=aH=aO=0
    cfgs=set(); fb=0
    keys0=set(rows[0].keys()) if rows else set()
    for o in rows:
        if L(o,"baseline_label")=="correct":bC+=1
        elif L(o,"baseline_label")=="hallucination":bH+=1
        elif L(o,"baseline_label")=="omission":bO+=1
        if L(o,"a2_label")=="correct":aC+=1
        elif L(o,"a2_label")=="hallucination":aH+=1
        elif L(o,"a2_label")=="omission":aO+=1
        na=int(o.get("n_allowed",0) or 0); nc=int(o.get("n_counter",0) or 0)
        if na==0 and nc==0: fb+=1
        # 找 config/min_score 痕迹
        for ck in ("min_score","applied_min_score","config_min_score","adaptive_min_score"):
            if ck in o: cfgs.add(f"{ck}={o[ck]}")
    print(f"\n  [{f.name}] n={n}")
    print(f"    baseline C/H/O = {bC}/{bH}/{bO}")
    print(f"    A2(adaptive) C/H/O = {aC}/{aH}/{aO}  (ΔC={aC-bC:+d} ΔH={aH-bH:+d})")
    print(f"    全阻断={fb} ({round(100*fb/n,1)}%)")
    print(f"    config痕迹: {cfgs if cfgs else '(judged里无min_score字段)'}")
    print(f"    字段: {sorted(keys0)}")
