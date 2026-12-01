from apis_call import UsuariosApi

from .base import filas, si_no, texto


class UsuarioController:
    """Puente entre ``UsuarioView`` y los endpoints de usuario."""

    def __init__(self, api=None):
        self.api = api or UsuariosApi()

    def listar(self):
        return [
            (
                fila.get("id"),
                texto(fila.get("nombre")),
                texto(fila.get("apellido")),
                texto(fila.get("dni")),
                texto(fila.get("usuario")),
                texto(fila.get("edad")),
                si_no(fila.get("habilitado")),
            )
            for fila in filas(self.api.get_usuarios())
        ]

    def guardar(self, nombre, apellido, dni, usuario, edad, habilitado, contrasenia):
        self.api.post_usuario({
            "nombre": nombre,
            "apellido": apellido,
            "dni": dni,
            "usuario": usuario,
            "edad": edad,
            "habilitado": habilitado,
            "contrasenia": contrasenia,
        })

    def modificar(self, id, nombre, apellido, dni, usuario, edad, habilitado, contrasenia):
        datos = {
            "nombre": nombre,
            "apellido": apellido,
            "dni": dni,
            "usuario": usuario,
            "edad": edad,
            "habilitado": habilitado,
        }
        if contrasenia:
            datos["contrasenia"] = contrasenia
        self.api.update_usuario(id, datos)

    def eliminar(self, id):
        self.api.delete_usuario(id)
