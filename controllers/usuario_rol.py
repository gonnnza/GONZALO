from apis_call import UsuarioRolApi

from .base import filas, numero_o_vacio


class UsuarioRolController:
    """Puente entre ``UsuarioRolView`` y la relación usuario–rol.

    La clave de esta relación es compuesta, por eso la vista no usa el CRUD
    genérico y este controlador expone ``asignar`` / ``quitar`` explícitos.
    """

    def __init__(self, api=None):
        self.api = api or UsuarioRolApi()

    def listar(self):
        return [
            (
                numero_o_vacio(fila.get("id_usuario")),
                numero_o_vacio(fila.get("id_rol")),
            )
            for fila in filas(self.api.listar())
        ]

    def asignar(self, id_usuario, id_rol):
        self.api.crear({
            "id_usuario": int(id_usuario),
            "id_rol": int(id_rol),
        })

    def quitar(self, id_usuario, id_rol):
        self.api.eliminar(id_usuario, id_rol)

    # Alias para mantener la nomenclatura del resto de controladores.
    def guardar(self, id_usuario, id_rol):
        self.asignar(id_usuario, id_rol)

    def eliminar(self, id_usuario, id_rol):
        self.quitar(id_usuario, id_rol)
