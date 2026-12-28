"""en_golden.py luz postura…: arma al Golden Retriever con los ojos tallados de ojos_perro.py (o con los de botón) y lo deja listo para las fotos.

    GOLDEN=/ruta/a/herramientas/de/la/rama/golden-retriever python3 en_golden.py 60 o_luna_quieto o_luna_contento …

El Golden vive en su rama hasta que wAr apruebe el modelo completo: de ahí solo se lee. Esto le suma los ojos nuevos a la lista, sin tocar sus archivos."""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); HER = os.path.join(AQUI, '..'); GOLDEN = os.environ.get('GOLDEN', os.path.join(HER, '..', '..', 'golden', 'herramientas')); sys.path[:0] = [os.path.join(GOLDEN, 'golden_retriever_boceto'), GOLDEN, os.path.join(GOLDEN, 'maine_coon_hembra_boceto'), HER]
import math
import numpy as np
import golden_retriever as G, golden_retriever_ojos as O
import ojos_perro as P, ojos_tallados as T
from prismas import V, uni, eje_giro
COLOR = [P.MIEL]; de_boton = O.ojo
lineal = lambda q: np.where(np.asarray(q, float) <= .04045, np.asarray(q, float)/12.92, ((np.asarray(q, float) + .055)/1.055)**2.4)
def ojo(m, sg, nombre):
    if nombre not in P.PERROS or (os.environ.get('SUYOS') and 'Rb' in P.PERROS[nombre]): return de_boton(m, sg, nombre)      # SUYOS=1: los de botón como en su rama, para comparar
    q = P.PERROS[nombre]; l = 'D' if sg > 0 else 'I'; p, _ = G.en_cara(m, sg*q['az'], q['el']); n = uni(V(sg*.34, .03, 1)); R = q['R']; c = p + n*(q['sale'] - R); s = uni(np.cross(V(0, 1, 0), n)); u = np.cross(n, s); G.EJE_OJO[l] = (c, n, s, u, R); g = P.talla(nombre, sg, c, n, s, u, R); mi = G.GESTO.get('mirada', (0, 0)); gira = eje_giro(u, math.radians(mi[0]*.6)) @ eje_giro(s, -math.radians(mi[1]*.6)); tonos = G.GESTO.get('iris', COLOR[0]); tonos = tonos[0 if sg > 0 else 1] if len(tonos) == 2 else tonos
    for h, pieza in (('Cabeza', 'Ojo'), ('Pupila', 'Pupila'), ('PupilaG', 'Pupila'), ('Parpado', 'Parpado')):
        if h == 'PupilaG' and not G.GESTO.get('noche'): continue
        if h != 'PupilaG': m.pieza(pieza + l, c, 'Cabeza')
        m.en(pieza + l)
        for X, no, col, mat in g.m.piezas[h]['caras']:
            if h[:6] == 'Pupila': X = c + (X - c) @ gira.T
            if mat in T.IRIS:
                t, som, _ = T.IRIS[mat]; som = min(1.12, som*float(np.mean(col))); k = f'Ir{round(t*20)}_{round(som*16)}_{abs(hash(tonos)) % 9999}'
                if k not in m.mats: q_ = lineal(np.clip(T.interpola(tonos, t)*som, 0, 1)); m.material(k, tuple(q_*.17), emis=tuple(q_), fuerza=1.05, rug=.4); G.LUCES = (*G.LUCES, k)
                m.cara(X, no, (1, 1, 1), k)
            elif mat == 'Fijo': m.material(f'Fijo{round(col[0]*99)}', (.05, .02, .01), emis=tuple(lineal(col)), rug=.4); G.LUCES = (*G.LUCES, f'Fijo{round(col[0]*99)}'); m.cara(X, no, (1, 1, 1), f'Fijo{round(col[0]*99)}')
            else: m.cara(X, no, col if mat != 'Brillo' else G.C0, mat)
O.ojo = ojo; O.OJOS.update({} if os.environ.get('SUYOS') else {k: dict(O.COMUN, luces=(), hw=q['hw'], U=q['U'], D=q['D'], ceja=q['ceja'], gestos=q.get('gestos', {})) for k, q in P.PERROS.items()}); O.ORDEN = P.ORDEN
def pose(nombre):
    """o_<ojos>_<cara>[_<color>|_noche]"""
    import golden_retriever_poses as Q; b = nombre.split('_'); cierra = dict(dormido=1.0, pestanea=.6).get(b[2]); cierra = cierra and cierra*(60/O.baja(O.OJOS[b[1]]) if 'Rb' in P.PERROS[b[1]] else 1); d = dict(Q.POSES['_'.join((*b[:2], 'quieto' if cierra else b[2]))]()); d['p'] = G.con(d['p'], parpadoD=cierra*P.PERROS[b[1]]['cierra'], parpadoI=cierra*P.PERROS[b[1]]['cierra']) if cierra else d['p']; d['gesto'] = dict(d.get('gesto', {}), **({'noche': True} if b[3:] == ['noche'] else {'iris': TONOS[b[3]]} if b[3:] else {})); return d
TONOS = dict(celeste=((.80, .95, 1.0), (.36, .72, .98), (.10, .34, .72)), verde=((.86, 1.0, .52), (.45, .80, .25), (.13, .44, .16)), ambar=T.AMBAR, violeta=((.93, .80, 1.0), (.66, .44, .98), (.32, .15, .66))); TONOS['dos'] = (TONOS['celeste'], P.MIEL)
def uno(p, luz):
    import foto as F; F.TMP = '/tmp/perros'; [os.makedirs(F.TMP + '/' + q, exist_ok=True) for q in 'MS']; m = G.construir(pose(p), luz); F.guarda(m, F.TMP + f'/M/{p}.npz'); return p
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: print(*[f.result() for f in [ex.submit(uno, p, int(sys.argv[1])) for p in sys.argv[2:]]])
