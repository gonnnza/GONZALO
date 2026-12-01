"""Crea la base de datos y las tablas que necesita la aplicación.

El esquema usa los mismos nombres de tabla que la API PHP de ``api/``
(``usuario``, ``rol``, ``producto_cantidad``, etc.).

Se puede ejecutar las veces que haga falta: no borra datos existentes.
Uso:
    .venv\\Scripts\\python.exe init_db.py
"""

import re
import sys

import mysql.connector

from config import DB_CONFIG
from seguridad import hashear_contrasenia


TABLAS = (
    """
    CREATE TABLE IF NOT EXISTS estado (
        id INT AUTO_INCREMENT PRIMARY KEY,
        estado VARCHAR(100) NOT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        UNIQUE KEY uq_estado_estado (estado)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS rol (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(100) NOT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        UNIQUE KEY uq_rol_nombre (nombre)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS proveedor (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(150) NOT NULL,
        telefono VARCHAR(30) DEFAULT NULL,
        email VARCHAR(150) DEFAULT NULL,
        direccion VARCHAR(255) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS usuario (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(100) NOT NULL,
        apellido VARCHAR(100) NOT NULL,
        dni VARCHAR(20) NOT NULL,
        telefono VARCHAR(30) DEFAULT NULL,
        email VARCHAR(150) DEFAULT NULL,
        direccion VARCHAR(255) DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        contrasenia VARCHAR(255) DEFAULT NULL,
        UNIQUE KEY uq_usuario_dni (dni),
        UNIQUE KEY uq_usuario_email (email)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS usuario_rol (
        id_usuario INT NOT NULL,
        id_rol INT NOT NULL,
        PRIMARY KEY (id_usuario, id_rol),
        CONSTRAINT fk_usuario_rol_usuario
            FOREIGN KEY (id_usuario) REFERENCES usuario(id)
            ON DELETE CASCADE,
        CONSTRAINT fk_usuario_rol_rol
            FOREIGN KEY (id_rol) REFERENCES rol(id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS producto (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(150) NOT NULL,
        id_proveedor INT DEFAULT NULL,
        precio DECIMAL(12,2) NOT NULL DEFAULT 0,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_producto_proveedor
            FOREIGN KEY (id_proveedor) REFERENCES proveedor(id)
            ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS producto_cantidad (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_producto INT NOT NULL,
        id_estado INT NOT NULL,
        cantidad INT NOT NULL DEFAULT 0,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_producto_cantidad_producto
            FOREIGN KEY (id_producto) REFERENCES producto(id)
            ON DELETE CASCADE,
        CONSTRAINT fk_producto_cantidad_estado
            FOREIGN KEY (id_estado) REFERENCES estado(id)
            ON DELETE RESTRICT,
        CONSTRAINT ck_producto_cantidad_cantidad CHECK (cantidad >= 0)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS facturacion (
        id INT AUTO_INCREMENT PRIMARY KEY,
        fecha DATE NOT NULL,
        id_usuario INT DEFAULT NULL,
        id_estado INT DEFAULT NULL,
        total DECIMAL(12,2) NOT NULL DEFAULT 0,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        CONSTRAINT fk_facturacion_usuario
            FOREIGN KEY (id_usuario) REFERENCES usuario(id)
            ON DELETE SET NULL,
        CONSTRAINT fk_facturacion_estado
            FOREIGN KEY (id_estado) REFERENCES estado(id)
            ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS detalle_facturacion (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_facturacion INT NOT NULL,
        id_producto INT NOT NULL,
        cantidad INT NOT NULL,
        precio_unitario DECIMAL(12,2) NOT NULL,
        descuento DECIMAL(5,2) NOT NULL DEFAULT 0,
        subtotal DECIMAL(12,2) NOT NULL DEFAULT 0,
        CONSTRAINT fk_detalle_facturacion_factura
            FOREIGN KEY (id_facturacion) REFERENCES facturacion(id)
            ON DELETE CASCADE,
        CONSTRAINT fk_detalle_facturacion_producto
            FOREIGN KEY (id_producto) REFERENCES producto(id)
            ON DELETE RESTRICT,
        CONSTRAINT ck_detalle_facturacion_cantidad CHECK (cantidad > 0),
        CONSTRAINT ck_detalle_facturacion_precio CHECK (precio_unitario >= 0),
        UNIQUE KEY uq_detalle_factura_producto (id_facturacion, id_producto)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS cliente (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(100) NOT NULL,
        apellido VARCHAR(100) NOT NULL DEFAULT '',
        dni VARCHAR(20) NOT NULL,
        telefono VARCHAR(30) DEFAULT NULL,
        email VARCHAR(150) DEFAULT NULL,
        direccion VARCHAR(255) DEFAULT NULL,
        ciudad VARCHAR(100) DEFAULT NULL,
        provincia VARCHAR(100) DEFAULT NULL,
        codigo_postal VARCHAR(20) DEFAULT NULL,
        pais VARCHAR(100) DEFAULT NULL,
        edad INT DEFAULT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        UNIQUE KEY uq_cliente_dni (dni)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS ventas (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_factura INT NOT NULL,
        id_cliente INT DEFAULT NULL,
        id_vendedor INT DEFAULT NULL,
        id_producto INT NOT NULL,
        cantidad INT NOT NULL,
        precio DECIMAL(12,2) NOT NULL,
        total DECIMAL(12,2) NOT NULL,
        fecha DATE NOT NULL,
        habilitado TINYINT(1) NOT NULL DEFAULT 1,
        UNIQUE KEY uq_ventas_factura (id_factura, id_producto),
        CONSTRAINT fk_ventas_factura FOREIGN KEY (id_factura)
            REFERENCES facturacion(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS historial_acciones (
        id INT AUTO_INCREMENT PRIMARY KEY,
        id_usuario INT DEFAULT NULL,
        accion VARCHAR(30) NOT NULL,
        entidad VARCHAR(60) NOT NULL,
        id_registro INT DEFAULT NULL,
        detalle VARCHAR(255) DEFAULT NULL,
        fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        KEY ix_historial_fecha (fecha),
        KEY ix_historial_usuario (id_usuario)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS configuracion_negocio (
        id TINYINT(1) NOT NULL PRIMARY KEY,
        nombre VARCHAR(150) NOT NULL DEFAULT 'Mi negocio',
        cuit VARCHAR(30) NOT NULL DEFAULT '',
        direccion VARCHAR(255) NOT NULL DEFAULT '',
        telefono VARCHAR(30) NOT NULL DEFAULT '',
        email VARCHAR(150) NOT NULL DEFAULT ''
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS permiso (
        id INT AUTO_INCREMENT PRIMARY KEY,
        clave VARCHAR(60) NOT NULL,
        descripcion VARCHAR(150) NOT NULL DEFAULT '',
        UNIQUE KEY uq_permiso_clave (clave)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS rol_permiso (
        id_rol INT NOT NULL,
        id_permiso INT NOT NULL,
        PRIMARY KEY (id_rol, id_permiso),
        CONSTRAINT fk_rol_permiso_rol FOREIGN KEY (id_rol)
            REFERENCES rol(id) ON DELETE CASCADE,
        CONSTRAINT fk_rol_permiso_permiso FOREIGN KEY (id_permiso)
            REFERENCES permiso(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
      COLLATE=utf8mb4_unicode_ci
    """,
)

# Columnas que se agregaron en versiones posteriores. Se aplican también a
# bases ya existentes para no obligar a borrar los datos.
COLUMNAS_NUEVAS = {
    "facturacion": {
        "numero": "VARCHAR(30) DEFAULT NULL",
        "id_cliente": "INT DEFAULT NULL",
        "id_vendedor": "INT DEFAULT NULL",
        "descuento": "DECIMAL(5,2) NOT NULL DEFAULT 0",
        "subtotal": "DECIMAL(12,2) NOT NULL DEFAULT 0",
        "observacion": "VARCHAR(255) DEFAULT NULL",
    },
    "detalle_facturacion": {
        "descuento": "DECIMAL(5,2) NOT NULL DEFAULT 0",
        "subtotal": "DECIMAL(12,2) NOT NULL DEFAULT 0",
    },
    "producto": {
        "categoria": "VARCHAR(100) NOT NULL DEFAULT ''",
    },
}

# Catálogo de permisos granulares y asignación inicial por rol.
PERMISOS = (
    ("clientes.ver", "Ver clientes"),
    ("clientes.escribir", "Crear y editar clientes"),
    ("empleados.ver", "Ver empleados"),
    ("empleados.escribir", "Gestionar empleados"),
    ("proveedores.ver", "Ver proveedores"),
    ("proveedores.escribir", "Gestionar proveedores"),
    ("productos.ver", "Ver productos"),
    ("productos.escribir", "Gestionar productos"),
    ("stock.ver", "Ver stock"),
    ("stock.escribir", "Gestionar stock"),
    ("facturacion.ver", "Ver facturación"),
    ("facturacion.escribir", "Emitir y modificar facturas"),
    ("ventas.ver", "Ver análisis de ventas"),
    ("roles.ver", "Ver roles"),
    ("roles.escribir", "Gestionar roles y permisos"),
    ("historial.ver", "Ver historial de acciones"),
    ("configuracion.ver", "Ver configuración"),
    ("configuracion.escribir", "Editar configuración"),
    ("estados.ver", "Ver estados"),
    ("estados.escribir", "Gestionar estados"),
)

# Matriz inicial por rol (se puede editar después en la tabla rol_permiso).
TODOS_LOS_PERMISOS = [clave for clave, _ in PERMISOS]

PERMISOS_POR_ROL = {
    "Administrador": TODOS_LOS_PERMISOS,
    "Gerente": [
        "clientes.ver", "clientes.escribir",
        "proveedores.ver", "proveedores.escribir",
        "productos.ver", "productos.escribir",
        "stock.ver", "stock.escribir",
        "facturacion.ver", "facturacion.escribir",
        "ventas.ver", "empleados.ver", "roles.ver",
        "estados.ver", "estados.escribir",
    ],
    "Empleado": [
        "clientes.ver", "clientes.escribir",
        "facturacion.ver", "facturacion.escribir",
        "ventas.ver", "empleados.ver", "roles.ver",
        "proveedores.ver", "productos.ver", "stock.ver", "estados.ver",
    ],
    "Supervisor": [
        "clientes.ver", "clientes.escribir",
        "proveedores.ver", "proveedores.escribir",
        "productos.ver", "productos.escribir",
        "stock.ver", "stock.escribir",
        "facturacion.ver", "facturacion.escribir",
        "ventas.ver", "empleados.ver", "roles.ver",
        "estados.ver", "estados.escribir",
    ],
    "Vendedor": [
        "clientes.ver", "clientes.escribir",
        "facturacion.ver", "facturacion.escribir",
        "ventas.ver", "empleados.ver", "roles.ver",
        "proveedores.ver", "productos.ver", "stock.ver", "estados.ver",
    ],
}

ROLES_INICIALES = (
    ("Administrador", 1),
    ("Gerente", 1),
    ("Empleado", 1),
    ("Supervisor", 1),
    ("Vendedor", 1),
)

ESTADOS_INICIALES = (
    ("Pendiente", 1),
    ("Pagado", 1),
    ("Cancelado", 1),
    ("Disponible", 1),
    ("Agotado", 1),
    ("En proceso", 1),
)

ADMIN_EMAIL = "admin@facturacion.com"
ADMIN_CONTRASENIA = "admin123"


def crear_base(config):
    nombre = config["database"]
    if not re.fullmatch(r"[A-Za-z0-9_]+", nombre):
        raise ValueError("El nombre de la base de datos no es válido.")

    config_servidor = {
        clave: valor for clave, valor in config.items()
        if clave != "database"
    }
    conexion = mysql.connector.connect(**config_servidor)
    try:
        cursor = conexion.cursor()
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{nombre}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        cursor.close()
    finally:
        conexion.close()


def crear_tablas(conexion):
    cursor = conexion.cursor()
    for sentencia in TABLAS:
        cursor.execute(sentencia)
    conexion.commit()
    cursor.close()


def asegurar_columnas(conexion):
    """Agrega columnas nuevas a tablas creadas por versiones anteriores."""
    cursor = conexion.cursor()
    for tabla, columnas in COLUMNAS_NUEVAS.items():
        for columna, definicion in columnas.items():
            cursor.execute(
                "SELECT COUNT(*) FROM information_schema.COLUMNS "
                "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s "
                "AND COLUMN_NAME = %s",
                (tabla, columna),
            )
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    f"ALTER TABLE `{tabla}` ADD COLUMN `{columna}` {definicion}"
                )
    conexion.commit()
    cursor.close()


def asegurar_indices(conexion):
    """Agrega índices/unique keys a tablas creadas por versiones anteriores."""
    cursor = conexion.cursor()
    indices = [
        ("detalle_facturacion", "uq_detalle_factura_producto",
         "ALTER TABLE detalle_facturacion "
         "ADD UNIQUE KEY uq_detalle_factura_producto (id_facturacion, id_producto)"),
        ("historial_acciones", "ix_historial_fecha",
         "ALTER TABLE historial_acciones ADD INDEX ix_historial_fecha (fecha)"),
        ("ventas", "uq_ventas_factura",
         "ALTER TABLE ventas ADD UNIQUE KEY uq_ventas_factura (id_factura, id_producto)"),
    ]
    for tabla, nombre, sql in indices:
        cursor.execute(
            "SELECT COUNT(*) FROM information_schema.STATISTICS "
            "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s "
            "AND INDEX_NAME = %s",
            (tabla, nombre),
        )
        if cursor.fetchone()[0] == 0:
            try:
                cursor.execute(sql)
            except Exception:
                pass
    conexion.commit()
    cursor.close()


def cargar_datos_iniciales(conexion):
    cursor = conexion.cursor()

    cursor.executemany(
        "INSERT IGNORE INTO rol (nombre, habilitado) VALUES (%s, %s)",
        ROLES_INICIALES,
    )

    cursor.execute(
        "INSERT IGNORE INTO configuracion_negocio "
        "(id, nombre, cuit, direccion, telefono, email) "
        "VALUES (1, 'Mi negocio', '', '', '', '')"
    )
    cursor.executemany(
        "INSERT IGNORE INTO estado (estado, habilitado) VALUES (%s, %s)",
        ESTADOS_INICIALES,
    )
    cursor.executemany(
        "INSERT IGNORE INTO estado (estado, habilitado) VALUES (%s, %s)",
        ESTADOS_INICIALES,
    )

    # Permisos granulares y asignación inicial por rol.
    cursor.executemany(
        "INSERT IGNORE INTO permiso (clave, descripcion) VALUES (%s, %s)",
        PERMISOS,
    )
    for nombre_rol, claves in PERMISOS_POR_ROL.items():
        cursor.execute(
            "SELECT id FROM rol WHERE nombre = %s LIMIT 1", (nombre_rol,)
        )
        fila_rol = cursor.fetchone()
        if fila_rol is None:
            continue
        id_rol = fila_rol[0]
        for clave in claves:
            cursor.execute(
                "INSERT IGNORE INTO rol_permiso (id_rol, id_permiso) "
                "SELECT %s, id FROM permiso WHERE clave = %s",
                (id_rol, clave),
            )

    cursor.execute(
        "SELECT id FROM usuario WHERE email = %s LIMIT 1",
        (ADMIN_EMAIL,),
    )
    fila = cursor.fetchone()
    creado = False
    if fila is None:
        cursor.execute(
            "INSERT INTO usuario "
            "(nombre, apellido, dni, telefono, email, direccion, "
            "habilitado, contrasenia) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (
                "Admin", "Sistema", "00000000", "",
                ADMIN_EMAIL, "", 1,
                hashear_contrasenia(ADMIN_CONTRASENIA),
            ),
        )
        id_admin = cursor.lastrowid
        creado = True
    else:
        id_admin = fila[0]

    cursor.execute(
        "SELECT id FROM rol WHERE nombre = %s LIMIT 1",
        ("Administrador",),
    )
    fila_rol = cursor.fetchone()
    if fila_rol is not None:
        cursor.execute(
            "INSERT IGNORE INTO usuario_rol (id_usuario, id_rol) "
            "VALUES (%s, %s)",
            (id_admin, fila_rol[0]),
        )

    conexion.commit()
    cursor.close()
    return creado


def main():
    try:
        crear_base(DB_CONFIG)
        conexion = mysql.connector.connect(**DB_CONFIG)
        try:
            crear_tablas(conexion)
            asegurar_columnas(conexion)
            asegurar_indices(conexion)
            creado = cargar_datos_iniciales(conexion)
        finally:
            conexion.close()
    except mysql.connector.Error as error:
        print(f"No se pudo preparar la base de datos: {error}")
        print(
            "Revisá los datos de conexión en config.py o las variables "
            "DB_HOST, DB_PORT, DB_USER, DB_PASSWORD y DB_NAME."
        )
        return 1

    print(f"Base «{DB_CONFIG['database']}» lista.")
    if creado:
        print("Usuario inicial creado:")
        print(f"  Correo:    {ADMIN_EMAIL}")
        print(f"  Contraseña: {ADMIN_CONTRASENIA}")
        print("Cambiá la contraseña desde el módulo de Usuarios.")
    else:
        print("El usuario inicial ya existía; no se modificó.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
