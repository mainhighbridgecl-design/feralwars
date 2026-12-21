"""Formas simples (caras planas) para adornar el Espectro: cajas, prismas, gotas, hojas, llamas, anillos."""
import math
import numpy as np

def _n(v):
    v = np.asarray(v, float); l = np.linalg.norm(v)
    return v/l if l > 1e-12 else np.array([0, 1.0, 0])

def base_de(d, ref=None):
    d = _n(d)
    if ref is None:
        ref = np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(d, ref); u = _n(u)
    v = np.cross(u, d)
    return d, u, v

def rot_azar(rnd):
    q = rnd.normal(size=4); q /= np.linalg.norm(q)
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

def _caras(tris):
    """tris: lista de triángulos (3 puntos). Devuelve P, N, I con normal plana por cara."""
    P = np.array([p for t in tris for p in t], float)
    N = []
    for t in tris:
        n = np.cross(np.asarray(t[1]) - t[0], np.asarray(t[2]) - t[0])
        N += [_n(n)]*3
    return P, np.array(N), np.arange(len(P))

def caja(c, d, L, w, h, ref=None):
    d, u, v = base_de(d, ref)
    c = np.asarray(c, float)
    ax = [d*L/2, u*w/2, v*h/2]
    P, N, I = [], [], []
    for k in range(3):
        a = ax[k]; b = ax[(k+1) % 3]; e = ax[(k+2) % 3]
        nrm = _n(a)
        for s in (1, -1):
            o = len(P); cf = c + s*a
            q = [cf - b - e, cf + b - e, cf + b + e, cf - b + e]
            if s < 0: q = q[::-1]
            P += q; N += [s*nrm]*4
            I += [o, o+1, o+2, o, o+2, o+3]
    return np.array(P), np.array(N), np.array(I)

def cubo(c, s, R=None):
    if R is None: R = np.eye(3)
    return caja(c, R[:, 0], s, s, s, ref=R[:, 1])

def prisma(c0, eje, largo, radio, lados=6, punta=0.0, punta_abajo=0.0, radio_arriba=None, giro=0.0):
    """Prisma de 'lados' caras desde c0 a lo largo de 'eje'; con pirámide arriba (punta) y abajo opcional."""
    d, u, v = base_de(eje)
    c0 = np.asarray(c0, float)
    ra = radio if radio_arriba is None else radio_arriba
    ang = [giro + 2*math.pi*k/lados for k in range(lados)]
    abajo = [c0 + (math.cos(a)*u + math.sin(a)*v)*radio for a in ang]
    arriba = [c0 + d*largo + (math.cos(a)*u + math.sin(a)*v)*ra for a in ang]
    tris = []
    for k in range(lados):
        k2 = (k + 1) % lados
        tris += [(abajo[k], abajo[k2], arriba[k2]), (abajo[k], arriba[k2], arriba[k])]
    tope = c0 + d*(largo + punta)
    for k in range(lados):
        tris.append((arriba[k], arriba[(k+1) % lados], tope))
    fondo = c0 - d*punta_abajo
    for k in range(lados):
        tris.append((abajo[(k+1) % lados], abajo[k], fondo))
    return _caras(tris)

def bipiramide(c, eje, alto_arriba, alto_abajo, radio, lados=6, giro=0.0):
    d, u, v = base_de(eje)
    c = np.asarray(c, float)
    anillo = [c + (math.cos(giro + 2*math.pi*k/lados)*u + math.sin(giro + 2*math.pi*k/lados)*v)*radio for k in range(lados)]
    a = c + d*alto_arriba; b = c - d*alto_abajo
    tris = []
    for k in range(lados):
        k2 = (k + 1) % lados
        tris += [(anillo[k], anillo[k2], a), (anillo[k2], anillo[k], b)]
    return _caras(tris)

def gota(c, radio, largo, abajo=(0, -1, 0)):
    """Gota: cono largo arriba y panza redonda abajo (c = centro de la panza)."""
    d = -_n(abajo)
    P1, N1, I1 = bipiramide(c, d, largo, radio*0.9, radio, lados=6)
    P2, N2, I2 = bipiramide(np.asarray(c) - d*radio*0.25, d, radio*0.6, radio*0.75, radio*0.92, lados=6, giro=math.pi/6)
    return juntar([(P1, N1, I1), (P2, N2, I2)])

def hoja(c, dir, largo, ancho, normal, grosor=None):
    d = _n(dir); n = _n(normal - np.dot(normal, d)*d)
    s = np.cross(d, n)
    g = grosor if grosor is not None else ancho*0.12
    c = np.asarray(c, float)
    a = c + d*largo*0.55; b = c - d*largo*0.45
    l = c + s*ancho*0.5 + d*largo*0.05; r = c - s*ancho*0.5 + d*largo*0.05
    t = c + n*g*0.5; u = c - n*g*0.5
    tris = [(a, l, t), (l, b, t), (b, r, t), (r, a, t), (l, a, u), (b, l, u), (r, b, u), (a, r, u)]
    return _caras(tris)

def esfera(c, r, sub=1):
    t = (1 + 5**0.5)/2
    V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    V = [np.array(p)/np.linalg.norm(p) for p in V]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    tris = [(V[a], V[b], V[c_]) for a, b, c_ in F]
    for _ in range(sub):
        nt = []
        for a, b, c_ in tris:
            ab = _n(a + b); bc = _n(b + c_); ca = _n(c_ + a)
            nt += [(a, ab, ca), (b, bc, ab), (c_, ca, bc), (ab, bc, ca)]
        tris = nt
    c = np.asarray(c, float)
    return _caras([(c + a*r, c + b*r, c + d*r) for a, b, d in tris])

def anillo(c, normal, radio, grosor, n=16, alto=None, fase=0.0):
    nrm, u, v = base_de(normal)
    out = []
    L = 2*math.pi*radio/n*1.08
    for k in range(n):
        a = fase + 2*math.pi*(k + 0.5)/n
        p = np.asarray(c) + (math.cos(a)*u + math.sin(a)*v)*radio
        t = -math.sin(a)*u + math.cos(a)*v
        out.append(caja(p, t, L, grosor, alto if alto else grosor, ref=nrm))
    return juntar(out)

def juntar(lista):
    P, N, I = [], [], []; base = 0
    for p, n, i in lista:
        P.append(p); N.append(n); I.append(np.asarray(i) + base); base += len(p)
    if not P:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0, int)
    return np.concatenate(P), np.concatenate(N), np.concatenate(I)

def mover(malla, M):
    """Aplica una matriz 4x4 (posiciones) y su parte de giro (normales)."""
    P, N, I = malla
    P2 = P @ M[:3, :3].T + M[:3, 3]
    A = np.linalg.inv(M[:3, :3]).T
    N2 = N @ A.T
    N2 /= np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-12)
    return P2, N2, I

class Malla:
    """Junta piezas por material. Cada pieza puede llevar un color de vértice (para materiales con 'vc')."""
    def __init__(self):
        self.m = {}
    def add(self, mat, malla, color=None):
        P, N, I = malla
        if len(P) == 0: return
        C = None if color is None else np.repeat(np.asarray(color, float)[None, :], len(P), 0)
        self.m.setdefault(mat, []).append((P, N, I, C))
    def unir(self, otra):
        for k, v in otra.m.items(): self.m.setdefault(k, []).extend(v)
    def materiales(self):
        out = {}
        for mat, piezas in self.m.items():
            P, N, I, C = [], [], [], []; base = 0; usa_c = any(p[3] is not None for p in piezas)
            for p, n, i, c in piezas:
                P.append(p); N.append(n); I.append(np.asarray(i) + base); base += len(p)
                if usa_c: C.append(c if c is not None else np.ones((len(p), 3)))
            out[mat] = (np.concatenate(P), np.concatenate(N), np.concatenate(I), np.concatenate(C) if usa_c else None)
        return out
