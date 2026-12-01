from .base import ApiBase


class UsuarioRolApi(ApiBase):
    """Cliente para la relación muchos-a-muchos ``usuario_rol``."""

    recurso = "usuario_rol"

    def listar(self, id_usuario=None, id_rol=None):
        filtros = {}
        if id_usuario is not None:
            filtros["id_usuario"] = id_usuario
        if id_rol is not None:
            filtros["id_rol"] = id_rol
        return self._get(**filtros)

    def obtener(self, id_usuario, id_rol):
        filas = self.listar(id_usuario=id_usuario, id_rol=id_rol)
        if isinstance(filas, list) and filas:
            return filas[0]
        return None

    def crear(self, datos):
        return self._post("crear.php", self._datos(datos))

    def actualizar(self, id_usuario, id_rol, datos):
        payload = self._datos(datos)
        payload["id_usuario"] = int(id_usuario)
        payload["id_rol"] = int(id_rol)
        return self._put("actualizar.php", payload)

    def eliminar(self, id_usuario, id_rol):
        return self._delete(
            "eliminar.php", id_usuario=id_usuario, id_rol=id_rol
        )

    def get_usuario_roles(self, id_usuario=None, id_rol=None):
        return self.listar(id_usuario=id_usuario, id_rol=id_rol)

    def get_usuario_rol(self, id_usuario, id_rol):
        return self.obtener(id_usuario, id_rol)

    def post_usuario_rol(self, datos):
        return self.crear(datos)

    def update_usuario_rol(self, id_usuario, id_rol, datos):
        return self.actualizar(id_usuario, id_rol, datos)

    def delete_usuario_rol(self, id_usuario, id_rol):
        return self.eliminar(id_usuario, id_rol)
