# Glimmer pilot launch — 2026-12-19

Authorized by results/sponsor-ruling-glimmer-smoke-20261219.md. Pilot only; no scored run.

Launch line: `bash ops/launch-glimmer-pilot-20261219.sh`

The committed script starts `nohup /Users/Shared/agent-tools/venv/bin/python -u -m comparison.qwen4_pilot --model hf.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF:Q4_K_M --prepared`, with canonical scratch TMPDIR, repository PYTHONPATH, stdin /dev/null and stdout/stderr in the artifact root's runner.log. PID is written to /Users/sherlock/.hermes/artifacts/test-comparison/runner.pid. The existing flash pilot lifecycle is extended in place; Glimmer uses the smoke's owner-managed llama.cpp route, without a shim or inferctl switch. No Adlerbot or inferctl changes.

Artifacts: /Users/sherlock/.hermes/artifacts/test-comparison/pilot-glimmer-20261219

Preflight passed: 32 Glimmer-only cells, P1–P16 and C1–C16, one replicate; seeds P=1911001–1911016 and C=1911101–1911116, unchanged checks, shared 300,000-token backstop. Candidate 0 matches frozen commit 3046ae4: reasoning_effort low, reasoning_format deepseek, n_ctx 65536.

Setup SHA-256: 075068f749874ddd9e28dd59b6c1629e62a5a97b2210de46446531455c523cb7
Unchanged results/setups.json file SHA-256: 932b6c91bfc6596f9750045c7ad8603c0fd244ff35c98534840f62751ce8f6ad

The old raw repeat-pilot manifest is no longer present. Preflight explicitly records that absence, verifies the exact seed ranges against results/repeat-pilot-launch-20261130.md, and compares all family/level/replicate/seed tuples with the shared six-subject pilot selection. No historical manifest was synthesized. The parent-repository Git fixture lookup was fixed in runner.py.

Every cell retains identity-before.json and identity-after.json (model id, raw meta and n_ctx), reasoning.json and classification.json with reasoning_chars and zero_reasoning. finished.json requires all 32 cells classified pass/model_failure, zero test faults including retained retry attempts, stable identity/context per attempt, and unchanged setup bytes. Zero-reasoning cells are explicitly flagged. Endpoint unavailability stops execution and writes ops/owner-question.txt. Completion is pending, not a post-run pass claim.

Verification: `pytest tests -q` passed: 286 tests and 1,585 subtests (six warnings). Real preflight passed and results/setups.json has no Git diff. The single startup check after a 30-second wait found recorded PID 73671 alive, matching started.json. The journal had 41 records including loading/running transitions and live progress (P1, two completed tools, 14,895 stream bytes), beyond queueing. No subsequent polling. Launch implementation committed as 8988d2a; not pushed.
