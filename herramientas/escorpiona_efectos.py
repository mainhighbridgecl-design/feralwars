"""Efectos de la Escorpiona sobreprotectora. Todas son piezas Fx: nacen escondidas (escala 0.002) y cuelgan de la raíz.

Comunes    FxAviso FxEstrella FxPolvo FxZeta FxSudor FxBrillo FxCorazon FxNota FxMarca0-2 FxMarcaL0-2 FxOnda0-2 FxChispa FxTrozo FxVapor FxRaya FxGrieta FxGota FxCharco
Físicos    FxClacA/B (la pinza de luz que se cierra)  FxChancla  FxHuella0-11  FxBarre0-2  FxMonton FxHoyo FxSurco0-5
Mágicos    FxChorro  FxMovilG  FxLunaG  FxRayo0-7 FxLinea0-7  FxOvillo FxHilo0-5  FxAguja0-1 FxCruz0-4  FxDomo  FxDardo0-6  FxNum1-3 FxAguijonG
Gracias    FxChaleco  FxManta  FxFlor0-2  FxLibreta
"""
import math
import numpy as np
from prismas import *
try: from prismas import cruz          # la rápida; las prismas.py que no la traen usan la de numpy
except ImportError: from numpy import cross as cruz
from raton_ladron import bola, aro, disco, estrella
from escorpiona import *
from escorpiona import RAIZ_P
VELOS = {'FxDomo': .46, 'FxRayo': .72, 'FxCharco': .86, 'FxBarre': .80}
RAPIDOS = ('FxChancla', 'FxOvillo', 'FxDardo', 'FxGota', 'FxMonton', 'FxAguja', 'FxAguijonG', 'FxMovilG', 'FxHuella')          # efectos que de verdad corren: no son un cambio de lugar
FX = dict(Estrella=6, Polvo=14, Zeta=3, Sudor=3, Brillo=6, Corazon=5, Nota=6, Chispa=12, Trozo=12, Vapor=8, Raya=6, Onda=3, Marca=3, MarcaL=3, Gota=12, Charco=4, Huella=12, Barre=3, Surco=6, Rayo=8, Linea=8, Hilo=6, Aguja=2, Cruz=5, Dardo=7, Flor=3)
O_ = V(0, .5, 0)
S0, S1, S2, S3 = (rgb(c) for c in ('#b7bfd6', '#8790ad', '#5d6685', '#3a4160'))          # piedra de la fortaleza
D0, D1, D2 = (rgb(c) for c in ('#b98a5c', '#8a5f3b', '#543620'))                          # tierra
piedra = lambda u, k, c, n: mz(S2, S0, lim_(.45 + .55*n[1]))

def estrella5(m, o, r1, r2, h, col, mat, n=5):
    A = [V(math.cos(TAU*k/(2*n) + math.pi/2), math.sin(TAU*k/(2*n) + math.pi/2), 0)*(r1 if k % 2 == 0 else r2) for k in range(2*n)]
    for s in (1, -1):
        for k in range(2*n): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % (2*n)]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, col, mat)
def plano(m, P, col, mat, y=0.0, o=(0, 0, 0)):
    """Polígono acostado en el piso (lista de (x, z)), mirando hacia arriba."""
    import mapbox_earcut as ec
    v = np.array(P, float); T = ec.triangulate_float64(v, np.array([len(v)], np.uint32)).reshape(-1, 3)
    for t in T: q = np.array([V(v[i][0], y, v[i][1]) + np.asarray(o, float) for i in t]); n = Modelo._normal(q); q = q if n[1] > 0 else q[::-1]; m.cara(q, Y, col, mat)
def barra(m, a, b, g, mat, h=.008, col=BLANCO): d = uni(b - a); m.caja((a + b)/2, d, uni(cruz(Y, d)), Y, (float(np.linalg.norm(b - a))/2, g, h), col, mat, b=.2, jit=0, jit_p=0)
def aguijon(m, o, k, c1, c2, mat, mat2=None, n=12):
    """Un aguijón que pincha hacia abajo (-y): bulbo y punta curva. o: la punta."""
    q = lambda x, y, z: o + V(x, y, z)*k; m.loft([ovalo(q(0, y, z), X, Z, r*k, r*k, n=n, p=2.2) for y, r, z in ((1.30, .10, .0), (1.22, .24, 0), (1.02, .34, 0), (.80, .31, 0), (.62, .19, .01), (.54, .10, .02))], c1, mat, jit=.02); m.tubo([q(0, .58, .02), q(0, .36, .05), q(0, .16, .035), q(0, 0, 0)], [.10*k, .075*k, .045*k, .001], c2, mat2 or mat, n=8, arriba=Z, jit=.01)


def efectos(m, o=O_):
    chico = lambda n, p=o: m.pieza(n, p, RAIZ_P, escala=.002)
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.075, .026), (.165, .056), (.190, .046))], BLANCO, 'FxRojo', jit=0, jit_p=0); m.caja(o + V(0, -.140, 0), X, Y, Z, (.033, .032, .028), BLANCO, 'FxRojo', b=.5, jit=0, jit_p=0)
    for i in range(FX['Estrella']): chico(f'FxEstrella{i}'); estrella5(m, o, .190, .076, .048, BLANCO, 'FxSol'); estrella5(m, o, .106, .046, .066, BLANCO, 'Brillo')
    for i in range(FX['Polvo']):
        chico(f'FxPolvo{i}')
        for dx, dy, dz, r in ((0, 0, 0, .080), (.072, .020, .020, .058), (-.066, .028, -.020, .056), (.010, .070, .0, .052)): bola(m, o + V(dx, dy, dz), r, lambda u, k, c, n: mz(rgb('#b9a68f'), rgb('#f2e6d3'), lim_(.40 + .6*n[1])), n=8, jit=.03)
    for i in range(FX['Zeta']): chico(f'FxZeta{i}'); m.caja(o + V(0, .062, 0), X, Y, Z, (.060, .016, .014), BLANCO); m.caja(o - V(0, .062, 0), X, Y, Z, (.060, .016, .014), BLANCO); d = uni(V(.092, .108, 0)); m.caja(o, d, uni(cruz(Z, d)), Z, (.072, .016, .0138), BLANCO)
    for i in range(FX['Sudor']): chico(f'FxSudor{i}'); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=7, p=2) for y, r in ((-.030, .007), (-.021, .021), (0, .025), (.021, .015), (.045, .001))], [AZ1, AZ0], 'Seda', jit=.02)
    for i in range(FX['Brillo']):
        chico(f'FxBrillo{i}')
        for k in range(4): a = math.pi*k/4; d = V(math.cos(a), math.sin(a), 0); L = .150 if k % 2 == 0 else .068; [m.mechon(o, d*s, L, .014, .010, BLANCO, BLANCO, arriba=Z, mat='Brillo', perfil=((0, 1), (1, 0)), jit=0, jit_p=0) for s in (1, -1)]
    for i in range(FX['Corazon']): chico(f'FxCorazon{i}'); corazon(m, o, Z, .070, .034, BLANCO, 'FxRosa')
    for i in range(FX['Nota']):          # notas de la canción de cuna
        chico(f'FxNota{i}'); mt = ('FxRosa', 'FxLuna', 'FxSol')[i % 3]; m.gema(o + V(-.030, -.060, 0), Z, .036, .018, BLANCO, mt, n=9, aplana=.8, jit=0); m.tubo([o + V(.0, -.055, 0), o + V(.0, .075, 0)], [.008, .008], BLANCO, mt, n=5, jit=0)
        if i % 2: m.gema(o + V(.060, -.045, 0), Z, .036, .018, BLANCO, mt, n=9, aplana=.8, jit=0); m.tubo([o + V(.090, -.040, 0), o + V(.090, .090, 0)], [.008, .008], BLANCO, mt, n=5, jit=0); m.caja(o + V(.045, .082, 0), uni(V(1, .16, 0)), uni(V(-.16, 1, 0)), Z, (.052, .013, .010), BLANCO, mt, b=.2, jit=0)
        else: m.tubo([o + V(0, .075, 0), o + V(.030, .055, 0), o + V(.045, .025, 0), o + V(.038, .0, 0)], [.012, .012, .009, .002], BLANCO, mt, n=5, jit=0)
    for i in range(FX['Chispa']):
        chico(f'FxChispa{i}'); k = .7 + .3*(i % 3)
        for e in (Y, X*.55): m.loft([ovalo(o + e*v*k, *marco(uni(e)), r*k, r*k*.5, n=4, p=2) for v, r in ((-.120, .002), (0, .028), (.120, .002))], BLANCO, ('FxSol', 'Brillo', 'FxLuna')[i % 3], jit=0, jit_p=0)
    for i in range(FX['Trozo']): chico(f'FxTrozo{i}'); k = .058 + .022*(i % 4); bola(m, o, (k, k*.8, k*.9), piedra if i % 3 else (lambda u, kk, c, n: mz(D2, D0, lim_(.4 + .6*n[1]))), 'Pelo', n=6, jit=.10, eje=uni(V(.3, 1, .2)))
    for i in range(FX['Vapor']):
        chico(f'FxVapor{i}')
        for dx, dy, dz, r in ((0, 0, 0, .085), (.078, .024, .02, .060), (-.070, .036, -.01, .058), (.0, .076, .02, .054)): bola(m, o + V(dx, dy, dz), r, lambda u, k, c, n: mz(rgb('#e8cfd6'), BLANCO, lim_(.45 + .55*n[1])), n=8, jit=.02)
    for i in range(FX['Raya']): chico(f'FxRaya{i}'); m.loft([ovalo(o + Z*z, X, Y, r, r, n=5, p=2) for z, r in ((-.55, .001), (.18, .012), (.42, .016), (.50, .002))], BLANCO, 'Brillo' if i % 2 else 'FxVeneno', jit=0, jit_p=0)
    for i in range(FX['Onda']):          # la onda en el piso: anillo con lenguas de luz y piedritas
        nm = f'FxOnda{i}'; m.pieza(nm, (0, 0, 0), RAIZ_P, escala=.002); mt = ('FxSol', 'FxLuna', 'FxRojo')[i]; aro(m, V(0, .030, 0), Y, 1.0, .028, BLANCO, mt, n=44, n2=5, arriba=Z); aro(m, V(0, .020, 0), Y, .86, .012, BLANCO, mt, n=40, n2=4, arriba=Z)
        for k in range(30): a = TAU*k/30; d = V(math.sin(a), 0, math.cos(a)); m.mechon(d*1.0, uni(Y + d*.5), .130 + .06*(k % 3), .050, .034, S2, S0, arriba=d, perfil=((0, .8), (.4, 1), (1, .05)), jit=.05)
    # marcas de aviso: un aro rojo con el aguijón adentro, y una franja con flechas
    for im in range(3):
        m.pieza(f'FxMarca{im}', (0, 0, 0), RAIZ_P, escala=.002); aro(m, V(0, .012, 0), Y, 1.0, .022, BLANCO, 'FxRojo', n=40, n2=4, arriba=Z); aro(m, V(0, .010, 0), Y, .84, .010, BLANCO, 'FxRojo', n=36, n2=4, arriba=Z)
        plano(m, [(.17*math.sin(a), .22 + .17*math.cos(a)) for a in np.linspace(0, TAU, 17)[:-1]], BLANCO, 'FxRojo', .010); plano(m, [(-.075, .12), (-.050, -.10), (.012, -.32), (.075, -.44), (.066, -.24), (.075, .12)], BLANCO, 'FxRojo', .011)
        for k in range(4): a = TAU*k/4 + TAU/8; d = V(math.sin(a), 0, math.cos(a)); m.caja(d*1.0 + V(0, .014, 0), uni(cruz(Y, d)), d, Y, (.075, .10, .010), BLANCO, 'FxRojo', b=.2, jit=0, jit_p=0)
        m.pieza(f'FxMarcaL{im}', (0, 0, 0), RAIZ_P, escala=.002)
        for s in (1, -1): m.caja(V(s*.50, .012, 1.6), X, Y, Z, (.020, .008, 1.6), BLANCO, 'FxRojo', b=.2, jit=0, jit_p=0)
        for k in range(6):
            for s in (1, -1): d = uni(V(-s*1, 0, .72)); m.caja(V(s*.16, .012, .22 + .52*k), d, Y, uni(cruz(d, Y)), (.21, .008, .042), BLANCO, 'FxRojo', b=.2, jit=0, jit_p=0)
    m.pieza('FxGrieta', (0, 0, 0), RAIZ_P, escala=.002)
    for k in range(9):
        a = TAU*k/9 + .3*math.sin(k*3.1); L = .75 + .35*((k*7) % 5)/4; P = [V(0, 0, 0)]; q = a
        for j in range(1, 5): q += .55*(-1)**(j + k)*(.6 + .2*(j % 2)); P.append(P[-1] + V(math.sin(q), 0, math.cos(q))*L/4)
        for j in range(4): p, r = P[j], P[j + 1]; d = uni(r - p); S = cruz(Y, d); w0, w1 = .050*(1 - j/4), .050*(1 - (j + 1)/4) + .002; m.cara(np.array([p + S*w0 + Y*.008, r + S*w1 + Y*.008, r - S*w1 + Y*.008, p - S*w0 + Y*.008]), Y, BLANCO, 'Sombra')
    for i in range(FX['Gota']):          # goterón de veneno: cae con la punta para arriba
        chico(f'FxGota{i}'); k = .9 + .3*(i % 3); m.loft([ovalo(o + V(0, y, 0)*k, X, Z, r*k, r*k, n=9, p=2) for y, r in ((-.070, .012), (-.056, .046), (-.010, .064), (.040, .044), (.096, .016), (.140, .001))], BLANCO, 'FxVeneno', jit=0, jit_p=0); m.gema(o + V(-.022, .0, .056)*k, uni(V(-.3, .3, 1)), .013*k, .003, BLANCO, 'Brillo', n=6, h2=.004)
    for i in range(FX['Charco']):          # charco burbujeante
        nm = f'FxCharco{i}'; m.pieza(nm, (0, 0, 0), RAIZ_P, escala=.002); R = lambda a: .50*(1 + .13*math.sin(3*a + i) + .08*math.sin(5*a + 2*i)); plano(m, [(R(a)*math.sin(a), R(a)*math.cos(a)) for a in np.linspace(0, TAU, 29)[:-1]], BLANCO, 'FxVeneno', .012); m.tubo([V(R(a)*math.sin(a), .012, R(a)*math.cos(a)) for a in np.linspace(0, TAU, 29)], [.016]*29, V2, 'Seda', n=5, tapas=(False, False))
        for k in range(6): a = 2.4*k + i; r = .10 + .06*k; m.gema(V(r*math.sin(a), .012, r*math.cos(a)), Y, .034 + .014*(k % 3), .030, V0, 'Seda', n=8, h2=.004)
    fisicos(m); magicos(m); gracias(m)


def fisicos(m):
    o = O_
    # la gran pinza de luz: dos medialunas dentadas que se cierran (la bisagra, atrás)
    for nm, s in (('FxClacA', 1), ('FxClacB', -1)):
        m.pieza(nm, o, RAIZ_P, escala=.002); A = np.linspace(0, 1, 10); P = [o + V(s*(.03 + .34*math.sin(math.pi*u*.92)), 0, -.05 + .92*u) for u in A]; m.tubo(P, [.030, .050, .060, .064, .062, .056, .048, .036, .020, .001], BLANCO, 'FxSol', n=6, arriba=Y, aplana=.55, jit=0, jit_p=0)
        for u in (.36, .52, .68, .82): p = o + V(s*(.03 + .34*math.sin(math.pi*u*.92) - .035), 0, -.05 + .92*u); m.mechon(p, V(-s, 0, .15), .085, .034, .022, BLANCO, BLANCO, arriba=Y, mat='Brillo', perfil=((0, 1), (1, 0)), jit=0, jit_p=0)
    m.pieza('FxChancla', o, RAIZ_P, escala=.002); pantufla(m, o - Y*.05, Z, 0, 1.0)
    for i in range(FX['Huella']):          # huellita de pantufla que brilla en el piso
        nm = f'FxHuella{i}'; m.pieza(nm, (0, 0, 0), RAIZ_P, escala=.002); plano(m, [(.052*math.sin(a)*(1 + .15*math.cos(a)), .090*math.cos(a)) for a in np.linspace(0, TAU, 15)[:-1]], BLANCO, ('FxSol', 'FxRosa')[i % 2], .010)
    for i in range(FX['Barre']):          # el barrido de la cola: medialuna acostada
        nm = f'FxBarre{i}'; m.pieza(nm, (0, 0, 0), RAIZ_P, escala=.002); A = np.linspace(0, 2.0, 22); mt = ('FxSol', 'Brillo', 'FxVeneno')[i]; r1 = 1.0 - .07*i; w = lambda u: .16*math.sin(math.pi*u)**.8*(1 - .3*u)
        for a, b in zip(A[:-1], A[1:]): u, v = a/2.0, b/2.0; q = np.array([V(math.sin(a)*r1, 0, math.cos(a)*r1), V(math.sin(b)*r1, 0, math.cos(b)*r1), V(math.sin(b)*(r1 - w(v)), .02, math.cos(b)*(r1 - w(v))), V(math.sin(a)*(r1 - w(u)), .02, math.cos(a)*(r1 - w(u)))]); m.cara(q[::-1], Y, BLANCO, mt); m.cara(q, -Y, BLANCO, mt)
    # el montón de tierra que se mueve por debajo, el hoyo y el surco
    az = __import__('random').Random(4); m.pieza('FxMonton', (0, 0, 0), RAIZ_P, escala=.002); m.loft([ovalo(V(0, y, 0), X, Z, r, r*1.15, n=14, p=2) for y, r in ((-.02, .46), (.05, .40), (.13, .26), (.18, .12))], lambda u, k, c, n: mz(D2, D0, lim_(.4 + .6*n[1])), 'Pelo', jit=.08)
    for k in range(16): a = 2.4*k; r = .16 + .30*((k*7) % 10)/10; bola(m, V(r*math.sin(a), .15 - r*.24, r*math.cos(a)*1.15), .050 + .022*(k % 3), piedra if k % 2 else (lambda u, kk, c, n: mz(D2, D0, lim_(.4 + .6*n[1]))), 'Pelo', n=6, jit=.08, eje=uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))))
    m.pieza('FxHoyo', (0, 0, 0), RAIZ_P, escala=.002); R = lambda a: .52*(1 + .10*math.sin(4*a) + .06*math.sin(7*a)); C = [(R(a)*math.sin(a), R(a)*math.cos(a)) for a in np.linspace(0, TAU, 27)[:-1]]; plano(m, C, BLANCO, 'Sombra', .010); [m.gema(V(x*1.07, .012, z*1.07), uni(V(x, 1.0, z)), .070 + .02*(i % 3), .060, (D0, S1, D1)[i % 3], 'Pelo', n=6, h2=.02, jit=.08) for i, (x, z) in enumerate(C)]
    for i in range(FX['Surco']): m.pieza(f'FxSurco{i}', (0, 0, 0), RAIZ_P, escala=.002); [bola(m, V(s*(.10 + .06*(k % 2)), .015, -.20 + .13*k), (.075, .045, .070), lambda u, kk, c, n: mz(D2, D0, lim_(.4 + .6*n[1])), 'Pelo', n=6, jit=.10) for k in range(4) for s in (1, -1)]

def magicos(m):
    o = O_
    m.pieza('FxChorro', o, RAIZ_P, escala=.002); m.loft([ovalo(o + Y*y, X, Z, r, r, n=8, p=2) for y, r in ((0, .012), (.10, .030), (.55, .042), (.90, .060), (1.0, .020))], BLANCO, 'FxVeneno', jit=0, jit_p=0); [m.gema(o + V(.07*math.sin(2.4*k), .15 + .11*k, .07*math.cos(2.4*k)), Y, .020, .030, BLANCO, 'FxVeneno', n=6, jit=0) for k in range(7)]
    # el móvil gigante de luz
    m.pieza('FxMovilG', o, RAIZ_P, escala=.002); aro(m, o, Y, .62, .016, BLANCO, 'FxRosa', n=36, n2=5, arriba=Z); aro(m, o + Y*.03, Y, .34, .010, BLANCO, 'FxRosa', n=28, n2=5, arriba=Z); [barra(m, o + V(math.sin(a), .02, math.cos(a))*V(.60, 1, .60), o - V(math.sin(a), -.02, math.cos(a))*V(.60, 1, .60), .010, 'FxRosa') for a in (.4, .4 + math.pi/2)]; m.tubo([o, o + Y*.26], [.012, .003], BLANCO, 'FxRosa', n=5)
    for k in range(6):
        a = TAU*k/6 + .4; p = o + V(math.sin(a)*.60, 0, math.cos(a)*.60); h = .20 + .07*(k % 2); c = p - Y*h; m.tubo([p, c], [.004, .004], BLANCO, 'Brillo', n=3); mt = ('FxLuna', 'FxSol')[k % 2]
        if k % 2: estrella5(m, c - Y*.02, .100, .042, .030, BLANCO, mt)
        else: A = np.linspace(-2.05, 2.05, 11); q1 = [V(-math.cos(w)*.085 + .02, math.sin(w)*.085, 0) for w in A]; m.loft([np.array([c + p1 + Z*.014, c + p2 + Z*.011, c + p2 - Z*.011, c + p1 - Z*.014]) for p1, p2 in zip(q1, [q*V(.55, .86, 1) + V(.012, 0, 0) for q in q1])], BLANCO, mt, jit=0, jit_p=0)
    # la luna y sus ocho rayos
    m.pieza('FxLunaG', o, RAIZ_P, escala=.002); m.loft([ovalo(o + Z*z, X, Y, r, r, n=26, p=2) for z, r in ((-.05, .40), (-.02, .46), (.02, .46), (.05, .40))], BLANCO, 'FxLuna', jit=0, jit_p=0); m.loft([ovalo(o + Z*z, X, Y, r, r, n=26, p=2) for z, r in ((-.066, .32), (.066, .32))], BLANCO, 'Brillo', jit=0, jit_p=0)
    for x, y, r in ((-.12, .10, .075), (.10, -.06, .095), (.02, .17, .045), (-.10, -.15, .050), (.17, .13, .035)):
        for z in (1, -1): m.gema(o + V(x, y, .066*z), Z*z, r, .004, BLANCO, 'FxLuna', n=12, h2=.003, jit=0)
    for k in range(14): a = TAU*k/14; d = V(math.sin(a), math.cos(a), 0); m.mechon(o + d*.52, d, .16 + .10*(k % 2), .030, .016, BLANCO, BLANCO, arriba=Z, mat='FxLuna', perfil=((0, .2), (.3, 1), (1, 0)), jit=0, jit_p=0)
    for i in range(FX['Rayo']): nm = f'FxRayo{i}'; m.pieza(nm, (0, 0, 0), RAIZ_P, escala=.002); m.loft([np.array([V(-w, .010, z), V(w, .010, z), V(w*.5, h, z), V(-w*.5, h, z)]) for z, w, h in ((.55, .02, .02), (.75, .10, .10), (1.6, .15, .17), (2.4, .12, .12), (2.75, .01, .02))], BLANCO, 'FxLuna', jit=0, jit_p=0); m.loft([np.array([V(-w, .012, z), V(w, .012, z), V(w*.5, h, z), V(-w*.5, h, z)]) for z, w, h in ((.65, .01, .02), (.85, .045, .13), (1.7, .06, .21), (2.5, .02, .05))], BLANCO, 'Brillo', jit=0, jit_p=0)
    for i in range(FX['Linea']): nm = f'FxLinea{i}'; m.pieza(nm, (0, 0, 0), RAIZ_P, escala=.002); [m.caja(V(x, .011, 1.62), X, Y, Z, (.014, .007, 1.06), BLANCO, 'FxRojo', b=.2, jit=0, jit_p=0) for x in (-.13, .13)]; [m.caja(V(0, .011, .72 + .36*k), uni(V(1, 0, 0)), Y, Z, (.040, .007, .090), BLANCO, 'FxRojo', b=.3, jit=0, jit_p=0) for k in range(6)]          # por dónde va a pasar cada rayo
    # el ovillo gigante, con sus vueltas de lana
    m.pieza('FxOvillo', o, RAIZ_P, escala=.002); bola(m, o, .40, R2, 'Pelo', n=16, filas=(-.98, -.84, -.55, -.18, .18, .55, .84, .98)); az = __import__('random').Random(8)
    for k in range(13):
        e = uni(V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1))); S, N = marco(e, Y if abs(e[1]) < .9 else X); h = az.uniform(-.20, .20); r = math.sqrt(.41**2 - h*h); a0 = az.uniform(0, 6)
        for q in (-1, 0, 1): hh = h + .042*q; r = math.sqrt(max(.02, .412**2 - hh*hh)); m.tubo([o + e*hh + (S*math.cos(a) + N*math.sin(a))*r for a in np.linspace(a0, a0 + 4.6, 20)], [.006] + [.021]*18 + [.006], (R1, R0, R2)[(k + q) % 3], 'Pelo', n=6, jit=.04)
    m.tubo([o + V(.0, .405, .0), o + V(.08, .50, -.10), o + V(.20, .52, -.18), o + V(.26, .44, -.26)], [.018, .018, .017, .008], R0, 'Pelo', n=6)
    for i in range(FX['Hilo']): m.pieza(f'FxHilo{i}', (0, 0, 0), RAIZ_P, escala=.002); m.tubo([V(.07*math.sin(z*7 + i), .016, z) for z in np.linspace(-.25, .25, 11)], [.018]*11, R1, 'Pelo', n=6)          # la hebra que va quedando en el piso
    for i in range(FX['Aguja']): m.pieza(f'FxAguja{i}', o, RAIZ_P, escala=.002); mt = ('FxLuna', 'FxRosa')[i]; m.tubo([o, o + Y*.10, o + Y*1.25], [.001, .034, .040], BLANCO, mt, n=8, jit=0, jit_p=0); m.tubo([o + Y*.12, o + Y*1.25], [.016, .020], BLANCO, 'Brillo', n=5, jit=0); bola(m, o + Y*1.32, .095, BLANCO, mt, n=12, jit=0)
    for i in range(FX['Cruz']):          # la puntada en cruz, cosida al piso
        nm = f'FxCruz{i}'; m.pieza(nm, (0, 0, 0), RAIZ_P, escala=.002); q = .42
        for s in (1, -1): d = uni(V(s, 0, 1)); m.tubo([d*t*q*1.3 + Y*(.018 + .055*math.sin(math.pi*(t + 1)/2)*(1.0 if s > 0 else .6)) for t in np.linspace(-1, 1, 9)], [.010, .040, .052, .056, .056, .056, .052, .040, .010], BLANCO, ('FxRosa', 'FxLuna')[i % 2], n=7, aplana=.6, jit=0, jit_p=0); [m.gema(d*t*q*1.3 + Y*.010, Y, .050, .010, BLANCO, 'Sombra', n=8, h2=.002) for t in (-1, 1)]
    # la cúpula: una colcha de luz
    m.pieza('FxDomo', (0, 0, 0), RAIZ_P, escala=.002); F, C = 7, 20
    for i in range(F):
        for j in range(C):
            q = np.array([V(math.cos(b)*math.sin(a), math.sin(b), math.cos(b)*math.cos(a)) for a, b in ((TAU*j/C, math.pi/2*i/F), (TAU*(j + 1)/C, math.pi/2*i/F), (TAU*(j + 1)/C, math.pi/2*(i + 1)/F), (TAU*j/C, math.pi/2*(i + 1)/F))]); q = q if i < F - 1 else q[:3]; n = uni(q.mean(0)); c = q.mean(0); m.cara(c + (q - c)*.90, n, BLANCO, ('FxLuna', 'FxRosa', 'FxSol', 'Brillo')[(i*3 + j) % 4])
    for i in range(FX['Dardo']):          # la estrella que dispara cada colita, cada una de su color
        chico = f'FxDardo{i}'; m.pieza(chico, o, RAIZ_P, escala=.002); mt = ('FxLuna', 'FxRojo', 'FxSol', 'FxVeneno', 'FxLuna', 'FxRosa', 'FxSol')[i]; estrella5(m, o, .130, .055, .045, BLANCO, mt); estrella5(m, o, .070, .032, .056, BLANCO, 'Brillo'); m.loft([ovalo(o - Z*z, X, Y, r, r*.6, n=5, p=2) for z, r in ((.04, .040), (.20, .026), (.46, .001))], BLANCO, mt, jit=0, jit_p=0)
    for q in '123':          # «voy a contar hasta tres»
        m.pieza(f'FxNum{q}', o, RAIZ_P, escala=.002); cifra(m, q, o, X, Y, .62, .070, BLANCO, 'FxLuna', n=8, aplana=.7); cifra(m, q, o + Z*.030, X, Y, .62, .034, BLANCO, 'Brillo', n=6, aplana=.8); cifra(m, q, o - Z*.030, X, Y, .62, .034, BLANCO, 'Brillo', n=6, aplana=.8)
    # el aguijón gigante: es el de ella, con dos tramos de cola que vienen del cielo y los cantos encendidos de luna. La punta, en el origen
    m.pieza('FxAguijonG', (0, 0, 0), RAIZ_P, escala=.002); k, d, n_ = 4.0, -Y, X; g = V(.20, 1.56, 0); w4 = lambda z, w, u, b: ovalo(g + d*z*k, Z, n_, w*k, u*k, b*k, n=14, p=2.2)
    m.loft([w4(*q) for q in ((-.030, .034, .034, .034), (-.005, .062, .056, .060), (.045, .094, .082, .096), (.095, .098, .084, .104), (.140, .074, .066, .080), (.168, .040, .040, .044), (.180, .026, .028, .028))], lambda u, kk, c, n: mz(V2, V0, lim_(.35 + .5*n[1] + .4*(kk % 2))) if .30 < u < .80 else mz(Q3, Q1, lim_(.45 + .5*n[1])), 'Quitina', jit=.03)
    P = [g + d*z + n_*y for z, y in ((.68, .0), (.90, .055), (1.12, .060), (1.34, -.03), (1.50, -.155), (1.56, -.20))]; m.tubo(P, [.110, .100, .080, .054, .022, .001], [Q4, Q4, NEGRO], 'Quitina', n=9, arriba=n_, jit=.02); m.tubo([p + n_*r*1.0 for p, r in zip(P, (.110, .100, .080, .054, .022, .001))], [.010, .016, .017, .015, .009, .001], BLANCO, 'FxLuna', n=5, arriba=Z, jit=0)
    luz = []; e5, e4 = uni(V(.52, -.85, 0)), uni(V(.93, -.36, 0)); p5 = g - e5*.56; p4 = p5 - e4*.56; tallo(m, p5, e5, uni(V(.85, .52, 0)), .56, .235, 5, luz); tallo(m, p4, e4, uni(V(.36, .93, 0)), .56, .245, 4, luz)
    for z, r in ((.045, .40), (.118, .39)): aro(m, g + d*z*k, d, r, .022, BLANCO, 'FxLuna', n=28, n2=5, arriba=Z)
    for p, e, r, q in luz: aro(m, p, e, r*1.04, .020, BLANCO, 'FxLuna', n=24, n2=5, arriba=q)

def gracias(m):
    o = O_; m.pieza('FxChaleco', o, RAIZ_P, escala=.002)          # el chalequito de lana de Siete
    G = [[o + V(math.sin(a)*w, y, math.cos(a)*w*.92) for a in np.linspace(0, TAU, 17)] for y, w in ((-.034, .058), (-.022, .056), (-.010, .055), (.002, .054), (.014, .052), (.026, .044), (.034, .034))]; malla(m, G, lambda i, j, c, n: (T1, L0, R1)[i % 3], 'Pelo', hacia=lambda c: (c - o)*V(1, 0, 1), jit=.05)
    for s in (1, -1): m.tubo([o + V(s*.046, .014, .006), o + V(s*.066, .006, .018), o + V(s*.076, -.004, .032)], [.020, .019, .020], lambda u, k, c, n: (T1, R1)[int(u*4) % 2], 'Pelo', n=8, tapas=(False, False))
    for i in range(3): bola(m, o + V(0, -.024 + .020*i, .052), .0060, O1, n=6)
    # la manta de parches con que tapa al que ganó y con que la tapan a ella: cae en una cúpula blanda
    m.pieza('FxManta', (0, 0, 0), RAIZ_P, escala=.002); CO = [MO1, R1, L0, T1, AZ1, ROSA1, MO0, R0, L1, T2]; nx, nz = 11, 13; f = lambda i, j: (lambda x, z: V(x*.52, .30*math.sqrt(max(0, 1 - .80*max(abs(x), abs(z)*.95)**2.4)) + .012*math.sin(i*2.3 + j*1.3) + .004, z*.62))(-1 + 2*i/(nx - 1), -1 + 2*j/(nz - 1)); G = [[f(i, j) for j in range(nz)] for i in range(nx)]; malla(m, G, lambda i, j, q, n: CO[(i*3 + j*7 + i*j) % 10], 'Pelo', hacia=lambda q: V(q[0], .6, q[2]), jit=.05)
    for i in range(nx): m.tubo([q + Y*.003 for q in G[i]], [.0042]*nz, L0, 'Pelo', n=3, jit=0)
    for j in range(nz): m.tubo([G[i][j] + Y*.003 for i in range(nx)], [.0042]*nx, L0, 'Pelo', n=3, jit=0)
    for i in range(FX['Flor']):          # margaritas
        nm = f'FxFlor{i}'; m.pieza(nm, o, RAIZ_P, escala=.002); m.tubo([o - Y*.13, o], [.006, .006], V3, n=5); [m.gema(o + V(math.sin(a), .1, math.cos(a))*.034, uni(V(math.sin(a)*.3, 1, math.cos(a)*.3)), .024, .008, (L0, ROSA0, L0)[i], 'Seda', n=7, h2=.004) for a in np.linspace(0, TAU, 8)[:-1]]; bola(m, o + Y*.008, .020, O1, n=8)
