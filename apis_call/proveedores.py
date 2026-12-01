from .base import CrudApi


class ProveedoresApi(CrudApi):
    """Cliente para los endpoints de proveedores."""

    recurso = "proveedor"

    def get_proveedores(self):
        return self.listar()

    def get_proveedor(self, id):
        return self.obtener(id)

    def post_proveedor(self, proveedor):
        return self.crear(proveedor)

    def update_proveedor(self, id, proveedor):
        return self.actualizar(id, proveedor)

    def delete_proveedor(self, id):
        return self.eliminar(id)
