"""Glimmer-only manifest preparation; inference stays in comparison.tuning."""
import argparse
import json
import subprocess

from comparison import tuning
from comparison.routes import GLIMMER

ROOT = tuning.ARTIFACTS / 'tuning-glimmer-20261219'
CARD = 'https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B#best-practices'


def manifest():
    options = dict(
        context=[{'context_length': 65536}],
        thinking=[{'request_overrides': {'extra_body': {
            'chat_template_kwargs': {'reasoning_effort': effort},
            'reasoning_format': 'deepseek'}}}
            for effort in ('low', 'medium', 'high', 'xhigh')],
        sampling=[{'request_overrides': {'temperature': 1.0, 'top_p': 0.95,
                                         'extra_body': {'top_k': 64}}}],
        session=[{}], subagents=[{}])
    setups = tuning.candidates(options)
    probes = {}
    for setup in setups:
        thinking = setup['thinking']['request_overrides']['extra_body']
        probes[tuning.fingerprint(setup)] = dict(temperature=1.0, top_p=0.95,
                                               top_k=64, **thinking)
    return {'routes': {GLIMMER: {
        'hard_limit': None, 'request_limit': 65536, 'options': options,
        'sources': {axis: [{'value': value, 'source': (
            CARD if axis in ('thinking', 'sampling') else
            'Owner-managed llama.cpp /v1/models meta.n_ctx=65536; existing broker surface')}
            for value in values] for axis, values in options.items()},
        'probe_overrides': probes}}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--validate-only', action='store_true')
    args = parser.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    path = ROOT / 'manifest.json'
    proposed = manifest()
    if path.exists() and json.loads(path.read_text()) != proposed:
        raise SystemExit('Refusing to overwrite a different manifest')
    tuning.dump(path, proposed)
    runtime = json.loads(subprocess.check_output(
        [str(tuning.REPO / 'bin/hermes-runtime'), 'comparison.runtime', '--describe-options'],
        text=True))
    checked = tuning.checked_manifest(path, runtime, (GLIMMER,))
    print('Validated without inference:', checked['routes'][GLIMMER]['setup_count'],
          'candidates: low medium high xhigh', flush=True)
    if not args.validate_only:
        import sys
        sys.argv = ['comparison.tuning', '--manifest', str(path), '--artifacts', str(ROOT),
                    '--subject', GLIMMER]
        tuning.main()


if __name__ == '__main__':
    main()
