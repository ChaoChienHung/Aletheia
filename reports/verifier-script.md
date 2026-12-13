# Verifier section: speaker script (slides 9–15)

Canva design: "Knowing When the Evidence Is Not Enough – Final Presentation" (DAHaTQXImgw). The same text is in the speaker notes of slides 9–15 (synced 2026-11-11).
All numbers are FEVER dev 900, title retrieval. Target: 4–5 minutes.

---

## Slide 10 — What the verifier sees and outputs (~30 s)

Let's start with the verifier, the part that decides whether the evidence is enough. As in our problem formulation, it reads a claim and some numbered sentences, and returns a verdict with the sentences it relied on. Notice that it gives the verdict first, then the evidence. We'll come back to that.

## Slide 11 — How we evaluate (~25 s)

Before we train anything, we need to know what a good answer looks like. We look at four things. Is the verdict right, including on claims without enough evidence? Is it right with the full evidence, which is strict FEVER? Does it cite the right sentences, which is evidence F1? And is its confidence honest, which is ECE. Lower is better for ECE, and higher is better for the rest.

## Slide 12 — Verifier training (~25 s)

With those metrics in mind, here's how we train the verifier. We take a 2B Qwen model and train it in two steps: first SFT on worked examples, then GRPO on claims it hasn't seen. A larger teacher model wrote the reasoning for those examples, and we dropped the cases where it disagreed with the gold label, so the model doesn't learn from conflicting answers.

## Slide 13 — Reward design (~30 s)

And as you know, GRPO needs a reward to learn from, so here's how we designed ours. A right verdict earns a point. Wrongly saying Supported is penalised, because that's how misinformation spreads. And a right answer gets a bonus for citing the right sentences, so the model is paid for being right for the right reason, not for guessing the label. A 2025 paper from UIUC on claim verification uses a very similar label-plus-evidence reward, and they showed it makes small models much better at finding the right evidence.

## Slide 14 — Verifier results (~45 s)

With the data and the reward in place, let's see what training actually bought us. SFT does most of the work: FEVER goes from about 35 to 66. GRPO then mainly improves the citations, with evidence F1 going from 63 to 74, while accuracy barely moves.

But the model also becomes overconfident: ECE goes from 0.05 to 0.25. We think this is because our reward never supervises confidence. A 2025 paper from MIT, called RLCR, observed the same thing, and they fixed it by adding a calibration term to the reward that scores the model's stated confidence. In future work, we'd like to try the same on our verifier.

## Slide 15 — Output order matters (~80 s)

Seeing that CoT plus GRPO worked, we asked why. One guess is that thinking gives the model an anchor before it commits to a verdict. But our output already has a natural anchor: the evidence. Remember that in our example the verdict came first. So what if the evidence came first instead?

Without reasoning, this works fine. After SFT, evidence-first is about as good as verdict-first, around 68 FEVER for both, and it even says NEI a bit more often.

But once we add reasoning and GRPO, it backfires on NEI. Evidence-first now says NEI on only about a third of those claims, versus two thirds for verdict-first. It's actually better on Supported and Refuted claims, so it isn't a worse model. It just commits.

Our guess is that once the citations are written, the verdict follows them through causal attention. After citing anything, it says NEI only 1.4 percent of the time. A 2023 NeurIPS paper from NYU describes a similar effect: what a model writes can end up justifying its answer instead of explaining it. And since our reward never gives NEI the evidence bonus, committing pays more. A 2025 paper from Meta and the University of Virginia makes that point too: if "I don't know" is never rewarded, models learn to guess.

## Slide 16 — Takeaways (~20 s)

So, to wrap up the verifier: SFT does the heavy lifting, GRPO buys better citations at the cost of confidence, and putting evidence first makes the model commit instead of saying NEI. With this verifier in place, we now turn to the controller.

---

## Timing

| Slide | Words | At 140 wpm | At 160 wpm |
|---|---|---|---|
| Slide 10 — What the verifier sees and outputs | 70 | 30 s | 26 s |
| Slide 11 — How we evaluate | 70 | 30 s | 26 s |
| Slide 12 — Verifier training | 65 | 28 s | 24 s |
| Slide 13 — Reward design | 90 | 39 s | 34 s |
| Slide 14 — Verifier results | 109 | 47 s | 41 s |
| Slide 15 — Output order matters | 215 | 92 s | 81 s |
| Slide 16 — Takeaways | 43 | 18 s | 16 s |
| **Total** | **662** | **4.7 min** | **4.1 min** |

Speaking alone takes 4.1–4.7 minutes. With pauses and slide changes (about 5–8 s per slide, 7 slides), expect roughly 4.7–5.6 minutes.

---

## Q&A notes

Papers cited in the script (name them if asked):
- 2025, UIUC → Veri-R1 (He et al., arXiv 2510.01932; Findings of ACL 2026).
- 2025, MIT → RLCR, "Beyond Binary Rewards: Training LMs to Reason About Their Uncertainty" (Damani et al., arXiv 2507.16806). Reward = correctness + Brier score of the stated confidence.
- 2023 NeurIPS, NYU → "Language Models Don't Always Say What They Think" (Turpin et al., arXiv 2305.04388).
- 2025, Meta + University of Virginia → TruthRL (Wei et al., arXiv 2509.25760; ICML 2026).

Details moved out of the main script (use if asked):
- **Data pools (slide 12):** original pool 5,895 claims (4,695 SFT / 1,200 GRPO); teacher-screened pool 5,500 (4,500 / 1,000). The 27B teacher's outputs were checked; 395 flagged, 253 of them because the teacher disagreed with the gold label or its evidence.
- **Reward numbers (slide 13):** Refuted → Supported −0.5; NEI → Supported −0.75; evidence bonus up to +0.5 (0.5 × citation F1). Veri-R1 differs: a correct NEI gets full label credit.
- **Slide 14 numbers (original 5,895 pool):** base → SFT (5,895) → SFT + GRPO (4,695 + 1,200). FEVER 34.6 → 66.3 → 67.2; evidence F1 62.8 → 73.7; accuracy 74.6 → 76.2. The base is the direct prompt with no CoT; only the GRPO model uses native thinking, so the prompt and training target also change between SFT and GRPO. This is a better recipe, not proof that GRPO alone did it. (Base with a CoT prompt: accuracy 61.8, FEVER 48.6, NEI recall 28.0 — still far below SFT.)
- **Why the ECE panel on slide 14 uses the other pool:** the 4,695 + 1,200 GRPO run reads its verdict probability from a format template the model copies inside its reasoning, so its own ECE (0.526) is not usable. The ECE bars are the teacher-screened pool instead: base 0.311, SFT (5,500) 0.046, SFT + GRPO (4,500 + 1,000) 0.247. The equal-data run on that pool gives the same picture (FEVER 66.4 → 67.3, evidence F1 64.9 → 74.7).
- **Slide 15 numbers:** NEI recall 67.7 vs 33.7; non-NEI accuracy 78.2 vs 84.5; FEVER 67.3 vs 58.0. Without reasoning, SFT evidence-first is as good: FEVER 68.1 vs 67.6, NEI recall 75.7 vs 71.3. The untrained base model, however, rarely says NEI with evidence first (2.3 vs 14.0). Reasoning alone is not the cause: SFT + reasoning prompt keeps 78.0 NEI recall. Veri-R1 also puts the verdict first but never tests the other order.


- **What were the other 142 flagged outputs (395 − 253)?** Format problems, plus some repaired NEI rows left out to keep the pool at exactly 5,500.
- **Is it the order or the output format?** The two orders also differ in format (JSON vs tags); we did not run a format-only control.
- **Evidence-first GRPO without reasoning?** Not run; GRPO always used reasoning. Reasoning alone (SFT + reasoning prompt) does not cause the collapse.
- **Single seed** for each run.
- **How does this compare with Veri-R1 (He et al., arXiv 2510.01932; Findings of ACL 2026)?**
  - Same idea: GRPO, small (3B) models, rule-based label + evidence + format rewards, FEVER-family data.
  - Differences: Veri-R1 searches online over several turns; our verifier reads a fixed evidence set. Veri-R1 gives a correct NEI the full label reward with no evidence requirement, and it adds a validity weight so Supported/Refuted only get full label credit when the cited evidence actually covers the gold evidence (to block shortcut answers). Its evidence score (Jaccard) does not depend on the label; ours only credits evidence when the verdict is right.
  - Output order: Veri-R1's answer is verdict first, then evidence, after reasoning; its prompt forbids stating the verdict inside the reasoning.
  - Not yet verified from the full paper (only from a summary of its later sections), so do not quote as fact: Qwen2.5-7B often confuses NEI with REFUTE; logit confidence tracks accuracy for Supported/Refuted but not NEI; SFT often underperforms its base model.
