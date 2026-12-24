"""El sonido de cada ataque del Sapo Ninja, el Lince Comando y el Halcón Piloto para el juego: juego/audio/efectos/<monstruo>_<ataque>.ogg

    python3 herramientas/tecnicas_sonido.py [monstruo] [ataque ...]

Son los mismos de sus videos (shinobi_sonido.py, comando_sonido.py, piloto_sonido.py), corridos a la velocidad con que el juego hace el ataque
(los `ritmos` de juego/datos/ataques_monstruos.json: correr antes ataques_monstruos.py). Salen sin lo que hacía el rival (chillidos de goma, el trapo al
caer) y sin el ruido del golpe: ese lo pone el juego solo si alcanzó, con <monstruo>_pega.ogg y <monstruo>_golpazo.ogg.
Los del lince y el halcón necesitan tiempos.json: comando_video.py tiempos y piloto_video.py tiempos.
"""
import json, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
from sinte import SR, guardar
from ataques_monstruos import Reloj
import shinobi_sonido as S, comando_sonido as C, piloto_sonido as P
SAL = os.path.join(RAIZ, 'juego/audio/efectos'); nada = lambda *a, **k: np.zeros(SR//4)
T_SAPO = dict(Triple_corte=(.62, .94, 1.44), Corte_fantasma=(1.42, 1.49, 1.56), Emboscada=1.26, Kunai_explosivo=(1.72,), Caida_del_cielo=(1.88,), Estrella_bumeran=(1.03, 1.72), Rueda_de_cuchillas=(.86, .94, 1.02), Torbellino=(.80, 1.02, 1.26, 1.46),
    Lluvia_de_shurikens=tuple(.90 + .045*i for i in range(5)), Patada_giratoria=(.50, .86), Sustitucion=(1.30,), Clones_de_sombra=(1.46, 1.66, 1.86, 2.32), Lenguetazo=(.66, 1.10), Niebla_venenosa=(1.35, 1.60, 1.85), Croac_sonico=1.02, Invocacion=(1.98,))
golpes = dict(sapo_ninja=(S.pico(S.mix(S.corte(), S.madera(420, .16)*.5, S.pum(150, 55, .24)*.6)), S.pico(S.mix(S.corte(), S.pum(150, 42, .45), S.madera(420, .16)*.6, S.acero(1500, .5)*.3))), lince_comando=(C.porrazo(.55), C.porrazo(1.0)), halcon_piloto=(S.pico(S.mix(P.garra(1)*.6, C.porrazo(.45))), C.porrazo(1.0)))

def sin_rival():
    """Calla lo del rival y los golpes que dependen de si alcanzó."""
    for M in (C, P):
        for n in ('chilla', 'chilla_largo', 'trapo', 'caida', 'porrazo'): setattr(M, n, nada)
    pum, madera, tob, pa = S.pum, S.madera, S.tobogan, S.pajaro
    S.corte = nada; S.pum = lambda *a, **k: nada() if a[:3] in ((150, 55, .24), (120, 50, .22)) else pum(*a, **k); S.madera = lambda *a, **k: nada() if a[:2] in ((420, .16), (500, .14)) else madera(*a, **k); S.tobogan = lambda *a, **k: nada() if a[:3] == (520, 1300, .42) else tob(*a, **k)

def hacer(ident, a):
    rel = Reloj([tuple(q) for q in a['ritmos']]); d0 = 0.0; corta = a['corta']; desde = 0.0
    if 'contra' in a: desde = a['contra']['hasta']; d0 = rel.real(desde)
    dura = rel.real(corta) - d0; y = np.zeros(int((dura + .7)*SR)); clip = a['clip']
    def p(x, t, v=.5, lado=0.0, eco=.16):
        if t > corta + .15 or t < desde - .02: return
        i = int(max(0.0, rel.real(max(t, 0)) - d0)*SR); x = np.asarray(x, float)*v; x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x
    if ident == 'sapo_ninja': S.efectos(p, clip, T_SAPO)
    elif ident == 'lince_comando': C.efectos(p, clip, TC)
    else:
        P.efectos(p, clip, TP); w, L = P.vuelo_de(TP[clip], lambda r: rel.clip(r + d0), dura, clip); y[:len(w)] += w[:len(y)]*.55; [p(P.flap(1, 1.15), t, .34*v + .06) for t, v in L]
    k = int(.5*SR); y[-k:] *= np.linspace(1, 0, k)**1.5; m = np.abs(y).max(); return y*min(.85/max(m, 1e-6), 2.2)

if __name__ == '__main__':
    J = json.load(open(os.path.join(RAIZ, 'juego/datos/ataques_monstruos.json'), encoding='utf-8')); f = '/tmp/comando_video/tiempos.json'; TC = json.load(open(f)); TP = json.load(open(f.replace('comando', 'piloto'))); sin_rival()
    ind = os.path.join(SAL, 'indice.json'); d = json.load(open(ind, encoding='utf-8')); q = sys.argv[1:]
    for i, M in J.items():
        if q and q[0] != i: continue
        for n, x, db in [('pega', golpes[i][0], -8), ('golpazo', golpes[i][1], -5)] + [(k, None, -8) for k in M['ataques']]:
            if len(q) > 1 and n not in q[1:]: continue
            x = hacer(i, M['ataques'][n]) if x is None else x*.85; guardar(x, os.path.join(SAL, f'{i}_{n}.ogg')); d['volumen_db'][f'{i}_{n}'] = db; print(f'{i}_{n:14s} {len(x)/SR:.2f} s  pico {np.abs(x).max():.2f}  rms {float(np.sqrt((x**2).mean())):.3f}')
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
