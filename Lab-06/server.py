import secrets
from threading import Lock
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel, Field
from lab6 import config
from lab6.agent import run_agent

app = FastAPI(title='Intelligent University Assistant')
lock = Lock()


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    session: str = Field(min_length=1, max_length=200)


@app.get('/health')
def health():
    return {'status': 'ok'}


@app.post('/chat')
def chat(request: ChatRequest, x_bridge_token: str = Header(default='')):
    if not config.BRIDGE_TOKEN or not secrets.compare_digest(config.BRIDGE_TOKEN, x_bridge_token):
        raise HTTPException(status_code=401, detail='Configure the bridge token.')
    try:
        with lock:
            result = run_agent(request.message, 'university', request.session)
        return {'output': result}
    except Exception as exc:
        return {'output': f'Agent error: {exc}'}
