"""Busca, para la toma de la espada de una postura, el cambio más chico que la saca del cuerpo. Se corre antes que la tabla de ajustes (maine_coon_hembra_despeja.py).

    python3 herramientas/maine_coon_hembra_afina.py "Rugido:.50:espada((-.773, 1.109, -.040), (-.745, .575, -.338), (0, 0, 1), d=(.1, -.3, .9), polo=(.94, .07, -.77))" ...

Cada pedido es clip:segundo:la toma tal como está escrita (espada, o reves si la lleva al revés). Prueba al azar cerca de ella (mango, punta y codo) y dice qué cruzaba,
cuántos centímetros, y la toma nueva: esos tres números se copian a mano en la postura. Medio minuto por cada nueve.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from multiprocessing import get_context
import maine_coon_hembra_vivo as G, maine_coon_hembra_clips as CL, choques as K

CM = 78                                                            # de medidas del modelo a centímetros del juego, más o menos

def cruces(p0, tipo, Q, eje, k):
    p = CL.con(p0, **getattr(CL, tipo)(Q, eje, **k)); CL._FI.clear(); INE.reinicia()
    for _ in range(2): o, W, pos = INE.paso(p, 1/60)
    z = [(q[0], q[1]*CM, q[3], q[4]) for q in K.medir(CH, *CH.mundo(o)) if q[1]*CM > 1 and (q[0].startswith('espada') or 'derech' in q[0])]
    return sum(max(0, q[1] - 1.2) for q in z), [f'{q[0]} {q[1]:.1f} cm ({q[2]}-{q[3]})' for q in z]

def afina(pedido):
    clip, t, toma = pedido.split(':', 2); tipo = toma[:toma.index('(')]; Q, eje, k = eval(toma, {tipo: lambda Q, eje, *a, **k: (np.array(Q, float), np.array(eje, float), {**k, **dict(zip(('filo',) if tipo == 'espada' else ('d', 'filo'), a))})})
    eje /= np.linalg.norm(eje); po = np.array(k.get('polo', (.95, -.6, -.45)), float); p0 = TABLA[clip][2](float(t)); azar = np.random.default_rng(1); s0, z0 = cruces(p0, tipo, Q, eje, k); mejor = (s0, Q, eje, po, z0)
    for i in range(170):
        e = 1.0 if i < 60 else .45; b = mejor if i > 25 else (0, Q, eje, po); Q1 = b[1] + azar.normal(0, .045*e, 3); ej = b[2] + azar.normal(0, .13*e, 3); ej /= np.linalg.norm(ej); p1 = b[3] + azar.normal(0, .22*e, 3)
        s, z = cruces(p0, tipo, Q1, ej, {**k, 'polo': tuple(p1)}); costo = s + 8*np.linalg.norm(Q1 - Q) + 4*np.linalg.norm(ej - eje) + .5*np.linalg.norm(p1 - po)
        if costo < mejor[0]: mejor = (costo, Q1, ej, p1, z)
    r = lambda v: tuple(round(float(x), 3) for x in v); return f'{clip} {t}\n   antes: {z0}\n   ahora: {mejor[4]}\n   mango {r(mejor[1])}  punta {r(mejor[2])}  polo {r(mejor[3])}'

if __name__ == '__main__':
    CL.DES.RUTA = '/nada.json'                                     # sin la tabla de ajustes: interesa la postura sola
    m = G.construir(con_clips=False, escala=1.0, luz_=0); e, INE = CL.preparar(m, G); CH = K.Choques(m, 'superior'); TABLA = {q[0].replace('_loop', ''): q for q in CL.clips(e, G)}; [CH.bulto(n) for n in CH.vis if CH.caras[n]]
    with get_context('fork').Pool(min(4, os.cpu_count())) as po:
        for r in po.imap_unordered(afina, sys.argv[1:]): print(r, flush=True)
