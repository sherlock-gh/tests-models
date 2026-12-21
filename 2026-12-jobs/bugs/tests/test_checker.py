import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('checker', ROOT / 'checker.py')
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class Checks(unittest.TestCase):
    def test_reference_broken_and_public(self):
        with tempfile.TemporaryDirectory(dir=Path.home() / '.hermes/profiles/builder/cache/scratch') as tmp:
            for item in list(checker.ITEMS) + list(checker.NON_SCORED):
                with self.subTest(item=item):
                    source = ROOT / 'items' / item
                    self.assertEqual(checker.check_fix(item, source / 'reference.py', tmp), {'status': 'checked', 'passed': True})
                    self.assertEqual(checker.check_fix(item, source / 'buggy.py', tmp), {'status': 'checked', 'passed': False})
                    workspace = checker.prepare(item, Path(tmp) / item)
                    self.assertEqual({p.name for p in workspace.iterdir()}, {'solution.py', 'test_public.py'})
                    # Invoke the public test directly; it must fail on the imported buggy code.
                    run = subprocess.run([sys.executable, '-c', 'import test_public; test_public.test_public()'], cwd=workspace, capture_output=True, timeout=10)
                    self.assertNotEqual(run.returncode, 0)
                    self.assertNotEqual(run.returncode, 124)
                    (workspace / 'solution.py').write_bytes((source / 'reference.py').read_bytes())
                    # Avoid stale pyc when replacements occur within the same second.
                    import shutil
                    shutil.rmtree(workspace / '__pycache__', ignore_errors=True)
                    run = subprocess.run([sys.executable, '-c', 'import test_public; test_public.test_public()'], cwd=workspace, capture_output=True, timeout=10)
                    self.assertEqual(run.returncode, 0, run.stderr.decode())

    def test_non_scored_partition_and_review_drafts(self):
        self.assertTrue(set(checker.ITEMS).isdisjoint(checker.NON_SCORED))
        pairs = [(kind, purpose) for kind, purpose, _ in checker.NON_SCORED.values()]
        self.assertCountEqual(pairs, [(kind, purpose) for kind in ('debug', 'review')
                                     for purpose in ('smoke', 'tuning', 'holdout')])
        drafts = json.loads((ROOT / 'private' / 'non-scored-review-drafts.json').read_text())
        self.assertEqual(set(drafts), {item for item, (kind, _, _) in checker.NON_SCORED.items() if kind == 'review'})
        for item, draft in drafts.items():
            with self.subTest(item=item):
                defect = draft['defects'][0]
                with self.assertRaises(ValueError):
                    checker.grade_review([], draft, {defect: False})
                key = {**draft, 'status': 'frozen'}  # Test fixture, not sponsor approval.
                positive, false = draft['mappings']
                finding = lambda row: {k: row[k] for k in ('location', 'claim')}
                good = checker.grade_review([finding(positive)], key, {defect: True})
                self.assertEqual((good['named'], good['missed'], good['fixed'], good['score']), (1, 0, 1, 2))
                bad = checker.grade_review([finding(false)], key, {defect: False})
                self.assertEqual((bad['named'], bad['missed'], bad['false'], bad['score']), (0, 1, 1, -1))
                self.assertIsNone(checker.grade_review([{'location': 'unknown', 'claim': 'unknown'}], key, {defect: False})['score'])

    def test_unknown_and_existing_workspace(self):
        with tempfile.TemporaryDirectory(dir=Path.home() / '.hermes/profiles/builder/cache/scratch') as tmp:
            with self.assertRaises(ValueError):
                checker.prepare('../sieve', Path(tmp) / 'bad')
            with self.assertRaises(ValueError):
                checker.check_fix('../sieve', ROOT / 'items/sieve/buggy.py', tmp)
            workspace = checker.prepare('sieve', Path(tmp) / 'workspace')
            with self.assertRaises(FileExistsError):
                checker.prepare('pascal', workspace)

    def test_sponsor_rulings(self):
        key = {'status': 'frozen', 'defects': ['d1'], 'mappings': [
            {'location': 'line 1', 'claim': 'bad', 'defect': 'd1'}]}
        finding = {'location': 'line 2', 'claim': 'same defect'}
        ruling = {**finding, 'defect': 'd1', 'evidence': 'sponsor reviewed source'}
        self.assertIsNone(checker.grade_review([finding], key, {'d1': False})['score'])
        result = checker.grade_review([finding, finding], key, {'d1': True}, [ruling])
        self.assertEqual((result['named'], result['fixed'], result['score']), (1, 1, 2))
        result = checker.grade_review([finding], key, {'d1': False}, [{**ruling, 'defect': None}])
        self.assertEqual((result['false'], result['score']), (1, -1))
        for rulings, findings in [
            ([ruling, ruling], [finding]),
            ([{**ruling, 'defect': 'unknown'}], [finding]),
            ([{**ruling, 'evidence': ' '}], [finding]),
            ([ruling], []),
            ([{**ruling, 'location': 'line 1', 'claim': 'bad'}], [finding]),
        ]:
            with self.subTest(rulings=rulings, findings=findings), self.assertRaises(ValueError):
                checker.grade_review(findings, key, {'d1': False}, rulings)

    def test_matching(self):
        key = {'status': 'frozen', 'defects': ['d1', 'd2'], 'mappings': [
            {'location': 'line 1', 'claim': 'bad', 'defect': 'd1'},
            {'location': 'line 2', 'claim': 'wrong', 'defect': 'd2'},
            {'location': 'line 3', 'claim': 'false', 'defect': None}]}
        f = lambda loc, claim: {'location': loc, 'claim': claim}
        result = checker.grade_review([f('line 1', 'bad'), f('line 2', 'wrong')], key, {'d1': True, 'd2': True})
        self.assertEqual((result['named'], result['missed'], result['false'], result['fixed'], result['score']), (2, 0, 0, 2, 4))
        result = checker.grade_review([f('line 1', 'bad'), f('line 1', 'bad'), f('line 3', 'false')], key, {'d1': False, 'd2': False})
        self.assertEqual((result['named'], result['missed'], result['false'], result['fixed'], result['score']), (1, 1, 1, 0, 0))
        self.assertIsNone(checker.grade_review([f('line 4', 'ambiguous')], key, {'d1': False, 'd2': False})['score'])
        with self.assertRaises(ValueError):
            checker.grade_review([], {'status': 'placeholder'}, {})


if __name__ == '__main__':
    unittest.main()
