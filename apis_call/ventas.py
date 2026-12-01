from .base import ApiBase


class VentasApi(ApiBase):
    """Cliente para el análisis de ventas (``api/ventas.php``)."""

    recurso = ""

    @property
    def url(self):
        """La base ya incluye ``/api``; evita un doble slash antes del archivo."""
        return self.base_url

    def listar(self):
        """Devuelve las filas de ventas con producto, categoría e importes."""
        return self._get("ventas.php")
