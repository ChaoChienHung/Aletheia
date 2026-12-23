# Documentation sync workflow

Use after a change to behavior, interfaces, data, workflows, or documentation.

1. Use [../README.md](../README.md) to find the authoritative documents, and check whether the root README, `AGENTS.md`, or a feature README is affected.
2. Update only those documents and the necessary navigation. Link instead of keeping another copy.
3. Move finished tasks from `TODO.md` to `REVIEW.md`, and update `HANDOFF.md`.
4. Run `python3 tools/check_docs.py` and report anything unverified.
