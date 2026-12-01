from dataclasses import dataclass, field


@dataclass
class Contacto:
    id_usuario: int | None = None
    telefonos: list = field(default_factory=list)
    mails: list = field(default_factory=list)
    redes: list = field(default_factory=list)
    habilitado: bool = True
    id: int | None = None
