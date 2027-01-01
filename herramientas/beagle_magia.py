"""Lo que comparten los tiros del Beagle en la película: las palabras de labrador_magia.py y, de él, la boca del arma y la mira. En el juego es lo mismo, en recetas_beagle_rastreador.gd.
Los tiros (beagle_tiros.py) están escritos con estas pocas palabras, y beagle_a_godot.py los pasa tal cual: la película y el juego hacen exactamente lo mismo."""
import labrador_magia as LM_
from labrador_magia import *
class Magia(LM_.Magia):
    """Un tiro en marcha: el Beagle en el origen, mirando a +Z."""
    forma = 0          # con qué arma es el ataque básico: 0 escopeta, 1 pistolas, 2 rifle
    k0 = 0             # cuál de los tiros seguidos es
    def _boca(s, i, t0, izq): return v3(s.C.boca(t0, izq))          # la boca del cañón en el segundo t0 (en el juego, la primera vez que la piden para el tiro i)
    def _mira(s): return v3(s.C.mira(s.t))
class De(LM_.De):
    def __init__(s, boca=None, mira=None, blancos=((0, 4.0, 1.6),)):
        LM_.De.__init__(s, blancos=blancos); s.boca = boca or (lambda t, izq=False: V(-.15, 1.20, 1.30)); s.mira = mira or (lambda t: V(-.15, 1.35, .80))
