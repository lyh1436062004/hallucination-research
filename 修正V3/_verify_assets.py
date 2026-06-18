# -*- coding: utf-8 -*-
import json
from pathlib import Path
v3 = Path(r'D:\幻觉\修正V3\context_assets')
for b in ['mem0', 'memos', 'supermemory', 'memobase']:
    m = v3 / f'{b}_assets_meta.json'
    if not m.exists():
        print(f'{b}: NO META'); continue
    d = json.loads(m.read_text(encoding='utf-8'))
    print(f'{b}: scope={d.get("scope")} dataset={d.get("dataset")} n_assets={d.get("n_assets")} status={d.get("status")} limit={d.get("limit")}')

print('\n--- 抽查 raw_memories 结构化/截断 (memos, supermemory) ---')
for b in ['memos', 'supermemory']:
    f = v3 / f'{b}_assets.jsonl'
    if not f.exists():
        print(f'{b}: no jsonl'); continue
    # 找一条 raw_memories 非空的
    sample = None
    with f.open(encoding='utf-8') as fh:
        for line in fh:
            if not line.strip(): continue
            r = json.loads(line)
            rm = r.get('raw_memories')
            if isinstance(rm, list) and len(rm) > 0:
                sample = r; break
    if sample is None:
        print(f'{b}: 全部 raw_memories 为空?')
        continue
    rm = sample['raw_memories']
    cs = sample.get('context_str_full') or ''
    print(f'{b}: 样本 q="{sample["question"][:40]}" | raw_mems={len(rm)}条 type={type(rm[0]).__name__} | ctx_len={len(cs)} 截断={len(cs)==400}')
    print(f'     first raw_mem: {str(rm[0])[:160]}')
