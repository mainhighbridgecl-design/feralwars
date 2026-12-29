"""Chapas: placas curvas con el contorno que uno quiera, como placas.py, pero solo con numpy (sin shapely ni mapbox_earcut).

  superficie(p, centro)                     f(u, v) -> (punto, normal hacia afuera)
  linea(puntos, cerrada)                    curva suave por los puntos; un tercer valor 1 marca una esquina
  chapa(m, f, borde, du, dv, grosor, col)   la placa recortada, con su canto y su cara de adentro
  relieve(m, f, borde, perfil, col)         dibujo tallado encima: el contorno sube en escalones hacia el medio
  ribete(m, f, linea, radio, col)           cordón que sigue una línea de la superficie
  paño(m, f, us, vs, grosor, col)           tela con espesor sobre una cuadrícula de la superficie
"""
import math
import numpy as np
from prismas import uni, mz, V
from raton_ladron import tela


def superficie(p, centro=None, eu=1e-3, ev=1e-3):
    def f(u, v):
        a = np.asarray(p(u, v), float); du = np.asarray(p(u + eu, v), float) - np.asarray(p(u - eu, v), float); dv = np.asarray(p(u, v + ev), float) - np.asarray(p(u, v - ev), float)
        n = np.cross(du, dv); l = float(np.linalg.norm(n)); c = centro(u, v) if callable(centro) else centro
        if l < 1e-14: n = a - np.asarray(c, float) if c is not None else V(0, 1, 0); l = max(1e-9, float(np.linalg.norm(n)))
        n = n/l
        return a, (-n if c is not None and np.dot(n, a - np.asarray(c, float)) < 0 else n)
    return f

def linea(P, cerrada=False, n=6):
    esq = [len(q) > 2 and q[2] > 0 for q in P]; P = np.array([q[:2] for q in P], float); K = len(P); S = []
    for i in range(K if cerrada else K - 1):
        j = (i + 1) % K; a, b = P[i], P[j]; ia = (i - 1) % K if cerrada else max(0, i - 1); ib = (i + 2) % K if cerrada else min(K - 1, i + 2)
        m0 = (b - P[ia])/2 if not esq[i] else (b - a)*.35; m1 = (P[ib] - a)/2 if not esq[j] else (b - a)*.35
        if esq[i] and esq[j]: S.append(a); continue
        for k in range(n): t = k/n; t2, t3 = t*t, t*t*t; S.append((2*t3 - 3*t2 + 1)*a + (t3 - 2*t2 + t)*m0 + (3*t2 - 2*t3)*b + (t3 - t2)*m1)
    if not cerrada: S.append(P[-1])
    return np.array(S)

def espejado(L): return [(-g, y, *r) for g, y, *r in L[::-1] if g != 0] + list(L)

# ------------------------------------------------------------------------------ polígonos
def area(P): x, y = P[:, 0], P[:, 1]; return .5*float(np.sum(x*np.roll(y, -1) - np.roll(x, -1)*y))
def adentro(P, x, y):
    a, b = P, np.roll(P, -1, 0); c = (a[:, 1] > y) != (b[:, 1] > y)
    with np.errstate(divide='ignore', invalid='ignore'): xx = (b[:, 0] - a[:, 0])*(y - a[:, 1])/(b[:, 1] - a[:, 1]) + a[:, 0]
    return bool(np.count_nonzero(c & (x < xx)) % 2)
def distancia(P, x, y, cerrada=True):
    a = P if cerrada else P[:-1]; b = np.roll(P, -1, 0) if cerrada else P[1:]; d = b - a; q = np.array([x, y]) - a; t = np.clip((q*d).sum(1)/np.maximum(1e-12, (d*d).sum(1)), 0, 1)[:, None]; return float(np.sqrt((((q - d*t))**2).sum(1)).min())
def recorta(P, x0, y0, x1, y1):
    """El polígono P dentro de la caja (Sutherland-Hodgman)."""
    for e, s, lim in ((0, 1, x0), (0, -1, x1), (1, 1, y0), (1, -1, y1)):
        if len(P) == 0: return P
        o = []; n = len(P)
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]; da, db = (a[e] - lim)*s, (b[e] - lim)*s
            if da >= 0: o.append(a)
            if (da > 0 and db < 0) or (da < 0 and db > 0): t = da/(da - db); o.append(a + (b - a)*t)
        P = np.array(o)
    if len(P) < 3: return np.zeros((0, 2))
    k = [i for i in range(len(P)) if np.linalg.norm(P[i] - P[i - 1]) > 1e-9]; return P[k] if len(k) > 2 else np.zeros((0, 2))
def orejas(P):
    """Triángulos de un polígono simple, cortando orejas."""
    P = np.asarray(P, float); I = list(range(len(P)))
    if area(P) < 0: I = I[::-1]
    T = []; cr = lambda a, b, c: (P[b][0] - P[a][0])*(P[c][1] - P[a][1]) - (P[b][1] - P[a][1])*(P[c][0] - P[a][0]); vueltas = 0
    while len(I) > 3 and vueltas < 4000:
        ok = False
        for k in range(len(I)):
            a, b, c = I[k - 1], I[k], I[(k + 1) % len(I)]; s = cr(a, b, c); vueltas += 1
            if s <= 1e-14:
                if abs(s) <= 1e-14: I.pop(k); ok = True; break
                continue
            if any(cr(a, b, q) > 1e-14 and cr(b, c, q) > 1e-14 and cr(c, a, q) > 1e-14 for q in I if q not in (a, b, c)): continue
            T.append((a, b, c)); I.pop(k); ok = True; break
        if not ok: break
    if len(I) == 3 and abs(cr(*I)) > 1e-14: T.append(tuple(I))
    return T

def _limpia(q):
    z = [q[0]]
    for x in q[1:]:
        if np.linalg.norm(x - z[-1]) > 1e-7: z.append(x)
    if len(z) > 1 and np.linalg.norm(z[0] - z[-1]) < 1e-7: z.pop()
    return np.array(z)
def _pon(m, X, n, c, mat):
    X = _limpia(np.asarray(X, float))
    if len(X) < 3: return
    w = np.zeros(3)
    for k in range(1, len(X) - 1): w = w + np.cross(X[k] - X[0], X[k + 1] - X[0])
    l = float(np.linalg.norm(w))
    if l < 1e-11: return
    w = w/l
    if np.dot(w, n) < 0: X, w = X[::-1], -w
    m.cara(X, w, c, mat)

def chapa(m, f, borde, du=.1, dv=.1, grosor=.02, col=(1, 1, 1), mat='Metal', dentro=None, canto=None, alza=0.0, esc=(1.0, 1.0), jit=None, interior=True, mat_canto=None, corte=None):
    """col: color o función (u, v, punto, normal, d), con d = distancia al borde en medidas del mundo (esc: cuánto mide una unidad de u y una de v)."""
    P = np.asarray([q[:2] for q in borde], float); P = P[[i for i in range(len(P)) if np.linalg.norm(P[i] - P[i - 1]) > 1e-9]]; P = P if area(P) > 0 else P[::-1]; W = P*np.array(esc); jit = m.jit if jit is None else jit; base = 1 + m.az.uniform(-m.jit_p, m.jit_p)*.6
    u0, v0 = P.min(0); u1, v1 = P.max(0); us = np.linspace(u0, u1, max(1, int(round((u1 - u0)/du))) + 1) if corte is None else np.asarray(corte[0], float); vs = np.linspace(v0, v1, max(1, int(round((v1 - v0)/dv))) + 1) if corte is None else np.asarray(corte[1], float); memo = {}
    def sup(u, v):
        k = (round(float(u), 7), round(float(v), 7))
        if k not in memo: p, n = f(u, v); memo[k] = (p + n*alza, n)
        return memo[k]
    def pinta(c, u, v, p, n, d=0.0): c = c(u, v, p, n, d) if callable(c) else c; return np.clip(np.asarray(c, float)*base*(1 + m.az.uniform(-jit, jit)), 0, 1)
    A, B = P, np.roll(P, -1, 0); lo, hi = np.minimum(A, B), np.maximum(A, B)
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            a, b, c, d = us[i], vs[j], us[i + 1], vs[j + 1]; cruza = bool(np.any((lo[:, 0] < c - 1e-9) & (hi[:, 0] > a + 1e-9) & (lo[:, 1] < d - 1e-9) & (hi[:, 1] > b + 1e-9)))
            if not cruza:
                if not adentro(P, (a + c)/2, (b + d)/2): continue
                L = [np.array([(a, b), (c, b), (c, d), (a, d)])]
            else: Q = recorta(P, a, b, c, d); L = [Q[list(t)] for t in orejas(Q)] if len(Q) > 2 else []
            if not L: continue
            um, vm = (a + c)/2, (b + d)/2; nc = sup(min(max(um, u0), u1), min(max(vm, v0), v1))[1]
            for v in L:
                S = [sup(*q) for q in v]; X = np.array([p for p, _ in S]); N = np.array([n for _, n in S]); cx, cy = v.mean(0); nq = np.zeros(3)
                for k in range(1, len(X) - 1): nq = nq + np.cross(X[k] - X[0], X[k + 1] - X[0])
                nq = uni(nq) if np.linalg.norm(nq) > 1e-12 else nc; nq = nq if np.dot(nq, nc) > 0 else -nq; C = pinta(col, cx, cy, X.mean(0), nq, distancia(W, cx*esc[0], cy*esc[1])); _pon(m, X, nq, C, mat)
                if interior and grosor: _pon(m, X - N*grosor, -nq, pinta(dentro, cx, cy, X.mean(0), -nq) if dentro is not None else C*.45, mat)
    if canto is False or not grosor: return
    pu, pv = us[1] - us[0], vs[1] - vs[0]
    for a, b in zip(P, np.roll(P, -1, 0)):
        k = max(1, int(math.ceil(max(abs(b[0] - a[0])/pu, abs(b[1] - a[1])/pv) - 1e-6))); t = np.array([(b - a)[1], -(b - a)[0]]); t = t/max(1e-9, np.linalg.norm(t))*np.array([pu, pv])*.05
        for i in range(k): q0, q1 = a + (b - a)*i/k, a + (b - a)*(i + 1)/k; (p0, n0), (p1, n1) = sup(*q0), sup(*q1); w = sup(*((q0 + q1)/2 + t))[0] - (p0 + p1)/2; X = np.array([p0, p1, p1 - n1*grosor, p0 - n0*grosor]); _pon(m, X, w, pinta(canto if canto is not None else col, *((q0 + q1)/2), p0, uni(w)), mat_canto or mat)

def relieve(m, f, borde, perfil, col, mat='Metal', alza=0.0, centro=None, esc=(1.0, 1.0), jit=.02):
    """borde: contorno (u, v), mejor si es redondo o de estrella; perfil = [(cuánto se achica hacia el medio, de 0 a 1, alto)...]. La tapa va cerrada en el centro."""
    P = np.asarray([q[:2] for q in borde], float); P = P if area(P*np.array(esc)) > 0 else P[::-1]; c = P.mean(0) if centro is None else np.asarray(centro, float); base = 1 + m.az.uniform(-.02, .02); R = []
    for k, h in perfil: R.append([(lambda q: q[0] + q[1]*(alza + h))(f(*(c + (q - c)*(1 - k)))) for q in P])
    pc, nc = f(*c); tp = pc + nc*(alza + perfil[-1][1]*1.02); n = len(P)
    for i in range(len(R) - 1):
        for j in range(n):
            X = np.array([R[i][j], R[i][(j + 1) % n], R[i + 1][(j + 1) % n], R[i + 1][j]]); w = np.cross(X[2] - X[0], X[3] - X[1]); w = uni(w) if np.linalg.norm(w) > 1e-12 else nc; w = w if np.dot(w, nc) > -1e-6 else -w; _pon(m, X, w, np.clip(np.asarray(col(i, j, X.mean(0), w) if callable(col) else col)*base*(1 + m.az.uniform(-jit, jit)), 0, 1), mat)
    for j in range(n): X = np.array([R[-1][j], R[-1][(j + 1) % n], tp]); _pon(m, X, nc, np.clip(np.asarray(col(len(R), j, X.mean(0), nc) if callable(col) else col)*base*(1 + m.az.uniform(-jit, jit)), 0, 1), mat)

def ribete(m, f, L, r, col, mat='Metal', n=6, cerrada=False, alza=0.0, aplana=1.0, r2=None, jit=.02, paso=None, esc=(1.0, 1.0), cada=None):
    L = [np.asarray(q[:2], float) for q in L]; L = L + [L[0]] if cerrada else L
    if paso:
        Z = [L[0]]
        for a, b in zip(L[:-1], L[1:]): k = max(1, int(math.ceil(math.hypot((b - a)[0]*esc[0], (b - a)[1]*esc[1])/paso))); Z += [a + (b - a)*(i + 1)/k for i in range(k)]
        L = Z
    P = [f(*q) for q in L]; X = [p + k*alza for p, k in P]; K = len(X); secs = []
    for i in range(K):
        a, b = (X[(i - 1) % (K - 1)], X[(i + 1) % (K - 1)]) if cerrada else (X[max(0, i - 1)], X[min(K - 1, i + 1)]); d = uni(b - a); N = P[i][1]; N = uni(N - d*np.dot(N, d)); S = np.cross(N, d); q = r if r2 is None else mz(r, r2, i/(K - 1))
        secs.append(np.array([X[i] + (S*math.cos(t) + N*aplana*math.sin(t))*q for t in (2*math.pi*(k + .5)/n for k in range(n))]))
    if cada: [m.loft(secs[i:i + 2], cada(i), mat, (i == 0 and not cerrada, i == K - 2 and not cerrada), jit, 0) for i in range(K - 1)]
    else: m.loft(secs, col, mat, (not cerrada, not cerrada), jit, .02)

def pano(m, f, us, vs, grosor, col, mat='Pelo', jit=.04): tela(m, [[f(u, v) for u in us] for v in vs], grosor, col, mat, jit)
