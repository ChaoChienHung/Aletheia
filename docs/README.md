# Docs

This page maps Aletheia's `docs/` by purpose and routes each task to its starting documents. Terminology, folder responsibilities, and what each root file owns live in the root [README.md](../README.md) (Repository Map & Documentation ownership). This page is not a file-by-file index.

Aletheia combines an **application layer** (`app/`) for practical evidence-grounded fact verification with a **research & experiment layer** (`verifier/`, `agent/`, `retrieval/`, `core/`) built on FEVER.

## Related

- [../README.md](../README.md): overview, quick start, Repository Map, and the full documentation-ownership map.
- [../AGENTS.md](../AGENTS.md): agent commands, boundaries, and repo-wide non-regression invariants.
- `../skills/`: portable task procedures (none yet).

## Find by task

- Before editing project docs: read [rules/documentation-rules.md](rules/documentation-rules.md) and the surrounding context of affected docs.
- After a change that affects behavior, interfaces, data, experiments, workflows, or docs: follow [workflows/documentation-sync-workflow.md](workflows/documentation-sync-workflow.md).
- Before changing a subsystem: read its starting documents in Feature navigation below plus adjacent code.
- Before planning, running, or reporting an experiment: read [Experiment-log.md](../Experiment-log.md) and [INSIGHT.md](../INSIGHT.md), and keep the 900-claim dev set evaluation-only (see `AGENTS.md`).
- When resuming work: read [HANDOFF.md](../HANDOFF.md); backlog is in [TODO.md](../TODO.md), delivered work awaiting review in [REVIEW.md](../REVIEW.md).

## Feature navigation

| Subsystem / scope | Main folder | Start here |
| --- | --- | --- |
| Application: runnable `FactCheckPipeline`, backends, CLI | `app/` | [specs/architecture-spec.md](specs/architecture-spec.md), [app/cli.py](../app/cli.py) |
| Core: frozen `Search`/`Verify` protocols & rewards | `core/` | [core/interfaces.py](../core/interfaces.py), [core/reward.py](../core/reward.py) |
| Verifier: Qwen3.5-2B SFT/DPO/GRPO training & eval | `verifier/` | [verifier/TODO.md](../verifier/TODO.md), [plan.md](../verifier/docs/plan.md) (design & evaluation protocol), [models.md](../verifier/docs/models.md), [sft-probe.md](../verifier/docs/sft-probe.md), [cot-teacher-rejection-audit.md](../verifier/docs/cot-teacher-rejection-audit.md), [grpo-results.md](../verifier/docs/grpo-results.md), [prompted-baseline-results.md](../verifier/docs/prompted-baseline-results.md), [related-work.md](../verifier/docs/related-work.md) |
| Agent & controller: search/verify loop, RSI-Jev controller | `agent/` | [agent/TODO.md](../agent/TODO.md), [controller-workflow-and-results.md](../agent/docs/controller-workflow-and-results.md), [evidence-batches.md](../agent/docs/evidence-batches.md), [trace-format.md](../agent/docs/trace-format.md) |
| Retrieval: FEVER Wikipedia SQLite + BM25 index | `retrieval/` | [verifier/docs/data.md](../verifier/docs/data.md) (dataset, index setup, splits) |
| Reports: technical report and manuscript | `reports/` | [verifier-controller-report-draft.md](../reports/verifier-controller-report-draft.md), [overleaf/](../reports/overleaf/) |

## Classification & placement rules

`docs/` is classified by the question a document answers and whether readers must follow it. Only folders with content exist; add a new one from this table when needed.

| Folder | Answers | Binding | Examples |
| --- | --- | --- | --- |
| `specs/` | How the system works exactly: architecture, data flow, interfaces | Descriptive; authoritative | [architecture-spec.md](specs/architecture-spec.md) |
| `rules/` | What must not regress; what to check before delivery | Must follow | [documentation-rules.md](rules/documentation-rules.md) |
| `workflows/` | How to do one repo task end to end | Follow step by step | [documentation-sync-workflow.md](workflows/documentation-sync-workflow.md) |
| `guide/` | Judgment: principles, impact, troubleshooting | Apply with judgment | (none yet) |
| `templates/` | Fill-in templates used by this repo | Optional | (none yet) |
| `design/` | Why it is designed this way: rationale and trade-offs | Explanatory | (none yet) |
| `tech/` | What technology is used and how it is implemented now | Describes current state | (none yet) |
| `agents/` | Portable agent guardrails, evals, workflows, provenance | Per file | (none yet) |
| `miscellaneous/` | Reference material that fits nowhere else yet | Not binding | (none yet) |

Placement:

- **Subsystem notes stay with their code**: experiment notes under `verifier/docs/` and `agent/docs/` are owned by those subsystems; route them from Feature navigation instead of moving them here.
- **Process vs knowledge vs condition**: a fixed order of steps → `workflows/`; judgment and principles → `guide/`; conditions a result must meet → `specs/` or `rules/`.
- **Experiment records**: runs go in `Experiment-log.md` and conclusions in `INSIGHT.md`, not in `docs/`.

## Maintenance

- Update only documents actually affected; do not maintain a file-by-file index.
- Update this page when routes, entry points, or document responsibilities change; update the root README Repository Map only when a folder's responsibility changes.
- File names are kebab-case with a category suffix (see [rules/documentation-rules.md](rules/documentation-rules.md)).
