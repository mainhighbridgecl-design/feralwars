"""musica.py: el tema del Mau, música propia. Una tonada de caza en la menor con el re sostenido de los oud (la si do re# mi fa# sol): cuerda pulsada y flauta al presentarlo,
tambores al galope en la pelea, pizzicatos en las emociones, y al final el tema entero con coro."""
import sys, math; sys.path[:0] = ['/home/user/gatos-vs-perros/herramientas/audio']
import numpy as np
from sinte import SR, nota, frec, punteo, flauta, clarinete, metal, cuerdas, colchon, coro, bajo, pizz, campana, timbal, pandero, maraca, caja, bombo, timpani, crash, platillo_inverso, respuesta_sala
F = lambda n: frec(nota(n)); N = lambda s: int(round(s*SR))
TEMA = [('A4', 1), ('E5', 1.5), ('D#5', .5), ('E5', .5), ('F#5', .5), ('G5', 1), ('F#5', .5), ('E5', .5), ('D#5', .5), ('C5', .5), ('B4', 1), ('C5', .5), ('D#5', .5), ('E5', 2), ('C5', .5), ('B4', .5), ('A4', 1), ('B4', .5), ('C5', .5), ('B4', .5), ('G4', .5), ('A4', 1)]        # 16 tiempos
RESP = [('A5', 1.5), ('G5', .5), ('F#5', .5), ('G5', .5), ('E5', 1), ('F#5', 1), ('E5', .5), ('D#5', .5), ('E5', 2), ('G5', .5), ('F#5', .5), ('E5', .5), ('D#5', .5), ('C5', 1), ('B4', 1), ('C5', .5), ('D#5', .5), ('B4', 1), ('A4', 2)]        # 16
BAJO = ['A2', 'A2', 'E3', 'E3', 'C3', 'C3', 'G2', 'A2']                                                                # uno cada dos tiempos
ARP = {'A': ('A3', 'E4', 'A4', 'C5'), 'E': ('E4', 'G4', 'B4', 'E5'), 'C': ('C4', 'E4', 'G4', 'C5'), 'G': ('G3', 'B3', 'E4', 'G4')}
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
def acomp(M, a, b, T, v=.10, arpa=True, bj=.16, col=.06):
    i = 0; t = a
    while t < b - .1:
        n = BAJO[i % 8]; M.pon(t, bajo(F(n), min(2*T, b - t)*.95, .8), bj)
        if col and i % 2 == 0: [M.pon(t, colchon(F(q), min(4*T, b - t), .6), col, p) for q, p in zip(ARP[n[0]][:3], (-.5, 0, .5))]
        if arpa:
            for k in range(4):
                if t + k*T/2 < b - .05: M.pon(t + k*T/2, punteo(F(ARP[n[0]][(k*3 + i) % 4]), .9, .7), v, -.35 + .2*k)
        t += 2*T; i += 1
def tambor(M, a, b, T, v=.5, fuerte=False):
    """Maqsum: dum tek · tek dum · tek ·, con redobles."""
    PA = [(0, 'D'), (.5, 'T'), (1.5, 'T'), (2, 'D'), (3, 'T')] + ([(1, 't'), (2.5, 't'), (3.5, 't'), (3.75, 't')] if fuerte else [(3.5, 't')]); c = 0; t = a
    while t < b - .05:
        for p, k in PA:
            u = t + p*T
            if u >= b - .05: continue
            if k == 'D': M.pon(u, timbal(82, .95), v*.62); M.pon(u, bombo(.8), v*(.42 if fuerte else .16))
            else: M.pon(u, timbal(210, .7), v*(.42 if k == 'T' else .22), .25); M.pon(u, pandero(.5), v*(.20 if k == 'T' else .10), -.3)
        if fuerte and c % 4 == 3: [M.pon(t + 3*T + j*T/6, timbal(150 + 14*j, .6), v*.28, -.2 + .1*j) for j in range(6)]
        t += 4*T; c += 1
def galope(M, a, b, T, v=.3):
    t = a
    while t < b - .05: [M.pon(t + q*T, pandero(.5), v*(.55 if q else 1.0), .4) for q in (0, .5, .75) if t + q*T < b - .05]; t += T
def tema(cortes, total):
    """cortes: (fin de la presentación, empieza a correr, empieza la pelea, empiezan las emociones, empieza el porte)."""
    P1, CO, PE, EM, PO = cortes; M = Mesa(total); T1 = 60/88
    [M.pon(.05*j, punteo(F(n), 2.4, .8), .16, -.3 + .15*j) for j, n in enumerate(('A2', 'E3', 'A3', 'C4', 'E4'))]; acomp(M, 0, CO, T1, .13, col=.045); canta(M, 2*T1, P1, T1, TEMA, flauta, .15, 0, .1); canta(M, P1, CO, T1, TEMA + RESP, punteo, .26, 0, -.15); canta(M, P1 + 16*T1, CO, T1, RESP + TEMA, flauta, .10, 0, .2); tambor(M, P1, CO, T1, .30)
    T2 = 60/132; acomp(M, CO, PE, T2, .14, col=.05); tambor(M, CO, PE, T2, .55); galope(M, CO, PE, T2, .16); canta(M, CO, PE, T2, TEMA, clarinete, .13); M.pon(PE - 1.4, platillo_inverso(1.4, .5), .16)
    T3 = 60/138; M.pon(PE, crash(.6), .15); tambor(M, PE, EM, T3, .72, True); galope(M, PE, EM, T3, .18); t = PE; i = 0; OS = ('A2', 'A3', 'E3', 'A2', 'C3', 'B2', 'G2', 'B2')
    while t < EM - .05: M.pon(t, pizz(F(OS[i % 8]), .22, .8), .28, -.3); M.pon(t, cuerdas(F(OS[i % 8])*2, .18, .7), .08, .3); t += T3/2; i += 1
    a = PE; L = 16*T3; partes = [(TEMA, metal, .12, -1), (RESP, cuerdas, .11, 0), (TEMA, punteo, .30, 0), (RESP, flauta, .13, 0)]; k = 0
    while a < EM - .5: q, ins, v, oc = partes[k % 4]; canta(M, a, min(EM, a + L), T3, q, ins, v, oc, .1); [M.pon(a + j*8*T3, colchon(F(n), 8*T3, .6), .045) for j in range(2) for n in (('A2', 'E3', 'A3') if j == 0 else ('C3', 'G3', 'C4')) if a + j*8*T3 < EM - .5]; a += L; k += 1
    [M.pon(PE + j*8*T3, timpani(F('A2'), .8), .22) for j in range(int((EM - PE)/(8*T3)))]
    T4 = 60/104; acomp(M, EM, PO, T4, .12, col=0, bj=.13); canta(M, EM, PO, T4, [(n, d/2) for n, d in TEMA + RESP], pizz, .30, 0, .1, .7); canta(M, EM + 16*T4, PO, T4, [(n, d/2) for n, d in TEMA + RESP], clarinete, .10, 0, -.1, .7); tambor(M, EM, PO, T4, .22)
    T5 = 60/88; M.pon(PO, crash(.5), .10); acomp(M, PO, total - 1.2, T5, .13, col=.07); canta(M, PO, total - 1.4, T5, TEMA, flauta, .15); canta(M, PO, total - 1.4, T5, TEMA, cuerdas, .07, -1, -.2); [M.pon(PO, coro(F(n), min(6, total - PO - .5), .6), .05, p) for n, p in (('A3', -.4), ('E4', .4), ('C4', 0))]; [M.pon(total - 1.4 + .07*j, punteo(F(n), 2.2, .8), .15, -.4 + .15*j) for j, n in enumerate(('A2', 'E3', 'A3', 'C4', 'E4', 'A4'))]
    from scipy.signal import fftconvolve; h = np.asarray(respuesta_sala(1.8, .5)); h = h if h.ndim == 2 else np.stack([h, h], 1); h = h/np.sqrt((h**2).sum(0).max()); w = np.stack([fftconvolve(M.x[:, c], h[:, c])[:len(M.x)] for c in (0, 1)], 1); return (M.x + .20*w)[:N(total)]
