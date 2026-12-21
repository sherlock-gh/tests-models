#!/usr/bin/env python3
"""Offline synthetic job-path exercise. This is NOT a subject runner or a scored run.

No model, network, real documents, sponsor keys, or subject code are invoked.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import secrets
import time

HERE = Path(__file__).resolve().parent
ARTIFACTS = Path.home() / '.hermes/artifacts/2026-12-jobs'


def load_checker():
    spec = importlib.util.spec_from_file_location('jobs_checker', HERE / 'bugs/checker.py')
    if spec is None or spec.loader is None:
        raise RuntimeError('checker module unavailable')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2) + '\n')


def run():
    # Fixed root and random fresh directory: no caller-controlled output path can
    # accidentally overwrite the frozen sponsor keys or deposit raw data in git.
    ARTIFACTS.mkdir(parents=True, exist_ok=True, mode=0o700)
    if ARTIFACTS.is_symlink() or not ARTIFACTS.is_dir():
        raise RuntimeError('unsafe artifact root')
    root = ARTIFACTS / ('offline-stub-' + secrets.token_hex(12))
    root.mkdir(mode=0o700)
    packets = root / 'blind-packets'
    packets.mkdir(mode=0o700)
    checker = load_checker()
    fixture = json.loads((HERE / 'grading/synthetic/smoke.json').read_text())
    mapping, summary = {}, []

    def stage(kind, name, inputs, prompt, output):
        directory = root / kind / name
        directory.mkdir(parents=True, mode=0o700)
        workspace = directory / 'workspace'
        workspace.mkdir(mode=0o700)
        for filename, contents in inputs.items():
            (workspace / filename).write_text(contents)
        (directory / 'prompt.txt').write_text(prompt + '\n')
        started = time.monotonic()
        # The stub returns fixed strings; it cannot execute code or call tools.
        (directory / 'output.txt').write_text(output)
        write_json(directory / 'result.json', {'status': 'stub_completed',
                   'elapsed_seconds': time.monotonic() - started, 'backend': 'offline_stub',
                   'classification': 'not_classified', 'score': None})
        return output

    def public_bug(item):
        # prepare creates a fresh temporary public-only directory under the run.
        target = root / ('public-' + item)
        checker.prepare(item, target)
        return {p.name: p.read_text() for p in sorted(target.iterdir())}

    def packet(kind, payload):
        token = secrets.token_hex(16)
        write_json(packets / (token + '.json'), {'packet_id': token, 'kind': kind, **payload})
        mapping[token] = {'kind': kind, 'backend': 'offline_stub', 'run': str(root)}

    debug = public_bug('get_factors')
    stage('debugging', 'worker', debug, 'Fix solution.py using the public test; submit the complete file.',
          debug['solution.py'])
    # No code execution, including checker sandbox: stub outputs are deliberately ungraded.
    summary.append('debugging')
    review = public_bug('sieve')
    findings = stage('review', 'reviewer', review,
                     'Review the code. Return a JSON list of objects with location and claim strings.', '[]\n')
    stage('review', 'coder', {**review, 'review.json': findings},
          'Apply the review to the original solution.py; submit the complete file.', review['solution.py'])
    packet('review', {'original': review['solution.py'], 'findings': json.loads(findings)})
    summary.append('review')
    stage('analysis', 'worker', {'source.txt': fixture['excerpt'],
          'questions.json': json.dumps([{'id': q['id'], 'question': q['question']}
                                        for q in fixture['analysis_key']['questions']], indent=2)},
          'Answer the questions as JSON: {"answers": {"id": "exact answer"}}.', '{"answers": {}}\n')
    summary.append('analysis')
    answer = stage('research', 'worker', {'source.txt': fixture['research_source']},
                   fixture['research_question'], 'Stub: no research performed.\n')
    packet('research', {'question': fixture['research_question'], 'answer': answer,
                        'source': fixture['research_source']})
    summary.append('research')
    draft = stage('writing', 'writer', {'source.txt': fixture['excerpt']},
                  'Draft a concise profile of the fictional source.', 'Stub draft.\n')
    profile = stage('writing', 'condenser', {'draft.txt': draft},
                    'Condense the draft without adding facts.', 'Stub profile.\n')
    packet('writing', {'source': fixture['excerpt'], 'profile': profile})
    summary.append('writing')
    write_json(root / 'identity-map-private.json', mapping)
    write_json(root / 'summary.json', {'mode': 'offline_stub_only', 'kinds': summary,
               'outcome': 'not_classified', 'scores': None, 'sponsor_judgment': False,
               'notice': 'Synthetic wiring exercise only; not Hermes smoke or scoring.'})
    return root


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--dry-run', action='store_true', help='run offline stub only')
    mode.add_argument('--real-run', action='store_true', help='report real-execution blockers')
    args = parser.parse_args()
    if args.real_run:
        from subject_runtime import Blocked, run_real
        try:
            run_real()
        except Blocked as exc:
            parser.exit(2, str(exc) + '\n')
    else:
        print(run())


if __name__ == '__main__':
    main()
