"""Pruebas adicionales para clientes, historial, configuración y ventas."""

import unittest
from unittest.mock import MagicMock

from apis_call.clientes import ClientesApi
from apis_call.historial import HistorialApi
from apis_call.configuracion import ConfiguracionApi
from apis_call.ventas import VentasApi
from apis_call.detalle_facturacion import DetalleFacturacionApi
from models.usuario import Usuario


def _api(cls, recurso):
    api = cls.__new__(cls)
    api.base_url = "http://x"
    api.timeout = 1
    api.recurso = recurso
    api.session = MagicMock()
    return api


class TestClientesApiExtra(unittest.TestCase):
    def test_crud(self):
        api = _api(ClientesApi, "cliente")
        resp = MagicMock(status_code=200, content=b'{"ok":true}', json=lambda: {"ok": True})
        api.session.request.return_value = resp
        self.assertTrue(api.crear({"nombre": "A"})["ok"])
        self.assertTrue(api.actualizar(1, {"nombre": "B"})["ok"])
        self.assertTrue(api.eliminar(1)["ok"])
        api.session.request.return_value = MagicMock(status_code=200, content=b'[{"id":1}]', json=lambda: [{"id": 1}])
        self.assertEqual(api.listar(), [{"id": 1}])


class TestHistorialApiExtra(unittest.TestCase):
    def test_listar_varios(self):
        api = _api(HistorialApi, "")
        resp = MagicMock(status_code=200, content=b'{"datos":[],"total":0,"paginas":0,"pagina":1}', json=lambda: {"datos": [], "total": 0, "paginas": 0, "pagina": 1})
        api.session.request.return_value = resp
        out = api.listar()
        self.assertEqual(out["total"], 0)
        out2 = api.listar(pagina=3, busqueda="x", por_pagina=20)
        self.assertEqual(api.session.request.call_args.kwargs["params"]["pagina"], 3)


class TestConfiguracionApiExtra(unittest.TestCase):
    def test_obtener_guardar(self):
        api = _api(ConfiguracionApi, "")
        resp = MagicMock(status_code=200, content=b'{"nombre":"N"}', json=lambda: {"nombre": "N"})
        api.session.request.return_value = resp
        self.assertEqual(api.obtener(), {"nombre": "N"})
        api.session.request.return_value = MagicMock(status_code=200, content=b'{"ok":true}', json=lambda: {"ok": True})
        self.assertTrue(api.guardar({"nombre": "M"})["ok"])


class TestVentasApiExtra(unittest.TestCase):
    def test_listar(self):
        api = _api(VentasApi, "")
        resp = MagicMock(status_code=200, content=b'[{"id":1,"facturacion":10}]', json=lambda: [{"id": 1, "facturacion": 10}])
        api.session.request.return_value = resp
        self.assertEqual(api.listar(), [{"id": 1, "facturacion": 10}])


class TestDetalleFacturacionApiExtra(unittest.TestCase):
    def test_listar(self):
        api = _api(DetalleFacturacionApi, "detalle_facturacion")
        resp = MagicMock(status_code=200, content=b'[{"id":1}]', json=lambda: [{"id": 1}])
        api.session.request.return_value = resp
        self.assertEqual(api.listar(), [{"id": 1}])
        api.session.request.return_value = MagicMock(status_code=200, content=b'{"ok":true}', json=lambda: {"ok": True})
        self.assertTrue(api.crear({"a": 1})["ok"])
        self.assertTrue(api.actualizar(1, {"a": 1})["ok"])
        self.assertTrue(api.eliminar(1)["ok"])


class TestUsuarioModelExtra(unittest.TestCase):
    def test_puede_varios(self):
        for rol in ("admin", "gerente", "empleado"):
            u = Usuario(rol=rol)
            self.assertTrue(u.puede("ver"))
        u = Usuario(rol="admin")
        for p in ("clientes", "empleados", "proveedores", "productos", "stock",
                  "facturacion", "ventas", "roles", "historial", "configuracion",
                  "estados"):
            self.assertTrue(u.puede(p))

    def test_nombre_completo_varios(self):
        self.assertEqual(Usuario(nombre="A", apellido="B").nombre_completo, "A B")
        self.assertEqual(Usuario(nombre="A").nombre_completo, "A")
        self.assertEqual(Usuario().nombre_completo, "")

    def test_desde_fila_varios(self):
        fila = (1, "A", "B", "D", "T", "E", "Di", 1, "h")
        u = Usuario.desde_fila(fila)
        self.assertEqual(u.id, 1)
        self.assertTrue(u.habilitado)
        self.assertEqual(u.contrasenia, "h")
        self.assertIsNone(Usuario.desde_fila(None))


class TestSeguridadExtra3(unittest.TestCase):
    def test_hash_verificar_varios(self):
        for pwd in ("a", "clave123", "x" * 50):
            h = __import__("seguridad").hashear_contrasenia(pwd)
            self.assertTrue(__import__("seguridad").verificar_contrasenia(pwd, h))
            self.assertFalse(__import__("seguridad").verificar_contrasenia(pwd + "x", h))

    def test_vacio(self):
        s = __import__("seguridad")
        self.assertEqual(s.hashear_contrasenia(""), "")
        self.assertFalse(s.verificar_contrasenia("", "x"))
        self.assertFalse(s.verificar_contrasenia("x", ""))


class TestConfigExtra3(unittest.TestCase):
    def test_keys(self):
        from config import DB_CONFIG
        for k in ("host", "port", "user", "password", "database", "connection_timeout"):
            self.assertIn(k, DB_CONFIG)


class TestUtilsExtra3(unittest.TestCase):
    def test_a_booleano_varios(self):
        for v in ("1", "true", "si", "sí", "yes", "y", "habilitado"):
            self.assertTrue(__import__("utils").a_booleano(v))
        for v in ("0", "false", "no", "", "foo"):
            self.assertFalse(__import__("utils").a_booleano(v))


if __name__ == "__main__":
    unittest.main()
