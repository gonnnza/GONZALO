#!/usr/bin/env bash
# EJECUTARMASTER - Prepara todo y arranca la app (Linux/macOS).
# Solo ejecutá este archivo: ./EJECUTARMASTER.sh

set -e
cd "$(dirname "$0")"

echo "============================================"
echo "  EJECUTARMASTER - Sistema de Facturación"
echo "============================================"
echo ""

# 1) Preparar todo (venv, deps, .env, copiar API, init_db)
if [ -f "preparar_todo.sh" ]; then
    bash preparar_todo.sh "$@"
else
    echo "[ERROR] No se encontró preparar_todo.sh"
    exit 1
fi

echo ""
echo "[EJECUTARMASTER] Iniciando la aplicación..."
echo ""

# 2) Ejecutar la app
if [ -f "run.sh" ]; then
    exec bash run.sh
else
    echo "[ERROR] No se encontró run.sh"
    exit 1
fi
