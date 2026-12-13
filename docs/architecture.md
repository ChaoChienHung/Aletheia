# Aletheia Architecture

Aletheia separates **reusable application execution (`app/`)** from **research training/evaluation (`verifier/`, `agent/`, `retrieval/`)**, connected through the typed contract in `core/interfaces.py`.

## Component Layers

```text
User / CLI (`python3 -m app`) / Future API
        │
        ▼
  app/pipeline.py (FactCheckPipeline)
   ├── Evidence Resolution:
   │     ├── Inline EvidenceItem list (caller-provided passages/sentences)
   │     └── FeverIndexRetriever (lazy wrapper -> agent.agent_loop.FeverSearch -> retrieval/)
   ├── Verification Backend (VerifierBackend protocol):
   │     ├── MockVerifierBackend (zero-dependency deterministic offline backend)
   │     └── LocalVerifierBackend (lazy wrapper -> verifier.model.LocalModel + LoRA adapters)
   └── Confidence-Gated Controller:
         └── Single-pass (max_draws=1) or stochastic retry up to max_draws
             (stops early on non-NEI verdict with confidence >= retry_threshold)
```

## Design Invariants

1. **Lazy ML Dependencies**: `app/` only uses Python standard library modules at import time. `LocalVerifierBackend` and `FeverIndexRetriever` import `verifier.model` / `agent.agent_loop` inside `.predict()` / `.retrieve()` or `__init__()` only when requested, so tests and lightweight CLI integrations work without `torch`, `transformers`, or the 21 GB FEVER index.
2. **Global Evidence IDs**: Mirroring `core/interfaces.py`, prompt-local `E1..En` numbering stays internal to the verifier backend; callers and `VerificationResult.cited_evidence` always use global `EvidenceItem.id` values (e.g., `Paris:0` or `doc-1`).
3. **Abstention First-Class**: Empty evidence immediately short-circuits to `NOT_ENOUGH_INFO` (`abstained=True`) without fabricating citations.
4. **Research Compatibility**: `verifier/`, `agent/`, `retrieval/`, and `utils/` keep their exact module paths so all existing `python -m ...` scripts and Slurm `.sbatch` entry points continue to work unchanged.
