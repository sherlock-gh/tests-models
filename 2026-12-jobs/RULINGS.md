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
