"""Controladores que conectan las vistas Tkinter con la API PHP."""

from .cliente import ClienteController
from .estado import EstadoController
from .facturacion import FacturacionController
from .login import LoginController
from .producto import ProductoController
from .producto_cantidad import ProductoCantidadController
from .proveedor import ProveedorController
from .roles import RolesController
from .usuario import UsuarioController
from .usuario_rol import UsuarioRolController

__all__ = [
    "ClienteController",
    "EstadoController",
    "FacturacionController",
    "LoginController",
    "ProductoController",
    "ProductoCantidadController",
    "ProveedorController",
    "RolesController",
    "UsuarioController",
    "UsuarioRolController",
]
