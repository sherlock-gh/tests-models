"""Per-model results of tests 1 and 2 for the results page, from their final rounds' script-made tables.

Usage: python3 2026-12-jobs/page_history.py OUT.json
Writes {rows, meta}: one row per model, columns t1 (2026-10-config round 4) and t2 (2026-11-models round 4).
Tests 3 and 4 come to the page from their own datasets.
"""
import csv
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NAMES = {'q27-4': 'Qwen3.8-27B', 'q27-8': 'Qwen3.8-27B 8-bit', 'gemma31': 'Gemma 4 31B', 'q122': 'Qwen3.5-122B',
         'flash': 'Flash-Next', 'coder-next': 'Qwen3-Coder-Next', 'laguna-s': 'Laguna S',
         'coder30b': 'Qwen3-Coder 30B', 'devstral': 'Devstral Small 2', 'sonnet': 'Sonnet', 'terra': 'Terra'}


def table(path):
    return list(csv.DictReader(open(path), delimiter='\t'))


def gate(row):
    return f"gate {'passed' if row['through'] == 'yes' else 'failed'} ({row['tok_s']} tok/s)"


def test1():
    base = REPO / '2026-10-config/results/round4/a'
    out = {}
    for g in table(base / 'test0.tsv'):
        builds = [b for b in table(base / 'test2.tsv') if b['config'] == g['name']]
        done = sum(1 for b in builds if b['result'] != 'failed')
        stops = ', '.join(b['stopped at'] for b in builds if b['result'] == 'failed')
        out[NAMES[g['name']]] = f"{gate(g)}; Python builds finished {done} of {len(builds)} (stopped at {stops})"
    return out


def test2():
    base = REPO / '2026-11-models/results'
    plans = table(base / 'round4/a/test1.tsv') + table(base / 'round4-sonnet/a/test1.tsv') + table(base / 'round4-terra/a/test1.tsv')
    grades = [r for r in csv.DictReader((l for l in open(REPO / '2026-11-models/grades/test1.tsv') if not l.startswith('#')),
                                        delimiter='\t') if r['round'].startswith('round4')]
    gates = {g['name']: g for g in table(base / 'round4/a/test0.tsv')}
    out = {}
    for key, name in NAMES.items():
        mine = [p for p in plans if p['config'] == key]
        if key not in gates and not mine:
            continue
        parts = [gate(gates[key])] if key in gates else []
        if mine:
            fit = [g for g in grades if g['config'] == key and g['fit'] == 'yes']
            best = min((int(g['rank']) for g in grades if g['config'] == key), default=None)
            parts.append(f"plans finished {sum(p['result'] == 'complete' for p in mine)} of {len(mine)}, "
                         f"fit {len(fit)}" + (f", best rank {best} of 24" if best else ''))
        out[name] = '; '.join(parts)
    return out


def main():
    import sys
    t1, t2 = test1(), test2()
    rows = [{'model': m, 't1': t1.get(m), 't2': t2.get(m)} for m in dict.fromkeys(list(t1) + list(t2))]
    meta = [{'label': 'page_history.py', 'value': Path(__file__).read_text(), 'type': 'code', 'lang': 'python'},
            {'label': 'Input', 'value': '2026-10-config/results/round4/a/*.tsv; 2026-11-models/results/round4*/a/*.tsv, grades/test1.tsv'}]
    Path(sys.argv[1]).write_text(json.dumps({'rows': rows, 'meta': meta}))
    for r in rows:
        print(r)


if __name__ == '__main__':
    main()
