"""Typed data schemas for the Aletheia fact-verification application layer."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

SUPPORTED = "SUPPORTED"
REFUTED = "REFUTED"
NOT_ENOUGH_INFO = "NOT_ENOUGH_INFO"
VALID_VERDICTS = (SUPPORTED, REFUTED, NOT_ENOUGH_INFO)


@dataclass(frozen=True)
class EvidenceItem:
    """A single candidate evidence sentence with global provenance."""

    id: str
    text: str
    source: str | None = None
    score: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class VerificationRequest:
    """Input payload for a single claim verification call."""

    claim: str
    evidence: list[EvidenceItem] | None = None
    top_k: int = 10
    max_draws: int = 1
    retry_threshold: float = 0.5
    prompt_style: str = "direct"

    def __post_init__(self) -> None:
        if not self.claim or not self.claim.strip():
            raise ValueError("claim must be a non-empty string")
        if self.top_k < 1:
            raise ValueError("top_k must be >= 1")
        if self.max_draws < 1:
            raise ValueError("max_draws must be >= 1")
        if not 0.0 <= self.retry_threshold <= 1.0:
            raise ValueError("retry_threshold must be in [0.0, 1.0]")


@dataclass(frozen=True)
class DrawRecord:
    """Single verifier inference draw produced during a verification trace."""

    verdict: str
    evidence_ids: list[str]
    confidence: float
    reasoning: str | None = None
    raw_text: str | None = None
    valid: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class VerificationTrace:
    """Execution trace summarizing all draws and controller stopping decision."""

    draws: list[DrawRecord] = field(default_factory=list)
    stopped_early: bool = False
    selected_draw_index: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "draws": [d.to_dict() for d in self.draws],
            "stopped_early": self.stopped_early,
            "selected_draw_index": self.selected_draw_index,
        }


@dataclass(frozen=True)
class VerificationResult:
    """Final user-facing fact verification decision and cited evidence."""

    claim: str
    verdict: str
    confidence: float
    cited_evidence: list[EvidenceItem]
    abstained: bool
    reasoning: str | None
    draws: list[DrawRecord]
    backend: str
    trace: VerificationTrace | None = None

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "claim": self.claim,
            "verdict": self.verdict,
            "confidence": self.confidence,
            "cited_evidence": [item.to_dict() for item in self.cited_evidence],
            "abstained": self.abstained,
            "reasoning": self.reasoning,
            "draws": [draw.to_dict() for draw in self.draws],
            "backend": self.backend,
        }
        if self.trace is not None:
            payload["trace"] = self.trace.to_dict()
        return payload
