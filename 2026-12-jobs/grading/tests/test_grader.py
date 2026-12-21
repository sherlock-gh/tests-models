import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('grader', ROOT / 'grader.py')
assert spec is not None and spec.loader is not None
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)


class GraderTests(unittest.TestCase):
    def setUp(self):
        self.s = json.loads((ROOT / 'synthetic/smoke.json').read_text())

    def test_analysis_reference_and_each_broken_type(self):
        key = self.s['analysis_key']
        reference = self.s['analysis_reference']
        self.assertEqual(g.analysis(key, reference)['score'], 4)
        self.assertEqual(g.analysis(key, self.s['analysis_broken'])['score'], 0)
        for q in key['questions']:
            for bad in (None, ' ' + q['accepted'][0], q['accepted'][0].upper() + '!'):
                answer = copy.deepcopy(reference)
                if bad is None:
                    del answer['answers'][q['id']]
                else:
                    answer['answers'][q['id']] = bad
                self.assertFalse(g.analysis(key, answer)['correct'][q['id']])
        answer = copy.deepcopy(reference)
        answer['answers']['unknown'] = 'x'
        with self.assertRaises(g.Invalid): g.analysis(key, answer)

    def test_research_reference_broken_and_invalid(self):
        key = self.s['research_checklist']
        self.assertEqual(g.research(key, self.s['research_reference_ruling'])['score'], 2)
        self.assertEqual(g.research(key, self.s['research_broken_ruling'])['score'], 0)
        ruling = copy.deepcopy(self.s['research_reference_ruling'])
        ruling['covered'].append(ruling['covered'][0])
        with self.assertRaises(g.Invalid): g.research(key, ruling)
        ruling = copy.deepcopy(self.s['research_broken_ruling'])
        ruling['wrong'][0]['source_evidence'] = ''
        with self.assertRaises(g.Invalid): g.research(key, ruling)

    def test_writing_reference_altered_and_double_count(self):
        rubric = self.s['writing_rubric']
        self.assertEqual(g.writing(rubric, self.s['writing_reference_ruling'])['score'], 0)
        altered = self.s['writing_altered_ruling']
        result = g.writing(rubric, altered)
        self.assertEqual(result['score'], -6)
        self.assertEqual(result['counts'], {'1': {'error': 1, 'omission': 0}, '2': {'error': 0, 'omission': 1}, '3': {'error': 1, 'omission': 0}})
        dup = copy.deepcopy(altered)
        dup['findings'].append(dup['findings'][0])
        with self.assertRaises(g.Invalid): g.writing(rubric, dup)
        bad = copy.deepcopy(rubric)
        bad['weights']['1'] = -1
        with self.assertRaises(g.Invalid): g.writing(bad, altered)

    def test_tuning_and_smoke_are_distinct(self):
        t = json.loads((ROOT / 'synthetic/tuning.json').read_text())
        for field in ('excerpt', 'research_question', 'research_source', 'profile_reference'):
            self.assertNotEqual(self.s[field], t[field])
        self.assertEqual(g.analysis(t['analysis_key'], t['analysis_reference'])['score'], 3)
        self.assertEqual(g.analysis(t['analysis_key'], t['analysis_broken'])['score'], 0)
        self.assertEqual(g.research(t['research_checklist'], t['research_reference_ruling'])['score'], 2)
        self.assertEqual(g.research(t['research_checklist'], t['research_broken_ruling'])['score'], 0)
        self.assertEqual(g.writing(t['writing_rubric'], t['writing_reference_ruling'])['score'], 0)
        self.assertEqual(g.writing(t['writing_rubric'], t['writing_altered_ruling'])['score'], -6)

    def test_empty_sponsor_placeholders_block(self):
        for path in (ROOT / 'sponsor').glob('*.json'):
            key = json.loads(path.read_text())
            fn = getattr(g, path.name.split('-')[0].split('.')[0])
            ruling = {'answers': {}} if fn == g.analysis else {'covered': [], 'wrong': []} if fn == g.research else {'findings': []}
            with self.subTest(path=path), self.assertRaises(g.Invalid): fn(key, ruling)

    def test_cli_rejects_empty_key(self):
        result = subprocess.run([sys.executable, str(ROOT / 'grader.py'), 'analysis', str(ROOT / 'sponsor/analysis-will.json'), str(ROOT / 'sponsor/analysis-trust.json')], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('invalid input', result.stderr)


if __name__ == '__main__': unittest.main()
