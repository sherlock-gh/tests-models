"""Glimmer extends the shim pilot lifecycle without starting a shim."""
import json
from unittest.mock import patch

import pytest

from comparison import qwen4_pilot as subject
from comparison.routes import GLIMMER
from comparison.tuning import dump


@pytest.mark.parametrize('scored', [False, True])
@pytest.mark.parametrize('fault', ['none', 'test_fault', 'context', 'identity', 'setups'])
@pytest.mark.parametrize('zero', [False, True])
def test_glimmer_lifecycle_and_exit_gate(tmp_path, fault, zero, scored):
    root = tmp_path / 'pilot-glimmer-20261219'
    run = root / 'run'
    run.mkdir(parents=True)
    cells = subject.pilot.selection('pilot', json.loads(subject.pilot.SETUPS.read_text()),
                                    subjects=[GLIMMER], scored=scored)
    count = 96 if scored else 32
    argv = ['pilot', '--model', GLIMMER, '--prepared']
    command = ['comparison.pilot', '--subjects', GLIMMER, '--artifacts', str(run)]
    if scored:
        argv += ['--scored', '--round', 'pilot', '--artifacts', str(root)]
        command += ['--scored', '--round', 'pilot']
    command += ['--prepared']
    dump(run / 'manifest.json', dict(cells=cells))
    frozen = json.loads(subject.pilot.SETUPS.read_text())[GLIMMER]

    def cli():
        assert subject.sys.argv == command
        outcomes = []
        for index, cell in enumerate(cells):
            trial = run / f'trial-{index:04}'
            trial.mkdir()
            status = 'test_fault' if fault == 'test_fault' and index == 0 else 'pass'
            outcomes.append(status)
            dump(trial / 'classification.json', dict(status=status))
            identity = dict(model=GLIMMER, engine='llamacpp', pid=None,
                            served_model='gguf', loaded_num_ctx=65536,
                            base_url=subject.GLIMMER_URL,
                            raw={'data': [{'meta': {'n_ctx': 65536, 'size': 12}}]})
            dump(trial / 'identity-before.json', identity)
            identity['raw']['data'][0]['created'] = 123
            if fault == 'context':
                identity['loaded_num_ctx'] = 8192
            if fault == 'identity':
                identity['raw']['data'][0]['meta']['size'] = 13
            dump(trial / 'identity-after.json', identity)
            event = dict(kind='stream', chunk={'choices': [{'delta': {'reasoning_content': '' if zero else 'think'}}]})
            (trial / 'events.jsonl').write_text(json.dumps(event) + '\n')
        dump(run / 'summary.json', dict(outcomes=outcomes))

    original_finish = subject.finish

    def finish(root, scored, before):
        original_finish(root, scored, before + b' ' if fault == 'setups' else before)

    with patch.object(subject, 'ARTIFACTS', tmp_path), \
            patch.object(subject, 'preflight', return_value=frozen['setup']), \
            patch.object(subject.pilot, 'main', side_effect=cli), \
            patch.object(subject, 'finish', side_effect=finish), \
            patch.object(subject, 'SmokeShim') as shim, \
            patch.object(subject.pilot, 'external', side_effect=lambda path: path), \
            patch.object(subject.sys, 'argv', argv):
        if fault == 'none':
            subject.main()
        else:
            with pytest.raises(RuntimeError, match='pilot gate failed'):
                subject.main()
    shim.assert_not_called()
    result = json.loads((root / 'finished.json').read_text())
    assert result['passed'] == (fault == 'none')
    assert len(result['attempts']) == count
    assert len(result['zero_thinking_cells']) == (count if zero else 0)
    assert all(row['reasoning_chars'] == (0 if zero else 5) for row in result['attempts'])
    assert result['scored_started'] == scored


def test_glimmer_scored_requires_round_and_artifacts():
    with patch.object(subject.sys, 'argv', ['pilot', '--model', GLIMMER, '--scored']):
        with pytest.raises(SystemExit):
            subject.main()
