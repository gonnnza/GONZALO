import queue
import threading
import tkinter as tk
from tkinter import ttk

from controllers.login import LoginController
from views.recuperar_view import RecuperarView
from views.registro_view import RegistroView
from views.theme import COLORS, center_window, font, setup_ttk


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
        self.configure(bg=COLORS["surface"])
        self.resizable(False, False)

        setup_ttk(self)
        self._crear_interfaz()
        center_window(self, 980, 620)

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
        self.grid_columnconfigure(0, weight=5, uniform="login")
        self.grid_columnconfigure(1, weight=4, uniform="login")

        self._crear_panel_marca()
        self._crear_panel_formulario()

    def _crear_panel_marca(self):
        panel = tk.Frame(self, bg=COLORS["bg"])
        panel.grid(row=0, column=0, sticky="nsew")

        self.lienzo = tk.Canvas(
            panel, bg=COLORS["bg"], highlightthickness=0
        )
        self.lienzo.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.lienzo.bind("<Configure>", self._dibujar_decoracion)

        contenido = tk.Frame(panel, bg=COLORS["bg"])
        contenido.place(relx=0.10, rely=0.12, relwidth=0.80, relheight=0.74)

        marca = tk.Frame(contenido, bg=COLORS["bg"])
        marca.pack(anchor="w")

        tk.Label(
            marca, text="F", bg=COLORS["primary"], fg=COLORS["white"],
            font=font(14, "bold"), width=2, pady=4,
        ).pack(side="left")

        textos_marca = tk.Frame(marca, bg=COLORS["bg"])
        textos_marca.pack(side="left", padx=(10, 0))

        tk.Label(
            textos_marca, text="FACTURACIÓN", bg=COLORS["bg"],
            fg=COLORS["white"], font=font(12, "bold"),
        ).pack(anchor="w")

        tk.Label(
            textos_marca, text="Panel de gestión", bg=COLORS["bg"],
            fg=COLORS["muted_soft"], font=font(9),
        ).pack(anchor="w")

        tk.Label(
            contenido, text="Todo tu negocio,\nen un solo lugar.",
            bg=COLORS["bg"], fg=COLORS["white"],
            font=font(25, "bold"), justify="left",
        ).pack(anchor="w", pady=(44, 12))

        tk.Label(
            contenido,
            text=(
                "Gestioná usuarios, proveedores, productos, stock y "
                "facturación desde una interfaz simple y rápida."
            ),
            bg=COLORS["bg"], fg=COLORS["muted_soft"],
            font=font(10), justify="left", wraplength=330,
        ).pack(anchor="w")

        beneficios = tk.Frame(contenido, bg=COLORS["bg"])
        beneficios.pack(anchor="w", pady=(26, 0))

        for texto in (
            "Control de acceso con usuarios y roles",
            "Catálogo y stock siempre al día",
            "Facturación centralizada",
        ):
            fila = tk.Frame(beneficios, bg=COLORS["bg"])
            fila.pack(anchor="w", pady=4)
            tk.Label(
                fila, text="✓", bg=COLORS["bg"], fg=COLORS["accent"],
                font=font(11, "bold"),
            ).pack(side="left")
            tk.Label(
                fila, text=texto, bg=COLORS["bg"],
                fg=COLORS["muted_soft"], font=font(9),
            ).pack(side="left", padx=(8, 0))

        tk.Label(
            panel, text="Sistema de Facturación  ·  v1.0",
            bg=COLORS["bg"], fg="#475569", font=font(8),
        ).place(relx=0.10, rely=0.92)

    def _dibujar_decoracion(self, event):
        ancho, alto = event.width, event.height
        if ancho < 10 or alto < 10:
            return

        self.lienzo.delete("deco")
        self.lienzo.create_oval(
            -ancho * 0.30, alto * 0.58, ancho * 0.55, alto * 1.35,
            outline="#1e293b", width=2, tags="deco",
        )
        self.lienzo.create_oval(
            ancho * 0.58, -alto * 0.25, ancho * 1.35, alto * 0.42,
            outline="#312e81", width=2, tags="deco",
        )
        self.lienzo.create_oval(
            ancho * 0.72, alto * 0.68, ancho * 0.90, alto * 0.68 + ancho * 0.18,
            outline="#4338ca", width=2, tags="deco",
        )

    def _crear_panel_formulario(self):
        panel = tk.Frame(self, bg=COLORS["surface"])
        panel.grid(row=0, column=1, sticky="nsew")

        formulario = tk.Frame(panel, bg=COLORS["surface"], width=350)
        formulario.place(relx=0.5, rely=0.5, anchor="center")
        formulario.pack_propagate(False)
        formulario.configure(height=480)

        tk.Label(
            formulario, text="BIENVENIDO", bg=COLORS["surface"],
            fg=COLORS["primary"], font=font(8, "bold"),
        ).pack(anchor="w")

        tk.Label(
            formulario, text="Iniciar sesión", bg=COLORS["surface"],
            fg=COLORS["text"], font=font(23, "bold"),
        ).pack(anchor="w", pady=(4, 4))

        tk.Label(
            formulario,
            text="Ingresá con tu correo y contraseña para continuar.",
            bg=COLORS["surface"], fg=COLORS["muted"], font=font(9),
            justify="left", wraplength=340,
        ).pack(anchor="w", pady=(0, 24))

        tk.Label(
            formulario, text="CORREO ELECTRÓNICO", bg=COLORS["surface"],
            fg=COLORS["muted"], font=font(8, "bold"),
        ).pack(anchor="w")

        self.email = ttk.Entry(formulario, width=38)
        self.email.pack(fill="x", pady=(5, 15))

        tk.Label(
            formulario, text="CONTRASEÑA", bg=COLORS["surface"],
            fg=COLORS["muted"], font=font(8, "bold"),
        ).pack(anchor="w")

        self.clave = ttk.Entry(formulario, width=38, show="•")
        self.clave.pack(fill="x", pady=(5, 8))

        self.mostrar = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            formulario, text="Mostrar contraseña", variable=self.mostrar,
            command=self._alternar_clave,
        ).pack(anchor="w", pady=(0, 10))

        self.error = tk.Label(
            formulario, text=" ", bg=COLORS["surface"],
            fg=COLORS["danger"], font=font(9), justify="left",
            wraplength=340, anchor="w",
        )
        self.error.pack(fill="x", pady=(0, 8))

        self.boton = tk.Button(
            formulario, text="Ingresar", command=self._ingresar,
            bg=COLORS["primary"], fg=COLORS["white"],
            activebackground=COLORS["primary_hover"],
            activeforeground=COLORS["white"],
            disabledforeground=COLORS["white"],
            font=font(10, "bold"), relief="flat", bd=0,
            cursor="hand2", pady=11,
        )
        self.boton.pack(fill="x")
        self.boton.bind("<Enter>", self._hover_boton)
        self.boton.bind("<Leave>", self._salir_boton)

        tk.Label(
            formulario, text="Presioná Enter para ingresar.",
            bg=COLORS["surface"], fg=COLORS["muted_soft"], font=font(8),
        ).pack(anchor="w", pady=(10, 0))

        tk.Label(
            formulario,
            text="¿No tenés acceso? Contactá al administrador del sistema.",
            bg=COLORS["surface"], fg=COLORS["muted_soft"], font=font(8),
            wraplength=340, justify="left",
        ).pack(anchor="w", pady=(14, 0))

        enlaces = tk.Frame(formulario, bg=COLORS["surface"])
        enlaces.pack(anchor="w", pady=(8, 0))
        tk.Button(
            enlaces, text="Crear cuenta", command=self._abrir_registro,
            bg=COLORS["surface"], fg=COLORS["primary"],
            activebackground=COLORS["primary_soft"],
            font=font(8, "bold"), relief="flat", bd=0, cursor="hand2",
        ).pack(side="left")
        tk.Label(
            enlaces, text="  ·  ", bg=COLORS["surface"],
            fg=COLORS["muted_soft"], font=font(8),
        ).pack(side="left")
        tk.Button(
            enlaces, text="Recuperar contraseña",
            command=self._abrir_recuperar,
            bg=COLORS["surface"], fg=COLORS["primary"],
            activebackground=COLORS["primary_soft"],
            font=font(8, "bold"), relief="flat", bd=0, cursor="hand2",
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
            self.boton.configure(bg=COLORS["primary_hover"])

    def _salir_boton(self, _event=None):
        if not self._cargando:
            self.boton.configure(bg=COLORS["primary"])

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
            bg=COLORS["muted_soft"], cursor="watch",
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
                bg=COLORS["primary"], cursor="hand2",
            )
            self._mostrar_error(
                str(error) if error else "No se pudo iniciar sesión."
            )
            self.clave.delete(0, tk.END)
            self.clave.focus_set()
            return

        self.usuario = usuario
        self.destroy()
