from controllers.estado import EstadoController
from views._base import BaseCrudView


class EstadoView(BaseCrudView):
    def __init__(self, parent):
        super().__init__(
            parent=parent,
            controller=EstadoController(),
            title="Gestión de Estados",
            subtitle="Configurá los estados disponibles para el sistema.",
            fields=[
                ("estado", "Estado", {"required": True}),
                ("habilitado", "Habilitado", {"tipo": "bool"}),
            ],
            columns=("ID", "Estado", "Habilitado"),
            save_args=lambda valores: valores,
            update_args=lambda valores: valores,
        )
