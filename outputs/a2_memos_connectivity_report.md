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

- **API 路径引用**: 出现在 eval\eval_memos.py, eval\eval_memos_a2_smoke.py, eval\.env, eval\.env-example, eval\README.md
- **服务启动入口**: 未发现任何 uvicorn/FastAPI/flask/app.run 等本地服务启动代码
- **server.py / app.py / main.py**: 不存在
- **结论**: HaluMem repo 不包含本地 MemOS 服务端代码，MemOS 是外部服务，通过 HTTP API 调用

## 2. Candidate endpoints

| endpoint | result |
|---|---|
| http://127.0.0.1:8001 | failed (TCP connect failed, HTTP 503) |
| http://127.0.0.1:8002 | failed (TCP connect failed) |
| https://memos.memtensor.cn/api/openmem/v1 | failed (HTTP 401 "Invalid API Key format") |

## 3. /product/add probe

| field | value |
|---|---|
| status_code (local) | 503 |
| status_code (online) | 401 |
| success | false |
| error (local) | Service Unavailable - no MemOS process listening on 8001 |
| error (online) | "Invalid API Key format" - MEMOS_KEY (Token mpg-xxxxx) is for local use only |

## 4. /product/search probe

| field | value |
|---|---|
| status_code (local) | 503 |
| status_code (online) | 401 |
| success | false |
| top_level_keys (online) | ['code', 'data', 'message'] |
| data_keys | N/A |
| has_text_mem | false |
| has_pref_mem | false |
| has_pref_string | false |

## 5. Returned structure sample

Online endpoint response:
``json
{"code":40000,"data":null,"message":"Invalid API Key format"}
``

Local endpoint: no response body (connection refused / 503).

## 6. Conclusion

- **本地 MemOS 不可用**: 127.0.0.1:8001 和 8002 端口无服务监听，HaluMem repo 内无本地 MemOS 服务端代码
- **在线 MemOS 不可用**: MEMOS_ONLINE_URL (memos.memtensor.cn) 返回 401，当前 MEMOS_KEY 格式为本地专用 (Token mpg-xxxxx)，不被在线端点接受
- **阻塞原因**: 
  1. 本地 MemOS 服务未部署/未启动
  2. 在线端点需要不同格式的 API Key（当前 key 为本地格式）
- **是否可以进入 eval_memos_a2_smoke.py**: 不可以，add/search 均不通

### 建议下一步

1. 确认本地 MemOS 服务的部署方式（独立 repo？Docker？），获取启动命令
2. 或获取在线 MemOS 端点有效的 API Key
3. 在任一 endpoint 可用后，重新运行 probe_memos_api.py 验证闭环

## 7. Cloud API Probe (Updated)

Cloud API 使用不同的端点路径：

| 功能 | 自部署路径 (HaluMem 代码) | Cloud API 路径 |
|---|---|---|
| 添加记忆 | /product/add | /add/message |
| 搜索记忆 | /product/search | /search/memory |

Key 格式: Token mpg-xxx (Authorization header)

### /add/message 结果

| field | value |
|---|---|
| status_code | 200 |
| success | true |
| task_id | 48fd440d-... |
| status | running |

### /search/memory 结果

| field | value |
|---|---|
| status_code | 200 |
| success | true |
| has memory_detail_list | true |
| has preference_detail_list | true (empty) |
| memory found | "My favorite fruit is mango." |
| relativity | 0.689 |

### Updated Conclusion

- **在线 MemOS Cloud 可用** ✅
- **阻塞已解除**，但需要适配 eval 代码中的端点路径
- **下一步**: 修改 eval_memos_a2_smoke.py 或 halumem_adapter.py，将 /product/add -> /add/message, /product/search -> /search/memory
