# REVIEW

Completed work awaiting owner review. Remove items once accepted; add follow-up work to [TODO.md](TODO.md).

## Awaiting review

- [ ] **Migration from `assignment/rl-test` to `Projects/Aletheia` + Kuriyo-style documentation & `app/` layer**
  - **Delivered:**
    - Preserved pre-migration uncommitted edits and Overleaf/report files in baseline snapshot commit on `main`.
    - Reorganized root documentation around the **Aletheia** identity and Kuriyo's tracking pattern ([README.md](README.md), [AGENTS.md](AGENTS.md), [Experiment-log.md](Experiment-log.md), [INSIGHT.md](INSIGHT.md), [HANDOFF.md](HANDOFF.md), [TODO.md](TODO.md), [docs/README.md](docs/README.md), [docs/specs/architecture-spec.md](docs/specs/architecture-spec.md)).
    - Built standalone [app/](app/) package (`schemas.py`, `pipeline.py`, `cli.py`, `__main__.py`, `tests/test_pipeline.py`) with `FactCheckPipeline`, `MockVerifierBackend`, lazy `LocalVerifierBackend` / `FeverIndexRetriever`, and confidence-gated retry controller.
  - **Evidence:** `python3 -m unittest discover -s app/tests -v`, CLI smoke check (`python3 -m app --backend mock --json`), and existing `agent/tests` / stdlib `verifier/tests`.
  - **Review focus:**
    - Confirm you want to keep `rl` branch and historical `Group1_*.pdf` or prune them before pushing to a new GitHub repo.
    - Verify the `app/` JSON output schema and CLI flags match how you plan to integrate Aletheia into downstream projects/APIs.
