# -*- coding: utf-8 -*-
"""方案3 门控变体离线投影（零 API，重算已判标签）。
对每道题，按变体规则在 baseline_label / a2_label 之间选一个，重算 C/H/O。

变体：
  V0_base      : 全 baseline（无 A2）
  V0_a2full    : A2 全开（现状）
  G_MB         : A2 仅 Memory Boundary 生效，其余 baseline
  G_MB_insuff  : 路径3 = A2 在 MB 生效；其余题型若 A2 路由=insufficient_memory(检索没召回) 则 bypass 回 baseline，
                 否则用 A2（即 A2 只在"它确实有料处理"时介入非MB题）
  G_MB_MC_insuff: 在 G_MB_insuff 基础上额外允许 A2 在 MC 题生效（看 MC 是否还能挤出正收益）
"""
import json
from pathlib import Path

BASE = Path(r"D:\幻觉\脚本\2.0-修复版\outputs")
FILES = {
    "MemOS":       BASE / "multi_system_smoke/memos/smoke_memos_judged.jsonl",
    "Supermemory": BASE / "multi_system_smoke/supermemory/smoke_supermemory_judged.jsonl",
    "Memobase":    BASE / "multi_system_smoke/memobase/smoke_memobase_judged.jsonl",
    "Mem0xLong":   BASE / "mem0_long_a2/smoke_judged.jsonl",
}
GIVEUP = {"insufficient_memory","unknown_only"}

def load(p):
    out=[]
    for ln in Path(p).read_text(encoding="utf-8").splitlines():
        ln=ln.strip()
        if ln:
            try: out.append(json.loads(ln))
            except: pass
    return out

def L(o,k):
    for key in (k,k.replace("_label","")):
        if key in o: return o[key]
    return None

def route(o):
    return o.get("route") or o.get("answer_policy") or "<none>"

def qt(o): return o.get("question_type","")

def pick(o, variant):
    b=L(o,"baseline_label"); a=L(o,"a2_label"); t=qt(o); r=route(o)
    if variant=="V0_base": return b
    if variant=="V0_a2full": return a
    if variant=="G_MB":
        return a if t=="Memory Boundary" else b
    if variant=="G_MB_insuff":
        if t=="Memory Boundary": return a
        # 非MB：A2弃答(检索没料)就回退baseline，否则信任A2
        return b if r in GIVEUP else a
    if variant=="G_MB_MC_insuff":
        if t in ("Memory Boundary","Memory Conflict"): 
            return b if (t=="Memory Conflict" and r in GIVEUP) else a
        return b if r in GIVEUP else a
    raise ValueError(variant)

def cho(rows,variant):
    c=h=om=0
    for o in rows:
        l=pick(o,variant)
        if l=="correct":c+=1
        elif l=="hallucination":h+=1
        elif l=="omission":om+=1
    return c,h,om

VARIANTS=["V0_base","V0_a2full","G_MB","G_MB_insuff","G_MB_MC_insuff"]

agg={v:[0,0,0,0] for v in VARIANTS}  # c,h,o,n
for name,p in FILES.items():
    rows=load(p); n=len(rows)
    bc,bh,bo=cho(rows,"V0_base")
    print(f"\n================ {name} (n={n}) ================")
    for v in VARIANTS:
        c,h,om=cho(rows,v)
        dC=c-bc; dH=h-bh
        agg[v][0]+=c; agg[v][1]+=h; agg[v][2]+=om; agg[v][3]+=n
        tag = "  <-基准" if v=="V0_base" else f"   ΔC={dC:+d} ΔH={dH:+d}"
        print(f"  {v:16s}: C/H/O={c}/{h}/{om} ({round(100*c/n)}%/{round(100*h/n)}%/{round(100*om/n)}%){tag}")

print("\n================ 四后端合计 ================")
bc,bh,bo,bn=agg["V0_base"]
for v in VARIANTS:
    c,h,om,n=agg[v]
    dC=c-bc; dH=h-bh
    tag="  <-基准" if v=="V0_base" else f"   ΔC={dC:+d} ΔH={dH:+d}"
    print(f"  {v:16s}: C/H/O={c}/{h}/{om} ({round(100*c/n)}%/{round(100*h/n)}%/{round(100*om/n)}%){tag}")
