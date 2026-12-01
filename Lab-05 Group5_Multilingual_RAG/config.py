from pathlib import Path
import os
ROOT = Path(__file__).resolve().parent
DOCUMENTS = ROOT / 'documents'
DB = ROOT / 'chroma_db'
RESULTS = ROOT / 'results'
BASE_MODEL = 'qwen3-embedding:0.6b'
MULTI_MODEL = 'bge-m3:latest'
LLM = os.getenv('RAG_LLM', 'llama3.2:3b')
OLLAMA = os.getenv('OLLAMA_URL', 'http://127.0.0.1:11434').rstrip('/')
METHODS = ('baseline', 'multilingual', 'translated')
LANGUAGES = {'en':'English', 'si':'Sinhala', 'ta':'Tamil'}
CHUNK_SIZE, OVERLAP, TOP_K = 700, 100, 5
CONTEXT_WINDOW = 3072
