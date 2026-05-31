
我已经给你生成了一份比较难的适配脚本，执行者可以直接用：

"D:\下载-micsofe\run_mma_halumem_adapter.py"

---

# 给执行者的指令

---

## 任务目标

本轮目标不是改 A2，也不是继续写论文，而是新增一个 **MMA-on-HaluMem baseline**：

```text
用 MMA 的 Source / Time / Consensus 记忆可靠性机制，
在 HaluMem 上构造 MMA 版本的检索后上下文，
然后和 A2-v0.4 在相同问题、相同检索结果、相同回答模型、相同 judge 下比较。
```

重要边界：

```text
不要修改 A2 controller。
不要修改 A2-v0.4 结果。
不要跑 MMA-Bench。
不要把 HaluMem 的 memory_source="interference" 当成 source credibility 主实验特征。
不要把 oracle_interference 结果当正式 baseline。
```

---

## 为什么不能直接跑 MMA 官方入口

MMA 官方仓库包含两个部分：

```text
MMA/        Agent framework
MMA-Bench/  Benchmark toolkit
```

README 里说 Agent framework 基于 MIRIX，包含置信度模块和 FEVER / LOCOMO 公共评测；MMA-Bench 是另一个诊断基准。([GitHub](https://github.com/AIGeeksGroup/MMA "GitHub - AIGeeksGroup/MMA: MMA: Multimodal Memory Agent · GitHub")) ([GitHub](https://github.com/AIGeeksGroup/MMA/tree/main/MMA "MMA/MMA at main · AIGeeksGroup/MMA · GitHub"))

官方公共评测命令是：

```text
FEVER:
python run_fever_eval.py ...

LOCOMO:
python run_instance.py --agent_name mma --dataset LOCOMO ...
```

README 没有提供 HaluMem 入口。([GitHub](https://github.com/AIGeeksGroup/MMA "GitHub - AIGeeksGroup/MMA: MMA: Multimodal Memory Agent · GitHub"))

所以本轮要新增一个 HaluMem adapter，不要硬改官方 LOCOMO 入口。

---

# 第一阶段：准备文件

## 1. 放置适配脚本

把我生成的比较难的适配脚本放到：

```text
D:\幻觉\脚本\1.0\mma_halumem\run_mma_halumem_adapter.py
```

如果目录不存在：

```powershell
New-Item -ItemType Directory -Force 'D:\幻觉\脚本\1.0\mma_halumem'
```

然后把脚本复制进去。

---

## 2. 确认 MMA 仓库路径

假设 MMA 仓库在：

```text
D:\幻觉\github\MMA
```

请执行者先确认：

```powershell
Test-Path 'D:\幻觉\github\MMA'
Test-Path 'D:\幻觉\github\MMA\MMA\configs'
Test-Path 'D:\幻觉\github\MMA\MMA\MMA'
```

如果路径不同，记录实际路径。

输出：

```text
D:\幻觉\outputs\mma_halumem\mma_repo_path_check.md
```

内容写：

```text
MMA repo path:
confidence config path:
confidence module path:
public_evaluations path:
```

---

## 3. 确认当前 A2 held-out2 文件存在

需要这些文件：

```text
D:\幻觉\outputs\heldout2\a2_minieval_raw_heldout2.jsonl
D:\幻觉\outputs\heldout2\a2_minieval_topk_heldout2.jsonl
D:\幻觉\outputs\heldout2\a2_minieval_relevance_top8_heldout2.jsonl
D:\幻觉\outputs\heldout2\a2_minieval_a2_heldout2.jsonl
```

如果不存在，就先不要跑 MMA，先回报缺文件。

---

# 第二阶段：生成 MMA-on-HaluMem controller-level 结果

## 4. 运行 MMA-ST 和 MMA-TRI

MMA 官方 README 里有两种消融思路：

```text
st：Source + Time
tri：Source + Time + Consensus
```

FEVER 命令里也有 `--formula_modes "st,tri"`。([GitHub](https://github.com/AIGeeksGroup/MMA "GitHub - AIGeeksGroup/MMA: MMA: Multimodal Memory Agent · GitHub"))

我们在 HaluMem 上先跑这两个。

**注意：主实验 source_mode 必须用 neutral。**  
原因：HaluMem 的 `memory_source="interference"` 是诊断标签，不能当成 MMA 的 source credibility，否则会产生标签泄漏。

命令：

```powershell
$env:PYTHONPATH='D:\幻觉\脚本\1.0'

New-Item -ItemType Directory -Force 'D:\幻觉\outputs\mma_halumem'

& 'D:\conda_envs\o1\python.exe' 'D:\幻觉\脚本\1.0\mma_halumem\run_mma_halumem_adapter.py' `
  --input 'D:\幻觉\outputs\heldout2\a2_minieval_raw_heldout2.jsonl' `
  --output 'D:\幻觉\outputs\mma_halumem\a2_minieval_mma_st_neutral_heldout2.jsonl' `
  --summary-output 'D:\幻觉\outputs\mma_halumem\mma_st_neutral_controller_summary.md' `
  --mma-repo 'D:\幻觉\github\MMA' `
  --formula-mode st `
  --source-mode neutral `
  --keep-k 8 `
  --min-memory-score 0.0 `
  --abstain-threshold 0.0

& 'D:\conda_envs\o1\python.exe' 'D:\幻觉\脚本\1.0\mma_halumem\run_mma_halumem_adapter.py' `
  --input 'D:\幻觉\outputs\heldout2\a2_minieval_raw_heldout2.jsonl' `
  --output 'D:\幻觉\outputs\mma_halumem\a2_minieval_mma_tri_neutral_heldout2.jsonl' `
  --summary-output 'D:\幻觉\outputs\mma_halumem\mma_tri_neutral_controller_summary.md' `
  --mma-repo 'D:\幻觉\github\MMA' `
  --formula-mode tri `
  --source-mode neutral `
  --keep-k 8 `
  --min-memory-score 0.0 `
  --abstain-threshold 0.0
```

这两组是正式可比较 baseline：

```text
mma_st_neutral
mma_tri_neutral
```

---

## 5. 可选：跑 oracle source 上界，但不能进主表

为了诊断 MMA 如果能知道干扰来源会怎样，可以跑一个 oracle 版本：

```powershell
& 'D:\conda_envs\o1\python.exe' 'D:\幻觉\脚本\1.0\mma_halumem\run_mma_halumem_adapter.py' `
  --input 'D:\幻觉\outputs\heldout2\a2_minieval_raw_heldout2.jsonl' `
  --output 'D:\幻觉\outputs\mma_halumem\a2_minieval_mma_tri_oracle_interference_heldout2.jsonl' `
  --summary-output 'D:\幻觉\outputs\mma_halumem\mma_tri_oracle_interference_controller_summary.md' `
  --mma-repo 'D:\幻觉\github\MMA' `
  --formula-mode tri `
  --source-mode oracle_interference `
  --keep-k 8 `
  --min-memory-score 0.0 `
  --abstain-threshold 0.0
```

但报告里必须写：

```text
oracle_interference 使用了 HaluMem 的 interference 诊断标签，
只能作为上界分析，不能作为公平 baseline。
```

---

# 第三阶段：把 MMA 输出接入现有 answer pilot

## 6. 复制 MMA JSONL 到 heldout2 目录

为了让现有 `halumem_answer_pilot.py` 读到新模式，把 MMA 输出复制到 heldout2：

```powershell
Copy-Item `
  'D:\幻觉\outputs\mma_halumem\a2_minieval_mma_st_neutral_heldout2.jsonl' `
  'D:\幻觉\outputs\heldout2\a2_minieval_mma_st_neutral_heldout2.jsonl' `
  -Force

Copy-Item `
  'D:\幻觉\outputs\mma_halumem\a2_minieval_mma_tri_neutral_heldout2.jsonl' `
  'D:\幻觉\outputs\heldout2\a2_minieval_mma_tri_neutral_heldout2.jsonl' `
  -Force
```

---

## 7. 如果 answer_pilot 不支持 MMA mode，做最小补丁

打开：

```text
D:\幻觉\脚本\1.0\a2\halumem_answer_pilot.py
```

如果里面有固定 mode 列表，只增加：

```text
mma_st_neutral
mma_tri_neutral
```

不要改 prompt，不要改 A2，不要改 judge。

如果它是动态读取文件名，就不用改。

---

# 第四阶段：跑回答级比较

## 8. 公平提示比较：correction_aware

这一组用于比较 **上下文构造质量**。所有方法用同一个公平提示。

运行：

```powershell
$env:PYTHONPATH='D:\幻觉\脚本\1.0'

& 'D:\conda_envs\o1\python.exe' -m a2.halumem_answer_pilot `
  --inputs-dir 'D:\幻觉\outputs\heldout2' `
  --modes raw,topk,relevance_top8,mma_st_neutral,mma_tri_neutral,a2 `
  --question-type-limits "Memory Conflict=60,Dynamic Update=40,Memory Boundary=20" `
  --prompt-policy correction_aware `
  --model deepseek-chat `
  --output 'D:\幻觉\outputs\mma_halumem\mma_vs_a2_heldout2_correction_outputs.jsonl'

& 'D:\conda_envs\o1\python.exe' -m a2.judge_answer_pilot `
  --input 'D:\幻觉\outputs\mma_halumem\mma_vs_a2_heldout2_correction_outputs.jsonl' `
  --output 'D:\幻觉\outputs\mma_halumem\mma_vs_a2_heldout2_correction_judged.jsonl' `
  --summary-output 'D:\幻觉\outputs\mma_halumem\mma_vs_a2_heldout2_correction_summary.md' `
  --judge-mode gold_only `
  --model deepseek-chat
```

---

## 9. 系统最终比较：A2 adaptive vs MMA TRI

这一组用于比较“最终系统形态”。

A2 用：

```text
adaptive_a2
```

MMA 先用同一个 `correction_aware`，因为我们目前没有 MMA 官方 HaluMem 专用回答策略。

如果执行者有余力，再新增一个 `mma_reliability` prompt；没有余力就先不做。

最小可接受比较：

```text
MMA_TRI + correction_aware
vs
A2 + adaptive_a2
```

运行 A2 adaptive：

```powershell
& 'D:\conda_envs\o1\python.exe' -m a2.halumem_answer_pilot `
  --inputs-dir 'D:\幻觉\outputs\heldout2' `
  --modes a2 `
  --question-type-limits "Memory Conflict=60,Dynamic Update=40,Memory Boundary=20" `
  --prompt-policy adaptive_a2 `
  --model deepseek-chat `
  --output 'D:\幻觉\outputs\mma_halumem\a2_adaptive_heldout2_outputs.jsonl'

& 'D:\conda_envs\o1\python.exe' -m a2.judge_answer_pilot `
  --input 'D:\幻觉\outputs\mma_halumem\a2_adaptive_heldout2_outputs.jsonl' `
  --output 'D:\幻觉\outputs\mma_halumem\a2_adaptive_heldout2_judged.jsonl' `
  --summary-output 'D:\幻觉\outputs\mma_halumem\a2_adaptive_heldout2_summary.md' `
  --judge-mode gold_only `
  --model deepseek-chat
```

---

# 第五阶段：生成对比报告

## 10. 生成 MMA vs A2 报告

新增文件：

```text
D:\幻觉\outputs\mma_halumem\mma_vs_a2_report.md
```

报告必须包含：

```text
1. 实验目的
2. 为什么不能直接跑 MMA 官方 HaluMem 入口
3. MMA-on-HaluMem 适配方式
4. 是否使用官方 MMA config 权重
5. 是否使用 HaluMem interference 标签
6. Controller-level 对比
7. Answer-level correction_aware 对比
8. A2 adaptive 最终结果
9. MMA 与 A2 的差异解释
10. 结论和下一步
```

主表一：

```text
mode | question_type | n | avg_allowed | allowed_interference | avg_context_tokens | insufficient_rate
```

主表二：

```text
mode | question_type | n | accuracy | hallucination_rate | omission_rate
```

至少包含：

```text
raw
topk
relevance_top8
mma_st_neutral
mma_tri_neutral
a2
a2_adaptive
```

如果跑了 oracle，上界表单独放：

```text
Appendix: oracle_interference diagnostic
```

---

# 特别注意：MMA 的 source credibility 怎么处理

正式对比中，不能这样做：

```text
memory_source == interference → source_score = 0
```

这是不公平的，因为 A2 主实验中没有使用 interference 标签，MMA 也不能用。

正式主结果用：

```text
source_mode = neutral
```

如果要体现 MMA 的 source credibility 能力，可以写：

```text
HaluMem 当前没有真实可用的 source credibility 标注；
因此主实验中 Source 分量置为中性值；
oracle_interference 仅作为诊断上界。
```

这点非常重要，否则 A2 vs MMA 的比较会被质疑标签泄漏。

---

# 本轮验收标准

执行者必须交付：

```text
D:\幻觉\脚本\1.0\mma_halumem\run_mma_halumem_adapter.py
D:\幻觉\outputs\mma_halumem\mma_st_neutral_controller_summary.md
D:\幻觉\outputs\mma_halumem\mma_tri_neutral_controller_summary.md
D:\幻觉\outputs\mma_halumem\mma_vs_a2_heldout2_correction_summary.md
D:\幻觉\outputs\mma_halumem\a2_adaptive_heldout2_summary.md
D:\幻觉\outputs\mma_halumem\mma_vs_a2_report.md
```

如果失败，交付：

```text
D:\幻觉\outputs\mma_halumem\mma_halumem_blocker_report.md
```

blocker report 必须写清楚卡在哪里：

```text
MMA 仓库路径
MMA 依赖
MMA config
raw heldout2 输入
adapter 输出
answer pilot
judge
```

---

最后，把你的关键生成产物复制一份到"D:\幻觉\执行MMA-HulaMem关键产物"