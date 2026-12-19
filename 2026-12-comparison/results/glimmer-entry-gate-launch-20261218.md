# Muse Glimmer entry gate launch — 2026-12-18

`inferctl models` lists `hf.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF:Q4_K_M` on Ollama, 21.3 GB.

The existing `comparison.gates` single-subject entry gate is used without changing its fixture, protocol check, three independent speed probes or 15 tok/s floor. Glimmer is explicitly routed to Ollama for both the load gate and infrastructure recovery. Loading is through `inferctl switch` only; no host configuration is changed. The gate retains native `/api/ps` before and after, and records the reported context_length as loaded_num_ctx.

Detached command (from this test folder):

    nohup /Users/Shared/agent-tools/venv/bin/python -m comparison.gates /Users/sherlock/.hermes/artifacts/test-comparison/glimmer-entry-gate-20261218 --local-notices --subject hf.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF:Q4_K_M

PID: `~/.hermes/artifacts/test-comparison/runner.pid`. Log: `~/.hermes/artifacts/test-comparison/glimmer-entry-gate-20261218.log`.

Verification before launch: `pytest tests -q`: 261 passed, 1585 subtests passed, 5 warnings. Bare pytest discovery incorrectly collected retained submissions; the corrected suite invocation is recorded in LESSONS.md.

Pending completion: measured result, results/glimmer-entry-gate-20261218.md, page data/publication and served-page verification. No speed or eligibility is claimed at launch. Stop on a load failure; do not change Adlerbot to repair it.
