"""Colores, materiales y formas del Armadillo caballero: lo que usan Don Rodela, Miga y sus efectos.

Colores: acero claro con ribetes de oro en todo lo que es coraza, piel salmón en lo blando, y turquesa en lo que es de tela o de pluma. En la Fortaleza del Huargo, que es
piedra morada y atardecer, no hay nadie turquesa: se lo encuentra aunque venga rodando. Miga es roja, el color contrario, para que se lea parada delante de él.
La magia del honor es dorada; los avisos, rojos.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from pulga_formas import *
from pulga_formas import C_, lim_, materiales as _materiales, SIN_LUZ as _SIN

# ------------------------------------------------------------------------------ paleta
AC0, AC1, AC2, AC3, AC4, AC5 = C_('#f8fcff', '#d3deee', '#a0b0ca', '#6d7d9b', '#434f6d', '#262e46')          # acero
OR0, OR1, OR2, OR3 = C_('#fff2b0', '#ffd052', '#dd9a2c', '#8c5a1a')                                         # oro
PI0, PI1, PI2, PI3 = C_('#ffdcc6', '#f5b295', '#d3826b', '#955241')                                         # piel salmón
TU0, TU1, TU2, TU3, TU4 = C_('#bdfff1', '#45e3c8', '#17ab9c', '#0e7377', '#0b4752')                         # turquesa
VN0, VN1, VN2, VN3 = C_('#e27f92', '#b03a56', '#792340', '#451226')                                         # cuero vino
CR0, CR1, CR2, CR3 = C_('#fffbf2', '#f4e8d2', '#d6c1a0', '#9d8462')                                         # crema: tela y bigote
MG0, MG1, MG2, MG3 = C_('#ffb08c', '#e8553a', '#b1301f', '#661812')                                         # Miga: rojo hormiga
PE0, PE1, PE2, PE3 = C_('#b98367', '#80503e', '#573128', '#331b18')                                         # pelo castaño: cejas y bigote
NZ0, NZ1, NZ2 = C_('#f08a90', '#c4515f', '#7c2a3a')                                                         # nariz y boca
SAL, VIDRIO, TINTA_ = C_('#ffffff', '#d9f4fb', '#3a2230')

TRAZOS.setdefault(' ', []); TRAZOS.setdefault('Ñ', list(TRAZOS['N']) + [[(.15, 1.16), (.38, 1.28), (.62, 1.14), (.88, 1.26)]])
def materiales(m):
    """Colores medidos para la luz del juego (el sol multiplica por 2): la base de lo mate va en 0,5."""
    _materiales(m); m.material('Acero', (.53, .53, .54), met=.34, rug=.30); m.material('Oro', (.60, .60, .60), met=.36, rug=.30); m.material('Iris', (.42, .42, .42), emis=(.26, .15, .03), fuerza=1.0, rug=.35); m.material('Vidrio', (.46, .48, .50), emis=(.10, .12, .13), fuerza=.7, rug=.15)
    m.material('FxTurq', (.02, .07, .06), emis=(.14, .95, .78), fuerza=1.35, rug=.7); m.material('FxLuz', (.06, .06, .05), emis=(1.0, .84, .42), fuerza=1.6, rug=.7); m.material('FxHonor', (.44, .28, .04), emis=(.40, .22, .01), fuerza=.30, met=.30, rug=.30)
SIN_LUZ = tuple(_SIN) + ('FxTurq', 'FxLuz', 'FxHonor')

def acero(c, n, u=0, v=0):
    """Acero pulido: claro donde mira al cielo, azulado abajo."""
    y = float(n[1]); b = mz(mz(AC3, AC2, lim_(.55 + .9*y)), AC1, lim_(y*1.25 + .10)); b = mz(b, AC0, .55*lim_(y*2.2 - 1.2)); return mz(b, AC4, .45*lim_(-y*1.3 - .2))
def oro(c, n, u=0, v=0): y = float(n[1]); return mz(mz(OR2, OR1, lim_(.50 + .8*y)), OR0, .5*lim_(y*2 - 1.0))
def piel(c, n, u=0, v=0, base=PI1, osc=PI2, cla=PI0): return mz(mz(osc, base, lim_(.45 + .6*float(n[1]))), cla, .5*lim_(float(n[1])*1.6 - .6))
def tela(a=TU3, b=TU2, c=TU1): return lambda q, n, u=0, v=0: mz(mz(a, b, lim_(.42 + .7*float(n[1]) + .25*float(n[2]))), c, .5*lim_(float(n[1])*1.4 - .1))
def cuero(q, n, u=0, v=0): return mz(mz(VN2, VN1, lim_(.45 + .7*float(n[1]))), VN0, .35*lim_(float(n[1])*2 - 1))
_f = lambda F: (lambda u, k, c, n: F(c, n))          # para lofts: (u, lado, centro, normal)
ACERO, ORO, PIEL, CUERO = _f(acero), _f(oro), _f(piel), _f(cuero)
def TELA(*a): return _f(tela(*a))
def malla_cota(c, n, u=0, v=0):
    """Cota de malla: anillitos que se alternan."""
    k = (math.floor(c[1]/.0262) + math.floor((math.atan2(c[0], c[2] + .02) + 9)/(TAU/48))) % 2; return mz(mz(AC5, AC4, .75), mz(AC4, AC3, .62), k)*(1 + .35*lim_(float(n[1])))
def remache(m, p, n, r=.012, col=OR1, mat='Oro'): m.gema(np.asarray(p, float) + uni(n)*r*.10, uni(n), r, r*.62, col, mat, n=7)
def ribete(m, P, r, col=ORO, mat='Oro', n=6, cierra=False, puntas=True):
    P = [np.asarray(q, float) for q in P]; R_ = [r]*len(P)
    if cierra: P = P + [P[0]]; R_ = [r]*len(P)
    elif puntas: R_[0] = R_[-1] = r*.35
    m.tubo(P, R_, col, mat, n=n, jit=.02, tapas=(not cierra, not cierra))
def hormiga_(k=1.0):
    """La hormiga con corona del escudo: contornos (x, y) mirando de frente, cabeza arriba."""
    o = lambda x, y, a, b, n=12: [(k*(x + a*math.cos(t)), k*(y + b*math.sin(t))) for t in (TAU*(i + .5)/n for i in range(n))]
    return [o(0, -.150, .085, .110), o(0, -.005, .048, .055), o(0, .105, .074, .064)], [[(k*x, k*y) for x, y in L] for L in ([(.03, .02), (.13, .075), (.185, .02)], [(.035, -.005), (.145, -.01), (.205, -.075)], [(.03, -.03), (.13, -.085), (.170, -.180)], [(.035, .150), (.075, .215), (.125, .225)])], [(k*x, k*y) for x, y in ((-.085, .185), (-.095, .285), (-.045, .235), (0, .305), (.045, .235), (.095, .285), (.085, .185))]
def disco(m, c, eje, r, h, col, mat='Madera', n=12, bisel=.25, col_canto=None, arriba=Y, jit=.03):
    """El de caracol_formas.py, pero los colores también pueden ser funciones (u, lado, centro, normal)."""
    c = np.asarray(c, float); S, N = marco(eje, arriba); e = uni(eje); cc = col if col_canto is None else col_canto; q = lambda z, f: np.array([c + e*z + (S*math.cos(a) + N*math.sin(a))*r*f for a in (TAU*(k + .5)/n for k in range(n))]); v = lambda w, *a: w(*a) if callable(w) else w
    m.loft([q(-h, 1 - bisel*.6), q(-h*.4, 1), q(h*.4, 1), q(h, 1 - bisel*.6)], lambda u, k, cen, nor: v(col if abs(np.dot(nor, e)) > .8 else cc, u, k, cen, nor), mat, jit=jit, jit_p=.03)
def hexa(a=1.0, b=1.0, k=.94): return [(a*k*math.cos(t), b*k*math.sin(t)) for t in (TAU*(i + .5)/6 for i in range(6))]
