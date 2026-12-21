# Sponsor rulings

## 2026-12-21: material and keys

- **Bug items approved** as listed in `bugs/README.md`: scored debugging to_base, find_in_sorted, max_sublist_sum; scored review gcd, powerset, levenshtein; smoke, tuning and holdout items as listed. Each review item has one planted defect, confirmed by the sponsor against the upstream fix.
- **Keys frozen** (version `sponsor-1 2026-12-21`) outside git in `~/.hermes/artifacts/2026-12-jobs/sponsor/`, because the repository is public and subjects can search the web: `analysis-{will,trust}.json` (10 questions each), `research.json` (11 issues, CRA and BC sources), `writing-{will,trust}.json`, `review-<item>.json` for all six review items. Each was tested with a reference answer (full score) and a broken one (lower score) through the committed graders.
- **Writing rubric shape:** per material provision, a tier-1 error and a tier-2 locator error; tier-2 omissions only for documents the instrument depends on (the hierarchy's named omission); tier-3 for unreported source contradictions; ten numbered slots per tier 1 and 2 for further distinct errors, each quoted in the ruling. Weights 3/2/1 by tier.
- **Containment of subject code:** the checker runs submitted code under macOS `sandbox-exec` with no network, writes only to its scratch directory, and no read access to the sponsor directory or the repository checkout. Docker is not required.

## 2026-12-21: keys restored after a duplicate session

A second copy of the sponsor session overwrote five keys at 00:08–00:10 with untested versions (kept aside in `sponsor/peer-overwritten/`). The keys above were regenerated from their scripts (`sponsor/gen/`) and re-tested: analysis 10/10 reference and 0/10 broken for each document, research 11 and 2, writing 0 and −9 for each document. Review keys are now `sponsor-2 2026-12-21`: the defect locations of powerset, levenshtein and pascal (line 6) and quicksort (line 7) were wrong in `sponsor-1` and are corrected against `buggy.py`.

## 2026-12-21: simpler runner

Three builder sessions in a row failed to wire test 3's runner machinery (worker broker, journal, SDK worker) into the five jobs. Per the guardrails the design is now the question, so the runner is reduced to the minimum the brief's criteria need. It replaces the prototype; delete what it supersedes.

- **Trusted runner:** a plain Python program on Sherlock, started by the sponsor, never by a subject. It reads keys from `$JOBS_SPONSOR_DIR` (default `~/.local/share/2026-12-jobs-sponsor`; the keys are there and nowhere else).
- **Keys are not readable-proof, so access is detected:** a Hermes subject can read any file the `sherlock` user can (tested: neither Hermes's sandbox nor `sandbox-exec` around `hermes chat` covers its terminal tool). Subjects are never told where keys or the repository are. After every job the runner scans the session's tool calls in `~/.hermes/state.db` for the key directory and the repository checkout; any hit makes the job a test fault, discarded and rerun.
- **Tools per job:** research gets Hermes's web tools; every other job runs with `-t terminal,file` only, so published fixes cannot be looked up.
- **Per subject:** `inferctl switch` to the subject, then `inferctl verify`; check `/v1/models` names it before and after the subject's jobs.
- **Per job:** a fresh directory under `~/.hermes/artifacts/2026-12-jobs/runs/<round>/<job-id>/` holding only that job's inputs; run `hermes chat -q "<prompt>" -m <model> --provider adlerbot` with that directory as the working directory; keep stdout, the Hermes session id, elapsed time and the session's tokens from `~/.hermes/state.db`. The prompt names the one answer file to write.
- **Grading:** debugging and review fixes through `bugs/checker.py`; review findings through `grade_review` with the frozen key; analysis through `grading/grader.py`. Research and writing outputs are copied into `runs/<round>/packets/` under random ids, with the id→model map in a separate file the sponsor opens only after judging.
- **Writing:** the writer run, then a condenser run on its draft. **Review:** the reviewer run, then the coder run on Qwen4 with the original code and review.
- **Liveness:** a job with no new output or token growth for 10 minutes is ended and recorded as a stall for the sponsor to rule on. The same 300k completion-token backstop for every model.
- **Record:** one JSON line per job in `runs/<round>/results.jsonl` (job, model, setup, timings, tokens, grade or packet id, exit, evidence paths). The sponsor classifies failures.
- **Checks before use:** unit tests with a stub `hermes` on Sherlock; then one real job on the model Adlerbot already serves.

## 2026-12-21: practice round (smoke)

Every subject went through all five kinds of job on the real Hermes, tools and engine path. No subject's tool calls touched the keys or the repository.

- **Inkling never ran:** test fault. Ollama lists it as `inkling-2-mini:latest`, and the served-model check wanted the exact name. Fixed (an untagged name also matches `:latest`); its practice jobs are rerun on their own.
- **Flash-next review used up Hermes's 150 turns** re-checking the same code: model failure. Scored rounds use the same turn limit for every model.
- **Gemma wrote no writing draft:** test fault, not counted. It rightly refused, because the synthetic practice excerpt is not a will. Scored writing uses the real documents.
- **Review findings unresolved for every model:** as designed. The checker matches exact (location, claim) pairs, so a finding worded its own way waits for blind sponsor adjudication. In practice every reviewer named the planted line 4 defect, and every coder's fix passed.
- **Adlerbot can't be put back on the trio:** inferctl refuses the name `glimmer+qwen4+gemma`, because model names may not contain `+`; `inferctl reset` fails the same way. Only the owner or Claude on Watson can fix this on Adlerbot. Rounds still work, because each subject is served alone.

## 2026-12-21: no tuning in round 1

`inferctl engines` lists no settings for any engine, so there are no sampling, reasoning or context candidates to tune through the only control the brief allows. Every subject runs as served, and the Qwen4 coder as served. Tuning waits until an engine exposes settings.

## 2026-12-21: round 1 size and freeze

Practice minutes per job ranged from Qwen4 (≈0.2–1 min) to Qwen3.8 27B (5–35 min). Scaled to a scored run of 3 debugging, 3 review, 1 research, 2 analysis and 2 writing jobs, three repetitions project to about 17 hours for the five subjects timed, before Inkling and the longer real documents. The design's full counts fit in about two days, so they are approved unchanged: 3 repetitions of every scored item.

Frozen for round 1: items and keys as in the rulings above, subjects as served, Hermes's turn limit and the runner at this commit. Round 1 is the baseline, so it carries no change under test. Expected observation: each kind separates at least one pair of subjects by more than both their spreads; a kind that does not is reported as not separating.

## 2026-12-21: round 1 paused, then resumed

The owner needed Adlerbot, so round 1 was stopped after 81 jobs; the job in progress (Qwen3.8-27B, review levenshtein, run 1) was lost and runs again. The runner gained `--resume`, which skips jobs that already have a result in the round's `results.jsonl`, so a resumed round does the same jobs as an unbroken one. Nothing else changed.
