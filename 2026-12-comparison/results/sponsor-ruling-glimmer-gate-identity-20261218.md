# Sponsor ruling: Glimmer llama.cpp gate, identity check (2026-12-18)

Job (ops/current.md): commit a detached launcher and start the Glimmer gate on the llama.cpp route. **Pass condition met**: `ops/launch-detached.sh` committed (92b0bc8), gate ran detached to completion.

Gate result: `test_fault` — "served process changed during gate". **Ruling: test fault, not the model.**

- Evidence (`glimmer-llamacpp-gate-20261218/01/identity-{before,after}.json`): same `id`, `n_params`, `size`, `ftype`, `n_ctx`. Only `created` differs, and each equals its own request `timestamp` (1797665783 vs 1797666078). llama.cpp's `/v1/models` `created` is the time of the request, not a server epoch. `routes.glimmer_identity` stores it as `server_created` and `gates.same_server` compares it, so this check fails on every llama.cpp run.
- The model did its part: Hermes job completed (7 turns, 3 stages), three direct probes at 18.96 / 19.16 / 19.20 tok/s, above the 15 tok/s floor. The verdict isn't recorded until the gate runs again with the fix.

Fix: identify the llama.cpp server by stable fields (`served_model`, `meta.n_params`, `meta.size`, `meta.ftype`, `n_ctx`, `base_url`), not by `created`. Fix it in `routes.glimmer_identity` / `gates.same_server`, which tuning also uses, then rerun the gate with the committed launcher.
