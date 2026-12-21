import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('jobs_runner', ROOT / 'runner.py')
assert spec is not None and spec.loader is not None
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class StubPaths(unittest.TestCase):
    def test_all_paths_are_isolated_and_ungraded(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(runner, 'ARTIFACTS', Path(tmp)), \
             patch('socket.socket', side_effect=AssertionError('network forbidden')):
            run = runner.run()
            other = runner.run()
            self.assertNotEqual(run, other)
            summary = json.loads((run / 'summary.json').read_text())
            self.assertEqual(set(summary['kinds']), {'debugging', 'review', 'analysis', 'research', 'writing'})
            self.assertIsNone(summary['scores'])
            self.assertEqual(summary['outcome'], 'not_classified')
            workspaces = list(run.glob('*/*/workspace'))
            self.assertEqual(len(workspaces), 7)
            for workspace in workspaces:
                self.assertFalse(any('key' in p.name for p in workspace.iterdir()))
            questions = json.loads((run / 'analysis/worker/workspace/questions.json').read_text())
            self.assertTrue(all(set(q) == {'id', 'question'} for q in questions))
            reviewer = run / 'review/reviewer/workspace'
            coder = run / 'review/coder/workspace'
            self.assertEqual((reviewer / 'solution.py').read_text(), (coder / 'solution.py').read_text())
            self.assertEqual((coder / 'review.json').read_text(), (run / 'review/reviewer/output.txt').read_text())
            self.assertEqual((run / 'writing/condenser/workspace/draft.txt').read_text(),
                             (run / 'writing/writer/output.txt').read_text())
            mapping = json.loads((run / 'identity-map-private.json').read_text())
            packets = list((run / 'blind-packets').glob('*.json'))
            self.assertEqual(len(packets), 3)
            for p in packets:
                data = json.loads(p.read_text())
                self.assertIn(data['packet_id'], mapping)
                self.assertNotIn('backend', data)
                self.assertNotIn(str(run), p.read_text())


if __name__ == '__main__':
    unittest.main()
