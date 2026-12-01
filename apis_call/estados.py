from .base import CrudApi


class EstadosApi(CrudApi):
    """Cliente para los endpoints de estados (``api/estados``)."""

    recurso = "estados"

    def get_estados(self):
        return self.listar()

    def get_estado(self, id):
        return self.obtener(id)

    def post_estado(self, estado):
        return self.crear(estado)

    def update_estado(self, id, estado):
        return self.actualizar(id, estado)

    def delete_estado(self, id):
        return self.eliminar(id)
