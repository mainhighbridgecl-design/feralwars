"""El sonido de la Salamandra Malabarista: un organillo de la calle y su chinchinero (bombo en la espalda y platillos), hechos con números.
Va en seis por ocho porque así malabarea ella: un lanzamiento por corchea. Las melodías son propias, compuestas para ella.

Uso: python3 herramientas/malabarista_sonido.py muestra salida.wav [compases]
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from ardilla_sonido import *
from comando_sonido import une_
from malabarista_clips import PA
C8 = PA          # una corchea: lo que hay entre un lanzamiento y el siguiente

# ------------------------------------------------------------------------------ instrumentos
def tubo_(f, seg, v=.8, brillo=1.0, sem=0):
    """Un tubo de organillo: dos tubitos apenas desafinados, el golpe de la válvula y el fuelle que nunca sopla parejo."""
    n, t = T(seg + .10); d = 1 + .0035*np.sin(TAU_*3.1*t + sem) + .0022*np.sin(TAU_*.9*t + 2*sem); x = 0
    for c, g in ((1.0, 1.0), (1.0042, .7), (2.003, .34*brillo)): ph = TAU_*np.cumsum(f*c*d)/SR; x = x + g*(np.sin(ph) + .30*np.sin(3*ph)*brillo + .13*np.sin(5*ph)*brillo + .10*np.sin(2*ph))
    e = np.minimum(t/.018, 1)*np.clip((seg + .06 - t)/.05, 0, 1)*(.92 + .08*np.sin(TAU_*3.1*t)); s = paso_banda(ruido(n, 3 + sem), f*1.4, min(f*4.5, 14000))*(.05 + .25*np.exp(-t/.012)); k = np.exp(-t/.006)*np.sin(TAU_*1900*t)*.10; return (x*.30 + s*.5 + k)*e*v
TAU_ = 2*np.pi
def bombo_(v=1.0): return pico(mix(golpe_seco(118, 52, .30, .75, 900), golpe_seco(240, 120, .05, .5, 2600)*.35))*v          # el bombo del chinchinero, seco y de cuero
def baqueta(v=1.0, k=0): return pico(mix(golpe_seco(210 + 12*k, 130, .09, .8, 2300), paso_banda(ruido(int(.05*SR), 5 + k), 1500, 6000)*np.exp(-np.arange(int(.05*SR))/SR/.012)*.4))*v
def chin(v=1.0, seg=.34): n, t = T(seg); x = paso_alto(ruido(n, 9), 3800)*np.exp(-t/(seg*.28)) + .55*metalico(3150, seg, (1, 1.37, 1.93, 2.61, 3.3), 10)[:n]; return pico(x)*v
def cascabel(v=1.0, k=0): return pico(une_(*[(metalico(4300 + 380*((k + i*2) % 5), .07, (1, 1.51, 2.3), 45), .011*i, 1 - .2*i) for i in range(4)]))*v
def lanza(v=1.0, k=0): return pico(mix(fuu(.16, 420 + 40*(k % 3), 1500, .30), pico(crepitar(.12, 420, 1.0))*.35))*v          # la bola encendida sale de la mano
def ataja(v=1.0, k=0): return pico(mix(golpe_seco(330 - 18*(k % 4), 170, .06, .7, 2400), madera(560 + 40*(k % 3), .05)*.4))*v
def fogata(seg, v=1.0): n, t = T(seg); x = paso_banda(ruido(n, 12), 90, 520)*(.6 + .4*np.sin(TAU_*2.1*t)*np.sin(TAU_*.63*t)) + pico(crepitar(seg, 26, 1.0))*.55; return pico(x)*np.minimum(t/.25, 1)*np.minimum((seg - t)/.25, 1).clip(0, 1)*v

# ------------------------------------------------------------------------------ la tonada de la reina del semáforo: seis corcheas por compás (. = sigue la nota, - = silencio)
MELODIA = ['G5 . D5 B4 . D5', 'G5 . A5 B5 . .', 'C6 . B5 A5 . G5', 'E5 . F#5 G5 . .', 'A5 . F#5 D5 . F#5', 'A5 . B5 C6 . .', 'B5 A5 G5 F#5 E5 D5', 'G5 . B4 G4 . -']
ACORDES = [('G2', 'G3 B3 D4', 'D3'), ('G2', 'G3 B3 D4', 'B2'), ('C3', 'G3 C4 E4', 'G2'), ('C3', 'G3 C4 E4', 'E3'), ('D3', 'F#3 A3 C4', 'A2'), ('D3', 'F#3 A3 C4', 'F#2'), ('D3', 'F#3 A3 C4', 'A2'), ('G2', 'G3 B3 D4', 'D3')]
def organillo(M, t0, compas, v=1.0, con=('melodia', 'segunda', 'bajo', 'ritmo'), octava=1.0):
    """Un compás de la tonada en M a partir de t0."""
    q = MELODIA[compas % 8].split(); b, ac, b2 = ACORDES[compas % 8]
    if 'melodia' in con:
        for i, x in enumerate(q):
            if x in '.-': continue
            d = 1
            while i + d < 6 and q[i + d] == '.': d += 1
            f = frec(nota(x))*octava; M.poner(tubo_(f, d*C8*.92, .8, 1.0, i), t0 + i*C8, .20*v, .10, .22); M.poner(tubo_(f*2, d*C8*.80, .5, .6, i + 7), t0 + i*C8, .055*v, .25, .25)
            if d > 1 and i == 0 and compas % 2 == 0: M.poner(tubo_(f*2**(2/12), .05, .6, 1, 3), t0 - .045, .10*v, .10, .2)          # apoyatura
    if 'segunda' in con:
        ns = [frec(nota(x)) for x in ac.split()]
        for i in (1, 2, 4, 5): [M.poner(tubo_(f*2, C8*.50, .6, .7, i + k), t0 + i*C8, .055*v, -.25 + .12*k, .2) for k, f in enumerate(ns)]
    if 'bajo' in con: M.poner(tubo_(frec(nota(b)), C8*1.5, .9, 1.2, 1), t0, .20*v, 0, .10); M.poner(tubo_(frec(nota(b2)), C8*1.3, .9, 1.2, 2), t0 + 3*C8, .17*v, 0, .10)
    if 'ritmo' in con:
        for i, g in ((0, 1.0), (3, .8)): M.poner(bombo_(), t0 + i*C8, .34*v*g, 0, .12)
        for i, g in ((1.0, .5), (2.0, .7), (2.5, .5), (4.0, .5), (5.0, .8), (5.5, .5)): M.poner(baqueta(1.0, int(i*2) % 3), t0 + i*C8, .11*v*g, -.15, .14)
        M.poner(chin(), t0 + 3*C8, .085*v, .3, .2); M.poner(chin(1.0, .16), t0 + 2*C8, .040*v, .3, .15)
def malabares(S, t0, t1, v=1.0, tir=.13, cae=.23):
    """Los sonidos del arcoíris: cada bola sale, cae en la otra mano y pasa por abajo."""
    k = 0
    while t0 + k*PA < t1 - .1: S.poner(lanza(1, k), t0 + k*PA + tir, .085*v, .35, .10); S.poner(ataja(1, k), t0 + k*PA + cae, .16*v, -.35, .10); S.poner(ataja(1, k + 2), t0 + k*PA, .10*v, .30, .08); k += 1
def cierra_(S, M, total, sonoridad=-16.5):
    ir = respuesta_sala(.9, .45, 9); out = []
    for Z in (S, M): out.append(Z.seco + np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)])*.9)
    x = out[0] + out[1]; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = paso_alto(x*np.minimum(1, (total - t)/.5).clip(0, 1), 62); gr, br = paso_bajo(x, 210), paso_alto(x, 1100); return dominar(x - gr*.46 + br*.75, sonoridad, .80)          # que el organillo se oiga también en un teléfono
def muestra(compases=6):
    total = compases*6*C8; S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for c in range(compases): organillo(M, c*6*C8, c if c < compases - 1 else 7)
    malabares(S, 0, total); S.poner(fogata(total), 0, .035, 0, 0); [S.poner(cascabel(1, k), k*3*C8 + .02, .035, .1, .1) for k in range(compases*2)]; return cierra_(S, M, total)
if __name__ == '__main__': guardar(muestra(int(sys.argv[3]) if len(sys.argv) > 3 else 6), sys.argv[2])
