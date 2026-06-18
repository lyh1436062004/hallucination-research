# -*- coding: utf-8 -*-
"""全面盘点所有 baseline QA 产物：行数 + C/H/O + raw_memories完整性 + 覆盖user数。"""
import json, os
from collections import Counter
from pathlib import Path

CANDIDATES = [
    ("MemOS", "medium", r"D:\幻觉\outputs\baseline_full\memos_medium\memos_medium_qa.jsonl"),
    ("MemOS", "long",   r"D:\幻觉\outputs\baseline_full\memos_long\memos_long_qa.jsonl"),
    ("Memobase", "medium", r"D:\幻觉\outputs\baseline_full\memobase_medium\memobase_medium_qa.jsonl"),
    ("Memobase", "long",   r"D:\幻觉\outputs\baseline_full\memobase_long\memobase_long_qa.jsonl"),
    ("Mem0", "medium", r"D:\幻觉\outputs\baseline_full\mem0_medium\mem0_medium_qa.jsonl"),
    ("Mem0", "long",   r"D:\幻觉\outputs\baseline_full\mem0_long\mem0_long_qa.jsonl"),
    ("Mem0-hist", "long", r"D:\幻觉\github\HaluMem\eval\results\memzero-long\memzero_eval_results.jsonl"),
    ("Supermemory", "medium", r"D:\幻觉\脚本\2.0-修复版\outputs\baseline_full\supermemory_medium\supermemory_medium_qa.jsonl"),
]

print(f"{'系统':12} {'数据集':7} {'行数':>6} {'baseline C/H/O':>20} {'rawOK':>7} {'users':>6}  文件")
print("-"*100)
for sysname, ds, path in CANDIDATES:
    if not os.path.exists(path):
        print(f"{sysname:12} {ds:7} {'缺失':>6}  ----  文件不存在: {path}")
        continue
    # mem0-hist 是嵌套结构，特殊处理
    if sysname == "Mem0-hist":
        rows=[json.loads(l) for l in open(path,encoding='utf-8') if l.strip()]
        tot=sum(len(s.get('questions',[])) for u in rows for s in u['sessions'])
        print(f"{sysname:12} {ds:7} {tot:>6} {'(嵌套,需展开判)':>20} {'-':>7} {len(rows):>6}  {path}")
        continue
    rows=[json.loads(l) for l in open(path,encoding='utf-8') if l.strip()]
    n=len(rows)
    bc=Counter(r.get('baseline_label','') for r in rows)
    cho=f"{bc['correct']}/{bc['hallucination']}/{bc['omission']}"
    rawok=sum(1 for r in rows if r.get('raw_memories'))
    users=len(set(r.get('user_name','') for r in rows))
    print(f"{sysname:12} {ds:7} {n:>6} {cho:>20} {rawok:>7} {users:>6}  {os.path.basename(path)}")
