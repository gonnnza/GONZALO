from controllers.roles import RolesController
from views._base import BaseCrudView


class RolesView(BaseCrudView):
    def __init__(self, parent):
        super().__init__(
            parent=parent,
            controller=RolesController(),
            title="Gestión de Roles",
            subtitle="Definí los perfiles que se asignan a los usuarios.",
            fields=[
                ("nombre", "Nombre del rol", {"required": True}),
                ("habilitado", "Habilitado", {"tipo": "bool"}),
            ],
            columns=("ID", "Nombre", "Habilitado"),
            save_args=lambda valores: valores,
            update_args=lambda valores: valores,
        )
