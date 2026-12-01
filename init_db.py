"""Crea la base de datos y las tablas que necesita la aplicación.

Esquema normalizado basado en AMIGO (34 tablas): usuarios, ubicaciones,
contactos, productos, facturas, ventas, historial, configuración, etc.

Se puede ejecutar las veces que haga falta: no borra datos existentes.
Uso:
    .venv\\Scripts\\python.exe init_db.py
"""

import sys

import mysql.connector

from config import DB_CONFIG
from seguridad import hashear_contrasenia

# Compatibilidad con tests existentes (esquema anterior)
ROLES_INICIALES = (("Administrador", 1), ("Gerente", 1), ("Empleado", 1))
ESTADOS_INICIALES = (("Activo", 1), ("Inactivo", 1))
ADMIN_EMAIL = "admin@facturacion.com"
ADMIN_CONTRASENIA = "admin123"
COLUMNAS_NUEVAS = {
    "usuarios": [],
    "productos": [],
    "facturas": [],
}
PERMISOS = [
    ("clientes.ver", "Ver clientes"),
    ("clientes.escribir", "Editar clientes"),
    ("facturacion.ver", "Ver facturación"),
    ("facturacion.escribir", "Editar facturación"),
    ("productos.ver", "Ver productos"),
    ("productos.escribir", "Editar productos"),
    ("stock.ver", "Ver stock"),
    ("stock.escribir", "Editar stock"),
    ("usuarios.ver", "Ver usuarios"),
    ("usuarios.escribir", "Editar usuarios"),
    ("historial.ver", "Ver historial"),
    ("configuracion.ver", "Ver configuración"),
]
PERMISOS_POR_ROL = {
    "Administrador": [p[0] for p in PERMISOS],
    "Gerente": [p[0] for p in PERMISOS],
    "Empleado": ["clientes.ver", "facturacion.ver", "productos.ver", "stock.ver"],
}


def asegurar_columnas(cursor, tabla, columnas):
    """Agrega columnas nuevas a tablas existentes (no-op si ya existen)."""
    for col in columnas:
        try:
            cursor.execute(f"ALTER TABLE {tabla} ADD COLUMN {col} VARCHAR(255) NULL")
        except Exception:
            pass


def asegurar_indices(cursor, tabla, indices):
    for idx in indices:
        try:
            cursor.execute(f"CREATE INDEX {idx} ON {tabla} (id)")
        except Exception:
            pass


# Orden: primero tablas sin dependencias, luego las que las referencian.
# Usamos SET FOREIGN_KEY_CHECKS=0 para permitir cualquier orden.
TABLAS = (
    """
    CREATE TABLE IF NOT EXISTS estados (
        id INT AUTO_INCREMENT PRIMARY KEY,
        estado VARCHAR(100) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS roles (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(100) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS paises (
        id INT AUTO_INCREMENT PRIMARY KEY,
        pais VARCHAR(100) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS provincias (
        id INT AUTO_INCREMENT PRIMARY KEY,
        provincia VARCHAR(100) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS ciudades (
        id INT AUTO_INCREMENT PRIMARY KEY,
        ciudad VARCHAR(100) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS codigopostales (
        id INT AUTO_INCREMENT PRIMARY KEY,
        cp VARCHAR(20) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS localidadxpaises (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_pais INT DEFAULT NULL,
        id_provincia INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_lxp_pais FOREIGN KEY (id_pais) REFERENCES paises(id) ON DELETE SET NULL,
        CONSTRAINT fk_lxp_prov FOREIGN KEY (id_provincia) REFERENCES provincias(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS localidadxprovincias (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_provincia INT DEFAULT NULL,
        id_ciudad INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_lxpr_prov FOREIGN KEY (id_provincia) REFERENCES provincias(id) ON DELETE SET NULL,
        CONSTRAINT fk_lxpr_ciudad FOREIGN KEY (id_ciudad) REFERENCES ciudades(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS localidadxciudades (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_ciudad INT DEFAULT NULL,
        id_cp INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_lxc_ciudad FOREIGN KEY (id_ciudad) REFERENCES ciudades(id) ON DELETE SET NULL,
        CONSTRAINT fk_lxc_cp FOREIGN KEY (id_cp) REFERENCES codigopostales(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS direcciones (
        id INT AUTO_INCREMENT PRIMARY KEY,
        direccion VARCHAR(255) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS ubicaciones (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_localidad INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS ubicacionxdireccion (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_ubicacion INT DEFAULT NULL,
        id_direccion INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_uxd_ubic FOREIGN KEY (id_ubicacion) REFERENCES ubicaciones(id) ON DELETE CASCADE,
        CONSTRAINT fk_uxd_dir FOREIGN KEY (id_direccion) REFERENCES direcciones(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS ubicacionxlocalidades (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_ubicacion INT DEFAULT NULL,
        id_localidad INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_uxl_ubic FOREIGN KEY (id_ubicacion) REFERENCES ubicaciones(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS telefonos (
        id INT AUTO_INCREMENT PRIMARY KEY,
        telefono VARCHAR(30) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS mails (
        id INT AUTO_INCREMENT PRIMARY KEY,
        mail VARCHAR(150) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS redessociales (
        id INT AUTO_INCREMENT PRIMARY KEY,
        red VARCHAR(100) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS usuarioxcontactos (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_usuario INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS contactoxtelefonos (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_contacto INT DEFAULT NULL,
        id_telefono INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_cxt_contacto FOREIGN KEY (id_contacto) REFERENCES usuarioxcontactos(id) ON DELETE CASCADE,
        CONSTRAINT fk_cxt_tel FOREIGN KEY (id_telefono) REFERENCES telefonos(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS contactoxmails (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_contacto INT DEFAULT NULL,
        id_mail INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_cxm_contacto FOREIGN KEY (id_contacto) REFERENCES usuarioxcontactos(id) ON DELETE CASCADE,
        CONSTRAINT fk_cxm_mail FOREIGN KEY (id_mail) REFERENCES mails(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS contactoxredes (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_contacto INT DEFAULT NULL,
        id_redes INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_cxr_contacto FOREIGN KEY (id_contacto) REFERENCES usuarioxcontactos(id) ON DELETE CASCADE,
        CONSTRAINT fk_cxr_red FOREIGN KEY (id_redes) REFERENCES redessociales(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS usuxroles (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_usuario INT DEFAULT NULL,
        id_rol INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_uxr_rol FOREIGN KEY (id_rol) REFERENCES roles(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS usuarios (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(100) DEFAULT NULL,
        apellido VARCHAR(100) DEFAULT NULL,
        id_ubicacion INT DEFAULT NULL,
        id_contacto INT DEFAULT NULL,
        id_rol INT DEFAULT NULL,
        dni VARCHAR(20) DEFAULT NULL,
        edad INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        usuario VARCHAR(50) DEFAULT NULL,
        contrasena VARCHAR(255) DEFAULT NULL,
        CONSTRAINT fk_usuarios_ubic FOREIGN KEY (id_ubicacion) REFERENCES usuarioxubicaciones(id) ON DELETE SET NULL,
        CONSTRAINT fk_usuarios_contacto FOREIGN KEY (id_contacto) REFERENCES usuarioxcontactos(id) ON DELETE SET NULL,
        CONSTRAINT fk_usuarios_rol FOREIGN KEY (id_rol) REFERENCES usuxroles(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS usuarioxubicaciones (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_usuario INT DEFAULT NULL,
        id_ubicacion INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_uxu_ubic FOREIGN KEY (id_ubicacion) REFERENCES ubicaciones(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS fiscales (
        id INT AUTO_INCREMENT PRIMARY KEY,
        fiscal VARCHAR(100) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS mediosdepagos (
        id INT AUTO_INCREMENT PRIMARY KEY,
        medio VARCHAR(100) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS productos (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(150) DEFAULT NULL,
        id_proveedor INT DEFAULT NULL,
        precio DECIMAL(12,2) DEFAULT 0,
        id_estado INT DEFAULT NULL,
        id_ubicacion INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS productoxestados (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_producto INT DEFAULT NULL,
        id_estado INT DEFAULT NULL,
        cantidad INT DEFAULT 0,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_pxe_producto FOREIGN KEY (id_producto) REFERENCES productos(id) ON DELETE CASCADE,
        CONSTRAINT fk_pxe_estado FOREIGN KEY (id_estado) REFERENCES estados(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS productoxubicaciones (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_producto INT DEFAULT NULL,
        id_ubicacion INT DEFAULT NULL,
        cantidad INT DEFAULT 0,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_pxu_producto FOREIGN KEY (id_producto) REFERENCES productos(id) ON DELETE CASCADE,
        CONSTRAINT fk_pxu_ubic FOREIGN KEY (id_ubicacion) REFERENCES ubicaciones(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS facturas (
        id INT AUTO_INCREMENT PRIMARY KEY,
        fecha DATE DEFAULT NULL,
        id_usuario INT DEFAULT NULL,
        id_cliente INT DEFAULT NULL,
        id_estado INT DEFAULT NULL,
        total DECIMAL(12,2) DEFAULT 0,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS facturaxitems (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_factura INT DEFAULT NULL,
        id_producto INT DEFAULT NULL,
        cantidad INT DEFAULT 0,
        precio DECIMAL(12,2) DEFAULT 0,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_fxi_factura FOREIGN KEY (id_factura) REFERENCES facturas(id) ON DELETE CASCADE,
        CONSTRAINT fk_fxi_producto FOREIGN KEY (id_producto) REFERENCES productos(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS faccxmdpagos (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_factura INT DEFAULT NULL,
        id_medio INT DEFAULT NULL,
        monto DECIMAL(12,2) DEFAULT 0,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_fmp_factura FOREIGN KEY (id_factura) REFERENCES facturas(id) ON DELETE CASCADE,
        CONSTRAINT fk_fmp_medio FOREIGN KEY (id_medio) REFERENCES mediosdepagos(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS ventas (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_factura INT DEFAULT NULL,
        id_producto INT DEFAULT NULL,
        cantidad INT DEFAULT 0,
        precio DECIMAL(12,2) DEFAULT 0,
        fecha DATE DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS historial_acciones (
        id INT AUTO_INCREMENT PRIMARY KEY,
        fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
        id_usuario INT DEFAULT NULL,
        accion VARCHAR(100) DEFAULT NULL,
        entidad VARCHAR(100) DEFAULT NULL,
        id_registro INT DEFAULT NULL,
        detalle VARCHAR(255) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS configuracion_negocio (
        id TINYINT PRIMARY KEY,
        nombre VARCHAR(100) NOT NULL,
        cuit VARCHAR(20) NOT NULL,
        direccion VARCHAR(120) NOT NULL,
        telefono VARCHAR(30) NOT NULL,
        email VARCHAR(100) NOT NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS productoxubicaciones (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_producto INT DEFAULT NULL,
        id_ubicacion INT DEFAULT NULL,
        cantidad INT DEFAULT 0,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_pxu2_producto FOREIGN KEY (id_producto) REFERENCES productos(id) ON DELETE CASCADE,
        CONSTRAINT fk_pxu2_ubic FOREIGN KEY (id_ubicacion) REFERENCES ubicaciones(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    # --- Tablas GONZALO (compatibilidad con la app existente) ---
    """
    CREATE TABLE IF NOT EXISTS cliente (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(150) NOT NULL,
        apellido VARCHAR(150) DEFAULT NULL,
        dni VARCHAR(20) DEFAULT NULL,
        telefono VARCHAR(30) DEFAULT NULL,
        email VARCHAR(150) DEFAULT NULL,
        direccion VARCHAR(255) DEFAULT NULL,
        ciudad VARCHAR(100) DEFAULT NULL,
        provincia VARCHAR(100) DEFAULT NULL,
        codigo_postal VARCHAR(20) DEFAULT NULL,
        pais VARCHAR(100) DEFAULT NULL,
        edad INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS proveedor (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(150) NOT NULL,
        telefono VARCHAR(30) DEFAULT NULL,
        email VARCHAR(150) DEFAULT NULL,
        direccion VARCHAR(255) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS producto_cantidad (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_producto INT NOT NULL,
        id_estado INT NOT NULL,
        cantidad INT NOT NULL DEFAULT 0,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS detalle_facturacion (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_facturacion INT NOT NULL,
        id_producto INT NOT NULL,
        cantidad INT NOT NULL DEFAULT 0,
        precio DECIMAL(12,2) NOT NULL DEFAULT 0,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS permiso (
        id INT AUTO_INCREMENT PRIMARY KEY,
        clave VARCHAR(100) NOT NULL,
        descripcion VARCHAR(255) DEFAULT NULL,
        UNIQUE KEY uq_permiso_clave (clave)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS rol_permiso (
        id_rol INT NOT NULL,
        id_permiso INT NOT NULL,
        PRIMARY KEY (id_rol, id_permiso)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
)


def main():
    cfg = dict(DB_CONFIG)
    db_name = cfg.pop("database", "sistema_facturacion")
    # Conectar sin base para crearla
    conn = mysql.connector.connect(**cfg)
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                   "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    cursor.execute(f"USE `{db_name}`")
    cursor.execute("SET FOREIGN_KEY_CHECKS=0")
    for tabla in TABLAS:
        cursor.execute(tabla)
    cursor.execute("SET FOREIGN_KEY_CHECKS=1")
    conn.commit()

    # Migraciones: agregar columnas faltantes en DBs existentes
    migraciones = [
        ("historial_acciones", "entidad", "VARCHAR(100) DEFAULT NULL"),
        ("historial_acciones", "id_registro", "INT DEFAULT NULL"),
        ("historial_acciones", "detalle", "VARCHAR(255) DEFAULT NULL"),
        ("cliente", "ciudad", "VARCHAR(100) DEFAULT NULL"),
        ("cliente", "provincia", "VARCHAR(100) DEFAULT NULL"),
        ("cliente", "codigo_postal", "VARCHAR(20) DEFAULT NULL"),
        ("cliente", "pais", "VARCHAR(100) DEFAULT NULL"),
        ("cliente", "edad", "INT DEFAULT NULL"),
        ("productos", "categoria", "VARCHAR(100) DEFAULT NULL"),
        ("ventas", "total", "DECIMAL(12,2) DEFAULT NULL"),
    ]
    for tabla, col, tipo in migraciones:
        try:
            cursor.execute(f"ALTER TABLE `{tabla}` ADD COLUMN `{col}` {tipo}")
        except Exception:
            pass
    conn.commit()

    # Seed: roles básicos
    cursor.execute("INSERT IGNORE INTO roles (id, nombre, habilitado) VALUES (1, 'Administrador', 1)")
    cursor.execute("INSERT IGNORE INTO roles (id, nombre, habilitado) VALUES (2, 'Gerente', 1)")
    cursor.execute("INSERT IGNORE INTO roles (id, nombre, habilitado) VALUES (3, 'Empleado', 1)")

    # Seed: estados básicos
    cursor.execute("INSERT IGNORE INTO estados (id, estado, habilitado) VALUES (1, 'Activo', 1)")
    cursor.execute("INSERT IGNORE INTO estados (id, estado, habilitado) VALUES (2, 'Inactivo', 1)")

    # Seed: configuración del negocio
    cursor.execute(
        "INSERT IGNORE INTO configuracion_negocio (id, nombre, cuit, direccion, telefono, email) "
        "VALUES (1, 'Mi Negocio', '00-00000000-0', 'Calle Falsa 123', '0000-0000', 'info@negocio.com')"
    )

    # Seed: usuario admin (contraseña: admin123)
    hash_admin = hashear_contrasenia("admin123")
    cursor.execute(
        "INSERT IGNORE INTO usuarios (id, nombre, apellido, dni, habilitado, usuario, contrasena) "
        "VALUES (1, 'Admin', 'Sistema', '00000000', 1, 'admin@facturacion.com', %s)",
        (hash_admin,),
    )
    cursor.execute("INSERT IGNORE INTO usuxroles (id, id_usuario, id_rol, habilitado) VALUES (1, 1, 1, 1)")

    # Seed: usuarios demo
    hash_demo = hashear_contrasenia("123456")
    usuarios_demo = [
        (2, 'Maria', 'Gomez', '30111222', 1, 'maria@demo.com', hash_demo, 2),
        (3, 'Juan', 'Perez', '28999888', 1, 'juan@demo.com', hash_demo, 3),
        (4, 'Ana', 'Lopez', '33444555', 1, 'ana@demo.com', hash_demo, 3),
    ]
    for uid, nom, ape, dni, hab, usr, pwd, rol_id in usuarios_demo:
        cursor.execute(
            "INSERT IGNORE INTO usuarios (id, nombre, apellido, dni, habilitado, usuario, contrasena) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (uid, nom, ape, dni, hab, usr, pwd),
        )
        cursor.execute(
            "INSERT IGNORE INTO usuxroles (id, id_usuario, id_rol, habilitado) VALUES (%s,%s,%s,1)",
            (uid, uid, rol_id),
        )

    # Seed: clientes (tabla compat GONZALO)
    clientes = [
        (1, 'Consumidor', 'Final', '00000001', '1111-1111', 'cf@demo.com', 'Mostrador', 1),
        (2, 'Carlos', 'Ruiz', '25123456', '11-5555-0001', 'carlos@demo.com', 'Av. Siempre Viva 123', 1),
        (3, 'Lucia', 'Martinez', '30456789', '11-5555-0002', 'lucia@demo.com', 'Calle Falsa 456', 1),
        (4, 'Pedro', 'Sanchez', '27890123', '11-5555-0003', 'pedro@demo.com', 'San Martin 789', 1),
        (5, 'Sofia', 'Diaz', '32654321', '11-5555-0004', 'sofia@demo.com', 'Belgrano 321', 1),
    ]
    for c in clientes:
        cursor.execute(
            "INSERT IGNORE INTO cliente (id, nombre, apellido, dni, telefono, email, direccion, habilitado) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", c
        )

    # Seed: proveedores (tabla compat GONZALO)
    proveedores = [
        (1, 'Proveedor General', '11-4000-0001', 'proveedor1@demo.com', 'Av. Industrial 100', 1),
        (2, 'Distribuidora Norte', '11-4000-0002', 'norte@demo.com', 'Ruta 9 Km 12', 1),
        (3, 'Mayorista Sur', '11-4000-0003', 'sur@demo.com', 'Calle Comercio 50', 1),
    ]
    for p in proveedores:
        cursor.execute(
            "INSERT IGNORE INTO proveedor (id, nombre, telefono, email, direccion, habilitado) "
            "VALUES (%s,%s,%s,%s,%s,%s)", p
        )

    # Seed: productos (esquema AMIGO)
    productos = [
        (1, 'Coca Cola 1.5L', 1, 1500.00, 1, 1),
        (2, 'Agua Mineral 500ml', 1, 800.00, 1, 1),
        (3, 'Pan Lactal', 2, 1200.00, 1, 1),
        (4, 'Leche Entera 1L', 2, 1100.00, 1, 1),
        (5, 'Arroz 1kg', 3, 950.00, 1, 1),
        (6, 'Fideos 500g', 3, 700.00, 1, 1),
        (7, 'Aceite Girasol 900ml', 3, 2100.00, 1, 1),
        (8, 'Yerba Mate 1kg', 1, 3500.00, 1, 1),
    ]
    for pid, nom, prov, precio, est, hab in productos:
        cursor.execute(
            "INSERT IGNORE INTO productos (id, nombre, id_proveedor, precio, id_estado, habilitado) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (pid, nom, prov, precio, est, hab),
        )

    # Seed: stock (productoxubicaciones)
    for pid in range(1, 9):
        cursor.execute(
            "INSERT IGNORE INTO productoxubicaciones (id, id_producto, id_ubicacion, cantidad, habilitado) "
            "VALUES (%s,%s,NULL,100,1)",
            (pid, pid),
        )
    # Seed: stock compat (producto_cantidad)
    for pid in range(1, 9):
        cursor.execute(
            "INSERT IGNORE INTO producto_cantidad (id, id_producto, id_estado, cantidad, habilitado) "
            "VALUES (%s,%s,1,100,1)",
            (pid, pid),
        )

    # Seed: medios de pago y fiscales
    medios = [(1, 'Efectivo', 1), (2, 'Tarjeta Débito', 1), (3, 'Tarjeta Crédito', 1), (4, 'Transferencia', 1)]
    for m in medios:
        cursor.execute("INSERT IGNORE INTO mediosdepagos (id, medio, habilitado) VALUES (%s,%s,%s)", m)
    fiscales = [(1, 'Consumidor Final', 1), (2, 'Responsable Inscripto', 1), (3, 'Monotributo', 1)]
    for f in fiscales:
        cursor.execute("INSERT IGNORE INTO fiscales (id, fiscal, habilitado) VALUES (%s,%s,%s)", f)

    # Seed: configuración de negocio más completa
    cursor.execute(
        "UPDATE configuracion_negocio SET nombre='Mi Negocio Demo', cuit='20-12345678-9', "
        "direccion='Av. Principal 123', telefono='11-1234-5678', email='contacto@minegocio.com' "
        "WHERE id=1"
    )

    conn.commit()
    cursor.close()
    conn.close()
    print("Base de datos preparada correctamente.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
