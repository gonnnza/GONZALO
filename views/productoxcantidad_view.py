from controllers.estado import EstadoController
from controllers.producto import ProductoController
from controllers.producto_cantidad import ProductoCantidadController
from views._base import BaseCrudView


class ProductoCantidadView(BaseCrudView):
    def __init__(self, parent):
        super().__init__(
            parent=parent,
            controller=ProductoCantidadController(),
            title="Gestión de Stock",
            subtitle="Controlá las cantidades disponibles de cada producto.",
            fields=[
                ("id_producto", "Producto", {
                    "required": True,
                    "opciones": lambda: [
                        (f"{fila[0]} · {fila[1]}", fila[0])
                        for fila in ProductoController().listar()
                    ],
                }),
                ("id_estado", "Estado", {
                    "required": True,
                    "opciones": lambda: [
                        (f"{fila[0]} · {fila[1]}", fila[0])
                        for fila in EstadoController().listar()
                    ],
                }),
                ("cantidad", "Cantidad", {"required": True}),
                ("habilitado", "Habilitado", {"tipo": "bool"}),
            ],
            columns=(
                "ID", "ID Producto", "ID Estado", "Cantidad", "Habilitado",
            ),
            save_args=lambda valores: valores,
            update_args=lambda valores: valores,
        )
