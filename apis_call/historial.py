from .base import ApiBase


class HistorialApi(ApiBase):
    """Cliente para el historial de acciones (``api/historial.php``).

    La URL base ya apunta a ``/api``, por eso ``recurso`` queda vacío y
    el archivo se indica directamente en cada petición.
    """

    recurso = ""

    @property
    def url(self):
        """La base ya incluye ``/api``; evita un doble slash antes del archivo."""
        return self.base_url

    def listar(self, pagina=1, busqueda="", por_pagina=10):
        """Devuelve una página del historial con sus metadatos."""
        return self._get(
            "historial.php",
            pagina=pagina,
            busqueda=busqueda,
            por_pagina=por_pagina,
        )
