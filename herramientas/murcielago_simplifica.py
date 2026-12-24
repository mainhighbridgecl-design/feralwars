"""Aligera mallas sin instalar nada: el mismo `simplify` que usa prismas._aligerar, para cuando no está el paquete meshoptimizer.

Cada paso junta un vértice con un vecino (el que menos cambia la forma, medido con cuádricas) y nunca mueve los demás. Los bordes abiertos y los bordes entre
dos colores solo se acortan a lo largo de sí mismos. El plan completo de una malla se calcula una vez y sirve para cualquier error pedido.

    import sys, simplifica; sys.modules['meshoptimizer'] = simplifica
"""
import heapq, math
import numpy as np

SIMPLIFY_ERROR_ABSOLUTE = 4
_planes = {}


def _plan(ind, v):
    """Para cada vértice, con cuál se junta y a qué error; para cada triángulo, a qué error desaparece."""
    P = [tuple(map(float, q)) for q in v]; T = [list(map(int, t)) for t in ind.reshape(-1, 3)]; n = len(P)
    lugar = {}; pid = [lugar.setdefault(tuple(round(c, 5) for c in p), len(lugar)) for p in P]; N = len(lugar); X = [None]*N
    for a, k in enumerate(pid): X[k] = P[a]
    puntas = [set() for _ in range(N)]; caras = [set() for _ in range(N)]; Q = [[0.0]*11 for _ in range(N)]
    def suma(k, nx, ny, nz, d, w):
        q = Q[k]; q[0] += w*nx*nx; q[1] += w*ny*ny; q[2] += w*nz*nz; q[3] += w*nx*ny; q[4] += w*nx*nz; q[5] += w*ny*nz; q[6] += w*nx*d; q[7] += w*ny*d; q[8] += w*nz*d; q[9] += w*d*d; q[10] += w
    def normal(a, b, c):
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; wx, wy, wz = c[0] - a[0], c[1] - a[1], c[2] - a[2]; return uy*wz - uz*wy, uz*wx - ux*wz, ux*wy - uy*wx
    lados = {}
    for f, t in enumerate(T):
        a, b, c = (X[pid[i]] for i in t); nx, ny, nz = normal(a, b, c); L = math.sqrt(nx*nx + ny*ny + nz*nz) or 1e-12; w = L*.5; nx, ny, nz = nx/L, ny/L, nz/L; d = -(nx*a[0] + ny*a[1] + nz*a[2])
        for i in t: puntas[pid[i]].add(i); caras[pid[i]].add(f); suma(pid[i], nx, ny, nz, d, w)
        for i, j in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): lados.setdefault((min(pid[i], pid[j]), max(pid[i], pid[j])), []).append((min(i, j), max(i, j), nx, ny, nz))
    abierto = set(); orilla = [False]*N
    for (i, j), L_ in lados.items():
        borde = len(L_) == 1; costura = len({q[:2] for q in L_}) > 1
        if borde: abierto.add((i, j)); orilla[i] = orilla[j] = True
        if borde or costura:          # un plano parado sobre el borde: correrse de él cuesta
            e = [X[j][k] - X[i][k] for k in range(3)]
            for q in L_[:2]:
                m = (e[1]*q[4] - e[2]*q[3], e[2]*q[2] - e[0]*q[4], e[0]*q[3] - e[1]*q[2]); L2 = math.sqrt(m[0]**2 + m[1]**2 + m[2]**2)
                if L2 < 1e-12: continue
                m = tuple(k/L2 for k in m); d = -(m[0]*X[i][0] + m[1]*X[i][1] + m[2]*X[i][2]); w = (e[0]**2 + e[1]**2 + e[2]**2)*(5.0 if borde else 1.0); suma(i, *m, d, w); suma(j, *m, d, w)
    def costo(p, q):
        k = Q[p]; x, y, z = X[q]; e = k[0]*x*x + k[1]*y*y + k[2]*z*z + 2*(k[3]*x*y + k[4]*x*z + k[5]*y*z + k[6]*x + k[7]*y + k[8]*z) + k[9]; return math.sqrt(max(0.0, e)/max(k[10], 1e-18))
    def vecinos(p): return {pid[i] for f in caras[p] for i in T[f]} - {p}
    va = [0]*N; vivo = [True]*N; H = []
    def pide(p):
        for q in vecinos(p): heapq.heappush(H, (costo(p, q), p, q, va[p], va[q]))
    for p in range(N): pide(p)
    padre = [-1]*n; cuando = [math.inf]*n; muere = [math.inf]*len(T); tope = 0.0
    while H:
        e, p, q, vp, vq = heapq.heappop(H)
        if not (vivo[p] and vivo[q]) or va[p] != vp or va[q] != vq: continue
        if orilla[p] and (min(p, q), max(p, q)) not in abierto: continue
        junto = {}
        for f in caras[p]:
            t = T[f]
            for i in t:
                if pid[i] == q:
                    for j in t:
                        if pid[j] == p: junto[j] = i
        if len(junto) < len(puntas[p]): continue          # un color que del otro lado no está
        mal = False; quedan = []
        for f in caras[p]:
            t = T[f]; k = [pid[i] for i in t]
            if q in k: continue
            a = [X[i] for i in k]; b = [X[q] if i == p else X[i] for i in k]; m = normal(*a); r = normal(*b); s = m[0]*r[0] + m[1]*r[1] + m[2]*r[2]
            if s <= .25*math.sqrt((m[0]**2 + m[1]**2 + m[2]**2)*(r[0]**2 + r[1]**2 + r[2]**2)): mal = True; break
            quedan.append(f)
        if mal: continue
        tope = max(tope, e); otros = vecinos(p)
        for f in list(caras[p]):
            t = T[f]
            if any(pid[i] == q for i in t):
                muere[f] = tope
                for i in t: caras[pid[i]].discard(f)
            else:
                for k in range(3):
                    if pid[t[k]] == p: t[k] = junto[t[k]]
                caras[q].add(f)
        for a, b in junto.items(): padre[a] = b; cuando[a] = tope
        for o in otros:                                                               # los bordes abiertos que eran suyos pasan al que lo recibe
            if (min(p, o), max(p, o)) in abierto and o != q: abierto.add((min(q, o), max(q, o)))
        vivo[p] = False; caras[p] = set(); Q[q] = [x + y for x, y in zip(Q[p], Q[q])]; orilla[q] = orilla[q] or orilla[p]
        va[q] += 1; pide(q)
        for o in vecinos(q): heapq.heappush(H, (costo(o, q), o, q, va[o], va[q]))
    return np.array(padre), np.array(cuando), np.array(muere)


def simplify(destination, indices, vertices, target_index_count=0, target_error=.01, options=0, **_):
    ind = np.asarray(indices, np.int64); v = np.asarray(vertices, np.float32); clave = (ind.tobytes(), v.tobytes())
    if clave not in _planes: _planes[clave] = _plan(ind, v)
    padre, cuando, muere = _planes[clave]; e = float(target_error); r = ind.reshape(-1, 3)[muere > e].reshape(-1)
    while True:
        m = cuando[r] <= e
        if not m.any(): break
        r = np.where(m, padre[r], r)
    destination[:len(r)] = r; return len(r)
