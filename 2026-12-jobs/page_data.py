"""Summarise a round's results.jsonl for the results page: one row per model and kind.

Usage: python3 2026-12-jobs/page_data.py ROUND OUT.json
Writes {rows, meta}; meta carries this script's own text so readers can check it.
"""
import json
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

ARTIFACTS = Path.home() / '.hermes/artifacts/2026-12-jobs/runs'
KINDS = ['debugging', 'review', 'analysis', 'research', 'writing']
NAMES = {'muse-glimmer-1.5': 'Glimmer', 'qwen4:35b-a3b-nvfp4': 'Qwen4',
         'mlx-community/Qwen3.8-27B-4bit': 'Qwen3.8-27B', 'qwen3.8-flash-next:125b-mlx': 'Flash-Next',
         'mlx-community/gemma-4-31b-it-4bit': 'Gemma-4-31B', 'inkling-2-mini': 'Inkling'}
PLANNED = {'debugging': 9, 'review': 9, 'analysis': 6, 'research': 3, 'writing': 6}  # jobs per model: items x 3 runs


def summarise(round_name):
    jobs = [json.loads(line) for line in (ARTIFACTS / round_name / 'results.jsonl').read_text().splitlines() if line.strip()]
    jobs = [j for j in jobs if 'kind' in j]
    rows = []
    for model, name in NAMES.items():
        for kind in KINDS:
            mine = [j for j in jobs if j['model'] == model and j['kind'] == kind]
            minutes = [sum(s.get('elapsed_seconds', 0) for s in j.get('stages', [])) / 60 for j in mine]
            failed = sum(1 for j in mine if j.get('error'))
            if kind == 'debugging':
                result = f"{sum(1 for j in mine if (j.get('grade') or {}).get('passed'))} of {len(mine)} fixed"
            elif kind == 'review':
                result = f"{sum(1 for j in mine if (j.get('fix') or {}).get('passed'))} of {len(mine)} fixed after review; findings await blind judging"
            elif kind == 'analysis':
                scores = [j['grade']['score'] for j in mine if j.get('grade')]
                result = f"median {statistics.median(scores):g} of 10 correct" if scores else ''
            else:
                result = f"{sum(1 for j in mine if j.get('packet_id'))} answers to judge blind"
            rows.append({'key': f'{name} {kind}', 'model': name, 'kind': kind, 'done': len(mine), 'planned': PLANNED[kind],
                         'failed': failed, 'result': result if mine else 'not run yet',
                         'median_min': round(statistics.median(minutes), 1) if minutes else None})
    return rows, len(jobs)


def main():
    round_name, out = sys.argv[1], Path(sys.argv[2])
    rows, done = summarise(round_name)
    meta = [{'label': 'page_data.py', 'value': Path(__file__).read_text(), 'type': 'code', 'lang': 'python'},
            {'label': 'Input', 'value': f'{round_name}/results.jsonl, {done} of 252 jobs'},
            {'label': 'Built', 'value': datetime.now(timezone.utc).isoformat(timespec='seconds')}]
    out.write_text(json.dumps({'rows': rows, 'meta': meta, 'done': done, 'planned': 252}))


if __name__ == '__main__':
    main()
