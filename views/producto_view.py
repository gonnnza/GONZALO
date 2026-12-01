from controllers.producto import ProductoController
from controllers.proveedor import ProveedorController
from views._base import BaseCrudView


class ProductoView(BaseCrudView):
    def __init__(self, parent):
        super().__init__(
            parent=parent,
            controller=ProductoController(),
            title="Gestión de Productos",
            subtitle="Administrá el catálogo y los precios de venta.",
            fields=[
                ("nombre", "Nombre", {"required": True}),
                ("id_proveedor", "Proveedor", {
                    "required": True,
                    "opciones": lambda: [
                        (f"{fila[0]} · {fila[1]}", fila[0])
                        for fila in ProveedorController().listar()
                    ],
                }),
                ("precio", "Precio", {"required": True}),
                ("habilitado", "Habilitado", {"tipo": "bool"}),
            ],
            columns=(
                "ID", "Nombre", "ID Proveedor", "Precio", "Habilitado",
            ),
            save_args=lambda valores: valores,
            update_args=lambda valores: valores,
        )
