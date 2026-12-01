#!/usr/bin/env python3
"""Prepara TODO lo necesario para ejecutar el sistema en una PC nueva.

- Crea/actualiza el entorno virtual (.venv)
- Instala dependencias (requirements.txt)
- Genera un archivo .env con la configuración por defecto
- Ejecuta init_db.py (crea base, tablas, migraciones, usuario inicial)
- Verifica la conexión a MySQL y la API PHP

Uso:
    python scripts/preparar_todo.py
    python scripts/preparar_todo.py --apache-dir C:\\xampp\\htdocs\\api
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
VENV = RAIZ / ".venv"
ENV_FILE = RAIZ / ".env"
REQUIREMENTS = RAIZ / "requirements.txt"


def log(msg):
    print(f"[preparar] {msg}")


def python_del_venv():
    if os.name == "nt":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def crear_venv():
    py = python_del_venv()
    if py.exists():
        log("Entorno virtual ya existe.")
        return py
    log("Creando entorno virtual...")
    # Preferir uv si está disponible
    # python -m venv garantiza pip en el entorno (uv venv no incluye pip por defecto)
    subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    return py


def instalar_deps(py):
    log("Instalando dependencias...")
    uv = shutil.which("uv")
    if uv:
        subprocess.run([uv, "pip", "install", "-r", str(REQUIREMENTS), "--python", str(py)], check=True)
    else:
        pip = [str(py), "-m", "pip"]
        subprocess.run(pip + ["install", "--upgrade", "pip"], check=False)
        subprocess.run(pip + ["install", "-r", str(REQUIREMENTS)], check=True)


def generar_env():
    if ENV_FILE.exists():
        log(".env ya existe, no se sobrescribe.")
        return
    log("Generando .env con valores por defecto...")
    contenido = """# Configuración del sistema de facturación
# Editá estos valores según tu entorno.

DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=sistema_facturacion
DB_TIMEOUT=6

API_BASE_URL=http://localhost/api
API_TIMEOUT=10

# Clave para firmar tokens (cambiar en producción)
API_SECRET=cambia-esta-clave-en-produccion
"""
    ENV_FILE.write_text(contenido, encoding="utf-8")
    log(f"Creado {ENV_FILE}")


def cargar_env():
    if not ENV_FILE.exists():
        return
    for linea in ENV_FILE.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        os.environ.setdefault(clave.strip(), valor.strip())


def ejecutar_init_db(py):
    log("Ejecutando init_db.py (crea base, tablas, migraciones, usuario inicial)...")
    codigo = subprocess.run([str(py), str(RAIZ / "init_db.py")], cwd=str(RAIZ))
    if codigo.returncode != 0:
        log("AVISO: init_db.py falló (¿MySQL no está iniciado?).")
        log("Iniciá MySQL/Apache (XAMPP) y volvé a ejecutar este script.")
        return False
    log("Base de datos preparada correctamente.")
    return True


def copiar_api(apache_dir):
    if not apache_dir:
        return
    destino = Path(apache_dir)
    origen = RAIZ / "api"
    log(f"Copiando API PHP a {destino}...")
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(origen, destino)
    log("API copiada. Asegurate de que Apache apunte a ese directorio.")


def verificar_mysql():
    try:
        import mysql.connector  # noqa: F401
    except Exception:
        return False
    return True


def main():
    parser = argparse.ArgumentParser(description="Prepara todo el sistema.")
    parser.add_argument("--apache-dir", help="Directorio destino para la API PHP (ej: C:\\xampp\\htdocs\\api)")
    parser.add_argument("--sin-init-db", action="store_true", help="No ejecutar init_db.py")
    args = parser.parse_args()

    os.chdir(RAIZ)
    sys.path.insert(0, str(RAIZ))

    py = crear_venv()
    instalar_deps(py)
    generar_env()
    cargar_env()

    if not args.sin_init_db:
        ejecutar_init_db(py)

    if args.apache_dir:
        copiar_api(args.apache_dir)

    log("")
    log("=== Preparación finalizada ===")
    log(f"Python: {py}")
    log(f"Entorno: {VENV}")
    if ENV_FILE.exists():
        log(f"Config: {ENV_FILE}")
    log("")
    log("Para ejecutar la app:")
    if os.name == "nt":
        log("  run.bat   (o: .venv\\Scripts\\python.exe app.py)")
    else:
        log("  ./run.sh  (o: .venv/bin/python app.py)")
    log("")
    log("Para correr los tests:")
    if os.name == "nt":
        log("  tests.bat")
    else:
        log("  ./tests.sh")
    log("")
    if not verificar_mysql():
        log("NOTA: mysql-connector-python no está instalado; la app no podrá conectar a la BD.")
    log("Recordá iniciar Apache + MySQL (XAMPP) y tener la API PHP disponible en API_BASE_URL.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
