import tkinter as tk
from tkinter import messagebox, ttk

from apis_call import RolesApi, UsuariosApi
from controllers.usuario_rol import UsuarioRolController
from views.atajos import instalar_atajos
from views.theme import COLORS, center_window, font, setup_ttk


COLUMNAS = ("ID Usuario", "Usuario", "ID Rol", "Rol")


def _valor(fila, clave, indice, defecto=""):
    """Lee un campo de una fila que puede venir como dict o como tupla."""
    if isinstance(fila, dict):
        valor = fila.get(clave, defecto)
    elif isinstance(fila, (list, tuple)) and len(fila) > indice:
        valor = fila[indice]
    else:
        valor = defecto
    return "" if valor is None else valor


def _filas(datos):
    return datos if isinstance(datos, list) else []


class UsuarioRolView(tk.Toplevel):
    """Asignación de roles a usuarios (clave compuesta, sin CRUD genérico)."""

    def __init__(self, parent):
        super().__init__(parent)
        self.controller = UsuarioRolController()
        self.usuarios_api = UsuariosApi()
        self.roles_api = RolesApi()
        self.usuarios = {}
        self.roles = {}
        self.opciones_usuarios = {}
        self.opciones_roles = {}
        self._asignaciones = []

        self.title("Usuarios y roles")
        self.configure(bg=COLORS["bg_soft"])
        self.minsize(760, 540)
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        setup_ttk(self)
        self._crear_interfaz()
        center_window(self, 900, 620)
        self.after(80, self._cargar)
        instalar_atajos(self, volver=self.destroy, actualizar=self._cargar)

    # ------------------------------------------------------------------ UI
    def _crear_interfaz(self):
        root = ttk.Frame(self, style="App.TFrame", padding=(24, 16))
        root.pack(fill="both", expand=True)

        cabecera = ttk.Frame(root, style="App.TFrame")
        cabecera.pack(fill="x")
        textos = ttk.Frame(cabecera, style="App.TFrame")
        textos.pack(side="left")
        ttk.Label(textos, text="Usuarios y roles", style="Title.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            textos,
            text="Asigná o quitá perfiles de acceso a cada usuario.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(3, 0))
        ttk.Button(
            cabecera, text="Volver al menú", style="Secondary.TButton",
            command=self.destroy,
        ).pack(side="right", anchor="n")

        ttk.Separator(root, orient="horizontal").pack(fill="x", pady=(12, 10))

        tarjeta = tk.Frame(
            root, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        tarjeta.pack(fill="x")
        contenido = tk.Frame(tarjeta, bg=COLORS["surface"])
        contenido.pack(fill="x", padx=18, pady=14)

        tk.Label(
            contenido, text="Nueva asignación", bg=COLORS["surface"],
            fg=COLORS["text"], font=font(11, "bold"),
        ).pack(anchor="w", pady=(0, 10))

        fila = tk.Frame(contenido, bg=COLORS["surface"])
        fila.pack(fill="x")

        tk.Label(
            fila, text="USUARIO", bg=COLORS["surface"], fg=COLORS["muted"],
            font=font(8, "bold"),
        ).pack(side="left", padx=(0, 8))
        self.usuario_var = tk.StringVar()
        self.usuario_combo = ttk.Combobox(
            fila, textvariable=self.usuario_var, state="readonly", width=34
        )
        self.usuario_combo.pack(side="left", padx=(0, 16))

        tk.Label(
            fila, text="ROL", bg=COLORS["surface"], fg=COLORS["muted"],
            font=font(8, "bold"),
        ).pack(side="left", padx=(0, 8))
        self.rol_var = tk.StringVar()
        self.rol_combo = ttk.Combobox(
            fila, textvariable=self.rol_var, state="readonly", width=26
        )
        self.rol_combo.pack(side="left", padx=(0, 16))

        ttk.Button(
            fila, text="Asignar", style="Success.TButton",
            command=self.asignar,
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            fila, text="Quitar", style="Danger.TButton",
            command=self.quitar,
        ).pack(side="left")

        tarjeta_tabla = tk.Frame(
            root, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        tarjeta_tabla.pack(fill="both", expand=True, pady=(12, 0))
        contenedor = tk.Frame(tarjeta_tabla, bg=COLORS["surface"])
        contenedor.pack(fill="both", expand=True, padx=14, pady=10)

        self.tabla = ttk.Treeview(
            contenedor, columns=COLUMNAS, show="headings", height=9
        )
        anchos = (100, 250, 90, 200)
        for columna, ancho in zip(COLUMNAS, anchos):
            anclaje = "w" if columna in ("Usuario", "Rol") else "center"
            self.tabla.heading(columna, text=columna, anchor=anclaje)
            self.tabla.column(
                columna, width=ancho, minwidth=70, anchor=anclaje
            )
        self.tabla.tag_configure("par", background=COLORS["surface"])
        self.tabla.tag_configure("impar", background=COLORS["surface_alt"])

        scroll = ttk.Scrollbar(
            contenedor, orient="vertical", command=self.tabla.yview
        )
        self.tabla.configure(yscrollcommand=scroll.set)
        self.tabla.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)

        pie = ttk.Frame(root, style="App.TFrame")
        pie.pack(fill="x", pady=(8, 0))
        self.contador = ttk.Label(pie, text="0 asignación(es)", style="Counter.TLabel")
        self.contador.pack(side="left")
        ttk.Button(
            pie, text="Actualizar", style="Secondary.TButton",
            command=self._cargar,
        ).pack(side="right")

        self.bind("<Escape>", lambda _event: self.destroy())

    # ------------------------------------------------------------- Datos
    def _cargar_opciones(self):
        try:
            usuarios = _filas(self.usuarios_api.listar())
            roles = _filas(self.roles_api.listar())
        except Exception as error:
            messagebox.showerror(
                "Error al cargar las opciones", str(error), parent=self
            )
            return

        self.usuarios = {}
        self.opciones_usuarios = {}
        for fila in usuarios:
            id_usuario = _valor(fila, "id", 0)
            nombre = str(_valor(fila, "nombre", 1))
            apellido = str(_valor(fila, "apellido", 2))
            etiqueta = f"{id_usuario} · {nombre} {apellido}".strip()
            self.usuarios[str(id_usuario)] = etiqueta
            self.opciones_usuarios[etiqueta] = id_usuario

        self.roles = {}
        self.opciones_roles = {}
        for fila in roles:
            id_rol = _valor(fila, "id", 0)
            nombre = str(_valor(fila, "nombre", 1))
            etiqueta = f"{id_rol} · {nombre}".strip()
            self.roles[str(id_rol)] = etiqueta
            self.opciones_roles[etiqueta] = id_rol

        opciones_u = list(self.opciones_usuarios)
        opciones_r = list(self.opciones_roles)
        self.usuario_combo.configure(values=opciones_u)
        self.rol_combo.configure(values=opciones_r)
        if opciones_u and not self.usuario_var.get():
            self.usuario_var.set(opciones_u[0])
        if opciones_r and not self.rol_var.get():
            self.rol_var.set(opciones_r[0])

    def _cargar(self):
        self._cargar_opciones()
        try:
            self._asignaciones = list(self.controller.listar())
        except Exception as error:
            messagebox.showerror(
                "Error al cargar las asignaciones", str(error), parent=self
            )
            return

        for item in self.tabla.get_children():
            self.tabla.delete(item)
        for indice, (id_usuario, id_rol) in enumerate(self._asignaciones):
            self.tabla.insert(
                "", "end",
                values=(
                    id_usuario,
                    self.usuarios.get(str(id_usuario), f"Usuario {id_usuario}"),
                    id_rol,
                    self.roles.get(str(id_rol), f"Rol {id_rol}"),
                ),
                tags=("par" if indice % 2 == 0 else "impar",),
            )
        self.contador.configure(
            text=f"{len(self._asignaciones)} asignación(es)"
        )

    def asignar(self):
        etiqueta_usuario = self.usuario_var.get()
        etiqueta_rol = self.rol_var.get()
        if not etiqueta_usuario or not etiqueta_rol:
            messagebox.showwarning(
                "Datos incompletos",
                "Seleccioná un usuario y un rol.",
                parent=self,
            )
            return

        id_usuario = self.opciones_usuarios.get(etiqueta_usuario)
        id_rol = self.opciones_roles.get(etiqueta_rol)
        if id_usuario is None or id_rol is None:
            messagebox.showwarning(
                "Datos incompletos",
                "Seleccioná un usuario y un rol de las listas.",
                parent=self,
            )
            return
        if any(
            str(u) == str(id_usuario) and str(r) == str(id_rol)
            for u, r in self._asignaciones
        ):
            messagebox.showinfo(
                "Asignación existente",
                "Ese usuario ya tiene asignado el rol seleccionado.",
                parent=self,
            )
            return

        try:
            self.controller.asignar(id_usuario, id_rol)
        except Exception as error:
            messagebox.showerror(
                "No se pudo asignar el rol", str(error), parent=self
            )
            return

        self._cargar()

    def quitar(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning(
                "Seleccioná una asignación",
                "Seleccioná una fila de la tabla antes de quitar el rol.",
                parent=self,
            )
            return

        valores = self.tabla.item(seleccion[0], "values")
        if len(valores) < 4:
            return
        id_usuario, id_rol = valores[0], valores[2]
        if not messagebox.askyesno(
            "Confirmar",
            f"¿Quitar el rol «{valores[3]}» de «{valores[1]}»?",
            parent=self,
        ):
            return

        try:
            self.controller.quitar(id_usuario, id_rol)
        except Exception as error:
            messagebox.showerror(
                "No se pudo quitar el rol", str(error), parent=self
            )
            return

        self._cargar()
