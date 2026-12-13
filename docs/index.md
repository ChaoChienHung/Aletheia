# Aletheia — Documentation Index

Aletheia combines an **application layer** (`app/`) for practical evidence-grounded fact verification with a **research & experiment layer** (`verifier/`, `agent/`, `retrieval/`, `core/`) built on FEVER.

## Start Here

1. Root [README.md](../README.md) — Overview, name origin, headline results, and quick start
2. Root [AGENTS.md](../AGENTS.md) — Commands, boundaries, and repo-wide invariants
3. Root [HANDOFF.md](../HANDOFF.md) — Current state and immediate next steps
4. [Architecture Spec](architecture.md) — How `app/` wraps `core/`, `retrieval/`, `verifier/`, and `agent/`

---

## Root Tracking Files

- [Experiment-log.md](../Experiment-log.md) — Chronological ledger of Verifier and Controller runs
- [INSIGHT.md](../INSIGHT.md) — Verified facts, limitations, and hypotheses (`H<n>`)
- [TODO.md](../TODO.md) — Application & experiment backlog (`Agent-ready`, `Owner-led`, `Ideas`)
- [REVIEW.md](../REVIEW.md) — Delivered work awaiting owner verification

## Subsystem Documentation

### Verifier (`verifier/docs/`)
- [plan.md](../verifier/docs/plan.md) — System design and evaluation protocol
- [data.md](../verifier/docs/data.md) — FEVER dataset, BM25/SQLite index setup, and splits
- [models.md](../verifier/docs/models.md) — Model choices and adapter notes
- [sft-probe.md](../verifier/docs/sft-probe.md) — Initial SFT baselines
- [cot-teacher-rejection-audit.md](../verifier/docs/cot-teacher-rejection-audit.md) — Teacher CoT validation & mechanical repair audit
- [grpo-results.md](../verifier/docs/grpo-results.md) — Native-thinking GRPO experiments
- [prompted-baseline-results.md](../verifier/docs/prompted-baseline-results.md) — Base/SFT prompt sweeps
- [related-work.md](../verifier/docs/related-work.md) — External benchmark and method map

### Agent & Controller (`agent/docs/`)
- [controller-workflow-and-results.md](../agent/docs/controller-workflow-and-results.md) — Chunked verification, RSI-Jev STOP/RETRY + KEEP/DROP results
- [evidence-batches.md](../agent/docs/evidence-batches.md) — 10-sentence batch generation schema
- [trace-format.md](../agent/docs/trace-format.md) — Fixed loop trace schema

### Reports (`reports/`)
- [verifier-controller-report-draft.md](../reports/verifier-controller-report-draft.md) — Full technical report draft
- [overleaf/](../reports/overleaf/) — LaTeX manuscript sources
