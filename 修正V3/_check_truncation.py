# -*- coding: utf-8 -*-
"""检查 raw_context_str 的 400 字符截断对 MC 分层诊断的影响。
对每个系统的 MC 题：统计 raw_context_str 恰好=400(被截断) 的比例。
截断严重 => 我之前"答案不在ctx"的归因不可信。零 API。"""
import json
from pathlib import Path
BASE = Path(r"D:\幻觉\脚本\2.0-修复版\outputs")
FILES = {
    "MemOS":       BASE / "multi_system_smoke/memos/smoke_memos_judged.jsonl",
    "Supermemory": BASE / "multi_system_smoke/supermemory/smoke_supermemory_judged.jsonl",
    "Memobase":    BASE / "multi_system_smoke/memobase/smoke_memobase_judged.jsonl",
    "Mem0xLong":   BASE / "mem0_long_a2/smoke_judged.jsonl",
}
def load(p):
    out=[]
    for ln in Path(p).read_text(encoding="utf-8").splitlines():
        ln=ln.strip()
        if ln:
            try: out.append(json.loads(ln))
            except: pass
    return out
print("system | MC题 | ctx长度=400(截断)比例 | 平均ctx长度 | 截断是否影响MC归因")
for name,p in FILES.items():
    rows=[o for o in load(p) if o.get("question_type")=="Memory Conflict"]
    n=len(rows)
    if n==0: 
        print(f"{name}: 无MC"); continue
    lens=[len((o.get("raw_context_str") or "")) for o in rows]
    trunc=sum(1 for L in lens if L>=400)
    avg=sum(lens)/n
    verdict = "严重影响,归因不可信" if trunc/n>0.5 else ("部分影响" if trunc/n>0.1 else "不影响,归因可信")
    print(f"{name}: MC={n} | 截断比例={round(100*trunc/n)}% | 平均长度={round(avg)} | {verdict}")
