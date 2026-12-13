# Experiment Log

Chronological ledger of Verifier and Controller experiments migrated from `rl-test`. All evaluation rows below use the **frozen, class-balanced 900-claim FEVER dev subset** (300 claims per label, title + BM25 retrieval). Evidence F1 denotes non-NEI sentence-ID F1. Entries prior to 2026-12-13 were retroactively consolidated from `verifier/evaluation/results/`, `agent/evaluation/results/`, `verifier/TODO.md`, and `reports/verifier-controller-report-draft.md`.

---

## Verifier Experiments (Qwen3.5-2B, 900-Claim Dev, Cap 1024)

| Date | Variant / Recipe | Train Split | Prompt Style | Accuracy | FEVER | Evidence F1 | Format Rate | Record |
|---|---|---|---|---:|---:|---:|---:|---|
| 2026-10-15 | `base-qwen3p5-2b` | — | `direct` | 47.6% | 34.6% | 0.429 | 85.6% | [metrics](verifier/evaluation/results/base-qwen3p5-2b/direct-cap1024/run1/metrics.json) |
| 2026-10-15 | `base-qwen3p5-2b` | — | `cot_brief` | 61.8% | — | — | — | [metrics](verifier/evaluation/results/base-qwen3p5-2b/cot-brief-cap1024/run1/metrics.json) |
| 2026-10-15 | `base-qwen3p5-2b` | — | `cot_chain` | 62.8% | 52.8% | 0.477 | 94.2% | [metrics](verifier/evaluation/results/base-qwen3p5-2b/cot-long-cap1024/run1/metrics.json) |
| 2026-10-15 | `sft-direct-from-base` | 5,895 | `direct` | 74.6% | 66.3% | 0.628 | 100.0% | [metrics](verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/direct-cap1024/run1/metrics.json) |
| 2026-10-15 | `sft-direct-from-base` | 5,895 | `cot_brief` | 74.6% | 63.9% | 0.660 | 99.0% | [metrics](verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/cot-brief-cap1024/run1/metrics.json) |
| 2026-10-15 | `sft-direct-from-base` | 5,895 | `cot_chain` | 71.4% | 62.4% | 0.644 | — | [metrics](verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/cot-long-cap1024/run1/metrics.json) |
| 2026-10-16 | `sft-direct-from-sft5895` | 5,895 → 1,200 | `direct` | 74.6% | 66.6% | 0.602 | — | [metrics](verifier/evaluation/results/sft-direct-from-sft5895-qwen3p5-2b-1200-samples/direct-cap1024/cot-grpo1/metrics.json) |
| 2026-10-16 | `grpo-cot-from-sft5895` (KL=0, no cal) | 5,895 → 1,200 | `cot_native` | 74.1% | 67.1% | 0.722 | — | [metrics](verifier/evaluation/results/grpo-cot-from-sft5895-qwen3p5-2b-no-calibration-kl0-1200-samples/cot-native-cap1024/run1/metrics.json) |
| 2026-10-16 | `grpo-cot-from-sft4695` (KL=0, no cal) | 4,695 → 1,200 (disjoint) | `cot_native` | 76.2% | 67.2% | 0.737 | 99.2% | [metrics](verifier/evaluation/results/grpo-cot-from-sft4695-qwen3p5-2b-no-calibration-kl0-1200-samples/cot-native-cap1024/run1/metrics.json) |
| 2026-10-16 | `sft-direct-from-base` | 5,500 | `direct` | 76.1% | 66.4% | 0.649 | 100.0% | [metrics](verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5500-samples/direct-cap1024/run1/metrics.json) |
| 2026-10-16 | `sft-cot-from-base` | 5,500 | `cot_native` | 73.4% | 65.0% | 0.619 | 100.0% | [metrics](verifier/evaluation/results/sft-cot-from-base-qwen3p5-2b-5500-samples/cot-native-cap1024/run1/metrics.json) |
| 2026-10-25 | `sft-direct-from-base` (JSON) | 4,500 (disjoint) | `direct` | **76.7%** | 67.6% | 0.649 | 100.0% | [metrics](verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-disjoint-4500-samples/direct-cap1024/run1/metrics.json) |
| 2026-10-25 | `sft-direct-from-base` (Tagged) | 4,500 (disjoint) | `direct_tag` | 75.6% | **68.1%** | 0.636 | 100.0% | [metrics](verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-tagged-4500-samples/direct-tag-cap1024/run1/metrics.json) |
| 2026-10-25 | `grpo-cot-from-sft4500` (KL=0, no cal) | 4,500 → 1,000 | `cot_native` | 74.7% | 67.3% | **0.747** | 100.0% | [metrics](verifier/evaluation/results/grpo-cot-from-sft4500-qwen3p5-2b-no-calibration-kl0-1000-samples/cot-native-cap1024/run1/metrics.json) |

*Note:* `grpo-cot-from-sft4500tagged` and `grpo-fastslow-from-sft4500` records are also saved under `verifier/evaluation/results/`. Tag GRPO (`cot-native-tag`) reached 90.1% Acc / 81.4% FEVER on gold-in-context ($n=517$), but dropped overall to 67.6% Acc / 58.0% FEVER due to NEI over-commitment (33.7% NEI recall).

---

## Controller Experiments (10-Sentence Chunks, `SFT 5500` Qwen Verifier, 900 Dev Claims)

| Date | Controller Policy | Train Budget | Accuracy | FEVER | Evidence F1 | Notes / Empty Pools | Record |
|---|---|---|---|---:|---:|---|---|
| 2026-10-26 | Heuristic (threshold 0.5) | — | 74.67% | **65.33%** | 0.638 | Matched reference; 240/900 empty pools | [report](reports/verifier-controller-report-draft.md) |
| 2026-10-26 | Heuristic (threshold 0.3 / 0.7) | — | — | 64.33% / 64.89% | — | Separate sweep run | [metrics](agent/evaluation/results/heuristic-threshold-sweep/runs/sft-direct-from-base-qwen3p5-2b-5500-samples/direct-cap160/thresholds-0p3-0p7-run1/metrics.json) |
| 2026-10-26 | Zero-shot RSI-Jev v2.1 2B (full selection) | — | 66.56% | 54.00% | 0.412 | 434/900 empty pools | [metrics](agent/evaluation/results/rsi-jev-evidence-selection-baseline/runs/rsi-jev-v2p1-qwen3p5-2b/keep-drop-direct-cap160/full900-rerun1/metrics.json) |
| 2026-10-26 | RSI-Jev RL full selection (`KEEP/DROP` + `STOP/RETRY`) | 5,500 | 72.22% | 62.89% | 0.583 | Beats zero-shot Jev, below heuristic | [metrics](agent/evaluation/results/rsi-jev-evidence-selection-baseline/runs/jev-rl-selection-from-rsi-v2p1-5500-samples/keep-drop-direct-cap160/trained-selection-v1/metrics.json) |
| 2026-10-26 | RSI-Jev RL citation-only (`STOP/RETRY`) | 5,500 | 73.00% | 64.33% | 0.607 | Close to heuristic | [metrics](agent/evaluation/results/rsi-jev-evidence-selection-baseline/runs/jev-rl-citation-from-rsi-v2p1-5500-samples/keep-drop-direct-cap160/trained-citation-v1/metrics.json) |
| 2026-10-26 | Citation SFT-only control | 5,500 | 73.56% | 64.56% | 0.640 | Equal-total-data control | [metrics](agent/evaluation/results/rsi-jev-evidence-selection-baseline/runs/jev-sft-citation-from-rsi-v2p1-5500-samples/keep-drop-direct-cap160/run1/metrics.json) |
| 2026-10-26 | Citation SFT 3,000 → RL 2,500 (`absolute` reward) | 3,000 + 2,500 | 73.44% | 64.44% | 0.636 | Does not exceed 0.5 heuristic | [metrics](agent/evaluation/results/rsi-jev-evidence-selection-baseline/runs/jev-rl-citation-from-sft3000-rsi-v2p1-2500-samples/keep-drop-direct-cap160/run1/metrics.json) |
| 2026-10-26 | Citation SFT 3,000 → RL 2,500 (`relative_stop` reward) | 3,000 + 2,500 | 74.67% | 64.11% | 0.621 | Matched heuristic in same run: 64.56% | [metrics](agent/evaluation/results/rsi-jev-evidence-selection-baseline/runs/jev-rl-citation-from-sft3000-rsi-v2p1-relative-stop-2500-samples/keep-drop-direct-cap160/run1/metrics.json) |
