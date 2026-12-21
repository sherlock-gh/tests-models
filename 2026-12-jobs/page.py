"""Results page for test 04 (work jobs): docs/2026-12-jobs/index.html, from the round's results.jsonl.

Usage: python3 2026-12-jobs/page.py [ROUND]   (default round1). Shows the whole round's structure from the
start; each job's square fills in as its result arrives. Styling follows test 03's page.
"""
import datetime as dt
import html
import json
import re
import statistics
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SITE = REPO / 'docs' / '2026-12-jobs'
ARTIFACTS = Path.home() / '.hermes/artifacts/2026-12-jobs'
RUNS = 3
MODELS = [('Glimmer', 'muse-glimmer-1.5'), ('Qwen4', 'qwen4:35b-a3b-nvfp4'),
          ('Qwen3.8-27B', 'mlx-community/Qwen3.8-27B-4bit'), ('Qwen3.8-Flash-Next', 'qwen3.8-flash-next:125b-mlx'),
          ('gemma-4-31b', 'mlx-community/gemma-4-31b-it-4bit'), ('inkling-2-mini', 'inkling-2-mini')]
KINDS = [('debugging', 'Debugging', ['to_base', 'find_in_sorted', 'max_sublist_sum']),
         ('review', 'Review', ['gcd', 'powerset', 'levenshtein']),
         ('analysis', 'Analysis', ['will', 'trust']),
         ('research', 'Research', ['property']),
         ('writing', 'Writing', ['will', 'trust'])]
STEPS = ['design', 'build and checks', 'practice round', 'round 1', 'blind judging', 'findings']

STYLE = """:root{--bg:#fff;--fg:#1d1d1f;--mut:#6e6e73;--line:#d2d2d7;--ok:#dff3e4;--bad:#fbe2e2;--warn:#fdf0d5;--run:#dde9fb;--na:#f2f2f4}
@media(prefers-color-scheme:dark){:root{--bg:#161618;--fg:#f2f2f4;--mut:#a1a1a6;--line:#3a3a3c;--ok:#1f3a27;--bad:#4a2323;--warn:#4a3b1c;--run:#1d3050;--na:#242426}}
body{background:var(--bg);color:var(--fg);font:14px/1.4 system-ui,sans-serif;margin:16px}
h1{font-size:22px;margin:0 0 4px}h2{font-size:1.1em;margin:18px 0 6px}.facts{color:var(--mut);margin:0 0 12px;max-width:60em}
.status{border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin:0 0 14px;max-width:60em}
.status div{margin:2px 0}.steps{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 16px}
.steps span{border:1px solid var(--line);border-radius:12px;padding:2px 10px}
.steps .done{background:var(--ok)}.steps .running{background:var(--run)}
.wrap{overflow-x:auto}table{border-collapse:collapse}#results{min-width:900px}
th,td{border:1px solid var(--line);padding:5px 7px;vertical-align:top;text-align:left}
th{background:var(--na);font-weight:600}td{min-width:70px}
.name b{display:block}.note{color:var(--mut);font-size:12px}
.ok{background:var(--ok)}.bad{background:var(--bad)}.warn{background:var(--warn)}.run{background:var(--run)}.na{background:var(--na);color:var(--mut)}
.sq{display:inline-block;width:11px;height:11px;margin:1px;border-radius:2px;background:var(--line);vertical-align:middle}
.sq.ok{background:#34a853}.sq.bad{background:#d93025}.sq.warn{background:#f29900}.sq.judge{background:#8e6cd8}
.gr{white-space:nowrap;line-height:1.2;font-size:12px}.gr span.r{color:var(--mut);display:inline-block;width:1.6em}
tr.active td.name{box-shadow:inset 4px 0 #1a73e8}details.model{margin:6px 0}details.model>summary{cursor:pointer;font-weight:600}
"""


def e(text):
    return html.escape(str(text), quote=True)


def load(round_name):
    path = ARTIFACTS / 'runs' / round_name / 'results.jsonl'
    if not path.exists():
        return []
    return [j for j in (json.loads(l) for l in path.read_text().splitlines() if l.strip()) if 'kind' in j]


def run_of(job):
    m = re.search(r'-r(\d+)-', job['job'])
    return int(m.group(1)) if m else 1


def minutes(job):
    return sum(s.get('elapsed_seconds', 0) for s in job.get('stages', [])) / 60


def state(job):
    """Square class and a short text for one job."""
    if job.get('error'):
        return 'warn', f"not finished: {job['error']}"
    kind, g = job['kind'], job.get('grade') or {}
    if kind == 'debugging':
        return ('ok', 'fixed') if g.get('passed') else ('bad', 'not fixed')
    if kind == 'review':
        fixed = (job.get('fix') or {}).get('passed')
        return ('ok' if fixed else 'bad'), ('fixed' if fixed else 'not fixed') + '; findings to judge blind'
    if kind == 'analysis':
        score, total = g.get('score', 0), g.get('total', 10)
        return ('ok' if score == total else 'warn' if score else 'bad'), f'{score} of {total} correct'
    return 'judge', 'to judge blind'


def score(kind, jobs):
    """A run's script-made score, or None where it waits on blind judging."""
    if kind == 'debugging':
        return sum(bool((j.get('grade') or {}).get('passed')) for j in jobs)
    if kind == 'review':
        return sum(bool((j.get('fix') or {}).get('passed')) for j in jobs)
    if kind == 'analysis':
        return sum((j.get('grade') or {}).get('score', 0) for j in jobs)
    return None


def cell(kind, items, jobs):
    planned = len(items) * RUNS
    lines, scores = [], []
    for r in range(1, RUNS + 1):
        sq = []
        for item in items:
            done = [j for j in jobs if run_of(j) == r and j.get('item') == item]
            if done:
                css, text = state(done[-1])
                sq.append(f"<i class='sq {css}' title='{e(item)}, run {r}: {e(text)}, {minutes(done[-1]):.1f} min'></i>")
            else:
                sq.append(f"<i class=sq title='{e(item)}, run {r}: waiting'></i>")
        mine = [j for j in jobs if run_of(j) == r]
        s = score(kind, mine) if len(mine) == len(items) else None
        if s is not None:
            scores.append(s)
        lines.append(f"<div class=gr><span class=r>{r}</span>{''.join(sq)}"
                     + (f" {s}" if s is not None else '') + '</div>')
    if not jobs:
        css, head = 'na', 'waiting'
    elif len(jobs) < planned:
        css, head = 'run', f'{len(jobs)} of {planned} jobs'
    else:
        css, head = 'ok', 'done'
    note = []
    if jobs:
        note.append(f'median {statistics.median(minutes(j) for j in jobs):.1f} min')
        failed = sum(bool(j.get('error')) for j in jobs)
        if failed:
            note.append(f'{failed} not finished')
    if len(scores) > 1:
        note.append(f'spread {max(scores) - min(scores)}')
    return f"<td class={css}><b>{e(head)}</b>{''.join(lines)}<div class=note>{e(' · '.join(note))}</div></td>"


def render(round_name):
    jobs = load(round_name)
    log = ARTIFACTS / f'{round_name}.log'
    finished = log.exists() and 'runner exit' in log.read_text()
    planned = sum(len(items) for _, _, items in KINDS) * RUNS * len(MODELS)
    names = {mid: short for short, mid in MODELS}
    current = jobs[-1]['model'] if jobs and not finished else None
    last = jobs[-1] if jobs else None
    now = dt.datetime.now().astimezone()
    step_state = {s: 'done' for s in STEPS[:3]}
    step_state['round 1'] = 'done' if finished else 'running'
    steps = ''.join(f"<span class='{step_state.get(s, '')}'>{'✓ ' if step_state.get(s) == 'done' else ''}{e(s)}</span>"
                    for s in STEPS)
    status = [f"<div><b>Running now:</b> {e(names.get(current, current)) + ', round 1' if current else 'round 1 finished' if finished else 'not started'}</div>",
              f"<div><b>Done:</b> {len(jobs)} of {planned} jobs</div>"]
    if last:
        status.append(f"<div><b>Last finished:</b> {e(names.get(last['model'], last['model']))} · {e(last['kind'])} "
                      f"{e(last.get('item', ''))}, run {run_of(last)} ({minutes(last):.1f} min)</div>")
    status.append('<div><b>Next:</b> ' + ('blind judging of review findings, research and writing' if finished
                                            else 'the remaining models, in the order below; then blind judging') + '</div>')
    head = ('<tr><th>Model</th>' + ''.join(f'<th>{e(label)}<div class=note>{len(items)} item'
                                           f"{'s' if len(items) > 1 else ''} × {RUNS} runs</div></th>"
                                           for _, label, items in KINDS) + '<th>Time so far</th></tr>')
    rows = []
    for short, mid in MODELS:
        mine = [j for j in jobs if j['model'] == mid]
        tds = ''.join(cell(kind, items, [j for j in mine if j['kind'] == kind]) for kind, _, items in KINDS)
        total = sum(minutes(j) for j in mine)
        rows.append(f"<tr class='{'active' if mid == current else ''}'><td class=name><b>{e(short)}</b>"
                    f"<div class=note>{e(mid)} · as served</div></td>{tds}"
                    f"<td>{f'{total / 60:.1f} h' if mine else '—'}<div class=note>{len(mine)} jobs</div></td></tr>")
    details = []
    for short, mid in MODELS:
        mine = [j for j in jobs if j['model'] == mid]
        if not mine:
            continue
        trs = ''.join(f"<tr><td>{e(j['kind'])}</td><td>{e(j.get('item', ''))}</td><td>{run_of(j)}</td>"
                      f"<td>{e(state(j)[1])}</td><td>{minutes(j):.1f}</td>"
                      f"<td>{sum((s.get('tokens') or {}).get('output', 0) for s in j.get('stages', []))}</td></tr>"
                      for j in mine)
        details.append(f"<details class=model><summary>{e(short)}</summary><div class=wrap><table><tr><th>Job</th>"
                       f"<th>Item</th><th>Run</th><th>Result</th><th>Minutes</th><th>Output tokens</th></tr>{trs}</table></div></details>")
    out = [f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
           f"<title>Work jobs</title><style>{STYLE}</style><body>",
           '<h1>Work jobs</h1>',
           f"<p class=facts>Updated {now:%a %d %b %H:%M %Z}. Reload to refresh. Test 04: six local models on Adlerbot "
           'through Hermes, each served alone and as served (no tuning in round 1). <a href="../">All tests</a></p>',
           '<div class=status>' + ''.join(status) + '</div>', f'<div class=steps>{steps}</div>',
           '<p class=facts>One square per job: a row per run, a square per item. '
           "<i class='sq ok'></i> passed &nbsp;<i class='sq bad'></i> failed &nbsp;<i class='sq warn'></i> partly right, or "
           "didn't finish &nbsp;<i class='sq judge'></i> done, judged blind at the end &nbsp;<i class=sq></i> waiting. "
           'The number after a run is its script-made score: bugs fixed (Debugging, Review) or questions right of 20 '
           '(Analysis). Review findings, Research and Writing are scored once judged blind. A gap between models '
           'counts only if larger than both models\' spread across the 3 runs. Hover a square for the item and time.</p>',
           f"<div class=wrap><table id=results><thead>{head}</thead><tbody>{''.join(rows)}</tbody></table></div>",
           '<h2>The tests</h2><div class=wrap><table><tr><th>Test</th><th>What the model does</th><th>Scored by</th></tr>'
           '<tr><td>Debugging</td><td>Fixes a published bug (QuixBugs): to_base, find_in_sorted, max_sublist_sum</td><td>Hidden tests: bugs fixed</td></tr>'
           '<tr><td>Review</td><td>Reviews code with a planted bug (gcd, powerset, levenshtein); a fixed Qwen4 coder fixes it from the review</td><td>Bugs named minus false findings (judged blind), plus bugs fixed (hidden tests)</td></tr>'
           '<tr><td>Analysis</td><td>Answers 10 questions each on a will and a trust</td><td>A script against exact answers</td></tr>'
           '<tr><td>Research</td><td>BC: a CCPC\'s rental property moved to a shareholder as a principal residence, with web search</td><td>Blind: issues covered from CRA and BC sources, minus wrong statements</td></tr>'
           '<tr><td>Writing</td><td>Will and trust profiles with the Azure writer and condenser prompts</td><td>Blind: the Azure reader\'s error hierarchy, weighted 3/2/1</td></tr></table></div>',
           '<h2>Jobs by model</h2>', *details]
    return '\n'.join(out)


def main():
    round_name = sys.argv[1] if len(sys.argv) > 1 else 'round1'
    SITE.mkdir(parents=True, exist_ok=True)
    tmp = SITE / 'index.html.tmp'
    tmp.write_text(render(round_name))
    tmp.replace(SITE / 'index.html')


if __name__ == '__main__':
    main()
