"""Atajos de teclado comunes para las vistas que no usan BaseCrudView."""

import tkinter as tk


def instalar_atajos(ventana, *, guardar=None, volver=None, buscar=None,
                    limpiar=None, actualizar=None):
    """Asocia atajos a una ventana Toplevel y a todos sus controles.

    Los bindings de Toplevel se aplican también a los widgets hijos, salvo
    que un control maneje la tecla por sí mismo (por ejemplo un Combobox).
    """

    def enlace(funcion):
        def manejar(_evento=None):
            try:
                if funcion is not None:
                    funcion()
            except tk.TclError:
                pass
            return "break"
        return manejar

    combinaciones = (
        ("<Control-s>", guardar),
        ("<Escape>", volver),
        ("<Control-f>", buscar),
        ("<Control-l>", limpiar),
        ("<F5>", actualizar),
    )
    for secuencia, funcion in combinaciones:
        if funcion is not None:
            ventana.bind(secuencia, enlace(funcion), add="+")
