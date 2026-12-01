@echo off
REM Crea/actualiza el entorno virtual e instala las dependencias (Windows).
setlocal

cd /d "%~dp0"

where python >nul 2>&1
if errorlevel 1 (
    echo No se encontro Python en el PATH.
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creando entorno virtual...
    python -m venv .venv
    if errorlevel 1 exit /b 1
)

set "VENV_PY=.venv\Scripts\python.exe"

echo Instalando dependencias...
"%VENV_PY%" -m pip install --upgrade pip
"%VENV_PY%" -m pip install -r requirements.txt

echo Listo. Ejecuta run.bat para abrir la aplicacion.