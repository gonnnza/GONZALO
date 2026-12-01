from dataclasses import dataclass


@dataclass
class Producto:
    nombre: str = ""
    id_proveedor: int | None = None
    precio: float = 0
    habilitado: bool = True
    id: int | None = None
