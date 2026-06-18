import json
from collections import Counter

path = r'D:\幻觉\脚本\2.0-修复版\outputs\mem0_long_a2\smoke_judged.jsonl'
rows = []
with open(path, encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if line:
            rows.append(json.loads(line))

print('TOTAL:', len(rows))

# 配对流转
flow = Counter()
for r in rows:
    flow[(r['baseline_label'], r['a2_label'])] += 1

print('\n=== 配对流转 (baseline -> a2) ===')
for (b, a), n in sorted(flow.items(), key=lambda x: -x[1]):
    mark = ''
    if b == 'correct' and a != 'correct':
        mark = '  <-- A2 打坏'
    print(f'{b:14s} -> {a:14s}: {n}{mark}')

# A2 把 correct 搞坏的题，诊断它们的 policy/branch/context 状态
broken = [r for r in rows if r['baseline_label'] == 'correct' and r['a2_label'] != 'correct']
print(f'\n=== A2 打坏的题: {len(broken)} 条 ===')
print('answer_policy 分布:', Counter(r['answer_policy'] for r in broken))
print('branch 分布:', Counter(r['branch'] for r in broken))
print('n_allowed=0 (A2全阻断) 的比例:', sum(1 for r in broken if r['n_allowed']==0), '/', len(broken))
print('ctx_has_timestamp 分布:', Counter(r.get('ctx_has_timestamp') for r in broken))
print('question_type 分布:', Counter(r['question_type'] for r in broken))

# 关键：A2 走 insufficient/unknown 但 baseline 答对的 —— A2 过度阻断的铁证
overblock = [r for r in broken if r['n_allowed']==0 and r['n_counter']==0]
print(f'\n=== A2 全阻断(n_allowed=0,n_counter=0)却被baseline答对: {len(overblock)} 条 ===')
for r in overblock[:8]:
    print(f"  [{r['question_type']}] policy={r['answer_policy']} n_raw={r['n_raw_mems']} n_blocked={r['n_blocked']}")
    print(f"    Q: {r['question'][:75]}")
    print(f"    gold: {str(r['gold_answer'])[:60]}")
    print(f"    base: {str(r['baseline_response'])[:60]}")
    print(f"    a2:   {str(r['a2_response'])[:60]}")

# n_allowed=0 整体统计（不只 broken）
all_block = sum(1 for r in rows if r['n_allowed']==0 and r['n_counter']==0)
print(f'\n=== 全样本里 A2 全阻断(n_allowed=0,n_counter=0) 的比例: {all_block}/{len(rows)} ({100*all_block/len(rows):.0f}%) ===')
# 这些全阻断题里，有多少 raw context 其实非空（即A2把有记忆的题也清空了）
block_but_hadmem = sum(1 for r in rows if r['n_allowed']==0 and r['n_counter']==0 and r['n_raw_mems']>0)
print(f'其中 raw 记忆非空(A2主动清空)的: {block_but_hadmem}')
