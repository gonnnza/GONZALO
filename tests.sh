#!/usr/bin/env bash
# Ejecuta todos los tests de Python (Linux/macOS).
set -e

cd "$(dirname "$0")"

if [ -x ".venv/bin/python" ]; then
    PY=".venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
    PY="python3"
else
    PY="python"
fi

exec "$PY" -m unittest discover -s tests -v "$@"