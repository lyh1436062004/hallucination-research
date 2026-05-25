from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(r"D:\幻觉")
HELDOUT2 = ROOT / "outputs" / "heldout2"
OUT = ROOT / "outputs" / "mma_halumem"


def read_jsonl(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def pct(num: int, den: int) -> str:
    if den == 0:
        return "0.00%"
    return f"{num / den * 100:.2f}%"


def avg(values: list[float]) -> float:
    if not values:
        return 0.0
    return sum(values) / len(values)


def token_count(text: str | None) -> int:
    return len(re.findall(r"[a-zA-Z0-9_]+", str(text or "").lower()))


def md_table(headers: list[str], rows: list[dict]) -> str:
    numeric = {
        "n",
        "avg_allowed",
        "allowed_interference",
        "avg_context_tokens",
        "insufficient_rate",
        "accuracy",
        "hallucination_rate",
        "omission_rate",
    }
    aligns = ["---:" if h in numeric else "---" for h in headers]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(aligns) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(row[h]) for h in headers) + " |")
    return "\n".join(lines)


def controller_rows(modes: list[str]) -> list[dict]:
    rows: list[dict] = []
    for mode in modes:
        base_dir = OUT if mode.startswith("mma_tri_oracle") else HELDOUT2
        path = base_dir / f"a2_minieval_{mode}_heldout2.jsonl"
        records = read_jsonl(path)
        by_type: dict[str, list[dict]] = {}
        for record in records:
            by_type.setdefault(str(record.get("question_type")), []).append(record)

        for qtype, items in sorted(by_type.items()):
            n = len(items)
            rows.append(
                {
                    "mode": mode,
                    "question_type": qtype,
                    "n": n,
                    "avg_allowed": f"{avg([float(x.get('allowed_count') or 0) for x in items]):.2f}",
                    "allowed_interference": sum(int(x.get("allowed_interference") or 0) for x in items),
                    "avg_context_tokens": f"{avg([token_count(x.get('context')) for x in items]):.1f}",
                    "insufficient_rate": pct(
                        sum(1 for x in items if x.get("answer_policy") == "insufficient_memory"),
                        n,
                    ),
                }
            )
    return rows


def judge_kind(label: str | None) -> str:
    value = str(label or "").lower()
    if "correct" in value:
        return "correct"
    if "halluc" in value:
        return "hallucination"
    if "omission" in value or "insufficient" in value:
        return "omission"
    return "unknown"


def answer_rows(path: Path, alias_mode: str | None = None) -> list[dict]:
    records = read_jsonl(path)
    if alias_mode:
        records = [{**record, "mode": alias_mode} for record in records]

    by_group: dict[tuple[str, str], list[dict]] = {}
    for record in records:
        key = (str(record.get("mode")), str(record.get("question_type")))
        by_group.setdefault(key, []).append(record)

    rows: list[dict] = []
    for (mode, qtype), items in sorted(by_group.items()):
        n = len(items)
        rows.append(
            {
                "mode": mode,
                "question_type": qtype,
                "n": n,
                "accuracy": pct(sum(1 for x in items if judge_kind(x.get("judge_label")) == "correct"), n),
                "hallucination_rate": pct(
                    sum(1 for x in items if judge_kind(x.get("judge_label")) == "hallucination"),
                    n,
                ),
                "omission_rate": pct(sum(1 for x in items if judge_kind(x.get("judge_label")) == "omission"), n),
            }
        )
    return rows


def main() -> None:
    controller = controller_rows(["raw", "topk", "relevance_top8", "mma_st_neutral", "mma_tri_neutral", "a2"])
    oracle = controller_rows(["mma_tri_oracle_interference"])
    correction = answer_rows(OUT / "mma_vs_a2_heldout2_correction_judged.jsonl")
    adaptive = answer_rows(OUT / "a2_adaptive_heldout2_judged.jsonl", "a2_adaptive")
    all_answers = correction + adaptive

    controller_table = md_table(
        [
            "mode",
            "question_type",
            "n",
            "avg_allowed",
            "allowed_interference",
            "avg_context_tokens",
            "insufficient_rate",
        ],
        controller,
    )
    correction_table = md_table(
        ["mode", "question_type", "n", "accuracy", "hallucination_rate", "omission_rate"],
        correction,
    )
    answer_table = md_table(
        ["mode", "question_type", "n", "accuracy", "hallucination_rate", "omission_rate"],
        all_answers,
    )
    oracle_table = md_table(
        [
            "mode",
            "question_type",
            "n",
            "avg_allowed",
            "allowed_interference",
            "avg_context_tokens",
            "insufficient_rate",
        ],
        oracle,
    )

    report = f"""# MMA-on-HaluMem vs A2 heldout2 report

## 1. 实验目的

本轮目标是新增一个 MMA-on-HaluMem baseline：在不修改 A2 controller、不修改 A2-v0.4 结果、不运行 MMA-Bench 的前提下，用 MMA 的 Source / Time / Consensus 记忆可靠性思路，对 HaluMem 已有 raw 检索结果做检索后重排和上下文构造，然后在相同问题、相同检索结果、相同回答模型、相同 judge 下与 A2-v0.4 比较。

本次回答模型和 judge 模型均为 `deepseek-chat`，没有使用 fast/flash 模式。

## 2. 为什么不能直接跑 MMA 官方 HaluMem 入口

MMA 官方仓库提供 Agent framework 和 MMA-Bench，并有 FEVER / LOCOMO 等公共评测入口，但没有 HaluMem adapter。HaluMem 本轮比较需要固定已有 HaluMem raw retrieval，并在 retrieval 后、context 前构造新上下文。因此本轮新增 adapter，而不是硬改官方 LOCOMO 入口或运行 MMA-Bench。

## 3. MMA-on-HaluMem 适配方式

适配脚本路径：`D:\\幻觉\\脚本\\1.0\\mma_halumem\\run_mma_halumem_adapter.py`。

输入为 `D:\\幻觉\\outputs\\heldout2\\a2_minieval_raw_heldout2.jsonl`。adapter 从每条记录的 `audit_log.allowed / counterevidence / blocked` 中恢复同一批 proxy retrieved memories，按 MMA-style Source / Time / Consensus 打分，保留 top-k 作为 `allowed`，并输出兼容 `a2.halumem_answer_pilot` 的 JSONL。

正式 baseline：

- `mma_st_neutral`: Source + Time。
- `mma_tri_neutral`: Source + Time + Consensus。

## 4. 是否使用官方 MMA config 权重

使用了。路径检查显示 `D:\\幻觉\\github\\MMA\\MMA\\configs\\confidence_v2.yaml` 存在，adapter 读取该配置。

本次运行记录的权重为：

- `mma_st_neutral`: `w_s=0.5294117647`, `w_t=0.4705882353`, `w_c=0.0`, `time_half_life_days=30.0`。
- `mma_tri_neutral`: `w_s=0.45`, `w_t=0.40`, `w_c=0.15`, `time_half_life_days=30.0`。

## 5. 是否使用 HaluMem interference 标签

正式比较没有使用 HaluMem 的 `memory_source=interference` 作为 source credibility。正式 baseline 均使用 `source_mode=neutral`。

原因是 `memory_source=interference` 是 HaluMem 诊断标签，不是现实可用的 source credibility 标注；主实验使用它会造成标签泄漏。`oracle_interference` 只作为诊断上界，不能作为公平 baseline。

## 6. Controller-level 对比

{controller_table}

观察：`raw` 平均保留约 20 条记忆，干扰记忆进入上下文的数量最高；`topk`、`relevance_top8`、MMA 和 A2 都把上下文压到较小规模。MMA-ST/MMA-TRI 在 source neutral 下不会识别 HaluMem interference，只能通过时间和共识重排，因此 controller 层能降 token，但不能像 A2 一样显式做过时值、冲突值和问题槽位约束。

## 7. Answer-level correction_aware 对比

所有方法使用同一 `correction_aware` prompt-policy、同一 `deepseek-chat` 回答模型、同一 `gold_only` judge。

{correction_table}

观察：`mma_st_neutral` 在 Memory Boundary 上达到 90.00%，是本组最高；在 Memory Conflict 上为 43.33%，略高于 correction-aware A2 的 41.67%，但低于 `topk` / `relevance_top8` 的 48.33%。`mma_tri_neutral` 在 Dynamic Update 和 Memory Conflict 上较弱，说明 Consensus 分量在 HaluMem 这种干扰构造里未必天然有利，尤其在没有真实 source credibility 的情况下，可能强化相似但错误的记忆簇。

## 8. A2 adaptive 最终结果

A2 最终系统形态使用 `adaptive_a2` prompt-policy；MMA-TRI 暂无 HaluMem 专用回答策略，因此用 `correction_aware` 作为最小公平比较。

{answer_table}

关键对比：

- Memory Conflict：`a2_adaptive` 为 70.00%，明显高于 `mma_tri_neutral` 的 36.67%。
- Memory Boundary：`a2_adaptive` 为 85.00%，高于 `mma_tri_neutral` 的 80.00%，略低于 `mma_st_neutral` 的 90.00%。
- Dynamic Update：`a2_adaptive` 为 17.50%，高于 `mma_tri_neutral` 的 7.50%，但低于 correction-aware A2 的 22.50%。

需要注意：`a2_adaptive` 在 Dynamic Update 和 Memory Conflict 的 hallucination_rate 分别为 25.00% 和 15.00%，高于 `mma_tri_neutral`；它通过更主动地利用 admissible memory 提升正确率，同时承担更高误答风险。

## 9. MMA 与 A2 的差异解释

MMA-on-HaluMem 本轮主要是可靠性重排：Source 在主实验中被置为 neutral，Time 偏好新记忆，Consensus 偏好与其他记忆相似的内容。这个机制适合做检索后记忆优先级排序，但它不知道 HaluMem 的问题槽位、当前性需求、旧值被新值覆盖、反事实干扰来源等任务结构。

A2-v0.4 是后检索 admissibility control：它把 relevance、reliability、admissibility 分开，并根据查询需求对记忆执行 accept / downweight / quarantine / abstain 等动作。这个机制在 Memory Conflict 中更直接地处理“旧值/冲突值/当前值”问题，因此最终 `adaptive_a2` 在 Memory Conflict 上优势最大。

MMA-ST 在 Memory Boundary 表现强，说明简化的 Source+Time 重排对“不应过度回答”的边界类问题有一定帮助；但在 Dynamic Update 和 Memory Conflict 上，缺少槽位级覆盖与冲突规则会限制效果。

## 10. 结论和下一步

结论：本轮已经得到可复现的 MMA-on-HaluMem baseline。正式公平 baseline 是 `mma_st_neutral` 和 `mma_tri_neutral`；`oracle_interference` 只能放入附录。整体上，MMA-ST 有边界问题优势，MMA-TRI 没有超过 A2；最终系统形态中，A2 adaptive 在 Memory Conflict 上明显更强。

下一步建议：

1. 给 MMA-on-HaluMem 增加非 oracle 的 source credibility 特征，例如真实 event_source、用户/系统来源、记忆写入者或可信度元数据。
2. 为 MMA 单独设计 `mma_reliability` prompt-policy，让回答模型理解 MMA score 的含义，而不是只用通用 correction-aware prompt。
3. 对 `a2_adaptive` 的高 hallucination_rate 做风险控制，尤其是 Dynamic Update 与 Memory Conflict。

## Appendix: oracle_interference diagnostic

`oracle_interference` 使用了 HaluMem 的 interference 诊断标签，只能作为上界分析，不能作为公平 baseline。

{oracle_table}
"""
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "mma_vs_a2_report.md").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
