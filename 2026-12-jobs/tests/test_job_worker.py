import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('job_worker', HERE / 'job_worker.py')
worker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(worker)
from comparison.isolation import Workspace, TestFault
from comparison.runtime import Broker


class Recorder:
    def __init__(self, root):
        self.root = root
        self.events = []

    def event(self, kind, **data):
        self.events.append((kind, data))


class FakePilot:
    def __init__(self):
        self.current = {'model': 'example', 'identity': {'model': 'example'}}
        self.call = None

    def launch(self, *args):
        self.call = args
        return {'outcome': 'pass'}


class JobWorkerTests(unittest.TestCase):
    def test_all_stages_use_real_comparison_broker_and_fresh_snapshots(self):
        with tempfile.TemporaryDirectory() as tmp:
            for kind, stages in worker.STAGES.items():
                for stage in stages:
                    root = Path(tmp) / (kind + '-' + stage)
                    config = worker.prepare(root, kind, stage, 'example', {},
                                            {'input.txt': 'public'}, 'Do the job.')
                    workspace = Workspace(root / 'workspaces', config['start'], ['plan.json'])
                    recorder = Recorder(root)
                    broker = Broker(workspace, config, recorder)
                    self.assertEqual(broker.call('bench_read', {'path': 'input.txt'}), {'text': 'public'})
                    self.assertTrue(broker.call('bench_write', {'path': 'plan.json',
                                     'text': '{"answer":"ok"}'})['written'])
                    self.assertTrue(broker.call('bench_write', {'path': 'input.txt',
                                     'text': 'changed'})['rejected'])
                    workspace.collect(root / 'collected')
                    self.assertEqual(worker.submission(root), {'answer': 'ok'})
                    self.assertEqual(len(recorder.events), 3)

    def test_monitored_launch_uses_exact_worker(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'stage'
            worker.prepare(root, 'analysis', 'worker', 'example', {}, {'input': 'x'}, 'Answer')
            pilot = FakePilot()
            self.assertEqual(worker.launch(pilot, root, 'attempt')['outcome'], 'pass')
            command, launch_root, route, attempt = pilot.call
            self.assertEqual(command, [str(worker.COMPARISON / 'bin/hermes-runtime'),
                                       'comparison.runtime', str(root / 'config.json')])
            self.assertEqual(route, {'hard_limit': 300000})
            self.assertEqual(attempt, 'attempt')
            pilot.current = None
            with self.assertRaises(TestFault):
                worker.launch(pilot, root, 'attempt')

    def test_rejects_unsafe_inputs_and_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'stage'
            with self.assertRaises(ValueError):
                worker.prepare(root, 'analysis', 'worker', 'example', {}, {'../key': 'x'}, 'x')
            worker.prepare(root, 'analysis', 'worker', 'example', {}, {'input': 'x'}, 'x')
            with self.assertRaises(FileExistsError):
                worker.prepare(root, 'analysis', 'worker', 'example', {}, {'input': 'x'}, 'x')
            with self.assertRaises(ValueError):
                worker.prepare(Path(tmp) / 'other', 'review', 'writer', 'example', {}, {'a': 'b'}, 'x')


if __name__ == '__main__':
    unittest.main()
