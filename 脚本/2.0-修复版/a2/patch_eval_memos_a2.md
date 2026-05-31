# eval_memos.py A2 接入 patch 方案

目标文件：

```text
D:\幻觉\github\HaluMem\eval\eval_memos.py
```

本文件只是低风险 patch 说明，不直接修改 HaluMem 原仓库。真实接入前应先保证：

```powershell
$env:PYTHONPATH='D:\幻觉\脚本\1.0'
```

## 1. 增加 import

在 `eval_memos.py` 顶部现有 import 后增加：

```python
from a2.halumem_adapter import apply_a2_gate, build_a2_memos_context
```

建议增加开关：

```python
USE_A2 = os.getenv("USE_A2", "0") == "1"
```

## 2. 修改 search_memory 签名

当前签名：

```python
def search_memory(query, user_id, top_k, pref_top_k=6):
```

建议增加 `enable_a2` 参数：

```python
def search_memory(query, user_id, top_k, pref_top_k=6, enable_a2=False):
```

原因：`search_memory()` 同时被 update-memory retrieval 和 QA retrieval 调用；A2 的方法边界是 QA 前的 post-retrieval / pre-context gate，不应介入 memory update 阶段。

返回值从 3 元组扩展为 4 元组：

```python
return context, memories + pref_memories, duration_ms, audit_log
```

## 3. 在 context 拼接前插入 A2

当前逻辑：

```python
results = json.loads(response.text)["data"]
memories = [i["memory"] for i in results["text_mem"][0]["memories"]]
pref_memories = [i["memory"] for i in results["pref_mem"][0]["memories"]]

context = TEMPLATE_MEMOS.format(
    user_id=user_id,
    memories="\n".join(memories) + f"\n{results.get('pref_string', '')}"
)
```

建议替换为：

```python
results = json.loads(response.text)["data"]
memories = [i["memory"] for i in results["text_mem"][0]["memories"]]
pref_memories = [i["memory"] for i in results["pref_mem"][0]["memories"]]

raw_retrieved = memories + pref_memories
audit_log = None

if enable_a2 and USE_A2:
    gated_memories, audit_log = apply_a2_gate(
        query=query,
        retrieved_memories=raw_retrieved,
    )
    context = build_a2_memos_context(user_id, audit_log)
else:
    context = TEMPLATE_MEMOS.format(
        user_id=user_id,
        memories="\n".join(memories) + f"\n{results.get('pref_string', '')}"
    )
```

然后返回：

```python
return context, raw_retrieved, duration_ms, audit_log
```

## 4. 更新调用点：update-memory retrieval

当前：

```python
_, memories_from_system, duration_ms = search_memory(
    query=memory["memory_content"],
    user_id=user_name,
    top_k=10,
    pref_top_k=2
)
```

建议改成：

```python
_, memories_from_system, duration_ms, _ = search_memory(
    query=memory["memory_content"],
    user_id=user_name,
    top_k=10,
    pref_top_k=2,
    enable_a2=False,
)
```

## 5. 更新调用点：QA retrieval

当前：

```python
context, _, duration_ms = search_memory(
    query=qa["question"],
    user_id=user_name,
    top_k=top_k,
    pref_top_k=pref_top_k
)
```

建议改成：

```python
context, retrieved_memories, duration_ms, audit_log = search_memory(
    query=qa["question"],
    user_id=user_name,
    top_k=top_k,
    pref_top_k=pref_top_k,
    enable_a2=True,
)
```

在 `new_qa` 中保存 A2 诊断字段：

```python
new_qa["retrieved_memories"] = retrieved_memories
new_qa["a2_audit_log"] = audit_log

if audit_log is not None:
    new_qa["a2_answer_policy"] = audit_log.get("answer_policy")
    new_qa["a2_allowed_count"] = len(audit_log.get("allowed", []))
    new_qa["a2_blocked_count"] = len(audit_log.get("blocked", []))
    new_qa["a2_counterevidence_count"] = len(audit_log.get("counterevidence", []))
```

## 6. 运行方式

不开 A2，保持原流程：

```powershell
$env:USE_A2='0'
```

开 A2：

```powershell
$env:PYTHONPATH='D:\幻觉\脚本\1.0'
$env:USE_A2='1'
```

## 7. 注意事项

- 当前真实在线流程依赖 `MEMOS_URL=http://127.0.0.1:8001`，该服务目前未启动。
- 本 patch 不改变 memory store，不改变 retriever，只在 retrieved memories 后、context 拼接前增加 A2。
- `memory_source="interference"` 不应进入 A2 推理逻辑；只能在离线评估和结果分析中作为诊断字段使用。
