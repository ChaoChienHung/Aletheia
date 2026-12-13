# Overleaf report

Upload `main.tex` and `references.bib` together to a new Overleaf project, set `main.tex` as the main document, and compile with pdfLaTeX and BibTeX. Overleaf's default compiler setting (pdfLaTeX) is sufficient.

This working English report keeps the title page and overall section order of the user's supplied LaTeX draft. Methodology now explains the system design and component roles; Experimental setup holds the actual prompt definitions, verifier versions, controller training, retrieval/decomposition parameters, splits and metrics before Results. The first verifier table contains only verdict-first final answers: Base, V1 (5,895 No-CoT SFT), and V2 (4,695 SFT + 1,200 CoT GRPO on the same total IDs). The second contains evidence-first answers: Base, V3's 4,500-claim No-CoT SFT starting stage, and V3 after 1,000 disjoint CoT-GRPO claims. It reports non-NEI accuracy/FEVER and NEI recall to expose the evidence-versus-abstention trade-off. Archived V2 verdict-token calibration is omitted from the table because the token-probability extractor can match a `verdict` string inside thinking before the parsed final answer; rerun calibration after correcting the extraction position. Claim-level verifier and controller cases illustrate the observed gains and failure modes. Development numbers come from the frozen 900-claim FEVER dev subset; the search-controller holdout uses a disjoint 3,000-claim set. Neither is the official blind test.

Source records in this repository:

- Verifier metrics and per-claim predictions: `verifier/evaluation/results/`
- Controller metrics and per-claim predictions: `agent/evaluation/results/`
- Teacher audit: `verifier/docs/cot-teacher-rejection-audit.md`
- Split manifest: `verifier/data/train/sft/fever-oracle-disjoint-4695/split_manifest.json`
- Team search-controller GRPO: `kwangyy/rl-test`, branch `controller-grpo`, commit `1389d5bf`, `verifier/docs/controller-grpo-results.md` and compressed claim traces under `verifier/data/controller/`

The LaTeX document is self-contained apart from the supplied BibTeX file. The original draft references `assets/architecture.png`; if that image is absent, `main.tex` displays a text fallback in the same figure slot. Repository paths above are provenance pointers and do not need to be uploaded to Overleaf.
