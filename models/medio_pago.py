from dataclasses import dataclass


@dataclass
class MedioPago:
    medio: str = ""
    habilitado: bool = True
    id: int | None = None
