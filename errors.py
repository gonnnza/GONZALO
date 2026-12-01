"""Errores de dominio reutilizables por la aplicación."""


class AppError(Exception):
    """Error base de la aplicación."""


class ConexionError(AppError):
    """No se pudo establecer conexión con la base de datos."""


class CredencialesInvalidas(AppError):
    """El correo o la contraseña no son correctos."""


class UsuarioDeshabilitado(AppError):
    """El usuario existe pero está deshabilitado."""


class ValidacionError(AppError):
    """Los datos ingresados no son válidos."""
