#!/usr/bin/env bash
# Ejecuta la misma verificación que la CI, de forma local.
set -e

python -m unittest discover -s tests -v

if command -v php >/dev/null 2>&1; then
    php tests/verificar_emitir.php
else
    echo "PHP no encontrado: se omiten las pruebas de integración PHP."
fi
