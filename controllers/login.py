from apis_call import ApiError, AuthApi
from errors import CredencialesInvalidas
from models.usuario import Usuario
from utils import a_booleano


class LoginController:
    """Autentica contra ``api/auth/login.php`` y devuelve un ``Usuario``."""

    def __init__(self, api=None):
        self.api = api or AuthApi()

    def iniciar_sesion(self, email, contrasenia):
        try:
            respuesta = self.api.login(email, contrasenia)
        except ApiError as error:
            raise CredencialesInvalidas(str(error)) from error

        datos = {}
        if isinstance(respuesta, dict):
            datos = respuesta.get("usuario") or {}

        if not datos:
            raise CredencialesInvalidas(
                "No se pudo iniciar sesión con esas credenciales."
            )

        roles = datos.get("roles") or []
        if not isinstance(roles, list):
            roles = []

        return Usuario(
            id=datos.get("id"),
            nombre=datos.get("nombre") or "",
            apellido=datos.get("apellido") or "",
            dni=datos.get("dni") or "",
            telefono=datos.get("telefono") or "",
            email=datos.get("email") or "",
            direccion=datos.get("direccion") or "",
            habilitado=a_booleano(datos.get("habilitado")),
            contrasenia=None,
            roles=[str(rol) for rol in roles],
            permisos=[str(p) for p in (datos.get("permisos") or [])],
            rol=str(datos.get("rol") or "empleado"),
            token=respuesta.get("token") if isinstance(respuesta, dict) else None,
        )
