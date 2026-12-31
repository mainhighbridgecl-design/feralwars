"""musica.py: el tema del Bobtail japonés, música propia. Escala miyako-bushi (mi fa la si do): un shamisén que pregunta, una flauta que responde y tambores grandes de fondo. En la pelea el
shamisén corre en semicorcheas con taikos; en las emociones queda en cuerdas pulsadas, y al final vuelve el tema con campanas y coro."""
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'negro_pelicula')]
import importlib.util as _u
_s = _u.spec_from_file_location('musica_negro', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'negro_pelicula', 'musica.py')); _m = _u.module_from_spec(_s); _s.loader.exec_module(_m)
from importlib import import_module
globals().update({k: v for k, v in vars(_m).items() if not k.startswith('__')})
TEMA = [('E4', 1.5), ('F4', .5), ('A4', 1), ('B4', 1), ('C5', 1), ('B4', .5), ('A4', .5), ('B4', 2), ('E5', 1.5), ('C5', .5), ('B4', 1), ('A4', 1), ('F4', .5), ('A4', .5), ('F4', 1), ('E4', 2)]          # 16
RESP = [('B4', 1), ('C5', .5), ('E5', .5), ('F5', 1), ('E5', 1), ('C5', .5), ('B4', .5), ('C5', 1), ('B4', 2), ('A4', 1), ('B4', .5), ('A4', .5), ('F4', 1), ('A4', 1), ('F4', .5), ('E4', .5), ('F4', 1), ('E4', 2)]        # 16
BAJO = ['E2', 'E2', 'A2', 'B2', 'E2', 'E2', 'F2', 'B2', 'A2', 'A2', 'C3', 'B2', 'F2', 'F2', 'B2', 'E2']
CORRE = ['E4', 'E4', 'F4', 'E4', 'A4', 'E4', 'B4', 'E4', 'C5', 'E4', 'B4', 'E4', 'A4', 'F4', 'E4', 'F4']
taiko = lambda f, v: timbal(f, v)
def tambores(M, a, b, T, v=.4, fuerte=0):
    P = {0: (((0, 62, 1.0), (2.5, 78, .45), (3, 78, .6)),), 1: (((0, 58, 1.0), (.75, 78, .5), (1.5, 78, .6), (2, 62, .9), (2.75, 82, .45), (3, 82, .6), (3.5, 82, .7)),)}[fuerte][0]; t = a; i = 0
    while t < b - .05:
        for d, f, k in P:
            if t + d*T < b - .02: M.pon(t + d*T, taiko(f, .85), v*k, -.2 if f < 70 else .3)
        for d in (1, 3): t + d*T < b and M.pon(t + d*T, caja(.2)[:int(.03*SR)]*np.linspace(1, 0, int(.03*SR)), v*.5, .4)          # el palito de madera
        if i % 4 == 3 and fuerte: [t + (3 + q*.25)*T < b and M.pon(t + (3 + q*.25)*T, taiko(92 + 8*q, .7), v*(.5 + .12*q), -.3 + .2*q) for q in range(4)]
        t += 4*T; i += 1
def graves(M, a, b, T, v=.3):
    i = 0; t = a
    while t < b - .1: M.pon(t, pizz(F(BAJO[i % 16]), .8, .7), v, -.1); (i % 4 == 0) and [M.pon(t, colchon(F(q), min(4*T, b - t), .45), v*.13, p) for q, p in (('E3', -.4), ('B3', .4), ('A3' if i % 8 else 'F3', 0))]; t += T; i += 1
def corre(M, a, b, T, v=.12):
    i = 0; t = a
    while t < b - .05: M.pon(t, punteo(F(CORRE[i % 16]), .22, .7 if i % 4 else 1.0), v*(1.0 if i % 4 == 0 else .62), -.35); t += T/2; i += 1
def tema(cortes, total):
    P1, CO, PE, EM, PO = cortes; M = Mesa(total); T1 = 60/88
    graves(M, 0, CO, T1, .30); tambores(M, 4*T1, CO, T1, .30); M.pon(0, taiko(55, 1.0), .5); canta(M, .6, CO, T1, TEMA + RESP + TEMA + RESP + TEMA + RESP, punteo, .24, 0, .1); canta(M, P1, CO, T1, RESP + TEMA + RESP + TEMA + RESP, flauta, .095, 1, -.25, .96)
    T2 = 60/126; graves(M, CO, PE, T2, .30); tambores(M, CO, PE, T2, .42, 1); corre(M, CO, PE, T2, .12); canta(M, CO, PE, T2, TEMA, flauta, .13, 1); M.pon(PE - 1.4, platillo_inverso(1.4, .5), .16)
    T3 = 60/144; M.pon(PE, crash(.6), .14); graves(M, PE, EM, T3, .34); tambores(M, PE, EM, T3, .50, 1); corre(M, PE, EM, T3, .13); a = PE; L = 16*T3; k = 0; partes = [(TEMA, flauta, .15, 1), (RESP, cuerdas, .13, 0), (TEMA, metal, .11, 0), (RESP, flauta, .15, 1), (TEMA, punteo, .28, 0), (RESP, metal, .10, 0)]
    while a < EM - .5: q, ins, v, oc = partes[k % 6]; canta(M, a, min(EM, a + L), T3, q, ins, v, oc, .15); M.pon(a, timpani(F('E2'), .8), .22); a += L; k += 1
    T4 = 60/96; graves(M, EM, PO, T4, .22); canta(M, EM, PO, T4, TEMA + RESP + TEMA, punteo, .24, 0, .1, .8); canta(M, EM + 16*T4, PO, T4, RESP + TEMA, flauta, .09, 1, -.2)
    T5 = 60/84; M.pon(PO, crash(.5), .09); graves(M, PO, total - 1.5, T5, .32); tambores(M, PO, total - 1.5, T5, .38); canta(M, PO, total - 1.5, T5, TEMA, flauta, .13, 1); canta(M, PO, total - 1.5, T5, TEMA, punteo, .22, 0, .2); canta(M, PO, total - 1.5, T5, TEMA, campana, .035, 1, -.3); [M.pon(PO, coro(F(n), min(6, total - PO - .5), .6), .045, p) for n, p in (('E3', -.4), ('B3', .4), ('A3', 0))]; [M.pon(total - 1.5 + .07*j, punteo(F(n), 2.2, .8), .15, -.4 + .15*j) for j, n in enumerate(('E2', 'B2', 'E3', 'A3', 'B3', 'E4'))]; M.pon(total - 1.5, taiko(55, 1.0), .5)
    from scipy.signal import fftconvolve; h = np.asarray(respuesta_sala(2.2, .5)); h = h if h.ndim == 2 else np.stack([h, h], 1); h = h/np.sqrt((h**2).sum(0).max()); w = np.stack([fftconvolve(M.x[:, c], h[:, c])[:len(M.x)] for c in (0, 1)], 1); return (M.x + .24*w)[:N(total)]
