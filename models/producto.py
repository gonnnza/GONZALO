from dataclasses import dataclass


@dataclass
class Producto:
    nombre: str = ""
    id_proveedor: int | None = None
    precio: float = 0
    habilitado: bool = True
    id: int | None = None
    # Campos del nuevo esquema (AMIGO)
    id_estado: int | None = None
    id_ubicacion: int | None = None
