import os
from pathlib import Path
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')


def path_setting(key, default):
    path = Path(os.getenv(key, default)).expanduser()
    return (ROOT / path).resolve()


MODEL = os.getenv('OLLAMA_MODEL', 'llama3.2:3b')
OLLAMA_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'qwen3-embedding:0.6b')
TZ = ZoneInfo(os.getenv('TIMEZONE', 'Asia/Colombo'))
WORKSPACE = path_setting('WORKSPACE_DIR', 'workspace')
DATA = ROOT / 'data'
RUNTIME = ROOT / 'runtime'
RUNTIME.mkdir(exist_ok=True)
DB = RUNTIME / 'memory.sqlite3'
CREDENTIALS = path_setting('GOOGLE_CREDENTIALS', 'credentials.json')
TOKEN = path_setting('GOOGLE_TOKEN', 'token.json')
CALENDAR_ID = os.getenv('GOOGLE_CALENDAR_ID', 'primary')
SHEET_ID = os.getenv('GOOGLE_SPREADSHEET_ID', '')
SHEET_TAB = os.getenv('GOOGLE_SHEET_TAB', 'Students')
BRIDGE_TOKEN = os.getenv('BRIDGE_TOKEN', '')
