@echo off
REM EJECUTARMASTER - Prepara todo y arranca la app (Windows).
REM Solo ejecuta este archivo: EJECUTARMASTER.bat

setlocal
cd /d "%~dp0"

echo ============================================
echo   EJECUTARMASTER - Sistema de Facturacion
echo ============================================
echo.

REM 1) Preparar todo (venv, deps, .env, copiar API, init_db)
if exist "preparar_todo.bat" (
    call preparar_todo.bat %*
) else (
    echo [ERROR] No se encontro preparar_todo.bat
    exit /b 1
)

echo.
echo [EJECUTARMASTER] Iniciando la aplicacion...
echo.

REM 2) Ejecutar la app
if exist "run.bat" (
    call run.bat
) else (
    echo [ERROR] No se encontro run.bat
    exit /b 1
)
