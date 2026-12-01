from .base import CrudApi


class UsuariosApi(CrudApi):
    """Cliente para los endpoints de usuarios."""

    recurso = "usuario"

    def get_usuarios(self):
        return self.listar()

    def get_usuario(self, id):
        return self.obtener(id)

    def post_usuario(self, usuario):
        return self.crear(usuario)

    def update_usuario(self, id, usuario):
        return self.actualizar(id, usuario)

    def delete_usuario(self, id):
        return self.eliminar(id)
