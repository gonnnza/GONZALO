from .base import CrudApi


class ClientesApi(CrudApi):
    """Cliente para los endpoints de clientes (``api/cliente``)."""

    recurso = "cliente"

    # Alias con el mismo estilo que el resto de los clientes HTTP.
    def get_clientes(self):
        return self.listar()

    def get_cliente(self, id):
        return self.obtener(id)

    def post_cliente(self, cliente):
        return self.crear(cliente)

    def update_cliente(self, id, cliente):
        return self.actualizar(id, cliente)

    def delete_cliente(self, id):
        return self.eliminar(id)
