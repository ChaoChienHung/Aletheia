# Handoff

Updated: 2026-12-15. Branch: `main` (branched from `rl`).

## Snapshot

- **Docs restructured (2026-12-15, uncommitted)**: replaced the wiki-style `docs/index.md` with `docs/README.md` (Find by task, Feature navigation, classification); moved `docs/architecture.md` → `docs/specs/architecture-spec.md`; added `docs/rules/documentation-rules.md` and `docs/workflows/documentation-sync-workflow.md`; `AGENTS.md` now uses the fixed-entry Documentation & Skills section (Subsystem Map rows moved to `docs/README.md`). `app/tests` pass.
- **Migration completed**: Moved repository from `assignment/rl-test` to `Projects/Aletheia`.
- **Two-track layout established**:
  - Kept all research code paths intact (`core/`, `retrieval/`, `verifier/`, `agent/`, `utils/`) so existing Slurm jobs and Python `-m` invocations remain backward-compatible.
  - Added Kuriyo-style root documentation (`README.md` with *Aletheia* name origin, `AGENTS.md`, `Experiment-log.md`, `INSIGHT.md`, `TODO.md`, `REVIEW.md`, `docs/README.md`, `docs/specs/architecture-spec.md`).
  - Added `app/` practical fact-verification package (`FactCheckPipeline`, `MockVerifierBackend`, `LocalVerifierBackend`, `FeverIndexRetriever`, CLI `python3 -m app`, and `app/tests/test_pipeline.py`).
- **Git remotes**: `origin` points to `https://github.com/ChaoChienHung/Aletheia.git` with `main` pushed (legacy `Group1_*.pdf` removed from `main`; old `ChaoChienHung/rl-test.git` is a strict subset of `main`).

## Verified State

- `python3 -m unittest discover -s app/tests -v` — passes on CPU with stdlib only.
- `python3 -m app --claim ... --evidence ... --backend mock --json` — verified end-to-end CLI output.
- Existing `agent/tests` and stdlib `verifier/tests` verified without regression (note: `verifier/tests/test_reward.py` requires `pytest`, and `verifier/tests/test_cot_sft_train_data.py` requires the local 5,500-row CoT dataset).

## Immediate Next Steps

1. Connect `app/` to an HTTP API (e.g., FastAPI) or live web/wiki retriever so `FactCheckPipeline` can serve outside the offline FEVER SQLite index.
2. On SoC, run the pending `SFT4500 → DPO500 → GRPO500` comparison (`verifier/dpo_rollouts.sbatch`) if continuing verifier RL experiments.
