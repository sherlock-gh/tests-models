"""Owner-managed Glimmer smoke uses the normal pilot path, never inferctl."""
import copy
import json
from unittest.mock import patch

import pytest

from comparison import gates, pilot
from comparison.isolation import TestFault
from comparison.routes import GLIMMER


def test_glimmer_load_checks_context_without_switch(tmp_path):
    setup = {'context': {'context_length': 65536}}
    with patch.object(pilot, 'controller') as switch, patch.object(
            pilot, 'telemetry', return_value={'loaded_num_ctx': 65536}):
        pilot.load(tmp_path, 'llamacpp', GLIMMER, setup)
        switch.assert_not_called()
    with patch.object(pilot, 'controller') as switch, patch.object(
            pilot, 'telemetry', return_value={'loaded_num_ctx': 8192}):
        with pytest.raises(TestFault, match='n_ctx'):
            pilot.load(tmp_path, 'llamacpp', GLIMMER, setup)
        switch.assert_not_called()


def test_glimmer_unavailable_stops_and_questions_owner(tmp_path):
    (tmp_path / 'ops').mkdir()
    with patch.object(gates, 'REPO', tmp_path), patch.object(
            gates, 'glimmer_identity', side_effect=OSError('offline')):
        with pytest.raises(SystemExit, match='owner intervention'):
            gates.telemetry(tmp_path, 'identity', GLIMMER)
    assert '18081' in (tmp_path / 'ops/owner-question.txt').read_text()


def test_glimmer_smoke_cli_records_identity_and_reasoning(tmp_path):
    root = tmp_path / 'smoke'
    root.mkdir()
    setups = json.loads(pilot.SETUPS.read_text())
    identity = dict(model=GLIMMER, engine='llamacpp', pid=None, served_model='gguf',
                    loaded_num_ctx=65536, base_url='http://server/v1',
                    raw={'data': [{'meta': {'n_ctx': 65536, 'size': 12}}]})

    def telemetry(folder, name, model):
        state = copy.deepcopy(identity)
        state['raw']['data'][0]['created'] = name
        pilot.dump(folder / (name + '.json'), state)
        return state

    def launch(command, folder, config, attempt):
        event = {'kind': 'stream', 'chunk': {'choices': [{'delta': {'reasoning_content': 'think'}}]}}
        (folder / 'events.jsonl').write_text(json.dumps(event) + '\n')
        return {'reason': None, 'outcome': 'pass'}

    with patch.object(pilot, 'external', return_value=root), \
            patch.object(pilot.Pilot, 'publish'), patch.object(pilot.Pilot, 'notify'), \
            patch.object(pilot.Pilot, 'launch', side_effect=launch), \
            patch.object(pilot, 'telemetry', side_effect=telemetry), \
            patch.object(pilot, 'controller') as switch, \
            patch.object(pilot, 'grade', return_value={'status': 'pass'}), \
            patch('sys.argv', ['comparison.pilot', '--smoke', '--smoke-models', GLIMMER,
                               '--artifacts', str(root)]):
        pilot.main()
    switch.assert_not_called()
    manifest = json.loads((root / 'manifest.json').read_text())
    assert [c['seed'] for c in manifest['cells']] == [1811001, 1811101]
    assert [c['family'] for c in manifest['cells']] == ['P', 'C']
    for folder in sorted(root.glob('trial-*')):
        assert json.loads((folder / 'classification.json').read_text())['reasoning_chars'] == 5
        assert json.loads((folder / 'identity-after.json').read_text())['raw']['data'][0]['meta']['n_ctx'] == 65536
        config = json.loads((folder / 'config.json').read_text())
        assert config['tuning_setup'] == setups[GLIMMER]['setup']
        assert config['generation_ceiling'] == 300000
