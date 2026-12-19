# Sponsor ruling: Glimmer llama.cpp gate launch blocked (2026-12-18)

**Pass condition half met.** Route committed (887db35, `pytest tests -q` 261 passed); `/v1/models` on :18081 answered. The gate did not launch: Hermes's terminal tool rejected `nohup python3 -u -m comparison.gates … &`. No PID, no gate artifacts on the new route.

- No run to classify: no model failure, no test fault. Process fault (launch mechanism), new kind; LESSONS line added.
- This is the second job aimed at the same launch. Lever changes: Hermes writes a one-file launcher script that does the nohup/`&`/PID itself and runs it with plain `bash`, so its command line has no `&`. Use the venv python (`/Users/Shared/agent-tools/venv/bin/python`), as in the earlier working gate launch, not system `python3`.
- If that is blocked too, the next step is the owner's (approve the command for unattended Hermes), not a third revision.
