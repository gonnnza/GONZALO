"""Helpers compartidos por los controladores."""

from utils import a_booleano


def si_no(valor):
    """Convierte 1/0, True/False, "1"/"0" al texto que muestra la tabla."""
    return "Sí" if a_booleano(valor) else "No"


def texto(valor):
    """Normaliza valores nulos de la API a cadenas vacías."""
    return "" if valor is None else str(valor)


def numero_o_vacio(valor):
    """Deja vacío un id nulo para que la tabla no muestre ``None``."""
    return "" if valor is None else valor


def filas(datos):
    """La API devuelve listas; si algo falla, la vista recibe una lista."""
    return datos if isinstance(datos, list) else []
