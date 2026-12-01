#!/usr/bin/env python3
"""Prepara TODO lo necesario para ejecutar el sistema en una PC nueva.

- Crea/actualiza el entorno virtual (.venv)
- Instala dependencias (requirements.txt)
- Genera un archivo .env con la configuración por defecto (y lo carga la app)
- Detecta XAMPP/Apache y copia la API PHP automáticamente
- Ejecuta init_db.py (crea base, tablas, migraciones, usuario inicial)
- Verifica la conexión a MySQL y la disponibilidad de la API PHP

Uso:
    python scripts/preparar_todo.py
    python scripts/preparar_todo.py --apache-dir C:\\xampp\\htdocs\\api
    python scripts/preparar_todo.py --sin-init-db
"""

import argparse
import os
import shutil
import socket
import subprocess
import sys
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
VENV = RAIZ / ".venv"
ENV_FILE = RAIZ / ".env"
REQUIREMENTS = RAIZ / "requirements.txt"
API_SRC = RAIZ / "api"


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


def detectar_apache_dir():
    """Detecta automáticamente el directorio htdocs de XAMPP/LAMPP."""
    candidatos = []
    if os.name == "nt":
        candidatos = [
            Path("C:/xampp/htdocs/api"),
            Path("C:/xampp/htdocs/API"),
            Path("D:/xampp/htdocs/api"),
        ]
    else:
        candidatos = [
            Path("/opt/lampp/htdocs/api"),
            Path("/opt/lampp/htdocs/API"),
            Path("/var/www/html/api"),
            Path("/var/www/api"),
        ]
    for c in candidatos:
        if c.parent.exists():
            return c
    return None


def copiar_api(apache_dir):
    destino = Path(apache_dir)
    log(f"Copiando API PHP a {destino}...")
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(API_SRC, destino)
    log("API copiada correctamente.")


def verificar_mysql(py):
    try:
        import mysql.connector
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            connection_timeout=5,
        )
        conn.close()
        log("MySQL: conexión OK.")
        return True
    except Exception as e:
        log(f"MySQL: no disponible ({e}).")
        log("  -> Iniciá MySQL (XAMPP) y volvé a ejecutar este script.")
        return False


def ejecutar_init_db(py):
    log("Ejecutando init_db.py (crea base, tablas, migraciones, usuario inicial)...")
    codigo = subprocess.run([str(py), str(RAIZ / "init_db.py")], cwd=str(RAIZ))
    if codigo.returncode != 0:
        log("AVISO: init_db.py falló (¿MySQL no está iniciado?).")
        return False
    log("Base de datos preparada correctamente.")
    return True


def verificar_api():
    url = os.getenv("API_BASE_URL", "http://localhost/api") + "/auth/login.php"
    try:
        req = urllib.request.Request(url, data=b"{}", headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as resp:
            log(f"API PHP: disponible ({resp.status}).")
            return True
    except Exception as e:
        log(f"API PHP: no disponible ({e}).")
        log("  -> Asegurate de copiar api/ a htdocs y de iniciar Apache.")
        return False


def main():
    parser = argparse.ArgumentParser(description="Prepara todo el sistema.")
    parser.add_argument("--apache-dir", help="Directorio destino para la API PHP (ej: C:\\xampp\\htdocs\\api)")
    parser.add_argument("--sin-init-db", action="store_true", help="No ejecutar init_db.py")
    parser.add_argument("--sin-copiar-api", action="store_true", help="No copiar la API PHP automáticamente")
    args = parser.parse_args()

    os.chdir(RAIZ)
    sys.path.insert(0, str(RAIZ))

    py = crear_venv()
    instalar_deps(py)
    generar_env()
    cargar_env()

    # Copiar API PHP
    apache_dir = args.apache_dir
    if apache_dir is None and not args.sin_copiar_api:
        detectado = detectar_apache_dir()
        if detectado is not None:
            apache_dir = str(detectado)
            log(f"XAMPP/Apache detectado en: {detectado.parent}")
    if apache_dir and not args.sin_copiar_api:
        try:
            copiar_api(apache_dir)
        except Exception as e:
            log(f"No se pudo copiar la API: {e}")

    mysql_ok = verificar_mysql(py)

    if not args.sin_init_db:
        if mysql_ok:
            ejecutar_init_db(py)
        else:
            log("Se omite init_db.py porque MySQL no está disponible.")

    verificar_api()

    log("")
    log("=== Preparación finalizada ===")
    log(f"Python: {py}")
    log(f"Entorno: {VENV}")
    log(f"Config: {ENV_FILE}")
    log("")
    if mysql_ok:
        log("Base de datos: OK")
    else:
        log("Base de datos: PENDIENTE (iniciá MySQL y re-ejecutá)")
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
    log("Recordá: Apache + MySQL (XAMPP) deben estar iniciados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
