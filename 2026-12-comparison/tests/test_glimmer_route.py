"""Owner-managed Glimmer route must never reach inferctl."""
import json
from unittest.mock import Mock, patch

import pytest

from comparison import gates, routes


IDENTITY = dict(model=routes.GLIMMER, served_model='/models/glimmer.gguf',
                engine='llamacpp', pid=None, n_params=30000000000, size=18000000000, ftype=15,
                loaded_num_ctx=65536, base_url=routes.GLIMMER_URL)


def test_glimmer_route_discovers_exact_model():
    base = dict(base_url='http://existing/v1', api_mode='chat_completions')
    with patch.object(routes, 'glimmer_identity', return_value=IDENTITY):
        routed = routes.route(base, routes.GLIMMER)
    assert routed['base_url'] == routes.GLIMMER_URL
    assert routed['served_model'] == '/models/glimmer.gguf'
    assert base['base_url'] == 'http://existing/v1'


@pytest.mark.parametrize('model', ['inkling-2-mini', 'qwen4:35b-a3b-nvfp4', 'other'])
def test_other_models_still_use_existing_route(model):
    base = {'base_url': 'http://existing/v1'}
    with patch.object(routes, 'shim_route', return_value=base) as original, \
            patch.object(routes, 'glimmer_identity') as discover:
        assert routes.route(base, model) is base
    original.assert_called_once_with(base, model)
    discover.assert_not_called()


def test_glimmer_gate_never_calls_inferctl(tmp_path):
    journal, notifier = Mock(), Mock()
    with patch.object(gates, 'controller', side_effect=AssertionError('inferctl forbidden')), \
            patch.object(gates, 'glimmer_identity', return_value=IDENTITY), \
            patch.object(gates, 'Runner'), \
            patch.object(gates, 'monitor_process', return_value={
                'outcome': 'pass', 'reason': 'normal_exit', 'returncode': 0}), \
            patch.object(gates.subprocess, 'run', return_value=Mock(returncode=0)), \
            patch.object(gates, 'assess', return_value={'gate': 'eligible', 'tokens_per_second': 20}):
        report = gates.run_gate(tmp_path / 'gate', routes.GLIMMER, journal, notifier)
    assert report['gate'] == 'eligible'
    assert report['loaded_num_ctx'] == 65536
    assert gates.model_engine(routes.GLIMMER) == 'llamacpp'
    before = json.loads((tmp_path / 'gate/identity-before.json').read_text())
    assert before['served_model'] == '/models/glimmer.gguf'
    assert not gates.same_server(before, dict(before, served_model='other.gguf'))


def test_glimmer_identity_ignores_created_but_checks_size():
    row = dict(id=IDENTITY['served_model'], owned_by='llamacpp', created=123,
               meta=dict(n_params=IDENTITY['n_params'], size=IDENTITY['size'],
                         ftype=IDENTITY['ftype'], n_ctx=IDENTITY['loaded_num_ctx']))

    def discover(model_row):
        response = Mock()
        response.read.return_value = json.dumps({'data': [model_row]})
        with patch.object(routes, 'urlopen') as request:
            request.return_value.__enter__.return_value = response
            return routes.glimmer_identity()

    before = discover(row)
    after = discover(dict(row, created=456))
    assert 'server_created' not in before
    for key in ('n_params', 'size', 'ftype'):
        assert before[key] == IDENTITY[key]
    assert gates.same_server(before, after)
    changed_meta = dict(n_params=IDENTITY['n_params'], size=18000000001,
                        ftype=IDENTITY['ftype'], n_ctx=IDENTITY['loaded_num_ctx'])
    changed = discover(dict(row, meta=changed_meta))
    assert not gates.same_server(before, changed)
