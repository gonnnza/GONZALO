
def get_height(ventana):
    return ventana.winfo_screenheight()

def get_width(ventana):
    return ventana.winfo_screenwidth()

def get_resolution(ventana):
    return f"{get_width(ventana)}x{get_height(ventana)}"
