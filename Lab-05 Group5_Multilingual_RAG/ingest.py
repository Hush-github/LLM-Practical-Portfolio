"""Page-preserving extraction, LangChain chunking, model-specific Chroma indexes."""
import hashlib, json
from pathlib import Path
from dataclasses import dataclass
from config import DOCUMENTS, DB, CHUNK_SIZE, OVERLAP, BASE_MODEL, MULTI_MODEL
from ollama_client import embed, models

@dataclass(frozen=True)
class Chunk:
    id: str
    text: str
    source: str
    page: int


def read_files(folder=DOCUMENTS):
    return [(p.name,p.read_bytes()) for p in sorted(Path(folder).glob('*.pdf'))]


def extract(files):
    import fitz
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=OVERLAP)
    chunks, warnings, seen = [], [], set()
    for name, data in files:
        digest = hashlib.sha256(data).hexdigest()
        if (name,digest) in seen: continue
        seen.add((name,digest))
        with fitz.open(stream=data, filetype='pdf') as doc:
            if doc.needs_pass: raise ValueError(f'{name}: password-protected PDF')
            if len(doc)>250: raise ValueError(f'{name}: maximum 250 pages per PDF')
            for i,page in enumerate(doc,1):
                text = ' '.join(page.get_text(sort=True).split())
                if not text:
                    warnings.append(f'{name}, page {i}: no extractable text (OCR not supported).'); continue
                for j,part in enumerate(splitter.split_text(text)):
                    ident = hashlib.sha256(f'{name}:{digest}:{i}:{j}'.encode()).hexdigest()
                    chunks.append(Chunk(ident,part,name,i))
    if not chunks: raise ValueError('No searchable PDF text found.')
    return chunks,warnings


def index_key(chunks, model, digest):
    raw=json.dumps([model,digest,CHUNK_SIZE,OVERLAP,[(c.id,c.text) for c in chunks]],ensure_ascii=False)
    return 'rag_'+hashlib.sha256(raw.encode()).hexdigest()[:40]


def collection_for(chunks, model, progress=lambda x:None):
    import chromadb
    from chromadb.config import Settings
    digests=models()
    if model not in digests: raise RuntimeError(f'Model missing: run ollama pull {model}')
    client=chromadb.PersistentClient(path=str(DB),settings=Settings(anonymized_telemetry=False))
    key=index_key(chunks,model,digests[model])
    col=client.get_or_create_collection(key,embedding_function=None,metadata={'hnsw:space':'cosine'})
    if col.count()==len(chunks): return col
    # Remove incomplete prior index, rather than mixing partial results.
    if col.count():
        client.delete_collection(key)
        col=client.get_or_create_collection(key,embedding_function=None,metadata={'hnsw:space':'cosine'})
    for offset in range(0,len(chunks),8):
        batch=chunks[offset:offset+8]
        vectors=embed(model,[c.text for c in batch],keep_alive=0 if offset+8>=len(chunks) else '2m')
        col.add(ids=[c.id for c in batch],embeddings=vectors,documents=[c.text for c in batch],
                metadatas=[{'source':c.source,'page':c.page} for c in batch])
        progress(min(offset+len(batch),len(chunks))/len(chunks))
    return col

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--both',action='store_true'); a=p.parse_args()
    chunks,warnings=extract(read_files()); print(f'{len(chunks)} chunks; {len(warnings)} warnings')
    for warning in warnings: print(warning)
    for model in ([BASE_MODEL,MULTI_MODEL] if a.both else [BASE_MODEL]):
        collection_for(chunks,model,lambda x:print(f'{model}: {x:.0%}')); print('Indexed:',model)
