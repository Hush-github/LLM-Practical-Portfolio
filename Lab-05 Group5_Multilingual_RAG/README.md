# Multilingual University AI Assistant | PUSL 3205 Group 5

**Status:** implemented source package; local model experiments must be run. Bundled corpus is fictional, not a real institution's policy. No model performance numbers are fabricated. The supplied technical report is a draft pending real measurements and group review.

## 1. Windows setup
1. Extract the ZIP to a short path such as `C:\RAG\Group5_Multilingual_RAG`.
2. Install Python 3.12 (https://www.python.org/downloads/) and Ollama (https://ollama.com/download/windows); launch Ollama. Close heavy applications. Use a university lab PC if the 4 GB machine cannot run the models.
3. Double-click `setup.bat`. It creates `rag_env`, installs the minimal Python stack, downloads the three models, and records actual resolved dependencies. Downloads alone are around 3.84 GB; allow additional disk for packages and caches.
4. Double-click `run.bat`. Open http://127.0.0.1:8501 if the browser does not open. Select baseline, English, and ask a question. The first request builds an index. Switch method and language to compare. Upload more PDFs; uncheck the fictional demo corpus for real university documents.

PowerShell equivalents (from project directory):
```powershell
py -3.12 -m venv rag_env
.\rag_env\Scripts\python.exe -m pip install -r requirements.txt
ollama pull qwen3-embedding:0.6b
ollama pull bge-m3:latest
ollama pull llama3.2:3b
.\rag_env\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

## 2. Low-memory guidance
The required generator is Llama 3.2 3B. 4 GB total RAM is unlikely to be sufficient for Windows plus the full stack. Model downloads are not runtime RAM estimates. We use small embedding batches, limited context, no PyTorch, and sequential model requests with unload (`keep_alive=0` after the last embedding batch and each query/generation). Avoid concurrent sessions; run tests with Streamlit closed. For retrieval-only testing select the checkbox; translation-assisted mode still needs a generator for Sinhala/Tamil. If 3B fails, `ollama pull llama3.2:1b` is a diagnostic fallback ONLY; lecturer approval required for assessed experiments, and never combine results from different generators. Set `OLLAMA_NUM_PARALLEL=1` in Windows user environment variables and restart Ollama if needed. Use a lab machine for final benchmarking. 1B is also not guaranteed to run.

## 3. Methods
Baseline: Qwen3-Embedding-0.6B direct query. Alternative: BGE-M3 dense multilingual embeddings, separate index. Translation-assisted: original non-English question translated into English by the same Llama model, then Qwen3 retrieval; English bypasses translation. Cross-lingual retrieval is tested by Sinhala/Tamil questions against English PDFs. All modes use the same page-preserving chunks (700 characters/100 overlap), cosine search, top 5, answer prompt and generator. Qwen3 itself is multilingual. No claim of improvement until measured. Llama 3.2's official supported languages do not include Sinhala or Tamil, so human review is essential. Sources shown are retrieved evidence, not proof the model's answer is correct.

## 4. Run experiments
Open a terminal in the project folder. With Ollama running:
```powershell
.\rag_env\Scripts\python.exe -m unittest discover -s tests -v
.\rag_env\Scripts\python.exe ingest.py --both
.\rag_env\Scripts\python.exe evaluate.py --limit 3 --retrieval-only
.\rag_env\Scripts\python.exe evaluate.py --limit 3
.\rag_env\Scripts\python.exe evaluate.py
```
`evaluate.bat` runs the small retrieval-only pilot. Full runs: 30 concepts x 3 languages x 3 methods = 270 rows. Each timestamped results folder contains `manifest.json`, `runs.csv`, `summary.csv`; errors are recorded and excluded from successful-run averages (report coverage). Index creation is excluded from per-question timing; model startup/unload and translation are included in total time. Retrieval-only runs do not measure answer quality. No model result is supplied here. Use the pilot before full testing. The 90 questions use English gold answers; bilingual reviewers compare semantic meaning, not exact strings. Two reviewers should score correctness, faithfulness and language quality in `runs.csv` independently, using `evaluation/SCORING.md`. Save an adjudicated copy and run:
```powershell
.\rag_env\Scripts\python.exe evaluate.py --summarise results\YOUR_RUN\runs_scored.csv
```
Replace YOUR_RUN with the actual folder name. Open the UTF-8 CSV in Excel or VS Code. Fill the report results section using those files and add genuine screenshots. Do not describe synthetic data as official or claim improvements without evidence.

## 5. Documents
Three 10-page synthetic PDFs contain controlled admissions, academic and services facts with a page-level answer key. They are intentionally short; they test retrieval, not real institutional validity. For external validation, download an official handbook, e.g. UCSC Student Handbook 2024: https://ugvle.ucsc.cmb.ac.lk/pluginfile.php/2/course/section/1/Handbook-024.pdf (check applicability and permitted use). Upload it with demo data disabled. To use real documents for formal evaluation, create a separate benchmark with reviewed questions, answers and gold pages; adapt the corpus filter in `evaluate.py`. Do not mix conflicting policies from different institutions or years.

## 6. Troubleshooting
- `ollama` not recognised: install, launch and restart terminal. `ollama list` checks downloads.
- Model needs more memory: close apps; use evidence-only mode or lab computer. `ollama stop llama3.2:3b` releases the generator.
- HTTP 404: run `ollama pull` with exact model tag; latest Ollama is required for `/api/embed`.
- Blank PDF: scanned images need OCR externally. Encrypted PDFs are rejected; remove password only with permission.
- Index stale: content/model digest changes produce new collections. To reclaim disk, stop Streamlit and evaluation, then delete `chroma_db/`; next query re-indexes. Uploaded text is persisted in that local folder. Do not index confidential material without authorisation; delete the index and originals when no longer needed.
- Browser port in use: `... -m streamlit run app.py --server.port 8502 --server.address 127.0.0.1`.
- Poor Sinhala/Tamil output: inspect the retrieved evidence and translation; a correctly retrieved passage does not guarantee correct generated text. Never silently replace poor responses.

## 7. Submission checklist
Code + setup scripts; `docs/architecture.png`; `evaluation/questions.csv` and three PDFs; actual results folder after running; editable report with real measurements; screenshots and live demonstration. Confirm actual word count and referencing requirements with lecturer. Record permitted AI use accurately. `results/software_tests.txt` is software QA, not RAG benchmark results.
