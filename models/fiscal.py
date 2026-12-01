from dataclasses import dataclass


@dataclass
class Fiscal:
    fiscal: str = ""
    habilitado: bool = True
    id: int | None = None
