"""El mismo cerro del Maine Coon, pero al alba: la hora de cazar. Le suma pasto alto, donde ella se esconde. alba(claro) devuelve el modelo ya sombreado."""
import math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), os.path.join(os.path.dirname(AQUI), 'maine_coon_boceto')]
import cerro
from prismas import *

def base(sol=(-9.6, 9.4, -52), tam=.60, piedras=True):
    """El cerro sin cráteres (la luna hace de sol que sale), corrido a su lugar."""
    ult = {}
    class M(Modelo):
        def escribir(s, *a, **k): ult['m'] = s; return {}
    g, b = cerro.Modelo, cerro.bola; cerro.Modelo = M; cerca = [(.92, .10), (1.20, -.18), (-1.05, -.42), (-1.42, -.10), (.30, -1.35)]          # las piedras del medio estorban cuando hay dos de pie
    if not piedras: cerro.bola = lambda m_, c_, *a, **k: None if any(abs(c_[0] - x) + abs(c_[2] - z) < 1e-6 for x, z in cerca) else b(m_, c_, *a, **k)
    cerro.hacer('/dev/null'); cerro.Modelo, cerro.bola = g, b; m = ult['m']; m.piezas['Luna']['caras'] = [f for f in m.piezas['Luna']['caras'] if f[3] == 'Luna']
    for f in m.piezas['Luna']['caras']: f[0] = f[0]*tam + np.array(sol)
    for f in m.piezas['Piso']['caras']: c = np.asarray(f[2], float); y = c.mean(-1, keepdims=True); v = c[..., 1:2] - c[..., 0:1] > .02; f[2] = np.clip(np.where(v, c*1.30 + np.array([.10, .10, .01]), c*1.10 + np.array([.10, .04, .05])), 0, 1)        # de noche a alba
    m.piezas['Peldano']['caras'] = []; m.piezas['Cielo']['caras'] = [f for f in m.piezas['Cielo']['caras'] if f[3] == 'Nube']; return m

PA = [rgb(q) for q in ('#e3e39a', '#a9c776', '#6fa166', '#3f7a5c', '#24544a', '#153a38')]
def pasto(m, matas, semilla=4, nombre='PastoAlto'):
    """matas: [(x, z, radio, cuántas, alto, hacia dónde se inclina)]"""
    m.pieza(nombre, (0, 0, 0)); az = random.Random(semilla)
    for x, z, r, n, h, inc in matas:
        for i in range(n):
            a = az.uniform(0, 2*math.pi); q = r*math.sqrt(az.random()); p = V(x + math.cos(a)*q, -.03, z + math.sin(a)*q); L = h*az.uniform(.62, 1.15); la = az.uniform(-.28, .28) + inc; t = az.random(); c0, c1 = PA[az.choice((3, 4, 4, 5))], PA[az.choice((0, 1, 1, 2, 2, 3))]; P = []; d = uni(V(la*.35, 1, az.uniform(-.15, .15))); K = 5; o = p.copy()
            for k in range(K + 1): P.append(o.copy()); o = o + d*L/K; d = uni(d + V(la*.42, -.13*k/K, .02))
            w = az.uniform(.011, .021)*(1 + .5*h); secs = []
            for k, y in enumerate(P): f = float(np.interp(k/K, (0, .35, .8, 1), (.7, 1, .5, .04))); S = uni(V(1, 0, az.uniform(-.05, .05))); secs.append(np.array([y - S*w*f, y + V(0, 0, w*.35*f), y + S*w*f, y - V(0, 0, w*.25*f)]))
            m.loft(secs, [c0, mz(c0, c1, .6), c1], 'Pelo', (False, False), jit=.03, jit_p=.10)
            if t < .10 and h > .4:                                                                  # espigas
                y = P[-1]; e = uni(P[-1] - P[-2])
                for k in range(7): m.mechon(y - e*(.02 - k*.022), uni(e + V((-1)**k*.55, .1, 0)), .040, .009, .006, PA[1], rgb('#fff0c0'), arriba=Z, quilla=.7)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
