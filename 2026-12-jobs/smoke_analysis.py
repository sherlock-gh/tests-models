"""Trusted, offline analysis-smoke staging and grading; not a subject runner.

The synthetic key is read only by the trusted controller, never copied into the
subject snapshot. These helpers do not launch Hermes or communicate with a host.
"""
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
COMPARISON = HERE.parent / '2026-12-comparison'
if str(COMPARISON) not in sys.path:
    sys.path.insert(0, str(COMPARISON))
from comparison.isolation import Workspace, _external, _json_object


def _grader():
    spec = importlib.util.spec_from_file_location('jobs_grader', HERE / 'grading/grader.py')
    if spec is None or spec.loader is None:
        raise RuntimeError('analysis grader unavailable')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _fixture():
    return json.loads((HERE / 'grading/synthetic/smoke.json').read_text())


def prepare(root):
    """Create a fresh comparison Workspace with only synthetic public inputs.

    root must be a new directory outside every checkout; the output contract is
    plan.json, the comparison planning workspace's sole editable file.
    """
    root = _external(root)
    root.mkdir(mode=0o700, parents=False, exist_ok=False)
    start = root / 'start'
    start.mkdir(mode=0o700)
    fixture = _fixture()
    questions = [{'id': q['id'], 'question': q['question']}
                 for q in fixture['analysis_key']['questions']]
    (start / 'source.txt').write_text(fixture['excerpt'] + '\n')
    (start / 'questions.json').write_text(json.dumps(questions, indent=2) + '\n')
    workspace = Workspace(root / 'workspaces', start, ['plan.json'])
    return workspace


def grade(workspace):
    """Grade a collected JSON submission with the existing synthetic grader.

    Call only when all subject processes have stopped. Reject altered protected
    inputs and invalid/non-object JSON; neither is silently scored as a failure.
    """
    workspace.hashes()
    submission = _json_object(workspace.read('plan.json'))
    return _grader().analysis(_fixture()['analysis_key'], submission)
