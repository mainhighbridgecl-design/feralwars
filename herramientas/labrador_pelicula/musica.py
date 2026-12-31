"""musica.py: el tema del Labrador brujo, música propia. Un vals cojo en re menor para el claro de los huesos: un xilófono de huesos que cojea, un clarinete grave que cuenta el cuento y un coro que
respira detrás. En la pelea el vals se pone a correr con tambores de cuero, timbales y metales; en las emociones queda en huesitos y pizzicatos, y al final vuelve el tema con el coro entero."""
import os, sys, math, importlib.util
_H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [_H + '/audio']
_s = importlib.util.spec_from_file_location('musica_negro', _H + '/negro_pelicula/musica.py'); MN = importlib.util.module_from_spec(_s); _s.loader.exec_module(MN)
Mesa, F, N, SR, canta = MN.Mesa, MN.F, MN.N, MN.SR, MN.canta
import numpy as np
from sinte import punteo, flauta, clarinete, metal, colchon, cuerdas, coro, bajo, pizz, marimba, campana, timbal, maraca, pandero, bombo, timpani, crash, platillo_inverso, respuesta_sala
TEMA = [('D4', 1), ('F4', .5), ('E4', .5), ('D4', 1), ('A4', 2), ('G#4', 1), ('A4', 1), ('F4', 1), ('D4', 1), ('C#4', 2), ('E4', 1), ('G4', 1), ('A#4', .5), ('A4', .5), ('G4', 1), ('F4', 2), ('E4', 1), ('E4', .5), ('F4', .5), ('E4', .5), ('D4', .5), ('C#4', 1), ('D4', 3)]        # 8 compases de tres
RESP = [('D5', 1.5), ('C#5', .5), ('D5', 1), ('A4', 2), ('F4', 1), ('A#4', 1.5), ('A4', .5), ('G4', 1), ('A4', 2), ('E4', 1), ('F4', 1), ('G4', 1), ('G#4', 1), ('A4', 1), ('D5', 1), ('F5', 1), ('E5', 1), ('C#5', 1), ('A4', 1), ('D5', 3)]
re, sol, la, sib = ('D2', 'A3', 'D4', 'F4'), ('G2', 'A#3', 'D4', 'G4'), ('A2', 'G3', 'C#4', 'E4'), ('A#1', 'A#3', 'D4', 'F4'); BASE = {'T': (re, re, re, la, sol, re, la, re), 'R': (re, re, sol, la, sib, re, la, re)}
def huesos(f, dur, vel=.8):
    """Un xilófono de huesos: madera seca y cortita, con el toc del golpe."""
    y = np.array(marimba(f*2, min(dur, .5), vel), np.float32); n = len(y); t = np.arange(n)/SR; y = y*np.exp(-t/.13); k = min(n, N(.012)); y[:k] += .5*np.random.RandomState(int(f)).normal(size=k)*np.exp(-np.arange(k)/(SR*.0025)); return y
def faroles(M, t, v=.10, n='D5'): [M.pon(t + d, campana(F(n)*k, 3.2, .7), v*a, p) for k, a, p, d in ((1, 1, 0, 0), (1.189, .5, -.45, .11), (1.5, .45, .45, .21), (2.83, .16, 0, .02))]
def vals(M, a, b, T, L, v=.30, corre=False, col=.05):
    """Bajo en el uno y huesos en el dos y el tres, con el tres un poquito atrasado: el vals cojea. corre: además, corcheas entre medio."""
    i = 0; t = a
    while t < b - .1:
        c = L[i % 8]; M.pon(t, bajo(F(c[0]), T*1.7, .8), v*.95); M.pon(t, pizz(F(c[0])*2, .3, .7), v*.40, -.2)
        for k, w, d in ((1, 1.0, 0), (2, .8, .07)):
            if t + (k + d)*T < b: [M.pon(t + (k + d)*T, huesos(F(n), .3, .6), v*.42*w, p) for n, p in zip(c[1:], (-.35, .05, .4))]
        if corre: [M.pon(t + k*T, huesos(F(c[1 + int(2*k) % 3])*2, .2, .5), v*.22, .35 - .25*k) for k in (.5, 1.5, 2.5) if t + k*T < b]
        if col: [M.pon(t, colchon(F(n), min(3*T, b - t), .5), col, p) for n, p in zip(c[1:], (-.5, 0, .5))]
        t += 3*T; i += 1
def cueros(M, a, b, T, v=.45, fuerte=False):
    P = ((0, 1.0, 62), (1.5, .45, 150), (2, .55, 118)) if not fuerte else ((0, 1.15, 56), (.5, .4, 150), (1, .55, 118), (1.5, .95, 62), (2, .55, 118), (2.5, .6, 150), (2.75, .4, 170)); t = a
    while t < b - .05:
        for d, w, f in P:
            if t + d*T < b - .03: M.pon(t + d*T, timbal(f, .75), v*w, -.25 if f < 100 else .28)
        [M.pon(t + k*T, maraca(.4), v*.20, -.45) for k in (.5, 1, 1.5, 2, 2.5) if t + k*T < b]; fuerte and M.pon(t + 2*T, pandero(.5), v*.20, .45); t += 3*T
def murmullo(M, a, b, T, L, v=.05):
    i = 0; t = a
    while t < b - .3: D = min(6*T, b - t); c = L[i % 8]; [M.pon(t, coro(F(n)/2, D, .55), v, p) for n, p in zip(c[1:], (-.5, 0, .5))]; t += 6*T; i += 2
def tema(cortes, total):
    """cortes: (fin de la presentación, empieza a correr, empieza la pelea, empiezan las emociones, empieza el cierre)."""
    P1, CO, PE, EM, PO = cortes; M = Mesa(total); T1 = 60/112; TR = BASE['T'] + BASE['R']; c8 = 24*T1
    faroles(M, 0, .12); murmullo(M, 0, P1, T1, BASE['T'], .055)
    a = 0; k = 0
    while a < CO - .3: n = 'TR'[k % 2]; f = min(CO, a + c8); vals(M, a, f, T1, BASE[n], .28 if k else .20, col=.045); canta(M, a, f, T1, TEMA if n == 'T' else RESP, clarinete, .19, 0, .1); k and canta(M, a, f, T1, TEMA if n == 'T' else RESP, huesos, .16, 0, -.2); a += c8; k += 1
    cueros(M, P1 + 6*T1, CO, T1, .16); faroles(M, P1, .07, 'A5')
    T2 = 60/168; vals(M, CO, PE, T2, BASE['T'], .30, True); cueros(M, CO, PE, T2, .34); canta(M, CO, PE, T2, TEMA, flauta, .18, 1, .1); M.pon(PE - 1.4, platillo_inverso(1.4, .5), .15)
    T3 = 60/184; M.pon(PE, crash(.6), .13); faroles(M, PE, .10); cueros(M, PE, EM, T3, .52, True); a = PE; L = 24*T3; k = 0; partes = (('T', metal, .12, 0), ('R', cuerdas, .12, 0), ('T', huesos, .34, 1), ('R', clarinete, .18, 0), ('T', cuerdas, .13, 1), ('R', metal, .11, 0))
    while a < EM - .5:
        n, ins, v, oc = partes[k % 6]; f = min(EM, a + L); q = TEMA if n == 'T' else RESP; vals(M, a, f, T3, BASE[n], .30, True, .045); canta(M, a, f, T3, q, ins, v, oc, .1); k % 2 and canta(M, a, f, T3, q, huesos, .16, 1, -.3); k % 3 == 2 and murmullo(M, a, f, T3, BASE[n], .06); M.pon(a, timpani(F('D2'), .8), .26); a += L; k += 1
    T4 = 60/126; faroles(M, EM, .08); a = EM; k = 0
    while a < PO - .4: n = 'TR'[k % 2]; f = min(PO, a + 24*T4); q = TEMA if n == 'T' else RESP; vals(M, a, f, T4, BASE[n], .19, col=.03); canta(M, a, f, T4, q, pizz, .30, 1, .1, .6); k and canta(M, a, f, T4, q, flauta if n == 'R' else clarinete, .13, 1 if n == 'R' else 0, -.1, .8); a += 24*T4; k += 1
    T5 = 60/104; M.pon(PO, crash(.5), .09); faroles(M, PO, .13); vals(M, PO, total - .8, T5, BASE['T'], .27); canta(M, PO, total - .8, T5, TEMA, clarinete, .20, 0, .1); canta(M, PO, total - .8, T5, TEMA, huesos, .18, 1, -.2); murmullo(M, PO, total - .4, T5, BASE['T'], .085); faroles(M, total - 1.4, .12)
    from scipy.signal import fftconvolve; h = np.asarray(respuesta_sala(2.6, .6)); h = h if h.ndim == 2 else np.stack([h, h], 1); h = h/np.sqrt((h**2).sum(0).max()); w = np.stack([fftconvolve(M.x[:, c], h[:, c])[:len(M.x)] for c in (0, 1)], 1); return (M.x + .30*w)[:N(total)]
