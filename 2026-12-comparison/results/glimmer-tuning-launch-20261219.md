# Glimmer step 3 tuning launch — 2026-12-19

Scope: Glimmer only, owner-managed llama.cpp route at http://192.168.40.110:18081/v1. No inferctl switch, server changes, freeze, pilot, or scored run. Reuses comparison.tuning's disjoint search tasks, selection rule, speed measurement (15 tokens/s floor), holdouts and retry-once-at-end. A successful selection is marked `selected; not frozen`, including in the existing provisional `frozen.json` artifact; no setup is promoted.

Candidates (fixed server context 65536): `chat_template_kwargs.reasoning_effort` = `low`, `medium`, `high`, `xhigh`, each with `reasoning_format: "deepseek"`. There is no off candidate. Sampling is fixed at temperature 1.0, top_p 0.95, top_k 64, per the original model card's Best Practices section: https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B#best-practices (retrieved 2026-12-19; original card retained at ~/.hermes/artifacts/test-comparison/glimmer-original-card-20261219.md). Never greedy decoding with reasoning.

Task classifications record wire reasoning characters, excluding overlapping progress callbacks; zero reasoning is a test fault. Before/after telemetry retains served model id, full /models meta and loaded n_ctx; stable identity comparisons exclude request-time `created`. Loaded context must remain 65536 throughout. Unavailable /v1/models stops the controller and writes ops/owner-question.txt; it does not restart the server.

Artifacts: ~/.hermes/artifacts/test-comparison/tuning-glimmer-20261219/
Manifest: ~/.hermes/artifacts/test-comparison/tuning-glimmer-20261219/manifest.json
Preparation/validation: `/Users/Shared/agent-tools/venv/bin/python -m comparison.glimmer_tuning --validate-only` validated exactly four candidates against installed explicit Hermes constructor options without inference.

Verification: `PYTHONPATH="$PWD" TMPDIR=/Users/sherlock/.hermes/cache/scratch pytest tests -q`: 272 passed, 1585 subtests passed, 5 existing collection warnings. Scratch avoids macOS /var symlink rejection by the isolation checks. Shell syntax and git diff whitespace checks pass.

Launch command: `bash ops/launch-glimmer-tuning-20261219.sh`, after committing the script. It preflights /v1/models, uses nohup with /Users/Shared/agent-tools/venv/bin/python, writes and reads back ~/.hermes/artifacts/test-comparison/runner.pid, and logs the launch to ~/.hermes/artifacts/test-comparison/glimmer-tuning-launch-20261219.log. Controller output goes to ~/.hermes/artifacts/test-comparison/tuning-glimmer-20261219.log. No post-launch polling.

results/setups.json is byte-unchanged: SHA-256 d6a01911d1dbf5000d3411a98b898779984f1fa8307c0dc26d75a7432fdabb57. No automatic result commit or setup freeze is enabled. The pre-existing docs/2026-12-comparison/index.html edit is outside this commit.
