# Glimmer scored launch — 2026-12-19

Authorized by results/sponsor-ruling-glimmer-pilot-20261219.md and the sponsor's step 6 instruction.

Launch line: `bash ops/launch-glimmer-scored-20261219.sh`

Artifacts: /Users/sherlock/.hermes/artifacts/test-comparison/scored-glimmer-20261219

Setup SHA-256 (comparison.tuning.fingerprint): 075068f749874ddd9e28dd59b6c1629e62a5a97b2210de46446531455c523cb7
Unchanged results/setups.json file SHA-256: 932b6c91bfc6596f9750045c7ad8603c0fd244ff35c98534840f62751ce8f6ad

The existing comparison.qwen4_pilot --scored lifecycle now accepts Glimmer on the same owner-managed llama.cpp route as its pilot. It delegates preparation and execution to comparison.pilot --prepare-only / --prepared, without starting a shim or invoking inferctl switch. No inferctl or Adlerbot changes.

Real preflight passed: 96 Glimmer cells, P1–P16 and C1–C16, three replicates, frozen candidate 0, reasoning_effort low, reasoning_format deepseek, n_ctx 65536, unchanged checks and shared 300,000-token generation backstop. Every family/level/replicate/seed tuple matches each of the seven retained subjects in scored-20261202T1858. The original raw manifest is absent; runner.py reads the actual committed results/round-data-scored-20261202T1858.json cell evidence, excludes controls, and validates its round. No historical manifest was synthesized. preflight.json explicitly records the evidence source and absent manifest.

The committed script starts nohup with --model hf.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF:Q4_K_M --scored --subjects hf.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF:Q4_K_M --round scored-20261202T1858 --artifacts /Users/sherlock/.hermes/artifacts/test-comparison/scored-glimmer-20261219 --prepared. It records the PID in /Users/sherlock/.hermes/artifacts/test-comparison/runner.pid, redirects output to runner.log, waits 30 seconds, then performs exactly one startup check (PID alive, started.json PID matches, journal past queueing), retaining startup-check.json. It does not poll completion.

Every cell retains reasoning.json and classification.json with reasoning_chars and zero_reasoning, plus identity-before.json and identity-after.json. The existing exit gate requires all 96 outcomes pass/model_failure, no test faults including retained retries, valid stable llama.cpp identity/context, and unchanged setup bytes. Zero reasoning is flagged, not silently discarded. Endpoint unavailability stops execution and writes ops/owner-question.txt.

Verification before launch: pytest tests -q: 300 passed, 1,585 subtests passed, six warnings. git diff --check and bash -n passed; results/setups.json has no Git diff.

Launched through the committed script (5fe8b55). The single startup check after 30 seconds passed: recorded PID 92110 alive and matching started.json; journal past queueing on P1 replicate 1. Evidence: startup-check.json. No subsequent polling. Completion remains pending; finished.json must eventually classify all 96 cells with zero test faults before the scored round can be accepted. Not pushed.
