"""Generalize the V1 conflict_correction fix to Dynamic Update + Memory Boundary.

Runs build_adaptive_a2_prompt(record, "v1") on DU (50) and MB (100), judges each
with the unchanged gold_only judge, records which routing branch each record took,
and writes a summary with the MB red-line check (MB C must not drop >3pp vs MC V1 C).
Routing and controller logic are untouched; only the conflict_correction prompt is V1.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from a2.halumem_answer_pilot import (
    build_adaptive_a2_prompt, is_yes_no_question, call_model, load_jsonl,
)
from a2.judge_answer_pilot import build_gold_only_judge_prompt, call_judge

INPUT = Path(r"D:\幻觉\outputs\heldout2\a2_minieval_a2_heldout2.jsonl")
ENV = Path(r"D:\幻觉\github\HaluMem\eval\.env")
OUT = BASE / "outputs"
TYPES = [("Dynamic Update", "du"), ("Memory Boundary", "mb")]
BRANCHES = ["conflict_correction", "normal_qa", "unknown_only"]


def route_branch(record: dict) -> str:
    audit = record.get("audit_log") or {}
    if record.get("answer_policy") == "insufficient_memory":
        return "unknown_only"
    if (bool(audit.get("counterevidence"))
            or is_yes_no_question(record.get("question", ""))
            or record.get("answer_policy") == "answer_with_correction"):
        return "conflict_correction"
    return "normal_qa"


def pct(c: int, n: int) -> float:
    return (c / n) * 100 if n else 0.0


def run_type(client, model, records, tag, timeout, retries) -> None:
    counts, branches = Counter(), Counter()
    ans_p = OUT / f"hallu_fix_{tag}_answers_v1.jsonl"
    jud_p = OUT / f"hallu_fix_{tag}_judged_v1.jsonl"
    with ans_p.open("w", encoding="utf-8") as af, jud_p.open("w", encoding="utf-8") as jf:
        for i, record in enumerate(records, 1):
            branch = route_branch(record)
            branches[branch] += 1
            prompt = build_adaptive_a2_prompt(record, "v1")
            answer = call_model(client, model, prompt, timeout, retries)
            ans = {
                "variant": "v1", "question_type": record["question_type"], "branch": branch,
                "uuid": record.get("uuid"), "session_id": record.get("session_id"),
                "question_id": record.get("question_id"), "question": record["question"],
                "gold_answer": record.get("gold_answer"), "model_answer": answer,
                "answer_policy": record.get("answer_policy"), "audit_log": record.get("audit_log"),
            }
            af.write(json.dumps(ans, ensure_ascii=False) + "\n"); af.flush()
            judge = call_judge(client, model, build_gold_only_judge_prompt(ans), timeout, retries)
            jf.write(json.dumps({**ans, "judge_mode": "gold_only",
                                 "judge_label": judge["label"], "judge_rationale": judge["rationale"]},
                                ensure_ascii=False) + "\n"); jf.flush()
            counts[judge["label"]] += 1
            if i % 10 == 0:
                print(f"[{tag}] {i}/{len(records)} C={counts['correct']} H={counts['hallucination']} O={counts['omission']}")
    n = sum(counts.values())
    print(f"[{tag}] done n={n} C={pct(counts['correct'],n):.2f} H={pct(counts['hallucination'],n):.2f} "
          f"O={pct(counts['omission'],n):.2f} branches={dict(branches)}")


def load_stats(path: Path):
    if not path.exists():
        return None
    recs = [json.loads(l) for l in path.open(encoding="utf-8") if l.strip()]
    return len(recs), Counter(r["judge_label"] for r in recs), Counter(r.get("branch", "") for r in recs)


def mc_v1_reference():
    for label, p in [("run1", OUT / "hallu_fix_judged_v1.jsonl"),
                     ("run2", OUT / "run2" / "hallu_fix_judged_v1.jsonl")]:
        if p.exists():
            recs = [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]
            c = Counter(r["judge_label"] for r in recs)
            n = len(recs)
            yield label, n, pct(c["correct"], n), pct(c["hallucination"], n), pct(c["omission"], n)


def metric_row(tag: str, label: str) -> str:
    s = load_stats(OUT / f"hallu_fix_{tag}_judged_v1.jsonl")
    if not s:
        return f"| {label} | - | - | - | - |"
    n, c, _ = s
    return f"| {label} | {n} | {pct(c['correct'],n):.2f} | {pct(c['hallucination'],n):.2f} | {pct(c['omission'],n):.2f} |"


def branch_row(tag: str, label: str) -> str:
    s = load_stats(OUT / f"hallu_fix_{tag}_judged_v1.jsonl")
    if not s:
        return f"| {label} | - | - | - | - |"
    n, _, b = s
    return (f"| {label} | {n} | {b.get('conflict_correction',0)} "
            f"| {b.get('normal_qa',0)} | {b.get('unknown_only',0)} |")


def write_summary() -> None:
    mc_refs = list(mc_v1_reference())
    mc_c = mc_refs[0][2] if mc_refs else None  # prefer run1 V1 MC C
    mc_src = mc_refs[0][0] if mc_refs else "n/a"

    lines = [
        "# A2 V1-Fix Generalization: Dynamic Update + Memory Boundary",
        "",
        "V1 conflict_correction prompt (only the conflict branch text differs; routing & controller "
        "unchanged). Model deepseek-chat, temperature=0, gold_only judge.",
        "",
        "## C / H / O",
        "",
        "| question_type | n | C (acc) | H (halluc) | O (omission) |",
        "|---|---:|---:|---:|---:|",
        metric_row("du", "Dynamic Update"),
        metric_row("mb", "Memory Boundary"),
        "",
        "### MC V1 reference (prior round, same prompt)",
        "",
        "| run | n | C | H | O |",
        "|---|---:|---:|---:|---:|",
    ]
    for label, n, c, h, o in mc_refs:
        lines.append(f"| MC {label} | {n} | {c:.2f} | {h:.2f} | {o:.2f} |")

    lines += [
        "",
        "## Routing branch distribution (records per branch)",
        "",
        "| question_type | n | conflict_correction | normal_qa | unknown_only |",
        "|---|---:|---:|---:|---:|",
        branch_row("du", "Dynamic Update"),
        branch_row("mb", "Memory Boundary"),
        "",
        "## MB red-line check (C must not drop >3pp vs MC V1 C)",
        "",
    ]
    mb = load_stats(OUT / f"hallu_fix_mb_judged_v1.jsonl")
    if mb and mc_c is not None:
        n, c, _ = mb
        mb_c = pct(c["correct"], n)
        delta = mb_c - mc_c
        held = mb_c >= mc_c - 3.0
        lines.append(
            f"- MC V1 C (ref={mc_src}) = {mc_c:.2f}; MB V1 C = {mb_c:.2f}; ΔC = {delta:+.2f}pp "
            f"(threshold: MB_C >= MC_C - 3) => {'HELD (red line OK)' if held else 'BROKEN (needs MB type-specific strategy)'}"
        )
    else:
        lines.append("- Insufficient data for MB red-line check.")

    du = load_stats(OUT / f"hallu_fix_du_judged_v1.jsonl")
    lines += ["", "## Conclusion", ""]
    if du:
        n, c, _ = du
        du_h = pct(c["hallucination"], n)
        mc_h = mc_refs[0][3] if mc_refs else None
        lines.append(f"- DU V1: H={du_h:.2f} (MC V1 H ref={mc_h:.2f}); "
                     f"{'H stable/lower -> fix generalizes' if (mc_h is not None and du_h <= mc_h + 3) else 'H notably higher -> watch DU'}.")
    if mb and mc_c is not None:
        n, c, _ = mb
        mb_c = pct(c["correct"], n)
        held = mb_c >= mc_c - 3.0
        lines.append(f"- MB red line {'HELD -> V1 can be frozen, proceed to multi-system eval' if held else 'BROKEN -> route MB to a type-specific (e.g. unknown-biased) prompt'}.")
    (OUT / "hallu_fix_du_mb_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"summary={OUT / 'hallu_fix_du_mb_summary.md'}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(INPUT))
    parser.add_argument("--env", default=str(ENV))
    parser.add_argument("--model", default="deepseek-chat")
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--types", default="du,mb")
    parser.add_argument("--summary-only", action="store_true")
    args = parser.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    if args.summary_only:
        write_summary()
        return

    load_dotenv(args.env)
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url=os.getenv("OPENAI_BASE_URL"))
    all_recs = load_jsonl(Path(args.input))
    want = {t.strip() for t in args.types.split(",") if t.strip()}

    for qtype, tag in TYPES:
        if tag not in want:
            continue
        records = [r for r in all_recs if r["question_type"] == qtype]
        print(f"{qtype}: {len(records)} records")
        run_type(client, args.model, records, tag, args.timeout, args.retries)

    write_summary()


if __name__ == "__main__":
    main()
