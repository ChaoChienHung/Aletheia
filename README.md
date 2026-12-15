# Aletheia

**Aletheia** is an evidence-grounded **fact verifier** and **experimental workbench**. Given a claim and retrieved evidence sentences, it predicts `SUPPORTED`, `REFUTED`, or `NOT_ENOUGH_INFO`, cites exact supporting sentence IDs, and tracks calibrated confidence so a controller can retry or abstain rather than guess.

The name comes from Ancient Greek ***ἀλήθεια* (*alētheia*)** — *unconcealment, disclosure, truth*: uncovering whether a claim is actually justified by the evidence shown, and honestly abstaining when the evidence is insufficient.

> **Origin**: Migrated and refactored from the FEVER RL/verifier project (`rl-test`) into a two-track repository combining **reproducible post-training experiments** (`verifier/`, `agent/`, `retrieval/`) with a **runnable application layer** (`app/`).

---

## Two-Track Architecture

- **Application Layer (`app/`)**: A standalone, dependency-light `FactCheckPipeline` and CLI (`python3 -m app`) supporting inline evidence or FEVER retrieval, pluggable verifier backends (`mock` for offline/CPU checks, `local` for Hugging Face + LoRA Qwen checkpoints), and confidence-gated retry/abstention.
- **Research & Experiments Layer (`verifier/`, `agent/`, `retrieval/`, `core/`)**: Reproducible training and evaluation pipelines on the frozen 900-claim balanced FEVER dev protocol (Base, SFT, DPO, GRPO, and RSI-Jev STOP/RETRY + KEEP/DROP controllers).

---

## Results Snapshot (FEVER 900-Claim Dev, Title Retrieval, Cap 1024)

All rows below evaluate Qwen3.5-2B variants on the frozen 900-claim class-balanced FEVER dev subset (300 per class; title + BM25 retrieval; 83/600 non-NEI claims lack a complete gold evidence set in context). Evidence F1 is non-NEI sentence-ID F1.

| Model / Recipe | Prompt Style | Accuracy | FEVER | Evidence F1 | Format Rate | Record |
|---|---|---:|---:|---:|---:|---|
| Base Qwen3.5-2B | `direct` | 47.6% | 34.6% | 0.429 | 85.6% | [metrics](verifier/evaluation/results/base-qwen3p5-2b/direct-cap1024/run1/metrics.json) |
| Base Qwen3.5-2B | `cot_chain` | 62.8% | 52.8% | 0.477 | 94.2% | [metrics](verifier/evaluation/results/base-qwen3p5-2b/cot-long-cap1024/run1/metrics.json) |
| Direct SFT (5,895) | `direct` | 74.6% | 66.3% | 0.628 | 100.0% | [metrics](verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5895-samples/direct-cap1024/run1/metrics.json) |
| Direct SFT (5,500) | `direct` | 76.1% | 66.4% | 0.649 | 100.0% | [metrics](verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-5500-samples/direct-cap1024/run1/metrics.json) |
| CoT SFT (5,500) | `cot_native` | 73.4% | 65.0% | 0.619 | 100.0% | [metrics](verifier/evaluation/results/sft-cot-from-base-qwen3p5-2b-5500-samples/cot-native-cap1024/run1/metrics.json) |
| Direct SFT (disjoint 4,500) | `direct` | **76.7%** | 67.6% | 0.649 | 100.0% | [metrics](verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-disjoint-4500-samples/direct-cap1024/run1/metrics.json) |
| Tagged SFT (4,500) | `direct_tag` | 75.6% | **68.1%** | 0.636 | 100.0% | [metrics](verifier/evaluation/results/sft-direct-from-base-qwen3p5-2b-tagged-4500-samples/direct-tag-cap1024/run1/metrics.json) |
| 4,695 SFT → GRPO (1,200) | `cot_native` | 76.2% | 67.2% | 0.737 | 99.2% | [metrics](verifier/evaluation/results/grpo-cot-from-sft4695-qwen3p5-2b-no-calibration-kl0-1200-samples/cot-native-cap1024/run1/metrics.json) |
| 4,500 SFT → GRPO (1,000) | `cot_native` | 74.7% | 67.3% | **0.747** | 100.0% | [metrics](verifier/evaluation/results/grpo-cot-from-sft4500-qwen3p5-2b-no-calibration-kl0-1000-samples/cot-native-cap1024/run1/metrics.json) |

Controller experiments (10-sentence chunked pipeline, `SFT 5500` Qwen verifier, 900 dev claims): the predeclared `0.5` confidence heuristic scores **74.67% accuracy / 65.33% FEVER / 0.638 evidence F1**, whereas trained RSI-Jev v2.1 2B heads reach up to **64.56% FEVER** (`citation SFT 5500`) and **64.44% FEVER** (`SFT3000 → RL2500`). Full records are in [Experiment-log.md](Experiment-log.md).

---

## Quick Start

### 1. Application CLI (`app/`)

Run an offline smoke verification without GPU dependencies using the `mock` backend:

```bash
python3 -m app \
  --claim "The Eiffel Tower is in Paris." \
  --evidence "The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France." \
  --backend mock \
  --json
```

Run with a local Qwen + LoRA checkpoint (requires GPU/transformers and optional FEVER BM25 index):

```bash
python3 -m app \
  --claim "Marie Curie won two Nobel Prizes." \
  --evidence "Marie Curie was the first person to win two Nobel Prizes, in Physics and Chemistry." \
  --backend local \
  --model Qwen/Qwen3.5-2B \
  --adapter verifier/experiments/<config>/runs/<run>/artifacts/checkpoints \
  --max-draws 3 \
  --retry-threshold 0.5 \
  --json
```

### 2. Tests & Experiments

```bash
# Application unit tests (standard library, CPU)
python3 -m unittest discover -s app/tests -v

# Verifier & Agent unit tests (pure-logic suites)
python3 -m unittest verifier/tests/test_eval_verifier_reasoning.py verifier/tests/test_score_predictions.py -v
python3 -m unittest discover -s agent/tests -v

# Training & evaluation on Slurm (see verifier/docs/ and agent/docs/)
TRAIN_SCRIPT=<config/train.py> sbatch --export=ALL verifier/train.sbatch
EVAL_METHOD=rsi_jev_evidence_selection_baseline JEV_SOURCE_RUN=<run> RUN_NAME=<name> sbatch --export=ALL agent/eval.sbatch
```

---

## 簡介與命名由來（中文）

**Aletheia** 取自古希臘文 ***ἀλήθεια*（揭蔽、顯露真相）**——核心理念是「不靠模型內建記憶亂猜，而是根據檢索到的證據句子揭開事實，附上可追溯的句子引用，證據不足時誠實回報 `NOT_ENOUGH_INFO`」。

本 repository 的設計將原本偏向課程與實驗室的 `rl-test` 整理為**研究實驗 + 實際應用**雙軌結構（文件與實驗紀錄範式參考 [Kuriyo](../Kuriyo/README.md)）：

1. **應用層（`app/`）**：提供不綁定實驗腳本的 `FactCheckPipeline` 與 CLI（`python3 -m app`），將研究中的 Verifier、證據檢索與信心門檻 retry controller 接成可直接呼叫的查核流程，作為未來 API / Web 介面或 RAG hallucination guardrail 的核心引擎。
2. **實驗研究層（`verifier/`、`agent/`、`retrieval/`、`core/`）**：保留完整的 FEVER SFT / DPO / GRPO 與 RSI-Jev Controller 實驗管線、900 題凍結 dev 評測基準與論文草稿。

---

## Repository Map & Documentation

```text
Aletheia/
├── app/                   # Practical fact-checking pipeline, backends, CLI & tests
├── core/                  # Shared verifier/search interfaces & rule-based rewards
├── retrieval/             # FEVER BM25 + SQLite index & search
├── verifier/              # Verifier model, SFT/DPO/GRPO experiments, evaluation & docs
├── agent/                 # Search/verify loop, evidence batches, RSI-Jev controller & eval
├── utils/                 # Dataset builders, split manifests & shared helpers
├── docs/                  # Docs index (README.md), specs/, rules/, workflows/
├── reports/               # Figures, report draft & Overleaf LaTeX sources
├── Experiment-log.md      # Chronological experiment ledger (Verifier & Controller)
├── INSIGHT.md             # Empirical facts, hypotheses & limitations
├── HANDOFF.md             # Latest state & next steps
├── TODO.md                # Application & experiment backlog
├── REVIEW.md              # Completed work awaiting review
└── AGENTS.md              # Agent rules & repo-wide invariants
```

### Documentation ownership

This is the only full map of which file owns what; other files link here in one line. How `docs/` is classified and which document to read for a task live in [docs/README.md](docs/README.md).

- [AGENTS.md](AGENTS.md) — Agent commands, boundaries, and repo-wide non-regression invariants
- [docs/README.md](docs/README.md) — Docs classification and task/subsystem routing; [docs/specs/architecture-spec.md](docs/specs/architecture-spec.md) for how `app/` wraps the research layers
- [HANDOFF.md](HANDOFF.md) — Latest stopping point and next steps
- [Experiment-log.md](Experiment-log.md) — Chronological record of Verifier & Controller runs
- [INSIGHT.md](INSIGHT.md) — Verified facts vs. open hypotheses (`H<n>`)
- [TODO.md](TODO.md) & [REVIEW.md](REVIEW.md) — Task backlog and review queue
- `verifier/docs/`, `agent/docs/` — Subsystem pipeline & experiment notes, routed from [docs/README.md](docs/README.md)
