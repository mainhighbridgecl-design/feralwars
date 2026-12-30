"""musica.py: el tema del Angora clérigo, música propia. La tarde en el jardín de tulipanes, en re hicaz (re mi♭ fa♯ sol la si♭ do): un saz punteado que va y viene, la lámpara que tintinea y una flauta de
caña. En la pelea entran la darbuka, los panderos y las cuerdas; en las emociones queda el saz con pizzicatos, y al final vuelve el tema con coro."""
import os, sys, math, importlib.util
_H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [_H + '/audio']
_s = importlib.util.spec_from_file_location('musica_negro', _H + '/negro_pelicula/musica.py'); MN = importlib.util.module_from_spec(_s); _s.loader.exec_module(MN)
Mesa, canta, F, N, SR = MN.Mesa, MN.canta, MN.F, MN.N, MN.SR
import numpy as np
from sinte import punteo, flauta, colchon, cuerdas, coro, bajo, pizz, campana, timbal, maraca, pandero, timpani, crash, platillo_inverso, respuesta_sala
TEMA = [('A4', 1.5), ('Bb4', .5), ('A4', .5), ('G4', .5), ('F#4', 1), ('G4', .5), ('A4', .5), ('G4', .5), ('F#4', .5), ('Eb4', 1), ('D4', 1), ('F#4', .5), ('G4', .5), ('A4', 1), ('C5', .5), ('Bb4', .5), ('A4', 1), ('G4', .5), ('F#4', .5), ('Eb4', .5), ('F#4', .5), ('D4', 2)]          # 16 tiempos
RESP = [('D5', 1.5), ('C5', .5), ('Bb4', .5), ('A4', .5), ('Bb4', 1), ('C5', .5), ('D5', .5), ('Eb5', .5), ('D5', .5), ('C5', 1), ('A4', 1), ('Bb4', .5), ('A4', .5), ('G4', 1), ('A4', .5), ('G4', .5), ('F#4', 1), ('G4', .5), ('F#4', .5), ('Eb4', .5), ('F#4', .5), ('D4', 2)]             # 16
SAZ = ['D3', 'A3', 'D4', 'F#4', 'G3', 'D4', 'G4', 'Bb4', 'C3', 'G3', 'Eb4', 'G4', 'D3', 'A3', 'F#4', 'A4']; GRAVE = ('D2', 'G2', 'C2', 'D2'); COL = (('D3', 'F#3', 'A3'), ('D3', 'G3', 'Bb3'), ('C3', 'Eb3', 'G3'), ('D3', 'F#3', 'A3'))
F0 = F
def F(n): return F0(n) if len(n) < 3 or n[1] != 'b' else F0({'B': 'A#', 'E': 'D#'}[n[0]] + n[2])
canta_ = canta
def canta(M, a, b, T, L, *r): return canta_(M, a, b, T, [({'Bb': 'A#', 'Eb': 'D#'}[n[:2]] + n[2:] if 'b' in n else n, d) for n, d in L], *r)
def lampara(M, t, v=.10, n='D5'): [M.pon(t + d, campana(F(n)*k, 3.0, .7), v*a, p) for k, a, p, d in ((1, 1, 0, 0), (1.5, .55, -.4, .09), (2, .5, .4, .17), (2.76, .2, 0, 0))]
def cuerda(n, d, v=1.0):
    """Una cuerda doble del saz: dos punteos apenas desafinados."""
    a, b = punteo(F(n), d, .75), punteo(F(n)*2.004, d, .55); m = min(len(a), len(b)); return (a[:m] + .45*b[:m])*v
def saz(M, a, b, T, v=.30, doble=False):
    i = 0; t = a
    while t < b - .1:
        M.pon(t, cuerda(SAZ[i % 16], T*1.6), v*.60*(1.15 if i % 4 == 0 else 1), -.28); M.pon(t + T/2, cuerda(SAZ[(i + 2) % 16], T), v*.36, -.05); i % 8 == 6 and M.pon(t + T/2, campana(F('D6'), 1.1, .5), v*.06, .45)
        if doble: M.pon(t + T*.75, cuerda(SAZ[(i + 1) % 16], T*.7), v*.30, .22)
        t += T; i += 1
def suelo(M, a, b, T, v=.045, grave=.30):
    i = 0; t = a
    while t < b - .1: D = min(4*T, b - t); [M.pon(t, colchon(F(q), D, .5), v, p) for q, p in zip(COL[i % 4], (-.4, 0, .4))]; grave and M.pon(t, bajo(F(GRAVE[i % 4]), D*.9, .7), grave*.6); t += 4*T; i += 1
def darbuka(M, a, b, T, v=.45, fuerte=False):
    """Dum, tek y ka: el ritmo maksum (dum tek . tek dum . tek .)."""
    P = ((0, 1.0, 66), (.5, .5, 190), (1.5, .55, 190), (2, .85, 66), (3, .55, 190)) if not fuerte else ((0, 1.1, 60), (.5, .6, 200), (.75, .3, 250), (1.5, .65, 200), (2, 1.0, 60), (2.5, .35, 250), (3, .65, 200), (3.5, .4, 250), (3.75, .4, 250)); t = a
    while t < b - .05:
        for d, w, f in P:
            if t + d*T < b - .03: M.pon(t + d*T, timbal(f, .7 if f < 100 else .16), v*w*(1 if f < 100 else .7), -.25 if f < 100 else .28)
        fuerte and [M.pon(t + k*T, pandero(.5), v*.20, .45) for k in (1, 3) if t + k*T < b]; [M.pon(t + k*T, maraca(.3), v*.16, -.45) for k in (.5, 1.5, 2.5, 3.5) if t + k*T < b]; t += 4*T
def tema(cortes, total):
    """cortes: (fin de la presentación, empieza a correr, empieza la pelea, empiezan las emociones, empieza el cierre)."""
    P1, CO, PE, EM, PO = cortes; M = Mesa(total); T1 = 60/80
    lampara(M, 0, .11); lampara(M, P1, .07, 'A5'); suelo(M, 0, CO, T1, .050); saz(M, 2*T1, CO, T1, .30); canta(M, 4*T1, CO, T1, TEMA + RESP + TEMA, flauta, .20, 1, .1); darbuka(M, P1 + 8*T1, CO, T1, .15)
    T2 = 60/116; suelo(M, CO, PE, T2, .045, .34); saz(M, CO, PE, T2, .28, True); darbuka(M, CO, PE, T2, .32); canta(M, CO, PE, T2, RESP, flauta, .18, 1, .1); M.pon(PE - 1.4, platillo_inverso(1.4, .5), .15)
    T3 = 60/132; M.pon(PE, crash(.6), .13); lampara(M, PE, .09); suelo(M, PE, EM, T3, .045, .42); saz(M, PE, EM, T3, .24, True); darbuka(M, PE, EM, T3, .50, True); a = PE; L = 16*T3; k = 0; partes = [(TEMA, flauta, .20, 1), (RESP, cuerdas, .12, 0), (TEMA, punteo, .32, 1), (RESP, flauta, .18, 1), (TEMA, cuerdas, .13, 1)]
    while a < EM - .5: q, ins, v, oc = partes[k % 5]; canta(M, a, min(EM, a + L), T3, q, ins, v, oc, .1); k % 2 and canta(M, a, min(EM, a + L), T3, q, pizz, .15, oc + 1, -.3, .5); M.pon(a, timpani(F('D2'), .8), .24); a += L; k += 1
    T4 = 60/96; lampara(M, EM, .08); saz(M, EM, PO, T4, .20); canta(M, EM, PO, T4, TEMA + RESP + TEMA, pizz, .30, 1, .1, .6); canta(M, EM + 16*T4, PO, T4, RESP + TEMA, flauta, .13, 1, -.1, .7); darbuka(M, EM, PO, T4, .12)
    T5 = 60/76; M.pon(PO, crash(.5), .09); lampara(M, PO, .12); suelo(M, PO, total - .8, T5, .065); saz(M, PO, total - 1, T5, .28); canta(M, PO, total - .8, T5, TEMA, flauta, .21, 1); [M.pon(PO, coro(F(n), min(6, total - PO - .3), .6), .05, p) for n, p in (('D3', -.4), ('A3', .4), ('F#4', 0))]; lampara(M, total - 1.4, .11)
    from scipy.signal import fftconvolve; h = np.asarray(respuesta_sala(2.4, .6)); h = h if h.ndim == 2 else np.stack([h, h], 1); h = h/np.sqrt((h**2).sum(0).max()); w = np.stack([fftconvolve(M.x[:, c], h[:, c])[:len(M.x)] for c in (0, 1)], 1); return (M.x + .28*w)[:N(total)]
