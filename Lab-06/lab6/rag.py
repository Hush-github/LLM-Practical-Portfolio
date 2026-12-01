import json
import numpy as np
from . import config

INDEX = config.RUNTIME / 'rag_index.npz'
METADATA = config.RUNTIME / 'rag_metadata.json'


def embeddings():
    from langchain_ollama import OllamaEmbeddings
    return OllamaEmbeddings(model=config.EMBEDDING_MODEL, base_url=config.OLLAMA_URL)


def chunks(text, size=1200, overlap=200):
    text = ' '.join(text.split())
    for start in range(0, len(text), size-overlap):
        yield text[start:start+size]
        if start+size >= len(text):
            break


def documents():
    from pypdf import PdfReader
    for path in sorted(config.DATA.rglob('*')):
        if not path.is_file() or path.name.lower() == 'readme.md':
            continue
        if path.suffix.lower() == '.pdf':
            for number, page in enumerate(PdfReader(path).pages, 1):
                for chunk in chunks(page.extract_text() or ''):
                    yield {'source': str(path.relative_to(config.DATA)), 'page': number, 'text': chunk}
        elif path.suffix.lower() in ('.txt', '.md'):
            for chunk in chunks(path.read_text(encoding='utf-8')):
                yield {'source': str(path.relative_to(config.DATA)), 'page': None, 'text': chunk}


def unit_vectors(vectors):
    arr = np.asarray(vectors, dtype=np.float32)
    return arr / np.maximum(np.linalg.norm(arr, axis=-1, keepdims=True), 1e-12)


def build_index():
    records = list(documents())
    if not records:
        raise ValueError('No readable knowledge documents in data/. Add the Lab 5 handbook.')
    model = embeddings()
    vectors = []
    for i in range(0, len(records), 32):
        vectors.extend(model.embed_documents([r['text'] for r in records[i:i+32]]))
    np.savez_compressed(INDEX, vectors=unit_vectors(vectors))
    METADATA.write_text(json.dumps({'model': config.EMBEDDING_MODEL, 'records': records}, ensure_ascii=False), encoding='utf-8')
    return len(records)


def search_university_knowledge(query: str) -> str:
    """Search the indexed university handbook and return relevant excerpts with source pages."""
    if not INDEX.exists() or not METADATA.exists():
        return 'University knowledge index is unavailable. Add Lab 5 documents and run python build_index.py.'
    metadata = json.loads(METADATA.read_text(encoding='utf-8'))
    if metadata['model'] != config.EMBEDDING_MODEL:
        raise ValueError('Embedding model changed; rebuild the index.')
    with np.load(INDEX, allow_pickle=False) as index:
        vectors = index['vectors']
    query_vector = unit_vectors(embeddings().embed_query(query))
    scores = vectors @ query_vector
    records = metadata['records']
    result = []
    for i in np.argsort(scores)[::-1][:4]:
        item = records[int(i)]
        page = f', Page: {item["page"]}' if item['page'] else ''
        result.append(f'Source: {item["source"]}{page}\n{item["text"]}')
    return '\n\n'.join(result)
