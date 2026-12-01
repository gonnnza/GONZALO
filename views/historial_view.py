import tkinter as tk
from tkinter import messagebox, ttk

from apis_call import HistorialApi
from views.atajos import instalar_atajos
from views.theme import COLORS, center_window, font, setup_ttk


COLUMNAS = ("Usuario", "Acción", "Sector", "Registro", "Detalle", "Fecha")
ANCHOS = {
    "Usuario": 150, "Acción": 110, "Sector": 120,
    "Registro": 90, "Detalle": 300, "Fecha": 165,
}


def _primero(datos, *claves, defecto=""):
    """Devuelve el primer valor presente entre varias claves posibles."""
    if not isinstance(datos, dict):
        return defecto
    for clave in claves:
        valor = datos.get(clave)
        if valor is not None:
            return valor
    return defecto


def _entero(valor, defecto):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return defecto


class HistorialView(tk.Toplevel):
    """Consulta paginada del historial de acciones del sistema."""

    def __init__(self, parent):
        super().__init__(parent)
        self.api = HistorialApi()
        self.pagina = 1
        self.total_paginas = 1
        self.busqueda = ""
        self._datos = []

        self.title("Historial de acciones")
        self.configure(bg=COLORS["bg_soft"])
        self.minsize(940, 560)
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        setup_ttk(self)
        self._crear_interfaz()
        center_window(self, 1120, 700)
        self.after(80, self._cargar)
        instalar_atajos(
            self, volver=self.destroy, actualizar=self._cargar,
            buscar=self.buscar.focus_set,
        )

    # ------------------------------------------------------------------ UI
    def _crear_interfaz(self):
        root = ttk.Frame(self, style="App.TFrame", padding=(24, 16, 24, 12))
        root.pack(fill="both", expand=True)

        cabecera = ttk.Frame(root, style="App.TFrame")
        cabecera.pack(fill="x")

        textos = ttk.Frame(cabecera, style="App.TFrame")
        textos.pack(side="left", fill="x", expand=True)

        ttk.Label(textos, text="Historial de acciones", style="Title.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            textos,
            text="Registro de altas, modificaciones y bajas de cada módulo.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(3, 0))

        ttk.Button(
            cabecera, text="Volver al menú", style="Secondary.TButton",
            command=self.destroy,
        ).pack(side="right", anchor="n")

        ttk.Separator(root, orient="horizontal").pack(fill="x", pady=(12, 10))

        barra = ttk.Frame(root, style="App.TFrame")
        barra.pack(fill="x", pady=(0, 10))

        ttk.Label(barra, text="Buscar").pack(side="left")
        self.buscar_var = tk.StringVar()
        self.buscar = ttk.Entry(barra, textvariable=self.buscar_var, width=40)
        self.buscar.pack(side="left", padx=(8, 7), ipady=2)
        self.buscar.bind("<Return>", lambda _event: self._buscar())

        ttk.Button(
            barra, text="Buscar", style="Primary.TButton", command=self._buscar,
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            barra, text="Limpiar", style="Ghost.TButton",
            command=self._limpiar_busqueda,
        ).pack(side="left")

        tarjeta = tk.Frame(
            root, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        tarjeta.pack(fill="both", expand=True)

        contenedor = tk.Frame(tarjeta, bg=COLORS["surface"])
        contenedor.pack(fill="both", expand=True, padx=14, pady=10)

        self.tabla = ttk.Treeview(
            contenedor, columns=COLUMNAS, show="headings", height=11
        )
        for columna in COLUMNAS:
            anclaje = "w" if columna in ("Usuario", "Detalle") else "center"
            self.tabla.heading(columna, text=columna, anchor=anclaje)
            self.tabla.column(
                columna, width=ANCHOS[columna], minwidth=70,
                anchor=anclaje, stretch=True,
            )

        self.tabla.tag_configure("par", background=COLORS["surface"])
        self.tabla.tag_configure("impar", background=COLORS["surface_alt"])

        scroll_y = ttk.Scrollbar(
            contenedor, orient="vertical", command=self.tabla.yview
        )
        scroll_x = ttk.Scrollbar(
            contenedor, orient="horizontal", command=self.tabla.xview
        )
        self.tabla.configure(
            yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set
        )
        self.tabla.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)

        pie = ttk.Frame(root, style="App.TFrame")
        pie.pack(fill="x", pady=(10, 0))

        self.anterior = ttk.Button(
            pie, text="◀  Anterior", style="Secondary.TButton",
            command=lambda: self._cambiar_pagina(-1),
        )
        self.anterior.pack(side="left")

        self.etiqueta_pagina = ttk.Label(pie, text="", style="Counter.TLabel")
        self.etiqueta_pagina.pack(side="left", padx=14)

        self.siguiente = ttk.Button(
            pie, text="Siguiente  ▶", style="Secondary.TButton",
            command=lambda: self._cambiar_pagina(1),
        )
        self.siguiente.pack(side="left")

        self.estado = ttk.Label(pie, text="", style="Status.TLabel")
        self.estado.pack(side="right")

        self.bind("<Escape>", lambda _event: self.destroy())

    # ------------------------------------------------------------- Datos
    def _buscar(self):
        self.busqueda = self.buscar_var.get().strip()
        self.pagina = 1
        self._cargar()

    def _limpiar_busqueda(self):
        self.buscar_var.set("")
        self._buscar()

    def _cambiar_pagina(self, delta):
        destino = self.pagina + delta
        if 1 <= destino <= self.total_paginas:
            self.pagina = destino
            self._cargar()

    @staticmethod
    def _extraer(respuesta):
        """Acepta una lista directa o una respuesta con metadatos."""
        if isinstance(respuesta, list):
            return respuesta, {}
        if not isinstance(respuesta, dict):
            return [], {}

        for clave in ("filas", "datos", "registros", "resultados", "historial"):
            valor = respuesta.get(clave)
            if isinstance(valor, list):
                meta = {
                    clave_m: valor_m for clave_m, valor_m in respuesta.items()
                    if clave_m != clave
                }
                return valor, meta

        for clave in ("datos", "data", "resultado"):
            valor = respuesta.get(clave)
            if isinstance(valor, dict):
                for interna in ("filas", "datos", "registros", "items"):
                    if isinstance(valor.get(interna), list):
                        return valor[interna], valor

        return [], respuesta

    def _fila_tabla(self, fila):
        return (
            str(_primero(fila, "usuario", "nombre_usuario", "nombre",
                         defecto="—")),
            str(_primero(fila, "accion", defecto="—")),
            str(_primero(fila, "sector", "entidad", "modulo", defecto="—")),
            str(_primero(fila, "registro", "id_registro", "registro_id",
                         defecto="—")),
            str(_primero(fila, "detalle", defecto="")),
            str(_primero(fila, "fecha", "fecha_accion", defecto="")),
        )

    def _cargar(self):
        try:
            respuesta = self.api.listar(
                pagina=self.pagina,
                busqueda=self.busqueda,
                por_pagina=10,
            )
        except Exception as error:
            messagebox.showerror(
                "Error al cargar el historial", str(error), parent=self
            )
            return

        filas, meta = self._extraer(respuesta)
        self.total_paginas = max(
            1, _entero(
                _primero(meta, "total_paginas", "paginas", "ultima_pagina",
                         defecto=1),
                1,
            )
        )
        self.pagina = min(max(self.pagina, 1), self.total_paginas)
        total = _entero(
            _primero(meta, "total", "total_registros", "cantidad",
                     defecto=len(filas)),
            len(filas),
        )

        for item in self.tabla.get_children():
            self.tabla.delete(item)
        for indice, fila in enumerate(filas):
            if not isinstance(fila, dict):
                continue
            self.tabla.insert(
                "", "end", values=self._fila_tabla(fila),
                tags=("par" if indice % 2 == 0 else "impar",),
            )

        self.etiqueta_pagina.configure(
            text=f"Página {self.pagina} de {self.total_paginas} "
                 f"— {total} acción(es)"
        )
        self.estado.configure(
            text=f"{len(filas)} acción(es) en esta página"
        )
        self.anterior.configure(
            state="normal" if self.pagina > 1 else "disabled"
        )
        self.siguiente.configure(
            state="normal" if self.pagina < self.total_paginas else "disabled"
        )
