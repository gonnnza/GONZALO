from apis_call import FacturacionApi

from .base import filas, numero_o_vacio, si_no, texto


class FacturacionController:
    """Puente entre ``FacturacionView`` y los endpoints de facturación."""

    def __init__(self, api=None):
        self.api = api or FacturacionApi()

    def listar(self):
        return [
            (
                fila.get("id"),
                texto(fila.get("fecha")),
                numero_o_vacio(fila.get("id_usuario")),
                numero_o_vacio(fila.get("id_estado")),
                fila.get("total"),
                si_no(fila.get("habilitado")),
            )
            for fila in filas(self.api.get_facturaciones())
        ]

    def guardar(self, fecha, id_usuario, id_estado, total, habilitado):
        self.api.post_facturacion({
            "fecha": fecha,
            "id_usuario": id_usuario,
            "id_estado": id_estado,
            "total": total,
            "habilitado": habilitado,
        })

    def modificar(self, id, fecha, id_usuario, id_estado, total, habilitado):
        self.api.update_facturacion(id, {
            "fecha": fecha,
            "id_usuario": id_usuario,
            "id_estado": id_estado,
            "total": total,
            "habilitado": habilitado,
        })

    def eliminar(self, id):
        self.api.delete_facturacion(id)

    # ------------------------------------------------------- Negocio

    def emitir(self, payload):
        """Crea, modifica o anula un comprobante usando el endpoint unificado."""
        return self.api.emitir(payload)

    def detalles(self, id):
        """Ítems de una factura (filtrados por ``id_facturacion``)."""
        return self.api.detalles(id)

    def obtener(self, id):
        """Fila cruda de una factura por id (atajo para la vista)."""
        return self.api.obtener(id)
