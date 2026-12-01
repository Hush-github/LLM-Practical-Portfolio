import streamlit as st
from config import LLM, LANGUAGES, METHODS
from ingest import read_files, extract, collection_for
from rag_pipeline import ask, model_for
from ollama_client import models

st.set_page_config(page_title='Multilingual University AI Assistant',page_icon='🎓',layout='wide')
st.title('Multilingual University AI Assistant')
st.caption('PUSL 3205 · Group 5 | English · සිංහල · தமிழ்')
labels={'baseline':'Baseline · Qwen3 direct','multilingual':'Multilingual · BGE-M3 direct','translated':'Translation-assisted · Qwen3'}
with st.sidebar:
    st.header('Knowledge base')
    include=st.checkbox('Include bundled fictional demo PDFs',value=True)
    uploads=st.file_uploader('Upload additional searchable PDFs',type=['pdf'],accept_multiple_files=True)
    method=st.radio('Retrieval method',METHODS,format_func=labels.get)
    lang=st.radio('Question / answer language',list(LANGUAGES),format_func=LANGUAGES.get)
    llm=st.selectbox('Generator (1B is a fallback, not the prescribed model)',list(dict.fromkeys([LLM,'llama3.2:3b','llama3.2:1b'])))
    retrieval_only=st.checkbox('Evidence only (no answer generation)')
    if st.button('Check Ollama'):
        try: st.success(', '.join(models()) or 'No models installed')
        except Exception as e: st.error(str(e))
    if st.button('Clear conversation'): st.session_state.messages=[]
files=(read_files() if include else [])+[(u.name,u.getvalue()) for u in uploads]
if sum(len(b) for _,b in files)>30*1024*1024:
    st.error('Total PDF size must be 30 MB or less.'); st.stop()
if len({name for name,_ in files})!=len(files):
    st.error('Rename duplicate PDF filenames so sources remain unambiguous.'); st.stop()
import hashlib
signature=tuple((n,hashlib.sha256(b).hexdigest()) for n,b in files)
if st.session_state.get('signature')!=signature:
    st.session_state.signature=signature; st.session_state.messages=[]; st.session_state.pop('chunks',None)
if 'messages' not in st.session_state: st.session_state.messages=[]
if include: st.info('Bundled documents describe a fictional university; they are not official policies.')
if not files: st.warning('Upload PDFs or enable demo documents.'); st.stop()
if 'chunks' not in st.session_state:
    try: st.session_state.chunks,st.session_state.warnings=extract(files)
    except Exception as e: st.error(str(e)); st.stop()
with st.sidebar:
    st.caption(f'{len(files)} PDFs · {len(st.session_state.chunks)} searchable chunks')
    for w in st.session_state.warnings[:10]: st.warning(w)

def render(result):
    st.write(result['answer'] or 'Evidence-only mode: inspect retrieved passages below.')
    st.caption(f"{result['method']} | {result['language']} | {result['total_s']:.2f} s (excludes indexing)")
    if result['method']=='translated': st.write('Query used:',result['query_used'])
    with st.expander('Retrieved evidence and page references'):
        for i,h in enumerate(result['hits'],1):
            st.write(f"[{i}] {h['source']} · page {h['page']} · cosine distance {h['distance']:.3f}")
            st.text(h['text'])
for item in st.session_state.messages:
    with st.chat_message('user'): st.write(item['question'])
    with st.chat_message('assistant'): render(item)
if q:=st.chat_input('Ask a question about the PDFs',max_chars=1000):
    with st.chat_message('user'): st.write(q)
    with st.chat_message('assistant'):
        try:
            with st.spinner('Indexing if needed, retrieving and generating locally…'):
                col=collection_for(st.session_state.chunks,model_for(method))
                result=ask(col,q,lang,method,llm,retrieval_only)
            result.update(question=q,method=method,language=LANGUAGES[lang]); render(result)
            st.session_state.messages.append(result)
        except Exception as e: st.error(f'{e}\n\nCheck README troubleshooting. No answer was recorded.')
