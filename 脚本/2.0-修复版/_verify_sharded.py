# -*- coding: utf-8 -*-
"""核验 baseline_sharded_v2 的分片+合并产物：merged 文件行数/C/H/O/user数/raw完整性。"""
import json, os
from collections import Counter

MERGED = [
    ("Mem0", "medium", r"D:\幻觉\outputs\baseline_sharded_v2\mem0_medium\merged\mem0_medium_qa_merged.jsonl"),
    ("Supermemory", "medium (v2)", r"D:\幻觉\outputs\baseline_sharded_v2\supermemory\merged\supermemory_medium_qa_merged.jsonl"),
    ("Supermemory", "medium (medium_only)", r"D:\幻觉\outputs\baseline_sharded_v2_medium_only\supermemory\merged\supermemory_medium_qa_merged.jsonl"),
    ("Supermemory", "long (capacity_test)", r"D:\幻觉\outputs\supermemory_long_user0_key_capacity_test\merged\supermemory_long_qa_merged.jsonl"),
]
print(f"{'系统':12} {'数据集':24} {'行数':>6} {'C/H/O':>18} {'users':>6} {'rawOK':>7}")
print("-"*90)
for sysname, ds, path in MERGED:
    if not os.path.exists(path):
        print(f"{sysname:12} {ds:24} 文件不存在"); continue
    rows=[json.loads(l) for l in open(path,encoding='utf-8') if l.strip()]
    n=len(rows)
    if n==0:
        print(f"{sysname:12} {ds:24} {n:>6}  (空文件)"); continue
    bc=Counter(r.get('baseline_label','') for r in rows)
    cho=f"{bc['correct']}/{bc['hallucination']}/{bc['omission']}"
    users=len(set(r.get('user_name','') or r.get('uuid','') for r in rows))
    rawok=sum(1 for r in rows if r.get('raw_memories'))
    print(f"{sysname:12} {ds:24} {n:>6} {cho:>18} {users:>6} {rawok:>7}")
