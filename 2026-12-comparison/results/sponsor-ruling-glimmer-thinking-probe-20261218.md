# Sponsor ruling: Glimmer thinking probe blocked (2026-12-18)

Job 6 (does thinking engage through llama.cpp's controls) did not meet its pass condition: zero completion calls were sent.

**Ruling: test fault (job spec), not a model failure.** The job asked for "the same prompt as the Qwen4 probe"; that prompt was kept only in local artifacts and is gone. The probe tests whether a control engages thinking, not a cross-model comparison, so the exact prompt doesn't matter. Hermes was right not to invent one silently; the job should have supplied it.

Hermes's preflight is useful and accepted: the served template takes `reasoning_effort` (low/medium/high/xhigh, default xhigh), not `enable_thinking`; the server's default `reasoning_format` is `none`, so reasoning may arrive inside `content` rather than `reasoning_content`.

Fix (new lever, not a repeat): the sponsor gives a fixed synthetic prompt, committed in `probes/thinking-prompt.txt`; the job varies `reasoning_effort` via `chat_template_kwargs` with `reasoning_format: deepseek` so reasoning is split out and counted.
