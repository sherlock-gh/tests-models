# Owner decisions: results page groups, and adding Muse Glimmer 1.5 (2026-12-18)

## Results page

Each model's row can be collapsed. Rows are grouped:
1. **Passed:** 30 tok/s or faster, and 15 or fewer model failures in its scored cells.
2. **Failed:** under 30 tok/s, or more than 15 failures. On the current data that's Qwen3.8-27B (on speed), gemma, Laguna and KAT.
3. **Non-starters:** failed the entry gate (Devstral, Mistral-Small-4).
4. **Cloud:** Sonnet and Terra.

A model's superseded "thinking not engaged" rows sit inside its collapsed row. The groups come from the data, not from hand-placed lists, so a new model sorts itself into one.

## New subject: Muse Glimmer 1.5 30B

The owner wants it run through every step of round 3: entry gate, tuning, pilot, and a 3-run scored round, with the same seeds and checks, and its results on the page. Afterwards the owner may change the round 4 plan.

Source: `meta-models/Muse-Glimmer-1.5-30B-GGUF`, Q4_K. These are Meta's quantization-aware-trained 4-bit weights. There's no official 1.5 build for MLX or in Ollama's library yet. Meta's guide (GETTING_STARTED.md) names llama.cpp as the recommended engine, and native engine support "has not landed". Ollama imports GGUF files directly, and 1.5 keeps the 1.0 architecture that Ollama already runs. So it runs on Ollama, text only, without the DFlash drafter. If it doesn't load, that's a fault in the route, not a model failure, and the owner is asked.

Recommended sampling, from the guide: temperature 1.0, top_p 0.95, top_k 64. `reasoning_effort` low to xhigh, with xhigh the default. Thinking has to be engaged and checked through the Ollama shim, as it was for Qwen4.
