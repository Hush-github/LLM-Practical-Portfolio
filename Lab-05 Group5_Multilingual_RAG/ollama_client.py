"""Small synchronous local API adapter, with explicit model unloading."""
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from config import OLLAMA, CONTEXT_WINDOW

def request(path, payload=None):
    data = None if payload is None else json.dumps(payload).encode('utf-8')
    req = Request(OLLAMA+path, data=data, headers={'Content-Type':'application/json'})
    try:
        with urlopen(req, timeout=600) as response:
            return json.load(response)
    except HTTPError as e:
        raise RuntimeError(f'Ollama HTTP {e.code}: {e.read().decode(errors="replace")}') from e
    except (URLError, TimeoutError) as e:
        raise RuntimeError(f'Ollama unavailable or timed out: {e}. Open Ollama and check your models/RAM.') from e

def models():
    return {m['name']:m.get('digest','') for m in request('/api/tags')['models']}

def embed(model, texts, keep_alive=0):
    result = request('/api/embed', {'model':model,'input':texts,'keep_alive':keep_alive,
        'truncate':False,'options':{'num_ctx':1024,'num_batch':64}})['embeddings']
    if len(result) != len(texts) or any(not v for v in result):
        raise RuntimeError('Embedding response was incomplete.')
    return result

def generate(model, prompt, system, limit=220):
    return request('/api/generate', {'model':model,'system':system,'prompt':prompt,
        'stream':False,'keep_alive':0,'options':{'temperature':0,'seed':42,
        'num_ctx':CONTEXT_WINDOW,'num_predict':limit,'num_batch':64}})['response'].strip()
