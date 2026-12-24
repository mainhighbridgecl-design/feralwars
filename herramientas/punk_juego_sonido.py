"""El sonido de la Hiena Punk dentro del juego: juego/audio/efectos/hiena_punk_<ataque o gesto>.ogg

    python3 herramientas/punk_juego_sonido.py [nombre ...]          (correr antes punk_juego.py: los tiempos salen de su tabla)

Son los mismos de sus videos (punk_sonido.py) sin la música, corridos a la velocidad con que el juego hace cada ataque. Salen sin lo que hacía el rival y
sin el ruido del golpe: ese lo pone el juego solo si alcanzó, con hiena_punk_pega.ogg y hiena_punk_golpazo.ogg.
"""
import json, os, sys
os.environ['PUNK_JUEGO'] = '1'
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import numpy as np
from sinte import SR, guardar
from ataques_monstruos import Reloj
import punk_sonido as P, punk_tecnicas as PT, punk_clips as CL
from punk_ataques import ATQ, IMP
SAL = os.path.join(RAIZ, 'juego/audio/efectos'); QUIEN = 'hiena_punk'
nada = lambda *a, **k: np.zeros(SR//4)
T_ = {n: dict(dura=v[0]) for n, v in (*CL.CLIPS.items(), *ATQ.items())}; T_['_pega'] = dict(CL.MARCAS, **IMP)
porrazo, plop, plaf, risa, yip, ay, grrr, clanc = P.porrazo, P.plop, P.plaf, P.risa_h, P.yip, P.ay_, P.grrr, P.clanc
GOLPES = dict(pega=(lambda: P.pico(P.mix(porrazo(.6), clanc(1.1)*.35)), -8), golpazo=(lambda: P.pico(P.mix(porrazo(1.0), clanc(.8)*.45)), -5), plop=(lambda: P.pico(P.mix(plop(), plaf(.4)*.7)), -6),
    herida1=(lambda: ay(470, .26), -9), herida2=(lambda: yip(560, .16, .7), -9), alerta=(lambda: risa(5, 440), -8))
GESTOS = dict(te_vio=('Te_vio', -9), victoria=('Victoria', -9), muere=('Muerte', -7), **{'gesto_' + g.lower(): (g if g in T_ else g + '_loop', -13) for g in PT.PUNK['gestos']})

def sin_rival():
    for n in ('chilla', 'chilla_largo', 'trapo', 'caida', 'porrazo'): setattr(P, n, nada)
def pista(clip, rel, desde, corta, cola=.7):
    """Todo lo que suena en un clip entre dos segundos suyos, a la velocidad de `rel`."""
    d0 = rel.real(desde); dura = rel.real(corta) - d0; y = np.zeros(int((dura + cola)*SR))
    def p(x, t, v=.5, lado=0.0, eco=.16):
        if not desde - .02 <= t <= corta + .1 or clip == 'Globo_de_chicle' and abs(t - IMP[clip][0]) < .08: return          # (el globo revienta cuando llega: hiena_punk_plop)
        i = int(max(0.0, rel.real(max(t, desde)) - d0)*SR); x = np.asarray(x, float)*v; x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x
    P.efectos(p, clip, T_); k = int(.5*SR); y[-k:] *= np.linspace(1, 0, k)**1.5; return y*min(.85/max(np.abs(y).max(), 1e-6), 2.4)

if __name__ == '__main__':
    J = json.load(open(os.path.join(RAIZ, 'juego/datos/ataques_hiena_punk.json'), encoding='utf-8'))[QUIEN]; D = PT.partes(); X = {n: (f()*.85, db) for n, (f, db) in GOLPES.items()}; sin_rival(); q = sys.argv[1:]
    for n, a in J['ataques'].items(): p = D.get(a['clip'], 0.0); X[n] = (pista(a['clip'], Reloj([(0.0 if i == 0 else t + p, v) for i, (t, v) in enumerate(a['ritmos'])]), p, a['corta'] + p), -8)
    for n, (c, db) in GESTOS.items(): X[n] = (pista(c, Reloj([(0.0, 1.15 if c == 'Muerte' else 1.0)]), 0.0, min(T_[c]['dura'], 5.0 if c == 'Muerte' else 99)), db)
    ind = os.path.join(SAL, 'indice.json'); d = json.load(open(ind, encoding='utf-8'))
    for n, (x, db) in X.items():
        if q and n not in q: continue
        guardar(x, os.path.join(SAL, f'{QUIEN}_{n}.ogg')); d['volumen_db'][f'{QUIEN}_{n}'] = db; print(f'{QUIEN}_{n:18s} {len(x)/SR:5.2f} s  pico {np.abs(x).max():.2f}  rms {float(np.sqrt((x**2).mean())):.3f}  {db} dB')
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
