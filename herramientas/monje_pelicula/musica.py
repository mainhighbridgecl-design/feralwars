"""musica.py: el tema del gato negro monje, música propia. Un amanecer en el templo, en re menor pentatónico: un cuenco, un koto que cae como gotas y una flauta de caña. En la pelea
entran los tambores grandes y la flauta sube una octava; en las emociones quedan los pizzicatos, y al final vuelve el tema con coro."""
import os, sys, math, importlib.util
_H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [_H + '/audio']
_s = importlib.util.spec_from_file_location('musica_negro', _H + '/negro_pelicula/musica.py'); MN = importlib.util.module_from_spec(_s); _s.loader.exec_module(MN)
Mesa, canta, F, N, SR = MN.Mesa, MN.canta, MN.F, MN.N, MN.SR
import numpy as np
from sinte import punteo, flauta, colchon, cuerdas, coro, bajo, pizz, campana, timbal, maraca, timpani, crash, platillo_inverso, respuesta_sala
TEMA = [('D4', 1.5), ('F4', .5), ('G4', 1), ('A4', 1), ('C5', 1.5), ('A4', .5), ('G4', 2), ('F4', 1), ('G4', .5), ('A4', .5), ('G4', 1), ('F4', .5), ('D4', .5), ('C4', 1), ('D4', 3)]          # 16 tiempos
RESP = [('A4', 1), ('C5', .5), ('D5', .5), ('F5', 1), ('D5', 1), ('C5', 1.5), ('A4', .5), ('G4', 2), ('A4', .5), ('C5', .5), ('A4', .5), ('G4', .5), ('F4', 1), ('G4', 1), ('D4', 4)]             # 16
KOTO = ['D3', 'A3', 'D4', 'F4', 'C3', 'G3', 'C4', 'G4', 'F3', 'C4', 'F4', 'A4', 'G3', 'D4', 'G4', 'A4']; GRAVE = ('D2', 'C2', 'F2', 'G2'); COL = (('D3', 'A3', 'D4'), ('C3', 'G3', 'C4'), ('F3', 'A3', 'C4'), ('G3', 'D4', 'G4'))
def cuenco(M, t, v=.10, n='D3'): [M.pon(t, campana(F(n)*k, 4.0, .6), v*a, p) for k, a, p in ((1, 1, 0), (2.76, .22, -.3), (1.004, .7, .3))]
def koto(M, a, b, T, v=.30, doble=False):
    i = 0; t = a
    while t < b - .1:
        M.pon(t, punteo(F(KOTO[i % 16]), min(1.4, T*2.5), .65), v, -.25 + .5*((i*5) % 7)/7)
        if doble: M.pon(t + T/2, punteo(F(KOTO[(i + 2) % 16])*2, T, .5), v*.45, .3)
        t += T; i += 1
def suelo(M, a, b, T, v=.045, grave=.30):
    i = 0; t = a
    while t < b - .1: D = min(4*T, b - t); [M.pon(t, colchon(F(q), D, .5), v, p) for q, p in zip(COL[i % 4], (-.4, 0, .4))]; grave and M.pon(t, bajo(F(GRAVE[i % 4]), D*.9, .7), grave*.6); t += 4*T; i += 1
def tambores(M, a, b, T, v=.45, fuerte=False):
    P = ((0, 1.0, 62), (1.5, .5, 84), (2, .8, 62), (3, .55, 84), (3.5, .45, 96)) if not fuerte else ((0, 1.1, 58), (.75, .45, 92), (1, .6, 74), (1.5, .7, 84), (2, 1.0, 58), (2.5, .5, 92), (3, .75, 74), (3.25, .4, 100), (3.5, .6, 84), (3.75, .45, 110)); t = a
    while t < b - .05:
        for d, w, f in P:
            if t + d*T < b - .03: M.pon(t + d*T, timbal(f, .8), v*w, -.35 + (f - 58)/70)
        fuerte and [M.pon(t + k*T, maraca(.4), v*.28, .45) for k in (.5, 1.5, 2.5, 3.5) if t + k*T < b]; t += 4*T
def tema(cortes, total):
    """cortes: (fin de la presentación, empieza a correr, empieza la pelea, empiezan las emociones, empieza el cierre)."""
    P1, CO, PE, EM, PO = cortes; M = Mesa(total); T1 = 60/84
    cuenco(M, 0, .13); cuenco(M, P1, .07, 'A3'); suelo(M, 0, CO, T1, .050); koto(M, 2*T1, CO, T1, .26); canta(M, 4*T1, CO, T1, TEMA + RESP + TEMA, flauta, .20, 1, .1); tambores(M, P1 + 8*T1, CO, T1, .16)
    T2 = 60/120; suelo(M, CO, PE, T2, .045, .34); koto(M, CO, PE, T2, .26, True); tambores(M, CO, PE, T2, .34); canta(M, CO, PE, T2, RESP, flauta, .18, 1, .1); M.pon(PE - 1.4, platillo_inverso(1.4, .5), .15)
    T3 = 60/138; M.pon(PE, crash(.6), .13); cuenco(M, PE, .10); suelo(M, PE, EM, T3, .045, .42); koto(M, PE, EM, T3, .22, True); tambores(M, PE, EM, T3, .52, True); a = PE; L = 16*T3; k = 0; partes = [(TEMA, flauta, .20, 1), (RESP, cuerdas, .12, 0), (TEMA, punteo, .32, 1), (RESP, flauta, .18, 1), (TEMA, cuerdas, .13, 1)]
    while a < EM - .5: q, ins, v, oc = partes[k % 5]; canta(M, a, min(EM, a + L), T3, q, ins, v, oc, .1); k % 2 and canta(M, a, min(EM, a + L), T3, q, pizz, .15, oc + 1, -.3, .5); M.pon(a, timpani(F('D2'), .8), .24); a += L; k += 1
    T4 = 60/100; cuenco(M, EM, .09); koto(M, EM, PO, T4, .16); canta(M, EM, PO, T4, TEMA + RESP + TEMA, pizz, .30, 1, .1, .6); canta(M, EM + 16*T4, PO, T4, RESP + TEMA, flauta, .13, 1, -.1, .7); tambores(M, EM, PO, T4, .12)
    T5 = 60/80; M.pon(PO, crash(.5), .09); cuenco(M, PO, .13); suelo(M, PO, total - .8, T5, .065); koto(M, PO, total - 1, T5, .24); canta(M, PO, total - .8, T5, TEMA, flauta, .21, 1); [M.pon(PO, coro(F(n), min(6, total - PO - .3), .6), .05, p) for n, p in (('D3', -.4), ('A3', .4), ('F4', 0))]; cuenco(M, total - 1.4, .12)
    from scipy.signal import fftconvolve; h = np.asarray(respuesta_sala(2.4, .6)); h = h if h.ndim == 2 else np.stack([h, h], 1); h = h/np.sqrt((h**2).sum(0).max()); w = np.stack([fftconvolve(M.x[:, c], h[:, c])[:len(M.x)] for c in (0, 1)], 1); return (M.x + .28*w)[:N(total)]
