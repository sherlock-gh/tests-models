"""Private checker. Never copy this module, keys, or private/ to subject workspaces."""
import json
import importlib.util
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
ITEMS = {
    'to_base': ('debug', 'easy', [[31, 16], '1F']),
    'find_in_sorted': ('debug', 'medium', [[[24, 26, 28, 50, 59], 101], -1]),
    'max_sublist_sum': ('debug', 'hard', [[[4, -5, 2, 1, -1, 3]], 5]),
    'gcd': ('review', 'easy', [[13, 13], 13]),
    'powerset': ('review', 'medium', [[['a']], [[], ['a']]]),
    'levenshtein': ('review', 'hard', [['kitten', 'sitting'], 3]),
}

# Non-scored purposes are explicit and separate from the scored selection.
NON_SCORED = {
    'get_factors': ('debug', 'smoke', [[101], [101]]),
    'bucketsort': ('debug', 'tuning', [[[3, 2, 4, 2, 3, 5], 6], [2, 2, 3, 3, 4, 5]]),
    'mergesort': ('debug', 'holdout', [[[5, 4, 3, 2, 1]], [1, 2, 3, 4, 5]]),
    'sieve': ('review', 'smoke', [[2], [2]]),
    'pascal': ('review', 'tuning', [[2], [[1], [1, 1]]]),
    'quicksort': ('review', 'holdout', [[[3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8, 9, 7, 9, 3]], [1, 1, 2, 3, 3, 3, 4, 5, 5, 5, 6, 7, 8, 9, 9, 9]]),
}


def _public_case(item):
    if item in ITEMS:
        return ITEMS[item][2]
    if item in NON_SCORED:
        return NON_SCORED[item][2]
    raise ValueError('unknown item')


def prepare(item, destination):
    """Create only public inputs in a new, empty subject workspace."""
    args, expected = _public_case(item)
    dest = Path(destination)
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(ROOT / 'items' / item / 'buggy.py', dest / 'solution.py')
    (dest / 'test_public.py').write_text(
        'from solution import ' + item + '\n\n'
        + 'def test_public():\n    assert ' + item + '(*' + repr(args) + ') == ' + repr(expected) + '\n'
    )
    return dest


def check_fix(item, submission, scratch, timeout=10):
    """Run each private input in a fresh sandbox; return status only."""
    _public_case(item)
    fault = {'status': 'test_fault', 'passed': None}
    isolation_path = ROOT.parent.parent / '2026-12-comparison' / 'comparison' / 'isolation.py'
    try:
        spec = importlib.util.spec_from_file_location('_jobs_isolation', isolation_path)
        isolation = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(isolation)
        spec = importlib.util.spec_from_file_location('_jobs_cases', ROOT / 'private' / 'run_cases.py')
        cases = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cases)
        scratch = Path(scratch).resolve()
        scratch.mkdir(parents=True, exist_ok=True)
        deadline = time.monotonic() + timeout
        with tempfile.TemporaryDirectory(prefix='jobs-check-', dir=scratch) as tmp:
            tmp = Path(tmp)
            start = tmp / 'start'
            start.mkdir()
            shutil.copyfile(submission, start / 'ledger.py')
            for args, expected in cases.CASES[item]:
                workspace = isolation.Workspace(tmp / 'workspaces', start, ['ledger.py'])
                # This public worker contains no expected values or other cases. The
                # controller compares results; subject stdout is never trusted as code.
                script = """import importlib.util, json, sys
args = json.load(sys.stdin)
try:
 spec = importlib.util.spec_from_file_location('solution', 'ledger.py')
 module = importlib.util.module_from_spec(spec)
 spec.loader.exec_module(module)
 result = getattr(module, sys.argv[1])(*args)
 print(json.dumps(result, allow_nan=False))
except Exception:
 sys.exit(1)
"""
                command = isolation.sandbox_command(
                    [str(Path(sys.executable).resolve()), '-I', '-S', '-B', '-c', script, item],
                    workspace, readonly=[Path(sys.base_prefix).resolve()])
                # Disallow descendants, including ones that would escape a process group.
                command[2] = command[2].replace('(allow process-fork)', '')
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return fault
                env = {'PATH': '/usr/bin:/bin', 'HOME': str(workspace.path),
                       'TMPDIR': str(workspace.path), 'LC_ALL': 'C'}
                with tempfile.TemporaryFile() as output:
                    def limits():
                        resource.setrlimit(resource.RLIMIT_FSIZE, (1048576, 1048576))
                        resource.setrlimit(resource.RLIMIT_CPU, (max(1, int(timeout)), max(1, int(timeout)) + 1))
                    proc = subprocess.Popen(command, cwd=workspace.path, stdin=subprocess.PIPE,
                                            stdout=output, stderr=subprocess.DEVNULL, env=env,
                                            close_fds=True, start_new_session=True, preexec_fn=limits)
                    try:
                        proc.communicate(json.dumps(args).encode(), timeout=remaining)
                    except subprocess.TimeoutExpired:
                        os.killpg(proc.pid, signal.SIGKILL)
                        proc.wait()
                        return fault
                    if proc.returncode == 1:
                        return {'status': 'checked', 'passed': False}
                    if proc.returncode != 0:
                        return fault
                    output.seek(0)
                    data = output.read(1048577)
                if len(data) > 1048576:
                    return fault
                try:
                    actual = json.loads(data)
                    if item == 'powerset':
                        actual = sorted(map(tuple, actual))
                        expected = sorted(map(tuple, expected))
                    if actual != expected:
                        return {'status': 'checked', 'passed': False}
                except (ValueError, TypeError):
                    return {'status': 'checked', 'passed': False}
        return {'status': 'checked', 'passed': True}
    except (OSError, subprocess.SubprocessError, ImportError, RuntimeError, ValueError):
        return fault


def grade_review(findings, key, fixed, rulings=()):
    """Match exact sponsor-approved (location, claim) pairs; never guess semantics.

    Unknown findings need blind adjudication; duplicates count once. Key maps pairs
    to defect IDs or null (a sponsor-confirmed false finding).
    """
    if key.get('status') != 'frozen' or not key.get('defects'):
        raise ValueError('sponsor-frozen key required')
    defects = set(key['defects'])
    if len(defects) != len(key['defects']):
        raise ValueError('duplicate defect IDs')
    mapping = {}
    for row in key['mappings']:
        pair = (row['location'], row['claim'])
        if pair in mapping or (row['defect'] is not None and row['defect'] not in defects):
            raise ValueError('invalid sponsor mapping')
        mapping[pair] = row['defect']
    if set(x for x in mapping.values() if x is not None) != defects:
        raise ValueError('every defect needs a mapping')
    # Adjudications are separate from the frozen key and may only resolve a
    # previously unknown submitted pair. Each carries its sponsor evidence.
    adjudicated = {}
    for ruling in rulings:
        if not isinstance(ruling, dict) or set(ruling) != {'location', 'claim', 'defect', 'evidence'}:
            raise ValueError('invalid sponsor ruling')
        if any(not isinstance(ruling[k], str) or not ruling[k].strip()
               for k in ('location', 'claim', 'evidence')):
            raise ValueError('invalid sponsor ruling')
        pair = (ruling['location'], ruling['claim'])
        defect = ruling['defect']
        if pair in mapping or pair in adjudicated or (defect is not None and defect not in defects):
            raise ValueError('invalid sponsor ruling')
        adjudicated[pair] = defect
    named, false, unresolved = set(), set(), []
    seen = set()
    for finding in findings:
        if set(finding) != {'location', 'claim'} or not all(isinstance(finding[k], str) and finding[k] for k in finding):
            raise ValueError('invalid review finding')
        pair = (finding['location'], finding['claim'])
        if pair in seen:
            continue
        seen.add(pair)
        if pair not in mapping and pair not in adjudicated:
            unresolved.append(finding)
        elif (mapping if pair in mapping else adjudicated)[pair] is None:
            false.add(pair)
        else:
            named.add((mapping if pair in mapping else adjudicated)[pair])
    if set(adjudicated) - seen:
        raise ValueError('sponsor ruling does not match a submitted finding')
    if set(fixed) != defects or any(type(v) is not bool for v in fixed.values()):
        raise ValueError('fixed results must cover each defect')
    result = {'named': len(named), 'missed': len(defects - named), 'false': len(false),
              'fixed': sum(fixed.values()), 'unresolved': unresolved}
    result['score'] = None if unresolved else result['named'] + result['fixed'] - result['false']
    return result
