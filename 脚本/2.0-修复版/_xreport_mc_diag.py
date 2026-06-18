# -*- coding: utf-8 -*-
"""Memory Conflict 专项分层诊断：MC 崩在准入层 / 检索层 / 回答层？
纯读已判 judged 文件。零 API。
判别逻辑：
- 检索层失败：raw_context 里根本没有 gold 答案 token（答案没召回，A2 无能为力）
- 准入层失败：context 有答案 token，但 A2 把题改判成 omission（route=insufficient_memory/unknown_only 或 n_allowed=0）
- 回答层失败：context 有答案、A2 也 allowed 了（route=answer/normal_qa），但仍答错/弃答
"""
import json, re
from pathlib import Path

BASE = Path(r"D:\幻觉\脚本\2.0-修复版\outputs")
FILES = {
    "MemOS":       BASE / "multi_system_smoke/memos/smoke_memos_judged.jsonl",
    "Supermemory": BASE / "multi_system_smoke/supermemory/smoke_supermemory_judged.jsonl",
    "Memobase":    BASE / "multi_system_smoke/memobase/smoke_memobase_judged.jsonl",
    "Mem0xLong":   BASE / "mem0_long_a2/smoke_judged.jsonl",
}
STOP = set("the a an is are was were do does did has have had of to for in on at with and or "
           "what who when where why how which did you your his her their is it that this".split())

def load(p):
    out=[]
    for ln in Path(p).read_text(encoding="utf-8").splitlines():
        ln=ln.strip()
        if ln:
            try: out.append(json.loads(ln))
            except: pass
    return out

def lab(o,k):
    for key in (k,k.replace("_label","")):
        if key in o: return o[key]
    return None

def toks(s):
    return {t for t in re.findall(r"[a-z0-9]+",(s or "").lower()) if t not in STOP and len(t)>=2}

def answer_in_ctx(gold, ctx):
    gt=toks(gold)
    if not gt: return None  # 无法判断
    ct=toks(ctx)
    cov=len(gt & ct)/len(gt)
    return cov

def route_of(o):
    return o.get("route") or o.get("answer_policy") or "<none>"

# route 归一化：A2 是否"放行了内容"（answer/normal_qa/answer_with_correction）vs"弃答"（insufficient/unknown）
ANSWER_ROUTES = {"answer","normal_qa","answer_with_correction","conflict_correction"}
GIVEUP_ROUTES = {"insufficient_memory","unknown_only"}

for name,p in FILES.items():
    rows=[o for o in load(p) if (o.get("question_type")=="Memory Conflict")]
    n=len(rows)
    if n==0:
        print(f"\n=== {name}: 无 Memory Conflict 题 ===")
        continue
    bC=bH=bO=aC=aH=aO=0
    broke=[]  # baseline对 -> A2非对
    for o in rows:
        bl=lab(o,"baseline_label"); al=lab(o,"a2_label")
        if bl=="correct":bC+=1
        elif bl=="hallucination":bH+=1
        elif bl=="omission":bO+=1
        if al=="correct":aC+=1
        elif al=="hallucination":aH+=1
        elif al=="omission":aO+=1
        if bl=="correct" and al!="correct":
            broke.append(o)
    print(f"\n================ {name}  MC题 n={n} ================")
    print(f"  baseline C/H/O = {bC}/{bH}/{bO}")
    print(f"  A2       C/H/O = {aC}/{aH}/{aO}")
    print(f"  被A2打坏(base correct->A2非correct) = {len(broke)}")
    # 对被打坏的题做分层归因
    layer={"检索层(ctx无答案)":0,"准入层(ctx有答案但弃答/全阻断)":0,"回答层(放行了仍错/弃)":0,"无法判断(gold空)":0}
    ctx_cov_samples=[]
    for o in broke:
        cov=answer_in_ctx(o.get("gold_answer",""), o.get("raw_context_str",""))
        rt=route_of(o); na=int(o.get("n_allowed",0) or 0); nc=int(o.get("n_counter",0) or 0)
        if cov is None:
            layer["无法判断(gold空)"]+=1; continue
        ctx_cov_samples.append(cov)
        ans_present = cov>=0.5
        gave_up = (rt in GIVEUP_ROUTES) or (na==0 and nc==0)
        if not ans_present:
            layer["检索层(ctx无答案)"]+=1
        elif gave_up:
            layer["准入层(ctx有答案但弃答/全阻断)"]+=1
        else:
            layer["回答层(放行了仍错/弃)"]+=1
    print("  --- 被打坏题的分层归因（ctx截断400字符，仅供方向参考）---")
    for k,v in layer.items():
        print(f"     {k}: {v}")
    if ctx_cov_samples:
        avg=sum(ctx_cov_samples)/len(ctx_cov_samples)
        hi=sum(1 for c in ctx_cov_samples if c>=0.5)
        print(f"     被打坏题 gold-token 平均ctx覆盖={avg:.2f}  覆盖≥0.5的题={hi}/{len(ctx_cov_samples)}")
