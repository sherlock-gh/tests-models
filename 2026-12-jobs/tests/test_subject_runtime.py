import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

PATH = Path(__file__).resolve().parents[1] / 'subject_runtime.py'
spec = importlib.util.spec_from_file_location('subject_runtime', PATH)
subject = importlib.util.module_from_spec(spec)
spec.loader.exec_module(subject)


class AdmissionTests(unittest.TestCase):
    def test_real_path_fails_before_host_or_worker(self):
        with patch.object(subject.gates, 'controller', side_effect=AssertionError('host access')), \
             patch.object(subject.gates, 'telemetry', side_effect=AssertionError('host access')), \
             patch('subprocess.Popen', side_effect=AssertionError('worker launch')), \
             patch('socket.socket', side_effect=AssertionError('network')):
            with self.assertRaisesRegex(subject.Blocked, 'isolated Hermes broker'):
                subject.run_real()

    def test_identity_fails_closed(self):
        text = 'model: example\nengine: mlx\npid: 123\n'
        self.assertEqual(subject.validate_identity(text, 'example', 'mlx')['pid'], 123)
        with self.assertRaises(subject.Blocked):
            subject.validate_identity(text, 'other', 'mlx')
        with self.assertRaises(subject.Blocked):
            subject.validate_identity(text, 'example', 'ollama')
        with self.assertRaises(RuntimeError):
            subject.validate_identity('model: example\n', 'example', 'mlx')

    def test_tuning_uses_test3_validation(self):
        setup = {'context': {'context_length': 4096}, 'thinking': {},
                 'sampling': {'temperature': 0.7}, 'session': {}, 'subagents': {}}
        options = {'agent_parameters': ['temperature'], 'config_parameters': ['context_length']}
        self.assertEqual(subject.validate_setup(setup, options), {'temperature': 0.7})
        setup['sampling']['invented'] = 1
        with self.assertRaises(RuntimeError):
            subject.validate_setup(setup, options)


if __name__ == '__main__':
    unittest.main()
