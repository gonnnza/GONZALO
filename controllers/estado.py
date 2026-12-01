from apis_call import EstadosApi

from .base import filas, si_no, texto


class EstadoController:
    """Puente entre ``EstadoView`` y los endpoints de estados."""

    def __init__(self, api=None):
        self.api = api or EstadosApi()

    def listar(self):
        return [
            (
                fila.get("id"),
                texto(fila.get("estado")),
                si_no(fila.get("habilitado")),
            )
            for fila in filas(self.api.get_estados())
        ]

    def guardar(self, estado, habilitado):
        self.api.post_estado({
            "estado": estado,
            "habilitado": habilitado,
        })

    def modificar(self, id, estado, habilitado):
        self.api.update_estado(id, {
            "estado": estado,
            "habilitado": habilitado,
        })

    def eliminar(self, id):
        self.api.delete_estado(id)
