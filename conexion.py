import mysql.connector

from config import DB_CONFIG
from errors import ConexionError


def conectar():
    """Abre una conexión nueva con MySQL y traduce los errores técnicos."""
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as error:
        raise ConexionError(
            "No se pudo conectar con la base de datos.\n\n"
            "Verificá que el servidor MySQL esté iniciado y que los datos "
            "de conexión de config.py (o las variables de entorno DB_HOST, "
            "DB_USER, DB_PASSWORD y DB_NAME) sean correctos."
        ) from error
