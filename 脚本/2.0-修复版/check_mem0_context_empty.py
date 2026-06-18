import json

path = r'D:\幻觉\github\HaluMem\eval\results\memzero-long\memzero_eval_results.jsonl'

total = 0
empty_ctx = 0
empty_by_user = {}
empty_by_qtype = {}
qtype_total = {}

def is_empty_context(ctx):
    if not isinstance(ctx, str):
        return True
    # context 形如 "Memories for user X:\n\n    []" 或含实际记忆
    # 判定：去掉模板头后是否只剩 [] 或空
    body = ctx.split(':', 1)[-1].strip()
    return body in ('[]', '', '[ ]') or body.replace('\n', '').replace(' ', '') == '[]'

with open(path, encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        u = json.loads(line)
        uname = u.get('user_name', u.get('uuid', '?'))
        u_total = 0
        u_empty = 0
        for s in u.get('sessions', []):
            for q in (s.get('questions') or []):
                total += 1
                u_total += 1
                qt = q.get('question_type', 'UNKNOWN')
                qtype_total[qt] = qtype_total.get(qt, 0) + 1
                if is_empty_context(q.get('context')):
                    empty_ctx += 1
                    u_empty += 1
                    empty_by_qtype[qt] = empty_by_qtype.get(qt, 0) + 1
        empty_by_user[uname] = (u_empty, u_total)

print('TOTAL_Q:', total)
print('EMPTY_CONTEXT:', empty_ctx, '(%.1f%%)' % (100*empty_ctx/total))
print()
print('=== 每个 user 的空 context 比例 ===')
for uname, (e, t) in empty_by_user.items():
    flag = '  <-- 几乎全空' if t > 0 and e/t > 0.8 else ''
    print(f'{uname}: {e}/{t} ({100*e/t:.0f}%){flag}')
print()
print('=== 每类问题的空 context 数 ===')
for qt in qtype_total:
    e = empty_by_qtype.get(qt, 0)
    t = qtype_total[qt]
    print(f'{qt}: {e}/{t} ({100*e/t:.0f}%)')
