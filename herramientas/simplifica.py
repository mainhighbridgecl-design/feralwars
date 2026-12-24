"""Quita triángulos de una malla cuidando su forma, sin instalar nada: lo usa prismas.py cuando no está meshoptimizer.

Cada vértice junta los planos de las caras que lo tocan; se juntan de a dos los vértices que menos se apartan de esos planos (cuádricas de Garland y
Heckbert) hasta el error pedido, que es una distancia en las medidas de la malla. Las orillas y los bordes entre dos colores también son planos:
así una boina no pierde el borde ni un ojo se mancha con el color de al lado. Una cara no puede darse vuelta.

    simplificar([(vértices, caras, zonas), ...], total)  ->  [(triángulos (k, 3, 3), zona de cada uno), ...]
"""
import heapq, math, os
from multiprocessing import get_context


def _plano(q, a, b, c, d, w):
    q[0] += w*a*a; q[1] += w*a*b; q[2] += w*a*c; q[3] += w*a*d; q[4] += w*b*b; q[5] += w*b*c; q[6] += w*b*d; q[7] += w*c*c; q[8] += w*c*d; q[9] += w*d*d; q[10] += w


def _error(q, x, y, z):
    return q[0]*x*x + 2*q[1]*x*y + 2*q[2]*x*z + 2*q[3]*x + q[4]*y*y + 2*q[5]*y*z + 2*q[6]*y + q[7]*z*z + 2*q[8]*z + q[9]


def _optimo(q):
    a, b, c, d, e, f, g, h, i = q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7], q[8]
    A, B, C = e*h - f*f, c*f - b*h, b*f - c*e; det = a*A + b*B + c*C; m = a + e + h
    if abs(det) < 1e-4*m*m*m or det == 0: return None
    D, E, F = a*h - c*c, b*c - a*f, a*e - b*b
    return -(A*d + B*g + C*i)/det, -(B*d + D*g + E*i)/det, -(C*d + E*g + F*i)/det


def _normal(p, q, r):
    ux, uy, uz, vx, vy, vz = q[0] - p[0], q[1] - p[1], q[2] - p[2], r[0] - p[0], r[1] - p[1], r[2] - p[2]
    return uy*vz - uz*vy, uz*vx - ux*vz, ux*vy - uy*vx


class Malla:
    """Una pieza. `hasta(e)` junta vértices mientras el error no pase de `e`; `pasos` guarda [error, caras que quedaban]."""

    def __init__(s, V, F, Z):
        s.P = [tuple(map(float, v)) for v in V]; s.F = {}; s.Z = {}; s.de = [set() for _ in s.P]; s.Q = [[0.0]*11 for _ in s.P]; s.vez = [0]*len(s.P); s.h = []; s.pasos = []; bordes = {}
        vistas = set()
        for k, (f, z) in enumerate(zip(F, Z)):
            f = tuple(int(i) for i in f)
            if len(set(f)) < 3 or tuple(sorted(f)) in vistas: continue
            n = _normal(*(s.P[i] for i in f)); a = math.sqrt(n[0]**2 + n[1]**2 + n[2]**2)
            if a < 1e-12: continue
            vistas.add(tuple(sorted(f))); s.F[k] = f; s.Z[k] = int(z); n = tuple(x/a for x in n); d = -sum(x*y for x, y in zip(n, s.P[f[0]]))
            for i in f: s.de[i].add(k); _plano(s.Q[i], *n, d, a*.5)
            for i, j in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): bordes.setdefault((min(i, j), max(i, j)), []).append((k, n))
        s.lados = set(bordes)
        for (i, j), L in bordes.items():
            fuerza = 2.0 if len(L) != 2 else 1.0 if s.Z[L[0][0]] != s.Z[L[1][0]] else 0.0          # orilla, o borde entre dos colores
            if not fuerza: continue
            p, q = s.P[i], s.P[j]; e = [y - x for x, y in zip(p, q)]; l2 = sum(x*x for x in e)
            for _, n in L:
                m = (e[1]*n[2] - e[2]*n[1], e[2]*n[0] - e[0]*n[2], e[0]*n[1] - e[1]*n[0]); a = math.sqrt(sum(x*x for x in m))
                if a < 1e-12: continue
                m = tuple(x/a for x in m); d = -sum(x*y for x, y in zip(m, p))
                for v in (i, j): _plano(s.Q[v], *m, d, l2*fuerza)
        for i, j in s.lados: s._anota(i, j)
        heapq.heapify(s.h)

    def _anota(s, i, j, meter=False):
        a, b = s.Q[i], s.Q[j]; q = [x + y for x, y in zip(a, b)]; p, r = s.P[i], s.P[j]; L2 = sum((x - y)**2 for x, y in zip(p, r)); C = [p, r, tuple((x + y)*.5 for x, y in zip(p, r))]; o = _optimo(q)
        if o is not None and sum((x - y)**2 for x, y in zip(o, C[2])) < L2: C.append(o)
        e, c = min((_error(q, *c), c) for c in C); it = (math.sqrt(max(0.0, e)/max(q[10], 1e-12)) + 1e-6*math.sqrt(L2), i, j, s.vez[i], s.vez[j], c)
        heapq.heappush(s.h, it) if meter else s.h.append(it)

    def _gira(s, i, j, c):
        """¿Alguna cara que queda se daría vuelta o se aplastaría?"""
        for v, w in ((i, j), (j, i)):
            for k in s.de[v]:
                f = s.F[k]
                if w in f: continue
                n = _normal(*(s.P[x] for x in f)); m = _normal(*(c if x == v else s.P[x] for x in f)); a, b = math.sqrt(sum(x*x for x in n)), math.sqrt(sum(x*x for x in m))
                if b < 1e-12 or sum(x*y for x, y in zip(n, m)) < .30*a*b: return True
        return False

    def hasta(s, e, minimo=4):
        while s.h and len(s.F) > minimo:
            if s.h[0][0] > e: break
            err, i, j, vi, vj, c = heapq.heappop(s.h)
            if s.vez[i] != vi or s.vez[j] != vj or not s.de[i] or not s.de[j]: continue
            juntas = s.de[i] & s.de[j]; vec = lambda v: {x for k in s.de[v] for x in s.F[k]} - {i, j}
            if len(vec(i) & vec(j)) > len(juntas) or s._gira(i, j, c): continue              # se pellizcaría, o se daría vuelta
            for k in juntas:
                for x in s.F[k]: s.de[x].discard(k)
                del s.F[k]
            for k in list(s.de[j]): s.F[k] = tuple(i if x == j else x for x in s.F[k]); s.de[i].add(k)
            s.de[j] = set(); s.P[i] = c; s.Q[i] = [x + y for x, y in zip(s.Q[i], s.Q[j])]; s.vez[i] += 1; s.vez[j] += 1
            for x in vec(i): s._anota(i, x, True)
            s.pasos.append((err, len(s.F)))
        return s

    def triangulos(s):
        return [[s.P[x] for x in f] for f in s.F.values()], [s.Z[k] for k in s.F]


def _mide(q):
    m = Malla(*q); n = len(m.F); m.hasta(math.inf); peor, r = 0.0, [(0.0, n)]
    for e, c in m.pasos: peor = max(peor, e); r.append((peor, c))
    return r


def _corta(q):
    return Malla(*q[0]).hasta(q[1]).triangulos()


def simplificar(piezas, total):
    """Todas con el mismo error permitido: el más chico que deja `total` triángulos o menos entre todas."""
    with get_context('fork').Pool(max(1, os.cpu_count() or 1)) as pool:
        orden = sorted(range(len(piezas)), key=lambda k: -len(piezas[k][1])); G = pool.map(_mide, [piezas[k] for k in orden], chunksize=1)
        def quedan(e):
            n = 0
            for r in G:
                a, b = 0, len(r)
                while b - a > 1:
                    m = (a + b)//2
                    if r[m][0] <= e: a = m
                    else: b = m
                n += r[a][1]
            return n
        E = sorted({x for r in G for x, _ in r}); a, b = 0, len(E) - 1
        while a < b:
            m = (a + b)//2
            if quedan(E[m]) <= total: b = m
            else: a = m + 1
        R = [None]*len(piezas)
        for k, r in zip(orden, pool.map(_corta, [(piezas[k], E[b]) for k in orden], chunksize=1)): R[k] = r
    return R, E[b]


if __name__ == '__main__':                                     # prueba: una esfera pierde caras sin apartarse de su radio
    import numpy as np
    n = 40; u, v = np.meshgrid(np.linspace(0, 2*np.pi, n, False), np.linspace(.02, np.pi - .02, n)); V = np.stack([np.sin(v)*np.cos(u), np.cos(v), np.sin(v)*np.sin(u)], -1).reshape(-1, 3)
    F = [t for a in range(n - 1) for b in range(n) for t in ((a*n + b, a*n + (b + 1) % n, (a + 1)*n + b), (a*n + (b + 1) % n, (a + 1)*n + (b + 1) % n, (a + 1)*n + b))]
    for total in (1500, 600, 200):
        R, e = simplificar([(V, F, [0]*len(F))], total); T = np.array(R[0][0]); c = np.linalg.norm(T.mean(1), axis=1); print(len(F), '->', len(T), 'error', round(e, 4), 'radio de los vértices', np.linalg.norm(T.reshape(-1, 3), axis=1).min().round(3), np.linalg.norm(T.reshape(-1, 3), axis=1).max().round(3), 'centro de las caras', c.min().round(3))
