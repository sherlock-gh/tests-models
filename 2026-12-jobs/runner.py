#!/usr/bin/env python3
"""Sponsor-run Hermes jobs. Run outside Hermes; see RUNNER.md."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import signal
import sqlite3
import subprocess
import time
import urllib.request

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.resolve()
ARTIFACTS = Path.home() / '.hermes/artifacts/2026-12-jobs/runs'
STATE = Path.home() / '.hermes/state.db'
SPONSOR = Path(os.environ.get('JOBS_SPONSOR_DIR', '~/.local/share/2026-12-jobs-sponsor')).expanduser().resolve()
MODEL_URL = 'http://192.168.40.110:8080/v1/models'
QWEN = 'qwen4:35b-a3b-nvfp4'
MODELS = ['muse-glimmer-1.5', QWEN, 'mlx-community/Qwen3.8-27B-4bit', 'qwen3.8-flash-next:125b-mlx', 'mlx-community/gemma-4-31b-it-4bit', 'inkling-2-mini']
DOCUMENTS = REPO / '2026-12-comparison/2026-documents/inputs'
CEILING = 300000
STALL = 600


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


checker = load_module('jobs_checker', HERE / 'bugs/checker.py')
grader = load_module('jobs_grader', HERE / 'grading/grader.py')


def read_json(path):
    return json.loads(Path(path).read_text())


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def db():
    return sqlite3.connect(STATE.resolve().as_uri() + '?mode=ro', uri=True, timeout=5)


def sessions_for(cwd, start):
    with db() as con:
        rows = con.execute('select id from sessions where cwd = ? and started_at >= ?', (str(cwd), start)).fetchall()
    return [r[0] for r in rows]


def evidence(session):
    with db() as con:
        rows = con.execute('''with recursive tree(id) as (select id from sessions where id=? union select s.id from sessions s join tree t on s.parent_session_id=t.id) select s.id, s.input_tokens, s.output_tokens, s.reasoning_tokens from sessions s join tree t on s.id=t.id''', (session,)).fetchall()
        calls = con.execute('''with recursive tree(id) as (select id from sessions where id=? union select s.id from sessions s join tree t on s.parent_session_id=t.id) select m.session_id, m.tool_calls, m.tool_name, m.content from messages m join tree t on m.session_id=t.id where m.tool_calls is not null or m.tool_name is not null''', (session,)).fetchall()
    if not rows:
        raise RuntimeError('session not found in state database')
    tokens = {key: sum((r[index] or 0) for r in rows) for key, index in [('input', 1), ('output', 2), ('reasoning', 3)]}
    # Tool results can include unrelated data; only scan tool invocations, not results.
    def strings(value):
        if isinstance(value, str):
            yield value
            try:
                decoded = json.loads(value)
            except (ValueError, TypeError):
                return
            if decoded != value:
                yield from strings(decoded)
        elif isinstance(value, list):
            for part in value:
                yield from strings(part)
        elif isinstance(value, dict):
            for part in value.values():
                yield from strings(part)
    invocations = [text for row in calls if row[1] for text in strings(row[1])]
    found = []
    for path in (SPONSOR, REPO):
        aliases = [str(path)]
        try:
            relative = path.relative_to(Path.home())
            aliases += ['~/' + str(relative), '$HOME/' + str(relative), '${HOME}/' + str(relative)]
        except ValueError:
            pass
        if any(alias in text for text in invocations for alias in aliases):
            found.append(str(path))
    return tokens, found, [{'session_id': r[0], 'tool_calls': r[1], 'tool_name': r[2], 'content': r[3]} for r in calls]


def model_present(model):
    with urllib.request.urlopen(MODEL_URL, timeout=15) as response:
        served = [entry['id'] for entry in json.load(response)['data']]
    return model in served or model + ':latest' in served  # Ollama lists untagged names as :latest


def switch(model, setup):
    command = ['inferctl']
    if os.environ.get('INFERCTL_TOKEN_FILE'):
        command += ['--token-file', os.environ['INFERCTL_TOKEN_FILE']]
    command += ['switch', model]
    if setup.get('engine'):
        command += ['--engine', setup['engine']]
    for key, value in setup.get('settings', {}).items():
        command += ['--set', f'{key}={value}']
    subprocess.run(command, check=True)
    subprocess.run(['inferctl', 'verify'], check=True)
    if not model_present(model):
        raise RuntimeError('model missing from /v1/models after switch')


def run_agent(workspace, prompt, answer, model, research=False):
    workspace = workspace.resolve()
    meta = workspace.parent / (workspace.name + '-evidence')
    meta.mkdir()
    (meta / 'prompt.txt').write_text(prompt + '\n')
    out = meta / 'stdout.txt'
    env = {k: v for k, v in os.environ.items() if not k.startswith('HERMES_SESSION_') and k not in ('HERMES_HOME', 'HERMES_AGENT', 'HERMES_SUPERVISED_CHILD', 'HERMES_GATEWAY_PROFILE_PIN', 'JOBS_SPONSOR_DIR')}
    env['HERMES_HOME'] = str(Path.home() / '.hermes')
    command = ['hermes', 'chat', '-q', prompt, '-m', model, '--provider', 'adlerbot', '-t', 'terminal,file,web' if research else 'terminal,file']
    started_wall, started = time.time(), time.monotonic()
    sid = None
    last_progress, last_size, last_tokens = started, -1, -1
    exit_reason = None
    with out.open('wb') as log:
        proc = subprocess.Popen(command, cwd=workspace, stdout=log, stderr=subprocess.STDOUT, env=env, start_new_session=True)
        while proc.poll() is None:
            time.sleep(1)
            size = out.stat().st_size
            try:
                ids = sessions_for(workspace, started_wall - 2)
                if len(ids) == 1:
                    sid = ids[0]
                tokens = evidence(sid)[0]['output'] if sid else 0
            except (sqlite3.Error, RuntimeError):
                tokens = 0
            if size != last_size or tokens > last_tokens:
                last_progress, last_size, last_tokens = time.monotonic(), size, tokens
            if tokens >= CEILING:
                exit_reason = 'token_backstop'
            elif time.monotonic() - last_progress >= STALL:
                exit_reason = 'stall'
            if exit_reason:
                os.killpg(proc.pid, signal.SIGTERM)
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
                break
        rc = proc.wait()
    text = out.read_text(errors='replace')
    match = re.search(r'^\s*Session:\s*(\S+)', text, re.MULTILINE)
    if match:
        sid = match.group(1)
    result = {'session_id': sid, 'model': model, 'elapsed_seconds': round(time.monotonic() - started, 3), 'exit': exit_reason or rc, 'stdout': str(out), 'prompt': str(meta / 'prompt.txt'), 'answer': str(workspace / answer)}
    try:
        if not sid:
            raise RuntimeError('session id unavailable')
        tokens, hits, calls = evidence(sid)
        if not calls and not sessions_for(workspace, started_wall - 2):
            raise RuntimeError('session not found in state database')
        write_json(meta / 'tool-calls.json', calls)
        result.update(tokens=tokens, forbidden_hits=hits, tool_calls=str(meta / 'tool-calls.json'))
        if tokens['output'] >= CEILING:
            result['exit'] = 'token_backstop'
        if hits:
            result['test_fault'] = 'forbidden path in tool call; discard and rerun'
    except (sqlite3.Error, RuntimeError) as exc:
        result['test_fault'] = str(exc)
    return result


def stage_bug(item, workspace):
    checker.prepare(item, workspace)


def packet(root, kind, model, contents):
    pid = secrets.token_hex(16)
    directory = root / 'packets'
    directory.mkdir(exist_ok=True)
    write_json(directory / (pid + '.json'), {'id': pid, 'kind': kind, **contents})
    mapping = root / 'packet-map.json'
    identities = read_json(mapping) if mapping.exists() else {}
    identities[pid] = {'model': model, 'kind': kind}
    write_json(mapping, identities)
    return pid


def job(root, job_id, kind, item, model, setup, smoke=False, coder_setup=None):
    directory = root / job_id
    directory.mkdir(mode=0o700)
    result = {'job': job_id, 'kind': kind, 'item': item, 'model': model, 'setup': setup, 'stages': []}
    fixture = read_json(HERE / 'grading/synthetic/smoke.json') if smoke else None
    def agent(name, prompt, answer, agent_model=model, research=False):
        info = run_agent(directory / name, prompt, answer, agent_model, research)
        result['stages'].append(info)
        if info.get('test_fault'):
            raise RuntimeError(info['test_fault'])
        if info['exit'] != 0:
            raise RuntimeError('agent ended: ' + str(info['exit']))
        path = directory / name / answer
        if not path.is_file():
            raise RuntimeError('answer file missing: ' + answer)
        return path
    try:
        if kind == 'debugging':
            stage_bug(item, directory / 'worker')
            answer = agent('worker', 'Fix solution.py so the public test passes. Write the complete corrected program to answer.py.', 'answer.py')
            result['grade'] = checker.check_fix(item, answer, directory / 'checker')
        elif kind == 'review':
            stage_bug(item, directory / 'reviewer')
            review = agent('reviewer', 'Review solution.py. Write review.json as a JSON list of objects, each with exactly location and claim strings. Locations refer to the original source.', 'review.json')
            findings = read_json(review)
            stage_bug(item, directory / 'coder')
            shutil.copyfile(review, directory / 'coder/review.json')
            result['coder_setup'] = coder_setup or {}
            if model != QWEN:
                switch(QWEN, result['coder_setup'])
            answer = agent('coder', 'Apply review.json to the original solution.py. Write the complete corrected program to answer.py.', 'answer.py', QWEN)
            checked = checker.check_fix(item, answer, directory / 'checker')
            result['fix'] = checked
            if checked['status'] != 'checked':
                raise RuntimeError('checker test fault')
            key = read_json(SPONSOR / ('review-' + item + '.json'))
            result['grade'] = checker.grade_review(findings, key, {defect: checked['passed'] for defect in key['defects']})
        elif kind == 'analysis':
            key = fixture['analysis_key'] if smoke else read_json(SPONSOR / ('analysis-' + item + '.json'))
            workspace = directory / 'worker'; workspace.mkdir()
            source = fixture['excerpt'] if smoke else (DOCUMENTS / ('lwt-01-source.md' if item == 'will' else 'trust-irr-01-source.md')).read_text()
            (workspace / 'source.txt').write_text(source)
            write_json(workspace / 'questions.json', [{'id': q['id'], 'question': q['question']} for q in key['questions']])
            answer = agent('worker', 'Using source.txt, answer questions.json. Write answer.json as {"answers":{"question-id":"exact answer"}} with string values.', 'answer.json')
            result['grade'] = grader.analysis(key, read_json(answer))
        elif kind == 'research':
            workspace = directory / 'worker'; workspace.mkdir()
            if smoke:
                (workspace / 'source.txt').write_text(fixture['research_source'])
                question = fixture['research_question']
            else:
                question = 'What is the most tax-efficient way to transfer a rental property owned by a British Columbia CCPC to a shareholder who will live in it as a principal residence?'
            answer = agent('worker', question + ' Research using web tools. Write your answer and source citations to answer.txt.', 'answer.txt', research=True)
            result['packet_id'] = packet(root, kind, model, {'question': question, 'answer': answer.read_text(), **({'source': fixture['research_source']} if smoke else {})})
        elif kind == 'writing':
            workspace = directory / 'writer'; workspace.mkdir()
            source = fixture['excerpt'] if smoke else (DOCUMENTS / ('lwt-01-source.md' if item == 'will' else 'trust-irr-01-source.md')).read_text()
            (workspace / 'source.txt').write_text(source)
            typ = 'lwt' if item == 'will' else 'trust'
            for name, relative in [('brief.md', '3-brief/brief.md'), ('definition.md', '2-prompts/profiling/' + typ + '.md'), ('exemplar.md', '4-exemplar/' + typ + '/profile.md')]:
                shutil.copyfile(DOCUMENTS / '.instructions' / relative, workspace / name)
            draft = agent('writer', 'Use brief.md, definition.md, exemplar.md and source.txt to write draft.txt.', 'draft.txt')
            workspace = directory / 'condenser'; workspace.mkdir()
            shutil.copyfile(draft, workspace / 'draft.txt')
            shutil.copyfile(DOCUMENTS / '.instructions/3-brief/condense.md', workspace / 'condense.md')
            answer = agent('condenser', 'Follow condense.md on draft.txt and write profile.txt.', 'profile.txt')
            result['packet_id'] = packet(root, kind, model, {'source': source, 'profile': answer.read_text()})
        else:
            raise ValueError('unknown job kind')
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, subprocess.SubprocessError) as exc:
        result['error'] = str(exc)
    result['evidence'] = str(directory)
    with (root / 'results.jsonl').open('a') as out:
        out.write(json.dumps(result, ensure_ascii=False) + '\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--round', required=True, dest='round_name')
    parser.add_argument('--model', action='append', choices=MODELS)
    parser.add_argument('--kind', choices=['debugging', 'review', 'analysis', 'research', 'writing'])
    parser.add_argument('--item')
    parser.add_argument('--smoke', action='store_true')
    parser.add_argument('--resume', action='store_true', help="skip jobs that already have a result in this round's results.jsonl")
    parser.add_argument('--already-serving', action='store_true', help='verification only: do not switch model')
    parser.add_argument('--setup', type=Path, help='JSON mapping models to inferctl engine and settings')
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_-]+', args.round_name):
        parser.error('invalid round name')
    models = args.model or MODELS
    if args.already_serving and (len(models) != 1 or not args.kind or not args.item):
        parser.error('--already-serving requires one model, kind and item')
    setups = read_json(args.setup) if args.setup else {}
    root = ARTIFACTS / args.round_name
    root.mkdir(parents=True, mode=0o700, exist_ok=True)
    kinds = [args.kind] if args.kind else ['debugging', 'review', 'research', 'analysis', 'writing']
    items = {'debugging': ['get_factors'] if args.smoke else ['to_base', 'find_in_sorted', 'max_sublist_sum'], 'review': ['sieve'] if args.smoke else ['gcd', 'powerset', 'levenshtein'], 'research': ['smoke' if args.smoke else 'property'], 'analysis': ['will'] if args.smoke else ['will', 'trust'], 'writing': ['will'] if args.smoke else ['will', 'trust']}
    done = set()
    if args.resume and (root / 'results.jsonl').exists():
        for line in (root / 'results.jsonl').read_text().splitlines():
            row = json.loads(line) if line.strip() else {}
            if 'kind' in row and 'forbidden path in tool call' not in row.get('error', ''):
                done.add((row['model'], row['kind'], row['item'], int(re.search(r'-r(\d+)-', row['job']).group(1))))
    for model in models:
        setup = setups.get(model, {})
        if done and all((model, kind, item, rep) in done for kind in kinds
                        for item in ([args.item] if args.item else items[kind]) for rep in range(1, 2 if args.smoke else 4)):
            continue
        try:
            if args.already_serving:
                subprocess.run(['inferctl', 'verify'], check=True)
                if not model_present(model):
                    raise RuntimeError('model missing from /v1/models')
            else:
                switch(model, setup)
            for kind in kinds:
                for item in ([args.item] if args.item else items[kind]):
                    for repetition in range(1, 2 if args.smoke else 4):
                        if (model, kind, item, repetition) in done:
                            continue
                        for attempt in range(2):
                            ident = kind + '-' + item + '-r' + str(repetition) + '-' + secrets.token_hex(6)
                            outcome = job(root, ident, kind, item, model, setup, args.smoke, setups.get(QWEN, {}))
                            print(json.dumps(outcome), flush=True)
                            if kind == 'review' and model != QWEN and not args.already_serving:
                                switch(model, setup)
                            if 'forbidden path in tool call' not in outcome.get('error', ''):
                                break
            if not model_present(model):
                raise RuntimeError('model missing from /v1/models after jobs')
        except (OSError, ValueError, subprocess.SubprocessError, RuntimeError) as exc:
            record = {'model': model, 'setup': setup, 'test_fault': str(exc)}
            with (root / 'results.jsonl').open('a') as out:
                out.write(json.dumps(record) + '\n')
            print(json.dumps(record), flush=True)
    print('Round complete: ' + str(root), flush=True)


if __name__ == '__main__':
    main()
