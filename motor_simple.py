import random

VALOR = {"p": 1, "c": 3, "a": 3, "t": 5, "q": 9, "k": 0, ".": 0}

def puntos(juego, yo):                          # mis piezas menos las del rival
    total = 0
    for fila in juego.tablero:
        for pieza in fila:
            valor = VALOR[pieza.lower()]
            total += valor if juego.bando(pieza) == yo else -valor
    return total

def peor_caso(juego, yo):                       # ¿cómo quedo tras la mejor respuesta?
    respuestas = juego.jugadas_legales()
    if not respuestas:                          # el rival no puede jugar
        return 1000 if juego.en_jaque(juego.turno) else 0       # mate o ahogado
    foto = juego.guardar()
    peor = 1000
    for origen, destino in respuestas:
        juego.jugar(origen, destino)
        peor = min(peor, puntos(juego, yo))
        juego.restaurar(foto)
    return peor

def elegir(juego):
    yo = juego.turno
    foto = juego.guardar()
    jugadas = juego.jugadas_legales()
    random.shuffle(jugadas)                     # para no jugar siempre igual
    mejor, mejor_nota = None, -2000
    for origen, destino in jugadas:
        juego.jugar(origen, destino)
        nota = peor_caso(juego, yo)
        juego.restaurar(foto)
        if nota > mejor_nota:
            mejor, mejor_nota = (origen, destino), nota
    return mejor