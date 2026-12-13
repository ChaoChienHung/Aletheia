# AGENTS

Root instructions and **repo-wide non-regression invariants** for **Aletheia** (evidence-grounded fact verifier: application layer + reproducible FEVER SFT/DPO/GRPO/controller experiments). Keep this file concise (`< 150 lines`); see `docs/index.md` for detailed navigation.

## Commands

Run the smallest relevant check first:

```bash
python3 -m unittest discover -s app/tests -v                           # Application pipeline & CLI tests (CPU)
python3 -m app --claim "Water boils at 100C." --evidence "At standard pressure, water boils at 100 degrees Celsius." --backend mock --json
python3 -m unittest discover -s agent/tests -v                         # Agent & controller policy tests
python3 -m unittest verifier/tests/test_eval_verifier_reasoning.py verifier/tests/test_score_predictions.py -v
```

For Slurm experiments on NUS SoC, use `verifier/train.sbatch`, `verifier/dpo_pilot.sbatch`, `verifier/grpo_after_dpo.sbatch`, `agent/train.sbatch`, and `agent/eval.sbatch` from the repo root.

## Boundaries

### Always

- Read `HANDOFF.md` and `git status --short` before acting; distinguish validation/dev metrics from held-out claims and observed outputs from unrun plans.
- Keep `app/` decoupled from heavy ML imports (`torch`, `transformers`) at module import time so CLI smoke tests and `app/tests/` always run on CPU without GPU packages.
- Preserve existing module import paths (`core/`, `retrieval/`, `verifier/`, `agent/`, `utils/`) so historical evaluation commands and Slurm jobs remain valid.
- Keep the frozen 900-claim FEVER dev set (`verifier/data/eval/`) strictly for evaluation—never route dev claims into SFT, DPO, GRPO, or controller training sets.
- Update `Experiment-log.md`, `INSIGHT.md`, and `HANDOFF.md` whenever new runs, evidence, or stopping points change.

### Ask first

- Installing dependencies, downloading the 21 GB FEVER/BM25 data, deleting historical evaluation artifacts, submitting Slurm jobs, or pushing to remote remotes (`origin` / `personal`).
- Modifying frozen interfaces in `core/interfaces.py`, reward formulas in `core/reward.py`, or shared prompt/parse logic in `verifier/model.py`.

### Never

- Mutate historical `metrics.json`, `meta.json`, or `predictions.jsonl` run artifacts to rewrite provenance; use a new `RUN_NAME` for any rerun.
- Commit raw datasets (`verifier/data/fever/`), checkpoints (`*.safetensors`, `*.pt`, `*.bin`), local `output/` PDFs, terminal `slurm-*.out` logs, `verifier/INSIGHT.md`, or `.env` credentials.
- Train or tune prompts/thresholds on the 900 dev claims and present the score as an independent held-out gain.

## Subsystem Map

| Subsystem | Scope | Entry / Docs |
| --- | --- | --- |
| Application (`app/`) | Runnable `FactCheckPipeline`, backends, CLI | [docs/architecture.md](docs/architecture.md), [app/README or CLI](app/cli.py) |
| Core (`core/`) | Frozen `Search`/`Verify` protocols & rewards | [core/interfaces.py](core/interfaces.py), [core/reward.py](core/reward.py) |
| Verifier (`verifier/`) | Qwen3.5-2B SFT/DPO/GRPO training & eval | [verifier/TODO.md](verifier/TODO.md), [verifier/docs/plan.md](verifier/docs/plan.md) |
| Agent (`agent/`) | Search/verify loop & RSI-Jev controller | [agent/TODO.md](agent/TODO.md), [agent/docs/controller-workflow-and-results.md](agent/docs/controller-workflow-and-results.md) |
| Retrieval (`retrieval/`) | FEVER Wikipedia SQLite + BM25 index | [verifier/docs/data.md](verifier/docs/data.md) |

## Repo-Wide Non-Regression Invariants

- **Frozen tool contract**: Fields in `core/interfaces.py` (`Hit`, `Verdict`, `Search`, `Verify`) may be extended, never renamed or removed.
- **Lazy backend isolation**: `app/` must import cleanly and pass `app/tests/` in a minimal Python 3.12 stdlib environment without requiring `torch`, `transformers`, or `pytest`.
- **Train/eval split isolation**: `verifier/data/eval/` (900 dev claims) and `verifier/data/train/` / `agent/data/controller_split/` must maintain zero ID overlap.
- **Reproducible experiment records**: Every run reports exact claim IDs, retrieval condition, prompt style, token cap, and output path in `Experiment-log.md`.
