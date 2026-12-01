#!/usr/bin/env bash
# Prepara la base (init_db) y abre la aplicación (Linux/macOS).
set -e

cd "$(dirname "$0")"

if [ -x ".venv/bin/python" ]; then
    PY=".venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
    PY="python3"
else
    PY="python"
fi

exec "$PY" scripts/iniciar.py "$@"