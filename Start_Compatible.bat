@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
if not exist ".venv\Scripts\python.exe" py -3.12 -m venv .venv
if not exist ".venv\Scripts\python.exe" (
 echo Install Python 3.12 x64 with the Python launcher, or use Ask_UNH.ipynb.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" -c "import faiss,onnxruntime,numpy,tokenizers,huggingface_hub,jinja2,diskcache" >nul 2>&1
if errorlevel 1 (
 echo Installing the project dependencies. Keep this window open.
 ".venv\Scripts\python.exe" -m pip install -r requirements.txt
 if errorlevel 1 (
  pause
  exit /b 1
 )
)
".venv\Scripts\python.exe" -u compatible.py
pause
