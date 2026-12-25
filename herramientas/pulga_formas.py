"""Colores, materiales y formas de la Pulga luchadora: lo que usan La Picazón, Roncha y sus efectos.

Colores: piel canela, máscara y malla azul cobalto con llamas amarillas, y fucsia en lo que se mueve (el forro de la capa, la cresta, los tirantes). En el pantano, que es verde
apagado, no hay nadie con estos tres; así se la encuentra aunque esté dando vueltas en el aire. La magia de picazón es fucsia; los golpes, amarillos.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from caracol_formas import *
from caracol_formas import C_, lim_

# ------------------------------------------------------------------------------ paleta
Q0, Q1, Q2, Q3, Q4 = C_('#ffd9a8', '#e8a062', '#bf6d3c', '#8a452b', '#552a1e')                         # caparazón canela
VI0, VI1, VI2 = C_('#fff0d2', '#f7cf9b', '#d79f68')                                                    # guata y hocico
AZ0, AZ1, AZ2, AZ3, AZ4 = C_('#a9c4ff', '#5b88fb', '#2f57dd', '#1e389f', '#131f5e')                    # azul cobalto
AM0, AM1, AM2, AM3 = C_('#fff5ae', '#ffdc3f', '#f3a81f', '#ad6a10')                                    # amarillo
FU0, FU1, FU2, FU3 = C_('#ffaad3', '#ff529f', '#dd2478', '#8c1152')                                    # fucsia
BL0, BL1, BL2, BL3 = C_('#ffffff', '#f4efe8', '#d2c9c6', '#9b9095')                                    # cuero blanco, vendas
RR0, RR1, RR2, RR3 = C_('#ffc0a6', '#ff7a60', '#e23f38', '#9d1f2b')                                    # Roncha
LI0, LI1, LI2, LI3 = C_('#eaffa8', '#a8ea4c', '#55ac30', '#215c22')                                    # iris lima
TRAZOS.update({'Y': [[(.02, 1.0), (.50, .50), (.98, 1.0)], [(.50, .50), (.50, 0)]], 'X': [[(.04, 0), (.96, 1.0)], [(.04, 1.0), (.96, 0)]], 'Ú': [[(x, y*.86) for x, y in TRAZOS['U'][0]], [(.42, 1.04), (.74, 1.26)]], 'Á': [[(x, y*.86) for x, y in L] for L in TRAZOS['A']] + [[(.42, 1.04), (.74, 1.26)]], 'É': [[(x, y*.86) for x, y in L] for L in TRAZOS['E']] + [[(.42, 1.04), (.74, 1.26)]], '¿': [[(1 - x, 1 - y) for x, y in L] for L in TRAZOS['?']]})          # letras que faltaban
OSC, OSC2 = C_('#2c1622', '#4a2836'); MEN, = C_('#ffb978',)

def materiales(m):
    """Colores medidos para la luz del juego (el sol multiplica por 2): la base de lo mate va en 0,5."""
    m.material('Piel', (.5, .5, .5), rug=.50); m.material('Mascara', (.5, .5, .5), rug=.38); m.material('Tela', (.5, .5, .5), rug=.85); m.material('Pelo', (.5, .5, .5), rug=.80); m.material('Cuero', (.5, .5, .5), rug=.45); m.material('Barro', (.5, .5, .5), rug=.95)
    m.material('Bronce', (.60, .60, .60), met=.36, rug=.30); m.material('Ojo', (.34, .34, .34), emis=(.42, .41, .40), fuerza=1.0, rug=.35); m.material('Iris', (.42, .42, .42), emis=(.14, .22, .05), fuerza=1.0, rug=.35); m.material('Tinta', (.4, .4, .4), rug=.6); m.material('Brillo', (.05, .05, .05), emis=(1.0, 1.0, 1.0), fuerza=1.25, rug=.4)
    # efectos
    m.material('FxOro', (.05, .04, .01), emis=(1.0, .70, .16), fuerza=1.5, rug=.7); m.material('FxOro2', (.05, .05, .04), emis=(1.0, .92, .62), fuerza=1.7, rug=.7); m.material('FxRojo', (.04, .01, .01), emis=(1.0, .13, .06), fuerza=1.3, rug=.7); m.material('FxAgua', (.10, .14, .18), emis=(.42, .78, 1.0), fuerza=.85, rug=.5)
    m.material('FxRosa', (.08, .02, .05), emis=(1.0, .16, .50), fuerza=1.35, rug=.7); m.material('FxRosa2', (.08, .05, .07), emis=(1.0, .55, .80), fuerza=1.5, rug=.7); m.material('FxVerde', (.03, .06, .01), emis=(.55, .95, .20), fuerza=1.1, rug=.7); m.material('FxAzul', (.02, .03, .08), emis=(.20, .42, 1.0), fuerza=1.4, rug=.7); m.material('FxGris', (.10, .10, .12), emis=(.60, .60, .72), fuerza=.9, rug=.7)
SIN_LUZ = ('Ojo', 'Iris', 'Brillo', 'FxOro', 'FxOro2', 'FxRojo', 'FxAgua', 'FxRosa', 'FxRosa2', 'FxVerde', 'FxAzul', 'FxGris')          # a estos no se les hornea sombra

def calco(m, punto, contorno, col, mat='Mascara', h=.006, hundido=.004, centro=None, borde=None, jit=.03, pasos=(1.0, .62, .06)):
    """Figura plana pegada a una superficie: punto(x, y, alto) la lleva a su lugar. El contorno se tiene que ver entero desde el centro."""
    K = [np.asarray(q, float) for q in contorno]; ce = np.mean(K, 0) if centro is None else np.asarray(centro, float); f = lambda k, a: np.array([punto(*(ce + (q - ce)*k), a) for q in K]); n0 = len(K)
    A = [f(1.0, -hundido), f(1.0, h*.72), f(.965, h)] + [f(k, h) for k in pasos[1:]]; c0 = punto(*ce, 0.0)
    for i in range(len(A) - 1):
        for j in range(n0):
            q = [A[i][j], A[i][(j + 1) % n0], A[i + 1][(j + 1) % n0], A[i + 1][j]]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                n = np.cross(t[1] - t[0], t[2] - t[0]); L = np.linalg.norm(n)
                if L < 1e-10: continue
                n = n/L; ce_ = (t[0] + t[1] + t[2])/3; fu = punto(*ce, 1.0) - c0 if i >= 2 else ce_ - punto(*(ce + (K[j] - ce)*.6), 0.0); t = t if np.dot(n, fu) >= 0 else (t[0], t[2], t[1]); n = n if np.dot(n, fu) >= 0 else -n
                c = borde if (borde is not None and i < 2) else col; c = c(ce_, n) if callable(c) else c; m.cara(np.array(t), n, np.clip(np.asarray(c, float)*(1 + m.az.uniform(-jit, jit)), 0, 1), mat)
    k = len(A) - 1; c = col(c0, uni(punto(*ce, 1.0) - c0)) if callable(col) else col; P = A[k]; n = uni(punto(*ce, 1.0) - c0); q = np.cross(P[1] - P[0], P[2] - P[0]); m.cara(P if np.dot(q, n) > 0 else P[::-1], n, c, mat)
def polar(L, x=0.0, y=0.0, s=1, k=1.0): return [(x + s*k*r*math.cos(math.radians(a)), y + k*r*math.sin(math.radians(a))) for a, r in L]
def estrella_(r, hondo=.46, n=5, x=0.0, y=0.0, gira=0.0): return [(x + (r if i % 2 == 0 else r*hondo)*math.sin(math.pi*i/n + math.radians(gira)), y + (r if i % 2 == 0 else r*hondo)*math.cos(math.pi*i/n + math.radians(gira))) for i in range(2*n)]
def zigzag(n, w, a): return [((-1 if i % 2 else 1)*a, w*(i/(n - 1) - .5)) for i in range(n)]
def sobre(MA, c, d, arriba=Y):
    """Lleva (x, y) en metros a la superficie de una Masa, mirando desde afuera hacia c por la dirección d."""
    c = np.asarray(c, float); d = uni(d); ex = uni(np.cross(arriba, d)); ey = np.cross(d, ex)
    def f(x, y, h=0.0): p = c + ex*x + ey*y; return MA.rayo(p, d, .6, h)
    return f
