# -*- coding: utf-8 -*-
"""最终盘点：所有可用 baseline 数据的位置、行数、C/H/O、user数、raw完整性。"""
import os, json
from collections import Counter

FILES = {
    ("MemOS","medium"):     r"D:\幻觉\outputs\baseline_full\memos_medium\memos_medium_qa.jsonl",
    ("MemOS","long"):       r"D:\幻觉\outputs\baseline_full\memos_long\memos_long_qa.jsonl",
    ("Memobase","medium"):  r"D:\幻觉\outputs\baseline_full\memobase_medium\memobase_medium_qa.jsonl",
    ("Memobase","long"):    r"D:\幻觉\outputs\baseline_full\memobase_long\memobase_long_qa.jsonl",
    ("Mem0","medium"):      r"D:\幻觉\outputs\baseline_sharded_v2\mem0_medium\merged\mem0_medium_qa_merged.jsonl",
    ("Mem0","long"):        r"D:\幻觉\outputs\baseline_full\mem0_long\mem0_long_qa.jsonl",
    ("Supermemory","medium"): r"D:\幻觉\outputs\baseline_sharded_v2_medium_only\supermemory\merged\supermemory_medium_qa_merged.jsonl",
}

print(f"{'系统':12} {'数据集':7} {'行数':>6} {'users':>6} {'C/H/O':>20} {'rawOK':>7} {'search非空率'}")
print("-"*95)
for (sysn,ds), path in FILES.items():
    if not os.path.exists(path):
        print(f"{sysn:12} {ds:7} {'缺失':>6}  {path}")
        continue
    rows=[json.loads(l) for l in open(path,encoding='utf-8') if l.strip()]
    n=len(rows)
    bc=Counter(r.get('baseline_label','') for r in rows)
    users=len(set(r.get('user_name','') or r.get('uuid','') for r in rows))
    raw=sum(1 for r in rows if r.get('raw_memories'))
    # search非空：raw_memories非空
    searchne=sum(1 for r in rows if r.get('raw_memories'))
    cho=f"{bc['correct']}/{bc['hallucination']}/{bc['omission']}"
    rate=f"{round(100*raw/n)}%" if n else "-"
    print(f"{sysn:12} {ds:7} {n:>6} {users:>6} {cho:>20} {raw:>7} {rate:>10}")
