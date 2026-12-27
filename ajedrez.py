# -----------------------------------------------------------------------------------

# JUEGO BÁSICO DE AJEDREZ. JJAB 2026-2027 - Básico básico, casi en modo téxto (con la ayuda de tkinter).
# Coordenadas algebraicas (e2, e4) convertidas a índices (fila, columna).

import tkinter as tk

# -----------------------------------------------------------------------------------
# Definimos las piezas con caracteres Unicode (♜ ♞ ♝ ♛ ♚ ♝ ♞ ♜, ♟, etc.) para no depender de librerías gráficas ni sprites.
# -----------------------------------------------------------------------------------


LADO = 100                              # tamaño de cada casilla en píxeles
MARGEN = 50                             # NUEVO: espacio para números y letras
CLARO, OSCURO = "#D9B48F", "#8B5A3C"
SIMBOLOS = {"t": "♜", "c": "♞", "a": "♝", "q": "♛", "k": "♚", "p": "♟"}
ELEGIDA = "#F6E27A"

# MAYÚSCULAS = blancas, minúsculas = negras, "." = casilla vacía
tablero = [list(fila) for fila in [
    "tcaqkact",
    "pppppppp",
    "........",
    "........",
    "........",
    "........",
    "PPPPPPPP",
    "TCAQKACT"]]

seleccion = None                        # casilla elegida: (fila, columna) o None
ventana = tk.Tk()
ventana.title("JJA-JEDREZ")
lienzo = tk.Canvas(ventana, width=8 * LADO + 2 * MARGEN, height=8 * LADO + 2 * MARGEN)
lienzo.pack()
# ----------------------------------------------------------------------------------- 
def dibujar():
    lienzo.delete("all")
    for i in range(8):                  # números y letras en los cuatro lados
        centro = MARGEN + i * LADO + LADO / 2
        for borde in (MARGEN / 2, 8 * LADO + MARGEN * 1.5):
            lienzo.create_text(borde, centro, text=8 - i, font=("Arial", 14))
            lienzo.create_text(centro, borde, text="abcdefgh"[i], font=("Arial", 14))
    for f in range(8):
        for c in range(8):
            x, y = MARGEN + c * LADO, MARGEN + f * LADO     # el margen, en x e y
            fondo = OSCURO if (f + c) % 2 else CLARO
            if (f, c) == seleccion:
                fondo = ELEGIDA
            lienzo.create_rectangle(x, y, x + LADO, y + LADO, fill=fondo, width=0)
            pieza = tablero[f][c]
            if pieza != ".":
                color = "white" if pieza.isupper() else "black"
                lienzo.create_text(x + LADO / 2, y + LADO / 2, fill=color,
                                   text=SIMBOLOS[pieza.lower()],
                                   font=("Segoe UI Symbol", 40))
# ----------------------------------------------------------------------------------- 
def mover(origen, destino):
    f1, c1 = origen
    f2, c2 = destino
    tablero[f2][c2] = tablero[f1][c1]   # copia la pieza en el destino
    tablero[f1][c1] = "."               # vacía el origen
# ----------------------------------------------------------------------------------- 
def clic(evento):
    global seleccion
    f = (evento.y - MARGEN) // LADO
    c = (evento.x - MARGEN) // LADO
    if not (0 <= f < 8 and 0 <= c < 8):
        return                          # clic en el margen: no hacemos nada
    if seleccion is None:
        if tablero[f][c] != ".":
            seleccion = (f, c)          # primer clic: elegimos pieza
    else:
        if (f, c) != seleccion:
            mover(seleccion, (f, c))    # segundo clic: movemos
        seleccion = None
    dibujar()

lienzo.bind("<Button-1>", clic)         # clic izquierdo -> llama a clic()
dibujar()
ventana.mainloop()                      # mantiene la ventana abierta
# ----------------------------------------------------------------------------------- 
# ----------------------------------------------------------------------------------- 