# Sponsor ruling: Glimmer entry gate on llama.cpp (rerun) — 2026-12-18

Job: fix the llama.cpp identity check and rerun the gate (ruling sponsor-ruling-glimmer-gate-identity-20261218.md).

**Pass condition met.** f1d75e9 compares stable metadata (n_params, size, ftype, served_model, ctx, base_url); suite green (267 passed); gate ran detached on root `glimmer-llamacpp-gate-20261218b`.

| Model | Gate | Decode tok/s (3 direct samples) | Tools | Same server |
|---|---|---|---|---|
| Muse Glimmer 1.5 30B Q4_K_M (llama.cpp :18081, 64K ctx) | eligible | 19.0 (19.05 / 19.01 / 19.00) | ok, 7 requests, ended `stop` | yes (`created` differed, stable metadata identical) |

No failed runs to classify. The earlier identity fault is covered by its LESSONS line; no new kind of failure.

Next (owner note): check thinking engages through llama.cpp's own controls before tuning.
