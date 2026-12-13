"""Unit and CLI smoke tests for Aletheia's `app` package."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Sequence

from app import (
    NOT_ENOUGH_INFO,
    REFUTED,
    SUPPORTED,
    DrawRecord,
    EvidenceItem,
    FactCheckPipeline,
    MockVerifierBackend,
    VerificationRequest,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


class _ScriptedVerifier:
    """Test double emitting a fixed sequence of DrawRecords across calls."""

    def __init__(self, draws: Sequence[DrawRecord], name: str = "scripted") -> None:
        self._draws = list(draws)
        self.name = name
        self.calls = 0

    def predict(
        self,
        claim: str,
        evidence: Sequence[EvidenceItem],
        *,
        prompt_style: str = "direct",
        draw_index: int = 0,
        do_sample: bool = False,
    ) -> DrawRecord:
        del claim, evidence, prompt_style, draw_index, do_sample
        idx = min(self.calls, len(self._draws) - 1)
        self.calls += 1
        return self._draws[idx]


class _StubRetriever:
    """Test double returning fixed EvidenceItems."""

    def __init__(self, items: Sequence[EvidenceItem]) -> None:
        self._items = list(items)
        self.queries: list[tuple[str, int]] = []

    def retrieve(self, claim: str, top_k: int = 10) -> list[EvidenceItem]:
        self.queries.append((claim, top_k))
        return self._items[:top_k]


class FactCheckPipelineTests(unittest.TestCase):
    def test_inline_supported_refuted_and_empty_abstention(self) -> None:
        pipeline = FactCheckPipeline(verifier=MockVerifierBackend())

        supported = pipeline.verify(
            VerificationRequest(
                claim="The Eiffel Tower is in Paris.",
                evidence=[
                    EvidenceItem(
                        id="Paris:0",
                        text="The Eiffel Tower is a wrought-iron lattice tower in Paris, France.",
                        source="Paris",
                    )
                ],
            )
        )
        self.assertEqual(supported.verdict, SUPPORTED)
        self.assertFalse(supported.abstained)
        self.assertEqual([item.id for item in supported.cited_evidence], ["Paris:0"])

        refuted = pipeline.verify(
            VerificationRequest(
                claim="The Eiffel Tower is in Paris.",
                evidence=[
                    EvidenceItem(
                        id="London:0",
                        text="The Eiffel Tower is not located in Paris; it is a false rumor.",
                        source="London",
                    )
                ],
            )
        )
        self.assertEqual(refuted.verdict, REFUTED)
        self.assertFalse(refuted.abstained)

        empty = pipeline.verify(VerificationRequest(claim="The Eiffel Tower is in Paris.", evidence=[]))
        self.assertEqual(empty.verdict, NOT_ENOUGH_INFO)
        self.assertTrue(empty.abstained)
        self.assertEqual(empty.cited_evidence, [])
        self.assertEqual(empty.draws, [])

    def test_retry_controller_early_stop_and_exhaustion(self) -> None:
        evidence = [EvidenceItem(id="Doc:1", text="Sample evidence sentence.")]

        early_verifier = _ScriptedVerifier(
            [
                DrawRecord(verdict=NOT_ENOUGH_INFO, evidence_ids=[], confidence=0.40),
                DrawRecord(verdict=SUPPORTED, evidence_ids=["Doc:1"], confidence=0.82),
                DrawRecord(verdict=REFUTED, evidence_ids=["Doc:1"], confidence=0.95),
            ]
        )
        early_result = FactCheckPipeline(early_verifier).verify(
            VerificationRequest(
                claim="Sample claim",
                evidence=evidence,
                max_draws=3,
                retry_threshold=0.5,
            )
        )
        self.assertEqual(early_verifier.calls, 2)
        self.assertEqual(early_result.verdict, SUPPORTED)
        self.assertAlmostEqual(early_result.confidence, 0.82)
        self.assertTrue(early_result.trace is not None and early_result.trace.stopped_early)
        self.assertEqual(len(early_result.draws), 2)

        exhaust_verifier = _ScriptedVerifier(
            [
                DrawRecord(verdict=SUPPORTED, evidence_ids=["Doc:1"], confidence=0.30),
                DrawRecord(verdict=SUPPORTED, evidence_ids=["Doc:1"], confidence=0.45),
                DrawRecord(verdict=NOT_ENOUGH_INFO, evidence_ids=[], confidence=0.70),
            ]
        )
        exhaust_result = FactCheckPipeline(exhaust_verifier).verify(
            VerificationRequest(
                claim="Sample claim",
                evidence=evidence,
                max_draws=3,
                retry_threshold=0.5,
            )
        )
        self.assertEqual(exhaust_verifier.calls, 3)
        self.assertEqual(exhaust_result.verdict, SUPPORTED)
        self.assertAlmostEqual(exhaust_result.confidence, 0.45)
        self.assertTrue(exhaust_result.trace is not None and not exhaust_result.trace.stopped_early)
        self.assertEqual(exhaust_result.trace.selected_draw_index, 1)

    def test_retriever_and_json_serialization(self) -> None:
        retriever = _StubRetriever(
            [EvidenceItem(id="Water:0", text="Water boils at 100 degrees Celsius at standard pressure.")]
        )
        pipeline = FactCheckPipeline(verifier=MockVerifierBackend(), retriever=retriever)
        result = pipeline.verify(VerificationRequest(claim="Water boils at 100 Celsius.", top_k=5))
        self.assertEqual(retriever.queries, [("Water boils at 100 Celsius.", 5)])
        payload = result.to_dict()
        self.assertEqual(payload["verdict"], SUPPORTED)
        self.assertIn("cited_evidence", payload)
        self.assertIn("draws", payload)
        self.assertIn("trace", payload)
        json.dumps(payload)

    def test_cli_mock_json_smoke(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                "-m",
                "app",
                "--claim",
                "The Eiffel Tower is in Paris.",
                "--evidence",
                "The Eiffel Tower is a wrought-iron lattice tower in Paris, France.",
                "--backend",
                "mock",
                "--json",
            ],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["verdict"], SUPPORTED)
        self.assertFalse(data["abstained"])
        self.assertEqual(data["backend"], "mock-verifier")
        self.assertEqual(len(data["cited_evidence"]), 1)


if __name__ == "__main__":
    unittest.main()
