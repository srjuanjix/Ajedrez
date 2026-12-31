# -----------------------------------------------------------------------------------

# JUEGO BÁSICO DE AJEDREZ. JJAB 2026-2027 - Básico básico, casi en modo téxto (con la ayuda de tkinter).
# Coordenadas algebraicas (e2, e4) convertidas a índices (fila, columna).

import sys
import tkinter as tk
import motor_simple as motor            # para cambiar de rival, cambia solo este nombre

HUMANO = "blancas"                      # tu bando; el otro lo lleva el motor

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
tocadas = set()                         # casillas de donde salió o adonde llegó una pieza
al_paso = None                          # casilla que acaba de saltarse un peón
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
def segura(origen, destino):
    color = bando(tablero[origen[0]][origen[1]])
    copia = [fila[:] for fila in tablero]       # foto del tablero
    mover(origen, destino)                      # probamos la jugada
    resultado = not en_jaque(color)
    tablero[:] = copia                          # volvemos a la foto
    return resultado
# ----------------------------------------------------------------------------------- 
def enroques(f, c):
    if tablero[f][c].lower() != "k" or (f, c) in tocadas or en_jaque(turno):
        return []
    destinos = []
    for torre, entre, paso, final in ((7, (5, 6), 5, 6), (0, (1, 2, 3), 3, 2)):
        libres = all(tablero[f][k] == "." for k in entre)
        if (f, torre) not in tocadas and libres and segura((f, c), (f, paso)):
            destinos.append((f, final))
    return destinos
# ----------------------------------------------------------------------------------- 
def legales(f, c):
    return [d for d in movimientos(f, c) + enroques(f, c) if segura((f, c), d)]
# ----------------------------------------------------------------------------------- 
def jugadas_legales():
    return [((f, c), destino) for f in range(8) for c in range(8)
            if bando(tablero[f][c]) == turno for destino in legales(f, c)]
# ----------------------------------------------------------------------------------- 
def estado():
    jaque = en_jaque(turno)
    if not jugadas_legales():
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
            i, j = f + df, c + dc
            if dentro(i, j) and (tablero[i][j] != "." or (i, j) == al_paso):
                candidatas.append((i, j))       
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
    pieza = tablero[f1][c1]
    if pieza.lower() == "p":
        if destino == al_paso:
            tablero[f1][c2] = "."               # al paso: quita el peón rival
        if f2 in (0, 7):
            pieza = "Q" if pieza.isupper() else "q"     # promoción a dama
    if pieza.lower() == "k" and abs(c2 - c1) == 2:      # enroque: mueve la torre
        torre = 7 if c2 == 6 else 0
        tablero[f1][(c1 + c2) // 2] = tablero[f1][torre]
        tablero[f1][torre] = "."
    tablero[f2][c2] = pieza
    tablero[f1][c1] = "."
# ----------------------------------------------------------------------------------- 
def jugar(origen, destino):
    global turno, al_paso
    f1, c1 = origen
    f2, c2 = destino
    es_peon = tablero[f1][c1].lower() == "p"
    mover(origen, destino)
    tocadas.update([origen, destino])
    al_paso = ((f1 + f2) // 2, c1) if es_peon and abs(f2 - f1) == 2 else None
    turno = "negras" if turno == "blancas" else "blancas"
    # ----------------------------------------------------------------------------------- 
def guardar():
    return [fila[:] for fila in tablero], turno, al_paso, set(tocadas)
# ----------------------------------------------------------------------------------- 
def restaurar(foto):
    global turno, al_paso, tocadas
    filas, turno, al_paso, casillas = foto
    tablero[:] = [fila[:] for fila in filas]
    tocadas = set(casillas)
# ----------------------------------------------------------------------------------- 
def responder():
    if turno != HUMANO and jugadas_legales():
        origen, destino = motor.elegir(sys.modules[__name__])   # le pasamos el juego
        jugar(origen, destino)
        dibujar()
# ----------------------------------------------------------------------------------- 
def clic(evento):
    global seleccion
    f = (evento.y - MARGEN) // LADO
    c = (evento.x - MARGEN) // LADO
    if not dentro(f, c) or turno != HUMANO:
        return                          # fuera del tablero o no te toca
    if bando(tablero[f][c]) == turno:
        seleccion = (f, c)              # pieza propia: la elegimos
    elif seleccion is not None:
        if (f, c) in legales(*seleccion):
            jugar(seleccion, (f, c))    # destino permitido: jugamos
        seleccion = None
    dibujar()
    ventana.after(300, responder)       # el rival contesta en 0,3 segundos
# ----------------------------------------------------------------------------------- 
# --------------------------------- BUCLE DEL JUEGO ---------------------------------

lienzo.bind("<Button-1>", clic)         # clic izquierdo -> llama a clic()
dibujar()
ventana.after(300, responder)           # por si empieza el motor
ventana.mainloop()                      # mantiene la ventana abierta

# ----------------------------------------------------------------------------------- 
# ----------------------------------------------------------------------------------- 