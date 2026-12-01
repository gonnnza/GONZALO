@echo off
REM Ejecuta todos los tests de Python (Windows).
setlocal

cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
) else (
    set "PY=python"
)

"%PY%" -m unittest discover -s tests -v %*