"""Efectos del Oso forzudo. Todas son piezas Fx: nacen escondidas (escala 0.002) y cuelgan de la raíz.

Comunes    FxAviso FxEstrella FxPolvo (nieve que salta) FxZeta FxSudor FxBrillo FxMarca0-2 FxMarcaL0-2 FxOnda0-2 FxChispa FxCopo FxTrozo FxVapor FxRaya FxPalma FxGrieta FxHoyo
Gracias    FxTaza FxTazaA FxTazaB FxMoco FxPlato            Físicos  FxAire0-2 FxLosa FxHueco FxRoca
Mágicos    FxPua0-17  FxBola0-2  FxCristal0-13 FxCanasto  FxManoN0-1  FxBolon FxVentisca0-11  FxAbanico FxTornado0-4  FxBrazo0-5 FxAureola  FxAstro0-6 FxLinea0-5 FxZarpa
"""
import math
import numpy as np
from prismas import *
try: from prismas import cruz          # la rápida; las prismas.py que no la traen usan la de numpy
except ImportError: from numpy import cross as cruz
from raton_ladron import bola, aro, disco
from oso import (X, Y, Z, TAU, BLANCO, NEGRO, malla, lim_, F0, F1, F2, F3, F4, C0, C1, C2, H0, H1, H2, R0, R1, R2, R3, A0, A1, A2, A3, O0, O1, O2, O3, S0, S1, S2, S3, M0, M1, M2, K0, K1, K2, K3, G0, G1, G2, G3, N0, N1, N2, P0, P1, P2, J0, J1, J2, RAIZ_P)
VELOS = {'FxBrazo': .74, 'FxTornado': .60, 'FxZarpa': .80, 'FxAureola': .80}
FX = dict(Estrella=6, Polvo=12, Zeta=3, Sudor=3, Brillo=5, Chispa=10, Copo=12, Trozo=12, Vapor=8, Raya=6, Palma=8, Onda=3, Marca=3, MarcaL=3, Aire=3, Pua=18, Bola=3, Cristal=14, ManoN=2, Ventisca=12, Tornado=5, Brazo=6, Astro=7, Linea=6)
O_ = V(0, .5, 0)
OSA = [V(*q) for q in ((-1.12, 2.62, .10), (-.70, 2.80, .10), (-.34, 2.72, .10), (.04, 2.58, .10), (.12, 2.22, .10), (.66, 2.20, .10), (.72, 2.62, .10))]          # el carro: vara y cajón
E0, E1, E2, E3 = (rgb(c) for c in ('#f4feff', '#b6f0ff', '#58c4fb', '#1c74d2'))          # hielo
T0, T1, T2 = (rgb(c) for c in ('#b98a5c', '#8a5f3b', '#543620'))                          # tierra del ring
hielo = lambda u, k, c, n: mz(E3, E0, lim_(.42 + .50*n[1] + .22*((k % 3) - 1)))
nieve = lambda u, k, c, n: mz(N2, N0, lim_(.45 + .55*n[1]))

def estrella5(m, o, r1, r2, h, col, mat, n=5):
    A = [V(math.cos(TAU*k/(2*n) + math.pi/2), math.sin(TAU*k/(2*n) + math.pi/2), 0)*(r1 if k % 2 == 0 else r2) for k in range(2*n)]
    for s in (1, -1):
        for k in range(2*n): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % (2*n)]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, col, mat)
def plano(m, P, col, mat, y=0.0, o=(0, 0, 0)):
    """Polígono acostado en el piso (lista de (x, z)), mirando hacia arriba."""
    import mapbox_earcut as ec
    v = np.array(P, float); T = ec.triangulate_float64(v, np.array([len(v)], np.uint32)).reshape(-1, 3)
    for t in T:
        q = np.array([V(v[i][0], y, v[i][1]) + np.asarray(o, float) for i in t]); n = Modelo._normal(q); q = q if n[1] > 0 else q[::-1]; m.cara(q, Y, col, mat)
def cristal(m, b, d, L, r, n=6, col=hielo, mat='Seda', giro_=0.0):
    """Cristal de hielo: prisma que se ensancha y termina en punta, un tono por cara."""
    S, N = marco(uni(d), Z if abs(uni(d)[2]) < .9 else X); d = uni(d); m.loft([ovalo(b + d*L*t, S, N, r*w, r*w, n=n, p=2, fase=giro_) for t, w in ((0, .72), (.16, 1.0), (.66, .84), (1.0, .02))], col, mat, jit=.05)
def zarpa(m, f, k, col, mat, almo=None, mat2=None, abre=1.0, garra=None):
    """Una manaza abierta: dedos hacia +y, palma hacia +z. f(x, y, z) la lleva a su lugar; k = tamaño."""
    e = lambda x, y, z: f(x*k, y*k, z*k); d_ = lambda v: uni(f(*v) - f(0, 0, 0)); ex, ey, ez = d_((1, 0, 0)), d_((0, 1, 0)), d_((0, 0, 1))
    m.loft([ovalo(e(0, y, z), ex, ez, w*k, h*k, n=12, p=2.4) for y, w, h, z in ((-.10, .17, .11, 0), (.02, .23, .13, 0), (.18, .26, .125, 0), (.30, .25, .11, 0), (.36, .20, .08, 0))], col, mat, jit=.03)
    for i, (x, L) in enumerate(((-.19, .86), (-.065, 1.0), (.065, 1.0), (.19, .86))):
        a = x*.55*abre; P = [e(x, .28, 0), e(x + a*.12, .40, 0), e(x + a*.26, .40 + .14*L, .012), e(x + a*.36, .40 + .22*L, .02)]; m.tubo(P, [.070*k, .072*k, .062*k, .026*k], col, mat, n=8, jit=.03)
        if garra is not None: m.mechon(P[2], uni(P[3] - P[2]), .16*k, .026*k, .024*k, garra, garra, arriba=ez, mat=mat2 or mat, perfil=((0, .8), (.3, 1), (1, 0)), jit=0)
        if almo is not None: m.gema(e(x + a*.24, .40 + .11*L, .072), ez, .042*k, .018*k, almo, mat2 or mat, n=8, jit=0)
    P = [e(.18, .05, .01), e(.30, .14, .03), e(.36, .24, .04), e(.38, .29, .04)]; m.tubo(P, [.072*k, .070*k, .056*k, .024*k], col, mat, n=8, jit=.03)
    if almo is not None: m.gema(e(0, .12, .118), ez, .125*k, .030*k, almo, mat2 or mat, n=10, aplana=.85, jit=0)
def huella(m, o, k, mat, col=BLANCO, z=.0, eje=Z, arriba=Y):
    """Huella de zarpa plana."""
    S, N = marco(eje, arriba); q = lambda x, y: np.asarray(o, float) + S*x*k + N*y*k + uni(eje)*z
    m.gema(q(0, -.10), eje, .135*k, .014, col, mat, n=10, arriba=arriba, aplana=.80, jit=0, jit_p=0); [m.gema(q(x, y), eje, r*k, .014, col, mat, n=8, arriba=arriba, aplana=1.2, jit=0, jit_p=0) for x, y, r in ((-.150, .045, .046), (-.055, .125, .052), (.055, .125, .052), (.150, .045, .046))]


def efectos(m, o=O_):
    chico = lambda n, p=o: m.pieza(n, p, RAIZ_P, escala=.002); az = m.az
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.075, .026), (.165, .056), (.190, .046))], BLANCO, 'FxRojo', jit=0, jit_p=0); m.caja(o + V(0, -.140, 0), X, Y, Z, (.033, .032, .028), BLANCO, 'FxRojo', b=.5, jit=0, jit_p=0)
    for i in range(FX['Estrella']): chico(f'FxEstrella{i}'); estrella5(m, o, .190, .076, .048, BLANCO, 'FxSol'); estrella5(m, o, .106, .046, .066, BLANCO, 'Brillo')
    for i in range(FX['Polvo']):
        chico(f'FxPolvo{i}')
        for dx, dy, dz, r in ((0, 0, 0, .080), (.072, .020, .020, .058), (-.066, .028, -.020, .056), (.010, .070, .0, .052)): bola(m, o + V(dx, dy, dz), r, lambda u, k, c, n: mz(N2, N0, lim_(.40 + .6*n[1])), n=8, jit=.03)
    for i in range(FX['Zeta']): chico(f'FxZeta{i}'); m.caja(o + V(0, .062, 0), X, Y, Z, (.060, .016, .014), BLANCO); m.caja(o - V(0, .062, 0), X, Y, Z, (.060, .016, .014), BLANCO); d = uni(V(.092, .108, 0)); m.caja(o, d, uni(cruz(Z, d)), Z, (.072, .016, .0138), BLANCO)
    for i in range(FX['Sudor']): chico(f'FxSudor{i}'); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=7, p=2) for y, r in ((-.030, .007), (-.021, .021), (0, .025), (.021, .015), (.045, .001))], [E2, E0], 'Seda', jit=.02)
    for i in range(FX['Brillo']):
        chico(f'FxBrillo{i}')
        for k in range(4): a = math.pi*k/4; d = V(math.cos(a), math.sin(a), 0); L = .150 if k % 2 == 0 else .068; [m.mechon(o, d*s, L, .014, .010, BLANCO, BLANCO, arriba=Z, mat='Brillo', perfil=((0, 1), (1, 0)), jit=0, jit_p=0) for s in (1, -1)]
    for i in range(FX['Chispa']):
        chico(f'FxChispa{i}'); k = .7 + .3*(i % 3)
        for e in (Y, X*.55): m.loft([ovalo(o + e*v*k, *marco(uni(e)), r*k, r*k*.5, n=4, p=2) for v, r in ((-.120, .002), (0, .028), (.120, .002))], BLANCO, ('FxSol', 'Brillo', 'FxHielo')[i % 3], jit=0, jit_p=0)
    for i in range(FX['Copo']):          # copos de seis brazos
        chico(f'FxCopo{i}'); k = .7 + .25*(i % 3)
        for a in range(3): d = V(math.cos(a*math.pi/3), math.sin(a*math.pi/3), 0); m.caja(o, d, uni(cruz(Z, d)), Z, (.050*k, .0060*k, .0050*k), F0, 'Pelo', b=.2, jit=0)
        for a in range(6): d = V(math.cos(a*math.pi/3), math.sin(a*math.pi/3), 0); m.gema(o + d*.040*k, Z, .014*k, .005*k, F0 if i % 2 else E1, 'Pelo', n=4, arriba=d, jit=0)
    for i in range(FX['Trozo']):          # pedazos: hielo, roca y nieve
        chico(f'FxTrozo{i}'); k = .06 + .022*(i % 4)
        if i % 3 == 0: cristal(m, o - Y*k, V(.2, 1, .1), k*2.2, k*.62, 6, giro_=.3*i)
        elif i % 3 == 1: bola(m, o, (k, k*.8, k*.9), lambda u, kk, c, n: mz(K3, K0, lim_(.4 + .6*n[1])), 'Piedra', n=6, jit=.10, eje=uni(V(.3, 1, .2)))
        else: bola(m, o, (k, k*.8, k), nieve, n=7, jit=.05)
    for i in range(FX['Vapor']):
        chico(f'FxVapor{i}')
        for dx, dy, dz, r in ((0, 0, 0, .085), (.078, .024, .02, .060), (-.070, .036, -.01, .058), (.0, .076, .02, .054)): bola(m, o + V(dx, dy, dz), r, lambda u, k, c, n: mz(rgb('#e9d9e2'), BLANCO, lim_(.45 + .55*n[1])), n=8, jit=.02)
    for i in range(FX['Raya']): chico(f'FxRaya{i}'); m.loft([ovalo(o + Z*z, X, Y, r, r, n=5, p=2) for z, r in ((-.55, .001), (.18, .012), (.42, .016), (.50, .002))], BLANCO, 'Brillo', jit=0, jit_p=0)          # la raya de lo que va rápido
    for i in range(FX['Palma']): chico(f'FxPalma{i}'); huella(m, o, 1.15, ('FxSol', 'FxHielo')[i % 2] if i < 6 else 'FxSol'); huella(m, o + Z*.012, .80, 'Brillo')
    for i in range(FX['Onda']):          # la onda en el piso: anillo con dientes de nieve
        nm = f'FxOnda{i}'; m.pieza(nm, (0, 0, 0), RAIZ_P, escala=.002); aro(m, V(0, .030, 0), Y, 1.0, .026, BLANCO, 'FxHielo' if i < 2 else 'FxRojo', n=40, n2=5, arriba=Z)
        for k in range(30): a = TAU*k/30; d = V(math.sin(a), 0, math.cos(a)); m.mechon(d*1.0, uni(Y + d*.5), .150 + .07*(k % 3), .062, .040, N1, N0, arriba=d, perfil=((0, .8), (.4, 1), (1, .05)), jit=.03)
    # marcas de aviso: un aro rojo con la zarpa adentro, y una franja con flechas
    for im in range(3):
        m.pieza(f'FxMarca{im}', (0, 0, 0), RAIZ_P, escala=.002); aro(m, V(0, .012, 0), Y, 1.0, .022, BLANCO, 'FxRojo', n=40, n2=4, arriba=Z); aro(m, V(0, .010, 0), Y, .84, .010, BLANCO, 'FxRojo', n=36, n2=4, arriba=Z); huella(m, V(0, .004, 0), 2.6, 'FxRojo', eje=Y, arriba=Z)
        for k in range(4): a = TAU*k/4 + TAU/8; d = V(math.sin(a), 0, math.cos(a)); m.caja(d*1.0 + V(0, .014, 0), uni(cruz(Y, d)), d, Y, (.075, .10, .010), BLANCO, 'FxRojo', b=.2, jit=0, jit_p=0)
        m.pieza(f'FxMarcaL{im}', (0, 0, 0), RAIZ_P, escala=.002)
        for s in (1, -1): m.caja(V(s*.50, .012, 1.6), X, Y, Z, (.020, .008, 1.6), BLANCO, 'FxRojo', b=.2, jit=0, jit_p=0)
        for k in range(6):
            z = .22 + .52*k
            for s in (1, -1): d = uni(V(-s*1, 0, .72)); m.caja(V(s*.16, .012, z), d, Y, uni(cruz(d, Y)), (.21, .008, .042), BLANCO, 'FxRojo', b=.2, jit=0, jit_p=0)
    m.pieza('FxGrieta', (0, 0, 0), RAIZ_P, escala=.002)
    for k in range(9):          # grietas que corren desde el centro
        a = TAU*k/9 + .3*math.sin(k*3.1); L = .75 + .35*((k*7) % 5)/4; P = [V(0, 0, 0)]; q = a
        for j in range(1, 5): q += .55*(-1)**(j + k)*(.6 + .2*(j % 2)); P.append(P[-1] + V(math.sin(q), 0, math.cos(q))*L/4)
        for j in range(4):
            p, r = P[j], P[j + 1]; d = uni(r - p); S = cruz(Y, d); w0, w1 = .050*(1 - j/4), .050*(1 - (j + 1)/4) + .002; m.cara(np.array([p + S*w0 + Y*.008, r + S*w1 + Y*.008, r - S*w1 + Y*.008, p - S*w0 + Y*.008]), Y, BLANCO, 'Sombra')
    hoyo(m); gracias(m); fisicos(m); magicos(m)


def hoyo(m):
    """El hoyo con la silueta de la montaña: la que cayó siguió de largo."""
    m.pieza('FxHoyo', (0, 0, 0), RAIZ_P, escala=.002); S = [(-.42, -.24), (-.40, .02), (-.30, .10), (-.24, .30), (-.10, .62), (.0, .36), (.06, .28), (.12, .46), (.20, .30), (.30, .10), (.42, .04), (.40, -.22), (.10, -.30), (-.16, -.28)]
    plano(m, S, BLANCO, 'Sombra', .010); n = len(S)
    for i in range(n):
        a, b = S[i], S[(i + 1) % n]
        for t in (.25, .75): p = V(a[0]*(1 - t) + b[0]*t, .010, a[1]*(1 - t) + b[1]*t)*V(1.05, 1, 1.05); m.gema(p, uni(V(p[0], 1.2, p[2])), .052 + .018*((i*3) % 4)/3, .050, N0 if (i + int(t*4)) % 3 else T1, 'Pelo', n=6, h2=.02, jit=.06)

def gracias(m):
    o = O_; loza = lambda u, k, c, n: mz(A1, BLANCO, 1.0 if .5 < u < .75 else .0)*(.86 + .14*lim_(.5 + .5*n[1]))
    m.pieza('FxTaza', o, RAIZ_P, escala=.002); m.loft([ovalo(o + Y*y, X, Z, r, r, n=12, p=2) for y, r in ((-.036, .020), (-.030, .026), (-.012, .036), (.014, .042), (.036, .043))], loza, 'Seda', tapas=(True, False), jit=.02); m.loft([ovalo(o + Y*y, X, Z, r, r, n=12, p=2) for y, r in ((.036, .043), (.034, .038), (.0, .034))], C1, 'Seda', tapas=(False, False), hueco=True); m.loft([ovalo(o + Y*y, X, Z, r, r, n=12, p=2) for y, r in ((.020, .036), (.024, .001))], G1, 'Seda')
    for nm, a0 in (('FxTazaA', 0), ('FxTazaB', math.pi)):          # las dos mitades, con el borde quebrado
        m.pieza(nm, o, RAIZ_P, escala=.002); A = np.linspace(a0, a0 + math.pi, 9); G = [[o + V(math.sin(a)*r, y + (.006*(-1)**i if j in (0, 8) else 0), math.cos(a)*r) for j, a in enumerate(A)] for i, (y, r) in enumerate(((-.036, .018), (-.030, .026), (-.012, .036), (.014, .042), (.036, .043)))]
        malla(m, G, lambda i, j, c, n: BLANCO if i == 2 else A1, 'Seda', hacia=lambda c: c - o + Y*.02); malla(m, [[o + (p - o)*.86 for p in f] for f in G], C1, 'Seda', hacia=lambda c: o - c)
    m.pieza('FxPlato', o, RAIZ_P, escala=.002); m.loft([ovalo(o + Y*y, X, Z, r, r, n=14, p=2) for y, r in ((-.008, .034), (.002, .058), (.010, .074), (.012, .070), (.004, .050))], lambda u, k, c, n: A1 if .35 < u < .5 else BLANCO, 'Seda', jit=.02)
    m.pieza('FxMoco', o, RAIZ_P, escala=.002); bola(m, o + V(0, .06, .05), .085, lambda u, k, c, n: mz(E2, E0, lim_(.45 + .55*n[1])), 'Seda', n=12, jit=.01); m.gema(o + V(-.030, .100, .110), uni(V(-.4, .5, 1)), .018, .004, BLANCO, 'Brillo', n=6)          # el globo del ronquido

def fisicos(m):
    o = O_
    for i in range(3):          # el golpe de aire del aplauso: arcos que se abren hacia adelante
        nm = f'FxAire{i}'; m.pieza(nm, o, RAIZ_P, escala=.002); n = 28
        A = [o + V(math.sin(a)*.42, math.cos(a)*.42*.86, -.05*math.cos(a*3 + i)) for a in np.linspace(0, TAU, n + 1)]; m.tubo(A, [.017 + .011*(k % 2) for k in range(n + 1)], BLANCO, ('Brillo', 'FxHielo', 'FxSol')[i], n=5, tapas=(False, False), jit=0, jit_p=0)
        for k in range(12): a = TAU*k/12; d = V(math.sin(a), math.cos(a)*.86, 0); m.mechon(o + d*.46, uni(d + Z*.6), .14 + .05*(k % 2), .018, .014, BLANCO, BLANCO, arriba=Z, mat=('Brillo', 'FxHielo', 'FxSol')[i], perfil=((0, .8), (.3, 1), (1, 0)), jit=0, jit_p=0)
    # el pedazo de ring que da vuelta: tablones y tierra; el pivote es la bisagra (canto de atrás)
    m.pieza('FxLosa', (0, 0, 0), RAIZ_P, escala=.002); w, L, h = .62, 1.24, .20; az = __import__('random').Random(5); n = 7; borde = [(-w, 0), (-w*.96, L*.36), (-w*1.03, L*.70), (-w*.92, L), (-w*.30, L*1.03), (w*.34, L*.97), (w*.95, L*1.01), (w*1.03, L*.62), (w*.95, L*.30), (w, 0)]
    plano(m, borde, rgb('#c79a6c'), 'Piedra', .012); lo = [(x*.80, .10 + (z - .10)*.82) for x, z in borde]
    for i in range(len(borde)):
        j = (i + 1) % len(borde); q = np.array([V(borde[i][0], .012, borde[i][1]), V(borde[j][0], .012, borde[j][1]), V(lo[j][0], -h, lo[j][1]), V(lo[i][0], -h, lo[i][1])]); nn = uni(Modelo._normal(q)); c = q.mean(0) - V(0, 0, L/2); q, nn = (q, nn) if np.dot(nn, c*V(1, 0, 1)) > 0 else (q[::-1], -nn); mm = (q[0] + q[3])/2, (q[1] + q[2])/2
        m.cara(np.array([q[0], q[1], mm[1], mm[0]]), nn, T0, 'Piedra'); m.cara(np.array([mm[0], mm[1], q[2], q[3]]), nn, T1, 'Piedra')
    import mapbox_earcut as ec
    v = np.array(lo, float); T_ = ec.triangulate_float64(v, np.array([len(v)], np.uint32)).reshape(-1, 3)
    for t in T_: q = np.array([V(v[i][0], -h, v[i][1]) for i in t]); q = q if Modelo._normal(q)[1] < 0 else q[::-1]; m.cara(q, -Y, T2, 'Piedra')
    for k in range(9): m.gema(V(az.uniform(-.42, .42), -h, az.uniform(.2, 1.05)), -Y, az.uniform(.07, .13), .08, (K1, K2, T1)[k % 3], 'Piedra', n=6, jit=.08)          # piedras por debajo
    for k in range(5): m.tubo([V(-.35 + .17*k, -h, .3 + .16*(k % 3)), V(-.32 + .17*k, -h - .11, .34 + .16*(k % 3)), V(-.28 + .16*k, -h - .18, .30 + .16*(k % 3))], [.014, .010, .003], M1, n=5)          # raíces
    m.pieza('FxHueco', (0, 0, 0), RAIZ_P, escala=.002); plano(m, borde, BLANCO, 'Sombra', .008); [m.gema(V(x*1.03, .010, z), uni(V(x, 1.5, z - .6)), .055, .045, T1 if i % 2 else N0, 'Piedra', n=6, h2=.02) for i, (x, z) in enumerate(borde)]
    # la roca de hielo: un peñón con cristales, y congelado adentro, un pescado
    m.pieza('FxRoca', o, RAIZ_P, escala=.002); bola(m, o, (.38, .36, .37), lambda u, k, c, n: mz(E3, E0, lim_(.36 + .5*n[1] + .22*(k % 2))), 'Seda', n=9, jit=.07, eje=uni(V(.1, 1, .1)))
    for k in range(13): y = 1 - 2*(k + .5)/13; r = math.sqrt(1 - y*y); a = 2.4*k; d = V(math.sin(a)*r, y, math.cos(a)*r); cristal(m, o + d*.24, d, .20 + .05*(k % 3), .115 + .03*(k % 2), 6, giro_=.2*k)

def magicos(m):
    o = O_; az = __import__('random').Random(9)
    for i in range(FX['Pua']):          # púas de hielo que brotan
        nm = f'FxPua{i}'; m.pieza(nm, (0, 0, 0), RAIZ_P, escala=.002); cristal(m, V(0, -.06, 0), V(.08*math.sin(i), 1, .16), .62 + .10*(i % 3), .105, 6, giro_=.3*i)
        for k in range(3): a = TAU*k/3 + i; d = V(math.sin(a), 0, math.cos(a)); cristal(m, V(0, -.06, 0) + d*.08, uni(Y + d*.55), .34 + .05*k, .066, 6, giro_=.5*k)
        [m.gema(V(math.sin(TAU*k/6)*.15, .010, math.cos(TAU*k/6)*.15), Y, .055, .045, N0, 'Pelo', n=6, h2=.01) for k in range(6)]
    for i in range(3):          # bolas de nieve gigantes con lo que se fueron tragando
        nm = f'FxBola{i}'; r = .46; m.pieza(nm, o, RAIZ_P, escala=.002); bola(m, o, r, nieve, n=14, jit=.04, filas=(-.98, -.84, -.55, -.18, .18, .55, .84, .98))
        for k in range(16): y = 1 - 2*(k + .5)/16; q = math.sqrt(1 - y*y); a = 2.4*k + i; d = V(math.sin(a)*q, y, math.cos(a)*q); m.gema(o + d*r*.95, d, .10 + .03*(k % 3), .035, N0 if k % 3 else N1, 'Pelo', n=7, h2=.03, jit=.05)
        d = uni(V(.8, .5, .4)); 
        if i == 0: m.tubo([o + d*r*.8, o + d*r*1.35], [.026, .022], M1, n=6); [m.mechon(o + d*r*1.30, uni(d + V(math.sin(a), math.cos(a), .2)), .14, .030, .016, G2, G1, arriba=d) for a in (0, 2, 4)]          # una rama de pino
        elif i == 1: q = o + d*r*.98; S_, N_ = marco(d, Y); m.caja(q + d*.10, S_, d, N_, (.045, .26, .014), R1, 'Seda', b=.4); m.caja(q + d*.20, S_, d, N_, (.046, .03, .016), O1, 'Seda', b=.3)          # un esquí
        else: q = o + d*r*.95; bola(m, q + d*.06, (.075, .06, .10), M1, 'Seda', n=8); m.tubo([q + d*.05, q + d*.19], [.055, .060], M1, 'Seda', n=8); m.tubo([q + d*.18, q + d*.21], [.068, .068], C1, n=8)          # una bota
    for i in range(FX['Cristal']):          # la sal de la suerte: cubitos que brillan
        nm = f'FxCristal{i}'; m.pieza(nm, o, RAIZ_P, escala=.002); k = .85 + .25*(i % 3); R_ = giro(35, 20*i, 45); m.caja(o, R_ @ X, R_ @ Y, R_ @ Z, (.052*k,)*3, BLANCO, ('Brillo', 'FxSol', 'FxHielo')[i % 3], b=.25, jit=0, jit_p=0); m.loft([ovalo(o + Y*(.06 + z)*k, X, Z, q*k, q*k, n=5, p=2) for z, q in ((0, .034), (.16, .020), (.42, .001))], BLANCO, ('FxSol', 'FxSol', 'FxHielo')[i % 3], jit=0, jit_p=0)
    m.pieza('FxCanasto', o, RAIZ_P, escala=.002); m.loft([ovalo(o + Y*y, X, Z, r, r, n=14, p=2) for y, r in ((-.075, .070), (-.050, .092), (0, .110), (.048, .118), (.056, .110))], lambda u, k, c, n: (S1, S2)[(int(u*8) + k) % 2], 'Seda', jit=.05); [m.gema(o + V(math.sin(a)*.055, .062, math.cos(a)*.055), Y, .050, .036, N0, 'Pelo', n=6) for a in (0, 1.3, 2.6, 3.9, 5.2)]; m.gema(o + Y*.075, Y, .062, .044, N0, 'Pelo', n=7)
    for i, s in enumerate((1, -1)):          # las manazas de nieve: salen del piso, la palma mira hacia adentro
        nm = f'FxManoN{i}'; m.pieza(nm, (0, 0, 0), RAIZ_P, escala=.002); f = lambda x, y, z, s=s: V(-s*z, y + .34, s*x); zarpa(m, f, 1.18, nieve, 'Pelo', almo=E1, mat2='Metal', garra=E2); m.loft([ovalo(V(0, y, 0), X, Z, a, b, n=12, p=2.2) for y, a, b in ((-.30, .26, .30), (.0, .20, .26), (.16, .17, .25), (.30, .15, .23))], nieve, jit=.05)
        [m.gema(V(math.sin(TAU*k/9)*.27, .02, math.cos(TAU*k/9)*.31), uni(V(math.sin(TAU*k/9), 1, math.cos(TAU*k/9))), .10, .07, N0 if k % 2 else N1, 'Pelo', n=6) for k in range(9)]
    # la bola de nieve que se come y la ventisca que le sale de la boca (hilos de viento y copos: nada de bloques ni de rayos)
    m.pieza('FxBolon', o, RAIZ_P, escala=.002); raspado = lambda u, k, c, n: mz(E2, E0, lim_(.30 + .55*n[1] + .16*((k % 3) - 1))); bola(m, o, (.27, .255, .26), raspado, n=16, jit=.05)
    for k in range(16): a = 2.4*k; y = -.8 + 1.6*k/15; d = V(math.sqrt(1 - y*y)*math.sin(a), y, math.sqrt(1 - y*y)*math.cos(a)); bola(m, o + d*.215, .070 + .025*(k % 3), nieve if k % 3 == 0 else raspado, n=8, jit=.04)
    for k, a in enumerate((.6, 2.2, 3.9, 5.3)): d = uni(V(math.sin(a), .5 - .3*(k % 2), math.cos(a))); cristal(m, o + d*.24, d, .09, .022, col=hielo)
    for i in range(FX['Ventisca']):
        nm = f'FxVentisca{i}'; m.pieza(nm, o, RAIZ_P, escala=.002); q = i % 3
        for k in range(3 if q else 2):          # hilos de viento curvos, finos en las dos puntas
            a = TAU*k/3 + .7*i; P = [o + V(math.sin(a + 1.5*u)*(.03 + .10*u)*(1 + .5*q), math.cos(a + 1.5*u)*(.03 + .10*u)*(1 + .5*q), -.12 + .46*u) for u in np.linspace(0, 1, 7)]; m.tubo(P, [.002, .010, .015, .016, .013, .008, .001], BLANCO, ('Brillo', 'FxHielo', 'FxHielo')[q], n=5, jit=0, jit_p=0)
        for k in range((3, 2, 2)[q]): a = TAU*k/3 + i; bola(m, o + V(math.sin(a)*.055, math.cos(a)*.055, .02 + .10*k), .052 - .008*k, nieve, n=7, jit=.04)
        for k in range((1, 2, 2)[q]):          # copos de seis brazos
            a = 2.2*k + 1.3*i; r_ = (.055, .075, .10)[(k + i) % 3]; c = o + V(math.sin(a)*.13, math.cos(a)*.13, .10 + .14*k); R_ = giro(30*k + 20*i, 40*i, 25*k)
            for w in range(3): d = R_ @ V(math.cos(math.pi*w/3), math.sin(math.pi*w/3), 0); m.caja(c, d, uni(cruz(R_ @ Z, d)), R_ @ Z, (r_, .008, .006), BLANCO, 'Brillo', b=.2, jit=0, jit_p=0)
            for w in range(6):
                d = R_ @ V(math.cos(math.pi*w/3), math.sin(math.pi*w/3), 0); n_ = uni(cruz(R_ @ Z, d))
                for sg in (1, -1): v = uni(d + n_*sg*.9); m.caja(c + d*r_*.62 + v*r_*.16, v, uni(cruz(R_ @ Z, v)), R_ @ Z, (r_*.17, .007, .006), BLANCO, 'Brillo', b=.2, jit=0, jit_p=0)
    m.pieza('FxAbanico', o, RAIZ_P, escala=.002); c = o + Y*.46; m.tubo([o - Y*.18, o + Y*.20], [.030, .030], M1, n=8); [m.tubo([o + Y*(y - .012), o + Y*(y + .012)], [.036, .036], O1, 'Metal', n=8) for y in (-.17, .0, .15)]
    F_ = [(-.30, .06), (-.25, .20), (-.12, .29), (-.02, .24), (.02, .24), (.14, .31), (.26, .25), (.32, .08)]; m.loft([np.array([c + Y*y + X*w*x + Z*.026*z for x, z in ((-1, 0), (-.88, 1), (.88, 1), (1, 0), (.88, -1), (-.88, -1))]) for y, w in F_], lambda u, k, q, n: O1 if k in (0, 2, 3, 5, -1, -2) else (R1 if abs(q[1] - c[1]) < .16 else H2), 'Seda', jit=.02)
    for z in (1, -1): m.gema(c + Z*.028*z, Z*z, .125, .008, O1, 'Metal', n=16); huella(m, c + Z*.036*z, .62, 'Seda', R2, eje=Z*z)
    for s in (1, -1): m.mechon(o - Y*.18, uni(V(s*.3, -1, 0)), .20, .024, .016, R2, R0, arriba=Z, mat='Seda', perfil=((0, .4), (.3, 1), (1, .8)))
    for i in range(FX['Tornado']):          # tornado: cintas de nieve que suben en espiral, un piso más ancho que el otro
        nm = f'FxTornado{i}'; m.pieza(nm, (0, 0, 0), RAIZ_P, escala=.002); r0 = .22 + .13*i; y0 = .04 + .34*i
        for h in range(3):
            A = np.linspace(0, TAU*.62, 15) + TAU*h/3; G = [[V(math.sin(a)*(r0 + .10*u), y0 + .30*u + (.10 if j else 0)*math.sin(math.pi*min(1, u*1.02)), math.cos(a)*(r0 + .10*u)) for j in (0, 1)] for u, a in zip(np.linspace(0, 1, 15), A)]
            for sg in (1, -1): malla(m, [[p*V(1, 1, 1) for p in f] for f in G], N0 if h % 2 else E1, 'Brillo' if h == 0 else 'Pelo', hacia=lambda c, sg=sg: V(c[0], 0, c[2])*sg, jit=.02)
    for i in range(FX['Brazo']):          # brazos de aurora: nacen en el hombro y empujan con la palma hacia +z
        nm = f'FxBrazo{i}'; m.pieza(nm, (0, 0, 0), RAIZ_P, escala=.002); mt = ('FxAurora', 'FxHielo', 'FxVioleta')[i % 3]; m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=10, p=2.1) for z, r in ((-.06, .030), (.02, .085), (.22, .125), (.40, .105), (.58, .120), (.76, .095))], BLANCO, mt, jit=0, jit_p=0); zarpa(m, lambda x, y, z: V(x, y - .08, .80 + z), .74, BLANCO, mt, almo=BLANCO, mat2='Brillo')
        for z in (.30, .50, .68): aro(m, V(0, 0, z), Z, .128, .012, BLANCO, 'Brillo', n=14, n2=4)
    m.pieza('FxAureola', (0, 0, 0), RAIZ_P, escala=.002); aro(m, V(0, 0, 0), Z, .78, .024, BLANCO, 'FxAurora', n=44, n2=5); aro(m, V(0, 0, -.01), Z, .66, .012, BLANCO, 'FxHielo', n=40, n2=4)
    for k in range(16): a = TAU*k/16; d = V(math.sin(a), math.cos(a), 0); m.mechon(d*.82, d, .24 if k % 2 else .38, .050, .020, BLANCO, BLANCO, arriba=Z, mat=('FxAurora', 'FxVioleta')[k % 2], perfil=((0, .3), (.35, 1), (1, 0)), jit=0, jit_p=0); huella(m, d*.72, .16, 'Brillo', arriba=d) if k % 4 == 0 else None
    # la Osa Mayor
    for i in range(7): nm = f'FxAstro{i}'; m.pieza(nm, o, RAIZ_P, escala=.002); estrella5(m, o, .20, .055, .05, BLANCO, 'FxHielo', 4); estrella5(m, o, .11, .045, .07, BLANCO, 'Brillo', 8)
    for i in range(6): nm = f'FxLinea{i}'; m.pieza(nm, (0, 0, 0), RAIZ_P, escala=.002); m.tubo([V(0, 0, 0), OSA[i + 1] - OSA[i]], [.012, .012], BLANCO, 'FxHielo', n=5, jit=0, jit_p=0)
    m.pieza('FxZarpa', (0, 0, 0), RAIZ_P, escala=.002); f = lambda x, y, z: V(x, -z + .16, y - .20); zarpa(m, f, 1.75, BLANCO, 'FxHielo', almo=BLANCO, mat2='Brillo', garra=BLANCO)          # la zarpa de estrellas: palma hacia abajo
    for k in range(14): a = 2.4*k; r = .10 + .032*k; estrella5(m, V(math.sin(a)*r, .42 + .02*(k % 3), math.cos(a)*r), .05 + .02*(k % 3), .018, .02, BLANCO, 'Brillo', 4)
