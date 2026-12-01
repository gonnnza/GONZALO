from dataclasses import dataclass
from datetime import date


@dataclass
class Facturacion:
    fecha: date | str | None = None
    id_usuario: int | None = None
    id_estado: int | None = None
    total: float = 0
    habilitado: bool = True
    id: int | None = None
    # Campos del nuevo esquema (AMIGO)
    id_cliente: int | None = None
    id_factura: int | None = None
