from dataclasses import dataclass


@dataclass
class Estado:
    estado: str = ""
    habilitado: bool = True
    id: int | None = None
