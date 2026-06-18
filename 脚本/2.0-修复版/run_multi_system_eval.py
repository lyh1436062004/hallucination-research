"""Multi-system baseline evaluation for A2.

Runs halumem_offline_minieval (mode=raw as baseline, mode=a2 as with-A2)
on a given question_type subset, then calls the answer pilot + judge,
and writes per-system results.

Usage (one window per system):
    conda run -n o1 python run_multi_system_eval.py --system mem0
    conda run -n o1 python run_multi_system_eval.py --system memobase
    conda run -n o1 python run_multi_system_eval.py --system memos
    conda run -n o1 python run_multi_system_eval.py --system supermemory
    conda run -n o1 python run_multi_system_eval.py --system zep

Each system writes to its own files under outputs/multi_system_eval/
so there is zero file-write conflict between parallel windows.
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

from a2.halumem_offline_minieval import iter_cases, run_case, estimate_relevance_threshold
from a2.halumem_answer_pilot import build_adaptive_a2_prompt, is_yes_no_question, call_model
from a2.judge_answer_pilot import build_gold_only_judge_prompt, call_judge

# ── paths ──────────────────────────────────────────────────────────────────
DATA_MEDIUM = Path(r"D:\幻觉\outputs\heldout2\a2_minieval_a2_heldout2.jsonl")
ENV_FILE    = Path(r"D:\幻觉\github\HaluMem\eval\.env")
OUT_DIR     = BASE / "outputs" / "multi_system_eval"

QUESTION_TYPES = {"Memory Conflict", "Dynamic Update", "Memory Boundary"}
LIMIT_PER_TYPE = {
    "Memory Conflict": 100,
    "Dynamic Update":  50,
    "Memory Boundary": 100,
}


# ── routing (same logic as run_v1_du_mb.py) ────────────────────────────────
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


# ── core eval loop ──────────────────────────────────────────────────────────
def run_eval(
    client: OpenAI,
    model: str,
    data_path: Path,
    system_name: str,
    dataset_tag: str,   # "medium" or "long"
    mode: str,          # "raw" (baseline) or "a2" (with A2)
    timeout: int,
    retries: int,
) -> None:
    """Run one (system, dataset, mode) cell and write answers + judged files."""
    tag = f"{system_name}_{dataset_tag}_{mode}"
    ans_path = OUT_DIR / f"{tag}_answers.jsonl"
    jud_path = OUT_DIR / f"{tag}_judged.jsonl"

    print(f"\n{'='*60}")
    print(f"[{tag}] starting  data={data_path.name}  mode={mode}")
    print(f"{'='*60}")

    # ── build cases ──
    cases = list(iter_cases(
        data_path=data_path,
        question_types=QUESTION_TYPES,
        limit_per_type=max(LIMIT_PER_TYPE.values()),
        skip_per_type=0,
        case_order="sequential",
        seed=42,
    ))
    # trim to per-type limits
    type_counts: dict[str, int] = {}
    trimmed = []
    for case in cases:
        qt = case.question.get("question_type", "UNKNOWN")
        limit = LIMIT_PER_TYPE.get(qt, 50)
        if type_counts.get(qt, 0) < limit:
            type_counts[qt] = type_counts.get(qt, 0) + 1
            trimmed.append(case)
    cases = trimmed

    relevance_tuned_threshold = estimate_relevance_threshold(cases, top_k=20, target_allowed=5.8)

    # ── run controller ──
    records = [
        run_case(case, mode, top_k=20, topk_small=8,
                 relevance_threshold=0.08,
                 relevance_tuned_threshold=relevance_tuned_threshold)
        for case in cases
    ]

    counts: Counter = Counter()
    branches: Counter = Counter()

    with ans_path.open("w", encoding="utf-8") as af, \
         jud_path.open("w", encoding="utf-8") as jf:

        for i, record in enumerate(records, 1):
            branch = route_branch(record)
            branches[branch] += 1

            # answer
            prompt = build_adaptive_a2_prompt(record, "v1")
            answer = call_model(client, model, prompt, timeout, retries)

            ans = {
                "system": system_name,
                "dataset": dataset_tag,
                "mode": mode,
                "variant": "v1",
                "branch": branch,
                "question_type": record["question_type"],
                "uuid": record.get("uuid"),
                "session_id": record.get("session_id"),
                "question_id": record.get("question_id"),
                "question": record["question"],
                "gold_answer": record.get("gold_answer"),
                "model_answer": answer,
                "answer_policy": record.get("answer_policy"),
                "allowed_count": record.get("allowed_count", 0),
                "blocked_count": record.get("blocked_count", 0),
                "context": record.get("context", ""),
                "audit_log": record.get("audit_log"),
            }
            af.write(json.dumps(ans, ensure_ascii=False) + "\n")
            af.flush()

            # judge
            judge = call_judge(
                client, model,
                build_gold_only_judge_prompt(ans),
                timeout, retries,
            )
            judged = {**ans, "judge_mode": "gold_only",
                      "judge_label": judge["label"],
                      "judge_rationale": judge["rationale"]}
            jf.write(json.dumps(judged, ensure_ascii=False) + "\n")
            jf.flush()

            counts[judge["label"]] += 1
            if i % 10 == 0:
                n = sum(counts.values())
                print(f"[{tag}] {i}/{len(records)}  "
                      f"C={pct(counts['correct'],n):.1f}%  "
                      f"H={pct(counts['hallucination'],n):.1f}%  "
                      f"O={pct(counts['omission'],n):.1f}%")

    n = sum(counts.values())
    print(f"\n[{tag}] DONE  n={n}  "
          f"C={pct(counts['correct'],n):.2f}%  "
          f"H={pct(counts['hallucination'],n):.2f}%  "
          f"O={pct(counts['omission'],n):.2f}%  "
          f"branches={dict(branches)}")
    print(f"  answers -> {ans_path}")
    print(f"  judged  -> {jud_path}")


# ── per-system summary ──────────────────────────────────────────────────────
def write_system_summary(system_name: str) -> None:
    """Write a markdown summary for one system (both datasets, both modes)."""
    summary_path = OUT_DIR / f"{system_name}_summary.md"
    lines = [f"# {system_name} Evaluation Summary", ""]

    for dataset_tag in ("medium", "long"):
        lines += [f"## Dataset: {dataset_tag}", ""]
        lines += ["| mode | question_type | n | C | H | O |",
                  "|---|---|---:|---:|---:|---:|"]

        for mode in ("raw", "a2"):
            tag = f"{system_name}_{dataset_tag}_{mode}"
            jud_path = OUT_DIR / f"{tag}_judged.jsonl"
            if not jud_path.exists():
                lines.append(f"| {mode} | (not run yet) | - | - | - | - |")
                continue
            records = [json.loads(l) for l in jud_path.open(encoding="utf-8") if l.strip()]
            by_type: dict[str, list] = {}
            for r in records:
                by_type.setdefault(r["question_type"], []).append(r)
            for qt, rows in sorted(by_type.items()):
                c = Counter(r["judge_label"] for r in rows)
                n = len(rows)
                lines.append(
                    f"| {mode} | {qt} | {n} | "
                    f"{pct(c['correct'],n):.2f}% | "
                    f"{pct(c['hallucination'],n):.2f}% | "
                    f"{pct(c['omission'],n):.2f}% |"
                )
        lines.append("")

        # delta table
        lines += ["### Δ (a2 − raw)", "",
                  "| question_type | ΔC | ΔH | ΔO |",
                  "|---|---:|---:|---:|"]
        for qt in sorted(QUESTION_TYPES):
            def load_pcts(mode: str):
                tag = f"{system_name}_{dataset_tag}_{mode}"
                p = OUT_DIR / f"{tag}_judged.jsonl"
                if not p.exists():
                    return None, None, None
                rows = [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()
                        if json.loads(l).get("question_type") == qt]
                if not rows:
                    return None, None, None
                c = Counter(r["judge_label"] for r in rows)
                n = len(rows)
                return pct(c["correct"], n), pct(c["hallucination"], n), pct(c["omission"], n)

            rc, rh, ro = load_pcts("raw")
            ac, ah, ao = load_pcts("a2")
            if rc is None or ac is None:
                lines.append(f"| {qt} | - | - | - |")
            else:
                lines.append(
                    f"| {qt} | {ac-rc:+.2f}pp | {ah-rh:+.2f}pp | {ao-ro:+.2f}pp |"
                )
        lines.append("")

    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[{system_name}] summary -> {summary_path}")


# ── main ────────────────────────────────────────────────────────────────────
def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--system",
        required=True,
        choices=["mem0", "memobase", "memos", "supermemory", "zep"],
        help="Which memory system to evaluate (one window per system).",
    )
    parser.add_argument("--env",     default=str(ENV_FILE))
    parser.add_argument("--model",   default="deepseek-chat")
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument(
        "--datasets",
        default="medium",
        help="Comma-separated: medium,long  (long requires the long dataset to exist)",
    )
    parser.add_argument(
        "--modes",
        default="raw,a2",
        help="Comma-separated: raw,a2",
    )
    parser.add_argument("--summary-only", action="store_true",
                        help="Skip eval, just regenerate the summary markdown.")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if args.summary_only:
        write_system_summary(args.system)
        return

    load_dotenv(args.env)
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL"),
    )

    datasets = [d.strip() for d in args.datasets.split(",") if d.strip()]
    modes    = [m.strip() for m in args.modes.split(",")    if m.strip()]

    dataset_paths = {
        "medium": DATA_MEDIUM,
        # long path will be added once generated
        "long": BASE / "outputs" / "long_eval" / "a2_minieval_long.jsonl",
    }

    for dataset_tag in datasets:
        data_path = dataset_paths[dataset_tag]
        if not data_path.exists():
            print(f"[SKIP] dataset '{dataset_tag}' not found at {data_path}")
            continue
        for mode in modes:
            run_eval(
                client=client,
                model=args.model,
                data_path=data_path,
                system_name=args.system,
                dataset_tag=dataset_tag,
                mode=mode,
                timeout=args.timeout,
                retries=args.retries,
            )

    write_system_summary(args.system)


if __name__ == "__main__":
    main()
