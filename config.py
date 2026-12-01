import os

# Los valores se pueden sobreescribir con variables de entorno para no
# tener que editar el archivo en cada equipo.
#
# XAMPP trae MySQL con el usuario root y contraseña vacía por defecto.
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "sistema_facturacion"),
    # Evita que la ventana de login quede congelada si MySQL no responde.
    "connection_timeout": int(os.getenv("DB_TIMEOUT", "6")),
}
