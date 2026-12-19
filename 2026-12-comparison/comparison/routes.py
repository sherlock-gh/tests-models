"""Per-model endpoints; Glimmer's owner-managed server bypasses inferctl."""
import json
from urllib.request import urlopen

from comparison.qwen4_shim import route as shim_route

GLIMMER = 'hf.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF:Q4_K_M'
GLIMMER_URL = 'http://192.168.40.110:18081/v1'


def glimmer_identity():
    with urlopen(GLIMMER_URL + '/models', timeout=30) as response:
        state = json.load(response)
    rows = state.get('data', [])
    if len(rows) != 1 or not rows[0].get('id') or rows[0].get('owned_by') != 'llamacpp':
        raise RuntimeError('Expected one owner-managed llama.cpp model')
    row = rows[0]
    meta = row.get('meta', {})
    return dict(model=GLIMMER, served_model=row['id'], engine='llamacpp', pid=None,
                n_params=meta.get('n_params'), size=meta.get('size'), ftype=meta.get('ftype'),
                loaded_num_ctx=meta.get('n_ctx'),
                base_url=GLIMMER_URL, raw=state)


def route(runtime, model):
    if model == GLIMMER:
        identity = glimmer_identity()
        return dict(runtime, base_url=GLIMMER_URL, served_model=identity['served_model'],
                    api_mode='chat_completions')
    return shim_route(runtime, model)
