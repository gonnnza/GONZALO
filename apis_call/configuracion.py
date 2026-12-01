from .base import ApiBase


class ConfiguracionApi(ApiBase):
    """Cliente para la configuración del negocio (``api/configuracion.php``)."""

    recurso = ""

    @property
    def url(self):
        """La base ya incluye ``/api``; evita un doble slash antes del archivo."""
        return self.base_url

    def obtener(self):
        """Devuelve los datos actuales del negocio."""
        return self._get("configuracion.php")

    def guardar(self, datos):
        """Actualiza los datos del negocio."""
        return self._post("configuracion.php", dict(datos))
