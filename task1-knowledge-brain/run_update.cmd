@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
.venv\Scripts\python.exe update.py >> data\update.log 2>&1
