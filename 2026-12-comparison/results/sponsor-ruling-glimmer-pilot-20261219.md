# Sponsor ruling: Glimmer pilot (2026-12-19)

Job: Glimmer step 5, pilot on the llama.cpp route (results/glimmer-pilot-launch-20261219.md). Artifacts: ~/.hermes/artifacts/test-comparison/pilot-glimmer-20261219.

**Pass condition met.** Tests reported green (286); setups.json unchanged; 32 cells preflighted; runner started with PID recorded. At exit all 32 cells classified: 29 pass, 3 model failures, **0 test faults**.

Across all 32 cells: monitor `normal_exit`; reasoning engaged in every cell (794–20,143 chars, none flagged zero); server identity the same throughout (llamacpp, :18081, n_ctx 65536).

| Cell | Evidence | Ruling | Precedent |
|---|---|---|---|
| C11 r1 (trial-0026) | hidden checks C25, boundaries, seeds 1911111:0–3 | model failure | sponsor-ruling-flash-shim-pilot-20261216.md (wrong code, graded by script) |
| C14 r1 (trial-0029) | C25, C28, boundaries, seeds | model failure | same |
| C16 r1 (trial-0031) | C25, C28, C33, boundaries, seeds | model failure | same |

No new kind of failure, so LESSONS.md is unchanged. Next: Glimmer scored round, 3 replicates (96 cells), same mechanism as results/flash-shim-scored-launch-20261216.md.
