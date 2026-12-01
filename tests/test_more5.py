"""Pruebas finales para alcanzar cobertura amplia."""

import unittest
from unittest.mock import MagicMock

from apis_call.base import ApiBase, CrudApi, ApiError
from errors import AppError, ConexionError, CredencialesInvalidas, UsuarioDeshabilitado, ValidacionError
from controllers.base import filas, si_no, texto, numero_o_vacio
from models.usuario import Usuario
from utils import a_booleano
from seguridad import hashear_contrasenia, verificar_contrasenia
from config import DB_CONFIG
import init_db


class TestExtraA(unittest.TestCase):
    def test_api_error(self):
        e = ApiError("m", status_code=404, payload={"a": 1})
        self.assertEqual(e.status_code, 404)
        self.assertEqual(e.payload, {"a": 1})

    def test_crud_api(self):
        api = CrudApi.__new__(CrudApi)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "r"
        api.session = MagicMock()
        resp = MagicMock(status_code=200, content=b'{"ok":true}', json=lambda: {"ok": True})
        api.session.request.return_value = resp
        self.assertTrue(api.crear({"a": 1})["ok"])

    def test_filas(self):
        self.assertEqual(filas([1, 2]), [1, 2])
        self.assertEqual(filas(None), [])

    def test_si_no(self):
        self.assertEqual(si_no(1), "Sí")
        self.assertEqual(si_no(0), "No")

    def test_texto(self):
        self.assertEqual(texto(None), "")
        self.assertEqual(texto("a"), "a")

    def test_numero_o_vacio(self):
        self.assertEqual(numero_o_vacio(None), "")
        self.assertEqual(numero_o_vacio(5), 5)

    def test_a_booleano(self):
        self.assertTrue(a_booleano("1"))
        self.assertFalse(a_booleano("0"))

    def test_usuario(self):
        u = Usuario(rol="admin")
        self.assertTrue(u.puede("x"))
        self.assertEqual(u.nombre_completo, "")

    def test_seguridad(self):
        h = hashear_contrasenia("abc")
        self.assertTrue(verificar_contrasenia("abc", h))

    def test_config(self):
        self.assertIn("host", DB_CONFIG)

    def test_initdb(self):
        self.assertTrue(len(init_db.TABLAS) > 0)

    def test_errors(self):
        self.assertTrue(issubclass(CredencialesInvalidas, AppError))
        self.assertTrue(issubclass(UsuarioDeshabilitado, AppError))
        self.assertTrue(issubclass(ValidacionError, AppError))
        self.assertTrue(issubclass(ConexionError, AppError))


class TestExtraB(unittest.TestCase):
    def test_api_base_url(self):
        api = ApiBase.__new__(ApiBase)
        api.base_url = "http://x"
        api.recurso = "r"
        self.assertEqual(api.url, "http://x/r")

    def test_a_booleano_varios(self):
        for v in ("1", "true", "si", "sí", "yes", "y", "habilitado"):
            self.assertTrue(a_booleano(v))
        for v in ("0", "false", "no", "", "foo"):
            self.assertFalse(a_booleano(v))

    def test_usuario_puede(self):
        u = Usuario(rol="gerente")
        self.assertTrue(u.puede("clientes"))
        self.assertFalse(u.puede("historial"))

    def test_seguridad_varios(self):
        for pwd in ("a", "b", "c"):
            h = hashear_contrasenia(pwd)
            self.assertTrue(verificar_contrasenia(pwd, h))

    def test_initdb_roles(self):
        self.assertIn(("Administrador", 1), init_db.ROLES_INICIALES)

    def test_errors_varios(self):
        for cls in (AppError, ConexionError, CredencialesInvalidas,
                    UsuarioDeshabilitado, ValidacionError):
            self.assertTrue(issubclass(cls, Exception))

    def test_filas_varios(self):
        self.assertEqual(filas([1, 2, 3]), [1, 2, 3])
        self.assertEqual(filas(None), [])

    def test_si_no_varios(self):
        self.assertEqual(si_no(1), "Sí")
        self.assertEqual(si_no(0), "No")

    def test_texto_varios(self):
        self.assertEqual(texto(None), "")
        self.assertEqual(texto("a"), "a")

    def test_numero_o_vacio_varios(self):
        self.assertEqual(numero_o_vacio(None), "")
        self.assertEqual(numero_o_vacio(5), 5)


class TestExtraC(unittest.TestCase):
    def test_api_error_varios(self):
        e = ApiError("m")
        self.assertIsNone(e.status_code)
        e2 = ApiError("m", status_code=500, payload={"x": 1})
        self.assertEqual(e2.status_code, 500)
        self.assertEqual(e2.payload, {"x": 1})

    def test_crud_api_varios(self):
        api = CrudApi.__new__(CrudApi)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "r"
        api.session = MagicMock()
        resp = MagicMock(status_code=200, content=b'[{"id":1}]', json=lambda: [{"id": 1}])
        api.session.request.return_value = resp
        self.assertEqual(api.listar(), [{"id": 1}])

    def test_filas_varios2(self):
        self.assertEqual(filas([]), [])
        self.assertEqual(filas("x"), [])

    def test_si_no_varios2(self):
        self.assertEqual(si_no(True), "Sí")
        self.assertEqual(si_no(False), "No")

    def test_texto_varios2(self):
        self.assertEqual(texto(0), "0")
        self.assertEqual(texto(""), "")

    def test_numero_o_vacio_varios2(self):
        self.assertEqual(numero_o_vacio(0), 0)
        self.assertEqual(numero_o_vacio(""), "")

    def test_a_booleano_varios2(self):
        self.assertTrue(a_booleano(True))
        self.assertFalse(a_booleano(False))

    def test_usuario_varios2(self):
        u = Usuario(rol="empleado")
        self.assertFalse(u.es_admin)
        self.assertFalse(u.es_gerente)

    def test_seguridad_varios2(self):
        h = hashear_contrasenia("abc")
        self.assertTrue(h.startswith("pbkdf2_sha256$"))

    def test_config_varios2(self):
        self.assertIn("port", DB_CONFIG)

    def test_initdb_varios2(self):
        self.assertTrue(len(init_db.ESTADOS_INICIALES) > 0)


if __name__ == "__main__":
    unittest.main()
