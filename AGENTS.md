# AGENTS

Root instructions and repo-wide non-regression invariants for Aletheia (Python 3.9+, standard library only so far). Terminology, the repository map, and the only full documentation-ownership map live in [README.md](README.md); feature-to-doc routes live in [docs/README.md](docs/README.md).

- **Use the project**: read [app/README.md](app/README.md).
- **Run experiments**: read [experiments/README.md](experiments/README.md), then the `INSIGHT.md` of the family or feature once it exists.

## Commands

Run the smallest relevant check first, and all of them before handoff:

```bash
python3 -m unittest discover -s app/tests
python3 -m unittest discover -s experiments -t experiments
python3 tools/check_docs.py       # Doc links, template leftovers, file sizes, TODO nesting
```

## Boundaries

### Always

- **Enter through the indexes first**: before any non-trivial task, read [docs/README.md](docs/README.md), open what it routes the task to, and read [README.md](README.md). When resuming work, read [HANDOFF.md](HANDOFF.md) and check `git status --short`.
- Record the expected result before running a comparison.
- When editing a doc, read the surrounding sections to prevent contradictions and duplication.
- Review your diff and report what was verified and what was not.
- Update `HANDOFF.md` when in-progress state changes or no work remains (hard limit 6 KiB); never copy the backlog from `TODO.md`.

### Ask first

- Downloading models or datasets: state the source and size.
- Moving a method into `app/`, installing dependencies, deleting runs or data, or pushing.
- When a contract is ambiguous: report verified facts and the smallest workable option.

### Never

- Commit weights, private data, caches, or credentials.
- Tune on a test set, or run a test set twice for the same run.
- Treat unassigned items in `TODO.md` or `REVIEW.md` as active work to resume.

## Repo-wide non-regression invariants

- **One direction**: `app/` never imports from `experiments/`. Experiments use `app/core/`, and the `app` baseline uses only the app's own nodes, so what is measured is what ships.
- **One pipeline per feature**: `app/<Feature>/` holds exactly one `pipeline.json`. Candidates stay in `experiments/Pipeline/<Feature>/<candidate>/`.
- **Self-contained variants**: everything about a variant stays in its folder, and variants never import from each other.
- **Frozen results**: a variant with a logged result is frozen; copy it to change it.
- **One change at a time**: change one node per comparison.
- **Evidence before adoption**: a method enters `app/` only with a clear gain on a test set that was not used for tuning. The owner decides; copy it, and leave the variant in place.

## Documentation & Skills

1. **`docs/`**: to add a route, edit [docs/README.md](docs/README.md), not this file.
2. **`skills/`**: none yet. Repo-specific procedures go in `docs/workflows/`.

When a procedure is performed a second time, document it. When a mistake repeats, add a test where a check can judge it reliably.
