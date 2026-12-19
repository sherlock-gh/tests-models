# Sponsor ruling: Muse Glimmer entry gate (2026-12-18)

**Pass condition not met.** No tok/s was measured; Glimmer never loaded.

- `inferctl models` lists `hf.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF:Q4_K_M` (21.3 GB): step 1 passed.
- Entry gate (`comparison.gates`, via `inferctl switch` only): `inferctl: not serving: HTTP 500 from the model server`, then HTTP 500 on every verify for the whole wait. Gate verdict: `test_fault`, tokens_per_second null. Evidence: `~/.hermes/artifacts/test-comparison/glimmer-entry-gate-20261218/01/switch.txt`.
- **Ruling: route fault, not a model failure** — as the owner decision set out (sponsor-ruling-owner-glimmer-page-20261218.md: "If it doesn't load, that's a fault in the route ... and the owner is asked"). Glimmer is not marked a non-starter.
- The listed build is ggml-org's conversion, not the `meta-models` Q4_K build the owner named; which one belongs on Adlerbot is part of the question.
- Next step is the owner's: the fix is on the host (Ollama version or the imported GGUF), which the test may not touch. Question in `ops/owner-question.txt`. Glimmer's path is paused; nothing else is affected.
