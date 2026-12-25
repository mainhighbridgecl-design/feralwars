"""Zorrillo Granadero (compañero del Lince Comando), hecho desde cero: el soldado que todos quieren lejos.

Quién es: el mejor granadero del campamento. En la pelea nadie se le acerca porque su olor tumba a cualquiera, y en el casino por lo mismo.
Se baña tres veces al día, se echa colonia, y en cada comida guarda el puesto de al lado por si alguien se sienta. En la red del casco lleva
una margarita que se marchita cada vez que se le escapa el olor, y revive cuando alguien lo trata bien: es su estado de ánimo.
La única que nunca se ha ido es Mechita, una chinche hedionda que le carga las granadas; a ella le encanta como huele.

Lo que lleva: casco de acero con red, uniforme de campaña caqui con un botón de menos, bandolera con una granada de cada color (el color dice
el estado que pone), lanzagranadas de tambor «Margarita», máscara de gas y otra chiquita para prestarle a un amigo, colonia, jabón con
cordel, pala de trinchera, polainas y botas. Y la cola: si la levanta entera, corre.

Se modela parado, en bloques (mide 1,24 hasta el casco y 1,46 con la cola). Piezas rígidas con su punto de giro. Ejes: y arriba, +z adelante;
«D» es +x. Lo que empieza con Fx son efectos que esperan escondidos (escala 0,002).

    zorrillo.py          el modelo                          zorrillo_tabla.py    los ataques: daño, estado y cómo se esquivan
    zorrillo_cuerpo.py   guardia, caras y compañeros        zorrillo_fx.py       granadas, nubes, charcos y señales
    zorrillo_clips.py    esperas, paseos y emociones        zorrillo_ataques.py  la pelea (él y el recluta, a la vez)
    zorrillo_campo.py    el polígono de tiro                zorrillo_video.py, zorrillo_sonido.py, zorrillo_lamina.py

Uso: python3 herramientas/zorrillo.py [salida.glb] [Clip,Clip...|-]     («-» = sin animaciones; por defecto arte3d/pruebas/zorrillo/Zorrillo_granadero.glb)
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from escultura import *
from raton_ladron import bola, aro, disco, costura

class Masa(Masa):
    """La misma de escultura.py, pero deja de avanzar los rayos apenas todos tocaron la piel."""
    def rayo(s, O, D, lejos=.9, sube=0.0):
        O, D = np.asarray(O, float), np.asarray(D, float); O, D = np.broadcast_arrays(O, D); D = D/np.linalg.norm(D, axis=-1, keepdims=True); t = np.full(D.shape[:-1], float(lejos))
        for _ in range(70):
            d = s(O + D*t[..., None]) - sube; t = np.maximum(0.0, t - d*.88)
            if np.abs(d).max() < 4e-5: break
        return O + D*t[..., None]

_malla = malla
def malla(m, P, col, mat='Pelo', **k): _malla(m, P, col, mat, **k)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SALIDA = os.path.join(RAIZ, 'arte3d/pruebas/zorrillo/Zorrillo_granadero.glb')
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

N0, N1, N2, N3 = (rgb(c) for c in ('#776b8c', '#4d4460', '#322c42', '#1f1a2b'))                    # pelo negro (con forma: nunca negro puro)
W0, W1, W2 = (rgb(c) for c in ('#fffaf0', '#ece5ee', '#beb3cc'))                                  # la franja
G0, G1 = rgb('#b3a7c4'), rgb('#8b7fa0')                                                          # hocico y ojeras
K0, K1, K2, K3, K4 = (rgb(c) for c in ('#e6cf98', '#cbad6c', '#a98a4d', '#7d6335', '#514023'))     # uniforme caqui
D0, D1, D2, D3 = (rgb(c) for c in ('#d9c493', '#a07f4e', '#6b5030', '#c08a58'))                   # camuflaje de tierra
C0, C1, C2, C3 = (rgb(c) for c in ('#a8b07e', '#7f8a58', '#5c6640', '#3c442b'))                   # acero pintado del casco
L0, L1, L2, L3 = (rgb(c) for c in ('#c98a55', '#96603a', '#643d22', '#3a2213'))                   # cuero
B0, B1, B2, B3 = (rgb(c) for c in ('#7a5a42', '#553c2c', '#38271d', '#1e1511'))                   # botas y goma
S0, S1, S2, S3, S4 = (rgb(c) for c in ('#f2f5f8', '#b9c2cc', '#7d8894', '#4a535f', '#2a3039'))     # acero
O0, O1, O2 = (rgb(c) for c in ('#ffe79a', '#f5b93a', '#b9751c'))                                 # latón
M0, M1 = rgb('#b98656'), rgb('#7c5230')                                                          # madera
R0, R1, R2 = (rgb(c) for c in ('#ff8a3c', '#f2641e', '#b63f0c'))                                 # naranjo de peligro
H0, H1, H2 = (rgb(c) for c in ('#fff8ea', '#e9dcc0', '#bda98a'))                                 # tela blanca y papel
# el color de cada granada es el estado que pone
VERDE, MORA, YEMA, AJI, CELE, MINA = ((rgb(a), rgb(b), rgb(c)) for a, b, c in (('#c6f26a', '#7ed63a', '#3c8c1c'), ('#dcb4ff', '#a86be8', '#6a35a8'), ('#ffe98a', '#f2c22e', '#b8820f'), ('#ff8a5a', '#f0341e', '#94130a'), ('#b9dbf7', '#6fa3d8', '#3c669c'), ('#b8f6ff', '#5fd2e6', '#24788c')))
ROSA, ROSA2, ROSA3 = (rgb(c) for c in ('#ffb0bd', '#f5808f', '#c04e63'))
BOCA, BOCA2, LEN, LEN2, NEGRO, BLANCO, ESCL, ESCL2 = (rgb(c) for c in ('#5a0f24', '#b03a50', '#ff8fa0', '#dd5a72', '#120c14', '#ffffff', '#fffef6', '#e6dcec'))
IR = tuple(rgb(c) for c in ('#f0c8ff', '#c078f4', '#8038cc', '#3a1468'))                          # iris violeta

def lim_(x): return min(1.0, max(0.0, x))
def esp(p, s): return V(p[0]*s, p[1], p[2])
def simetrico(L): return [-q for q in L[:0:-1]] + list(L)
def materiales(m):
    m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Tela', (.5, .5, .5), rug=.95); m.material('Cuero', (.5, .5, .5), rug=.6); m.material('Goma', (.5, .5, .5), rug=.5); m.material('Tinta', (.10, .10, .10), rug=.35)
    m.material('Metal', (.60, .60, .62), met=.40, rug=.30); m.material('Oro', (.60, .58, .54), met=.36, rug=.34); m.material('Ojo', (.42, .42, .42), emis=(.26, .25, .25), fuerza=1.0, rug=.3); m.material('Iris', (.30, .16, .40), emis=(.24, .10, .36), fuerza=1.0, rug=.3)
    m.material('Brillo', (.05, .05, .05), emis=(1.0, 1.0, 1.0), fuerza=1.15, rug=.4); m.material('Humo', (.44, .44, .44), emis=(.20, .19, .17), rug=1.0)
    E = lambda n, c, f=1.0: m.material(n, tuple(.05*x + .008 for x in c), emis=c, fuerza=f, rug=.7)
    E('FxRojo', (1.0, .060, .040), 1.1); E('FxNaranja', (1.0, .36, .05), 1.1); E('FxSol', (1.0, .76, .18), 1.1); E('FxVerde', (.34, 1.0, .10), 1.0); E('FxAgua', (.20, .66, 1.0), 1.0); E('FxRosa', (1.0, .22, .42), 1.05); E('FxLila', (.62, .26, 1.0), 1.05)

# ------------------------------------------------------------------------------ colores que dependen del lugar
def negro(c, n, sem=0, luz=0.0):
    f = .5 + .5*float(n[1]); r = ruido(c, 21, 3 + sem); b = mz(N3, N2, lim_(f*1.6)); b = mz(b, N1, lim_((f - .42)*1.25 + .22*(r - .5))); return mz(b, N0, lim_(luz + .20*(r > .72)))
def blanco(c, n, sem=0): f = .5 + .5*float(n[1]); return mz(mz(W2, W1, lim_(f*2.1)), W0, lim_(f*1.5 - .25 + .3*(ruido(c, 23, sem) - .5)))
def caqui(c, n, u=0, v=0):
    f = min(1, max(0, .52 + .48*float(n[1]))); b = mz(K3, K2, f*2) if f < .5 else mz(K2, K1, (f - .5)*2); r = ruido(c, 14, 3); return mz(b, K0, .26) if r > .70 else (mz(b, K4, .22) if r < .25 else b)
def tierra(c, n=None, u=0, v=0):
    a, b = ruido(c, 11, 4), ruido(c, 14, 9); q = D2 if a > .64 else (D1 if b > .55 else (D3 if b < .22 else D0)); f = 1.0 if n is None else .84 + .18*float(n[1]); return q*f
def acero(c, n, u=0, v=0):
    f = .5 + .5*float(n[1]); r = ruido(c, 12, 6); b = mz(C2, C1, f); return mz(b, C3, .55) if r > .68 else (mz(b, C0, .40) if r < .30 else b)

def letras():
    """Los trazos de las letras que lleva escritas, con las que le faltaban al abecedario de los otros."""
    from shinobi import TRAZOS
    from comando_fx import TRAZOS_
    TRAZOS_(); TRAZOS.update({'G': [[(.90, .82), (.62, 1.0), (.25, .92), (.05, .60), (.05, .36), (.25, .06), (.62, 0), (.90, .18), (.90, .48), (.56, .48)]], 'V': [[(.02, 1.0), (.50, 0), (.98, 1.0)]], 'D': [[(.10, 0), (.10, 1.0), (.52, 1.0), (.90, .74), (.90, .26), (.52, 0), (.10, 0)]], 'N': [[(.08, 0), (.08, 1.0)], [(.08, 1.0), (.92, 0)], [(.92, 0), (.92, 1.0)]], 'H': [[(.10, 0), (.10, 1.0)], [(.90, 0), (.90, 1.0)], [(.10, .5), (.90, .5)]],
                              'B': [[(.10, 0), (.10, 1.0), (.58, 1.0), (.82, .80), (.58, .54), (.10, .54)], [(.58, .54), (.90, .30), (.62, 0), (.10, 0)]], 'Q': [[(.50, 1.0), (.14, .84), (.02, .50), (.14, .16), (.50, 0), (.86, .16), (.98, .50), (.86, .84), (.50, 1.0)], [(.60, .30), (.98, -.06)]], 'Z': [[(.04, 1.0), (.94, 1.0), (.04, 0), (.96, 0)]], 'J': [[(.80, 1.0), (.80, .26), (.52, 0), (.20, .06), (.08, .28)]]}); return TRAZOS
def escribe(m, punto, texto, alto, ancho, paso, r, col, mat='Tinta', n=4):
    """Letras de tubo sobre cualquier superficie: punto(x, y) da el lugar."""
    T = letras(); x = -paso*(len(texto) - 1)/2
    for q in texto:
        if q != ' ': [m.tubo([punto(x + (a - .5)*ancho, (b - .5)*alto) for a, b in L], [r]*len(L), col, mat, n=n, jit=0) for L in T[q]]
        x += paso

# ------------------------------------------------------------------------------ cabeza (se modela en su medida y al final se agranda desde el cuello)
CUE, KC = V(0, .835, -.005), 1.17
HC = V(0, .960, .020); TOE = 12.0; RO = .075; EC = {'D': V(.085, .998, .104), 'I': V(-.085, .998, .104)}
CAB = Masa(elip((0, .980, -.006), (.186, .164, .172)), (elip((.100, .914, .056), (.090, .076, .092)), .07), (elip((-.100, .914, .056), (.090, .076, .092)), .07), (cono((0, .926, .100), (0, .903, .252), .084, .044), .075))
def grande(p): return CUE + (np.asarray(p, float) - CUE)*KC
def boca_el(az): return -17.5 + 3.5*(min(abs(az), 60)/60)**1.8
def cara_(az, el, sube_=0.0): return CAB.desde(HC, az, el, sube_)
def franja(q):
    """Medio ancho de la franja blanca: angosta en el hocico, ancha en la frente."""
    return float(np.interp(q[1] - .55*max(0, q[2] - .14), (-.10, -.02, .05, .12, .20), (.006, .014, .024, .044, .060)))
def color_cara(c, n, u=0, v=0):
    q = c - HC; ax = abs(q[0]); b = negro(c, n)
    if q[2] < -.01:                                                            # nuca: gorra blanca que se parte en dos
        k = lim_((.125 - ax)/.012)*lim_((q[1] + .10)/.02); return mz(b, blanco(c, n), k)
    hoc = lim_((q[2] - .13)/.05)*lim_((-.018 - q[1])/.03); b = mz(b, G1 if n[1] > -.2 else N0, .75*hoc)          # hocico más claro
    for l in 'DI':
        d = np.linalg.norm((c - EC[l])[:2]*np.array([1.0, 1.08])); b = mz(b, N0, .8*lim_((.089 - d)/.008))        # ojeras
    return mz(b, blanco(c, n), lim_((franja(q) - ax)/.005)) if q[2] > .0 else b

def cabeza(m):
    m.pieza('Cuello', (0, .770, -.005), 'Pecho'); G = np.array([[V(0, y, z) + V(math.sin(a)*w, 0, math.cos(a)*w*.95) for a in (TAU*j/18 for j in range(18))] for y, z, w in ((.735, -.012, .104), (.780, -.008, .098), (.830, 0, .092), (.885, .004, .094))]); malla(m, G, lambda c, n, u, v: blanco(c, n) if c[2] < -.02 and abs(c[0]) < .07 else negro(c, n), 'Pelo', cv=True, ref=(0, .8, 0))
    m.pieza('Cabeza', tuple(CUE), 'Cuello'); az = simetrico([0, 3, 6, 9, 13, 18, 24, 31, 39, 48, 60, 72, 86, 102, 118, 134, 150, 166]) + [180]
    lo = lambda a: boca_el(a) if abs(a) <= 60 else boca_el(60) - 50*suave((abs(a) - 60)/26); fr = (0, .05, .11, .18, .26, .34, .43, .53, .64, .76, .88, 1.0)
    P = np.array([[cara_(a, lo(a) + (88 - lo(a))*f) for a in az] for f in fr]); malla(m, P, color_cara, cv=True, ref=HC, jit=.03)
    # paladar, labio y dientes de arriba (le falta uno)
    bo = np.array([cara_(a, boca_el(a), -.003) for a in np.linspace(-58, 58, 21)]); ce = V(0, .905, .010); malla(m, np.array([bo*(1 - f) + (ce + V(0, .012*math.sin(math.pi*f), 0))*f for f in (0, .18, .5, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.8)), ref=lambda c: -Y, jit=.03)
    m.tubo([cara_(a, boca_el(a) + .2, .0005) for a in np.linspace(-56, 56, 23)], [.002] + [.0042]*21 + [.002], N3, 'Pelo', n=5, jit=.02)
    for x, L, r in ((11, .026, .0085), (-11, .026, .0085), (4, .012, .0062), (17, .012, .0055), (-17, .012, .0055)): p = cara_(x, boca_el(x) + 1.0, -.006); m.mechon(p, uni(V(0, -1, .10)), L, r, r*.8, H0, BLANCO, arriba=Z, perfil=((0, 1), (.45, .85), (.8, .45), (1, 0)), quilla=1, mat='Pelo')
    # hocico: dos almohadillas con bigotes, y la nariz rosada
    for s, l in ((1, 'D'), (-1, 'I')):
        c = V(s*.029, .893, .262); m.pieza('Hocico' + l, c, 'Cabeza'); bola(m, c, (.033, .024, .030), lambda u, k, q, n: mz(G1, G0, lim_(.6 + .6*float(n[1]))), 'Pelo', n=11, filas=(-.97, -.78, -.35, .1, .55, .86, .985)); [m.gema(c + uni(V(s*x, y, .8))*np.array([.033, .024, .030])*1.02, uni(V(s*x, y, .8)), .0034, .0020, N2, 'Pelo', n=5) for x, y in ((.45, .2), (.85, .05), (.6, -.4))]
        for i, (e, L) in enumerate(((.34, .150), (.04, .170), (-.24, .140))): q = c + V(s*.022, .006 - .008*i, .006); m.tubo([q, q + V(s*L*.45, e*L*.45 + .010, .006), q + V(s*L, e*L - .014, -.040)], [.0022, .0016, .0004], W1, 'Pelo', n=4, jit=0)
    c = V(0, .925, .293); m.pieza('Nariz', c - Z*.012, 'Cabeza'); bola(m, c, (.027, .0205, .020), lambda u, k, q, n: ROSA if n[1] > .35 else (ROSA2 if n[1] > -.45 else ROSA3), 'Goma', n=11, filas=(-.96, -.70, -.2, .35, .75, .96)); [m.gema(c + V(s*.0125, -.0075, .0165), uni(V(s*.7, -.35, 1)), .0050, .002, ROSA3*.5, 'Goma', n=6) for s in (1, -1)]; m.gema(c + V(-.009, .0125, .0125), uni(V(-.3, .7, .7)), .0055, .002, BLANCO, 'Brillo', n=6); m.en('Cabeza'); m.tubo([V(0, .908, .300), V(0, .894, .296), V(0, .884, .288)], [.0024, .0030, .0024], N3, 'Pelo', n=5)
    mandibula(m); ojos(m); orejas(m); pelambre(m); casco(m)

def mandibula(m):
    m.pieza('Mandibula', (0, .892, .020), 'Cabeza'); az = simetrico([0, 5, 10, 16, 23, 32, 43, 56]); fr = (0, .08, .22, .45, .75, 1.0)
    malla(m, np.array([[cara_(a, boca_el(a) - 1.2 + (-76 - boca_el(a))*f, -.002) for a in az] for f in fr]), lambda c, n, u, v: mz(G1, G0, .5 + .5*float(n[1])) if u < .35 and abs(v - .5) < .36 else negro(c, n), 'Pelo', ref=HC, jit=.03)
    m.tubo([cara_(a, boca_el(a) - 2.4, -.001) for a in np.linspace(-54, 54, 21)], [.002] + [.0046]*19 + [.002], N3, 'Pelo', n=5, jit=.02)
    bo = np.array([cara_(a, boca_el(a) - 1.4, -.004) for a in np.linspace(-55, 55, 21)]); ce = V(0, .892, .015); malla(m, np.array([bo*(1 - f) + (ce - V(0, .024*math.sin(math.pi*f), 0))*f for f in (0, .16, .5, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.6)), ref=lambda c: Y, jit=.03)
    [m.mechon(cara_(x, boca_el(x) - 2, -.007), (0, 1, .05), L, .0056, .0048, H0, BLANCO, arriba=Z, quilla=1, mat='Pelo') for x, L in ((8, .018), (-8, .018), (2.6, .010), (-2.6, .010))]
    for x, L, g in ((0, .052, 0), (.014, .044, .25), (-.014, .044, -.25), (.028, .034, .45), (-.028, .034, -.45)): m.mechon(V(x, .868 - abs(x)*.2, .215 - abs(x)*.6), uni(V(g, -1, .10)), L, .014, .010, W1, W0, arriba=Z, dobla=(0, 0, -.25), mat='Pelo')          # chivita blanca
    m.pieza('Lengua', (0, .890, .090), 'Mandibula'); q = lambda z, a, h, y: ovalo((0, y, z), X, Y, a, h, h*.7, n=10, fase=.5, p=2.4); m.loft([q(.075, .024, .008, .884), q(.130, .034, .011, .880), q(.190, .034, .011, .876), q(.230, .026, .009, .873), q(.246, .013, .006, .871)], lambda u, k, c, n: LEN if n[1] > .3 else LEN2, 'Goma')
    for s, l in ((1, 'D'), (-1, 'I')):
        p = cara_(s*53, boca_el(53) + .5, .002); m.pieza('Comisura' + l, p, 'Cabeza'); n = CAB.normal(p); d = uni(V(s*.35, 0, -1) - n*np.dot(V(s*.35, 0, -1), n)); m.tubo([p - d*.010, p + d*.010, p + d*.022 + Y*.003, p + d*.030 + Y*.008], [.0036, .0050, .0042, .0008], N3, 'Pelo', n=5, jit=.02)
        c = V(s*.118, .912, .090); m.pieza('Cachete' + l, c, 'Cabeza'); bola(m, c, (.044, .042, .046), lambda u, k, q, n: negro(q, n, luz=.16), 'Pelo', n=10)

def corazon_(): return [(16*math.sin(t)**3, 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)) for t in (TAU*j/22 for j in range(22))]
def ojos(m):
    """Ojos grandes y redondos, violeta, con párpados y cejas blancas: se le nota todo."""
    m.ojo = {}
    def capa(c, r, f0, f1, nf, l0=-84, l1=84, nl=13): return np.array([[c + r*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for b in np.radians(np.linspace(l0, l1, nl))] for a in np.radians(np.linspace(f0, f1, nf))])
    def anillos(c, r, an, n=22): return np.array([[c + r*V(math.sin(math.radians(a))*math.cos(g), math.sin(math.radians(a))*math.sin(g), math.cos(math.radians(a))) for g in (TAU*(k + .5)/n for k in range(n))] for a in an])
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l]; m.ojo[l] = dict(c=c, s=s); I0, I1, I2, I3 = IR; m.pieza('Ojo' + l, c, 'Cabeza'); m.pieza('Globo' + l, c, 'Ojo' + l); P = anillos(c, RO, (.4, 12, 22, 30, 36, 40, 56, 74, 100, 140, 179)); cols = (I0, I0, I1, I2, I3)
        for i in range(10): malla(m, P[i:i + 2], (lambda q, i=i: (lambda p, n, u, v: mz(mz(q, I0, .55*lim_((c[1] - p[1])/.03)), I2, .35*(int(v*22) % 2 == 0)*(i in (2, 3))) if q is not I3 else I3))(cols[i]) if i < 5 else (ESCL if i < 7 else ESCL2), 'Iris' if i < 5 else 'Ojo', cv=True, ref=c, jit=.04 if i < 4 else .01)
        S = lambda x, y, h=0.0: c + (RO + h)*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y)))
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); f = lambda k, h: np.array([S(17*k*math.cos(g), 19*k*math.sin(g), h) for g in (TAU*(j + .5)/16 for j in range(16))]); m.loft([f(1.0, -.001), f(1.0, .0030), f(.55, .0040), f(.05, .0043)], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-15, 17, 8.2), (13, -14, 4.2), (-2, 27, 2.6)): f = lambda k, h: np.array([S(x + a*k*math.cos(t), y + a*k*math.sin(t), h) for t in (TAU*(j + .5)/9 for j in range(9))]); m.loft([f(1, .0050), f(1, .0072), f(.5, .0082)], BLANCO, 'Brillo', jit=0, jit_p=0)
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + .0085; malla(m, capa(c, r, 0, sg*150, 9), lambda p, n, u, v, sg=sg: N3 if u < .05 else (mz(G1, N1, lim_(u*2.4)) if sg > 0 else G1), 'Pelo', ref=c); malla(m, capa(c, r - .004, 0, sg*40, 3), N3, 'Pelo', ref=c, dentro=True)
            bs = np.radians(np.linspace(-86, 86, 15)); m.tubo([c + (r + .0008)*V(math.sin(b), 0, math.cos(b)) for b in bs], [.003] + [.0060 if sg > 0 else .0040]*13 + [.003], N3, 'Pelo', n=5, jit=.02)
        for a, L in ((74, .030), (62, .024)): p = S(s*a, 10, .006); m.en('Parpado' + l); b = math.radians(s*a); q = c + (RO + .009)*V(math.sin(b), 0, math.cos(b)); m.mechon(q, uni(V(s*.9, .30, .25)), L, .0050, .0030, N3, N3, arriba=Y, dobla=(0, .35, 0), mat='Pelo')          # dos pestañas
        # ceja blanca y gorda
        m.pieza('Ceja' + l, c, 'Ojo' + l); r = RO + .021; secs = []
        for x, a, w in ((-44, 42, .007), (-30, 49, .0175), (-10, 53, .0215), (12, 53, .0210), (32, 48, .0160), (50, 40, .004)): b, e = math.radians(x*s), math.radians(a); o = V(math.sin(b), math.cos(b)*math.sin(e), math.cos(b)*math.cos(e)); up = uni(V(0, math.cos(e), -math.sin(e))); secs.append(np.array([c + o*(r - .012) + up*w, c + o*(r + .009) + up*w*.35, c + o*(r + .006) - up*w*.6, c + o*(r - .012) - up*w]))
        m.loft(secs, lambda u, k, q, n: W0 if n[1] > -.1 else W2, 'Pelo', jit=.04)
        # caras dibujadas
        fr = S(0, 0); sup = lambda x, y, h=.022: S(x, y, h)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -10 + 24*math.cos(math.radians(x*2.05))) for x in np.linspace(-40, 40, 9)], [.003] + [.0085]*7 + [.003], N3, 'Pelo', n=5, jit=0)
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); [m.tubo([sup(-27*k, -27), sup(0, 0, .025), sup(27*k, 27)], [.007, .009, .007], W0, 'Pelo', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); m.loft([np.array([sup(38*math.cos(t), 38*math.sin(t), h) for t in (TAU*(j + .5)/18 for j in range(18))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0); m.tubo([sup((4 + k)*math.cos(k*.52), (4 + k)*math.sin(k*.52), .017) for k in range(31)], [.0050]*30 + [.002], IR[2], 'Pelo', n=4, jit=0)
        m.pieza('Corazon' + l, fr, 'Ojo' + l, .002); H = corazon_(); m.loft([np.array([sup(x*2.2*k, (y + 1.5)*2.2*k, h) for x, y in H]) for k, h in ((1, .006), (1, .017), (.72, .023), (.05, .025))], [ROSA3, ROSA2, ROSA], 'FxRosa', (False, True), jit=.02)
        m.pieza('Llama' + l, fr, 'Ojo' + l, .002)
        for k, mat, h in ((1.0, 'FxRojo', .013), (.66, 'FxNaranja', .018), (.36, 'FxSol', .023)): m.loft([np.array([sup(x*k, (y - 6)*k + (1 - k)*-10, h + e) for x, y in ((-24, -22), (0, -30), (24, -22), (30, -4), (20, 10), (24, 30), (10, 18), (2, 46), (-8, 18), (-22, 32), (-20, 10), (-30, -4))]) for e in (-.004, .001)], BLANCO, mat, (False, True), jit=0)
        m.pieza('Agua' + l, c, 'Ojo' + l, .002); m.tubo([c + (RO + .012)*V(math.sin(b), -.30 - .20*math.cos(b*1.1), math.cos(b)*.92) for b in np.radians(np.linspace(-46, 46, 9))], [.003, .010, .014, .016, .017, .016, .014, .010, .003], BLANCO, 'FxAgua', n=6, jit=0, aplana=.8)

def orejas(m):
    """Redondas y chicas: salen por debajo del ala del casco."""
    m.oreja = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        b = V(s*.166, 1.022, -.030); up = uni(V(s*1.0, .60, -.10)); fr = uni(V(s*.10, -.05, 1)); fr = uni(fr - up*np.dot(fr, up)); la = np.cross(up, fr); m.pieza('Oreja' + l, b, 'Cabeza'); m.oreja[l] = dict(up=up, la=la, fr=fr); H_ = .100; an = lambda f: .052*math.sqrt(max(0, 1 - (max(0, f - .30)/.70)**2))*(.80 + .20*min(1, max(0, f)/.3)) + .002
        gs = np.radians(np.linspace(-112, 112, 13)); G = np.array([[b + up*(H_*f - .012) + la*math.sin(g)*an(f) - fr*math.cos(g)*an(f)*.50 for g in gs] for f in (-.15, .05, .25, .45, .65, .82, .94, 1.0)]); N = normales(G, b + up*H_*.4 + fr*.03); N = N*np.sign((N*(G - (b + up*H_*.4))).sum(-1, keepdims=True) + 1e-9)
        pano(m, G, N, .0085, lambda c, n, u, v: negro(c, n, luz=.1), 'Pelo', dorso=lambda c, n, u, v: mz(ROSA2, ROSA3, .5), borde=N2); [m.mechon(b + up*.012 + la*s*x + fr*.006, uni(up + fr*.35 - la*s*x*6), L, .011, .006, W1, W0, arriba=fr, mat='Pelo') for x, L in ((-.024, .056), (0, .066), (.024, .054))]

def pelambre(m):
    """Mechones: patillas negras, copete blanco aplastado por el casco y la nuca blanca."""
    for s, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Patilla' + l, V(s*.158, .930, .010), 'Cabeza')
        for a, e, L, w, blan, ox, oy in ((88, 2, .070, .030, 0, 1.0, -.45), (76, -10, .095, .034, 0, .95, -.75), (96, -12, .100, .034, 0, .9, -.85), (112, -6, .090, .032, 0, .9, -.7), (68, -24, .085, .031, 1, .70, -1.1), (86, -26, .115, .034, 1, .7, -1.15), (106, -26, .110, .034, 0, .65, -1.15), (124, -22, .095, .032, 0, .55, -1.1), (74, -38, .085, .029, 1, .45, -1.3), (96, -42, .100, .031, 0, .4, -1.3)): q = cara_(s*a, e, -.012); m.mechon(q, uni(V(s*ox, oy, .12)), L, w, .016, W1 if blan else N2, W0 if blan else N1, arriba=CAB.normal(q), dobla=(-s*.16, -.22, 0), mat='Pelo', jit=.05)
        m.en('Cabeza')
        for a, e, L in ((150, -14, .10), (168, -20, .11), (156, 6, .09), (172, 2, .10), (160, -38, .10), (176, -42, .11)): q = cara_(s*a, e, -.010); n = CAB.normal(q); m.mechon(q, uni(n*.6 + V(s*.12, -1, -.25)), L, .036, .015, W1 if a > 152 else N2, W0 if a > 152 else N1, arriba=n, mat='Pelo')
    m.pieza('Copete', cara_(0, 78, -.01), 'Cabeza')
    for i, (a, e, L, x) in enumerate(((0, 52, .080, 0), (20, 58, .075, .4), (-20, 58, .075, -.4), (0, 68, .100, .1), (60, 76, .090, .6), (-60, 76, .090, -.6), (180, 84, .100, 0), (160, 70, .090, .3), (-160, 70, .090, -.3), (180, 60, .095, 0))): q = cara_(a, e, -.010); m.mechon(q, uni(V(x, 1.0, .35 if e < 70 else -.45)), L, .032, .016, W1, W0, arriba=Z, dobla=(0, -.35, .3 if e < 70 else -.3), mat='Pelo')

EJE_C = V(0, 1.030, -.012)
def casco_p(a, f, k=1.0):
    """Superficie del casco: a = grados alrededor, f = 0 en el ala, 1 arriba."""
    g = math.radians(a); fr = .5 + .5*math.cos(g); y0 = 1.004 + .112*fr**1.5; e = f*math.pi/2; R = (.222*k, .238*k); al = 1.0 + .035*math.exp(-f*14); return V(math.sin(g)*R[0]*math.cos(e)**.86*al, y0 + (1.222 + (k - 1)*.2 - y0)*math.sin(e)**.92, -.012 + math.cos(g)*R[1]*math.cos(e)**.86*al)
def casco(m):
    """Casco de acero con red, hojitas, el barbijo suelto, un jabón y una margarita en la correa."""
    m.pieza('Casco', V(0, 1.075, -.012), 'Cabeza'); n_ = 30; A = [360*k/n_ for k in range(n_)]; fs = (0, .035, .10, .22, .36, .50, .64, .78, .90, .975)
    P = np.array([[casco_p(a, f) for a in A] for f in fs]); malla(m, P, acero, 'Tela', cv=True, ref=EJE_C, jit=.05); m.cara(P[-1][::-1] if Modelo._normal(P[-1])[1] < 0 else P[-1], Y, C1, 'Tela'); Q = np.array([[casco_p(a, f, .94) for a in A] for f in (0, .2, .5, .8)]); malla(m, Q, L3, 'Cuero', cv=True, ref=EJE_C, dentro=True); m.cara(Q[-1] if Modelo._normal(Q[-1])[1] < 0 else Q[-1][::-1], -Y, L3, 'Cuero')
    m.tubo([casco_p(a, 0) for a in A + [360]], [.0085]*(n_ + 1), C3, 'Metal', n=6, tapas=(False, False))
    fuera = lambda a, f, h: casco_p(a, f) + uni(casco_p(a, f) - EJE_C)*h          # la red
    for i in range(18): m.tubo([fuera(360*i/18 + 58*f, .04 + .86*f, .0035) for f in np.linspace(0, 1, 9)], [.0026]*9, K3, 'Tela', n=4, tapas=(False, False)); m.tubo([fuera(360*i/18 - 58*f, .04 + .86*f, .0050) for f in np.linspace(0, 1, 9)], [.0026]*9, K2, 'Tela', n=4, tapas=(False, False))
    banda(m, [fuera(a, .16, .007) for a in A + [360]], [uni(casco_p(a, .16) - EJE_C) for a in A + [360]], .0135, .0040, lambda u, k, c, n: K3, 'Tela', tapas=(False, False))
    for a, f, g in ((150, .20, .6), (164, .22, -.5), (-150, .20, .3), (96, .20, .8), (108, .19, -.3), (-112, .20, -.7), (-34, .19, .5)):          # ramitas metidas en la correa
        p = fuera(a, f, .010); o = uni(p - EJE_C); t = uni(np.cross(Y, o)); [m.mechon(p, uni(o*.45 + Y*(.9 - .5*abs(q)) + t*(g + q)), .070 - .012*abs(q), .018, .004, C2, rgb('#9fb35a') if q else rgb('#7f9a44'), arriba=o, mat='Tela') for q in (0, .7, -.7)]
    p = fuera(66, .17, .016); o = uni(p - EJE_C); t = uni(np.cross(Y, o)); u = np.cross(o, t); m.caja(p, t, u, o, (.030, .019, .012), rgb('#ffd3e2'), 'Goma', b=.5); m.caja(p + o*.011, t, u, o, (.018, .010, .003), rgb('#ffb2cc'), 'Goma', b=.4)          # el jabón en la correa
    for s, l in ((1, 'D'), (-1, 'I')):                                                                                                                                # barbijo suelto
        p = casco_p(s*78, 0) + V(-s*.006, -.004, 0); m.pieza('Barbijo' + l, p, 'Casco'); L = (.115, .150)[s > 0]; q = [p, p + V(s*.010, -L*.4, .012), p + V(s*.010, -L, .014)]; banda(m, q, [X*s]*3, .0085, .0022, K3, 'Tela'); m.caja(q[-1], Z, Y, X*s, (.0125, .008, .0035), O1, 'Oro', b=.3)
    flor(m)

def flor(m):
    """La margarita del casco: se marchita con el tufo y revive cuando lo quieren."""
    b = casco_p(-52, .17) + uni(casco_p(-52, .17) - EJE_C)*.010; d = uni(V(-.55, .85, .42)); m.pieza('Tallo0', b, 'Casco'); p1 = b + d*.055; m.tubo([b - d*.02, p1], [.0052, .0046], VERDE[2], 'Tela', n=5); m.mechon(b + d*.022, uni(d + V(-.9, .1, .5)), .040, .012, .003, VERDE[2], VERDE[1], arriba=Z, mat='Tela')
    m.pieza('Tallo1', p1, 'Tallo0'); p2 = p1 + uni(d + V(0, .05, .25))*.050; m.tubo([p1, p2], [.0046, .0040], VERDE[2], 'Tela', n=5); n = uni(V(-.34, .30, 1.0)); m.pieza('Flor', p2, 'Tallo1'); S_, U_ = marco(n); m.flor = dict(p=p2, n=n, S=S_, U=U_)
    m.gema(p2 + n*.004, n, .0205, .0115, O1, 'Tela', n=10, h2=.008); [m.gema(p2 + n*.013 + (S_*math.cos(a) + U_*math.sin(a))*.010, n, .0038, .003, O2, 'Tela', n=5) for a in (TAU*k/6 for k in range(6))]
    for k in range(9): a = TAU*k/9; o = S_*math.cos(a) + U_*math.sin(a); q = p2 + o*.015; m.pieza(f'Petalo{k}', q, 'Flor'); m.mechon(q, uni(o + n*.10), .046, .0155, .0036, W1, W0, arriba=n, perfil=((0, .45), (.35, .95), (.72, 1.0), (.95, .55), (1, .30)), mat='Tela', quilla=.6)


# ------------------------------------------------------------------------------ granadas: cada una con su color y su forma
def granada(m, tipo, c, eje=(0, 1, 0), r=.033, arriba=(0, 0, 1)):
    """Dibuja una granada en la pieza activa. tipo: nar (explosiva), tufo, cebolla, huevo, aji, calcetin, mina, bola."""
    c = np.asarray(c, float); e = uni(eje); S, N = marco(e, arriba); k = r/.033; P = lambda x, y, z: c + S*x*k + e*y*k + N*z*k; A_ = lambda n, f=0.0: [TAU*(j + f)/n for j in range(n)]
    def torno(perfil, col, mat='Tela', n=12, tapas=(True, True), jit=.03, onda=None): m.loft([np.array([P(math.cos(a)*w*(1 if onda is None else onda(a)), y, math.sin(a)*w*(1 if onda is None else onda(a))) for a in A_(n)]) for y, w in perfil], col, mat, tapas, jit=jit)
    def tapa(y, col=S2):                                                        # espoleta: tapa, palanca y argolla
        torno([(y, .013), (y + .004, .0145), (y + .012, .0135), (y + .015, .009)], col, 'Metal', 8); m.tubo([P(0, y + .013, 0), P(0, y + .016, .014), P(0, y + .004, .027), P(0, y - .016, .034)], [.0038*k]*4, S1, 'Metal', n=4, arriba=S, aplana=.5); aro(m, P(-.017, y + .007, 0), N, .0095*k, .0019*k, O1, 'Oro', n=9, n2=4)
    if tipo in ('nar', 'tufo'):
        b0, b1, b2 = (R0, R1, R2) if tipo == 'nar' else VERDE; ol = C3 if tipo == 'nar' else rgb('#2f5a26')
        torno([(-.032, .010), (-.027, .021), (-.014, .031), (-.0075, .0335)], ol, n=12); torno([(-.0078, .0345), (-.007, .0350), (.007, .0350), (.0078, .0345)], lambda u, q, x, n: b1 if q % 2 else b0, n=12); torno([(.0075, .0335), (.015, .031), (.026, .020), (.030, .012)], ol, n=12); tapa(.028)
        if tipo == 'tufo': [m.tubo([P(math.sin(a + .16*math.sin(j*1.6))*.0345, -.022 + .0075*j*.9, math.cos(a + .16*math.sin(j*1.6))*(.0265 + .008*min(1, j/2))) for j in range(4)], [.0010*k, .0030*k, .0030*k, .0010*k], VERDE[0], 'Tela', n=4) for a in A_(6)]
        else: [m.caja(P(math.sin(a)*.0345, 0, math.cos(a)*.0345), S*math.cos(a) - N*math.sin(a), e, S*math.sin(a) + N*math.cos(a), (.0030*k, .0062*k, .0020*k), NEGRO, 'Tinta', b=.2) for a in A_(6, .5)]
    elif tipo == 'cebolla':
        torno([(-.030, .006), (-.026, .018), (-.012, .032), (.002, .0345), (.014, .028), (.026, .013), (.036, .0060)], lambda u, q, x, n: MORA[2] if q % 4 == 0 else (MORA[1] if q % 2 else MORA[0]), n=16, onda=lambda a: 1 + .035*math.cos(a*8)); [m.mechon(P(0, .030, 0), uni(S*math.cos(a)*.35 + N*math.sin(a)*.35 + e), .030*k, .0060*k, .0030*k, VERDE[2], VERDE[0], arriba=N, mat='Tela') for a in A_(4)]
        aro(m, P(0, .029, 0), e, .0100*k, .0026*k, H2, 'Tela', n=9, n2=4); [m.tubo([P(0, -.029, 0), P(math.cos(a)*.008, -.036, math.sin(a)*.008), P(math.cos(a)*.013, -.041, math.sin(a)*.013)], [.0016*k, .0012*k, .0004*k], H1, 'Tela', n=3) for a in A_(5)]; aro(m, P(-.017, .030, 0), N, .0090*k, .0019*k, O1, 'Oro', n=9, n2=4)
    elif tipo == 'huevo':
        torno([(-.032, .008), (-.028, .019), (-.016, .0290), (-.002, .0315), (.014, .0270), (.028, .0170), (.036, .0070)], lambda u, q, x, n: YEMA[1] if ruido(x - c, 60, 3) > .66 else (rgb('#c7cf7a') if ruido(x - c, 70, 8) > .70 else H0), n=13); Q = [P(math.sin(a)*(.0318 + .0008), .004 + .0075*(j % 2) - .002, math.cos(a)*(.0318 + .0008)) for j, a in enumerate(np.linspace(-1.5, 1.7, 9))]; m.tubo(Q, [.0008*k] + [.0024*k]*7 + [.0008*k], B2, 'Tinta', n=4, jit=0)
        m.gema(P(.012, -.012, .0285), uni(S*.4 - e*.3 + N), .0080*k, .0040*k, YEMA[1], 'Tela', n=7); m.mechon(P(.013, -.015, .029), uni(-e + N*.15), .016*k, .0050*k, .0035*k, YEMA[1], YEMA[0], arriba=N, mat='Tela'); aro(m, P(0, .036, 0), S, .0090*k, .0019*k, O1, 'Oro', n=9, n2=4)
    elif tipo == 'aji':
        m.tubo([P(0, .024, 0), P(0, .012, .002), P(.002, -.006, .004), P(.006, -.024, .002), P(.015, -.040, -.004), P(.028, -.050, -.008)], [.0130*k, .0185*k, .0180*k, .0140*k, .0085*k, .0010*k], lambda u, q, x, n: AJI[0] if n @ e > .35 else (AJI[1] if u < .75 else AJI[2]), 'Cuero', n=9); torno([(.020, .0175), (.026, .0170), (.031, .008)], VERDE[2], n=9); m.tubo([P(0, .028, 0), P(-.003, .038, 0), P(-.010, .045, .002)], [.0052*k, .0042*k, .0046*k], VERDE[2], 'Tela', n=5); m.gema(P(-.007, .006, .0155), uni(N - S*.4), .0050*k, .0022*k, H0, 'Brillo', n=6, aplana=1.8); aro(m, P(.013, .030, 0), N, .0090*k, .0019*k, O1, 'Oro', n=9, n2=4)
    elif tipo == 'calcetin': calcetin(m, P, k)
    elif tipo == 'mina':
        torno([(-.012, .034), (-.009, .041), (.004, .041), (.010, .034)], lambda u, q, x, n: C2 if q % 3 else C3, n=14); torno([(.008, .026), (.014, .026), (.018, .020)], MINA[2], n=12); m.gema(P(0, .017, 0), e, .0105*k, .0085*k, BLANCO, 'FxRojo', n=9); [m.caja(P(math.cos(a)*.041, -.003, math.sin(a)*.041), S*math.cos(a) + N*math.sin(a), e, N*math.cos(a) - S*math.sin(a), (.006*k, .0045*k, .0055*k), MINA[1], 'Tela', b=.3) for a in A_(5)]
    else:
        torno([(-.030, .010), (-.022, .022), (0, .030), (.022, .022), (.030, .010)], lambda u, q, x, n: L1 if q % 2 else L0, 'Cuero', n=12); torno([(-.005, .0310), (.005, .0310)], R1, n=12)

def calcetin(m, P, k):
    """El calcetín de la suerte: no lo lava hace tres campañas."""
    F_ = [(0, .040, 0), (0, .020, 0), (0, .000, 0), (0, -.014, .003), (0, -.026, .014), (0, -.030, .030), (0, -.030, .046), (0, -.029, .054)]; R_ = [.0170, .0165, .0160, .0170, .0180, .0170, .0150, .0050]
    m.tubo([P(*q) for q in F_], [r*k for r in R_], lambda u, q, x, n: (CELE[2] if u < .10 else (CELE[1] if int(u*16) % 2 else H0)) if u < .52 else (H1 if u < .80 else CELE[1]), 'Tela', n=9, tapas=(False, True)); m.tubo([P(0, .042, 0), P(0, .036, 0)], [.0186*k]*2, CELE[2], 'Tela', n=9); m.gema(P(.0135, -.022, .012), uni(P(1, 0, 0) - P(0, 0, 0)), .0070*k, .003*k, N2, 'Tinta', n=6)          # con hoyo en el talón
    [m.gema(P(x, -.018 + .001, .049), uni(P(x*4, .8, .5) - P(0, 0, 0)), .0035*k, .0022*k, N2, 'Tinta', n=6) for x in (.006, -.006)]          # parece que mirara

# ------------------------------------------------------------------------------ tronco: pera con uniforme
TOR = Masa(elip((0, .455, -.004), (.214, .150, .184)), (elip((0, .515, .058), (.182, .138, .160)), .08), (elip((0, .655, -.002), (.168, .126, .140)), .09), (elip((.118, .722, -.012), (.082, .052, .068)), .055), (elip((-.118, .722, -.012), (.082, .052, .068)), .055), (elip((.092, .430, -.078), (.118, .112, .108)), .06), (elip((-.092, .430, -.078), (.118, .112, .108)), .06))
def tor(y, az, sube_=0.0): return TOR.rayo(V(0, y, 0), rumbo(az, 0), .5, sube_)
def tope(az, el, sube_=0.0): return TOR.desde(V(0, .650, 0), az, el, sube_, .6)
VUELTA = [360*k/30 for k in range(30)]
def tronco(m):
    m.pieza('Cadera', (0, .430, -.005), 'Zorrillo'); P = np.array([[V(0, .322, 0)]*30] + [[tor(y, a, .010 + .004*math.sin(math.radians(a*7))) for a in VUELTA] for y in (.338, .362, .400, .440, .490)]); P[1] = V(0, .338, 0) + (P[1] - V(0, .338, 0))*.74; P[2] = V(0, .362, 0) + (P[2] - V(0, .362, 0))*.93; malla(m, P, tierra, 'Tela', cv=True, ref=(0, .42, 0))
    # faldón de la guerrera, con vuelo y abierto al medio
    A = np.linspace(9, 351, 33); G = np.array([[tor(y, a, s_ + .007*math.sin(math.radians(a*8))*(i/3)) for a in A] for i, (y, s_) in enumerate(((.470, .020), (.430, .028), (.392, .040), (.358, .055)))]); pano(m, G, normales(G, (0, .42, 0)), .0095, caqui, dorso=K4, borde=K3); N = normales(G, (0, .42, 0)); m.tubo([p + n*.009 for p, n in zip(G[-1], N[-1])], [.0060]*33, K3, 'Tela', n=5)
    for s in (1, -1): bolsillo(m, tor(.412, s*42, .046), rumbo(s*42, 8), (.046, .036, .013))
    m.pieza('Cintura', (0, .525, 0), 'Cadera'); L_ = np.array([[tor(y, a, .013 + .003*math.sin(math.radians(a*6) + y*40)) for a in VUELTA] for y in (.455, .490, .525, .560, .595, .625)]); pano(m, L_, normales(L_, (0, .54, 0), cv=True), .009, caqui, cv=True, dorso=K4)
    m.pieza('Pecho', (0, .600, 0), 'Cintura'); m.pieza('Torax', (0, .690, .010), 'Pecho')
    AB = lambda f: float(np.interp(f, (0, .45, 1), (0.6, 0.6, 34)))          # la guerrera se abre arriba, en V
    F_ = [('y', y) for y in (.580, .615, .650, .690)] + [('e', q) for q in (14, 25, 37, 50, 62)]; P = []
    for i, (k, q) in enumerate(F_): b = AB(i/(len(F_) - 1)); Q = [b + (360 - 2*b)*j/34 for j in range(35)]; P.append([tor(q, a, .016 + .003*math.sin(math.radians(a*5) + i)*(i < 4)) if k == 'y' else tope(a, q, .016) for a in Q])
    P = np.array(P); N = normales(P, (0, .64, 0)); m.guerrera = P; pano(m, P, N, .010, caqui, dorso=K4, borde=K3); [m.tubo([p + n*.009 for p, n in zip(P[:, j], N[:, j])], [.0056]*len(F_), K3, 'Tela', n=5) for j in (0, -1)]
    AZ = np.linspace(-46, 46, 15); malla(m, np.array([[tope(a, q, .002) for a in AZ] for q in (14, 26, 38, 50, 64)]), lambda c, n, u, v: blanco(c, n) if abs(c[0]) < .040 else negro(c, n), 'Pelo', ref=(0, .64, 0))          # el pecho
    for a, e, L, w in ((0, 26, .085, .028), (9, 32, .080, .026), (-9, 32, .080, .026), (0, 42, .095, .030), (15, 43, .078, .024), (-15, 43, .078, .024), (6, 53, .085, .026), (-7, 53, .085, .026)): p = tope(a, e, -.006); m.mechon(p, uni(V(a*.02, -.75, .62)), L, w, .015, W1, W0, arriba=Z, dobla=(0, -.25, -.10), mat='Pelo')
    # solapas del cuello
    for s in (1, -1):
        G = np.array([[tope(s*a, e, .030 + .016*f) + V(s*.014*f, -.020*f, .010*f) for a, e in ((20 - 4*f, 20 + 6*f), (30, 37), (44, 50), (70, 58), (104, 60), (140, 60), (180, 60))] for f in (0, .5, 1)]); n = normales(G, (0, .64, 0)); pano(m, G, n, .009, caqui, dorso=K3, borde=K0); m.tubo([p + q*.006 for p, q in zip(G[-1], n[-1])], [.0044]*7, K0, 'Tela', n=5)
    m.en('Cintura')                                                                                                                                # botones: a uno se lo llevó la guata
    for y in (.500, .590): p = tor(y, 0, .023); botones(m, p, uni(p - V(0, y, 0)))
    p = tor(.545, 0, .020); m.gema(p, Z, .0165, .006, NEGRO, 'Tinta', n=10, aplana=1.5); [m.mechon(p + V(x*.010, .006*y, -.006), uni(V(x*.7, y - .5, 1.5)), .034, .011, .007, N1 if x else W1, N0 if x else W0, arriba=Y, dobla=(0, -.5, 0), mat='Pelo') for x, y in ((0, .4), (.8, .2), (-.8, .3), (.4, -.6), (-.5, -.6))]; m.tubo([p + V(.020, .016, .003), p + V(.024, .004, .010), p + V(.021, -.010, .012), p + V(.027, -.020, .013)], [.0014]*4, K0, 'Tela', n=4)
    m.en('Pecho'); p = tor(.655, .4, .027); botones(m, p, Z)
    # charreteras, cinta con el apellido y la insignia
    for s in (1, -1): q = [tope(s*88, 34, .024), tope(s*84, 46, .026), tope(s*78, 58, .027)]; banda(m, q, [uni(x - V(0, .64, 0)) for x in q], .020, .0045, K3, 'Tela'); botones(m, q[1] + uni(q[1] - V(0, .64, 0))*.007, uni(q[1] - V(0, .64, 0)), .0085)
    p = tope(41, 5, .031); n = uni(rumbo(41, 4)); t = uni(np.cross(Y, n)); u = np.cross(n, t); m.caja(p + u*.030, t, u, n, (.052, .0150, .0050), H1, 'Tela', b=.25); escribe(m, lambda x, y: p + u*(.030 + y) + t*x + n*.0072, 'TUFO', .0190, .0165, .0225, .0022, N3); bolsillo(m, p - u*.026, n, (.044, .036, .011))
    bandolera(m); cinturon(m); cola(m)

def botones(m, p, n, r=.0105): m.gema(p, n, r, .0050, O2, 'Oro', n=9); m.gema(p + uni(n)*.0040, n, r*.62, .0030, O1, 'Oro', n=8)
def bolsillo(m, p, n, h, col=K2):
    n = uni(n); t = uni(np.cross(Y, n)); u = np.cross(n, t); m.caja(p, t, u, n, h, K1, 'Tela', b=.45); [m.caja(p + n*h[2] + t*h[0]*.84*k, t, u, n, (.0018, h[1]*.82, .0018), K3, 'Tela', b=.3) for k in (1, -1)]; m.caja(p + u*h[1]*.60 + n*h[2]*.55, t, uni(u + n*.12), n, (h[0]*1.07, h[1]*.46, h[2]*.62), col, 'Tela', b=.4); botones(m, p + u*h[1]*.36 + n*h[2]*1.30, n, .0075)

CARGA = ('cebolla', 'huevo', 'aji', 'tufo', 'nar')          # lo que lleva en la bandolera, de arriba abajo
def bandolera(m):
    alt = lambda a: .628 + .132*math.cos(math.radians(a + 78)); pt = lambda a, h=0.0: tor(alt(a), a, .030 + h); An = np.linspace(-78, 282, 45); P = [pt(a) for a in An]; m.en('Pecho'); banda(m, P, [uni(p - V(0, p[1], 0)) for p in P], .0225, .0050, lambda u, k, c, n: L1 if ruido(c, 18, 4) < .62 else L2, 'Cuero', tapas=(False, False))
    for sg in (1, -1): m.tubo([p + uni(p - V(0, p[1], 0))*.004 + sg*.0205*uni(np.cross(uni(p - V(0, p[1], 0)), uni(P[(i + 1) % 44] - P[i - 1 if i else 43]))) for i, p in enumerate(P[:-1])] , [.0024]*44, L3, 'Cuero', n=4)
    m.granadas = []
    for i, a in enumerate((-34, -8, 16, 39, 62)):
        c = pt(a, .036); n = uni(c - V(0, c[1], 0)); d = uni(pt(a + 6) - pt(a - 6)); u = uni(np.cross(n, d)); u = u if u[1] > 0 else -u; m.en('Pecho'); aro(m, pt(a, .022), u, .0290, .0060, L2, 'Cuero', n=12, n2=4, arriba=n, r2=.0330); m.pieza(f'Carga{i}', c, 'Pecho'); granada(m, CARGA[i], c + u*.004, u, .0310, n); m.granadas.append(c)
    m.en('Pecho'); p = pt(-60, .010); n = uni(p - V(0, p[1], 0)); d = uni(pt(-54) - pt(-66)); m.caja(p, d, np.cross(n, d), n, (.020, .030, .005), O2, 'Oro', b=.3)

def cinturon(m):
    m.en('Cadera'); A = [360*j/36 for j in range(36)]; P = np.array([[tor(.474 + h, a, .030) for a in A] for h in (-.021, -.018, .018, .021)]); pano(m, P, normales(P, (0, .474, 0), cv=True), .0075, lambda c, n, u, v: L1 if abs(u - .5) < .34 else L2, 'Cuero', cv=True, dorso=L3)
    p = tor(.474, 0, .040); m.caja(p, X, Y, Z, (.036, .028, .007), O1, 'Oro', b=.35); m.caja(p + Z*.006, X, Y, Z, (.026, .019, .004), O2, 'Oro', b=.3); llama(m, lambda x, y: p + V(x*.9, y*.9, .0125), .55)          # la hebilla: una granada encendida
    for s in (1, -1):
        for a in (24, 40) if s > 0 else (24,): q = tor(.462, s*a, .050); o = rumbo(s*a, 0); t = uni(np.cross(Y, o)); m.caja(q, t, Y, o, (.026, .031, .015), K3, 'Tela', b=.4); m.caja(q + Y*.014 + o*.013, t, Y, o, (.027, .017, .005), K2, 'Tela', b=.35); m.gema(q + Y*.004 + o*.019, o, .0055, .003, O1, 'Oro', n=6)
    # la colonia en su funda, el jabón con cordel, la máscara y la chiquita para un amigo, y la pala
    a = -46; o = rumbo(a, 0); t = uni(np.cross(Y, o)); q = tor(.462, a, .052); m.pieza('Funda', q + Y*.02, 'Cadera'); m.caja(q - Y*.006, t, Y, o, (.024, .028, .017), L1, 'Cuero', b=.4); colonia(m, q + Y*.016, t, Y, o, .80)
    a = 64; o = rumbo(a, 0); q = tor(.462, a, .042); m.pieza('JabonC', q, 'Cadera'); m.tubo([q, q + o*.010 - Y*.030, q + o*.012 - Y*.052], [.0028]*3, H1, 'Tela', n=4); t = uni(np.cross(Y, o)); m.caja(q + o*.012 - Y*.072, t, Y, o, (.024, .019, .0125), rgb('#ffd3e2'), 'Goma', b=.55); m.caja(q + o*.0245 - Y*.072, t, Y, o, (.013, .009, .002), rgb('#ffa8c6'), 'Goma', b=.4)
    a = -88; o = rumbo(a, 0); q = tor(.455, a, .052); m.pieza('Mascara', q + Y*.045, 'Cadera'); mascara(m, q - Y*.030 + o*.012, o, 1.0, True)
    a = 98; o = rumbo(a, 0); q = tor(.455, a, .044); m.pieza('MascaritaC', q + Y*.030, 'Cadera'); mascara(m, q - Y*.012 + o*.010, o, .62, True, P1_)
    a = 138; o = rumbo(a, 0); t = uni(np.cross(Y, o)); q = tor(.470, a, .046); m.pieza('PalaC', q + Y*.02, 'Cadera'); d = uni(V(0, -1, 0) + t*.18); pala(m, q - d*.03, d, o, .74)
P1_ = rgb('#ffd23a')

def llama(m, E, k):
    """Insignia del granadero: una bomba con llama."""
    m.loft([np.array([E(math.cos(a)*.016*k*f, -.008*k + math.sin(a)*.016*k*f) + (E(0, 0) - E(0, 0)) for a in (TAU*j/10 for j in range(10))]) for f in (1.0, .05)], N3, 'Tinta', (False, False), jit=0); [m.tubo([E(x0*k, .006*k), E(x1*k, .016*k), E(x2*k, .030*k)], [.0050*k, .0055*k, .0006*k], R1 if x0 else O1, 'Tela', n=5, jit=0) for x0, x1, x2 in ((-.007, -.012, -.010), (0, 0, .002), (.007, .012, .011))]

def colonia(m, c, t, u, n, k=1.0):
    """Frasco con pera de goma: «Eau de Campaña»."""
    c = np.asarray(c, float); m.loft([ovalo(c + u*y*k, t, n, w*k, w*.72*k, n=10, p=3.2) for y, w in ((-.030, .020), (-.026, .025), (.008, .025), (.016, .015))], lambda *q: rgb('#c9a8ff'), 'Goma'); m.caja(c + n*.0185*k - u*.008*k, t, u, n, (.017*k, .012*k, .002*k), H0, 'Tela', b=.3); m.gema(c + n*.021*k - u*.006*k, n, .0062*k, .002, ROSA2, 'Tela', n=7); m.tubo([c + u*.014*k, c + u*.030*k], [.0095*k, .0085*k], O1, 'Oro', n=8); m.tubo([c + u*.026*k, c + u*.027*k + n*.016*k], [.0035*k, .0028*k], O2, 'Oro', n=5)
    m.tubo([c + u*.027*k, c + u*.028*k - t*.020*k, c + u*.020*k - t*.030*k], [.0028*k]*3, R2, 'Goma', n=5); bola(m, c + u*.008*k - t*.036*k, (.0125*k, .0145*k, .0125*k), R1, 'Goma', n=9)

def mascara(m, c, n, k=1.0, cuelga=False, tono=None):
    """Máscara de gas: goma, dos visores redondos y el filtro. tono: color de la gomita de la chica."""
    n = uni(n); u = uni(Y - n*n[1]); t = np.cross(u, n); E = lambda x, y, z: np.asarray(c, float) + t*x*k + u*y*k + n*z*k; g0, g1 = (B1, B2) if tono is None else (mz(tono, B1, .15), mz(tono, B2, .35))
    m.loft([np.array([E(math.cos(a)*w, y + math.sin(a)*h, z) for a in (TAU*(j + .5)/14 for j in range(14))]) for z, w, h, y in ((-.012, .050, .056, 0), (.004, .054, .060, 0), (.022, .046, .050, -.004), (.036, .030, .032, -.012), (.042, .014, .014, -.016))], lambda q, j, x, v: g0 if v @ Y > .1 else g1, 'Goma', (False, True))
    for s in (1, -1): e = uni(t*s*.45 + u*.10 + n); p = E(s*.024, .014, .026); aro(m, p, e, .0185*k, .0042*k, S2, 'Metal', n=12, n2=5); m.gema(p + e*.0005, e, .0165*k, .004*k, rgb('#9fd8e8') if tono is None else rgb('#ffe9a0'), 'Goma', n=10); m.gema(p + e*.004*k + E(-.005, .006, 0) - E(0, 0, 0), e, .0045*k, .002*k, BLANCO, 'Brillo', n=5)
    d = uni(n - u*.45); p = E(0, -.022, .036); m.tubo([p, p + d*.014*k], [.0175*k, .0175*k], S3, 'Metal', n=10); m.tubo([p + d*.012*k, p + d*.030*k], [.0215*k]*2, C2 if tono is None else R1, 'Tela', n=12); [m.gema(p + d*.0302*k + (t*math.cos(a) + np.cross(d, t)*math.sin(a))*.010*k, d, .0035*k, .001, NEGRO, 'Tinta', n=5) for a in (TAU*j/5 for j in range(5))]
    if cuelga: [m.tubo([E(s*.046, .030, -.004), E(s*.030, .066, -.010), E(0, .082, -.014)], [.0045*k]*3, L2, 'Cuero', n=4) for s in (1, -1)]

def pala(m, p, d, n, k=1.0):
    """Pala de trinchera."""
    d, n = uni(d), uni(n); t = np.cross(d, n); E = lambda x, y, z=0.0: np.asarray(p, float) + t*x*k + d*y*k + n*z*k; m.tubo([E(0, -.10), E(0, .06)], [.0085*k]*2, M0, 'Tela', n=6); m.tubo([E(-.022, -.105), E(.022, -.105)], [.0080*k]*2, M1, 'Tela', n=6); m.tubo([E(0, .050), E(0, .080)], [.0115*k]*2, S3, 'Metal', n=7)
    m.loft([np.array([E(x*f, .072 + y*f, z) for x, y in ((-.036, .010), (-.040, .050), (-.030, .085), (0, .112), (.030, .085), (.040, .050), (.036, .010), (0, 0))]) for z, f in ((-.004, .98), (.002, 1.0), (.005, .9))], [S2, S1], 'Metal', jit=.05); m.tubo([E(0, .075, .006), E(0, .150, .006)], [.004*k, .001], S3, 'Metal', n=4)

# ------------------------------------------------------------------------------ la cola: enorme, y es la que avisa
COLA = [(V(0, .452, -.170), .052), (V(0, .492, -.300), .084), (V(0, .620, -.420), .108), (V(0, .810, -.492), .122), (V(0, 1.020, -.506), .122), (V(0, 1.226, -.446), .106), (V(0, 1.372, -.318), .070), (V(0, 1.440, -.180), .012)]
def cola(m):
    pa = 'Cadera'; n_ = len(COLA) - 1; m.punta_cola = COLA[-1][0]
    for i in range(n_ - 1):                                       # seis tramos; el último llega hasta la punta
        p, r0 = COLA[i]; q, r1 = COLA[i + 1]; m.pieza(f'Cola{i}', p, pa); pa = f'Cola{i}'; L = [(p, r0), (mz(p, q, .5) , (r0 + r1)/2*1.05), (q, r1)] + ([(mz(COLA[-2][0], COLA[-1][0], .5), .050), COLA[-1]] if i == n_ - 2 else [])
        d = uni(q - p); atr = uni(np.cross(d, X)*1.0); atr = atr if (atr[2] < 0 or (atr[1] > 0 and atr[2] < .3)) else -atr          # hacia afuera de la curva
        def tono(c, n, k=0.0):          # por fuera dos franjas blancas con el medio negro; la punta entera blanca
            y = c[1]; x = abs(c[0]); fu = float(n @ atr); pu = lim_((c[1] - 1.17 + .10*fu)/.10); bl = 1.0 if (fu > .30 and .024 < x < .090) else 0.0; bl = max(bl, 1.0 if pu > .6 else 0.0); return blanco(c, n, 2) if bl > .5 else negro(c, n, 5, .1)
        S_, U_ = marco(d, atr); sec = [ovalo(L[0][0] - d*r0*.35, S_, U_, L[0][1]*.72, L[0][1]*.72, n=14, p=2)]
        for j, (c, r) in enumerate(L): d2 = uni(L[min(j + 1, len(L) - 1)][0] - L[max(j - 1, 0)][0]); a, b = marco(d2, atr); sec.append(ovalo(c, a, b, r*1.12, r*.92, n=14, p=2))
        m.loft(sec, lambda u, k, c, n: tono(c, n), 'Pelo')
        filas = (.10, .42, .74) if i < 5 else (.10, .36, .62, .84)
        for f, t in enumerate(filas):
            if i < 5: c, r = mz(p, q, t), r0 + (r1 - r0)*t; dd = d
            else: P_ = [p, q, COLA[-1][0]]; c = mz(p, q, t/.5) if t < .5 else mz(q, COLA[-1][0], (t - .5)/.5); r = float(np.interp(t, (0, .5, .8, 1), (r0, r1, .046, .015))); dd = d if t < .5 else uni(COLA[-1][0] - q)
            a, b = marco(dd, atr)
            for k in range(15):
                g = TAU*(k + .5*(f % 2))/15; o = a*math.cos(g)*1.12 + b*math.sin(g)*.92; o1 = uni(o); L_ = (.135 + .070*min(1, i/3))*(.80 + .34*((k*7 + f*3 + i) % 5)/4); po = c + o*r*.86; cc = tono(po, o1); m.mechon(po, uni(dd*1.0 + o1*.50), L_, .036 + .013*min(1, i/3), .017, mz(cc, tono(po + o1*.03, o1*.5 + Y*.5), .5), tono(po + o1*.05, uni(o1 + Y)), arriba=o1, dobla=dd*.10 - o1*.18, mat='Pelo', jit=.05)
        if i == 1: letrero(m, mz(p, q, .55) + atr*.125, atr, d)

def letrero(m, p, n, d):
    """El cartel que le colgaron los demás, y que él lleva con orgullo (casi)."""
    n = uni(V(0, .10, -1)); u = uni(Y - n*n[1]); t = np.cross(u, n); c = p + V(0, -.030, -.055); m.pieza('Letrero', c + u*.070, 'Cola1'); E = lambda x, y, h=0.0: c + t*x + u*y + n*h
    R_ = [(0, .078), (.078, 0), (0, -.078), (-.078, 0)]; m.loft([np.array([E(x*f, y*f, h) for x, y in R_]) for h, f in ((-.004, .97), (0, 1.0), (.004, .97))], lambda u_, k, q, v: O1, 'Oro', jit=.03); m.loft([np.array([E(x*f, y*f, h) for x, y in R_]) for h, f in ((.0035, .88), (.0055, .86))], N3, 'Tinta', (False, True), jit=0); m.loft([np.array([E(x*f, y*f, h) for x, y in R_]) for h, f in ((.0050, .78), (.0068, .77))], O1, 'Tela', (False, True), jit=.03)
    for x in (-.026, 0, .026): m.tubo([E(x + .0065*math.sin(j*1.35), -.030 + .012*j, .0085) for j in range(6)], [.0010, .0042, .0046, .0046, .0042, .0010], N3, 'Tinta', n=5, jit=0)          # tres olitas de tufo
    [m.tubo([E(s*.008, .070, 0), E(s*.012, .110, -.030)], [.0026]*2, H2, 'Tela', n=4) for s in (1, -1)]


# ------------------------------------------------------------------------------ brazos y manos
S_J, E_J, W_J = V(.200, .715, -.012), V(.305, .548, -.032), V(.365, .395, .050)
def brazos(m):
    m.brazo, m.mano = {}, {}
    for s, l in ((1, 'D'), (-1, 'I')):
        Ho, E0, W0 = esp(S_J, s), esp(E_J, s), esp(W_J, s); d = uni(E0 - Ho); d2 = uni(W0 - E0); m.brazo[l] = dict(S=Ho, E=E0, W=W0); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; eje = lambda A, D: (lambda c: c - A - D*float((c - A) @ D))
        m.pieza('Brazo' + l, Ho, 'Pecho'); ar = lambda g, t: 1 + .035*math.sin(g*4 + t*13 + s) + .02*math.sin(g*7 - t*17); an = lambda A, B, t, w, h, a, b, n=16, r=None: np.array([mz(A, B, t) + (a*math.cos(g)*w + b*math.sin(g)*h)*(r(g, t) if r else 1) for g in (TAU*j/n for j in range(n))])
        sec = [(-.40, .040, .040), (-.27, .066, .064), (-.06, .080, .076), (.16, .080, .076), (.36, .074, .070), (.55, .071, .067), (.70, .070, .066)]; malla(m, np.array([an(Ho, E0, t, w, h, o, f, r=ar) for t, w, h in sec]), caqui, 'Tela', cv=True, ref=eje(Ho, d), jit=.05); m.loft([ovalo(mz(Ho, E0, t), o, f, .038, .038, n=14) for t in (-.405, -.40)], K3, 'Tela')
        for t, r, g in ((.66, .0765, .0105), (.74, .0790, .0120), (.82, .0765, .0100)): aro(m, mz(Ho, E0, t), d, r*.92, g, lambda u, k, c, n: K0 if n @ f > -.3 else K1, 'Tela', n=18, n2=5, arriba=f)          # manga arremangada
        sec = [(.70, .052, .050), (.88, .055, .053), (1.04, .046, .046)]; malla(m, np.array([an(Ho, E0, t, w, h, o, f) for t, w, h in sec]), lambda c, n, u, v: negro(c, n, 2), 'Pelo', cv=True, ref=eje(Ho, d)); m.loft([ovalo(mz(Ho, E0, t), o, f, .044, .044, n=14) for t in (1.035, 1.045)], N2, 'Pelo')
        if s < 0: parche(m, Ho, E0, o, f)
        m.pieza('Antebrazo' + l, E0, 'Brazo' + l); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; sec = [(-.17, .032, .032), (0, .049, .049), (.20, .058, .056), (.42, .057, .054), (.66, .048, .046), (.88, .040, .039), (1.04, .037, .036)]; r_ = lambda t: float(np.interp(t, [q[0] for q in sec], [q[1] for q in sec]))
        malla(m, np.array([an(E0, W0, t, w, h, o2, f2, 15) for t, w, h in sec]), lambda c, n, u, v, q=o2: blanco(c, n) if u > .22 and u < .92 and float(n @ q) > .88 else negro(c, n, 3), 'Pelo', cv=True, ref=eje(E0, d2)); m.loft([ovalo(mz(E0, W0, t), o2, f2, .031, .031, n=12) for t in (-.175, -.17)], N2, 'Pelo')
        for k in range(9): g = TAU*(k + .5)/9; q = o2*math.cos(g) + f2*math.sin(g); m.mechon(mz(E0, W0, .30 + .20*(k % 3)) + q*r_(.4)*.90, uni(d2 + q*.40), .062, .022, .010, N1, N0 if k % 2 else N1, arriba=q, mat='Pelo')
        [m.mechon(E0 - f2*.034 + o2*x, uni(-d2*.2 - f2*.8 + d2*.9), .060, .022, .010, N2, N1, arriba=-f2, mat='Pelo') for x in (-.018, .016)]          # pelo del codo
        if s > 0: aro(m, mz(E0, W0, .84), d2, .0410, .0100, lambda u, k, c, n: R1 if n @ f2 > -.2 else R2, 'Tela', n=16, n2=6, arriba=f2)          # muñequera
        else:                                                                                                                                    # pulsera de amistad: se la hizo el Cabo Cascarón
            for k in range(13): g = TAU*k/13; q = o2*math.cos(g) + f2*math.sin(g); m.gema(mz(E0, W0, .82) + q*.0445, q, .0088, .0070, (P1_, BLANCO, CELE[1], P1_, ROSA2)[k % 5], 'Goma', n=6)
        mano(m, l, s, W0, d2)

def parche(m, Ho, E0, o, f):
    """Parche del batallón: una granada encendida sobre naranjo."""
    d = uni(E0 - Ho); c0 = mz(Ho, E0, .22); B = lambda x, y, h: c0 - d*y + (o*math.cos(x/.080 + .55) + f*math.sin(x/.080 + .55))*(.079 + h); ci = lambda r, h: np.array([B(math.cos(a)*r, math.sin(a)*r, h) for a in (TAU*(k + .5)/20 for k in range(20))])
    m.loft([ci(.046, -.004), ci(.046, .004), ci(.040, .0060)], H0, 'Tela', (False, False), jit=.03); m.loft([ci(.040, .0050), ci(.020, .0066), ci(.002, .0070)], [R1, R0], 'Tela', (False, True), jit=.04); m.loft([np.array([B(math.cos(a)*.0165*k, -.010 + math.sin(a)*.0165*k, h) for a in (TAU*j/12 for j in range(12))]) for k, h in ((1, .006), (1, .0100), (.6, .0125), (.05, .0130))], N3, 'Tela', (False, True), jit=0)
    [m.tubo([B(x0, .004, .0100), B(x1, .016, .0110), B(x2, .031, .0090)], [.0048, .0056, .0006], c, 'Tela', n=5, jit=0) for x0, x1, x2, c in ((-.006, -.012, -.010, YEMA[1]), (0, .001, .003, H0), (.006, .013, .013, YEMA[1]))]

def mano(m, l, s, W0, f0):
    """Garra de cavador con guante de granadero sin dedos: uñas largas."""
    p0 = uni(-X*s - f0*np.dot(-X*s, f0)); t0 = np.cross(f0, p0); t0 = t0 if t0[2] > 0 else -t0; at = lambda f, t, p=0.0: W0 + f0*f + t0*t + p0*p; m.pieza('Mano' + l, W0, 'Antebrazo' + l)
    m.loft([biselada(at(f, t), t0, -p0, w, h, .55) for f, t, w, h in ((-.018, 0, .033, .031), (.008, .001, .039, .032), (.036, .001, .047, .031), (.060, 0, .048, .027), (.074, 0, .040, .019))], lambda u, k, c, n: K1 if float(n @ p0) < -.4 else K2, 'Cuero', jit=.05); aro(m, at(-.010, 0), f0, .0355, .0085, L1, 'Cuero', n=15, n2=5, arriba=t0); m.caja(at(-.010, 0, -.039), t0, f0, -p0, (.012, .009, .004), O1, 'Oro', b=.3)
    G = np.array([[at(f, x*w, -.0300 - .005*(1 - x*x)) for x in (-1, -.5, 0, .5, 1)] for f, w in ((.014, .028), (.034, .036), (.054, .041), (.070, .040))]); pano(m, G, normales(G, at(.04, 0, .04)), .0070, lambda c, n, u, v: L1 if u < .6 else L2, 'Cuero', borde=L0); [m.gema(at(.056, x, -.037), uni(-p0), .0080, .0045, O1, 'Oro', n=7) for x in (-.022, 0, .022)]
    m.gema(at(.034, 0, .0300), p0, .017, .004, ROSA3, 'Goma', n=8); D = []
    for i, (b, dr, La, Lb, r) in enumerate(((at(.014, .038, .006), uni(f0*.62 + t0*.78 + p0*.14), .034, .028, .0168), (at(.068, .031, 0), uni(f0 + t0*.15), .033, .028, .0170), (at(.074, 0, 0), uni(f0), .036, .030, .0176), (at(.067, -.031, 0), uni(f0 - t0*.17), .031, .026, .0162))):
        a, c = f'Dedo{l}{i}a', f'Dedo{l}{i}b'; lado = uni(np.cross(dr, p0)); m.pieza(a, b, 'Mano' + l); e = b + dr*La; g = e + dr*Lb; ne = lambda u, k, q, n: ROSA3*.75 if float(n @ p0) > .75 else negro(q, n, 6, .1)
        m.loft([ovalo(b - dr*.012, lado, p0, r*.94, r*.94, n=8), ovalo(b + dr*La*.30, lado, p0, r*1.05, r*1.02, n=8), ovalo(b + dr*La*.52, lado, p0, r*1.07, r*1.04, n=8)], lambda u, k, q, n: K1 if float(n @ p0) < 0 else K2, 'Cuero', jit=.03); m.loft([ovalo(b + dr*La*.4, lado, p0, r*.90, r*.90, n=8), ovalo(e - dr*.002, lado, p0, r*.94, r*.94, n=8), ovalo(e + dr*.006, lado, p0, r*.66, r*.66, n=8)], ne, 'Pelo')
        m.pieza(c, e, a); m.loft([ovalo(e - dr*.007, lado, p0, r*.64, r*.64, n=8), ovalo(e + dr*.003, lado, p0, r*.95, r*.95, n=8), ovalo(e + dr*Lb*.62, lado, p0, r*1.0, r*.96, n=8), ovalo(g, lado, p0, r*.74, r*.72, n=8), ovalo(g + dr*.006, lado, p0, r*.38, r*.36, n=8)], ne, 'Pelo', jit=.03); m.mechon(g - dr*.008 - p0*r*.20, uni(dr - p0*.12), .044, .0070, .0072, H1, BLANCO, arriba=-p0, dobla=p0*.42, quilla=1, perfil=((0, .8), (.35, 1), (.72, .62), (1, 0)), mat='Goma')
        ej = uni(np.cross(dr, p0)); ej = uni(np.cross(dr, uni(p0*.75 - t0*.55 + f0*.15))) if i == 0 else ej; D.append((a, c, ej, i, float(np.sign(np.dot(np.cross(ej, dr), p0)))))
    m.mano[l] = dict(f=f0, p=p0, t=t0, c=at(.050, 0, .024), dedos=D, s=s)

# ------------------------------------------------------------------------------ piernas cortas, polainas y botas
H_J, K_J, A_J = V(.105, .415, -.004), V(.142, .245, .040), V(.142, .086, -.010); GPIE = 14.0
def piernas(m):
    m.pata = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        H, K, A = esp(H_J, s), esp(K_J, s), esp(A_J, s); m.pata[l] = dict(H=H, K=K, A=A); d = uni(K - H); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; eje = lambda A_, D: (lambda c: c - A_ - D*float((c - A_) @ D)); ar = lambda g, t: 1 + .04*math.sin(g*5 + t*9 + s) + .02*math.sin(g*9 - t*13)
        an = lambda A_, B_, t, w, a, b, o_, f_, n=18: np.array([mz(A_, B_, t) + (o_*math.cos(g)*w + f_*math.sin(g)*(a if math.sin(g) > 0 else b))*ar(g, t) for g in (TAU*j/n for j in range(n))])
        m.pieza('Muslo' + l, H, 'Cadera'); sec = [(-.30, .052, .054, .056), (-.12, .088, .090, .094), (.08, .102, .104, .108), (.32, .102, .104, .104), (.58, .092, .096, .090), (.84, .080, .084, .078), (1.06, .068, .070, .068)]; malla(m, np.array([an(H, K, t, w, a, b, o, f) for t, w, a, b in sec]), tierra, 'Tela', cv=True, ref=eje(H, d), jit=.05); m.loft([ovalo(mz(H, K, t), o, f, .066, .068, n=14) for t in (1.055, 1.065)], D2, 'Tela')
        q = mz(H, K, .58) + o*.098; m.caja(q, f, d, o, (.036, .040, .013), D1, 'Tela', b=.4); m.caja(q - d*.022 + o*.008, f, d, o, (.039, .018, .0105), D2, 'Tela', b=.4); botones(m, q - d*.014 + o*.019, o, .0075)
        m.pieza('Pierna' + l, K, 'Muslo' + l); d2 = uni(A - K); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; sec = [(-.20, .046, .046, .046), (-.05, .066, .066, .066), (.12, .072, .070, .074), (.32, .072, .066, .076), (.46, .060, .058, .064)]; malla(m, np.array([an(K, A, t, w, a, b, o2, f2) for t, w, a, b in sec]), tierra, 'Tela', cv=True, ref=eje(K, d2), jit=.05); m.loft([ovalo(mz(K, A, t), o2, f2, .046, .046, n=14) for t in (-.205, -.20)], D2, 'Tela')
        # rodillera acolchada con una cinta en cruz
        c = K + f2*.008; G = np.array([[c + o2*math.sin(a)*(.072 + .004*b_) - d2*y + f2*(math.cos(a)*.070 + .006*(1 - y*y/.0016)) for a in np.radians(np.linspace(-62, 62, 9))] for y, b_ in ((-.042, 0), (-.030, 1), (0, 1), (.030, 1), (.042, 0))]); pano(m, G, normales(G, c - f2*.03), .012, lambda c_, n, u, v: K2 if ruido(c_, 16, 2) > .4 else K3, 'Tela', borde=K4)
        [m.tubo([c + o2*x0 + d2*y0 + f2*.0860, c + f2*.0935, c - o2*x0 - d2*y0 + f2*.0860], [.0050]*3, R1, 'Tela', n=5, aplana=.6) for x0, y0 in ((.030, .022), (.030, -.022))]; [m.tubo([mz(K, A, t) + o2*math.cos(g)*.0735 + f2*math.sin(g)*.074 for g in np.linspace(0, TAU, 17)], [.0060]*17, L2, 'Cuero', n=5, tapas=(False, False), aplana=.7) for t in (-.02, .26)]
        # polaina de lona con hebillas al costado
        pl = [(.40, .070, .070, .072), (.44, .073, .072, .076), (.62, .064, .064, .068), (.84, .060, .062, .064), (1.02, .066, .076, .066), (1.10, .066, .080, .064)]; m.loft([ovalo(mz(K, A, t), o2, f2, w, a, b, n=16) for t, w, a, b in pl], lambda u, k, c_, n: H1 if ruido(c_, 18, 5) > .34 else H2, 'Tela', jit=.05); aro(m, mz(K, A, .43), d2, .0715, .0060, H2, 'Tela', n=18, n2=5, arriba=f2)
        for k in range(3): t = .56 + .19*k; r_ = float(np.interp(t, [q[0] for q in pl], [q[1] for q in pl])); q = mz(K, A, t); m.tubo([q + (o2*math.cos(g) + f2*math.sin(g))*(r_ + .0040) for g in np.radians(np.linspace(-34, 62, 6))], [.0055]*6, L1, 'Cuero', n=4, aplana=.6); m.caja(q + (o2*math.cos(.24) + f2*math.sin(.24))*(r_ + .0075), uni(f2 - o2*.24), d2, uni(o2 + f2*.24), (.0095, .0085, .0035), O1, 'Oro', b=.3)
        pie(m, l, s, A)

def pie(m, l, s, A):
    """Bota redonda, de punta gorda y suela gruesa."""
    a = math.radians(s*GPIE); F, La = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); at = lambda f, w, y: V(A[0], 0, A[2]) + F*f + La*w*s + Y*y; m.pata[l].update(F=F, La=La); m.pieza('Pie' + l, A, 'Pierna' + l); cu = lambda u, k, c, n: mz(B1, B0, lim_(.5 + .6*float(n[1])))
    m.loft([ovalo(at(f, 0, y), La, Y, w, h1, h2, n=14, p=2.6) for f, y, w, h1, h2 in ((-.070, .052, .024, .026, .026), (-.060, .058, .046, .044, .036), (-.022, .064, .056, .052, .040), (.020, .060, .058, .048, .036), (.058, .054, .060, .036, .032), (.090, .050, .060, .028, .028))], cu, 'Cuero', jit=.04)
    an = lambda f: float(np.interp(f, (-.080, -.062, -.02, .03, .08, .12, .155, .174), (.012, .046, .054, .054, .064, .066, .052, .016)))
    def su(y, k, f0, f1): t = np.linspace(0, 1, 8); R = [(f0 + (f1 - f0)*q, an(f0 + (f1 - f0)*q)) for q in t]; return np.array([at(f, w*k, y) for f, w in R + [(f, -w) for f, w in R[::-1]]])
    m.loft([su(.004, .95, -.080, .084), su(.008, 1.0, -.080, .086), su(.026, 1.02, -.080, .086), su(.030, .98, -.078, .084)], lambda u, k, c, n: B3 if n[1] < -.5 or u > .25 else B2, 'Goma', jit=.05); [m.caja(at(f, w, .005), La, Y, F, (.019, .005, .007), B2, 'Goma', b=.2) for f in (-.058, -.036, -.014) for w in (.022, -.022)]
    for i, f in enumerate((.026, .050)): y = .1045 - .018*i; m.tubo([at(f, .032, y - .020), at(f + .004, 0, y), at(f, -.032, y - .020)], [.0036]*3, K0, 'Tela', n=4)
    b = at(.082, 0, .032); m.pieza('Punta' + l, b, 'Pie' + l); m.loft([ovalo(at(f, 0, y), La, Y, w, h1, h2, n=14, p=2.6) for f, y, w, h1, h2 in ((.074, .048, .058, .026, .026), (.096, .048, .064, .031, .028), (.126, .046, .064, .031, .026), (.152, .042, .052, .024, .022), (.168, .038, .028, .013, .014))], lambda u, k, c, n: B2 if u > .30 else cu(u, k, c, n), 'Cuero', jit=.05)
    m.loft([su(.004, .95, .082, .168), su(.008, 1.0, .080, .174), su(.024, 1.02, .080, .174), su(.028, .98, .082, .170)], lambda u, k, c, n: B3 if n[1] < -.5 or u > .25 else B2, 'Goma', jit=.05); [m.caja(at(f, w, .005), La, Y, F, (.022, .005, .007), B2, 'Goma', b=.2) for f in (.098, .120, .142) for w in (.026, -.026)]
    m.tubo([at(.104, w, y) for w, y in ((-.062, .034), (-.040, .068), (0, .080), (.040, .068), (.062, .034))], [.0048]*5, B3, 'Cuero', n=5)

# ------------------------------------------------------------------------------ Margarita, el lanzagranadas
KA = .90
TAM = V(0, .012, .135)          # centro del tambor; el cañón sale por arriba
def arma(m, n='Arma', esc_=.002):
    """Lanzagranadas de tambor. Origen = la empuñadura; el cañón va hacia +z. El frente del tambor es una margarita: cada pétalo, una recámara."""
    o = V(0, 0, 0); m.pieza('Arma', o, 'Zorrillo', esc_); P = lambda x, y, z: V(x, y, z)
    m.loft([biselada(P(0, y, z), X, Y, w, h, .45) for z, y, w, h in ((-.285, -.012, .020, .050), (-.268, -.010, .024, .054), (-.190, .010, .021, .036), (-.110, .026, .020, .026), (-.055, .030, .022, .026))], lambda u, k, c, n_: M1 if ruido(c*np.array([1, 3, .4]), 30, 2) > .60 else M0, 'Tela', jit=.05); m.loft([biselada(P(0, -.012, z), X, Y, .026, .056, .45) for z in (-.300, -.280)], R1, 'Goma')
    m.loft([biselada(P(0, y, z), X, Y, w, h, .35) for z, y, w, h in ((-.075, .030, .026, .032), (-.060, .030, .030, .036), (.040, .030, .030, .036), (.060, .034, .028, .030))], lambda u, k, c, n_: mz(C2, C1, lim_(.4 + .5*float(n_[1]))), 'Metal'); m.loft([biselada(q, X, uni(V(0, 1, -.35)), w, h, .5) for q, w, h in ((P(0, .004, -.004), .018, .010), (P(0, -.035, -.016), .0190, .0165), (P(0, -.078, -.030), .0195, .0180), (P(0, -.092, -.036), .016, .012))], [L1, L2], 'Cuero') if False else m.tubo([P(0, .008, -.004), P(0, -.040, -.016), P(0, -.088, -.032)], [.0175, .0190, .0185], [L1, L2], 'Cuero', n=8, arriba=Z)
    m.tubo([P(0, -.004, .012), P(0, -.034, .018), P(0, -.036, .044), P(0, -.006, .052)], [.0036]*4, S3, 'Metal', n=5, arriba=X); m.tubo([P(0, -.002, .026), P(0, -.022, .032)], [.0045, .0030], S1, 'Metal', n=5)
    m.loft([np.array([P(math.cos(a)*r, .030 + math.sin(a)*r, z) for a in (TAU*(j + .5)/12 for j in range(12))]) for z, r in ((.058, .020), (.066, .030), (.204, .030), (.212, .020))], S3, 'Metal') if False else None
    for y in (.106, -.082): m.tubo([P(0, y + .004, .050), P(0, y + .004, .215)], [.0085, .0085], S3, 'Metal', n=6)          # el marco que abraza al tambor
    m.loft([np.array([TAM + V(math.cos(a)*r, math.sin(a)*r, z) for a in (TAU*(j + .5)/14 for j in range(14))]) for z, r in ((.076, .040), (.080, .050), (.088, .050), (.092, .036))], S2, 'Metal') if False else None
    b = .080; m.tubo([P(0, b, .205), P(0, b, .222), P(0, b, .345)], [.0330, .0300, .0290], lambda u, k, c, n_: mz(C3, C2, lim_(.45 + .5*float(n_[1]))), 'Metal', n=12); aro(m, P(0, b, .345), Z, .0290, .0075, R1, 'Goma', n=14, n2=5); m.gema(P(0, b, .3485), Z, .0225, .002, NEGRO, 'Tinta', n=12); aro(m, P(0, b, .232), Z, .0305, .0050, O1, 'Oro', n=14, n2=4)
    m.tubo([P(0, .034, .228), P(0, -.020, .236), P(0, -.074, .232)], [.0110, .0125, .0125], [L1, L2], 'Cuero', n=8, arriba=Z); m.tubo([P(0, .070, .236), P(0, .024, .226)], [.0100, .0100], S3, 'Metal', n=6)          # empuñadura de adelante
    m.caja(P(0, .114, .315), X, Y, Z, (.0040, .010, .006), O1, 'Oro', b=.3); [m.caja(P(x, .092, .035), X, Y, Z, (.0030, .030, .004), S2, 'Metal', b=.2) for x in (-.012, .012)]; m.caja(P(0, .122, .035), X, Y, Z, (.015, .003, .004), S2, 'Metal', b=.2)
    for s in (1, -1): m.caja(P(s*.0215, .012, -.170), Z, Y, X, (.052, .0145, .0018), H1, 'Tela', b=.3); escribe(m, lambda x, y, s=s: P(s*.0240, .012 + y, -.170 - s*x), 'MARGARITA', .0150, .0074, .0105, .0011, R2)
    m.tubo([P(.018, -.040, -.265), P(.030, -.100, -.17), P(.034, -.118, -.02), P(.030, -.105, .12), P(.012, -.070, .225)], [.0060]*5, L2, 'Cuero', n=5, aplana=.5)          # correa
    # el tambor, que gira: seis recámaras y la flor pintada
    m.pieza('Tambor', TAM, 'Arma'); cil = lambda z, r, n_=24: np.array([TAM + V(math.cos(a)*r*(1 - .05*(j % 4 == 0)), math.sin(a)*r*(1 - .05*(j % 4 == 0)), z) for j, a in enumerate(TAU*(j + .5)/n_ for j in range(n_))]); m.loft([cil(-.066, .078), cil(-.060, .092), cil(.052, .092), cil(.060, .084)], lambda u, k, c, n_: C3 if k % 4 in (0, 3) else mz(C2, C1, .5), 'Metal')
    m.loft([np.array([TAM + V(math.cos(a)*r, math.sin(a)*r, z) for a in (TAU*(j + .5)/20 for j in range(20))]) for z, r in ((.058, .083), (.062, .080))], rgb('#3f8a3a'), 'Tela', (False, True), jit=.02)
    for k in range(6):
        a = TAU*k/6 + math.pi/2; o = V(math.cos(a), math.sin(a), 0); t = V(-math.sin(a), math.cos(a), 0); f = lambda e, h, o=o, t=t: np.array([TAM + o*(.050 + math.cos(g)*.036*e) + t*math.sin(g)*(.0245 + .0045*math.cos(g))*e + Z*h for g in (TAU*(j + .5)/14 for j in range(14))]); m.loft([f(1, .058), f(1.0, .0680), f(.90, .0715)], W0, 'Tela', (False, True), jit=.03)
        q = TAM + o*.061; c1 = (R1, VERDE[1], MORA[1], YEMA[1], AJI[1], CELE[1])[k]; m.gema(q + Z*.0705, Z, .0135, .0050, c1, 'Goma', n=10); m.gema(q - Z*.066, -Z, .0175, .005, c1, 'Goma', n=10); m.gema(q - Z*.071, -Z, .0060, .003, O1, 'Oro', n=7)
    m.gema(TAM + Z*.068, Z, .0230, .013, YEMA[1], 'Tela', n=12); [m.gema(TAM + Z*.0800 + V(math.cos(a), math.sin(a), 0)*.0100, Z, .0036, .002, O2, 'Tela', n=5) for a in (TAU*k/6 for k in range(6))]
    m.caja(P(0, .070, .060), X, Y, Z, (.012, .034, .008), S3, 'Metal', b=.3); from raton_ladron import escalar; escalar(m, ['Arma', 'Tambor'], V(0, 0, 0), KA); m.piezas['Arma']['pivote'] = V(0, 0, 0); m.arma = {k: V(*q)*KA for k, q in dict(emp=(0, -.036, -.014), fore=(0, -.028, .235), boca=(0, b, .352), culata=(0, -.012, -.30), tambor=(0, .012, .135)).items()}

# ------------------------------------------------------------------------------ Mechita, la chinche que le carga las granadas
def mechita(m):
    """Una chinche verde con casco de tapita. Se modela parada, con las patas en y = 0; mide un puño."""
    m.pieza('Mechita', V(0, 0, 0), 'Zorrillo'); v0, v1, v2 = rgb('#c8f07a'), rgb('#8fd03e'), rgb('#4f8f22')
    for s, l in ((1, 'D'), (-1, 'I')):
        for i, z in enumerate((-.030, .004)): m.tubo([V(s*.022, .030, z), V(s*.044, .036, z + .004*(1 - 2*i)*-1), V(s*.050, .004, z + .010*(2*i - 1))], [.0040, .0034, .0026], v2, 'Goma', n=5); m.gema(V(s*.052, .003, z + .012*(2*i - 1)), Y, .0050, .003, N3, 'Goma', n=6)
    m.pieza('MeCuerpo', V(0, .032, 0), 'Mechita'); E = lambda x, y, z: V(x, .042 + y, z)          # el escudo: ancho de hombros y en punta atrás
    con = [(0, .046), (.022, .043), (.040, .030), (.047, .010), (.042, -.014), (.030, -.036), (.014, -.054), (0, -.060)]; con = con + [(-x, z) for x, z in con[-2:0:-1]]; f = lambda k, y: np.array([E(x*k, y, z*k) for x, z in con])
    m.loft([f(.72, -.014), f(.98, -.006), f(1.03, .002), f(.90, .014), f(.58, .023), f(.12, .026)], lambda u, k, c, n: v2 if u < .30 else (v1 if u < .55 else mz(v1, v0, .5)), 'Goma', jit=.05); m.tubo([E(-.034, .0165, .012), E(0, .0205, -.006), E(.034, .0165, .012)], [.0014, .0026, .0014], v2, 'Goma', n=4); m.tubo([E(0, .0225, -.006), E(0, .0165, -.044)], [.0024, .0012], v2, 'Goma', n=4); [m.gema(E(s*.020, .0190, .016), uni(V(s*.4, 1, .2)), .0062, .003, O1, 'Goma', n=7) for s in (1, -1)]
    m.pieza('MeCabeza', V(0, .050, .040), 'MeCuerpo'); c = V(0, .058, .058); bola(m, c, (.027, .022, .022), lambda u, k, q, n: v0 if n[1] > .1 else v1, 'Goma', n=12, filas=(-.95, -.7, -.3, .2, .65, .93))
    for s, l in ((1, 'D'), (-1, 'I')):
        e = c + V(s*.0145, .005, .0150); d = uni(V(s*.35, .10, 1)); m.pieza('MeOjo' + l, e, 'MeCabeza'); m.gema(e, d, .0118, .0050, ESCL, 'Ojo', n=12); m.gema(e + d*.0046, d, .0072, .0022, NEGRO, 'Tinta', n=10); m.gema(e + d*.0068 + V(-.0022, .0026, 0), d, .0024, .0012, BLANCO, 'Brillo', n=6)
        m.pieza('MeFeliz' + l, e, 'MeCabeza', .002); S_ = np.cross(Y, d); m.gema(e, d, .0118, .0050, v0, 'Goma', n=12); m.tubo([e + d*.0062 + S_*x*.0080 + Y*(.0050*math.cos(x*1.4) - .002) for x in (-1, -.5, 0, .5, 1)], [.0010, .0020, .0022, .0020, .0010], N3, 'Tinta', n=4)
        a0 = c + V(s*.010, .018, .010); m.pieza('MeAnt' + l, a0, 'MeCabeza'); m.tubo([a0, a0 + V(s*.012, .026, .010), a0 + V(s*.030, .046, .006)], [.0020, .0016, .0014], v2, 'Goma', n=4); m.gema(a0 + V(s*.031, .048, .006), Y, .0044, .0044, R1, 'Goma', n=7)
        p = V(s*.036, .046, .026); m.pieza('MeBrazo' + l, p, 'MeCuerpo'); q = p + V(s*.016, -.010, .012); m.tubo([p, q, q + V(-s*.004, -.004, .020)], [.0042, .0036, .0030], v2, 'Goma', n=5); m.gema(q + V(-s*.005, -.004, .022), Z, .0056, .004, N3, 'Goma', n=7)
    m.tubo([c + V(x, -.0085 - .004*(1 - (x/.008)**2), .0205 - abs(x)*.2) for x in (-.008, -.004, 0, .004, .008)], [.0008, .0015, .0016, .0015, .0008], N3, 'Tinta', n=4)
    k = c + V(0, .0140, -.004); m.pieza('MeCasco', k, 'MeCabeza'); R_ = lambda r, y, w=0.0: np.array([k + V(math.cos(a)*r*(1 + w*(j % 2)), y, math.sin(a)*r*(1 + w*(j % 2))) for j, a in enumerate(TAU*(j + .5)/20 for j in range(20))]); m.loft([R_(.0265, -.002, .06), R_(.0265, .006, .06), R_(.0225, .0115), R_(.004, .0125)], lambda u, q, x, n: R1 if u > .5 else (R0 if q % 2 else R2), 'Metal', (True, True)); m.gema(k + Y*.0128, Y, .0095, .002, H0, 'Tela', n=8)


# ------------------------------------------------------------------------------ cosas que saca en las esperas y en la pelea
GRANADAS = dict(gn='nar', gt='tufo', gc='cebolla', gh='huevo', ga='aji')
def utileria(m):
    R = 'Zorrillo'; o = V(0, 0, 0); arma(m); mechita(m); from raton_ladron import escalar; escalar(m, [n for n in m.orden if n.startswith('Me') and n != 'Mechita'], o, 1.30)
    for k, t in GRANADAS.items(): m.pieza('G' + k[1:].upper(), o, R, .002); granada(m, t, o, Y, .038)
    m.pieza('Calce', o, R, .002); granada(m, 'calcetin', o, Y, .050); m.pieza('MinaO', o, R, .002); granada(m, 'mina', o, Y, .046)
    m.pieza('Colonia', o, R, .002); colonia(m, o, X, Y, Z, 1.25); m.pieza('MascaritaO', o, R, .002); mascara(m, o, Z, .62, True, P1_); m.pieza('PalaO', o, R, .002); pala(m, V(0, 0, 0), -Y, Z, 1.15)
    m.pieza('Esponja', o, R, .002); m.caja(o, X, Y, Z, (.044, .028, .020), YEMA[0], 'Tela', b=.45); [m.gema(V(x, y, .0195), Z, .005, .0015, YEMA[2], 'Tela', n=6) for x, y in ((-.026, .010), (.006, -.012), (.024, .012), (-.008, .008), (-.030, -.012), (.030, -.010))]
    m.pieza('Trapo', o, R, .002); f = lambda x, y: V(x*.090, y*.075 - .02*abs(x), .014*math.sin(x*5) + .012*math.sin(y*6)); G = np.array([[f(x, y) for x in np.linspace(-1, 1, 7)] for y in np.linspace(-1, 1, 6)]); pano(m, G, np.broadcast_to(Z, G.shape), .004, lambda c, n, u, v: (R1 if (int(u*5) + int(v*6)) % 2 else H0), borde=R2)
    m.pieza('Patito', o, R, .002); bola(m, V(0, .020, 0), (.028, .020, .034), P1_, 'Goma', n=10); bola(m, V(0, .050, .016), (.019, .018, .019), P1_, 'Goma', n=10); m.mechon(V(0, .048, .033), Z, .016, .009, .004, R1, R1, arriba=Y, mat='Goma'); [m.gema(V(s*.010, .055, .032), uni(V(s*.5, .2, 1)), .0040, .002, NEGRO, 'Tinta', n=6) for s in (1, -1)]; m.mechon(V(0, .024, -.028), uni(V(0, .7, -1)), .022, .010, .006, P1_, P1_, arriba=Y, mat='Goma')
    # la ducha de campaña: un palo, un balde con hoyos y una cadena
    m.pieza('Ducha', o, R, .002); x0 = -.42; m.tubo([V(x0, 0, -.10), V(x0 + .01, .95, -.10), V(x0, 1.86, -.10)], [.026, .022, .020], M1, 'Tela', n=7); m.tubo([V(x0 - .03, 1.80, -.10), V(.10, 1.88, -.02)], [.018, .015], M0, 'Tela', n=6); m.tubo([V(x0, 1.52, -.10), V(-.14, 1.85, -.05)], [.012, .012], M1, 'Tela', n=5); [m.tubo([V(x0, .02, -.10), V(x0 + a, .012, -.10 + b)], [.022, .014], M1, 'Tela', n=5) for a, b in ((.20, .08), (-.18, .10), (.02, -.22))]
    c = V(0, 1.68, 0); q = lambda y, r: np.array([c + V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*k/16 for k in range(16))]); m.loft([q(-.10, .085), q(-.095, .098), q(.08, .125), q(.085, .132), q(.09, .125)], lambda u, k, p, n: S1 if k % 4 else S2, 'Metal'); m.gema(c + Y*.088, Y, .118, .004, rgb('#8fd8f0'), 'Goma', n=16); m.tubo([c + V(-.128, .08, 0), c + V(-.06, .19, 0), c + V(.06, .19, 0), c + V(.128, .08, 0)], [.006]*4, S3, 'Metal', n=5); [m.gema(c + V(math.cos(a)*r, -.101, math.sin(a)*r), -Y, .007, .002, NEGRO, 'Tinta', n=6) for r, n_ in ((.03, 5), (.065, 9)) for a in (TAU*k/n_ for k in range(n_))]; m.tubo([c + V(.11, -.02, .02), c + V(.135, -.20, .04), c + V(.13, -.38, .05)], [.004]*3, S3, 'Metal', n=4); m.gema(c + V(.13, -.40, .05), Y, .014, .014, R1, 'Goma', n=7)
    # la mesa del casino: un cajón, dos platos y el cartel de RESERVADO
    m.pieza('Mesa', o, R, .002); [m.caja(V(0, y, .17*s), X, Y, Z, (.40, .040, .012), M0 if i % 2 else M1, 'Tela', b=.2) for s in (1, -1) for i, y in enumerate((.07, .16, .25))]; [m.caja(V(.40*s, y, 0), Z, Y, X, (.17, .040, .012), M1 if i % 2 else M0, 'Tela', b=.2) for s in (1, -1) for i, y in enumerate((.07, .16, .25))]; [m.caja(V(x, .310, 0), X, Y, Z, (.0475, .012, .200), mz(M0, M1, .25*(i % 3)), 'Tela', b=.2) for i, x in enumerate(np.linspace(-.38, .38, 8))]; escribe(m, lambda x, y: V(x, .16 + y, .184), 'RANCHO', .055, .042, .060, .0045, N3)
    for n, x in (('Plato', 0), ('Plato2', 0)):
        m.pieza(n, o, R, .002); q = lambda y, r: np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*k/14 for k in range(14))]); m.loft([q(0, .045), q(.012, .066), q(.018, .068), q(.016, .058), q(.008, .040)], lambda u, k, p, n_: S1 if n_[1] < .5 else S0, 'Metal'); [m.gema(V(math.cos(a)*r, .016, math.sin(a)*r), Y, .012, .010, L0, 'Tela', n=6) for r, n_ in ((.0, 1), (.026, 6)) for a in (TAU*k/n_ for k in range(n_))]
    m.pieza('Reservado', o, R, .002); [m.loft([np.array([V(x*.085, y, z + s*.030*(1 - y/.085)) for x, y in ((-1, 0), (1, 0), (1, .085), (-1, .085))]) for z in (-.002, .002)], H0, 'Tela', jit=.02) for s in (1, -1)]; escribe(m, lambda x, y: V(x, .044 + y*1.0, .030*(1 - .044/.085 - y/.085) + .0045), 'RESERVADO', .026, .0125, .0170, .0017, R2)
    m.pieza('Banca', o, R, .002); [m.loft([ovalo(V(x, .085, 0), Z, Y, r, r, n=12, p=2) for x, r in ((-.17, .080), (-.16, .088), (.16, .088), (.17, .080))], lambda u, k, c, n: (M1 if ruido(c*np.array([.3, 1, 1]), 30, 2) > .5 else L2), 'Tela')]; [m.tubo([V(s*.1705, .085 + r*math.cos(a), r*math.sin(a)) for a in np.linspace(0, TAU, 13)], [.0030]*13, L2, 'Tela', n=4) for s in (1, -1) for r in (.025, .055)]
    # la foto del pelotón: todos juntos, y él allá en la punta
    m.pieza('Foto', o, R, .002); m.caja(o, X, Y, Z, (.112, .078, .0030), H0, 'Tela', b=.08); m.caja(Z*.0026, X, Y, Z, (.102, .058, .0016), rgb('#a9d6ee'), 'Tela', b=.05); m.caja(V(0, -.034, .0036), X, Y, Z, (.102, .024, .0014), rgb('#8fb35a'), 'Tela', b=.05); E = lambda x, y, z=0.0: V(x, y, .0058 + z)
    def muneco(x, h, c, gorro, orej=True): m.gema(E(x, -.030 + h*.35), Z, h*.30, .003, c, 'Tela', n=9, aplana=1.25); m.gema(E(x, -.030 + h*.86, .002), Z, h*.27, .003, c, 'Tela', n=9); m.gema(E(x, -.030 + h*1.10, .004), Z, h*.24, .002, gorro, 'Tela', n=8, aplana=.5); [m.gema(E(x + s*h*.10, -.030 + h*.88, .005), Z, h*.045, .002, NEGRO, 'Tinta', n=5) for s in (1, -1)]
    muneco(.052, .046, rgb('#e79a48'), rgb('#c2182b')); muneco(.082, .044, rgb('#8a6a4a'), rgb('#2f5fb0')); muneco(.068, .020, P1_, H0); muneco(-.074, .036, N1, C1); m.tubo([E(-.074 + .012*math.sin(k*.8) - .012, -.022 + .010*k, .001) for k in range(5)], [.004, .008, .009, .008, .003], W1, 'Tela', n=5, jit=0); [m.tubo([E(-.048 + .014*k, -.046, .001), E(-.042 + .014*k, -.046, .001)], [.0016]*2, R1, 'Tinta', n=4, jit=0) for k in range(6)]
    # parapeto de sacos
    m.pieza('Sacos', o, R, .002)
    for f_, (y, xs) in enumerate(((.075, (-.40, -.13, .14, .41)), (.205, (-.27, .0, .27)), (.330, (-.14, .14)))):
        for k, x in enumerate(xs): c = V(x, y, .012*((k + f_) % 2)); m.loft([ovalo(c + X*u, Z, Y, w, h, n=12, p=2.6) for u, w, h in ((-.135, .030, .022), (-.122, .078, .056), (-.05, .092, .068), (.05, .092, .068), (.122, .078, .056), (.135, .030, .022))], lambda u, q, p_, n: mz(D0, K1, ruido(p_, 14, f_*3 + k)) if n[1] > -.3 else K2, 'Tela', jit=.05); m.tubo([c + X*.128 + V(0, .040*math.cos(a), .055*math.sin(a)) for a in np.linspace(0, TAU, 11)], [.0040]*11, K3, 'Tela', n=4)
    cabo(m)
def cabo(m):
    """El Cabo Cascarón es del pelotón del lince: se usa tal cual, con su función."""
    import comando; orig = m.pieza; m.pieza = lambda n, p, pa=None, e=1.0: orig(n, p, 'Zorrillo' if pa == 'Lince' else pa, e); m.nido = dict(p=V(0, 0, 0), u=Y, n=Z, t=X); comando.pollito(m); del m.pieza

SIN_LUZ = ('Ojo', 'Iris', 'Brillo', 'FxRojo', 'FxNaranja', 'FxSol', 'FxVerde', 'FxAgua', 'FxRosa', 'FxLila', 'Tinta')
FANTASMAS = [n + l for l in 'DI' for n in ('Risa', 'Equis', 'Mareo', 'Corazon', 'Llama', 'Agua', 'PolFeliz', 'MeFeliz')]
SUELTAS = ('Arma', 'Tambor', 'GN', 'GT', 'GC', 'GH', 'GA', 'Calce', 'MinaO', 'Colonia', 'MascaritaO', 'PalaO', 'Esponja', 'Trapo', 'Patito', 'Ducha', 'Mesa', 'Plato', 'Plato2', 'Reservado', 'Banca', 'Foto', 'Sacos')
def hornear_luz(m):
    fx = [n for n in m.orden if n.startswith('Fx') or n in FANTASMAS]; po = [n for n in m.orden if n.startswith('Pol') and n not in fx]; me = [n for n in m.orden if n.startswith('Me') and n not in fx and n != 'Mesa']; ca = [n for n in m.orden if n.startswith(('Casco', 'Barbijo', 'Tallo', 'Flor', 'Petalo'))]; ex = set(fx) | set(po) | set(me) | set(SUELTAS)
    cu = [n for n in m.orden if n not in ex and n not in ca]; k = dict(sin_mats=SIN_LUZ, dist=.20, minimo=.48, gama=.9, tinte=(.95, .92, 1.0)); luz_contacto(m, cu, cu, **k); luz_contacto(m, ca, cu + ca, **dict(k, dist=.12, minimo=.6)); luz_contacto(m, po, po, sin_mats=SIN_LUZ, dist=.05, minimo=.6); luz_contacto(m, me, me, sin_mats=SIN_LUZ, dist=.04, minimo=.6); luz_contacto(m, ['Arma', 'Tambor'], ['Arma', 'Tambor'], sin_mats=SIN_LUZ, dist=.10, minimo=.5)
    for n in ('Ducha', 'Mesa', 'Banca', 'Sacos'): luz_contacto(m, [n], [n], sin_mats=SIN_LUZ, dist=.2, minimo=.5)

def crece_cabeza(m):
    hijas = []; q = ['Cabeza']
    while q: n = q.pop(); hijas.append(n); q += [h for h in m.orden if m.piezas[h]['padre'] == n]
    from raton_ladron import escalar; escalar(m, hijas, CUE, KC); m.flor['p'] = grande(m.flor['p'])
def construir(con_clips=False, solo=None):
    m = Modelo('Zorrillo_granadero', 41); materiales(m); m.pieza('Zorrillo', (0, 0, 0)); tronco(m); cabeza(m); crece_cabeza(m); brazos(m); piernas(m); utileria(m)
    try: import zorrillo_fx; zorrillo_fx.piezas(m)
    except ImportError: pass
    import zorrillo_cuerpo; zorrillo_cuerpo.montar(m)
    if con_clips: hornear_luz(m); import zorrillo_clips; m.rival = zorrillo_clips.animar(m, solo)
    return m

if __name__ == '__main__':
    a = sys.argv[1:]; f = a[0] if a else SALIDA; cl = a[1] if len(a) > 1 else ''; os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True)
    if cl == '-': m = construir(); hornear_luz(m); print(m.escribir(f))
    else:
        from shinobi import aliviar
        m = construir(True, set(cl.split(',')) if cl else None); print(m.escribir(f), aliviar(f))
        if m.rival is not None and any(m.rival.clips): r = os.path.join(os.path.dirname(f), 'Recluta_del_zorrillo.glb'); print(m.rival.escribir(r), aliviar(r))          # el recluta sale al lado, con los mismos clips
    print(len(m.orden), 'piezas', len([n for n in m.orden if not n.startswith('Fx')]), 'del cuerpo')
