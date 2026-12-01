@echo off
cd /d "%~dp0"
chcp 65001 >nul
if not exist rag_env\Scripts\python.exe (echo Run setup.bat first. & pause & exit /b 1)
rag_env\Scripts\python.exe evaluate.py --limit 3 --retrieval-only
pause
