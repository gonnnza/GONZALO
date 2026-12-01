"""Cliente HTTP base compartido por todos los módulos de la API."""

from __future__ import annotations

import os
from dataclasses import asdict, is_dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Mapping

import requests


BASE_URL = os.getenv("API_BASE_URL", "http://localhost/api").rstrip("/")
TIMEOUT = float(os.getenv("API_TIMEOUT", "10"))

# Token de sesión firmado por la API. Se guarda a nivel de módulo para que
# todos los clientes HTTP lo usen sin tener que pasarlos de vista en vista.
_TOKEN = None
_MANEJADOR_401 = None


def registrar_manejador_sesion(funcion):
    """Registra un callback que se llama cuando el token deja de ser válido."""
    global _MANEJADOR_401
    _MANEJADOR_401 = funcion


def _sesion_vencida():
    cerrar_sesion_api()
    if _MANEJADOR_401 is not None:
        _MANEJADOR_401()


def establecer_token(token):
    """Guarda el token obtenido al iniciar sesión."""
    global _TOKEN
    _TOKEN = token or None


def obtener_token():
    return _TOKEN


def cerrar_sesion_api():
    """Descarta el token local al cerrar sesión."""
    global _TOKEN
    _TOKEN = None


class ApiError(RuntimeError):
    """Error devuelto por la API o por la conexión HTTP."""

    def __init__(self, mensaje, *, status_code=None, payload=None):
        super().__init__(mensaje)
        self.status_code = status_code
        self.payload = payload


def _serializar(valor: Any) -> Any:
    """Convierte fechas y decimales a valores que ``requests`` pueda enviar."""
    if isinstance(valor, (date, datetime)):
        return valor.isoformat()
    if isinstance(valor, Decimal):
        return float(valor)
    return valor


class ApiBase:
    """Operaciones comunes contra ``http://localhost/api/<recurso>``."""

    recurso = ""

    def __init__(self, base_url: str | None = None, timeout: float | None = None,
                 session: requests.Session | None = None):
        self.base_url = (base_url or BASE_URL).rstrip("/")
        self.timeout = TIMEOUT if timeout is None else timeout
        self.session = session or requests.Session()

    @property
    def url(self) -> str:
        return f"{self.base_url}/{self.recurso}"

    def _datos(self, datos: Any, *, omitir_id: bool = True) -> dict:
        """Normaliza un diccionario o un dataclass antes de enviarlo."""
        if is_dataclass(datos) and not isinstance(datos, type):
            datos = asdict(datos)
        if not isinstance(datos, Mapping):
            raise TypeError(
                "Los datos deben ser un diccionario o una instancia de dataclass."
            )

        normalizados = {}
        for clave, valor in datos.items():
            if omitir_id and clave == "id":
                continue
            normalizados[clave] = _serializar(valor)
        return normalizados

    def _request(self, metodo: str, archivo: str, *, params=None, payload=None):
        url = f"{self.url}/{archivo}"
        cabeceras = {}
        if _TOKEN:
            cabeceras["Authorization"] = f"Bearer {_TOKEN}"
            # Apache no siempre expone HTTP_AUTHORIZATION a PHP.
            cabeceras["X-Auth-Token"] = _TOKEN
        try:
            respuesta = self.session.request(
                metodo,
                url,
                params=params,
                json=payload,
                headers=cabeceras or None,
                timeout=self.timeout,
            )
        except requests.RequestException as error:
            raise ApiError(
                f"No se pudo conectar con la API ({url}).\n"
                "Verificá que Apache y MySQL estén iniciados."
            ) from error

        datos = None
        if respuesta.content:
            try:
                datos = respuesta.json()
            except ValueError:
                datos = respuesta.text.strip()

        if respuesta.status_code == 401 and _TOKEN:
            _sesion_vencida()

        if respuesta.status_code >= 400:
            mensaje = None
            if isinstance(datos, Mapping):
                mensaje = datos.get("error") or datos.get("mensaje")
            elif datos:
                mensaje = str(datos).strip()
            raise ApiError(
                mensaje or f"La API respondió con el código {respuesta.status_code}.",
                status_code=respuesta.status_code,
                payload=datos,
            )

        if isinstance(datos, Mapping) and datos.get("ok") is False:
            raise ApiError(
                datos.get("error") or "La API devolvió un error.",
                status_code=respuesta.status_code,
                payload=datos,
            )

        return datos

    def _get(self, archivo: str = "listar.php", **params):
        return self._request("GET", archivo, params=params or None)

    def _post(self, archivo: str, payload: dict):
        return self._request("POST", archivo, payload=payload)

    def _put(self, archivo: str, payload: dict):
        return self._request("PUT", archivo, payload=payload)

    def _delete(self, archivo: str, **params):
        return self._request("DELETE", archivo, params=params or None)


class CrudApi(ApiBase):
    """CRUD estándar para los recursos que tienen una clave ``id``."""

    def listar(self, **filtros):
        """Devuelve todos los registros; acepta filtros como ``id``."""
        return self._get(**filtros)

    def obtener(self, id):
        """Devuelve un registro por id o ``None`` si no existe."""
        filas = self.listar(id=id)
        if isinstance(filas, list) and filas:
            return filas[0]
        return None

    def crear(self, datos):
        return self._post("crear.php", self._datos(datos))

    def actualizar(self, id, datos):
        payload = self._datos(datos)
        payload["id"] = int(id)
        return self._put("actualizar.php", payload)

    def eliminar(self, id):
        return self._delete("eliminar.php", id=id)
