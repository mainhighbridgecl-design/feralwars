"""musica.py: el tema del Beagle rastreador, música propia. Una cacería de juguete en fa mayor, al trote (seis corcheas por compás): un cuerno que llama desde el bosque, un pizzicato que olfatea y un
pandero que trota. En la pelea se vuelve galope, con tambores, metales y cuerdas; en las emociones queda en marimba y pizzicatos, y al final vuelve la llamada con todos."""
import os, sys, math, importlib.util
_H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [_H + '/audio', _H]
_s = importlib.util.spec_from_file_location('musica_negro', _H + '/negro_pelicula/musica.py'); MN = importlib.util.module_from_spec(_s); _s.loader.exec_module(MN)
Mesa, F, N, SR, canta = MN.Mesa, MN.F, MN.N, MN.SR, MN.canta
import numpy as np
from sinte import flauta, clarinete, metal, colchon, cuerdas, coro, bajo, pizz, marimba, campana, timbal, maraca, pandero, timpani, crash, platillo_inverso, respuesta_sala
TEMA = [('F4', 2), ('F4', 1), ('A4', 2), ('C5', 1), ('C5', 3), ('A4', 3), ('D5', 2), ('C5', 1), ('A4', 2), ('C5', 1), ('G4', 3), ('C4', 3), ('F4', 2), ('F4', 1), ('A4', 2), ('C5', 1), ('F5', 3), ('D5', 3), ('C5', 2), ('A4', 1), ('G4', 2), ('A4', 1), ('F4', 6)]        # 8 compases de seis
RESP = [('D5', 2), ('C5', 1), ('A#4', 2), ('A4', 1), ('G4', 3), ('A#4', 3), ('C5', 2), ('A#4', 1), ('A4', 2), ('G4', 1), ('F4', 3), ('A4', 3), ('D5', 2), ('C5', 1), ('D5', 2), ('E5', 1), ('F5', 3), ('C5', 3), ('A#4', 2), ('A4', 1), ('G4', 2), ('E4', 1), ('F4', 6)]
fa, sib, do, rem = ('F2', 'A3', 'C4', 'F4'), ('A#1', 'A#3', 'D4', 'F4'), ('C2', 'G3', 'A#3', 'E4'), ('D2', 'A3', 'D4', 'F4'); BASE = {'T': (fa, fa, sib, do, fa, sib, do, fa), 'R': (sib, do, fa, rem, sib, fa, do, fa)}
def cuerno(f, dur, vel=.8):
    """El cuerno de caza: el metal, con el labio que llega de abajo y el bosque que lo devuelve."""
    y = np.array(metal(f, dur, vel), np.float32); k = min(len(y), N(.045)); y[:k] *= np.linspace(0, 1, k)**.6; return y
def llamada(M, t, v=.16, T=.16, eco=True):
    for k, (n, d, a) in enumerate((('C4', 0, .8), ('F4', 1, 1), ('F4', 2, .8), ('A4', 3, 1), ('C5', 4, 1.1))): M.pon(t + d*T, cuerno(F(n), T*(.9 if k < 4 else 7), .8), v*a, -.1); eco and M.pon(t + d*T + .42, cuerno(F(n), T*(.8 if k < 4 else 5), .4), v*a*.28, .6)
def trote(M, a, b, T, L, v=.30, galope=False, col=.04):
    i = 0; t = a
    while t < b - .1:
        c = L[i % 8]; M.pon(t, bajo(F(c[0]), T*2.6, .8), v*.95); M.pon(t + 3*T, bajo(F(c[0])*1.5, T*2.2, .7), v*.55) if t + 3*T < b else None
        for k, n, w in ((0, 1, .9), (2, 2, .6), (3, 3, .9), (5, 2, .6)):
            if t + k*T < b: M.pon(t + k*T, pizz(F(c[n]), .28, .7), v*.62*w, -.35 + .25*n)
        if galope: [M.pon(t + k*T, marimba(F(c[1 + k % 3])*2, .22, .5), v*.24, .35 - .12*k) for k in range(6) if t + k*T < b]
        if col: [M.pon(t, colchon(F(n), min(6*T, b - t), .5), col, p) for n, p in zip(c[1:], (-.5, 0, .5))]
        t += 6*T; i += 1
def patas(M, a, b, T, v=.4, fuerte=False):
    """Las pisadas: tac, tatá, tac, tatá."""
    P = ((0, 1.0, 74), (2, .45, 150), (3, .7, 110), (5, .45, 150)) if not fuerte else ((0, 1.15, 58), (1, .35, 160), (2, .6, 140), (3, .95, 74), (4, .35, 160), (5, .65, 140)); t = a
    while t < b - .05:
        for d, w, f in P:
            if t + d*T < b - .03: M.pon(t + d*T, timbal(f, .6), v*w, -.25 if f < 100 else .28)
        [M.pon(t + k*T, maraca(.35), v*.18, -.45) for k in (1, 2, 4, 5) if t + k*T < b]; M.pon(t + 3*T, pandero(.45), v*(.28 if fuerte else .16), .45) if t + 3*T < b else None; t += 6*T
def bosque(M, a, b, T, L, v=.05):
    i = 0; t = a
    while t < b - .3: D = min(6*T, b - t); c = L[i % 8]; [M.pon(t, coro(F(n), D, .5), v, p) for n, p in zip(c[1:], (-.5, 0, .5))]; t += 6*T; i += 1
def tema(cortes, total):
    """cortes: (fin de la presentación, empieza a correr, empieza la pelea, empiezan las emociones, empieza el cierre)."""
    P1, CO, PE, EM, PO = cortes; M = Mesa(total); T1 = 60/112/3*1.06; c8 = 48*T1
    llamada(M, .15, .17); bosque(M, 0, P1, T1, BASE['T'], .05); a = 1.4; k = 0
    while a < CO - .3: n = 'TR'[k % 2]; f = min(CO, a + c8); q = TEMA if n == 'T' else RESP; trote(M, a, f, T1, BASE[n], .28 if k else .22, col=.04); canta(M, a, f, T1, q, clarinete if k % 2 else cuerno, .17, 0, .1); k and canta(M, a, f, T1, q, marimba, .20, 0, -.25); a += c8; k += 1
    patas(M, P1, CO, T1, .16); llamada(M, CO - .9, .10, .14, False)
    T2 = 60/138/3*1.04; trote(M, CO, PE, T2, BASE['T'], .30, True); patas(M, CO, PE, T2, .32); canta(M, CO, PE, T2, TEMA, flauta, .18, 1, .1); M.pon(PE - 1.4, platillo_inverso(1.4, .5), .15)
    T3 = 60/156/3; M.pon(PE, crash(.6), .13); llamada(M, PE, .15, .13); patas(M, PE, EM, T3, .46, True); a = PE; L = 48*T3; k = 0; partes = (('T', cuerdas, .13, 0), ('R', metal, .12, 0), ('T', cuerno, .15, 0), ('R', clarinete, .18, 1), ('T', flauta, .16, 1), ('R', cuerdas, .13, 0))
    while a < EM - .5:
        n, ins, v, oc = partes[k % 6]; f = min(EM, a + L); q = TEMA if n == 'T' else RESP; trote(M, a, f, T3, BASE[n], .29, True, .04); canta(M, a, f, T3, q, ins, v, oc, .1); k % 2 and canta(M, a, f, T3, q, marimba, .18, 1, -.3); k % 3 == 2 and bosque(M, a, f, T3, BASE[n], .055); M.pon(a, timpani(F('F2'), .8), .24); a += L; k += 1
    T4 = 60/104/3; a = EM; k = 0
    while a < PO - .4: n = 'TR'[k % 2]; f = min(PO, a + 48*T4); q = TEMA if n == 'T' else RESP; trote(M, a, f, T4, BASE[n], .19, col=.03); canta(M, a, f, T4, q, pizz if k % 2 == 0 else marimba, .28, 1, .1, .6); k and canta(M, a, f, T4, q, flauta if n == 'R' else clarinete, .12, 1 if n == 'R' else 0, -.1, .8); a += 48*T4; k += 1
    T5 = 60/108/3*1.06; M.pon(PO, crash(.5), .09); llamada(M, PO, .17, .15); trote(M, PO + .9, total - .8, T5, BASE['T'], .27); canta(M, PO + .9, total - .8, T5, TEMA, cuerno, .16, 0, .1); canta(M, PO + .9, total - .8, T5, TEMA, cuerdas, .09, 1, -.2); bosque(M, PO, total - .4, T5, BASE['T'], .07); patas(M, PO + .9, total - .8, T5, .18); [M.pon(total - 1.3 + .05*i, campana(F(n), 2.4, .6), .07, -.3 + .2*i) for i, n in enumerate(('F5', 'A5', 'C6', 'F6'))]
    from scipy.signal import fftconvolve; h = np.asarray(respuesta_sala(2.2, .6)); h = h if h.ndim == 2 else np.stack([h, h], 1); h = h/np.sqrt((h**2).sum(0).max()); w = np.stack([fftconvolve(M.x[:, c], h[:, c])[:len(M.x)] for c in (0, 1)], 1); return (M.x + .26*w)[:N(total)]
