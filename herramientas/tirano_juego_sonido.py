"""Los sonidos del Cocodrilo tirano para el juego: juego/audio/efectos/tirano_*.ogg y su volumen en indice.json.

    python3 herramientas/tirano_juego_sonido.py [nombre nombre]      sin nombres: todos

Son los mismos del video (tirano_sonido.py y tirano_ataques_sonido.py), cada ataque en un solo sonido y corrido igual que la animación en el
juego: PLAN tiene los mismos tramos que PLAN en juego3d/combate/cocodrilo_tirano.gd (desde, hasta, a qué velocidad va).
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tirano_ataques_sonido import *
import tirano_ataques_sonido as TA_
from tirano_clips import T_DOR
BASE = os.path.join(os.path.dirname(AQUI), 'juego', 'audio', 'efectos')

PLAN = dict(Mordida=[(0, .24, .36)], Coletazo=[(.10, .52, .55)], Tunda=[(0, .36, .42)], Sapazo=[(1.45, 1.80, .60)], Giro_muerte=[(0, .45, .50), (.62, 2.12, 1.40)], Burbuja=[(2.22, 3.72, 1.36)],
            Lluvia_sapos=[(.75, 1.10, .60)])
CONTACTO, DESPUES = .55, 1.15          # su remazo: cuándo llega el daño (dura_aviso x 0,55) y a qué velocidad termina
def tramos(n):
    """Segundo de la animación -> segundo de verdad. Lo que empieza justo antes de que cambie la velocidad (un silbido que termina en el golpe) va pegado al golpe."""
    q = PLAN.get(n, [])
    def w(t): return t + sum(max(0, min(t, b) - a)*(1/v - 1) for a, b, v in q)
    def f(t):
        for a, b, v in q:
            if v < 1 and b - .16 < t < b: return w(b) - (b - t)
        return w(t)
    return f
def golpe(t): return t*CONTACTO/.755 if t <= .755 else CONTACTO + (t - .755)/DESPUES
def a(r): return lambda t: t/r

class Corrida:
    """La mezcla del video, con los tiempos corridos."""
    def __init__(s, seg, f): s.Z = Mezcla(seg, False); s.f = f
    def poner(s, x, t, v=.5, pan=0.0, rev=.16): s.Z.poner(x, max(0.0, s.f(t)), v, pan*.3, min(rev, .22))
TA_.tumbo = lambda k=0: np.zeros(64)          # el muñeco de práctica no está
def hacer(que, seg, f):
    C = Corrida(f(seg) + 1.2, f); (TA_.efectos(C, que, 0.0, seg) if isinstance(que, str) else TS.efectos(C, que, 0.0, seg))
    ir = respuesta_sala(.7, .6, 9); x = sum(C.Z.seco[c] + .8*signal.oaconvolve(C.Z.envio[c], ir[c])[:C.Z.n] for c in range(2))/2; return cierra(paso_alto(x, 45))
def cierra(x):
    """Corta el silencio del final, lleva las partes fuertes a la misma altura y redondea los picos."""
    m = int(.03*SR); e = np.sqrt(np.convolve(x**2, np.ones(m)/m, 'same')); hay = np.nonzero(e > .012*e.max())[0]; x = x[:min(len(x), hay[-1] + int(.05*SR))]; b = int(.4*SR)
    fuerte = np.sqrt(max(np.mean(x[i:i + b]**2) for i in range(0, max(1, len(x) - b//2), b//4))); x = np.tanh(x*(.24/fuerte)/.86)*.86; k = min(len(x), int(.05*SR)); x[-k:] *= np.linspace(1, 0, k)**1.5; return x
def junta_(*capas): return cierra(np.pad(junto(*capas), (0, int(.1*SR))))
def duele(k): return lambda: junta_((0, cachetada(), .5), (0, pum(150, 60, .22), .45), (.02, ay(47 + 3*k), .9), (.05, chapas(k), .16))
def ronca_(): return junta_((.55, ronca(), 1), (3.15, ronca(), 1), (1.9, croac(120, .30, 71, .8), .14), (4.6, croac(170, .30, 74, .8), .14))
def paso_(): return junta_((0, pisoton(0, .9), 1), (.02, splat(.2, 1.1, 86), .25), (.04, jaula(), .10), (.32, pisoton(1, .9), .95), (.34, splat(.2, 1.2, 87), .22), (.10, paticas(.45, 6, 480), .16))
T = {n: d for n, d, *_ in __import__('tirano_ataques').CLIPS}; T = {n.replace('_loop', ''): d for n, d in T.items()}
def ataque(n): return lambda: hacer(n, T[n], golpe if n == 'Remazo' else tramos(n))
def escena(i, n, f=a(1.0)): return lambda: hacer(i, T[n], f)
JUEGO_ = {          # nombre: (cómo se hace, volumen en dB)
    **{'tirano_' + k: (ataque(n), db) for k, n, db in (('remazo', 'Remazo', -6), ('mordida', 'Mordida', -5), ('coletazo', 'Coletazo', -5), ('tunda', 'Tunda', -5), ('sapazo', 'Sapazo', -5), ('giro', 'Giro_muerte', -4), ('panzazo', 'Panzazo', -3),
        ('ira', 'Ira', -2), ('fauces', 'Fauces', -3), ('luciernagas', 'Luciernagas', -5), ('burbuja', 'Burbuja', -5), ('marea', 'Marea', -4), ('lluvia', 'Lluvia_sapos', -4), ('corona_pesada', 'Corona_pesada', -2))},
    'tirano_te_vio': (escena(9, 'Te_vio', a(1.15)), -6), 'tirano_celebra': (escena(18, 'Celebra'), -6), 'tirano_muere': (escena(19, 'Muerte', a(1.10)), -2),
    'tirano_corona': (escena(1, 'Corona'), -14), 'tirano_trono': (escena(2, 'Trono'), -13), 'tirano_cola': (escena(3, 'Se_les_cae'), -13), 'tirano_dentista': (escena(4, 'Dentista'), -14), 'tirano_ronca': (ronca_, -16),
    **{f'tirano_herido_{k + 1}': (duele(k), -10) for k in range(3)}, 'tirano_paso': (paso_, -17)}

if __name__ == '__main__':
    ind = os.path.join(BASE, 'indice.json'); d = json.load(open(ind, encoding='utf-8'))
    for n in sys.argv[1:] or JUEGO_:
        f, db = JUEGO_[n]; x = f(); guardar(x, os.path.join(BASE, n + '.ogg')); d['volumen_db'][n] = db; print('%-22s %.2f s  pico %.2f  rms %.3f  %d dB' % (n, len(x)/SR, np.abs(x).max(), float(np.sqrt((x**2).mean())), db), flush=True)
    with open(ind, 'w', encoding='utf-8') as q: json.dump(d, q, ensure_ascii=False, indent=1)
