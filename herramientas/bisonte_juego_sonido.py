"""El sonido del Bisonte Blindado dentro del juego: juego/audio/efectos/bisonte_blindado_<ataque o gesto>.ogg

    python3 herramientas/bisonte_juego_sonido.py [nombre ...]          (correr antes bisonte_juego.py: los tiempos salen de su tabla)

Son los mismos de sus videos (bisonte_sonido.py) sin la música, corridos a la velocidad con que el juego hace cada ataque. Salen sin lo que hacía el rival y
sin el ruido del golpe: ese lo pone el juego solo si alcanzó, con bisonte_blindado_pega.ogg y bisonte_blindado_golpazo.ogg.
"""
import json, os, sys
os.environ['BISONTE_JUEGO'] = '1'
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import numpy as np
from sinte import SR, guardar
from ataques_monstruos import Reloj
import bisonte_sonido as S, bisonte_tecnicas as BT, bisonte_clips as CL
from bisonte_ataques import ATQ, IMP
SAL = os.path.join(RAIZ, 'juego/audio/efectos'); QUIEN = 'bisonte_blindado'
nada = lambda *a, **k: np.zeros(SR//4)
T_ = {n: dict(dura=v[0]) for n, v in (*CL.CLIPS.items(), *ATQ.items())}; T_['_pega'] = dict(CL.MARCAS, **IMP)
porrazo, tonk, coco, ay, oh, bufa, orden = S.porrazo, S.tonk, S.coco, S.ay, S.oh, S.bufa, S.orden
GOLPES = dict(pega=(lambda: S.pico(S.mix(porrazo(.7), tonk(1.1)*.4)), -8), golpazo=(lambda: S.pico(S.mix(porrazo(1.1), tonk(.85)*.75)), -5), herida1=(lambda: ay(150, .30), -9), herida2=(lambda: oh(132, .20, 1.4), -9), alerta=(lambda: S.une_((bufa(.34), 0, 1), (orden(3, 1.1), .22, .5)), -8))
GESTOS = dict(te_vio=('Te_vio', -9), victoria=('Victoria', -9), muere=('Muerte', -7), choque=('Se_estrella', -8), **{'gesto_' + g.lower(): (g, -13) for g in BT.BISONTE['gestos']})
CON_PARED = {'Rompesuelo', 'Pisoton', 'Planchazo', 'Se_estrella'}          # ahí el que retumba es el piso o el muro, pegue o no

def sin_rival():
    for n in ('chilla', 'chilla_largo', 'trapo', 'caida', 'porrazo', 'boing'): setattr(S, n, nada)
def pista(clip, rel, desde, corta, cola=.7):
    """Todo lo que suena en un clip entre dos segundos suyos, a la velocidad de `rel`. En un ataque, lo que cae justo en el golpe se calla: lo pone el juego si alcanzó."""
    d0 = rel.real(desde); dura = rel.real(corta) - d0; y = np.zeros(int((dura + cola)*SR)); I = IMP.get(clip, ()) if clip not in CON_PARED else ()
    if clip in ('Muro', 'Bramido', 'Lazo_de_lana', 'Resoplido'): I = ()
    def p(x, t, v=.5, lado=0.0, eco=.16):
        if not desde - .02 <= t <= corta + .1: return
        if v >= .5 and any(abs(t - h) < .012 for h in (I[2:] if clip == 'Embestida' else I)): v *= .30
        i = int(max(0.0, rel.real(max(t, desde)) - d0)*SR); x = np.asarray(x, float)*v; x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x
    S.efectos(p, clip, T_); k = int(.5*SR); y[-k:] *= np.linspace(1, 0, k)**1.5; return y*min(.85/max(np.abs(y).max(), 1e-6), 2.4)

if __name__ == '__main__':
    J = json.load(open(os.path.join(RAIZ, 'juego/datos/ataques_bisonte_blindado.json'), encoding='utf-8'))[QUIEN]; D = BT.partes(); X = {n: (f()*.85, db) for n, (f, db) in GOLPES.items()}; sin_rival(); q = sys.argv[1:]
    for n, a in J['ataques'].items(): p = D.get(a['clip'], 0.0); X[n] = (pista(a['clip'], Reloj([(0.0 if i == 0 else t + p, v) for i, (t, v) in enumerate(a['ritmos'])]), p, a['corta'] + p), -8)
    for n, (c, db) in GESTOS.items():
        d = D.get(c, 0.0); v = dict(Muerte=1.25, Se_estrella=J['choque']['ritmo'], Te_vio=BT.BISONTE['sorpresa'][1]).get(c, 1.0); X[n] = (pista(c, Reloj([(0.0, v)]), d, min(T_[c]['dura'], 6.4 if c == 'Muerte' else 5.7 if c == 'Se_estrella' else 99)), db)
    ind = os.path.join(SAL, 'indice.json'); d = json.load(open(ind, encoding='utf-8'))
    for n, (x, db) in X.items():
        if q and n not in q: continue
        guardar(x, os.path.join(SAL, f'{QUIEN}_{n}.ogg')); d['volumen_db'][f'{QUIEN}_{n}'] = db; print(f'{QUIEN}_{n:26s} {len(x)/SR:5.2f} s  pico {np.abs(x).max():.2f}  rms {float(np.sqrt((x**2).mean())):.3f}  {db} dB')
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
