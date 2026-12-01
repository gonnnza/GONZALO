from dataclasses import dataclass


@dataclass
class Rol:
    nombre: str = ""
    habilitado: bool = True
    id: int | None = None
