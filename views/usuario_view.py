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
                ("usuario", "Usuario", {"required": True}),
                ("edad", "Edad"),
                ("habilitado", "Habilitado", {"tipo": "bool"}),
                ("contrasenia", "Contraseña", {
                    "secreto": True, "required": True,
                }),
            ],
            columns=(
                "ID", "Nombre", "Apellido", "DNI", "Usuario", "Edad",
                "Habilitado",
            ),
            record_keys=(
                "id", "nombre", "apellido", "dni", "usuario", "edad",
                "habilitado",
            ),
            save_args=lambda valores: valores,
            update_args=lambda valores: valores,
        )
