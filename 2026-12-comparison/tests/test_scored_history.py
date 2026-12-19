"""Retained scored evidence is real history, not a generated manifest."""
import json
from unittest.mock import patch

import pytest

from comparison import runner
from comparison import qwen4_pilot as subject
from comparison.routes import GLIMMER
from comparison.tuning import REPO


def test_retained_scored_allocation_matches_every_subject():
    cells, source = runner.historical_scored_cells('scored-20261202T1858', REPO)
    setups = json.loads(subject.pilot.SETUPS.read_text())
    selected = subject.pilot.selection('scored-20261202T1858', setups,
                                       scored=True, subjects=[GLIMMER])
    identity = lambda c: (c['family'], c['level'], c['replicate'], c['seed'])
    assert len(selected) == 96
    assert source == 'git:HEAD:./results/round-data-scored-20261202T1858.json'
    assert cells and not any(c['control'] for c in cells)
    for model in {c['model'] for c in cells}:
        assert list(map(identity, selected)) == [identity(c) for c in cells if c['model'] == model]


@pytest.mark.parametrize('evidence', [
    dict(round='wrong', cells=[]),
    dict(round='round', cells=[]),
    dict(round='round', cells=[dict(cell=dict(round='wrong', control=False))]),
])
def test_retained_history_rejects_missing_or_wrong_round(evidence):
    with patch.object(runner, 'committed_json', return_value=evidence):
        with pytest.raises(runner.JournalError):
            runner.historical_scored_cells('round', REPO)
