"""Pruebas unitarias amplias del núcleo de GONZALO (sin dependencias de Tk/MySQL)."""

import os
import unittest
from unittest.mock import MagicMock, patch

from apis_call.base import (
    ApiError,
    ApiBase,
    CrudApi,
    BASE_URL,
    TIMEOUT,
    _serializar,
    establecer_token,
    obtener_token,
    cerrar_sesion_api,
    registrar_manejador_sesion,
)
from config import DB_CONFIG
from controllers.base import filas, numero_o_vacio, si_no, texto
from controllers.facturacion import FacturacionController
from controllers.login import LoginController
from errors import AppError, ConexionError, CredencialesInvalidas, UsuarioDeshabilitado, ValidacionError
from models.usuario import Usuario
from seguridad import hashear_contrasenia, verificar_contrasenia
from utils import a_booleano


# ---------------------------------------------------------------------------
# utils.a_booleano
# ---------------------------------------------------------------------------
class TestABooleano(unittest.TestCase):
    def test_bool(self):
        self.assertTrue(a_booleano(True))
        self.assertFalse(a_booleano(False))

    def test_int(self):
        self.assertTrue(a_booleano(1))
        self.assertTrue(a_booleano(42))
        self.assertFalse(a_booleano(0))

    def test_float(self):
        self.assertTrue(a_booleano(1.5))
        self.assertFalse(a_booleano(0.0))

    def test_strings_verdaderos(self):
        for v in ("1", "true", "si", "sí", "yes", "y", "habilitado", " SI ", "TRUE"):
            self.assertTrue(a_booleano(v), v)

    def test_strings_falsos(self):
        for v in ("0", "false", "no", "n", "", "   ", "foo"):
            self.assertFalse(a_booleano(v), v)

    def test_none(self):
        self.assertFalse(a_booleano(None))


# ---------------------------------------------------------------------------
# errors
# ---------------------------------------------------------------------------
class TestErrors(unittest.TestCase):
    def test_jerarquia(self):
        self.assertTrue(issubclass(ConexionError, AppError))
        self.assertTrue(issubclass(CredencialesInvalidas, AppError))
        self.assertTrue(issubclass(UsuarioDeshabilitado, AppError))
        self.assertTrue(issubclass(ValidacionError, AppError))
        self.assertTrue(issubclass(AppError, Exception))

    def test_instanciacion(self):
        for cls in (AppError, ConexionError, CredencialesInvalidas,
                    UsuarioDeshabilitado, ValidacionError):
            err = cls("msg")
            self.assertEqual(str(err), "msg")


# ---------------------------------------------------------------------------
# controllers.base
# ---------------------------------------------------------------------------
class TestControllersBase(unittest.TestCase):
    def test_si_no(self):
        self.assertEqual(si_no(1), "Sí")
        self.assertEqual(si_no(0), "No")
        self.assertEqual(si_no(True), "Sí")
        self.assertEqual(si_no(False), "No")
        self.assertEqual(si_no("1"), "Sí")

    def test_texto(self):
        self.assertEqual(texto(None), "")
        self.assertEqual(texto(""), "")
        self.assertEqual(texto(0), "0")
        self.assertEqual(texto("abc"), "abc")

    def test_numero_o_vacio(self):
        self.assertEqual(numero_o_vacio(None), "")
        self.assertEqual(numero_o_vacio(0), 0)
        self.assertEqual(numero_o_vacio(5), 5)
        self.assertEqual(numero_o_vacio(""), "")

    def test_filas(self):
        self.assertEqual(filas([1, 2, 3]), [1, 2, 3])
        self.assertEqual(filas(None), [])
        self.assertEqual(filas("x"), [])
        self.assertEqual(filas({"a": 1}), [])


# ---------------------------------------------------------------------------
# models.Usuario
# ---------------------------------------------------------------------------
class TestUsuarioModel(unittest.TestCase):
    def test_defaults(self):
        u = Usuario()
        self.assertEqual(u.nombre, "")
        self.assertEqual(u.id_roles, [])
        self.assertEqual(u.roles, [])
        self.assertEqual(u.permisos, [])
        self.assertEqual(u.rol, "empleado")
        self.assertTrue(u.habilitado)

    def test_nombre_completo(self):
        self.assertEqual(Usuario(nombre="Ana", apellido="Pérez").nombre_completo, "Ana Pérez")
        self.assertEqual(Usuario(nombre="Ana").nombre_completo, "Ana")
        self.assertEqual(Usuario().nombre_completo, "")

    def test_propiedades_rol(self):
        self.assertTrue(Usuario(rol="admin").es_admin)
        self.assertFalse(Usuario(rol="admin").es_gerente)
        self.assertTrue(Usuario(rol="gerente").es_gerente)
        self.assertFalse(Usuario(rol="gerente").es_admin)

    def test_puede_admin_todo(self):
        u = Usuario(rol="admin")
        for p in ("clientes", "empleados", "proveedores", "productos", "stock",
                  "facturacion", "ventas", "roles", "historial", "configuracion",
                  "estados"):
            self.assertTrue(u.puede(p), p)

    def test_puede_gerente(self):
        u = Usuario(rol="gerente")
        for p in ("clientes", "proveedores", "productos", "stock",
                  "facturacion", "ventas", "estados"):
            self.assertTrue(u.puede(p), p)
        for p in ("empleados", "roles", "historial", "configuracion"):
            self.assertFalse(u.puede(p), p)

    def test_puede_empleado(self):
        u = Usuario(rol="empleado")
        for p in ("clientes", "facturacion", "ventas"):
            self.assertTrue(u.puede(p), p)
        for p in ("proveedores", "productos", "stock", "empleados",
                  "roles", "historial", "configuracion", "estados"):
            self.assertFalse(u.puede(p), p)

    def test_puede_ver_siempre_true(self):
        for rol in ("admin", "gerente", "empleado"):
            self.assertTrue(Usuario(rol=rol).puede("ver"))

    def test_puede_granular_respaldo(self):
        # Sin permisos poblados usa la matriz embebida.
        u = Usuario(rol="empleado", permisos=[])
        self.assertTrue(u.puede("clientes"))
        self.assertFalse(u.puede("proveedores"))
        # Con permisos poblados, exige la clave granular.
        u2 = Usuario(rol="empleado", permisos=["clientes.ver", "clientes.escribir"])
        self.assertTrue(u2.puede("clientes"))
        u3 = Usuario(rol="empleado", permisos=["clientes.ver"])
        self.assertTrue(u3.puede("clientes"))
        u4 = Usuario(rol="empleado", permisos=["proveedores.ver"])
        self.assertFalse(u4.puede("clientes"))

    def test_desde_fila(self):
        fila = (7, "Ana", "Pérez", "123", "111", "a@b.com", "Dir", 1, "hash")
        u = Usuario.desde_fila(fila)
        self.assertEqual(u.id, 7)
        self.assertEqual(u.nombre, "Ana")
        self.assertEqual(u.apellido, "Pérez")
        self.assertEqual(u.dni, "123")
        self.assertEqual(u.telefono, "111")
        self.assertEqual(u.email, "a@b.com")
        self.assertEqual(u.direccion, "Dir")
        self.assertTrue(u.habilitado)
        self.assertEqual(u.contrasenia, "hash")

    def test_desde_fila_vacia(self):
        self.assertIsNone(Usuario.desde_fila(None))
        self.assertIsNone(Usuario.desde_fila([]))

    def test_desde_fila_sin_contrasenia(self):
        fila = (1, "A", "B", "D", "T", "E", "Di", 0)
        u = Usuario.desde_fila(fila)
        self.assertIsNone(u.contrasenia)
        self.assertFalse(u.habilitado)


# ---------------------------------------------------------------------------
# seguridad
# ---------------------------------------------------------------------------
class TestSeguridad(unittest.TestCase):
    def test_hash_no_vacio(self):
        h = hashear_contrasenia("clave123")
        self.assertTrue(h.startswith("pbkdf2_sha256$"))
        self.assertIn("$", h)

    def test_hash_vacio(self):
        self.assertEqual(hashear_contrasenia(""), "")
        self.assertEqual(hashear_contrasenia(None), "")
        self.assertEqual(hashear_contrasenia("   "), "")

    def test_verificar_correcta(self):
        h = hashear_contrasenia("clave123")
        self.assertTrue(verificar_contrasenia("clave123", h))

    def test_verificar_incorrecta(self):
        h = hashear_contrasenia("clave123")
        self.assertFalse(verificar_contrasenia("otra", h))

    def test_verificar_vacia(self):
        self.assertFalse(verificar_contrasenia("", "x"))
        self.assertFalse(verificar_contrasenia("x", ""))

    def test_hash_unico(self):
        self.assertNotEqual(hashear_contrasenia("clave"), hashear_contrasenia("clave"))

    def test_compat_texto_plano(self):
        self.assertTrue(verificar_contrasenia("abc", "abc"))
        self.assertFalse(verificar_contrasenia("abc", "xyz"))

    def test_compat_sha256_prefijo(self):
        import hashlib
        h = "sha256$" + hashlib.sha256(b"clave").hexdigest()
        self.assertTrue(verificar_contrasenia("clave", h))
        self.assertFalse(verificar_contrasenia("otra", h))

    def test_iteraciones(self):
        h = hashear_contrasenia("x")
        partes = h.split("$")
        self.assertEqual(partes[1], "260000")


# ---------------------------------------------------------------------------
# apis_call.base
# ---------------------------------------------------------------------------
class TestBaseApi(unittest.TestCase):
    def setUp(self):
        cerrar_sesion_api()

    def tearDown(self):
        cerrar_sesion_api()

    def test_serializar_date(self):
        from datetime import date, datetime
        from decimal import Decimal
        self.assertEqual(_serializar(date(2026, 1, 2)), "2026-01-02")
        self.assertEqual(_serializar(datetime(2026, 1, 2, 3, 4)), "2026-01-02T03:04:00")
        self.assertEqual(_serializar(Decimal("12.5")), 12.5)
        self.assertEqual(_serializar("abc"), "abc")
        self.assertEqual(_serializar(5), 5)

    def test_token_local(self):
        establecer_token("t1.t2")
        self.assertEqual(obtener_token(), "t1.t2")
        cerrar_sesion_api()
        self.assertIsNone(obtener_token())

    def test_token_vacio(self):
        establecer_token("")
        self.assertIsNone(obtener_token())
        establecer_token(None)
        self.assertIsNone(obtener_token())

    def test_manejador_401(self):
        llamado = {"n": 0}

        def cb():
            llamado["n"] += 1

        registrar_manejador_sesion(cb)
        # Simulamos 401 con token presente.
        establecer_token("tok")
        api = ApiBase.__new__(ApiBase)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "usuario"
        api.session = MagicMock()
        resp = MagicMock()
        resp.status_code = 401
        resp.content = b'{"error":"x"}'
        resp.json.return_value = {"error": "x"}
        api.session.request.return_value = resp
        try:
            api._request("GET", "listar.php")
        except ApiError:
            pass
        self.assertEqual(llamado["n"], 1)
        self.assertIsNone(obtener_token())
        cerrar_sesion_api()
        registrar_manejador_sesion(None)

    def test_request_ok(self):
        establecer_token(None)
        api = ApiBase.__new__(ApiBase)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "usuario"
        api.session = MagicMock()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'[{"id":1}]'
        resp.json.return_value = [{"id": 1}]
        api.session.request.return_value = resp
        out = api._request("GET", "listar.php")
        self.assertEqual(out, [{"id": 1}])

    def test_request_error_status(self):
        api = ApiBase.__new__(ApiBase)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "usuario"
        api.session = MagicMock()
        resp = MagicMock()
        resp.status_code = 400
        resp.content = b'{"error":"mal"}'
        resp.json.return_value = {"error": "mal"}
        api.session.request.return_value = resp
        with self.assertRaises(ApiError) as ctx:
            api._request("GET", "listar.php")
        self.assertEqual(str(ctx.exception), "mal")
        self.assertEqual(ctx.exception.status_code, 400)

    def test_request_ok_false(self):
        api = ApiBase.__new__(ApiBase)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "usuario"
        api.session = MagicMock()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'{"ok":false,"error":"no"}'
        resp.json.return_value = {"ok": False, "error": "no"}
        api.session.request.return_value = resp
        with self.assertRaises(ApiError):
            api._request("GET", "listar.php")

    def test_request_conexion(self):
        api = ApiBase.__new__(ApiBase)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "usuario"
        api.session = MagicMock()
        import requests as r
        api.session.request.side_effect = r.RequestException("boom")
        with self.assertRaises(ApiError):
            api._request("GET", "listar.php")

    def test_crud_api_listar_obtener(self):
        api = CrudApi.__new__(CrudApi)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "usuario"
        api.session = MagicMock()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'[{"id":1},{"id":2}]'
        resp.json.return_value = [{"id": 1}, {"id": 2}]
        api.session.request.return_value = resp
        self.assertEqual(api.listar(), [{"id": 1}, {"id": 2}])
        api.listar = MagicMock(side_effect=lambda **k: [{"id": 1}] if k.get("id") == 1 else [])
        self.assertEqual(api.obtener(1), {"id": 1})
        self.assertIsNone(api.obtener(99))

    def test_crud_crear_actualizar_eliminar(self):
        api = CrudApi.__new__(CrudApi)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "usuario"
        api.session = MagicMock()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'{"ok":true}'
        resp.json.return_value = {"ok": True}
        api.session.request.return_value = resp
        api.crear({"nombre": "A", "id": 5})
        llamada = api.session.request.call_args
        self.assertEqual(llamada.kwargs["json"], {"nombre": "A"})
        api.actualizar(7, {"nombre": "B"})
        llamada = api.session.request.call_args
        self.assertEqual(llamada.kwargs["json"], {"nombre": "B", "id": 7})
        api.eliminar(7)
        llamada = api.session.request.call_args
        self.assertEqual(llamada.kwargs["params"], {"id": 7})

    def test_headers_token(self):
        establecer_token("tok")
        api = ApiBase.__new__(ApiBase)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "usuario"
        api.session = MagicMock()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b"{}"
        resp.json.return_value = {}
        api.session.request.return_value = resp
        api._request("GET", "listar.php")
        kwargs = api.session.request.call_args.kwargs
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer tok")
        self.assertEqual(kwargs["headers"]["X-Auth-Token"], "tok")
        cerrar_sesion_api()


# ---------------------------------------------------------------------------
# controllers.base
# ---------------------------------------------------------------------------
class TestControllersBaseExtra(unittest.TestCase):
    def test_filas_con_listas_anidadas(self):
        self.assertEqual(filas([[1], [2]]), [[1], [2]])


# ---------------------------------------------------------------------------
# controllers.login
# ---------------------------------------------------------------------------
class TestLoginControllerExtra(unittest.TestCase):
    def test_login_exitoso_roles(self):
        api = MagicMock()
        api.login.return_value = {
            "token": "firma.secreta",
            "usuario": {
                "id": 7,
                "nombre": "Ana",
                "apellido": "Pérez",
                "email": "ana@ejemplo.com",
                "habilitado": 1,
                "roles": ["Administrador"],
                "rol": "admin",
                "permisos": ["clientes.ver"],
            },
        }
        u = LoginController(api=api).iniciar_sesion("ana@ejemplo.com", "clave123")
        self.assertEqual(u.id, 7)
        self.assertEqual(u.rol, "admin")
        self.assertEqual(u.roles, ["Administrador"])
        self.assertEqual(u.permisos, ["clientes.ver"])
        self.assertEqual(u.token, "firma.secreta")
        self.assertTrue(u.es_admin)

    def test_login_sin_usuario(self):
        api = MagicMock()
        api.login.return_value = {"token": "x"}
        with self.assertRaises(CredencialesInvalidas):
            LoginController(api=api).iniciar_sesion("a@b.com", "x")

    def test_login_api_error(self):
        from apis_call import ApiError
        api = MagicMock()
        api.login.side_effect = ApiError("boom")
        with self.assertRaises(CredencialesInvalidas):
            LoginController(api=api).iniciar_sesion("a@b.com", "x")

    def test_login_roles_no_lista(self):
        api = MagicMock()
        api.login.return_value = {
            "token": "t",
            "usuario": {"id": 1, "nombre": "A", "roles": "no-lista", "habilitado": 1},
        }
        u = LoginController(api=api).iniciar_sesion("a@b.com", "x")
        self.assertEqual(u.roles, [])

    def test_login_rol_default(self):
        api = MagicMock()
        api.login.return_value = {
            "token": "t",
            "usuario": {"id": 1, "nombre": "A", "habilitado": 1},
        }
        u = LoginController(api=api).iniciar_sesion("a@b.com", "x")
        self.assertEqual(u.rol, "empleado")


# ---------------------------------------------------------------------------
# controllers.facturacion
# ---------------------------------------------------------------------------
class TestFacturacionController(unittest.TestCase):
    def test_listar(self):
        api = MagicMock()
        api.get_facturaciones.return_value = [
            {"id": 1, "fecha": "2026-01-01", "id_usuario": 2, "id_estado": 3,
             "total": 100.0, "habilitado": 1},
            {"id": 2, "fecha": None, "id_usuario": None, "id_estado": None,
             "total": 0, "habilitado": 0},
        ]
        c = FacturacionController(api=api)
        filas_out = c.listar()
        self.assertEqual(len(filas_out), 2)
        self.assertEqual(filas_out[0][0], 1)
        self.assertEqual(filas_out[0][5], "Sí")
        self.assertEqual(filas_out[1][5], "No")

    def test_emitir_delega(self):
        api = MagicMock()
        api.emitir.return_value = {"id": 9, "total": 10.0}
        c = FacturacionController(api=api)
        out = c.emitir({"accion": "crear"})
        self.assertEqual(out, {"id": 9, "total": 10.0})
        api.emitir.assert_called_once_with({"accion": "crear"})

    def test_detalles(self):
        api = MagicMock()
        api.detalles.return_value = [{"id_producto": 1}]
        c = FacturacionController(api=api)
        self.assertEqual(c.detalles(5), [{"id_producto": 1}])

    def test_obtener(self):
        api = MagicMock()
        api.obtener.return_value = {"id": 3}
        c = FacturacionController(api=api)
        self.assertEqual(c.obtener(3), {"id": 3})

    def test_guardar_modificar_eliminar(self):
        api = MagicMock()
        c = FacturacionController(api=api)
        c.guardar("2026-01-01", 1, 2, 50.0, 1)
        api.post_facturacion.assert_called_once()
        c.modificar(9, "2026-01-01", 1, 2, 50.0, 1)
        api.update_facturacion.assert_called_once_with(9, {
            "fecha": "2026-01-01", "id_usuario": 1, "id_estado": 2,
            "total": 50.0, "habilitado": 1,
        })
        c.eliminar(9)
        api.delete_facturacion.assert_called_once_with(9)


# ---------------------------------------------------------------------------
# config
# ---------------------------------------------------------------------------
class TestConfig(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(DB_CONFIG["host"], "localhost")
        self.assertEqual(DB_CONFIG["port"], 3306)
        self.assertEqual(DB_CONFIG["user"], "root")
        self.assertEqual(DB_CONFIG["password"], "")
        self.assertEqual(DB_CONFIG["database"], "sistema_facturacion")

    @patch.dict(os.environ, {"DB_HOST": "h", "DB_PORT": "3307", "DB_USER": "u",
                            "DB_PASSWORD": "p", "DB_NAME": "dbx", "DB_TIMEOUT": "9"})
    def test_env_override(self):
        import importlib
        import config
        importlib.reload(config)
        self.assertEqual(config.DB_CONFIG["host"], "h")
        self.assertEqual(config.DB_CONFIG["port"], 3307)
        self.assertEqual(config.DB_CONFIG["user"], "u")
        self.assertEqual(config.DB_CONFIG["password"], "p")
        self.assertEqual(config.DB_CONFIG["database"], "dbx")
        self.assertEqual(config.DB_CONFIG["connection_timeout"], 9)
        # restaurar
        importlib.reload(config)


# ---------------------------------------------------------------------------
# auth api
# ---------------------------------------------------------------------------
class TestAuthApi(unittest.TestCase):
    def _api(self):
        from apis_call.auth import AuthApi
        api = AuthApi.__new__(AuthApi)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "auth"
        api.session = MagicMock()
        return api

    def test_login_guarda_token(self):
        api = self._api()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'{"token":"tok","usuario":{"id":1}}'
        resp.json.return_value = {"token": "tok", "usuario": {"id": 1}}
        api.session.request.return_value = resp
        cerrar_sesion_api()
        out = api.login("a@b.com", "x")
        self.assertEqual(out["token"], "tok")
        self.assertEqual(obtener_token(), "tok")
        cerrar_sesion_api()

    def test_registrar(self):
        api = self._api()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'{"ok":true,"rol":"Empleado"}'
        resp.json.return_value = {"ok": True, "rol": "Empleado"}
        api.session.request.return_value = resp
        out = api.registrar({"nombre": "A"})
        self.assertEqual(out["rol"], "Empleado")

    def test_recuperar(self):
        api = self._api()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'{"ok":true,"mensaje":"ok"}'
        resp.json.return_value = {"ok": True, "mensaje": "ok"}
        api.session.request.return_value = resp
        out = api.recuperar("a@b.com", "123", "nueva123")
        self.assertTrue(out["ok"])


# ---------------------------------------------------------------------------
# facturacion api
# ---------------------------------------------------------------------------
class TestFacturacionApi(unittest.TestCase):
    def _api(self):
        from apis_call.facturacion import FacturacionApi
        api = FacturacionApi.__new__(FacturacionApi)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "facturacion"
        api.session = MagicMock()
        return api

    def test_emitir(self):
        api = self._api()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'{"ok":true,"id":5,"total":10.0}'
        resp.json.return_value = {"ok": True, "id": 5, "total": 10.0}
        api.session.request.return_value = resp
        out = api.emitir({"accion": "crear", "items": []})
        self.assertEqual(out["id"], 5)
        llamada = api.session.request.call_args
        self.assertEqual(llamada.kwargs["json"]["accion"], "crear")

    def test_detalles(self):
        from apis_call.detalle_facturacion import DetalleFacturacionApi
        api2 = DetalleFacturacionApi.__new__(DetalleFacturacionApi)
        api2.base_url = "http://x"
        api2.timeout = 1
        api2.recurso = "detalle_facturacion"
        api2.session = MagicMock()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'[{"id_facturacion":3,"id_producto":1},{"id_facturacion":9,"id_producto":2}]'
        resp.json.return_value = [
            {"id_facturacion": 3, "id_producto": 1},
            {"id_facturacion": 9, "id_producto": 2},
        ]
        api2.session.request.return_value = resp
        # FacturacionApi.detalles usa DetalleFacturacionApi().listar(id_facturacion=id)
        with patch("apis_call.facturacion.DetalleFacturacionApi", return_value=api2):
            from apis_call.facturacion import FacturacionApi
            api = FacturacionApi.__new__(FacturacionApi)
            api.base_url = "http://x"
            api.timeout = 1
            api.recurso = "facturacion"
            api.session = MagicMock()
            out = api.detalles(3)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["id_facturacion"], 3)


# ---------------------------------------------------------------------------
# clientes api
# ---------------------------------------------------------------------------
class TestClientesApi(unittest.TestCase):
    def test_crud(self):
        from apis_call.clientes import ClientesApi
        api = ClientesApi.__new__(ClientesApi)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = "cliente"
        api.session = MagicMock()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'[{"id":1}]'
        resp.json.return_value = [{"id": 1}]
        api.session.request.return_value = resp
        self.assertEqual(api.listar(), [{"id": 1}])


# ---------------------------------------------------------------------------
# historial api
# ---------------------------------------------------------------------------
class TestHistorialApi(unittest.TestCase):
    def test_listar(self):
        from apis_call.historial import HistorialApi
        api = HistorialApi.__new__(HistorialApi)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = ""
        api.session = MagicMock()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'{"datos":[],"total":0,"paginas":0,"pagina":1}'
        resp.json.return_value = {"datos": [], "total": 0, "paginas": 0, "pagina": 1}
        api.session.request.return_value = resp
        out = api.listar(pagina=2, busqueda="x", por_pagina=5)
        self.assertEqual(out["pagina"], 1)
        kwargs = api.session.request.call_args.kwargs
        self.assertEqual(kwargs["params"]["pagina"], 2)
        self.assertEqual(kwargs["params"]["busqueda"], "x")
        self.assertEqual(kwargs["params"]["por_pagina"], 5)


# ---------------------------------------------------------------------------
# configuracion api
# ---------------------------------------------------------------------------
class TestConfiguracionApi(unittest.TestCase):
    def test_obtener_guardar(self):
        from apis_call.configuracion import ConfiguracionApi
        api = ConfiguracionApi.__new__(ConfiguracionApi)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = ""
        api.session = MagicMock()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'{"nombre":"N"}'
        resp.json.return_value = {"nombre": "N"}
        api.session.request.return_value = resp
        self.assertEqual(api.obtener(), {"nombre": "N"})
        api.guardar({"nombre": "M"})
        llamada = api.session.request.call_args
        self.assertEqual(llamada.kwargs["json"], {"nombre": "M"})


# ---------------------------------------------------------------------------
# ventas api
# ---------------------------------------------------------------------------
class TestVentasApi(unittest.TestCase):
    def test_listar(self):
        from apis_call.ventas import VentasApi
        api = VentasApi.__new__(VentasApi)
        api.base_url = "http://x"
        api.timeout = 1
        api.recurso = ""
        api.session = MagicMock()
        resp = MagicMock()
        resp.status_code = 200
        resp.content = b'[{"id":1,"facturacion":10}]'
        resp.json.return_value = [{"id": 1, "facturacion": 10}]
        api.session.request.return_value = resp
        self.assertEqual(api.listar(), [{"id": 1, "facturacion": 10}])


if __name__ == "__main__":
    unittest.main()
