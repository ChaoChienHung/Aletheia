# TODO

Task tracking for **Aletheia**. Research-specific sub-checklists remain in [verifier/TODO.md](verifier/TODO.md) and [agent/TODO.md](agent/TODO.md).

## Task rules

- A task may be a broad direction with optional sub-items nested two spaces under it (`  - [ ]`). Put acceptance on the parent when the sub-items are steps toward it, or on each sub-item when they ship separately.
- Check a parent only after every sub-item is checked or removed; `python3 tools/check_docs.py` flags a checked item with an unchecked sub-item.

## Agent-ready

### Application (`app/`)
- [ ] Add an OpenRouter / OpenAI-compatible remote verifier backend (`RemoteVerifierBackend`) in `app/pipeline.py` so `python3 -m app` can run without local GPU weights.
- [ ] Add a lightweight FastAPI server (`app/server.py`) exposing `POST /verify` using `FactCheckPipeline` and returning `VerificationResult.to_dict()`.
- [ ] Add a batch JSONL verification command (`python3 -m app --input claims.jsonl --output results.jsonl`) for offline claim auditing and RAG guardrail evaluation.

### Experiments (`verifier/` & `agent/`)
- [ ] Run matched-prompt evaluation (`direct` vs. `cot_native`) across `SFT 4695`, `SFT 5895`, and `GRPO` checkpoints on the 900 dev claims to isolate RL gain from prompt mismatch (`INSIGHT.md` H1).
- [ ] Audit the 1024-token fail cases saved in `verifier/evaluation/results/` before further prompt/decoding changes (`verifier/TODO.md` #5).

## Owner-led

- [ ] Create the remote GitHub repository for `Aletheia` and push `main` (`git remote set-url origin ... && git push -u origin main`).
- [ ] Decide whether to keep or remove the legacy course submission `Group1_*.pdf` before making the repository public.
- [ ] On NUS SoC, execute `verifier/dpo_rollouts.sbatch`, `verifier/dpo_pilot.sbatch`, and `verifier/grpo_after_dpo.sbatch` for the disjoint `DPO500 → GRPO500` vs. `DPO1000` comparison (`verifier/TODO.md` #11).

## Ideas

- [ ] **Web / RAG evidence adapter**: Implement a live Wikipedia or web search retriever implementing `EvidenceRetriever` so Aletheia works on open-domain claims beyond the 2017 FEVER dump.
- [ ] **Multi-hop query rewrite controller**: Replace same-input `RETRY` with query reformulation when the first verifier pass returns `NOT_ENOUGH_INFO` (`INSIGHT.md` H3).
- [ ] **Web UI**: Minimal interactive frontend showing claim input, cited sentences highlighted in context, verdict, and token-confidence gauge.
