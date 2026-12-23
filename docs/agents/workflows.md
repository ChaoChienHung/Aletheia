# Agent workflows

Design recurring agent work in four steps: **Scope → Build → Eval → Schedule**.

1. **Scope**: name the inputs, the folders it may write, and what it must not do.
2. **Build**: reuse the runner and `experiments/core/` instead of separate scripts.
3. **Eval**: run it by hand until it meets [evals.md](evals.md).
4. **Schedule**: automate only after manual runs are stable, and send summaries to a place the owner reviews.

No workflow is automated yet. Candidates, once a first pipeline exists:

- **Regression run**: run the `app` candidate on validation after a change to shared code, and report cases gained and lost.
- **Error review**: group wrong verdicts by cause, for the owner to read before choosing the next experiment.
