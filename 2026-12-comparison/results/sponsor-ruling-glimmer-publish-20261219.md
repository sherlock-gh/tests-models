# Sponsor ruling: Glimmer publication (step 7), 2026-12-19

Job: publish Glimmer's scored round (commit 264ebd2). **Pass condition met.**

- Summary totals 91 pass / 5 model failures / 0 test faults; planning 48 pass, coding 43 pass (script-counted, `round-summary-glimmer-20261219.md`); a test in `tests/` checks them against the journal. `pytest tests -q`: 301 passed.
- Other data files and setups.json are byte-unchanged, as Hermes reported. The page lists Glimmer in its criterion-7 group with its scores, spread, setup and route.
- No new failures to rule on. No new kind of failure, so LESSONS.md is unchanged.
- Glimmer placement (criterion 7, from the summary): planning has it in the top group (16, 16, 16; spread 0). Coding has it in the top band with Qwen4 and Qwen3.8-27B (14, 14, 15; the gap of 1 doesn't exceed either spread), and it beats Laguna, gemma and KAT by more than both spreads.
- FINDINGS.md now includes Glimmer. The Glimmer sequence from the owner's note is complete, so no next job.

Open, not blocking: in both tables the controls' Rank cell reads "out at gate"; it should read "control, not ranked". The Glimmer llama.cpp server on Adlerbot :18081 is no longer needed by the test.
