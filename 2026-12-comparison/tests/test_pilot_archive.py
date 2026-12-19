import json
import unittest
from pathlib import Path

from comparison import page

ARCHIVE = Path(__file__).resolve().parents[1] / 'results/pilot-data-20261218.json'


class PilotArchiveTests(unittest.TestCase):
    def test_archive_has_a_full_pilot_for_each_earlier_local_model(self):
        models = json.loads(ARCHIVE.read_text())['models']
        self.assertEqual(len(models), 7)
        for rec in models.values():
            for family in ('planning', 'coding'):
                self.assertEqual(len(rec['pilot'][family]), page.RUNGS)
                self.assertTrue(all(c['status'] in ('pass', 'model_failure') for c in rec['pilot'][family]))

    def test_published_page_shows_archived_pilots(self):
        html = page.render()
        models = json.loads(ARCHIVE.read_text())['models']
        for short, full in page.subjects():
            if full in models:
                passed = sum(c['status'] == 'pass' for c in models[full]['pilot']['planning'])
                self.assertIn(f'16/16 done · {passed} passed · score {passed}/16', html)
        self.assertIn('repeat-pilot-retuned-20261130T1757', html)


if __name__ == '__main__':
    unittest.main()
