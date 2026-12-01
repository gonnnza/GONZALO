from dataclasses import dataclass
from datetime import date


@dataclass
class Venta:
    id_factura: int | None = None
    id_producto: int | None = None
    cantidad: int = 0
    precio: float = 0
    fecha: date | str | None = None
    habilitado: bool = True
    id: int | None = None
