from dataclasses import dataclass


@dataclass
class Ubicacion:
    id_localidad: int | None = None
    habilitado: bool = True
    id: int | None = None
