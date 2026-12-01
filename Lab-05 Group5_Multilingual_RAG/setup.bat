@echo off
cd /d "%~dp0"
chcp 65001 >nul
where py >nul 2>&1 || (echo Install Python 3.12 with Python launcher first. & goto fail)
if not exist rag_env\Scripts\python.exe py -3.12 -m venv rag_env || goto fail
rag_env\Scripts\python.exe -m pip install --upgrade pip || goto fail
rag_env\Scripts\python.exe -m pip install -r requirements.txt || goto fail
where ollama >nul 2>&1 || (echo Install Ollama from https://ollama.com/download/windows and restart this script. & goto fail)
ollama list || (echo Start the Ollama Windows app, then rerun setup. & goto fail)
ollama pull qwen3-embedding:0.6b || goto fail
ollama pull bge-m3:latest || goto fail
ollama pull llama3.2:3b || goto fail
rag_env\Scripts\python.exe -m pip freeze > installed_requirements.txt
echo Setup finished. Run run.bat next.
pause
exit /b 0
:fail
echo Setup incomplete. Read README.md and the error above.
pause
exit /b 1
