# Sponsor ruling: Glimmer llama.cpp route, entry gate (2026-12-18)

**Pass condition not met.** The route is coded but the gate never ran on it.

- Hermes added `comparison/routes.py` (per-model endpoint for Glimmer, identity from `/v1/models`), skipped `inferctl switch`/engine logs for Glimmer in `gates.py`, and recorded the route in `results/setups.json`. Other models' routes unchanged (still via `qwen4_shim.route`). Reviewed: acceptable.
- The turn then ended `Input required; detached without cancelling` with the work uncommitted and no gate artifacts on the new route (the only gate dir is the earlier Ollama attempt). No run to classify: no model failure, no test fault.
- Cause: the builder waited for an interactive approval/question in an unattended turn. Process fault, new kind; LESSONS line added.
- Next: same job, step 2 only (launch the gate detached), with the rule that a blocked command is reported, not waited on.
