# -*- coding: utf-8 -*-
"""门控情景离线重算：A2 只在部分 question_type 生效时的投影 C/H/O。
纯读已判 judged 文件，按 qtype 选择 baseline_label 或 a2_label 重新汇总。零 API。"""
import json
from pathlib import Path

BASE = Path(r"D:\幻觉\脚本\2.0-修复版\outputs")
FILES = {
    "MemOS":       BASE / "multi_system_smoke/memos/smoke_memos_judged.jsonl",
    "Supermemory": BASE / "multi_system_smoke/supermemory/smoke_supermemory_judged.jsonl",
    "Memobase":    BASE / "multi_system_smoke/memobase/smoke_memobase_judged.jsonl",
    "Mem0xLong":   BASE / "mem0_long_a2/smoke_judged.jsonl",
}

REASONING = {"Generalization & Application", "Multi-hop Inference"}
A2_HOME   = {"Memory Boundary", "Memory Conflict"}

def load(p):
    out=[]
    for ln in Path(p).read_text(encoding="utf-8").splitlines():
        ln=ln.strip()
        if not ln: continue
        try: out.append(json.loads(ln))
        except: pass
    return out

def lab(o,k):
    for key in (k, k.replace("_label","")):
        if key in o: return o[key]
    return None

def qt(o):
    return o.get("question_type","")

def cho(rows, picker):
    c=h=om=0
    for o in rows:
        l=picker(o)
        if l=="correct":c+=1
        elif l=="hallucination":h+=1
        elif l=="omission":om+=1
    return c,h,om

def fmt(n,c,h,om):
    return f"C/H/O = {c}/{h}/{om}  ({round(100*c/n)}%/{round(100*h/n)}%/{round(100*om/n)}%)"

# 各情景 picker
def p_base(o): return lab(o,"baseline_label")
def p_a2(o):   return lab(o,"a2_label")
def p_bypass_reasoning(o):   # A2 off 仅在推理题
    return p_base(o) if qt(o) in REASONING else p_a2(o)
def p_only_home(o):          # A2 仅在 MB+MC
    return p_a2(o) if qt(o) in A2_HOME else p_base(o)
def p_only_mb(o):            # A2 仅在 MB
    return p_a2(o) if qt(o)=="Memory Boundary" else p_base(o)

scenarios = [
    ("S0 baseline(无A2)", p_base),
    ("S0' A2 全开(现状)", p_a2),
    ("S1 A2开,推理题bypass", p_bypass_reasoning),
    ("S2 A2仅MB+MC", p_only_home),
    ("S3 A2仅MB", p_only_mb),
]

for name,p in FILES.items():
    rows=load(p); n=len(rows)
    print(f"\n================ {name} (n={n}) ================")
    base_c,base_h,base_o = cho(rows,p_base)
    for sname,pick in scenarios:
        c,h,om=cho(rows,pick)
        dC=c-base_c; dH=h-base_h
        tag=""
        if sname.startswith("S0 base"): tag="  <- 基准"
        else: tag=f"   ΔC={dC:+d} ΔH={dH:+d} (vs baseline)"
        print(f"  {sname:22s}: {fmt(n,c,h,om)}{tag}")
