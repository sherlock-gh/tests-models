# Sponsor ruling: Glimmer tuning on llama.cpp (2026-12-19)

Job: Glimmer step 3, tune without freezing (launch c7850f9, results/glimmer-tuning-launch-20261219.md).

Pass condition met: suite green (272 passed), four-candidate manifest (low/medium/high/xhigh, model-card sampling, context 65536), runner launched and finished, setups.json unchanged.

Run record (artifacts tuning-glimmer-20261219/, trials.json, final-summary.json):
- 24/24 attempts pass (4 candidates x 4 search cells, 4 speed runs, 4 holdouts). No failures, so nothing to classify as model failure or test fault.
- Reasoning chars nonzero on every attempt (~0.8K–9.7K). Speed 18.6–19.0 tok/s, above the 15 tok/s floor.
- Selected: candidate 0, `reasoning_effort: low`, `reasoning_format: deepseek`, temperature 1.0, top_p 0.95, top_k 64, context 65536. Every candidate passed every tuning cell, so the choice comes from the shared selection rule's tie-break, not a score gap. Holdouts passed.

Ruling: accept the selected setup. Next: freeze it into results/setups.json and run the Glimmer smoke (one planning, one coding cell on the llama.cpp route).
