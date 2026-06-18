# 第六次指令：5 系统真实 API 评测（Baseline + With A2）

## 背景

V1 已定版。现在要用真实记忆系统的 API 跑评测，验证 A2 挂载后的效果。

**核心逻辑**：
- Baseline：真实系统检索 context → 直接用原始 prompt 回答
- With A2：真实系统检索 context → A2 过滤/修正 context → 用 V1 prompt 回答
- A2 插在"检索"和"回答"之间，不改写入逻辑

---

## 环境

- conda 环境：**o1**
- 工作目录：`D:\幻觉\github\HaluMem\eval\`
- env 文件：`D:\幻觉\github\HaluMem\eval\.env`
- 数据集：`D:\幻觉\github\HaluMem\data\HaluMem-Medium.jsonl`
- A2 代码：`D:\幻觉\脚本\2.0-修复版\a2\`
- 输出目录：`D:\幻觉\github\HaluMem\eval\results\`

---

## 已有结果（可复用）

| 系统 | Baseline 结果 | 说明 |
|---|---|---|
| Mem0 | `results/memzero-long/memzero_eval_results.jsonl` | ✅ 已有，可复用 |
| Memobase | 无 | ❌ 需要重新跑 |
| MemOS (memos) | 无 | ❌ 需要重新跑 |
| Supermemory | 无 | ❌ 需要重新跑 |
| Zep | 无 | ❌ 需要重新跑 |


---

## 评测流程（每个系统）

### Step 1：写入记忆（add memory）
把 HaluMem-Medium.jsonl 的对话历史喂给真实系统，让系统提取并存储记忆。
- 每个系统用独立的 user_id（加版本号后缀，如 `_baseline_v1`）
- 输出：`results/{system}-baseline/` 目录下的 tmp 文件

### Step 2：检索记忆（search memory）
用每个问题去查询真实系统，拿回系统返回的 context。
- Baseline：直接保存 context，用原始 prompt 回答
- With A2：把 context 传给 A2 过滤，再用 V1 prompt 回答

### Step 3：A2 过滤（仅 with A2 版本）
调用 `D:\幻觉\脚本\2.0-修复版\a2\` 里的 A2 模块：
```python
import sys
sys.path.insert(0, r"D:\幻觉\脚本\2.0-修复版")
from a2.halumem_adapter import apply_a2_gate, build_a2_memos_context
from a2.halumem_answer_pilot import build_adaptive_a2_prompt, is_yes_no_question
```

### Step 4：回答问题
- Baseline：用各系统原有的 PROMPT（PROMPT_MEMZERO / PROMPT_ZEP 等）
- With A2：用 `build_adaptive_a2_prompt(record, "v1")`

### Step 5：裁判评分
用 `evaluation.py` 的 `evaluation_for_question` 函数，输出 Correct/Hallucination/Omission。

---

## 5 个窗口并行执行（完全隔离）

每个窗口跑一个系统，输出到独立目录，零冲突。

### 窗口 1：Mem0

**Baseline**（已有结果，跳过 add/search，直接跑 with A2）：
```bash
cd D:\幻觉\github\HaluMem\eval
conda run -n o1 python eval_memzero_with_a2.py --version baseline_v1 --run-task add
conda run -n o1 python eval_memzero_with_a2.py --version baseline_v1 --run-task search
```

**With A2**：
```bash
conda run -n o1 python eval_memzero_with_a2.py --version with_a2_v1 --run-task add
conda run -n o1 python eval_memzero_with_a2.py --version with_a2_v1 --run-task search --use-a2
```


### 窗口 2：Memobase
```bash
cd D:\幻觉\github\HaluMem\eval
conda run -n o1 python eval_memobase_with_a2.py --version baseline_v1 --run-task add
conda run -n o1 python eval_memobase_with_a2.py --version baseline_v1 --run-task search
conda run -n o1 python eval_memobase_with_a2.py --version with_a2_v1 --run-task add
conda run -n o1 python eval_memobase_with_a2.py --version with_a2_v1 --run-task search --use-a2
```

### 窗口 3：MemOS (memos)
```bash
cd D:\幻觉\github\HaluMem\eval
conda run -n o1 python eval_memos_with_a2.py --version baseline_v1 --run-task add
conda run -n o1 python eval_memos_with_a2.py --version baseline_v1 --run-task search
conda run -n o1 python eval_memos_with_a2.py --version with_a2_v1 --run-task add
conda run -n o1 python eval_memos_with_a2.py --version with_a2_v1 --run-task search --use-a2
```

### 窗口 4：Supermemory
```bash
cd D:\幻觉\github\HaluMem\eval
conda run -n o1 python eval_supermemory_with_a2.py --version baseline_v1 --run-task add
conda run -n o1 python eval_supermemory_with_a2.py --version baseline_v1 --run-task search
conda run -n o1 python eval_supermemory_with_a2.py --version with_a2_v1 --run-task add
conda run -n o1 python eval_supermemory_with_a2.py --version with_a2_v1 --run-task search --use-a2
```

### 窗口 5：Zep
```bash
cd D:\幻觉\github\HaluMem\eval
conda run -n o1 python eval_zep_with_a2.py --version baseline_v1 --run-task add
conda run -n o1 python eval_zep_with_a2.py --version baseline_v1 --run-task search
conda run -n o1 python eval_zep_with_a2.py --version with_a2_v1 --run-task add
conda run -n o1 python eval_zep_with_a2.py --version with_a2_v1 --run-task search --use-a2
```

---

## 需要新建的脚本

执行者需要在 `D:\幻觉\github\HaluMem\eval\` 下创建以下脚本：

| 脚本名 | 基于 | 改动 |
|---|---|---|
| `eval_memzero_with_a2.py` | `eval_memzero.py` | 加 `--use-a2` 参数，search 时调用 A2 |
| `eval_memobase_with_a2.py` | `eval_memobase.py` | 同上 |
| `eval_memos_with_a2.py` | `eval_memos.py` | 同上 |
| `eval_supermemory_with_a2.py` | `eval_supermemory.py` | 同上 |
| `eval_zep_with_a2.py` | `eval_zep.py` | 同上 |


---

## 脚本改动说明（以 eval_memzero_with_a2.py 为例）

在原始 `eval_memzero.py` 的 `process_user` 函数里，找到 search + answer 的部分：

```python
# 原始代码（baseline）
context, _, duration_ms = search_memory(client, query, user_id, top_k)
prompt = PROMPT_MEMZERO.format(context=context, question=qa["question"])
response = llm_request(prompt)
```

改成：

```python
import sys
sys.path.insert(0, r"D:\幻觉\脚本\2.0-修复版")
from a2.halumem_adapter import apply_a2_gate, build_a2_memos_context
from a2.halumem_answer_pilot import build_adaptive_a2_prompt, is_yes_no_question

# 检索（不变）
context, memories, duration_ms = search_memory(client, query, user_id, top_k)

if use_a2:
    # A2 过滤
    # 把 memories 列表转成 A2 需要的格式
    memory_dicts = [{"memory_content": m, "text": m} for m in memories]
    _, audit = apply_a2_gate(qa["question"], memory_dicts)
    a2_context = build_a2_memos_context(user_id, audit)
    
    # 构造 record 供 build_adaptive_a2_prompt 使用
    record = {
        "question": qa["question"],
        "context": a2_context,
        "answer_policy": audit.get("answer_policy"),
        "audit_log": audit,
        "mode": "a2"
    }
    prompt = build_adaptive_a2_prompt(record, "v1")
    new_qa["a2_context"] = a2_context
    new_qa["a2_audit"] = audit
else:
    # Baseline：用原始 prompt
    prompt = PROMPT_MEMZERO.format(context=context, question=qa["question"])

response = llm_request(prompt)
new_qa["use_a2"] = use_a2
```

**关键点**：
- `use_a2` 参数通过 `--use-a2` 命令行参数传入
- 每个系统的 `search_memory` 返回格式不同，需要适配成 A2 需要的 `memory_dicts` 格式
- 输出文件加 `_with_a2` 后缀区分

---

## 输出目录结构

```
D:\幻觉\github\HaluMem\eval\results\
├── memzero-baseline_v1/
│   ├── tmp/
│   └── memzero_eval_results.jsonl
├── memzero-with_a2_v1/
│   ├── tmp/
│   └── memzero_eval_results.jsonl
├── memobase-baseline_v1/
│   └── ...
├── memobase-with_a2_v1/
│   └── ...
├── memos-baseline_v1/
│   └── ...
├── memos-with_a2_v1/
│   └── ...
├── supermemory-baseline_v1/
│   └── ...
├── supermemory-with_a2_v1/
│   └── ...
├── zep-baseline_v1/
│   └── ...
└── zep-with_a2_v1/
    └── ...
```

---

## 评分（跑完 search 后）

每个系统跑完后，用 `evaluation.py` 计算 C/H/O：

```bash
cd D:\幻觉\github\HaluMem\eval
conda run -n o1 python evaluation.py --frame memzero --version baseline_v1
conda run -n o1 python evaluation.py --frame memzero --version with_a2_v1
conda run -n o1 python evaluation.py --frame memobase --version baseline_v1
conda run -n o1 python evaluation.py --frame memobase --version with_a2_v1
# ... 其他系统同理
```

---

## 冲突分析（5 窗口并行）

| 冲突类型 | 风险 | 原因 |
|---|---|---|
| 文件写入 | ✅ 无 | 每个系统输出到独立目录 |
| 端口冲突 | ✅ 无 | 都是云端 API，无本地端口 |
| API 限流 | ⚠️ 低 | 5 个系统用不同的 API Key |
| DeepSeek 限流 | ⚠️ 中 | 裁判模型共用，但 evaluation.py 是串行跑的 |

**结论：5 窗口完全并行，零冲突。**

---

## 给执行者的一句话

> 在 `D:\幻觉\github\HaluMem\eval\` 下，基于现有的 `eval_memzero.py`、`eval_memobase.py`、`eval_memos.py`、`eval_supermemory.py`、`eval_zep.py`，分别创建对应的 `*_with_a2.py` 版本（加 `--use-a2` 参数，search 时调用 `D:\幻觉\脚本\2.0-修复版\a2\` 里的 A2 模块做 context 过滤，用 `build_adaptive_a2_prompt(record, "v1")` 替换原始 prompt），然后开 5 个窗口并行跑，每个系统各跑 baseline 和 with_a2 两个版本，输出到 `results/{system}-{version}/`，最后用 `evaluation.py` 计算 C/H/O 对照表。
