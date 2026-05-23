# MemOS Cloud API Contract

## 1. Cloud base URL 来源

- 来源: MemOS Cloud 平台注册后提供
- 值: `https://memos.memtensor.cn/api/openmem/v1`
- 配置位置: `.env` 中 `MEMOS_ONLINE_URL`

## 2. add endpoint

```
POST https://memos.memtensor.cn/api/openmem/v1/add/message
```

## 3. search endpoint

```
POST https://memos.memtensor.cn/api/openmem/v1/search/memory
```

## 4. add request payload

```json
{
  "user_id": "string (required)",
  "conversation_id": "string (required)",
  "messages": [
    {
      "role": "user|assistant",
      "content": "string"
    }
  ]
}
```

Authorization: `Token mpg-xxxxx` (Header: `Authorization`)

## 5. search request payload

```json
{
  "query": "string (required)",
  "user_id": "string (required)",
  "conversation_id": "string (required)",
  "knowledgebase_ids": ["string (optional)"],
  "include_skill": "boolean (optional)"
}
```

## 6. add response schema

```json
{
  "code": 0,
  "data": {
    "success": true,
    "task_id": "uuid-string",
    "status": "running"
  },
  "message": "ok"
}
```

- `code=0` 表示成功
- `data.task_id` 是异步任务 ID

## 7. search response schema

```json
{
  "code": 0,
  "data": {
    "memory_detail_list": [
      {
        "id": "uuid",
        "memory_key": "string (summary key)",
        "memory_value": "string (full memory content)",
        "memory_type": "LongTermMemory",
        "create_time": 1779539588714,
        "conversation_id": "string",
        "status": "activated",
        "confidence": 0.99,
        "tags": ["mode:fast"],
        "update_time": 1779539588736,
        "relativity": 0.68885916
      }
    ],
    "preference_detail_list": [],
    "tool_memory_detail_list": [],
    "skill_detail_list": [],
    "preference_note": ""
  },
  "message": "ok"
}
```

## 8. response parser 映射关系

`normalize_memos_cloud_search_response()` 将 Cloud 响应转换为 HaluMem 兼容格式：

| Cloud 字段 | 归一化字段 | 说明 |
|---|---|---|
| `data.memory_detail_list[].memory_value` | `memory` | 记忆文本内容 |
| `data.memory_detail_list[].id` | `id` | 记忆 ID |
| `data.memory_detail_list[].relativity` | `score` | 相关性分数 |
| `data.memory_detail_list[].create_time` | `timestamp` | 创建时间 |
| `data.preference_detail_list[]` | `pref_mem[0].memories[]` | 偏好记忆 |
| `data.preference_note` | `pref_string` | 偏好摘要文本 |
| 原始 `data` | `raw_cloud_data` | 保留原始数据 |

归一化输出结构：
```json
{
  "data": {
    "text_mem": [{"memories": [{"memory": "...", "id": "...", "score": ..., "timestamp": ..., "metadata": {...}}]}],
    "pref_mem": [{"memories": [...]}],
    "pref_string": "...",
    "raw_cloud_data": {...}
  }
}
```

## 9. 与 HaluMem product API 的差异

| 维度 | product API (自部署) | Cloud API |
|---|---|---|
| add 路径 | `/product/add` | `/add/message` |
| search 路径 | `/product/search` | `/search/memory` |
| add payload 字段 | `user_id`, `mem_cube_id`, `conversation_id`, `messages`, `mode`, `async_mode` | `user_id`, `conversation_id`, `messages` |
| search payload 字段 | `query`, `user_id`, `mem_cube_id`, `conversation_id`, `top_k`, `mode`, `include_preference`, `pref_top_k` | `query`, `user_id`, `conversation_id` |
| add 成功判断 | `message == "Memory added successfully"` | `code == 0` |
| search 成功判断 | `message == "Search completed successfully"` | `code == 0` |
| search 返回结构 | `data.text_mem[0].memories[]`, `data.pref_mem[0].memories[]`, `data.pref_string` | `data.memory_detail_list[]`, `data.preference_detail_list[]`, `data.preference_note` |
| 记忆文本字段 | `memory` | `memory_value` |
| 相关性字段 | `score` (implicit) | `relativity` |
| 时间字段 | `timestamp` | `create_time` (unix ms) |

## 10. 当前仍不确定或需要用户确认的字段

- `knowledgebase_ids`: Cloud search 支持但当前未使用，HaluMem 评测是否需要知识库过滤？
- `include_skill`: Cloud search 支持技能记忆检索，当前未启用
- `preference_detail_list` 结构: 当前 smoke 中均为空数组，实际结构待确认
- `tool_memory_detail_list` / `skill_detail_list`: 当前未使用，结构待确认
- Cloud add 的 `task_id` 异步语义: 当前测试中 search 立即可检索，未触发 retry，但生产环境可能需要 retry 逻辑
