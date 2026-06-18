# Memobase 本地部署与安装验证（专用终端窗口）

**指挥官目的**：Memobase 是 5 个系统里唯一需要本地部署的（无云 API）。本指令负责把 Memobase 服务跑起来，并验证安装成功。**这个终端窗口专门留给 Memobase 服务常驻运行，不要关。**

**关键纪律**：Memobase 的服务启动（Docker）和评测脚本是两件事。本指令只负责"把服务装好、跑起来、验证通"，不跑评测。

---

## 0. Memobase 由三部分组成（先理解再装）

1. **Python 客户端 `memobase`**：上一轮已 pip 安装（`from memobase import MemoBaseClient`）。
2. **Memobase 服务端**：需要 Docker 本地部署，提供 REST API。
3. **PostgreSQL 数据库**：Memobase 服务的后端存储，随 docker compose 一起起。

HaluMem 的 `eval_memobase.py` 同时用到：客户端 API（写入/检索）+ 直接读 PG 数据库（因为 Memobase 没有 Get Dialogue Memory API，要从 DB 取记忆）。所以**服务和数据库都必须跑起来**。

---

## 1. 前置：确认 Docker 可用

```bash
docker --version
docker compose version
docker ps
```

- 如果 `docker` 命令不存在 → 需要先装 Docker Desktop（https://www.docker.com/products/docker-desktop/），装完启动 Docker Desktop 再继续。
- 如果 `docker ps` 报错"Cannot connect to the Docker daemon" → Docker Desktop 没启动，先启动它。

**把 docker --version 和 docker ps 的输出报告给指挥官。** 如果 Docker 不可用，停在这里，等指挥官决策（可能改用其他方案）。

---

## 2. 获取 Memobase 仓库

先检查本地有没有：
```bash
dir D:\幻觉\github\memobase
```

如果没有，克隆：
```bash
cd D:\幻觉\github
git clone https://github.com/memodb-io/memobase.git
```

---

## 3. 找到 Memobase 的 Docker 部署配置（不要硬套命令，先看仓库实际结构）

Memobase 的 docker compose 配置位置可能随版本变化，**先定位它**：
```bash
cd D:\幻觉\github\memobase
dir /s /b docker-compose*.yaml docker-compose*.yml
```

通常在 `src/server/` 或 `src/server/api/` 下。找到后：
1. 阅读该目录的 README（`type README.md` 或打开看）。
2. 按官方 README 的 Quick Start 操作（一般是：复制 `.env.example` → `.env`、复制 `config.yaml.example` → `config.yaml`，然后 `docker compose up -d`）。
3. **记录实际暴露的端口**（从 docker-compose 文件的 `ports:` 字段看，比如 `8019:8019` 或 `8001:8000`）——这个端口要填进 HaluMem 的 `.env` 的 `MEMOBASE_PROJECT_URL`。

> 不要假定端口是 8001。以 docker-compose 文件里的实际端口为准。

---

## 4. 启动服务

在 docker-compose 文件所在目录：
```bash
docker compose up -d
```

等待约 30-60 秒让服务和数据库初始化。然后看容器状态：
```bash
docker compose ps
```

应该能看到 memobase server 容器和 postgres 容器都是 `running`/`healthy`。

---

## 5. 安装验证（必须全部通过）

### 5.1 API 端点可达（把 PORT 换成第 3 步记录的实际端口）
```bash
D:\conda_envs\o1\python.exe -c "import requests; r=requests.get('http://127.0.0.1:PORT/api/v1/healthcheck', timeout=10); print('HEALTHCHECK', r.status_code, r.text[:200])"
```
> 健康检查路径可能是 `/api/v1/healthcheck` 或 `/healthcheck` 或根路径 `/`，按 README 实际为准；只要返回 2xx 即可。

### 5.2 Python 客户端能连上
把验证逻辑写成脚本 `D:\幻觉\脚本\2.0-修复版\verify_memobase.py`（避免 conda run 多行问题）：
```python
import os
from dotenv import load_dotenv
load_dotenv(r'D:\幻觉\github\HaluMem\eval\.env')
from memobase import MemoBaseClient
url = os.getenv('MEMOBASE_PROJECT_URL')
token = os.getenv('MEMOBASE_PROJECT_TOKEN')
print('URL:', url, '| TOKEN set:', bool(token and token.strip() and token.strip()!='secret'))
try:
    client = MemoBaseClient(project_url=url, api_key=token)
    ok = client.ping()
    print('MEMOBASE_CLIENT_PING:', ok)
except Exception as e:
    print('MEMOBASE_CLIENT_ERROR:', repr(e)[:300])
```
运行：
```bash
D:\conda_envs\o1\python.exe D:\幻觉\脚本\2.0-修复版\verify_memobase.py
```

### 5.3 PostgreSQL 可连（eval_memobase.py 要直接读 DB）
确认 docker-compose 里 PG 的端口/账号/密码/库名，填进 `.env` 的 `MEMOBASE_DB_*`，然后：
```python
# 追加到 verify_memobase.py 或单独脚本
import os, psycopg2
from dotenv import load_dotenv
load_dotenv(r'D:\幻觉\github\HaluMem\eval\.env')
try:
    conn = psycopg2.connect(
        host=os.getenv('MEMOBASE_DB_HOST'),
        port=os.getenv('MEMOBASE_DB_PORT'),
        user=os.getenv('MEMOBASE_DB_USER'),
        password=os.getenv('MEMOBASE_DB_PASSWORD'),
        dbname=os.getenv('MEMOBASE_DB_NAME'),
        connect_timeout=10,
    )
    print('PG_CONNECT: OK')
    conn.close()
except Exception as e:
    print('PG_CONNECT_ERROR:', repr(e)[:300])
```

---

## 6. 把以下信息填进 HaluMem 的 .env（D:\幻觉\github\HaluMem\eval\.env）

部署完成后，按实际值更新（之前 MEMOBASE_PROJECT_TOKEN 还是占位符 secret）：
- `MEMOBASE_PROJECT_URL` = `http://127.0.0.1:<实际端口>`
- `MEMOBASE_PROJECT_TOKEN` = `<docker config 里设置的 token>`
- `MEMOBASE_DB_HOST/PORT/USER/PASSWORD/NAME` = `<docker-compose 里 PG 的实际配置>`

---

## 7. 给执行者报告（验证完成后）

把以下结果报告给指挥官：
1. `docker --version` / `docker ps` 输出（Docker 是否可用）
2. docker-compose 文件位置 + 实际暴露端口
3. `docker compose ps` 容器状态
4. 5.1 API healthcheck 结果
5. 5.2 客户端 ping 结果
6. 5.3 PG 连接结果
7. 是否已把实际值填进 HaluMem 的 .env

---

## 纪律

1. 这个终端窗口留给 Memobase 服务常驻，不要关闭。
2. 只装服务 + 验证，不跑评测。
3. 端口/账号以 docker-compose 实际配置为准，不要硬套 8001。
4. 验证脚本写成文件用 `D:\conda_envs\o1\python.exe` 跑。
5. 任何一步失败，停下来报告指挥官，不要跳过。

---

## 给执行者的一句话任务

> 在专用终端窗口部署 Memobase：先确认 Docker 可用，克隆 memobase 仓库，按其 docker-compose 启动服务+PostgreSQL，记录实际端口，把端口/token/DB 配置填进 `D:\幻觉\github\HaluMem\eval\.env`，然后跑三项验证（API healthcheck、客户端 ping、PG 连接），把结果报告给指挥官。只部署+验证，不跑评测，窗口保持常驻。
