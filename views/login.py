import queue
import threading
import tkinter as tk
from tkinter import ttk

from controllers.login import LoginController
from views.recuperar_view import RecuperarView
from views.registro_view import RegistroView
from views.theme import center_window, font, setup_ttk


# Paleta propia del login: siempre oscuro, estilo moderno.
LOGIN = {
    "bg": "#0b1220",
    "bg_alt": "#111827",
    "surface": "#1e293b",
    "surface_alt": "#243244",
    "border": "#334155",
    "text": "#f1f5f9",
    "muted": "#94a3b8",
    "muted_soft": "#64748b",
    "primary": "#6366f1",
    "primary_hover": "#4f46e5",
    "primary_soft": "#312e81",
    "accent": "#22d3ee",
    "danger": "#f87171",
    "white": "#f8fafc",
}


class Login(tk.Tk):
    """Ventana de acceso. Deja el usuario autenticado en ``self.usuario``."""

    def __init__(self):
        super().__init__()
        self.usuario = None
        self.controller = LoginController()
        self._cargando = False
        self._cola = queue.Queue()
        self._after_focus = None
        self._after_poll = None

        self.title("Iniciar sesión · Sistema de Facturación")
        self.configure(bg=LOGIN["bg"])
        self.resizable(False, False)

        setup_ttk(self)
        self._crear_interfaz()
        center_window(self, 1020, 640)

        self.bind("<Return>", lambda _: self._ingresar())
        self.bind("<Escape>", lambda _: self.destroy())
        self._after_focus = self.after(150, self._enfocar_email)

    def destroy(self):
        for atributo in ("_after_focus", "_after_poll"):
            identificador = getattr(self, atributo, None)
            if identificador:
                try:
                    self.after_cancel(identificador)
                except tk.TclError:
                    pass
                setattr(self, atributo, None)
        super().destroy()

    def _enfocar_email(self):
        try:
            self.lift()
            self.focus_force()
            self.email.focus_set()
        except tk.TclError:
            pass

    # ------------------------------------------------------------------ UI
    def _crear_interfaz(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        contenedor = tk.Frame(self, bg=LOGIN["bg"])
        contenedor.grid(row=0, column=0, sticky="nsew")
        contenedor.grid_rowconfigure(0, weight=1)
        contenedor.grid_columnconfigure(0, weight=1)

        # Fondo con gradientes sutiles (canvas)
        self._canvas_bg = tk.Canvas(contenedor, bg=LOGIN["bg"], highlightthickness=0)
        self._canvas_bg.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._canvas_bg.bind("<Configure>", self._dibujar_fondo)

        # Tarjeta central
        self.tarjeta = tk.Frame(
            contenedor, bg=LOGIN["surface"], bd=0,
            highlightbackground=LOGIN["border"], highlightthickness=1,
        )
        self.tarjeta.place(relx=0.5, rely=0.5, anchor="center", width=420, height=560)

        self._crear_contenido(self.tarjeta)

    def _dibujar_fondo(self, event):
        ancho, alto = event.width, event.height
        if ancho < 10 or alto < 10:
            return
        c = self._canvas_bg
        c.delete("bg")
        # Círculo superior izquierda
        c.create_oval(
            -ancho * 0.15, -alto * 0.20, ancho * 0.45, alto * 0.40,
            fill="#1e1b4b", outline="", tags="bg",
        )
        # Círculo inferior derecha
        c.create_oval(
            ancho * 0.60, alto * 0.60, ancho * 1.20, alto * 1.25,
            fill="#0c4a6e", outline="", tags="bg",
        )
        # Puntos decorativos
        for i in range(0, ancho, 40):
            for j in range(0, alto, 40):
                if (i + j) % 80 == 0:
                    c.create_oval(i, j, i + 2, j + 2, fill="#334155", outline="", tags="bg")

    def _crear_contenido(self, parent):
        inner = tk.Frame(parent, bg=LOGIN["surface"], padx=40, pady=36)
        inner.pack(fill="both", expand=True)

        # Marca
        marca = tk.Frame(inner, bg=LOGIN["surface"])
        marca.pack(anchor="w", pady=(0, 28))

        tk.Label(
            marca, text="F", bg=LOGIN["primary"], fg=LOGIN["white"],
            font=font(16, "bold"), width=2, pady=6,
        ).pack(side="left")

        textos = tk.Frame(marca, bg=LOGIN["surface"])
        textos.pack(side="left", padx=(12, 0))
        tk.Label(
            textos, text="FACTURACIÓN", bg=LOGIN["surface"],
            fg=LOGIN["text"], font=font(13, "bold"),
        ).pack(anchor="w")
        tk.Label(
            textos, text="Panel de gestión", bg=LOGIN["surface"],
            fg=LOGIN["muted_soft"], font=font(9),
        ).pack(anchor="w")

        tk.Label(
            inner, text="Bienvenido de vuelta", bg=LOGIN["surface"],
            fg=LOGIN["text"], font=font(22, "bold"),
        ).pack(anchor="w")

        tk.Label(
            inner, text="Ingresá con tu correo y contraseña para continuar.",
            bg=LOGIN["surface"], fg=LOGIN["muted"], font=font(10),
            justify="left", wraplength=340,
        ).pack(anchor="w", pady=(4, 24))

        # Correo
        tk.Label(
            inner, text="CORREO ELECTRÓNICO", bg=LOGIN["surface"],
            fg=LOGIN["muted"], font=font(8, "bold"),
        ).pack(anchor="w")
        self.email = ttk.Entry(inner, width=38, style="Form.TEntry")
        self.email.pack(fill="x", pady=(6, 16), ipady=4)

        # Contraseña
        tk.Label(
            inner, text="CONTRASEÑA", bg=LOGIN["surface"],
            fg=LOGIN["muted"], font=font(8, "bold"),
        ).pack(anchor="w")
        self.clave = ttk.Entry(inner, width=38, show="•", style="Form.TEntry")
        self.clave.pack(fill="x", pady=(6, 8), ipady=4)

        self.mostrar = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            inner, text="Mostrar contraseña", variable=self.mostrar,
            command=self._alternar_clave, style="TCheckbutton",
        ).pack(anchor="w", pady=(0, 6))

        self.error = tk.Label(
            inner, text=" ", bg=LOGIN["surface"],
            fg=LOGIN["danger"], font=font(9), justify="left",
            wraplength=340, anchor="w",
        )
        self.error.pack(fill="x", pady=(0, 12))

        self.boton = tk.Button(
            inner, text="Ingresar", command=self._ingresar,
            bg=LOGIN["primary"], fg=LOGIN["white"],
            activebackground=LOGIN["primary_hover"],
            activeforeground=LOGIN["white"],
            disabledforeground=LOGIN["white"],
            font=font(10, "bold"), relief="flat", bd=0,
            cursor="hand2", pady=12,
        )
        self.boton.pack(fill="x")
        self.boton.bind("<Enter>", self._hover_boton)
        self.boton.bind("<Leave>", self._salir_boton)

        tk.Label(
            inner, text="Presioná Enter para ingresar.",
            bg=LOGIN["surface"], fg=LOGIN["muted_soft"], font=font(8),
        ).pack(anchor="w", pady=(12, 0))

        tk.Label(
            inner,
            text="¿No tenés acceso? Contactá al administrador del sistema.",
            bg=LOGIN["surface"], fg=LOGIN["muted_soft"], font=font(8),
            wraplength=340, justify="left",
        ).pack(anchor="w", pady=(14, 0))

        enlaces = tk.Frame(inner, bg=LOGIN["surface"])
        enlaces.pack(anchor="w", pady=(10, 0))
        tk.Button(
            enlaces, text="Crear cuenta", command=self._abrir_registro,
            bg=LOGIN["surface"], fg=LOGIN["primary"],
            activebackground=LOGIN["primary_soft"],
            font=font(9, "bold"), relief="flat", bd=0, cursor="hand2",
        ).pack(side="left")
        tk.Label(
            enlaces, text="  ·  ", bg=LOGIN["surface"],
            fg=LOGIN["muted_soft"], font=font(8),
        ).pack(side="left")
        tk.Button(
            enlaces, text="Recuperar contraseña",
            command=self._abrir_recuperar,
            bg=LOGIN["surface"], fg=LOGIN["primary"],
            activebackground=LOGIN["primary_soft"],
            font=font(9, "bold"), relief="flat", bd=0, cursor="hand2",
        ).pack(side="left")

    # ------------------------------------------------------------ Acciones
    def _abrir_registro(self):
        RegistroView(self)

    def _abrir_recuperar(self):
        RecuperarView(self, completar_usuario=self._completar_usuario)

    def _completar_usuario(self, correo):
        self.email.delete(0, tk.END)
        self.email.insert(0, correo)
        self.email.focus_set()

    def _alternar_clave(self):
        self.clave.configure(show="" if self.mostrar.get() else "•")

    def _hover_boton(self, _event=None):
        if not self._cargando:
            self.boton.configure(bg=LOGIN["primary_hover"])

    def _salir_boton(self, _event=None):
        if not self._cargando:
            self.boton.configure(bg=LOGIN["primary"])

    def _mostrar_error(self, mensaje):
        self.error.configure(text=mensaje)

    def _ingresar(self):
        if self._cargando:
            return

        email = self.email.get().strip()
        contrasenia = self.clave.get()

        if not email:
            self._mostrar_error("Ingresá tu correo electrónico.")
            self.email.focus_set()
            return

        if "@" not in email or "." not in email.split("@")[-1]:
            self._mostrar_error("Ingresá un correo electrónico válido.")
            self.email.focus_set()
            return

        if not contrasenia.strip():
            self._mostrar_error("Ingresá tu contraseña.")
            self.clave.focus_set()
            return

        self._cargando = True
        self._mostrar_error(" ")
        self.boton.configure(
            text="Ingresando…", state="disabled",
            bg=LOGIN["muted_soft"], cursor="watch",
        )
        self.update_idletasks()

        hilo = threading.Thread(
            target=self._autenticar, args=(email, contrasenia), daemon=True
        )
        hilo.start()
        self._after_poll = self.after(80, self._revisar_cola)

    def _autenticar(self, email, contrasenia):
        usuario = None
        error = None
        try:
            usuario = self.controller.iniciar_sesion(email, contrasenia)
        except Exception as excepcion:
            error = excepcion
        self._cola.put((usuario, error))

    def _revisar_cola(self):
        if not self.winfo_exists():
            return
        try:
            usuario, error = self._cola.get_nowait()
        except queue.Empty:
            self._after_poll = self.after(80, self._revisar_cola)
            return
        self._after_poll = None
        self._finalizar(usuario, error)

    def _finalizar(self, usuario, error):
        if not self.winfo_exists():
            return

        self._cargando = False

        if usuario is None:
            self.boton.configure(
                text="Ingresar", state="normal",
                bg=LOGIN["primary"], cursor="hand2",
            )
            self._mostrar_error(
                str(error) if error else "No se pudo iniciar sesión."
            )
            self.clave.delete(0, tk.END)
            self.clave.focus_set()
            return

        self.usuario = usuario
        self.destroy()