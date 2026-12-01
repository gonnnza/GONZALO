#!/usr/bin/env python3
"""Backup automático de la base MySQL/MariaDB con mysqldump.

Genera ``backups/sistema_facturacion_YYYYMMDD_HHMMSS.sql`` y, si se indica,
conserva sólo los últimos N backups. Usa las mismas variables de entorno que
el resto del sistema (DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME).

Uso:
    python scripts/backup_db.py            # backup + rotar últimos 14
    python scripts/backup_db.py 5          # conservar últimos 5
    python scripts/backup_db.py 14 backups_dir
"""

import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "sistema_facturacion")


def encontrar_mysqldump():
    """Busca el binario mysqldump, incluyendo rutas típicas de XAMPP."""
    candidatos = [
        shutil.which("mysqldump"),
        shutil.which("mysqldump.exe"),
        r"C:\xampp\mysql\bin\mysqldump.exe",
        "/usr/bin/mysqldump",
        "/opt/homebrew/bin/mysqldump",
    ]
    for candidato in candidatos:
        if candidato and Path(candidato).exists():
            return candidato
    raise SystemExit(
        "No se encontró 'mysqldump'. Verificá que MySQL/MariaDB esté "
        "instalado y su bin en el PATH (en XAMPP suele ser "
        r"C:\xampp\mysql\bin)."
    )


def hacer_backup(destino_dir):
    mysqldump = encontrar_mysqldump()
    destino_dir.mkdir(parents=True, exist_ok=True)
    marca = datetime.now().strftime("%Y%m%d_%H%M%S")
    archivo = destino_dir / f"{DB_NAME}_{marca}.sql"

    comando = [
        mysqldump,
        f"--host={DB_HOST}",
        f"--port={DB_PORT}",
        f"--user={DB_USER}",
        "--single-transaction",
        "--routines",
        "--databases", DB_NAME,
    ]
    # La contraseña se pasa por entorno para no exponerla en la línea de orden.
    entorno = dict(os.environ)
    if DB_PASSWORD:
        entorno["MYSQL_PWD"] = DB_PASSWORD

    with open(archivo, "w", encoding="utf-8") as salida:
        resultado = subprocess.run(
            comando, stdout=salida, stderr=subprocess.PIPE, env=entorno
        )

    if resultado.returncode != 0:
        archivo.unlink(missing_ok=True)
        raise SystemExit(
            "Falló mysqldump: "
            + resultado.stderr.decode("utf-8", "replace")
        )
    return archivo


def rotar(destino_dir, conservar):
    archivos = sorted(destino_dir.glob(f"{DB_NAME}_*.sql"))
    if len(archivos) > conservar:
        for viejo in archivos[:-conservar]:
            viejo.unlink(missing_ok=True)


def main():
    conservar = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    destino_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else RAIZ / "backups"

    archivo = hacer_backup(destino_dir)
    rotar(destino_dir, conservar)
    print(f"Backup generado: {archivo}")
    print(f"Se conservan los últimos {conservar} backups en {destino_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
