"""Cliente HTTP para la facturación y sus comprobantes."""

from collections.abc import Mapping

from .base import CrudApi
from .detalle_facturacion import DetalleFacturacionApi


class FacturacionApi(CrudApi):
    """Cliente para los endpoints de facturación."""

    recurso = "facturacion"

    def get_facturaciones(self):
        return self.listar()

    def get_facturacion(self, id):
        return self.obtener(id)

    def post_facturacion(self, factura):
        return self.crear(factura)

    def update_facturacion(self, id, factura):
        return self.actualizar(id, factura)

    def delete_facturacion(self, id):
        return self.eliminar(id)

    # ------------------------------------------------------- Negocio

    def emitir(self, payload):
        """Crea, modifica o anula un comprobante en un solo paso.

        ``payload`` es un dict con ``accion`` (crear/modificar/anular), los
        datos de la factura y la lista de ``items``. El servidor calcula
        precios, descuentos, stock y total.
        """
        return self._post("emitir.php", self._datos(payload, omitir_id=False))

    def detalles(self, id):
        """Devuelve los ítems de una factura.

        ``detalle_facturacion/listar.php`` acepta el filtro
        ``id_facturacion`` (además del ``id`` del renglón), así que se usa
        ese filtro para traer solamente los ítems del comprobante.
        """
        datos = DetalleFacturacionApi().listar(id_facturacion=id)
        filas = datos if isinstance(datos, list) else []
        if not filas:
            return []

        # Red de seguridad para servidores anteriores que ignoraban el
        # filtro: si todas las filas traen la clave, verificamos el valor.
        if all(
            isinstance(fila, Mapping) and "id_facturacion" in fila
            for fila in filas
        ):
            return [
                fila for fila in filas
                if str(fila.get("id_facturacion")) == str(id)
            ]
        return filas

    def get_detalles(self, id):
        """Alias legible para :meth:`detalles`."""
        return self.detalles(id)
