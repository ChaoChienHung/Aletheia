# Docs

This page maps `docs/` by purpose and routes each task to its starting documents. Terminology, folder responsibilities, and what each root file owns live in [../README.md](../README.md). This page is not a file-by-file index.

## Find by task

- Before adding or comparing a method: read [../experiments/README.md](../experiments/README.md) and follow [workflows/experiment-to-app-workflow.md](workflows/experiment-to-app-workflow.md).
- Before changing the app, a node, or the runner: read [../app/README.md](../app/README.md).
- Before changing the overall direction or layout: read [design/aletheia-design.md](design/aletheia-design.md).
- Before editing docs: read [rules/documentation-rules.md](rules/documentation-rules.md). Afterwards, follow [workflows/documentation-sync-workflow.md](workflows/documentation-sync-workflow.md).
- Before delivery: follow [rules/verification-rules.md](rules/verification-rules.md).
- Before automating or batching agent work: read [agents/guardrails.md](agents/guardrails.md), [agents/workflows.md](agents/workflows.md), and [agents/evals.md](agents/evals.md).

## Feature navigation

| Feature / scope | Main folders | Start reading |
| --- | --- | --- |
| Pipelines, nodes, weights, command line | `app/`, `app/core/` | [../app/README.md](../app/README.md) |
| Variants, candidate pipelines, runs, datasets, scoring | `experiments/` | [../experiments/README.md](../experiments/README.md) |
| Verify: check a claim against evidence | `app/Verify/`, `experiments/Pipeline/Verify/` | [../app/Verify/README.md](../app/Verify/README.md), [../experiments/Pipeline/Verify/README.md](../experiments/Pipeline/Verify/README.md) |

## Classification & placement rules

| Folder | Answers | Binding |
| --- | --- | --- |
| `specs/` | How the system works exactly | Descriptive; authoritative |
| `rules/` | What must not regress; what to verify before delivery | Must follow |
| `workflows/` | How to do one repo task end to end | Follow the steps |
| `guide/` | Knowledge for judgment | Apply with judgment |
| `templates/` | Fill-in templates used inside this repo | Optional |
| `design/` | Why it was designed this way | Explains; not binding |
| `tech/` | How a technology is used and implemented now | Descriptive |
| `agents/` | Portable agent guardrails, Evals, and workflows | Per file |
| `local/` | Private or machine-only notes and drafts | Not binding; ignored by Git, and committed docs never link here |

`specs/`, `guide/`, `templates/`, and `tech/` do not exist yet; create one with its first document.

- **Contracts stay beside the code**: `app/README.md`, `experiments/README.md`, and each feature's README are the authoritative contracts, because each half must be usable on its own. Use `specs/` only for a contract that spans both, such as an evidence format, and link instead of copying.
- **Results stay with experiments**: logs and conclusions go in `Experiment-log.md` and `INSIGHT.md` in the family or feature folder, not here.
- **No `plan/` or `archive/`**: direction goes in `design/`, steps in the root `TODO.md`. Delete outdated documents and rely on git history.

## Maintenance

- Update only documents actually affected; do not create empty ones to fill a folder.
- Update this page when routing changes, and the root Repository Map only when a folder's responsibility changes.
- Use kebab-case with a category suffix: `-spec.md`, `-rules.md`, `-workflow.md`, `-guide.md`, `-design.md`. `tech/` and `agents/` have none.
