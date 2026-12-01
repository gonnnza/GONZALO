import re
import tkinter as tk
import unicodedata
from datetime import datetime
from tkinter import messagebox, ttk

from utils import a_booleano
from views.theme import COLORS, center_window, font, setup_ttk


ANCHOS_POR_DEFECTO = {
    "ID": 55, "Nombre": 140, "Apellido": 140, "DNI": 95,
    "Telefono": 110, "Teléfono": 110, "Email": 185,
    "Direccion": 165, "Dirección": 165, "Precio": 105,
    "Total": 105, "Cantidad": 95, "Fecha": 145,
    "Habilitado": 95, "Estado": 140, "Rol / Estado": 160,
    "ID Usuario": 95, "ID Estado": 95, "ID Producto": 105,
    "ID Proveedor": 105,
}

TIPOS_POR_CLAVE = {
    "precio": "decimal",
    "total": "decimal",
    "cantidad": "entero",
    "id_usuario": "entero",
    "id_estado": "entero",
    "id_producto": "entero",
    "id_proveedor": "entero",
    "email": "email",
    "fecha": "fecha",
    "habilitado": "bool",
}

CAMPOS_OPCIONALES = {"telefono", "direccion"}
FORMATOS_FECHA = (
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%d",
    "%d/%m/%Y %H:%M",
    "%d/%m/%Y",
)


class BaseCrudView(tk.Toplevel):
    """Vista CRUD reutilizable con validaciones y estilos consistentes."""

    def __init__(self, parent, controller, title, fields, columns, save_args,
                 update_args, min_widths=None, record_keys=None,
                 subtitle=None):
        super().__init__(parent)
        self.controller = controller
        self.fields = self._normalizar_campos(fields)
        self.columns = tuple(columns)
        self.save_args = save_args
        self.update_args = update_args
        self.min_widths = min_widths or {}
        self.record_keys = list(record_keys) if record_keys else (
            ["id"] + [campo["key"] for campo in self.fields]
        )
        self.cajas = {}
        self._all_records = []
        self._filtrados = []
        self._pagina = 1
        self._por_pagina = 10
        self._estado_after = None
        self._opciones_por_campo = {}
        self._etiquetas_por_campo = {}

        self.title(title)
        self.configure(bg=COLORS["bg_soft"])
        self.minsize(980, 640)
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        setup_ttk(self)
        self._crear_interfaz(title, subtitle)
        center_window(self, 1180, 780)
        self.after(80, self._cargar_tabla_seguro)

    # ------------------------------------------------------------------ UI
    def _normalizar_campos(self, fields):
        normalizados = []
        for item in fields:
            key, label = item[0], item[1]
            opciones = dict(item[2]) if len(item) > 2 else {}
            normalizados.append({"key": key, "label": label, **opciones})
        return normalizados

    def _requerido(self, campo):
        if "required" in campo:
            return bool(campo["required"])
        if campo.get("tipo") == "bool":
            return False
        return campo["key"] not in CAMPOS_OPCIONALES

    def _tipo(self, campo):
        return campo.get("tipo") or TIPOS_POR_CLAVE.get(campo["key"], "texto")

    def _crear_interfaz(self, title, subtitle):
        root = ttk.Frame(self, style="App.TFrame", padding=(26, 16, 26, 12))
        root.pack(fill="both", expand=True)

        # Encabezado ---------------------------------------------------------
        header = ttk.Frame(root, style="App.TFrame")
        header.pack(fill="x")

        textos = ttk.Frame(header, style="App.TFrame")
        textos.pack(side="left", fill="x", expand=True)

        ttk.Label(textos, text=title, style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            textos,
            text=subtitle or (
                "Altas, bajas, modificaciones y búsqueda de registros."
            ),
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(3, 0))

        ttk.Button(
            header, text="✕  Cerrar", style="HeaderGhost.TButton",
            command=self.destroy,
        ).pack(side="right", anchor="n")

        ttk.Separator(root, orient="horizontal").pack(
            fill="x", pady=(12, 12)
        )

        # Formulario ---------------------------------------------------------
        tarjeta_form = tk.Frame(
            root, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        tarjeta_form.pack(fill="x", pady=(0, 12))

        contenido_form = tk.Frame(tarjeta_form, bg=COLORS["surface"])
        contenido_form.pack(fill="x", padx=18, pady=13)

        cabecera_form = tk.Frame(contenido_form, bg=COLORS["surface"])
        cabecera_form.pack(fill="x", pady=(0, 10))

        tk.Label(
            cabecera_form, text="Datos del registro",
            bg=COLORS["surface"], fg=COLORS["text"],
            font=font(11, "bold"),
        ).pack(side="left")

        tk.Label(
            cabecera_form, text="Los campos con * son obligatorios",
            bg=COLORS["surface"], fg=COLORS["muted"], font=font(8),
        ).pack(side="right")

        grid = tk.Frame(contenido_form, bg=COLORS["surface"])
        grid.pack(fill="x")
        columnas_form = 4 if len(self.fields) >= 7 else 3
        for col in range(columnas_form):
            grid.columnconfigure(col, weight=1, uniform="campos")

        for index, campo in enumerate(self.fields):
            fila, columna = divmod(index, columnas_form)
            celda = tk.Frame(grid, bg=COLORS["surface"])
            celda.grid(
                row=fila, column=columna, sticky="ew",
                padx=(0, 14) if columna < columnas_form - 1 else (0, 0),
                pady=(0, 9),
            )

            requerido = self._requerido(campo)
            etiqueta = campo["label"].upper()
            if requerido:
                etiqueta += "  *"

            tk.Label(
                celda, text=etiqueta, bg=COLORS["surface"],
                fg=COLORS["muted"], font=font(8, "bold"),
            ).pack(anchor="w")

            tipo = self._tipo(campo)
            if tipo == "bool":
                entrada = ttk.Combobox(
                    celda, values=("Sí", "No"), state="readonly"
                )
                entrada.set("Sí")
            elif campo.get("opciones") is not None:
                entrada = ttk.Combobox(celda, values=(), state="readonly")
                self._opciones_por_campo[campo["key"]] = {}
                self._etiquetas_por_campo[campo["key"]] = {}
            elif campo.get("secreto"):
                entrada = ttk.Entry(celda, show="•")
            else:
                entrada = ttk.Entry(celda)

            entrada.pack(fill="x", pady=(4, 0))
            if campo.get("default") not in (None, ""):
                entrada.insert(0, str(campo["default"]))
            self.cajas[campo["key"]] = entrada

            if campo.get("opciones") is not None:
                self._cargar_opciones_campo(campo, entrada)

        # Acciones -----------------------------------------------------------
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
            acciones, text="Eliminar", style="Danger.TButton",
            command=self.eliminar,
        ).pack(side="left", padx=7)

        ttk.Button(
            acciones, text="Limpiar", style="Secondary.TButton",
            command=self.limpiar,
        ).pack(side="left", padx=7)

        ttk.Button(
            acciones, text="Actualizar", style="Secondary.TButton",
            command=self._cargar_tabla_seguro,
        ).pack(side="left", padx=7)

        # Pie (se empaqueta antes de la tabla para que siempre tenga lugar) --
        pie = ttk.Frame(root, style="App.TFrame")
        pie.pack(side="bottom", fill="x", pady=(8, 0))

        self.estado = ttk.Label(pie, text="", style="Status.TLabel")
        self.estado.pack(side="left")

        ttk.Label(
            pie, text="Ctrl+S guardar  ·  Ctrl+F buscar  ·  Esc limpiar",
            style="Status.TLabel",
        ).pack(side="right")

        # Tabla --------------------------------------------------------------
        tarjeta_tabla = tk.Frame(
            root, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        tarjeta_tabla.pack(fill="both", expand=True)

        contenido_tabla = tk.Frame(tarjeta_tabla, bg=COLORS["surface"])
        contenido_tabla.pack(fill="both", expand=True, padx=14, pady=10)

        barra = tk.Frame(contenido_tabla, bg=COLORS["surface"])
        barra.pack(fill="x", pady=(0, 8))

        tk.Label(
            barra, text="Registros", bg=COLORS["surface"],
            fg=COLORS["text"], font=font(11, "bold"),
        ).pack(side="left", padx=(0, 18))

        tk.Label(
            barra, text="Buscar", bg=COLORS["surface"],
            fg=COLORS["muted"], font=font(9),
        ).pack(side="left", padx=(0, 6))

        self.buscar_var = tk.StringVar()
        self.buscar = ttk.Entry(
            barra, textvariable=self.buscar_var, width=34
        )
        self.buscar.pack(side="left", ipady=2)
        self.buscar.bind(
            "<KeyRelease>", lambda _: self._reiniciar_y_filtrar()
        )

        ttk.Button(
            barra, text="Limpiar búsqueda", style="Ghost.TButton",
            command=self._limpiar_busqueda,
        ).pack(side="left", padx=(6, 0))

        self.contador = ttk.Label(barra, text="0 registros", style="Counter.TLabel")
        self.contador.pack(side="right")

        # Filtros por fecha y estado (sólo si la entidad los tiene) ----------
        self._filtro_fecha_idx = (
            self.record_keys.index("fecha")
            if "fecha" in self.record_keys else None
        )
        self._filtro_estado_idx = (
            self.record_keys.index("habilitado")
            if "habilitado" in self.record_keys else None
        )
        self.desde_var = tk.StringVar()
        self.hasta_var = tk.StringVar()
        self.estado_var = tk.StringVar(value="Todos")
        if self._filtro_fecha_idx is not None or self._filtro_estado_idx is not None:
            filtros = tk.Frame(contenido_tabla, bg=COLORS["surface"])
            filtros.pack(fill="x", pady=(0, 6))
            if self._filtro_fecha_idx is not None:
                tk.Label(
                    filtros, text="Desde", bg=COLORS["surface"],
                    fg=COLORS["muted"], font=font(8, "bold"),
                ).pack(side="left", padx=(0, 5))
                entrada_desde = tk.Entry(
                    filtros, textvariable=self.desde_var, width=12
                )
                entrada_desde.pack(side="left")
                entrada_desde.bind(
                    "<KeyRelease>", lambda _: self._reiniciar_y_filtrar()
                )
                tk.Label(
                    filtros, text="Hasta", bg=COLORS["surface"],
                    fg=COLORS["muted"], font=font(8, "bold"),
                ).pack(side="left", padx=(10, 5))
                entrada_hasta = tk.Entry(
                    filtros, textvariable=self.hasta_var, width=12
                )
                entrada_hasta.pack(side="left")
                entrada_hasta.bind(
                    "<KeyRelease>", lambda _: self._reiniciar_y_filtrar()
                )
                tk.Label(
                    filtros, text="AAAA-MM-DD", bg=COLORS["surface"],
                    fg=COLORS["muted_soft"], font=font(7),
                ).pack(side="left", padx=(5, 0))
            if self._filtro_estado_idx is not None:
                tk.Label(
                    filtros, text="Estado", bg=COLORS["surface"],
                    fg=COLORS["muted"], font=font(8, "bold"),
                ).pack(side="left", padx=(14, 5))
                combo_estado = ttk.Combobox(
                    filtros, textvariable=self.estado_var, width=10,
                    values=("Todos", "Sí", "No"), state="readonly",
                )
                combo_estado.pack(side="left")
                combo_estado.bind(
                    "<<ComboboxSelected>>",
                    lambda _: self._reiniciar_y_filtrar(),
                )
            ttk.Button(
                filtros, text="Limpiar filtros", style="Ghost.TButton",
                command=self._limpiar_filtros,
            ).pack(side="right")

        contenedor = tk.Frame(contenido_tabla, bg=COLORS["surface"])
        contenedor.pack(fill="both", expand=True)

        self.tabla = ttk.Treeview(
            contenedor, columns=self.columns, show="headings",
            selectmode="browse", height=6,
        )

        for col in self.columns:
            ancho = self.min_widths.get(
                col, ANCHOS_POR_DEFECTO.get(col, 130)
            )
            anclaje = "w" if col in (
                "Nombre", "Apellido", "Email", "Direccion", "Dirección",
                "Estado", "Rol / Estado",
            ) else "center"
            self.tabla.heading(col, text=col, anchor=anclaje)
            self.tabla.column(
                col, width=ancho, minwidth=70, anchor=anclaje, stretch=True
            )

        self.tabla.tag_configure("par", background=COLORS["surface"])
        self.tabla.tag_configure("impar", background=COLORS["surface_alt"])

        scroll_y = ttk.Scrollbar(
            contenedor, orient="vertical", command=self.tabla.yview
        )
        scroll_x = ttk.Scrollbar(
            contenedor, orient="horizontal", command=self.tabla.xview
        )
        self._scroll_y = scroll_y
        self._scroll_x = scroll_x
        self.tabla.configure(
            yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set
        )

        self.tabla.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)

        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)
        self.tabla.bind(
            "<Configure>",
            lambda _: self.after_idle(self._ajustar_scrollbars),
            add="+",
        )

        # Paginación local (la API entrega el listado completo) -------------
        paginacion = tk.Frame(contenido_tabla, bg=COLORS["surface"])
        paginacion.pack(fill="x", pady=(8, 0))
        ttk.Button(
            paginacion, text="← Anterior", style="Ghost.TButton",
            command=lambda: self._cambiar_pagina(-1),
        ).pack(side="left")
        self.etiqueta_pagina = ttk.Label(
            paginacion, text="Página 1 de 1", style="Counter.TLabel"
        )
        self.etiqueta_pagina.pack(side="left", padx=12)
        ttk.Button(
            paginacion, text="Siguiente →", style="Ghost.TButton",
            command=lambda: self._cambiar_pagina(1),
        ).pack(side="left")

        self.bind("<Escape>", lambda _: self.limpiar())
        self.bind("<Control-f>", lambda _: self.buscar.focus_set())
        self.bind("<Control-s>", lambda _: self.guardar())

        for campo in self.fields:
            entrada = self.cajas[campo["key"]]
            entrada.bind("<Return>", lambda _: self.guardar())

    # ------------------------------------------------------------- Mensajes
    def _mensaje(self, texto, tipo="info"):
        colores = {
            "ok": COLORS["success"],
            "error": COLORS["danger"],
            "info": COLORS["muted"],
        }
        try:
            self.estado.configure(text=texto, foreground=colores.get(tipo, COLORS["muted"]))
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

    def _error_validacion(self, mensaje, key=None):
        self._mensaje(mensaje, "error")
        entrada = self.cajas.get(key)
        if entrada is not None:
            entrada.focus_set()
        messagebox.showwarning("Revisá los datos", mensaje, parent=self)

    # ------------------------------------------------------------- Datos
    def _cargar_opciones_campo(self, campo, entrada=None):
        """Completa un combobox de referencia (por ejemplo, Proveedor)."""
        key = campo["key"]
        entrada = entrada or self.cajas.get(key)
        if entrada is None:
            return

        try:
            pares = list(campo["opciones"]())
        except Exception:
            pares = []

        mapa = {}
        etiquetas = {}
        valores = []
        for etiqueta, valor in pares:
            texto = str(etiqueta)
            valores.append(texto)
            mapa[texto] = valor
            etiquetas[str(valor)] = texto

        self._opciones_por_campo[key] = mapa
        self._etiquetas_por_campo[key] = etiquetas
        entrada.configure(values=valores)

    def _lista(self, datos):
        return [datos[campo["key"]] for campo in self.fields]

    def _leer(self):
        return {
            campo["key"]: self.cajas[campo["key"]].get()
            for campo in self.fields
        }

    def _validar(self, es_modificacion):
        datos = {}

        for campo in self.fields:
            key = campo["key"]
            etiqueta = campo["label"]
            valor = (self.cajas[key].get() or "").strip()

            if campo.get("secreto"):
                if not valor:
                    if es_modificacion:
                        datos[key] = None
                        continue
                    return None, (
                        f"«{etiqueta}» es obligatoria para crear el registro."
                    ), key
                if len(valor) < 6:
                    return None, (
                        f"«{etiqueta}» debe tener al menos 6 caracteres."
                    ), key
                datos[key] = valor
                continue

            tipo = self._tipo(campo)

            if tipo == "bool":
                datos[key] = 1 if a_booleano(valor or "Sí") else 0
                continue

            if key in self._opciones_por_campo:
                mapeado = self._opciones_por_campo[key].get(valor)
                if mapeado is not None:
                    datos[key] = mapeado
                    continue
                if re.fullmatch(r"\d+", valor):
                    datos[key] = int(valor)
                    continue
                return None, f"Seleccioná una opción para «{etiqueta}».", key

            if not valor:
                if self._requerido(campo):
                    return None, f"«{etiqueta}» es obligatorio.", key
                datos[key] = ""
                continue

            if tipo == "entero":
                try:
                    numero = int(valor)
                except ValueError:
                    return None, (
                        f"«{etiqueta}» debe ser un número entero."
                    ), key
                if key == "cantidad" and numero < 0:
                    return None, (
                        "«Cantidad» no puede ser negativa."
                    ), key
                if key.startswith("id_") and numero <= 0:
                    return None, (
                        f"«{etiqueta}» debe ser mayor que cero."
                    ), key
                datos[key] = numero
                continue

            if tipo == "decimal":
                try:
                    texto = valor.replace(".", "").replace(",", ".") \
                        if "," in valor else valor
                    numero = float(texto)
                except ValueError:
                    return None, (
                        f"«{etiqueta}» debe ser un número válido."
                    ), key
                if numero < 0:
                    return None, (
                        f"«{etiqueta}» no puede ser negativo."
                    ), key
                datos[key] = numero
                continue

            if tipo == "email":
                if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", valor):
                    return None, (
                        "Ingresá un correo electrónico válido."
                    ), key
                datos[key] = valor.lower()
                continue

            if tipo == "fecha":
                fecha = None
                for formato in FORMATOS_FECHA:
                    try:
                        fecha = datetime.strptime(valor, formato)
                        break
                    except ValueError:
                        continue
                if fecha is None:
                    return None, (
                        "Ingresá la fecha como AAAA-MM-DD o DD/MM/AAAA."
                    ), key
                datos[key] = fecha.strftime(
                    "%Y-%m-%d %H:%M:%S" if " " in valor else "%Y-%m-%d"
                )
                continue

            if key == "telefono" and not re.fullmatch(
                r"[0-9+()\-\s]{6,20}", valor
            ):
                return None, (
                    "El teléfono solo puede tener números, espacios, "
                    "+ ( ) y guiones."
                ), key

            if key == "dni" and not re.fullmatch(r"[0-9.\s-]{6,15}", valor):
                return None, (
                    "El DNI solo puede tener números, puntos y guiones."
                ), key

            datos[key] = valor

        return datos, None, None

    # ------------------------------------------------------------- Tabla
    def _cargar_tabla_seguro(self, mensaje=None):
        try:
            self._all_records = list(self.controller.listar())
            self._pagina = 1
            for campo in self.fields:
                if campo.get("opciones") is not None:
                    self._cargar_opciones_campo(campo)
            self._filtrar_tabla()
            if mensaje:
                self._mensaje(mensaje, "ok")
        except Exception as error:
            self._all_records = []
            self._filtrar_tabla()
            self._mensaje("No se pudieron cargar los registros.", "error")
            messagebox.showerror(
                "Error al cargar", str(error), parent=self
            )

    def _normalizar_texto(self, texto):
        descompuesto = unicodedata.normalize("NFKD", str(texto))
        return "".join(
            caracter for caracter in descompuesto
            if not unicodedata.combining(caracter)
        ).lower()

    def _reiniciar_y_filtrar(self):
        self._pagina = 1
        self._filtrar_tabla()

    @staticmethod
    def _fecha_ordenable(valor):
        texto = str(valor or "").strip()[:10]
        partes = texto.split("/")
        if len(partes) == 3 and all(len(parte) == 2 for parte in partes):
            dia, mes, anio = partes
            if dia.isdigit() and mes.isdigit() and anio.isdigit():
                return f"{anio}-{mes}-{dia}"
        return texto

    def _limpiar_filtros(self):
        self.desde_var.set("")
        self.hasta_var.set("")
        self.estado_var.set("Todos")
        self._pagina = 1
        self._filtrar_tabla()

    def _filtrar_tabla(self):
        texto = self._normalizar_texto(self.buscar_var.get().strip())
        registros = self._all_records

        if self._filtro_fecha_idx is not None:
            desde = self.desde_var.get().strip()
            hasta = self.hasta_var.get().strip()
            if desde or hasta:
                seleccionados = []
                for registro in registros:
                    fecha = self._fecha_ordenable(
                        registro[self._filtro_fecha_idx]
                    )
                    if desde and fecha < desde:
                        continue
                    if hasta and fecha > hasta:
                        continue
                    seleccionados.append(registro)
                registros = seleccionados

        if (self._filtro_estado_idx is not None
                and self.estado_var.get() != "Todos"):
            deseado = a_booleano(self.estado_var.get())
            registros = [
                registro for registro in registros
                if a_booleano(registro[self._filtro_estado_idx]) == deseado
            ]

        if texto:
            registros = [
                registro for registro in registros
                if texto in self._normalizar_texto(
                    " ".join(str(valor) for valor in registro)
                )
            ]

        self._filtrados = list(registros)
        paginas = self._total_paginas()
        if self._pagina > paginas:
            self._pagina = paginas

        inicio = (self._pagina - 1) * self._por_pagina
        visibles = self._filtrados[inicio:inicio + self._por_pagina]

        for item in self.tabla.get_children():
            self.tabla.delete(item)

        for indice, registro in enumerate(visibles):
            self.tabla.insert(
                "", "end", values=registro,
                tags=("par" if indice % 2 == 0 else "impar",),
            )

        if texto:
            self.contador.config(
                text=f"{len(self._filtrados)} de {len(self._all_records)} registros"
            )
        else:
            self.contador.config(text=f"{len(self._all_records)} registros")

        self.etiqueta_pagina.config(
            text=f"Página {self._pagina} de {paginas}"
        )
        self.after_idle(self._ajustar_scrollbars)

    def _total_paginas(self):
        return max(
            1, (len(self._filtrados) + self._por_pagina - 1) // self._por_pagina
        )

    def _cambiar_pagina(self, variacion):
        destino = self._pagina + variacion
        if 1 <= destino <= self._total_paginas():
            self._pagina = destino
            self._filtrar_tabla()

    def _ajustar_scrollbars(self):
        """Muestra solo las barras que realmente hacen falta."""
        try:
            ancho_total = sum(
                int(self.tabla.column(col, "width")) for col in self.columns
            )
            if ancho_total <= self.tabla.winfo_width():
                self._scroll_x.grid_remove()
            else:
                self._scroll_x.grid()

            alto_total = len(self.tabla.get_children()) * 36
            if alto_total <= self.tabla.winfo_height():
                self._scroll_y.grid_remove()
            else:
                self._scroll_y.grid()
        except tk.TclError:
            pass

    def _limpiar_busqueda(self):
        self.buscar_var.set("")
        self._pagina = 1
        self._filtrar_tabla()

    def _seleccion_id(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            return None, None
        valores = self.tabla.item(seleccion[0], "values")
        return valores[0], valores

    def seleccionar(self, _event=None):
        record_id, valores = self._seleccion_id()
        if not valores:
            return

        fila = dict(zip(self.record_keys, valores))

        for campo in self.fields:
            entrada = self.cajas[campo["key"]]
            if campo.get("secreto"):
                entrada.delete(0, tk.END)
                continue

            valor = fila.get(campo["key"], "")
            self._poner_valor(entrada, campo, valor)

        self._mensaje(
            f"Registro #{record_id} seleccionado. Modificá los datos y "
            "presioná «Modificar».",
            "info",
        )

    def _poner_valor(self, entrada, campo, valor):
        if campo.get("tipo") == "bool":
            entrada.set("Sí" if a_booleano(valor) else "No")
            return
        etiquetas = self._etiquetas_por_campo.get(campo["key"])
        if etiquetas is not None:
            entrada.set(etiquetas.get(str(valor), str(valor)))
            return
        entrada.delete(0, tk.END)
        entrada.insert(0, "" if valor is None else str(valor))

    # ------------------------------------------------------------ Acciones
    def guardar(self):
        datos, error, key = self._validar(es_modificacion=False)
        if error:
            self._error_validacion(error, key)
            return

        try:
            self.controller.guardar(*self.save_args(self._lista(datos)))
        except Exception as excepcion:
            self._mensaje("No se pudo guardar el registro.", "error")
            messagebox.showerror(
                "No se pudo guardar", str(excepcion), parent=self
            )
            return

        self.limpiar()
        self._cargar_tabla_seguro("Registro guardado correctamente.")

    def modificar(self):
        record_id, _ = self._seleccion_id()
        if record_id is None:
            messagebox.showwarning(
                "Seleccioná un registro",
                "Seleccioná una fila de la tabla antes de modificar.",
                parent=self,
            )
            return

        datos, error, key = self._validar(es_modificacion=True)
        if error:
            self._error_validacion(error, key)
            return

        try:
            self.controller.modificar(
                record_id, *self.update_args(self._lista(datos))
            )
        except Exception as excepcion:
            self._mensaje("No se pudo modificar el registro.", "error")
            messagebox.showerror(
                "No se pudo modificar", str(excepcion), parent=self
            )
            return

        self.limpiar()
        self._cargar_tabla_seguro("Registro modificado correctamente.")

    def eliminar(self):
        record_id, valores = self._seleccion_id()
        if record_id is None:
            messagebox.showwarning(
                "Seleccioná un registro",
                "Seleccioná una fila de la tabla antes de eliminar.",
                parent=self,
            )
            return

        descripcion = valores[1] if len(valores) > 1 else f"ID {record_id}"
        if not messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Seguro que querés eliminar «{descripcion}»?\n\n"
            "Esta acción no se puede deshacer.",
            parent=self,
        ):
            return

        try:
            self.controller.eliminar(record_id)
        except Exception as excepcion:
            self._mensaje("No se pudo eliminar el registro.", "error")
            messagebox.showerror(
                "No se pudo eliminar", str(excepcion), parent=self
            )
            return

        self.limpiar()
        self._cargar_tabla_seguro("Registro eliminado correctamente.")

    def limpiar(self, solo_formulario=False):
        for campo in self.fields:
            entrada = self.cajas[campo["key"]]
            if isinstance(entrada, ttk.Combobox):
                if campo.get("tipo") == "bool":
                    entrada.set("Sí")
                else:
                    entrada.set("")
            else:
                entrada.delete(0, tk.END)
                if campo.get("default") not in (None, ""):
                    entrada.insert(0, str(campo["default"]))

        if not solo_formulario:
            for item in self.tabla.selection():
                self.tabla.selection_remove(item)

        if self.fields:
            self.cajas[self.fields[0]["key"]].focus_set()
