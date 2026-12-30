import random

def elegir(juego):
    return random.choice(juego.jugadas_legales())