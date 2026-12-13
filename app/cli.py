"""Command-line interface for Aletheia fact verification."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from app.pipeline import FactCheckPipeline, FeverIndexRetriever, LocalVerifierBackend, MockVerifierBackend
from app.schemas import EvidenceItem, VerificationRequest


def _load_evidence_file(path_str: str) -> list[EvidenceItem]:
    path = Path(path_str)
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        data = json.loads(raw)
        if not isinstance(data, list):
            raise ValueError("JSON evidence file must contain a list of strings or objects")
        items: list[EvidenceItem] = []
        for idx, entry in enumerate(data):
            if isinstance(entry, str):
                items.append(EvidenceItem(id=f"ev-{idx + 1}", text=entry, source=path.name))
            elif isinstance(entry, dict) and "text" in entry:
                items.append(
                    EvidenceItem(
                        id=str(entry.get("id") or f"ev-{idx + 1}"),
                        text=str(entry["text"]),
                        source=entry.get("source") or path.name,
                        score=entry.get("score"),
                    )
                )
            else:
                raise ValueError(f"Unsupported evidence entry at index {idx}")
        return items

    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    return [EvidenceItem(id=f"ev-{idx + 1}", text=line, source=path.name) for idx, line in enumerate(lines)]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m app",
        description="Aletheia: evidence-grounded claim verification CLI.",
    )
    parser.add_argument("--claim", required=True, help="Claim text to verify.")
    parser.add_argument(
        "--evidence",
        action="append",
        default=[],
        help="Inline evidence sentence (can be repeated).",
    )
    parser.add_argument(
        "--evidence-file",
        default=None,
        help="Path to a .txt (one sentence per line) or .json evidence file.",
    )
    parser.add_argument(
        "--use-fever-index",
        action="store_true",
        help="Query local FEVER BM25/SQLite index when inline evidence is omitted.",
    )
    parser.add_argument(
        "--backend",
        choices=("mock", "local"),
        default="mock",
        help="Verifier backend ('mock' for offline CPU check, 'local' for HuggingFace+LoRA).",
    )
    parser.add_argument("--model", default="Qwen/Qwen3.5-2B", help="Base model for --backend local.")
    parser.add_argument("--adapter", default=None, help="Optional LoRA adapter path(s) for --backend local.")
    parser.add_argument(
        "--prompt-style",
        choices=("direct", "cot_brief", "cot_native"),
        default="direct",
        help="Prompt style for verification.",
    )
    parser.add_argument("--top-k", type=int, default=10, help="Maximum evidence sentences to inspect.")
    parser.add_argument("--max-draws", type=int, default=1, help="Maximum controller verifier draws.")
    parser.add_argument(
        "--retry-threshold",
        type=float,
        default=0.5,
        help="Confidence threshold for early STOP when max-draws > 1.",
    )
    parser.add_argument("--json", action="store_true", dest="as_json", help="Print formatted JSON result.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    inline_items: list[EvidenceItem] | None = None
    if args.evidence or args.evidence_file:
        inline_items = [
            EvidenceItem(id=f"inline-{idx + 1}", text=text, source="inline")
            for idx, text in enumerate(args.evidence)
        ]
        if args.evidence_file:
            inline_items.extend(_load_evidence_file(args.evidence_file))

    retriever = FeverIndexRetriever() if (inline_items is None and args.use_fever_index) else None
    if args.backend == "mock":
        verifier = MockVerifierBackend()
    else:
        verifier = LocalVerifierBackend(
            model_name=args.model,
            adapter=args.adapter,
            prompt_style=args.prompt_style,
        )

    pipeline = FactCheckPipeline(verifier=verifier, retriever=retriever)
    request = VerificationRequest(
        claim=args.claim,
        evidence=inline_items,
        top_k=args.top_k,
        max_draws=args.max_draws,
        retry_threshold=args.retry_threshold,
        prompt_style=args.prompt_style,
    )
    result = pipeline.verify(request)

    if args.as_json:
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    else:
        cited = ", ".join(item.id for item in result.cited_evidence) or "none"
        print(f"Verdict: {result.verdict} (confidence={result.confidence:.3f}, abstained={result.abstained})")
        print(f"Cited evidence: {cited}")
        if result.reasoning:
            print(f"Reasoning: {result.reasoning}")
    return 0
