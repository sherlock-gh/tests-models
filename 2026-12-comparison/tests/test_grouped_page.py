"""Original comparison grid, shrinking grouped rows, run details below and publication destination."""
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from comparison import page, publish_round


class GroupedPageTests(unittest.TestCase):
    def summaries(self, models):
        return {model: f'<tr><td class=name><b>{name}</b></td>' + '<td>unchanged</td>' * 6 + '</tr>'
                for name, model in models}

    def group(self, text, name):
        return text.split(f'<tbody id="{name}">')[1].split('<tbody id=', 1)[0]

    def fixture(self):
        data = publish_round.shim_data()
        data['subjects'] = [data['subjects'][i] for i in (0, 1, 6)]
        data['controls'] = data['controls'][:1]
        records = page.pilot_records([dict(r['cell'], status=r['status'], seconds=r['seconds'])
                                     for r in data['cells']], regrade=False)
        return data, records

    def detail(self, text, name):
        return text.split(f'<details class=model><summary>{page._e(name)}</summary>')[1].split('</details>')[0]

    def test_four_separators_rows_shrink_and_superseded_rows_in_details_below(self):
        data, records = self.fixture()
        summaries = self.summaries(data['subjects'] + data['controls'])
        text = page.grouped_results(data['subjects'], data['controls'], records,
                                    data['speeds'], data['verdicts'], {}, data, summaries)
        expected = {'passed': 'inkling-2-mini', 'failed': 'Laguna-S-2.1',
                    'non-starters': 'Devstral-Small-2', 'cloud': 'Sonnet'}
        self.assertEqual(text.count('<tr class=sep>'), 4)
        for group, name in expected.items():
            section = self.group(text, group)
            self.assertEqual(section.count('<tbody class=model '), 1)
            self.assertIn(f'<b>{name}</b></button>', section)
            self.assertIn(f'tbody[data-group={group}]', section)
            self.assertIn(f'data-group="{group}" data-model="{name}"', section)
            self.assertNotIn('aria-expanded=false', section)
            if group == 'passed':
                detail = self.detail(text, name)
                self.assertIn('thinking not engaged', detail)
                self.assertIn('14, 16, 15', detail)
                self.assertIn('12, 12, 15', detail)
                self.assertIn('54.246', detail)
        # Only the model-name button changes any original summary markup.
        for name, model in data['subjects'] + data['controls']:
            original = summaries[model]
            actual = text.split(f'data-model="{page._e(name)}">')[1].split('</tbody>')[0]
            actual = re.sub(r'<button .*?>|</button>', '', actual)
            self.assertEqual(actual, original)

    def test_threshold_boundaries_gate_cloud_precedence_and_pending_first(self):
        models = [('boundary', 'a'), ('slow', 'b'), ('failures', 'c'), ('gate', 'd'),
                  ('Muse Glimmer', 'pending')]
        controls = [('cloud', 'cloud')]
        records = {m: {'planning': [dict(status='model_failure')] * n}
                   for m, n in [('a', 15), ('b', 0), ('c', 16), ('d', 0), ('cloud', 99)]}
        text = page.grouped_results(models, controls, records,
                                    {'a': 30, 'b': 29.999, 'c': 40, 'd': 40},
                                    {'d': {'verdict': 'out'}, 'cloud': {'verdict': 'out'}},
                                    {}, None, self.summaries(models + controls))
        expected = {'running-pending': ['Muse Glimmer'], 'passed': ['boundary'],
                    'failed': ['slow', 'failures'], 'non-starters': ['gate'], 'cloud': ['cloud']}
        self.assertEqual(text.count('<tr class=sep>'), 5)
        for group, names in expected.items():
            self.assertEqual(text.count(f'<tbody id="{group}">'), 1)
            section = self.group(text, group)
            self.assertEqual(section.count('<tbody class=model '), len(names))
            for name in names:
                self.assertIn(f'<b>{name}</b>', section)
        self.assertLess(text.index('>Running / pending<'), text.index('>Passed<'))

    def test_original_header_status_and_expanded_cells_times_setup(self):
        data, _ = self.fixture()
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(page, 'ARTIFACTS', Path(tmp)), \
                patch.object(page, 'subjects', return_value=data['subjects']), \
                patch.object(page, 'CONTROLS', data['controls']), \
                patch.object(page, 'discover_runs', return_value=[]), \
                patch.object(page, 'stage_runs', return_value=[]), \
                patch.object(page, 'retained_data', return_value=data):
            text = page.render()
        header = text.split('<table id=results><thead>')[1].split('</thead>')[0]
        self.assertEqual(header,
                         '<tr><th rowspan=2>Model</th><th rowspan=2>Gate</th><th rowspan=2>Tuning</th>'
                         '<th colspan=2>Pilot</th><th colspan=2>Scored round</th></tr>'
                         '<tr><th>Planning</th><th>Coding</th><th>Planning</th><th>Coding</th></tr>')
        for label in ('Running now:', 'Last finished:', 'Next:'):
            self.assertLess(text.index(label), text.index('<table id=results>'))
        name = data['subjects'][2][0]
        summary = text.split(f'data-model="{page._e(name)}">')[1].split('</tbody>')[0]
        self.assertEqual(summary.count('<td'), 7)
        self.assertLess(text.index('</table>', text.index('<table id=results>')),
                        text.index(f'<details class=model><summary>{page._e(name)}</summary>'))
        detail = self.detail(text, name)
        for marker in ('P1 replicate 1', '<th>Time</th>', 'Median time per level',
                       'Frozen setup', 'thinking not engaged', 'context'):
            self.assertIn(marker, detail)

    def test_publishes_atomically_to_docs(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / '2026-12-comparison'
            with patch.object(page, 'REPO', repo), patch.object(page, 'render', return_value='fixture'):
                page.main()
            target = repo.parent / 'docs' / repo.name / 'index.html'
            self.assertEqual(target.read_text(), 'fixture')
            self.assertFalse(target.with_suffix('.html.tmp').exists())
