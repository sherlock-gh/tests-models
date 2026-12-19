"""On Sherlock: round3-sonnet's milestones, with the weekly and 5-hour plan use each turn reported, and its tokens."""
import json, os
f = os.path.expanduser("~/workspaces/tests/tests-2026-11-models/results/round3-sonnet/a/runs.jsonl")
tot = {}
for l in open(f):
    m = json.loads(l)
    try:
        u = json.loads(m.get("usage") or "{}")
    except ValueError:
        u = {}
    toks = {k: v for k, v in (u.get("usage") or {}).items() if "token" in k and isinstance(v, (int, float))}
    for k, v in toks.items():
        tot[k] = tot.get(k, 0) + v
    wk, fv = (u.get("week") or {}).get("used"), (u.get("five") or {}).get("used")
    print(m.get("run"), m.get("milestone") or m.get("step"), m.get("result") or m.get("outcome"), "week", wk, "5h", fv, toks, "cost", u.get("cost_usd"), "s", m.get("seconds"))
print("total", tot)
