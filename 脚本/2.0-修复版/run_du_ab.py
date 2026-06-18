"""
DU A/B 实验脚本
- 筛 Dynamic Update 50 条
- 臂A (du_normal_v1) / 臂B (du_normal_v2) 各跑回答 + gold_only 裁判
- 配对流转分析 → du_ab_summary.md
"""
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

# ── 路径 ────────────────────────────────────────────────────────────────────
INPUT = Path(r"D:\幻觉\outputs\heldout2\a2_minieval_a2_heldout2.jsonl")
ENV   = Path(r"D:\幻觉\github\HaluMem\eval\.env")
OUT   = Path(r"D:\幻觉\脚本\2.0-修复版\outputs\du_ab")
OUT.mkdir(parents=True, exist_ok=True)

# ── 导入 prompt 构建函数 ─────────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent / "a2"))
from halumem_answer_pilot import build_normal_memory_qa_prompt
from judge_answer_pilot import build_gold_only_judge_prompt, call_judge, parse_json

MODEL = "deepseek-chat"
TIMEOUT = 60
RETRIES = 3

# ── 工具函数 ─────────────────────────────────────────────────────────────────
def load_du50(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                if r.get("question_type") == "Dynamic Update":
                    rows.append(r)
    assert len(rows) == 50, f"Expected 50 DU rows, got {len(rows)}"
    return rows


def call_answer(client: OpenAI, prompt: str) -> str:
    last_err = None
    for attempt in range(1, RETRIES + 1):
        try:
            resp = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                max_tokens=128,
                timeout=TIMEOUT,
            )
            return resp.choices[0].message.content or ""
        except Exception as e:
            last_err = e
            time.sleep(min(2 * attempt, 10))
    raise RuntimeError(f"answer call failed: {last_err}")


def run_arm(client: OpenAI, rows: list[dict], variant: str, answers_path: Path, judged_path: Path):
    """Run one arm: answer + judge, write both jsonl files."""
    answered = []

    # ── answer phase ──
    if answers_path.exists():
        print(f"  [skip answer] {answers_path.name} already exists")
        with answers_path.open(encoding="utf-8") as f:
            answered = [json.loads(l) for l in f if l.strip()]
    else:
        with answers_path.open("w", encoding="utf-8") as f:
            for i, row in enumerate(rows, 1):
                prompt = build_normal_memory_qa_prompt(row, variant)
                answer = call_answer(client, prompt)
                rec = {
                    "variant": variant,
                    "question_type": row["question_type"],
                    "uuid": row.get("uuid"),
                    "session_id": row.get("session_id"),
                    "question_id": row.get("question_id"),
                    "question": row["question"],
                    "gold_answer": row.get("gold_answer"),
                    "model_answer": answer,
                    "answer_policy": row.get("answer_policy"),
                    "context": row.get("context"),
                    "audit_log": row.get("audit_log"),
                }
                answered.append(rec)
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                if i % 10 == 0:
                    print(f"  answered {i}/50")
        print(f"  answers written: {answers_path.name}")

    # ── judge phase ──
    judged = []
    if judged_path.exists():
        print(f"  [skip judge] {judged_path.name} already exists")
        with judged_path.open(encoding="utf-8") as f:
            judged = [json.loads(l) for l in f if l.strip()]
    else:
        with judged_path.open("w", encoding="utf-8") as f:
            for i, rec in enumerate(answered, 1):
                j = call_judge(client, MODEL, build_gold_only_judge_prompt(rec), TIMEOUT, RETRIES)
                judged_rec = {**rec, "judge_mode": "gold_only", "judge_label": j["label"], "judge_rationale": j["rationale"]}
                judged.append(judged_rec)
                f.write(json.dumps(judged_rec, ensure_ascii=False) + "\n")
                f.flush()
                if i % 10 == 0:
                    print(f"  judged {i}/50")
        print(f"  judged written: {judged_path.name}")

    return judged


def pct(n, total):
    return f"{n/total*100:.1f}%" if total else "0.0%"


def build_summary(v1_judged: list[dict], v2_judged: list[dict]) -> str:
    N = 50
    c1 = Counter(r["judge_label"] for r in v1_judged)
    c2 = Counter(r["judge_label"] for r in v2_judged)

    # pair by position (same order, same 50 rows)
    pairs = list(zip(v1_judged, v2_judged))

    # flow table
    flow: dict[tuple, list] = {}
    for r1, r2 in pairs:
        key = (r1["judge_label"], r2["judge_label"])
        flow.setdefault(key, []).append((r1, r2))

    def flow_n(a, b):
        return len(flow.get((a, b), []))

    labels = ["correct", "hallucination", "omission"]

    lines = [
        "# DU A/B 实验汇总",
        "",
        f"**输入**：`a2_minieval_a2_heldout2.jsonl` Dynamic Update，n=50",
        f"**模型**：deepseek-chat，temperature=0",
        f"**裁判**：gold_only",
        "",
        "---",
        "",
        "## 1. 两臂 C/H/O 分布",
        "",
        "| label | v1 (baseline) | v2 (时间态综合) | Δ(v2-v1) |",
        "|---|---|---|---|",
    ]
    for lbl in labels:
        n1, n2 = c1[lbl], c2[lbl]
        delta = n2 - n1
        sign = "+" if delta > 0 else ""
        lines.append(f"| {lbl} | {n1} ({pct(n1,N)}) | {n2} ({pct(n2,N)}) | {sign}{delta} ({sign}{pct(abs(delta),N) if delta else '0.0%'}) |")
    lines += [
        "",
        "---",
        "",
        "## 2. 配对流转表（v1 → v2）",
        "",
        "| v1 \\ v2 | correct | hallucination | omission | total |",
        "|---|---|---|---|---|",
    ]
    for lbl1 in labels:
        row_vals = [str(flow_n(lbl1, lbl2)) for lbl2 in labels]
        total = sum(flow_n(lbl1, lbl2) for lbl2 in labels)
        lines.append(f"| {lbl1} | " + " | ".join(row_vals) + f" | {total} |")
    col_totals = [str(sum(flow_n(l1, l2) for l1 in labels)) for l2 in labels]
    lines.append("| **total** | " + " | ".join(col_totals) + f" | {N} |")

    # key flows
    o2c = flow_n("omission", "correct")
    o2h = flow_n("omission", "hallucination")
    h2c = flow_n("hallucination", "correct")
    c2h = flow_n("correct", "hallucination")
    c2o = flow_n("correct", "omission")
    net = (o2c + h2c) - (c2h + c2o + o2h)

    lines += [
        "",
        "### 关键流转",
        "",
        "| 流转 | 条数 | 含义 |",
        "|---|---|---|",
        f"| omission→correct | **{o2c}** | 目标：救回 |",
        f"| omission→hallucination | **{o2h}** | 恶化：弃答变幻觉 |",
        f"| hallucination→correct | **{h2c}** | 顺带修好 |",
        f"| correct→hallucination | **{c2h}** | 打坏 baseline |",
        f"| correct→omission | **{c2o}** | 打坏 baseline |",
        f"| **净流转** | **{'+' if net>=0 else ''}{net}** | (救回) - (恶化) |",
        "",
        "---",
        "",
        "## 3. 成功判据评估",
        "",
        f"| 判据 | 阈值 | 实际 | 结论 |",
        "|---|---|---|---|",
        f"| ΔC | ≥+4pp | {'+' if c2[lbl]>=c1[lbl] else ''}{c2['correct']-c1['correct']} ({pct(abs(c2['correct']-c1['correct']),N)}) | {'✅ 达标' if c2['correct']-c1['correct'] >= 2 else '❌ 未达标'} |",
        f"| ΔH | ≤+3pp | {'+' if c2['hallucination']>=c1['hallucination'] else ''}{c2['hallucination']-c1['hallucination']} ({pct(abs(c2['hallucination']-c1['hallucination']),N)}) | {'✅ 可控' if c2['hallucination']-c1['hallucination'] <= 1 else ('⚠️ 超阈值' if c2['hallucination']-c1['hallucination'] <= 3 else '❌ 超阈值')} |",
        f"| 净流转 | >0 | {'+' if net>=0 else ''}{net} | {'✅ 正向' if net > 0 else '❌ 负向'} |",
        "",
        "---",
        "",
        "## 4. 恶化案例明细（omission→hallucination 和 correct→其它）",
        "",
    ]

    bad_cases = []
    for key in [("omission", "hallucination"), ("correct", "hallucination"), ("correct", "omission")]:
        for r1, r2 in flow.get(key, []):
            bad_cases.append((key, r1, r2))

    if not bad_cases:
        lines.append("无恶化案例。")
    else:
        for i, (key, r1, r2) in enumerate(bad_cases, 1):
            lines += [
                f"### 恶化案例 #{i}  [{key[0]}→{key[1]}]",
                f"",
                f"- **question**: {r1['question']}",
                f"- **gold_answer**: {r1['gold_answer']}",
                f"- **v1 answer**: {r1['model_answer']}",
                f"- **v2 answer**: {r2['model_answer']}",
                f"",
            ]

    lines += [
        "---",
        "",
        "## 5. 结论",
        "",
    ]
    if c2["correct"] - c1["correct"] >= 2 and c2["hallucination"] - c1["hallucination"] <= 3 and net > 0:
        lines.append("**→ du_normal_v2 达标，建议 DU 单独使用 v2 变体。**")
    elif c2["correct"] - c1["correct"] >= 2 and c2["hallucination"] - c1["hallucination"] > 3:
        lines.append("**→ C 提升但 H 超阈值，存在权衡，由指挥官定夺。**")
    else:
        lines.append("**→ C 未显著提升或净流转为负，DU 定为 V0.5 limitation，prompt 层救不动，进多系统评测。**")

    return "\n".join(lines)


def main():
    load_dotenv(ENV)
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL"),
    )

    rows = load_du50(INPUT)
    print(f"Loaded {len(rows)} DU rows")

    print("\n=== Arm A: du_normal_v1 ===")
    v1_judged = run_arm(
        client, rows, "du_normal_v1",
        OUT / "du_ab_answers_v1.jsonl",
        OUT / "du_ab_judged_v1.jsonl",
    )

    print("\n=== Arm B: du_normal_v2 ===")
    v2_judged = run_arm(
        client, rows, "du_normal_v2",
        OUT / "du_ab_answers_v2.jsonl",
        OUT / "du_ab_judged_v2.jsonl",
    )

    summary = build_summary(v1_judged, v2_judged)
    summary_path = OUT / "du_ab_summary.md"
    summary_path.write_text(summary, encoding="utf-8")
    print(f"\nSummary written: {summary_path}")


if __name__ == "__main__":
    main()
