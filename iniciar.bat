@echo off
REM Prepara la base (init_db) y abre la aplicacion (Windows).
setlocal

cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
) else (
    set "PY=python"
)

"%PY%" scripts\iniciar.py %*