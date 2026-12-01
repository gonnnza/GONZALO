import re
import tkinter as tk
from tkinter import messagebox, ttk

from apis_call import ConfiguracionApi
from views.atajos import instalar_atajos
from views.theme import COLORS, center_window, font, setup_ttk


EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")

CAMPOS = (
    ("nombre", "Nombre del negocio", True),
    ("cuit", "CUIT", False),
    ("direccion", "Dirección", False),
    ("telefono", "Teléfono", False),
    ("email", "Email", True),
)


class ConfiguracionView(tk.Toplevel):
    """Edición de los datos del negocio."""

    def __init__(self, parent):
        super().__init__(parent)
        self.api = ConfiguracionApi()
        self.cajas = {}

        self.title("Configuración del negocio")
        self.configure(bg=COLORS["bg_soft"])
        self.resizable(False, False)
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        setup_ttk(self)
        self._crear_interfaz()
        center_window(self, 640, 560)
        self.after(80, self._cargar)
        instalar_atajos(
            self, guardar=self.guardar, volver=self.destroy,
            actualizar=self._cargar,
        )

    # ------------------------------------------------------------------ UI
    def _crear_interfaz(self):
        root = ttk.Frame(self, style="App.TFrame", padding=(26, 18))
        root.pack(fill="both", expand=True)

        cabecera = ttk.Frame(root, style="App.TFrame")
        cabecera.pack(fill="x")

        textos = ttk.Frame(cabecera, style="App.TFrame")
        textos.pack(side="left")
        ttk.Label(textos, text="Configuración", style="Title.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            textos,
            text="Datos que aparecen en comprobantes y reportes.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(3, 0))

        ttk.Button(
            cabecera, text="Volver al menú", style="Secondary.TButton",
            command=self.destroy,
        ).pack(side="right", anchor="n")

        ttk.Separator(root, orient="horizontal").pack(fill="x", pady=(14, 12))

        tarjeta = tk.Frame(
            root, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        tarjeta.pack(fill="x")

        contenido = tk.Frame(tarjeta, bg=COLORS["surface"])
        contenido.pack(fill="x", padx=20, pady=16)

        tk.Label(
            contenido, text="Datos del negocio", bg=COLORS["surface"],
            fg=COLORS["text"], font=font(11, "bold"),
        ).pack(anchor="w", pady=(0, 3))
        tk.Label(
            contenido, text="Los campos con * son obligatorios",
            bg=COLORS["surface"], fg=COLORS["muted"], font=font(8),
        ).pack(anchor="w", pady=(0, 12))

        for indice, (clave, etiqueta, obligatorio) in enumerate(CAMPOS):
            fila = tk.Frame(contenido, bg=COLORS["surface"])
            fila.pack(fill="x", pady=(0, 10))

            texto_etiqueta = etiqueta + ("  *" if obligatorio else "")
            tk.Label(
                fila, text=texto_etiqueta.upper(), bg=COLORS["surface"],
                fg=COLORS["muted"], font=font(8, "bold"), width=24, anchor="w",
            ).pack(side="left")

            entrada = ttk.Entry(fila)
            entrada.pack(side="left", fill="x", expand=True, ipady=2)
            self.cajas[clave] = entrada

        acciones = ttk.Frame(root, style="App.TFrame")
        acciones.pack(fill="x", pady=(16, 0))

        ttk.Button(
            acciones, text="Guardar cambios", style="Success.TButton",
            command=self.guardar,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            acciones, text="Recargar", style="Secondary.TButton",
            command=self._cargar,
        ).pack(side="left")

        self.bind("<Return>", lambda _event: self.guardar())
        self.bind("<Escape>", lambda _event: self.destroy())

    # ------------------------------------------------------------- Datos
    @staticmethod
    def _extraer(respuesta):
        if not isinstance(respuesta, dict):
            return {}
        for clave in ("datos", "configuracion", "config", "resultado"):
            valor = respuesta.get(clave)
            if isinstance(valor, dict):
                return valor
        return respuesta

    def _cargar(self):
        try:
            datos = self._extraer(self.api.obtener())
        except Exception as error:
            messagebox.showerror(
                "Error al cargar la configuración", str(error), parent=self
            )
            return

        for clave, _etiqueta, _obligatorio in CAMPOS:
            valor = datos.get(clave, "")
            self.cajas[clave].delete(0, tk.END)
            self.cajas[clave].insert(0, "" if valor is None else str(valor))

    def _validar(self):
        datos = {}
        for clave, etiqueta, obligatorio in CAMPOS:
            valor = (self.cajas[clave].get() or "").strip()
            if not valor and obligatorio:
                messagebox.showwarning(
                    "Revisá los datos",
                    f"«{etiqueta}» es obligatorio.",
                    parent=self,
                )
                self.cajas[clave].focus_set()
                return None
            datos[clave] = valor

        if datos["email"] and not EMAIL_RE.fullmatch(datos["email"]):
            messagebox.showwarning(
                "Revisá los datos",
                "Ingresá un correo electrónico válido.",
                parent=self,
            )
            self.cajas["email"].focus_set()
            return None
        return datos

    def guardar(self):
        datos = self._validar()
        if datos is None:
            return

        try:
            self.api.guardar(datos)
        except Exception as error:
            messagebox.showerror(
                "No se pudo guardar", str(error), parent=self
            )
            return

        messagebox.showinfo(
            "Configuración guardada",
            "Los datos del negocio se guardaron correctamente.",
            parent=self,
        )
