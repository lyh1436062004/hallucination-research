import os

import psycopg2
from dotenv import load_dotenv
from memobase import MemoBaseClient


load_dotenv(r"D:\幻觉\github\HaluMem\eval\.env")

url = os.getenv("MEMOBASE_PROJECT_URL")
token = os.getenv("MEMOBASE_PROJECT_TOKEN")
print("URL:", url, "| TOKEN set:", bool(token and token.strip() and token.strip() != "secret"))

try:
    client = MemoBaseClient(project_url=url, api_key=token)
    ok = client.ping()
    print("MEMOBASE_CLIENT_PING:", ok)
except Exception as e:
    print("MEMOBASE_CLIENT_ERROR:", repr(e)[:300])

try:
    conn = psycopg2.connect(
        host=os.getenv("MEMOBASE_DB_HOST"),
        port=os.getenv("MEMOBASE_DB_PORT"),
        user=os.getenv("MEMOBASE_DB_USER"),
        password=os.getenv("MEMOBASE_DB_PASSWORD"),
        dbname=os.getenv("MEMOBASE_DB_NAME"),
        connect_timeout=10,
    )
    print("PG_CONNECT: OK")
    conn.close()
except Exception as e:
    print("PG_CONNECT_ERROR:", repr(e)[:300])
