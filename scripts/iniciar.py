#!/usr/bin/env python3
"""Script de arranque: prepara la base (init_db) y abre la aplicación.

Requiere Apache + MySQL ya iniciados (por ejemplo XAMPP). La API PHP debe
estar disponible en API_BASE_URL (por defecto http://localhost/api).

Uso (desde la raíz del proyecto):
    python scripts/iniciar.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import init_db  # noqa: E402
from app import main  # noqa: E402


def preparar_base():
    """Crea base, tablas, migraciones, permisos y usuario inicial."""
    codigo = init_db.main()
    if codigo != 0:
        raise SystemExit(codigo)


if __name__ == "__main__":
    preparar_base()
    main()
