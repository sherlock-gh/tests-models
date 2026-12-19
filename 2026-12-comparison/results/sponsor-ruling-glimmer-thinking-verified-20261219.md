# Sponsor ruling: Glimmer thinking engagement — passed (2026-12-19)

Job: Glimmer step 2 rerun (ops/current.md; prior ruling sponsor-ruling-glimmer-thinking-probe-20261218.md). Commit d882d88.

- Pass condition met: 9/9 calls completed, finish=stop; reasoning nonzero in every call (low 715–839 chars, xhigh 4,204–6,376, default 5,222–5,302). Glimmer has no "off"; `reasoning_effort` changes reasoning length. Control recorded in results/setups.json (`chat_template_kwargs.reasoning_effort`, `reasoning_format: deepseek`); status "not tuned or frozen". Suite: 267 passed.
- No failed runs; no test faults. New model behaviour recorded in LESSONS.md.
- Next: Glimmer tuning (step 3 of the owner's Glimmer note) on the existing tuning machinery, varying `reasoning_effort` (low/medium/high/xhigh) with the model's recommended sampling; no freeze in that job.
