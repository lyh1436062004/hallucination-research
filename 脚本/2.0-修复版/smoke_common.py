"""
4 系统 smoke 共享模块：
- A2 挂载（context 解析 → admit → V1 adaptive answer）
- gold_only 裁判
- 诊断报告生成（context 格式探针 + A2 行为 + C/H/O + 管线健康）

使用前各 runner 必须：
1. os.environ['OPENAI_API_KEY'] = <本系统deepseek key>
2. 在 import 任何 HaluMem eval 模块（含 llms）之前完成 set
3. import 本模块后调用 build_a2_response / call_judge / write_diag
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

# A2 包路径
_A2_PKG = Path(r"D:\幻觉\脚本\2.0-修复版")
if str(_A2_PKG) not in sys.path:
    sys.path.insert(0, str(_A2_PKG))
if str(_A2_PKG / "a2") not in sys.path:
    sys.path.insert(0, str(_A2_PKG / "a2"))

from a2.controller import RetrievedMemoryAdmissionController
from a2.halumem_adapter import (
    normalize_halumem_memory,
    serialize_admission_bundle,
    build_a2_memos_context,
)
from a2.halumem_answer_pilot import build_adaptive_a2_prompt
from judge_answer_pilot import build_gold_only_judge_prompt, call_judge as _call_judge_raw  # type: ignore

from openai import OpenAI

# ── deepseek client（通过当前 OPENAI_API_KEY） ────────────────────────────────
def make_client() -> OpenAI:
    return OpenAI(
        api_key=os.environ["OPENAI_API_KEY"],
        base_url=os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com"),
    )

MODEL = "deepseek-chat"
TIMEOUT = 60
RETRIES = 3


# ── context 解析：返回 list[{text, timestamp(opt), score(opt)}] ─────────────
def parse_context_lines(ctx: str, prefix_strip: tuple[str, ...] = ()) -> list[dict]:
    """通用：按行分割，去前缀（'- ' 等），过滤空行/标记行。"""
    if not ctx or not ctx.strip():
        return []
    items = []
    for line in ctx.splitlines():
        s = line.strip()
        if not s:
            continue
        if s in {"[]", "FACTS:", "ENTITIES:"} or s.startswith("Memories for user"):
            continue
        for p in prefix_strip:
            if s.startswith(p):
                s = s[len(p):].strip()
                break
        if s.startswith("<") and s.endswith(">"):
            continue
        items.append({"text": s, "timestamp": None, "score": None})
    return items


def parse_context_json_array(ctx: str) -> list[dict]:
    """Mem0 风格：JSON 数组嵌入字符串中。"""
    if not ctx or "[" not in ctx:
        return []
    m = re.search(r"\[.*?\]", ctx, re.DOTALL)
    if not m:
        return []
    try:
        items = json.loads(m.group(0))
    except json.JSONDecodeError:
        return []
    out = []
    ts_re = re.compile(r"^([\d:T+\-]+):\s*(.+)$")
    for it in items:
        if not isinstance(it, str):
            continue
        tm = ts_re.match(it.strip())
        if tm:
            out.append({"text": tm.group(2).strip(), "timestamp": tm.group(1), "score": None})
        else:
            out.append({"text": it.strip(), "timestamp": None, "score": None})
    return out


# ── 检测 context 是否含 timestamp/score 标记 ────────────────────────────────
def detect_ctx_signals(raw_ctx: str, parsed_mems: list[dict]) -> dict:
    has_ts_field = any(m.get("timestamp") for m in parsed_mems)
    has_iso = bool(re.search(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", raw_ctx or ""))
    has_human_date = bool(re.search(r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2},\s*\d{4}", raw_ctx or ""))
    has_score = bool(re.search(r"\b(score|similarity|distance)\b\s*[=:]\s*[\d.]+", raw_ctx or "", re.IGNORECASE))
    avg_len = sum(len(m["text"]) for m in parsed_mems) / max(len(parsed_mems), 1)
    return {
        "ctx_has_timestamp": has_ts_field or has_iso or has_human_date,
        "ctx_has_score": has_score,
        "avg_mem_len": round(avg_len, 1),
        "is_long_sentence": avg_len > 50,
    }


# ── A2 挂载：返回 (a2_response, audit_log, diag) ────────────────────────────
def run_a2_pipeline(
    client: OpenAI,
    controller: RetrievedMemoryAdmissionController,
    user_name: str,
    question: str,
    parsed_memories: list[dict],
) -> tuple[str, dict, dict]:
    mem_items = [normalize_halumem_memory(m, rank) for rank, m in enumerate(parsed_memories)]
    bundle = controller.admit(question, mem_items)
    audit_log = serialize_admission_bundle(bundle)

    # 构造可输入到 build_adaptive_a2_prompt 的伪记录
    record = {
        "question": question,
        "mode": "a2",
        "answer_policy": audit_log.get("answer_policy", "answer"),
        "context": build_a2_memos_context(user_name, audit_log),
        "audit_log": audit_log,
    }
    prompt = build_adaptive_a2_prompt(record, variant="v1")
    a2_response = call_chat(client, prompt)

    # 路由判定
    policy = audit_log.get("answer_policy", "")
    if policy == "insufficient_memory":
        route = "unknown_only"
    elif audit_log.get("counterevidence") or policy == "answer_with_correction":
        route = "conflict_correction"
    else:
        route = "normal_qa"

    diag = {
        "n_raw_mems": len(parsed_memories),
        "n_allowed": len(audit_log.get("allowed", [])),
        "n_blocked": len(audit_log.get("blocked", [])),
        "n_counter": len(audit_log.get("counterevidence", [])),
        "answer_policy": policy,
        "route": route,
    }
    return a2_response, audit_log, diag


def call_chat(client: OpenAI, prompt: str, max_tokens: int = 128) -> str:
    last_err = None
    for attempt in range(1, RETRIES + 1):
        try:
            resp = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                max_tokens=max_tokens,
                timeout=TIMEOUT,
            )
            return resp.choices[0].message.content or ""
        except Exception as e:
            last_err = e
            time.sleep(min(2 * attempt, 10))
    raise RuntimeError(f"chat call failed: {last_err}")


def call_judge(client: OpenAI, question: str, gold: str, model_answer: str) -> dict:
    rec = {"question": question, "gold_answer": gold, "model_answer": model_answer}
    prompt = build_gold_only_judge_prompt(rec)
    return _call_judge_raw(client, MODEL, prompt, TIMEOUT, RETRIES)


# ── 诊断报告 ────────────────────────────────────────────────────────────────
def pct(n, total):
    return f"{n/total*100:.1f}%" if total else "0.0%"


def write_diag(
    system_name: str,
    out_dir: Path,
    judged: list[dict],
    pipeline_stats: dict,
    sample_contexts: list[tuple[str, str]],  # [(question, raw_ctx_truncated_400)]
):
    """写诊断报告到 out_dir / smoke_<system>_diag.md"""
    N = len(judged)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 全阻断率
    n_full_block = sum(1 for r in judged if r["n_allowed"] == 0 and r["n_counter"] == 0)
    n_full_block_with_raw = sum(1 for r in judged if r["n_allowed"] == 0 and r["n_counter"] == 0 and r["n_raw_mems"] > 0)

    # 路由分布
    route_c = Counter(r["route"] for r in judged)

    # ctx 信号比例
    n_has_ts = sum(1 for r in judged if r.get("ctx_has_timestamp"))
    n_has_score = sum(1 for r in judged if r.get("ctx_has_score"))
    avg_mem_len = sum(r.get("avg_mem_len", 0) for r in judged) / max(N, 1)

    # baseline / a2 C/H/O
    bc = Counter(r["baseline_label"] for r in judged)
    ac = Counter(r["a2_label"] for r in judged)

    # 配对流转
    pair = Counter((r["baseline_label"], r["a2_label"]) for r in judged)

    # 按 question_type 分
    by_type = defaultdict(list)
    for r in judged:
        by_type[r.get("question_type", "Unknown")].append(r)

    lines = [
        f"# {system_name} × Medium Smoke 诊断（前 2 user）",
        "",
        f"**n={N}** | deepseek-chat key prefix={pipeline_stats.get('key_prefix','?')}",
        "",
        "---",
        "",
        "## 1. Context 格式探针",
        "",
        "| 信号 | 值 |",
        "|---|---|",
        f"| 含 timestamp 的 QA 比例 | {pct(n_has_ts, N)} |",
        f"| 含 retriever_score 标记 | {pct(n_has_score, N)} |",
        f"| 平均记忆字符长度 | {avg_mem_len:.1f} |",
        f"| 记忆粒度 | {'长句（>50字符）' if avg_mem_len > 50 else '短点（≤50字符）'} |",
        "",
        "**Context 样本（截断 400 字符）**：",
        "",
    ]
    for i, (q, ctx_t) in enumerate(sample_contexts[:3], 1):
        lines += [
            f"### 样本 #{i}",
            f"- question: {q}",
            "- raw context:",
            "```",
            ctx_t,
            "```",
            "",
        ]

    lines += [
        "---",
        "",
        "## 2. A2 行为",
        "",
        "| 指标 | 值 |",
        "|---|---|",
        f"| 全阻断率（n_allowed=0 且 n_counter=0） | {pct(n_full_block, N)} ({n_full_block}/{N}) |",
        f"| 其中 raw 非空（A2 主动清空） | {n_full_block_with_raw} |",
        f"| 平均 raw 记忆数 | {sum(r['n_raw_mems'] for r in judged)/max(N,1):.2f} |",
        f"| 平均 A2 allowed | {sum(r['n_allowed'] for r in judged)/max(N,1):.2f} |",
        f"| 平均 A2 blocked | {sum(r['n_blocked'] for r in judged)/max(N,1):.2f} |",
        f"| 平均 A2 counter | {sum(r['n_counter'] for r in judged)/max(N,1):.2f} |",
        "",
        "### 路由分布",
        "",
        "| 路由 | count | % |",
        "|---|---|---|",
    ]
    for k, v in route_c.most_common():
        lines.append(f"| {k} | {v} | {pct(v, N)} |")

    lines += [
        "",
        "---",
        "",
        "## 3. 初步 C/H/O（仅诊断）",
        "",
        "| label | baseline | A2 | Δ |",
        "|---|---|---|---|",
    ]
    for lbl in ["correct", "hallucination", "omission"]:
        b, a = bc[lbl], ac[lbl]
        d = a - b
        lines.append(f"| {lbl} | {b} ({pct(b,N)}) | {a} ({pct(a,N)}) | {'+' if d>=0 else ''}{d} |")

    lines += [
        "",
        "### 配对流转（baseline → A2）",
        "",
        "| 流转 | count |",
        "|---|---|",
    ]
    for (a, b), v in sorted(pair.items()):
        if v:
            lines.append(f"| {a} → {b} | {v} |")

    lines += [
        "",
        "### 分 question_type",
        "",
        "| qtype | n | base_C | base_H | base_O | a2_C | a2_H | a2_O |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for qt, recs in sorted(by_type.items()):
        n = len(recs)
        bbc = Counter(r["baseline_label"] for r in recs)
        aac = Counter(r["a2_label"] for r in recs)
        lines.append(
            f"| {qt} | {n} | {pct(bbc['correct'],n)} | {pct(bbc['hallucination'],n)} | {pct(bbc['omission'],n)}"
            f" | {pct(aac['correct'],n)} | {pct(aac['hallucination'],n)} | {pct(aac['omission'],n)} |"
        )

    lines += [
        "",
        "---",
        "",
        "## 4. 管线健康",
        "",
        "| 指标 | 值 |",
        "|---|---|",
    ]
    for k, v in pipeline_stats.items():
        lines.append(f"| {k} | {v} |")

    out_path = out_dir / f"smoke_{system_name.lower()}_diag.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[diag] -> {out_path}")
    return out_path


# ── 数据加载 ────────────────────────────────────────────────────────────────
MEDIUM_PATH = Path(r"D:\幻觉\github\HaluMem\data\HaluMem-Medium.jsonl")

def load_medium_first2() -> list[dict]:
    users = []
    with MEDIUM_PATH.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                users.append(json.loads(line))
            if len(users) >= 2:
                break
    return users


def extract_user_name(persona_info: str) -> str:
    m = re.search(r"Name:\s*(.*?);\s*Gender:", persona_info)
    if m:
        return m.group(1).strip()
    raise ValueError("name not found")
