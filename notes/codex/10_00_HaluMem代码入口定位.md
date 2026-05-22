# 10:00-11:30 HaluMem 代码入口定位

确认时间：2026-05-23

## 主入口

当前两日攻坚主 host 先按 MemOS adapter 走：

```text
D:\幻觉\github\HaluMem\eval\eval_memos.py
```

## 最小调用链

```text
process_user()
  -> add_dialogue()
  -> search_memory()
       -> POST {MEMOS_URL}/product/search
       -> results["text_mem"][0]["memories"]
       -> results["pref_mem"][0]["memories"]
       -> context = TEMPLATE_MEMOS.format(...)
  -> PROMPT_MEMOS.format(context=context, question=qa["question"])
  -> llm_request(prompt)
  -> new_qa["system_response"]
```

## 确认的插入点

目标位置：

```text
eval_memos.py:129  results = json.loads(response.text)["data"]
eval_memos.py:130  memories = [i["memory"] for i in results["text_mem"][0]["memories"]]
eval_memos.py:131  pref_memories = [i["memory"] for i in results["pref_mem"][0]["memories"]]

插入 A2

eval_memos.py:133  context = TEMPLATE_MEMOS.format(...)
```

也就是：

```text
search_memory() 返回 retrieved memories 后、context 拼接前。
```

QA 调用位置：

```text
eval_memos.py:226  context, _, duration_ms = search_memory(...)
eval_memos.py:237  prompt = PROMPT_MEMOS.format(context=context, question=qa["question"])
eval_memos.py:243  response = llm_request(prompt)
```

## retrieved memories 结构

在线 MemOS adapter 当前会把 API 返回压成字符串：

```python
memories = [i["memory"] for i in results["text_mem"][0]["memories"]]
pref_memories = [i["memory"] for i in results["pref_mem"][0]["memories"]]
```

因此 A2 adapter 必须同时兼容：

- `list[str]`
- `list[dict]`

对于 `dict`，优先读取：

- text：`memory / memory_content / text / content`
- score：`score / similarity / retriever_score`
- timestamp：`timestamp / created_at / updated_at / date`

## A2 wrapper 签名

已落地到：

```text
D:\幻觉\脚本\1.0\a2\halumem_adapter.py
```

核心签名：

```python
def apply_a2_gate(
    query: str,
    retrieved_memories: list[Any],
    controller: RetrievedMemoryAdmissionController | None = None,
) -> tuple[list[str], dict[str, Any]]:
    ...
    return gated_memories, audit_log
```

配套 context 渲染：

```python
def build_a2_memos_context(user_id: str, audit_log: dict[str, Any]) -> str:
    ...
```

## 当前验证

已用 `o1` 执行：

```powershell
& 'D:\conda_envs\o1\python.exe' -m compileall 'D:\幻觉\脚本\1.0\a2'
```

已用 2 条模拟 retrieved memories 验证：

```text
gated_count = 1
allowed = 1
blocked = 1
policy = answer
```

## 注意事项

- 当前 `eval_memos.py` 的 `search_memory()` 返回值是 `(context, memories + pref_memories, duration_ms)`，如果接入 A2，应扩展保存 `audit_log`，否则后面无法统计 Admission Rate / Block Rate / Counterevidence Rate。
- 因为本地 `MEMOS_URL=http://127.0.0.1:8001` 未启动，暂时不能跑真实 MemOS retrieval；可以先用 HaluMem gold `memory_points` 做离线小闭环，或启动 MemOS 后跑在线流程。
- 第一版不要在 controller 推理时直接使用 `question_type` 或 `memory_source="interference"`，这些字段只用于评估分组和离线诊断。
