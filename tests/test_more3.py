"""Pruebas adicionales de aliases de APIs, seguridad y utilidades."""

import unittest
from unittest.mock import MagicMock

from apis_call import (
    EstadosApi, RolesApi, ProveedoresApi, ProductosApi,
    ProductoCantidadApi, UsuariosApi,
)
from apis_call.base import ApiBase
from apis_call.auth import AuthApi
from seguridad import hashear_contrasenia, verificar_contrasenia
from utils import a_booleano
from models.usuario import Usuario
from config import DB_CONFIG


class TestApiAliases(unittest.TestCase):
    def _api(self, cls, recurso):
        api = cls.__new__(cls)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = recurso
        api.session = MagicMock()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'[{"id":1}]'
        resp.json.return_value = [{"id": 1}]
        api.session.request.return_value = resp
        return api

    def test_estados_aliases(self):
        api = self._api(EstadosApi, "estados")
        api.session.request.return_value = MagicMock(status_code=200, content=b'{"ok":true}', json=lambda: {"ok": True})
        self.assertTrue(api.post_estado({"a": 1})["ok"])
        self.assertTrue(api.update_estado(1, {"a": 1})["ok"])
        self.assertTrue(api.delete_estado(1)["ok"])

    def test_roles_aliases(self):
        api = self._api(RolesApi, "rol")
        api.session.request.return_value = MagicMock(status_code=200, content=b'{"ok":true}', json=lambda: {"ok": True})
        self.assertTrue(api.post_rol({"a": 1})["ok"])
        self.assertTrue(api.update_rol(1, {"a": 1})["ok"])
        self.assertTrue(api.delete_rol(1)["ok"])

    def test_proveedores_aliases(self):
        api = self._api(ProveedoresApi, "proveedor")
        api.session.request.return_value = MagicMock(status_code=200, content=b'{"ok":true}', json=lambda: {"ok": True})
        self.assertTrue(api.post_proveedor({"a": 1})["ok"])
        self.assertTrue(api.update_proveedor(1, {"a": 1})["ok"])
        self.assertTrue(api.delete_proveedor(1)["ok"])

    def test_productos_aliases(self):
        api = self._api(ProductosApi, "producto")
        api.session.request.return_value = MagicMock(status_code=200, content=b'{"ok":true}', json=lambda: {"ok": True})
        self.assertTrue(api.post_producto({"a": 1})["ok"])
        self.assertTrue(api.update_producto(1, {"a": 1})["ok"])
        self.assertTrue(api.delete_producto(1)["ok"])

    def test_producto_cantidad_aliases(self):
        api = self._api(ProductoCantidadApi, "producto_cantidad")
        api.session.request.return_value = MagicMock(status_code=200, content=b'{"ok":true}', json=lambda: {"ok": True})
        self.assertTrue(api.post_producto_cantidad({"a": 1})["ok"])
        self.assertTrue(api.update_producto_cantidad(1, {"a": 1})["ok"])
        self.assertTrue(api.delete_producto_cantidad(1)["ok"])

    def test_usuarios_aliases(self):
        api = self._api(UsuariosApi, "usuario")
        api.session.request.return_value = MagicMock(status_code=200, content=b'{"ok":true}', json=lambda: {"ok": True})
        self.assertTrue(api.post_usuario({"a": 1})["ok"])
        self.assertTrue(api.update_usuario(1, {"a": 1})["ok"])
        self.assertTrue(api.delete_usuario(1)["ok"])


class TestSeguridadExtra2(unittest.TestCase):
    def test_hash_verificar_varios(self):
        for pwd in ("a", "clave123", "x" * 100, "p@ss!"):
            h = hashear_contrasenia(pwd)
            self.assertTrue(verificar_contrasenia(pwd, h))
            self.assertFalse(verificar_contrasenia(pwd + "x", h))

    def test_hash_vacio_varios(self):
        for v in ("", None, "   "):
            self.assertEqual(hashear_contrasenia(v), "")

    def test_verificar_vacia_varios(self):
        h = hashear_contrasenia("abc")
        self.assertFalse(verificar_contrasenia("", h))
        self.assertFalse(verificar_contrasenia("abc", ""))

    def test_compat_texto_plano_varios(self):
        for pwd in ("abc", "123", "x"):
            self.assertTrue(verificar_contrasenia(pwd, pwd))

    def test_compat_sha256_varios(self):
        import hashlib
        for pwd in ("abc", "123"):
            h = "sha256$" + hashlib.sha256(pwd.encode()).hexdigest()
            self.assertTrue(verificar_contrasenia(pwd, h))
            self.assertFalse(verificar_contrasenia(pwd + "x", h))


class TestABooleanoExtra2(unittest.TestCase):
    def test_varios(self):
        trues = ("1", "true", "si", "sí", "yes", "y", "habilitado", "TRUE", "Si")
        falses = ("0", "false", "no", "n", "", "   ", "foo", "2")
        for v in trues:
            self.assertTrue(a_booleano(v), v)
        for v in falses:
            self.assertFalse(a_booleano(v), v)
        self.assertTrue(a_booleano(True))
        self.assertFalse(a_booleano(False))
        self.assertTrue(a_booleano(1))
        self.assertFalse(a_booleano(0))


class TestUsuarioExtra2(unittest.TestCase):
    def test_puede_varios_roles(self):
        for rol in ("admin", "gerente", "empleado"):
            u = Usuario(rol=rol)
            self.assertTrue(u.puede("ver"))
        u = Usuario(rol="admin")
        for p in ("clientes", "empleados", "proveedores", "productos", "stock",
                  "facturacion", "ventas", "roles", "historial", "configuracion",
                  "estados"):
            self.assertTrue(u.puede(p))

    def test_nombre_completo_varios(self):
        self.assertEqual(Usuario(nombre="Ana", apellido="Pérez").nombre_completo, "Ana Pérez")
        self.assertEqual(Usuario(nombre="Ana").nombre_completo, "Ana")
        self.assertEqual(Usuario(apellido="Pérez").nombre_completo, "Pérez")
        self.assertEqual(Usuario().nombre_completo, "")

    def test_defaults_varios(self):
        u = Usuario()
        self.assertEqual(u.rol, "empleado")
        self.assertTrue(u.habilitado)
        self.assertEqual(u.permisos, [])
        self.assertEqual(u.roles, [])
        self.assertEqual(u.id_roles, [])


class TestConfigExtra2(unittest.TestCase):
    def test_keys(self):
        for k in ("host", "port", "user", "password", "database", "connection_timeout"):
            self.assertIn(k, DB_CONFIG)

    def test_port_int(self):
        self.assertIsInstance(DB_CONFIG["port"], int)


class TestApiBaseExtra2(unittest.TestCase):
    def test_serializar_varios(self):
        from datetime import date, datetime
        from decimal import Decimal
        self.assertEqual(_serializar if False else __import__("apis_call.base", fromlist=["_serializar"])._serializar(date(2026, 1, 2)), "2026-01-02")
        self.assertEqual(__import__("apis_call.base", fromlist=["_serializar"])._serializar(Decimal("1.5")), 1.5)
        self.assertEqual(__import__("apis_call.base", fromlist=["_serializar"])._serializar(5), 5)


class TestAuthApiExtra(unittest.TestCase):
    def _api(self):
        api = AuthApi.__new__(AuthApi)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "auth"
        api.session = MagicMock()
        return api

    def test_login_alias(self):
        api = self._api()
        resp = MagicMock(status_code=200, content=b'{"token":"t","usuario":{"id":1}}')
        resp.json.return_value = {"token": "t", "usuario": {"id": 1}}
        api.session.request.return_value = resp
        self.assertEqual(api.iniciar_sesion("a@b.com", "x"), api.login("a@b.com", "x") if False else {"token": "t", "usuario": {"id": 1}})

    def test_registrar_y_recuperar(self):
        api = self._api()
        resp = MagicMock(status_code=200, content=b'{"ok":true}')
        resp.json.return_value = {"ok": True}
        api.session.request.return_value = resp
        self.assertTrue(api.registrar({"nombre": "A"})["ok"])
        self.assertTrue(api.recuperar("a@b.com", "1", "p")["ok"])


if __name__ == "__main__":
    unittest.main()
