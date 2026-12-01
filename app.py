import tkinter as tk
from tkinter import messagebox

from apis_call.base import (
    cerrar_sesion_api,
    registrar_manejador_sesion,
)
from views.home import Home
from views.login import Login
from views.theme import cargar_tema


def _cerrar_por_sesion_vencida(home):
    """Cierra el panel y sus ventanas hijas después de un 401 de la API."""
    try:
        messagebox.showwarning(
            "Sesión vencida",
            "Tu sesión venció o fue invalidada. Ingresá nuevamente.",
            parent=home,
        )
        home.cerrar_sesion = True
        home.destroy()
    except tk.TclError:
        pass


def main():
    """Bucle de sesión: login → panel → (logout) → login."""
    cargar_tema()
    actual = {"home": None}

    def sesion_vencida():
        home = actual["home"]
        if home is not None:
            try:
                home.after(0, lambda: _cerrar_por_sesion_vencida(home))
            except tk.TclError:
                pass

    registrar_manejador_sesion(sesion_vencida)

    while True:
        login = Login()
        login.mainloop()

        usuario = getattr(login, "usuario", None)
        if usuario is None:
            break

        home = Home(usuario)
        actual["home"] = home
        home.mainloop()
        actual["home"] = None

        if not getattr(home, "cerrar_sesion", False):
            break
        cerrar_sesion_api()


if __name__ == "__main__":
    main()
