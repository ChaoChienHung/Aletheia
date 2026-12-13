# Aletheia — Research Insights

Distilled empirical facts, limitations, and open hypotheses across the Verifier and Controller tracks. Complete run numbers live in [Experiment-log.md](Experiment-log.md); detailed component analyses live in [verifier/docs/](verifier/docs/), [agent/docs/](agent/docs/), and [reports/verifier-controller-report-draft.md](reports/verifier-controller-report-draft.md).

---

## Facts

### Retrieval & Benchmark Constraints
- **Retrieval ceiling on 900 dev**: Under the fixed title + BM25 retrieval condition on the frozen 900-claim dev subset, **83 of 600 non-NEI claims** lack a complete gold evidence set in the shown context. Even a perfect verifier cannot satisfy strict FEVER evidence scoring on those 83 claims.
- **FEVER gold vs. teacher targets**: Original FEVER annotations give claim labels and alternative complete evidence sets, not reasoning traces or calibrated confidence. In the `qwen3.8:27b` CoT teacher audit (`validation-v2`), 5,177/5,895 passed and 718/5,895 (12.2%) were rejected; mechanical repairs produced the 5,500 derivative, which is not 5,500 human-verified faithful explanations.

### Verifier Behavior
- **Direct SFT is a strong baseline**: Qwen3.5-2B direct SFT jumps from Base `47.6% Acc / 34.6% FEVER` to `74.6%–76.7% Acc / 66.3%–68.1% FEVER` with ~99–100% format compliance.
- **GRPO improves evidence citation F1**: Native-CoT GRPO reaches `0.737` (4,695 → 1,200) and `0.747` (4,500 → 1,000) non-NEI evidence F1—roughly +0.09–0.10 above direct SFT (`0.628–0.649`), though prompt styles (`cot_native` vs. `direct`) differ between the two arms.
- **Reasoning increases NEI over-commitment**: Enabling brief or long CoT recovers some multi-sentence deductions (e.g., `Elizabeth_of_York` niece→uncle), but consistently raises false commits on gold `NOT_ENOUGH_INFO` claims relative to direct prompting.
- **Textual confidence vs. token probability**: Direct SFT hardcodes textual `"confidence": 1.0`, so stated confidence is uncalibrated (ECE 0.254), whereas first-token verdict probability is much better calibrated under direct SFT (ECE ~0.034–0.050) and degrades under CoT.

### Controller Behavior
- **Simple confidence heuristic is hard to beat**: On fixed 10-sentence chunks, a `0.5` verdict-token confidence threshold scores `65.33% FEVER` (`240/900` empty pools).
- **Training helps Jev, not enough to beat the heuristic**: RL/SFT training on RSI-Jev v2.1 2B lifts full selection from `54.00% FEVER` (zero-shot, `434/900` empty pools) to `62.89%`, and citation-only to `64.33%–64.56%`, still slightly behind the `0.5` heuristic.

---

## Limitations

- **Single-run point estimates**: Reported dev numbers are single runs without multi-seed confidence intervals or paired significance tests.
- **Prompt confound in Stage-2 GRPO**: Comparisons between `direct` SFT and `cot_native` GRPO vary both training objective and inference prompt style.
- **Fixed-input RETRY**: Current `RETRY` resamples the identical 10-sentence chunk without retrieving new evidence, capping how much a controller can recover from missing sentences.

---

## Hypotheses

- **H1 — Matched-prompt GRPO attribution**: Evaluating SFT continuation and GRPO under identical prompts (`cot_native` or `direct`) will isolate how much of the `+0.10` evidence F1 gain comes from RL reward vs. inference-time thinking. *Status: Open (see `verifier/TODO.md`).*
- **H2 — DPO preference + GRPO pipeline**: Generating genuine CoT rollout pairs on the disjoint 500/500 split (`SFT4500 → DPO500 → GRPO500`) may reduce NEI hallucination while keeping GRPO's citation gain. *Status: Launchers built; awaiting SoC rollout execution.*
- **H3 — Information-changing retrieval actions**: Allowing the application/agent controller to issue a follow-up search query when evidence is missing or verdict confidence is low will unlock larger FEVER gains than same-input stochastic `RETRY`. *Status: Proposed for `app/` and next-phase agent work.*
