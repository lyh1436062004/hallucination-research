# a2/schemas.py

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class AdmissionAction(str, Enum):
    ALLOW = "allow"
    BLOCK = "block"
    COUNTEREVIDENCE = "counterevidence"


@dataclass
class MemoryItem:
    id: str
    text: str
    rank: int
    retriever_score: Optional[float] = None
    timestamp: Optional[str] = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class QueryProfile:
    question: str
    tokens: set[str]
    slots: set[str]
    requires_current: bool
    polarity: int
    # polarity: +1 positive, -1 negative, 0 neutral


@dataclass
class AdmissionDecision:
    memory_id: str
    action: AdmissionAction
    score: float
    reason_codes: list[str]
    explanation: str
    feature_values: dict[str, float | str | int | bool] = field(default_factory=dict)


@dataclass
class AdmissionBundle:
    question: str
    allowed: list[tuple[MemoryItem, AdmissionDecision]]
    blocked: list[tuple[MemoryItem, AdmissionDecision]]
    counterevidence: list[tuple[MemoryItem, AdmissionDecision]]
    answer_policy: str
    # answer_policy: "answer", "answer_with_correction", "insufficient_memory"
