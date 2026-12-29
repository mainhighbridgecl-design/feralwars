"""musica.py: el tema del gato negro, música propia. Un caminar de noche en mi menor, con swing: contrabajo que camina, chasquidos de dedos y un clarinete que se asoma. En la pelea
corre más rápido con metales y tambores; en las emociones queda en pizzicatos, y al final vuelve el tema con vibráfono de campanas y coro."""
import sys, math; sys.path[:0] = ['/home/user/gatos-vs-perros/herramientas/audio']
import numpy as np
from sinte import SR, nota, frec, punteo, flauta, clarinete, metal, cuerdas, colchon, coro, bajo, pizz, campana, timbal, pandero, maraca, caja, bombo, timpani, crash, platillo_inverso, respuesta_sala
F = lambda n: frec(nota(n)); N = lambda s: int(round(s*SR))
TEMA = [('E4', .67), ('G4', .33), ('B4', 1), ('A#4', .67), ('A4', .33), ('G4', 1), ('F#4', .67), ('G4', .33), ('E4', 1.67), ('B3', .33), ('E4', 1), ('G4', .67), ('A4', .33), ('B4', .67), ('D5', .33), ('E5', 1), ('D#5', .67), ('E5', .33), ('B4', 2)]        # 16 tiempos
RESP = [('E5', 1), ('D5', .67), ('B4', .33), ('A#4', .67), ('B4', .33), ('G4', 1), ('A4', .67), ('C5', .33), ('B4', 1), ('F#4', .67), ('A4', .33), ('G4', 1), ('E4', .67), ('F#4', .33), ('G4', .67), ('A#4', .33), ('B4', 1), ('D#4', 1), ('E4', 2)]        # 16
CAMINA = ['E2', 'G2', 'A2', 'B2', 'D3', 'B2', 'A#2', 'A2', 'C3', 'B2', 'A2', 'G2', 'F#2', 'A2', 'B2', 'D#2']               # una por tiempo
ACORDE = [('E3', 'G3', 'B3', 'D4'), ('E3', 'G3', 'A#3', 'D4'), ('C3', 'E3', 'A3', 'B3'), ('B2', 'D#3', 'A3', 'C4')]           # uno cada cuatro
class Mesa:
    def __init__(s, seg): s.x = np.zeros((N(seg) + SR*4, 2), np.float32); s.fin = seg
    def pon(s, t, y, v=1.0, pan=0.0):
        i = N(max(0, t)); k = min(len(y), len(s.x) - i)
        if k > 0: s.x[i:i + k, 0] += y[:k]*v*math.cos((pan + 1)*math.pi/4); s.x[i:i + k, 1] += y[:k]*v*math.sin((pan + 1)*math.pi/4)
def canta(M, a, b, T, L, f, v, oc=0, pan=0, corto=.92, vel=.8):
    t = a
    while t < b - .1:
        for n, d in L:
            if t >= b - .1: return
            M.pon(t, f(F(n)*2**oc, max(.08, min(d*T, b - t)*corto), vel), v, pan); t += d*T
def acomp(M, a, b, T, v=.30, col=.05, toca=.10):
    i = 0; t = a
    while t < b - .1:
        M.pon(t, bajo(F(CAMINA[i % 16]), T*.92, .8), v*.62); M.pon(t, pizz(F(CAMINA[i % 16])*2, .25, .6), v*.30, -.2)
        if i % 4 == 0 and col: [M.pon(t, colchon(F(q), min(4*T, b - t), .5), col, p) for q, p in zip(ACORDE[i//4 % 4], (-.5, -.2, .2, .5))]
        if toca and i % 4 in (1, 3): [M.pon(t + (T*.67 if i % 4 == 3 else 0), punteo(F(q), .28, .6), toca, .35) for q in ACORDE[i//4 % 4][1:]]
        t += T; i += 1
def noche(M, a, b, T, v=.4, fuerte=False):
    """Swing: chasquidos en el dos y el cuatro, escobilla con tresillo, y en la pelea caja y bombo."""
    i = 0; t = a; chas = lambda: caja(.35)[:int(.05*SR)]*np.linspace(1, 0, int(.05*SR))
    while t < b - .05:
        if i % 2: M.pon(t, chas(), v*.9, .25); M.pon(t, pandero(.4), v*.25, -.25)
        M.pon(t, maraca(.4), v*.35, .4)
        if i % 2 and t + .67*T < b: M.pon(t + .67*T, maraca(.3), v*.30, .4)
        if fuerte: M.pon(t, bombo(.8), v*(.75 if i % 2 == 0 else .4)); (i % 2) and M.pon(t, caja(.7), v*.42); (i % 8 == 7) and [M.pon(t + q*T/3, timbal(120 + 30*q, .7), v*.45, -.3 + .3*q) for q in range(3)]
        t += T; i += 1
def tema(cortes, total):
    """cortes: (fin de la presentación, empieza a correr, empieza la pelea, empiezan las emociones, empieza el porte)."""
    P1, CO, PE, EM, PO = cortes; M = Mesa(total); T1 = 60/100
    acomp(M, 0, CO, T1, .34, .040); noche(M, 4*T1, CO, T1, .34); canta(M, 4*T1, P1 + 4*T1, T1, TEMA, clarinete, .19, 0, .1); canta(M, P1 + 4*T1, CO, T1, RESP + TEMA + TEMA + RESP, clarinete, .15, 0, .1); canta(M, P1 + 20*T1, CO, T1, TEMA + RESP, campana, .035, 1, -.3)
    T2 = 60/138; acomp(M, CO, PE, T2, .38, .040); noche(M, CO, PE, T2, .45, True); canta(M, CO, PE, T2, TEMA, metal, .11, 0); M.pon(PE - 1.4, platillo_inverso(1.4, .5), .16)
    T3 = 60/152; M.pon(PE, crash(.6), .15); acomp(M, PE, EM, T3, .42, .045, .12); noche(M, PE, EM, T3, .52, True); a = PE; L = 16*T3; k = 0; partes = [(TEMA, metal, .12, 0), (RESP, clarinete, .17, 0), (TEMA, cuerdas, .12, 1), (RESP, metal, .11, 0), (TEMA, punteo, .26, 0), (RESP, cuerdas, .12, 0)]
    while a < EM - .5: q, ins, v, oc = partes[k % 6]; canta(M, a, min(EM, a + L), T3, q, ins, v, oc, .1); (k % 2 == 0) and canta(M, a, min(EM, a + L), T3, q, pizz, .16, oc, -.3, .5); M.pon(a, timpani(F('E2'), .8), .22); a += L; k += 1
    T4 = 60/108; acomp(M, EM, PO, T4, .26, 0, 0); canta(M, EM, PO, T4, TEMA + RESP, pizz, .30, 0, .1, .6); canta(M, EM + 16*T4, PO, T4, RESP + TEMA, clarinete, .12, 0, -.1, .7); noche(M, EM, PO, T4, .24)
    T5 = 60/92; M.pon(PO, crash(.5), .10); acomp(M, PO, total - 1.5, T5, .34, .06); noche(M, PO, total - 1.5, T5, .30); canta(M, PO, total - 1.5, T5, TEMA, clarinete, .19); canta(M, PO, total - 1.5, T5, TEMA, campana, .040, 1, -.3); [M.pon(PO, coro(F(n), min(6, total - PO - .5), .6), .045, p) for n, p in (('E3', -.4), ('B3', .4), ('G3', 0))]; [M.pon(total - 1.5 + .06*j, punteo(F(n), 2.2, .8), .15, -.4 + .15*j) for j, n in enumerate(('E2', 'B2', 'E3', 'G3', 'B3', 'D#4'))]
    from scipy.signal import fftconvolve; h = np.asarray(respuesta_sala(1.8, .5)); h = h if h.ndim == 2 else np.stack([h, h], 1); h = h/np.sqrt((h**2).sum(0).max()); w = np.stack([fftconvolve(M.x[:, c], h[:, c])[:len(M.x)] for c in (0, 1)], 1); return (M.x + .20*w)[:N(total)]
