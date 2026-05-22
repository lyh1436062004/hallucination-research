# 11:30 A2 最小插件 smoke

确认时间：2026-05-23

## 新增文件

```text
D:\幻觉\脚本\1.0\a2\__init__.py
D:\幻觉\脚本\1.0\a2\halumem_adapter.py
D:\幻觉\脚本\1.0\a2\halumem_offline_smoke.py
```

## 核心函数

```python
def apply_a2_gate(query, retrieved_memories, controller=None):
    ...
    return gated_memories, audit_log
```

`retrieved_memories` 支持：

- `list[str]`
- `list[dict]`

dict 字段兼容：

- text：`memory / memory_content / text / content`
- score：`score / similarity / retriever_score`
- timestamp：`timestamp / created_at / updated_at / date`

## 验证命令

```powershell
$env:PYTHONPATH='D:\幻觉\脚本\1.0'
& 'D:\conda_envs\o1\python.exe' -m a2.halumem_offline_smoke --question-type 'Memory Conflict'
& 'D:\conda_envs\o1\python.exe' -m a2.halumem_offline_smoke --question-type 'Dynamic Update'
```

## Memory Conflict smoke

样例问题：

```text
Did Martin Mark establish a global health initiative with his partner in 2025?
```

结果：

| 项 | 数量 |
|---|---:|
| retrieved_count | 15 |
| allowed_count | 7 |
| counterevidence_count | 0 |
| blocked_count | 8 |
| allowed_interference | 0 |
| blocked_interference | 0 |

观察：

- 保留了 `partner status: no_relationship`
- 保留了 `life goal statement: Establish a global health initiative...`
- 能支撑正确答案：`Martin Mark has no partner; he aims to establish a health initiative.`

## Dynamic Update smoke

样例问题：

```text
What is Martin Mark's current mental health status as of Mar 10, 2029?
```

结果：

| 项 | 数量 |
|---|---:|
| retrieved_count | 13 |
| allowed_count | 8 |
| counterevidence_count | 0 |
| blocked_count | 5 |
| allowed_interference | 2 |
| blocked_interference | 1 |

观察：

- 当前 V0 不使用 `memory_source="interference"` 做推理，这是符合方法论细化的。
- 但纯 lexical / slot / temporal 规则仍会放进部分干扰记忆。
- 下一步需要补强不依赖 gold 标签的 conflict / update 规则，例如利用 `is_update`、`original_memories`、timestamp dominance 和反义/替换模式。

## 当前状态

- A2 最小插件已经能输入 retrieved memories 并输出 gated memories + audit log。
- 还没有接入真实 `eval_memos.py` 在线检索，因为本地 `MEMOS_URL` 服务未启动。
- 下一步优先做规则细化，然后再决定是启动 MemOS 跑在线流程，还是先用离线 retrieval proxy 产出 no-gate vs A2 小样本表。
