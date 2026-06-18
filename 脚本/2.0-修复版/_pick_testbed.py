# -*- coding: utf-8 -*-
"""挑 3 路离线对照的试验台：看 Mem0/MemOS medium 在 MC+DU 子集的 baseline C/H/O + 子集规模 + raw完整性。"""
import json
from collections import Counter

FILES = {
    "Mem0":  r"D:\幻觉\data\mem0\medium\mem0_medium_qa.jsonl",
    "MemOS": r"D:\幻觉\data\memos\medium\memos_medium_qa.jsonl",
}
TARGET = {"Memory Conflict", "Dynamic Update"}

for sysn, path in FILES.items():
    rows=[json.loads(l) for l in open(path,encoding='utf-8') if l.strip()]
    print(f"=== {sysn} medium ===")
    for qt in ["Memory Conflict","Dynamic Update"]:
        sub=[r for r in rows if r.get('question_type')==qt]
        n=len(sub)
        bc=Counter(r.get('baseline_label','') for r in sub)
        raw=sum(1 for r in sub if r.get('raw_memories'))
        if n:
            print(f"  {qt}: n={n} | baseline C/H/O={bc['correct']}/{bc['hallucination']}/{bc['omission']} "
                  f"({round(100*bc['correct']/n)}/{round(100*bc['hallucination']/n)}/{round(100*bc['omission']/n)}%) | raw非空={raw}/{n}")
    # 合计 MC+DU
    sub=[r for r in rows if r.get('question_type') in TARGET]
    n=len(sub); bc=Counter(r.get('baseline_label','') for r in sub)
    raw=sum(1 for r in sub if r.get('raw_memories'))
    print(f"  MC+DU合计: n={n} | C/H/O={bc['correct']}/{bc['hallucination']}/{bc['omission']} | raw非空={raw}/{n}")
    print()
