"""Pruebas de la sesión, los permisos y los clientes HTTP de autenticación."""

import unittest
from unittest.mock import MagicMock, patch

from apis_call.base import (
    cerrar_sesion_api,
    obtener_token,
    establecer_token,
)
from controllers.login import LoginController
from errors import CredencialesInvalidas
from models.usuario import Usuario


class TestPermisosUsuario(unittest.TestCase):
    def test_admin_puede_todo(self):
        usuario = Usuario(rol="admin")
        for permiso in (
            "clientes", "empleados", "proveedores", "productos",
            "facturacion", "ventas", "roles", "historial", "configuracion",
        ):
            self.assertTrue(usuario.puede(permiso))

    def test_gerente_no_puede_administrar_usuarios(self):
        usuario = Usuario(rol="gerente")
        self.assertTrue(usuario.puede("clientes"))
        self.assertTrue(usuario.puede("facturacion"))
        self.assertTrue(usuario.puede("ventas"))
        self.assertFalse(usuario.puede("empleados"))
        self.assertFalse(usuario.puede("roles"))
        self.assertFalse(usuario.puede("historial"))
        self.assertFalse(usuario.puede("configuracion"))

    def test_empleado_solo_modulos_operativos(self):
        usuario = Usuario(rol="empleado")
        self.assertTrue(usuario.puede("clientes"))
        self.assertTrue(usuario.puede("facturacion"))
        self.assertTrue(usuario.puede("ventas"))
        self.assertFalse(usuario.puede("proveedores"))
        self.assertFalse(usuario.puede("productos"))
        self.assertFalse(usuario.puede("empleados"))


class TestTokenLocal(unittest.TestCase):
    def tearDown(self):
        cerrar_sesion_api()

    def test_establecer_y_cerrar(self):
        establecer_token("abc.def")
        self.assertEqual(obtener_token(), "abc.def")
        cerrar_sesion_api()
        self.assertIsNone(obtener_token())

    def test_token_vacio_se_normaliza(self):
        establecer_token("")
        self.assertIsNone(obtener_token())


class TestLoginController(unittest.TestCase):
    def test_carga_roles_y_token(self):
        api = MagicMock()
        api.login.return_value = {
            "token": "firma.secreta",
            "roles": ["Administrador"],
            "rol": "admin",
            "usuario": {
                "id": 7,
                "nombre": "Ana",
                "apellido": "Pérez",
                "email": "ana@ejemplo.com",
                "habilitado": 1,
                "roles": ["Administrador"],
                "rol": "admin",
            },
        }
        with patch("apis_call.base._TOKEN", None):
            usuario = LoginController(api=api).iniciar_sesion(
                "ana@ejemplo.com", "clave123"
            )

        self.assertEqual(usuario.id, 7)
        self.assertEqual(usuario.rol, "admin")
        self.assertEqual(usuario.roles, ["Administrador"])
        self.assertEqual(usuario.token, "firma.secreta")
        self.assertTrue(usuario.es_admin)
        self.assertEqual(usuario.nombre_completo, "Ana Pérez")

    def test_respuesta_sin_usuario_es_error(self):
        api = MagicMock()
        api.login.return_value = {"token": "x"}
        with self.assertRaises(CredencialesInvalidas):
            LoginController(api=api).iniciar_sesion("a@b.com", "x")


if __name__ == "__main__":
    unittest.main()
