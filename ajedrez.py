# -----------------------------------------------------------------------------------

# JUEGO BÁSICO DE AJEDREZ. JJAB 2026-2027 - Básico básico, casi en modo téxto (con la ayuda de tkinter).
# Coordenadas algebraicas (e2, e4) convertidas a índices (fila, columna).

import tkinter as tk

# -----------------------------------------------------------------------------------
# Definimos las piezas con caracteres Unicode (♜ ♞ ♝ ♛ ♚ ♝ ♞ ♜, ♟, etc.) para no depender de librerías gráficas ni sprites.
# -----------------------------------------------------------------------------------

# .................................................................................
LADO = 100                                                                              # tamaño de cada casilla en píxeles
MARGEN = 50                                                                             # NUEVO: espacio para números y letras
CLARO, OSCURO = "#D9B48F", "#8B5A3C"
SIMBOLOS = {"t": "♜", "c": "♞", "a": "♝", "q": "♛", "k": "♚", "p": "♟"}
ELEGIDA = "#F6E27A"
SALTOS = {                                                                              # (cuánto cambia la fila, cuánto la columna)
    "c": [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)],
    "k": [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]}
DIRECCIONES = {
    "t": [(-1, 0), (1, 0), (0, -1), (0, 1)],                                            # torre: en línea recta
    "a": [(-1, -1), (-1, 1), (1, -1), (1, 1)]}                                          # alfil: en diagonal
DIRECCIONES["q"] = DIRECCIONES["t"] + DIRECCIONES["a"]                                  # dama: las dos cosas
# .................................................................................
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
# .................................................................................
seleccion = None                        # casilla elegida: (fila, columna) o None
turno = "blancas"                       # empiezan siempre las blancas
# ----------------------------------------------------------------------------------- 
def bando(pieza):
    if pieza == ".":
        return None                     # casilla vacía: no es de nadie
    return "blancas" if pieza.isupper() else "negras"
# ----------------------------------------------------------------------------------- 
def en_jaque(color):
    rey = "K" if color == "blancas" else "k"
    for f in range(8):
        for c in range(8):
            if bando(tablero[f][c]) not in (None, color):       # pieza rival
                for i, j in movimientos(f, c):
                    if tablero[i][j] == rey:
                        return True             # puede capturar al rey
    return False
# ----------------------------------------------------------------------------------- 
def legales(f, c):
    color = bando(tablero[f][c])
    buenas = []
    for i, j in movimientos(f, c):
        capturada = tablero[i][j]               # la guardamos para devolverla
        mover((f, c), (i, j))                   # probamos la jugada
        if not en_jaque(color):
            buenas.append((i, j))
        mover((i, j), (f, c))                   # la deshacemos
        tablero[i][j] = capturada
    return buenas
# ----------------------------------------------------------------------------------- 
def sin_jugadas(color):
    for f in range(8):
        for c in range(8):
            if bando(tablero[f][c]) == color and legales(f, c):
                return False                    # hay al menos una jugada
    return True
# ----------------------------------------------------------------------------------- 
def estado():
    jaque = en_jaque(turno)
    if sin_jugadas(turno):
        if jaque:
            ganador = "negras" if turno == "blancas" else "blancas"
            return f"JAQUE MATE: ganan {ganador}"
        return "TABLAS por ahogado"
    return f"juegan {turno}" + (" - ¡JAQUE!" if jaque else "")
# ----------------------------------------------------------------------------------- 
ventana = tk.Tk()
ventana.title("JJA-JEDREZ")
lienzo = tk.Canvas(ventana, width=8 * LADO + 2 * MARGEN, height=8 * LADO + 2 * MARGEN)
lienzo.pack()

# ----------------------------------------------------------------------------------- 
def dentro(f, c):
    return 0 <= f < 8 and 0 <= c < 8
# ----------------------------------------------------------------------------------- 
def movimientos(f, c):
    pieza = tablero[f][c]
    tipo = pieza.lower()
    if tipo in SALTOS:
        candidatas = [(f + df, c + dc) for df, dc in SALTOS[tipo]]
    elif tipo in DIRECCIONES:
        candidatas = []
        for df, dc in DIRECCIONES[tipo]:
            i, j = f + df, c + dc               # primer paso en esa dirección
            while dentro(i, j):
                candidatas.append((i, j))
                if tablero[i][j] != ".":
                    break                       # hay una pieza: no seguimos
                i, j = i + df, j + dc           # un paso más
    else:                                       # peón
        candidatas = []
        df = -1 if pieza.isupper() else 1       # blancas suben, negras bajan
        inicio = 6 if pieza.isupper() else 1    # fila de salida de cada bando
        if dentro(f + df, c) and tablero[f + df][c] == ".":
            candidatas.append((f + df, c))      # avanza una casilla
            if f == inicio and tablero[f + 2 * df][c] == ".":
                candidatas.append((f + 2 * df, c))      # o dos, si no se ha movido
        for dc in (-1, 1):                      # captura en diagonal
            if dentro(f + df, c + dc) and tablero[f + df][c + dc] != ".":
                candidatas.append((f + df, c + dc))
    return [(i, j) for i, j in candidatas
            if dentro(i, j) and bando(tablero[i][j]) != bando(pieza)]
# ----------------------------------------------------------------------------------- 
def dibujar():
    lienzo.delete("all")
    ventana.title(f"Mi ajedrez - {estado()}")
    posibles = legales(*seleccion) if seleccion else []
    for i in range(8):                  # números y letras en los cuatro lados
        centro = MARGEN + i * LADO + LADO / 2
        for borde in (MARGEN / 2, 8 * LADO + MARGEN * 1.5):
            lienzo.create_text(borde, centro, text=8 - i, font=("Arial", 14))
            lienzo.create_text(centro, borde, text="abcdefgh"[i], font=("Arial", 14))
    for f in range(8):
        for c in range(8):
            x, y = MARGEN + c * LADO, MARGEN + f * LADO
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
            if (f, c) in posibles:
                lienzo.create_oval(x + 32, y + 32, x + 48, y + 48, fill="#4C8C4A", width=0)
# ----------------------------------------------------------------------------------- 
def mover(origen, destino):
    f1, c1 = origen
    f2, c2 = destino
    tablero[f2][c2] = tablero[f1][c1]   # copia la pieza en el destino
    tablero[f1][c1] = "."               # vacía el origen
# ----------------------------------------------------------------------------------- 
def clic(evento):
    global seleccion, turno
    f = (evento.y - MARGEN) // LADO
    c = (evento.x - MARGEN) // LADO
    if not dentro(f, c):
        return                          # clic en el margen: no hacemos nada
    if bando(tablero[f][c]) == turno:
        seleccion = (f, c)              # pieza propia: la elegimos
    elif seleccion is not None:
        if (f, c) in legales(*seleccion):
            mover(seleccion, (f, c))    # destino permitido: movemos
            turno = "negras" if turno == "blancas" else "blancas"
        seleccion = None
    dibujar()

# ----------------------------------------------------------------------------------- 
# --------------------------------- BUCLE DEL JUEGO ---------------------------------

lienzo.bind("<Button-1>", clic)         # clic izquierdo -> llama a clic()
dibujar()
ventana.mainloop()                      # mantiene la ventana abierta

# ----------------------------------------------------------------------------------- 
# ----------------------------------------------------------------------------------- 