from apis_call import ClientesApi

from .base import filas, numero_o_vacio, si_no, texto


class ClienteController:
    """Puente entre ``ClienteView`` y los endpoints de clientes."""

    def __init__(self, api=None):
        self.api = api or ClientesApi()

    def listar(self):
        return [
            (
                fila.get("id"),
                texto(fila.get("nombre")),
                texto(fila.get("apellido")),
                texto(fila.get("dni")),
                texto(fila.get("telefono")),
                texto(fila.get("email")),
                texto(fila.get("direccion")),
                texto(fila.get("ciudad")),
                texto(fila.get("provincia")),
                texto(fila.get("codigo_postal")),
                texto(fila.get("pais")),
                numero_o_vacio(fila.get("edad")),
                si_no(fila.get("habilitado")),
            )
            for fila in filas(self.api.listar())
        ]

    def guardar(self, nombre, apellido, dni, telefono, email, direccion,
                ciudad, provincia, codigo_postal, pais, edad, habilitado):
        self.api.crear(self._datos(
            nombre, apellido, dni, telefono, email, direccion, ciudad,
            provincia, codigo_postal, pais, edad, habilitado,
        ))

    def modificar(self, id, nombre, apellido, dni, telefono, email, direccion,
                  ciudad, provincia, codigo_postal, pais, edad, habilitado):
        self.api.actualizar(id, self._datos(
            nombre, apellido, dni, telefono, email, direccion, ciudad,
            provincia, codigo_postal, pais, edad, habilitado,
        ))

    def eliminar(self, id):
        self.api.eliminar(id)

    @staticmethod
    def _edad(valor):
        texto_edad = str(valor).strip() if valor is not None else ""
        return int(texto_edad) if texto_edad else None

    @classmethod
    def _datos(cls, nombre, apellido, dni, telefono, email, direccion,
               ciudad, provincia, codigo_postal, pais, edad, habilitado):
        """Construye el payload con las claves exactas que espera la API."""
        return {
            "nombre": nombre,
            "apellido": apellido,
            "dni": dni,
            "telefono": telefono,
            "email": email,
            "direccion": direccion,
            "ciudad": ciudad,
            "provincia": provincia,
            "codigo_postal": codigo_postal,
            "pais": pais,
            "edad": cls._edad(edad),
            "habilitado": habilitado,
        }
