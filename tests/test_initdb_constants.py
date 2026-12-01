"""Pruebas de las constantes y helpers puros de init_db (sin MySQL)."""

import unittest
import init_db


class TestInitDbConstants(unittest.TestCase):
    def test_tablas_no_vacia(self):
        self.assertTrue(len(init_db.TABLAS) >= 10)

    def test_tablas_son_strings(self):
        for t in init_db.TABLAS:
            self.assertIsInstance(t, str)
            self.assertIn("CREATE TABLE", t)

    def test_roles_iniciales(self):
        self.assertIn(("Administrador", 1), init_db.ROLES_INICIALES)
        self.assertIn(("Gerente", 1), init_db.ROLES_INICIALES)
        self.assertIn(("Empleado", 1), init_db.ROLES_INICIALES)

    def test_estados_iniciales(self):
        self.assertIn(("Pendiente", 1), init_db.ESTADOS_INICIALES)
        self.assertIn(("Pagado", 1), init_db.ESTADOS_INICIALES)

    def test_admin_email(self):
        self.assertEqual(init_db.ADMIN_EMAIL, "admin@facturacion.com")
        self.assertEqual(init_db.ADMIN_CONTRASENIA, "admin123")

    def test_columnas_nuevas(self):
        self.assertIn("facturacion", init_db.COLUMNAS_NUEVAS)
        self.assertIn("numero", init_db.COLUMNAS_NUEVAS["facturacion"])
        self.assertIn("detalle_facturacion", init_db.COLUMNAS_NUEVAS)
        self.assertIn("producto", init_db.COLUMNAS_NUEVAS)

    def test_permisos_definidos(self):
        self.assertTrue(len(init_db.PERMISOS) >= 10)
        claves = [p[0] for p in init_db.PERMISOS]
        self.assertIn("clientes.ver", claves)
        self.assertIn("facturacion.escribir", claves)

    def test_permisos_por_rol(self):
        self.assertIn("Administrador", init_db.PERMISOS_POR_ROL)
        self.assertIn("Gerente", init_db.PERMISOS_POR_ROL)
        self.assertIn("Empleado", init_db.PERMISOS_POR_ROL)
        self.assertEqual(init_db.PERMISOS_POR_ROL["Administrador"], [p[0] for p in init_db.PERMISOS])

    def test_hashear_contrasenia_importado(self):
        h = init_db.hashear_contrasenia("x")
        self.assertTrue(h.startswith("pbkdf2_sha256$"))

    def test_asegurar_columnas_existe(self):
        self.assertTrue(callable(init_db.asegurar_columnas))

    def test_asegurar_indices_existe(self):
        self.assertTrue(callable(init_db.asegurar_indices))


if __name__ == "__main__":
    unittest.main()
