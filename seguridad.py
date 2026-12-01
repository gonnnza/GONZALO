"""Utilidades para almacenar y verificar contraseñas.

Las contraseñas nuevas se guardan con PBKDF2-SHA256 y una sal aleatoria.
También se aceptan los formatos anteriores (``sha256$...`` y texto plano)
para no dejar fuera a los usuarios ya registrados.
"""

import hashlib
import hmac
import secrets

PREFIJO_PBKDF2 = "pbkdf2_sha256$"
PREFIJO_SHA256 = "sha256$"
ITERACIONES = 260_000


def hashear_contrasenia(contrasenia):
    """Devuelve un hash PBKDF2-SHA256 con sal para una contraseña nueva."""
    texto = (contrasenia or "").strip()
    if not texto:
        return ""

    sal = secrets.token_hex(16)
    resumen = hashlib.pbkdf2_hmac(
        "sha256", texto.encode("utf-8"), bytes.fromhex(sal), ITERACIONES
    )
    return f"{PREFIJO_PBKDF2}{ITERACIONES}${sal}${resumen.hex()}"


def verificar_contrasenia(contrasenia, almacenada):
    """Compara una contraseña ingresada con el valor guardado."""
    if not almacenada:
        return False

    ingresada = (contrasenia or "").strip()
    if not ingresada:
        return False

    almacenada = str(almacenada)

    if almacenada.startswith(PREFIJO_PBKDF2):
        try:
            _, iteraciones, sal, esperado = almacenada.split("$", 3)
            resumen = hashlib.pbkdf2_hmac(
                "sha256",
                ingresada.encode("utf-8"),
                bytes.fromhex(sal),
                int(iteraciones),
            )
            return hmac.compare_digest(resumen.hex(), esperado)
        except (ValueError, TypeError):
            return False

    if almacenada.startswith(PREFIJO_SHA256):
        return hmac.compare_digest(
            PREFIJO_SHA256
            + hashlib.sha256(ingresada.encode("utf-8")).hexdigest(),
            almacenada,
        )

    # Compatibilidad con contraseñas antiguas en texto plano.
    return hmac.compare_digest(ingresada, almacenada)
