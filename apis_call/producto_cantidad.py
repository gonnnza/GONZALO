from .base import CrudApi


class ProductoCantidadApi(CrudApi):
    """Cliente para los endpoints de stock (``producto_cantidad``)."""

    recurso = "producto_cantidad"

    def get_productos_cantidad(self):
        return self.listar()

    def get_producto_cantidad(self, id):
        return self.obtener(id)

    def post_producto_cantidad(self, registro):
        return self.crear(registro)

    def update_producto_cantidad(self, id, registro):
        return self.actualizar(id, registro)

    def delete_producto_cantidad(self, id):
        return self.eliminar(id)

    # Nombres cortos para usar desde la vista de stock.
    get_stock = get_productos_cantidad
    get_registro_stock = get_producto_cantidad
    post_stock = post_producto_cantidad
    update_stock = update_producto_cantidad
    delete_stock = delete_producto_cantidad
