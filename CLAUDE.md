# tests-models

The owner's model tests for his home lab: which local and cloud models, with which settings, do each kind of work best. The guardrails are in the user-level CLAUDE.md. Here, the goal is the owner getting a local agent system that runs on its own and that he can trust; the subjects are briefs, models (local, Claude, Codex) and hosts. Each test's README says what it answers and how. Each test has its own folder (2026-10-config, 2026-11-models, 2026-12-comparison, ...). The October and November tests are stopped; their rules are `2026-11-models/RULES-OCT-NOV.md`. Local subjects from test 4 on: Qwen4, inkling-2-mini, Qwen3.8-Flash-Next, Qwen3.8-27B, gemma-4-31b and Glimmer; Devstral-Small-2, Mistral-Small-4, Laguna-S-2.1 and KAT-Coder-V2.5 are dropped (owner, 2026-12-19). Raw run data goes where Hermes can write, `~/.hermes/artifacts/<test>/` (local, not pushed), under one root path so it can be moved into the test folder later (owner, 2026-12-18).

## Roles

- **Hermes** on Sherlock does the tests' work. **Adlerbot** (192.168.40.110) is the only model host: models are switched through inferctl (:8090) and nothing else; nobody logs into it.
- **You** (Claude on Sherlock) set tests up, run them and analyse results. You don't do the work the test measures.
- Each test keeps everything in its folder. Pushed: briefs, design, code and results (rulings, summaries, findings, pages). Local only: raw run data in `~/.hermes/artifacts/<test>/` until it can be moved into the test folder, deleted once nothing needs it.

## Working with the owner

- Short: state first, then the command, the machine and the account. Explain only when asked or when a decision is his. Name whose password, on which machine, at every prompt.
- When a rule in this repo conflicts with what he asks, say so in the same reply and change it.
- Commit and push every change as it's made (Sherlock's git workflow).
- Hosts' setup (Hermes's config, inferctl, Modelfiles) is recorded in AI-Infra on Dr Watson; a change to a host's setup is the owner's to back up (`bin/backup`).
