from .base import ApiBase, establecer_token


class AuthApi(ApiBase):
    """Cliente para login, registro y recuperación de contraseña."""

    recurso = "auth"

    def login(self, email, contrasenia):
        respuesta = self._post(
            "login.php",
            {"email": email, "contrasenia": contrasenia},
        )
        if isinstance(respuesta, dict) and respuesta.get("token"):
            establecer_token(respuesta["token"])
        return respuesta

    def iniciar_sesion(self, email, contrasenia):
        return self.login(email, contrasenia)

    def registrar(self, datos):
        """Registro self-service. No requiere token."""
        return self._post("registro.php", dict(datos))

    def recuperar(self, usuario, dni, contrasena):
        """Cambia la contraseña verificando usuario + DNI."""
        return self._post(
            "recuperar.php",
            {"usuario": usuario, "dni": dni, "contrasena": contrasena},
        )
