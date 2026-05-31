别的执行官已经完成 MemOS Cloud adapter 与 dual-context smoke。  
你本轮直接复用：  
memos_cloud_adapter.py  
eval_memos_a2_smoke.py  
Cloud API contract  
不要重新改 Cloud API。

现在执行一个新的任务：**MemOS Cloud controlled online dual-context evaluation**。

目标不是继续修 A2 controller，也不是跑两个独立系统，而是做一个受控在线对比：

```text
Question
  ↓
single MemOS online search
  ↓
same retrieved memories
    ├── raw_context → raw_answer
    └── A2_context  → A2_answer
```

核心要求：

```text
raw 和 A2 必须使用同一次 MemOS search 返回的 retrieved memories。
禁止 raw search 一次、A2 search 一次。
```

本轮允许使用 2号已经完成的：

```text
memos_cloud_adapter.py
eval_memos_a2_smoke.py
a2_memos_cloud_api_contract.md
```

但本轮禁止修改：

```text
D:\幻觉\脚本\1.0\a2\controller.py
D:\幻觉\github\HaluMem\eval\eval_memos.py
```

---

# 任务 1：新增正式在线双路评测脚本

新增文件：

```text
D:\幻觉\github\HaluMem\eval\eval_memos_a2_dual_online.py
```

如果 2号的 `eval_memos_a2_smoke.py` 已经稳定，可以复制它作为起点，但新脚本要更适合小规模正式评测。

参数：

```python
--memos-api-style cloud
--max-users
--max-qa-total
--question-types
--output
--summary-output
--model
--judge-model
--run-judge
--seed
```

默认：

```text
--memos-api-style cloud
--max-users 3
--max-qa-total 100
--question-types "Memory Conflict,Dynamic Update,Memory Boundary"
--model deepseek-chat
--judge-model deepseek-chat
```

---

# 任务 2：强制 single-search dual-context

每个 QA 的流程必须是：

```python
raw_search_response = memos_search_once(question, user_id, top_k, pref_top_k)

retrieved_memories = normalize_memos_cloud_search_response(raw_search_response)

raw_context = build_raw_context(retrieved_memories)

a2_bundle = apply_a2_gate(
    query=question,
    retrieved_memories=retrieved_memories,
)

a2_context = build_a2_context(a2_bundle)

raw_answer = answer_llm(raw_context, question)
a2_answer = answer_llm(a2_context, question)
```

禁止：

```python
raw_search_response = search(...)
a2_search_response = search(...)
```

每条输出必须保存 search response 的唯一标识或 hash：

```python
search_response_hash = sha256(json.dumps(raw_search_response, sort_keys=True).encode()).hexdigest()
```

raw 和 A2 记录里必须是同一个 `search_response_hash`。

---

# 任务 3：输出 jsonl 字段

输出文件：

```text
D:\幻觉\outputs\memos_online\a2_memos_online_dual_100.jsonl
```

每条记录必须包含：

```json
{
  "user_id": "...",
  "session_id": "...",
  "question_id": "...",
  "question_type": "Memory Conflict",
  "question": "...",
  "gold_answer": "...",

  "memos_api_style": "cloud",
  "search_response_hash": "...",
  "search_retry_count": 0,
  "retrieved_count": 8,
  "retrieved_memories": [...],

  "raw_context": "...",
  "a2_context": "...",
  "a2_audit_log": {...},

  "raw_answer": "...",
  "a2_answer": "...",

  "raw_context_tokens": 123,
  "a2_context_tokens": 87,
  "a2_allowed_count": 5,
  "a2_blocked_count": 3,
  "a2_counterevidence_count": 1,
  "a2_answer_policy": "answer_with_correction"
}
```

注意：

```text
retrieved_memories 可以保存 normalized 版本；
不要保存 API key；
raw response sample 只保存脱敏版本。
```

---

# 任务 4：先跑 1-user / 20-QA sanity

先不要直接跑 100 条。先跑：

```powershell
cd D:\幻觉\github\HaluMem\eval

$env:PYTHONPATH='D:\幻觉\脚本\1.0'

& D:\conda_envs\o1\python.exe .\eval_memos_a2_dual_online.py `
  --memos-api-style cloud `
  --max-users 1 `
  --max-qa-total 20 `
  --question-types "Memory Conflict,Dynamic Update,Memory Boundary" `
  --output D:\幻觉\outputs\memos_online\a2_memos_online_dual_20.jsonl `
  --summary-output D:\幻觉\outputs\memos_online\a2_memos_online_dual_20_summary.md `
  --run-judge
```

验收标准：

```text
add success rate = 100%
search success rate = 100%
retrieved_count 平均 > 0
raw_answer 非空率 > 90%
a2_answer 非空率 > 90%
raw 和 A2 的 search_response_hash 100% 相同
judge 成功率 > 90%
```

如果不达标，停止，不跑 100 条，生成：

```text
D:\幻觉\outputs\memos_online\a2_memos_online_dual_20_blocker.md
```

---

# 任务 5：20 条通过后跑 3-user / 100-QA

如果 20 条 sanity 达标，再跑：

```powershell
cd D:\幻觉\github\HaluMem\eval

$env:PYTHONPATH='D:\幻觉\脚本\1.0'

& D:\conda_envs\o1\python.exe .\eval_memos_a2_dual_online.py `
  --memos-api-style cloud `
  --max-users 3 `
  --max-qa-total 100 `
  --question-types "Memory Conflict,Dynamic Update,Memory Boundary" `
  --output D:\幻觉\outputs\memos_online\a2_memos_online_dual_100.jsonl `
  --summary-output D:\幻觉\outputs\memos_online\a2_memos_online_dual_100_summary.md `
  --run-judge
```

---

# 任务 6：judge 输出

如果脚本内部不方便集成 judge，可以新增：

```text
D:\幻觉\脚本\1.0\a2\judge_memos_online_dual.py
```

输入：

```text
D:\幻觉\outputs\memos_online\a2_memos_online_dual_100.jsonl
```

输出：

```text
D:\幻觉\outputs\memos_online\a2_memos_online_dual_100_judged.jsonl
D:\幻觉\outputs\memos_online\a2_memos_online_dual_100_judge_summary.md
```

judge 每条要分别评估：

```text
raw_answer
a2_answer
```

标签：

```text
correct
hallucination
omission
```

summary 表：

```text
system | question_type | n | accuracy | hallucination_rate | omission_rate
raw
a2
```

并额外统计 paired comparison：

```text
question_type | raw_correct_a2_correct | raw_wrong_a2_correct | raw_correct_a2_wrong | both_wrong
```

---

# 任务 7：生成正式在线对比报告

新增：

```text
D:\幻觉\outputs\memos_online\a2_memos_online_dual_100_report.md
```

报告结构：

```text
1. Goal
   Single-search dual-context online comparison on MemOS Cloud.

2. Method
   MemOS online search executed once per question.
   Same retrieved memories feed raw and A2 contexts.

3. Scale
   users / QA count / question type distribution.

4. Retrieval statistics
   avg retrieved_count
   retry distribution
   avg raw_context_tokens
   avg a2_context_tokens
   avg A2 allowed / blocked / counterevidence

5. Answer-level result
   raw vs A2 accuracy / hallucination / omission

6. Paired comparison
   raw wrong -> A2 correct
   raw correct -> A2 wrong

7. Case studies
   2 A2 wins
   2 A2 losses
   1 both fail

8. Interpretation
   This is online backend validation, not a replacement for held-out offline controlled result.

9. Limitations
   MemOS state may be dynamic.
   Scale is still small.
   Cloud retrieval behavior may change across runs.
```

---

# 任务 8：结果口径

不管结果好坏，都按这个口径写：

```text
This MemOS Cloud run evaluates whether A2 works when inserted after a real online memory search.
Because each question uses a single shared MemOS retrieval for raw and A2, the raw/A2 difference isolates the post-retrieval context policy within each query.
However, because the memory backend is online and stateful, this run is treated as external backend validation rather than the primary controlled benchmark.
```

中文解释：

```text
这次在线实验是更真实的 external backend validation；
它比之前 smoke 更强；
但仍不是替代 held-out2 offline proxy 的主实验。
```

---

# 最终交付物

必须交付：

```text
1. D:\幻觉\github\HaluMem\eval\eval_memos_a2_dual_online.py
2. D:\幻觉\outputs\memos_online\a2_memos_online_dual_20.jsonl
3. D:\幻觉\outputs\memos_online\a2_memos_online_dual_20_summary.md
4. D:\幻觉\outputs\memos_online\a2_memos_online_dual_100.jsonl
5. D:\幻觉\outputs\memos_online\a2_memos_online_dual_100_summary.md
6. D:\幻觉\outputs\memos_online\a2_memos_online_dual_100_judged.jsonl
7. D:\幻觉\outputs\memos_online\a2_memos_online_dual_100_judge_summary.md
8. D:\幻觉\outputs\memos_online\a2_memos_online_dual_100_report.md
```

如果 20 条 sanity 未通过，则不用交付 100 条结果，改交付：

```text
D:\幻觉\outputs\memos_online\a2_memos_online_dual_20_blocker.md
```

本轮只做 online controlled dual-context evaluation，不改 A2-v0.4 controller。