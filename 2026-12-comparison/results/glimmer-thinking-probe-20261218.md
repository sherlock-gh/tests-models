# Glimmer thinking probe — 2026-12-18

## Result

Pass: nine completed calls, all with nonzero `reasoning_content` and finish reason `stop`. Glimmer has no demonstrated "off" among these controls: reasoning is always on in the tested low/xhigh/default settings. Tuning varies `reasoning_effort` levels only, not thinking on/off. Low produced 715–839 reasoning characters, xhigh 4,204–6,376, and server default 5,222–5,302. These observations establish engagement and a length difference on this prompt, not a general causal or quality comparison.

## Method and evidence

The only message in each request is the exact committed `probes/thinking-prompt.txt` user message, including its trailing newline. This is an engagement probe, not a Qwen4 comparison. Three sequential, fresh-message calls per setting; `max_tokens=8192`, `stream=false`, and `reasoning_format="deepseek"` throughout. Low and xhigh use `chat_template_kwargs={"reasoning_effort": level}`; default omits that control entirely. No sampling override or seed was added.

Provider resolution follows `comparison/runtime.py`: resolve Adlerbot, then `comparison/routes.py` discovers the served model and selects the owner-managed llama.cpp chat-completions endpoint. Controls pass through `comparison.runtime.checked_tuning_kwargs`, the installed Hermes `ChatCompletionsTransport.build_kwargs`, and its OpenAI SDK. A request hook records and asserts the actual outgoing JSON. No agent loop, tools, system message or additional user messages were used.

Endpoint: `http://192.168.40.110:18081/v1`.
Served model id, discovered from `/v1/models`:
`/Users/adlerbot/.ollama/models/blobs/sha256-46f1b94507d91fe7ffe943504e99e6c82dd763ba7cb380de85d9f6cbca16719a`

Artifacts: `/Users/sherlock/.hermes/artifacts/test-comparison/glimmer-thinking-probe-20261218/`.
`probe.py`, `prompt.txt`, `identity.json`, `summary.json`, and `{low,xhigh,default}-{1,2,3}-{request,response}.json` retain the executed probe and evidence. `/v1/models` answered before and after every completion; model id was checked before each call. No inferctl calls, host changes, model switches, or detached runner were used.

Counts are Unicode characters in the response's `reasoning_content` and `content`; completion tokens are server `usage.completion_tokens`, not estimated reasoning-token counts. Time includes request/response receipt, not a decode-speed measurement.

| Control | Call | Reasoning chars | Content chars | Completion tokens | Finish | Wall seconds |
|---|---:|---:|---:|---:|---|---:|
| low | 1 | 754 | 366 | 377 | stop | 21.763 |
| low | 2 | 839 | 333 | 387 | stop | 20.233 |
| low | 3 | 715 | 291 | 332 | stop | 17.564 |
| xhigh | 1 | 4204 | 67 | 1212 | stop | 66.461 |
| xhigh | 2 | 5228 | 63 | 1445 | stop | 77.203 |
| xhigh | 3 | 6376 | 81 | 1754 | stop | 94.316 |
| server default | 1 | 5302 | 63 | 1474 | stop | 79.172 |
| server default | 2 | 5267 | 81 | 1478 | stop | 79.403 |
| server default | 3 | 5222 | 73 | 1467 | stop | 78.939 |

## Verification

`pytest tests -q`: 267 passed, 1,585 subtests passed, 5 collection warnings. Updated the reviewed-setup regression assertion for the newly verified thinking control. Saved request/response pairs and served model identity were checked against the summary. No other model's setup changed.

## Setup

`results/setups.json` records the working constructor control:
`thinking.request_overrides.extra_body.chat_template_kwargs.reasoning_effort`, with `reasoning_format="deepseek"` alongside it. Explicit xhigh preserves the inspected template default, not a tuning winner. Low and xhigh are live-verified; medium and high are advertised template levels only and were not exercised. No unsupported false/none/off value is offered. Glimmer remains untuned and unfrozen.
