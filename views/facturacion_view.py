"""Módulo de negocio de facturación: comprobantes con ítems y totales.

A diferencia del CRUD genérico, acá la factura se emite en un solo paso:
el servidor calcula precios, descuentos, stock y total.
"""

import re
import tkinter as tk
from datetime import date, datetime
from tkinter import messagebox, ttk

from apis_call import ClientesApi, FacturacionApi, ProductosApi, UsuariosApi
from controllers.base import filas, si_no, texto
from controllers.facturacion import FacturacionController
from views.atajos import instalar_atajos
from views.theme import COLORS, center_window, font, setup_ttk


ITEM_COLUMNS = ("Producto", "Cantidad", "Precio unit.", "Desc. %", "Subtotal")
FACTURA_COLUMNS = (
    "ID", "Número", "Fecha", "Cliente", "Vendedor", "Subtotal",
    "Descuento", "Total", "Habilitada",
)

ANCHOS_ITEMS = {
    "Producto": 340, "Cantidad": 90, "Precio unit.": 120,
    "Desc. %": 90, "Subtotal": 120,
}
ANCHOS_FACTURAS = {
    "ID": 55, "Número": 110, "Fecha": 120, "Cliente": 175,
    "Vendedor": 175, "Subtotal": 115, "Descuento": 100,
    "Total": 115, "Habilitada": 100,
}


class FacturacionView(tk.Toplevel):
    """Ventana para emitir, modificar y anular facturas."""

    def __init__(self, parent):
        super().__init__(parent)

        self.api = FacturacionApi()
        self.controller = FacturacionController(api=self.api)
        self._clientes_api = ClientesApi()
        self._vendedores_api = UsuariosApi()
        self._productos_api = ProductosApi()

        self.cajas = {}
        self._mapas = {"cliente": {}, "vendedor": {}, "producto": {}}
        self._etiquetas_por_id = {"cliente": {}, "vendedor": {}}
        self._productos_por_id = {}
        self._items = []
        self._facturas = {}
        self._id_actual = None
        self._estado_after = None
        self.reponer_var = tk.BooleanVar(value=False)

        self.title("Gestión de Facturación")
        self.configure(bg=COLORS["bg_soft"])
        self.minsize(1040, 700)
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        setup_ttk(self)
        self._crear_interfaz()
        center_window(self, 1180, 780)

        self.bind("<Control-s>", lambda _event: self.guardar())
        self.bind("<Escape>", lambda _event: self.limpiar())
        instalar_atajos(
            self, actualizar=self.actualizar, limpiar=self.limpiar
        )

        self.after(80, self._inicializar)

    # ------------------------------------------------------------------ UI
    def _tarjeta(self, padre):
        return tk.Frame(
            padre, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )

    def _crear_interfaz(self):
        root = ttk.Frame(self, style="App.TFrame", padding=(26, 16, 26, 12))
        root.pack(fill="both", expand=True)

        header = ttk.Frame(root, style="App.TFrame")
        header.pack(fill="x")
        textos = ttk.Frame(header, style="App.TFrame")
        textos.pack(side="left", fill="x", expand=True)
        ttk.Label(
            textos, text="Gestión de Facturación", style="Title.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            textos,
            text="Emití comprobantes con ítems, descuentos y totales "
                 "calculados por el servidor.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(3, 0))
        ttk.Button(
            header, text="✕  Cerrar", style="HeaderGhost.TButton",
            command=self.destroy,
        ).pack(side="right", anchor="n")

        ttk.Separator(root, orient="horizontal").pack(fill="x", pady=(12, 12))

        self._crear_formulario(root)
        self._crear_items(root)

        acciones = ttk.Frame(root, style="App.TFrame")
        acciones.pack(fill="x", pady=(0, 10))
        ttk.Button(
            acciones, text="Guardar", style="Success.TButton",
            command=self.guardar,
        ).pack(side="left", padx=(0, 7))
        ttk.Button(
            acciones, text="Modificar", style="Primary.TButton",
            command=self.modificar,
        ).pack(side="left", padx=7)
        ttk.Button(
            acciones, text="Anular", style="Danger.TButton",
            command=self.anular,
        ).pack(side="left", padx=7)
        ttk.Checkbutton(
            acciones, text="Reponer stock", variable=self.reponer_var,
        ).pack(side="left", padx=7)
        ttk.Button(
            acciones, text="Limpiar", style="Secondary.TButton",
            command=self.limpiar,
        ).pack(side="left", padx=7)
        ttk.Button(
            acciones, text="Volver al menú", style="Secondary.TButton",
            command=self.volver_al_menu,
        ).pack(side="left", padx=7)

        # Se empaqueta antes que la tabla para reservarle su espacio.
        pie = ttk.Frame(root, style="App.TFrame")
        pie.pack(side="bottom", fill="x", pady=(8, 0))
        self.estado = ttk.Label(pie, text="", style="Status.TLabel")
        self.estado.pack(side="left")
        ttk.Label(
            pie, text="Ctrl+S guardar  ·  Esc limpiar",
            style="Status.TLabel",
        ).pack(side="right")

        self._crear_listado(root)

    def _campo(self, padre, clave, etiqueta, fila, columna, combo=False,
               default="", colspan=1):
        celda = tk.Frame(padre, bg=COLORS["surface"])
        celda.grid(
            row=fila, column=columna, columnspan=colspan, sticky="ew",
            padx=(0, 14), pady=(0, 9),
        )
        tk.Label(
            celda, text=etiqueta, bg=COLORS["surface"],
            fg=COLORS["muted"], font=font(8, "bold"),
        ).pack(anchor="w")

        if combo:
            entrada = ttk.Combobox(celda, values=(), state="readonly")
        else:
            entrada = ttk.Entry(celda)
        entrada.pack(fill="x", pady=(4, 0))
        if default:
            entrada.insert(0, str(default))
        self.cajas[clave] = entrada
        return entrada

    def _crear_formulario(self, root):
        tarjeta = self._tarjeta(root)
        tarjeta.pack(fill="x", pady=(0, 10))
        contenido = tk.Frame(tarjeta, bg=COLORS["surface"])
        contenido.pack(fill="x", padx=18, pady=12)

        cabecera = tk.Frame(contenido, bg=COLORS["surface"])
        cabecera.pack(fill="x", pady=(0, 10))
        tk.Label(
            cabecera, text="Datos del comprobante", bg=COLORS["surface"],
            fg=COLORS["text"], font=font(11, "bold"),
        ).pack(side="left")
        tk.Label(
            cabecera, text="* obligatorios", bg=COLORS["surface"],
            fg=COLORS["muted"], font=font(8),
        ).pack(side="right", padx=(0, 10))
        ttk.Button(
            cabecera, text="↻ Actualizar opciones", style="Secondary.TButton",
            command=self.actualizar_opciones,
        ).pack(side="right")

        grid = tk.Frame(contenido, bg=COLORS["surface"])
        grid.pack(fill="x")
        for columna in range(3):
            grid.columnconfigure(columna, weight=1, uniform="campos")

        self._campo(grid, "fecha", "FECHA *", 0, 0,
                    default=date.today().isoformat())
        self._campo(grid, "cliente", "CLIENTE *", 0, 1, combo=True)
        self._campo(grid, "vendedor", "VENDEDOR *", 0, 2, combo=True)
        self._campo(grid, "descuento", "DESCUENTO DE FACTURA %", 1, 0,
                    default="0")
        self._campo(grid, "observacion", "OBSERVACIÓN", 1, 1, colspan=2)

    def _crear_items(self, root):
        tarjeta = self._tarjeta(root)
        tarjeta.pack(fill="x", pady=(0, 10))
        contenido = tk.Frame(tarjeta, bg=COLORS["surface"])
        contenido.pack(fill="x", padx=18, pady=12)

        cabecera = tk.Frame(contenido, bg=COLORS["surface"])
        cabecera.pack(fill="x", pady=(0, 10))
        tk.Label(
            cabecera, text="Ítems del comprobante", bg=COLORS["surface"],
            fg=COLORS["text"], font=font(11, "bold"),
        ).pack(side="left")
        tk.Label(
            cabecera, text="Los precios y el total definitivos los calcula "
                           "el servidor.",
            bg=COLORS["surface"], fg=COLORS["muted"], font=font(8),
        ).pack(side="left", padx=(12, 0))
        self.total_estimado = tk.Label(
            cabecera, text="Total estimado: $0.00", bg=COLORS["surface"],
            fg=COLORS["primary"], font=font(11, "bold"),
        )
        self.total_estimado.pack(side="right")

        selector = tk.Frame(contenido, bg=COLORS["surface"])
        selector.pack(fill="x", pady=(0, 8))
        for columna in range(4):
            selector.columnconfigure(columna, weight=1, uniform="select")

        self._campo(selector, "producto", "PRODUCTO", 0, 0, combo=True)
        self._campo(selector, "cantidad", "CANTIDAD", 0, 1, default="1")
        self._campo(selector, "desc_item", "DESC. ÍTEM %", 0, 2, default="0")

        botones = tk.Frame(selector, bg=COLORS["surface"])
        botones.grid(row=0, column=3, sticky="se", pady=(0, 9))
        ttk.Button(
            botones, text="Agregar ítem", style="Success.TButton",
            command=self.agregar_item,
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            botones, text="Quitar ítem", style="Secondary.TButton",
            command=self.quitar_item,
        ).pack(side="left")

        contenedor = tk.Frame(contenido, bg=COLORS["surface"])
        contenedor.pack(fill="x")
        self.items_tabla = ttk.Treeview(
            contenedor, columns=ITEM_COLUMNS, show="headings",
            selectmode="browse", height=4,
        )
        self._configurar_columnas(
            self.items_tabla, ITEM_COLUMNS, ANCHOS_ITEMS
        )
        scroll = ttk.Scrollbar(
            contenedor, orient="vertical", command=self.items_tabla.yview
        )
        self.items_tabla.configure(yscrollcommand=scroll.set)
        self.items_tabla.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        contenedor.columnconfigure(0, weight=1)
        contenedor.rowconfigure(0, weight=1)

    def _crear_listado(self, root):
        tarjeta = self._tarjeta(root)
        tarjeta.pack(fill="both", expand=True)
        contenido = tk.Frame(tarjeta, bg=COLORS["surface"])
        contenido.pack(fill="both", expand=True, padx=14, pady=10)

        barra = tk.Frame(contenido, bg=COLORS["surface"])
        barra.pack(fill="x", pady=(0, 8))
        tk.Label(
            barra, text="Comprobantes", bg=COLORS["surface"],
            fg=COLORS["text"], font=font(11, "bold"),
        ).pack(side="left", padx=(0, 14))
        ttk.Button(
            barra, text="Actualizar", style="Secondary.TButton",
            command=self.actualizar,
        ).pack(side="left")
        self.contador = ttk.Label(
            barra, text="0 facturas", style="Counter.TLabel"
        )
        self.contador.pack(side="right")

        contenedor = tk.Frame(contenido, bg=COLORS["surface"])
        contenedor.pack(fill="both", expand=True)
        self.tabla = ttk.Treeview(
            contenedor, columns=FACTURA_COLUMNS, show="headings",
            selectmode="browse", height=8,
        )
        self._configurar_columnas(
            self.tabla, FACTURA_COLUMNS, ANCHOS_FACTURAS
        )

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

        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)

    def _configurar_columnas(self, tabla, columnas, anchos):
        tabla.tag_configure("par", background=COLORS["surface"])
        tabla.tag_configure("impar", background=COLORS["surface_alt"])
        for columna in columnas:
            ancho = anchos.get(columna, 120)
            tabla.heading(columna, text=columna, anchor="center")
            tabla.column(
                columna, width=ancho, minwidth=70, anchor="center",
                stretch=True,
            )

    # ------------------------------------------------------------- Mensajes
    def _mensaje(self, texto_mensaje, tipo="info"):
        colores = {
            "ok": COLORS["success"],
            "error": COLORS["danger"],
            "info": COLORS["muted"],
        }
        try:
            self.estado.configure(
                text=texto_mensaje,
                foreground=colores.get(tipo, COLORS["muted"]),
            )
        except tk.TclError:
            return

        if self._estado_after is not None:
            try:
                self.after_cancel(self._estado_after)
            except tk.TclError:
                pass
            self._estado_after = None
        if tipo == "ok":
            self._estado_after = self.after(
                6000, lambda: self.estado.configure(text="")
            )

    def _error_validacion(self, mensaje, clave=None):
        self._mensaje(mensaje, "error")
        entrada = self.cajas.get(clave)
        if entrada is not None:
            entrada.focus_set()
        messagebox.showwarning("Revisá los datos", mensaje, parent=self)

    # --------------------------------------------------------------- Datos
    @staticmethod
    def _campo_fila(fila, clave, indice=None):
        """Lee un campo de un dict de la API (o de una fila tipo tupla)."""
        if isinstance(fila, dict):
            return fila.get(clave)
        if isinstance(fila, (list, tuple)) and indice is not None:
            if len(fila) > indice:
                return fila[indice]
        return None

    @staticmethod
    def _id_valor(valor):
        if valor is None or valor == "":
            return None
        try:
            return int(valor)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _numero(valor, defecto=0.0):
        if valor is None or valor == "":
            return defecto
        try:
            return float(valor)
        except (TypeError, ValueError):
            return defecto

    @staticmethod
    def _decimal(valor):
        """Parsea un número escrito por el usuario; ``None`` si es inválido."""
        texto_valor = str(valor).strip().replace(",", ".")
        if not texto_valor:
            return None
        try:
            return float(texto_valor)
        except ValueError:
            return None

    @staticmethod
    def _entero(valor):
        texto_valor = str(valor).strip() if valor is not None else ""
        if not re.fullmatch(r"[+-]?\d+", texto_valor):
            return None
        return int(texto_valor)

    @staticmethod
    def _formato_importe(valor):
        if valor is None or valor == "":
            return "—"
        return f"${FacturacionView._numero(valor):.2f}"

    @staticmethod
    def _formato_porcentaje(valor):
        if valor is None or valor == "":
            return "0%"
        return f"{FacturacionView._numero(valor):.2f}%"

    def _listar(self, api, *metodos):
        """Prueba los alias conocidos y devuelve siempre una lista."""
        for nombre in metodos:
            funcion = getattr(api, nombre, None)
            if not callable(funcion):
                continue
            try:
                datos = funcion()
            except Exception:
                continue
            if isinstance(datos, list):
                return datos
        return []

    def _etiqueta_persona(self, fila):
        identificador = self._id_valor(self._campo_fila(fila, "id", 0))
        nombre = texto(self._campo_fila(fila, "nombre", 1)).strip()
        apellido = texto(self._campo_fila(fila, "apellido", 2)).strip()
        completo = f"{nombre} {apellido}".strip() or "Sin nombre"
        return f"{identificador} · {completo}"

    def _id_de(self, clave):
        valor = (self.cajas[clave].get() or "").strip()
        if valor in self._mapas[clave]:
            return self._mapas[clave][valor]
        return self._id_valor(valor)

    def _set_combo(self, clave, etiqueta=""):
        entrada = self.cajas[clave]
        valores = list(self._mapas[clave])
        entrada.configure(values=valores)
        entrada.set(etiqueta if etiqueta in valores else "")

    def _inicializar(self):
        self.actualizar_opciones(mensaje=False)
        self.actualizar(mensaje=False)

    def actualizar_opciones(self, mensaje=True):
        """Recarga clientes, vendedores y productos de los combobox."""
        clientes = self._listar(
            self._clientes_api, "get_clientes", "listar"
        )
        vendedores = self._listar(
            self._vendedores_api, "get_usuarios", "listar"
        )
        productos = self._listar(
            self._productos_api, "get_productos", "listar"
        )

        seleccionados = {
            clave: self._id_de(clave)
            for clave in ("cliente", "vendedor", "producto")
        }

        self._mapas["cliente"] = {}
        self._etiquetas_por_id["cliente"] = {}
        for fila in clientes:
            identificador = self._id_valor(self._campo_fila(fila, "id", 0))
            if identificador is None:
                continue
            etiqueta = self._etiqueta_persona(fila)
            self._mapas["cliente"][etiqueta] = identificador
            self._etiquetas_por_id["cliente"][str(identificador)] = etiqueta

        self._mapas["vendedor"] = {}
        self._etiquetas_por_id["vendedor"] = {}
        for fila in vendedores:
            identificador = self._id_valor(self._campo_fila(fila, "id", 0))
            if identificador is None:
                continue
            etiqueta = self._etiqueta_persona(fila)
            self._mapas["vendedor"][etiqueta] = identificador
            self._etiquetas_por_id["vendedor"][str(identificador)] = etiqueta

        self._mapas["producto"] = {}
        self._productos_por_id = {}
        for fila in productos:
            identificador = self._id_valor(self._campo_fila(fila, "id", 0))
            if identificador is None:
                continue
            nombre = texto(self._campo_fila(fila, "nombre", 1)).strip()
            nombre = nombre or f"Producto {identificador}"
            precio = self._numero(self._campo_fila(fila, "precio", 2))
            etiqueta = f"{identificador} · {nombre}  ${precio:.2f}"
            self._mapas["producto"][etiqueta] = identificador
            self._productos_por_id[identificador] = {
                "etiqueta": etiqueta, "nombre": nombre, "precio": precio,
            }

        for clave in ("cliente", "vendedor"):
            self._set_combo(
                clave,
                self._etiquetas_por_id[clave].get(
                    str(seleccionados[clave]), ""
                ),
            )
        self._set_combo(
            "producto",
            self._productos_por_id.get(seleccionados["producto"], {})
            .get("etiqueta", ""),
        )

        if not (clientes or vendedores or productos):
            self._mensaje(
                "No se pudieron cargar las opciones. Revisá la conexión.",
                "error",
            )
        elif mensaje:
            self._mensaje("Opciones actualizadas.", "ok")

    # ---------------------------------------------------------------- Ítems
    def _poblar_items(self):
        for item in self.items_tabla.get_children():
            self.items_tabla.delete(item)
        for indice, item in enumerate(self._items):
            self.items_tabla.insert(
                "", "end", iid=str(indice),
                values=(
                    item["producto"],
                    item["cantidad"],
                    f"{item['precio']:.2f}",
                    f"{item['descuento']:.2f}%",
                    f"{item['subtotal']:.2f}",
                ),
                tags=("par" if indice % 2 == 0 else "impar",),
            )
        self._recalcular()

    def _recalcular(self):
        subtotal = round(
            sum(item["subtotal"] for item in self._items), 2
        )
        descuento = self._decimal(self.cajas["descuento"].get())
        descuento = 0.0 if descuento is None else min(max(descuento, 0), 100)
        total = round(subtotal * (1 - descuento / 100), 2)
        self.total_estimado.configure(text=f"Total estimado: ${total:.2f}")
        return subtotal, descuento, total

    def agregar_item(self):
        identificador = self._id_de("producto")
        if identificador is None:
            self._error_validacion(
                "Seleccioná un producto para agregar el ítem.", "producto"
            )
            return

        cantidad = self._entero(self.cajas["cantidad"].get())
        if cantidad is None or cantidad < 1:
            self._error_validacion(
                "La cantidad debe ser un número entero mayor o igual a 1.",
                "cantidad",
            )
            return

        descuento = self._decimal(self.cajas["desc_item"].get())
        if descuento is None or not 0 <= descuento <= 100:
            self._error_validacion(
                "El descuento del ítem debe estar entre 0 y 100.",
                "desc_item",
            )
            return

        producto = self._productos_por_id.get(identificador, {})
        precio = self._numero(producto.get("precio"), 0.0)
        subtotal = round(precio * cantidad * (1 - descuento / 100), 2)
        self._items.append({
            "id_producto": identificador,
            "producto": producto.get("etiqueta")
            or self.cajas["producto"].get(),
            "cantidad": cantidad,
            "precio": precio,
            "descuento": descuento,
            "subtotal": subtotal,
        })
        self._poblar_items()
        self._mensaje("Ítem agregado al comprobante.", "ok")

    def quitar_item(self):
        seleccion = self.items_tabla.selection()
        if not seleccion:
            messagebox.showwarning(
                "Seleccioná un ítem",
                "Seleccioná un renglón de la tabla antes de quitarlo.",
                parent=self,
            )
            return
        indice = self._entero(seleccion[0])
        if indice is not None and 0 <= indice < len(self._items):
            del self._items[indice]
        self._poblar_items()
        self._mensaje("Ítem quitado del comprobante.", "info")

    # ------------------------------------------------------------ Listado
    def actualizar(self, mensaje=False):
        """Recarga el listado de facturas desde la API."""
        try:
            registros = filas(self.api.listar())
        except Exception as error:
            self._facturas = {}
            self._poblar_tabla([])
            self._mensaje("No se pudieron cargar las facturas.", "error")
            messagebox.showerror("Error al cargar", str(error), parent=self)
            return

        self._facturas = {}
        valores = []
        for fila in registros:
            if not isinstance(fila, dict):
                continue
            identificador = self._campo_fila(fila, "id", 0)
            if identificador is None:
                continue
            self._facturas[str(identificador)] = fila

            id_cliente = self._campo_fila(fila, "id_cliente")
            id_vendedor = (
                self._campo_fila(fila, "id_vendedor")
                or self._campo_fila(fila, "id_usuario")
            )
            cliente = self._etiquetas_por_id["cliente"].get(
                str(id_cliente), texto(id_cliente) or "—"
            )
            vendedor = self._etiquetas_por_id["vendedor"].get(
                str(id_vendedor), texto(id_vendedor) or "—"
            )
            valores.append((
                identificador,
                texto(fila.get("numero")) or "—",
                texto(fila.get("fecha")),
                cliente,
                vendedor,
                self._formato_importe(fila.get("subtotal")),
                self._formato_porcentaje(fila.get("descuento")),
                self._formato_importe(fila.get("total")),
                si_no(fila.get("habilitado")),
            ))

        self._poblar_tabla(valores)
        if mensaje:
            self._mensaje(f"Se cargaron {len(valores)} facturas.", "ok")

    def _poblar_tabla(self, valores):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        for indice, registro in enumerate(valores):
            self.tabla.insert(
                "", "end", iid=str(registro[0]), values=registro,
                tags=("par" if indice % 2 == 0 else "impar",),
            )
        self.contador.config(text=f"{len(valores)} facturas")

    def seleccionar(self, _event=None):
        """Carga el formulario y los ítems de la factura seleccionada."""
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        identificador = seleccion[0]

        try:
            datos = filas(self.api.listar(id=identificador))
            fila = datos[0] if datos else self._facturas.get(identificador, {})
            detalles = filas(self.api.detalles(identificador))
        except Exception as error:
            self._mensaje(
                "No se pudo cargar la factura seleccionada.", "error"
            )
            messagebox.showerror("Error al cargar", str(error), parent=self)
            return

        if not isinstance(fila, dict):
            fila = {}

        self._id_actual = self._id_valor(
            self._campo_fila(fila, "id", 0)
        ) or self._id_valor(identificador)

        self._poner_entry("fecha", texto(fila.get("fecha")))
        self._set_combo(
            "cliente",
            self._etiquetas_por_id["cliente"].get(
                str(fila.get("id_cliente")), ""
            ),
        )
        self._set_combo(
            "vendedor",
            self._etiquetas_por_id["vendedor"].get(
                str(fila.get("id_vendedor") or fila.get("id_usuario")), ""
            ),
        )
        self._poner_entry(
            "descuento", texto(fila.get("descuento")) or "0"
        )
        self._poner_entry("observacion", texto(fila.get("observacion")))

        self._items = []
        for detalle in detalles:
            if not isinstance(detalle, dict):
                continue
            id_producto = self._id_valor(
                self._campo_fila(detalle, "id_producto", 1)
            )
            cantidad = self._entero(
                self._campo_fila(detalle, "cantidad", 2)
            ) or 1
            descuento = self._numero(
                self._campo_fila(detalle, "descuento", 4)
            )
            producto = self._productos_por_id.get(id_producto, {})
            precio = self._numero(
                self._campo_fila(detalle, "precio_unitario", 3)
            ) or self._numero(producto.get("precio"), 0.0)
            valor_subtotal = self._campo_fila(detalle, "subtotal", 5)
            subtotal = (
                self._numero(valor_subtotal)
                if valor_subtotal not in (None, "")
                else round(precio * cantidad * (1 - descuento / 100), 2)
            )
            self._items.append({
                "id_producto": id_producto,
                "producto": producto.get("etiqueta")
                or f"{id_producto} · Producto {id_producto}",
                "cantidad": cantidad,
                "precio": precio,
                "descuento": descuento,
                "subtotal": subtotal,
            })

        self._poblar_items()
        self._mensaje(
            f"Factura #{identificador} cargada. Ya podés modificarla o "
            "anularla.",
            "info",
        )

    def _poner_entry(self, clave, valor):
        entrada = self.cajas[clave]
        entrada.delete(0, tk.END)
        entrada.insert(0, "" if valor is None else str(valor))

    # ------------------------------------------------------------ Acciones
    def _validar(self):
        fecha = (self.cajas["fecha"].get() or "").strip()
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
            return None, (
                "Ingresá la fecha como AAAA-MM-DD (por ejemplo, 2026-11-30)."
            ), "fecha"
        try:
            datetime.strptime(fecha, "%Y-%m-%d")
        except ValueError:
            return None, "La fecha ingresada no es válida.", "fecha"

        id_cliente = self._id_de("cliente")
        if id_cliente is None:
            return None, "Seleccioná un cliente.", "cliente"

        id_vendedor = self._id_de("vendedor")
        if id_vendedor is None:
            return None, "Seleccioná un vendedor.", "vendedor"

        descuento = self._decimal(self.cajas["descuento"].get())
        if descuento is None or not 0 <= descuento <= 100:
            return None, (
                "El descuento de la factura debe estar entre 0 y 100."
            ), "descuento"

        if not self._items:
            return None, (
                "Agregá al menos un ítem al comprobante."
            ), "producto"

        items = []
        for item in self._items:
            cantidad = self._entero(item["cantidad"])
            if cantidad is None or cantidad < 1:
                return None, (
                    "La cantidad de cada ítem debe ser un entero >= 1."
                ), "cantidad"
            descuento_item = self._decimal(item["descuento"])
            if descuento_item is None or not 0 <= descuento_item <= 100:
                return None, (
                    "El descuento de cada ítem debe estar entre 0 y 100."
                ), "desc_item"
            if self._id_valor(item["id_producto"]) is None:
                return None, "Hay un ítem sin producto válido.", "producto"
            items.append({
                "id_producto": self._id_valor(item["id_producto"]),
                "cantidad": cantidad,
                "descuento": descuento_item,
            })

        return {
            "fecha": fecha,
            "id_cliente": id_cliente,
            "id_vendedor": id_vendedor,
            "descuento": descuento,
            "observacion": (self.cajas["observacion"].get() or "").strip(),
            "items": items,
        }, None, None

    def _payload(self, accion, datos):
        payload = {"accion": accion, **datos}
        if self._id_actual is not None:
            payload["id"] = self._id_valor(self._id_actual)
        return payload

    def _confirmacion(self, respuesta, por_defecto):
        if not isinstance(respuesta, dict):
            return por_defecto
        partes = [texto(respuesta.get("mensaje")) or por_defecto]
        numero = texto(respuesta.get("numero"))
        if numero:
            partes.append(f"N° {numero}")
        total = respuesta.get("total")
        if total not in (None, ""):
            partes.append(f"Total {self._formato_importe(total)}")
        return " · ".join(partes)

    def _id_seleccionado(self):
        if self._id_actual is None:
            messagebox.showwarning(
                "Seleccioná una factura",
                "Seleccioná una fila de la tabla antes de continuar.",
                parent=self,
            )
            return None
        return self._id_actual

    def _habilitada_actual(self):
        fila = self._facturas.get(str(self._id_actual))
        if fila is None:
            return True
        return si_no(fila.get("habilitado")) == "Sí"

    def _advertir_anulada(self):
        messagebox.showwarning(
            "Factura anulada",
            "Esta factura está anulada (habilitada = No). "
            "No se puede modificar ni anular nuevamente.",
            parent=self,
        )

    def guardar(self):
        datos, error, clave = self._validar()
        if error:
            self._error_validacion(error, clave)
            return
        try:
            respuesta = self.controller.emitir(
                self._payload("crear", datos)
            )
        except Exception as error:
            self._mensaje("No se pudo emitir la factura.", "error")
            messagebox.showerror(
                "No se pudo guardar", str(error), parent=self
            )
            return

        self._mensaje(
            self._confirmacion(respuesta, "Factura emitida correctamente."),
            "ok",
        )
        self.limpiar()
        self.actualizar()

    def modificar(self):
        if self._id_seleccionado() is None:
            return
        if not self._habilitada_actual():
            self._advertir_anulada()
            return

        datos, error, clave = self._validar()
        if error:
            self._error_validacion(error, clave)
            return
        try:
            respuesta = self.controller.emitir(
                self._payload("modificar", datos)
            )
        except Exception as error:
            self._mensaje("No se pudo modificar la factura.", "error")
            messagebox.showerror(
                "No se pudo modificar", str(error), parent=self
            )
            return

        self._mensaje(
            self._confirmacion(respuesta, "Factura modificada correctamente."),
            "ok",
        )
        self.limpiar()
        self.actualizar()

    def anular(self):
        identificador = self._id_seleccionado()
        if identificador is None:
            return
        if not self._habilitada_actual():
            self._advertir_anulada()
            return

        if not messagebox.askyesno(
            "Confirmar anulación",
            f"¿Seguro que querés anular la factura #{identificador}?\n\n"
            "La operación quedará registrada como anulada.",
            parent=self,
        ):
            return

        try:
            respuesta = self.controller.emitir({
                "accion": "anular",
                "id": self._id_valor(identificador),
                "reponer_stock": 1 if self.reponer_var.get() else 0,
            })
        except Exception as error:
            self._mensaje("No se pudo anular la factura.", "error")
            messagebox.showerror(
                "No se pudo anular", str(error), parent=self
            )
            return

        self._mensaje(
            self._confirmacion(respuesta, "Factura anulada correctamente."),
            "ok",
        )
        self.limpiar()
        self.actualizar()

    def limpiar(self):
        valores_por_defecto = {
            "fecha": date.today().isoformat(),
            "descuento": "0",
            "cantidad": "1",
            "desc_item": "0",
            "observacion": "",
        }
        for clave, entrada in self.cajas.items():
            if isinstance(entrada, ttk.Combobox):
                entrada.set("")
            else:
                entrada.delete(0, tk.END)
                entrada.insert(0, valores_por_defecto.get(clave, ""))

        self._items = []
        self._id_actual = None
        for item in self.tabla.selection():
            self.tabla.selection_remove(item)
        for item in self.items_tabla.selection():
            self.items_tabla.selection_remove(item)
        self._poblar_items()

    def volver_al_menu(self):
        self.destroy()
