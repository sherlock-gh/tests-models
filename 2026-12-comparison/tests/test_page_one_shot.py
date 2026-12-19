"""Runner publication must work without a background renderer."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from comparison import controls, page
from comparison.runner import Journal, Runner


class OneShotPageTests(unittest.TestCase):
    def test_controls_render_start_graded_cell_and_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = root / 'controls-example'
            trial = run / 'trial-0000'
            trial.mkdir(parents=True)
            cell = dict(cell_id='cell', attempt_id='cell:1', model='control',
                        family='C', level=1, replicate=1, route='subscription', retry=0)
            (run / 'manifest.json').write_text(json.dumps({'cells': [cell]}))
            (trial / 'classification.json').write_text(json.dumps({'status': 'pass'}))
            runner = Runner(Journal(run / 'journal.jsonl'))
            runner.enqueue([cell])
            states = []

            def render():
                state = runner.state()['cells']['cell']['state']
                states.append(state)
                return '<!doctype html><title>' + state + '</title>'

            repo = root / '2026-12-comparison'
            site = root / 'docs' / repo.name
            with patch.object(page, 'ARTIFACTS', root), patch.object(page, 'REPO', repo), \
                    patch.object(page, 'render', side_effect=render):
                controls.execute(run)
            self.assertEqual(states, ['queued', 'provisional', 'provisional'])
            self.assertEqual((site / 'index.html').read_text(),
                             '<!doctype html><title>provisional</title>')
            self.assertFalse((site / 'index.html.tmp').exists())
            self.assertEqual({p.name for p in site.iterdir()},
                             {'index.html', 'render.lock'})
