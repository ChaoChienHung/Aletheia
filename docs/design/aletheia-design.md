# Aletheia design

Why the project is set up this way. The current contracts are [app/README.md](../../app/README.md) and [experiments/README.md](../../experiments/README.md).

## Clean slate

The pipeline, evaluation, and implementation are designed from the ground up. Nothing about the method is decided until experiments support it.

## Experiments and app are separate

- **Problem**: research needs many alternatives side by side; people need one thing that works.
- **Decision**: `experiments/` compares methods, and `app/` holds the single chosen pipeline per feature. A chosen method is copied into the app rather than imported, so the app stays small and the experiment stays reproducible.
- **Consequence**: the code exists twice after adoption. The variant is frozen as evidence, so the copies are not kept in sync.

## One runner

Both halves run pipelines with `app/core/runner.py`. A candidate named `app` runs the shipped pipeline with only the app's nodes, so the baseline is what people actually use.

## Module, family, variant

Methods are grouped by what is being studied, and each variant keeps its code, tests, and runs together. The app drops these levels because it holds only one method per step.

## Still open

The verdict labels, the evidence format, and the first modules are not decided. A likely start is `Retrieval` followed by `Judgment`; see [TODO.md](../../TODO.md).
