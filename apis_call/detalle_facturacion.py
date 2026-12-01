from .base import CrudApi


class DetalleFacturacionApi(CrudApi):
    """Cliente para los endpoints de detalle de facturación."""

    recurso = "detalle_facturacion"

    def get_detalles(self):
        return self.listar()

    def get_detalle(self, id):
        return self.obtener(id)

    def post_detalle(self, detalle):
        return self.crear(detalle)

    def update_detalle(self, id, detalle):
        return self.actualizar(id, detalle)

    def delete_detalle(self, id):
        return self.eliminar(id)
