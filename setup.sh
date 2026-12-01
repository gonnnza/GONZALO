#!/usr/bin/env bash
# Crea/actualiza el entorno virtual e instala las dependencias (Linux/macOS).
set -e

cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
if ! command -v "$PYTHON" >/dev/null 2>&1; then
    PYTHON="python"
fi

if [ ! -d ".venv" ]; then
    echo "Creando entorno virtual..."
    "$PYTHON" -m venv .venv
fi

VENV_PY=".venv/bin/python"
if [ ! -x "$VENV_PY" ]; then
    echo "No se encontró $VENV_PY"
    exit 1
fi

echo "Instalando dependencias..."
"$VENV_PY" -m pip install --upgrade pip
"$VENV_PY" -m pip install -r requirements.txt

echo "Listo. Ejecutá ./run.sh para abrir la aplicación."