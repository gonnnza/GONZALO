import csv
import tkinter as tk
from collections import defaultdict
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from apis_call import VentasApi
from views.atajos import instalar_atajos
from views.theme import COLORS, center_window, font, setup_ttk


COLUMNAS_DETALLE = (
    "Producto", "Categoría", "Precio", "Cantidad", "Fecha", "Facturación",
)
CABECERA_CSV = COLUMNAS_DETALLE


def _primero(datos, *claves, defecto=None):
    if not isinstance(datos, dict):
        return defecto
    for clave in claves:
        valor = datos.get(clave)
        if valor is not None:
            return valor
    return defecto


def _numero(valor, defecto=0.0):
    try:
        return float(str(valor).replace(",", "."))
    except (TypeError, ValueError):
        return defecto


def _entero(valor):
    return int(_numero(valor))


def _dinero(valor):
    texto = f"{valor:,.2f}"
    return "$ " + texto.replace(",", "_").replace(".", ",").replace("_", ".")


class VentasView(tk.Toplevel):
    """Panel analítico de ventas con KPIs, filtros, gráficos y exportación."""

    def __init__(self, parent):
        super().__init__(parent)
        self.api = VentasApi()
        self._filas = []
        self.filas_filtradas = []
        self.kpis = {}
        self.figuras = []
        self.canvases = []

        self.title("Análisis de ventas")
        self.configure(bg=COLORS["bg_soft"])
        self.minsize(1080, 700)
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        setup_ttk(self)
        self._crear_interfaz()
        center_window(self, 1220, 810)
        self.after(80, self._cargar)

        instalar_atajos(
            self, volver=self.destroy, actualizar=self._cargar,
            limpiar=self.limpiar_filtros,
        )

    # ------------------------------------------------------------------ UI
    def _crear_interfaz(self):
        root = ttk.Frame(self, style="App.TFrame", padding=(22, 14, 22, 12))
        root.pack(fill="both", expand=True)

        cabecera = ttk.Frame(root, style="App.TFrame")
        cabecera.pack(fill="x")

        textos = ttk.Frame(cabecera, style="App.TFrame")
        textos.pack(side="left", fill="x", expand=True)
        ttk.Label(textos, text="Análisis de ventas", style="Title.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            textos,
            text="Indicadores, tendencias y detalle de las operaciones.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(3, 0))

        acciones = ttk.Frame(cabecera, style="App.TFrame")
        acciones.pack(side="right", anchor="n")
        ttk.Button(
            acciones, text="Exportar CSV", style="Success.TButton",
            command=self.exportar_csv,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            acciones, text="Volver al menú", style="Secondary.TButton",
            command=self.destroy,
        ).pack(side="left")

        ttk.Separator(root, orient="horizontal").pack(fill="x", pady=(12, 10))

        self._crear_kpis(root)
        self._crear_filtros(root)

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, pady=(10, 0))
        self._crear_analisis()
        self._crear_detalle()

        self.estado = ttk.Label(root, text="", style="Status.TLabel")
        self.estado.pack(fill="x", pady=(6, 0))

    def _crear_kpis(self, root):
        marco = ttk.Frame(root, style="App.TFrame")
        marco.pack(fill="x")
        for columna in range(4):
            marco.columnconfigure(columna, weight=1, uniform="kpis")

        titulos = (
            ("facturacion", "FACTURACIÓN TOTAL"),
            ("operaciones", "OPERACIONES"),
            ("unidades", "UNIDADES VENDIDAS"),
            ("ticket", "TICKET PROMEDIO"),
        )
        for indice, (clave, titulo) in enumerate(titulos):
            tarjeta = tk.Frame(
                marco, bg=COLORS["surface"],
                highlightbackground=COLORS["border"], highlightthickness=1,
            )
            tarjeta.grid(row=0, column=indice, sticky="ew", padx=(0, 8))
            interior = tk.Frame(tarjeta, bg=COLORS["surface"])
            interior.pack(fill="x", padx=14, pady=10)

            tk.Label(
                interior, text=titulo, bg=COLORS["surface"],
                fg=COLORS["muted"], font=font(8, "bold"),
            ).pack(anchor="w")
            valor = tk.Label(
                interior, text="—", bg=COLORS["surface"],
                fg=COLORS["primary"], font=font(17, "bold"), anchor="w",
            )
            valor.pack(anchor="w", pady=(4, 0))
            self.kpis[clave] = valor

    def _crear_filtros(self, root):
        marco = ttk.Frame(root, style="App.TFrame")
        marco.pack(fill="x", pady=(10, 0))

        ttk.Label(marco, text="Producto", style="Form.TLabel").grid(
            row=0, column=0, sticky="w", padx=(0, 6)
        )
        self.producto_var = tk.StringVar(value="Todos")
        self.producto = ttk.Combobox(
            marco, textvariable=self.producto_var, state="readonly", width=22
        )
        self.producto.grid(row=1, column=0, sticky="ew", padx=(0, 10))

        ttk.Label(marco, text="Categoría", style="Form.TLabel").grid(
            row=0, column=1, sticky="w", padx=(0, 6)
        )
        self.categoria_var = tk.StringVar(value="Todas")
        self.categoria = ttk.Combobox(
            marco, textvariable=self.categoria_var, state="readonly", width=22
        )
        self.categoria.grid(row=1, column=1, sticky="ew", padx=(0, 10))

        ttk.Label(marco, text="Desde (AAAA-MM-DD)", style="Form.TLabel").grid(
            row=0, column=2, sticky="w", padx=(0, 6)
        )
        self.desde_var = tk.StringVar()
        ttk.Entry(marco, textvariable=self.desde_var, width=16).grid(
            row=1, column=2, sticky="ew", padx=(0, 10)
        )

        ttk.Label(marco, text="Hasta (AAAA-MM-DD)", style="Form.TLabel").grid(
            row=0, column=3, sticky="w", padx=(0, 6)
        )
        self.hasta_var = tk.StringVar()
        ttk.Entry(marco, textvariable=self.hasta_var, width=16).grid(
            row=1, column=3, sticky="ew", padx=(0, 10)
        )

        botones = ttk.Frame(marco, style="App.TFrame")
        botones.grid(row=1, column=4, sticky="ew")
        ttk.Button(
            botones, text="Aplicar filtros", style="Primary.TButton",
            command=self.aplicar_filtros,
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            botones, text="Limpiar filtros", style="Secondary.TButton",
            command=self.limpiar_filtros,
        ).pack(side="left")

        for columna in range(4):
            marco.columnconfigure(columna, weight=1, uniform="filtros")

    def _tarjeta_grafico(self, padre, fila, columna, titulo):
        tarjeta = tk.Frame(
            padre, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        tarjeta.grid(row=fila, column=columna, sticky="nsew", padx=5, pady=5)

        tk.Label(
            tarjeta, text=titulo, bg=COLORS["surface"],
            fg=COLORS["text"], font=font(10, "bold"),
        ).pack(anchor="w", padx=10, pady=(8, 0))

        figura = Figure(figsize=(5.0, 2.6), dpi=100)
        figura.patch.set_facecolor(COLORS["surface"])
        lienzo = FigureCanvasTkAgg(figura, master=tarjeta)
        lienzo.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)

        self.figuras.append(figura)
        self.canvases.append(lienzo)

    def _crear_analisis(self):
        analisis = ttk.Frame(self.notebook, style="App.TFrame", padding=8)
        analisis.columnconfigure(0, weight=1)
        analisis.columnconfigure(1, weight=1)
        analisis.rowconfigure(0, weight=1)
        analisis.rowconfigure(1, weight=1)

        self._tarjeta_grafico(
            analisis, 0, 0, "Facturación por producto (top 8)"
        )
        self._tarjeta_grafico(
            analisis, 0, 1, "Evolución mensual"
        )
        self._tarjeta_grafico(
            analisis, 1, 0, "Facturación por categoría"
        )

        ranking = tk.Frame(
            analisis, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        ranking.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)

        tk.Label(
            ranking, text="Ranking top 5", bg=COLORS["surface"],
            fg=COLORS["text"], font=font(10, "bold"),
        ).pack(anchor="w", padx=10, pady=(8, 4))

        contenedor = tk.Frame(ranking, bg=COLORS["surface"])
        contenedor.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        self.ranking = ttk.Treeview(
            contenedor,
            columns=("Producto", "Facturación", "Unidades"),
            show="headings", height=6,
        )
        for columna, ancho in (
            ("Producto", 200), ("Facturación", 120), ("Unidades", 90),
        ):
            anclaje = "w" if columna == "Producto" else "center"
            self.ranking.heading(columna, text=columna, anchor=anclaje)
            self.ranking.column(
                columna, width=ancho, minwidth=70, anchor=anclaje
            )
        self.ranking.tag_configure("par", background=COLORS["surface"])
        self.ranking.tag_configure("impar", background=COLORS["surface_alt"])

        scroll = ttk.Scrollbar(
            contenedor, orient="vertical", command=self.ranking.yview
        )
        self.ranking.configure(yscrollcommand=scroll.set)
        self.ranking.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.notebook.add(analisis, text="Análisis")

    def _crear_detalle(self):
        detalle = ttk.Frame(self.notebook, style="App.TFrame", padding=8)
        contenedor = tk.Frame(detalle, bg=COLORS["surface"])
        contenedor.pack(fill="both", expand=True)

        self.detalle = ttk.Treeview(
            contenedor, columns=COLUMNAS_DETALLE, show="headings", height=14
        )
        anchos = (200, 130, 95, 95, 110, 120)
        for columna, ancho in zip(COLUMNAS_DETALLE, anchos):
            anclaje = "w" if columna in ("Producto", "Categoría") else "center"
            self.detalle.heading(columna, text=columna, anchor=anclaje)
            self.detalle.column(
                columna, width=ancho, minwidth=70, anchor=anclaje
            )
        self.detalle.tag_configure("par", background=COLORS["surface"])
        self.detalle.tag_configure("impar", background=COLORS["surface_alt"])

        scroll_y = ttk.Scrollbar(
            contenedor, orient="vertical", command=self.detalle.yview
        )
        scroll_x = ttk.Scrollbar(
            contenedor, orient="horizontal", command=self.detalle.xview
        )
        self.detalle.configure(
            yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set
        )
        self.detalle.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)

        self.notebook.add(detalle, text="Detalle")

    # ------------------------------------------------------------- Datos
    @staticmethod
    def _extraer(respuesta):
        if isinstance(respuesta, list):
            return respuesta
        if isinstance(respuesta, dict):
            for clave in ("filas", "datos", "ventas", "registros", "resultados"):
                valor = respuesta.get(clave)
                if isinstance(valor, list):
                    return valor
        return []

    def _normalizar(self, fila):
        producto = _primero(
            fila, "producto", "nombre_producto", defecto="Sin producto"
        )
        categoria = _primero(
            fila, "categoria", "categoría", defecto="Sin categoría"
        )
        precio = _numero(_primero(fila, "precio", "precio_unitario"))
        cantidad = _entero(_primero(fila, "cantidad", defecto=0))
        fecha = str(_primero(fila, "fecha", defecto=""))[:10]
        facturacion = _numero(
            _primero(fila, "facturacion", "facturación", "total")
        )
        if facturacion == 0 and precio and cantidad:
            facturacion = precio * cantidad
        return {
            "producto": str(producto),
            "categoria": str(categoria),
            "precio": precio,
            "cantidad": cantidad,
            "fecha": fecha,
            "facturacion": facturacion,
        }

    def _cargar(self):
        try:
            respuesta = self.api.listar()
        except Exception as error:
            messagebox.showerror(
                "Error al cargar las ventas", str(error), parent=self
            )
            self.estado.configure(
                text="No se pudieron cargar las ventas.", foreground=COLORS["danger"]
            )
            return

        self._filas = [
            self._normalizar(fila) for fila in self._extraer(respuesta)
            if isinstance(fila, dict)
        ]
        productos = ["Todos"] + sorted({
            fila["producto"] for fila in self._filas if fila["producto"]
        })
        categorias = ["Todas"] + sorted({
            fila["categoria"] for fila in self._filas if fila["categoria"]
        })
        self.producto.configure(values=productos)
        self.categoria.configure(values=categorias)
        self.aplicar_filtros()

    def aplicar_filtros(self):
        desde = (self.desde_var.get() or "").strip()
        hasta = (self.hasta_var.get() or "").strip()
        for etiqueta, valor in (("Desde", desde), ("Hasta", hasta)):
            if valor:
                try:
                    datetime.strptime(valor, "%Y-%m-%d")
                except ValueError:
                    messagebox.showwarning(
                        "Fechas inválidas",
                        f"«{etiqueta}» debe tener el formato AAAA-MM-DD.",
                        parent=self,
                    )
                    return

        producto = self.producto_var.get()
        categoria = self.categoria_var.get()
        self.filas_filtradas = [
            fila for fila in self._filas
            if (producto == "Todos" or fila["producto"] == producto)
            and (categoria == "Todas" or fila["categoria"] == categoria)
            and (not desde or fila["fecha"] >= desde)
            and (not hasta or fila["fecha"] <= hasta)
        ]
        self._actualizar()

    def limpiar_filtros(self):
        self.producto_var.set("Todos")
        self.categoria_var.set("Todas")
        self.desde_var.set("")
        self.hasta_var.set("")
        self.aplicar_filtros()

    def _actualizar(self):
        filas = self.filas_filtradas
        total = sum(fila["facturacion"] for fila in filas)
        operaciones = len(filas)
        unidades = sum(fila["cantidad"] for fila in filas)

        self.kpis["facturacion"].configure(text=_dinero(total))
        self.kpis["operaciones"].configure(text=str(operaciones))
        self.kpis["unidades"].configure(text=str(unidades))
        self.kpis["ticket"].configure(
            text=_dinero(total / operaciones) if operaciones else "—"
        )

        for item in self.detalle.get_children():
            self.detalle.delete(item)
        for indice, fila in enumerate(filas):
            self.detalle.insert(
                "", "end", values=(
                    fila["producto"], fila["categoria"],
                    _dinero(fila["precio"]), fila["cantidad"],
                    fila["fecha"], _dinero(fila["facturacion"]),
                ),
                tags=("par" if indice % 2 == 0 else "impar",),
            )

        for item in self.ranking.get_children():
            self.ranking.delete(item)
        por_producto = defaultdict(lambda: [0.0, 0])
        for fila in filas:
            registro = por_producto[fila["producto"]]
            registro[0] += fila["facturacion"]
            registro[1] += fila["cantidad"]
        mejores = sorted(
            por_producto.items(), key=lambda item: item[1][0], reverse=True
        )[:5]
        for indice, (producto, valores) in enumerate(mejores):
            self.ranking.insert(
                "", "end",
                values=(producto, _dinero(valores[0]), valores[1]),
                tags=("par" if indice % 2 == 0 else "impar",),
            )

        self._dibujar_graficos(por_producto, mejores)
        self.estado.configure(
            text=f"{operaciones} operación(es) · {unidades} unidad(es) · "
                 f"{_dinero(total)} en total",
            foreground=COLORS["muted"],
        )

    def _preparar_ejes(self, figura):
        figura.clear()
        figura.patch.set_facecolor(COLORS["surface"])
        ejes = figura.add_subplot(111)
        ejes.set_facecolor(COLORS["surface"])
        for espina in ("top", "right"):
            ejes.spines[espina].set_visible(False)
        for espina in ("left", "bottom"):
            ejes.spines[espina].set_color(COLORS["border"])
        ejes.tick_params(colors=COLORS["muted"], labelsize=8)
        ejes.title.set_color(COLORS["text"])
        return ejes

    def _sin_datos(self, ejes):
        ejes.text(
            0.5, 0.5, "Sin datos para el filtro seleccionado",
            ha="center", va="center", transform=ejes.transAxes,
            color=COLORS["muted"], fontsize=9,
        )
        ejes.set_xticks([])
        ejes.set_yticks([])

    def _dibujar_graficos(self, por_producto, mejores):
        # Barras: facturación por producto.
        ejes = self._preparar_ejes(self.figuras[0])
        if mejores:
            nombres = [producto[:18] for producto, _ in reversed(mejores[:8])]
            valores = [valores[0] for _, valores in reversed(mejores[:8])]
            barras = ejes.bar(nombres, valores, color=COLORS["primary"])
            ejes.bar_label(barras, fmt="%.0f", padding=2, fontsize=7)
            ejes.tick_params(axis="x", labelrotation=35)
            ejes.grid(axis="y", alpha=0.18)
        else:
            self._sin_datos(ejes)

        # Líneas: evolución mensual.
        ejes = self._preparar_ejes(self.figuras[1])
        por_mes = defaultdict(float)
        for fila in self.filas_filtradas:
            if fila["fecha"]:
                por_mes[fila["fecha"][:7]] += fila["facturacion"]
        meses = sorted(por_mes)
        if meses:
            valores = [por_mes[mes] for mes in meses]
            ejes.plot(
                meses, valores, marker="o", color=COLORS["success"],
                linewidth=2, markersize=4,
            )
            ejes.fill_between(meses, valores, alpha=0.12, color=COLORS["success"])
            ejes.tick_params(axis="x", labelrotation=35)
            ejes.grid(axis="y", alpha=0.18)
        else:
            self._sin_datos(ejes)

        # Torta: participación por categoría.
        ejes = self._preparar_ejes(self.figuras[2])
        por_categoria = defaultdict(float)
        for fila in self.filas_filtradas:
            por_categoria[fila["categoria"]] += fila["facturacion"]
        categorias = sorted(
            por_categoria.items(), key=lambda item: item[1], reverse=True
        )
        if categorias and sum(valor for _, valor in categorias) > 0:
            etiquetas = [nombre[:16] for nombre, _ in categorias[:6]]
            valores = [valor for _, valor in categorias[:6]]
            if len(categorias) > 6:
                etiquetas.append("Otros")
                valores.append(sum(valor for _, valor in categorias[6:]))
            ejes.pie(
                valores, labels=etiquetas, autopct="%1.1f%%", startangle=90,
                textprops={"fontsize": 8},
            )
            ejes.axis("equal")
        else:
            self._sin_datos(ejes)

        for figura, lienzo in zip(self.figuras, self.canvases):
            figura.tight_layout()
            lienzo.draw_idle()

    # ------------------------------------------------------------ Acciones
    def exportar_csv(self):
        if not self.filas_filtradas:
            messagebox.showwarning(
                "Sin datos",
                "No hay filas para exportar con los filtros actuales.",
                parent=self,
            )
            return

        ruta = filedialog.asksaveasfilename(
            parent=self,
            title="Exportar ventas a CSV",
            defaultextension=".csv",
            initialfile="ventas.csv",
            filetypes=(
                ("Archivo CSV", "*.csv"),
                ("Todos los archivos", "*.*"),
            ),
        )
        if not ruta:
            return

        try:
            with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
                escritor = csv.writer(archivo)
                escritor.writerow(CABECERA_CSV)
                for fila in self.filas_filtradas:
                    escritor.writerow((
                        fila["producto"],
                        fila["categoria"],
                        f"{fila['precio']:.2f}",
                        fila["cantidad"],
                        fila["fecha"],
                        f"{fila['facturacion']:.2f}",
                    ))
        except OSError as error:
            messagebox.showerror("No se pudo exportar", str(error), parent=self)
            return

        messagebox.showinfo(
            "Exportación completa",
            f"Se guardaron {len(self.filas_filtradas)} fila(s) en:\n{ruta}",
            parent=self,
        )
