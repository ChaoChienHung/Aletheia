# TODO

## Related

- [REVIEW.md](REVIEW.md): completed work awaiting human review.
- [HANDOFF.md](HANDOFF.md): the previous stopping point.
- [AGENTS.md](AGENTS.md): working rules.

## Task rules

- Write one task per checkbox with a clear outcome and acceptance criteria. Record scope and dependencies only when they affect implementation.
- Optional sub-items are nested two spaces under a broad task. Check a parent only after every sub-item is checked or removed; `python3 tools/check_docs.py` flags violations.
- Move finished work to `REVIEW.md`.

## Task classification

- `P0..P4` describe importance and impact, not implementation cost.
- `Agent-friendly`: clear rules and acceptance; can be delegated with little confirmation.
- `Author-driven`: depends on the owner's judgment, taste, or direction.

## Author-driven

- [ ] P1 Define the `Verify` output
  - **Decision needed:** the verdict labels, including what to return when the evidence is insufficient, and the fields of one piece of evidence.
  - **Acceptance:** [app/Verify/README.md](app/Verify/README.md) states the format, and scoring can judge it.

- [ ] P1 Choose the first evaluation set
  - **Depends on:** the verdict labels.
  - **Decision needed:** a public dataset or a small self-made one, and which part is held out for testing.
  - **Acceptance:** `experiments/core/data.py` loads it, and its source, size, and terms are documented.

## Agent-friendly

- [ ] P1 Build a first simple pipeline
  - **Depends on:** both decisions above.
  - **Scope:** one plain `Retrieval` variant and one plain `Judgment` variant, connected as a `Verify` candidate. It is a baseline, not a method to ship.
  - **Acceptance:** it runs on validation, and its result and typical mistakes are logged.

- [ ] P2 Score the evidence as well as the verdict
  - **Context:** the current metric is accuracy, so a correct verdict with irrelevant evidence counts as solved.
  - **Depends on:** the evidence format.
  - **Acceptance:** `experiments/core/scoring.py` reports both, with tests for a correct verdict backed by wrong evidence.
