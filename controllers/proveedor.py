from apis_call import ProveedoresApi

from .base import filas, si_no, texto


class ProveedorController:
    """Puente entre ``ProveedorView`` y los endpoints de proveedores."""

    def __init__(self, api=None):
        self.api = api or ProveedoresApi()

    def listar(self):
        return [
            (
                fila.get("id"),
                texto(fila.get("nombre")),
                texto(fila.get("telefono")),
                texto(fila.get("email")),
                texto(fila.get("direccion")),
                si_no(fila.get("habilitado")),
            )
            for fila in filas(self.api.get_proveedores())
        ]

    def guardar(self, nombre, telefono, email, direccion, habilitado):
        self.api.post_proveedor({
            "nombre": nombre,
            "telefono": telefono,
            "email": email,
            "direccion": direccion,
            "habilitado": habilitado,
        })

    def modificar(self, id, nombre, telefono, email, direccion, habilitado):
        self.api.update_proveedor(id, {
            "nombre": nombre,
            "telefono": telefono,
            "email": email,
            "direccion": direccion,
            "habilitado": habilitado,
        })

    def eliminar(self, id):
        self.api.delete_proveedor(id)
