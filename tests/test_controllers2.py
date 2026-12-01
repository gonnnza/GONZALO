"""Pruebas de los controladores CRUD restantes."""

import unittest
from unittest.mock import MagicMock

from controllers.estado import EstadoController
from controllers.roles import RolesController
from controllers.proveedor import ProveedorController
from controllers.producto import ProductoController
from controllers.producto_cantidad import ProductoCantidadController
from controllers.usuario import UsuarioController
from controllers.usuario_rol import UsuarioRolController


class TestEstadoController2(unittest.TestCase):
    def test_listar(self):
        api = MagicMock()
        api.get_estados.return_value = [{"id": 1, "estado": "Pendiente", "habilitado": 1}]
        c = EstadoController(api=api)
        self.assertEqual(c.listar(), [(1, "Pendiente", "Sí")])
    def test_guardar(self):
        api = MagicMock()
        EstadoController(api=api).guardar("X", 1)
        api.post_estado.assert_called_once_with({"estado": "X", "habilitado": 1})
    def test_modificar(self):
        api = MagicMock()
        EstadoController(api=api).modificar(2, "Y", 0)
        api.update_estado.assert_called_once_with(2, {"estado": "Y", "habilitado": 0})
    def test_eliminar(self):
        api = MagicMock()
        EstadoController(api=api).eliminar(2)
        api.delete_estado.assert_called_once_with(2)


class TestRolesController2(unittest.TestCase):
    def test_listar(self):
        api = MagicMock()
        api.get_roles.return_value = [{"id": 1, "nombre": "Admin", "habilitado": 1}]
        self.assertEqual(RolesController(api=api).listar(), [(1, "Admin", "Sí")])
    def test_guardar(self):
        api = MagicMock()
        RolesController(api=api).guardar("R", 1)
        api.post_rol.assert_called_once_with({"nombre": "R", "habilitado": 1})
    def test_modificar(self):
        api = MagicMock()
        RolesController(api=api).modificar(2, "R2", 0)
        api.update_rol.assert_called_once_with(2, {"nombre": "R2", "habilitado": 0})
    def test_eliminar(self):
        api = MagicMock()
        RolesController(api=api).eliminar(2)
        api.delete_rol.assert_called_once_with(2)


class TestProveedorController2(unittest.TestCase):
    def test_listar(self):
        api = MagicMock()
        api.get_proveedores.return_value = [{"id": 1, "nombre": "P", "telefono": "1", "email": "e", "direccion": "d", "habilitado": 1}]
        self.assertEqual(ProveedorController(api=api).listar(), [(1, "P", "1", "e", "d", "Sí")])
    def test_guardar(self):
        api = MagicMock()
        ProveedorController(api=api).guardar("P", "t", "e", "d", 1)
        api.post_proveedor.assert_called_once()
    def test_modificar(self):
        api = MagicMock()
        ProveedorController(api=api).modificar(2, "P2", "t2", "e2", "d2", 0)
        api.update_proveedor.assert_called_once()
    def test_eliminar(self):
        api = MagicMock()
        ProveedorController(api=api).eliminar(2)
        api.delete_proveedor.assert_called_once_with(2)


class TestProductoController2(unittest.TestCase):
    def test_listar(self):
        api = MagicMock()
        api.get_productos.return_value = [{"id": 1, "nombre": "Prod", "id_proveedor": 3, "precio": 10.5, "habilitado": 1}]
        self.assertEqual(ProductoController(api=api).listar(), [(1, "Prod", 3, 10.5, "Sí")])
    def test_guardar(self):
        api = MagicMock()
        ProductoController(api=api).guardar("P", 1, 5.0, 1)
        api.post_producto.assert_called_once()
    def test_modificar(self):
        api = MagicMock()
        ProductoController(api=api).modificar(2, "P2", 2, 6.0, 0)
        api.update_producto.assert_called_once()
    def test_eliminar(self):
        api = MagicMock()
        ProductoController(api=api).eliminar(2)
        api.delete_producto.assert_called_once_with(2)


class TestProductoCantidadController2(unittest.TestCase):
    def test_listar(self):
        api = MagicMock()
        api.get_productos_cantidad.return_value = [{"id": 1, "id_producto": 2, "id_estado": 3, "cantidad": 5, "habilitado": 1}]
        self.assertEqual(ProductoCantidadController(api=api).listar(), [(1, 2, 3, 5, "Sí")])
    def test_guardar(self):
        api = MagicMock()
        ProductoCantidadController(api=api).guardar(1, 2, 3, 1)
        api.post_producto_cantidad.assert_called_once()
    def test_modificar(self):
        api = MagicMock()
        ProductoCantidadController(api=api).modificar(4, 1, 2, 3, 0)
        api.update_producto_cantidad.assert_called_once()
    def test_eliminar(self):
        api = MagicMock()
        ProductoCantidadController(api=api).eliminar(4)
        api.delete_producto_cantidad.assert_called_once_with(4)


class TestUsuarioController2(unittest.TestCase):
    def test_listar(self):
        api = MagicMock()
        api.get_usuarios.return_value = [{"id": 1, "nombre": "A", "apellido": "B", "dni": "1", "telefono": "t", "email": "e", "direccion": "d", "habilitado": 1}]
        self.assertEqual(UsuarioController(api=api).listar(), [(1, "A", "B", "1", "t", "e", "d", "Sí")])
    def test_guardar(self):
        api = MagicMock()
        UsuarioController(api=api).guardar("A", "B", "1", "t", "e", "d", 1, "pass")
        api.post_usuario.assert_called_once()
    def test_modificar_con_contrasenia(self):
        api = MagicMock()
        UsuarioController(api=api).modificar(2, "A", "B", "1", "t", "e", "d", 1, "pass")
        llamada = api.update_usuario.call_args
        self.assertIn("contrasenia", llamada.args[1])
    def test_modificar_sin_contrasenia(self):
        api = MagicMock()
        UsuarioController(api=api).modificar(2, "A", "B", "1", "t", "e", "d", 1, "")
        llamada = api.update_usuario.call_args
        self.assertNotIn("contrasenia", llamada.args[1])
    def test_eliminar(self):
        api = MagicMock()
        UsuarioController(api=api).eliminar(2)
        api.delete_usuario.assert_called_once_with(2)


class TestUsuarioRolController2(unittest.TestCase):
    def test_listar(self):
        api = MagicMock()
        api.listar.return_value = [{"id_usuario": 1, "id_rol": 2}]
        self.assertEqual(UsuarioRolController(api=api).listar(), [(1, 2)])
    def test_asignar_quitar(self):
        api = MagicMock()
        c = UsuarioRolController(api=api)
        c.asignar(1, 2)
        api.crear.assert_called_once_with({"id_usuario": 1, "id_rol": 2})
        c.quitar(1, 2)
        api.eliminar.assert_called_once_with(1, 2)
    def test_guardar_eliminar_alias(self):
        api = MagicMock()
        c = UsuarioRolController(api=api)
        c.guardar(1, 2)
        api.crear.assert_called_once()
        c.eliminar(1, 2)
        api.eliminar.assert_called_once()


class TestClienteController(unittest.TestCase):
    def test_listar(self):
        from controllers.cliente import ClienteController
        api = MagicMock()
        api.listar.return_value = [{"id": 1, "nombre": "C", "apellido": "D", "dni": "1", "telefono": "t", "email": "e", "direccion": "d", "ciudad": "ci", "provincia": "pr", "codigo_postal": "cp", "pais": "pa", "edad": 20, "habilitado": 1}]
        c = ClienteController(api=api)
        out = c.listar()
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0][0], 1)
        self.assertEqual(out[0][12], "Sí")
    def test_guardar(self):
        from controllers.cliente import ClienteController
        api = MagicMock()
        ClienteController(api=api).guardar("C", "D", "1", "t", "e", "d", "ci", "pr", "cp", "pa", 20, 1)
        api.crear.assert_called_once()
    def test_modificar(self):
        from controllers.cliente import ClienteController
        api = MagicMock()
        ClienteController(api=api).modificar(2, "C2", "D2", "2", "t2", "e2", "d2", "ci2", "pr2", "cp2", "pa2", 30, 0)
        api.actualizar.assert_called_once()
    def test_eliminar(self):
        from controllers.cliente import ClienteController
        api = MagicMock()
        ClienteController(api=api).eliminar(2)
        api.eliminar.assert_called_once_with(2)


if __name__ == "__main__":
    unittest.main()
