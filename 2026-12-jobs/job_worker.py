"""Jobs adapter for the existing comparison Hermes worker and monitored launcher.

This is a building block, not an admission gate or a complete smoke runner.
Only public inputs may be passed here. Keep all keys and grading in the trusted
controller. The comparison broker exposes only bench_read/bench_write; it does
not currently provide jobs public-test execution or Hermes web tools.
"""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
COMPARISON = HERE.parent / '2026-12-comparison'
if str(COMPARISON) not in sys.path:
    sys.path.insert(0, str(COMPARISON))

from comparison.isolation import _external, _json_object, TestFault

CEILING = 300000
STAGES = {
    'debugging': ('worker',),
    'review': ('reviewer', 'coder'),
    'analysis': ('worker',),
    'research': ('worker',),
    'writing': ('writer', 'condenser'),
}


def prepare(root, kind, stage, model, setup, public_inputs, instruction):
    """Stage a fresh worker invocation; public_inputs must contain no keys.

    All responses are a JSON object in plan.json. The caller is responsible for
    validating its schema and for carrying only the intended output to a fresh
    next stage. This function never switches a model or starts a process.
    """
    if kind not in STAGES or stage not in STAGES[kind]:
        raise ValueError('unknown job stage')
    if not isinstance(model, str) or not model or not isinstance(setup, dict):
        raise ValueError('model and explicit setup required')
    if not isinstance(instruction, str) or not instruction.strip():
        raise ValueError('instruction required')
    if not isinstance(public_inputs, dict) or not public_inputs:
        raise ValueError('public inputs required')
    for name, value in public_inputs.items():
        if (not isinstance(name, str) or not name or name in ('.', '..', 'plan.json')
                or '/' in name or '\\' in name or not isinstance(value, str)):
            raise ValueError('inputs must be flat named text files')
    root = _external(root)
    root.mkdir(mode=0o700, parents=False, exist_ok=False)
    start = root / 'start'
    start.mkdir(mode=0o700)
    for name, value in public_inputs.items():
        (start / name).write_text(value, encoding='utf-8')
    prompt = (instruction + '\nUse bench_read to inspect the public files: '
              + ', '.join(sorted(public_inputs))
              + '. Submit one JSON object by writing plan.json with bench_write. '
              'Do not alter public inputs.')
    config = {'family': 'jobs', 'model': model, 'start': str(start),
              'prompt': prompt, 'tuning_setup': setup, 'generation_ceiling': CEILING}
    (root / 'config.json').write_text(json.dumps(config, indent=2) + '\n')
    return config


def launch(pilot, root, attempt):
    """Use Pilot/Tuning's monitored real SDK launcher for a prepared stage.

    Caller must first establish the queued running attempt and verified model
    identity in pilot.current, then verify identity after. No inferctl switch is
    performed here. Not a complete jobs lifecycle; do not bypass admission.
    """
    root = _external(root)
    config = json.loads((root / 'config.json').read_text())
    if config.get('family') != 'jobs' or config.get('generation_ceiling') != CEILING:
        raise TestFault('invalid jobs worker configuration')
    if not pilot.current or pilot.current.get('model') != config['model'] or not pilot.current.get('identity'):
        raise TestFault('verified active model identity required')
    return pilot.launch([str(COMPARISON / 'bin/hermes-runtime'), 'comparison.runtime',
                         str(root / 'config.json')], root,
                        {'hard_limit': CEILING}, attempt)


def submission(root):
    """Read the collected object after the monitored worker has stopped."""
    root = _external(root)
    return _json_object((root / 'collected' / 'plan.json').read_text(encoding='utf-8'))
