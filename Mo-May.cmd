@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
if exist ".venv\Scripts\python.exe" goto deps
where py >nul 2>&1
if errorlevel 1 (python -m venv .venv) else (py -3 -m venv .venv)
if errorlevel 1 goto fail
:deps
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import PIL,numpy,scipy,mcp,pypdf" >nul 2>&1
if not errorlevel 1 goto ready
"%PY%" -m pip install -r requirements-studio.txt
if errorlevel 1 goto fail
:ready
"%PY%" may.py doctor
if errorlevel 1 goto fail
if "%~1"=="" (
  "%PY%" may.py ui
) else (
  "%PY%" may.py render "%~f1" --quality preview
  pause
)
exit /b
:fail
echo Check Python, Blender, FFmpeg and ffprobe. See README.md
pause
exit /b 1
