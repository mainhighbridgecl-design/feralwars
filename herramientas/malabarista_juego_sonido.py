"""El sonido de la Salamandra Malabarista dentro del juego: juego/audio/efectos/salamandra_malabarista_<ataque o gesto>.ogg

    python3 herramientas/malabarista_juego_sonido.py [nombre ...]          (correr antes trucos_juego.py salamandra_malabarista tabla: de ahí salen los tiempos)

Son los mismos de sus videos (malabarista_sonido.py) sin la canción, desde el segundo en que parte cada ataque en el juego. Salen sin lo que hacía el rival y
sin el ruido del golpe: ese lo pone el juego solo si alcanzó (_pega y _golpazo).
"""
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import numpy as np
from sinte import SR, guardar
from ataques_monstruos import Reloj
import malabarista_sonido as P, malabarista_clips as K
SAL = os.path.join(RAIZ, 'juego/audio/efectos'); QUIEN = 'salamandra_malabarista'; RIVAL = .24          # de qué lado sonaba el rival en los videos
T_ = {c.nombre: c.T for c in K.todos()}; LIBRE, IMP = P.libres()
class Golpe(np.ndarray): """Lo que suena al pegarle a alguien, o lo que hace el que lo recibe."""
def marcado(f): return lambda *a, **k: np.asarray(f(*a, **k), float).view(Golpe)
m = P.pico
GOLPES = dict(pega=(lambda: m(P.mix(P.porrazo(.6), P.flama()*.35)), -8), golpazo=(lambda: m(P.mix(P.porrazo(1.1), P.flama()*.7, P.bum(.5)*.35)), -5), herida1=(lambda: P.vz(560, 380, .20, 'ai', .45), -9), herida2=(lambda: P.vz(640, 460, .22, 'aa', .4), -9),
    alerta=(lambda: m(P.mix(P.oh__(430, .20, 1.6), P.foc(2, 1.1)*.4)), -8))

def pista(clip, rel, desde, hasta, ataque=False, cola=.5):
    """Todo lo que suena en un clip entre dos segundos suyos, a la velocidad de `rel`."""
    d0 = rel.real(desde); y = np.zeros(int((rel.real(hasta) - d0 + cola)*SR))
    def p(x, t, v=.5, lado=0.0, eco=.16):
        if not desde - .03 <= t <= hasta + .05 or v <= 0 or (ataque and isinstance(x, Golpe) and lado >= RIVAL - .01): return
        i = int(max(0.0, rel.real(max(t, desde)) - d0)*SR); x = np.asarray(x, float)*v; x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x
    P.efectos(p, clip, IMP.get(clip, []), T_[clip]); L = LIBRE.get(clip, []); S = type('S', (), dict(poner=staticmethod(p)))
    if clip not in ('Baila_loop', 'Muerte', 'Te_vio', 'Luz_roja'):          # mientras malabarea, un «tic» por corchea
        for a, b in ([(0, L[0][0]), (L[0][1], T_[clip])] if L else [(0, T_[clip])]):
            if b - a > .3: P.malabares(S, math.ceil(a/P.C8 - .01)*P.C8, b, .6)
    k = int(cola*SR); y[-k:] *= np.linspace(1, 0, k)**1.6; y = np.tanh(y*1.25)/1.25; return y*min(.85/max(np.abs(y).max(), 1e-6), 2.4)

if __name__ == '__main__':
    J = json.load(open(os.path.join(RAIZ, f'juego/datos/ataques_{QUIEN}.json'), encoding='utf-8'))[QUIEN]; q = sys.argv[1:]; X = {n: (f()*.85, db) for n, (f, db) in GOLPES.items()}
    GESTOS = dict(te_vio=('Te_vio', -9), victoria=('Victoria', -10), muere=('Muerte', -8), gesto_rabieta=('Rabieta', -10), **{'gesto_' + g.lower(): (g if g in T_ else g + '_loop', -14) for g in J['gestos'] if g != 'Saludo'})          # el saludo es mudo
    for n in ('chilla', 'chilla_largo', 'caida', 'porrazo', 'estrellas', 'uy_', 'clavas_', 'trapo'):
        if hasattr(P, n): setattr(P, n, marcado(getattr(P, n)))
    for n, (c, db) in GESTOS.items():
        if not q or n in q: X[n] = (pista(c, Reloj([(0.0, 1.15 if c == 'Muerte' else 1.0)]), 0.0, min(T_[c], 5.4 if c == 'Muerte' else 99)), db)
    for n, a in J['ataques'].items():
        if not q or n in q: p = float(a.get('parte', 0)); X[n] = (pista(a['clip'], Reloj([(0.0 if i == 0 else t + p, v) for i, (t, v) in enumerate(a['ritmos'])]), p, a['corta'] + p, True), -9)
    ind = os.path.join(SAL, 'indice.json'); d = json.load(open(ind, encoding='utf-8'))
    for n, (x, db) in X.items():
        if q and n not in q: continue
        guardar(x, os.path.join(SAL, f'{QUIEN}_{n}.ogg')); d['volumen_db'][f'{QUIEN}_{n}'] = db; print(f'{QUIEN}_{n:28s} {len(x)/SR:5.2f} s  pico {np.abs(x).max():.2f}  rms {float(np.sqrt((x**2).mean())):.3f}  {db} dB')
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
