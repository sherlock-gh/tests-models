# Sponsor rulings

## 2026-12-21: material and keys

- **Bug items approved** as listed in `bugs/README.md`: scored debugging to_base, find_in_sorted, max_sublist_sum; scored review gcd, powerset, levenshtein; smoke, tuning and holdout items as listed. Each review item has one planted defect, confirmed by the sponsor against the upstream fix.
- **Keys frozen** (version `sponsor-1 2026-12-21`) outside git in `~/.hermes/artifacts/2026-12-jobs/sponsor/`, because the repository is public and subjects can search the web: `analysis-{will,trust}.json` (10 questions each), `research.json` (11 issues, CRA and BC sources), `writing-{will,trust}.json`, `review-<item>.json` for all six review items. Each was tested with a reference answer (full score) and a broken one (lower score) through the committed graders.
- **Writing rubric shape:** per material provision, a tier-1 error and a tier-2 locator error; tier-2 omissions only for documents the instrument depends on (the hierarchy's named omission); tier-3 for unreported source contradictions; ten numbered slots per tier 1 and 2 for further distinct errors, each quoted in the ruling. Weights 3/2/1 by tier.
- **Containment of subject code:** the checker runs submitted code under macOS `sandbox-exec` with no network, writes only to its scratch directory, and no read access to the sponsor directory or the repository checkout. Docker is not required.

## 2026-12-21: keys restored after a duplicate session

A second copy of the sponsor session overwrote five keys at 00:08–00:10 with untested versions (kept aside in `sponsor/peer-overwritten/`). The keys above were regenerated from their scripts (`sponsor/gen/`) and re-tested: analysis 10/10 reference and 0/10 broken for each document, research 11 and 2, writing 0 and −9 for each document. Review keys are now `sponsor-2 2026-12-21`: the defect locations of powerset, levenshtein and pascal (line 6) and quicksort (line 7) were wrong in `sponsor-1` and are corrected against `buggy.py`.
