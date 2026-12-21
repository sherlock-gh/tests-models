import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('smoke_analysis', ROOT / 'smoke_analysis.py')
assert spec is not None and spec.loader is not None
smoke = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smoke)
from comparison.isolation import TestFault


class AnalysisSmokeTests(unittest.TestCase):
    def test_public_only_and_real_grader(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = smoke.prepare(Path(tmp) / 'job')
            self.assertEqual(set(workspace.hashes()), {'source.txt', 'questions.json'})
            questions = json.loads(workspace.read('questions.json'))
            self.assertTrue(all(set(q) == {'id', 'question'} for q in questions))
            fixture = smoke._fixture()
            workspace.write('plan.json', json.dumps(fixture['analysis_reference']))
            self.assertEqual(smoke.grade(workspace)['score'], 4)
            workspace.write('plan.json', json.dumps(fixture['analysis_broken']))
            self.assertEqual(smoke.grade(workspace)['score'], 0)

    def test_rejects_tampered_input_and_bad_submission(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = smoke.prepare(Path(tmp) / 'job')
            workspace.write('plan.json', '{"answers":{"unknown":"x"}}')
            with self.assertRaises(ValueError):
                smoke.grade(workspace)
            source = workspace.path / 'source.txt'
            source.chmod(0o600)
            source.write_text('altered')
            with self.assertRaises(TestFault):
                smoke.grade(workspace)

    def test_refuses_existing_or_repository_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileExistsError):
                smoke.prepare(Path(tmp))
            with self.assertRaises(RuntimeError):
                smoke.prepare(ROOT / 'never-create')


if __name__ == '__main__':
    unittest.main()
