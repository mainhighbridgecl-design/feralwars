"""Efectos del Águila valkiria. Todas son piezas Fx: nacen escondidas (escala 0.002) y cuelgan de la raíz.

Comunes    FxAviso FxEstrella FxPolvo FxZeta FxSudor FxBrillo FxNota FxMarca0-3 (diana) FxMarcaL0-2 (franja) FxMarcaC (abanico) FxOnda0-2 FxChispa FxTrozo
           FxGrieta FxPluma0-13 (plumas sueltas) FxGalli0-2 (gallinitas: lo que ve cuando se marea)
Rayo       FxRayo0-3 (cae del cielo, 3,4 de alto) FxRayoL0-2 (corre por el suelo, 1 de largo en z) FxDescarga0-3 (estallido) FxNube0-3
Físicos    FxFilo0-2 (estocada) FxMedia0-1 (medialuna) FxCometa (la picada) FxViento0-5 (aletazo)
Mágicos    FxRuna0-2  FxHilo0-9  FxEscu0-7  FxOjo FxHaz  FxHuevo FxCasc0-3 FxPollo FxPolloA/B  FxLanza0-6  FxAguila0-5 (+ alas D e I)
           FxSon0-5 (aros de sonido, miran a +z)  FxLinea0-9 (aviso en raya)
Final      FxPuente0-9 (el puente de aurora) FxAlma (+ alas D e I)
"""
import math, random
import numpy as np
from prismas import *
from raton_ladron import bola, aro, disco, estrella
from valkiria import *
from valkiria import RAIZ_P
VELOS = {'FxHaz': .42, 'FxEscu': .86, 'FxAguila': .86, 'FxPuente': .74, 'FxViento': .66, 'FxMedia': .88, 'FxAlma': .90, 'FxCometa': .88}
RAPIDOS = ('FxFilo', 'FxCometa', 'FxEscu', 'FxLanza', 'FxAguila', 'FxAlma', 'FxPollo', 'FxHuevo', 'FxViento', 'FxPluma', 'FxMedia', 'FxSon')          # efectos que de verdad corren: no son un cambio de lugar
FX = dict(Estrella=6, Polvo=14, Zeta=3, Sudor=3, Brillo=6, Nota=6, Chispa=12, Trozo=12, Onda=3, Marca=4, MarcaL=3, Pluma=14, Galli=3, Rayo=4, RayoL=3, Descarga=4, Nube=4, Filo=3, Media=2, Viento=6, Runa=3, Hilo=10, Escu=8, Casc=4, Lanza=7, Aguila=6, Puente=10, Son=6, Linea=10)
O_ = V(0, .5, 0)
PI0, PI1, PI2 = P_('#e6ecf6', '#a4b0c8', '#5f6c8a')          # piedra de la cumbre
piedra = lambda u, k, c, n: mz(PI2, PI0, lim_(.38 + .58*n[1]))
NADA = dict(jit=0, jit_p=0)

def estrella5(m, o, r1, r2, h, col, mat, n=5):
    A = [V(math.cos(TAU*k/(2*n) + math.pi/2), math.sin(TAU*k/(2*n) + math.pi/2), 0)*(r1 if k % 2 == 0 else r2) for k in range(2*n)]
    for s in (1, -1):
        for k in range(2*n): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % (2*n)]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, col, mat)
def plano(m, P, col, mat, y=0.0, c=None):
    """Polígono acostado en el piso (lista de (x, z) que se ve entera desde su centro), mirando hacia arriba."""
    v = np.array(P, float); c = v.mean(0) if c is None else np.asarray(c, float); n = len(v)
    for i in range(n): q = np.array([V(p[0], y, p[1]) for p in (c, v[i], v[(i + 1) % n])]); nn = Modelo._normal(q); q = q if nn[1] > 0 else q[::-1]; m.cara(q, Y, col, mat)
def lazo(m, P, g, mat, col=BLANCO, n=4, arriba=Y): m.tubo(P, g if isinstance(g, (list, tuple)) else [g]*len(P), col, mat, n=n, arriba=arriba, **NADA)

def quebrado(a, b, az, asp=(.05, .13, .24, .30), n=4):
    """Camino de rayo: punto medio que se corre, poco al principio y mucho en lo chico."""
    P = [np.asarray(a, float), np.asarray(b, float)]
    for i in range(n):
        Q = [P[0]]
        for p, q in zip(P[:-1], P[1:]): d = q - p; L = np.linalg.norm(d); S, N = marco(d, X if abs(uni(d)[1]) > .9 else Y); g = az.uniform(0, TAU); Q += [(p + q)/2 + (S*math.cos(g) + N*math.sin(g))*L*asp[i]*az.uniform(.5, 1.1), q]
        P = Q
    return P
def rayo(m, a, b, g0, g1, az, ramas=4, mt='FxRayo', alma='Brillo', n=4):
    """Rayo con alma blanca, funda de color y ramas que salen hacia abajo."""
    P = quebrado(a, b, az, n=n); N = len(P)
    for p, q, i in zip(P[:-1], P[1:], range(N)):
        u = i/(N - 1); g = g0*(1 - u) + g1*u; d = uni(q - p); S, U = marco(d, X if abs(d[1]) > .9 else Y); e = d*g*.7
        for k, mm in ((1.0, mt), (.50, alma)): m.loft([ovalo(x, S, U, g*k, g*k*(.55 if k == 1.0 else 1.25), n=4, p=2) for x in (p - e, q + e)], BLANCO, mm, **NADA)
    L = np.linalg.norm(np.asarray(b, float) - a)
    for r in range(ramas):
        i = int(N*(.12 + .74*(r + az.random()*.6)/ramas)); i = min(i, N - 2); d = uni(P[min(i + 2, N - 1)] - P[i]); S, U = marco(d, X if abs(d[1]) > .9 else Y); an = az.uniform(0, TAU); a_ = math.radians(az.uniform(28, 55)); e = d*math.cos(a_) + (S*math.cos(an) + U*math.sin(an))*math.sin(a_); Q = quebrado(P[i], P[i] + e*L*az.uniform(.11, .22), az, n=3)
        for j, (p, q) in enumerate(zip(Q[:-1], Q[1:])): g = g1*.62*(1 - j/len(Q)) + .002; d2 = uni(q - p); S2, U2 = marco(d2, X if abs(d2[1]) > .9 else Y); m.loft([ovalo(x, S2, U2, g, g*.8, n=4, p=2) for x in (p - d2*g*.6, q + d2*g*.6)], BLANCO, mt if r % 3 else 'FxVioleta', **NADA)


def efectos(m, o=O_):
    chico = lambda n, p=o, pa=RAIZ_P: m.pieza(n, p, pa, escala=.002); piso = lambda n: m.pieza(n, (0, 0, 0), RAIZ_P, escala=.002)
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.075, .026), (.165, .056), (.190, .046))], BLANCO, 'FxRojo', **NADA); m.caja(o + V(0, -.140, 0), X, Y, Z, (.033, .032, .028), BLANCO, 'FxRojo', b=.5, **NADA)
    for i in range(FX['Estrella']): chico(f'FxEstrella{i}'); estrella5(m, o, .190, .070, .048, BLANCO, 'FxSol' if i % 2 else 'FxRayo'); estrella5(m, o, .106, .046, .066, BLANCO, 'Brillo')
    for i in range(FX['Polvo']):
        chico(f'FxPolvo{i}')
        for dx, dy, dz, r in ((0, 0, 0, .080), (.072, .020, .020, .058), (-.066, .028, -.020, .056), (.010, .070, .0, .052)): bola(m, o + V(dx, dy, dz), r, lambda u, k, c, n: mz(rgb('#9aa8c4'), rgb('#f6f9ff'), lim_(.40 + .6*n[1])), n=8, jit=.03)
    for i in range(FX['Zeta']): chico(f'FxZeta{i}'); m.caja(o + V(0, .062, 0), X, Y, Z, (.060, .016, .014), BLANCO); m.caja(o - V(0, .062, 0), X, Y, Z, (.060, .016, .014), BLANCO); d = uni(V(.092, .108, 0)); m.caja(o, d, uni(cruz(Z, d)), Z, (.072, .016, .0138), BLANCO)
    for i in range(FX['Sudor']): chico(f'FxSudor{i}'); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=7, p=2) for y, r in ((-.030, .007), (-.021, .021), (0, .025), (.021, .015), (.045, .001))], [rgb('#4d8fe0'), rgb('#a9d4ff')], 'Seda', jit=.02)
    for i in range(FX['Brillo']):
        chico(f'FxBrillo{i}')
        for k in range(4): a = math.pi*k/4; d = V(math.cos(a), math.sin(a), 0); L = .150 if k % 2 == 0 else .068; [m.mechon(o, d*s, L, .014, .010, BLANCO, BLANCO, arriba=Z, mat='Brillo', perfil=((0, 1), (1, 0)), **NADA) for s in (1, -1)]
    for i in range(FX['Nota']):
        chico(f'FxNota{i}'); mt = ('FxSol', 'FxAurora', 'FxVioleta')[i % 3]; m.gema(o + V(-.030, -.060, 0), Z, .036, .018, BLANCO, mt, n=9, aplana=.8, jit=0); m.tubo([o + V(.0, -.055, 0), o + V(.0, .075, 0)], [.008, .008], BLANCO, mt, n=5, jit=0)
        if i % 2: m.gema(o + V(.060, -.045, 0), Z, .036, .018, BLANCO, mt, n=9, aplana=.8, jit=0); m.tubo([o + V(.090, -.040, 0), o + V(.090, .090, 0)], [.008, .008], BLANCO, mt, n=5, jit=0); m.caja(o + V(.045, .082, 0), uni(V(1, .16, 0)), uni(V(-.16, 1, 0)), Z, (.052, .013, .010), BLANCO, mt, b=.2, jit=0)
        else: m.tubo([o + V(0, .075, 0), o + V(.030, .055, 0), o + V(.045, .025, 0), o + V(.038, .0, 0)], [.012, .012, .009, .002], BLANCO, mt, n=5, jit=0)
    for i in range(FX['Chispa']):
        chico(f'FxChispa{i}'); k = .7 + .3*(i % 3)
        for e in (Y, X*.55): m.loft([ovalo(o + e*v*k, *marco(uni(e)), r*k, r*k*.5, n=4, p=2) for v, r in ((-.120, .002), (0, .028), (.120, .002))], BLANCO, ('FxRayo', 'Brillo', 'FxSol')[i % 3], **NADA)
    for i in range(FX['Trozo']): chico(f'FxTrozo{i}'); k = .058 + .022*(i % 4); bola(m, o, (k, k*.8, k*.9), piedra, 'Pelo', n=6, jit=.10, eje=uni(V(.3, 1, .2)))
    for i in range(FX['Onda']):
        nm = f'FxOnda{i}'; piso(nm); mt = ('FxSol', 'FxRayo', 'FxAurora')[i]; aro(m, V(0, .030, 0), Y, 1.0, .026, BLANCO, mt, n=44, n2=5, arriba=Z); aro(m, V(0, .020, 0), Y, .86, .012, BLANCO, mt, n=40, n2=4, arriba=Z)
        for k in range(30): a = TAU*k/30; d = V(math.sin(a), 0, math.cos(a)); m.mechon(d*1.0, uni(Y + d*.5), .130 + .06*(k % 3), .050, .034, PI2, PI0, arriba=d, perfil=((0, .8), (.4, 1), (1, .05)), jit=.05) if i != 1 else lazo(m, [d*1.0, d*1.05 + Y*.07 + cruz(Y, d)*.04, d*1.02 + Y*.14 - cruz(Y, d)*.03, d*1.10 + Y*(.20 + .06*(k % 3))], [.016, .014, .010, .001], 'FxRayo' if k % 2 else 'Brillo', arriba=X)
    # marcas de aviso: diana, franja con flechas y abanico
    for im in range(FX['Marca']):
        piso(f'FxMarca{im}'); aro(m, V(0, .012, 0), Y, 1.0, .022, BLANCO, 'FxRojo', n=40, n2=4, arriba=Z); aro(m, V(0, .010, 0), Y, .56, .013, BLANCO, 'FxRojo', n=32, n2=4, arriba=Z); plano(m, [(.13*math.sin(a), .13*math.cos(a)) for a in np.linspace(0, TAU, 17)[:-1]], BLANCO, 'FxRojo', .011)
        for k in range(4): a = TAU*k/4; d = V(math.sin(a), 0, math.cos(a)); m.caja(d*.86 + V(0, .014, 0), uni(cruz(Y, d)), d, Y, (.030, .27, .010), BLANCO, 'FxRojo', b=.2, **NADA)
    for im in range(FX['MarcaL']):
        piso(f'FxMarcaL{im}')
        for s in (1, -1): m.caja(V(s*.50, .012, 1.6), X, Y, Z, (.020, .008, 1.6), BLANCO, 'FxRojo', b=.2, **NADA)
        for k in range(6):
            for s in (1, -1): d = uni(V(-s*1, 0, .72)); m.caja(V(s*.16, .012, .22 + .52*k), d, Y, uni(cruz(d, Y)), (.21, .008, .042), BLANCO, 'FxRojo', b=.2, **NADA)
    piso('FxMarcaC'); A = math.radians(52)
    for r, g in ((1.0, .012), (.66, .008), (.33, .008)): lazo(m, [V(math.sin(a)*r, .012, math.cos(a)*r) for a in np.linspace(-A, A, 19)], g, 'FxRojo')
    for s in (1, -1): lazo(m, [V(math.sin(s*A)*r, .012, math.cos(s*A)*r) for r in (.12, .5, 1.0)], .012, 'FxRojo')
    for a in (-.5, 0, .5):
        for r in (.45, .78): d = V(math.sin(a), 0, math.cos(a)); q = uni(cruz(Y, d)); lazo(m, [d*r - q*.07 - d*.05, d*(r + .03), d*r + q*.07 - d*.05], .011, 'FxRojo')
    piso('FxGrieta')
    for k in range(9):
        a = TAU*k/9 + .3*math.sin(k*3.1); L = .75 + .35*((k*7) % 5)/4; P = [V(0, 0, 0)]; q = a
        for j in range(1, 5): q += .55*(-1)**(j + k)*(.6 + .2*(j % 2)); P.append(P[-1] + V(math.sin(q), 0, math.cos(q))*L/4)
        for j in range(4): p, r = P[j], P[j + 1]; d = uni(r - p); S = cruz(Y, d); w0, w1 = .050*(1 - j/4), .050*(1 - (j + 1)/4) + .002; m.cara(np.array([p + S*w0 + Y*.008, r + S*w1 + Y*.008, r - S*w1 + Y*.008, p - S*w0 + Y*.008]), Y, BLANCO, 'Sombra')
    for i in range(FX['Pluma']):
        chico(f'FxPluma{i}'); L = .15 + .03*(i % 3); c0, c1 = ((P3, P1), (P2, P0), (D2, D0))[i % 3]
        for z in (1, -1): m.mechon(o - Y*L/2, Y, L, .026, .005, c0, c1, arriba=Z*z, dobla=V(.10, 0, 0), perfil=((0, .12), (.22, .75), (.6, 1.0), (1, .05)), mat='Seda')
        m.tubo([o - Y*L*.62, o + V(.004, 0, 0), o + V(.014, L*.4, 0)], [.0030, .0030, .0008], D1, n=4, jit=0)
    for i in range(FX['Galli']): chico(f'FxGalli{i}'); gallinita(m, o)
    # ------------------------------------------------ rayos
    for i in range(FX['Rayo']): piso(f'FxRayo{i}'); az = random.Random(11 + i*7); rayo(m, V(.10*(-1)**i, 3.5, -.10), V(0, .02, 0), .050, .034, az, 7)
    for i in range(FX['RayoL']): piso(f'FxRayoL{i}'); az = random.Random(50 + i); rayo(m, V(0, .06, 0), V(0, .06, 1.0), .024, .020, az, 5, n=4)
    for i in range(FX['Descarga']):
        chico(f'FxDescarga{i}'); az = random.Random(i + 3); bola(m, o, .085, BLANCO, 'Brillo', n=8, **NADA)
        for k in range(9): d = uni(V(az.gauss(0, 1), az.gauss(0, 1)*.8 + .2, az.gauss(0, 1))); P = quebrado(o + d*.05, o + d*(.34 + .10*(k % 3)), az, n=2); lazo(m, P, [.030, .026, .020, .012, .001], ('FxRayo', 'Brillo', 'FxRayo', 'FxVioleta')[k % 4], arriba=X if abs(d[1]) > .8 else Y)
        for k in range(8): d = uni(V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1))); m.mechon(o + d*.05, d, .22 + .08*(k % 2), .030, .022, BLANCO, BLANCO, arriba=X if abs(d[1]) > .8 else Y, mat='FxRayo', perfil=((0, .5), (.25, 1), (1, 0)), **NADA)
    for i in range(FX['Nube']):          # nubes de tormenta, moradas abajo
        chico(f'FxNube{i}'); az = random.Random(90 + i)
        for k in range(13): a = 2.4*k; r = .34*math.sqrt(k/13); bola(m, o + V(math.sin(a)*r*1.7, .05*math.cos(k*1.7) + .10*(1 - r/.34), math.cos(a)*r), .15 + .06*az.random() - .10*r, lambda u, kk, c, n: mz(rgb('#322a5e'), rgb('#c8cfee'), lim_(.30 + .70*n[1])), n=9, jit=.02)
    fisicos(m); magicos(m); final(m)

def gallinita(m, o, k=1.0):
    q = lambda x, y, z: o + V(x, y, z)*k
    m.loft([ovalo(q(0, y, z), X, uni(V(0, 1, 0)), w*k, h*k, h*k, n=9, p=2.1) for z, y, w, h in ((-.085, .022, .010, .012), (-.060, .012, .036, .036), (-.015, .0, .050, .046), (.030, .006, .040, .040), (.055, .014, .016, .018))], lambda u, kk, c, n: mz(W2, W0, lim_(.5 + .5*n[1])), jit=.03)
    [m.mechon(q(.010*i, .014, -.070), uni(V(.25*i, .9, -.7)), .060*k, .018*k, .008*k, W1, W0, arriba=uni(V(0, .5, .8)), perfil=CORTO) for i in (-1, 0, 1)]
    bola(m, q(0, .058, .042), .030*k, W0, n=9); m.mechon(q(0, .056, .066), uni(V(0, -.15, 1)), .028*k, .010*k, .010*k, Y1, Y2, perfil=((0, 1), (1, 0)), mat='Pico'); [bola(m, q(0, .088 - .004*abs(i), .042 + .013*i), .011*k, R1, 'Seda', n=6) for i in (-1, 0, 1)]; m.gema(q(0, .036, .066), uni(V(0, -1, .3)), .008*k, .012*k, R1, 'Seda', n=6)
    for s in (1, -1): m.gema(q(s*.022, .064, .058), uni(V(s, .2, .8)), .0062*k, .002*k, NEGRO, 'Seda', n=7); m.mechon(q(s*.044, .012, .016), uni(V(s*.2, -.2, -1)), .066*k, .026*k, .010*k, W2, W0, arriba=X*s, perfil=REDONDA); m.tubo([q(s*.018, -.036, 0), q(s*.018, -.070, .004), q(s*.018, -.072, .022)], [.0045*k]*3, Y2, 'Pico', n=4)


def aguila_luz(m, nm, c, mt, k=1.0, mt2='Brillo'):
    """Águila de luz que vuela hacia +z: cuerpo y dos alas que baten."""
    q = lambda x, y, z: c + V(x, y, z)*k; m.pieza(nm, c, RAIZ_P, escala=.002)
    m.loft([ovalo(q(0, y, z), X, Y, w*k, h*k, h*k, n=9, p=2.1) for z, y, w, h in ((-.34, .0, .012, .008), (-.20, .0, .055, .045), (.0, .0, .085, .075), (.16, .02, .066, .062), (.24, .045, .050, .050), (.31, .050, .050, .048), (.36, .045, .024, .026))], BLANCO, mt, **NADA); m.mechon(q(0, .042, .345), uni(V(0, -.25, 1)), .080*k, .020*k, .022*k, BLANCO, BLANCO, mat='FxSol', dobla=V(0, -.6, 0), perfil=((0, 1), (.5, .7), (1, 0)), **NADA)
    for i in range(5): f = (i - 2)/2; m.mechon(q(f*.02, 0, -.18), uni(V(f*.45, 0, -1)), .26*k, .034*k, .012*k, BLANCO, BLANCO, mat=mt, perfil=PLUMA, **NADA)
    for s in (1, -1): m.gema(q(s*.040, .062, .315), uni(V(s, .3, .4)), .013*k, .006*k, BLANCO, mt2, n=6, jit=0); m.mechon(q(s*.030, .085, .27), uni(V(s*.25, .8, -.7)), .11*k, .020*k, .010*k, BLANCO, BLANCO, arriba=X*s, mat=mt2, perfil=CORTO, **NADA)
    for l, s in (('D', 1), ('I', -1)):
        b = q(s*.055, .03, .06); m.pieza(nm + l, b, nm); lazo(m, [b, b + V(s*.24, .02, .07)*k, b + V(s*.44, .0, .03)*k], [.034*k, .028*k, .018*k], mt2, arriba=Z)
        for i in range(9): u = i/8; p = b + V(s*(.06 + .37*u), .012*math.sin(math.pi*u), .06*math.sin(math.pi*min(1, u*1.4)))*k; a = math.radians(4 + 78*u**1.5); m.mechon(p, uni(V(s*math.sin(a), 0, -math.cos(a))), (.24 + .16*u)*k, .036*k, .010*k, BLANCO, BLANCO, mat=mt if i % 3 else 'FxVioleta', arriba=Y, perfil=((0, .6), (.4, 1), (.75, .6), (1, 0)), **NADA)

def fisicos(m):
    o = O_; chico = lambda n, p=o: m.pieza(n, p, RAIZ_P, escala=.002)
    for i in range(FX['Filo']):          # la estocada: aguja de luz con aletas, hacia +z
        chico(f'FxFilo{i}'); m.loft([ovalo(o + Z*z, X, Y, r, r, n=8, p=2) for z, r in ((-.70, .001), (-.35, .020), (.0, .034), (.22, .020), (.34, .001))], BLANCO, 'Brillo', **NADA)
        for k in range(5): a = TAU*k/5 + .4*i; d = V(math.sin(a), math.cos(a), 0); m.mechon(o + d*.030 - Z*(.55 - .07*k), uni(Z + d*.06), .78, .022, .014, BLANCO, BLANCO, arriba=d, mat=('FxRayo', 'FxSol')[k % 2], perfil=((0, .1), (.55, 1), (1, 0)), **NADA)
    for i in range(FX['Media']):          # medialuna acostada, radio 1, de -100 a +20 grados: gira con la lanza
        chico(f'FxMedia{i}', V(0, .5, 0)); N = 26; mt = ('FxRayo', 'FxSol')[i]
        def arco(r0, r1, y0, y1, a0, a1, mm):
            A = np.linspace(math.radians(a0), math.radians(a1), N); P = []
            for a in A: u = (a - A[0])/(A[-1] - A[0]); w = u**1.4*(1 - .15*u); d = V(math.sin(a), 0, math.cos(a)); P.append([o + d*(r1 - (r1 - r0)*w) + Y*y0*w, o + d*r1, o + d*(r1 - (r1 - r0)*w) + Y*y1*w])
            for s in (1, -1): malla(m, P, BLANCO, mm, hacia=lambda c, s=s: Y*s, jit=0)
        arco(.62, 1.02, .012, -.012, -110, 8, mt); arco(.86, 1.05, .018, -.018, -84, 12, 'Brillo'); arco(.52, .60, .0, .006, -96, -10, 'FxVioleta')
    chico('FxCometa', o)          # la envuelve cuando cae: la punta en el origen, la estela hacia +y
    m.loft([ovalo(o + Y*y, X, Z, r, r, n=12, p=2) for y, r in ((-.02, .001), (.08, .12), (.34, .26), (.75, .30), (1.3, .20), (2.3, .001))], BLANCO, 'FxRayo', tapas=(False, False), hueco=True, **NADA)
    for k in range(14): a = TAU*k/14; d = V(math.sin(a), 0, math.cos(a)); m.mechon(o + d*(.10 + .05*(k % 2)) + Y*(.02 + .04*(k % 3)), uni(Y + d*(.24 + .10*(k % 2))), 1.35 + .55*(k % 3), .075, .040, BLANCO, BLANCO, arriba=d, mat=('FxRayo', 'Brillo', 'FxSol', 'FxVioleta')[k % 4], perfil=((0, .3), (.22, 1), (.6, .6), (1, 0)), **NADA)
    for i in range(FX['Viento']):          # media luna de aire, parada, que avanza hacia +z
        chico(f'FxViento{i}'); R = .62; A = np.linspace(-1.15, 1.15, 17)
        for r, w, mt in ((R, .030, 'Brillo'), (R*.86, .026, 'FxAurora'), (R*.70, .016, 'FxRayo')):
            P = [[o + V(math.sin(a)*(r + s*w*math.cos(a*1.35)), (.10*math.cos(a*2) - .06)*(-1)**i*.6, math.cos(a)*(r + s*w*math.cos(a*1.35)) - R) for s in (1, 0, -1)] for a in A]
            for q in P: q[1] = q[1] + Y*.05
            for s in (1, -1): malla(m, P, BLANCO, mt, hacia=lambda c, s=s: Y*s, jit=0)

def magicos(m):
    o = O_; piso = lambda n, p=(0, 0, 0): m.pieza(n, p, RAIZ_P, escala=.002); chico = lambda n, p=o: m.pieza(n, p, RAIZ_P, escala=.002)
    for i in range(FX['Runa']):          # círculo con glifo propio, radio .5
        piso(f'FxRuna{i}'); mt = ('FxAurora', 'FxRayo', 'FxVioleta')[i]; aro(m, V(0, .014, 0), Y, .50, .017, BLANCO, mt, n=36, n2=4, arriba=Z); aro(m, V(0, .014, 0), Y, .43, .007, BLANCO, 'Brillo', n=32, n2=4, arriba=Z); cifra(m, '135'[i], V(0, .016, 0), X, -Z, .50, .026, BLANCO, 'Brillo', n=4, aplana=.4); cifra(m, '135'[i], V(0, .012, 0), X, -Z, .52, .042, BLANCO, mt, n=4, aplana=.3)
        for k in range(12): a = TAU*k/12; d = V(math.sin(a), 0, math.cos(a)); lazo(m, [d*.53 + Y*.012, d*(.60 + .04*(k % 2)) + Y*.012], [.012, .003], mt, arriba=Y)
    for i in range(FX['Hilo']):          # un hilo del telar, 3.6 de largo en z, con su cortina de luz
        piso(f'FxHilo{i}'); L = 1.8; lazo(m, [V(0, .020, z) for z in np.linspace(-L, L, 13)], [.004] + [.013]*11 + [.004], 'FxSol'); lazo(m, [V(.012*math.sin(z*9), .024 + .010*math.cos(z*9), z) for z in np.linspace(-L, L, 41)], .0060, 'Brillo')
        for k in range(18): z = -L + .1 + .2*k; m.mechon(V(0, .02, z), uni(V(.06*(-1)**k, 1, 0)), .30 + .16*((k*7) % 3), .030, .012, BLANCO, BLANCO, arriba=X, mat=('FxSol', 'Brillo', 'FxSol', 'FxAurora')[k % 4], perfil=((0, .7), (.4, 1), (1, 0)), **NADA)
    for i in range(FX['Escu']):          # escudo de aurora parado, mira hacia +z
        chico(f'FxEscu{i}'); mt = ('FxAurora', 'FxRayo')[i % 2]; aro(m, o, Z, .26, .024, BLANCO, mt, n=26, n2=5); aro(m, o, Z, .17, .012, BLANCO, 'Brillo', n=22, n2=4); bola(m, o, (.070, .035, .070), BLANCO, 'Brillo', n=10, eje=Z, **NADA)
        for k in range(8):          # ocho gajos alternados, como el escudo de verdad
            A = [TAU*(k + u)/8 for u in (.04, .35, .65, .96)]; mk = ('FxVioleta', mt)[k % 2]
            for z in (1, -1): malla(m, [[o + V(math.sin(a)*q, math.cos(a)*q, z*.010) for a in A] for q in (.070, .160, .236)], BLANCO, mk, hacia=lambda c, z=z: Z*z, jit=0)
    for i in range(FX['Son']): chico(f'FxSon{i}'); aro(m, o, Z, .50, .020, BLANCO, ('FxSol', 'FxAurora')[i % 2], n=30, n2=4); aro(m, o - Z*.03, Z, .40, .010, BLANCO, 'Brillo', n=26, n2=4)
    for i in range(FX['Linea']): piso(f'FxLinea{i}'); [m.caja(V(0, .012, .10 + .20*k), X, Y, Z, (.015, .007, .062), BLANCO, 'FxRojo', b=.3, **NADA) for k in range(15)]          # 3 de largo hacia +z
    # el ojo que busca en el suelo y su haz
    piso('FxOjo'); aro(m, V(0, .014, 0), Y, .52, .020, BLANCO, 'FxAurora', n=40, n2=4, arriba=Z)
    for s in (1, -1): lazo(m, [V(x*.42, .016, s*.20*(1 - x*x)**.8) for x in np.linspace(-1, 1, 15)], [.004] + [.016]*13 + [.004], 'FxAurora')
    aro(m, V(0, .016, 0), Y, .135, .018, BLANCO, 'FxSol', n=22, n2=4, arriba=Z); plano(m, [(.070*math.sin(a), .070*math.cos(a)) for a in np.linspace(0, TAU, 13)[:-1]], BLANCO, 'FxRojo', .016)
    for k in range(16): a = TAU*k/16; d = V(math.sin(a), 0, math.cos(a)); lazo(m, [d*.56 + Y*.012, d*(.64 + .05*(k % 2)) + Y*.012], [.012, .002], 'FxAurora')
    piso('FxHaz'); m.loft([ovalo(V(0, y, -y*.0), X, Z, r, r, n=20, p=2) for y, r in ((.02, .52), (1.6, .30), (3.6, .06))], BLANCO, 'FxAurora', tapas=(False, False), **NADA)
    # huevo de trueno, cáscaras y el pollito
    chico('FxHuevo', o); m.loft([ovalo(o + Y*y, X, Z, r, r, n=14, p=2) for y, r in ((-.150, .030), (-.135, .080), (-.080, .128), (-.010, .140), (.070, .118), (.130, .076), (.165, .026))], lambda u, k, c, n: mz(T2, W0, lim_(.35 + .6*n[1])), 'Pico', jit=.03)
    for s in (0, 2.1, 4.2): d = V(math.sin(s), 0, math.cos(s)); q = uni(cruz(Y, d)); lazo(m, [o + d*r + q*x + Y*y for x, y, r in ((.03, .11, .096), (-.02, .05, .132), (.03, .0, .146), (-.03, -.06, .140), (.01, -.11, .108))], .0095, 'FxRayo', arriba=X)
    for i in range(FX['Casc']): chico(f'FxCasc{i}'); a = TAU*i/4; P = [o + V(math.sin(b)*r, y, math.cos(b)*r - .10) for b, r, y in ((-.7, .10, -.07), (-.3, .13, .05), (0, .12, -.02), (.35, .13, .07), (.7, .10, -.06))]; [malla(m, [P, [p*V(1, 1, 1) + V(0, -.05, .0) for p in P]], mz(T2, W0, .8 if z > 0 else .4), 'Pico', hacia=lambda c, z=z: Z*z) for z in (1, -1)]
    chico('FxPollo', o); bola(m, o, (.105, .100, .110), lambda u, k, c, n: mz(Y2, Y0, lim_(.45 + .55*n[1])), n=12, jit=.03); [m.mechon(o + uni(V(math.sin(a), .1*(-1)**i, math.cos(a)))*.085, uni(V(math.sin(a), .25*(-1)**i, math.cos(a))), .050, .026, .014, Y2, Y0, perfil=CORTO) for i, a in enumerate(np.linspace(0, TAU, 15)[:-1])]
    for s in (1, -1): p = o + V(s*.042, .036, .094); e = uni(V(s*.4, .2, 1)); m.gema(p, e, .024, .008, NEGRO, 'Seda', n=10); m.gema(p + e*.008 + V(-.006, .008, 0), e, .008, .002, BLANCO, 'Brillo', n=6); m.tubo([o + V(s*.040, -.090, 0), o + V(s*.040, -.130, .004), o + V(s*.040, -.132, .034)], [.008]*3, Y3, 'Pico', n=5)
    m.mechon(o + V(0, .006, .100), uni(V(0, -.1, 1)), .044, .018, .014, Y2, Y3, perfil=((0, 1), (1, 0)), mat='Pico'); lazo(m, [o + V(0, .090, 0), o + V(.030, .135, 0), o + V(-.006, .140, 0), o + V(.030, .205, 0)], [.020, .016, .016, .002], 'FxRayo', arriba=Z)
    for i, a in enumerate(np.linspace(0, TAU, 7)[:-1]): d = V(math.sin(a), .3*math.cos(3*a), math.cos(a)); lazo(m, [o + d*.125, o + d*.155 + Y*.03, o + d*.170 - Y*.01, o + d*.215 + Y*.02], [.009, .009, .007, .001], 'FxRayo', arriba=X)
    for l, s in (('A', 1), ('B', -1)): b = o + V(s*.092, .010, .0); m.pieza('FxPollo' + l, b, 'FxPollo'); [m.mechon(b, uni(V(s, .25 - .4*i, -.35)), .085 - .012*i, .028, .012, Y2, Y0, arriba=Y, perfil=REDONDA) for i in range(3)]
    for i in range(FX['Lanza']):          # lanza de luz, la punta en el origen y el asta hacia +y
        chico(f'FxLanza{i}'); mt = ('FxAurora', 'FxRayo', 'FxVioleta')[i % 3]; m.loft([ovalo(o + Y*y, X, Z, w, w*.45, n=4, p=2) for y, w in ((0, .001), (.16, .062), (.24, .070), (.36, .022))], BLANCO, 'Brillo', **NADA); m.loft([ovalo(o + Y*y, X, Z, w, w, n=6, p=2) for y, w in ((.34, .020), (1.35, .017), (1.40, .002))], BLANCO, mt, **NADA)
        for s in (1, -1): [m.mechon(o + V(s*.02, .37, 0), uni(V(s*math.cos(a), math.sin(a), 0)), .15 - .03*j, .026, .012, BLANCO, BLANCO, arriba=Z, mat=mt, perfil=CORTO, **NADA) for j, a in enumerate((.9, .4))]
        for k in range(4): a = TAU*k/4 + .4; d = V(math.sin(a), 0, math.cos(a)); m.mechon(o + d*.05 + Y*(.25 + .1*k), uni(Y + d*.03), .95 + .25*(k % 2), .018, .010, BLANCO, BLANCO, arriba=d, mat=mt, perfil=((0, .3), (.3, 1), (1, 0)), **NADA)
    for i in range(FX['Aguila']): aguila_luz(m, f'FxAguila{i}', V(0, .5, 0), ('FxAurora', 'FxRayo')[i % 2], 1.0)

def final(m):
    aguila_luz(m, 'FxAlma', V(0, .5, 0), 'FxSol', .80)
    # el puente: diez tramos de un arco que sube hacia atrás y a la izquierda del que mira; siete cintas de color
    C = ['FxRojo', 'FxSol', 'FxAurora', 'FxRayo', 'FxVioleta']; f = lambda u: V(-.55 - 1.7*u, .02 + 3.6*math.sin(u*math.pi*.5)**1.05, -.55 - 2.6*u); m.puente = f
    for i in range(FX['Puente']):
        a, b = i/FX['Puente'], (i + 1)/FX['Puente']; p = f((a + b)/2); m.pieza(f'FxPuente{i}', p, RAIZ_P, escala=.002); d = uni(f(b) - f(a)); lat = uni(cruz(Y, d)); n = uni(cruz(d, lat))
        for k, mt in enumerate(C):
            x0, x1 = -.40 + .16*k + .012, -.40 + .16*(k + 1) - .012; G = [[f(u) + lat*x + n*(.025*math.sin(u*40 + k)) for x in (x0, (x0 + x1)/2, x1)] for u in (a, (a + b)/2, b + .004)]
            for s in (1, -1): malla(m, G, BLANCO, mt, hacia=lambda c, s=s: n*s, jit=0)
        for s in (1, -1): lazo(m, [f(u) + lat*s*.425 + n*.02 for u in (a, (a + b)/2, b)], .016, 'Brillo', arriba=n)
