# Verification rules

Commands are in [AGENTS.md](../../AGENTS.md#commands). Report failures, skipped checks, and remaining risks.

## Every change

- Inspect the diff for unrelated changes, weights, and private data.
- Run the relevant tests first, and every check before handoff.

## As applicable

- **Runner or shared code in `app/core/`**: run both test suites, since experiments depend on it. A change to shared helpers invalidates cached node results by design.
- **Node**: test it on its own, including missing input and an empty result.
- **Pipeline**: run it on a small set and read a few outputs, not only the score.
- **Scoring or data**: re-run the baseline, because earlier results are not comparable.
- **Conclusion**: report cases gained and lost and the number of cases. "Not significant" on a small set does not mean "equally good".
- **App**: run `app/cli.py` with a real request, including one that should fail.
