@echo off
REM Ejecuta la aplicacion (Windows).
setlocal

cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
) else (
    where python >nul 2>&1
    if errorlevel 1 (
        echo No se encontro Python.
        exit /b 1
    )
    set "PY=python"
)

"%PY%" app.py %*