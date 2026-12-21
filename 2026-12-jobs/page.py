"""Results page for test 04 (work jobs): docs/2026-12-jobs/index.html, from the round's results.jsonl.

Usage: python3 2026-12-jobs/page.py [ROUND]   (default round1). Shows the whole round's structure from the
start; each job's square fills in as its result arrives. Gate and 03's columns come from 03's round data. Styling follows test 03's page.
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
         ('research', 'Research', ['property']),
         ('analysis', 'Analysis', ['will', 'trust']),
         ('writing', 'Writing', ['will', 'trust'])]
RUN_ORDER = ['debugging', 'review', 'research', 'analysis', 'writing']  # runner.py's order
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
.sq.ok{background:#34a853}.sq.bad{background:#d93025}.sq.warn{background:#f29900}.sq.judge{background:#8e6cd8}.sq.run{background:#1a73e8;outline:2px solid #1a73e8;outline-offset:1px}td.fam{min-width:186px}td.runcell{background:var(--run)}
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


T3 = REPO / '2026-12-comparison/results'
T3_PAGE = REPO / 'docs/2026-12-comparison/index.html'
T3_SUMMARY = T3 / 'round-summary-glimmer-20261219.md'
# Test 03's current scored cells for each model, as 03's page reports them: Qwen4, inkling and Flash-Next
# from the thinking-on reruns (the shim), Glimmer from its own round, the others from the scored round.
T3_FILES = {'muse-glimmer-1.5': ('round-data-glimmer-20261219.json', 'hf.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF:Q4_K_M', 'Glimmer'),
            'qwen4:35b-a3b-nvfp4': ('round-data-shim-reruns-20261216.json', 'qwen4:35b-a3b-nvfp4', 'Qwen4 (shim)'),
            'mlx-community/Qwen3.8-27B-4bit': ('round-data-scored-20261202T1858.json', 'mlx-community/Qwen3.8-27B-4bit', 'Qwen3.8-27B'),
            'qwen3.8-flash-next:125b-mlx': ('round-data-shim-reruns-20261216.json', 'qwen3.8-flash-next:125b-mlx', 'Qwen3.8-Flash-Next (shim)'),
            'mlx-community/gemma-4-31b-it-4bit': ('round-data-scored-20261202T1858.json', 'mlx-community/gemma-4-31b-it-4bit', 'gemma-4-31b'),
            'inkling-2-mini': ('round-data-shim-reruns-20261216.json', 'inkling-2-mini', 'inkling-2-mini (shim)')}


def t3_cells(mid):
    name, model, _ = T3_FILES[mid]
    cells = [c for c in json.loads((T3 / name).read_text())['cells'] if c['cell']['model'] == model]
    return {fam: [c for c in cells if c['cell']['family'] == fam] for fam in ('P', 'C')}


def t3_speed(mid):
    """tok/s from 03's round summary, for the same setup as the scores."""
    row = T3_FILES[mid][2]
    for line in T3_SUMMARY.read_text().splitlines():
        cols = [c.strip() for c in line.strip('|').split('|')]
        if cols and cols[0] == row and len(cols) > 4:
            try:
                return float(cols[4])
            except ValueError:
                return None
    return None


def t3_setup(short):
    """03's one-line setup for the model (context, thinking, temperature), as 03's page shows it."""
    page = T3_PAGE.read_text()
    m = re.search(r'data-model="' + re.escape(short) + r'">.*?<td class=name>.*?</b>(?:</button>)?<div class=note>(.*?)</div>', page, re.S)
    if not m:
        return ''
    text = html.unescape(m.group(1)).split('; llama.cpp')[0].split('; earlier')[0]
    return text.replace('temperature ', 'temp: ').replace('reasoning_effort=', 'reasoning: ')


def state(job):
    """Square class and a short text for one finished job, on 03's marks."""
    if job.get('error'):
        return 'bad', f"not finished: {job['error']}"
    kind, g = job['kind'], job.get('grade') or {}
    if kind == 'debugging':
        return ('ok', 'fixed') if g.get('passed') else ('bad', 'not fixed')
    if kind == 'review':
        fixed = (job.get('fix') or {}).get('passed')
        return ('ok' if fixed else 'bad'), ('fixed' if fixed else 'not fixed') + '; findings judged blind at the end'
    if kind == 'analysis':
        score, total = g.get('score', 0), g.get('total', 10)
        return ('ok' if score == total else 'bad'), f'{score} of {total} correct'
    return 'judge', 'done; judged blind at the end'


def per_pass(seconds, passes, count):
    """Mean time per passed job over all runs: mean time per job divided by the share passed."""
    if not count:
        return ''
    if not passes:
        return 'none passed'
    return f'{(statistics.mean(seconds) if seconds else 0) * count / passes / 60:.1f} min/test passed'


def grid_cell(rows, passes, total, planned, seconds, judged=False):
    sq = ''.join('<div class=gr>' + ''.join(f"<i class='sq {css}' title='{e(t)}'></i>" for css, t in row) + '</div>'
                 for row in rows)
    if judged:
        summary = f'{statistics.mean(seconds) / 60:.1f} min per job' if seconds else ''
    else:
        summary = per_pass(seconds, passes, total)
    running = any(css == 'run' for row in rows for css, _ in row)
    return f"<td class='fam{' runcell' if running else ''}'>{sq}{f'<div class=note>{e(summary)}</div>' if summary else ''}</td>"


def t3_cell(cells, label):
    grid = {(c['cell']['replicate'], c['cell']['level']): c for c in cells}
    rows = [[(('ok' if grid[(r, l)]['status'] == 'pass' else 'bad') if (r, l) in grid else '',
              f"level {l}, run {r}: {grid[(r, l)]['status'] if (r, l) in grid else 'not run'}")
             for l in range(1, 17)] for r in range(1, RUNS + 1)]
    passes = sum(c['status'] == 'pass' for c in cells)
    seconds = [c['seconds'] for c in cells if c.get('seconds') is not None]
    return grid_cell(rows, passes, len(cells), 16 * RUNS, seconds)


def job_cell(kind, items, jobs, running):
    rows = []
    for r in range(1, RUNS + 1):
        row = []
        for item in items:
            done = [j for j in jobs if run_of(j) == r and j.get('item') == item]
            if done:
                css, text = state(done[-1])
                row.append((css, f'{item}, run {r}: {text}, {minutes(done[-1]):.1f} min'))
            elif running == (kind, item, r):
                row.append(('run', f'{item}, run {r}: running now'))
            else:
                row.append(('', f'{item}, run {r}: waiting'))
        rows.append(row)
    passes = sum(state(j)[0] == 'ok' for j in jobs)
    seconds = [minutes(j) * 60 for j in jobs]
    return grid_cell(rows, passes, len(jobs), len(items) * RUNS, seconds, judged=kind in ('research', 'writing'))


def next_job(mid, jobs):
    """The job the runner is on: the first in its order (kind, item, run) without a result."""
    done = {(j['kind'], j.get('item'), run_of(j)) for j in jobs if j['model'] == mid}
    for kind in RUN_ORDER:
        items = dict((k, i) for k, _, i in KINDS)[kind]
        for item in items:
            for r in range(1, RUNS + 1):
                if (kind, item, r) not in done:
                    return kind, item, r
    return None


def render(round_name):
    jobs = load(round_name)
    log = ARTIFACTS / f'{round_name}.log'
    lines = [l for l in log.read_text().splitlines() if l.strip()] if log.exists() else []
    paused = bool(lines) and lines[-1].startswith('paused')
    finished = not paused and any(l.startswith('runner exit') for l in lines)
    planned = sum(len(items) for _, _, items in KINDS) * RUNS * len(MODELS)
    names = {mid: short for short, mid in MODELS}
    current = None
    if not finished and not paused and jobs:
        current = next((mid for _, mid in MODELS if next_job(mid, jobs) and
                        any(j['model'] == mid for j in jobs) and mid == jobs[-1]['model']), None)
        if current is None:  # the last model finished; the next in order has started
            later = [mid for _, mid in MODELS][[mid for _, mid in MODELS].index(jobs[-1]['model']) + 1:]
            current = later[0] if later else None
    running = next_job(current, jobs) if current else None
    last = jobs[-1] if jobs else None
    now = dt.datetime.now().astimezone()
    step_state = {s: 'done' for s in STEPS[:3]}
    step_state['round 1'] = 'done' if finished else '' if paused else 'running'
    steps = ''.join(f"<span class='{step_state.get(s, '')}'>{'✓ ' if step_state.get(s) == 'done' else ''}{e(s)}</span>"
                    for s in STEPS)
    status = [f"<div><b>Running now:</b> " + (f"{e(names[current])} · {e(running[0])} {e(running[1])}, run {running[2]}"
                                              if running else 'paused by the owner; resumes where it stopped' if paused else 'round 1 finished' if finished else 'not started') + '</div>',
              f"<div><b>Done:</b> {len(jobs)} of {planned} jobs</div>"]
    if last:
        status.append(f"<div><b>Last finished:</b> {e(names.get(last['model'], last['model']))} · {e(last['kind'])} "
                      f"{e(last.get('item', ''))}, run {run_of(last)} ({minutes(last):.1f} min)</div>")
    status.append('<div><b>Next:</b> ' + ('blind judging of review findings, research and writing' if finished
                                            else 'the remaining models, in the order below; then blind judging') + '</div>')
    head = ('<tr><th rowspan=2>Model</th><th rowspan=2>Gate</th><th colspan=2>03 · scored round</th>'
            f'<th colspan={len(KINDS)}>04 · round 1</th></tr><tr><th>Planning</th><th>Coding</th>'
            + ''.join(f'<th>{e(label)}</th>' for _, label, _ in KINDS) + '</tr>')
    rows = []
    for short, mid in MODELS:
        mine = [j for j in jobs if j['model'] == mid]
        t3 = t3_cells(mid)
        speed = t3_speed(mid)
        tds = (f"<td class=ok><b>{speed:.1f} tok/s</b></td>" if speed else '<td class=na>—</td>')
        tds += t3_cell(t3['P'], 'planning') + t3_cell(t3['C'], 'coding')
        tds += ''.join(job_cell(kind, items, [j for j in mine if j['kind'] == kind], running if mid == current else None)
                       for kind, _, items in KINDS)
        rows.append(f"<tr class='{'active' if mid == current else ''}'><td class=name><b>{e(short)}</b>"
                    f"<div class=note>{e(t3_setup(short))}</div></td>{tds}</tr>")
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
           f"<p class=facts>Updated {now:%a %d %b %H:%M %Z}. Reload to refresh. The six local models in test 04, on Adlerbot "
           'through Hermes, each served alone and as served. <a href="../">All tests</a></p>',
           '<div class=status>' + ''.join(status) + '</div>', f'<div class=steps>{steps}</div>',
           '<p class=facts>Each cell: a row of squares per run, a square per level or item. '
           "<i class='sq ok'></i> passed &nbsp;<i class='sq bad'></i> failed &nbsp;<i class='sq judge'></i> done, judged blind "
           "at the end &nbsp;<i class='sq run'></i> running now &nbsp;<i class=sq></i> waiting. "
           'Min/test passed: time spent over all 3 runs divided by the tests passed. Gate: decode speed from 03. Under each model: its setup in 03 (context, thinking, temperature); in 04 each model runs as served. Review passes when the Qwen4 coder fixes the bug; '
           'Analysis passes when all 10 answers are right. Hover a square for its item and time.</p>',
           f"<div class=wrap><table id=results><thead>{head}</thead><tbody>{''.join(rows)}</tbody></table></div>",
           '<h2>The tests</h2><div class=wrap><table><tr><th>Test</th><th>What the model does</th><th>Scored by</th></tr>'
           '<tr><td>Planning, Coding (03)</td><td>A ladder of 16 levels each</td><td>A script: levels passed</td></tr>'
           '<tr><td>Debugging</td><td>Fixes a published bug (QuixBugs): to_base, find_in_sorted, max_sublist_sum</td><td>Hidden tests: bugs fixed</td></tr>'
           '<tr><td>Review</td><td>Reviews code with a planted bug (gcd, powerset, levenshtein); a fixed Qwen4 coder fixes it from the review</td><td>Bugs fixed (hidden tests); bugs named minus false findings, judged blind</td></tr>'
           '<tr><td>Research</td><td>BC: a CCPC\'s rental property moved to a shareholder as a principal residence, with web search</td><td>Blind: issues covered from CRA and BC sources, minus wrong statements</td></tr>'
           '<tr><td>Analysis</td><td>Answers 10 questions each on a will and a trust</td><td>A script against exact answers</td></tr>'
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
