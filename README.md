# Aletheia

Aletheia is an evidence-grounded fact-checking project: given a claim, it finds evidence and decides whether the evidence supports it. `experiments/` compares methods, and `app/` holds the one pipeline chosen per feature; both use the same runner.

The project is at the planning stage. The structure and runner are ready, but no fact-checking pipeline is implemented yet.

## Related

- [AGENTS.md](AGENTS.md): agent instructions and repo-wide invariants.
- [docs/](docs/README.md): rules, workflows, and design notes; enter through `docs/README.md`.
- [app/README.md](app/README.md) and [experiments/README.md](experiments/README.md): the contracts of the two halves.

## Quick start

1. Install Python 3.9 or later. The runner and experiment tools use only the standard library; later nodes may need their own packages.
2. Run the checks under [Common commands](#common-commands).
3. Read [experiments/README.md](experiments/README.md) to add the first variant. `app/cli.py` has no feature to run until a pipeline is adopted.

## Terminology

- **Feature**: something the app does for people, such as `Verify`.
- **Module**: one part of a pipeline that is studied on its own, such as `Retrieval`.
- **Family / variant**: one approach within a module, and one implementation of it.
- **Node**: a step in a pipeline: a folder with a `node.py`.
- **Pipeline**: nodes connected in a `pipeline.json`. A **candidate** is a pipeline being compared in `experiments/Pipeline/`.
- **Run**: one execution of a variant or pipeline with fixed settings and saved results.
- **Claim, evidence, verdict**: the input, what supports or contradicts it, and the decision.

## Repository Map

```text
Aletheia/
├── app/                # What people and agents use: one selected pipeline per feature
│   ├── core/           # Runner and helpers shared with experiments
│   └── Verify/         # Check a claim against evidence (no pipeline yet)
├── experiments/        # Compare methods: variants, candidate pipelines, runs, conclusions
│   ├── core/           # Data loading, scoring, comparison, and the run layout
│   └── Pipeline/       # Candidate pipelines per feature
├── docs/               # rules/, workflows/, design/, agents/ (see docs/README.md)
├── tools/              # Documentation check
├── AGENTS.md           # Agent instructions and repo-wide invariants
├── HANDOFF.md          # Latest stopping point
├── TODO.md             # Unfinished and long-term tasks
├── REVIEW.md           # Completed work awaiting human review
└── README.md           # Project entry point and everyday workflow
```

## Everyday workflow

1. Build or change a variant in `experiments/`, and compare it with a baseline.
2. When a method clearly wins, the owner decides whether it enters `app/`.
3. Run the checks below and update the affected docs.

The full procedure is in [docs/workflows/experiment-to-app-workflow.md](docs/workflows/experiment-to-app-workflow.md).

### Common commands

```bash
python3 -m unittest discover -s app/tests
python3 -m unittest discover -s experiments -t experiments
python3 tools/check_docs.py
```

Commands for running and comparing pipelines are in [experiments/README.md](experiments/README.md#commands).

## Documentation ownership

This is the only full map of which file owns what; other files link here. `docs/` classification lives in [docs/README.md](docs/README.md).

- **Entry points**
  - `README.md`: quick start, terminology, repository map, everyday workflow, this map.
  - `docs/README.md`: `docs/` classification, placement rules, and feature navigation.

- **Contracts and guidance**
  - `AGENTS.md`: agent essentials and repo-wide invariants.
  - `app/README.md`: app layout, pipelines, nodes, and weights.
  - `experiments/README.md`: variants, candidate pipelines, runs, datasets, and scoring.
  - `app/<Feature>/README.md` and `experiments/Pipeline/<Feature>/README.md`: one feature's input and output, and its candidates.
  - `docs/`: rules, workflows, design rationale, and the agent pack.

- **Work tracking**
  - `HANDOFF.md`: latest stopping point.
  - `TODO.md`: unfinished and long-term tasks.
  - `REVIEW.md`: completed work awaiting human review.
