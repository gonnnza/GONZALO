from controllers.usuario import UsuarioController
from views._base import BaseCrudView


class UsuarioView(BaseCrudView):
    def __init__(self, parent):
        super().__init__(
            parent=parent,
            controller=UsuarioController(),
            title="Gestión de Usuarios",
            subtitle="Administrá el acceso y los datos de las personas del sistema.",
            fields=[
                ("nombre", "Nombre", {"required": True}),
                ("apellido", "Apellido", {"required": True}),
                ("dni", "DNI", {"required": True}),
                ("telefono", "Teléfono"),
                ("email", "Email", {"required": True}),
                ("direccion", "Dirección"),
                ("habilitado", "Habilitado", {"tipo": "bool"}),
                ("contrasenia", "Contraseña", {
                    "secreto": True, "required": True,
                }),
            ],
            columns=(
                "ID", "Nombre", "Apellido", "DNI", "Teléfono", "Email",
                "Dirección", "Habilitado",
            ),
            # La contraseña no se muestra en la tabla ni se pisa al modificar.
            record_keys=(
                "id", "nombre", "apellido", "dni", "telefono", "email",
                "direccion", "habilitado",
            ),
            save_args=lambda valores: valores,
            update_args=lambda valores: valores,
        )
