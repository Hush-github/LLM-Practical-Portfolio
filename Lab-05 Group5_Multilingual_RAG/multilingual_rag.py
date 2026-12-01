"""Advanced retrieval modes; independent of the Streamlit interface."""
from rag_pipeline import ask, model_for
from ingest import collection_for
from config import LLM

def multilingual_answer(chunks, question, language, method='multilingual', llm=LLM):
    collection=collection_for(chunks,model_for(method))
    return ask(collection,question,language,method,llm)
