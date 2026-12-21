import importlib.util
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
            for item in checker.ITEMS:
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
