import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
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

    def test_contract_validation(self):
        cases = [
            (g.analysis, 'analysis_key', 'analysis_reference', 'questions'),
            (g.research, 'research_checklist', 'research_reference_ruling', 'issues'),
            (g.writing, 'writing_rubric', 'writing_reference_ruling', 'defects'),
        ]
        for fn, key_name, answer_name, collection in cases:
            key, answer = self.s[key_name], self.s[answer_name]
            for field, value in [('status', 'draft'), ('version', ''), (collection, [None])]:
                broken = copy.deepcopy(key)
                broken[field] = value
                with self.subTest(kind=key_name, field=field), self.assertRaises(g.Invalid):
                    fn(broken, answer)
            with self.subTest(kind=key_name, malformed='answer'), self.assertRaises(g.Invalid):
                fn(key, [])

    def test_additional_rejection_cases(self):
        for mutate in ('duplicate', 'empty_form', 'bad_level'):
            key = copy.deepcopy(self.s['analysis_key'])
            if mutate == 'duplicate': key['questions'].append(copy.deepcopy(key['questions'][0]))
            if mutate == 'empty_form': key['questions'][0]['accepted'] = [' ']
            if mutate == 'bad_level': key['questions'][0]['level'] = 'other'
            with self.subTest(mutate=mutate), self.assertRaises(g.Invalid):
                g.analysis(key, self.s['analysis_reference'])
        for bad in ([None], [{'issue_id': []}], [{'issue_id': 'unknown'}]):
            with self.subTest(covered=bad), self.assertRaises(g.Invalid):
                g.research(self.s['research_checklist'], {'covered': bad, 'wrong': []})
        for bad in ([None], [{'defect_id': []}], [{'defect_id': 'unknown'}]):
            with self.subTest(findings=bad), self.assertRaises(g.Invalid):
                g.writing(self.s['writing_rubric'], {'findings': bad})
        for weight in (True, -1, float('nan'), float('inf')):
            key = copy.deepcopy(self.s['writing_rubric'])
            key['weights']['1'] = weight
            with self.subTest(weight=weight), self.assertRaises(g.Invalid):
                g.writing(key, {'findings': []})

    def test_writing_rejects_overflowing_score(self):
        key = copy.deepcopy(self.s['writing_rubric'])
        for weight in (10**400, 1e308):
            key['weights']['1'] = weight
            if isinstance(weight, float):
                key['defects'].append({'id': 'second', 'tier': 1, 'kind': 'error',
                                       'description': 'Second error', 'source_locator': 'sentence 1'})
            ruling = copy.deepcopy(self.s['writing_altered_ruling'])
            if isinstance(weight, float):
                ruling['findings'].append({'defect_id': 'second', 'profile_evidence': 'x', 'source_evidence': 'y'})
            with self.subTest(weight=weight), self.assertRaises(g.Invalid):
                g.writing(key, ruling)

    def test_cli_success_all_kinds(self):
        for kind, key, answer, expected in [
            ('analysis', 'analysis_key', 'analysis_reference', 4),
            ('research', 'research_checklist', 'research_broken_ruling', 0),
            ('writing', 'writing_rubric', 'writing_altered_ruling', -6),
        ]:
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                key_path, answer_path = Path(tmp) / 'key.json', Path(tmp) / 'answer.json'
                key_path.write_text(json.dumps(self.s[key]))
                answer_path.write_text(json.dumps(self.s[answer]))
                result = subprocess.run([sys.executable, str(ROOT / 'grader.py'), kind, str(key_path), str(answer_path)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)['score'], expected)


if __name__ == '__main__': unittest.main()
