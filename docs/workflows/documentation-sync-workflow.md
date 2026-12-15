# Documentation sync workflow

Use after a change to behavior, interfaces, data, experiments, workflows, or documentation.

1. Identify affected behavior, contracts (especially `core/interfaces.py` and the train/eval split), workflows, and documentation entry points.
2. Use [docs/README.md](../README.md) to find the authoritative documents. Check whether `README.md`, `AGENTS.md`, `Experiment-log.md`, `INSIGHT.md`, and subsystem docs (`verifier/docs/`, `agent/docs/`) are affected.
3. Update only the authoritative documents and the necessary navigation. Link to a definition rather than maintaining another copy.
4. Check changed paths and links; run the checks that fit the change (see `AGENTS.md` Commands) and report any unverified areas.
