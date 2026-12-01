from controllers.cliente import ClienteController
from views._base import BaseCrudView


class ClienteView(BaseCrudView):
    """Gestión de clientes sobre el CRUD reutilizable."""

    def __init__(self, parent):
        super().__init__(
            parent=parent,
            controller=ClienteController(),
            title="Gestión de Clientes",
            subtitle="Administrá los datos y los contactos de tus clientes.",
            fields=[
                ("nombre", "Nombre", {"required": True}),
                ("apellido", "Apellido", {"required": True}),
                ("dni", "DNI", {"required": True}),
                ("telefono", "Teléfono"),
                ("email", "Email", {"required": False, "tipo": "email"}),
                ("direccion", "Dirección"),
                ("ciudad", "Ciudad", {"required": False}),
                ("provincia", "Provincia", {"required": False}),
                ("codigo_postal", "Código postal", {"required": False}),
                ("pais", "País", {"required": False}),
                ("edad", "Edad", {"required": False, "tipo": "entero"}),
                ("habilitado", "Habilitado", {"tipo": "bool"}),
            ],
            columns=(
                "ID", "Nombre", "Apellido", "DNI", "Telefono", "Email",
                "Ciudad", "Provincia", "Edad", "Habilitado",
            ),
            # La tabla muestra sólo algunas columnas, pero la selección
            # necesita todas las claves de la API en el orden del controller.
            record_keys=(
                "id", "nombre", "apellido", "dni", "telefono", "email",
                "direccion", "ciudad", "provincia", "codigo_postal",
                "pais", "edad", "habilitado",
            ),
            save_args=lambda valores: valores,
            update_args=lambda valores: valores,
        )
