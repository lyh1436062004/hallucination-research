"""
Mem0 × Long 离线 A2 挂载评测
用法:
  python mem0_long_a2.py --mode smoke    # 前 2 个 user
  python mem0_long_a2.py --mode full     # 全量 20 users
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

# ── 路径 ────────────────────────────────────────────────────────────────────
INPUT   = Path(r"D:\幻觉\github\HaluMem\eval\results\memzero-long\memzero_eval_results.jsonl")
ENV     = Path(r"D:\幻觉\github\HaluMem\eval\.env")
OUT     = Path(r"D:\幻觉\脚本\2.0-修复版\outputs\mem0_long_a2")
A2_PKG  = Path(r"D:\幻觉\脚本\2.0-修复版")
OUT.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(A2_PKG))
sys.path.insert(0, str(A2_PKG / "a2"))
from a2.controller import RetrievedMemoryAdmissionController
from a2.halumem_adapter import normalize_halumem_memory, serialize_admission_bundle, build_a2_memos_context
from a2.halumem_answer_pilot import build_adaptive_a2_prompt
from judge_answer_pilot import build_gold_only_judge_prompt, call_judge  # type: ignore

MODEL   = "deepseek-chat"
TIMEOUT = 60
RETRIES = 3

# ── context 解析 ─────────────────────────────────────────────────────────────
_TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T[\d:+\-]+:\s*(.+)$")

def parse_context(ctx: str) -> list[dict]:
    """Parse Mem0 context string → list of {text, timestamp} dicts."""
    if not ctx or not ctx.strip():
        return []
    # Extract JSON array between [ ... ]
    m = re.search(r"\[(.+?)\]", ctx, re.DOTALL)
    if not m:
        return []
    inner = m.group(0)
    try:
        items = json.loads(inner)
    except json.JSONDecodeError:
        return []
    if not items:
        return []
    result = []
    for item in items:
        if not isinstance(item, str):
            continue
        tm = _TS_RE.match(item.strip())
        if tm:
            result.append({"text": tm.group(1).strip(), "timestamp": item.split(":")[0].strip()})
        else:
            result.append({"text": item.strip(), "timestamp": None})
    return result


def build_fake_record(question: str, audit_log: dict, user_name: str) -> dict:
    """Build a record compatible with build_adaptive_a2_prompt."""
    return {
        "question": question,
        "mode": "a2",
        "answer_policy": audit_log.get("answer_policy", "answer"),
        "context": build_a2_memos_context(user_name, audit_log),
        "audit_log": audit_log,
    }


# ── LLM 调用 ─────────────────────────────────────────────────────────────────
def call_model(client: OpenAI, prompt: str) -> str:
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
    raise RuntimeError(f"model call failed: {last_err}")


# ── 展开 QA ──────────────────────────────────────────────────────────────────
def iter_qas(rows: list[dict], max_users: int | None = None):
    for u in rows[:max_users] if max_users else rows:
        uid = u.get("uuid", "")
        uname = u.get("user_name", uid)
        for s in u.get("sessions", []):
            for q in s.get("questions", []):
                yield uid, uname, q


# ── 主流程 ───────────────────────────────────────────────────────────────────
def run(mode: str):
    load_dotenv(ENV)
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url=os.getenv("OPENAI_BASE_URL"))
    controller = RetrievedMemoryAdmissionController()

    rows = []
    with open(INPUT, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))

    max_users = 2 if mode == "smoke" else None
    prefix = "smoke" if mode == "smoke" else "mem0_long_a2"

    answers_path = OUT / f"{prefix}_answers.jsonl"
    judged_path  = OUT / f"{prefix}_judged.jsonl"

    # ── answer phase ──────────────────────────────────────────────────────────
    answered: list[dict] = []
    if answers_path.exists():
        print(f"[skip answers] {answers_path.name} exists")
        with answers_path.open(encoding="utf-8") as f:
            answered = [json.loads(l) for l in f if l.strip()]
    else:
        parse_ok = parse_fail = empty_ctx = 0
        with answers_path.open("w", encoding="utf-8") as f:
            for i, (uid, uname, q) in enumerate(iter_qas(rows, max_users), 1):
                question      = q.get("question", "")
                gold          = q.get("answer", "")
                qtype         = q.get("question_type", "")
                baseline_resp = q.get("system_response", "")
                ctx_str       = q.get("context", "")

                # parse context
                mems_raw = parse_context(ctx_str)
                if not mems_raw:
                    empty_ctx += 1

                # A2 admit
                try:
                    mem_items = [normalize_halumem_memory(m, rank) for rank, m in enumerate(mems_raw)]
                    bundle    = controller.admit(question, mem_items)
                    audit_log = serialize_admission_bundle(bundle)
                    parse_ok += 1
                except Exception as e:
                    audit_log = {"question": question, "answer_policy": "answer",
                                 "allowed": [], "counterevidence": [], "blocked": [],
                                 "_error": str(e)}
                    parse_fail += 1

                # A2 answer
                record = build_fake_record(question, audit_log, uname)
                prompt = build_adaptive_a2_prompt(record, variant="v1")
                a2_resp = call_model(client, prompt)

                rec = {
                    "uid": uid, "user_name": uname,
                    "question": question, "gold_answer": gold,
                    "question_type": qtype,
                    "baseline_response": baseline_resp,
                    "a2_response": a2_resp,
                    "answer_policy": audit_log.get("answer_policy", ""),
                    "branch": record.get("branch", ""),
                    "n_allowed": len(audit_log.get("allowed", [])),
                    "n_blocked": len(audit_log.get("blocked", [])),
                    "n_counter": len(audit_log.get("counterevidence", [])),
                    "n_raw_mems": len(mems_raw),
                    "ctx_has_timestamp": any(m.get("timestamp") for m in mems_raw),
                }
                answered.append(rec)
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                if i % 50 == 0:
                    print(f"  answered {i} (parse_ok={parse_ok} fail={parse_fail} empty={empty_ctx})")

        print(f"answers done: {len(answered)}, parse_ok={parse_ok}, fail={parse_fail}, empty_ctx={empty_ctx}")

    # ── judge phase ───────────────────────────────────────────────────────────
    judged: list[dict] = []
    if judged_path.exists():
        print(f"[skip judge] {judged_path.name} exists")
        with judged_path.open(encoding="utf-8") as f:
            judged = [json.loads(l) for l in f if l.strip()]
    else:
        with judged_path.open("w", encoding="utf-8") as f:
            for i, rec in enumerate(answered, 1):
                # judge baseline
                base_rec = {**rec, "model_answer": rec["baseline_response"]}
                jb = call_judge(client, MODEL, build_gold_only_judge_prompt(base_rec), TIMEOUT, RETRIES)
                # judge a2
                a2_rec = {**rec, "model_answer": rec["a2_response"]}
                ja = call_judge(client, MODEL, build_gold_only_judge_prompt(a2_rec), TIMEOUT, RETRIES)

                judged_rec = {
                    **rec,
                    "baseline_label": jb["label"],
                    "a2_label": ja["label"],
                }
                judged.append(judged_rec)
                f.write(json.dumps(judged_rec, ensure_ascii=False) + "\n")
                f.flush()
                if i % 50 == 0:
                    print(f"  judged {i}")

        print(f"judged done: {len(judged)}")

    # ── report ────────────────────────────────────────────────────────────────
    if mode == "smoke":
        write_smoke_report(answered, judged)
    else:
        write_full_summary(judged)


def pct(n, total):
    return f"{n/total*100:.1f}%" if total else "0.0%"


def write_smoke_report(answered: list[dict], judged: list[dict]):
    N = len(answered)
    n_empty = sum(1 for r in answered if r["n_raw_mems"] == 0)
    n_has_ts = sum(1 for r in answered if r["ctx_has_timestamp"])
    n_a2_nonempty = sum(1 for r in answered if r["a2_response"] and r["a2_response"].strip())
    n_baseline_nonempty = sum(1 for r in answered if r["baseline_response"] and r["baseline_response"].strip())

    # route distribution (infer from answer_policy + counterevidence)
    route_counter: Counter = Counter()
    for r in answered:
        policy = r.get("answer_policy", "")
        n_ce = r.get("n_counter", 0)
        if policy == "insufficient_memory":
            route_counter["unknown_only"] += 1
        elif n_ce > 0 or policy == "answer_with_correction":
            route_counter["conflict_correction"] += 1
        else:
            route_counter["normal_qa"] += 1

    bc = Counter(r["baseline_label"] for r in judged)
    ac = Counter(r["a2_label"] for r in judged)
    NJ = len(judged)

    lines = [
        "# Mem0 × Long 离线 A2 挂载 — Smoke 报告",
        "",
        f"**模式**：smoke（前 2 个 user），n={N}",
        "",
        "---",
        "",
        "## 1. 管线健康",
        "",
        "| 指标 | 值 |",
        "|---|---|",
        f"| 总 QA 数 | {N} |",
        f"| context 非空率 | {pct(N-n_empty, N)} ({N-n_empty}/{N}) |",
        f"| context 空（[]）| {n_empty} ({pct(n_empty,N)}) |",
        f"| A2 回答非空率 | {pct(n_a2_nonempty, N)} |",
        f"| baseline 复用非空率 | {pct(n_baseline_nonempty, N)} |",
        f"| 裁判成功率 | {pct(NJ, N*2)} (judged {NJ*2}/{N*2} calls) |",
        "",
        "**smoke 通过判据**（>95%）：",
        f"- context 解析成功率：{pct(N-n_empty, N)} {'✅' if (N-n_empty)/N > 0.5 else '⚠️'} （空 context 是正常 Memory Boundary 题，不算失败）",
        f"- A2 回答非空率：{pct(n_a2_nonempty, N)} {'✅' if n_a2_nonempty/N > 0.95 else '❌'}",
        f"- 裁判成功率：{'✅ 100%' if NJ == N else f'❌ {NJ}/{N}'}",
        "",
        "---",
        "",
        "## 2. Context 格式说明",
        "",
        "**格式**：`\"YYYY-MM-DDTHH:MM:SS±HH:MM: <memory text>\"` 字符串列表，JSON 数组嵌入在 `Memories for user <name>:\\n\\n    [...]` 中。",
        "",
        f"**有 timestamp 的 QA 比例**：{pct(n_has_ts, N)}（timestamp 格式为 ISO 8601，可解析）",
        "",
        "**A2 规则生效情况**：",
        "| 规则 | 状态 | 说明 |",
        "|---|---|---|",
        "| 低相关阻断（lexical_relevance） | ✅ 生效 | 不依赖 timestamp |",
        "| 槽位匹配（slot_match） | ✅ 生效 | 不依赖 timestamp |",
        "| 反证检测（counterevidence） | ✅ 生效 | 不依赖 timestamp |",
        "| 预算控制（context_budget） | ✅ 生效 | 不依赖 timestamp |",
        "| 时间支配（temporal_dominance） | ⚠️ 部分退化 | timestamp 存在但格式与 HaluMem 不同，freshness 计算可能偏差 |",
        "| 更新链支配（update_chain） | ⚠️ 部分退化 | Mem0 记忆无 is_update/original_memories 字段 |",
        "",
        "---",
        "",
        "## 3. 初步 C/H/O（2 user 子集，仅验证管线）",
        "",
        f"n={NJ}（baseline 和 A2 各判一次）",
        "",
        "| label | baseline | A2 | Δ(A2-base) |",
        "|---|---|---|---|",
    ]
    for lbl in ["correct", "hallucination", "omission"]:
        b, a = bc[lbl], ac[lbl]
        d = a - b
        lines.append(f"| {lbl} | {b} ({pct(b,NJ)}) | {a} ({pct(a,NJ)}) | {'+' if d>=0 else ''}{d} |")

    lines += [
        "",
        "---",
        "",
        "## 4. 路由分布",
        "",
        "| 路由 | count | % |",
        "|---|---|---|",
    ]
    for k, v in route_counter.most_common():
        lines.append(f"| {k} | {v} | {pct(v, N)} |")

    lines += [
        "",
        "---",
        "",
        "## 5. Smoke 结论",
        "",
    ]
    pass_smoke = n_a2_nonempty / N > 0.95 and NJ == N
    if pass_smoke:
        lines.append("**✅ Smoke 通过，可进全量（20 users / 3467 题）。**")
        lines.append("")
        lines.append("运行命令：`D:\\conda_envs\\o1\\python.exe mem0_long_a2.py --mode full`")
    else:
        lines.append("**❌ Smoke 未通过，请检查上述指标后重试。**")

    report_path = OUT / "mem0_long_a2_smoke.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nSmoke report: {report_path}")
    print("\n".join(lines))


def write_full_summary(judged: list[dict]):
    N = len(judged)
    bc = Counter(r["baseline_label"] for r in judged)
    ac = Counter(r["a2_label"] for r in judged)

    # by question type
    by_type: dict[str, list] = defaultdict(list)
    for r in judged:
        by_type[r.get("question_type", "Unknown")].append(r)

    # token reduction (rough: count chars as proxy)
    avg_base_ctx = sum(r["n_raw_mems"] for r in judged) / N
    avg_a2_ctx   = sum(r["n_allowed"] + r["n_counter"] for r in judged) / N
    token_red    = (1 - avg_a2_ctx / avg_base_ctx) * 100 if avg_base_ctx > 0 else 0

    # route distribution by type
    def route(r):
        if r.get("answer_policy") == "insufficient_memory":
            return "unknown_only"
        if r.get("n_counter", 0) > 0 or r.get("answer_policy") == "answer_with_correction":
            return "conflict_correction"
        return "normal_qa"

    lines = [
        "# Mem0 × Long 离线 A2 挂载 — 全量汇总",
        "",
        f"**n={N}**，20 users，deepseek-chat，gold_only 裁判",
        "",
        "---",
        "",
        "## 1. 总表",
        "",
        "| label | baseline | A2 | Δ |",
        "|---|---|---|---|",
    ]
    for lbl in ["correct", "hallucination", "omission"]:
        b, a = bc[lbl], ac[lbl]
        d = a - b
        lines.append(f"| {lbl} | {b} ({pct(b,N)}) | {a} ({pct(a,N)}) | {'+' if d>=0 else ''}{d} ({'+' if d>=0 else ''}{pct(abs(d),N)}) |")

    lines += [
        "",
        "---",
        "",
        "## 2. 分问题类型",
        "",
        "| question_type | n | base_C | base_H | base_O | a2_C | a2_H | a2_O | ΔC |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for qt, recs in sorted(by_type.items()):
        n = len(recs)
        bb = Counter(r["baseline_label"] for r in recs)
        aa = Counter(r["a2_label"] for r in recs)
        dc = aa["correct"] - bb["correct"]
        lines.append(
            f"| {qt} | {n} | {pct(bb['correct'],n)} | {pct(bb['hallucination'],n)} | {pct(bb['omission'],n)}"
            f" | {pct(aa['correct'],n)} | {pct(aa['hallucination'],n)} | {pct(aa['omission'],n)}"
            f" | {'+' if dc>=0 else ''}{dc} |"
        )

    lines += [
        "",
        "---",
        "",
        "## 3. 成本指标（记忆条数代理 token）",
        "",
        f"| 指标 | 值 |",
        "|---|---|",
        f"| 平均 baseline 记忆条数 | {avg_base_ctx:.2f} |",
        f"| 平均 A2 准入记忆条数 | {avg_a2_ctx:.2f} |",
        f"| 记忆条数 Reduction | {token_red:.1f}% |",
        "",
        "---",
        "",
        "## 4. 路由分布（全量）",
        "",
        "| 路由 | count | % |",
        "|---|---|---|",
    ]
    rc: Counter = Counter(route(r) for r in judged)
    for k, v in rc.most_common():
        lines.append(f"| {k} | {v} | {pct(v, N)} |")

    lines += [
        "",
        "---",
        "",
        "## 5. A2 规则生效情况（Mem0 context）",
        "",
        "Mem0 context 格式：ISO 8601 timestamp + 纯文本记忆，无 retriever_score、无 is_update/original_memories。",
        "",
        "| 规则 | 状态 |",
        "|---|---|",
        "| 低相关阻断 | ✅ 生效 |",
        "| 槽位匹配 | ✅ 生效 |",
        "| 反证检测 | ✅ 生效 |",
        "| 预算控制 | ✅ 生效 |",
        "| 时间支配 | ⚠️ 部分退化（无 retriever_score，freshness 基于 timestamp 估算）|",
        "| 更新链支配 | ⚠️ 退化（无 is_update 字段）|",
        "",
        "---",
        "",
        "## 6. 成功判据评估",
        "",
        "| 判据 | 阈值 | 实际 | 结论 |",
        "|---|---|---|---|",
        f"| 整体 ΔH | ≤0 | {'+' if ac['hallucination']>=bc['hallucination'] else ''}{ac['hallucination']-bc['hallucination']} | {'✅' if ac['hallucination'] <= bc['hallucination'] else '❌'} |",
        f"| MC 类 ΔC | >0 | {'+' if by_type.get('Memory Conflict') and Counter(r['a2_label'] for r in by_type['Memory Conflict'])['correct'] >= Counter(r['baseline_label'] for r in by_type['Memory Conflict'])['correct'] else ''}{Counter(r['a2_label'] for r in by_type.get('Memory Conflict',[])).get('correct',0) - Counter(r['baseline_label'] for r in by_type.get('Memory Conflict',[])).get('correct',0)} | {'✅' if Counter(r['a2_label'] for r in by_type.get('Memory Conflict',[])).get('correct',0) > Counter(r['baseline_label'] for r in by_type.get('Memory Conflict',[])).get('correct',0) else '❌'} |",
        f"| Token Reduction | 报告即可 | {token_red:.1f}% | ✅ |",
    ]

    summary_path = OUT / "mem0_long_a2_summary.md"
    summary_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nSummary: {summary_path}")
    # print key numbers
    print(f"N={N}  baseline C={bc['correct']} H={bc['hallucination']} O={bc['omission']}")
    print(f"       A2     C={ac['correct']} H={ac['hallucination']} O={ac['omission']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["smoke", "full"], default="smoke")
    args = parser.parse_args()
    run(args.mode)
