"""Efectos del Pulpo vanidoso. Todas son piezas Fx: nacen escondidas (escala 0.002) y cuelgan de la raíz.

Comunes        FxAviso FxEstrella FxPolvo FxNota FxZeta FxSudor FxBrillo FxMarca FxOnda FxTajo FxSombra FxChispa FxCorazon FxGota FxCharco FxHumo FxEco
Abanico        FxNavaja0-4          Andanada   FxPerla0-8 FxFogon0-2          Cambio de look   FxNubarron0-2 FxPelucaR
Devuelve       FxHechizo FxDevuelto0-2         Salón      FxLuna0-5 FxRayo0-7 FxVidrio0-11      Beso       FxBeso0-2 FxHuella
Hipnosis       FxHipno0-5           Perfume    FxNube0-9 (velo) FxCalavera     Autógrafo        FxPlumon FxTrazo0-N FxTinta0-7
Reflejos       FxReflejo0-2 FxReflejoB0-2 (velo)          Ovación    FxFoco (velo) FxRosa0-7 FxMira0-6 FxPetalo0-9       Furia  FxFuria0-2
"""
import math
import numpy as np
from prismas import *
from raton_ladron import bola, aro, disco
from pulpo import (X, Y, Z, TAU, BLANCO, NEGRO, K0, K1, K2, K3, K4, E0, E1, E2, E3, O0, O1, O2, O3, T0, T1, T2, T3, S0, S1, S2, L0, L1, L2, N0, N1, N2, W0, W1, W2, V0, V1, V2, A0, A1, A2, A3, G0, G1, R0, R1, R2, R3, M0, M1, M2, perla, concha, malla, lim_, CABEZA, clava, B1 as B1_)
VELOS = {'FxNube': .60, 'FxReflejo': .84, 'FxFoco': .22}          # piezas transparentes y cuánto tapan (el dibujante del video las mezcla aparte)
FX = dict(Estrella=6, Polvo=10, Nota=3, Zeta=3, Sudor=2, Brillo=5, Chispa=10, Corazon=6, Gota=12, Humo=5, Eco=3, Navaja=5, Perla=9, Cometa=9, Fogon=3, Nubarron=3, Devuelto=3, Luna=6, Rayo=8, Vidrio=12, Beso=3, Hipno=6, Nube=10, Tinta=8, Reflejo=3, Rosa=8, Mira=8, Petalo=10, Furia=3, Tajo=3)
O_ = V(0, .8, 0)

def corazon(m, c, r, col, mat, e=Z, arriba=Y, gordo=.32, borde=None):
    """Corazón gordito mirando a e."""
    S, N = marco(e, arriba); e = uni(e); n = 20; P = []
    for k in range(n): t = TAU*k/n; P.append((16*math.sin(t)**3/17, (13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t))/17))
    q = lambda f, z: np.array([c + (S*x*f + N*(y*f + .05*(1 - f)))*r + e*z*r for x, y in P]); m.loft([q(.55, -gordo), q(.92, -gordo*.55), q(1.0, 0), q(.92, gordo*.55), q(.55, gordo)], lambda u, k, cc, nn: (borde if borde is not None and .3 < u < .7 else col), mat, jit=.02, jit_p=0)
def labios(m, c, r, mat1, col1, mat2=None, col2=None):
    """Un beso: dos labios gruesos que miran a +z (los dos lados se ven igual)."""
    for arr in (1, -1):
        P, R = [], []
        for i in range(17): t = -1 + 2*i/16; e_ = 1 - abs(t)**2.2; dy = (.24*e_ + .16*math.exp(-((abs(t) - .28)/.18)**2) - .13*math.exp(-(t/.13)**2)) if arr > 0 else -.34*e_; P.append(c + V(t, dy*.9 + .02*arr, -.16*t*t)*r); R.append(r*(.03 + (.17 if arr > 0 else .22)*e_**.8))
        m.tubo(P, R, col1, mat1, n=8, jit=.02, jit_p=0)
        if mat2: m.tubo([p + V(0, R[i]*.35, R[i]*.80) for i, p in enumerate(P) if 4 <= i <= 12], [R[i + 4]*.30*math.sin(math.pi*(i + .5)/9) + .001 for i in range(9)], col2, mat2, n=5, jit=0, jit_p=0)
def estrella5(m, o, r1, r2, h, col, mat, n=5):
    A = [V(math.cos(TAU*k/(2*n) + math.pi/2), math.sin(TAU*k/(2*n) + math.pi/2), 0)*(r1 if k % 2 == 0 else r2) for k in range(2*n)]
    for s in (1, -1):
        for k in range(2*n): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % (2*n)]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, col, mat)

# ------------------------------------------------------------------------------ la firma: una YO enorme con rúbrica (x a su derecha, z hacia adelante)
def firma():
    """Trazos [(puntos)] en el piso, en el orden en que los escribe. Se leen desde donde está el rival mirándolo a él."""
    def sp(P, n):
        T = np.linspace(0, 1, len(P)); return [curva([(t, V(p[0], 0, p[1])) for t, p in zip(T, P)], u) for u in np.linspace(0, 1, n)]
    y1 = sp([(-1.05, -.62), (-.92, -.40), (-.66, -.10), (-.50, .02)], 7); y2 = sp([(.02, -.70), (-.16, -.40), (-.50, .02), (-.78, .42), (-.98, .70), (-1.12, .62)], 11)
    o = sp([(.62, -.46), (.28, -.42), (.12, -.05), (.30, .30), (.68, .32), (.92, .02), (.86, -.36), (.56, -.48), (.44, -.30), (.70, -.22), (1.02, -.44)], 17); r = sp([(-1.22, .78), (-.60, .96), (.10, .84), (.80, .62), (1.20, .74), (.98, .98), (.50, .90), (.90, .66), (1.45, .52)], 17)
    return [y1, y2, o, r]
TRAZOS = [(L[i:i + 3]) for L in firma() for i in range(0, len(L) - 1, 2)]          # tramos cortos: aparecen uno detrás de otro
ANCHO_T = .108

def silueta(m, nm, golpea=False):
    """Su reflejo hecho persona: él en vidrio celeste, posando o a punto de dar la cachetada."""
    m.en(nm); o = O_ - V(0, .8, 0); t = lambda c, f=.30: mz(c, A1, f)
    m.loft([ovalo(o + V(0, y, clava(CABEZA, y)[3]), X, Z, *clava(CABEZA, y)[:3], n=14, p=2.2) for y in (1.03, 1.12, 1.30, 1.55, 1.80, 2.0)], lambda u, k, c, n: mz(t(K2), t(K0), .5 + .5*n[1]), 'Vidrio', jit=.03)
    m.loft([ovalo(o + V(0, y, -.04), X, Z, r, r*.96, n=20, p=2) for y, r in ((1.72, .54), (1.90, .60), (2.12, .57), (2.30, .44), (2.42, .22), (2.46, .05))], lambda u, k, c, n: A0 if k % 2 else t(E2, .4), 'Vidrio', jit=.03)
    for s in (1, -1):
        for i, y in enumerate((1.80, 1.62)): bola(m, o + V(s*.56, y, .0), .085, A0, 'Vidrio', n=9)
    m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=15, p=2) for y, r in ((.93, .42), (.97, .50), (1.05, .30))], A0, 'Vidrio', jit=.05); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=12, p=2) for y, r in ((.48, .22), (.62, .40), (.80, .36), (.96, .26))], t(K2), 'Vidrio', jit=.03)
    b = o + V(0, 2.44, -.05); m.loft([np.array([b + V(x, c, w), b + V(x, k, 0), b + V(x, c, -w)]) for x, w, k, c in ((-.26, .05, .06, .15), (0, .09, -.01, .09), (.27, .01, .09, .13))], t(O1, .4), 'Vidrio', jit=.03); m.mechon(b + V(-.06, .08, 0), Y, .34, .11, .01, A0, BLANCO, arriba=Z, mat='Vidrio', perfil=((0, 1), (1, .05)))
    for s in (1, -1):
        c = o + V(s*.205, 1.505, .40); bola(m, c, (.140, .150, .115), BLANCO, 'Vidrio', n=12); m.gema(c + V(s*.02, 0, .115), Z, .062, .010, t(T2, .1), 'Vidrio', n=10, h2=.01); m.tubo([c + V(s*x, y, z) for x, y, z in ((-.13, .06, .07), (0, .11, .11), (.14, .10, .06), (.21, .16, .0))], [.012, .018, .014, .002], N1, n=5); m.tubo([o + V(s*x, y, z) for x, y, z in ((.02, 1.32, .52), (.14, 1.30, .54), (.28, 1.36, .47), (.30, 1.43, .44))], [.012, .020, .012, .002], N1, n=5)
    labios(m, o + V(0, 1.225, .485), .120, 'Vidrio', t(L1, .15))
    for k in range(8):
        a = math.radians(22.5 + 45*k); d = V(math.sin(a), 0, math.cos(a)); p = o + d*.28 + V(0, .62, 0); alto = k in (1, 6) or (golpea and k in (0, 7, 2, 5))
        if not alto: P = [p, p + d*.30 + V(0, .02, 0), p + d*.52 + V(0, -.28, 0), p + d*.66 + V(0, -.52, 0), p + d*.92 + V(0, -.56, 0), p + d*1.06 + V(.10, -.54, 0), p + d*1.00 + V(.18, -.50, 0)]
        elif golpea and k in (0, 7): P = [p, p + d*.28 + V(0, .16, 0), p + V(0, .48, .55) + d*.10, p + V(0, .62, .95), p + V(0, .55, 1.32), p + V(0, .40, 1.62), p + V(0, .44, 1.78)]
        else: P = [p, p + d*.34 + V(0, .10, 0), p + d*.58 + V(0, .38, 0), p + d*.60 + V(0, .72, 0), p + d*.44 + V(0, .98, .02), p + d*.26 + V(0, 1.04, .05), p + d*.24 + V(0, .92, .08)]
        m.tubo(P, [.145, .130, .105, .080, .055, .035, .004], lambda u, kk, c, n: mz(t(K2), t(K0), .5 + .5*n[1]), 'Vidrio', n=8, jit=.03)

def efectos(m, o=O_):
    az = m.az; chico = lambda n: m.pieza(n, o, 'Pulpo', escala=.002)
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.09, .032), (.20, .068), (.23, .056))], BLANCO, 'FxRojo', jit=0, jit_p=0); m.caja(o + V(0, -.17, 0), X, Y, Z, (.040, .038, .034), BLANCO, 'FxRojo', b=.5, jit=0, jit_p=0)
    for i in range(FX['Estrella']): chico(f'FxEstrella{i}'); estrella5(m, o, .170, .070, .042, BLANCO, 'FxSol'); estrella5(m, o, .095, .042, .058, BLANCO, 'Brillo')
    for i in range(FX['Polvo']):
        chico(f'FxPolvo{i}'); c1, c2 = (rgb('#e7def2'), rgb('#a99cc4')) if i % 2 else (rgb('#f4eef8'), rgb('#bcaed6'))
        for dx, dy, dz, r in ((0, 0, 0, .085), (.075, .020, .02, .062), (-.070, .030, -.02, .058), (.010, .075, .0, .056)): bola(m, o + V(dx, dy, dz), r, lambda u, k, c, n: mz(c2, c1, .5 + .5*n[1]), n=8, jit=.03)
    for i in range(FX['Humo']):
        chico(f'FxHumo{i}')
        for dx, dy, dz, r in ((0, 0, 0, .060), (.055, .020, .02, .044), (-.050, .024, -.01, .042)): bola(m, o + V(dx, dy, dz), r, lambda u, k, c, n: mz(rgb('#8d88a8'), rgb('#f0ecf6'), .5 + .5*n[1]), n=8, jit=.03)
    for i in range(FX['Nota']):
        chico(f'FxNota{i}'); col = BLANCO; mt = ('Rosa', 'FxSol', 'Cielo')[i]
        m.loft([ovalo(o + V(0, 0, z), X, Y, .038, .029, n=10, p=2, fase=.3) for z in (-.010, .010)], col, mt, jit=0); m.caja(o + V(.032, .075, 0), X, Y, Z, (.0075, .075, .0085), col, mt, b=.3); m.caja(o + V(.056, .138, 0), uni(V(1, -.6, 0)), uni(V(.6, 1, 0)), Z, (.030, .0095, .0085), col, mt, b=.3)
    for i in range(FX['Zeta']): chico(f'FxZeta{i}'); m.caja(o + V(0, .064, 0), X, Y, Z, (.064, .016, .015), BLANCO); m.caja(o - V(0, .064, 0), X, Y, Z, (.064, .016, .015), BLANCO); d = uni(V(.098, .112, 0)); m.caja(o, d, uni(np.cross(Z, d)), Z, (.075, .016, .0147), BLANCO)
    for i in range(FX['Sudor']): chico(f'FxSudor{i}'); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=7, p=2) for y, r in ((-.026, .006), (-.018, .018), (0, .021), (.018, .012), (.038, .001))], [A2, BLANCO], 'Mojado', jit=.02)
    for i in range(FX['Brillo']):
        chico(f'FxBrillo{i}')
        for k in range(4): a = math.pi*k/4; d = V(math.cos(a), math.sin(a), 0); L = .180 if k % 2 == 0 else .080; [m.mechon(o, d*s, L, .016, .012, BLANCO, BLANCO, arriba=Z, mat='Brillo', perfil=((0, 1), (1, 0)), jit=0, jit_p=0) for s in (1, -1)]
    for i in range(FX['Chispa']):
        chico(f'FxChispa{i}'); k = .7 + .3*(i % 3)
        for e in (Y, X*.55): m.loft([ovalo(o + e*v*k, *marco(uni(e)), r*k, r*k*.5, n=4, p=2) for v, r in ((-.13, .002), (0, .030), (.13, .002))], BLANCO, ('FxSol', 'Brillo', 'Rosa')[i % 3], jit=0, jit_p=0)
    for i in range(FX['Corazon']): chico(f'FxCorazon{i}'); corazon(m, o, .11, L0 if i % 2 else mz(L1, K1, .4), 'Mojado' if i % 2 else 'Rosa'); m.gema(o + V(-.045, .045, .034), uni(V(-.3, .4, 1)), .016, .004, BLANCO, 'Brillo', n=6)
    for i in range(FX['Gota']):          # goterones de tinta con brillo
        chico(f'FxGota{i}'); k = .8 + .28*(i % 3); m.loft([ovalo(o + V(0, y*k, 0), X, Z, r*k, r*k, n=8, p=2, fase=.3*i) for y, r in ((-.060, .016), (-.040, .046), (.0, .056), (.040, .034), (.085, .004))], lambda u, kk, c, n: mz(N2, N0, max(0, n[1])*.9), 'Mojado', jit=.05); m.gema(o + V(-.018, .010, .048)*k, uni(V(-.4, .3, 1)), .010, .003, BLANCO, 'Brillo', n=5)
    chico('FxCharco'); [m.loft([np.array([o + V(math.sin(a), 0, math.cos(a))*r*(1 + .07*math.sin(a*5 + r*7) + .04*math.sin(a*9)) + Y*yy for a in (TAU*k/36 for k in range(36))]) for yy in (y - .008, y)], c, 'Mojado', jit=.03) for r, y, c in ((1.0, .006, N2), (.80, .011, N1), (.35, .014, N2))]
    chico('FxSombra'); m.loft([np.array([o + V(math.sin(a), 0, math.cos(a)) + Y*y for a in (TAU*k/30 for k in range(30))]) for y in (-.004, .004)], rgb('#1c2233'), 'Pelo', jit=0, jit_p=0)
    for i, (R, w, a0, a1) in enumerate(((1.0, .17, -1.25, 1.25), (1.0, .13, -1.9, 1.9), (1.0, .10, -2.6, 2.6))):          # medialunas de nácar rosado
        chico(f'FxTajo{i}'); n = 24
        for mat, r_, w_, h in (('Rosa', R, w, .012), ('Brillo', R*1.012, w*.34, .020)):
            Q = []
            for k in range(n + 1): u = k/n; a = a0 + (a1 - a0)*u; f = math.sin(math.pi*u)**.6*(.35 + .65*u); d = V(math.sin(a), 0, math.cos(a)); Q.append(np.array([o + d*(r_ + .02), o + d*(r_ - w_*f*.5) + Y*h*f, o + d*(r_ - w_*f - .002), o + d*(r_ - w_*f*.5) - Y*h*f]))
            m.loft(Q, BLANCO, mat, jit=0, jit_p=0)
    chico('FxMarca')          # aro rojo con un beso adentro
    for R, g in ((.86, .022), (.74, .010)): aro(m, o + Y*.006, Y, R, g, BLANCO, 'FxRojo', n=40, n2=4, arriba=Z)
    for arr in (1, -1):
        Q = []
        for i in range(17): t = -1 + 2*i/16; e_ = 1 - abs(t)**2.2; a = (.05 + .20*e_ + .10*math.exp(-((abs(t) - .28)/.18)**2) - .10*math.exp(-(t/.12)**2)) if arr > 0 else .05 + .24*e_; Q.append(np.array([o + V(t*.50, .006, arr*.018*e_), o + V(t*.50, .012, arr*a*.5), o + V(t*.50, .006, arr*a), o + V(t*.50, .0, arr*a*.5)]))
        m.loft(Q, BLANCO, 'FxRojo', jit=0, jit_p=0)
    chico('FxOnda'); aro(m, o + Y*.02, Y, 1.0, .030, W0, 'Nacar', n=44, n2=5, arriba=Z); [concha(m, o + V(math.sin(a), .02, math.cos(a))*V(.98, 1, .98), uni(V(math.sin(a), .75, math.cos(a))), uni(V(-math.sin(a), .6, -math.cos(a))), .17, (W0, K0, K1), n=3) for a in (TAU*i/20 for i in range(20))]
    for i in range(FX['Eco']): chico(f'FxEco{i}'); mt = ('Brillo', 'Rosa', 'Cielo')[i]; aro(m, o, Z, 1.0, .026, BLANCO, mt, n=40, n2=5)
    for i in range(FX['Furia']):
        chico(f'FxFuria{i}'); aro(m, o, Y, 1.0, .045, BLANCO, 'Azul', n=44, n2=5, arriba=Z); aro(m, o, Y, .86, .030, R3, 'Mojado', n=44, n2=4, arriba=Z)
        for j in range(12): a = TAU*j/12; d = V(math.sin(a), 0, math.cos(a)); aro(m, o + d*1.0 + Y*.05, uni(d + Y*.4), .085, .022, BLANCO, 'Azul', n=12, n2=4)
    # ---- físicos
    for i in range(FX['Navaja']):          # una navaja suelta: vuela de punta (+z)
        chico(f'FxNavaja{i}'); m.loft([np.array([o + V(-w, 0, z), o + V(-w*.35, t, z), o + V(w*.45, t*.9, z), o + V(w, 0, z), o + V(w*.3, -t*.55, z), o + V(-w*.4, -t*.55, z)]) for z, w, t in ((-.22, .022, .010), (-.14, .038, .014), (.08, .040, .013), (.20, .030, .009), (.26, .004, .002))], lambda u, k, q, nn: mz(V1, V0, .5 + .5*math.sin(u*20)) if nn[1] > 0 else S0, 'Nacar', jit=.03); m.loft([ovalo(o - Z*z, X, Y, r, r*.4, n=5, p=2) for z, r in ((.20, .024), (.42, .016), (.80, .001))], BLANCO, 'Rosa', jit=0, jit_p=0)
    for i in range(FX['Perla']): chico(f'FxPerla{i}'); perla(m, o, .085, n=11); m.gema(o + V(-.03, .045, .066), uni(V(-.4, .5, .8)), .018, .004, BLANCO, 'Brillo', n=7)
    for i in range(FX['Cometa']): chico(f'FxCometa{i}'); m.loft([ovalo(o - Z*z, X, Y, r, r, n=6, p=2) for z, r in ((.03, .052), (.20, .032), (.62, .001))], W0, 'Rosa' if i % 3 == 1 else 'Brillo', jit=0, jit_p=0)
    for i in range(FX['Fogon']):
        chico(f'FxFogon{i}')
        for mat, k in (('FxSol', 1.0), ('Brillo', .55)): [m.mechon(o, uni(V(math.sin(a)*.45*(j > 0), math.cos(a)*.45*(j > 0), 1)), (.30 if j == 0 else .20)*k, .055*k, .05*k, BLANCO, BLANCO, mat=mat, perfil=((0, .5), (.35, 1), (1, 0)), jit=0, jit_p=0) for j, a in enumerate([0] + [TAU*q/6 for q in range(6)])]
    for i in range(FX['Nubarron']):          # la nube de pelea: tres capas que giran distinto
        chico(f'FxNubarron{i}'); k = 13 if i < 2 else 9
        for j in range(k): y = 1 - 2*(j + .5)/k; h = math.sqrt(1 - y*y); a = j*2.39996 + i*1.1; d = V(h*math.sin(a), y, h*math.cos(a)); bola(m, o + d*(.52 + .06*i), .26 + .06*math.sin(j*2.3 + i), lambda u, kk, c, n: mz(rgb('#bfa9d8'), rgb('#fff6fb'), .5 + .5*n[1]), n=9, jit=.03)
        for j in range(4): a = TAU*j/4 + i; d = uni(V(math.sin(a), .3*math.cos(a*2), math.cos(a))); (corazon(m, o + d*.86, .10, L1, 'Mojado', e=d) if j % 2 else estrella5(m, o + d*.84, .13, .055, .03, BLANCO, 'FxSol'))
    chico('FxPelucaR')          # lo que le deja puesto al rival: pelucón, moños y boca pintada (el muñeco mide .83; pivote = su cuello)
    c = o + V(0, .16, 0); bola(m, c + V(0, .13, -.02), (.215, .14, .20), lambda u, k, q, n: E0 if k % 2 else E2, n=14); bola(m, c + V(0, .27, -.02), (.15, .11, .14), lambda u, k, q, n: E0 if k % 2 else E1, n=12); bola(m, c + V(0, .37, -.02), (.085, .07, .08), E0, n=10)
    for s in (1, -1): [bola(m, c + V(s*.20, y, .02), .062, lambda u, k, q, n: mz(E2, E0, .5 + .5*n[1]), n=9) for y in (.05, -.06)]; m.loft([ovalo(c + V(s*x, .24, .15), Z, Y, w*.5, w, n=8, p=2) for x, w in ((0, .015), (.05, .05), (.09, .03))], T1, 'Mojado', jit=.03); m.gema(c + V(s*.095, -.075, .125), uni(V(s*.5, 0, 1)), .030, .006, L0, 'Mojado', n=9)
    labios(m, c + V(0, -.095, .165), .060, 'Mojado', L1)
    # ---- mágicos
    chico('FxHechizo')          # el hechizo del rival: una bola de fuego verde y fea
    bola(m, o, .15, BLANCO, 'Brillo', n=10); [m.mechon(o + d*.08, d, .20 + .06*(j % 3), .075, .05, G0, G0, mat='FxSol' if j % 2 else 'Pelo', perfil=((0, .8), (.4, 1), (1, 0)), jit=.05) for j, d in enumerate(V(math.sqrt(1 - y*y)*math.sin(q*2.4), y, math.sqrt(1 - y*y)*math.cos(q*2.4)) for q in range(18) for y in [1 - 2*(q + .5)/18])]
    for i in range(FX['Devuelto']):          # el mismo hechizo, pero arreglado por él: estrella rosada con cola de cometa
        chico(f'FxDevuelto{i}'); bola(m, o, .13, BLANCO, 'Brillo', n=10); estrella5(m, o, .34, .15, .12, BLANCO, 'Rosa'); [m.loft([np.array([o + V(math.cos(q)*r_, math.sin(q)*r_, -z) + V(math.cos(q + .5*z)*r, math.sin(q + .5*z)*r, 0)*s for s, r in ((1, .05*(1 - z/1.3)), (0, .0), (-1, .05*(1 - z/1.3)))] + [o + V(math.cos(q)*r_, math.sin(q)*r_, -z) - V(0, 0, .02)]) for z, r_ in ((.0, .10), (.35, .14), (.75, .08), (1.2, .01))], BLANCO, ('Rosa', 'Cielo', 'FxSol')[j % 3], jit=0, jit_p=0) for j, q in enumerate(TAU*w/6 for w in range(6))]
    for i in range(FX['Luna']):          # espejo de pie: marco de oro, moño y vidrio que mira a +z (pivote: el piso)
        chico(f'FxLuna{i}'); c = o + V(0, 1.02, 0); m.loft([ovalo(c + Z*z, X, Y, .44*f, .80*f, n=26, p=2) for z, f in ((-.05, .92), (-.045, 1.04), (.0, 1.10), (.045, 1.05), (.030, .95))], lambda u, k, q, n: O0 if n[2] > .3 else (O1 if k % 2 else O2), 'Metal', jit=.03)
        m.loft([ovalo(c + Z*z, X, Y, .44*f, .80*f, n=26, p=2) for z, f in ((.036, .93), (.042, .55), (.045, .02))], lambda u, k, q, n: mz(A2, A0, .5 + .5*(q[1] - c[1])/.8), 'Vidrio', tapas=(False, True), jit=.02)
        m.loft([ovalo(c + Z*z, X, Y, .44*f, .80*f, n=26, p=2) for z, f in ((-.050, .80), (-.062, .76), (-.064, .02))], lambda u, k, q, n: T2 if k % 2 else T1, 'Mojado', tapas=(False, True), jit=.02); corazon(m, c + V(0, .04, -.075), .17, L1, 'Mojado', e=-Z, gordo=.14)
        for a in (TAU*w/12 for w in range(12)): d = V(math.sin(a)*.44, math.cos(a)*.80, 0); m.tubo([c + d*.40 - Z*.066, c + d*.74 - Z*.066], [.010, .016], O0, 'Metal', n=4)
        for x0, y0, x1, y1, w in ((-.30, .10, -.02, .55, .024), (-.32, -.08, .10, .60, .011), (.05, -.60, .30, -.20, .016)): m.tubo([c + V(x0 + (x1 - x0)*u, y0 + (y1 - y0)*u, .053) for u in np.linspace(0, 1, 6)], [.001, w, w, w, w, .001], BLANCO, 'Brillo', n=4, aplana=.3, arriba=Z)
        concha(m, c + V(0, .84, .0), Y, Z, .20, ((mz(E0, K0, .3)), K1, K2), n=5); [perla(m, c + V(math.sin(a)*.50, math.cos(a)*.89, .02), .030, n=7) for a in (-.75, -.5, .5, .75)]
        for s in (1, -1): m.tubo([o + V(s*.36, .52, 0), o + V(s*.30, .26, .02), o + V(s*.42, .06, .06), o + V(s*.52, .03, .10)], [.035, .040, .034, .020], O1, 'Metal', n=6)
        m.tubo([o + V(-.30, .20, 0), o + V(.30, .20, 0)], [.024, .024], O2, 'Metal', n=6)
    for i in range(FX['Rayo']):
        chico(f'FxRayo{i}'); m.loft([ovalo(o + Z*z, X, Y, r, r, n=8, p=2) for z, r in ((0, .010), (.03, .023), (.97, .023), (1, .010))], BLANCO, 'Rosa', jit=0, jit_p=0)
        for q in (TAU*w/4 for w in range(4)): m.loft([ovalo(o + Z*z + V(math.cos(q), math.sin(q), 0)*.019, X, Y, r, r, n=4, p=2) for z, r in ((.01, .001), (.1, .0100), (.9, .0100), (.99, .001))], BLANCO, 'Brillo', jit=0, jit_p=0)
    for i in range(FX['Vidrio']): chico(f'FxVidrio{i}'); k = .7 + .25*(i % 4); a = [TAU*j/(3 + i % 2) + .4*math.sin(i*3 + j*2) for j in range(3 + i % 2)]; m.loft([np.array([o + V(math.cos(q), math.sin(q), 0)*.13*k*(1 + .3*math.sin(i + j*4)) + Z*z for j, q in enumerate(a)]) for z in (-.008, .008)], A0 if i % 2 else A1, 'Vidrio', jit=.06)
    for i in range(FX['Beso']): chico(f'FxBeso{i}'); labios(m, o, .34, 'Mojado', L1, 'Brillo', BLANCO)
    chico('FxHuella'); labios(m, o, .075, 'Mojado', L1)          # la marca del beso
    COL = [('Rosa', 'Cielo'), ('FxSol', 'Rosa'), ('Cielo', 'FxSol')]
    for i in range(FX['Hipno']):
        chico(f'FxHipno{i}'); a, b = COL[i % 3]; m.loft([ovalo(o + Z*z, X, Y, r, r, n=40, p=2) for z, r in ((-.012, .93), (0, 1.0), (.012, .93))], BLANCO, a, tapas=(False, False), jit=0, jit_p=0); m.loft([ovalo(o + Z*z, X, Y, r, r, n=40, p=2) for z, r in ((.012, .93), (.0, .84), (-.012, .93))], BLANCO, b, tapas=(False, False), jit=0, jit_p=0)
        for q in range(8): g = TAU*(q + .5*(i % 2))/8; m.gema(o + V(math.cos(g), math.sin(g), 0)*1.10, Z, .055, .03, BLANCO, a, n=8)
    for i in range(FX['Nube']):
        chico(f'FxNube{i}'); c1, c2 = (rgb('#ff8fc2'), rgb('#ffe3f1')) if i % 2 else (rgb('#c98bf0'), rgb('#f3e2ff'))
        for j in range(7): y = 1 - 2*(j + .5)/7; h = math.sqrt(1 - y*y); a = j*2.39996 + i; d = V(h*math.sin(a), y*.7, h*math.cos(a)); bola(m, o + d*.26, .24 + .05*math.sin(j*2 + i), lambda u, k, c, n: mz(c1, c2, .5 + .5*n[1]), n=9, jit=.02)
    chico('FxFalda')          # la falda de fiesta: ocho gajos, volados de encaje y perlas en el ruedo (pivote en el piso; radio 1, alto .80)
    def ruedo(v, k, n=64): a = TAU*k/n; g = abs(math.sin(4*a)); r = curva([(0, .20), (.25, .44), (.6, .78), (.85, .97), (1, 1.04)], v)*(1 + .055*g*v); return o + V(math.sin(a)*r, curva([(0, .80), (.25, .73), (.6, .47), (.85, .19), (1, .02)], v) + .05*g*v*(1 - v), math.cos(a)*r)
    VV = (0, .12, .28, .45, .62, .78, .90, 1.0); malla(m, [[ruedo(v, k) for k in range(64)] for v in VV], lambda i, j, c, n: mz(mz((K1, K2)[(j//8) % 2], K4, .10), K0, .30*(i in (2, 5))) if i < 6 else W0, 'Mojado', cierra=True, hacia=lambda c: c - (o + V(0, .15, 0)), jit=.03)
    malla(m, [[ruedo(v, k) - V(0, .012, 0) for k in range(64)] for v in VV], lambda i, j, c, n: mz(K4, S2, .3), 'Pelo', cierra=True, hacia=lambda c: (o + V(0, .15, 0)) - c, jit=.03)
    for v0, L in ((.60, .13), (.97, .12)):
        for k in range(40): a = TAU*k/40; p = ruedo(v0, k*1.6); d = V(math.sin(a), 0, math.cos(a)); concha(m, p + d*.012, uni(d*.9 - Y*.55), uni(-Y + d*.35), L, (W0, K0 if v0 < .9 else W1, W1), n=3)
    for k in range(8): a = TAU*(k + .5)/8; [m.gema(ruedo(v, (k + .5)*8) + V(math.sin(a), .4, math.cos(a))*.014, uni(V(math.sin(a), .6, math.cos(a))), r, .008, B1_, 'Mojado', n=9, h2=.01) for v, r in ((.30, .030), (.46, .040), (.72, .048))]; perla(m, ruedo(1.0, (k + .5)*8) + V(0, .03, 0), .036, n=8)
    chico('FxCalavera')          # la calavera de perfume: dulce y mortal, con ojos de corazón
    bola(m, o + V(0, .12, 0), (.42, .38, .36), lambda u, k, c, n: mz(rgb('#f7a8d2'), rgb('#fff0f8'), .5 + .5*n[1]), n=16); m.loft([ovalo(o + V(0, y, .06), X, Z, w, .22, n=12, p=2.6) for y, w in ((-.36, .18), (-.32, .23), (-.18, .26), (-.08, .22))], rgb('#fbd3e6'), jit=.02)
    for s in (1, -1): corazon(m, o + V(s*.165, .08, .335), .115, L1, 'Rosa', e=uni(V(s*.25, 0, 1)), gordo=.20)
    m.mechon(o + V(0, -.02, .36), Y, .09, .035, .02, L2, L2, arriba=Z, perfil=((0, 1), (1, .1))); [m.caja(o + V(x, -.30, .275 - abs(x)*.25), X, Y, Z, (.030, .055, .012), BLANCO, 'Nacar', b=.3) for x in (-.105, -.035, .035, .105)]
    chico('FxPlumon')          # la pluma de escribir, grande: la punta está en el pivote y sube hacia +y
    d = uni(V(.10, 1, -.12)); L = 1.15; g = V(.18, 0, -.20); B_ = lambda u: o + (d*u + g*u*u)*L; m.tubo([B_(u) for u in np.linspace(0, 1, 9)], [.004, .018, .018, .016, .013, .010, .008, .005, .001], W2, n=5); m.mechon(B_(.10), -d, .115, .022, .016, O1, N1, arriba=Z, mat='Metal', perfil=((0, 1), (.4, .9), (1, 0))); la = uni(np.cross(d, Z))
    for i in range(17):
        u = .20 + .78*i/16
        for s in (1, -1): t = uni(d + 2*g*u); m.mechon(B_(u), uni(t*.75 + la*s*(1 - .3*u)), .26*math.sin(math.pi*min(1, u*.80 + .14))**.8, .042, .009, W0, (rgb('#5b6484') if u > .75 else rgb('#dfe5f0')), arriba=uni(np.cross(t, la)), dobla=t*.35, perfil=((0, .6), (.6, 1), (1, .2)), jit=.03)
    m.trazos = len(TRAZOS)          # la firma, tramo por tramo, ya en su lugar (pivote = el centro de la firma en el piso)
    todo = [p for T in TRAZOS for p in T]
    for i, T in enumerate(TRAZOS):
        c = T[0]; m.pieza(f'FxTrazo{i}', o, 'Pulpo', escala=.002)
        for mat, col, w, y in (('Mojado', N1, 1.0, .014), ('Rosa', BLANCO, .34, .022)):
            Q = []
            for j, p in enumerate(T): a, b = T[max(0, j - 1)], T[min(len(T) - 1, j + 1)]; t = uni(b - a); l = np.cross(Y, t); f = w*ANCHO_T*(.75 + .45*math.sin(i*1.3 + j*.7)**2); q = o + (p - c)*V(1, 0, 1); Q.append(np.array([q + l*f - t*.0, q + Y*y, q - l*f, q - Y*.004]))
            m.loft(Q, col, mat, jit=.02, jit_p=0)
    for i in range(FX['Tinta']):          # tentáculo de tinta que revienta del piso (pivote en el piso)
        chico(f'FxTinta{i}'); s = (-1)**i; k = .9 + .2*(i % 3); P = [o + V(s*.02, -.05, 0), o + V(0, .28*k, 0), o + V(s*.05, .62*k, .02), o + V(s*.16, .95*k, .03), o + V(s*.30, 1.12*k, .02), o + V(s*.42, 1.06*k, 0), o + V(s*.40, .94*k, 0), o + V(s*.32, .96*k, 0)]
        m.tubo(P, [.17, .135, .110, .085, .062, .042, .026, .004], lambda u, kk, c, n: mz(N2, N0, max(0, n[1]*.6 + .4)), 'Mojado', n=9, jit=.03); [m.gema(P[j] + V(0, 0, 1)*[.17, .135, .110, .085, .062][j]*.9, Z, .035 - .005*j, .010, BLANCO, 'Rosa', n=8) for j in range(1, 5)]
        for j in range(7): a = TAU*j/7; d = V(math.sin(a), .75, math.cos(a)); m.mechon(o + V(math.sin(a), 0, math.cos(a))*.12, uni(d), .20, .055, .045, N1, N0, mat='Mojado', perfil=((0, 1), (.5, .7), (1, .05)))
    chico('FxReflejo0'); silueta(m, 'FxReflejo0'); chico('FxReflejoB0'); silueta(m, 'FxReflejoB0', True)
    for i in range(1, FX['Reflejo']):
        for nm in ('FxReflejo', 'FxReflejoB'): chico(f'{nm}{i}'); m.piezas[f'{nm}{i}']['caras'] = [[f[0].copy(), f[1].copy(), f[2].copy(), f[3]] for f in m.piezas[nm + '0']['caras']]
    chico('FxFoco'); m.loft([ovalo(o + V(-.10*y, y, -.04*y), X, Z, r, r, n=28, p=2) for y, r in ((0, 1.0), (7.0, .16))], rgb('#fff3c0'), 'FxSol', tapas=(False, False), jit=0, jit_p=0)
    chico('FxPista'); m.loft([np.array([o + V(math.sin(a), 0, math.cos(a)) + Y*y for a in (TAU*k/36 for k in range(36))]) for y in (-.002, .003)], rgb('#fff0b8'), 'FxSol', jit=0, jit_p=0); 
    for i in range(FX['Rosa']):          # una rosa que cae de punta, con espinas (la flor arriba, +y)
        chico(f'FxRosa{i}'); c1, c2 = ((L1, L0), (K1, K0), (L2, L1))[i % 3]; m.tubo([o + V(0, -.42, 0), o + V(.015, -.15, 0), o + V(0, .12, 0)], [.003, .015, .017], [G1, G0], n=5); [m.mechon(o + V(0, y, 0), uni(V(s, .55, .3*s)), .055, .012, .010, G1, G1, perfil=((0, 1), (1, 0))) for y, s in ((-.22, 1), (-.10, -1), (.02, 1))]
        m.mechon(o + V(0, -.05, 0), uni(V(.8, .5, .2)), .15, .045, .006, G1, G0, arriba=Y, perfil=((0, .3), (.5, 1), (1, 0))); c = o + V(0, .17, 0)
        for f, (k, al, L, w) in enumerate(((5, .75, .125, .062), (5, 1.5, .105, .056), (4, 3.2, .085, .044))): [m.mechon(c + V(math.sin(a), 0, math.cos(a))*.02, uni(V(math.sin(a), al, math.cos(a))), L, w, .012, mz(L2, c1, .3 + .35*f), c2, arriba=uni(V(-math.sin(a), .5, -math.cos(a))), dobla=V(math.sin(a), -.2, math.cos(a))*.25, perfil=((0, .5), (.6, 1.0), (1, .55))) for a in (TAU*(j + .5*f)/k for j in range(k))]
        m.gema(c + V(0, .05, 0), Y, .030, .05, L2, 'Mojado', n=6)
    for i in range(FX['Petalo']): chico(f'FxPetalo{i}'); m.mechon(o - Y*.04, Y, .11, .042, .008, (L1, K1, L0)[i % 3], K0, arriba=Z, dobla=Z*.35, perfil=((0, .3), (.55, 1), (1, .5)))
    for i in range(FX['Mira']): chico(f'FxMira{i}'); aro(m, o + Y*.006, Y, .30, .014, BLANCO, 'FxRojo', n=24, n2=4, arriba=Z); corazon(m, o + V(0, .008, 0), .13, BLANCO, 'FxRojo', e=Y, arriba=-Z, gordo=.05)
