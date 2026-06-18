# -*- coding: utf-8 -*-
"""实证：top_k=20 到底是"真检索(按问题排序选择)"还是"全给(库≤20条)"？
判据：同一 user 的不同问题，返回的 raw_memories id 集合是否不同。
- 若不同 => 检索在按问题排序/选择，是真检索
- 若每题都一样 => 库太小,top20=全给,检索没做筛选
对 Mem0/MemOS/Memobase medium 各测一个 user。"""
import json, os
from collections import Counter

FILES = {
    "Mem0":     r"D:\幻觉\data\mem0\medium\mem0_medium_qa.jsonl",
    "MemOS":    r"D:\幻觉\data\memos\medium\memos_medium_qa.jsonl",
    "Memobase": r"D:\幻觉\data\memobase\medium\memobase_medium_qa.jsonl",
}

def mem_id(m):
    if isinstance(m, dict):
        return m.get("id") or m.get("memory") or m.get("text") or str(m)[:50]
    return str(m)[:50]

for sysn, path in FILES.items():
    if not os.path.exists(path):
        print(f"{sysn}: 文件缺失"); continue
    rows=[json.loads(l) for l in open(path,encoding='utf-8') if l.strip()]
    # 取第一个 user
    first_user = rows[0].get('user_name') or rows[0].get('uuid')
    urows=[r for r in rows if (r.get('user_name') or r.get('uuid'))==first_user]
    # 该 user 全部记忆并集 + 每题返回数
    all_ids=set(); per_q_counts=[]; id_sets=[]
    for r in urows:
        rm=r.get('raw_memories') or []
        ids=set(mem_id(m) for m in rm)
        all_ids |= ids
        per_q_counts.append(len(ids))
        id_sets.append(ids)
    # 不同问题返回集合的差异度：随机取前5题两两比较
    import itertools
    diffs=[]
    sample=id_sets[:10]
    for a,b in itertools.combinations(sample,2):
        if a or b:
            jac=len(a&b)/max(len(a|b),1)
            diffs.append(jac)
    avg_jac=sum(diffs)/len(diffs) if diffs else 0
    print(f"=== {sysn} (user={first_user}, {len(urows)}题) ===")
    print(f"  该user记忆库并集大小(去重)= {len(all_ids)} 条")
    print(f"  每题平均返回= {round(sum(per_q_counts)/len(per_q_counts),1)} 条 (top_k)")
    print(f"  前10题两两Jaccard相似度均值= {round(avg_jac,3)} (越低=各题召回越不同=真检索; =1.0=每题全给同样的)")
    print()
