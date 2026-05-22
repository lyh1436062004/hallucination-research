# a2/controller.py

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable

from .schemas import (
    AdmissionAction,
    AdmissionBundle,
    AdmissionDecision,
    MemoryItem,
    QueryProfile,
)


STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "am", "be", "been",
    "what", "who", "when", "where", "why", "how", "which",
    "do", "does", "did", "has", "have", "had",
    "i", "me", "my", "you", "your", "he", "she", "his", "her", "they", "their",
    "now", "current", "currently", "latest", "recent", "recently",
    "about", "of", "to", "for", "in", "on", "at", "with", "and", "or",
}

CURRENT_WORDS = {
    "now", "current", "currently", "latest", "recent", "recently",
    "today", "still", "after", "updated", "new", "changed",
}

SLOT_ALIASES = {
    "job_title": [
        "job title", "position", "occupation", "role", "promoted",
        "works as", "work as", "career", "profession",
    ],
    "preference": [
        "like", "likes", "liked", "dislike", "dislikes", "hates",
        "favorite", "favourite", "prefers", "preference", "interested in",
        "fascinated by",
    ],
    "health": [
        "health", "healthy", "ill", "sick", "improved", "worsened",
        "poor", "good", "below normal",
    ],
    "relationship": [
        "friend", "partner", "spouse", "wife", "husband", "mother",
        "father", "sister", "brother", "colleague", "relationship",
    ],
    "location": [
        "live", "lives", "lived", "located", "address", "city", "country",
        "moved", "move to",
    ],
    "schedule": [
        "plan", "plans", "schedule", "appointment", "meeting", "trip",
        "visit", "deadline",
    ],
    "event": [
        "happened", "event", "experience", "attended", "joined",
        "started", "finished", "graduated", "met",
    ],
}

POSITIVE_WORDS = {
    "like", "likes", "liked", "love", "loves", "favorite", "favourite",
    "prefers", "improved", "better", "good", "support", "supports",
    "fascinated", "promoted",
}

NEGATIVE_WORDS = {
    "dislike", "dislikes", "hates", "hate", "worsened", "worse",
    "poor", "oppose", "opposes", "against", "not", "never",
}


@dataclass
class ControllerConfig:
    min_score: float = 0.30
    min_lexical_relevance: float = 0.08
    max_allowed: int = 8
    block_stale_when_current_query: bool = True
    keep_counterevidence: bool = True


class RetrievedMemoryAdmissionController:
    def __init__(self, config: ControllerConfig | None = None):
        self.config = config or ControllerConfig()

    def admit(self, question: str, memories: list[MemoryItem]) -> AdmissionBundle:
        profile = self._profile_query(question)
        preliminary: list[tuple[MemoryItem, AdmissionDecision]] = []

        for mem in memories:
            decision = self._score_one(profile, mem, total=len(memories))
            preliminary.append((mem, decision))

        preliminary = self._apply_temporal_dominance(profile, preliminary)

        allowed: list[tuple[MemoryItem, AdmissionDecision]] = []
        blocked: list[tuple[MemoryItem, AdmissionDecision]] = []
        counter: list[tuple[MemoryItem, AdmissionDecision]] = []

        for mem, dec in preliminary:
            if dec.action == AdmissionAction.COUNTEREVIDENCE:
                counter.append((mem, dec))
            elif dec.action == AdmissionAction.ALLOW:
                allowed.append((mem, dec))
            else:
                blocked.append((mem, dec))

        allowed = sorted(allowed, key=lambda x: x[1].score, reverse=True)
        counter = sorted(counter, key=lambda x: x[1].score, reverse=True)

        # context budget: keep the best allowed memories
        kept_allowed = allowed[: self.config.max_allowed]
        overflow_blocked = allowed[self.config.max_allowed :]

        for mem, old_dec in overflow_blocked:
            blocked.append((
                mem,
                AdmissionDecision(
                    memory_id=old_dec.memory_id,
                    action=AdmissionAction.BLOCK,
                    score=old_dec.score,
                    reason_codes=old_dec.reason_codes + ["CONTEXT_BUDGET_EXCEEDED"],
                    explanation="Blocked because higher-scoring admissible memories already fill the context budget.",
                    feature_values=old_dec.feature_values,
                )
            ))

        if counter:
            answer_policy = "answer_with_correction"
        elif kept_allowed:
            answer_policy = "answer"
        else:
            answer_policy = "insufficient_memory"

        return AdmissionBundle(
            question=question,
            allowed=kept_allowed,
            blocked=blocked,
            counterevidence=counter,
            answer_policy=answer_policy,
        )

    def _profile_query(self, question: str) -> QueryProfile:
        q_lower = question.lower()
        tokens = self._tokenize(q_lower)
        slots = self._extract_slots(q_lower)
        requires_current = any(w in q_lower for w in CURRENT_WORDS)
        polarity = self._polarity(q_lower)

        return QueryProfile(
            question=question,
            tokens=tokens,
            slots=slots,
            requires_current=requires_current,
            polarity=polarity,
        )

    def _score_one(self, profile: QueryProfile, mem: MemoryItem, total: int) -> AdmissionDecision:
        text_lower = mem.text.lower().strip()
        reason_codes: list[str] = []

        if not text_lower:
            return AdmissionDecision(
                memory_id=mem.id,
                action=AdmissionAction.BLOCK,
                score=0.0,
                reason_codes=["EMPTY_MEMORY"],
                explanation="The memory text is empty.",
            )

        mem_tokens = self._tokenize(text_lower)
        mem_slots = self._extract_slots(text_lower)

        lexical = self._query_coverage(profile.tokens, mem_tokens)
        slot_match = self._slot_match(profile.slots, mem_slots)
        entity_overlap = self._entity_overlap(profile.tokens, mem_tokens)

        rank_score = 1.0 - (mem.rank / max(total, 1))
        retriever_score = mem.retriever_score if mem.retriever_score is not None else rank_score
        retriever_score = max(0.0, min(1.0, float(retriever_score)))

        freshness = self._freshness_score(mem.timestamp)

        score = (
            0.40 * lexical
            + 0.25 * slot_match
            + 0.15 * entity_overlap
            + 0.10 * retriever_score
            + 0.10 * freshness
        )

        if lexical < self.config.min_lexical_relevance and slot_match == 0:
            reason_codes.append("LOW_QUERY_RELEVANCE")
            score -= 0.15

        if profile.slots and not mem_slots:
            reason_codes.append("NO_RECOGNIZED_MEMORY_SLOT")
            score -= 0.05

        q_pol = profile.polarity
        m_pol = self._polarity(text_lower)

        is_counterevidence = (
            self.config.keep_counterevidence
            and q_pol != 0
            and m_pol != 0
            and q_pol != m_pol
            and (slot_match > 0 or lexical >= self.config.min_lexical_relevance)
        )

        if is_counterevidence:
            reason_codes.append("CONTRADICTS_QUERY_PREMISE")
            action = AdmissionAction.COUNTEREVIDENCE
            explanation = (
                "The memory is relevant but appears to contradict a premise in the question; "
                "it should enter the context as counterevidence."
            )
        elif score >= self.config.min_score:
            reason_codes.append("ADMISSIBLE")
            action = AdmissionAction.ALLOW
            explanation = "The memory is sufficiently relevant and passes the current admission rules."
        else:
            reason_codes.append("LOW_ADMISSION_SCORE")
            action = AdmissionAction.BLOCK
            explanation = "The memory does not provide enough admissible evidence for this query."

        return AdmissionDecision(
            memory_id=mem.id,
            action=action,
            score=round(score, 4),
            reason_codes=reason_codes,
            explanation=explanation,
            feature_values={
                "lexical_relevance": round(lexical, 4),
                "slot_match": slot_match,
                "entity_overlap": round(entity_overlap, 4),
                "retriever_score": round(retriever_score, 4),
                "freshness_score": round(freshness, 4),
                "query_slots": ",".join(sorted(profile.slots)),
                "memory_slots": ",".join(sorted(mem_slots)),
                "query_requires_current": profile.requires_current,
                "query_polarity": q_pol,
                "memory_polarity": m_pol,
                "timestamp": mem.timestamp or "",
            },
        )

    def _apply_temporal_dominance(
        self,
        profile: QueryProfile,
        items: list[tuple[MemoryItem, AdmissionDecision]],
    ) -> list[tuple[MemoryItem, AdmissionDecision]]:
        if not self.config.block_stale_when_current_query:
            return items

        if not profile.requires_current:
            return items

        result = list(items)

        for i, (mi, di) in enumerate(items):
            if di.action == AdmissionAction.BLOCK:
                continue

            ti = self._parse_time(mi.timestamp)
            if ti is None:
                continue

            for j, (mj, dj) in enumerate(items):
                if i == j or dj.action == AdmissionAction.BLOCK:
                    continue

                tj = self._parse_time(mj.timestamp)
                if tj is None or tj <= ti:
                    continue

                # Same query slot and overlapping key tokens: newer memory dominates older memory.
                mi_slots = set(str(di.feature_values.get("memory_slots", "")).split(",")) - {""}
                mj_slots = set(str(dj.feature_values.get("memory_slots", "")).split(",")) - {""}

                same_slot = bool(mi_slots & mj_slots & profile.slots)
                overlapping_query_terms = (
                    float(di.feature_values.get("lexical_relevance", 0.0)) > 0
                    and float(dj.feature_values.get("lexical_relevance", 0.0)) > 0
                )

                if same_slot and overlapping_query_terms:
                    result[i] = (
                        mi,
                        AdmissionDecision(
                            memory_id=di.memory_id,
                            action=AdmissionAction.BLOCK,
                            score=di.score,
                            reason_codes=di.reason_codes + ["STALE_DOMINATED_BY_NEWER_MEMORY"],
                            explanation=(
                                "The query asks for the current/latest state. "
                                f"This memory is older than {mj.id}, which matches the same slot."
                            ),
                            feature_values=di.feature_values,
                        ),
                    )
                    break

        return result

    def _tokenize(self, text: str) -> set[str]:
        toks = re.findall(r"[a-zA-Z0-9_]+", text.lower())
        return {t for t in toks if t not in STOPWORDS and len(t) >= 2}

    def _extract_slots(self, text: str) -> set[str]:
        slots = set()
        for slot, aliases in SLOT_ALIASES.items():
            for alias in aliases:
                if alias in text:
                    slots.add(slot)
                    break
        return slots

    def _query_coverage(self, q_tokens: set[str], m_tokens: set[str]) -> float:
        if not q_tokens:
            return 0.0
        return len(q_tokens & m_tokens) / len(q_tokens)

    def _slot_match(self, q_slots: set[str], m_slots: set[str]) -> float:
        if not q_slots:
            return 0.0
        return 1.0 if q_slots & m_slots else 0.0

    def _entity_overlap(self, q_tokens: set[str], m_tokens: set[str]) -> float:
        if not q_tokens:
            return 0.0
        overlap = q_tokens & m_tokens
        return min(1.0, len(overlap) / max(1, min(len(q_tokens), 4)))

    def _polarity(self, text: str) -> int:
        pos = any(w in text for w in POSITIVE_WORDS)
        neg = any(w in text for w in NEGATIVE_WORDS)

        if pos and not neg:
            return 1
        if neg and not pos:
            return -1
        return 0

    def _freshness_score(self, timestamp: str | None) -> float:
        dt = self._parse_time(timestamp)
        if dt is None:
            return 0.5
        # absolute value is not important in V0; this just keeps timestamped memories from being penalized
        return 0.7

    def _parse_time(self, timestamp: str | None) -> datetime | None:
        if not timestamp:
            return None

        text = timestamp.strip()
        for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y-%m-%d %H:%M:%S"):
            try:
                return datetime.strptime(text[:19], fmt)
            except ValueError:
                pass

        try:
            return datetime.fromisoformat(text)
        except ValueError:
            return None
