"""Paleta, estilos y pequeños helpers visuales compartidos por las vistas."""

import json
import tkinter as tk
from pathlib import Path
from tkinter import ttk


COLORS = {
    "bg": "#0f172a",
    "bg_soft": "#f1f5f9",
    "surface": "#ffffff",
    "surface_alt": "#f8fafc",
    "sidebar": "#0f172a",
    "sidebar_soft": "#1e293b",
    "sidebar_hover": "#273449",
    "text": "#0f172a",
    "muted": "#64748b",
    "muted_soft": "#94a3b8",
    "border": "#e2e8f0",
    "border_strong": "#cbd5e1",
    "primary": "#4f46e5",
    "primary_hover": "#4338ca",
    "primary_soft": "#eef2ff",
    "success": "#059669",
    "success_hover": "#047857",
    "success_soft": "#ecfdf5",
    "danger": "#dc2626",
    "danger_hover": "#b91c1c",
    "danger_soft": "#fef2f2",
    "warning": "#d97706",
    "accent": "#22d3ee",
    "white": "#ffffff",
}

# Paleta base (clara) y sobreescrituras para el tema oscuro. Se guarda la
# preferencia en el directorio del usuario para que persista entre ejecuciones.
PALETA_CLARA = dict(COLORS)
PALETA_OSCURA = {
    "bg": "#0b1220",
    "bg_soft": "#111827",
    "surface": "#1e293b",
    "surface_alt": "#243244",
    "sidebar": "#020617",
    "sidebar_soft": "#0f172a",
    "sidebar_hover": "#1e293b",
    "text": "#e2e8f0",
    "muted": "#94a3b8",
    "muted_soft": "#64748b",
    "border": "#334155",
    "border_strong": "#475569",
    "primary": "#6366f1",
    "primary_hover": "#4f46e5",
    "primary_soft": "#312e81",
    "success": "#34d399",
    "success_hover": "#10b981",
    "success_soft": "#064e3b",
    "danger": "#f87171",
    "danger_hover": "#ef4444",
    "danger_soft": "#7f1d1d",
    "warning": "#fbbf24",
    "accent": "#67e8f9",
    "white": "#f8fafc",
}
ARCHIVO_TEMA = Path.home() / ".sistema_facturacion_tema.json"


def es_tema_oscuro():
    try:
        datos = json.loads(ARCHIVO_TEMA.read_text(encoding="utf-8"))
        return bool(datos.get("oscuro", False))
    except (OSError, ValueError, AttributeError):
        return False


def _repintar(widget, anterior, actual):
    """Traduce los colores de los widgets tk ya creados a la nueva paleta."""
    opciones = (
        "bg", "fg", "highlightbackground", "activebackground",
        "activeforeground", "selectbackground", "disabledforeground",
    )
    try:
        cambios = {}
        for opcion in opciones:
            try:
                valor = str(widget.cget(opcion)).lower()
            except (tk.TclError, ValueError):
                continue
            for clave, color in anterior.items():
                if valor == str(color).lower():
                    cambios[opcion] = actual[clave]
                    break
        if cambios:
            widget.configure(**cambios)
    except tk.TclError:
        pass
    for hijo in widget.winfo_children():
        _repintar(hijo, anterior, actual)


def aplicar_tema(oscuro, ventanas=()):
    """Aplica y persiste el tema; actualiza las ventanas ya abiertas."""
    anterior = dict(COLORS)
    nueva = dict(PALETA_OSCURA if oscuro else PALETA_CLARA)
    COLORS.clear()
    COLORS.update(nueva)
    try:
        ARCHIVO_TEMA.write_text(
            json.dumps({"oscuro": bool(oscuro)}), encoding="utf-8"
        )
    except OSError:
        pass
    for ventana in ventanas:
        try:
            setup_ttk(ventana)
            _repintar(ventana, anterior, COLORS)
        except tk.TclError:
            continue


def alternar_tema(ventanas=()):
    """Cambia entre tema claro y oscuro. Devuelve ``True`` si quedó oscuro."""
    oscuro = not es_tema_oscuro()
    aplicar_tema(oscuro, ventanas)
    return oscuro


def cargar_tema():
    """Se llama al arrancar la app, antes de crear la primera ventana."""
    aplicar_tema(es_tema_oscuro())


FAMILY = "Segoe UI"


def font(size=10, weight="normal"):
    return (FAMILY, size, weight)


def setup_ttk(root):
    """Configura todos los estilos ttk usados por login, home y CRUD."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    # Combobox: la lista desplegable no hereda los estilos ttk.
    root.option_add("*TCombobox*Listbox.background", COLORS["surface"])
    root.option_add("*TCombobox*Listbox.foreground", COLORS["text"])
    root.option_add("*TCombobox*Listbox.selectBackground", COLORS["primary"])
    root.option_add("*TCombobox*Listbox.selectForeground", COLORS["white"])
    root.option_add("*TCombobox*Listbox.font", font(10))

    style.configure(".", font=font(10), background=COLORS["bg_soft"],
                    foreground=COLORS["text"])

    # Contenedores y tarjetas ------------------------------------------------
    style.configure("App.TFrame", background=COLORS["bg_soft"])
    style.configure("Card.TFrame", background=COLORS["surface"])
    style.configure("Sidebar.TFrame", background=COLORS["sidebar"])
    style.configure(
        "Card.TLabelframe", background=COLORS["surface"],
        bordercolor=COLORS["border"], borderwidth=1, relief="solid"
    )
    style.configure(
        "Card.TLabelframe.Label", background=COLORS["surface"],
        foreground=COLORS["text"], font=font(10, "bold")
    )

    # Textos -----------------------------------------------------------------
    style.configure(
        "Title.TLabel", background=COLORS["bg_soft"],
        foreground=COLORS["text"], font=font(22, "bold")
    )
    style.configure(
        "Subtitle.TLabel", background=COLORS["bg_soft"],
        foreground=COLORS["muted"], font=font(10)
    )
    style.configure(
        "Section.TLabel", background=COLORS["surface"],
        foreground=COLORS["text"], font=font(11, "bold")
    )
    style.configure(
        "Form.TLabel", background=COLORS["surface"],
        foreground=COLORS["muted"], font=font(9, "bold")
    )
    style.configure(
        "Hint.TLabel", background=COLORS["surface"],
        foreground=COLORS["muted"], font=font(9)
    )
    style.configure(
        "Status.TLabel", background=COLORS["bg_soft"],
        foreground=COLORS["muted"], font=font(9)
    )
    style.configure(
        "Counter.TLabel", background=COLORS["surface"],
        foreground=COLORS["muted"], font=font(9, "bold")
    )

    # Entradas ---------------------------------------------------------------
    for name in ("TEntry", "Form.TEntry"):
        style.configure(
            name, padding=8, relief="flat",
            fieldbackground=COLORS["surface"],
            background=COLORS["surface"],
            foreground=COLORS["text"],
            insertcolor=COLORS["text"],
            bordercolor=COLORS["border_strong"],
            lightcolor=COLORS["border_strong"],
            darkcolor=COLORS["border_strong"],
        )
        style.map(
            name,
            bordercolor=[("focus", COLORS["primary"])],
            lightcolor=[("focus", COLORS["primary"])],
            darkcolor=[("focus", COLORS["primary"])],
            fieldbackground=[("disabled", COLORS["bg_soft"])],
            foreground=[("disabled", COLORS["muted_soft"])],
        )

    style.configure(
        "TCombobox", padding=7, relief="flat",
        fieldbackground=COLORS["surface"],
        background=COLORS["surface"],
        foreground=COLORS["text"],
        arrowcolor=COLORS["muted"],
        bordercolor=COLORS["border_strong"],
        lightcolor=COLORS["border_strong"],
        darkcolor=COLORS["border_strong"],
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", COLORS["surface"])],
        foreground=[("readonly", COLORS["text"])],
        bordercolor=[("focus", COLORS["primary"])],
        arrowcolor=[("active", COLORS["primary"])],
    )

    style.configure(
        "TCheckbutton", background=COLORS["surface"],
        foreground=COLORS["muted"], font=font(9),
        focuscolor=COLORS["surface"]
    )
    style.map(
        "TCheckbutton",
        background=[("active", COLORS["surface"])],
        foreground=[("active", COLORS["text"])]
    )

    # Botones ----------------------------------------------------------------
    botones = (
        ("Primary.TButton", COLORS["primary"], COLORS["primary_hover"]),
        ("Success.TButton", COLORS["success"], COLORS["success_hover"]),
        ("Danger.TButton", COLORS["danger"], COLORS["danger_hover"]),
    )
    for name, base, hover in botones:
        style.configure(
            name, font=font(10, "bold"), padding=(16, 9),
            foreground=COLORS["white"], background=base,
            bordercolor=base, lightcolor=base, darkcolor=base,
            focuscolor=base, relief="flat"
        )
        style.map(
            name,
            background=[("pressed", hover), ("active", hover),
                        ("disabled", COLORS["border_strong"])],
            bordercolor=[("pressed", hover), ("active", hover)],
            lightcolor=[("pressed", hover), ("active", hover)],
            darkcolor=[("pressed", hover), ("active", hover)],
            foreground=[("disabled", COLORS["white"])],
        )

    style.configure(
        "Secondary.TButton", font=font(10), padding=(16, 9),
        foreground=COLORS["text"], background=COLORS["surface"],
        bordercolor=COLORS["border_strong"],
        lightcolor=COLORS["border_strong"],
        darkcolor=COLORS["border_strong"],
        focuscolor=COLORS["border_strong"], relief="flat"
    )
    style.map(
        "Secondary.TButton",
        background=[("pressed", COLORS["bg_soft"]),
                    ("active", COLORS["surface_alt"])],
        bordercolor=[("active", COLORS["primary"])],
    )

    style.configure(
        "Ghost.TButton", font=font(10), padding=(10, 7),
        foreground=COLORS["muted"], background=COLORS["surface"],
        bordercolor=COLORS["surface"], lightcolor=COLORS["surface"],
        darkcolor=COLORS["surface"], borderwidth=0, relief="flat"
    )
    style.map(
        "Ghost.TButton",
        foreground=[("active", COLORS["danger"])],
        background=[("active", COLORS["danger_soft"])],
        bordercolor=[("active", COLORS["danger_soft"])],
        lightcolor=[("active", COLORS["danger_soft"])],
        darkcolor=[("active", COLORS["danger_soft"])],
    )

    style.configure(
        "HeaderGhost.TButton", font=font(10), padding=(10, 7),
        foreground=COLORS["muted"], background=COLORS["bg_soft"],
        bordercolor=COLORS["bg_soft"], lightcolor=COLORS["bg_soft"],
        darkcolor=COLORS["bg_soft"], borderwidth=0, relief="flat"
    )
    style.map(
        "HeaderGhost.TButton",
        foreground=[("active", COLORS["danger"])],
        background=[("active", COLORS["danger_soft"])],
        bordercolor=[("active", COLORS["danger_soft"])],
        lightcolor=[("active", COLORS["danger_soft"])],
        darkcolor=[("active", COLORS["danger_soft"])],
    )

    # Tabla ------------------------------------------------------------------
    style.configure(
        "Treeview", background=COLORS["surface"],
        foreground=COLORS["text"], fieldbackground=COLORS["surface"],
        borderwidth=0, rowheight=36, font=font(9)
    )
    style.configure(
        "Treeview.Heading", background=COLORS["bg_soft"],
        foreground=COLORS["muted"], font=font(9, "bold"),
        padding=(10, 10), relief="flat", borderwidth=0
    )
    style.map(
        "Treeview.Heading",
        background=[("active", COLORS["border"])],
        relief=[("pressed", "flat")]
    )
    style.map(
        "Treeview",
        background=[("selected", COLORS["primary_soft"])],
        foreground=[("selected", COLORS["primary_hover"])]
    )

    # Scrollbars -------------------------------------------------------------
    style.configure(
        "TScrollbar", background=COLORS["border_strong"],
        troughcolor=COLORS["bg_soft"], bordercolor=COLORS["bg_soft"],
        arrowcolor=COLORS["muted"], relief="flat", borderwidth=0
    )
    style.map(
        "TScrollbar",
        background=[("active", COLORS["muted_soft"])]
    )

    style.configure("TSeparator", background=COLORS["border"])
    return style


def center_window(window, width, height, y_factor=3):
    """Centra una ventana en pantalla sin superar el área visible."""
    window.update_idletasks()
    screen_w = window.winfo_screenwidth()
    screen_h = window.winfo_screenheight()
    width = min(width, max(screen_w - 60, 640))
    height = min(height, max(screen_h - 80, 480))
    x = max((screen_w - width) // 2, 0)
    y = max((screen_h - height) // y_factor, 0)
    window.geometry(f"{width}x{height}+{x}+{y}")


def paint(widget, color):
    """Pinta el fondo de un widget y todos sus descendientes."""
    try:
        widget.configure(bg=color)
    except tk.TclError:
        pass
    for child in widget.winfo_children():
        paint(child, color)


def apply_hover(container, normal, hover, cursor="hand2"):
    """Hace que una tarjeta completa se comporte como un botón.

    ``normal`` y ``hover`` pueden ser claves de ``COLORS`` (recomendado) o
    colores literales. Si son claves, se resuelven en el momento del evento,
    así el hover sigue el tema activo tras cambiarlo.
    """

    def color_normal():
        return COLORS.get(normal, normal) if isinstance(normal, str) else normal

    def color_hover():
        return COLORS.get(hover, hover) if isinstance(hover, str) else hover

    def entrar(_event=None):
        paint(container, color_hover())

    def salir(_event=None):
        paint(container, color_normal())

    def recorrer(widget):
        try:
            widget.configure(cursor=cursor)
        except tk.TclError:
            pass
        widget.bind("<Enter>", entrar, add="+")
        widget.bind("<Leave>", salir, add="+")
        for child in widget.winfo_children():
            recorrer(child)

    recorrer(container)


def iniciales(nombre="", apellido=""):
    letras = f"{(nombre or '').strip()[:1]}{(apellido or '').strip()[:1]}"
    return letras.upper() or "US"
