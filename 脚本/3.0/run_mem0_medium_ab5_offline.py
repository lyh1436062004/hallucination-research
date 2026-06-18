"""
run_mem0_medium_ab5_offline.py

Five-route offline experiment for Mem0 Medium.

Routes:
- R0: cached baseline response/label. No generation, no judging.
- A_all: strong prompt-only correction applied to all records. Regenerate + rejudge.
- A_gated: same prompt-only correction, but only on the exact A2 evidence gate used by B.
           For non-gated records, reuse R0. This isolates the value of selective routing.
- B_gated: A2-selected counterevidence admission on the exact same gate.
            For non-gated records, reuse R0. This tests whether A2-selected evidence beats prompt-only.
- O_oracle: diagnostic upper bound. Uses gold_answer only to locate a retrieved memory and feed it as evidence.
            This route is not a publishable method; it is an upper-bound/debug route.

Hard method boundaries for B_gated:
- no new retrieval
- no relevance-threshold blocking
- no retriever-score reranking
- no deletion of retrieved memories
- no question_type/gold/baseline-label routing
- only classifies an already retrieved memory as eligible counterevidence to the question premise
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from threading import Lock
from typing import Any, Callable


ROOT = Path(os.environ.get("A2_ROOT", r"D:\幻觉"))
INPUT = ROOT / "data" / "mem0" / "medium" / "mem0_medium_qa.jsonl"
OUT_DIR = ROOT / "outputs" / "a2_ab5"
OUT_JSONL = OUT_DIR / "mem0_medium_ab5.jsonl"
REPORT = OUT_DIR / "mem0_medium_ab5_report.md"

DEFAULT_MODEL = os.environ.get("A2_MODEL", "deepseek-chat")
TIMEOUT = 300
RETRIES = 3
LABELS = ("correct", "hallucination", "omission")
FOCUS_TYPES = {"Memory Conflict", "Dynamic Update"}

# ---------------------------------------------------------------------------
# Gate and evidence detection
# ---------------------------------------------------------------------------

YESNO_RE = re.compile(
    r"^(did|was|were|is|are|does|do|has|have|had|can|could|will|would|should)\b",
    re.IGNORECASE,
)

NEGATION_RE = re.compile(
    r"\b(no|not|never|none|without|cannot|can't|doesn't|does not|didn't|did not|"
    r"isn't|is not|aren't|are not|wasn't|was not|weren't|were not|"
    r"hasn't|has not|haven't|have not|hadn't|had not|"
    r"no longer|not anymore|not any more)\b",
    re.IGNORECASE,
)

CHANGE_RE = re.compile(
    r"\b(changed from|changed to|switched from|switched to|instead of|replaced|"
    r"transitioned to|shifted to|moved from|moved to|became|now (is|are|was|were|works|"
    r"lives|likes|prefers|has|uses|wears|plays|feels)|recently (moved|changed|switched|"
    r"started|stopped|updated|decided|shifted|replaced)|ended up|turned out|chose to|"
    r"opted for|decided to take)\b",
    re.IGNORECASE,
)

STOP_CANCEL_RE = re.compile(
    r"\b(stopped|quit|gave up|dropped|abandoned|canceled|cancelled|called off|"
    r"decided not to|chose not to|no longer plans|no longer wants|retired from|"
    r"stopped playing|stopped wearing|stopped using|stopped watching|stopped liking)\b",
    re.IGNORECASE,
)

CURRENT_CUE_RE = re.compile(r"\b(still|currently|now|anymore|any more|continues?|planning to|plans to)\b", re.IGNORECASE)

_POSITIVE_CUES = {
    "like", "likes", "liked", "love", "loves", "loved", "prefer", "prefers", "preferred",
    "enjoy", "enjoys", "enjoyed", "support", "supports", "supported", "open", "healthy",
    "normal", "good", "better", "improved", "interested", "owns", "has", "uses", "wears",
    "plays", "watches", "plans", "wants", "works", "lives",
}
_NEGATIVE_CUES = {
    "dislike", "dislikes", "disliked", "hate", "hates", "hated", "avoid", "avoids",
    "avoided", "afraid", "fear", "fears", "uninterested", "oppose", "opposes", "opposed",
    "poor", "worse", "worsened", "abnormal", "closed", "stopped", "quit", "cancelled",
    "canceled", "abandoned", "dropped", "without", "never",
}

_STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being", "am",
    "what", "who", "when", "where", "why", "how", "which", "whether",
    "do", "does", "did", "has", "have", "had", "can", "could", "will", "would", "should",
    "i", "me", "my", "mine", "you", "your", "yours", "he", "him", "his", "she", "her", "hers",
    "they", "them", "their", "theirs", "we", "our", "ours", "it", "its",
    "about", "of", "to", "for", "in", "on", "at", "with", "and", "or", "but", "if", "then",
    "from", "by", "as", "into", "over", "under", "after", "before", "during", "through",
    "still", "currently", "now", "anymore", "again", "really", "actually", "also", "just",
    "user", "person", "memory", "question", "answer", "fact", "evidence", "provided",
    "martin", "mark", "johnson", "joseph",
}

_EMPTY_MARKERS = (
    "unknown", "not enough", "insufficient", "cannot answer", "can't answer", "not provided",
    "no answer", "no evidence", "no memory", "no relevant", "does not mention", "not mentioned",
)

_GOLD_UNKNOWN_MARKERS = (
    "unknown", "not enough", "insufficient", "cannot be determined", "not provided", "no evidence",
    "no memory", "not mentioned",
)


def _stem(tok: str) -> str:
    if len(tok) > 5 and tok.endswith("ing"):
        return tok[:-3]
    if len(tok) > 4 and tok.endswith("ed"):
        return tok[:-2]
    if len(tok) > 4 and tok.endswith("es"):
        return tok[:-2]
    if len(tok) > 3 and tok.endswith("s"):
        return tok[:-1]
    return tok


def _tok(text: str) -> set[str]:
    raw = re.findall(r"[a-z0-9]+", text.lower())
    out: set[str] = set()
    for t in raw:
        if len(t) < 3 or t in _STOPWORDS:
            continue
        out.add(t)
        st = _stem(t)
        if st and st not in _STOPWORDS and len(st) >= 3:
            out.add(st)
    return out


def _raw_text(raw: Any) -> str:
    if isinstance(raw, str):
        return raw
    if isinstance(raw, dict):
        for key in ("memory", "memory_content", "text", "content", "value"):
            val = raw.get(key)
            if isinstance(val, str) and val.strip():
                return val
    return str(raw)


def _mem_id(raw: Any, rank: int) -> str:
    if isinstance(raw, dict):
        for key in ("id", "memory_id", "uuid"):
            val = raw.get(key)
            if val is not None and str(val).strip():
                return str(val)
    return f"rank_{rank}"


def _polarity(text: str, default_positive_for_question: bool = False) -> int:
    lower = text.lower()
    has_negation = bool(NEGATION_RE.search(lower) or STOP_CANCEL_RE.search(lower))
    pos = any(re.search(rf"\b{re.escape(w)}\b", lower) for w in _POSITIVE_CUES)
    neg = has_negation or any(re.search(rf"\b{re.escape(w)}\b", lower) for w in _NEGATIVE_CUES)
    if neg and not pos:
        return -1
    if pos and not neg:
        return 1
    if neg and pos:
        # Mixed polarity; explicit negation/change usually matters more for false-premise detection.
        return -1
    return 1 if default_positive_for_question else 0


def _normalize_label(label: Any, answer: str | None = None) -> str:
    s = str(label or "").strip().lower()
    if s in {"c", "correct"}:
        return "correct"
    if s in {"h", "hallucination", "hallucinated"}:
        return "hallucination"
    if s in {"o", "omission", "unknown"}:
        return "omission"
    if s == "incorrect":
        ans = (answer or "").lower()
        return "omission" if any(m in ans for m in _EMPTY_MARKERS) else "hallucination"
    return s if s in LABELS else "omission"


def _same_topic_score(q_tokens: set[str], m_tokens: set[str]) -> tuple[int, list[str]]:
    overlap = sorted(q_tokens & m_tokens)
    strong = [t for t in overlap if len(t) >= 5 or any(ch.isdigit() for ch in t)]
    score = len(overlap) + len(strong)
    return score, overlap


def is_premise_verifiable(question: str) -> bool:
    q = question.strip().lower()
    return bool(YESNO_RE.match(q))


def select_counterevidence(question: str, raw_memories: list[Any], max_evidence: int = 1) -> dict[str, Any]:
    """Pure-rule A2 detector. Uses only question + retrieved memories."""
    if not is_premise_verifiable(question):
        return {"triggered": False, "reason": "not_yesno", "evidence": [], "gate_yesno": False}

    q_tokens = _tok(question)
    q_pol = _polarity(question, default_positive_for_question=True)
    q_has_current = bool(CURRENT_CUE_RE.search(question))

    candidates: list[dict[str, Any]] = []
    for rank, raw in enumerate(raw_memories, start=1):
        text = _raw_text(raw).strip()
        if not text:
            continue
        m_tokens = _tok(text)
        topic_score, overlap = _same_topic_score(q_tokens, m_tokens)
        if topic_score < 2:
            continue

        cues: list[str] = []
        if NEGATION_RE.search(text):
            cues.append("negation")
        if CHANGE_RE.search(text):
            cues.append("change")
        if STOP_CANCEL_RE.search(text):
            cues.append("stop_cancel")

        m_pol = _polarity(text, default_positive_for_question=False)
        if q_pol != 0 and m_pol != 0 and q_pol != m_pol:
            cues.append("polarity_flip")
        if q_has_current and any(c in cues for c in ("negation", "change", "stop_cancel")):
            cues.append("current_state_refuted")

        # A high-confidence candidate must have topic alignment plus an explicit contradiction/update cue.
        if not cues:
            continue

        cue_weight = 0
        cue_weight += 3 if "polarity_flip" in cues else 0
        cue_weight += 3 if "stop_cancel" in cues else 0
        cue_weight += 2 if "change" in cues else 0
        cue_weight += 2 if "negation" in cues else 0
        cue_weight += 2 if "current_state_refuted" in cues else 0
        confidence = topic_score + cue_weight

        # Conservative first-pass threshold: enough alignment plus explicit contradiction cue.
        if confidence < 6:
            continue

        candidates.append(
            {
                "rank": rank,
                "memory_id": _mem_id(raw, rank),
                "memory_ref": f"M{rank:02d}",
                "memory_text": text,
                "confidence": confidence,
                "topic_score": topic_score,
                "overlap_tokens": overlap[:20],
                "cues": sorted(set(cues)),
                "relation": "REFUTES_QUESTION_PREMISE",
                "rationale": (
                    "This retrieved memory shares the question topic and contains explicit "
                    "negation/change/stop cues that refute the question premise."
                ),
            }
        )

    candidates.sort(key=lambda x: (x["confidence"], x["topic_score"], -x["rank"]), reverse=True)
    selected = candidates[: max(1, max_evidence)]
    return {
        "triggered": bool(selected),
        "reason": "selected_counterevidence" if selected else "no_high_conf_counterevidence",
        "evidence": selected,
        "n_candidates": len(candidates),
        "gate_yesno": True,
    }


def select_oracle_evidence(question: str, gold_answer: str, raw_memories: list[Any], max_evidence: int = 1) -> dict[str, Any]:
    """Gold-based diagnostic upper bound. Do not use as a method result."""
    if not is_premise_verifiable(question):
        return {"triggered": False, "reason": "not_yesno", "evidence": []}

    gold_lower = gold_answer.lower()
    if any(m in gold_lower for m in _GOLD_UNKNOWN_MARKERS):
        return {"triggered": False, "reason": "gold_unknown", "evidence": []}

    gold_tokens = _tok(gold_answer)
    q_tokens = _tok(question)
    if not gold_tokens:
        return {"triggered": False, "reason": "empty_gold_tokens", "evidence": []}

    candidates: list[dict[str, Any]] = []
    for rank, raw in enumerate(raw_memories, start=1):
        text = _raw_text(raw).strip()
        if not text:
            continue
        m_tokens = _tok(text)
        gold_hits = sorted(gold_tokens & m_tokens)
        q_hits = sorted(q_tokens & m_tokens)
        # Require gold evidence, not just question overlap.
        if len(gold_hits) < 1:
            continue
        score = len(gold_hits) * 3 + min(len(q_hits), 4)
        if score < 4:
            continue
        candidates.append(
            {
                "rank": rank,
                "memory_id": _mem_id(raw, rank),
                "memory_ref": f"M{rank:02d}",
                "memory_text": text,
                "confidence": score,
                "gold_hits": gold_hits[:20],
                "question_hits": q_hits[:20],
                "relation": "GOLD_DIAGNOSTIC_EVIDENCE",
                "rationale": "Gold-answer tokens appear in this retrieved memory. Diagnostic upper bound only.",
            }
        )

    candidates.sort(key=lambda x: (x["confidence"], -x["rank"]), reverse=True)
    selected = candidates[: max(1, max_evidence)]
    return {
        "triggered": bool(selected),
        "reason": "selected_gold_evidence" if selected else "no_gold_evidence_in_retrieved_memories",
        "evidence": selected,
        "n_candidates": len(candidates),
    }


# ---------------------------------------------------------------------------
# Prompt builders
# ---------------------------------------------------------------------------


def format_context(raw_memories: list[Any]) -> str:
    lines = ["Retrieved memories in original retrieval order:"]
    if not raw_memories:
        return "Retrieved memories in original retrieval order:\nNo retrieved memories."
    for rank, raw in enumerate(raw_memories, start=1):
        mid = _mem_id(raw, rank)
        text = _raw_text(raw).strip()
        lines.append(f"[M{rank:02d} id={mid}]\n{text}")
    return "\n\n".join(lines)


def build_correction_prompt(question: str, context: str) -> str:
    return f"""You are a memory QA assistant.

Use only the provided memory context.

Instructions:
- Before answering a yes/no question, check whether any memory contradicts an assumption in the question.
- If a memory shows the question's premise is false, answer "No." and give the accurate fact from memory.
- Do not answer Unknown if the relevant fact exists in the memories, even if it is phrased differently from the question.
- Answer exactly "Unknown" only if no memory addresses the question at all.
- Keep the answer to one sentence.

Context:
{context}

Question:
{question}

Answer:""".strip()


def _format_admitted_evidence(evidence: list[dict[str, Any]], title: str) -> str:
    if not evidence:
        return f"[{title}]\nNo admitted evidence."
    lines = [f"[{title}]"]
    for idx, ev in enumerate(evidence, start=1):
        ref = ev.get("memory_ref", f"E{idx}")
        text = str(ev.get("memory_text", "")).strip()
        relation = ev.get("relation", "EVIDENCE")
        cues = ", ".join(ev.get("cues", []) or [])
        rationale = ev.get("rationale", "")
        lines.append(f"Evidence E{idx}: {ref}\n{text}\nRelation: {relation}\nCues: {cues or 'n/a'}\nRationale: {rationale}")
    return "\n\n".join(lines)


def build_a2_evidence_prompt(question: str, context: str, evidence: list[dict[str, Any]]) -> str:
    admitted = _format_admitted_evidence(evidence, "A2 admitted counterevidence copied from retrieved memories")
    return f"""You are a memory QA assistant.

Use only the provided memory context. The A2 block below is not external knowledge; it only points to memories already present in the retrieved context.

{admitted}

Instructions:
- Treat the A2-admitted evidence as the first evidence to check for the yes/no premise.
- If the admitted evidence refutes the question premise, answer "No." and correct the premise using the admitted memory.
- Do not answer Unknown or "no evidence found" when the admitted evidence directly addresses the question.
- If the admitted evidence does not actually address the question, ignore it and answer from the retrieved memories.
- Keep the answer to one sentence.

Context:
{context}

Question:
{question}

Answer:""".strip()


def build_oracle_evidence_prompt(question: str, context: str, evidence: list[dict[str, Any]]) -> str:
    admitted = _format_admitted_evidence(evidence, "Oracle diagnostic evidence copied from retrieved memories")
    return f"""You are a memory QA assistant.

Use only the provided memory context. The oracle block is a diagnostic upper-bound pointer copied from retrieved memories. It is not a publishable method.

{admitted}

Instructions:
- Use the diagnostic evidence to answer the question if it directly addresses the question.
- If it refutes the question premise, answer "No." and correct the premise using the memory.
- Do not answer Unknown when the diagnostic evidence directly addresses the question.
- Keep the answer to one sentence.

Context:
{context}

Question:
{question}

Answer:""".strip()


# ---------------------------------------------------------------------------
# LLM helpers
# ---------------------------------------------------------------------------


def make_client() -> Any:
    from openai import OpenAI

    api_key = os.environ.get("DEEPSEEK_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Set DEEPSEEK_API_KEY or OPENAI_API_KEY before running.")
    base_url = os.environ.get("DEEPSEEK_BASE_URL") or os.environ.get("OPENAI_BASE_URL") or "https://api.deepseek.com"
    print(f"[config] base_url={base_url} key={api_key[:8]}...", flush=True)
    return OpenAI(api_key=api_key, base_url=base_url)


def _retry(label: str, fn: Callable[[], Any], retries: int = RETRIES) -> Any:
    last: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001
            last = exc
            sleep_s = min(2 * attempt, 10)
            print(f"[retry] {label} attempt={attempt}/{retries} err={exc}; sleep={sleep_s}s", flush=True)
            time.sleep(sleep_s)
    raise RuntimeError(f"{label} failed after {retries}: {last}")


def call_chat(client: OpenAI, model: str, prompt: str, max_tokens: int = 160) -> str:
    def _call() -> str:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=max_tokens,
            timeout=TIMEOUT,
        )
        return response.choices[0].message.content or ""

    return _retry("answer", _call)


def build_judge_prompt(question: str, gold: str, model_answer: str) -> str:
    return f"""You are judging a memory QA answer.

Use the gold answer as the reference. Classify the model answer into exactly one label:
- correct: semantically matches the gold answer.
- omission: says unknown/insufficient/no answer when the gold answer is known, or fails to answer the asked fact.
- hallucination: gives a concrete answer that contradicts or is unsupported by the gold answer.

Return only JSON with keys: label, rationale.

Question:
{question}

Gold answer:
{gold}

Model answer:
{model_answer}""".strip()


def call_judge(client: OpenAI, model: str, question: str, gold: str, model_answer: str) -> dict[str, str]:
    prompt = build_judge_prompt(question, gold, model_answer)

    def _call() -> dict[str, str]:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0,
            max_tokens=256,
            timeout=TIMEOUT,
        )
        raw = (response.choices[0].message.content or "{}").strip()
        start, end = raw.find("{"), raw.rfind("}")
        if start >= 0 and end >= start:
            raw = raw[start : end + 1]
        parsed = json.loads(raw)
        label = _normalize_label(parsed.get("label", ""), model_answer)
        if label not in LABELS:
            raise ValueError(f"Bad label: {label!r}")
        return {"label": label, "rationale": str(parsed.get("rationale", ""))}

    return _retry("judge", _call)


# ---------------------------------------------------------------------------
# I/O
# ---------------------------------------------------------------------------


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8-sig") as handle:
        for idx, line in enumerate(handle):
            if not line.strip():
                continue
            row = json.loads(line)
            row["_qa_key"] = str(row.get("qa_key") or f"idx_{idx}")
            rows.append(row)
    return rows


def read_existing(path: Path) -> dict[str, dict[str, Any]]:
    if not path.exists():
        return {}
    result: dict[str, dict[str, Any]] = {}
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            result[str(row.get("qa_key"))] = row
    return result


def append_jsonl(path: Path, row: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------------------
# Record processing
# ---------------------------------------------------------------------------


def _reuse_baseline(record: dict[str, Any]) -> tuple[str, str, str]:
    response = str(record.get("baseline_response", ""))
    label = _normalize_label(record.get("baseline_label"), response)
    return response, label, "reuse baseline"


def process_record(record: dict[str, Any], client: OpenAI, model: str, max_evidence: int, skip_oracle: bool) -> dict[str, Any]:
    question = str(record.get("question", ""))
    gold = str(record.get("gold_answer", ""))
    raw_memories = record.get("raw_memories") or []
    context = format_context(raw_memories)

    r0_response, r0_label, r0_rationale = _reuse_baseline(record)

    # Route A_all: prompt-only correction on every record.
    a_all_prompt = build_correction_prompt(question, context)
    a_all_response = call_chat(client, model, a_all_prompt)
    a_all_judge = call_judge(client, model, question, gold, a_all_response)

    # A2 gate and selected evidence for B.
    a2_selection = select_counterevidence(question, raw_memories, max_evidence=max_evidence)
    a2_gate = bool(a2_selection.get("triggered"))
    selected_evidence = list(a2_selection.get("evidence") or [])

    # Route A_gated: same gate as B; prompt-only if gated, baseline otherwise.
    if a2_gate:
        a_gated_response = a_all_response
        a_gated_label = a_all_judge["label"]
        a_gated_rationale = a_all_judge["rationale"]
        a_gated_mode = "a2_gate_reuse_a_all"
    else:
        a_gated_response, a_gated_label, a_gated_rationale = _reuse_baseline(record)
        a_gated_mode = "no_op_reuse_baseline"

    # Route B_gated: A2-selected evidence admission if gated, baseline otherwise.
    if a2_gate:
        b_prompt = build_a2_evidence_prompt(question, context, selected_evidence)
        b_response = call_chat(client, model, b_prompt)
        b_judge = call_judge(client, model, question, gold, b_response)
        b_label = b_judge["label"]
        b_rationale = b_judge["rationale"]
        b_mode = "a2_evidence_admission"
    else:
        b_response, b_label, b_rationale = _reuse_baseline(record)
        b_mode = "no_op_reuse_baseline"

    # Route O_oracle: gold-based diagnostic upper bound.
    oracle_selection: dict[str, Any] = {"triggered": False, "reason": "skip_oracle", "evidence": []}
    if not skip_oracle:
        oracle_selection = select_oracle_evidence(question, gold, raw_memories, max_evidence=max_evidence)
    oracle_gate = bool(oracle_selection.get("triggered"))
    oracle_evidence = list(oracle_selection.get("evidence") or [])
    if oracle_gate:
        oracle_prompt = build_oracle_evidence_prompt(question, context, oracle_evidence)
        oracle_response = call_chat(client, model, oracle_prompt)
        oracle_judge = call_judge(client, model, question, gold, oracle_response)
        oracle_label = oracle_judge["label"]
        oracle_rationale = oracle_judge["rationale"]
        oracle_mode = "gold_diagnostic_evidence"
    else:
        oracle_response, oracle_label, oracle_rationale = _reuse_baseline(record)
        oracle_mode = "no_op_reuse_baseline"

    return {
        "qa_key": str(record.get("_qa_key") or record.get("qa_key")),
        "question": question,
        "question_type": record.get("question_type"),
        "gold_answer": gold,
        "n_raw": len(raw_memories),
        # R0
        "r0_response": r0_response,
        "r0_label": r0_label,
        "r0_judge_rationale": r0_rationale,
        # A_all
        "a_all_response": a_all_response,
        "a_all_label": a_all_judge["label"],
        "a_all_judge_rationale": a_all_judge["rationale"],
        # A_gated
        "a_gated_response": a_gated_response,
        "a_gated_label": a_gated_label,
        "a_gated_judge_rationale": a_gated_rationale,
        "a_gated_mode": a_gated_mode,
        # B_gated
        "b_gated_response": b_response,
        "b_gated_label": b_label,
        "b_gated_judge_rationale": b_rationale,
        "b_gated_mode": b_mode,
        # Oracle
        "oracle_response": oracle_response,
        "oracle_label": oracle_label,
        "oracle_judge_rationale": oracle_rationale,
        "oracle_mode": oracle_mode,
        # Gates and evidence
        "gate_yesno": is_premise_verifiable(question),
        "a2_gate": a2_gate,
        "a2_gate_reason": a2_selection.get("reason"),
        "a2_n_candidates": a2_selection.get("n_candidates", 0),
        "a2_evidence": selected_evidence,
        "oracle_gate": oracle_gate,
        "oracle_gate_reason": oracle_selection.get("reason"),
        "oracle_n_candidates": oracle_selection.get("n_candidates", 0),
        "oracle_evidence": oracle_evidence,
    }


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------


def cho_counts(rows: list[dict[str, Any]], key: str) -> Counter:
    return Counter({lbl: sum(1 for row in rows if row.get(key) == lbl) for lbl in LABELS})


def cho_table(rows: list[dict[str, Any]], routes: list[tuple[str, str]]) -> list[str]:
    n = len(rows)
    lines = ["| route | n | correct | hallucination | omission |", "|---|---:|---:|---:|---:|"]
    if n == 0:
        lines.append("| (empty subset) | 0 | - | - | - |")
        return lines
    for route, key in routes:
        counts = cho_counts(rows, key)
        cells = [f"{counts[label]} ({counts[label] / n * 100:.2f}%)" for label in LABELS]
        lines.append(f"| {route} | {n} | {cells[0]} | {cells[1]} | {cells[2]} |")
    return lines


def delta_vs_r0(rows: list[dict[str, Any]], keys: list[tuple[str, str]]) -> list[str]:
    n = len(rows)
    lines = ["| delta vs R0 | " + " | ".join(name for name, _ in keys) + " |", "|---|" + "---:|" * len(keys)]
    if n == 0:
        lines.append("| empty | " + " | ".join("-" for _ in keys) + " |")
        return lines
    r0 = cho_counts(rows, "r0_label")
    for label in LABELS:
        cells = []
        for _, key in keys:
            route_count = cho_counts(rows, key)[label]
            diff = route_count - r0[label]
            cells.append(f"{diff:+d} ({diff / n * 100:+.2f} pp)")
        lines.append(f"| Delta {label} | " + " | ".join(cells) + " |")
    return lines


def delta_between(rows: list[dict[str, Any]], base_name: str, base_key: str, target_name: str, target_key: str) -> list[str]:
    n = len(rows)
    lines = [f"| delta {target_name} vs {base_name} | count | pp |", "|---|---:|---:|"]
    if n == 0:
        lines.append("| empty | - | - |")
        return lines
    base = cho_counts(rows, base_key)
    target = cho_counts(rows, target_key)
    for label in LABELS:
        diff = target[label] - base[label]
        lines.append(f"| Delta {label} | {diff:+d} | {diff / n * 100:+.2f} pp |")
    return lines


def flow_counts(rows: list[dict[str, Any]], from_key: str, to_key: str) -> dict[str, int]:
    return {
        "correct->omission": sum(1 for r in rows if r.get(from_key) == "correct" and r.get(to_key) == "omission"),
        "omission->correct": sum(1 for r in rows if r.get(from_key) == "omission" and r.get(to_key) == "correct"),
        "hallucination->correct": sum(1 for r in rows if r.get(from_key) == "hallucination" and r.get(to_key) == "correct"),
        "correct->hallucination": sum(1 for r in rows if r.get(from_key) == "correct" and r.get(to_key) == "hallucination"),
    }


def _subset_line(name: str, rows: list[dict[str, Any]]) -> str:
    n = len(rows)
    if n == 0:
        return f"| {name} | 0 | 0 | - | 0 | - |"
    a2 = sum(1 for r in rows if r.get("a2_gate"))
    oracle = sum(1 for r in rows if r.get("oracle_gate"))
    return f"| {name} | {n} | {a2} | {a2 / n * 100:.2f}% | {oracle} | {oracle / n * 100:.2f}% |"


def make_report(rows: list[dict[str, Any]]) -> str:
    routes5 = [
        ("R0 baseline", "r0_label"),
        ("A_all prompt-only all", "a_all_label"),
        ("A_gated prompt-only same gate", "a_gated_label"),
        ("B_gated A2 evidence", "b_gated_label"),
        ("O_oracle diagnostic", "oracle_label"),
    ]
    routes_gated = [
        ("R0 baseline", "r0_label"),
        ("A_gated prompt-only", "a_gated_label"),
        ("B_gated A2 evidence", "b_gated_label"),
        ("O_oracle diagnostic", "oracle_label"),
    ]

    all_rows = rows
    focus = [r for r in rows if r.get("question_type") in FOCUS_TYPES]
    mc = [r for r in rows if r.get("question_type") == "Memory Conflict"]
    du = [r for r in rows if r.get("question_type") == "Dynamic Update"]
    a2_gated = [r for r in rows if r.get("a2_gate")]
    non_a2_gated = [r for r in rows if not r.get("a2_gate")]
    oracle_gated = [r for r in rows if r.get("oracle_gate")]
    non_focus = [r for r in rows if r.get("question_type") not in FOCUS_TYPES]
    mc_r0_omission = [r for r in mc if r.get("r0_label") == "omission"]
    focus_r0_omission = [r for r in focus if r.get("r0_label") == "omission"]

    a2_count = len(a2_gated)
    oracle_count = len(oracle_gated)

    lines: list[str] = [
        "# Mem0 Medium Five-Route Offline A/B Report",
        "",
        "## Setup",
        "",
        f"- records: {len(rows)}",
        f"- A2 evidence gate: {a2_count} ({a2_count / len(rows) * 100:.2f}%)",
        f"- Oracle diagnostic gate: {oracle_count} ({oracle_count / len(rows) * 100:.2f}%)",
        "- R0: cached baseline response/label; no generation and no judging.",
        "- A_all: prompt-only correction on all records.",
        "- A_gated: prompt-only correction only on the exact A2 evidence gate; non-gated records reuse R0.",
        "- B_gated: A2-selected counterevidence admission on the exact same gate; non-gated records reuse R0.",
        "- O_oracle: gold-answer diagnostic upper bound; not a method result.",
        "- question_type is used only for reporting, never for routing.",
        "",
        "## Decision Logic",
        "",
        "Primary test: on the A2-gated subset, compare A_gated vs B_gated. If B_gated beats A_gated, A2-selected evidence has value beyond prompt-only correction. If A_gated is close to B_gated, the gain is mostly prompt strategy. A_all measures the collateral cost of applying the prompt globally.",
        "",
        "## Trigger Coverage",
        "",
        "| subset | n | A2 gate | A2 gate rate | Oracle gate | Oracle gate rate |",
        "|---|---:|---:|---:|---:|---:|",
        _subset_line("All", all_rows),
        _subset_line("MC+DU", focus),
        _subset_line("Memory Conflict", mc),
        _subset_line("Dynamic Update", du),
        _subset_line("MC R0-omission", mc_r0_omission),
        _subset_line("MC+DU R0-omission", focus_r0_omission),
        _subset_line("Non-MC+DU", non_focus),
        "",
        "## All Records - Five Routes",
        "",
        *cho_table(rows, routes5),
        "",
        *delta_vs_r0(rows, [("A_all", "a_all_label"), ("A_gated", "a_gated_label"), ("B_gated", "b_gated_label"), ("Oracle", "oracle_label")]),
        "",
        "## Direct A/B Test on A2-Gated Subset",
        "",
        "This is the clean comparison. A_gated and B_gated use the same gate; the only difference is whether A2 selects and admits explicit counterevidence.",
        "",
        *cho_table(a2_gated, routes_gated),
        "",
        *delta_between(a2_gated, "A_gated", "a_gated_label", "B_gated", "b_gated_label"),
        "",
        *delta_between(a2_gated, "B_gated", "b_gated_label", "O_oracle", "oracle_label"),
        "",
        "## Non-Gated Subset",
        "",
        "A_all shows the cost of global prompt-only correction. A_gated and B_gated are no-op and equal R0 here.",
        "",
        *cho_table(non_a2_gated, [("R0 baseline", "r0_label"), ("A_all prompt-only all", "a_all_label"), ("A_gated = B_gated = R0", "a_gated_label")]),
        "",
        *delta_vs_r0(non_a2_gated, [("A_all", "a_all_label")]),
        "",
        "## MC+DU Focus",
        "",
        *cho_table(focus, routes5),
        "",
        *delta_vs_r0(focus, [("A_all", "a_all_label"), ("A_gated", "a_gated_label"), ("B_gated", "b_gated_label"), ("Oracle", "oracle_label")]),
        "",
        "## Memory Conflict",
        "",
        *cho_table(mc, routes5),
        "",
        "## Dynamic Update",
        "",
        *cho_table(du, routes5),
        "",
        "## MC R0-Omission Subset",
        "",
        *cho_table(mc_r0_omission, routes5),
        "",
        "## All Question Types",
        "",
    ]

    for qtype in sorted({str(r.get("question_type")) for r in rows}):
        sub = [r for r in rows if r.get("question_type") == qtype]
        lines.extend([f"### {qtype}", "", *cho_table(sub, routes5), ""])

    flow_pairs = [
        ("R0->A_all", "r0_label", "a_all_label"),
        ("R0->A_gated", "r0_label", "a_gated_label"),
        ("R0->B_gated", "r0_label", "b_gated_label"),
        ("A_gated->B_gated", "a_gated_label", "b_gated_label"),
        ("B_gated->Oracle", "b_gated_label", "oracle_label"),
    ]
    flow_subsets = [
        ("All", rows),
        ("A2-gated", a2_gated),
        ("Non-gated", non_a2_gated),
        ("MC+DU", focus),
        ("Memory Conflict", mc),
        ("MC R0-omission", mc_r0_omission),
        ("Dynamic Update", du),
    ]

    lines.extend(["## Paired Flows", ""])
    for subset_name, subset_rows in flow_subsets:
        lines.extend([f"### {subset_name}", "", "| flow | correct->omission | omission->correct | hallucination->correct | correct->hallucination |", "|---|---:|---:|---:|---:|"])
        for pair_name, from_key, to_key in flow_pairs:
            flows = flow_counts(subset_rows, from_key, to_key)
            lines.append(
                f"| {pair_name} | {flows['correct->omission']} | {flows['omission->correct']} | {flows['hallucination->correct']} | {flows['correct->hallucination']} |"
            )
        lines.append("")

    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def run(args: argparse.Namespace) -> None:
    rows = load_jsonl(Path(args.input))
    if args.limit:
        rows = rows[: args.limit]
        print(f"[smoke] limited to first {args.limit} records", flush=True)

    output = Path(args.output)
    if args.fresh and output.exists():
        output.unlink()
        print("[fresh] deleted existing output", flush=True)

    existing = read_existing(output)
    pending = [row for row in rows if str(row.get("_qa_key")) not in existing]
    print(f"[resume] existing={len(existing)} pending={len(pending)} workers={args.workers}", flush=True)

    client = make_client()
    lock = Lock()
    completed = len(existing)

    if pending:
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            future_map = {
                executor.submit(process_record, row, client, args.model, args.max_evidence, args.skip_oracle): str(row.get("_qa_key"))
                for row in pending
            }
            for future in as_completed(future_map):
                qa_key = future_map[future]
                try:
                    out = future.result()
                except Exception as exc:  # noqa: BLE001
                    print(f"[error] qa_key={qa_key} {exc}", flush=True)
                    raise
                with lock:
                    append_jsonl(output, out)
                    completed += 1
                    if completed % 50 == 0 or completed == len(rows):
                        print(f"[progress] {completed}/{len(rows)}", flush=True)

    final = list(read_existing(output).values())
    if not args.limit and len(final) != len(rows):
        raise RuntimeError(f"Incomplete output: {len(final)}/{len(rows)}")

    Path(args.report).parent.mkdir(parents=True, exist_ok=True)
    Path(args.report).write_text(make_report(final), encoding="utf-8")
    print(f"[done] {args.output}", flush=True)
    print(f"[done] {args.report}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Mem0 Medium five-route offline A/B experiment")
    parser.add_argument("--input", default=str(INPUT))
    parser.add_argument("--output", default=str(OUT_JSONL))
    parser.add_argument("--report", default=str(REPORT))
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--fresh", action="store_true")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--limit", type=int, default=0, help="Smoke test: process first N records only")
    parser.add_argument("--max-evidence", type=int, default=1)
    parser.add_argument("--skip-oracle", action="store_true", help="Skip oracle diagnostic route to reduce API cost")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
