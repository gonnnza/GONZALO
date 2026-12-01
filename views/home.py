import tkinter as tk
from datetime import datetime
from tkinter import messagebox

from views.cliente_view import ClienteView
from views.configuracion_view import ConfiguracionView
from views.estado_view import EstadoView
from views.facturacion_view import FacturacionView
from views.historial_view import HistorialView
from views.producto_view import ProductoView
from views.productoxcantidad_view import ProductoCantidadView
from views.proveedor_view import ProveedorView
from views.roles_view import RolesView
from views.theme import (
    COLORS, alternar_tema, apply_hover, center_window, es_tema_oscuro,
    font, iniciales, setup_ttk,
)
from views.usuario_rol_view import UsuarioRolView
from views.usuario_view import UsuarioView
from views.ventas_view import VentasView


MESES = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
    "agosto", "septiembre", "octubre", "noviembre", "diciembre",
)


class Home(tk.Tk):
    def __init__(self, usuario=None):
        super().__init__()
        self.usuario = usuario
        self.cerrar_sesion = False
        self._ventanas = []

        nombre = (getattr(usuario, "nombre", "") or "").strip()
        self.title(
            f"Sistema de Facturación · {nombre}" if nombre
            else "Sistema de Facturación"
        )
        self.configure(bg=COLORS["bg_soft"])
        setup_ttk(self)
        self._crear_interfaz()
        center_window(self, 1240, 880)
        self.minsize(1040, 700)

    # ------------------------------------------------------------ Permisos
    def _puede(self, permiso):
        """Espejo de la autorización que hace la API PHP."""
        if self.usuario is None:
            return True
        return bool(self.usuario.puede(permiso))

    # ------------------------------------------------------------------ UI
    def _crear_interfaz(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, minsize=260, weight=0)
        self.grid_columnconfigure(1, weight=1)

        self._crear_sidebar()
        self._crear_contenido()

    def _crear_sidebar(self):
        sidebar = tk.Frame(self, bg=COLORS["sidebar"], width=260)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        marca = tk.Frame(sidebar, bg=COLORS["sidebar"])
        marca.pack(fill="x", padx=24, pady=(28, 0))

        tk.Label(
            marca, text="F", bg=COLORS["primary"], fg=COLORS["white"],
            font=font(14, "bold"), width=2, pady=4,
        ).pack(side="left")

        textos = tk.Frame(marca, bg=COLORS["sidebar"])
        textos.pack(side="left", padx=(10, 0))

        tk.Label(
            textos, text="FACTURACIÓN", bg=COLORS["sidebar"],
            fg=COLORS["white"], font=font(11, "bold"),
        ).pack(anchor="w")

        tk.Label(
            textos, text="Panel de gestión", bg=COLORS["sidebar"],
            fg=COLORS["muted_soft"], font=font(8),
        ).pack(anchor="w")

        tk.Label(
            sidebar, text="ADMINISTRACIÓN COMERCIAL",
            bg=COLORS["sidebar"], fg="#475569", font=font(7, "bold"),
        ).pack(anchor="w", padx=24, pady=(40, 0))

        tk.Frame(sidebar, bg="#1e293b", height=1).pack(
            fill="x", padx=24, pady=(14, 0)
        )

        # Espacio flexible para empujar la tarjeta de usuario al pie.
        tk.Frame(sidebar, bg=COLORS["sidebar"]).pack(
            fill="both", expand=True
        )

        texto_tema = "☀ Tema claro" if es_tema_oscuro() else "🌙 Tema oscuro"
        self.tema_boton = tk.Button(
            sidebar, text=texto_tema, command=self._cambiar_tema,
            bg=COLORS["sidebar_soft"], fg=COLORS["accent"],
            activebackground=COLORS["sidebar_hover"],
            font=font(8, "bold"), relief="flat", bd=0, cursor="hand2",
        )
        self.tema_boton.pack(side="bottom", fill="x", padx=16, pady=(0, 8))

        tk.Label(
            sidebar, text="Sistema de Facturación  ·  v2.0",
            bg=COLORS["sidebar"], fg="#475569", font=font(8),
        ).pack(side="bottom", pady=(0, 16))

        self._crear_tarjeta_usuario(sidebar)

    def _cambiar_tema(self):
        ventanas = [self] + [
            ventana for ventana in self._ventanas
            if ventana.winfo_exists()
        ]
        oscuro = alternar_tema(ventanas)
        self.tema_boton.configure(
            text="☀ Tema claro" if oscuro else "🌙 Tema oscuro",
            bg=COLORS["sidebar_soft"], fg=COLORS["accent"],
            activebackground=COLORS["sidebar_hover"],
        )
        self.configure(bg=COLORS["bg_soft"])
        messagebox.showinfo(
            "Tema actualizado",
            "El tema se guardó y se aplicó a los colores generales.\n"
            "Cerrá y reabrí los módulos para verlo por completo.",
            parent=self,
        )

    def _crear_tarjeta_usuario(self, sidebar):
        tarjeta = tk.Frame(sidebar, bg=COLORS["sidebar_soft"])
        tarjeta.pack(side="bottom", fill="x", padx=16, pady=(0, 14))

        contenido = tk.Frame(tarjeta, bg=COLORS["sidebar_soft"])
        contenido.pack(fill="x", padx=12, pady=12)

        avatar = tk.Label(
            contenido,
            text=iniciales(
                getattr(self.usuario, "nombre", ""),
                getattr(self.usuario, "apellido", ""),
            ),
            bg=COLORS["primary"], fg=COLORS["white"],
            font=font(11, "bold"), width=3, pady=7,
        )
        avatar.pack(side="left", padx=(0, 10))

        datos = tk.Frame(contenido, bg=COLORS["sidebar_soft"])
        datos.pack(side="left", fill="x", expand=True)

        nombre = (
            getattr(self.usuario, "nombre_completo", "")
            or getattr(self.usuario, "nombre", "")
            or "Administrador"
        )
        email = getattr(self.usuario, "email", "") or "Sesión local"
        roles = getattr(self.usuario, "roles", None) or []
        rol = getattr(self.usuario, "rol", "") or (
            roles[0] if roles else "Sin rol"
        )

        tk.Label(
            datos, text=str(nombre), bg=COLORS["sidebar_soft"],
            fg=COLORS["white"], font=font(9, "bold"),
            anchor="w", wraplength=150,
        ).pack(anchor="w")

        tk.Label(
            datos, text=str(email), bg=COLORS["sidebar_soft"],
            fg=COLORS["muted_soft"], font=font(8),
            anchor="w", wraplength=150,
        ).pack(anchor="w")

        tk.Label(
            datos, text=f"Perfil: {rol}", bg=COLORS["sidebar_soft"],
            fg=COLORS["accent"], font=font(8, "bold"),
            anchor="w", wraplength=150,
        ).pack(anchor="w", pady=(3, 0))

    def _crear_contenido(self):
        contenido = tk.Frame(
            self, bg=COLORS["bg_soft"], padx=32, pady=20
        )
        contenido.grid(row=0, column=1, sticky="nsew")

        cabecera = tk.Frame(contenido, bg=COLORS["bg_soft"])
        cabecera.pack(fill="x")

        textos = tk.Frame(cabecera, bg=COLORS["bg_soft"])
        textos.pack(side="left", fill="x", expand=True)

        tk.Label(
            textos, text="Panel de control", bg=COLORS["bg_soft"],
            fg=COLORS["text"], font=font(22, "bold"),
        ).pack(anchor="w")

        tk.Label(
            textos,
            text="Seleccioná un módulo para administrar el sistema.",
            bg=COLORS["bg_soft"], fg=COLORS["muted"], font=font(9),
        ).pack(anchor="w", pady=(3, 0))

        ahora = datetime.now()
        fecha = f"{ahora.day} de {MESES[ahora.month - 1]} de {ahora.year}"

        chip = tk.Frame(
            cabecera, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        chip.pack(side="right", anchor="e")

        tk.Label(
            chip, text=fecha, bg=COLORS["surface"], fg=COLORS["muted"],
            font=font(9),
        ).pack(padx=14, pady=8)

        menu = tk.Frame(contenido, bg=COLORS["bg_soft"])
        menu.pack(fill="both", expand=True, pady=(18, 0))

        modulos = (
            ("👥", "Clientes", "Altas, bajas y edición de clientes.",
             "clientes", self.abrir_cliente),
            ("👔", "Empleados", "Personal y accesos al sistema.",
             "empleados", self.abrir_usuario),
            ("🚚", "Proveedores", "Contactos y datos comerciales.",
             "proveedores", self.abrir_proveedor),
            ("📦", "Productos", "Catálogo y precios de venta.",
             "productos", self.abrir_producto),
            ("📊", "Stock", "Cantidades y disponibilidad.",
             "productos", self.abrir_stock),
            ("🧾", "Facturación", "Comprobantes, ítems y totales.",
             "facturacion", self.abrir_facturacion),
            ("📈", "Ventas", "Indicadores y análisis comercial.",
             "ventas", self.abrir_ventas),
            ("⚙", "Estados", "Estados disponibles del sistema.",
             "estados", self.abrir_estado),
            ("🔐", "Roles", "Perfiles de acceso.",
             "roles", self.abrir_roles),
            ("🔑", "Permisos", "Asignar roles a los usuarios.",
             "roles", self.abrir_permisos),
            ("🕒", "Historial", "Movimientos y auditoría.",
             "historial", self.abrir_historial),
            ("🏢", "Configuración", "Datos del negocio.",
             "configuracion", self.abrir_configuracion),
            ("↩", "Cerrar sesión", "Finalizá la sesión de trabajo.",
             "ver", self._cerrar_sesion),
        )
        disponibles = [
            modulo for modulo in modulos if self._puede(modulo[3])
        ]

        columnas = 2
        for columna in range(columnas):
            menu.columnconfigure(columna, weight=1, uniform="modulos")
        for fila in range((len(disponibles) + columnas - 1) // columnas):
            menu.rowconfigure(fila, weight=1, uniform="modulos")

        for indice, (icono, titulo, descripcion, _permiso, comando) in enumerate(
            disponibles
        ):
            fila, columna = divmod(indice, columnas)
            self._crear_tarjeta(
                menu, fila, columna, icono, titulo, descripcion, comando,
                destacar=comando == self._cerrar_sesion,
            )

    def _crear_tarjeta(self, padre, fila, columna, icono, titulo,
                       descripcion, comando, destacar=False):
        tarjeta = tk.Frame(
            padre, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
            cursor="hand2",
        )
        tarjeta.grid(
            row=fila, column=columna, sticky="nsew", padx=7, pady=6
        )

        interior = tk.Frame(tarjeta, bg=COLORS["surface"])
        interior.pack(fill="both", expand=True, padx=16, pady=10)

        icono_label = tk.Label(
            interior, text=icono, bg=COLORS["surface"],
            fg=COLORS["danger"] if destacar else COLORS["primary"],
            font=font(17),
        )
        icono_label.pack(side="left", padx=(0, 12))

        textos = tk.Frame(interior, bg=COLORS["surface"])
        textos.pack(side="left", fill="x", expand=True)

        titulo_label = tk.Label(
            textos, text=titulo, bg=COLORS["surface"],
            fg=COLORS["text"], font=font(11, "bold"), anchor="w",
        )
        titulo_label.pack(anchor="w")

        descripcion_label = tk.Label(
            textos, text=descripcion, bg=COLORS["surface"],
            fg=COLORS["muted"], font=font(9), anchor="w",
            justify="left", wraplength=300,
        )
        descripcion_label.pack(anchor="w", pady=(2, 0))

        flecha = tk.Label(
            interior, text="→", bg=COLORS["surface"],
            fg=COLORS["muted_soft"], font=font(13, "bold"),
        )
        flecha.pack(side="right", padx=(8, 0))

        apply_hover(tarjeta, "surface", "surface_alt")

        def ejecutar(_event=None, accion=comando):
            accion()

        for widget in (
            tarjeta, interior, icono_label, textos,
            titulo_label, descripcion_label, flecha,
        ):
            widget.bind("<Button-1>", ejecutar)

    # ------------------------------------------------------------ Navegación
    def _abrir(self, clase_vista):
        for ventana in list(self._ventanas):
            if not ventana.winfo_exists():
                self._ventanas.remove(ventana)
                continue
            if type(ventana) is clase_vista:
                ventana.deiconify()
                ventana.lift()
                ventana.focus_force()
                return

        try:
            ventana = clase_vista(self)
        except Exception as excepcion:
            messagebox.showerror(
                "No se pudo abrir el módulo", str(excepcion), parent=self
            )
            return

        self._ventanas.append(ventana)
        ventana.bind(
            "<Destroy>",
            lambda event, vista=ventana: self._olvidar(event, vista),
            add="+",
        )
        ventana.transient(self)
        ventana.grab_set()
        ventana.focus_set()

    def _olvidar(self, event, ventana):
        if event.widget is ventana and ventana in self._ventanas:
            self._ventanas.remove(ventana)

    def abrir_cliente(self): self._abrir(ClienteView)
    def abrir_usuario(self): self._abrir(UsuarioView)
    def abrir_proveedor(self): self._abrir(ProveedorView)
    def abrir_producto(self): self._abrir(ProductoView)
    def abrir_stock(self): self._abrir(ProductoCantidadView)
    def abrir_facturacion(self): self._abrir(FacturacionView)
    def abrir_ventas(self): self._abrir(VentasView)
    def abrir_estado(self): self._abrir(EstadoView)
    def abrir_roles(self): self._abrir(RolesView)
    def abrir_permisos(self): self._abrir(UsuarioRolView)
    def abrir_historial(self): self._abrir(HistorialView)
    def abrir_configuracion(self): self._abrir(ConfiguracionView)

    def _cerrar_sesion(self):
        if not messagebox.askyesno(
            "Cerrar sesión",
            "¿Querés cerrar la sesión actual y volver al inicio?",
            parent=self,
        ):
            return

        self.cerrar_sesion = True
        self.destroy()


if __name__ == "__main__":
    Home().mainloop()
