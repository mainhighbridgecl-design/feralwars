"""Placas: chapas curvas con el contorno que uno quiera (cascos, corazas, grebas, escudos, cáscaras de huevo) para los modelos de prismas.py.

Una superficie es una función f(u, v) -> (punto, normal hacia afuera). La chapa se recorta en el plano (u, v) con polígonos, así los bordes salen
limpios aunque la forma sea un casco con ojos, nariz y ranura. Las caras siguen una cuadrícula: de ahí sale el facetado.

  f = superficie(lambda u, v: punto, centro)                     arma f con la normal calculada
  placa(m, f, borde, huecos, du, dv, grosor, color, ...)          la chapa, con su cara de adentro y su canto
  ribete(m, f, linea, radio, color)                               cordón o borde enrollado que sigue una línea de la superficie
  franja(linea, ancho)                                            una línea con cuerpo, para usarla de `borde` (rayas, grecas, letras)
  linea(puntos, cerrada=...)                                      curva suave que pasa por los puntos

pip install shapely mapbox_earcut
"""
import math
import numpy as np
import mapbox_earcut
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.affinity import scale as _escala
from shapely.prepared import prep
from prismas import uni, mz


def superficie(p, centro=None, eu=1e-3, ev=1e-3, voltea=1.0):
    """f(u, v) -> (punto, normal). centro: un punto de adentro, o una función (u, v) -> punto de adentro, para saber hacia dónde es afuera."""
    def f(u, v):
        a = np.asarray(p(u, v), float); du = np.asarray(p(u + eu, v), float) - np.asarray(p(u - eu, v), float); dv = np.asarray(p(u, v + ev), float) - np.asarray(p(u, v - ev), float); n = np.cross(du, dv); l = np.linalg.norm(n)
        c = centro(u, v) if callable(centro) else centro
        if l < 1e-14: n = a - np.asarray(c, float) if c is not None else np.array([0, 1.0, 0]); l = max(1e-9, np.linalg.norm(n))
        n = n/l*voltea
        if c is not None and np.dot(n, a - np.asarray(c, float)) < 0: n = -n
        return a, n
    return f


def linea(P, cerrada=False, n=6):
    """Curva suave (Catmull-Rom) por los puntos (u, v); n tramos entre punto y punto. Un punto con un tercer valor 1 es una esquina."""
    esq = [len(q) > 2 and q[2] > 0 for q in P]; P = np.array([q[:2] for q in P], float); K = len(P); S = []
    for i in range(K if cerrada else K - 1):
        a, b = P[i], P[(i + 1) % K]; ia = (i - 1) % K if cerrada else max(0, i - 1); ib = (i + 2) % K if cerrada else min(K - 1, i + 2); j = (i + 1) % K
        m0 = (b - P[ia])/2 if not esq[i] else (b - a)*.35; m1 = (P[ib] - a)/2 if not esq[j] else (b - a)*.35
        if esq[i] and esq[j]: S += [a]; continue
        for k in range(n): t = k/n; t2, t3 = t*t, t*t*t; S.append((2*t3 - 3*t2 + 1)*a + (t3 - 2*t2 + t)*m0 + (3*t2 - 2*t3)*b + (t3 - t2)*m1)
    if not cerrada: S.append(P[-1])
    return np.array(S)

def franja(L, ancho, punta=False, esc=(1.0, 1.0)):
    """Polígono de una línea con cuerpo. esc: cuánto mide en el mundo una unidad de u y una de v (para que el ancho sea parejo)."""
    q = LineString([(a*esc[0], b*esc[1]) for a, b in np.asarray(L)[:, :2]]).buffer(ancho/2, cap_style='flat' if not punta else 'square', join_style='mitre'); q = q if q.geom_type == 'Polygon' else max(q.geoms, key=lambda g: g.area)
    return [(a/esc[0], b/esc[1]) for a, b in q.exterior.coords[:-1]]

def region(borde, huecos=()):
    q = Polygon(borde) if not isinstance(borde, (Polygon, MultiPolygon)) else borde
    q = q if q.is_valid else q.buffer(0)
    for h in huecos: g = Polygon(h) if not isinstance(h, (Polygon, MultiPolygon)) else h; q = q.difference(g if g.is_valid else g.buffer(0))
    return q

def _partes(q): return [] if q.is_empty else [q] if q.geom_type == 'Polygon' else [g for g in getattr(q, 'geoms', []) if g.geom_type == 'Polygon' and g.area > 1e-12]

def _triangulos(q):
    """Triángulos de un polígono con agujeros."""
    q = orient(q); an = [np.array(q.exterior.coords[:-1])] + [np.array(h.coords[:-1]) for h in q.interiors]; v = np.concatenate(an); fin = np.cumsum([len(a) for a in an]).astype(np.uint32); return v, mapbox_earcut.triangulate_float64(v, fin).reshape(-1, 3)


def placa(m, f, borde, huecos=(), du=.1, dv=.1, grosor=.02, col=(1, 1, 1), mat='Metal', dentro=None, canto=None, alza=0.0, esc=(1.0, 1.0), jit=None, cara_interior=True, mat_dentro=None, mat_canto=None, desfase=(0.0, 0.0), relieve=None, corte=None):
    """La chapa recortada. col: color o función (u, v, punto, normal, d) con d = distancia al borde en medidas del mundo (con esc). alza: cuánto se
    separa de la superficie (para poner un dibujo en relieve encima de otra placa). dentro: color de la cara de adentro (None = más oscuro).
    relieve(u, v) -> altura extra. canto=False: sin la pared del borde. corte: [us, vs] de la cuadrícula si se quiere elegir."""
    R = region(borde, huecos); jit = m.jit if jit is None else jit; base = 1 + m.az.uniform(-m.jit_p, m.jit_p)*.6; S = 0
    if R.is_empty: return 0
    bo = LineString([(a*esc[0], b*esc[1]) for a, b in R.exterior.coords]) if R.geom_type == 'Polygon' and not R.interiors else unary_union([LineString([(a*esc[0], b*esc[1]) for a, b in r.coords]) for g in _partes(R) for r in (g.exterior, *g.interiors)])
    u0, v0, u1, v1 = R.bounds
    if corte: us, vs = list(corte[0]), list(corte[1])
    else:
        us = np.arange(math.floor((u0 - desfase[0])/du)*du + desfase[0], u1 + du, du); vs = np.arange(math.floor((v0 - desfase[1])/dv)*dv + desfase[1], v1 + dv, dv)
    memo = {}
    def sup(u, v):
        k = (round(u, 7), round(v, 7))
        if k not in memo: p, n = f(u, v); h = alza + (relieve(u, v) if relieve else 0.0); memo[k] = (p + n*h, n)
        return memo[k]
    def pinta(c, u, v, p, n, d=0.0): c = c(u, v, p, n, d) if callable(c) else c; return np.clip(np.asarray(c, float)*base*(1 + m.az.uniform(-jit, jit)), 0, 1)
    gi, gu = -grosor, 0.0; PR = prep(R); osc = lambda c: np.asarray(c, float)*.45; md, mc = mat_dentro or mat, mat_canto or mat
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            a, b, c, d = us[i], vs[j], us[i + 1], vs[j + 1]; ce = box(a, b, c, d)
            if not PR.intersects(ce): continue
            entera = PR.contains(ce); um, vm = (a + c)/2, (b + d)/2; Q = np.array([sup(a, b)[0], sup(c, b)[0], sup(c, d)[0], sup(a, d)[0]]); nq = np.cross(Q[2] - Q[0], Q[3] - Q[1]); l = np.linalg.norm(nq); nc = sup(um, vm)[1]; nq = nq/l if l > 1e-10 else nc
            if np.dot(nq, nc) < 0: nq = -nq
            L = [(np.array([(a, b), (c, b), (c, d), (a, d)]), None)] if entera else [(v, t) for g in _partes(R.intersection(ce)) for v, t in (_triangulos(g),)]
            for v, t in L:
                P = [sup(*q) for q in v]; cx, cy = v.mean(0) if t is None or len(v) < 5 else (um, vm); dist = bo.distance(Point(cx*esc[0], cy*esc[1])); C = pinta(col, cx, cy, np.mean([p for p, _ in P], 0), nq, dist)
                for ca, ng, h, mm in ((C, nq, gu, mat), (None, -nq, gi, md)):
                    if ca is None:
                        if not cara_interior: continue
                        ca = pinta(dentro, cx, cy, P[0][0], -nq) if dentro is not None else osc(C)
                    X = np.array([p + n*h for p, n in P])
                    for tr in ([range(len(X))] if t is None else t):
                        q = X[list(tr)]; w = np.zeros(3)
                        for k in range(1, len(q) - 1): w = w + np.cross(q[k] - q[0], q[k + 1] - q[0])
                        if np.linalg.norm(w) < 1e-11: continue
                        q = _limpia(q if np.dot(w, ng) > 0 else q[::-1])
                        if len(q) > 2: m.cara(q, ng, ca, mm); S += 1
    # canto: una pared entre la cara de afuera y la de adentro, a lo largo de todo el borde
    if canto is False: return S
    paso_u, paso_v = (us[1] - us[0] if len(us) > 1 else du), (vs[1] - vs[0] if len(vs) > 1 else dv)
    for g in _partes(R):
        for r in (g.exterior, *g.interiors):
            c = np.array(r.coords); afu = 1 if (r is g.exterior) == r.is_ccw else -1
            for a, b in zip(c[:-1], c[1:]):
                k = max(1, int(math.ceil(max(abs(b[0] - a[0])/paso_u, abs(b[1] - a[1])/paso_v)*1.0 - 1e-6)))
                for i in range(k):
                    q0, q1 = a + (b - a)*i/k, a + (b - a)*(i + 1)/k; (p0, n0), (p1, n1) = sup(*q0), sup(*q1); X = np.array([p0 + n0*gu, p1 + n1*gu, p1 + n1*gi, p0 + n0*gi]); w = np.cross(X[1] - X[0], X[3] - X[0]); l = np.linalg.norm(w)
                    if l < 1e-12: continue
                    w /= l; t = np.array([-(q1 - q0)[1], (q1 - q0)[0]])*-afu; z = (q0 + q1)/2 + t/max(1e-9, np.linalg.norm(t))*np.array([paso_u, paso_v])*.05; ha = sup(*z)[0] - (p0 + p1)/2          # hacia afuera de la chapa
                    if np.dot(w, ha) < 0: X, w = X[::-1], -w
                    X = _limpia(X)
                    if len(X) > 2: m.cara(X, w, pinta(canto if canto is not None else col, *((q0 + q1)/2), p0, w), mc); S += 1
    return S

def _limpia(q):
    z = [q[0]]
    for x in q[1:]:
        if np.linalg.norm(x - z[-1]) > 1e-7: z.append(x)
    if len(z) > 1 and np.linalg.norm(z[0] - z[-1]) < 1e-7: z.pop()
    return np.array(z)


def bisel(m, f, borde, perfil, du, dv, col, mat='Metal', esc=(1.0, 1.0), alza=0.0, huecos=(), jit=None, **k):
    """Relieve tallado: el contorno sube en escalones biselados hacia el medio, como un músculo de coraza o una letra en piedra.
    perfil = [(distancia al borde, alto), ...] en medidas del mundo; entre uno y otro la cara va inclinada y del último hacia adentro queda pareja."""
    q = _met(region(borde, huecos), esc); bo = q.boundary; ds, hs = [a for a, _ in perfil], [b for _, b in perfil]; S = 0
    alto = lambda u, v: float(np.interp(bo.distance(Point(u*esc[0], v*esc[1])), ds, hs))
    for i, (d, _) in enumerate(perfil):
        A = q.buffer(-d, join_style='mitre') if d > 0 else q; B = q.buffer(-perfil[i + 1][0], join_style='mitre') if i + 1 < len(perfil) else None
        g = A.difference(B) if B is not None and not B.is_empty else A
        for z in _partes(g): S += placa(m, f, _met(z, (1/esc[0], 1/esc[1])), du=du, dv=dv, grosor=0, col=col, mat=mat, esc=esc, alza=alza, jit=jit, cara_interior=False, canto=False, relieve=alto, **k)
    return S

def _met(q, esc): return _escala(q, esc[0], esc[1], origin=(0, 0))


def ribete(m, f, L, r, col, mat='Metal', n=6, cerrada=False, alza=0.0, aplana=1.0, r2=None, jit=.02, tapas=None, paso=None, esc=(1.0, 1.0), cada=None):
    """Cordón que sigue una línea de la superficie. r2: radio al final (para que se afine); aplana: alto respecto del ancho; paso: largo máximo de
    cada tramo; cada: función i -> color, para trenzarlo."""
    L = [np.asarray(q[:2], float) for q in L]; L = L + [L[0]] if cerrada else L
    if paso:
        Z = [L[0]]
        for a, b in zip(L[:-1], L[1:]): k = max(1, int(math.ceil(math.hypot((b - a)[0]*esc[0], (b - a)[1]*esc[1])/paso))); Z += [a + (b - a)*(i + 1)/k for i in range(k)]
        L = Z
    P = [f(*q) for q in L]; X = [p + k*alza for p, k in P]; K = len(X); secs = []
    for i in range(K):
        a, b = (X[(i - 1) % (K - 1)], X[(i + 1) % (K - 1)]) if cerrada else (X[max(0, i - 1)], X[min(K - 1, i + 1)]); d = uni(b - a); N = P[i][1]; N = uni(N - d*np.dot(N, d)); S = np.cross(N, d); q = r if r2 is None else mz(r, r2, i/(K - 1))
        secs.append(np.array([X[i] + (S*math.cos(t) + N*aplana*math.sin(t))*q for t in (2*math.pi*(k + .5)/n for k in range(n))]))
    if cada:
        for i in range(K - 1): m.loft(secs[i:i + 2], cada(i), mat, (i == 0 and not cerrada, i == K - 2 and not cerrada), jit, 0)
    else: m.loft(secs, col, mat, tapas if tapas is not None else (not cerrada, not cerrada), jit, .02)
