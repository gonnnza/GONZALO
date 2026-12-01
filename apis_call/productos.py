from .base import CrudApi


class ProductosApi(CrudApi):
    """Cliente para los endpoints de productos."""

    recurso = "producto"

    def get_productos(self):
        return self.listar()

    def get_producto(self, id):
        return self.obtener(id)

    def post_producto(self, producto):
        return self.crear(producto)

    def update_producto(self, id, producto):
        return self.actualizar(id, producto)

    def delete_producto(self, id):
        return self.eliminar(id)
