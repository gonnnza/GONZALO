from dataclasses import dataclass


@dataclass
class Proveedor:
    nombre: str = ""
    telefono: str = ""
    email: str = ""
    direccion: str = ""
    habilitado: bool = True
    id: int | None = None
