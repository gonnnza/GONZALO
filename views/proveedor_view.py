from controllers.proveedor import ProveedorController
from views._base import BaseCrudView


class ProveedorView(BaseCrudView):
    def __init__(self, parent):
        super().__init__(
            parent=parent,
            controller=ProveedorController(),
            title="Gestión de Proveedores",
            subtitle="Mantené actualizados los contactos comerciales.",
            fields=[
                ("nombre", "Nombre", {"required": True}),
                ("telefono", "Teléfono"),
                ("email", "Email", {"required": False}),
                ("direccion", "Dirección"),
                ("habilitado", "Habilitado", {"tipo": "bool"}),
            ],
            columns=(
                "ID", "Nombre", "Teléfono", "Email", "Dirección",
                "Habilitado",
            ),
            save_args=lambda valores: valores,
            update_args=lambda valores: valores,
        )
