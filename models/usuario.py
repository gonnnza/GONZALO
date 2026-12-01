from dataclasses import dataclass, field


@dataclass
class Usuario:
    nombre: str = ""
    apellido: str = ""
    dni: str = ""
    telefono: str = ""
    email: str = ""
    direccion: str = ""
    habilitado: bool = True
    contrasenia: str | None = None
    id: int | None = None
    id_roles: list = field(default_factory=list)
    roles: list = field(default_factory=list)
    rol: str = "empleado"
    token: str | None = None
    permisos: list = field(default_factory=list)
    # Campos del nuevo esquema (AMIGO)
    usuario: str = ""
    edad: int | None = None
    id_ubicacion: int | None = None
    id_contacto: int | None = None
    id_rol: int | None = None

    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}".strip()

    @property
    def es_admin(self):
        return self.rol == "admin"

    @property
    def es_gerente(self):
        return self.rol == "gerente"

    def puede(self, permiso):
        if self.rol == "admin":
            return True
        if permiso == "ver":
            return True

        if self.rol == "gerente":
            base = permiso not in {
                "empleados", "roles", "historial", "configuracion"
            }
        else:
            base = permiso in {"clientes", "facturacion", "ventas"}

        if not base:
            return False
        if self.permisos:
            claves = set(self.permisos)
            return (
                f"{permiso}.ver" in claves
                or f"{permiso}.escribir" in claves
            )
        return base

    @classmethod
    def desde_fila(cls, fila):
        """Construye un usuario a partir de una fila de MySQL."""
        if not fila:
            return None
        return cls(
            id=fila[0],
            nombre=fila[1] or "",
            apellido=fila[2] or "",
            dni=fila[3] or "",
            telefono=fila[4] or "",
            email=fila[5] or "",
            direccion=fila[6] or "",
            habilitado=bool(fila[7]),
            contrasenia=fila[8] if len(fila) > 8 else None,
        )
