"""Roncha, la otra mitad de la pareja: una garrapata redonda, roja y optimista, con la máscara de su ídola en colores al revés. Lleva años con la mano estirada pidiendo el relevo.

Se modela aparte, arriba de todo; el actor la pone en el hombro, colgada de los cordones de la máscara o en el suelo. El cuerpo es una pieza sola porque se infla: una garrapata
que comió puede medir varias veces lo que medía, y ese día llega. La cara, las manos y las botas no crecen con él.
"""
import math
import numpy as np
from pulga_formas import *
from blando import marco3
O_ = V(0, 2.60, 0)                                              # el piso de Roncha mientras se modela
CR = O_ + V(0, .088, 0); RR = np.array([.080, .072, .076])      # centro y radios del cuerpo
OJ = {l: CR + V(s*.0315, .018, .058) for l, s in (('D', 1), ('I', -1))}; ROJ = .0290
HB = {l: CR + V(s*.066, -.004, .018) for l, s in (('D', 1), ('I', -1))}          # de dónde nacen los brazos
PB = {l: CR + V(s*.034, -.060, .006) for l, s in (('D', 1), ('I', -1))}
LBR = .060
def roncha(m):
    q = lambda x, y, z: O_ + V(x, y, z); m.pieza('Roncha', O_, m.nombre); m.pieza('RoCuerpo', CR, 'Roncha'); B = Masa(elip(CR, RR)); f = lambda a, e, h=0.0: B.desde(CR, a, e, h, .3)
    pec = [(f(a, e), r) for a, e, r in ((150, 42, .020), (-140, 20, .017), (180, -8, .021), (118, 6, .014), (-108, 48, .015), (-160, 62, .013), (200, 28, .012))]
    def col(c, n, u, v):
        b = mz(mz(RR2, RR1, lim_(.30 + .8*float(n[1]))), RR3, .55*lim_(-float(n[1]) - .1)); b = mz(b, VI1*1.12, .92*lim_((float(n[2]) - .30)*3.2)*lim_((-float(n[1]) + .30)*3))
        for p, r in pec: b = mz(b, RR0, .8*lim_((r - float(np.linalg.norm(c - p)))/.004))
        return b
    az = np.linspace(-180, 180, 27); malla(m, np.array([[f(a, e) for a in az] for e in (-89, -72, -54, -36, -18, 0, 18, 36, 54, 72, 89)]), col, 'Piel', cv=True, ref=CR, jit=.03)
    # la amarra de la máscara, que le da la vuelta: cuando se infla y rueda, es lo que se ve
    for e0, e1, h_, col_ in ((-7, 13, .0020, AZ2), (-9.5, -6.5, .0034, AM1), (12.5, 15.5, .0034, AM1)): A_ = np.linspace(96, 264, 21); malla(m, np.array([[f(a, e, h_) for a in A_] for e in (e0, (e0 + e1)/2, e1)]), lambda c, n, u, v, col_=col_: mz(col_*.75, col_, lim_(.45 + .7*float(n[1]))), 'Mascara', ref=CR, jit=.03)
    for k in range(5): a = 128 + 26*k; g = lambda x, y, h, a=a: f(a + x, 3 + y, .0035 + h); calco(m, g, estrella_(6.4, .47), BL0, h=.0030, hundido=.001, centro=(0, 0))
    # la máscara: amarilla con llamas azules, un poco grande para él
    m.pieza('RoCara', CR + V(0, 0, .02), 'Roncha'); h_ = .0030; lim = lambda a: -6 - 10*math.cos(math.radians(a*1.7)) if abs(a) < 60 else -8; A = np.linspace(-118, 118, 25)
    malla(m, np.array([[f(a, lim(a) + (86 - lim(a))*k, h_ + .0015) for a in A] for k in (0, .14, .30, .48, .66, .84, 1.0)]), lambda c, n, u, v: mz(AM2, AM1, lim_(.40 + .7*float(n[1]))), 'Mascara', ref=CR, jit=.03); m.tubo([f(a, lim(a), h_ + .002) for a in A], [.0030]*25, BL0, 'Mascara', n=5, jit=.02)
    for l, s in (('D', 1), ('I', -1)):
        a0, e0 = s*31.0, 15.0; g = lambda x, y, h, s=s, a0=a0, e0=e0: f(a0 + s*x/max(.4, math.cos(math.radians(e0 + y))), e0 + y, h + h_); calco(m, g, polar([(-12, 26), (2, 37), (16, 28), (34, 45), (50, 29), (74, 30), (110, 27), (150, 25), (190, 25), (230, 26), (270, 27), (310, 27), (335, 27)]), lambda c, n: mz(AZ3, AZ2, lim_(.4 + .7*float(n[1]))), h=.0032, borde=AZ3, centro=(0, 0), pasos=(1.0, .7, .2))
    for i in range(3): p = f((0, 180, 180)[i], (78, 80, 58)[i], .001); d = uni(uni(p - CR) + V(0, .5, 0)); [m.mechon(p + X*x*.006, uni(d + X*x*.35), (.050, .044, .032)[i]*(1 - .25*abs(x)), .0105, .0080, FU2, FU1 if x else FU0, arriba=Z, mat='Pelo', perfil=((0, .7), (.3, 1), (.7, .6), (1, 0))) for x in (0, 1, -1)]
    # ojos
    for l, s in (('D', 1), ('I', -1)):
        c = OJ[l]; m.pieza('RoOjo' + l, c, 'RoCara'); bola(m, c, ROJ, lambda u, k, p, n: ESCL if n[2] > -.35 else AZ3, 'Ojo', n=13, jit=.01); m.pieza('RoPupila' + l, c, 'RoOjo' + l); d = uni(V(-s*.12, .02, 1)); m.gema(c + d*ROJ*.93, d, .0188, .0036, NEGRO, 'Tinta', n=13, h2=.002); [m.gema(c + uni(d + V(x, y, 0))*ROJ*1.05, uni(d + V(x, y, 0)), r, .0016, BLANCO, 'Brillo', n=7) for x, y, r in ((-.26, .32, .0070), (.24, -.22, .0036), (.02, .46, .0022))]
        for nom, cu in (('RoCierra', -.28), ('RoFeliz', .42)): m.pieza(nom + l, c, 'RoOjo' + l, .002); bola(m, c, ROJ*1.09, lambda u, k, p, n: mz(AZ3, AZ2, lim_(.4 + .6*float(n[1]))), 'Mascara', n=13); m.tubo([c + ROJ*1.13*V(math.sin(a), cu*math.cos(a*1.4) - (.10 if cu > 0 else -.04), math.cos(a)) for a in np.radians(np.linspace(-52, 52, 7))], [.0009] + [.0031]*5 + [.0009], BL0, 'Mascara', n=4, jit=0)
        m.pieza('RoAgua' + l, c, 'RoOjo' + l, .002); m.tubo([c + ROJ*1.12*V(math.sin(a), -.42 - .22*math.cos(a), math.cos(a)*.86) for a in np.radians(np.linspace(-46, 46, 7))], [.001, .0045, .0060, .0066, .0060, .0045, .001], BLANCO, 'FxAgua', n=6, jit=0)
        m.pieza('RoCeja' + l, c + V(0, ROJ*1.05, .010), 'RoOjo' + l); m.tubo([c + V(s*x, ROJ*1.12 + y, .012 + z) for x, y, z in ((-.016, -.002, .004), (0, .003, .006), (.014, .004, .002), (.024, .012, -.006))], [.0035, .0055, .0048, .0010], AM1, 'Mascara', n=5, jit=.02)
    # bocas
    b = lambda a, e, h=.0015: f(a, e, h); m.pieza('RoRisa', b(0, -26), 'RoCara'); m.tubo([b(a, -30 + 12*(a/22)**2) for a in np.linspace(-22, 22, 9)], [.0010] + [.0030]*7 + [.0010], OSC, 'Tinta', n=4, jit=0); p = b(12, -27, .001); m.mechon(p, V(0, -1, .1), .0085, .0040, .0028, BL0, BL0, arriba=Z, mat='Piel', perfil=((0, 1), (.4, .9), (1, 0)))
    m.pieza('RoGrito', b(0, -28), 'RoCara', .002); r = lambda k, h: np.array([b(17*k*math.cos(a), -29 + 15*k*math.sin(a), h) for a in (TAU*(j + .5)/13 for j in range(13))]); m.loft([r(1.14, 0), r(1.0, .0040), r(.90, .0046)], [OSC, BOCA], 'Tinta', (False, True), jit=0); m.gema(b(0, -36, .0055), V(0, -.4, 1), .0105, .0022, LEN, 'Piel', n=9)
    m.pieza('RoMuda', b(0, -28), 'RoCara', .002); m.tubo([b(a, -28) for a in (-8, -4, 0, 4, 8)], [.001, .0028, .0030, .0028, .001], OSC, 'Tinta', n=4, jit=0)
    m.pieza('RoPuchero', b(0, -28), 'RoCara', .002); m.tubo([b(a, -27 - 7*(a/15)**2 + 1.5*math.sin(a*.9)) for a in np.linspace(-15, 15, 9)], [.0010] + [.0030]*7 + [.0010], OSC, 'Tinta', n=4, jit=0)
    # brazos de goma con mano vendada, botitas y las otras patas
    for l, s in (('D', 1), ('I', -1)):
        h = HB[l]; d = uni(V(s*.85, -.15, .50)); m.pieza('RoBrazo' + l, h, 'Roncha'); m.ejes['RoBrazo' + l] = marco3(d, Y); m.tubo([h - d*.012, h + d*LBR*.35, h + d*LBR*.72, h + d*LBR], [.0135, .0125, .0110, .0110], lambda u, k, c, n: mz(RR2, RR1, lim_(.45 + .6*float(n[1]))), 'Piel', n=8, jit=.03)
        w = h + d*LBR; m.pieza('RoMano' + l, w, 'Roncha'); m.ejes['RoMano' + l] = marco3(d, Y); lt = uni(np.cross(Y, d)); m.tubo([w - d*.006, w + d*.006], [.0140, .0140], BL1, 'Tela', n=8); bola(m, w + d*.021, (.0165, .0190, .0140), lambda u, k, c, n: BL1 if u < .45 else mz(RR1, RR0, lim_(.4 + .6*float(n[1]))), 'Tela', n=9, eje=d)
        for j in (-1, 0, 1): m.tubo([w + d*.032 + lt*j*.0095, w + d*.046 + lt*j*.0115, w + d*.052 + lt*j*.012], [.0062, .0060, .0030], RR0, 'Piel', n=6)
        m.tubo([w + d*.012 + Y*.010, w + d*.022 + Y*.024, w + d*.027 + Y*.029], [.0065, .0060, .0030], RR0, 'Piel', n=6)
        p = PB[l]; m.pieza('RoPata' + l, p, 'Roncha'); m.tubo([p + V(0, .014, 0), p, p + V(s*.003, -.014, 0)], [.0125, .0120, .0120], RR2, 'Piel', n=8); m.pieza('RoBota' + l, p + V(s*.003, -.012, 0), 'RoPata' + l); c = p + V(s*.004, -.018, .006); bola(m, c, (.0175, .0125, .0265), lambda u, k, q_, n: BL0 if n[1] > -.5 else AM2, 'Cuero', n=10, eje=Y); aro(m, p + V(s*.003, -.0095, 0), Y, .0135, .0036, AM1, 'Cuero', n=10, n2=5); m.tubo([c + V(x*.009, .0120, .010 + .004*abs(x)) for x in (-1, 0, 1)], [.0020]*3, FU1, 'Tela', n=4)
        for j, (a, e) in enumerate(((62, -34), (112, -30))): p = f(s*a, e, -.004); d2 = uni(p - CR + V(0, -.03, 0)); m.pieza(f'RoGancho{l}{j}', p, 'RoCuerpo'); m.tubo([p, p + d2*.018, p + d2*.030 + V(0, -.010, 0), p + d2*.032 + V(0, -.022, 0)], [.0085, .0070, .0055, .0020], mz(RR3, RR2, .4), 'Piel', n=6, jit=.03)
    # capita, con el nudo al cuello
    k = CR + V(0, .034, -.046); m.pieza('RoCapa', k, 'Roncha'); P = np.array([[CR + V((.050 + .046*v)*math.sin(a)*1.05, .036 - .112*v + .010*math.cos(a*2)*v, -(.052 + .034*v)*math.cos(a*.86) - .012*v) for a in np.radians(np.linspace(-84, 84, 11))] for v in (0, .22, .46, .72, 1.0)]); N = np.array([[uni(q - CR + V(0, .03, 0)) for q in g] for g in P])
    pano(m, P, N, .0035, lambda c, n, u, v: BL0 if u > .85 else mz(FU2, FU1, lim_(.45 + .6*float(n[1]))), 'Tela', dorso=FU3, borde=BL0, jit=.03); m.tubo([CR + V(.062*math.sin(a), .026 - .020*math.cos(a), .068*math.cos(a)) for a in np.radians(np.linspace(-95, 95, 13))], [.0038]*13, FU2, 'Tela', n=5)
    m.roncha = dict(CR=CR, RR=RR, O=O_, HB=HB, PB=PB, L=LBR)
