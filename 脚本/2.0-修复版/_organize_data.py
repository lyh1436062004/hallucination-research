# -*- coding: utf-8 -*-
"""把 7 份 baseline 数据归集到 D:\幻觉\data\<system>\<dataset>\，各带 meta.json。"""
import os, json, shutil
from collections import Counter

DEST_ROOT = r"D:\幻觉\data"
SRC = {
    ("mem0","medium"):       r"D:\幻觉\outputs\baseline_sharded_v2\mem0_medium\merged\mem0_medium_qa_merged.jsonl",
    ("mem0","long"):         r"D:\幻觉\outputs\baseline_full\mem0_long\mem0_long_qa.jsonl",
    ("memos","medium"):      r"D:\幻觉\outputs\baseline_full\memos_medium\memos_medium_qa.jsonl",
    ("memos","long"):        r"D:\幻觉\outputs\baseline_full\memos_long\memos_long_qa.jsonl",
    ("memobase","medium"):   r"D:\幻觉\outputs\baseline_full\memobase_medium\memobase_medium_qa.jsonl",
    ("memobase","long"):     r"D:\幻觉\outputs\baseline_full\memobase_long\memobase_long_qa.jsonl",
    ("supermemory","medium"):r"D:\幻觉\outputs\baseline_sharded_v2_medium_only\supermemory\merged\supermemory_medium_qa_merged.jsonl",
}
# 来源备注
NOTE = {
    ("mem0","medium"):"一user一key分片(20key)合并; raw完整",
    ("mem0","long"):"历史预跑文件(memzero-long)经gold_only统一重判(第十九次); raw从context字符串解析",
    ("memos","medium"):"集中跑, MEMOS_KEY云端; 完整",
    ("memos","long"):"集中跑; 完整",
    ("memobase","medium"):"本地Docker部署; 完整; 500token窗口",
    ("memobase","long"):"本地Docker; 完整",
    ("supermemory","medium"):"一user一key分片(20key)合并; ★threshold=0.7导致86%空召回,search非空仅14%,数据质量存疑待重搜★",
}

for (sysn,ds), path in SRC.items():
    dest_dir = os.path.join(DEST_ROOT, sysn, ds)
    os.makedirs(dest_dir, exist_ok=True)
    if not os.path.exists(path):
        print(f"[SKIP] {sysn}/{ds} 源不存在")
        continue
    dest_file = os.path.join(dest_dir, f"{sysn}_{ds}_qa.jsonl")
    shutil.copy2(path, dest_file)
    rows=[json.loads(l) for l in open(path,encoding='utf-8') if l.strip()]
    n=len(rows); bc=Counter(r.get('baseline_label','') for r in rows)
    users=len(set(r.get('user_name','') or r.get('uuid','') for r in rows))
    raw=sum(1 for r in rows if r.get('raw_memories'))
    meta={"system":sysn,"dataset":ds,"n_questions":n,"n_users":users,
          "baseline_CHO":{"correct":bc['correct'],"hallucination":bc['hallucination'],"omission":bc['omission']},
          "raw_memories_nonempty":raw,"raw_nonempty_rate":round(100*raw/n,1) if n else 0,
          "judge":"gold_only","model":"deepseek-chat","temperature":0,
          "source_path":path,"note":NOTE.get((sysn,ds),"")}
    json.dump(meta, open(os.path.join(dest_dir,"meta.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"[OK] {sysn}/{ds}: {n}题 -> {dest_file}")

print("\n归集完成。目录结构:")
for sysn in sorted(set(k[0] for k in SRC)):
    print(f"  {sysn}/")
    for ds in ("medium","long"):
        d=os.path.join(DEST_ROOT,sysn,ds)
        if os.path.exists(d):
            print(f"    {ds}/ : {os.listdir(d)}")
