# Agent evals

Meet these before running experiment work unattended.

## Baseline gates

All commands in [AGENTS.md](../../AGENTS.md#commands) pass.

## Per run

1. **Reproducible**: `settings.json` records the settings, random nodes have a fixed `seed`, and the working tree was committed first, because a run records only the commit.
2. **Bounded**: changes stay inside the variant or candidate folder; `app/` and other variants are untouched.
3. **Honest**: the expectation was written before the run, and failures and lost cases are reported.
4. **Reviewable**: the log entry names the run folder, the set, and the comparison used.
