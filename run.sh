#!/usr/bin/env bash
# Ejecuta la aplicación (Linux/macOS).
set -e

cd "$(dirname "$0")"

if [ -x ".venv/bin/python" ]; then
    PY=".venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
    PY="python3"
elif command -v python >/dev/null 2>&1; then
    PY="python"
else
    echo "No se encontró Python."
    exit 1
fi

exec "$PY" app.py "$@"