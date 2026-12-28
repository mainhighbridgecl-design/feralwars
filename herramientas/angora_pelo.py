"""Colores del pelaje del Angora y las ayudas para peinarlo sobre el cuerpo y la ropa. El pelaje mismo está en angora_pelaje.py.

  Peine(caps)             el cuerpo ya en su pose, hecho de cápsulas: saca un punto a la superficie, así el pelo cae por encima sin atravesar nada
  spl(P, K)               curva suave por unos puntos
  cinta(m, P, N, ...)     una cinta con la cara plana hacia N: sirve para lenguas de fuego y para lo que no es pelo
"""
import math, random
import numpy as np
from prismas import *

X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
W0, W1, W2, W3, W4, W5, W6 = (rgb(c) for c in ('#ffffff', '#f8f7fd', '#e9ebf6', '#d3d7ea', '#b6bcd9', '#9098bd', '#69709a'))      # de nieve a perla y a sombra: los siete tonos del Maine Coon, en blanco
C0, C1, C2 = (rgb(c) for c in ('#fffdf7', '#f6efe8', '#dcd4d8'))                                                       # la nieve donde le da el sol: pechera, guantes y calcetines
N0, N1, N2, N3, N4, N5, M0, M1 = W0, W1, W2, W3, W4, W5, C0, C1
TONOS = ((W3, W0, W0), (W4, W1, W0), (W3, C0, C0), (W3, W1, W1), (W4, C0, W0))
SEDA = ((0, .46), (.09, .74), (.22, .95), (.38, 1.0), (.54, .97), (.69, .84), (.81, .63), (.91, .36), (1, 0))          # el ancho a lo largo: pareja y con la punta fina
LLAMA = ((0, .40), (.10, .74), (.24, .97), (.36, 1.0), (.50, .90), (.64, .72), (.78, .47), (.90, .22), (1, 0))         # mechón de pincel: ancho arriba y una punta larga y fina
CORTA = ((0, .60), (.18, .92), (.42, 1.0), (.66, .84), (.85, .50), (1, 0))
PLUMA = ((0, .34), (.10, .60), (.26, .84), (.46, 1.0), (.66, 1.0), (.80, .88), (.91, .60), (1, .10))                   # punta redonda, de pluma


def spl(P, K=10):
    """Curva suave por los puntos P (Catmull-Rom), en K + 1 puntos."""
    P = [np.asarray(q, float) for q in P]; Q = [P[0]*2 - P[1]] + P + [P[-1]*2 - P[-2]]; n = len(P) - 1; o = []
    for i in range(K + 1):
        u = i/K*n; a = min(n - 1, int(u)); t = u - a; p0, p1, p2, p3 = Q[a:a + 4]; o.append(.5*((2*p1) + (p2 - p0)*t + (2*p0 - 5*p1 + 4*p2 - p3)*t*t + (3*p1 - p0 - 3*p2 + p3)*t**3))
    return o

def tinte(tono, k=1.0):
    """El color de una hebra: raíz en sombra, punta de nieve, y los cantos apenas más fríos que el lomo: así se lee cada una aunque todas sean blancas."""
    a, b, c = tono
    def f(u, lado, cc, n): q = mz(a, b, min(1, u/.34)**.8) if u < .34 else mz(b, c, (u - .34)/.66); return q*(k if lado == 1 else k*V(.915, .92, .97) if lado in (0, 2) else k*V(.70, .70, .82))
    return f

def cinta(m, P, N, w, g, tono, perfil=SEDA, mat='Pelo', jit=.010, jit_p=.030, k=1.0, plano=.52):
    K = len(P) - 1; secs = []
    for u, f in perfil:
        i = u*K; a = int(min(K - 1, i)); c = mz(P[a], P[a + 1], i - a); d = uni(mz(P[min(K, a + 1)] - P[a], P[min(K, a + 2)] - P[min(K - 1, a + 1)], (i - a)*.5)); n = mz(N[a], N[a + 1], i - a); n = uni(n - d*np.dot(n, d)); S = cruz(n, d); f = max(f, 1e-3)
        secs.append(np.array([c + S*w*f, c + S*w*plano*f + n*g*f, c - S*w*plano*f + n*g*f, c - S*w*f, c - n*g*.45*f]))
    m.loft(secs, tinte(tono, k) if not callable(tono) else tono, mat, (True, False), jit, jit_p)

class Peine:
    """El cuerpo en su pose, hecho de cápsulas (a, b, radio en a, radio en b). fuera() saca un punto a la superficie y dice hacia dónde es afuera."""
    def __init__(s, caps, piso=.012): s.c = [(np.asarray(a, float), np.asarray(b, float), float(ra), float(rb)) for a, b, ra, rb in caps]; s.piso = piso
    def fuera(s, x, mg, vueltas=3):
        n_, hondo = None, -1e9
        for _ in range(vueltas):
            toca = False
            for a, b, ra, rb in s.c:
                ab = b - a; q = float(np.dot(ab, ab)); t = min(1.0, max(0.0, float(np.dot(x - a, ab))/q)) if q > 1e-12 else 0.0; c = a + ab*t; r = ra + (rb - ra)*t + mg; d = x - c; l = math.sqrt(float(np.dot(d, d))) or 1e-9; p = r - l
                if p > hondo: hondo, n_ = p, d/l
                if p > 1e-5: x = c + d/l*r; toca = True
            if not toca: break
        if x[1] < s.piso: x = V(x[0], s.piso, x[2])
        return x, n_, hondo
    def cae(s, p, d0, n0, L, peso=.55, dura=.62, mg=(.004, .040), vi=0, hacia=None, riza=0.0, onda=0.0, K=10, choca=True):
        """Una hebra que nace en p hacia d0 y se va rindiendo a su peso. dura: cuánto se resiste (1 = alambre). hacia: hacia dónde la peinaron; riza: cuánto se
        le levanta la punta; onda: S hacia los costados; mg: a cuánto de la piel corre, en la raíz y en la punta."""
        x = np.asarray(p, float).copy(); d = uni(np.asarray(d0, float)); P, N = [x.copy()], [uni(np.asarray(n0, float))]; h = L/K; f = uni(np.asarray(hacia, float)) if hacia is not None else d; n = N[0]
        for i in range(K):
            u = (i + 1)/K; me = uni(f*(1 - peso) - Y*peso + vi*u); a = 1 - dura**(1 + .5*u); d = uni(d*(1 - a) + me*a)
            if onda: d = uni(d + uni(cruz(n, d))*onda*math.cos(2*math.pi*u*.95 + .5))
            if riza and u > .62: d = uni(d + (n*.9 + Y*.35)*riza*(u - .62)/.38)
            y = x + d*h
            if choca:
                y, nn, hon = s.fuera(y, mg[0] + (mg[1] - mg[0])*u); d2 = y - x; l = np.linalg.norm(d2)
                if l > 1e-6: d = d2/l
                k = min(1, max(0, 1 + hon/.10)); n = uni(n*(1 - k*.75) + (nn if nn is not None else n)*k*.75)
            n = uni(n - d*np.dot(n, d)); x = y; P.append(x.copy()); N.append(n.copy())
        return P, N
