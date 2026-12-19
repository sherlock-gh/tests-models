# Sponsor ruling: Glimmer smoke (llama.cpp route), 2026-12-19

Job: freeze Glimmer candidate 0 (reasoning_effort low) and run its smoke (job-9). Artifacts: ~/.hermes/artifacts/test-comparison/smoke-glimmer-20261219.

**Pass condition met.**
- 275 tests and 1,585 subtests passed. The setups.json change touches only Glimmer. The runner started with its PID recorded and ran to completion.
- P1 pass (838 tokens, 1,025 reasoning chars). C1 pass (1,668 tokens, 2,477 reasoning chars, all 6 clauses). No test faults, no model failures.
- Reasoning was engaged in both cells at the frozen setup.

No new kind of failure, so LESSONS.md is unchanged.

Next: Glimmer pilot on the llama.cpp route, using the same mechanism as the flash shim pilot (flash-shim-pilot-launch-20261216.md): all pilot cells, one replicate, the same seeds and checks as the other subjects, and the shared backstop.
