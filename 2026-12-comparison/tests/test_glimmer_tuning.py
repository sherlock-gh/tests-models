"""Glimmer tuning route regressions; no inference."""
import copy
import json
from unittest.mock import patch

from comparison import tuning
from comparison.glimmer_tuning import manifest
from comparison.routes import GLIMMER
from comparison.runner import same_served_identity, task_reasoning_chars
from comparison.runtime import checked_tuning_kwargs


def test_manifest_four_levels_and_sampling():
    route = manifest()['routes'][GLIMMER]
    setups = tuning.candidates(route['options'])
    assert len(setups) == 4
    assert [s['thinking']['request_overrides']['extra_body']['chat_template_kwargs']['reasoning_effort']
            for s in setups] == ['low', 'medium', 'high', 'xhigh']
    for setup in setups:
        applied = checked_tuning_kwargs(setup, {'agent_parameters': ['request_overrides'],
                                               'config_parameters': ['context_length']})
        request = applied['request_overrides']
        assert request['temperature'] == 1.0
        assert request['top_p'] == 0.95
        assert request['extra_body']['top_k'] == 64
        assert request['extra_body']['reasoning_format'] == 'deepseek'
        assert setup['context'] == {'context_length': 65536}
        greedy = copy.deepcopy(setup)
        greedy['sampling']['request_overrides']['temperature'] = 0
        assert tuning.thinking_with_greedy(greedy)


def test_identity_full_meta_not_created():
    before: dict = dict(model=GLIMMER, engine='llamacpp', pid=None, served_model='gguf',
                  loaded_num_ctx=65536, raw={'data': [{'created': 1, 'meta': {'n_ctx': 65536, 'size': 12}}]})
    after = copy.deepcopy(before)
    after['raw']['data'][0]['created'] = 2
    assert same_served_identity(before, after)
    after['raw']['data'][0]['meta']['size'] = 13
    assert not same_served_identity(before, after)


def test_reasoning_only_counts_wire_deltas(tmp_path):
    events = [{'kind': 'reasoning_progress', 'size': 1000},
              {'kind': 'stream', 'chunk': {'choices': [{'delta': {'reasoning_content': 'abc'}}]}},
              {'kind': 'stream', 'chunk': {'choices': [{'delta': {'reasoning': 'de'}}]}},
              {'kind': 'stream', 'chunk': {'choices': [{'delta': {'content': 'answer'}}]}}]
    (tmp_path / 'events.jsonl').write_text(''.join(json.dumps(e) + '\n' for e in events))
    assert task_reasoning_chars(tmp_path) == 5


def test_glimmer_runs_existing_tasks_without_switch_or_freeze(tmp_path):
    route = manifest()['routes'][GLIMMER]
    route['setup_count'] = 4
    controller = tuning.Tuning(tmp_path, {'routes': {GLIMMER: route}}, subjects=(GLIMMER,))
    def trial(model, index, cell, setup, route, completed, holdout=False):
        row = dict(model=model, candidate=index, cell=cell, holdout=holdout,
                   outcome='pass', evidence=str(tmp_path), aggregate_tokens=1, reasoning_chars=5)
        controller.trials.append(row)
        return row
    with patch.object(tuning, 'validate_corpus'), patch.object(controller, 'notice'), \
            patch.object(controller, 'safe_trial', side_effect=trial) as trials, \
            patch.object(controller, 'speed', return_value=30), \
            patch('comparison.gates.controller') as switch, \
            patch('comparison.gates.telemetry', return_value={'engine': 'llamacpp', 'loaded_num_ctx': 65536}):
        controller.run()
    switch.assert_not_called()
    assert trials.call_count == 20
    assert controller.frozen[GLIMMER]['status'] == 'selected; not frozen'
    assert sum(row['holdout'] for row in controller.trials) == 4


def test_glimmer_retries_once_without_switch(tmp_path):
    route = manifest()['routes'][GLIMMER]
    controller = tuning.Tuning(tmp_path, {'routes': {GLIMMER: route}}, subjects=(GLIMMER,))
    old = dict(model=GLIMMER, candidate=0, cell=tuning.CELLS[0], holdout=False,
               outcome='test_fault', evidence=str(tmp_path), tokens_per_second=30)
    controller.trials.append(old)
    def retry(*args):
        row = dict(old, outcome='pass', reasoning_chars=5)
        controller.trials.append(row)
        return row
    with patch.object(controller, 'safe_trial', side_effect=retry) as retried, \
            patch('comparison.gates.controller') as switch:
        controller.retry_faults()
    retried.assert_called_once()
    switch.assert_not_called()
    assert len(controller.trials) == 1
    assert controller.trials[0]['outcome'] == 'pass'
