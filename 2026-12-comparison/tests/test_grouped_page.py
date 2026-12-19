"""Owner's grouping contract, native disclosures and publication destination."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from comparison import page, publish_round


class GroupedPageTests(unittest.TestCase):
    def fixture(self):
        data = publish_round.shim_data()
        chosen = [data['subjects'][i] for i in (0, 1, 6)]
        # One passed shim model with superseded rows, one failed, one gate failure.
        data['subjects'] = chosen
        data['controls'] = data['controls'][:1]
        records = page.pilot_records([dict(r['cell'], status=r['status'], seconds=r['seconds'])
                                     for r in data['cells']], regrade=False)
        return data, records

    def test_four_groups_and_superseded_rows_stay_inside_model(self):
        data, records = self.fixture()
        text = page.grouped_results(data['subjects'], data['controls'], records,
                                    data['speeds'], data['verdicts'], {}, data)
        expected = {'passed': 'inkling-2-mini', 'failed': 'Laguna-S-2.1',
                    'non-starters': 'Devstral-Small-2', 'cloud': 'Sonnet'}
        for group, name in expected.items():
            section = text.split(f'<section id="{group}">')[1].split('</section>')[0]
            self.assertEqual(section.count('<details class=model>'), 1)
            self.assertIn(f'<summary><b>{name}</b>', section)
            self.assertNotIn(' open', section)
            if group == 'passed':
                self.assertIn('Planning: 14, 16, 15', section)
                self.assertIn('Coding: 12, 12, 15', section)
                self.assertIn('12 model failures', section)
                self.assertIn('54.246 tok/s', section)
                self.assertIn('thinking not engaged', section.split('</summary>')[1].split('</details>')[0])
        self.assertNotIn('<script', text)

    def test_threshold_boundaries_and_gate_cloud_precedence(self):
        models = [('boundary', 'a'), ('slow', 'b'), ('failures', 'c'), ('gate', 'd')]
        records = {m: {'planning': [dict(status='model_failure')] * n}
                   for m, n in [('a', 15), ('b', 0), ('c', 16), ('d', 0), ('cloud', 99)]}
        text = page.grouped_results(models, [('cloud', 'cloud')], records,
                                    {'a': 30, 'b': 29.999, 'c': 40, 'd': 40},
                                    {'d': {'verdict': 'out'}, 'cloud': {'verdict': 'out'}}, {})
        expected = {'passed': ['boundary'], 'failed': ['slow', 'failures'],
                    'non-starters': ['gate'], 'cloud': ['cloud']}
        for group, names in expected.items():
            section = text.split(f'<section id="{group}">')[1].split('</section>')[0]
            self.assertEqual(section.count('<details class=model>'), len(names))
            for name in names:
                self.assertIn(f'<b>{name}</b>', section)

    def test_publishes_atomically_to_docs(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / '2026-12-comparison'
            with patch.object(page, 'REPO', repo), patch.object(page, 'render', return_value='fixture'):
                page.main()
            target = repo.parent / 'docs' / repo.name / 'index.html'
            self.assertEqual(target.read_text(), 'fixture')
            self.assertFalse(target.with_suffix('.html.tmp').exists())
