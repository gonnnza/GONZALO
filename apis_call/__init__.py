"""Clientes HTTP para los endpoints PHP del sistema de facturación."""

from .base import (
    ApiError,
    ApiBase,
    BASE_URL,
    CrudApi,
    establecer_token,
    obtener_token,
    cerrar_sesion_api,
    registrar_manejador_sesion,
)
from .auth import AuthApi
from .clientes import ClientesApi
from .configuracion import ConfiguracionApi
from .detalle_facturacion import DetalleFacturacionApi
from .estados import EstadosApi
from .facturacion import FacturacionApi
from .historial import HistorialApi
from .producto_cantidad import ProductoCantidadApi
from .productos import ProductosApi
from .proveedores import ProveedoresApi
from .roles import RolesApi
from .usuario_rol import UsuarioRolApi
from .usuarios import UsuariosApi
from .ventas import VentasApi

__all__ = [
    "ApiBase",
    "ApiError",
    "AuthApi",
    "BASE_URL",
    "ClientesApi",
    "ConfiguracionApi",
    "CrudApi",
    "DetalleFacturacionApi",
    "EstadosApi",
    "FacturacionApi",
    "HistorialApi",
    "ProductoCantidadApi",
    "ProductosApi",
    "ProveedoresApi",
    "RolesApi",
    "UsuarioRolApi",
    "UsuariosApi",
    "VentasApi",
    "cerrar_sesion_api",
    "registrar_manejador_sesion",
    "establecer_token",
    "obtener_token",
]
