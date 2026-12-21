# Brief: which local model for which job

From the sponsor to Hermes. The owner approves this brief by telling the sponsor to push it.

## Goal

For each kind of job the owner's local agent system will do, find which local model does it best, so Hermes can send each job to the right model. The result is a ranking per kind of job that holds beyond run-to-run noise. Rankings are relative: models are compared with each other, not against an absolute standard.

## Who does what

- **Owner:** sets the goal, approves this brief, reads the results.
- **Hermes:** designs, builds and runs the test, building with GPT Terra (`gpt-6.1-terra` on the openai-codex provider), which is not a subject.
- **Sponsor (Claude on Sherlock):** reviews the design against the criteria below before any scored run, reads every failure and rules model or test, builds the answer keys and checklists before any model's answer is seen, judges the open-ended jobs blind, and writes the findings. It does not build or run the test.

## Subjects

The models that passed test 3, and inkling-2-mini, each at its own best setup for each kind of job (criterion 5):

| Model | Engine |
|---|---|
| muse-glimmer-1.5 | llama.cpp |
| qwen4:35b-a3b-nvfp4 | Ollama |
| mlx-community/Qwen3.8-27B-4bit | MLX |
| qwen3.8-flash-next:125b-mlx | Ollama |
| mlx-community/gemma-4-31b-it-4bit | MLX |
| inkling-2-mini | Ollama |

Models are switched only through inferctl. Each model runs alone on Adlerbot while it is tested.

## Kinds of job

1. **Debugging.** Programs with known bugs, from a published bug set (for example QuixBugs, BugsInPy). The model gets the failing program and its failing test. Graded by script: the hidden tests pass.
2. **Review loop.** Code with planted bugs from the same kind of set, different items. One model writes a review; the coder applies it. Graded by script: how many planted bugs the review names, how many it misses, how many of its findings are false alarms, and how many planted bugs are fixed after the loop. The test reports each subject as reviewer, with the coder fixed, and the Glimmer-reviews-Qwen4 pairing in use today.
3. **Research.** One question: the most tax-efficient way to transfer a rental property owned by a British Columbia CCPC to a shareholder, who will live in it as a principal residence. Before any run, the sponsor writes a checklist of the issues a sound answer covers, from CRA and BC government sources. Models search the web with Hermes's web tools, as for any research job. Judged blind against the checklist, counting issues covered and statements that are wrong.
4. **Document analysis.** The two documents in `2026-12-comparison/2026-documents/inputs/` (a will and a trust). Factual questions whose answers are stated in the document: names, offices, ages, conditions, clause numbers. The sponsor writes the answer key from the source and checks it against the Azure profile. Graded by script.
5. **Document writing.** The same two documents, profiled with the Azure application's own instructions (`.instructions/`): the subject is the writer and the condenser, given the brief, the type's Profile Definition, the exemplar and the source, as Azure does. Each profile is read against the source with the Azure reader's instruction and error hierarchy, by the sponsor, blind to which model wrote it, counting tier 1–3 errors and the omissions the hierarchy names. The Azure profile is read the same way and shown as the control; it is not ranked.

Every job runs through Hermes, so agent work (tool use, delegation, recovery) is measured in all of them, not as a separate job.

## Criteria

The sponsor checks the design against each before any scored run.

1. **It separates the models.** Jobs come in levels of difficulty where the material allows. A job every subject passes or every subject fails is replaced.
2. **Jobs are independent.** Each starts from a fixed, known state.
3. **Grading is fixed before the runs.** A script grades wherever there is a known answer. Where there is none (research, writing), the sponsor judges blind against a checklist or rubric written before any answer is seen.
4. **The checks are tested before the models are.** Each script passes a reference answer and fails a broken one. Every subject goes through the real path once before scoring.
5. **Each model runs at its own best setup**, chosen on tuning items that are not scored, and recorded per model.
6. **Every run is classified** as pass, model failure or test fault, with its evidence kept. Test faults are fixed and rerun; they never count against a model.
7. **Three runs per job per model.** A gap counts only if it is larger than each model's own spread.
8. **Results are per kind of job.** If the kinds rank the models differently, the results say so rather than forcing one ranking.
9. **Nothing stops or waits silently.** Stalls are detected by lack of progress. One model's failure never halts the round. The owner is told when a round ends or stops.
10. **One change per round**, with what the round must show stated before it runs.

## Ranking

Models are ranked on score for each kind of job; time breaks ties and is shown as minutes per passed job. No fixed clock ends a run; a token backstop, the same for every model, stops runaways.

## Deliverables

- The test in this folder: jobs, keys, checklists, checks and runner.
- A results page per round: each model and kind of job, with spread, minutes per passed job and setup used.
- A short findings note: which model for which job, and where that does not hold.

## Constraints

- Test material is published bug sets, the owner's anonymized development documents, and synthetic material. No real clients or people.
- Results go in git; workspaces and raw run data stay in `~/.hermes/artifacts/2026-12-jobs/`.
- Reuse test 3's runner, model switching and run classification where they fit.
- Adlerbot only serves models. Nothing is installed or stored there for the test.
