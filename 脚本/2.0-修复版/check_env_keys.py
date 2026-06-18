from dotenv import dotenv_values
env = dotenv_values(r'D:\幻觉\github\HaluMem\eval\.env')
placeholders = {'xxx', 'Token mpg-xxxxx', 'secret', 'user_name', 'password', 'database_name', ''}
keys = ['MEM0_API_KEY','ZEP_API_KEY','MEMOS_KEY','SUPERMEMORY_API_KEY','MEMOBASE_PROJECT_TOKEN','OPENAI_API_KEY','OPENAI_BASE_URL']
for k in keys:
    v = env.get(k, '').strip().strip('"')
    status = 'PLACEHOLDER' if (not v or v in placeholders) else f'REAL(len={len(v)})'
    print(f'{k}: {status}')
