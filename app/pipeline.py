"""Application pipeline, backends, and confidence-gated controller for Aletheia."""

from __future__ import annotations

import re
from typing import Protocol, Sequence

from app.schemas import (
    NOT_ENOUGH_INFO,
    REFUTED,
    SUPPORTED,
    VALID_VERDICTS,
    DrawRecord,
    EvidenceItem,
    VerificationRequest,
    VerificationResult,
    VerificationTrace,
)

_TOKEN_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "in",
        "is",
        "it",
        "of",
        "on",
        "or",
        "that",
        "the",
        "to",
        "was",
        "were",
        "with",
    }
)
_NEGATION_WORDS = frozenset({"not", "never", "no", "neither", "nor", "false", "incorrect", "contrary"})


class EvidenceRetriever(Protocol):
    """Protocol for retrieving candidate evidence sentences for a claim."""

    def retrieve(self, claim: str, top_k: int = 10) -> list[EvidenceItem]:
        """Return up to top_k EvidenceItem objects ordered by relevance."""


class VerifierBackend(Protocol):
    """Protocol for a single verifier pass over (claim, evidence)."""

    name: str

    def predict(
        self,
        claim: str,
        evidence: Sequence[EvidenceItem],
        *,
        prompt_style: str = "direct",
        draw_index: int = 0,
        do_sample: bool = False,
    ) -> DrawRecord:
        """Run one verification pass and return a DrawRecord with global evidence IDs."""


def _content_tokens(text: str) -> set[str]:
    return {tok for tok in _TOKEN_RE.findall(text.lower()) if tok not in _STOPWORDS and len(tok) > 1}


class MockVerifierBackend:
    """Deterministic, zero-dependency offline verifier for tests and CPU smoke checks."""

    def __init__(self, name: str = "mock-verifier") -> None:
        self.name = name

    def predict(
        self,
        claim: str,
        evidence: Sequence[EvidenceItem],
        *,
        prompt_style: str = "direct",
        draw_index: int = 0,
        do_sample: bool = False,
    ) -> DrawRecord:
        del prompt_style, draw_index, do_sample
        if not evidence:
            return DrawRecord(
                verdict=NOT_ENOUGH_INFO,
                evidence_ids=[],
                confidence=1.0,
                reasoning="No evidence sentences were supplied.",
            )

        claim_tokens = _content_tokens(claim)
        if not claim_tokens:
            return DrawRecord(
                verdict=NOT_ENOUGH_INFO,
                evidence_ids=[],
                confidence=0.5,
                reasoning="Claim contains no matchable content tokens.",
            )

        claim_has_neg = bool(set(_TOKEN_RE.findall(claim.lower())) & _NEGATION_WORDS)
        scored: list[tuple[float, bool, EvidenceItem]] = []
        for item in evidence:
            ev_tokens = _content_tokens(item.text)
            overlap = len(claim_tokens & ev_tokens) / len(claim_tokens)
            ev_has_neg = bool(set(_TOKEN_RE.findall(item.text.lower())) & _NEGATION_WORDS)
            scored.append((overlap, ev_has_neg != claim_has_neg, item))

        scored.sort(key=lambda row: row[0], reverse=True)
        best_overlap, polarity_mismatch, best_item = scored[0]

        if best_overlap < 0.35:
            return DrawRecord(
                verdict=NOT_ENOUGH_INFO,
                evidence_ids=[],
                confidence=round(min(0.9, 0.5 + (0.35 - best_overlap)), 4),
                reasoning="Insufficient token overlap between claim and provided evidence.",
            )

        cited = [item.id for overlap, _, item in scored[:5] if overlap >= 0.35]
        verdict = REFUTED if polarity_mismatch else SUPPORTED
        confidence = round(min(0.99, 0.45 + 0.5 * best_overlap), 4)
        reasoning = (
            f"Negation/polarity mismatch in {best_item.id} (overlap={best_overlap:.2f})."
            if verdict == REFUTED
            else f"Claim aligns with {best_item.id} (overlap={best_overlap:.2f})."
        )
        return DrawRecord(
            verdict=verdict,
            evidence_ids=cited,
            confidence=confidence,
            reasoning=reasoning,
        )


class FeverIndexRetriever:
    """Lazy wrapper over agent.agent_loop.FeverSearch (requires local FEVER SQLite/BM25 index)."""

    def __init__(self) -> None:
        from agent.agent_loop import FeverSearch

        self._search = FeverSearch()

    def retrieve(self, claim: str, top_k: int = 10) -> list[EvidenceItem]:
        hits = self._search(claim, k=top_k)
        return [
            EvidenceItem(
                id=f"{hit['page']}:{hit['line']}",
                text=hit["text"],
                source=hit["page"],
                score=hit.get("score"),
            )
            for hit in hits
        ]


class LocalVerifierBackend:
    """Lazy wrapper over verifier.model.LocalModel + LoRA adapters."""

    def __init__(
        self,
        model_name: str = "Qwen/Qwen3.5-2B",
        adapter: str | None = None,
        prompt_style: str = "direct",
        max_new_tokens: int = 160,
    ) -> None:
        from verifier.model import (
            COT_BRIEF_SYSTEM,
            NATIVE_THINKING_SYSTEM,
            SYSTEM,
            LocalModel,
            MAX_CITED,
            label_probs,
            parse,
            render,
        )

        style_map = {
            "direct": (SYSTEM, False, max_new_tokens),
            "cot_brief": (COT_BRIEF_SYSTEM, False, max(max_new_tokens, 256)),
            "cot_native": (NATIVE_THINKING_SYSTEM, True, max(max_new_tokens, 512)),
        }
        if prompt_style not in style_map:
            raise ValueError(f"Unsupported prompt_style {prompt_style!r}; expected one of {list(style_map)}")
        system_prompt, enable_thinking, resolved_tokens = style_map[prompt_style]

        self._render = render
        self._parse = parse
        self._label_probs = label_probs
        self._max_cited = MAX_CITED
        self._model = LocalModel(
            name=model_name,
            batch_size=1,
            adapter=adapter,
            system_prompt=system_prompt,
            max_new_tokens=resolved_tokens,
            enable_thinking=enable_thinking,
            do_sample=False,
        )
        self.name = self._model.name

    def predict(
        self,
        claim: str,
        evidence: Sequence[EvidenceItem],
        *,
        prompt_style: str = "direct",
        draw_index: int = 0,
        do_sample: bool = False,
    ) -> DrawRecord:
        del prompt_style
        self._model.do_sample = do_sample
        if do_sample:
            self._model.temperature = 0.7
            self._model.top_p = 0.9

        shown = [
            (f"E{idx + 1}", item.source or item.id.split(":", 1)[0], idx, item.text)
            for idx, item in enumerate(evidence)
        ]
        by_eid = {f"E{idx + 1}": item.id for idx, item in enumerate(evidence)}
        prompt = self._render(claim, shown)
        generation = self._model.run([prompt], seed=draw_index)[0]

        obj, ok = self._parse(generation["text"])
        verdict = obj.get("verdict") if ok.get("verdict") else None
        valid = bool(ok.get("format") and ok.get("verdict") and ok.get("evidence") and verdict in VALID_VERDICTS)

        raw_cited = obj.get("evidence") or []
        cited_ids = [by_eid[eid] for eid in raw_cited if eid in by_eid][: self._max_cited]
        if verdict == NOT_ENOUGH_INFO:
            cited_ids = []

        probs = self._label_probs(generation.get("tokens") or []) or {}
        if verdict and verdict in probs:
            confidence = float(probs[verdict])
        elif isinstance(obj.get("confidence"), (int, float)):
            confidence = float(obj["confidence"])
        else:
            confidence = 0.0

        return DrawRecord(
            verdict=verdict or NOT_ENOUGH_INFO,
            evidence_ids=cited_ids,
            confidence=confidence,
            reasoning=obj.get("reasoning"),
            raw_text=generation.get("text"),
            valid=valid,
        )


class FactCheckPipeline:
    """End-to-end verification pipeline combining retrieval, verifier, and retry controller."""

    def __init__(
        self,
        verifier: VerifierBackend,
        retriever: EvidenceRetriever | None = None,
    ) -> None:
        self.verifier = verifier
        self.retriever = retriever

    def verify(self, request: VerificationRequest) -> VerificationResult:
        """Verify a claim against inline or retrieved evidence."""
        evidence = self._resolve_evidence(request)
        if not evidence:
            return VerificationResult(
                claim=request.claim,
                verdict=NOT_ENOUGH_INFO,
                confidence=1.0,
                cited_evidence=[],
                abstained=True,
                reasoning="No evidence provided or retrieved.",
                draws=[],
                backend=self.verifier.name,
                trace=VerificationTrace(draws=[], stopped_early=False, selected_draw_index=None),
            )

        evidence_by_id = {item.id: item for item in evidence}
        draws: list[DrawRecord] = []
        selected_idx: int | None = None
        stopped_early = False
        use_sampling = request.max_draws > 1

        for draw_idx in range(request.max_draws):
            draw = self.verifier.predict(
                request.claim,
                evidence,
                prompt_style=request.prompt_style,
                draw_index=draw_idx,
                do_sample=use_sampling,
            )
            draws.append(draw)
            if (
                draw.valid
                and draw.verdict in (SUPPORTED, REFUTED)
                and draw.confidence >= request.retry_threshold
            ):
                selected_idx = draw_idx
                stopped_early = draw_idx < request.max_draws - 1
                break

        if selected_idx is None:
            selected_idx = self._select_fallback_draw(draws)

        chosen = draws[selected_idx]
        cited_items = [evidence_by_id[eid] for eid in chosen.evidence_ids if eid in evidence_by_id]
        abstained = chosen.verdict == NOT_ENOUGH_INFO or not chosen.valid

        return VerificationResult(
            claim=request.claim,
            verdict=chosen.verdict if chosen.valid else NOT_ENOUGH_INFO,
            confidence=chosen.confidence,
            cited_evidence=[] if abstained else cited_items,
            abstained=abstained,
            reasoning=chosen.reasoning,
            draws=draws,
            backend=self.verifier.name,
            trace=VerificationTrace(
                draws=draws,
                stopped_early=stopped_early,
                selected_draw_index=selected_idx,
            ),
        )

    def _resolve_evidence(self, request: VerificationRequest) -> list[EvidenceItem]:
        if request.evidence is not None:
            return list(request.evidence)[: request.top_k]
        if self.retriever is None:
            return []
        return list(self.retriever.retrieve(request.claim, top_k=request.top_k))

    @staticmethod
    def _select_fallback_draw(draws: Sequence[DrawRecord]) -> int:
        valid_indices = [idx for idx, d in enumerate(draws) if d.valid]
        pool = valid_indices if valid_indices else list(range(len(draws)))
        decisive = [idx for idx in pool if draws[idx].verdict in (SUPPORTED, REFUTED)]
        candidates = decisive if decisive else pool
        return max(candidates, key=lambda idx: draws[idx].confidence)
