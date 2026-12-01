from apis_call import ProductoCantidadApi

from .base import filas, numero_o_vacio, si_no


class ProductoCantidadController:
    """Puente entre ``ProductoCantidadView`` y los endpoints de stock."""

    def __init__(self, api=None):
        self.api = api or ProductoCantidadApi()

    def listar(self):
        return [
            (
                fila.get("id"),
                numero_o_vacio(fila.get("id_producto")),
                numero_o_vacio(fila.get("id_estado")),
                fila.get("cantidad"),
                si_no(fila.get("habilitado")),
            )
            for fila in filas(self.api.get_productos_cantidad())
        ]

    def guardar(self, id_producto, id_estado, cantidad, habilitado):
        self.api.post_producto_cantidad({
            "id_producto": id_producto,
            "id_estado": id_estado,
            "cantidad": cantidad,
            "habilitado": habilitado,
        })

    def modificar(self, id, id_producto, id_estado, cantidad, habilitado):
        self.api.update_producto_cantidad(id, {
            "id_producto": id_producto,
            "id_estado": id_estado,
            "cantidad": cantidad,
            "habilitado": habilitado,
        })

    def eliminar(self, id):
        self.api.delete_producto_cantidad(id)
