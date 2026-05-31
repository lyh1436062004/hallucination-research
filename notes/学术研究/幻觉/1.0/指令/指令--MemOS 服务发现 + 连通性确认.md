这里的“第一步”指的是：

> **找到本地 MemOS 服务到底怎么启动；如果找不到，就确认只能走在线 MemOS endpoint。**

这一步不是跑 A2，不是跑 HaluMem 全量，而是做 **MemOS 服务发现 + 连通性确认**。

---

# 给执行者的具体命令

## 目标

确认以下问题：

```text
1. HaluMem repo 里有没有本地 MemOS 服务启动脚本？
2. 如果有，启动命令是什么？
3. 服务启动后，127.0.0.1:8001 或其他端口是否可用？
4. 如果本地服务不存在或无法启动，.env 里是否有可用的在线 MEMOS_URL / MEMOS_ONLINE_URL / MEMOS_KEY？
5. 能否完成最小 /product/add 和 /product/search 闭环？
```

最终输出：

```text
D:\幻觉\outputs\a2_memos_connectivity_report.md
```

---

# 第 1 步：进入 HaluMem repo

```powershell
cd D:\幻觉\github\HaluMem
```

先确认目录结构：

```powershell
Get-ChildItem
Get-ChildItem .\eval
```

---

# 第 2 步：搜索 MemOS 相关入口

优先用 `ripgrep`。如果没有 `rg`，用 PowerShell 的 `Select-String`。

## 2.1 搜索 API 路径

```powershell
rg "product/add|product/search|openmem|MEMOS_URL|MEMOS_ONLINE_URL|MEMOS_KEY" .
```

如果没有 `rg`：

```powershell
Get-ChildItem -Recurse -File | Select-String -Pattern "product/add","product/search","openmem","MEMOS_URL","MEMOS_ONLINE_URL","MEMOS_KEY"
```

目标是找到这些东西在哪些文件里出现：

```text
/product/add
/product/search
MEMOS_URL
MEMOS_ONLINE_URL
MEMOS_KEY
```

---

## 2.2 搜索服务启动入口

```powershell
rg "uvicorn|FastAPI|flask|app.run|serve|8001|8002" .
```

如果没有 `rg`：

```powershell
Get-ChildItem -Recurse -File | Select-String -Pattern "uvicorn","FastAPI","flask","app.run","serve","8001","8002"
```

重点看有没有类似文件：

```text
server.py
app.py
main.py
run_server.py
api.py
memos_server.py
```

以及有没有类似命令：

```text
uvicorn xxx:app --host 0.0.0.0 --port 8001
python server.py
python app.py
```

---

# 第 3 步：检查 README / 文档

```powershell
Get-ChildItem -Recurse -File -Include README.md,*.md | Select-String -Pattern "MemOS","memos","MEMOS_URL","8001","product/add","product/search","uvicorn"
```

重点看：

```text
README.md
eval/README.md
docs/*
```

如果 README 里只写了在线服务，而没有本地启动方式，就记录：

```text
未发现本地 MemOS 服务启动说明。
```

---

# 第 4 步：检查 .env

进入 eval 目录：

```powershell
cd D:\幻觉\github\HaluMem\eval
```

查看 `.env` 是否存在：

```powershell
Get-ChildItem -Force
```

如果有 `.env`，不要把 key 明文贴出来，只输出变量名是否存在：

```powershell
Get-Content .\.env | ForEach-Object {
  if ($_ -match "^\s*([^#][^=]+)=") {
    $name = $matches[1].Trim()
    if ($name -match "KEY|TOKEN|SECRET") {
      "$name=<redacted>"
    } else {
      $_
    }
  }
}
```

重点确认：

```text
MEMOS_URL
MEMOS_ONLINE_URL
MEMOS_KEY
```

---

# 第 5 步：如果找到本地启动命令，先启动服务

假设搜索到的命令类似：

```powershell
python server.py
```

或者：

```powershell
uvicorn xxx:app --host 127.0.0.1 --port 8001
```

就开一个新 PowerShell 窗口运行。

示例：

```powershell
cd D:\幻觉\github\HaluMem
& D:\conda_envs\o1\python.exe server.py
```

或者：

```powershell
cd D:\幻觉\github\HaluMem
& D:\conda_envs\o1\python.exe -m uvicorn xxx:app --host 127.0.0.1 --port 8001
```

注意：`xxx:app` 必须用搜索出来的真实模块名替换，不能猜。

---

# 第 6 步：做端口检查

另开一个 PowerShell：

```powershell
Test-NetConnection -ComputerName 127.0.0.1 -Port 8001 -InformationLevel Detailed
```

如果 8001 不通，再试 8002：

```powershell
Test-NetConnection -ComputerName 127.0.0.1 -Port 8002 -InformationLevel Detailed
```

如果连通，继续 HTTP 检查：

```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:8001" -UseBasicParsing
```

有些服务根路径会 404，这不一定失败。关键是端口通、API 路径能用。

---

# 第 7 步：做最小 `/product/add` 测试

先写一个独立脚本，不要直接动 HaluMem eval。

新增：

```text
D:\幻觉\脚本\1.0\a2\probe_memos_api.py
```

内容如下：

```python
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", default=r"D:\幻觉\github\HaluMem\eval\.env")
    parser.add_argument("--base-url", default=None)
    parser.add_argument("--user-id", default="a2_probe_user")
    args = parser.parse_args()

    env_path = Path(args.env)
    if env_path.exists():
        load_dotenv(env_path)

    base_url = (
        args.base_url
        or os.getenv("MEMOS_URL")
        or os.getenv("MEMOS_ONLINE_URL")
        or "http://127.0.0.1:8001"
    ).rstrip("/")

    key = os.getenv("MEMOS_KEY")

    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"

    print(f"base_url={base_url}")
    print(f"has_key={bool(key)}")

    add_payload = {
        "user_id": args.user_id,
        "messages": [
            {
                "role": "user",
                "content": "My favorite fruit is mango."
            },
            {
                "role": "assistant",
                "content": "Got it."
            }
        ]
    }

    add_url = f"{base_url}/product/add"
    print(f"POST {add_url}")
    add_resp = requests.post(add_url, headers=headers, json=add_payload, timeout=30)
    print("add_status=", add_resp.status_code)
    print(add_resp.text[:1000])

    search_payload = {
        "user_id": args.user_id,
        "query": "What is my favorite fruit?",
        "top_k": 5,
        "pref_top_k": 2,
    }

    search_url = f"{base_url}/product/search"
    print(f"POST {search_url}")
    search_resp = requests.post(search_url, headers=headers, json=search_payload, timeout=30)
    print("search_status=", search_resp.status_code)
    print(search_resp.text[:2000])

    try:
        data = search_resp.json()
    except Exception:
        data = {}

    print("top_level_keys=", list(data.keys()))

    maybe_data = data.get("data", data)
    if isinstance(maybe_data, dict):
        print("data_keys=", list(maybe_data.keys()))
        print("has_text_mem=", "text_mem" in maybe_data)
        print("has_pref_mem=", "pref_mem" in maybe_data)
        print("has_pref_string=", "pref_string" in maybe_data)


if __name__ == "__main__":
    main()
```

运行：

```powershell
$env:PYTHONPATH='D:\幻觉\脚本\1.0'
& D:\conda_envs\o1\python.exe D:\幻觉\脚本\1.0\a2\probe_memos_api.py
```

如果要指定本地 URL：

```powershell
& D:\conda_envs\o1\python.exe D:\幻觉\脚本\1.0\a2\probe_memos_api.py `
  --base-url "http://127.0.0.1:8001"
```

如果要指定在线 URL：

```powershell
& D:\conda_envs\o1\python.exe D:\幻觉\脚本\1.0\a2\probe_memos_api.py `
  --base-url "https://memos.memtensor.cn/api/openmem/v1"
```

---

# 第 8 步：判断成功标准

成功标准不是 HTTP 200 这么简单，而是：

```text
/product/add 返回 200 或明确成功状态；
/product/search 返回 200；
返回 JSON 中能找到 data；
data 中最好包含 text_mem / pref_mem / pref_string；
text_mem 中能看到刚刚写入的 mango memory 或相关内容。
```

如果返回结构不同，也要记录下来，例如：

```text
实际返回没有 text_mem / pref_mem；
返回字段是 memories / results / data；
需要适配 halumem_adapter.py。
```

---

# 第 9 步：写 connectivity report

输出文件：

```text
D:\幻觉\outputs\a2_memos_connectivity_report.md
```

模板：

````markdown
# MemOS Connectivity Report

## 1. Local service discovery

Searched patterns:

- product/add
- product/search
- MEMOS_URL
- MEMOS_ONLINE_URL
- MEMOS_KEY
- uvicorn
- FastAPI
- flask
- 8001 / 8002

Findings:

```text
填写搜索到的文件和结论
````

## 2. Candidate endpoints

|endpoint|result|
|---|---|
|[http://127.0.0.1:8001](http://127.0.0.1:8001/)|success / failed|
|[http://127.0.0.1:8002](http://127.0.0.1:8002/)|success / failed|
|MEMOS_ONLINE_URL|success / failed|

## 3. /product/add probe

|field|value|
|---|---|
|status_code||
|success||
|error||

## 4. /product/search probe

|field|value|
|---|---|
|status_code||
|success||
|top_level_keys||
|data_keys||
|has_text_mem||
|has_pref_mem||
|has_pref_string||

## 5. Returned structure sample

```json
只贴脱敏后的前 1000 字符
```

## 6. Conclusion

```text
本地 MemOS 可用 / 不可用。
在线 MemOS 可用 / 不可用。
是否可以进入 eval_memos_a2_smoke.py。
如果不可以，阻塞原因是什么。
```

````

---

# 这一步的最终判定

执行者完成后，你只需要看这个结论：

## 情况 A：本地或在线 MemOS 可用

那下一步就是：

```text
运行 eval_memos_a2_smoke.py
--max-users 1
--max-qa-total 20
````

不要全量。

## 情况 B：add/search 不通

那就继续 blocker，不跑 MemOS。

## 情况 C：add/search 通，但返回结构和预期不同

那下一步不是跑评测，而是改：

```text
halumem_adapter.py
eval_memos_a2_smoke.py 的 search result parser
```

---

一句话：**第一步就是把 MemOS 从“猜测不可用”变成“有证据地知道怎么启动、哪个 endpoint 能用、add/search 返回什么结构”。**