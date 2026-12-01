import re
import tkinter as tk
from tkinter import messagebox, ttk

from apis_call import AuthApi
from views.atajos import instalar_atajos
from views.theme import COLORS, center_window, font, setup_ttk


EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
DNI_RE = re.compile(r"[0-9.\s-]{6,15}")


class RecuperarView(tk.Toplevel):
    """Cambio de contraseña verificando correo (o DNI) más DNI."""

    def __init__(self, parent, completar_usuario=None):
        super().__init__(parent)
        self.api = AuthApi()
        self.completar_usuario = completar_usuario
        self.cajas = {}

        self.title("Recuperar contraseña")
        self.configure(bg=COLORS["surface"])
        self.resizable(False, False)
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        setup_ttk(self)
        self._crear_interfaz()
        center_window(self, 560, 560)
        instalar_atajos(self, guardar=self.recuperar, volver=self.destroy)

    # ------------------------------------------------------------------ UI
    def _crear_interfaz(self):
        tarjeta = tk.Frame(
            self, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        tarjeta.pack(fill="both", expand=True, padx=22, pady=20)

        contenido = tk.Frame(tarjeta, bg=COLORS["surface"])
        contenido.pack(fill="both", expand=True, padx=24, pady=22)

        tk.Label(
            contenido, text="RECUPERACIÓN DE ACCESO", bg=COLORS["surface"],
            fg=COLORS["primary"], font=font(8, "bold"),
        ).pack(anchor="w")
        tk.Label(
            contenido, text="Nueva contraseña", bg=COLORS["surface"],
            fg=COLORS["text"], font=font(21, "bold"),
        ).pack(anchor="w", pady=(3, 2))
        tk.Label(
            contenido,
            text="Ingresá tu correo o DNI junto con tu DNI para "
                 "establecer una nueva contraseña.",
            bg=COLORS["surface"], fg=COLORS["muted"], font=font(9),
            justify="left", wraplength=450,
        ).pack(anchor="w", pady=(0, 18))

        campos = (
            ("usuario", "Correo o DNI", False),
            ("dni", "DNI", False),
            ("contrasena", "Nueva contraseña", True),
            ("confirmacion", "Confirmar contraseña", True),
        )
        for clave, etiqueta, secreto in campos:
            fila = tk.Frame(contenido, bg=COLORS["surface"])
            fila.pack(fill="x", pady=(0, 10))

            tk.Label(
                fila, text=etiqueta.upper(), bg=COLORS["surface"],
                fg=COLORS["muted"], font=font(8, "bold"), width=22,
                anchor="w",
            ).pack(side="left")

            entrada = ttk.Entry(
                fila, show="•" if secreto else "", width=32
            )
            entrada.pack(side="left", fill="x", expand=True, ipady=2)
            self.cajas[clave] = entrada

        botones = tk.Frame(contenido, bg=COLORS["surface"])
        botones.pack(fill="x", pady=(18, 0))

        ttk.Button(
            botones, text="Actualizar contraseña", style="Primary.TButton",
            command=self.recuperar,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            botones, text="Volver al login", style="Secondary.TButton",
            command=self.destroy,
        ).pack(side="left")

        self.cajas["usuario"].focus_set()
        self.bind("<Return>", lambda _event: self.recuperar())
        self.bind("<Escape>", lambda _event: self.destroy())

    # ------------------------------------------------------------- Datos
    def _validar(self):
        valores = {
            clave: (self.cajas[clave].get() or "").strip()
            for clave in self.cajas
        }
        etiquetas = {
            "usuario": "Correo o DNI",
            "dni": "DNI",
            "contrasena": "Nueva contraseña",
            "confirmacion": "Confirmar contraseña",
        }
        for clave, texto in valores.items():
            if not texto:
                messagebox.showwarning(
                    "Revisá los datos",
                    f"«{etiquetas[clave]}» es obligatorio.",
                    parent=self,
                )
                self.cajas[clave].focus_set()
                return None

        if "@" in valores["usuario"] and not EMAIL_RE.fullmatch(
            valores["usuario"]
        ):
            messagebox.showwarning(
                "Revisá los datos",
                "Ingresá un correo electrónico válido.",
                parent=self,
            )
            self.cajas["usuario"].focus_set()
            return None

        if not DNI_RE.fullmatch(valores["dni"]):
            messagebox.showwarning(
                "Revisá los datos",
                "El DNI solo puede tener números, puntos y guiones.",
                parent=self,
            )
            self.cajas["dni"].focus_set()
            return None

        if len(valores["contrasena"]) < 6:
            messagebox.showwarning(
                "Revisá los datos",
                "La contraseña debe tener al menos 6 caracteres.",
                parent=self,
            )
            self.cajas["contrasena"].focus_set()
            return None
        if valores["contrasena"] != valores["confirmacion"]:
            messagebox.showwarning(
                "Revisá los datos",
                "Las contraseñas no coinciden.",
                parent=self,
            )
            self.cajas["confirmacion"].focus_set()
            return None
        return valores

    def recuperar(self):
        datos = self._validar()
        if datos is None:
            return

        try:
            self.api.recuperar(
                datos["usuario"].lower(),
                datos["dni"],
                datos["contrasena"],
            )
        except Exception as error:
            messagebox.showerror(
                "No se pudo actualizar la contraseña", str(error), parent=self
            )
            return

        usuario = datos["usuario"]
        self.cajas["contrasena"].delete(0, tk.END)
        self.cajas["confirmacion"].delete(0, tk.END)
        if callable(self.completar_usuario) and "@" in usuario:
            try:
                self.completar_usuario(usuario)
            except Exception:
                pass
        messagebox.showinfo(
            "Contraseña actualizada",
            "Tu contraseña se actualizó correctamente.\n"
            "Ya podés iniciar sesión con la nueva contraseña.",
            parent=self,
        )
