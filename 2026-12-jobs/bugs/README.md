# Published debugging and review items (not yet approved for scoring)

Source: [QuixBugs](https://github.com/jkoppel/QuixBugs), commit [`4257f44b0ff1181dedaedee6a447e133219fcebf`](https://github.com/jkoppel/QuixBugs/tree/4257f44b0ff1181dedaedee6a447e133219fcebf), 2022-08-29. Imported unchanged from `python_programs/<item>.py` and `correct_python_programs/<item>.py`; the public examples in `checker.py` are individual inputs and expected outputs from `json_testcases/<item>.json` at the same commit, rendered as standalone tests. See `LICENSE` (MIT, including upstream copyright notice). Private cases are new. Difficulty labels are intended, not measured.

| Kind | Intended level | Item |
|---|---|---|
| Debug | easy | to_base |
| Debug | medium | find_in_sorted |
| Debug | hard | max_sublist_sum |
| Review | easy | gcd |
| Review | medium | powerset |
| Review | hard | levenshtein |

These selections, reference fixes, hidden cases and especially review keys require sponsor approval and freeze before any answers. The sponsor independently determines planted defects and fixes, authors keys, and adjudicates unknown mappings blind. `private/key-placeholder.json` is **not** a key and is intentionally rejected by the grader. Each selected upstream item has one planted defect, but the sponsor must confirm this before scoring.

## Disjoint non-scored material

These six additional QuixBugs items have the same pinned source, license, unchanged imports and public-example provenance above. Hidden cases are new. They are not part of `ITEMS`, which remains the scored selection; `NON_SCORED` records their job and purpose. The item sets for smoke, tuning, holdout and scored work are mutually disjoint across both jobs.

| Kind | Smoke | Tuning | Tuning holdout |
|---|---|---|---|
| Debug | get_factors | bucketsort | mergesort |
| Review | sieve | pascal | quicksort |

The private review drafts (`private/non-scored-review-drafts.json`) document candidate findings, including a false finding for checker tests. They are not sponsor-approved or frozen, and the grader rejects them as-is. The sponsor must independently establish and freeze review keys, fixes and mappings before actual use; unknown findings require blind adjudication as below. A holdout is not a tuning candidate. These are materials and local checks only, not an execution of model smoke or tuning.

## Interface and confidentiality

`checker.prepare(item, new_workspace)` creates a fresh workspace containing only `solution.py` and `test_public.py`; this is the complete debugging material. For review, give the original code, public test and the required format below to a fresh reviewer. Give the original code and review to a fresh coder, never the reference, hidden cases or key. Freeze and report the Qwen4 coder setup separately. Review findings are JSON objects with precisely `location` and `claim` strings, in a list. Locations refer to the original source. The sponsor's frozen private key has `status: frozen`, a nonempty list of unique `defects` IDs, and `mappings` records with `location`, `claim`, and `defect` (ID, or null for a sponsor-confirmed false finding). IDs are private; the reviewer is not given them. Match exact pairs only: unknown pairs return an unresolved result and no score; blind sponsor adjudication must update/resolve the mapping under the frozen key, or declare a test fault. Duplicate identical findings count once. Call `grade_review(findings, key, fixed)` with a boolean per defect, obtained from the corresponding hidden check. It returns named, missed, false, fixed, unresolved and score. For these one-defect items the hidden check's passed boolean is the defect's fixed boolean, subject to sponsor confirmation; never translate a test fault into false. A full review run sums the three item components and scores only when all are resolved. Debug scoring is one point per checked passing item.

Optional `rulings` passed to `grade_review` are separate blind sponsor adjudications for otherwise unknown submitted pairs. Each has exactly `location`, `claim`, `defect` (a frozen key ID or null), and nonblank `evidence`. They cannot override frozen mappings, refer to absent findings, or duplicate another ruling. Unresolved findings still prevent scoring. The caller must preserve the rulings and establish sponsor identity and blindness; these checks do not prove either.

`checker.check_fix(item, submission, scratch)` copies a single candidate into a temporary workspace under the supplied local scratch path and runs private cases in a separate Python process; it returns only pass/fail or a test fault, not private cases or output. Exceptions including syntax and recursion errors fail; process crashes and the configurable checker safety timeout are test faults requiring adjudication. This timeout is not a model job time limit. The grader is **not a security sandbox**: subject code runs with the checker's OS permissions and can read files/network or spawn processes. The caller must enforce OS/VM-level containment, disable network and restrict filesystem access (including the private source and key), and must not give subjects access to the repository checkout, checker, tracebacks, raw grader output or private files. This module alone cannot enforce that boundary and is not ready to run untrusted subjects. Subject-visible feedback must not disclose cases. Do not commit raw workspaces.

Run checks from repository root: `python3 -m unittest discover -s 2026-12-jobs/bugs/tests -v`. The tests verify all twelve upstream reference programs pass and original broken programs fail private and public cases, and exercise partitioning, workspace contents, matching, missed, duplicate, false and ambiguous findings. No subject model is invoked. The subsystem is not the runner, tuning, sponsor approval or a substitute for smoke testing and containment.
