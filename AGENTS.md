# AGENTS — Aletheia

- **Use the project**: read [app/README.md](app/README.md).
- **Run experiments**: read [experiments/README.md](experiments/README.md), then the `INSIGHT.md` of the family or feature.

## Rules

- `app/` never imports from `experiments/`. Experiments use `app/core/`, and the `app` baseline uses only the app's own nodes, so what is measured is what ships.
- `app/<Feature>/pipeline/` holds exactly one pipeline. Candidates stay in `experiments/Pipeline/<Feature>/<candidate>/`.
- Everything about a variant stays in its folder. Variants never import from each other, and a variant with a logged result is frozen: copy it to change it.
- Change one node per comparison, and record the expectation before running.
- A method enters `app/` only with a clear gain on a test set that was not used for tuning. The owner decides; copy it, and leave the variant in place.
- Weights, private data, and caches never go into git. Ask before downloading models or datasets; state the source and size.

## Checks

```sh
python3 -m unittest discover -s app/tests
python3 -m unittest discover -s experiments -t experiments
```
