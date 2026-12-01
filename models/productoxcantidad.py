from dataclasses import dataclass


@dataclass
class ProductoCantidad:
    id_producto: int | None = None
    id_estado: int | None = None
    cantidad: int = 0
    habilitado: bool = True
    id: int | None = None
