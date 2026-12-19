# Sponsor ruling: results page redesign (job-1), 2026-12-18

**Pass.** Commit e737ceb.

- Served page (docs/2026-12-comparison/index.html) has the four groups. Passed: inkling-2-mini, Qwen3.8-Flash-Next, Qwen4. Failed: Laguna, KAT, Qwen3.8-27B, gemma. Non-starters: Devstral, Mistral-Small-4. Cloud: Sonnet, Terra. Muse Glimmer shows as pending.
- Every model row is a `<details>`; scores, failure counts and tok/s spot-checked against results/round-summary-shim-reruns-20261216.md (Qwen4, inkling, KAT) match.
- Suite: 259 passed (Hermes's report).
- No failed runs in this job; no new kind of failure (LESSONS line on one renderer already covers it).

Next: Muse Glimmer 1.5, step 1 — listed on inferctl, then the entry gate.
