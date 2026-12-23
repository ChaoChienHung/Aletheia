# Experiment to app workflow

Use this to try a method, compare it, and adopt it if it wins. Folder layout, commands, and scoring are defined in [experiments/README.md](../../experiments/README.md).

1. **Read first**: read the family or feature `INSIGHT.md` if it exists, so a settled question is not repeated.
2. **Write the expectation**: in `Experiment-log.md`, state what changes, what should improve, and by how much.
3. **Build one variant**: create it in its own folder. To change a variant that already has a logged result, copy it.
4. **Compare on validation**: connect it in a candidate pipeline that differs from the baseline by one node, run both on the same set, and use `core.compare`.
5. **Record the result**: log it whether it won or lost, and update `INSIGHT.md` if the conclusion changed.
6. **Test once**: run the final candidate on a test set that was not used for tuning. If something changes because of the result, that set is now validation.
7. **Ask the owner**: report gains, losses, group results, and limits. The owner decides whether to adopt it.
8. **Adopt**: copy the nodes to `app/<Feature>/nodes/` and the pipeline to `app/<Feature>/pipeline.json`. Put weights in `app/models/` with a `release.json` naming the source run. Leave the variant in place.
9. **Verify the app**: run the candidate named `app` on validation and confirm that it matches the adopted candidate. Then update the feature's README.
