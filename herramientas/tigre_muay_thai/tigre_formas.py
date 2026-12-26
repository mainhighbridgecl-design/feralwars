"""Colores, materiales y formas del tigre Muay Thai (Ocho) y de Tinta, la puercoespín que le pinta las rayas.

Naranja azafrán, seda magenta y oro: en la selva, que es verde, no hay nadie así. Tinta es añil con puntas blancas, para que se lea parada en el hombro de él.
Las rayas son TINTA, no pelo: trazos de pincel, con la punta seca y tres puntitos al final. Encendidas se vuelven oro. El rojo queda para los avisos del piso.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.environ.get('MOTOR', os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from prismas import *
from fino import *
X, Y, Z, TAU, I3 = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), 2*math.pi, np.eye(3)
lim = lambda x, a=0.0, b=1.0: max(a, min(b, x))
C_ = lambda *h: [rgb(x) for x in h]
NA0, NA1, NA2, NA3, NA4 = C_('#ffb866', '#f9902c', '#e26e16', '#b64c10', '#7c300e')          # naranja azafrán
CR0, CR1, CR2, CR3 = C_('#fff8e8', '#fdebcd', '#ecCfa4', '#c79f70')                          # crema: panza, hocico, por dentro
TI0, TI1, TI2 = C_('#2c2333', '#1a131f', '#100b14')                                          # tinta de las rayas
OR0, OR1, OR2, OR3 = C_('#fff0b4', '#ffcf4a', '#e2a024', '#94601a')                          # oro
MA0, MA1, MA2, MA3, MA4 = C_('#ff9ccb', '#ea2f8b', '#bd1669', '#7f0c49', '#470629')          # seda magenta
SO0, SO1, SO2, SO3 = C_('#fbf0d8', '#e6d0a6', '#c0a06c', '#86653c')                          # soga
JA0, JA1, JA2 = C_('#ffffff', '#f4f3e4', '#cfe3a6')                                          # jazmín
CA0, CA1, CA2 = C_('#ffd04a', '#ff9d1c', '#e87008')                                          # caléndula
AN0, AN1, AN2, AN3, AN4 = C_('#a9a6ee', '#6d69c4', '#47438f', '#2c295f', '#191738')          # Tinta, añil
CP0, CP1, CP2 = C_('#fff6ea', '#e9d3c0', '#b8937c')                                          # cara y puntas de Tinta
NZ0, NZ1, NZ2 = C_('#f7a7a0', '#d9716f', '#8e3b45')                                          # nariz, lengua, boca
BO0, BO1 = C_('#7a2436', '#3a0d1c'); DI0, DI1 = C_('#fffdf4', '#eadfc4')                     # boca honda, dientes
VE0, VE1, VE2 = C_('#7fd06a', '#3f9a4a', '#1f5f3a')                                          # hojas
IR0, IR1, IR2 = C_('#fff07a', '#ffb51e', '#c96a08'); NEG = rgb('#0d0a14')                    # iris ámbar

MATS = {                                                                                     # cómo le pega la luz a cada cosa (lado Blender)
 'Pelo': dict(rug=.82, tela=.35, tela_rug=.45, tela_col=(1, .86, .66), sss=.05), 'Tinta': dict(rug=.58, brillo=.10, brillo_rug=.38, espec=.25), 'TintaLuz': dict(rug=.4, emis=(1.0, .50, .07), fuerza=2.4), 'Piel': dict(rug=.48, brillo=.25, brillo_rug=.3, sss=.25),
 'Ojo': dict(rug=.18, brillo=1.0, brillo_rug=.03), 'Pupila': dict(rug=.9, espec=0), 'Vidrio': dict(vidrio=1.42, rug=.015), 'Cuero': dict(rug=.40, brillo=.55, brillo_rug=.16, sss=.22, piel=(330, .55, .0035)), 'Encia': dict(rug=.30, brillo=.9, brillo_rug=.10, sss=.35, piel=(140, .25, .003)), 'Lengua': dict(rug=.42, brillo=.55, brillo_rug=.18, sss=.35), 'Marfil': dict(rug=.30, brillo=.7, brillo_rug=.12, sss=.20, grano=(60, .05, (6, 6, .5))), 'Iris': dict(rug=.45, emis='col', fuerza=.42), 'Brillo': dict(rug=.2, emis=(1, 1, 1), fuerza=3.0), 'Seda': dict(rug=.32, tela=.9, tela_rug=.25, tela_col=(1, .75, .9), espec=.5), 'Oro': dict(rug=.24, met=1.0), 'CueroCollar': dict(rug=.48, brillo=.30, brillo_rug=.25, piel=(420, .35, .002)), 'Plata': dict(rug=.26, met=.95), 'Esmalte': dict(rug=.20, brillo=1.0, brillo_rug=.04), 'HiloOro': dict(rug=.36, met=.80), 'Lame': dict(rug=.40, met=.85, grano=(900, .30)), 'Tejido': dict(rug=.88, tela=.25, grano=(700, .25)),
 'Soga': dict(rug=.95, grano=(260, .35)), 'Tela': dict(rug=.85, tela=.3), 'Flor': dict(rug=.7, sss=.3), 'Diente': dict(rug=.25, brillo=.6), 'Pua': dict(rug=.35, brillo=.4), 'Coco': dict(rug=.7, grano=(60, .5)), 'OroLiquido': dict(rug=.14, met=1.0, emis=(1.0, .46, .05), fuerza=.30), 'Hoja': dict(rug=.5, brillo=.2),
 'TintaCoco': dict(rug=.7, espec=.03, base=(.55, .36, .03), emis=(1.0, .42, 0), fuerza=.16),          # mira al cielo y recibe toda la luz: oscura y sin reflejo; con más, se lava a durazno
 'Aviso': dict(rug=.6, emis=(1.0, .10, .05), fuerza=4.0), 'Madera': dict(rug=.7, grano=(18, .5, (1, 8, 1)))}
def materiales(m):
    for n in MATS: m.material(n)

# ------------------------------------------------------------------------------ colores según hacia dónde mira la cara
def pelo(n, a=NA3, b=NA1, c=NA0): y = float(n[1]); return mz(mz(a, b, lim(.62 + .62*y)), c, .45*lim(y*1.5 - .45))
def crema(n): y = float(n[1]); return mz(mz(CR2, CR1, lim(.65 + .6*y)), CR0, .6*lim(y*1.5 - .1))
def oro(n): y = float(n[1]); return mz(mz(OR2, OR1, lim(.55 + .7*y)), OR0, .5*lim(2*y - 1))
def seda(n): y = float(n[1]); return mz(mz(MA3, MA1, lim(.55 + .7*y + .15*float(n[2]))), MA0, .30*lim(1.6*y - .5))
_f = lambda F: (lambda u, k, c, n: F(n))
ORO, SEDA, CREMA, PELO = _f(oro), _f(seda), _f(crema), _f(pelo)
MECHA = ((0, .75), (.30, 1.0), (.68, .66), (1, 0))

def aro(m, c, eje, R, r, col, mat='Oro', n=16, k=6, ry=None, fase=0, arriba=Y, **q):
    """Anillo alrededor de c."""
    S, N = marco(eje, arriba); c = np.asarray(c, float); e = uni(eje); ry = R if ry is None else ry
    P = [c + S*math.cos(a)*R + N*math.sin(a)*ry for a in (TAU*(i + fase)/n for i in range(n + 1))]; secs = []
    for i in range(n + 1): a = TAU*(i + fase)/n; o = uni(S*math.cos(a)*ry + N*math.sin(a)*R); secs.append(np.array([P[i] + (o*math.cos(b) + e*math.sin(b))*r for b in (TAU*(j + .5)/k for j in range(k))]))
    m.loft(secs, col, mat, (False, False), **q)
def soga(m, P, r, cols=(SO0, SO1, SO2), mat='Soga', paso=1.6, k=3, n=5, **q):
    """Cuerda trenzada de verdad: k cabos que giran alrededor de la línea P, cada uno hecho de hilos (ropa_fina.cuerda)."""
    from ropa_fina import cuerda
    cuerda(m.piezas[m.act]['caras'], P, r, cols, mat, paso, k, hilos=n if mat != 'Seda' else 7, pelusa=1.0 if mat == 'Soga' else .0)
def bola(m, c, r, col, mat='Pelo', n=10, k=6, R=I3, **q):
    r = np.asarray(r, float)*np.ones(3); c = np.asarray(c, float)
    m.loft([np.array([c + R @ (r*V(math.sin(b)*math.cos(a), math.cos(b), math.sin(b)*math.sin(a))) for a in (TAU*(i + .5*(j % 2)*0)/n for i in range(n))]) for j, b in enumerate(math.pi*(j + .001)/k if j < k else math.pi*.9999 for j in range(k + 1))], col, mat, (False, False), **q)
def flor(m, c, eje, r, col, nucleo, n=5, mat='Flor', az=None, abre=.5):
    az = az or random.Random(3); S, N = marco(eje, Y); e = uni(eje); f0 = az.random()*TAU
    for i in range(n): a = f0 + TAU*i/n; d = S*math.cos(a) + N*math.sin(a); m.mechon(np.asarray(c, float), d*(1 - abre) + e*abre, r, r*.42, r*.10, col, mz(col, V(1, 1, 1), .25), arriba=e, dobla=-e*.22, mat=mat, quilla=.4, perfil=((0, .45), (.45, 1), (.8, .8), (1, .25)), jit=.05)
    m.gema(np.asarray(c, float) + e*r*.10, e, r*.20, r*.16, nucleo, mat, n=6)
