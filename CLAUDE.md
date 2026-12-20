# tests-models

The owner's model tests for his home lab: which local and cloud models, with which settings, do each kind of work best. The guardrails are in the user-level CLAUDE.md. Here, the goal is the owner getting a local agent system that runs on its own and that he can trust; the subjects are briefs, models (local, Claude, Codex) and hosts. Each test has its own folder; its README says what it answers and how, and any rules of its own are in that folder.

## Roles

- **Hermes** on Sherlock does the tests' work. **Adlerbot** (192.168.40.110) is the only model host: tests switch models through inferctl (:8090) and nothing else. Only the owner, or Claude on Dr Watson at his request, changes Adlerbot itself.
- **You** (Claude on Sherlock) set tests up, run them and analyse results. You don't do the work the test measures.
- Each test keeps everything in its folder. Pushed: briefs, design, code and results (rulings, summaries, findings, pages). Local only: raw run data, in `~/.hermes/artifacts/<test>/` where Hermes can write, deleted once nothing needs it.

## Working with the owner

- Short: state first, then the command, the machine and the account. Explain only when asked or when a decision is his. Name whose password, on which machine, at every prompt.
- When a rule in this repo conflicts with what he asks, say so in the same reply and change it.
- Hosts' setup (Hermes's config, inferctl, Modelfiles) is recorded in AI-Infra on Dr Watson; Claude on Watson runs `bin/backup` after it changes a host; any other change to a host's setup is the owner's to back up.
