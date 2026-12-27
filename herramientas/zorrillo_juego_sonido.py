"""El sonido del Zorrillo Granadero dentro del juego: juego/audio/efectos/zorrillo_granadero_<ataque o gesto>.ogg

    python3 herramientas/zorrillo_juego_sonido.py [nombre ...]          (correr antes zorrillo_juego.py: los tiempos salen de su tabla)

Son los mismos de sus videos (zorrillo_sonido.py) sin la música, corridos a la velocidad con que el juego hace cada ataque. Salen sin lo que hacía el rival y
sin el ruido del golpe: ese lo pone el juego solo si alcanzó (_pega y _golpazo). Lo que pasa cuando él ya terminó tiene el suyo: la mina que pisan (_clic y
_salta) y la pared de fuego (_arde).
"""
import json, os, sys
os.environ['ZORRILLO_JUEGO'] = '1'
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import numpy as np
from sinte import SR, guardar
from ataques_monstruos import Reloj
import zorrillo_sonido as P, zorrillo_tecnicas as ZT, zorrillo_clips as CL
from zorrillo_ataques import ATQ, IMP
SAL = os.path.join(RAIZ, 'juego/audio/efectos'); QUIEN = 'zorrillo_granadero'; RIVAL = .22          # de qué lado sonaba el rival en los videos
T_ = {n: dict(dura=v[0]) for n, v in (*CL.CLIPS.items(), *ATQ.items())}; T_['_pega'] = CL.estados()
T_['Rafaga_del_tambor']['golpes'] = [(t + .24, 0, 0, 2.0, 1.0) for t in IMP['Rafaga_del_tambor'][:6]]
ULTIMO = {c: (IMP[c][0] if c in ('Culatazo', 'Aji_picante') else IMP[c][1]) for c in ATQ}          # cuándo cae lo último que él hace: después de eso, lo que suena al lado del rival es del rival
ULTIMO.update(Granadazo=IMP['Granadazo'][3], Aji_picante=IMP['Aji_picante'][1], Bomba_de_cebolla=IMP['Bomba_de_cebolla'][2], Huevo_podrido=IMP['Huevo_podrido'][2], El_calcetin=IMP['El_calcetin'][2], Mortero=IMP['Mortero'][5], Patada_a_la_granada=IMP['Patada_a_la_granada'][2], Rafaga_del_tambor=IMP['Rafaga_del_tambor'][5] + .24)

class Golpe(np.ndarray): """Lo que suena al pegarle a alguien, o lo que hace el que lo recibe."""
def marcado(f): return lambda *a, **k: np.asarray(f(*a, **k), float).view(Golpe)
m, pop, porrazo, trapo = P.pico, P.pop, P.porrazo, P.trapo
GOLPES = dict(pega=(lambda: m(P.mix(porrazo(.6), P.plaf(1.2)*.4)), -8), golpazo=(lambda: m(P.mix(porrazo(1.0), P.bum(.5)*.35)), -5), clic=(lambda: m(P.mix(P.clac(1000), P.en(.05, P.bip(2100, .16)*.6))), -7),
    salta=(lambda: m(P.mix(P.boing(240, 980, .30)*.7, P.bum(.9, 8), P.en(.05, P.eleva(.9))*.28)), -6), arde=(lambda: m(P.mix(P.flama()*.8, P.fuego(ZT.TB.DE['Aji_picante']['zona'] + .3)*.9)), -10),
    herida1=(lambda: P.ay(500, .24), -9), herida2=(lambda: P.ay(590, .17), -9), alerta=(lambda: m(P.mix(P.oh(330, .2, 1.4), P.en(.10, P.chi_susto())*.5)), -8))
GESTOS = dict(te_vio=('Te_vio', -9), victoria=('Victoria', -9), muere=('Muerte', -7), **{'gesto_' + g.lower(): (g if g in T_ else g + '_loop', -13) for g in ZT.ZORRILLO['gestos']})

def pista(clip, rel, corta, ataque=False, cola=.7):
    """Todo lo que suena en un clip hasta el segundo `corta`, a la velocidad de `rel`."""
    y = np.zeros(int((rel.real(corta) + cola)*SR))
    def p(x, t, v=.5, lado=0.0, eco=.16):
        if t > corta + .1: return
        if ataque and ((isinstance(x, Golpe) and lado not in (0.0, -.10)) or (lado == RIVAL and t > ULTIMO[clip] + .31 and not (clip == 'Boleadoras' and abs(t - IMP[clip][2]) < .06)) or (clip == 'Trinchera' and 1.9 < t < 4.6)): return
        i = int(max(0.0, rel.real(max(t, 0.0)))*SR); x = np.asarray(x, float)*v; x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x
    P.efectos(p, clip, T_); k = int(.5*SR); y[-k:] *= np.linspace(1, 0, k)**1.5; return y*min(.85/max(np.abs(y).max(), 1e-6), 2.4)

if __name__ == '__main__':
    J = json.load(open(os.path.join(RAIZ, 'juego/datos/ataques_zorrillo_granadero.json'), encoding='utf-8'))[QUIEN]; X = {n: (f()*.85, db) for n, (f, db) in GOLPES.items()}; q = sys.argv[1:]
    for n, (c, db) in GESTOS.items(): X[n] = (pista(c, Reloj([(0.0, 1.32 if c == 'Muerte' else 1.4 if c == 'Te_vio' else 1.0)]), min(T_[c]['dura'], 5.0 if c == 'Muerte' else 99)), db)
    for n in ('chilla', 'chilla_largo', 'trapo', 'caida', 'estrellas', 'porrazo', 'cachetada', 'coco', 'pata_', 'ras', 'boing', 'llora_', 'fuego'): setattr(P, n, marcado(getattr(P, n)))
    for n, a in J['ataques'].items(): X[n] = (pista(a['clip'], Reloj([(0.0 if i == 0 else t, v) for i, (t, v) in enumerate(a['ritmos'])]), a['corta'], True), -8)
    ind = os.path.join(SAL, 'indice.json'); d = json.load(open(ind, encoding='utf-8'))
    for n, (x, db) in X.items():
        if q and n not in q: continue
        guardar(x, os.path.join(SAL, f'{QUIEN}_{n}.ogg')); d['volumen_db'][f'{QUIEN}_{n}'] = db; print(f'{QUIEN}_{n:28s} {len(x)/SR:5.2f} s  pico {np.abs(x).max():.2f}  rms {float(np.sqrt((x**2).mean())):.3f}  {db} dB')
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
