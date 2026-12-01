from apis_call import RolesApi

from .base import filas, si_no, texto


class RolesController:
    """Puente entre ``RolesView`` y los endpoints de roles."""

    def __init__(self, api=None):
        self.api = api or RolesApi()

    def listar(self):
        return [
            (
                fila.get("id"),
                texto(fila.get("nombre")),
                si_no(fila.get("habilitado")),
            )
            for fila in filas(self.api.get_roles())
        ]

    def guardar(self, nombre, habilitado):
        self.api.post_rol({"nombre": nombre, "habilitado": habilitado})

    def modificar(self, id, nombre, habilitado):
        self.api.update_rol(id, {
            "nombre": nombre,
            "habilitado": habilitado,
        })

    def eliminar(self, id):
        self.api.delete_rol(id)
