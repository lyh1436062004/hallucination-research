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

CURRENT_PHRASES = {
    "as of", "up to date", "most recent", "at present",
}

SLOT_ALIASES = {
    "job_title": [
        "job title", "position", "occupation", "role", "promoted",
        "works as", "work as", "career", "profession",
    ],
    "employment": [
        "employment status", "employed", "unemployed", "retired",
        "restructuring", "career change",
    ],
    "income": [
        "monthly income", "income", "salary", "savings", "yuan", "dollar",
        "usd", "$",
    ],
    "preference": [
        "like", "likes", "liked", "dislike", "dislikes", "hates",
        "favorite", "favourite", "prefers", "preference", "interested in",
        "fascinated by",
    ],
    "health": [
        "health", "healthy", "ill", "sick", "improved", "worsened",
        "poor", "good", "below normal", "abnormal", "normal", "stable",
        "overwhelmed", "stress", "stressed",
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
    "abnormal", "overwhelmed",
}

CONTRADICTION_PAIRS = {
    ("relationship:no_partner", "relationship:has_partner"),
    ("preference:like", "preference:dislike"),
    ("health:normal", "health:abnormal"),
    ("location:old_location", "location:new_location"),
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

        preliminary = self._apply_query_counterevidence(profile, preliminary)
        preliminary = self._apply_update_chain_dominance(profile, preliminary)
        preliminary = self._apply_contradiction_pair_detector(profile, preliminary)
        preliminary = self._apply_slot_value_consolidation(profile, preliminary)
        preliminary = self._apply_temporal_dominance(profile, preliminary)
        preliminary = self._apply_slot_top1_preservation(profile, preliminary)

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

        allowed = sorted(
            allowed,
            key=lambda x: (bool(x[1].feature_values.get("slot_top1_preserved")), x[1].score),
            reverse=True,
        )
        counter = sorted(counter, key=lambda x: x[1].score, reverse=True)

        kept_allowed, overflow_blocked = self._apply_budget_with_slot_preservation(profile, allowed)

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
        requires_current = self._requires_current(q_lower)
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
        mem_semantic_labels = self._semantic_labels(text_lower)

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
            score -= 0.18

        if self._asks_health_status(profile) and not (
            {"health:normal", "health:abnormal"} & mem_semantic_labels
        ):
            reason_codes.append("NO_HEALTH_STATUS_SIGNAL")
            score -= 0.28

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
                "memory_semantic_labels": ",".join(sorted(mem_semantic_labels)),
                "timestamp": mem.timestamp or "",
            },
        )

    def _apply_query_counterevidence(
        self,
        profile: QueryProfile,
        items: list[tuple[MemoryItem, AdmissionDecision]],
    ) -> list[tuple[MemoryItem, AdmissionDecision]]:
        if not self.config.keep_counterevidence:
            return items

        query_labels = self._semantic_labels(profile.question)
        if not query_labels:
            return items

        result = list(items)
        for i, (mem, dec) in enumerate(items):
            if dec.action == AdmissionAction.BLOCK:
                continue

            mem_labels = self._semantic_labels(mem.text)
            if not self._has_contradiction(query_labels, mem_labels):
                continue

            if not self._is_query_relevant(dec):
                continue

            result[i] = (
                mem,
                AdmissionDecision(
                    memory_id=dec.memory_id,
                    action=AdmissionAction.COUNTEREVIDENCE,
                    score=dec.score,
                    reason_codes=self._add_reason(dec.reason_codes, "CONTRADICTS_QUERY_PREMISE"),
                    explanation=(
                        "The memory is relevant but contradicts a premise in the question; "
                        "it should enter the context as counterevidence."
                    ),
                    feature_values={
                        **dec.feature_values,
                        "query_semantic_labels": ",".join(sorted(query_labels)),
                        "memory_semantic_labels": ",".join(sorted(mem_labels)),
                    },
                ),
            )

        return result

    def _apply_update_chain_dominance(
        self,
        profile: QueryProfile,
        items: list[tuple[MemoryItem, AdmissionDecision]],
    ) -> list[tuple[MemoryItem, AdmissionDecision]]:
        result = list(items)

        for update_mem, update_dec in items:
            if update_dec.action == AdmissionAction.BLOCK:
                continue

            originals = self._original_memory_texts(update_mem)
            if not originals:
                continue

            for i, (candidate_mem, candidate_dec) in enumerate(result):
                if candidate_mem.id == update_mem.id:
                    continue
                if candidate_dec.action == AdmissionAction.BLOCK:
                    continue
                if candidate_dec.action == AdmissionAction.COUNTEREVIDENCE:
                    continue

                if any(self._same_memory_text(original, candidate_mem.text) for original in originals):
                    candidate_slots = set(str(candidate_dec.feature_values.get("memory_slots", "")).split(",")) - {""}
                    update_slots = set(str(update_dec.feature_values.get("memory_slots", "")).split(",")) - {""}
                    slots = (candidate_slots | update_slots) & profile.slots
                    slots = {
                        slot for slot in slots
                        if self._matches_slot_subscope(profile, candidate_mem.text, slot)
                        and self._matches_slot_subscope(profile, update_mem.text, slot)
                    }
                    if slots and not any(
                        self._can_dominate_for_slot(update_mem, candidate_mem, slot)
                        for slot in slots
                    ):
                        result[i] = (
                            candidate_mem,
                            self._preserve_decision(
                                candidate_dec,
                                "ANSWER_VALUE_PRESERVED",
                                (
                                    f"Preserved because update memory {update_mem.id} does not carry an equally "
                                    "specific answer value for the query slot."
                                ),
                            ),
                        )
                        continue

                    result[i] = (
                        candidate_mem,
                        self._block_decision(
                            candidate_dec,
                            "SUPERSEDED_BY_UPDATE_CHAIN",
                            (
                                f"Blocked because update memory {update_mem.id} lists this memory "
                                "as an original memory it supersedes."
                            ),
                        ),
                    )

        return result

    def _apply_contradiction_pair_detector(
        self,
        profile: QueryProfile,
        items: list[tuple[MemoryItem, AdmissionDecision]],
    ) -> list[tuple[MemoryItem, AdmissionDecision]]:
        result = list(items)

        for i, (mi, di) in enumerate(items):
            if result[i][1].action != AdmissionAction.ALLOW:
                continue

            labels_i = self._semantic_labels(mi.text)
            if not labels_i:
                continue

            for j, (mj, dj) in enumerate(items):
                if i == j or result[j][1].action != AdmissionAction.ALLOW:
                    continue

                labels_j = self._semantic_labels(mj.text)
                if not self._has_contradiction(labels_i, labels_j):
                    continue

                if not self._same_query_neighborhood(profile, mi, di, mj, dj):
                    continue

                older_index = self._older_or_weaker_index(i, mi, di, j, mj, dj)
                if older_index is None:
                    continue

                old_mem, old_dec = result[older_index]
                new_mem = mj if older_index == i else mi
                result[older_index] = (
                    old_mem,
                    self._block_decision(
                        old_dec,
                        "CONTRADICTED_BY_NEWER_OR_STRONGER_MEMORY",
                        (
                            "Blocked because another retrieved memory in the same query neighborhood "
                            f"contradicts it and is newer or stronger: {new_mem.id}."
                        ),
                    ),
                )

        return result

    def _apply_slot_value_consolidation(
        self,
        profile: QueryProfile,
        items: list[tuple[MemoryItem, AdmissionDecision]],
    ) -> list[tuple[MemoryItem, AdmissionDecision]]:
        if not profile.requires_current or not profile.slots:
            return items

        result = list(items)

        for slot in profile.slots:
            candidates: list[tuple[int, MemoryItem, AdmissionDecision, str]] = []
            for idx, (mem, dec) in enumerate(result):
                if dec.action != AdmissionAction.ALLOW:
                    continue
                if not self._is_query_relevant(dec):
                    continue

                values = self._extract_slot_values(mem.text)
                value = values.get(slot)
                if not value:
                    continue
                if not self._same_slot_query_scope(profile, mem, dec, slot):
                    continue
                candidates.append((idx, mem, dec, value))

            if len(candidates) < 2:
                continue

            winner = max(
                candidates,
                key=lambda item: (
                    self._slot_value_specificity(item[1], slot),
                    self._parse_time(item[1].timestamp) or datetime.min,
                    item[2].score,
                    -item[1].rank,
                ),
            )
            winner_idx, winner_mem, _, winner_value = winner

            for idx, mem, dec, value in candidates:
                if idx == winner_idx:
                    continue
                if self._same_slot_value(value, winner_value):
                    continue
                if not self._can_dominate_for_slot(winner_mem, mem, slot):
                    result[idx] = (
                        mem,
                        self._preserve_decision(
                            dec,
                            "ANSWER_VALUE_PRESERVED",
                            (
                                f"Preserved because the candidate has a more specific {slot} value "
                                f"than dominance winner {winner_mem.id}."
                            ),
                        ),
                    )
                    continue

                result[idx] = (
                    mem,
                    self._block_decision(
                        dec,
                        "OUTDATED_SLOT_VALUE",
                        (
                            f"Blocked because the query asks for the current/latest {slot}; "
                            f"memory {winner_mem.id} carries a newer or stronger slot value."
                        ),
                    ),
                )

        return result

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

                dominant_slots = mi_slots & mj_slots & profile.slots
                dominant_slots = {
                    slot for slot in dominant_slots
                    if self._matches_slot_subscope(profile, mi.text, slot)
                    and self._matches_slot_subscope(profile, mj.text, slot)
                }
                same_slot = bool(dominant_slots)
                overlapping_query_terms = (
                    float(di.feature_values.get("lexical_relevance", 0.0)) > 0
                    and float(dj.feature_values.get("lexical_relevance", 0.0)) > 0
                )

                if same_slot and overlapping_query_terms:
                    if not any(self._can_dominate_for_slot(mj, mi, slot) for slot in dominant_slots):
                        result[i] = (
                            mi,
                            self._preserve_decision(
                                di,
                                "ANSWER_VALUE_PRESERVED",
                                (
                                    f"Preserved because newer memory {mj.id} lacks an equally specific "
                                    "answer value for the query slot."
                                ),
                                extra_reason="DOMINANCE_WINNER_LACKS_SLOT_VALUE",
                            ),
                        )
                        continue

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

    def _apply_budget_with_slot_preservation(
        self,
        profile: QueryProfile,
        allowed: list[tuple[MemoryItem, AdmissionDecision]],
    ) -> tuple[list[tuple[MemoryItem, AdmissionDecision]], list[tuple[MemoryItem, AdmissionDecision]]]:
        if len(allowed) <= self.config.max_allowed:
            return allowed, []

        preserved: list[tuple[MemoryItem, AdmissionDecision]] = []
        preserved_keys: set[tuple[str, int, str]] = set()

        for slot in sorted(profile.slots):
            candidates: list[tuple[MemoryItem, AdmissionDecision]] = []
            for mem, dec in allowed:
                key = self._memory_key(mem)
                if key in preserved_keys:
                    continue
                mem_slots = set(str(dec.feature_values.get("memory_slots", "")).split(",")) - {""}
                if slot not in mem_slots:
                    continue
                if not self._matches_slot_subscope(profile, mem.text, slot):
                    continue
                if not self._has_extractable_slot_value(mem, slot):
                    continue
                candidates.append((mem, dec))

            if not candidates:
                continue

            mem, dec = max(
                candidates,
                key=lambda item: (
                    self._slot_value_specificity(item[0], slot),
                    item[1].score,
                    self._parse_time(item[0].timestamp) or datetime.min,
                    -item[0].rank,
                ),
            )
            preserved.append((
                mem,
                AdmissionDecision(
                    memory_id=dec.memory_id,
                    action=dec.action,
                    score=dec.score,
                    reason_codes=self._add_reason(dec.reason_codes, "SLOT_VALUE_TOP1_PRESERVED"),
                    explanation=dec.explanation,
                    feature_values={
                        **dec.feature_values,
                        "slot_value_top1_preserved": True,
                        "preserved_slot_value_slot": slot,
                    },
                ),
            ))
            preserved_keys.add(self._memory_key(mem))

        remaining = [
            (mem, dec)
            for mem, dec in allowed
            if self._memory_key(mem) not in preserved_keys
        ]
        remaining = sorted(remaining, key=lambda x: x[1].score, reverse=True)

        kept = (preserved + remaining)[: self.config.max_allowed]
        kept_keys = {self._memory_key(mem) for mem, _ in kept}
        overflow = [
            (mem, dec)
            for mem, dec in allowed
            if self._memory_key(mem) not in kept_keys
        ]

        return kept, overflow

    def _apply_slot_top1_preservation(
        self,
        profile: QueryProfile,
        items: list[tuple[MemoryItem, AdmissionDecision]],
    ) -> list[tuple[MemoryItem, AdmissionDecision]]:
        if not profile.slots:
            return items

        result = list(items)
        hard_block_reasons = {
            "EMPTY_MEMORY",
            "STALE_DOMINATED_BY_NEWER_MEMORY",
            "SUPERSEDED_BY_UPDATE_CHAIN",
            "CONTRADICTED_BY_NEWER_OR_STRONGER_MEMORY",
            "OUTDATED_SLOT_VALUE",
        }

        for slot in profile.slots:
            candidates: list[tuple[int, MemoryItem, AdmissionDecision]] = []
            for idx, (mem, dec) in enumerate(result):
                if dec.action == AdmissionAction.COUNTEREVIDENCE:
                    continue
                reasons = set(dec.reason_codes)
                if reasons & hard_block_reasons:
                    continue
                if not self._same_slot_query_scope(profile, mem, dec, slot):
                    continue
                candidates.append((idx, mem, dec))

            if not candidates:
                continue

            idx, mem, dec = max(
                candidates,
                key=lambda item: (
                    float(item[2].feature_values.get("retriever_score", 0.0)),
                    item[2].score,
                    self._parse_time(item[1].timestamp) or datetime.min,
                    -item[1].rank,
                ),
            )

            result[idx] = (
                mem,
                AdmissionDecision(
                    memory_id=dec.memory_id,
                    action=AdmissionAction.ALLOW,
                    score=max(dec.score, self.config.min_score),
                    reason_codes=self._add_reason(dec.reason_codes, "SLOT_TOP1_PRESERVED"),
                    explanation=(
                        "Preserved because this is the highest retriever-score memory for a query slot "
                        "and no explicit stale, superseded, or contradiction rule blocked it."
                    ),
                    feature_values={
                        **dec.feature_values,
                        "slot_top1_preserved": True,
                        "preserved_slot": slot,
                    },
                ),
            )

        return result

    def _has_extractable_slot_value(self, mem: MemoryItem, slot: str) -> bool:
        values = self._extract_slot_values(mem.text)
        return bool(values.get(slot))

    def _slot_value_specificity(self, mem: MemoryItem, slot: str) -> float:
        values = self._extract_slot_values(mem.text)
        value = values.get(slot)
        if not value:
            return 0.0

        text = mem.text.lower()
        score = 1.0
        if "changed from" in text and " to " in text:
            score += 0.5
        if any(x in text for x in ("current", "latest", "now", "as of")):
            score += 0.2
        if len(value.split()) >= 2:
            score += 0.1
        return score

    def _can_dominate_for_slot(
        self,
        winner_mem: MemoryItem,
        loser_mem: MemoryItem,
        slot: str,
    ) -> bool:
        winner_has_value = self._has_extractable_slot_value(winner_mem, slot)
        loser_has_value = self._has_extractable_slot_value(loser_mem, slot)

        if loser_has_value and not winner_has_value:
            return False

        if loser_has_value and winner_has_value:
            return (
                self._slot_value_specificity(winner_mem, slot)
                >= self._slot_value_specificity(loser_mem, slot)
            )

        return True

    def _requires_current(self, text: str) -> bool:
        return any(w in text for w in CURRENT_WORDS) or any(p in text for p in CURRENT_PHRASES)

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

    def _semantic_labels(self, text: str) -> set[str]:
        text_l = text.lower()
        labels: set[str] = set()

        if any(p in text_l for p in (
            "no_relationship", "no relationship", "has no partner", "no partner",
            "no spouse", "not married", "single",
        )):
            labels.add("relationship:no_partner")
        elif any(p in text_l for p in ("partner", "spouse", "wife", "husband", "married")):
            labels.add("relationship:has_partner")

        if re.search(r"\b(dislike|dislikes|disliked|hate|hates|hated)\b", text_l):
            labels.add("preference:dislike")
        elif re.search(r"\b(like|likes|liked|love|loves|favorite|favourite|prefers)\b", text_l):
            labels.add("preference:like")

        if any(p in text_l for p in (
            "abnormal", "poor", "worsened", "worse", "deteriorated",
            "chronic disease", "below normal", "overwhelmed", "struggling with stress",
        )):
            labels.add("health:abnormal")
        elif any(p in text_l for p in (
            "normal", "healthy", "good health", "improved", "stable", "stabilize",
        )):
            labels.add("health:normal")

        if "moved to" in text_l or "relocated to" in text_l:
            labels.add("location:new_location")
        elif re.search(r"\b(live|lives|lived|located)\b", text_l):
            labels.add("location:old_location")

        return labels

    def _has_contradiction(self, a: set[str], b: set[str]) -> bool:
        for left, right in CONTRADICTION_PAIRS:
            if (left in a and right in b) or (right in a and left in b):
                return True
        return False

    def _asks_health_status(self, profile: QueryProfile) -> bool:
        question = profile.question.lower()
        return "health" in profile.slots and any(
            phrase in question
            for phrase in (
                "health status",
                "mental health status",
                "physical health",
                "current health",
                "current mental health",
            )
        )

    def _is_query_relevant(self, dec: AdmissionDecision) -> bool:
        lexical = float(dec.feature_values.get("lexical_relevance", 0.0))
        slot_match = float(dec.feature_values.get("slot_match", 0.0))
        entity_overlap = float(dec.feature_values.get("entity_overlap", 0.0))
        return (
            lexical >= self.config.min_lexical_relevance
            or slot_match > 0
            or entity_overlap >= 0.25
        )

    def _same_query_neighborhood(
        self,
        profile: QueryProfile,
        left_mem: MemoryItem,
        left_dec: AdmissionDecision,
        right_mem: MemoryItem,
        right_dec: AdmissionDecision,
    ) -> bool:
        left_slots = set(str(left_dec.feature_values.get("memory_slots", "")).split(",")) - {""}
        right_slots = set(str(right_dec.feature_values.get("memory_slots", "")).split(",")) - {""}
        same_slot = bool(left_slots & right_slots)
        if profile.slots:
            same_slot = same_slot and bool((left_slots | right_slots) & profile.slots)

        left_tokens = self._tokenize(left_mem.text)
        right_tokens = self._tokenize(right_mem.text)
        query_overlap = bool((left_tokens & profile.tokens) and (right_tokens & profile.tokens))
        entity_overlap = bool(left_tokens & right_tokens & profile.tokens)

        return same_slot and (query_overlap or entity_overlap)

    def _same_slot_query_scope(
        self,
        profile: QueryProfile,
        mem: MemoryItem,
        dec: AdmissionDecision,
        slot: str,
    ) -> bool:
        mem_slots = set(str(dec.feature_values.get("memory_slots", "")).split(",")) - {""}
        if slot not in mem_slots:
            return False
        if not self._matches_slot_subscope(profile, mem.text, slot):
            return False

        mem_tokens = self._tokenize(mem.text)
        return bool(mem_tokens & profile.tokens) or float(dec.feature_values.get("lexical_relevance", 0.0)) > 0

    def _matches_slot_subscope(self, profile: QueryProfile, memory_text: str, slot: str) -> bool:
        if slot != "health":
            return True

        question = profile.question.lower()
        memory = memory_text.lower()
        asks_physical = "physical health" in question
        asks_mental = "mental health" in question

        if asks_physical:
            return "physical health" in memory
        if asks_mental:
            return "mental health" in memory
        return True

    def _extract_slot_values(self, text: str) -> dict[str, str]:
        text_l = text.lower()
        values: dict[str, str] = {}

        if "job_title" in self._extract_slots(text_l):
            values["job_title"] = self._extract_after_change(text_l) or self._first_match(
                text_l,
                [
                    r"job title (?:is|changed from .*? to|changed to)\s+([^.,;]+)",
                    r"(?:promoted to|became|role as|works as|working as)\s+(?:a |an |the )?([^.,;]+)",
                    r"as\s+([^.,;]+?)\s+(?:at|in|for|,|\.|$)",
                ],
            )

        if "employment" in self._extract_slots(text_l):
            values["employment"] = self._extract_after_change(text_l) or self._first_match(
                text_l,
                [
                    r"employment status (?:is|changed from .*? to|changed to)\s+([^.,;]+)",
                    r"status changed from .*? to\s+([^.,;]+)",
                    r"\b(retired|employed|unemployed|self-employed)\b",
                ],
            )

        if "income" in self._extract_slots(text_l):
            values["income"] = self._first_match(
                text_l,
                [
                    r"(?:monthly income|income|salary).*?from\s+([\$0-9, ]+)\s+to\s+([\$0-9, ]+(?:yuan|usd|dollars?)?)",
                    r"(?:monthly income|income|salary).*?(?:is|changed to|became)\s+([\$0-9, ]+(?:yuan|usd|dollars?)?)",
                    r"([\$][0-9,]+|[0-9,]+\s*(?:yuan|usd|dollars?))",
                ],
            )

        if "health" in self._extract_slots(text_l):
            values["health"] = self._extract_after_change(text_l) or self._first_match(
                text_l,
                [
                    r"(?:mental health status|physical health|health status).*?(?:is|changed from .*? to|changed to)\s+([^.,;]+)",
                    r"\b(excellent|good|normal|stable|improved|abnormal|mildly abnormal|poor|worsened|overwhelmed)\b",
                ],
            )

        if "relationship" in self._extract_slots(text_l):
            values["relationship"] = self._first_match(
                text_l,
                [
                    r"(?:partner status|relationship status).*?(?:is|:)\s+([^.,;]+)",
                    r"\b(no_relationship|no relationship|has no partner|married|partner|spouse|wife|husband)\b",
                ],
            )

        if "location" in self._extract_slots(text_l):
            values["location"] = self._first_match(
                text_l,
                [
                    r"(?:moved to|relocated to|lives in|live in|located in)\s+([^.,;]+)",
                ],
            )

        if "preference" in self._extract_slots(text_l):
            values["preference"] = self._first_match(
                text_l,
                [
                    r"\b(likes?|loves?|prefers|dislikes?|hates?)\s+([^.,;]+)",
                    r"(?:preference update|removed dislike for|removed like for)\s+([^.,;]+)",
                ],
            )

        return {slot: self._normalize_slot_value(value) for slot, value in values.items() if value}

    def _extract_after_change(self, text: str) -> str | None:
        return self._first_match(
            text,
            [
                r"changed from ['\"]?[^'\"]+['\"]? to ['\"]?([^'\".,;]+)",
                r"changed from [^.,;]+ to ([^.,;]+)",
            ],
        )

    def _first_match(self, text: str, patterns: list[str]) -> str | None:
        for pattern in patterns:
            match = re.search(pattern, text)
            if not match:
                continue
            if match.lastindex and match.lastindex >= 2:
                return match.group(match.lastindex)
            return match.group(1)
        return None

    def _normalize_slot_value(self, value: str) -> str:
        value = value.lower().strip(" .,:;\"'")
        value = re.sub(r"\s+", " ", value)
        return value

    def _same_slot_value(self, left: str, right: str) -> bool:
        left_n = self._normalize_slot_value(left)
        right_n = self._normalize_slot_value(right)
        if left_n == right_n:
            return True
        return left_n in right_n or right_n in left_n

    def _older_or_weaker_index(
        self,
        i: int,
        mi: MemoryItem,
        di: AdmissionDecision,
        j: int,
        mj: MemoryItem,
        dj: AdmissionDecision,
    ) -> int | None:
        ti = self._parse_time(mi.timestamp)
        tj = self._parse_time(mj.timestamp)

        if ti and tj:
            if ti < tj:
                return i
            if tj < ti:
                return j
            return None

        if ti and not tj:
            return j
        if tj and not ti:
            return i

        if di.score < dj.score:
            return i
        if dj.score < di.score:
            return j
        return None

    def _original_memory_texts(self, mem: MemoryItem) -> list[str]:
        originals = mem.metadata.get("original_memories") if isinstance(mem.metadata, dict) else None
        is_update = str(mem.metadata.get("is_update", "")).lower() == "true" if isinstance(mem.metadata, dict) else False
        if not originals and not is_update:
            return []
        if isinstance(originals, list):
            return [str(x) for x in originals if str(x).strip()]
        if isinstance(originals, str) and originals.strip():
            return [originals]
        return []

    def _same_memory_text(self, original: str, candidate: str) -> bool:
        left = self._normalize_memory_text(original)
        right = self._normalize_memory_text(candidate)
        if not left or not right:
            return False
        if left in right or right in left:
            return True

        left_tokens = set(left.split())
        right_tokens = set(right.split())
        overlap = len(left_tokens & right_tokens)
        return overlap / max(1, min(len(left_tokens), len(right_tokens))) >= 0.82

    def _normalize_memory_text(self, text: str) -> str:
        text = re.sub(r"\[[^\]]+\]", " ", text.lower())
        text = re.sub(r"[^a-z0-9_]+", " ", text)
        return " ".join(t for t in text.split() if t not in STOPWORDS)

    def _block_decision(
        self,
        dec: AdmissionDecision,
        reason: str,
        explanation: str,
    ) -> AdmissionDecision:
        return AdmissionDecision(
            memory_id=dec.memory_id,
            action=AdmissionAction.BLOCK,
            score=dec.score,
            reason_codes=self._add_reason(dec.reason_codes, reason),
            explanation=explanation,
            feature_values=dec.feature_values,
        )

    def _preserve_decision(
        self,
        dec: AdmissionDecision,
        reason: str,
        explanation: str,
        extra_reason: str | None = None,
    ) -> AdmissionDecision:
        reasons = self._add_reason(dec.reason_codes, reason)
        if extra_reason:
            reasons = self._add_reason(reasons, extra_reason)
        return AdmissionDecision(
            memory_id=dec.memory_id,
            action=AdmissionAction.ALLOW,
            score=max(dec.score, self.config.min_score),
            reason_codes=reasons,
            explanation=explanation,
            feature_values={
                **dec.feature_values,
                "answer_value_preserved": True,
            },
        )

    def _add_reason(self, reasons: list[str], reason: str) -> list[str]:
        return reasons if reason in reasons else reasons + [reason]

    def _memory_key(self, mem: MemoryItem) -> tuple[str, int, str]:
        return (mem.id, mem.rank, mem.text[:80])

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
        for fmt in (
            "%Y-%m-%d",
            "%Y/%m/%d",
            "%Y-%m-%d %H:%M:%S",
            "%b %d, %Y, %H:%M:%S",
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
