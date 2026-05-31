"""A2 hallucination-fix experiment runner.

Generates conflict_correction prompt variants V0-V3 on the 100 Memory Conflict
records, judges each with the unchanged gold_only judge, and summarizes C/H/O
vs the V0 baseline. Only the conflict_correction prompt text differs across
variants; routing and controller logic are untouched.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from dotenv import load_dotenv
import os
from openai import OpenAI

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from a2.halumem_answer_pilot import build_adaptive_a2_prompt, call_model, load_jsonl
from a2.judge_answer_pilot import build_gold_only_judge_prompt, call_judge

DEFAULT_INPUT = Path(r"D:\幻觉\outputs\heldout2\a2_minieval_a2_heldout2.jsonl")
DEFAULT_ENV = Path(r"D:\幻觉\github\HaluMem\eval\.env")
OUT_DIR = BASE / "outputs"
VARIANTS = ["v0", "v1", "v2", "v3"]


def pct(count: int, total: int) -> float:
    return (count / total) * 100 if total else 0.0


def main() -> None:
    global OUT_DIR
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(DEFAULT_INPUT))
    parser.add_argument("--env", default=str(DEFAULT_ENV))
    parser.add_argument("--model", default="deepseek-chat")
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--variants", default=",".join(VARIANTS))
    parser.add_argument("--out-dir", default=str(OUT_DIR))
    parser.add_argument("--summary-only", action="store_true",
                        help="Skip generation; rebuild summary from existing judged files.")
    args = parser.parse_args()

    OUT_DIR = Path(args.out_dir)

    if args.summary_only:
        stats = {}
        for variant in VARIANTS:
            jud_path = OUT_DIR / f"hallu_fix_judged_{variant}.jsonl"
            if jud_path.exists():
                stats[variant] = Counter(json.loads(l)["judge_label"]
                                         for l in jud_path.open(encoding="utf-8") if l.strip())
        write_summary(stats)
        return

    load_dotenv(args.env)
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url=os.getenv("OPENAI_BASE_URL"))

    records = [r for r in load_jsonl(Path(args.input)) if r["question_type"] == "Memory Conflict"]
    print(f"Memory Conflict records: {len(records)}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    variants = [v.strip() for v in args.variants.split(",") if v.strip()]
    stats: dict[str, Counter] = {}

    for variant in variants:
        ans_path = OUT_DIR / f"hallu_fix_answers_{variant}.jsonl"
        jud_path = OUT_DIR / f"hallu_fix_judged_{variant}.jsonl"
        counts: Counter = Counter()

        with ans_path.open("w", encoding="utf-8") as af, jud_path.open("w", encoding="utf-8") as jf:
            for i, record in enumerate(records, 1):
                prompt = build_adaptive_a2_prompt(record, variant)
                answer = call_model(client, args.model, prompt, args.timeout, args.retries)
                ans_rec = {
                    "variant": variant,
                    "question_type": record["question_type"],
                    "uuid": record.get("uuid"),
                    "session_id": record.get("session_id"),
                    "question_id": record.get("question_id"),
                    "question": record["question"],
                    "gold_answer": record.get("gold_answer"),
                    "model_answer": answer,
                    "answer_policy": record.get("answer_policy"),
                    "audit_log": record.get("audit_log"),
                }
                af.write(json.dumps(ans_rec, ensure_ascii=False) + "\n")
                af.flush()

                judge = call_judge(
                    client, args.model,
                    build_gold_only_judge_prompt(ans_rec),
                    args.timeout, args.retries,
                )
                jud_rec = {**ans_rec, "judge_mode": "gold_only",
                           "judge_label": judge["label"], "judge_rationale": judge["rationale"]}
                jf.write(json.dumps(jud_rec, ensure_ascii=False) + "\n")
                jf.flush()
                counts[judge["label"]] += 1
                if i % 10 == 0:
                    print(f"[{variant}] {i}/{len(records)} C={counts['correct']} H={counts['hallucination']} O={counts['omission']}")

        stats[variant] = counts
        n = sum(counts.values())
        print(f"[{variant}] done n={n} C={pct(counts['correct'],n):.2f} H={pct(counts['hallucination'],n):.2f} O={pct(counts['omission'],n):.2f}")

    write_summary(stats)


def write_summary(stats: dict[str, Counter]) -> None:
    base = stats.get("v0")
    base_n = sum(base.values()) if base else 0
    base_c = pct(base["correct"], base_n) if base else 0.0
    base_h = pct(base["hallucination"], base_n) if base else 0.0
    base_o = pct(base["omission"], base_n) if base else 0.0

    lines = [
        "# A2 Hallucination-Fix Summary (Memory Conflict, gold_only judge)",
        "",
        "Model deepseek-chat, temperature=0. Only the conflict_correction prompt text differs across variants; routing and controller unchanged.",
        "",
        "| variant | n | C (acc) | H (halluc) | O (omission) | ΔC vs V0 | ΔH vs V0 | ΔO vs V0 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for variant in [v for v in VARIANTS if v in stats]:
        c = stats[variant]
        n = sum(c.values())
        cc, hh, oo = pct(c["correct"], n), pct(c["hallucination"], n), pct(c["omission"], n)
        dc, dh, do = cc - base_c, hh - base_h, oo - base_o
        lines.append(
            f"| {variant.upper()} | {n} | {cc:.2f} | {hh:.2f} | {oo:.2f} | {dc:+.2f} | {dh:+.2f} | {do:+.2f} |"
        )

    lines += ["", "## Success criteria vs V0 (H target <=8, C red line: drop <=3pp)", ""]
    for variant in [v for v in VARIANTS if v in stats and v != "v0"]:
        c = stats[variant]
        n = sum(c.values())
        hh, dc = pct(c["hallucination"], n), pct(c["correct"], n) - base_c
        c_ok = dc >= -3.0
        h_ok = hh <= 8.0
        verdict = "RECOMMEND-CANDIDATE" if c_ok and h_ok else ("REJECT (C dropped >3pp)" if not c_ok else "C held, H not at target")
        lines.append(f"- {variant.upper()}: H={hh:.2f} (target<=8 -> {'PASS' if h_ok else 'MISS'}), ΔC={dc:+.2f}pp (red line drop<=3 -> {'PASS' if c_ok else 'FAIL'}) => {verdict}")

    (OUT_DIR / "hallu_fix_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"summary={OUT_DIR / 'hallu_fix_summary.md'}")


if __name__ == "__main__":
    main()
