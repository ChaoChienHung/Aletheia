# Handoff

Updated: 2026-12-13. Branch: `main` (branched from `rl`).

## Snapshot

- **Migration completed**: Moved repository from `assignment/rl-test` to `Projects/Aletheia`.
- **Two-track layout established**:
  - Kept all research code paths intact (`core/`, `retrieval/`, `verifier/`, `agent/`, `utils/`) so existing Slurm jobs and Python `-m` invocations remain backward-compatible.
  - Added Kuriyo-style root documentation (`README.md` with *Aletheia* name origin, `AGENTS.md`, `Experiment-log.md`, `INSIGHT.md`, `TODO.md`, `REVIEW.md`, `docs/index.md`, `docs/architecture.md`).
  - Added `app/` practical fact-verification package (`FactCheckPipeline`, `MockVerifierBackend`, `LocalVerifierBackend`, `FeverIndexRetriever`, CLI `python3 -m app`, and `app/tests/test_pipeline.py`).
- **Git remotes**: Still pointing to `origin` (`kwangyy/rl-test.git`) and `personal` (`ChaoChienHung/rl-test.git`)—not pushed yet. Historical `Group1_*.pdf` remains tracked from `rl-test`.

## Verified State

- `python3 -m unittest discover -s app/tests -v` — passes on CPU with stdlib only.
- `python3 -m app --claim ... --evidence ... --backend mock --json` — verified end-to-end CLI output.
- Existing `agent/tests` and stdlib `verifier/tests` verified without regression (note: `verifier/tests/test_reward.py` requires `pytest`, and `verifier/tests/test_cot_sft_train_data.py` requires the local 5,500-row CoT dataset).

## Immediate Next Steps

1. Create a new GitHub repository for `Aletheia`, update `git remote set-url origin <url>`, and decide whether to remove the legacy `Group1_*.pdf` before pushing `main`.
2. Connect `app/` to an HTTP API (e.g., FastAPI) or live web/wiki retriever so `FactCheckPipeline` can serve outside the offline FEVER SQLite index.
3. On SoC, run the pending `SFT4500 → DPO500 → GRPO500` comparison (`verifier/dpo_rollouts.sbatch`) if continuing verifier RL experiments.
