# Glimmer thinking probe — 2026-12-18

Status: blocked before generation; acceptance criteria not met. Zero completion calls sent. No thinking switch established; setup unchanged pending the identical Qwen4 prompt.

## Missing prerequisite

`results/qwen4-thinking-probe-20261207.md` specifies a fixed synthetic laboratory-move prompt retained as `/Users/sherlock/.hermes/artifacts/test-comparison/qwen4-thinking-probe-20261207/prompt.txt`, but that file and its probe directory are absent. A recursive search of this repository (including retained artifacts) and `~/.hermes/artifacts`, following symlinks, found no retained Qwen4 prompt/probe script. A source search found no laboratory prompt or seed 271828 either. The report describes the prompt but does not contain its text. A replacement would not satisfy the requested identical-prompt comparison.

Owner action: restore/provide that `prompt.txt` (or the original request JSON containing its exact user message). Then run three off and three on calls through Hermes's installed chat-completions transport, with `max_tokens=8192`; retain request/response evidence and record reasoning/content character counts, completion tokens and finish reasons. Probe alternate controls only if required by the observed results.

## Read-only preflight observations

Both `GET http://192.168.40.110:18081/v1/models` and `GET http://192.168.40.110:18081/props` answered successfully. No inferctl calls, serving changes or model switches were made. No runner started.

Model id returned by `/v1/models`:

`/Users/adlerbot/.ollama/models/blobs/sha256-46f1b94507d91fe7ffe943504e99e6c82dd763ba7cb380de85d9f6cbca16719a`

Server build: `b13494-22089e2be`; loaded context: 65536.

The served chat template references `reasoning_effort`, defaulting to `xhigh`, with `low: 8`, `medium: 32`, `high: 256`, `xhigh: 512`. It renders a `Reasoning strength` instruction. It does not reference `enable_thinking`. `/props` advertises reasoning-effort support and these four levels; default generation settings report `reasoning_format=none` and `reasoning_in_content=false`. These are inspection observations only, not evidence that a control engages or suppresses generated reasoning. Neither `reasoning_budget` nor request-level `reasoning_format` has been tested.

The runner's Glimmer route discovers that exact served model (`comparison/routes.py`); setup request overrides are merged by `comparison/runtime.py` and passed into `AIAgent`. The six requested live calls and alternate-control check remain unperformed, so no claim that llama.cpp can or cannot toggle thinking is warranted.
