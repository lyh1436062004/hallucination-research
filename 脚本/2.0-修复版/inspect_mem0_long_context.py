import json

path = r'D:\幻觉\github\HaluMem\eval\results\memzero-long\memzero_eval_results.jsonl'

users = 0
total_q = 0
qtype_count = {}
sample_printed = 0

with open(path, encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        u = json.loads(line)
        users += 1
        for s in u.get('sessions', []):
            for q in (s.get('questions') or []):
                total_q += 1
                qt = q.get('question_type', 'UNKNOWN')
                qtype_count[qt] = qtype_count.get(qt, 0) + 1
                # 打印前 2 条样本的完整结构
                if sample_printed < 2:
                    print('=' * 60)
                    print('QUESTION:', q.get('question'))
                    print('QTYPE:', qt)
                    print('GOLD:', q.get('answer'))
                    print('SYSTEM_RESPONSE:', q.get('system_response'))
                    print('--- CONTEXT (type=%s) ---' % type(q.get('context')).__name__)
                    ctx = q.get('context')
                    if isinstance(ctx, str):
                        print('CONTEXT len:', len(ctx))
                        print(ctx[:1500])
                    else:
                        print(repr(ctx)[:1500])
                    print('--- EVIDENCE ---')
                    print(repr(q.get('evidence'))[:500])
                    sample_printed += 1

print('=' * 60)
print('USERS:', users)
print('TOTAL_Q:', total_q)
print('QTYPE_COUNT:', qtype_count)
