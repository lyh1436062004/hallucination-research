# run_mma_halumem_adapter.py
# -*- coding: utf-8 -*-
"""
把 HaluMem offline minieval 的 raw 检索结果转换成 MMA-style 记忆可靠性重排结果。

用途：
1. 不改 HaluMem memory store / retriever。
2. 读取已经生成的 raw offline minieval JSONL，其中每条 record 的 audit_log.allowed
   就是同一批 proxy top-k retrieved memories。
3. 按 MMA 的 Source / Time / Consensus 思路给每条记忆打可靠性分数。
4. 输出与 a2.halumem_answer_pilot.py 兼容的 JSONL，作为一个新 mode 使用。

注意：
- 默认 source_mode=neutral，不使用 HaluMem 的 memory_source="interference" 做推理。
- oracle_interference 只能作为诊断上界，不允许作为正式主结果。
- 如果本地存在 MMA/configs/confidence_v2.yaml，会读取其中的 confidence 权重；
  如果不存在，则使用 README 中的默认权重 w_s=0.45, w_t=0.40, w_c=0.15。
"""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean
from typing import Any


STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "am", "be", "been",
    "what", "who", "when", "where", "why", "how", "which", "of", "to",
    "for", "in", "on", "at", "with", "and", "or", "as", "by", "from",
    "did", "does", "do", "has", "have", "had", "current", "now", "latest",
    "user", "his", "her", "their", "my", "your", "he", "she", "they",
}

TEXT_KEYS = ("memory", "memory_content", "text", "content", "summary", "preference")
TIME_KEYS = ("timestamp", "created_at", "updated_at", "date")
SCORE_KEYS = ("retriever_score", "score", "similarity")


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def tokenize(text: str) -> set[str]:
    toks = re.findall(r"[a-zA-Z0-9_]+", str(text).lower())
    return {t for t in toks if t not in STOPWORDS and len(t) >= 2}


def token_count(text: str) -> int:
    return len(re.findall(r"[a-zA-Z0-9_]+", str(text).lower()))


def parse_time(value: Any) -> datetime | None:
    if not value:
        return None
    text = str(value).strip()
    for fmt in (
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%Y-%m-%d %H:%M:%S",
        "%b %d, %Y, %H:%M:%S",
        "%B %d, %Y, %H:%M:%S",
    ):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
        try:
            return datetime.strptime(text[:19], fmt)
        except ValueError:
            pass
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        return None


def get_first(d: dict[str, Any], keys: tuple[str, ...], default: Any = None) -> Any:
    for key in keys:
        if d.get(key) is not None:
            return d.get(key)
    return default


def normalize_memory_row(row: dict[str, Any], rank: int) -> dict[str, Any]:
    # row 可能来自 minieval audit_log，也可能来自原始 HaluMem memory dict。
    metadata = row.get("metadata")
    if not isinstance(metadata, dict):
        metadata = row

    text = (
        row.get("text")
        or get_first(row, TEXT_KEYS)
        or get_first(metadata, TEXT_KEYS)
        or ""
    )

    timestamp = (
        row.get("timestamp")
        or get_first(row, TIME_KEYS)
        or get_first(metadata, TIME_KEYS)
        or ""
    )

    score = (
        row.get("score")
        or get_first(row, SCORE_KEYS)
        or get_first(metadata, SCORE_KEYS)
        or 0.0
    )

    try:
        score_f = float(score)
    except (TypeError, ValueError):
        score_f = 0.0

    return {
        "id": str(row.get("id") or metadata.get("id") or metadata.get("index") or f"rank_{rank}"),
        "text": str(text),
        "rank": rank,
        "retriever_score": score_f,
        "timestamp": timestamp,
        "metadata": metadata,
    }


def extract_retrieved_memories(record: dict[str, Any]) -> list[dict[str, Any]]:
    audit = record.get("audit_log") or {}

    # raw mode 中 retrieved memories 通常都在 allowed 里。
    candidates = []
    for section in ("allowed", "counterevidence", "blocked"):
        rows = audit.get(section) or []
        if isinstance(rows, list):
            candidates.extend(rows)

    if not candidates and record.get("retrieved_memories"):
        candidates = record["retrieved_memories"]

    memories = [normalize_memory_row(row, i) for i, row in enumerate(candidates)]
    # 去重，保持首次出现顺序。
    seen = set()
    deduped = []
    for mem in memories:
        key = (mem["id"], mem["text"])
        if key in seen:
            continue
        seen.add(key)
        deduped.append(mem)

    return deduped


def source_score(mem: dict[str, Any], source_mode: str) -> float:
    metadata = mem.get("metadata") or {}

    if source_mode == "neutral":
        return 1.0

    if source_mode == "event_source":
        # 只使用非诊断来源信息；不要使用 memory_source="interference"。
        source = str(metadata.get("event_source") or metadata.get("source") or "").lower()
        if "user" in source:
            return 1.0
        if "assistant" in source:
            return 0.8
        if "system" in source:
            return 0.7
        return 0.8

    if source_mode == "oracle_interference":
        # 只允许作为诊断上界，不能作为正式主结果。
        if str(metadata.get("memory_source", "")).lower() == "interference":
            return 0.05
        return 1.0

    raise ValueError(f"Unsupported source_mode={source_mode!r}")


def time_score(mem: dict[str, Any], max_time: datetime | None, half_life_days: float) -> float:
    dt = parse_time(mem.get("timestamp"))
    if not dt or not max_time:
        return 0.5
    delta_days = max(0.0, (max_time - dt).total_seconds() / 86400.0)
    return float(0.5 ** (delta_days / max(1.0, half_life_days)))


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / max(1, len(a | b))


def consensus_scores(memories: list[dict[str, Any]], top_n: int = 3) -> dict[str, float]:
    tokens = {mem["id"]: tokenize(mem["text"]) for mem in memories}
    scores: dict[str, float] = {}

    for mem in memories:
        sims = []
        for other in memories:
            if other["id"] == mem["id"]:
                continue
            sims.append(jaccard(tokens[mem["id"]], tokens[other["id"]]))

        sims = sorted(sims, reverse=True)[:top_n]
        if not sims:
            scores[mem["id"]] = 0.5
        else:
            # 映射到 [0.35, 1.0]，避免孤立但正确的单条证据被过度打死。
            raw = mean(sims)
            scores[mem["id"]] = max(0.35, min(1.0, 0.35 + 0.65 * raw))

    return scores


def safe_float(x: Any, default: float) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def load_mma_weights(mma_repo: str | None, formula_mode: str) -> dict[str, float]:
    weights = {"w_s": 0.45, "w_t": 0.40, "w_c": 0.15, "time_half_life_days": 30.0}

    if mma_repo:
        config_path = Path(mma_repo) / "MMA" / "configs" / "confidence_v2.yaml"
        if not config_path.exists():
            config_path = Path(mma_repo) / "configs" / "confidence_v2.yaml"
        if config_path.exists():
            text = config_path.read_text(encoding="utf-8", errors="ignore")
            for key in ("w_s", "w_t", "w_c", "time_half_life_days"):
                m = re.search(rf"{key}\s*:\s*([0-9.]+)", text)
                if m:
                    weights[key] = float(m.group(1))

    if formula_mode == "st":
        total = weights["w_s"] + weights["w_t"]
        weights["w_s"] = weights["w_s"] / total
        weights["w_t"] = weights["w_t"] / total
        weights["w_c"] = 0.0
    elif formula_mode == "tri":
        total = weights["w_s"] + weights["w_t"] + weights["w_c"]
        weights["w_s"] = weights["w_s"] / total
        weights["w_t"] = weights["w_t"] / total
        weights["w_c"] = weights["w_c"] / total
    elif formula_mode == "time_only":
        weights["w_s"] = 0.0
        weights["w_t"] = 1.0
        weights["w_c"] = 0.0
    elif formula_mode == "consensus_only":
        weights["w_s"] = 0.0
        weights["w_t"] = 0.0
        weights["w_c"] = 1.0
    else:
        raise ValueError(f"Unsupported formula_mode={formula_mode!r}")

    return weights


def mma_score_memories(
    memories: list[dict[str, Any]],
    source_mode: str,
    formula_mode: str,
    weights: dict[str, float],
) -> list[dict[str, Any]]:
    times = [parse_time(mem.get("timestamp")) for mem in memories]
    max_time = max([t for t in times if t is not None], default=None)
    c_scores = consensus_scores(memories)

    scored = []
    for mem in memories:
        s = source_score(mem, source_mode)
        t = time_score(mem, max_time, weights["time_half_life_days"])
        c = c_scores.get(mem["id"], 0.5)

        score = weights["w_s"] * s + weights["w_t"] * t + weights["w_c"] * c

        item = dict(mem)
        item.update({
            "mma_score": round(score, 6),
            "source_score": round(s, 6),
            "time_score": round(t, 6),
            "consensus_score": round(c, 6),
            "formula_mode": formula_mode,
            "source_mode": source_mode,
        })
        scored.append(item)

    scored.sort(
        key=lambda x: (
            x["mma_score"],
            x.get("retriever_score", 0.0),
            -int(x.get("rank", 0)),
        ),
        reverse=True,
    )
    return scored


def is_interference_row(row: dict[str, Any]) -> bool:
    metadata = row.get("metadata") or {}
    return str(metadata.get("memory_source", "")).lower() == "interference"


def build_context(user_id: str, allowed: list[dict[str, Any]], answer_policy: str) -> str:
    lines = [f"Memories for user {user_id}:"]
    if answer_policy == "insufficient_memory" or not allowed:
        lines.append("No sufficiently reliable memory passed the MMA reliability gate.")
        return "\n\n".join(lines)

    lines.append("Use the following reliability-scored memories. Higher MMA score means the memory is more reliable under Source/Time/Consensus scoring.")
    for mem in allowed:
        lines.append(
            "[MMA_MEMORY id={id} mma_score={mma:.3f} source={s:.3f} time={t:.3f} consensus={c:.3f}]\n{text}".format(
                id=mem["id"],
                mma=mem["mma_score"],
                s=mem["source_score"],
                t=mem["time_score"],
                c=mem["consensus_score"],
                text=mem["text"],
            )
        )
    return "\n\n".join(lines)


def row_for_audit(mem: dict[str, Any], action: str, reason: str) -> dict[str, Any]:
    return {
        "id": mem["id"],
        "text": mem["text"],
        "action": action,
        "score": mem["mma_score"],
        "reason_codes": [reason],
        "explanation": f"MMA-style reliability score using {mem['formula_mode']} formula and {mem['source_mode']} source mode.",
        "features": {
            "mma_score": mem["mma_score"],
            "source_score": mem["source_score"],
            "time_score": mem["time_score"],
            "consensus_score": mem["consensus_score"],
            "retriever_score": mem.get("retriever_score", 0.0),
            "formula_mode": mem["formula_mode"],
            "source_mode": mem["source_mode"],
            "timestamp": mem.get("timestamp") or "",
        },
        "metadata": mem.get("metadata") or {},
    }


def transform_record(
    record: dict[str, Any],
    formula_mode: str,
    source_mode: str,
    weights: dict[str, float],
    keep_k: int,
    min_memory_score: float,
    abstain_threshold: float,
) -> dict[str, Any]:
    memories = extract_retrieved_memories(record)
    scored = mma_score_memories(memories, source_mode, formula_mode, weights)

    eligible = [mem for mem in scored if mem["mma_score"] >= min_memory_score]
    allowed = eligible[:keep_k]
    allowed_ids = {mem["id"] for mem in allowed}

    # 如果整体证据置信度过低，触发 selective abstention。
    avg_allowed_score = mean([mem["mma_score"] for mem in allowed]) if allowed else 0.0
    answer_policy = "answer" if allowed and avg_allowed_score >= abstain_threshold else "insufficient_memory"

    if answer_policy == "insufficient_memory":
        blocked = scored
        allowed = []
    else:
        blocked = [mem for mem in scored if mem["id"] not in allowed_ids]

    audit = {
        "question": record.get("question"),
        "answer_policy": answer_policy,
        "allowed": [row_for_audit(mem, "allow", "MMA_RELIABILITY_ALLOW") for mem in allowed],
        "counterevidence": [],
        "blocked": [row_for_audit(mem, "block", "MMA_RELIABILITY_BLOCK") for mem in blocked],
        "mma_config": {
            "formula_mode": formula_mode,
            "source_mode": source_mode,
            "keep_k": keep_k,
            "min_memory_score": min_memory_score,
            "abstain_threshold": abstain_threshold,
            "weights": weights,
        },
    }

    context = build_context(str(record.get("uuid") or "unknown_user"), allowed, answer_policy)

    return {
        **{k: v for k, v in record.items() if k not in {"context", "audit_log"}},
        "mode": f"mma_{formula_mode}_{source_mode}",
        "retrieved_count": len(scored),
        "allowed_count": len(allowed),
        "blocked_count": len(blocked),
        "counterevidence_count": 0,
        "allowed_interference": sum(1 for mem in allowed if is_interference_row(mem)),
        "blocked_interference": sum(1 for mem in blocked if is_interference_row(mem)),
        "counterevidence_interference": 0,
        "answer_policy": answer_policy,
        "context": context,
        "audit_log": audit,
    }


def pct(num: float, den: float) -> str:
    if den == 0:
        return "0.00%"
    return f"{num / den * 100:.2f}%"


def summarize(rows: list[dict[str, Any]], output_path: Path) -> None:
    by_type: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_type[str(row.get("question_type"))].append(row)

    lines = [
        "# MMA-HaluMem Controller Summary",
        "",
        "| mode | question_type | n | avg_allowed | avg_blocked | admission_rate | insufficient_rate | allowed_interference | blocked_interference | avg_context_tokens |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for qtype, items in sorted(by_type.items()):
        n = len(items)
        allowed = sum(x["allowed_count"] for x in items)
        blocked = sum(x["blocked_count"] for x in items)
        retrieved = sum(x["retrieved_count"] for x in items)
        insuff = sum(1 for x in items if x.get("answer_policy") == "insufficient_memory")
        lines.append(
            "| {mode} | {qtype} | {n} | {avg_allowed:.2f} | {avg_blocked:.2f} | {admission} | {insuff_rate} | {allowed_i} | {blocked_i} | {avg_tokens:.1f} |".format(
                mode=items[0]["mode"],
                qtype=qtype,
                n=n,
                avg_allowed=mean(x["allowed_count"] for x in items),
                avg_blocked=mean(x["blocked_count"] for x in items),
                admission=pct(allowed, retrieved),
                insuff_rate=pct(insuff, n),
                allowed_i=sum(x["allowed_interference"] for x in items),
                blocked_i=sum(x["blocked_interference"] for x in items),
                avg_tokens=mean(token_count(x.get("context", "")) for x in items),
            )
        )

    lines.extend([
        "",
        "## Notes",
        "",
        "- `source_mode=neutral` does not use HaluMem `memory_source=interference` as an inference feature.",
        "- `source_mode=oracle_interference` is diagnostic only and must not be reported as a fair baseline.",
        "- This adapter keeps the retrieved set fixed and only applies MMA-style Source/Time/Consensus reliability scoring.",
    ])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="raw minieval JSONL, e.g. a2_minieval_raw_heldout2.jsonl")
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output", required=True)
    parser.add_argument("--mma-repo", default=None, help="Path to cloned AIGeeksGroup/MMA repo, optional.")
    parser.add_argument("--formula-mode", choices=["st", "tri", "time_only", "consensus_only"], default="tri")
    parser.add_argument("--source-mode", choices=["neutral", "event_source", "oracle_interference"], default="neutral")
    parser.add_argument("--keep-k", type=int, default=8)
    parser.add_argument("--min-memory-score", type=float, default=0.0)
    parser.add_argument("--abstain-threshold", type=float, default=0.0)
    args = parser.parse_args()

    if args.source_mode == "oracle_interference":
        print("[WARNING] oracle_interference uses HaluMem interference labels. Use only as diagnostic upper bound.")

    weights = load_mma_weights(args.mma_repo, args.formula_mode)
    records = load_jsonl(Path(args.input))
    output_rows = [
        transform_record(
            record=row,
            formula_mode=args.formula_mode,
            source_mode=args.source_mode,
            weights=weights,
            keep_k=args.keep_k,
            min_memory_score=args.min_memory_score,
            abstain_threshold=args.abstain_threshold,
        )
        for row in records
    ]

    write_jsonl(Path(args.output), output_rows)
    summarize(output_rows, Path(args.summary_output))

    print(f"records={len(output_rows)}")
    print(f"output={args.output}")
    print(f"summary={args.summary_output}")
    print(f"weights={weights}")


if __name__ == "__main__":
    main()
