"""El sonido de la Hiena Carroñera dentro del juego: juego/audio/efectos/hiena_carronera_<ataque o gesto>.ogg

    python3 herramientas/carronera_juego_sonido.py [nombre ...]          (correr antes carronera_juego.py: los tiempos salen de su tabla)

Son los mismos de sus videos (carronera_sonido.py) sin la música, corridos a la velocidad con que el juego hace cada ataque, con los golpes de tambor que
avisan. Salen sin lo que hacía el rival y sin el ruido del golpe: ese lo pone el juego solo si alcanzó (hiena_carronera_pega.ogg y hiena_carronera_golpazo.ogg).
"""
import json, os, sys
os.environ['CARRONERA_JUEGO'] = '1'
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import numpy as np
from sinte import SR, guardar
from ataques_monstruos import Reloj
import carronera_ataques2          # noqa: registra los ataques
import carronera_sonido as P, carronera_tecnicas as CT, carronera_clips2 as CL
from carronera_ataques import ATQ, IMP
SAL = os.path.join(RAIZ, 'juego/audio/efectos'); QUIEN = 'hiena_carronera'
nada = lambda *a, **k: np.zeros(SR//4); mix, pico, une_ = P.mix, P.pico, P.une_
T_ = {n: dict(dura=v[0]) for n, v in (*CL.CLIPS.items(), *ATQ.items())}; T_['_pega'] = dict(CL.MARCAS, **IMP)
porrazo, filo, olla, cacho, crac_, tela, tierra, madera, au_, grito, rrr, eh_ = P.porrazo, P.filo, P.olla, P.cacho, P.crac_, P.tela, P.tierra, P.madera, P.au_, P.grito, P.rrr, P.eh_
GOLPES = dict(pega=(lambda: pico(mix(porrazo(.7), cacho(1)*.35)), -8), golpazo=(lambda: pico(mix(porrazo(1.15), filo(.8)*.35, olla(.9)*.25)), -5),
    clava=(lambda: pico(mix(porrazo(.9), P.bum(.6)*.8, madera(260, .16)*.7, tela(.4)*.6)), -7), clonc=(lambda: pico(mix(cacho(0), olla(.95)*.6, madera(320, .10)*.7)), -7),
    quiebra=(lambda: pico(une_((crac_(), 0, 1.0), (madera(300, .16), .02, .8), (tela(.4), .06, .7), (porrazo(.7), .42, .8), (cacho(2), .46, .4), (cacho(3), .58, .3))), -6),
    herida1=(lambda: au_(280, .26), -9), herida2=(lambda: eh_(230, .20, .72), -9), alerta=(lambda: pico(mix(grito(.7, 225), rrr(.5, 110)*.4)), -8))
GESTOS = dict(te_vio=('Te_vio', -9), victoria=('Victoria', -9), muere=('Muerte', -7), **{'gesto_' + g.lower(): (g if g in T_ else g + '_loop', -13) for g in CT.CARRONERA['gestos']})
DE_ELLOS = {n: getattr(P, n) for n in ('chilla', 'chilla_largo', 'trapo', 'caida', 'porrazo', 'estira')}

def pista(clip, rel, desde, corta, cola=.7):
    """Todo lo que suena en un clip entre dos segundos suyos, a la velocidad de `rel`."""
    d0 = rel.real(desde); dura = rel.real(corta) - d0; y = np.zeros(int((dura + cola)*SR)); pega = clip in ATQ and clip != 'Estandarte'
    for n, f in DE_ELLOS.items(): setattr(P, n, nada if pega else f)          # en los ataques, sin el que los recibe
    def p(x, t, v=.5, lado=0.0, eco=.16):
        if not desde - .02 <= t <= corta + .1: return
        i = int(max(0.0, rel.real(max(t, desde)) - d0)*SR); x = np.asarray(x, float)*v; x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x
    P.efectos(p, clip, T_); k = int(.5*SR); y[-k:] *= np.linspace(1, 0, k)**1.5; return y*min(.85/max(np.abs(y).max(), 1e-6), 2.4)

if __name__ == '__main__':
    J = json.load(open(os.path.join(RAIZ, 'juego/datos/ataques_hiena_carronera.json'), encoding='utf-8'))[QUIEN]; D = CT.partes(); X = {n: (f()*.85, db) for n, (f, db) in GOLPES.items()}; q = sys.argv[1:]
    for n, a in J['ataques'].items():
        if not q or n in q: p = D.get(a['clip'], 0.0); X[n] = (pista(a['clip'], Reloj([(0.0 if i == 0 else t + p, v) for i, (t, v) in enumerate(a['ritmos'])]), p, a['corta'] + p), -8)
    for n, (c, db) in GESTOS.items():
        if not q or n in q: X[n] = (pista(c, Reloj([(0.0, 1.3 if c == 'Muerte' else 1.0)]), 0.0, min(T_[c]['dura'], 8.5 if c == 'Muerte' else 8.0 if c in ('Te_vio', 'Victoria') else 99)), db)
    ind = os.path.join(SAL, 'indice.json'); d = json.load(open(ind, encoding='utf-8'))
    for n, (x, db) in X.items():
        if q and n not in q: continue
        guardar(x, os.path.join(SAL, f'{QUIEN}_{n}.ogg')); d['volumen_db'][f'{QUIEN}_{n}'] = db; print(f'{QUIEN}_{n:18s} {len(x)/SR:5.2f} s  pico {np.abs(x).max():.2f}  rms {float(np.sqrt((x**2).mean())):.3f}  {db} dB')
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
