from apis_call import ProductosApi

from .base import filas, numero_o_vacio, si_no, texto


class ProductoController:
    """Puente entre ``ProductoView`` y los endpoints de productos."""

    def __init__(self, api=None):
        self.api = api or ProductosApi()

    def listar(self):
        return [
            (
                fila.get("id"),
                texto(fila.get("nombre")),
                numero_o_vacio(fila.get("id_proveedor")),
                fila.get("precio"),
                si_no(fila.get("habilitado")),
            )
            for fila in filas(self.api.get_productos())
        ]

    def guardar(self, nombre, id_proveedor, precio, habilitado):
        self.api.post_producto({
            "nombre": nombre,
            "id_proveedor": id_proveedor,
            "precio": precio,
            "habilitado": habilitado,
        })

    def modificar(self, id, nombre, id_proveedor, precio, habilitado):
        self.api.update_producto(id, {
            "nombre": nombre,
            "id_proveedor": id_proveedor,
            "precio": precio,
            "habilitado": habilitado,
        })

    def eliminar(self, id):
        self.api.delete_producto(id)
