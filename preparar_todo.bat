@echo off
REM Prepara TODO: venv, dependencias, .env, base de datos, config.
setlocal
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
) else (
    set "PY=python"
)

"%PY%" scripts\preparar_todo.py %*