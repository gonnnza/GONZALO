"""Helpers compartidos por servicios y vistas."""


def a_booleano(valor):
    """Convierte 1/0, True/False, "Sí"/"No", etc. a booleano."""
    if isinstance(valor, bool):
        return valor
    if isinstance(valor, (int, float)):
        return valor != 0
    return str(valor).strip().lower() in {
        "1", "true", "si", "sí", "yes", "y", "habilitado"
    }
