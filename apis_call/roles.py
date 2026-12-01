from .base import CrudApi


class RolesApi(CrudApi):
    """Cliente para los endpoints de roles (``api/rol``)."""

    recurso = "rol"

    def get_roles(self):
        return self.listar()

    def get_rol(self, id):
        return self.obtener(id)

    def post_rol(self, rol):
        return self.crear(rol)

    def update_rol(self, id, rol):
        return self.actualizar(id, rol)

    def delete_rol(self, id):
        return self.eliminar(id)
