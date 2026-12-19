# Sponsor ruling: Glimmer scored round (2026-12-19)

Run: `scored-glimmer-20261219`, 96 Muse Glimmer 1.5 cells on the llama.cpp route (:18081), frozen setup (candidate 0, reasoning_effort low), same seeds/checks/backstop as scored-20261202T1858. Launch: results/glimmer-scored-launch-20261219.md.

**Pass condition met.** Tests green (300); setups.json unchanged; 96 cells preflighted; PID recorded. At exit all 96 cells classified: 91 pass, 5 model failures, **0 test faults**. `finished.json`: passed=true, context_verified=true, setups_unchanged=true, zero-thinking cells: none.

| Cell | Evidence | Ruling | Precedent |
|---|---|---|---|
| C11 r1 | hidden checks C25, boundaries, seeds | model failure | sponsor-ruling-flash-shim-pilot-20261216.md (wrong code, graded by script) |
| C13 r1, C14 r2, C12 r3 | C25, C28, boundaries, seeds | model failure | same |
| C16 r2 | C25, C28, C33, boundaries, seeds | model failure | same |

All five ran to a graded submission (check returncode 0). Planning: no failures. No new kind of failure; LESSONS.md unchanged.

Next: script-counted summary and page with Glimmer in its group, then FINDINGS.md.
