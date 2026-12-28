"""Efectos del Escorpión pistolero. Todas son piezas Fx: nacen escondidas (escala 0.002) y cuelgan de la raíz.

Comunes    FxAviso FxEstrella FxPolvo FxZeta FxSudor FxBrillo FxCorazon FxNota FxMarca0-2 (diana) FxMarcaL0-2 (franja) FxOnda0-2 FxChispa FxTrozo FxHumo FxGrieta
Balas      FxBala0-11 (bala de veneno con su estela)  FxFogon0-1  FxCasq0-5  FxImpacto0-3
Físicos    FxLazo FxSoga0-17   FxMoneda   FxDina FxBoom
Mágicos    FxReloj FxAguja FxRayoG   FxEspejo0-3   FxCactus0-6   FxRueda0-2   FxTolva0-1   FxAji FxLlama0-11   FxLinea0-9   FxPunto0-5 FxLado0-5 FxNum1-7 FxSeptimo
"""
import math
import numpy as np
from prismas import *
try: from prismas import cruz          # la rápida; las prismas.py que no la traen usan la de numpy
except ImportError: from numpy import cross as cruz
from raton_ladron import bola, aro, disco, estrella
from pistolero import *
from pistolero import RAIZ_P
VELOS = {'FxEspejo': .62, 'FxTolva': .84, 'FxAguja': .62, 'FxRayoG': .82, 'FxSeptimo': .80}
RAPIDOS = ('FxBala', 'FxCasq', 'FxMoneda', 'FxDina', 'FxRueda', 'FxTolva', 'FxLazo', 'FxSoga', 'FxLlama')          # efectos que de verdad corren: no son un cambio de lugar
FX = dict(Estrella=6, Polvo=14, Zeta=3, Sudor=3, Brillo=6, Corazon=5, Nota=6, Chispa=12, Trozo=12, Humo=10, Onda=3, Marca=3, MarcaL=3, Bala=12, Fogon=2, Casq=6, Impacto=4, Soga=18, Espejo=4, Cactus=7, Rueda=3, Tolva=2, Llama=12, Linea=10, Punto=6, Lado=6)
O_ = V(0, .5, 0)
SA0, SA1, SA2 = P_('#f0cf9a', '#cf9a5c', '#94602f')          # arena y arenisca
arena = lambda u, k, c, n: mz(SA2, SA0, lim_(.42 + .58*n[1]))

def estrella5(m, o, r1, r2, h, col, mat, n=5):
    A = [V(math.cos(TAU*k/(2*n) + math.pi/2), math.sin(TAU*k/(2*n) + math.pi/2), 0)*(r1 if k % 2 == 0 else r2) for k in range(2*n)]
    for s in (1, -1):
        for k in range(2*n): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % (2*n)]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, col, mat)
def plano(m, P, col, mat, y=0.0, c=None):
    """Polígono acostado en el piso (lista de (x, z) que se ve entera desde su centro), mirando hacia arriba."""
    v = np.array(P, float); c = v.mean(0) if c is None else np.asarray(c, float); n = len(v)
    for i in range(n): q = np.array([V(p[0], y, p[1]) for p in (c, v[i], v[(i + 1) % n])]); nn = Modelo._normal(q); q = q if nn[1] > 0 else q[::-1]; m.cara(q, Y, col, mat)
def barra(m, a, b, g, mat, h=.008, col=BLANCO): d = uni(b - a); m.caja((a + b)/2, d, uni(cruz(Y, d)), Y, (float(np.linalg.norm(b - a))/2, g, h), col, mat, b=.2, jit=0, jit_p=0)


def efectos(m, o=O_):
    chico = lambda n, p=o: m.pieza(n, p, RAIZ_P, escala=.002); piso = lambda n: m.pieza(n, (0, 0, 0), RAIZ_P, escala=.002)
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.075, .026), (.165, .056), (.190, .046))], BLANCO, 'FxRojo', jit=0, jit_p=0); m.caja(o + V(0, -.140, 0), X, Y, Z, (.033, .032, .028), BLANCO, 'FxRojo', b=.5, jit=0, jit_p=0)
    for i in range(FX['Estrella']): chico(f'FxEstrella{i}'); estrella5(m, o, .190, .076, .048, BLANCO, 'FxSol'); estrella5(m, o, .106, .046, .066, BLANCO, 'Brillo')
    for i in range(FX['Polvo']):
        chico(f'FxPolvo{i}')
        for dx, dy, dz, r in ((0, 0, 0, .080), (.072, .020, .020, .058), (-.066, .028, -.020, .056), (.010, .070, .0, .052)): bola(m, o + V(dx, dy, dz), r, lambda u, k, c, n: mz(rgb('#c99a62'), rgb('#fbe3b8'), lim_(.40 + .6*n[1])), n=8, jit=.03)
    for i in range(FX['Zeta']): chico(f'FxZeta{i}'); m.caja(o + V(0, .062, 0), X, Y, Z, (.060, .016, .014), BLANCO); m.caja(o - V(0, .062, 0), X, Y, Z, (.060, .016, .014), BLANCO); d = uni(V(.092, .108, 0)); m.caja(o, d, uni(cruz(Z, d)), Z, (.072, .016, .0138), BLANCO)
    for i in range(FX['Sudor']): chico(f'FxSudor{i}'); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=7, p=2) for y, r in ((-.030, .007), (-.021, .021), (0, .025), (.021, .015), (.045, .001))], [rgb('#4d8fe0'), rgb('#a9d4ff')], 'Seda', jit=.02)
    for i in range(FX['Brillo']):
        chico(f'FxBrillo{i}')
        for k in range(4): a = math.pi*k/4; d = V(math.cos(a), math.sin(a), 0); L = .150 if k % 2 == 0 else .068; [m.mechon(o, d*s, L, .014, .010, BLANCO, BLANCO, arriba=Z, mat='Brillo', perfil=((0, 1), (1, 0)), jit=0, jit_p=0) for s in (1, -1)]
    for i in range(FX['Corazon']): chico(f'FxCorazon{i}'); corazon(m, o, Z, .070, .034, BLANCO, 'FxRosa')
    for i in range(FX['Nota']):
        chico(f'FxNota{i}'); mt = ('FxRosa', 'FxLuna', 'FxSol')[i % 3]; m.gema(o + V(-.030, -.060, 0), Z, .036, .018, BLANCO, mt, n=9, aplana=.8, jit=0); m.tubo([o + V(.0, -.055, 0), o + V(.0, .075, 0)], [.008, .008], BLANCO, mt, n=5, jit=0)
        if i % 2: m.gema(o + V(.060, -.045, 0), Z, .036, .018, BLANCO, mt, n=9, aplana=.8, jit=0); m.tubo([o + V(.090, -.040, 0), o + V(.090, .090, 0)], [.008, .008], BLANCO, mt, n=5, jit=0); m.caja(o + V(.045, .082, 0), uni(V(1, .16, 0)), uni(V(-.16, 1, 0)), Z, (.052, .013, .010), BLANCO, mt, b=.2, jit=0)
        else: m.tubo([o + V(0, .075, 0), o + V(.030, .055, 0), o + V(.045, .025, 0), o + V(.038, .0, 0)], [.012, .012, .009, .002], BLANCO, mt, n=5, jit=0)
    for i in range(FX['Chispa']):
        chico(f'FxChispa{i}'); k = .7 + .3*(i % 3)
        for e in (Y, X*.55): m.loft([ovalo(o + e*v*k, *marco(uni(e)), r*k, r*k*.5, n=4, p=2) for v, r in ((-.120, .002), (0, .028), (.120, .002))], BLANCO, ('FxSol', 'Brillo', 'FxBrasa')[i % 3], jit=0, jit_p=0)
    for i in range(FX['Trozo']): chico(f'FxTrozo{i}'); k = .058 + .022*(i % 4); bola(m, o, (k, k*.8, k*.9), arena if i % 3 else (lambda u, kk, c, n: mz(rgb('#7a3f24'), rgb('#c97c46'), lim_(.4 + .6*n[1]))), 'Pelo', n=6, jit=.10, eje=uni(V(.3, 1, .2)))
    for i in range(FX['Humo']):          # humo de pólvora: bolitas gris perla
        chico(f'FxHumo{i}')
        for dx, dy, dz, r in ((0, 0, 0, .085), (.078, .024, .02, .060), (-.070, .036, -.01, .058), (.0, .076, .02, .054)): bola(m, o + V(dx, dy, dz), r, lambda u, k, c, n: mz(rgb('#a7a2b4'), rgb('#fbf7f2'), lim_(.45 + .55*n[1])), n=8, jit=.02)
    for i in range(FX['Onda']):
        nm = f'FxOnda{i}'; piso(nm); mt = ('FxSol', 'FxVeneno', 'FxBrasa')[i]; aro(m, V(0, .030, 0), Y, 1.0, .028, BLANCO, mt, n=44, n2=5, arriba=Z); aro(m, V(0, .020, 0), Y, .86, .012, BLANCO, mt, n=40, n2=4, arriba=Z)
        for k in range(30): a = TAU*k/30; d = V(math.sin(a), 0, math.cos(a)); m.mechon(d*1.0, uni(Y + d*.5), .130 + .06*(k % 3), .050, .034, SA2, SA0, arriba=d, perfil=((0, .8), (.4, 1), (1, .05)), jit=.05)
    # marcas de aviso: una diana y una franja con flechas
    for im in range(FX['Marca']):
        piso(f'FxMarca{im}'); aro(m, V(0, .012, 0), Y, 1.0, .022, BLANCO, 'FxRojo', n=40, n2=4, arriba=Z); aro(m, V(0, .010, 0), Y, .56, .013, BLANCO, 'FxRojo', n=32, n2=4, arriba=Z); plano(m, [(.13*math.sin(a), .13*math.cos(a)) for a in np.linspace(0, TAU, 17)[:-1]], BLANCO, 'FxRojo', .011)
        for k in range(4): a = TAU*k/4; d = V(math.sin(a), 0, math.cos(a)); m.caja(d*.86 + V(0, .014, 0), uni(cruz(Y, d)), d, Y, (.030, .27, .010), BLANCO, 'FxRojo', b=.2, jit=0, jit_p=0)
    for im in range(FX['MarcaL']):
        piso(f'FxMarcaL{im}')
        for s in (1, -1): m.caja(V(s*.50, .012, 1.6), X, Y, Z, (.020, .008, 1.6), BLANCO, 'FxRojo', b=.2, jit=0, jit_p=0)
        for k in range(6):
            for s in (1, -1): d = uni(V(-s*1, 0, .72)); m.caja(V(s*.16, .012, .22 + .52*k), d, Y, uni(cruz(d, Y)), (.21, .008, .042), BLANCO, 'FxRojo', b=.2, jit=0, jit_p=0)
    piso('FxGrieta')
    for k in range(9):
        a = TAU*k/9 + .3*math.sin(k*3.1); L = .75 + .35*((k*7) % 5)/4; P = [V(0, 0, 0)]; q = a
        for j in range(1, 5): q += .55*(-1)**(j + k)*(.6 + .2*(j % 2)); P.append(P[-1] + V(math.sin(q), 0, math.cos(q))*L/4)
        for j in range(4): p, r = P[j], P[j + 1]; d = uni(r - p); S = cruz(Y, d); w0, w1 = .050*(1 - j/4), .050*(1 - (j + 1)/4) + .002; m.cara(np.array([p + S*w0 + Y*.008, r + S*w1 + Y*.008, r - S*w1 + Y*.008, p - S*w0 + Y*.008]), Y, BLANCO, 'Sombra')
    balas(m); fisicos(m); magicos(m)


def balas(m):
    o = O_; chico = lambda n, p=o: m.pieza(n, p, RAIZ_P, escala=.002)
    for i in range(FX['Bala']):          # viaja hacia +z: punta clara y cola de veneno
        chico(f'FxBala{i}'); m.loft([ovalo(o + Z*z, X, Y, r, r, n=8, p=2) for z, r in ((-.05, .030), (0, .040), (.05, .036), (.095, .014), (.105, .001))], BLANCO, 'Brillo', jit=0, jit_p=0); m.loft([ovalo(o + Z*z, X, Y, r, r, n=8, p=2) for z, r in ((-.62, .001), (-.34, .020), (-.10, .044), (-.04, .052), (.02, .044))], BLANCO, 'FxVeneno', jit=0, jit_p=0)
        for k in range(3): a = 2.1*k; m.mechon(o + V(math.sin(a)*.04, math.cos(a)*.04, -.10 - .10*k), V(math.sin(a)*.25, math.cos(a)*.25, -1), .16, .014, .010, BLANCO, BLANCO, arriba=X, mat='FxVeneno', perfil=((0, .2), (.3, 1), (1, 0)), jit=0, jit_p=0)
    for i in range(FX['Fogon']):          # el fogonazo: seis lenguas y una estrella
        chico(f'FxFogon{i}'); m.loft([ovalo(o + Z*z, X, Y, r, r, n=9, p=2) for z, r in ((-.02, .030), (.06, .075), (.20, .058), (.42, .001))], BLANCO, 'Brillo', jit=0, jit_p=0); m.loft([ovalo(o + Z*z, X, Y, r, r, n=9, p=2) for z, r in ((-.02, .045), (.07, .105), (.22, .080), (.56, .001))], BLANCO, 'FxSol', jit=0, jit_p=0, tapas=(False, False), hueco=True)
        for k in range(7): a = TAU*k/7; m.mechon(o + Z*.03, uni(V(math.sin(a), math.cos(a), .55)), .30 - .07*(k % 2), .044, .030, BLANCO, BLANCO, arriba=Z, mat=('FxSol', 'FxBrasa')[k % 2], perfil=((0, .5), (.35, 1), (1, 0)), jit=0, jit_p=0)
    for i in range(FX['Casq']): chico(f'FxCasq{i}'); m.loft([ovalo(o + Z*z, X, Y, r, r, n=8, p=2) for z, r in ((-.040, .021), (-.032, .021), (-.030, .016), (.040, .016))], O1, 'Metal', tapas=(True, False)); m.gema(o + Z*.036, Z, .012, .001, NEGRO, 'Seda', n=8)
    for i in range(FX['Impacto']):          # donde pega: estrella de veneno hacia todos lados
        chico(f'FxImpacto{i}'); az = __import__('random').Random(i + 3); bola(m, o, .075, BLANCO, 'Brillo', n=8, jit=0, jit_p=0)
        for k in range(13): d = uni(V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1))); m.mechon(o + d*.04, d, .20 + .10*(k % 3), .034, .026, BLANCO, BLANCO, arriba=X if abs(d[1]) > .8 else Y, mat=('FxVeneno', 'FxVeneno', 'FxSol')[k % 3], perfil=((0, .5), (.25, 1), (1, 0)), jit=0, jit_p=0)


def fisicos(m):
    o = O_; piso = lambda n, p=(0, 0, 0): m.pieza(n, p, RAIZ_P, escala=.002)
    # el lazo: un aro de cuerda de radio 1 (se escala) y los tramos de soga, que se ponen sobre una curva
    piso('FxLazo'); r0 = [V(math.sin(a), 0, math.cos(a)) for a in np.linspace(0, TAU, 41)]; m.tubo(r0, [.030]*41, lambda u, k, c, n: (MO0, MO1, MO2)[(int(u*80) + k) % 3], 'Seda', n=6, tapas=(False, False), jit=.03); bola(m, V(0, 0, -1), (.055, .050, .070), MO2, 'Seda', n=8)
    for i in range(FX['Soga']): piso(f'FxSoga{i}'); m.tubo([V(0, 0, z) for z in np.linspace(-.092, .092, 7)], [.0165]*7, lambda u, k, c, n: (MO0, MO1, MO2)[(int(u*6) + k) % 3], 'Seda', n=6, jit=.03)
    m.pieza('FxMoneda', o, RAIZ_P, escala=.002); m.gema(o, Z, .105, .014, O1, 'Metal', n=20, h2=.014); [aro(m, o + Z*s*.006, Z, .098, .012, O0, 'Metal', n=22, n2=5) for s in (1, -1)]
    for s in (1, -1): corazon(m, o + Z*s*.012, Z*s, .046, .012, O2, 'Metal')
    m.pieza('FxDina', o, RAIZ_P, escala=.002); dinamita(m, o - Y*.14, Y, .24, .042); cifra(m, 'X', o + Z*.045 - Y*.02, X, Y, .070, .008, W0); p = o + V(.040, .150, 0); m.gema(p, Y, .030, .060, BLANCO, 'FxSol', n=7, h2=.02, jit=0); [m.mechon(p, uni(V(math.sin(a), .8, math.cos(a))), .085, .012, .010, BLANCO, BLANCO, mat='FxBrasa', arriba=X, perfil=((0, 1), (1, 0)), jit=0, jit_p=0) for a in np.linspace(0, TAU, 6)[:-1]]
    # la explosión: bola de fuego hecha de bolitas, con lenguas hacia arriba
    m.pieza('FxBoom', (0, 0, 0), RAIZ_P, escala=.002); az = __import__('random').Random(6)
    for k in range(20): a = 2.4*k; h = .10 + .72*k/20; r = .46*math.sqrt(max(.04, 1 - (h - .35)**2*2.4)); c = V(r*math.sin(a), h, r*math.cos(a)); bola(m, c, .17 + .05*(k % 3), BLANCO, ('FxBrasa', 'FxSol', 'FxBrasa', 'FxRojo')[k % 4], n=7, jit=0, jit_p=0)
    for k in range(16): a = TAU*k/16; m.mechon(V(math.sin(a)*.38, .22, math.cos(a)*.38), uni(V(math.sin(a), .35 + .5*(k % 3), math.cos(a))), .62 + .16*(k % 2), .11, .08, BLANCO, BLANCO, arriba=Y, mat=('FxSol', 'FxBrasa')[k % 2], perfil=((0, .6), (.3, 1), (1, 0)), jit=0, jit_p=0)
    bola(m, V(0, .42, 0), .34, BLANCO, 'Brillo', n=10, jit=0, jit_p=0)


def figura(m, o, mt):
    """Su silueta de calor para los espejismos: sombrero, poncho, cola, patas y revólver, en pocas caras."""
    q = lambda x, y, z: o + V(x, y, z); L = lambda secs, mat=mt, **k: m.loft([ovalo(q(x, y, z), X, Z, w, d, d, n=12, p=2.1) for x, y, z, w, d in secs], BLANCO, mat, jit=0, jit_p=0, **k)
    L([(0, .55, .10, .43, .22), (0, .72, .10, .41, .21), (0, .88, .10, .27, .17), (0, .95, .10, .12, .11)]); L([(0, .93, .12, .13, .13), (0, 1.04, .14, .24, .23), (0, 1.20, .14, .25, .23), (0, 1.32, .12, .20, .18)]); L([(0, 1.300, .10, .20, .20), (0, 1.310, .10, .47, .44), (0, 1.330, .10, .47, .44), (0, 1.340, .10, .24, .23), (0, 1.52, .10, .20, .19), (0, 1.55, .10, .14, .13)])
    L([(0, .46, -.02, .20, .30), (0, .56, -.04, .21, .34), (0, .60, -.04, .12, .24)])
    P = [q(0, .55, -.50), q(0, .72, -.74), q(0, 1.05, -.92), q(0, 1.42, -.90), q(0, 1.74, -.72), q(0, 1.90, -.46), q(0, 1.84, -.24)]; m.tubo(P, [.10, .095, .09, .085, .08, .10, .03], BLANCO, mt, n=8, jit=0, jit_p=0)
    for i in range(4):
        for s in (1, -1): K_ = lado(CADP[i], s) + V(s*.20, .20, (PIEP[i][2] - CADP[i][2])*.42); m.tubo([o + lado(CADP[i], s), o + K_, o + lado(PIEP[i], s)], [.045, .042, .028], BLANCO, mt, n=6, jit=0, jit_p=0); m.gema(o + lado(PIEP[i], s) + Y*.04, uni(lado(V(PIEP[i][0], 0, PIEP[i][2]), s)), .05, .10, BLANCO, mt, n=6, jit=0)
    m.tubo([q(.24, .84, .08), q(.40, .74, .20), q(.32, .92, .56)], [.07, .06, .07], BLANCO, mt, n=7, jit=0, jit_p=0); m.tubo([q(-.24, .84, .08), q(-.42, .66, .10), q(-.36, .66, .42)], [.07, .06, .09], BLANCO, mt, n=7, jit=0, jit_p=0); m.tubo([q(.32, 1.02, .56), q(.32, 1.02, 1.08)], [.050, .036], BLANCO, 'Brillo', n=8, jit=0, jit_p=0); m.tubo([q(.32, 1.0, .58), q(.32, .84, .52)], [.034, .030], BLANCO, 'Brillo', n=6, jit=0)
    for s in (1, -1): m.gema(q(s*.09, 1.17, .37), Z, .050, .012, BLANCO, 'FxRojo', n=9, aplana=.42, jit=0)

def magicos(m):
    o = O_; piso = lambda n, p=(0, 0, 0): m.pieza(n, p, RAIZ_P, escala=.002)
    # el duelo: un reloj de sol en la arena, la sombra de la cola como manecilla y el tiro de las doce
    piso('FxReloj'); aro(m, V(0, .014, 0), Y, 1.0, .024, BLANCO, 'FxSol', n=48, n2=4, arriba=Z); aro(m, V(0, .012, 0), Y, .90, .009, BLANCO, 'FxSol', n=44, n2=4, arriba=Z); aro(m, V(0, .012, 0), Y, .26, .012, BLANCO, 'FxSol', n=28, n2=4, arriba=Z)
    for k in range(12): a = TAU*k/12; d = V(math.sin(a), 0, math.cos(a)); m.caja(d*(.80 if k % 3 else .76) + Y*.014, uni(cruz(Y, d)), d, Y, ((.016, .060, .008) if k % 3 else (.034, .105, .010)), BLANCO, 'FxRojo' if k == 0 else 'FxSol', b=.2, jit=0, jit_p=0)
    for k in range(24): a = TAU*(k + .5)/24; d = V(math.sin(a), 0, math.cos(a)); m.mechon(d*1.04 + Y*.012, d, .10 + .06*(k % 2), .030, .010, BLANCO, BLANCO, arriba=Y, mat='FxSol', perfil=((0, .8), (1, 0)), jit=0, jit_p=0)
    piso('FxAguja'); plano(m, [(-.020, .10), (-.052, .55), (-.030, .74), (-.075, .72), (0, 1.0), (.075, .72), (.030, .74), (.052, .55), (.020, .10)], BLANCO, 'Sombra', .018, c=(0, .60))
    piso('FxRayoG'); w = lambda z: math.sin(math.pi*lim_((z + .1)/3.5))**.35; c_ = V(0, .62, 0)          # un alma blanca con aletas de luz alrededor: así se le ve el centro desde cualquier lado
    m.loft([ovalo(c_ + Z*z, X, Y, max(.003, w(z)*.15), max(.003, w(z)*.15), n=12, p=2) for z in (-.08, .06, .30, .80, 1.6, 2.5, 3.1, 3.38)], BLANCO, 'Brillo', jit=0, jit_p=0)
    for k in range(9): a = TAU*k/9; d = V(math.sin(a), math.cos(a), 0); q = .050 + .022*(k % 3); m.mechon(c_ + d*(.17 + .05*(k % 2)) + Z*(-.10 + .10*(k % 2)), uni(Z + d*.035), 2.7 + .30*(k % 3), q, .034, BLANCO, BLANCO, arriba=d, mat=('FxSol', 'FxSol', 'FxBrasa')[k % 3], perfil=((0, .15), (.10, 1), (.7, .85), (1, 0)), jit=0, jit_p=0)
    for z in (.55, 1.35, 2.15): aro(m, c_ + Z*z, Z, .36 - .03*z, .018, BLANCO, 'FxVeneno', n=22, n2=4, arriba=Y)
    for i in range(FX['Espejo']): piso(f'FxEspejo{i}'); figura(m, V(0, 0, 0), ('FxLuna', 'FxSol', 'FxLuna', 'FxSol')[i])          # celeste y oro: del color de la arena no se veían
    # cactus con las manos arriba
    for i in range(FX['Cactus']):
        piso(f'FxCactus{i}'); k = .88 + .08*(i % 4); col = lambda u, kk, c, n: mz(E2, E0, lim_(.35 + .45*n[1] + .30*(kk % 2))); n_ = 14; acan = lambda c, r, ex=X, ey=Z: np.array([c + (ex*math.cos(a) + ey*math.sin(a))*r*(1.0 if j % 2 else .84) for j, a in enumerate(TAU*(j + .5)/n_ for j in range(n_))])
        m.loft([acan(V(0, y, 0)*k, r*k) for y, r in ((-.05, .13), (.10, .150), (.55, .160), (.85, .150), (1.00, .105), (1.05, .030))], col, 'Pelo', jit=.03)
        for s in (1, -1):
            h = .46 + .08*((i + (s > 0)) % 2); P = [V(s*.10, h, 0), V(s*.24, h - .01, 0), V(s*.315, h + .05, 0), V(s*.325, h + .22, 0), V(s*.320, h + .38, 0), V(s*.320, h + .44, 0)]; m.tubo([p*k for p in P], [.075*k, .080*k, .084*k, .080*k, .062*k, .018*k], col, 'Pelo', n=10, arriba=Z, jit=.04)
        for j in range(26): a = 2.4*j; h = .12 + .85*j/26; d = V(math.sin(a), .12, math.cos(a)); m.mechon(V(d[0]*.145, h, d[2]*.145)*k, uni(d), .062, .0065, .0055, W0, W0, arriba=Y, perfil=((0, 1), (1, 0)))
        for s in (1, -1): m.gema(V(s*.052, .80, .148)*k, uni(V(s*.2, .05, 1)), .034*k, .008, BLANCO, 'Pelo', n=9, h2=.004); m.gema(V(s*.050, .795, .158)*k, uni(V(s*.2, .05, 1)), .016*k, .005, NEGRO, 'Seda', n=7, h2=.003)
        m.gema(V(0, .685, .160)*k, Z, .030*k, .006, BOCA2, 'Pelo', n=9, h2=.003, aplana=1.25)
        if i % 3 == 0: m.gema(V(.04, 1.05, .02)*k, uni(V(.2, 1, .1)), .075*k, .045, ROSA1, 'Seda', n=8, h2=.02); m.gema(V(.045, 1.075, .025)*k, uni(V(.2, 1, .1)), .034*k, .03, MO0, 'Seda', n=7, h2=.01)
    # ruedas de espuela hechas de sol: ruedan paradas, el eje es x
    for i in range(FX['Rueda']):
        piso(f'FxRueda{i}', o); aro(m, o, X, .30, .034, BLANCO, 'FxSol', n=28, n2=6); aro(m, o, X, .13, .026, BLANCO, 'Brillo', n=18, n2=5)
        for k in range(10): a = TAU*k/10; d = V(0, math.cos(a), math.sin(a)); m.mechon(o + d*.28, d, .24, .072, .038, BLANCO, BLANCO, arriba=X, mat='FxSol', perfil=((0, 1), (.4, .75), (1, 0)), jit=0, jit_p=0); m.mechon(o + d*.10, d, .20, .024, .020, BLANCO, BLANCO, arriba=X, mat='Brillo', perfil=((0, 1), (1, .8)), jit=0, jit_p=0); m.mechon(o + d*.30 + X*.001, d, .15, .032, .046, BLANCO, BLANCO, arriba=X, mat='Brillo', perfil=((0, 1), (1, 0)), jit=0, jit_p=0)
    # remolino de arena: cintas en espiral, más anchas arriba, con ramitas y piedras adentro
    for i in range(FX['Tolva']):
        piso(f'FxTolva{i}'); r = lambda h: .07 + .34*h**1.35 + .02*math.sin(h*21)
        for b in range(9):          # muchas hebras finas que nacen y mueren a distinta altura: anchas parecían virutas de madera
            u0, u1 = (0, .62, .30, 0, .45, .15, .55, .05, .35)[b], (.75, 1.0, 1.0, .55, .98, .85, 1.0, .95, .90)[b]; k_ = (1.0, 1.06, .93)[b % 3]
            P = [(lambda a, h: (V(math.sin(a)*r(h)*k_, h*1.45, math.cos(a)*r(h)*k_), h, u))(TAU*b/9 + 8.5*h_, h_) for u in np.linspace(0, 1, 26) for h_ in [u0 + (u1 - u0)*u]]
            for (p, h, u), (q, h2, v) in zip(P[:-1], P[1:]):
                w0, w1 = ((.016 + .058*x)*math.sin(math.pi*min(1, max(.02, y)))**.6 for x, y in ((h, u), (h2, v))); Q = np.array([p, q, q + V(0, w1, 0), p + V(0, w0, 0)]); n = uni(V(p[0], .1, p[2])); c = (mz(L2, SA1, .25), rgb('#fff1d6'), mz(SA1, L1, .5))[b % 3]; m.cara(Q if np.dot(Modelo._normal(Q), n) > 0 else Q[::-1], n, c, 'Pelo'); m.cara(Q[::-1] if np.dot(Modelo._normal(Q), n) > 0 else Q, -n, c*.80, 'Pelo')
        for k in range(26): h = .04 + .92*((k*.618) % 1); a = 2.4*k; bola(m, V(math.sin(a)*r(h)*.86, h*1.45, math.cos(a)*r(h)*.86), .030 + .050*h*(.6 + .4*(k % 2)), (mz(L2, SA1, .35), mz(SA1, L1, .4), rgb('#fff1d6'))[k % 3], 'Pelo', n=6, jit=.05)          # y el polvo que lleva adentro
        for k in range(11): h = .12 + .08*k; a = 2.4*k; p = V(math.sin(a)*r(h)*1.12, h*1.45, math.cos(a)*r(h)*1.12); bola(m, p, .026 + .010*(k % 3), arena, 'Pelo', n=5, jit=.1) if k % 3 else m.mechon(p, V(math.cos(a), .2, -math.sin(a)), .17, .012, .010, K1, K0, perfil=((0, 1), (1, .2)))
    # el ají y las lenguas de fuego del aliento
    m.pieza('FxAji', o, RAIZ_P, escala=.002); m.tubo([o + V(0, .07, 0), o + V(.004, .02, 0), o + V(.012, -.05, 0), o + V(.040, -.11, 0), o + V(.085, -.14, 0)], [.028, .037, .031, .018, .002], [R1, R0], 'Quitina', n=8, arriba=Z, jit=.02); m.gema(o + V(0, .075, 0), Y, .032, .014, E1, 'Seda', n=7); m.tubo([o + V(0, .08, 0), o + V(-.006, .115, 0), o + V(-.022, .135, 0)], [.010, .008, .007], E1, 'Seda', n=5)
    for i in range(FX['Llama']):          # hacia +z: tres capas, clara adentro
        m.pieza(f'FxLlama{i}', o, RAIZ_P, escala=.002); f = .3*(i % 3)
        P = lambda z, q=0.0: o + V(.055*math.sin(7*z + f + q)*z, .07*z*z + .035*math.sin(6*z + i + q), z*.95)          # lengua angosta: clara abajo, viva al medio y oscura en la punta
        for a, b, mt, R_ in ((0, .40, 'FxSol', (.018, .052, .070, .072)), (.34, .74, 'FxBrasa', (.064, .078, .070, .050)), (.68, 1.0, 'FxRojo', (.046, .036, .020, .001))): m.tubo([P(z) for z in np.linspace(a, b, 4)], list(R_), BLANCO, mt, n=7, jit=0, jit_p=0)
        m.tubo([P(z) for z in np.linspace(-.02, .30, 4)], [.010, .036, .046, .004], BLANCO, 'Brillo', n=6, jit=0, jit_p=0); d = V(math.cos(i*2.1), math.sin(i*2.1), 0); m.tubo([P(.45) + d*.04, P(.62) + d*.10, P(.80) + d*.10, P(.95) + d*.05], [.012, .034, .022, .001], BLANCO, ('FxBrasa', 'FxRojo')[i % 2], n=6, jit=0, jit_p=0)
    for i in range(FX['Linea']): piso(f'FxLinea{i}'); [m.caja(V(0, .012, .10 + .20*k), X, Y, Z, (.013, .007, .062), BLANCO, 'FxRojo', b=.3, jit=0, jit_p=0) for k in range(15)]          # por dónde va a pasar cada bala (3 de largo)
    # el séptimo tiro: seis puntos, seis lados y la estrella del medio
    for i in range(FX['Punto']): piso(f'FxPunto{i}'); aro(m, V(0, .014, 0), Y, .13, .020, BLANCO, 'FxVeneno', n=20, n2=5, arriba=Z); plano(m, [(.085*math.sin(a), .085*math.cos(a)) for a in np.linspace(0, TAU, 13)[:-1]], BLANCO, 'Sombra', .012); [m.mechon(V(math.sin(a), .1, math.cos(a))*.12, uni(V(math.sin(a), 1.4, math.cos(a))), .16 + .08*(k % 2), .030, .022, BLANCO, BLANCO, arriba=X, mat='FxVeneno', perfil=((0, .7), (.35, 1), (1, 0)), jit=0, jit_p=0) for k, a in enumerate(np.linspace(0, TAU, 9)[:-1])]
    for i in range(FX['Lado']): piso(f'FxLado{i}'); m.loft([ovalo(V(0, .030, z), X, Y, r, r*.6, n=6, p=2) for z, r in ((0, .012), (.08, .026), (.92, .026), (1.0, .012))], BLANCO, 'FxVeneno', jit=0, jit_p=0)          # largo 1 en z
    for q in '1234567': m.pieza(f'FxNum{q}', o, RAIZ_P, escala=.002); mt = 'FxVeneno' if q != '7' else 'FxRojo'; cifra(m, q, o, X, Y, .40, .046, BLANCO, mt, n=8, aplana=.7); cifra(m, q, o + Z*.022, X, Y, .40, .021, BLANCO, 'Brillo', n=6, aplana=.8)
    piso('FxSeptimo')          # columna de veneno en estrella de siete puntas
    for k in range(7): a = TAU*k/7; d = V(math.sin(a), 0, math.cos(a)); m.mechon(d*.10 + Y*.02, uni(d + Y*.16), 1.05, .20, .10, BLANCO, BLANCO, arriba=Y, mat='FxVeneno', perfil=((0, .5), (.3, 1), (1, 0)), jit=0, jit_p=0); m.mechon(V(math.sin(a + .4), .06, math.cos(a + .4))*.20, uni(V(math.sin(a + .4)*.40, 1, math.cos(a + .4)*.40)), 1.25 + .30*(k % 2), .17, .12, BLANCO, BLANCO, arriba=d, mat=('FxVeneno', 'FxSol')[k % 2], perfil=((0, .5), (.35, 1), (1, 0)), jit=0, jit_p=0)
    m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=12, p=2) for y, r in ((0, .20), (.25, .26), (.90, .17), (1.7, .001))], BLANCO, 'Brillo', jit=0, jit_p=0)
