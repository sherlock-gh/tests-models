"""Glimmer publication is counted from retained classifications, not regraded."""
from collections import Counter
import json

from comparison import page, publish_round


def test_glimmer_summary_matches_journal_classifications():
    payload = json.loads(publish_round.GLIMMER_DATA.read_text())
    classifications = payload['journal_classifications']
    journal = page.ARTIFACTS / publish_round.GLIMMER_RUN / 'run/journal.jsonl'
    if journal.exists():
        actual = {}
        with journal.open() as handle:
            for line in handle:
                event = json.loads(line)
                if event['kind'] == 'provisional':
                    actual[event['data']['attempt_id']] = event['data']['outcome']
        assert actual == classifications
        assert publish_round.digest(journal) == payload['source_sha256'][str(journal)]
    assert classifications == {r['cell']['attempt_id']: r['status'] for r in payload['cells']}
    counts = Counter(classifications.values())
    assert counts == {'pass': 91, 'model_failure': 5}
    summary = publish_round.GLIMMER_SUMMARY.read_text()
    assert f'| Glimmer / {publish_round.GLIMMER_RUN} | 91 | 5 | 0 |' in summary
    for family, label, expected in [('P', 'Planning', (48, 0, 0)), ('C', 'Coding', (43, 5, 0))]:
        counts = Counter(classifications[r['cell']['attempt_id']]
                         for r in payload['cells'] if r['cell']['family'] == family)
        totals = tuple(counts[s] for s in ('pass', 'model_failure', 'test_fault'))
        assert totals == expected
        assert '| ' + label + ' | ' + ' | '.join(map(str, totals)) + ' |' in summary
    data = publish_round.glimmer_data()
    assert summary == publish_round.glimmer_summary_text(data)
    baseline = publish_round.shim_data()
    models = set(payload['setups'])
    assert [r for r in data['cells'] if r['cell']['model'] not in models] == baseline['cells']
    for key in ('setups', 'speeds'):
        assert {m: v for m, v in data[key].items() if m not in models} == baseline[key]
    for kind, _ in page.FAMILIES:
        row = next(r for r in publish_round.shim_rows(data, kind)[0] if r[0] == 'Glimmer')
        assert row[2] == ('16, 16, 16' if kind == 'planning' else '14, 14, 15')
        assert row[3] == ('0' if kind == 'planning' else '1')
        assert ':18081' in row[6]
        assert 'Glimmer' in summary.split('Groups (best first; speed order within each):', 1)[1]
