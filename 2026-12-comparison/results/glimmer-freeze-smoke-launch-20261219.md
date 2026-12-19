# Glimmer freeze and smoke launch (2026-12-19)

Explicit sponsor-authorized freeze: results/sponsor-ruling-glimmer-tuning-20261219.md. Promoted only Glimmer in results/setups.json from tuning-glimmer-20261219/final-summary.json, candidate 0: reasoning_effort low, reasoning_format deepseek, temperature 1.0, top_p 0.95, top_k 64, context 65536; empty session/subagents. Other entries retain their original bytes. Tuning itself still cannot freeze this model.

Smoke uses comparison.pilot --smoke --smoke-models hf.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF:Q4_K_M: P1 and C1, seeds 1811001/1811101, shared 300,000 completion-token backstop. The existing gates.py/routes.py owner-managed llama.cpp route checks resident context without inferctl. Each trial retains identity-before.json and identity-after.json (exact model id, full meta, n_ctx), reasoning.json and classification.json with reasoning_chars. The shared runner.py identity comparison ignores request-time created and checks stable identity/meta. An unavailable endpoint stops the runner and writes ops/owner-question.txt; no server changes or automatic next stage.

Launch from /Users/sherlock/workspaces/tests/tests-models/2026-12-comparison:

    bash ops/launch-glimmer-smoke-20261219.sh

The committed script backgrounds nohup with /Users/Shared/agent-tools/venv/bin/python, writes ~/.hermes/artifacts/test-comparison/runner.pid, and logs its own launch to glimmer-smoke-launch-20261219.log.

Artifacts: /Users/sherlock/.hermes/artifacts/test-comparison/smoke-glimmer-20261219/
Worker log: /Users/sherlock/.hermes/artifacts/test-comparison/smoke-glimmer-20261219.log

Verification: pytest tests -q: 275 passed, 1585 subtests passed, 6 warnings. Includes normal smoke CLI lifecycle, no-switch context gate, owner-question stop, exact smoke seeds, backstop and per-cell reasoning/identity evidence. Startup checked once after a 30-second foreground wait: recorded PID 68056 alive; journal at 41 events, P1 running and C1 queued. Read back trial-0000/identity-before.json: model id /Users/adlerbot/.ollama/models/blobs/sha256-46f1b94507d91fe7ffe943504e99e6c82dd763ba7cb380de85d9f6cbca16719a; full meta retained, n_ctx 65536. Startup readback saved at /Users/sherlock/.hermes/artifacts/test-comparison/glimmer-smoke-startup-20261219.json. No further polling; no completed-smoke pass claim.
