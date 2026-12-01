import re
import tkinter as tk
from tkinter import messagebox, ttk

from apis_call import AuthApi
from views.atajos import instalar_atajos
from views.theme import COLORS, center_window, font, setup_ttk


EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
DNI_RE = re.compile(r"[0-9.\s-]{6,15}")

CAMPOS = (
    ("nombre", "Nombre", True, False),
    ("apellido", "Apellido", True, False),
    ("dni", "DNI", True, False),
    ("telefono", "Teléfono", False, False),
    ("email", "Correo electrónico", True, False),
    ("direccion", "Dirección", False, False),
    ("contrasena", "Contraseña", True, True),
    ("confirmacion", "Confirmar contraseña", True, True),
)


class RegistroView(tk.Toplevel):
    """Alta self-service de usuarios; el API asigna el rol correspondiente."""

    def __init__(self, parent):
        super().__init__(parent)
        self.api = AuthApi()
        self.cajas = {}

        self.title("Registro de usuario")
        self.configure(bg=COLORS["surface"])
        self.resizable(False, False)
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        setup_ttk(self)
        self._crear_interfaz()
        center_window(self, 620, 690)
        instalar_atajos(self, guardar=self.registrar, volver=self.destroy)

    # ------------------------------------------------------------------ UI
    def _crear_interfaz(self):
        tarjeta = tk.Frame(
            self, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        tarjeta.pack(fill="both", expand=True, padx=22, pady=20)

        contenido = tk.Frame(tarjeta, bg=COLORS["surface"])
        contenido.pack(fill="both", expand=True, padx=24, pady=20)

        tk.Label(
            contenido, text="CREAR CUENTA", bg=COLORS["surface"],
            fg=COLORS["primary"], font=font(8, "bold"),
        ).pack(anchor="w")
        tk.Label(
            contenido, text="Registro de usuario", bg=COLORS["surface"],
            fg=COLORS["text"], font=font(21, "bold"),
        ).pack(anchor="w", pady=(3, 2))
        tk.Label(
            contenido,
            text="Completá tus datos para ingresar al sistema. "
                 "Los campos con * son obligatorios.",
            bg=COLORS["surface"], fg=COLORS["muted"], font=font(9),
            justify="left", wraplength=480,
        ).pack(anchor="w", pady=(0, 16))

        for clave, etiqueta, obligatorio, secreto in CAMPOS:
            fila = tk.Frame(contenido, bg=COLORS["surface"])
            fila.pack(fill="x", pady=(0, 8))

            texto = etiqueta + ("  *" if obligatorio else "")
            tk.Label(
                fila, text=texto.upper(), bg=COLORS["surface"],
                fg=COLORS["muted"], font=font(8, "bold"), width=22,
                anchor="w",
            ).pack(side="left")

            entrada = ttk.Entry(
                fila, show="•" if secreto else "", width=34
            )
            entrada.pack(side="left", fill="x", expand=True, ipady=2)
            self.cajas[clave] = entrada

        self.rol = tk.Label(
            contenido, text="", bg=COLORS["surface"],
            fg=COLORS["success"], font=font(9, "bold"), anchor="w",
            wraplength=480, justify="left",
        )
        self.rol.pack(fill="x", pady=(6, 0))

        botones = tk.Frame(contenido, bg=COLORS["surface"])
        botones.pack(fill="x", pady=(16, 0))

        ttk.Button(
            botones, text="Registrarme", style="Success.TButton",
            command=self.registrar,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            botones, text="Volver al login", style="Secondary.TButton",
            command=self.destroy,
        ).pack(side="left")

        self.cajas["nombre"].focus_set()
        self.bind("<Return>", lambda _event: self.registrar())
        self.bind("<Escape>", lambda _event: self.destroy())

    # ------------------------------------------------------------- Datos
    def _validar(self):
        datos = {}
        for clave, etiqueta, obligatorio, _secreto in CAMPOS:
            valor = (self.cajas[clave].get() or "").strip()
            if not valor and obligatorio:
                messagebox.showwarning(
                    "Revisá los datos", f"«{etiqueta}» es obligatorio.",
                    parent=self,
                )
                self.cajas[clave].focus_set()
                return None
            datos[clave] = valor

        if not DNI_RE.fullmatch(datos["dni"]):
            messagebox.showwarning(
                "Revisá los datos",
                "El DNI solo puede tener números, puntos y guiones.",
                parent=self,
            )
            self.cajas["dni"].focus_set()
            return None

        if not EMAIL_RE.fullmatch(datos["email"]):
            messagebox.showwarning(
                "Revisá los datos",
                "Ingresá un correo electrónico válido.",
                parent=self,
            )
            self.cajas["email"].focus_set()
            return None

        contrasena = datos["contrasena"]
        if len(contrasena) < 6:
            messagebox.showwarning(
                "Revisá los datos",
                "La contraseña debe tener al menos 6 caracteres.",
                parent=self,
            )
            self.cajas["contrasena"].focus_set()
            return None
        if contrasena != datos["confirmacion"]:
            messagebox.showwarning(
                "Revisá los datos",
                "Las contraseñas no coinciden.",
                parent=self,
            )
            self.cajas["confirmacion"].focus_set()
            return None

        # La API espera «contrasena»; «confirmacion» es sólo validación local.
        datos.pop("confirmacion")
        datos["email"] = datos["email"].lower()
        return datos

    @staticmethod
    def _buscar_rol(respuesta):
        if not isinstance(respuesta, dict):
            return ""
        if respuesta.get("rol"):
            return str(respuesta["rol"])
        for clave in ("datos", "data", "resultado", "usuario"):
            bloque = respuesta.get(clave)
            if isinstance(bloque, dict) and bloque.get("rol"):
                return str(bloque["rol"])
        return ""

    def registrar(self):
        datos = self._validar()
        if datos is None:
            return

        try:
            respuesta = self.api.registrar(datos)
        except Exception as error:
            messagebox.showerror("No se pudo registrar", str(error), parent=self)
            return

        rol = self._buscar_rol(respuesta) or "Empleado"
        self.rol.configure(text=f"Rol asignado: {rol}")
        self.cajas["contrasena"].delete(0, tk.END)
        self.cajas["confirmacion"].delete(0, tk.END)
        messagebox.showinfo(
            "Registro exitoso",
            f"Usuario registrado correctamente.\nRol asignado: {rol}\n\n"
            "Ya podés iniciar sesión.",
            parent=self,
        )
