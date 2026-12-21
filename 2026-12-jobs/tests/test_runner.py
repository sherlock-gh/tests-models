import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('jobs_runner', ROOT / 'runner.py')
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)

STUB = '''#!/usr/bin/env python3
import json, os, pathlib, sqlite3, sys, time
cwd = pathlib.Path.cwd()
con = sqlite3.connect(os.environ['STUB_DB'])
sid = cwd.parent.name + '-' + cwd.name
con.execute('insert into sessions values (?,?,?,?,?,?,?)', (sid, None, time.time(), 10, int(os.environ.get('STUB_TOKENS', '20')), 3, str(cwd)))
con.execute('insert into messages values (?,?,?,?)', (sid, json.dumps([{'function': {'arguments': os.environ.get('STUB_CALL', 'ok')}}]), None, None))
con.commit(); con.close()
if os.environ.get('STUB_SLEEP'): time.sleep(30)
prompt = sys.argv[sys.argv.index('-q')+1]
if 'review.json as' in prompt: (cwd/'review.json').write_text('[]')
elif 'answer.py' in prompt: (cwd/'answer.py').write_text((cwd/'solution.py').read_text())
elif 'answer.json' in prompt: (cwd/'answer.json').write_text('{"answers":{}}')
elif 'answer.txt' in prompt: (cwd/'answer.txt').write_text('answer')
elif 'draft.txt' in prompt and 'profile.txt' not in prompt: (cwd/'draft.txt').write_text('draft')
elif 'profile.txt' in prompt: (cwd/'profile.txt').write_text((cwd/'draft.txt').read_text())
print('Session:        '+sid)
'''


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state = self.root / 'state.db'
        with sqlite3.connect(self.state) as con:
            con.executescript('create table sessions(id text, parent_session_id text, started_at real, input_tokens integer, output_tokens integer, reasoning_tokens integer, cwd text); create table messages(session_id text, tool_calls text, tool_name text, content text);')
        stub = self.root / 'hermes'
        stub.write_text(STUB); stub.chmod(0o755)
        self.stack = patch.multiple(runner, STATE=self.state, SPONSOR=self.root / 'sponsor')
        self.stack.start(); self.addCleanup(self.stack.stop)
        self.env = patch.dict(os.environ, {'PATH': str(self.root) + os.pathsep + os.environ['PATH'], 'STUB_DB': str(self.state)}, clear=False)
        self.env.start(); self.addCleanup(self.env.stop)
        (self.root / 'sponsor').mkdir()
        (self.root / 'sponsor/review-sieve.json').write_text(json.dumps({'status':'frozen','defects':['bug'], 'mappings':[{'location':'line','claim':'bug','defect':'bug'}]}))

    def test_all_kinds_with_stub_hermes(self):
        with patch.object(runner.checker, 'check_fix', return_value={'status':'checked','passed':True}):
            for kind, item in [('debugging','get_factors'), ('review','sieve'), ('analysis','will'), ('research','smoke'), ('writing','will')]:
                result = runner.job(self.root, kind, kind, item, runner.QWEN, {}, smoke=True)
                self.assertNotIn('error', result, result)
                self.assertTrue(all(s['tokens']['output'] == 20 for s in result['stages']))
        rows = (self.root / 'results.jsonl').read_text().splitlines()
        self.assertEqual(len(rows), 5)
        mapping = json.loads((self.root / 'packet-map.json').read_text())
        self.assertEqual(len(mapping), 2)
        for p in (self.root / 'packets').iterdir():
            self.assertNotIn(runner.QWEN, p.read_text())
        self.assertEqual((self.root/'writing/condenser/draft.txt').read_text(), 'draft')

    def test_descendant_tool_calls_are_scanned(self):
        with sqlite3.connect(self.state) as con:
            con.execute('insert into sessions values (?,?,?,?,?,?,?)', ('p',None,0,1,2,3,'x'))
            con.execute('insert into sessions values (?,?,?,?,?,?,?)', ('c','p',0,4,5,6,'y'))
            con.execute('insert into messages values (?,?,?,?)', ('c',json.dumps({'command':'cat '+str(runner.SPONSOR)}),None,None))
        tokens, hits, _ = runner.evidence('p')
        self.assertEqual(tokens['output'], 7)
        self.assertEqual(hits, [str(runner.SPONSOR)])

    def test_stall_and_token_backstop(self):
        for suffix, variables, expected in [('stall', {'STUB_SLEEP':'1'}, 'stall'), ('cap', {'STUB_SLEEP':'1', 'STUB_TOKENS':'300000'}, 'token_backstop')]:
            workspace = self.root / suffix
            workspace.mkdir()
            with patch.dict(os.environ, variables), patch.object(runner, 'STALL', 1):
                result = runner.run_agent(workspace, 'test', 'answer.txt', runner.QWEN)
            self.assertEqual(result['exit'], expected)

    def test_forbidden_tool_call_is_fault(self):
        with patch.dict(os.environ, {'STUB_CALL': str(runner.REPO)}), patch.object(runner.checker, 'check_fix', side_effect=AssertionError('must not grade')):
            result = runner.job(self.root, 'leak', 'debugging', 'get_factors', runner.QWEN, {}, smoke=True)
        self.assertIn('forbidden path', result['error'])


if __name__ == '__main__':
    unittest.main()
