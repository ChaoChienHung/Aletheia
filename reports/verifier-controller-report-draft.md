# Verifier and controller: report draft

> Working report outline, 2026-10-31. Local results use the frozen, class-balanced 900-claim FEVER shared-task dev subset (300 claims per label). This report intentionally excludes the 4,500-claim SFT line and experiments starting from that checkpoint. Results on this subset are not official blind-test leaderboard scores.

## Executive message

- **Task:** predict `SUPPORTED`, `REFUTED`, or `NOT_ENOUGH_INFO` (NEI) for a claim, and cite sufficient Wikipedia sentences. Verdict accuracy alone is insufficient: FEVER score also requires a complete annotated evidence set for non-NEI claims.
- **Verifier finding:** a Qwen3.5-2B LoRA SFT checkpoint establishes a strong direct baseline. Short evidence reasoning can improve citation F1, but long reasoning often converts NEI into an unsupported decisive answer. Native-thinking GRPO shows a promising citation gain, with an important prompt mismatch in the present SFT comparison.
- **Controller finding:** the fixed 0.5 confidence heuristic remains stronger on FEVER score than the trained RSI-Jev heads. Learning improved Jev over its zero-shot behavior, but did not establish a benefit over a cheap rule. An empty or incomplete selected evidence pool is a major failure mode.
- **Report claim:** the strongest supported contribution is an auditable comparison of data construction, verifier training, evidence selection, and failure modes. Do not claim that data cleaning or controller RL has causally improved held-out FEVER performance yet.

## 1. Background and design rationale

1. FEVER provides human claim labels and alternative complete evidence sets. It does not provide our prompt, E-ID citations, confidence target, or reasoning trace. We therefore separate **gold annotation** from **derived model supervision**. [FEVER dataset and paper](https://aclanthology.org/N18-1074/)
2. Retrieval and verification are different bottlenecks. A corpus-correct non-NEI label may be unsupported by the sentences actually shown to the model. Our design keeps retrieved context, chosen citations, final verdict, and the official gold distinct.
3. We use a small verifier (Qwen3.5-2B) with LoRA and a modular controller. The controller reads every fixed 10-sentence chunk; it may resample the verifier on the *same* chunk up to three times, save cited evidence, then make a fresh pooled-evidence verifier call. This isolates retry and evidence-selection decisions but limits their ability to fix retrieval misses.
4. A rule-based controller is the required reference. It is difficult to justify an extra learned policy unless it improves FEVER **per actual verifier call**, evidence coverage, or a well-defined operating point.

## 2. Why and how we prepared the data

### 2.1 Why quality control matters

- FEVER's authors found **91.2% fully correct annotations** in a 227-item audit: roughly 8.8% had some annotation or claim-generation issue, while only **4/227 (1.8%)** had an incorrect class label. Most problems involved insufficient selected evidence. This is a sample audit, not a certified population error rate. [Original paper, §3.4](https://aclanthology.org/N18-1074.pdf)
- There are **three distinct sources of apparent inconsistency**: an original FEVER annotation issue; a retrieval/prompt context that omits or contradicts the evidence for the corpus-level label; and a generated teacher explanation/citation error. We should not silently relabel FEVER from a teacher disagreement.
- In the current 900-dev title-retrieval condition, **83/600 non-NEI claims lack a complete gold evidence set in the shown context**. This is a retrieval limit that can force FEVER failure even when a verdict happens to be correct. [Local metrics](../verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/direct-cap1024/run1/metrics.json)

### 2.2 Teacher-assisted construction and audit

1. Begin with **5,895 official FEVER train claims** and their human labels/evidence. Convert the evidence to the verifier's numbered context and direct JSON targets. Keep claim IDs for provenance and ensure zero overlap with the frozen 900 dev IDs.
2. Ask the SoCLaaS **`qwen3.8:27b` teacher** for evidence-grounded CoT and citations conditioned on the original claim, displayed context, and official gold. This creates *candidate reasoning*, not new gold labels. The student/verifier is **Qwen3.5-2B**; RSI-Jev v2.1 2B is used later for controller decisions. No Gemini/GPT teacher or multi-model voting was used for the reported 5,895-row cleaning run. [Teacher audit](../verifier/docs/cot-teacher-rejection-audit.md)
3. Validate structure and consistency: cited IDs must exist in the prompt, prose citations and cited-ID list must agree, the explanation must address the evidence set, the relation must agree with the supplied gold, and duplicate/excess citations are rejected. The corrected `validation-v2` accepts **5,177/5,895** and rejects **718/5,895 (12.2%)**. This is the **teacher-derived target rejection rate**, not FEVER's label-error rate.
4. Audit rejected examples by reason. A 30-case stratified sample found plain citation-format errors, teacher self-check flags inconsistent with its own NEI reasoning, weak evidence for the gold in the shown context, and some genuinely conflicting displayed context. The 30 IDs matched the original FEVER train file, ruling out a local claim/label join error for that sample. [Case audit](../verifier/docs/cot-teacher-rejection-audit.md)
5. Apply only specified **mechanical repairs** to construct a 5,500-row derivative: 5,177 accepted + 258 citation-ID repairs + 65 NEI self-check-flag repairs. Revalidate structure and preserve the original responses. The 5,500 rows are **not 5,500 human-verified faithful explanations**. An additional audit of 30 accepted rows found 2 clear context/label-or-explanation conflicts and 3 judgment calls; this is not a prevalence estimate. [Repair record](../verifier/docs/cot-teacher-rejection-audit.md)

**What inspired the procedure:** FEVER's evidence-aware annotation and scoring motivate checking complete evidence sets; teacher-generated CoT supplies a reasoning target absent from FEVER; evidence-and-format rewards in [Veri-R1](https://aclanthology.org/2026.findings-acl.1019/) motivate later verifier RL. These are methodological inspirations, not additional models used to clean the data.

**[TODO: audit a larger, blinded sample from accepted, repaired, and still-rejected rows; record contextual entailment separately from official-label correctness. Run a matched-size, matched-ID cleaning ablation before claiming that cleaning improves performance.]**

## 3. Verifier training and measured performance

- **Direct SFT:** LoRA on 5,895 direct JSON examples, starting from Qwen3.5-2B. The textual confidence target is fixed at `1.0`, so it is not a supervised calibration target.
- **Prompt controls:** direct, brief evidence reasoning, and long reasoning on the same base or SFT checkpoint.
- **Native-thinking GRPO:** start from an SFT adapter, sample reasoning/answer rollouts, and score verdict, evidence, and output format; reported native-CoT runs disable confidence calibration. A fixed 4,695/1,200 split gives an unseen-second-stage arm. Continued SFT on the same 1,200 items gives a seen-arm control. [Split manifest](../verifier/data/train/sft/fever-oracle-disjoint-4695/split_manifest.json)
- **Teacher-CoT SFT:** a separate 5,500-row CoT target constructed above; the direct 5,500-row set has matched claim IDs. This compares target style within that derivative, not a clean-data effect versus the original 5,895 set.

All rows below use title retrieval and the same frozen 900 dev IDs. The cap is 1,024 tokens; prompt styles differ as shown. Evidence F1 is this repository's **non-NEI sentence-ID F1**, not the official leaderboard's evidence F1.

| Model / training | Inference prompt | Accuracy | FEVER | Evidence F1 | Main reading |
|---|---|---:|---:|---:|---|
| [Base Qwen3.5-2B](../verifier/evaluation/results/base-qwen3p5-2b/direct-cap1024/run1/metrics.json) | direct | 47.6% | 34.6% | 0.429 | Untrained floor |
| [Base Qwen3.5-2B](../verifier/evaluation/results/base-qwen3p5-2b/cot-long-cap1024/run1/metrics.json) | long CoT | 62.8% | 52.8% | 0.477 | Prompt alone helps base reasoning |
| [Direct SFT, 5,895](../verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/direct-cap1024/run1/metrics.json) | direct | 74.6% | 66.3% | 0.628 | Strongest clean direct reference here |
| [Same SFT checkpoint](../verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/cot-brief-cap1024/run1/metrics.json) | brief CoT | 74.6% | 63.9% | 0.660 | More citation overlap; lower strict FEVER |
| [Same SFT checkpoint](../verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/cot-long-cap1024/run1/metrics.json) | long CoT | 71.4% | 62.4% | 0.644 | Longer reasoning hurts label quality |
| [5,895 SFT → SFT on 1,200](../verifier/evaluation/results/sft-direct-from-sft5895-qwen3p5-2b-1200-samples/direct-cap1024/cot-grpo1/metrics.json) | direct | 74.6% | 66.6% | 0.602 | Seen-arm SFT continuation |
| [5,895 SFT → GRPO on same 1,200](../verifier/evaluation/results/grpo-cot-from-sft5895-qwen3p5-2b-no-calibration-kl0-1200-samples/cot-native-cap1024/run1/metrics.json) | native CoT | 74.1% | 67.1% | 0.722 | Citation gain; prompt confound remains |
| [4,695 SFT → GRPO on unseen 1,200](../verifier/evaluation/results/grpo-cot-from-sft4695-qwen3p5-2b-no-calibration-kl0-1200-samples/cot-native-cap1024/run1/metrics.json) | native CoT | 76.2% | 67.2% | 0.737 | Disjoint second-stage arm |
| [Matched-ID direct SFT, 5,500](../verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5500-samples/direct-cap1024/run1/metrics.json) | direct | 76.1% | 66.4% | 0.649 | Direct target on teacher-derived ID set |
| [Matched-ID CoT SFT, 5,500](../verifier/evaluation/results/sft-cot-from-base-qwen3p5-2b-5500-samples/cot-native-cap1024/run1/metrics.json) | native CoT | 73.4% | 65.0% | 0.619 | CoT target did not win this comparison |

**Interpretation:** same-checkpoint direct versus brief/long is a prompt study. The seen-arm SFT versus GRPO uses the same 1,200 second-stage IDs, but different inference prompts and targets. It supports an evidence-citation signal, **not** an isolated causal GRPO gain. The 5,500 and 5,895 datasets differ, so score differences cannot be attributed to cleaning. The reported numbers are single-run point estimates; no significance or seed-variance claim is made.

### Verifier observations and candidate case analysis

- **Good case, brief reasoning rescues a direct abstention:** FEVER dev ID `137094`, “Elizabeth of York's uncle was Richard III.” Direct SFT answered NEI; brief CoT cited `Elizabeth_of_York:2` and answered SUPPORTS, satisfying FEVER. The brief reasoning makes the niece → uncle relation explicit. [Paired predictions](../verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/cot-brief-cap1024/run1/predictions.jsonl)
- **Bad case, unsupported inference:** ID `59635`, “James VI and I began the British colonization of the Americas in 1607.” Gold NEI; direct SFT answered NEI, while brief CoT inferred REFUTED from loosely related reign/colonization dates. The sentences do not establish a contradiction. [Direct predictions](../verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/direct-cap1024/run1/predictions.jsonl), [brief-CoT predictions](../verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/cot-brief-cap1024/run1/predictions.jsonl)
- **Bad case, retrieval/entity error:** ID `178166`, “The World Trade Center is still standing today.” Retrieval surfaced a Portland, Oregon building rather than the relevant New York evidence. Direct abstained; brief CoT claimed SUPPORTS from the wrong entity. This is a retrieval and disambiguation problem amplified by reasoning. [Paired predictions](../verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/cot-brief-cap1024/run1/predictions.jsonl)
- **Aggregate mechanism:** on the 5,895 SFT checkpoint, brief CoT reduces false abstentions on non-NEI claims (119 → 75) but increases false commits on gold NEI (86 → 127), versus direct. Long CoT does not regain direct accuracy even at the 1,024-token cap. This supports the tradeoff between finding subtle relations and rationalizing weak evidence; it does not prove the model's internal causal mechanism. [Direct metrics](../verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/direct-cap1024/run1/metrics.json), [brief-CoT metrics](../verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/cot-brief-cap1024/run1/metrics.json)

**[TODO: extract exact shown sentences and final outputs for all chosen cases into a shareable appendix; independently review entailment, especially any case where official gold and displayed context disagree. Run matched-prompt direct and native-CoT inference for the SFT/GRPO comparison. Report token ECE and per-label recall alongside FEVER.]**

## 4. Controller idea, training, and measured performance

### 4.1 Policy and training

1. For every fixed 10-sentence chunk, the verifier produces at most three stochastic draws. The controller sees the claim, **current** verifier verdict, confidence, format status, and **cited** sentences; it does not see uncited text, gold, or future draws. `STOP` ends only that chunk; `RETRY` resamples unchanged input. All chunks are visited.
2. The heuristic uses a predeclared verdict-token confidence threshold of 0.5. The learned controller is RSI-Jev v2.1 2B with a trained option scorer; its language model remains frozen. A citation-only arm decides STOP/RETRY and keeps valid STOP-draw citations. A full-selection arm additionally chooses KEEP/DROP, including removal of previously saved citations.
3. Merge saved citations into a pooled context and run a **fresh** Qwen verifier up to three times. The controller can stop after draw one or two; forced draw three uses majority verdict and confidence tie-breaking. Jev's own terminal verdict is diagnostic only; the official prediction comes from selected pooled Qwen output.
4. Early RL pilots trained scorer heads on 5,500 FEVER-train claims. Later arms used a disjoint 3,000-claim SFT warm-up → 2,500-claim RL continuation, comparing absolute reward with reward relative to an always-first-STOP counterfactual. A separate 5,500-claim SFT-only head is an equal-total-data control. Rewards combine selected verdict, partial evidence-set coverage, and extra-call cost. Gold/future draws are allowed in offline targets and rewards, never in the policy state. [Training guide](../agent/train/README.md)

### 4.2 Results on the same frozen 900-dev protocol

The main matched run uses a 5,500-direct-SFT Qwen verifier, 10-sentence chunks, up to three chunk draws, and fresh pooled verification. These controller numbers must not be ranked directly against the verifier table, which has a different input/prompt pipeline.

| Controller condition | Accuracy | FEVER | Evidence F1 | Reading |
|---|---:|---:|---:|---|
| Heuristic, threshold 0.5 | 74.67% | **65.33%** | 0.638 | Matched reference; 240 empty pools |
| [Zero-shot Jev, full selection](../agent/evaluation/results/rsi-jev-evidence-selection-baseline/runs/rsi-jev-v2p1-qwen3p5-2b/keep-drop-direct-cap160/full900-rerun1/metrics.json) | 66.56% | 54.00% | 0.412 | 434 empty pools |
| [Trained full-selection RL head, 5,500](../agent/evaluation/results/rsi-jev-evidence-selection-baseline/runs/jev-rl-selection-from-rsi-v2p1-5500-samples/keep-drop-direct-cap160/trained-selection-v1/metrics.json) | 72.22% | 62.89% | 0.583 | Improves zero-shot Jev, below heuristic |
| [Trained citation-only RL head, 5,500](../agent/evaluation/results/rsi-jev-evidence-selection-baseline/runs/jev-rl-citation-from-rsi-v2p1-5500-samples/keep-drop-direct-cap160/trained-citation-v1/metrics.json) | 73.00% | 64.33% | 0.607 | Close to heuristic; lower evidence F1 |
| [Citation SFT-only, 5,500](../agent/evaluation/results/rsi-jev-evidence-selection-baseline/runs/jev-sft-citation-from-rsi-v2p1-5500-samples/keep-drop-direct-cap160/run1/metrics.json) | 73.56% | 64.56% | 0.640 | Equal-total-data control |
| [Citation SFT3000 → RL2500, absolute](../agent/evaluation/results/rsi-jev-evidence-selection-baseline/runs/jev-rl-citation-from-sft3000-rsi-v2p1-2500-samples/keep-drop-direct-cap160/run1/metrics.json) | 73.44% | 64.44% | 0.636 | Does not beat matched 0.5 heuristic |
| [Citation SFT3000 → RL2500, relative STOP](../agent/evaluation/results/rsi-jev-evidence-selection-baseline/runs/jev-rl-citation-from-sft3000-rsi-v2p1-relative-stop-2500-samples/keep-drop-direct-cap160/run1/metrics.json) | 74.67% | 64.11% | 0.621 | Its matched heuristic is 64.56% FEVER |

The threshold 0.3 and 0.7 sweep scored 64.33% and 64.89% FEVER in a **separate** run. A changed threshold can change the selected evidence pool and thus the pooled Qwen input; do not treat all runs as shared final draws. [Sweep](../agent/evaluation/results/heuristic-threshold-sweep/runs/sft-direct-from-base-qwen3p5-2b-5500-samples/direct-cap160/thresholds-0p3-0p7-run1/metrics.json)

### Controller observations and candidate case analysis

- **Good case for learned citation policy:** ID `101014`, “Emperor Norton has inspired literary characters taking after his life and personality.” In the matched citation run, the heuristic saved no evidence and the final Qwen output was NEI; trained citation Jev saved `Emperor_Norton:19`, whose sentence explicitly says Norton was the basis of literary characters. Pooled Qwen then answered SUPPORTS with FEVER success. This illustrates a recoverable citation-selection failure by the rule.
- **Good case for caution:** ID `225736`, the claim substitutes “British model” for “British prime minister.” The heuristic pooled two sentences and final Qwen answered REFUTED, while citation Jev selected one sentence and final Qwen answered NEI, matching the dataset gold. It illustrates how evidence/prompt composition can change the decision, but requires semantic audit before calling Jev's abstention epistemically superior.
- **Bad case, dropped sufficient evidence:** ID `217187`, “A monk lives monastically.” The heuristic retained `Monk:0` (“monastic living”) and the final verifier answered SUPPORTS with FEVER success. Trained citation Jev saved an empty pool and final Qwen answered NEI. ID `74276`, “The Hindu Kush is a valley,” similarly lost the explicit `Hindu_Kush:0` mountain-range sentence and changed a successful REFUTED into NEI. [Paired controller predictions](../agent/evaluation/results/rsi-jev-evidence-selection-baseline/runs/jev-rl-citation-from-rsi-v2p1-5500-samples/keep-drop-direct-cap160/trained-citation-v1/predictions.jsonl)
- **Aggregate mechanism:** zero-shot full selection produced 434/900 empty pools versus 240/900 for the heuristic. Training reduced the performance gap but not enough to beat the reference FEVER score. The examples support an evidence-retention explanation, while a full causal decomposition requires chunk-STOP, KEEP/DROP, and pooled-STOP ablations.

**[TODO: build a claim-level controller case appendix with each observed chunk output, selected citations, pooled input, final Qwen draw, and actual versus simulated calls. Report paired gain/loss counts, correction opportunities, action distributions, empty-pool rates, complete-gold coverage, and quality per call. Separate selection effects from STOP/RETRY effects.]**

## 5. Architecture tradeoffs and external method map

| Approach | Strength relative to our design | Limitation / comparability | Actionable lesson |
|---|---|---|---|
| [Original FEVER pipeline](https://aclanthology.org/N18-1074/) | Clear document retrieval → sentence selection → entailment decomposition and a strict evidence-aware score | Older components, different paper test and blind-test versions | Keep explicit retrieval and evidence-stage diagnostics rather than report accuracy alone |
| [GEAR](https://aclanthology.org/P19-1085/) and [KGAT](https://aclanthology.org/2020.acl-main.655/) | Model relations among multiple candidate sentences with evidence graphs; KGAT reports 70.38% FEVER on its test setting | Different test split/model/retrieval; not a numerical head-to-head with our 900 dev | Test richer cross-sentence aggregation or reranking before more controller policy complexity |
| [LisT5](https://aclanthology.org/2021.acl-short.51/) | Listwise evidence reasoning/selection makes competition among candidate sentences explicit | Different backbone and blind-test protocol | Add a fixed-candidate reranker/selector baseline for evidence pooling |
| [Veri-R1](https://aclanthology.org/2026.findings-acl.1019/) | Online search and GRPO with label, evidence, and format rewards directly train retrieval and reasoning | Different online task protocol and reported metrics | Consider evidence-changing search actions only after showing same-input retry's quality/cost ceiling |
| [Self-RAG](https://openreview.net/forum?id=hSyW5go0v8) | Trains reflection and adaptive retrieval signals in the generating LM | Larger model and different generation tasks; extra training targets | Compare cheap learned critique/retrieval signals with an explicit controller and the fixed rule |
| [ProFact](https://arxiv.org/abs/2606.13262) | Joint question/search/verdict trajectory and process rewards address long-horizon credit assignment | Evaluated on AVeriTeC, whose web QA evidence differs from FEVER; no score ranking with ours | If the task expands to multihop/web evidence, add information-changing actions and process feedback |

**Our advantages:** small modular models, limited GPU demand, a reproducible fixed 900-dev protocol, explicit citation and format checks, train/dev isolation, and matched controller heuristic controls. **Our present limits:** title/BM25 retrieval bounds evidence availability; teacher CoT is not human gold; native CoT may rationalize NEI; textual SFT confidence is uncalibrated; controller RETRY brings no new evidence; KEEP/DROP only sees verifier-cited sentences; the controller pilots train on claims already seen by the verifier; offline precomputed draws do not prove real serving-time savings. [Controller method and limits](../agent/evaluation/results/rsi_jev_evidence_selection_baseline/README.md)

## 6. Report-completion checklist and proposed conclusion

- **[TODO: fair verifier ablation]** Hold SFT start, second-stage IDs, evaluation prompt, retrieval, cap, seed, and scorer fixed for SFT continuation versus GRPO. Repeat seeds or report paired confidence intervals before interpreting sub-point changes.
- **[TODO: data-cleaning ablation]** Compare cleaned and uncleaned targets with matched claim IDs and training count; retain official gold, flag context-insufficient rows, and use an untouched holdout for any gain claim.
- **[TODO: controller attribution]** Hold pooled Qwen draws fixed only when saved evidence is identical. Isolate chunk STOP, KEEP/DROP, and pooled STOP. Compare actual GPU calls and latency, not only simulated early-stop counts.
- **[TODO: case review]** Independently check each report example's exact retrieved sentences, official alternative evidence sets, and semantic entailment. Include both wins and losses for verifier and controller.
- **[TODO: external benchmark]** Reproduce an official dev/blind-test protocol before placing our score beside published FEVER leaderboard numbers. Until then, use external studies as a method map.

**Provisional conclusion:** SFT produces a strong verifier, and constrained reasoning or native-CoT RL can improve citation behavior under some conditions. More reasoning also increases unsupported commitments when evidence is missing. For the current fixed-input controller, a confidence rule is hard to beat; the trained policy improves its own zero-shot baseline but loses FEVER points to the heuristic. The next defensible contribution is a matched, evidence-aware analysis of where RL or learned selection helps, fails, and costs extra computation.
