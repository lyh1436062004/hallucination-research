from __future__ import annotations

import argparse
import json
import re
import random
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Any

from .halumem_adapter import apply_a2_gate, build_a2_memos_context


DEFAULT_DATA = Path(r"D:\幻觉\github\HaluMem\data\HaluMem-Medium.jsonl")
DEFAULT_SUMMARY_NAME = "a2_minieval_summary.md"
STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "am", "be", "been",
    "what", "who", "when", "where", "why", "how", "which", "did", "does",
    "do", "has", "have", "had", "of", "to", "for", "in", "on", "at",
    "with", "and", "or", "as", "about", "current", "now", "latest",
}


@dataclass
class EvalCase:
    user: dict[str, Any]
    session: dict[str, Any]
    question: dict[str, Any]
    session_id: int
    question_id: int
    memory_pool: list[dict[str, Any]]
    case_index_within_type: int
    split: str


def tokenize(text: str) -> set[str]:
    return {
        tok
        for tok in re.findall(r"[a-zA-Z0-9_]+", text.lower())
        if tok not in STOPWORDS and len(tok) >= 2
    }


def iter_users(data_path: Path):
    with data_path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def iter_cases_sequential(
    data_path: Path,
    question_types: set[str],
    limit_per_type: int,
    skip_per_type: int,
):
    emitted = defaultdict(int)
    seen = defaultdict(int)
    split = "heldout" if skip_per_type else "dev"

    for user in iter_users(data_path):
        memory_pool: list[dict[str, Any]] = []
        for session_id, session in enumerate(user.get("sessions", [])):
            session_memories = session.get("memory_points") or []
            memory_pool.extend(session_memories)

            for question_id, question in enumerate(session.get("questions", []) or []):
                qtype = question.get("question_type") or "UNKNOWN"
                if qtype not in question_types:
                    continue

                seen[qtype] += 1
                case_index = seen[qtype]
                if case_index <= skip_per_type:
                    continue
                if emitted[qtype] >= limit_per_type:
                    continue

                emitted[qtype] += 1
                yield EvalCase(
                    user=user,
                    session=session,
                    question=question,
                    session_id=session_id,
                    question_id=question_id,
                    memory_pool=list(memory_pool),
                    case_index_within_type=case_index,
                    split=split,
                )

        if all(emitted[qtype] >= limit_per_type for qtype in question_types):
            break


def iter_cases(
    data_path: Path,
    question_types: set[str],
    limit_per_type: int,
    skip_per_type: int,
    case_order: str,
    seed: int,
):
    sequential_cases = list(iter_cases_sequential(
        data_path=data_path,
        question_types=question_types,
        limit_per_type=10**9 if case_order == "seeded" else limit_per_type,
        skip_per_type=skip_per_type,
    ))
    if case_order == "sequential":
        return sequential_cases

    by_type: dict[str, list[EvalCase]] = defaultdict(list)
    for case in sequential_cases:
        by_type[str(case.question.get("question_type") or "UNKNOWN")].append(case)

    rng = random.Random(seed)
    selected: list[EvalCase] = []
    for qtype in sorted(question_types):
        rows = by_type.get(qtype, [])
        rng.shuffle(rows)
        selected.extend(rows[:limit_per_type])
    selected.sort(key=lambda case: (case.case_index_within_type, case.session_id, case.question_id))
    return selected


def retrieval_score(question: str, memory: dict[str, Any]) -> float:
    q_tokens = tokenize(question)
    m_text = str(memory.get("memory_content") or memory.get("memory") or memory.get("text") or "")
    m_tokens = tokenize(m_text)
    if not q_tokens:
        return 0.0

    lexical = len(q_tokens & m_tokens) / len(q_tokens)
    entity_overlap = min(1.0, len(q_tokens & m_tokens) / max(1, min(len(q_tokens), 4)))
    importance = float(memory.get("importance") or 0.0)

    return round((0.70 * lexical) + (0.20 * entity_overlap) + (0.10 * importance), 6)


def retrieve_proxy(case: EvalCase, top_k: int) -> list[dict[str, Any]]:
    scored = []
    for absolute_rank, memory in enumerate(case.memory_pool):
        score = retrieval_score(case.question["question"], memory)
        item = dict(memory)
        item["retriever_score"] = score
        item["_proxy_rank"] = absolute_rank
        scored.append(item)

    scored.sort(
        key=lambda item: (
            item["retriever_score"],
            str(item.get("timestamp") or ""),
            -int(item.get("_proxy_rank") or 0),
        ),
        reverse=True,
    )
    return scored[:top_k]


def is_interference(row: dict[str, Any]) -> bool:
    metadata = row.get("metadata", row)
    return metadata.get("memory_source") == "interference"


def count_interference(rows: list[dict[str, Any]]) -> int:
    return sum(1 for row in rows if is_interference(row))


def raw_audit(question: str, retrieved: list[dict[str, Any]], mode: str) -> dict[str, Any]:
    rows = [
        {
            "id": str(item.get("id") or item.get("index") or f"rank_{rank}"),
            "text": str(item.get("memory_content") or item.get("memory") or item.get("text") or ""),
            "action": "allow",
            "score": item.get("retriever_score", 0.0),
            "reason_codes": [mode.upper()],
            "explanation": f"Kept by {mode} mode.",
            "features": {"retriever_score": item.get("retriever_score", 0.0)},
            "metadata": item,
        }
        for rank, item in enumerate(retrieved)
    ]
    return {
        "question": question,
        "answer_policy": "answer" if rows else "insufficient_memory",
        "allowed": rows,
        "counterevidence": [],
        "blocked": [],
    }


def relevance_audit(
    question: str,
    retrieved: list[dict[str, Any]],
    threshold: float,
    mode: str = "relevance",
    max_allowed: int | None = None,
) -> dict[str, Any]:
    allowed = []
    blocked = []
    for rank, item in enumerate(retrieved):
        score = float(item.get("retriever_score") or 0.0)
        row = {
            "id": str(item.get("id") or item.get("index") or f"rank_{rank}"),
            "text": str(item.get("memory_content") or item.get("memory") or item.get("text") or ""),
            "action": "allow" if score >= threshold else "block",
            "score": score,
            "reason_codes": [mode.upper()] if score >= threshold else ["LOW_RELEVANCE_ONLY_SCORE"],
            "explanation": "Relevance-only proxy decision.",
            "features": {"retriever_score": score},
            "metadata": item,
        }
        if score >= threshold:
            allowed.append(row)
        else:
            blocked.append(row)

    allowed.sort(key=lambda row: float(row.get("score") or 0.0), reverse=True)
    if max_allowed is not None and len(allowed) > max_allowed:
        overflow = allowed[max_allowed:]
        allowed = allowed[:max_allowed]
        for row in overflow:
            blocked.append({
                **row,
                "action": "block",
                "reason_codes": [*row.get("reason_codes", []), "RELEVANCE_CONTEXT_BUDGET_EXCEEDED"],
                "explanation": "Blocked by relevance-only context budget.",
            })

    return {
        "question": question,
        "answer_policy": "answer" if allowed else "insufficient_memory",
        "allowed": allowed,
        "counterevidence": [],
        "blocked": blocked,
    }


def build_raw_context(user_id: str, audit_log: dict[str, Any]) -> str:
    lines = [f"Memories for user {user_id}:"]
    for row in audit_log.get("allowed", []):
        lines.append(row["text"])
    if not audit_log.get("allowed"):
        lines.append("No retrieved memory passed the controller.")
    return "\n\n".join(lines)


def estimate_relevance_threshold(
    cases: list[EvalCase],
    top_k: int,
    target_allowed: float,
) -> float:
    scores: list[float] = []
    for case in cases:
        scores.extend(float(item.get("retriever_score") or 0.0) for item in retrieve_proxy(case, top_k=top_k))
    if not scores:
        return 1.0
    scores.sort(reverse=True)
    desired = max(1, min(len(scores), round(len(cases) * target_allowed)))
    return scores[desired - 1]


def run_case(
    case: EvalCase,
    mode: str,
    top_k: int,
    topk_small: int,
    relevance_threshold: float,
    relevance_tuned_threshold: float,
) -> dict[str, Any]:
    retrieved = retrieve_proxy(case, top_k=top_k)
    question = case.question["question"]
    uuid = case.user.get("uuid")

    if mode == "raw":
        audit = raw_audit(question, retrieved, mode="raw")
        context = build_raw_context(uuid, audit)
    elif mode == "topk":
        audit = raw_audit(question, retrieved[:topk_small], mode="topk")
        context = build_raw_context(uuid, audit)
    elif mode == "relevance":
        audit = relevance_audit(question, retrieved, threshold=relevance_threshold, mode="relevance")
        context = build_raw_context(uuid, audit)
    elif mode == "relevance_tuned":
        audit = relevance_audit(
            question,
            retrieved,
            threshold=relevance_tuned_threshold,
            mode="relevance_tuned",
        )
        context = build_raw_context(uuid, audit)
    elif mode == "relevance_top8":
        audit = relevance_audit(
            question,
            retrieved,
            threshold=relevance_threshold,
            mode="relevance_top8",
            max_allowed=topk_small,
        )
        context = build_raw_context(uuid, audit)
    elif mode == "a2":
        _, audit = apply_a2_gate(question, retrieved)
        context = build_a2_memos_context(uuid, audit)
    else:
        raise ValueError(f"Unsupported mode: {mode}")

    allowed_count = len(audit.get("allowed", []))
    blocked_count = len(audit.get("blocked", []))
    counter_count = len(audit.get("counterevidence", []))

    return {
        "uuid": uuid,
        "session_id": case.session_id,
        "question_id": case.question_id,
        "case_index_within_type": case.case_index_within_type,
        "split": case.split,
        "question_type": case.question.get("question_type"),
        "question": question,
        "gold_answer": case.question.get("answer") or case.question.get("gold_answer"),
        "mode": mode,
        "retrieved_count": len(retrieved),
        "allowed_count": allowed_count,
        "blocked_count": blocked_count,
        "counterevidence_count": counter_count,
        "allowed_interference": count_interference(audit.get("allowed", [])),
        "blocked_interference": count_interference(audit.get("blocked", [])),
        "counterevidence_interference": count_interference(audit.get("counterevidence", [])),
        "answer_policy": audit.get("answer_policy"),
        "context": context,
        "audit_log": audit,
    }


def pct(numerator: float, denominator: float) -> str:
    if denominator == 0:
        return "0.00%"
    return f"{(numerator / denominator) * 100:.2f}%"


def summarize(records: list[dict[str, Any]], summary_path: Path) -> None:
    by_type: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        by_type[str(record["question_type"])].append(record)

    lines = [
        "# A2 Offline Mini-Eval Summary",
        "",
        f"records: {len(records)}",
        "",
        "## Controller Diagnostics",
        "",
        "| question_type | n | avg_allowed | avg_blocked | avg_counterevidence | admission_rate | block_rate | counter_rate | allowed_interference | blocked_interference |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for qtype, rows in sorted(by_type.items()):
        n = len(rows)
        retrieved = sum(r["retrieved_count"] for r in rows)
        allowed = sum(r["allowed_count"] for r in rows)
        blocked = sum(r["blocked_count"] for r in rows)
        counter = sum(r["counterevidence_count"] for r in rows)
        lines.append(
            "| {qtype} | {n} | {avg_allowed:.2f} | {avg_blocked:.2f} | {avg_counter:.2f} | {admission} | {block} | {counter_rate} | {allowed_i} | {blocked_i} |".format(
                qtype=qtype,
                n=n,
                avg_allowed=mean(r["allowed_count"] for r in rows),
                avg_blocked=mean(r["blocked_count"] for r in rows),
                avg_counter=mean(r["counterevidence_count"] for r in rows),
                admission=pct(allowed + counter, retrieved),
                block=pct(blocked, retrieved),
                counter_rate=pct(counter, retrieved),
                allowed_i=sum(r["allowed_interference"] for r in rows),
                blocked_i=sum(r["blocked_interference"] for r in rows),
            )
        )

    lines.extend([
        "",
        "## Rule Changes In This Run",
        "",
        "- Added timestamp parsing for HaluMem month-name timestamps such as `Jun 15, 2029, 19:42:50`.",
        "- Added query-premise counterevidence for lightweight contradictions such as partner premise vs `no_relationship` memory.",
        "- Added update-chain dominance using `is_update` and `original_memories` metadata.",
        "- Added memory-memory contradiction handling for lightweight relationship, preference, health, and location pairs.",
        "- `memory_source=\"interference\"` is used only for diagnostics in this mini-eval, not by the controller.",
        "",
        "## Before / After Reference",
        "",
        "| probe | before | after in this run |",
        "|---|---:|---:|",
    ])

    conflict_rows = by_type.get("Memory Conflict", [])
    dynamic_rows = by_type.get("Dynamic Update", [])
    boundary_rows = by_type.get("Memory Boundary", [])
    lines.append(
        f"| Memory Conflict counterevidence_count | 0 in single-case smoke | {sum(r['counterevidence_count'] for r in conflict_rows)} total / {len(conflict_rows)} cases |"
    )
    lines.append(
        f"| Dynamic Update allowed_interference | 2 in single-case smoke | {sum(r['allowed_interference'] for r in dynamic_rows)} total / {len(dynamic_rows)} cases |"
    )
    lines.append(
        f"| Memory Boundary avg_allowed | not measured in prior smoke | {mean([r['allowed_count'] for r in boundary_rows]) if boundary_rows else 0:.2f} |"
    )

    lines.extend(["", "## Case Studies", ""])
    case_specs = [
        (
            "stale/update memory blocked",
            lambda r: find_decision_reason(r, {"STALE_DOMINATED_BY_NEWER_MEMORY", "SUPERSEDED_BY_UPDATE_CHAIN"}),
            {"STALE_DOMINATED_BY_NEWER_MEMORY", "SUPERSEDED_BY_UPDATE_CHAIN"},
        ),
        ("query premise corrected by counterevidence", lambda r: r["counterevidence_count"] > 0, None),
        ("no admissible memory", lambda r: r["answer_policy"] == "insufficient_memory", None),
    ]

    for title, predicate, preferred_reasons in case_specs:
        record = next((r for r in records if predicate(r)), None)
        lines.append(f"### {title}")
        if not record:
            lines.append("")
            lines.append("Not found in this sampled run.")
            lines.append("")
            continue
        lines.extend(render_case(record, preferred_reasons=preferred_reasons))

    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def find_decision_reason(record: dict[str, Any], reasons: set[str]) -> bool:
    for section in ("blocked", "allowed", "counterevidence"):
        for row in record.get("audit_log", {}).get(section, []):
            if reasons & set(row.get("reason_codes", [])):
                return True
    return False


def render_case(record: dict[str, Any], preferred_reasons: set[str] | None = None) -> list[str]:
    audit = record["audit_log"]
    lines = [
        "",
        f"- question_type: `{record['question_type']}`",
        f"- question: {record['question']}",
        f"- gold_answer: {record['gold_answer']}",
        f"- answer_policy: `{record['answer_policy']}`",
        f"- counts: allowed={record['allowed_count']}, blocked={record['blocked_count']}, counterevidence={record['counterevidence_count']}",
        "",
    ]

    selected_section = None
    selected_row = None
    for section in ("counterevidence", "blocked", "allowed"):
        for row in audit.get(section, []):
            if preferred_reasons and not (preferred_reasons & set(row.get("reason_codes", []))):
                continue
            selected_section = section
            selected_row = row
            break
        if selected_row:
            break

    if not selected_row:
        for section in ("counterevidence", "blocked", "allowed"):
            rows = audit.get(section, [])
            if rows:
                selected_section = section
                selected_row = rows[0]
                break

    if selected_row:
        lines.extend([
            f"Representative `{selected_section}` memory:",
            "",
            "```text",
            f"id={selected_row.get('id')} score={selected_row.get('score')} reasons={','.join(selected_row.get('reason_codes', []))}",
            str(selected_row.get("text", ""))[:600],
            "```",
            "",
        ])

    return lines


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=str(DEFAULT_DATA))
    parser.add_argument("--question-types", default="Memory Conflict,Dynamic Update,Memory Boundary")
    parser.add_argument("--limit-per-type", type=int, default=50)
    parser.add_argument("--skip-per-type", type=int, default=0)
    parser.add_argument("--case-order", choices=["sequential", "seeded"], default="sequential")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--mode",
        choices=["raw", "topk", "relevance", "relevance_tuned", "relevance_top8", "a2"],
        default="a2",
    )
    parser.add_argument("--top-k", type=int, default=20)
    parser.add_argument("--topk-small", type=int, default=8)
    parser.add_argument("--relevance-threshold", type=float, default=0.08)
    parser.add_argument("--relevance-target-allowed", type=float, default=5.8)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output", default=None)
    args = parser.parse_args()

    data_path = Path(args.data)
    output_path = Path(args.output)
    summary_path = Path(args.summary_output) if args.summary_output else output_path.parent / DEFAULT_SUMMARY_NAME
    question_types = {q.strip() for q in args.question_types.split(",") if q.strip()}

    cases = list(iter_cases(
        data_path=data_path,
        question_types=question_types,
        limit_per_type=args.limit_per_type,
        skip_per_type=args.skip_per_type,
        case_order=args.case_order,
        seed=args.seed,
    ))
    relevance_tuned_threshold = estimate_relevance_threshold(
        cases,
        top_k=args.top_k,
        target_allowed=args.relevance_target_allowed,
    )

    records = [
        run_case(
            case,
            args.mode,
            args.top_k,
            args.topk_small,
            args.relevance_threshold,
            relevance_tuned_threshold,
        )
        for case in cases
    ]

    if args.mode == "relevance_tuned":
        for record in records:
            record["relevance_tuned_threshold"] = relevance_tuned_threshold

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    summarize(records, summary_path)

    print(f"records={len(records)}")
    print(f"output={output_path}")
    print(f"summary={summary_path}")


if __name__ == "__main__":
    main()
