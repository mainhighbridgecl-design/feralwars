"""Águila valkiria (Águila de las Cumbres, Picos del Aullido, Nv 20, minijefe), hecha desde cero como personaje con el estilo del Ratón ladrón.

Quién es: BRUNILDA, la última valkiria de los Picos. Hace trescientos años que busca un héroe digno de llevar al cielo y no encuentra ninguno: cada pelea es
un examen, y al que reprueba lo tacha en su pergamino. Es solemne, orgullosa y terrible... hasta que alguien le dice GALLINA.

Lo que lleva: una lanza pararrayos con cruz de alas, un escudo redondo mordido por el dragón (por dentro le dibujaron una gallina con tiza y no lo sabe), un
casco con alitas que se le paran o se le caen según el ánimo, peto con nudos de oro, dos trenzas hechas con las plumas doradas de la nuca, un cuerno de guerra,
una bolsa de piedras de trueno y el pergamino con la lista. Sus alas, plegadas, son una capa; abiertas pasan los dos bloques y medio y por dentro tienen la aurora.

Su compañera: CHISME, una ardilla roja con casco de bellota y cuernos de ramita. Lleva recados (casi todos insultos, casi todos inventados) entre el águila de
la cumbre y el dragón de abajo.

Se modela en bloques; +z adelante, y arriba, "D" es +x. Las alas se modelan abiertas y planas; las pliega el actor. Las piezas Luz* son lo que se enciende y las
Fx los efectos: van escondidas (escala 0.002).

Uso: python3 herramientas/valkiria.py [salida.glb] [Clip1,Clip2 | --quieto]   (por defecto arte3d/pruebas/aguila/Aguila_valkiria.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from raton_ladron import bola, aro, disco, estrella, escalar
from ardilla import peinar, vuelta

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
NOMBRE = 'Aguila_valkiria'; RAIZ_P = 'Valkiria'
P_ = lambda *h: tuple(rgb(c) for c in h)

P0, P1, P2, P3, P4 = P_('#c08a55', '#8a5834', '#5f3823', '#3c221a', '#231413')            # plumaje chocolate
D0, D1, D2, D3 = P_('#ffe3a0', '#f3b957', '#cb8430', '#80491d')                            # oro de la nuca y las trenzas
A0, A1, A2, A3 = P_('#dce6f8', '#9fb0d0', '#63749a', '#323d5c')                            # acero
O0, O1, O2, O3 = P_('#fff2b0', '#ffcb46', '#dc962a', '#8a5414')                            # oro
R0, R1, R2, R3 = P_('#ff7468', '#d92d3f', '#9a1a35', '#560f26')                            # carmesí
T0, T1, T2, T3 = P_('#c2fff2', '#45e4cc', '#18a6ac', '#0f5a78')                            # aurora: verde agua
V0, V1, V2, V3 = P_('#dcc0ff', '#9d70f2', '#5c3dbb', '#2a1d66')                            # aurora: violeta
W0, W1, W2, W3 = P_('#fffaf0', '#f3e6d2', '#d8c2a8', '#a98d76')                            # crema
S0, S1, S2, S3 = P_('#93a4c0', '#5d6d8b', '#363f58', '#1b1f2f')                            # cuerno del pico
Y0, Y1, Y2, Y3 = P_('#ffe980', '#ffc832', '#e8971c', '#a45a10')                            # cera y patas
L0, L1, L2, L3 = P_('#d99a5c', '#a5642f', '#733f1e', '#40210f')                            # cuero
M0_, M1_, M2_, M3_ = P_('#c99b68', '#99683c', '#6b4425', '#412615')                        # madera
C0, C1, C2, C3 = P_('#ff9a55', '#ea6428', '#b53f17', '#6d230f')                            # la ardilla
I0, I1, I2, I3 = P_('#fff0a0', '#ffc22e', '#e8821a', '#5c2508')                            # iris
ROSA0, ROSA1 = P_('#ffd0cc', '#ff9a96')
BLANCO, NEGRO, BOCA, BOCA2, LENGUA = P_('#fffdf6', '#150e12', '#c8405a', '#5c1026', '#ff8fa0')

CORTO = ((0, .62), (.42, 1.0), (1, 0)); REDONDA = ((0, .55), (.30, 1.0), (.75, .80), (1, .16)); PLUMA = ((0, .85), (.28, 1.0), (.64, .60), (1, 0))
HC = V(0, 1.205, .070)                                         # centro de la cabeza
HOM, COD, MUN = V(.212, .945, -.004), V(.334, .742, -.022), V(.366, .596, .134)          # hombro, codo y muñeca (lado D)
CADP, ROD, TOB = V(.108, .585, -.008), V(.140, .352, .062), V(.136, .112, -.024)          # cadera, rodilla y tobillo
lado = lambda p, s: V(p[0]*s, p[1], p[2])
def lim_(x, a=0.0, b=1.0): return min(b, max(a, x))


class Figura(Modelo):
    def gema(s, c, eje, r, h, col, mat='Pelo', **k): return Modelo.gema(s, c, eje, r, h, col, mat, **k)

def materiales(m):
    m.material('Pelo', (.5, .5, .5), rug=.8)
    m.material('Seda', (.5, .5, .5), met=.04, rug=.55)
    m.material('Pico', (.5, .5, .5), met=.18, rug=.38)
    m.material('Metal', (.58, .58, .58), met=.45, rug=.28)
    m.material('Brillo', (.03, .03, .03), emis=(1.0, .97, .94), fuerza=1.0, rug=.7)
    m.material('FxSol', (.03, .02, .01), emis=(1.0, .76, .20), fuerza=1.0, rug=.7)
    m.material('FxRojo', (.03, .01, .01), emis=(1.0, .12, .07), fuerza=1.0, rug=.7)
    m.material('FxRayo', (.02, .03, .03), emis=(.52, .90, 1.0), fuerza=1.10, rug=.7)
    m.material('FxAurora', (.01, .03, .03), emis=(.16, 1.0, .74), fuerza=.95, rug=.7)
    m.material('FxVioleta', (.02, .01, .03), emis=(.62, .36, 1.0), fuerza=1.0, rug=.7)
    m.material('Sombra', (.030, .020, .040), rug=1.0)


# ------------------------------------------------------------------------------ ayudas de forma
def malla(m, P, col, mat='Pelo', cierra=False, hacia=None, jit=.03):
    """Superficie de una grilla de puntos [fila][columna]; col(i, j, centro, normal)."""
    F, C = len(P), len(P[0]); base = 1 + m.az.uniform(-.03, .03)
    for i in range(F - 1):
        for j in range(C if cierra else C - 1):
            Q = [P[i][j], P[i][(j + 1) % C], P[i + 1][(j + 1) % C], P[i + 1][j]]; k = 1 + m.az.uniform(-jit, jit); u = [Q[0]] + [Q[q] for q in range(1, 4) if np.linalg.norm(Q[q] - Q[q - 1]) > 1e-6]
            if len(u) > 2 and np.linalg.norm(u[0] - u[-1]) < 1e-6: u.pop()
            if len(u) < 3: continue
            u = np.array(u); n = Modelo._normal(u); a = np.linalg.norm(n)
            if a < 1e-10: continue
            n = n/a; c = u.mean(0)
            if hacia is not None and np.dot(n, hacia(c)) < 0: u, n = u[::-1], -n
            m.cara(u, n, np.clip(np.asarray(col(i, j, c, n) if callable(col) else col)*base*k, 0, 1), mat)
def placa(m, P, g, col, borde, mat='Metal', hacia=None, jit=.02, canto=None):
    """Chapa con espesor: la cara de afuera, la de adentro y el canto. P = grilla; hacia(c) = para dónde mira."""
    F, C = len(P), len(P[0]); P = [[np.asarray(p, float) for p in f] for f in P]; N = [[None]*C for _ in range(F)]
    for i in range(F):
        for j in range(C):
            a = P[min(i + 1, F - 1)][j] - P[max(i - 1, 0)][j]; b = P[i][min(j + 1, C - 1)] - P[i][max(j - 1, 0)]; n = uni(cruz(a, b)); N[i][j] = n if np.dot(n, hacia(P[i][j])) > 0 else -n
    A = [[P[i][j] + N[i][j]*g for j in range(C)] for i in range(F)]; malla(m, A, col, mat, hacia=hacia, jit=jit); malla(m, P, A3 if canto is None else canto, mat, hacia=lambda c: -np.asarray(hacia(c), float), jit=jit)
    R_ = [(i, 0) for i in range(F)] + [(F - 1, j) for j in range(1, C)] + [(i, C - 1) for i in range(F - 2, -1, -1)] + [(0, j) for j in range(C - 2, 0, -1)]; cen = np.mean([P[i][j] for i, j in R_], 0)
    malla(m, [[A[i][j] for i, j in R_], [P[i][j] for i, j in R_]], A3 if canto is None else canto, mat, cierra=True, hacia=lambda c: c - cen, jit=0)
    if borde is not None: Q = [A[i][j] for i, j in R_]; m.tubo(Q + [Q[0]], [borde[0]]*(len(Q) + 1), borde[1], 'Metal', n=5, tapas=(False, False), jit=.02, jit_p=0)
    return A, N
def senda(m, P, W, H, col, mat='Pelo', n=10, p=2.3, abajo=None, **k):
    """Volumen a lo largo de una curva en el plano YZ (picos, garras): W medio ancho, H medio alto en cada punto."""
    P = [np.asarray(q, float) for q in P]; S = []
    for i, q in enumerate(P): d = uni(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); u = uni(cruz(d, X)); S.append(ovalo(q, X, u, W[i], H[i], None if abajo is None else abajo[i], n=n, p=p))
    m.loft(S, col, mat, **k)

TRAZOS = {'B': [[(-.22, -.48), (-.22, .48), (.12, .46), (.20, .26), (.04, .04), (-.20, .02)], [(.04, .04), (.26, -.18), (.16, -.44), (-.22, -.48)]], 'R': [[(-.22, -.48), (-.22, .48), (.14, .44), (.22, .22), (.06, .02), (-.20, .0)], [(.02, .02), (.26, -.48)]], 'U': [[(-.24, .48), (-.24, -.26), (.0, -.50), (.24, -.26), (.24, .48)]], 'N': [[(-.24, -.48), (-.24, .48), (.24, -.48), (.24, .48)]],
          'I': [[(.0, .48), (.0, -.48)]], 'L': [[(-.18, .48), (-.18, -.48), (.24, -.48)]], 'D': [[(-.22, -.48), (-.22, .48), (.10, .40), (.26, .10), (.26, -.12), (.10, -.42), (-.22, -.48)]], 'A': [[(-.28, -.48), (.0, .50), (.28, -.48)], [(-.16, -.14), (.16, -.14)]], 'X': [[(-.24, .48), (.24, -.48)], [(.24, .48), (-.24, -.48)]], 'O': [[(0, .50), (.24, .30), (.24, -.30), (0, -.50), (-.24, -.30), (-.24, .30), (0, .50)]], 'S': [[(.24, .36), (.02, .50), (-.22, .38), (-.20, .14), (.18, -.10), (.24, -.34), (.0, -.50), (-.26, -.36)]],
          '?': [[(-.22, .30), (-.05, .50), (.20, .40), (.20, .16), (.0, -.02), (.0, -.20)], [(.0, -.42), (.0, -.48)]], '!': [[(.0, .50), (.0, -.18)], [(.0, -.42), (.0, -.48)]],
          # glifos propios de los Picos (no son runas de verdad): garra, ojo, montaña, ala, rayo
          '1': [[(-.26, .46), (-.14, .0), (.0, -.48)], [(.0, .50), (.0, -.48)], [(.26, .46), (.14, .0), (.0, -.48)]], '2': [[(-.34, .0), (.0, .32), (.34, .0), (.0, -.32), (-.34, .0)], [(.0, .10), (.0, -.10)]], '3': [[(-.36, -.40), (-.10, .36), (.08, -.10), (.20, .16), (.38, -.40)]], '4': [[(-.30, -.44), (-.24, .30), (.30, .48)], [(-.27, .02), (.18, .20)], [(-.28, -.22), (.06, -.08)]], '5': [[(.12, .50), (-.18, .04), (.16, .0), (-.10, -.50)]]}
def cifra(m, q, c, ex, ey, alto, g, col, mat='Seda', n=5, aplana=.6):
    """Letra o glifo hecho de trazos gordos."""
    c, ex, ey = np.asarray(c, float), np.asarray(ex, float), np.asarray(ey, float); ez = uni(cruz(ex, ey))
    for T in TRAZOS[q]:
        P = [c + ex*x*alto + ey*y*alto for x, y in T]
        for a, b in zip(P[:-1], P[1:]): d = uni(b - a); m.tubo([a - d*g*.55, b + d*g*.55], [g, g], col, mat, n=n, arriba=ez, aplana=aplana, jit=0, jit_p=0)
def palabra(m, txt, c, ex, ey, alto, g, col, mat='Seda', sep=.80, **k):
    c = np.asarray(c, float); ex = np.asarray(ex, float); w = alto*sep
    for i, q in enumerate(txt):
        if q != ' ': cifra(m, q, c + ex*w*(i - (len(txt) - 1)/2), ex, ey, alto, g, col, mat, **k)
def rodela(m, c, eje, r, h, n, col, mat='Metal', hondo=.45, arriba=Y): estrella(m, c, r, h, col, mat, puntas=n, hondo=hondo, eje=eje)
def sobre(m, piezas, O, D, o=.0, t=1.0): return [q[0] + q[1]*o for q in m.pegar(piezas, O, D, t) if q is not None]


# ------------------------------------------------------------------------------ tronco de pájaro: pecho adelante, cintura y caderas de plumas
#         y     ancho adelante atrás  z
CADERA = [(.498, .058, .054, .068, -.022), (.518, .118, .106, .126, -.022), (.558, .156, .140, .158, -.020), (.608, .166, .148, .158, -.016), (.660, .156, .142, .138, -.010), (.708, .142, .134, .120, -.004)]
TORSO = [(.676, .134, .128, .112, -.004), (.728, .148, .150, .122, .000), (.790, .168, .174, .138, .004), (.850, .188, .190, .148, .008), (.905, .200, .186, .148, .008), (.950, .194, .160, .136, .008), (.990, .158, .126, .110, .010), (1.022, .112, .096, .086, .016), (1.050, .084, .080, .070, .020)]
_TY = [q[0] for q in TORSO]
def en_torso(y, g, o=0.0, k=1.0, p=2.3):
    """Punto de la superficie del pecho a la altura y, vuelta g (0 = adelante, + = hacia +x), o = cuánto afuera."""
    w, a, b, z = (float(np.interp(y, _TY, [q[i] for q in TORSO])) for i in (1, 2, 3, 4)); s, c = math.sin(g), math.cos(g); u, v = math.copysign(abs(s)**(2/p), s), math.copysign(abs(c)**(2/p), c); q = V(u*w, 0, v*(a if c > 0 else b))*k; return V(0, y, z) + q + uni(q)*o

def tronco(m):
    m.pieza('Cuerpo', (0, 0, 0), RAIZ_P); m.pieza('Cadera', (0, .600, -.010), 'Cuerpo'); m.pieza('Panza', (0, .600, -.010), 'Cadera')
    m.loft([ovalo((0, y, z), X, Z, w, a, b, n=16, p=2.3) for y, w, a, b, z in CADERA], lambda u, k, c, n: mz(P4, P2, lim_(.45 + .5*n[1])))
    for y, n, k in ((.545, 13, .0), (.590, 13, .5), (.635, 13, 1.0)): peinar(m, 'Panza', vuelta(V(0, 0, -.012), y, 0, math.pi*.93, n), V(0, -1, 0), .098, .040, mz(P4, P3, k), mz(P2, P1, k), alza=.30, perfil=REDONDA)
    m.pieza('Pecho', (0, .720, 0), 'Cadera'); m.pieza('Torso', (0, .850, .005), 'Pecho')
    m.loft([ovalo((0, y, z), X, Z, w, a, b, n=18, p=2.3) for y, w, a, b, z in TORSO], lambda u, k, c, n: mz(P4, P2, lim_(.45 + .5*n[1] + .2*n[2])))
    for y, n in ((.760, 6), (.820, 6), (.880, 6), (.935, 5)):          # la espalda, entre las alas
        peinar(m, 'Torso', vuelta(V(0, 0, 0), y, math.pi, .95, n), V(0, -1, 0), .100, .042, P3, P1, alza=.18, perfil=REDONDA)
    for s in (1, -1): peinar(m, 'Torso', [(V(s*.6, y, z), V(-s, 0, 0), 0) for y in (.760, .830, .900) for z in (-.040, .020)], V(0, -1, .05), .092, .036, P3, P1, alza=.20, perfil=REDONDA)

def nudo(m, piezas, c, ex, ey, e, k, g, col, o=.004, forma='trebol', n=44, mat='Metal'):
    """Nudo de una sola hebra, pegado a la superficie: c centro, (ex, ey) el plano, e hacia afuera, k tamaño."""
    c, ex, ey, e = (np.asarray(q, float) for q in (c, ex, ey, e)); T = np.linspace(0, TAU, n + 1)
    f = dict(trebol=lambda t: ((math.sin(t) + 2*math.sin(2*t))/3, (math.cos(t) - 2*math.cos(2*t))/3, .5*math.sin(3*t)), ocho=lambda t: (math.sin(t), .62*math.sin(2*t), .5*math.cos(t)*0 + .35*math.cos(3*t)), lazo=lambda t: (math.cos(t)*(1 + .28*math.cos(4*t)), math.sin(t)*(1 + .28*math.cos(4*t)), .4*math.sin(4*t)))[forma]
    O, D, h = [], [], []
    for t in T: x, y, z = f(t); O.append(c + ex*x*k + ey*y*k + e*.35); D.append(-e); h.append(z)
    Q = m.pegar(piezas, O, D, .7); P = [q[0] + q[1]*(o + g*.55*h[i]) for i, q in enumerate(Q) if q is not None]
    if len(P) > 4: m.tubo(P, [g]*len(P), col, mat, n=5, tapas=(False, False), jit=.02, jit_p=0, arriba=e)

def peto(m):
    """Peto de plata con quilla (el esternón de un pájaro), ribete y nudos de oro, y una piedra de aurora entre dos alas."""
    m.pieza('Peto', (0, .850, .005), 'Torso'); NG, NY = 25, 9; G = []
    arriba = lambda g: .986 - .046*math.exp(-(g/.62)**2) - .030*lim_((abs(g) - 1.05)/.5); abajo = lambda g: .744 - .034*math.exp(-(g/.38)**2) + .012*lim_((abs(g) - .8)/.7)
    for i in range(NY):
        t = i/(NY - 1); F = []
        for g in np.linspace(-1.62, 1.62, NG): y = arriba(g)*(1 - t) + abajo(g)*t; F.append(en_torso(y, g, .010 + .030*math.exp(-(g/.34)**2)*math.sin(math.pi*(.12 + .74*t))))
        G.append(F)
    hacia = lambda c: V(c[0], 0, c[2] - .005); A, N = placa(m, G, .013, lambda i, j, c, n: mz(A2, A0, lim_(.34 + .52*n[1] + .36*n[2] + .10*((i + j) % 2) - .05)), (.0082, O1), hacia=hacia)
    m.peto = (A, N); mid = NG//2; m.tubo([A[i][mid] + N[i][mid]*.001 for i in range(1, NY - 1)], [.0030] + [.0058]*(NY - 4) + [.0030], O1, 'Metal', n=5)
    for i in (2, 6):          # dos filetes que cruzan
        m.tubo([A[i][j] + N[i][j]*.0008 for j in range(1, NG - 1)], [.0034]*(NG - 2), O2, 'Metal', n=4, jit=0)
    c = en_torso(.812, 0); nudo(m, ['Peto'], c, X, Y, Z, .062, .0062, O1, .006)
    for s in (1, -1):          # tres filetes que caen como plumas a cada lado
        for g0, g1, y0, y1 in ((.36, 1.02, .905, .775), (.62, 1.20, .930, .820), (.92, 1.36, .945, .868)):
            Q = []
            for t in np.linspace(0, 1, 11): g = s*(g0 + (g1 - g0)*t**.8); y = y0 + (y1 - y0)*t**1.7; Q.append((en_torso(y, g, .3), -uni(V(math.sin(g), 0, math.cos(g)))))
            Q = [q for q in m.pegar(['Peto'], [a for a, _ in Q], [b for _, b in Q], .6) if q]; m.trazo(Q, .0125, .0075, O2, 'Metal', perfil=lambda u: .35 + .65*math.sin(math.pi*min(1, u*1.15)) if u < .92 else .1)
        for y, g in ((.950, 1.22), (.770, 1.20), (.945, .30)): q = m.pegar(['Peto'], [en_torso(y, s*g, .3)], [-uni(V(math.sin(s*g), 0, math.cos(g)))], .6)[0]; m.gema(q[0] + q[1]*.002, q[1], .0085, .006, O0, 'Metal', n=8)          # remaches
    q = m.pegar(['Peto'], [V(0, .912, .6)], [-Z], 1.0)[0]; c, n = q[0], uni(q[1] + Z); u = uni(cruz(n, X)); u = u if u[1] > 0 else -u; m.gema(c + n*.002, n, .036, .010, O2, 'Metal', n=14, arriba=u); aro(m, c + n*.006, n, .031, .0060, O1, 'Metal', n=16, n2=5, arriba=u); m.gema(c + n*.008, n, .0265, .018, T2, 'Pico', n=6, h2=.004, arriba=u, jit=.16); m.piedra = (c + n*.016, n)
    for s in (1, -1):
        for i, (a, L) in enumerate(((.62, .082), (.28, .078), (-.06, .064))): d = uni(X*s*math.cos(a) + u*math.sin(a) - n*(.10 + .10*i)); m.mechon(c + X*s*.026 + u*(.010 - .010*i) + n*(.007 - .002*i), d, L, .0125, .0055, O2, O0, arriba=n, dobla=-n*.40 - u*.12, perfil=CORTO, mat='Metal')
    m.pieza('LuzPeto', c, 'Peto', escala=.002); m.gema(c + n*.0085, n, .0285, .021, BLANCO, 'FxAurora', n=6, h2=.004, arriba=u); aro(m, c + n*.010, n, .0405, .0030, BLANCO, 'FxAurora', n=20, n2=4, arriba=u)
    # faldar: tres láminas que se montan
    m.en('Torso'); ab = lambda y: float(np.interp(y, [q[0] for q in CADERA], [q[2] for q in CADERA]))
    for i, y0 in enumerate((.745, .716, .688)):
        G = [[en_torso(y0 - dy, g, .006 + .0045*i + .010*t) for g in np.linspace(-1.75, 1.75, 21)] for t, dy in ((0, 0), (.5, .018), (1, .040))]; placa(m, G, .007, lambda a, j, c, n: mz(A3, A1, lim_(.40 + .5*n[1] + .25*n[2])), (.0040, O2 if i % 2 else O1), hacia=hacia)
    # tirantes de cuero que pasan entre las alas
    for s in (1, -1):
        P = [en_torso(y, s*g, .010) for y, g in ((.965, .95), (.992, 1.35), (.985, 1.85), (.940, 2.30), (.880, 2.55), (.820, 2.35), (.780, 1.95), (.770, 1.60))]; m.tubo(P, [.017]*len(P), L2, 'Seda', n=6, arriba=Y, aplana=.42); m.caja(P[1] + Y*.012, uni(P[2] - P[0]), Z, Y, (.013, .017, .005), O1, 'Metal', b=.3)

def cuello(m):
    m.pieza('Cuello', (0, .990, .020), 'Pecho')
    m.loft([ovalo(V(0, y, z), X, Z, w, a, b, n=14, p=2.2) for y, w, a, b, z in ((.970, .098, .088, .082, .018), (1.020, .100, .092, .084, .026), (1.070, .106, .098, .090, .036), (1.120, .110, .100, .094, .044), (1.150, .098, .090, .084, .048))], lambda u, k, c, n: mz(D3, D2, lim_(.5 + .5*n[1])))
    for y, n, L, k in ((.998, 15, .165, 0), (1.034, 15, .150, .35), (1.072, 14, .130, .70), (1.110, 13, .105, 1.0)):          # la golilla: las plumas de lanza doradas del águila real
        peinar(m, 'Cuello', vuelta(V(0, 0, .030), y, 0, math.pi*.95, n, .4), V(0, -1, 0), L, .037, mz(D3, D2, k), mz(D1, D0, .2 + .8*k), alza=.80 - .22*k, t=.016, adentro=.42, perfil=PLUMA)
    m.pieza('Manto', (0, .985, .0), 'Pecho')          # el manto: baja por los hombros y la espalda, y adelante deja ver el torques
    for y, r, n, L, k, a0 in ((.955, .175, 17, .175, 0, .86), (.985, .150, 16, .165, .5, .74), (1.012, .120, 15, .150, 1.0, .62)):
        for i in range(n): g = a0 + (TAU - 2*a0)*i/(n - 1); e = V(math.sin(g), 0, math.cos(g)); w = 1.18 if abs(e[0]) > .5 else 1.0; m.mechon(V(e[0]*r*w, y, e[2]*r*.86 + .008), uni(e*(.92 - .20*k) - Y*(.62 + .1*(i % 2))), L*(1 + .08*(i % 2)), .042, .017, mz(D3, D2, k), mz(D1, D0, .15 + .75*k), arriba=uni(Y*.8 + e*.6), dobla=-Y*.42, perfil=PLUMA)
    m.en('Cuello'); P = [V(0, 1.000, .024) + V(math.sin(a)*.137, -.022*math.cos(a), math.cos(a)*.128) for a in np.linspace(.42, TAU - .42, 25)]; col = lambda u, k, c, n: O0 if int(u*48) % 2 else O2; m.tubo(P, [.0135]*25, col, 'Metal', n=7, jit=.03)          # torques de oro trenzado
    for q, d in ((P[0], P[0] - P[1]), (P[-1], P[-1] - P[-2])): bola(m, q + uni(d)*.012, .0215, lambda u, k, c, n: mz(O2, O0, lim_(.5 + .5*n[1])), 'Metal', n=9); m.gema(q + uni(d)*.031, uni(d), .0115, .008, T1, 'Pico', n=6)


# ------------------------------------------------------------------------------ hombreras, cinturón y falda
SILLA = V(-.268, 1.030, -.012)          # donde va sentada Chisme
def hombrera(m):
    """Solo en el hombro izquierdo: tres placas como plumas, con cresta. Es el asiento de Chisme. En el derecho, una correa con argolla y un jirón de capa."""
    s = -1; c = V(s*.205, .935, -.004); m.pieza('Hombrera', c, 'Pecho')
    for i, (r, dy, la) in enumerate(((.112, .020, 0), (.108, -.018, 1), (.098, -.058, 2))):
        G = []
        for t in np.linspace(0, 1, 6):
            F = []; a = math.radians(14 + 66*t)          # desde arriba hacia el costado
            for g in np.linspace(-1.25, 1.25, 11): e = V(s*math.sin(a)*math.cos(g*.9), math.cos(a) - .10*abs(g)*t, math.sin(g*.9)*(.62 + .38*math.sin(a))); F.append(c + V(s*.018*la, dy, 0) + uni(e)*r*(1 + .04*t))
            G.append(F)
        placa(m, G, .010, lambda a, j, q, n: mz(A3, A0, lim_(.40 + .55*n[1] + .10*(j == 5))), (.0066, O1), hacia=lambda q, c=c: q - c + V(-s*.02, 0, 0))
        m.tubo([G[a][5] + uni(G[a][5] - c)*.011 for a in range(1, 6)], [.0055]*5, O2, 'Metal', n=5)
    m.gema(c + V(s*.120, .010, 0), uni(V(s, .35, 0)), .020, .012, R1, 'Pico', n=8); aro(m, c + V(s*.120, .010, 0), uni(V(s, .35, 0)), .021, .0052, O1, 'Metal', n=14, n2=5)
    m.en('Pecho'); d = 1; q = V(.176, .984, .058); aro(m, q, uni(V(.6, .5, .7)), .024, .0058, O1, 'Metal', n=16, n2=5)
    m.pieza('Jiron', q + V(.004, -.012, .004), 'Pecho'); b = q + V(.004, -.012, .004)          # jirón de la capa vieja: lo que quedó después del dragón
    T = [[b + V(x*w, -y, .012*math.sin(x*3.4 + y*20) + .010*y) for x in np.linspace(-1, 1, 7)] for y, w in ((0, .012), (.030, .036), (.080, .046), (.130, .050), (.172, .046))]
    for j, h in enumerate((.030, -.010, .038, .004, .044, -.006, .020)): T[-1][j] = T[-1][j] - Y*h
    for z, cc in ((1, None), (-1, R3)): malla(m, T, (lambda i, j, c, n: O1 if i == 0 else (P4 if i == 3 and j % 2 else mz(R2, R1, lim_(.4 + .5*n[1] + .3*n[2])))) if z > 0 else cc, 'Seda', hacia=lambda c, z=z: Z*z)

def cinturon(m):
    m.en('Cadera'); A = np.linspace(-math.pi, math.pi, 41); cad = lambda y, i: float(np.interp(y, [q[0] for q in CADERA], [q[i] for q in CADERA]))
    def pt(y, g, o): s, c = math.sin(g), math.cos(g); u, v = math.copysign(abs(s)**.87, s), math.copysign(abs(c)**.87, c); q = V(u*cad(y, 1), 0, v*(cad(y, 2) if c > 0 else cad(y, 3))); return V(0, y, cad(y, 4)) + q + uni(q)*o
    m.en_cadera = pt; filas = [[pt(y, g, o) for g in A] for y, o in ((.682, .014), (.678, .030), (.632, .034), (.628, .016))]
    malla(m, filas, lambda i, j, c, n: L2 if i != 1 else (L1 if j % 4 else L0), 'Seda', hacia=lambda c: V(c[0], 0, c[2]) if .630 < c[1] < .680 else V(0, 1 if c[1] > .655 else -1, 0), jit=.03)
    for y in (.680, .630): m.tubo([pt(y, g, .031) for g in A], [.0050]*41, O2, 'Metal', n=5, tapas=(False, False))
    for i in range(-8, 9):
        if abs(i) < 2: continue
        g = i*.33; p = pt(.655, g, .034); m.gema(p, uni(V(math.sin(g), 0, math.cos(g))), .0095, .006, O1, 'Metal', n=4)
    c = pt(.652, 0, .040); m.gema(c, Z, .058, .010, O2, 'Metal', n=18, h2=.010); aro(m, c + Z*.004, Z, .052, .0070, O1, 'Metal', n=22, n2=6); m.gema(c + Z*.006, Z, .043, .006, R2, 'Pico', n=16)          # hebilla: cabeza de águila de perfil
    P = [(-.022, -.022), (-.024, .006), (-.012, .024), (.006, .024), (.018, .014), (.030, .006), (.030, -.008), (.022, -.002), (.010, -.002), (.006, -.022)]; o = c + Z*.014; Q = np.array([o + X*x + Y*y for x, y in P]); m.loft([Q - Z*.004, Q + Z*.003], O0, 'Metal', jit=.02); m.gema(o + V(.004, .010, .004), Z, .0044, .002, R3, 'Pico', n=6)

def faldas(m):
    """Seis tiras de escamas de acero y un paño carmesí adelante con un nudo bordado; debajo, plumas."""
    pt = m.en_cadera; m.tiras = []
    for i, (g, L) in enumerate(((.62, .150), (-.62, .150), (1.28, .165), (-1.28, .165), (2.02, .150), (-2.02, .150))):
        p = pt(.632, g, .022); e = uni(V(math.sin(g), .10, math.cos(g))); lat = uni(cruz(Y, e)); nm = f'Tira{i}'; m.pieza(nm, p, 'Cadera'); w = .054
        malla(m, [[p + lat*x*w + e*(.000 + .004*(1 - abs(x))) - Y*y for x in (-1, -.5, 0, .5, 1)] for y in (0, L*.5, L)], L3, 'Seda', hacia=lambda c, e=e: -e); malla(m, [[p + lat*x*w + e*(.004 + .004*(1 - abs(x))) - Y*y for x in (-1, -.5, 0, .5, 1)] for y in (0, L*.5, L)], L2, 'Seda', hacia=lambda c, e=e: e)
        for j in range(4):
            n = 3 if j % 2 == 0 else 2; y = .004 + L*.235*j
            for k in range(n): x = (k - (n - 1)/2)*.036; b = p + lat*x + e*(.010 + .001*j) - Y*y; m.mechon(b, uni(-Y + e*.16), .058, .0215, .0070, mz(A3, A2, .5), A0 if (j + k) % 2 else A1, arriba=e, dobla=-e*.10, perfil=((0, .80), (.45, 1.0), (.80, .72), (1, .10)), mat='Metal'); m.gema(b + e*.007 - Y*.012, e, .0042, .003, O1, 'Metal', n=5)
        b = p + e*.008 - Y*(L + .004); m.tubo([b - lat*w*.92, b + lat*w*.92], [.0058, .0058], O2, 'Metal', n=5); m.mechon(b, uni(-Y), .030, .012, .006, O1, O2, arriba=e, perfil=CORTO, mat='Metal')
    # el paño de adelante, en tres tramos que cuelgan uno del otro
    p = pt(.622, 0, .030); Ys = (0, .092, .184, .268); Ws = (.050, .058, .066, .070)
    for i in range(3):
        nm = f'Falda{i}'; q = p - Y*Ys[i]; m.pieza(nm, q, 'Cadera' if i == 0 else f'Falda{i - 1}'); y0, y1 = Ys[i] - (.004 if i else 0), Ys[i + 1]
        fila = lambda t, z: [p + V(x*(Ws[i]*(1 - t) + Ws[i + 1]*t), -(y0*(1 - t) + y1*t) - (.028*(1 - abs(x)) if i == 2 and t > .99 else 0), z - .010*abs(x)**2) for x in np.linspace(-1, 1, 9)]
        malla(m, [fila(t, .004) for t in (0, .25, .5, .75, 1)], lambda a, j, c, n: O1 if j in (0, 7) else mz(R2, R1, lim_(.55 + .35*n[1] + .12*(j % 2))), 'Seda', hacia=lambda c: Z, jit=.02); malla(m, [fila(t, -.002) for t in (0, .5, 1)], R3, 'Seda', hacia=lambda c: -Z)
        if i == 2:
            for j in range(9): x = -1 + .25*j; b = p + V(x*Ws[3], -Ys[3] - .028*(1 - abs(x)), .003); m.mechon(b, uni(V(x*.10, -1, 0)), .034, .0072, .0050, O1, O0 if j % 2 else O2, arriba=Z, perfil=((0, .6), (.6, 1), (1, .4)), mat='Seda')
    m.en('Falda1'); nudo(m, ['Falda1', 'Falda0', 'Falda2'], p - Y*.140 + Z*.01, X, Y, Z, .036, .0040, O0, .003, 'lazo')
    # la enagua de plumas
    m.en('Cadera'); 
    for i in range(17): g = -math.pi*.96 + TAU*.96*i/16; b = pt(.612, g, .004); e = V(math.sin(g), 0, math.cos(g)); m.mechon(b, uni(-Y + e*.42), .150 + .012*(i % 2), .040, .012, P3, P1 if i % 2 else P2, arriba=e, dobla=-e*.22, perfil=REDONDA)


# ------------------------------------------------------------------------------ piernas: calzones de plumas, grebas y garras
def garra_pie(m, b, d, L, g, k=1.0, uña=.052):
    """Un dedo con escamas y su uña curva."""
    P = [b + d*L*u + Y*(.012*math.sin(math.pi*u)*k - .006*u) for u in (0, .30, .62, .92)]; m.tubo(P, [g, g*.98, g*.86, g*.74], lambda u, kk, c, n: mz(Y2, Y0, lim_(.40 + .55*n[1])), 'Pico', n=8, jit=.03)
    for u in (.16, .40, .64): i = b + d*L*u + Y*(.012*math.sin(math.pi*u)*k - .006*u); m.mechon(i - d*.010 + Y*g*.80, uni(d + Y*.12), .026, g*.82, .0055, Y1, Y0, arriba=Y, perfil=((0, .8), (.6, 1), (1, .5)), mat='Pico')          # escamas
    q = P[-1] - d*.004; h = uña; m.tubo([q - d*.004, q + d*h*.36 + Y*h*.10, q + d*h*.72 - Y*h*.06, q + d*h*.92 - Y*h*.34], [g*.74, g*.66, g*.42, .0008], [S2, S3], 'Pico', n=7, jit=.03)
def piernas(m):
    m.pies = {}
    for l, s in (('D', 1), ('I', -1)):
        cad, rod, tob = lado(CADP, s), lado(ROD, s), lado(TOB, s); m.pieza('Muslo' + l, cad, 'Cadera'); d = uni(rod - cad); L = np.linalg.norm(rod - cad)
        m.hueso(cad, rod, [(-.30, .052, .056, .060), (-.05, .082, .086, .092), (.25, .086, .088, .090), (.62, .070, .070, .070), (.90, .052, .050, .050), (1.05, .036, .036, .036)], lambda u, k, c, n: mz(P4, P2, lim_(.4 + .5*n[1])), n=12, p=2.3)
        for t, n, Lp, k in ((.92, 9, .072, 0), (.68, 10, .086, .33), (.42, 11, .094, .66), (.12, 11, .096, 1.0)): c = mz(cad, rod, t); peinar(m, 'Muslo' + l, vuelta(V(c[0], 0, c[2]), c[1], s*.25, 2.75, n, .3), d, Lp, .036, mz(P3, P2, k), mz(P1, P0, .25 + .45*k), alza=.30, perfil=REDONDA)
        m.pieza('Pantorrilla' + l, rod, 'Muslo' + l); d = uni(tob - rod); L = np.linalg.norm(tob - rod); S_, N_ = marco(d, Z); N_ = N_ if N_[2] > 0 else -N_; S_ = uni(cruz(N_, d))
        m.loft([ovalo(rod + d*L*t, S_, N_, r, r, n=10, p=2.2) for t, r in ((-.14, .030), (-.04, .044), (.12, .046), (.40, .036), (.80, .029), (1.06, .030))], lambda u, k, c, n: mz(Y3, Y1, lim_(.45 + .45*n[1] + .3*n[2])), 'Pico', jit=.03)
        for j in range(6): t = .30 + .125*j; m.loft([ovalo(rod + d*L*(t + z), S_, N_, r, r, n=10, p=2.2) for z, r in ((-.035, .032 - .003*(j > 2)), (.0, .036 - .003*(j > 2)), (.035, .031 - .003*(j > 2)))], lambda u, k, c, n: Y2 if u < .5 else Y1, 'Pico', jit=.03)
        # greba: canilla de acero con cresta, y rodillera con alita
        G = [[rod + d*L*t + (S_*math.sin(g) + N_*math.cos(g))*(r + .012*math.exp(-(g/.25)**2)) for g in np.linspace(-1.45, 1.45, 11)] for t, r in ((.16, .054), (.34, .053), (.58, .046), (.84, .042), (.98, .046))]; placa(m, G, .009, lambda i, j, c, n: mz(A3, A0, lim_(.36 + .30*n[1] + .55*n[2])), (.0052, O1), hacia=lambda c, a=rod, e=d: c - (a + e*np.dot(c - a, e)))
        m.gema(rod + N_*.040 + Y*.006, uni(N_ + Y*.25), .046, .030, A1, 'Metal', n=10, aplana=1.12); aro(m, rod + N_*.046 + Y*.006, uni(N_ + Y*.25), .042, .0060, O1, 'Metal', n=16, n2=5, r2=.047); m.gema(rod + N_*.070 + Y*.012, uni(N_ + Y*.25), .014, .010, R1 if s > 0 else T1, 'Pico', n=6)
        for j, a in enumerate((.95, .55, .15)): m.mechon(rod + S_*s*.040 + N_*.028 + Y*(.010 - .010*j), uni(S_*s*math.cos(a) + Y*math.sin(a) - N_*.55), .062 - .008*j, .0125, .0060, O2, O0, arriba=uni(S_*s + N_), perfil=CORTO, mat='Metal')
        for t in (.30, .86): m.tubo([rod + d*L*t - (S_*math.sin(g) + N_*math.cos(g))*(.047 if t < .5 else .038) for g in np.linspace(-1.5, 1.5, 9)], [.0095]*9, L2, 'Seda', n=5, arriba=d, aplana=.5)          # correas de atrás
        m.pieza('Pie' + l, tob, 'Pantorrilla' + l); b = tob + V(0, -.078, .030); m.loft([ovalo(tob + V(0, y, z), X, Z, w, a, b_, n=11, p=2.2) for y, w, a, b_, z in ((.016, .028, .030, .030, .000), (-.020, .034, .038, .036, .006), (-.060, .044, .052, .044, .016), (-.088, .046, .056, .046, .020), (-.104, .036, .044, .036, .020))], lambda u, k, c, n: mz(Y3, Y1, lim_(.45 + .55*n[1])), 'Pico', jit=.03)
        for a, L_, g in ((0, .118, .0225), (.62, .100, .0200), (-.62, .100, .0200)): e = V(math.sin(a), 0, math.cos(a)); garra_pie(m, b + e*.026, e, L_, g)
        garra_pie(m, b - Z*.030, uni(V(-s*.15, 0, -1)), .056, .0180, .6, .048)
        if s > 0: e = V(math.sin(-.62), 0, math.cos(.62)); q = b + e*.080 + Y*.004; aro(m, q, e, .0225, .0050, O1, 'Metal', n=14, n2=5); m.gema(q + Y*.024, Y, .0090, .008, T1, 'Pico', n=6)          # un anillo en un dedo del pie
        for n_, g in ((9, 1.0),): peinar(m, 'Pantorrilla' + l, vuelta(V(rod[0], 0, rod[2] - .004), rod[1] - .012, math.pi, 1.30, n_, .3), d, .066, .026, P3, P1, alza=.35, perfil=REDONDA)
        m.pies[l] = dict(bola=V(tob[0], 0, tob[2] + .105), taco=V(tob[0], 0, tob[2] - .030))


# ------------------------------------------------------------------------------ brazos y manos con garras
def brazos(m):
    m.palma_off = {}
    for l, s in (('D', 1), ('I', -1)):
        hom, cod, mun = lado(HOM, s), lado(COD, s), lado(MUN, s); m.pieza('Brazo' + l, hom, 'Pecho'); d = uni(cod - hom)
        m.hueso(hom, cod, [(-.28, .040, .046, .050), (-.06, .058, .062, .066), (.30, .056, .058, .060), (.75, .044, .046, .048), (1.08, .034, .036, .036)], lambda u, k, c, n: mz(P4, P2, lim_(.45 + .5*n[1])), n=11, p=2.3)
        for t, n, L, k in ((.70, 9, .070, 0), (.40, 9, .080, .5), (.08, 9, .084, 1.0)): c = mz(hom, cod, t); peinar(m, 'Brazo' + l, vuelta(V(c[0], 0, c[2]), c[1], s*1.0, 2.6, n, .3), d, L, .030, mz(P3, P2, k), mz(P1, P0, .2 + .5*k), alza=.26, perfil=REDONDA)
        m.pieza('Antebrazo' + l, cod, 'Brazo' + l); d = uni(mun - cod); L = np.linalg.norm(mun - cod); S_, N_ = marco(d, Y); fu = uni(V(s, 0, 0) - d*d[0]*s)
        m.loft([ovalo(cod + d*L*t, S_, N_, r, r, n=10, p=2.3) for t, r in ((-.16, .030), (.0, .042), (.18, .046), (.60, .038), (1.04, .028))], lambda u, k, c, n: mz(P4, P2, lim_(.45 + .5*n[1])), jit=.03)
        for j, a in enumerate((-.5, 0, .5)): m.mechon(cod - d*.010 + fu*.022 + N_*a*.040, uni(-d*.9 + fu*.35 + N_*(.35 + a*.4)), .100 - .014*abs(j - 1), .022, .012, P2, P0, arriba=fu, perfil=PLUMA)          # plumas del codo
        if s > 0:          # brazal de acero con nudo de oro
            G = [[cod + d*L*t + (S_*math.sin(g) + N_*math.cos(g))*r for g in np.linspace(-math.pi, math.pi, 17)] for t, r in ((.14, .056), (.24, .054), (.55, .048), (.84, .044), (.94, .050))]
            malla(m, G, lambda i, j, c, n: mz(A3, A0, lim_(.40 + .55*n[1])), 'Metal', hacia=lambda c, a=cod, e=d: c - (a + e*np.dot(c - a, e)), jit=.02); malla(m, [[a*.9 + (cod + d*np.dot(a - cod, d))*.1 for a in G[q]] for q in (0,)] + [G[0]], A3, 'Metal', hacia=lambda c, e=d: -e); malla(m, [G[-1], [a*.8 + (cod + d*np.dot(a - cod, d))*.2 for a in G[-1]]], A3, 'Metal', hacia=lambda c, e=d: e)
            for q in (0, -1): m.tubo(G[q], [.0058]*17, O1, 'Metal', n=5, tapas=(False, False))
            c = cod + d*L*.54 + fu*.05; nudo(m, ['Antebrazo' + l], c, d, uni(cruz(fu, d)), fu, .030, .0040, O1, .003, 'ocho')
        else:          # vendas de cuero cruzadas con una cinta carmesí
            for j in range(6): t = .16 + .135*j; r = float(np.interp(t, (.0, .18, .60, 1.04), (.042, .046, .038, .028))) + .007; e = uni(d + S_*.22*(-1)**j); a, b = marco(e, Y); m.loft([ovalo(cod + d*L*(t + z), a, b, r*k, r*k, n=11, p=2) for z, k in ((-.066, .96), (-.030, 1.06), (.030, 1.06), (.066, .96))], R1 if j == 4 else (L1 if j % 2 else L2), 'Seda', jit=.03)
        # la mano: los dedos van hacia +z y la palma mira hacia el cuerpo
        m.pieza('Mano' + l, mun, 'Antebrazo' + l); q = lambda x, y, z: mun + V(-s*x, y, z)
        m.loft([ovalo(q(x, 0, z), X, Y, w, h, h, n=10, p=2.5) for z, x, w, h in ((-.018, .0, .020, .022), (.002, .0, .025, .030), (.030, .002, .025, .038), (.050, .004, .022, .040), (.058, .005, .015, .034))], lambda u, k, c, n: mz(Y3, Y1, lim_(.45 + .5*n[1] + .2*s*n[0])), 'Pico', jit=.03)
        peinar(m, 'Mano' + l, [(q(-.3, y, z), V(-s, 0, 0), 0) for y, z in ((-.020, .000), (0, -.004), (.020, .000))], V(0, 0, 1), .050, .017, P3, P1, alza=.18, perfil=PLUMA)
        m.pieza('Dedos' + l, q(.004, 0, .050), 'Mano' + l); g = .0148
        for j, y in enumerate((-.027, .0, .027)): m.tubo([q(.004, y, .044), q(.005, y, .062), q(.007, y, .084)], [g, g*1.04, g*.92], lambda u, k, c, n: mz(Y2, Y0, lim_(.45 + .5*n[1] + .25*s*n[0])), 'Pico', n=7, jit=.03); m.gema(q(-.010, y, .060), V(s, 0, 0), .0110, .004, Y0, 'Pico', n=6)
        m.pieza('Puntas' + l, q(.007, 0, .084), 'Dedos' + l)
        for j, y in enumerate((-.027, .0, .027)): m.tubo([q(.007, y, .080), q(.010, y, .100), q(.016, y, .114)], [g*.92, g*.90, g*.72], lambda u, k, c, n: mz(Y2, Y0, lim_(.45 + .5*n[1])), 'Pico', n=7, jit=.03); m.tubo([q(.014, y, .110), q(.021, y, .126), q(.034, y, .137)], [g*.70, g*.52, .0008], [S2, S3], 'Pico', n=6, jit=.02)
        b = q(.010, .034, .012); m.pieza('Pulgar' + l, b, 'Mano' + l); e = uni(V(-s*.62, .34, .70)); m.tubo([b - e*.008, b + e*.022, b + e*.044], [g*1.02, g, g*.80], lambda u, k, c, n: mz(Y2, Y0, lim_(.45 + .5*n[1])), 'Pico', n=7, jit=.03); m.tubo([b + e*.040, b + e*.058 + V(-s*.004, -.003, 0), b + e*.070 + V(-s*.010, -.012, 0)], [g*.76, g*.52, .0008], [S2, S3], 'Pico', n=6)
        m.palma_off[l] = V(-s*.036, 0, .062)          # centro de lo que agarra


# ------------------------------------------------------------------------------ las alas: capa cuando están plegadas, aurora cuando se abren
AL_S = V(.076, .958, -.158); AL_L = dict(h=.29, a=.39, m=.18); ABIERTA = dict(h=34., a=12., m=2.); PLEGADA = dict(h=-36., a=114., m=-78.)
def remeras():
    """(nombre, tipo, hueso, fracción, largo, medio ancho, ángulo abierta, ángulo plegada, pila plegada) de cada pluma larga."""
    R = []
    for i in range(3): R.append((f'T{i}', 'T', 'h', .42 + .27*i, .33 + .035*i, .050, -96 + 3*i, -86 - 1.5*i, .036 - .004*i))
    for i in range(8): R.append((f'S{i}', 'S', 'a', .05 + .127*i, .420 + .012*i, .0500, -88 + 2.8*i, -88 - 1.4*i, .024 - .0034*i))
    for i in range(9): u = i/8; R.append((f'P{i}', 'P', 'm', .03 + .115*i, (.520, .570, .620, .665, .705, .730, .730, .695, .615)[i], .0440 - .0010*i, -66 + 98*u**1.12, -100 + 1.0*i, -.008 - .0026*i))
    return R
REM = remeras()
def ala_puntos(s, ang=ABIERTA):
    o = lado(AL_S, s); P = {'h': o}; d = lambda a: V(s*math.cos(math.radians(a)), math.sin(math.radians(a)), 0); P['a'] = P['h'] + d(ang['h'])*AL_L['h']; P['m'] = P['a'] + d(ang['a'])*AL_L['a']; P['f'] = P['m'] + d(ang['m'])*AL_L['m']; return P
def pluma_larga(m, p0, d, n, L, w, tipo, i, u_):
    """Una remera: por afuera (n) chocolate con bandas y filo de oro; por adentro, la aurora. Encima, dos cobertoras que la acompañan siempre."""
    S_ = uni(cruz(d, n)); per = ((0, .34), (.08, .74), (.30, 1.0), (.52, .96), (.66, .66), (.90, .52), (.97, .30), (1, .05)) if tipo == 'P' and i > 2 else ((0, .34), (.10, .78), (.45, 1.0), (.80, .94), (.93, .66), (1, .14)); t = .0075
    comba = lambda u: -n*(.05*L*u*u); c_ = lambda u: p0 + d*L*u + comba(u); secs = [np.array([c_(u) + S_*w*f, c_(u) + n*t*min(1, f*1.3), c_(u) - S_*w*f, c_(u) - n*t*.5]) for u, f in per]
    o_ = .5 + .5*math.sin(u_*7.0 + .6); A = [V3*.45, mz(V3, T3, .55), mz(T3, T2, .40 + .35*o_), mz(T2, T1, .10 + .50*o_), mz(mz(T2, V2, .6), V1, .45), mz(V1, V0, .45)]
    def col(u, k, c, nn):
        if np.dot(nn, n) > 0:
            if u > .93: return O1 if tipo != 'P' else mz(P4, O2, .55)
            if .44 < u < .56 or .70 < u < .78: return mz(P1, P0, .35)
            return mz(P2, P4, lim_(u*1.15))
        f = u*5; q = min(4, int(f)); return mz(A[q], A[q + 1], f - q)
    m.loft(secs, col, 'Seda', (True, True), .03, .05)
    m.tubo([c_(u) + n*(t + .001) for u in (.02, .45, .92)], [.0052, .0040, .0010], mz(D2, D1, .5), n=4, jit=0, jit_p=0); m.tubo([c_(u) - n*(t*.5 + .0012) for u in (.10, .5, .94)], [.0042, .0036, .0009], BLANCO, 'FxAurora', n=4, jit=0, jit_p=0)
    for o, Lk, wk, c0, c1 in ((.0085, .42 if tipo != 'P' else .33, 1.10, P2, mz(P1, P0, .6)), (.0150, .24 if tipo != 'P' else .19, 1.06, P1, D2)): m.mechon(p0 + n*o - d*.004, d, L*Lk, w*wk, .0080, c0, c1, arriba=n, dobla=-n*.05, perfil=REDONDA)
    m.mechon(p0 - n*.0075 - d*.004, d, L*(.34 if tipo != 'P' else .24), w*1.08, .0060, V3, mz(T3, T2, .4), arriba=-n, dobla=n*.04, perfil=REDONDA)
def alas(m):
    m.ala = {}; m.rem = []
    for l, s in (('D', 1), ('I', -1)):
        P = ala_puntos(s); n = -Z; d_ = {h: V(s*math.cos(math.radians(ABIERTA[h])), math.sin(math.radians(ABIERTA[h])), 0) for h in 'ham'}; m.ala[l] = dict(P=P, d=d_, s=s); padre = 'Pecho'
        for h, r0, r1 in (('h', .046, .036), ('a', .034, .026), ('m', .026, .012)):
            nm = f'Ala{l}{h}'; m.pieza(nm, P[h], padre); padre = nm; d = d_[h]; a, b = P[h], P[{'h': 'a', 'a': 'm', 'm': 'f'}[h]]; up = uni(cruz(n, d)); up = up if up[1] > 0 else -up
            m.loft([ovalo(a + d*AL_L[h]*t, n, up, r*.80, r, r, n=9, p=2.2) for t, r in ((-.10, r0*.6), (.02, r0), (.5, (r0 + r1)/2), (.98, r1), (1.06, r1*.55))], lambda u, k, c, nn: mz(P3, P1, lim_(.45 + .5*nn[1])), jit=.03)
            k_ = {'h': 5, 'a': 7, 'm': 4}[h]          # el borde de ataque: escamitas doradas
            for z in (1, -1):
                for i in range(k_): t = (i + .4)/k_; r = r0*(1 - t) + r1*t; m.mechon(a + d*AL_L[h]*t + n*z*r*.62 + up*r*.45, uni(d*.25 - up*1.0 + n*z*.10), r*2.5, r*.95, .009, (D3 if z > 0 else V3), (mz(D2, D1, .5) if z > 0 else T3), arriba=n*z, perfil=REDONDA)
        for h, q in (('a', .0), ('m', .0)):          # brazal de oro en la muñeca del ala, con su espolón
            pass
        m.en(f'Ala{l}m'); c = P['m']; d = d_['a']; e = uni(cruz(n, d)); e = e if e[1] > 0 else -e
        for t, r, cc in ((-.030, .044, O1), (.0, .046, A1), (.030, .043, O1)): aro(m, c + d*t, d, r*.86, .0085, cc, 'Metal', n=14, n2=5, arriba=e)
        m.gema(c - Z*.042, -Z, .020, .012, T1, 'Pico', n=6); m.tubo([c + e*.034, c + e*.074 + d*.010, c + e*.108 + d*.034], [.014, .010, .0008], [O1, O0], 'Metal', n=6)
        for nom, tipo, h, fr, L, w, aa, ap, pi in REM:
            p0 = P[h] + d_[h]*AL_L[h]*fr; a = math.radians(aa); d = V(s*math.cos(a), math.sin(a), 0); nn = uni(eje_giro(d, -s*math.radians(9))@n); full = f'{nom}{l}'; m.pieza(full, p0, f'Ala{l}{h}'); i = int(nom[1:]); u_ = {'T': .0, 'S': .15 + .05*i, 'P': .5 + .06*i}[tipo]; pluma_larga(m, p0, d, nn, L, w, tipo, i, u_); m.rem.append((full, l, h, fr, aa, ap, pi, tipo, i, L))
def cola(m):
    c = V(0, .590, -.158); m.pieza('Cola', c, 'Cadera')
    for i in range(7):
        f = (i - 3)/3; d = uni(V(f*.36, -.88, -.62)); n = uni(V(f*.30, .55, -.80)); n = uni(n - d*np.dot(n, d)); p0 = c + V(f*.036, 0, .004*abs(f)) - n*.0030*abs(i - 3); L = .300 - .024*abs(f); w = .040; S_ = uni(cruz(d, n))
        secs = [np.array([p0 + d*L*u + S_*w*g, p0 + d*L*u + n*.008, p0 + d*L*u - S_*w*g, p0 + d*L*u - n*.004]) for u, g in ((0, .35), (.15, .8), (.5, 1.0), (.84, 1.02), (.95, .74), (1, .12))]
        m.loft(secs, lambda u, k, q, nn, n=n: (P4 if u > .62 else (W1 if .36 < u < .56 else P2)) if np.dot(nn, n) > 0 else (W2 if u < .6 else P3), 'Seda', jit=.03); m.tubo([p0 + d*L*u + n*.009 for u in (.02, .5, .94)], [.0045, .0036, .0010], D2, n=4, jit=0)
    for i in range(5): f = (i - 2)/2; m.mechon(c + V(f*.040, .012, -.004), uni(V(f*.32, -.80, -.62)), .120, .036, .012, P2, P0, arriba=uni(V(f*.2, .5, -.8)), perfil=REDONDA)


# ------------------------------------------------------------------------------ cabeza
CAB_K, CAB_O = 1.10, V(0, 1.050, .045)          # se modela cómoda y al final se agranda
CRANEO = [(-.178, .052, .048, .052, .004), (-.160, .100, .092, .098, .004), (-.112, .152, .142, .140, .002), (-.040, .180, .170, .156, .000), (.026, .180, .170, .150, -.002), (.080, .158, .150, .134, -.006), (.122, .124, .118, .108, -.012), (.154, .092, .086, .080, -.018), (.176, .066, .058, .056, -.022)]
def color_cabeza(u, k, c, n):
    x, y, z = c - HC; at = lim_((.03 - z)/.12); b = mz(mz(P3, P1, lim_(.40 + .5*n[1] + .25*n[2])), mz(D3, D1, lim_(.45 + .5*n[1])), at); return mz(b, mz(D3, D1, lim_(.45 + .4*n[1])), lim_((-.045 - y)/.05)*.75)
PICO_P = [V(0, -.016, .128), V(0, .000, .180), V(0, -.002, .232), V(0, -.024, .280), V(0, -.066, .312), V(0, -.112, .320), V(0, -.150, .304)]; PICO_W = [.0760, .0690, .0580, .0450, .0310, .0165, .0008]; PICO_H = [.0660, .0640, .0570, .0460, .0340, .0200, .0008]
def cabeza(m):
    m.pieza('Cabeza', (0, 1.050, .045), 'Cuello'); m.cabeza_c = HC.copy(); q = lambda x, y, z: HC + V(x, y, z)
    m.loft([ovalo(q(0, dy, z), X, Y, w, a, b, n=20, p=2.2) for z, w, a, b, dy in CRANEO], color_cabeza, jit=.02)
    # el pico: cera amarilla, cuerno azulado y gancho
    senda(m, [HC + p for p in PICO_P], PICO_W, PICO_H, lambda u, k, c, n: BOCA if n[1] < -.72 and c[1] - HC[1] > -.085 and u < .55 else (mz(Y2, Y0, lim_(.40 + .55*n[1])) if u < .34 else mz(S2 if u < .72 else S3, S0 if u < .62 else S1, lim_(.35 + .6*n[1] + .2*n[2]))), 'Pico', n=12, p=2.2, abajo=[h*.60 for h in PICO_H[:3]] + [h*.66 for h in PICO_H[3:]], jit=.02)
    for s in (1, -1):
        m.gema(q(s*.0640, .008, .182), uni(V(s, .35, .25)), .0105, .003, Y3, 'Pico', n=7, arriba=Z, aplana=.60); m.gema(q(s*.0660, .008, .183), uni(V(s, .35, .25)), .0066, .002, NEGRO, 'Pico', n=6, arriba=Z, aplana=.60)          # fosas nasales
        P = [q(s*x, y, z) for x, y, z in ((.062, -.056, .190), (.074, -.062, .160), (.092, -.066, .134), (.120, -.066, .100), (.146, -.060, .060))]; m.tubo(P, [.0100, .0125, .0125, .0105, .0020], lambda u, k, c, n: mz(Y2, Y0, lim_(.5 + .5*n[1])), 'Pico', n=7, jit=.02)          # la comisura del águila real, que le llega debajo del ojo
    m.loft([ovalo(q(0, -.052, z), X, Y, w, .026, .014, n=10, p=2.2) for z, w in ((.110, .064), (.142, .056), (.170, .040))], BOCA2, jit=.02)
    m.pieza('Mandibula', q(0, -.066, .090), 'Cabeza'); senda(m, [q(0, -.068, .100), q(0, -.067, .160), q(0, -.071, .214), q(0, -.077, .254), q(0, -.078, .270)], [.0610, .0550, .0410, .0215, .0010], [.0180, .0200, .0180, .0115, .0010], lambda u, k, c, n: BOCA if n[1] > .62 else (mz(Y2, Y1, lim_(.45 + .5*n[1])) if u < .34 else mz(S3, S1, lim_(.45 + .5*n[1]))), 'Pico', n=11, p=2.2, jit=.02)
    m.pieza('Lengua', q(0, -.080, .110), 'Mandibula'); m.tubo([q(0, -.068, .124), q(0, -.065, .172), q(0, -.068, .212), q(0, -.072, .232)], [.016, .017, .012, .002], [LENGUA, LENGUA], n=8, arriba=Y, aplana=.42)
    # mejillas y barbilla de plumas
    m.en('Cabeza')
    for s in (1, -1):
        for y, n_, k in ((-.115, 5, 0), (-.085, 6, .4), (-.060, 5, .8)): peinar(m, 'Cabeza', [(HC + V(s*(.10 + .20*t), y, .20*(1 - t) + .02), -uni(V(s*(.10 + .20*t), .02, .20*(1 - t) + .02)), 0) for t in np.linspace(.10, 1, n_)], V(s*.25, -.42, -1), .066, .027, mz(P2, P1, k), mz(D2, D1, .3 + .5*k), alza=.24, t=.012, perfil=PLUMA)
    for s in (1, -1):
        for i, (x, y, z, L, a) in enumerate(((.110, -.082, .086, .080, -.75), (.140, -.070, .050, .094, -.55), (.158, -.042, .010, .100, -.35), (.162, -.090, -.010, .104, -.62), (.140, -.118, .030, .092, -.85), (.100, -.128, .070, .080, -1.0), (.166, .000, -.030, .092, -.20))): m.mechon(q(s*x, y, z), uni(V(s*.70, a*1.1, -.70)), L*1.35, .036, .020, mz(D3, D2, .5), D0 if i % 2 else D1, arriba=uni(V(s, .15, .35)), dobla=V(-s*.25, -.12, 0), perfil=PLUMA)
    for i in range(7): f = (i - 3)/3; a = f*1.15; m.mechon(q(math.sin(a)*.086, -.116 + .010*abs(f), .052 + math.cos(a)*.036), uni(V(math.sin(a)*.35, -1, -.30)), .080, .030, .016, D2, D0, arriba=uni(V(math.sin(a), 0, math.cos(a))), dobla=V(0, 0, -.16), perfil=PLUMA)          # barba de plumas
    for y, n_, L in ((-.02, 9, .130), (-.07, 9, .130), (-.12, 8, .115)): peinar(m, 'Cabeza', vuelta(HC*V(1, 0, 1) + V(0, 0, -.02), HC[1] + y, math.pi, 1.05, n_, .4), V(0, -1, -.25), L, .034, D3, D1, alza=.24, t=.016, adentro=.24, perfil=PLUMA)          # nuca dorada

RO, HONDO, ALTO = .0640, .0420, 1.04; OJO = V(.0990, .006, 0); ANGULO = dict(arriba=30.0, abajo=-42.0)
def ojos(m):
    """Ojos de ámbar bajo una ceja de águila: el hueso de la ceja le da cara de juicio hasta cuando está contenta."""
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        p = m.pegar(['Cabeza'], [V(s*OJO[0], HC[1] + OJO[1], .9)], [V(0, 0, -1)], 1.2)[0][0]; e = uni(V(s*.52, .02, 1)); S, N = marco(e, Y); c = p - e*HONDO; m.ojo[l] = dict(S=S, N=N, e=e, s=s)
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a)); m.en('Cabeza'); aro_ = []
        for i in range(25): a = TAU*i/24; q = m.pegar(['Cabeza'], [p + (S*math.cos(a) + N*math.sin(a)*ALTO)*.0545 + e*.25], [-e], .5)[0]; aro_.append((q[0] if q else p) + e*.001)
        m.tubo(aro_, [.0060]*25, lambda u, k, x, n_: P4 if x[1] > p[1] else mz(P3, D3, .5), n=6, tapas=(False, False), jit=.02, jit_p=0)
        def casquete(aa, r, col, cierra=True, n=20, mat='Pelo'): m.loft([np.array([c + dirp(a, TAU*(k + .5)/n)*r for k in range(n)]) for a in aa], col, mat, tapas=(False, cierra), jit=.01, jit_p=0)
        def pinta(u, k, x, n_):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e)))))); y = float(np.dot(uni(x - c), N))
            if a > 42: return mz(BLANCO, W2, .15)*(.88 + .12*lim_(.7 - 1.6*y))
            if a > 36: return I3
            return mz(I1, I0, lim_(-y*2.9)) if y < 0 else mz(I1, I2, lim_(y*3.1))
        m.pieza('Ojo' + l, c, 'Cabeza')
        for a, b, r in ((-12, 14, .0118), (13, -13, .0056)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b))); m.gema(c + d*RO*1.012, d, r, .0012, BLANCO, 'Brillo', n=9, h2=.002, arriba=N)
        m.pieza('Globo' + l, c, 'Ojo' + l); casquete((106, 84, 62, 46, 40, 31, 18), RO, pinta); m.pieza('Pupila' + l, c + e*RO*1.010, 'Globo' + l); casquete((17.0, 10, 5), RO*1.010, NEGRO)
        def tapa(r, lado_, col):
            pt = lambda th, ph: c + (S*math.cos(th) + (e*math.cos(ph) + N*math.sin(ph))*math.sin(th))*r; TT = np.radians(np.linspace(6, 174, 13)); PH = np.radians((0, 14, 34, 58, 86, 116, 148))*lado_
            for i in range(12):
                for j in range(6):
                    q = np.array([pt(TT[i], PH[j]), pt(TT[i + 1], PH[j]), pt(TT[i + 1], PH[j + 1]), pt(TT[i], PH[j + 1])]); n_ = uni(Modelo._normal(q)); f = uni(q.mean(0) - c)
                    if np.dot(n_, f) < 0: q, n_ = q[::-1], -n_
                    m.cara(q, n_, np.clip(col(j)*(1 + m.az.uniform(-.02, .02)), 0, 1), 'Pelo')
            return pt
        m.pieza('Parpado' + l, c, 'Ojo' + l); pt = tapa(RO*1.080, 1, lambda j: mz(T2, D2, .25) if j < 2 else mz(D3, P2, .4)); th = np.radians(np.linspace(6, 174, 15)); m.tubo([pt(a, .02) + uni(pt(a, 0) - c)*.002 for a in th], [.0062]*15, NEGRO, n=5, jit=0, jit_p=0)          # sombra de aurora en el párpado
        fuera = [pt(np.radians(8 if s > 0 else 172), .02)]; b = fuera[0]
        for j, (a_, L) in enumerate(((.10, .040), (.50, .034))): m.mechon(b, uni(S*s*math.cos(a_) + N*math.sin(a_) - e*.25), L, .0062, .0042, NEGRO, NEGRO, arriba=e, perfil=((0, 1), (.5, .7), (1, 0)))          # pestañas
        m.pieza('Bajo' + l, c, 'Ojo' + l); pt = tapa(RO*1.070, -1, lambda j: mz(D1, D2, .5)); m.tubo([pt(a, -.03) + uni(pt(a, 0) - c)*.001 for a in th], [.0010] + [.0026]*13 + [.0010], mz(D3, P2, .4), n=4, jit=0, jit_p=0)
        m.pieza('Mareo' + l, c + e*RO, 'Ojo' + l, escala=.002); casquete((60, 48, 34, 20, 8), RO*1.034, BLANCO); m.tubo([c + dirp(3 + 36*u, TAU*2.5*u)*RO*1.042 for u in np.linspace(0, 1, 28)], [.0018 + .0036*u for u in np.linspace(0, 1, 28)], I2, n=4, jit=0, jit_p=0)
        m.pieza('Risa' + l, c + e*RO*1.05, 'Ojo' + l, escala=.002); m.tubo([c + dirp(math.degrees(math.atan2(math.hypot(x, y), 1)), math.atan2(y, x))*RO*1.115 for x, y in ((.70*math.cos(a), -.26 + .70*math.sin(a)) for a in np.linspace(.10, math.pi - .10, 13))], [.0036, .0066, .0080, .0088, .0092, .0094, .0094, .0094, .0092, .0088, .0080, .0066, .0036], NEGRO, n=5, jit=0, jit_p=0)
        m.pieza('Equis' + l, c + e*RO*1.09, 'Ojo' + l, escala=.002)
        for a in (45, 135): d = S*math.cos(math.radians(a)) + N*math.sin(math.radians(a)); m.caja(c + e*(RO*1.13), d, cruz(e, d), e, (.033, .0082, .0056), NEGRO, b=.3)
        # la ceja: un arco de plumas pesado que baja hacia el pico
        q = m.pegar(['Cabeza'], [p + N*.046 + e*.3], [-e], .7)[0]; b, nc = q; nc = uni(nc + e*.8); lad = uni(S*s - nc*np.dot(S*s, nc)); alt = uni(cruz(nc, lad)); alt = alt*(1 if alt[1] > 0 else -1); b = b + nc*.020; m.pieza('Ceja' + l, b, 'Cabeza'); m.ojo[l].update(ceja=nc, alt=alt)
        T_ = [((-.062, -.026, .010), .0050), ((-.044, -.014, .014), .0125), ((-.018, .000, .015), .0160), ((.012, .008, .011), .0160), ((.042, .006, .002), .0130), ((.070, -.006, -.014), .0030)]
        m.tubo([b + lad*x + alt*y + nc*(.010 + z) for (x, y, z), g in T_], [g for _, g in T_], lambda u, k, c_, n: mz(P4, P2, lim_(.35 + .6*n[1])), 'Pelo', n=8, arriba=nc, aplana=.80, jit=.04)
        for i in range(5): x = -.046 + .025*i; m.mechon(b + lad*x + alt*(.004 + .008*(i > 0)) + nc*.018, uni(lad*.95 + alt*.42 + nc*.16), .046, .0100, .0070, P3, P1 if i % 2 else P2, arriba=nc, perfil=CORTO)


# ------------------------------------------------------------------------------ el casco con alitas que hablan
def casco(m):
    """Yelmo de cuatro gajos con costillas de oro, aro con remaches, nasal hasta el pico, carrilleras y dos alitas blancas que se paran o se caen."""
    c = HC + V(0, .068, -.020); m.pieza('Casco', c, 'Cabeza'); m.casco_c = c; N_ = 36; R_ = [(-.030, 1.000), (.010, 1.015), (.060, .985), (.105, .880), (.142, .690), (.168, .420), (.182, .120)]
    rx_, rz_ = .189, .188
    def anillo(y, k, o=0.0): return [c + V((rx_*k + o)*math.sin(a), y + .022*math.exp(-((a if a < math.pi else a - TAU)/.95)**2)*lim_((.05 - y)/.08) - .066*lim_((-math.cos(a) - .1)/.9)*lim_((.06 - y)/.09), (rz_*k + o)*math.cos(a)) for a in (TAU*i/N_ for i in range(N_))]
    G = [anillo(y, k) for y, k in R_]; malla(m, G, lambda i, j, q, n: mz(A3, A0, lim_(.32 + .52*n[1] + .30*n[2] + .06*((j//3) % 2))), 'Metal', cierra=True, hacia=lambda q: q - c, jit=.02); m.gema(c + Y*.176, Y, .026, .010, A1, 'Metal', n=10)
    malla(m, [anillo(-.030, 1.0), anillo(-.030, .93), anillo(.03, .90)], A3, 'Metal', cierra=True, hacia=lambda q: V(0, -1, 0) + (c - q)*V(1, 0, 1)*3, jit=.02)
    b0, b1, b2, b3 = anillo(-.034, 1.0, .004), anillo(-.030, 1.0, .015), anillo(.012, 1.012, .015), anillo(.018, 1.012, .002); malla(m, [b0, b1, b2, b3], lambda i, j, q, n: O2 if i != 1 else mz(O2, O0, lim_(.45 + .3*n[1] + .4*n[2])), 'Metal', cierra=True, hacia=lambda q: (q - c)*V(1, .2, 1), jit=.02)          # el aro
    for i in range(0, N_, 3): p = (np.asarray(b1[i]) + b2[i])/2; m.gema(p, uni((p - c)*V(1, 0, 1)), .0072, .005, A0, 'Metal', n=7)
    for a in (0, math.pi/2, math.pi, 3*math.pi/2):          # costillas
        P = [np.array(c + V((rx_*k + .004)*math.sin(a), y + (.02 if y < .02 else 0), (rz_*k + .004)*math.cos(a))) for y, k in R_[1:]] + [c + Y*.186]; m.tubo(P, [.0135, .0130, .0125, .0115, .0100, .0085, .0060], lambda u, k, q, n: mz(O2, O0, lim_(.45 + .5*n[1])), 'Metal', n=6, arriba=V(math.sin(a), 0, math.cos(a)), aplana=.6)
    # remate: una punta con piedra y un nudo grabado en cada gajo de adelante
    m.loft([ovalo(c + Y*y, X, Z, r, r, n=10, p=2) for y, r in ((.176, .024), (.186, .029), (.196, .020), (.206, .014), (.214, .019), (.222, .014))], lambda u, k, q, n: mz(O2, O0, lim_(.5 + .5*n[1])), 'Metal', jit=.02); m.mechon(c + Y*.218, Y, .062, .0125, .0125, A1, A0, arriba=Z, perfil=((0, .6), (.25, 1), (1, 0)), mat='Metal')
    for s in (1, -1): a = s*.78; e = uni(V(math.sin(a), .55, math.cos(a))); ex = uni(cruz(Y, e)); nudo(m, ['Casco'], c + V(0, .078, 0) + e*.10, ex, uni(cruz(e, ex)), e, .036, .0042, O1, .003)
    # el nasal, con forma de pluma
    P = [HC + V(0, y, z) for y, z in ((.096, .170), (.070, .178), (.042, .180), (.018, .184))]; f = V(0, .10, 1); f = uni(f)
    m.loft([np.array([p + X*w, p + f*.013 + X*w*.35, p + f*.013 - X*w*.35, p - X*w, p - f*.006]) for p, w in zip(P, (.034, .023, .018, .004))], lambda u, k, q, n: mz(A2, A0, lim_(.4 + .5*n[1] + .3*n[2])), 'Metal', jit=.02); m.tubo([p + f*.013 for p in P], [.0062, .0056, .0048, .0010], O1, 'Metal', n=5); m.gema(HC + V(0, .108, .184), uni(V(0, .3, 1)), .0165, .012, T2, 'Pico', n=6, jit=.16); aro(m, HC + V(0, .108, .184), uni(V(0, .3, 1)), .0175, .0042, O1, 'Metal', n=14, n2=5)
    # carrilleras: dos hojas detrás de los ojos
    for s in (1, -1):
        G = [[HC + V(s*(.180 - .020*lim_(-y - .02)*8*.1 + .006 - .010*abs(x)), y, .004 + x*w) for x in (-1, -.5, 0, .5, 1)] for y, w in ((.030, .044), (-.010, .046), (-.050, .040), (-.086, .026), (-.112, .006))]; placa(m, G, .009, lambda i, j, q, n: mz(A3, A0, lim_(.45 + .45*n[1] + .25*abs(n[0]))), (.0048, O1), hacia=lambda q, s=s: V(s, 0, .1)); m.gema(HC + V(s*.200, .012, .004), V(s, .1, 0), .015, .008, O1, 'Metal', n=10)
    # las alitas
    m.alita = {}
    for l, s in (('D', 1), ('I', -1)):
        b = c + V(s*.186, .030, -.030); e = uni(V(s*.62, .02, .78)); m.alita[l] = dict(e=e, s=s, atras=uni(V(s*.5, .35, -1)))
        for j, (nm, pd) in enumerate((('Alita' + l, 'Casco'), ('AlitaB' + l, 'Alita' + l))):
            m.pieza(nm, b, pd)
            for i in range(4):
                k = i + 4*j; a = math.radians(100 + 11.5*k); d = uni(V(s*(.30 - .62*math.cos(a)), math.sin(a), .85*math.cos(a) + .12)); L = (.250, .262, .258, .240, .212, .180, .146, .112)[k]; w = .0225; n = uni(e - d*np.dot(e, d))
                m.mechon(b + e*(.010 - .0022*k) + d*.012, d, L, w, .0085, W1 if k % 2 else W0, W0 if k < 5 else W1, arriba=n, dobla=V(0, -.02, -.10) - n*.10, perfil=((0, .45), (.18, .85), (.62, 1.0), (.88, .66), (1, .08)), mat='Seda', jit=.02); m.mechon(b + e*(.020 - .0022*k) + d*.006, d, L*.42, w*.95, .0070, D1, D0, arriba=n, dobla=-n*.10, perfil=REDONDA, mat='Seda')
            if j == 0: m.gema(b + e*.020, e, .031, .014, O1, 'Metal', n=12); aro(m, b + e*.022, e, .024, .0050, O0, 'Metal', n=14, n2=5); m.gema(b + e*.030, e, .0125, .008, R1, 'Pico', n=6)
    m.pieza('LuzCasco', c, 'Casco', escala=.002); f_ = lambda y, k, a: c + V((rx_*k + .017)*math.sin(a), y, (rz_*k + .017)*math.cos(a)); m.gema(HC + V(0, .108, .186), uni(V(0, .3, 1)), .0185, .015, BLANCO, 'FxAurora', n=6)

def trenzas(m):
    """Las plumas doradas de la nuca, trenzadas. Cinco tramos cada una, con aros y una punta amarrada en carmesí."""
    m.trenza = {}
    for l, s in (('D', 1), ('I', -1)):
        b = HC + V(s*.150, -.082, -.020); LS = [.092]*5; q = b.copy(); X_ = [q.copy()]
        for i in range(5):
            nm = f'Tr{l}{i}'; m.pieza(nm, q, 'Cabeza' if i == 0 else f'Tr{l}{i - 1}'); r = .0315 - .0026*i
            for j in range(4):          # gajos en chevrón: tres hebras que se cruzan
                y = -LS[i]*(j + .5)/4; z = 1 if (j + i*4) % 2 else -1
                for f in (1, -1): cc = q + V(z*.010, y, f*.004); d = uni(V(-z*.72, -.70, 0)); m.loft([ovalo(cc + d*r*u, uni(cruz(d, Z)), Z*f, r*w, r*w*.86, r*w*.30, n=8, p=2.1) for u, w in ((-1.15, .12), (-.70, .58), (0, .72), (.70, .56), (1.15, .10))], lambda u, k, x_, n, j=j: mz(D3, D0 if j % 2 else D1, lim_(.42 + .35*n[1] + .40*abs(n[2]))), 'Seda', jit=.03)
            if i in (0, 2): aro(m, q - Y*.006, Y, r*1.02, .0072, O1, 'Metal', n=14, n2=6); aro(m, q - Y*.020, Y, r*.98, .0052, A1 if i else O2, 'Metal', n=14, n2=5)
            if i == 3: bola(m, q - Y*.004, (r*1.10, .015, r*1.10), T1 if s > 0 else V1, 'Pico', n=10)
            q = q - Y*LS[i]; X_.append(q.copy())
        m.loft([ovalo(q + Y*y, X, Z, r_, r_, n=10, p=2) for y, r_ in ((.016, .020), (.010, .027), (-.010, .027), (-.016, .018))], R1, 'Seda', jit=.03)
        for i in range(6): a = TAU*i/6; m.mechon(q - Y*.010, uni(V(math.sin(a)*.32, -1, math.cos(a)*.32)), .082 + .010*(i % 2), .0150, .0100, D2, D0, arriba=V(math.sin(a), 0, math.cos(a)), dobla=V(-math.sin(a), 0, -math.cos(a))*.16, perfil=PLUMA, mat='Seda')
        m.trenza[l] = dict(X=X_, L=LS, punta=q - Y*.070)

def agranda(m):
    for l, s in (('D', 1), ('I', -1)): mu = lado(MUN, s); escalar(m, [n + l for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar')], mu, 1.20); m.palma_off[l] = m.palma_off[l]*1.20
    hij = lambda n: [n] + [h for q in m.orden if m.piezas[q]['padre'] == n for h in hij(q)]; H = [n for n in hij('Cabeza') if not n.startswith('Tr')]; escalar(m, H, CAB_O, CAB_K); f = lambda p: CAB_O + (np.asarray(p, float) - CAB_O)*CAB_K; m.cabeza_c = f(HC); m.casco_c = f(m.casco_c)
    for l in 'DI':          # las trenzas nacen de la cabeza ya agrandada
        b = m.trenza[l]['X'][0]; dv = f(b) - b
        for i in range(5):
            q = m.piezas[f'Tr{l}{i}']; q['pivote'] = q['pivote'] + dv
            for c in q['caras']: c[0] = c[0] + dv
        m.trenza[l]['X'] = [p + dv for p in m.trenza[l]['X']]; m.trenza[l]['punta'] = m.trenza[l]['punta'] + dv


# ------------------------------------------------------------------------------ lo que cuelga del cinturón
def bultos(m):
    pt = m.en_cadera
    # el cuerno de guerra, al lado izquierdo, con su tahalí que cruza el pecho
    c = CUERNO; m.pieza('Cuerno', c, RAIZ_P); P = [c + V(0, .085 - .115*math.cos(a)*1.0 + .0, -.150 + .26*(a/2.2)) for a in np.linspace(.0, 2.2, 10)]; P = [c + V(0, .055*math.cos(a*1.25) - .050 + .06*(a/2.2)**2, -.120 + .24*(a/2.2)) for a in np.linspace(0, 2.2, 10)]; g = [.011, .013, .017, .021, .026, .031, .037, .043, .049, .054]
    m.tubo(P, g, lambda u, k, q, n: mz(W3, W0, lim_(.35 + .45*n[1] + .35*u)) if u > .10 else S2, 'Pico', n=11, arriba=X, jit=.03); m.cuerno_boca = P[0] - c; m.cuerno_p = P[-1] - c; e = uni(P[-1] - P[-2])
    for i, cc in ((0, O1), (3, O1), (6, O2), (9, O1)): d = uni(P[min(i + 1, 9)] - P[max(i - 1, 0)]); aro(m, P[i], d, g[i]*1.02, .0062 if i < 9 else .0080, cc, 'Metal', n=16, n2=6)
    S_, N_ = marco(e, Y); m.loft([ovalo(P[-1] + e*z, S_, N_, r, r, n=11, p=2) for z, r in ((.002, .049), (-.030, .036), (-.055, .020))], NEGRO, 'Seda', tapas=(False, True), hueco=True)
    for i, q in enumerate('123'): j = 4 + i; d = uni(P[j + 1] - P[j - 1]); cifra(m, q, P[j] - X*(g[j] + .002), d, uni(cruz(-X, d)), .026, .0028, R2)
    P = [V(.168, .990, .060), V(.120, .900, .205), V(.020, .800, .205), V(-.080, .715, .150), V(-.172, .652, .050)]          # el tahalí
    m.en('Torso'); O = [(p, uni(V(-p[0], 0, -(p[2] - .005)))) for p in (en_torso(y, g, .3) for y, g in zip(np.linspace(.975, .735, 13), np.linspace(.92, -1.12, 13)))]; Q = m.pegar(['Peto', 'Torso'], [a for a, _ in O], [b for _, b in O], .8); Q = [q[0] + q[1]*.006 for q in Q if q]; m.tubo(Q, [.0150]*len(Q), L1, 'Seda', n=6, arriba=Z, aplana=.42, jit=.03); [m.gema(Q[i] + uni((Q[i])*V(1, 0, 1))*.006, uni(Q[i]*V(1, 0, 1)), .0058, .004, O1, 'Metal', n=6) for i in range(1, len(Q) - 1, 2)]
    # la bolsa de piedras de trueno, a la derecha
    p = pt(.640, 1.72, .030); m.pieza('Bolsa', p, 'Cadera'); c = p + V(.030, -.070, .004); m.tubo([p, p + V(.012, -.022, 0)], [.006, .006], L2, 'Seda', n=5); bola(m, c, (.052, .052, .050), lambda u, k, q, n: mz(L3, L0, lim_(.40 + .5*n[1])), 'Seda', n=11, jit=.05); m.loft([ovalo(c + Y*y, X, Z, r, r, n=11, p=2) for y, r in ((.036, .034), (.046, .024), (.058, .036), (.066, .034))], lambda u, k, q, n: L1 if k % 2 else L2, 'Seda', jit=.05); aro(m, c + Y*.045, Y, .026, .0055, R1, 'Seda', n=12, n2=5); cifra(m, '5', c + V(.050, -.004, .006), uni(V(.12, 0, -1)), Y, .052, .0050, T1, 'Pico')
    for i, (x, z) in enumerate(((.008, .010), (-.012, -.006))): m.gema(c + V(x, .070, z), uni(V(x*8, 1, z*8)), .018, .016, S0 if i else S1, 'Pico', n=6)
    # el pergamino enrollado, atrás a la izquierda
    p = pt(.648, -2.45, .034); m.pieza('Rollo', p, 'Cadera'); d = uni(V(.55, .10, .84)); d = uni(V(1, .18, .2)); a = p + V(-.004, -.012, -.020); S_, N_ = marco(d, Y); m.loft([ovalo(a + d*z, S_, N_, r, r, n=12, p=2) for z, r in ((-.085, .010), (-.080, .030), (.080, .030), (.085, .010))], lambda u, k, q, n: W1 if u > .08 and u < .92 else W3, 'Seda', jit=.03)
    for z in (-.100, .100): m.tubo([a + d*(z - .012), a + d*(z + .012)], [.013, .013], O1, 'Metal', n=8); aro(m, a + d*z*.45, d, .031, .0050, R1, 'Seda', n=14, n2=5)


# ------------------------------------------------------------------------------ la lanza pararrayos y el escudo: se modelan aparte y el actor los lleva a la mano
LANZA = V(1.2, .9, .4); LZ_COLA, LZ_PUNTA = -.640, 1.060          # el mango corre en Y; 0 = donde la toma la mano derecha en reposo
def lanza(m):
    o = LANZA; m.pieza('Lanza', o, RAIZ_P); q = lambda x, y, z=0.0: o + V(x, y, z)
    m.loft([ovalo(q(0, y), X, Z, r, r, n=9, p=2) for y, r in ((-.600, .0150), (-.40, .0170), (0, .0175), (.40, .0170), (.700, .0160))], lambda u, k, c, n: mz(M3_, M1_, lim_(.45 + .4*n[2] + .12*(k % 2))), 'Seda', jit=.04)
    m.loft([ovalo(q(0, y), X, Z, r, r, n=9, p=2) for y, r in ((-.560, .0215), (-.590, .0240), (-.606, .0180))], O1, 'Metal'); m.mechon(q(0, -.600), -Y, .044, .0150, .0150, A2, A0, arriba=Z, perfil=((0, 1), (1, 0)), mat='Metal')          # regatón
    for i in range(9): y = -.075 + .0185*i; m.loft([ovalo(q(0, y + z), uni(V(1, .12, 0)), Z, r, r, n=9, p=2) for z, r in ((-.0088, .0190), (0, .0222), (.0088, .0190))], R1 if i in (0, 8) else (L1 if i % 2 else L2), 'Seda', jit=.03)          # empuñadura
    for y in (-.36, .20, .44, .640): aro(m, q(0, y), Y, .0190, .0052, O1, 'Metal', n=12, n2=5)
    for i, (g, y) in enumerate((('4', .30), ('3', .34), ('2', .38))): cifra(m, g, q(0, y, .0172), X, Y, .026, .0024, O0, 'Metal')
    # cruz de alas: tres plumas de oro por lado
    m.loft([ovalo(q(0, y), X, Z, w, d, n=10, p=2.4) for y, w, d in ((.690, .021, .021), (.704, .034, .029), (.730, .038, .032), (.752, .030, .025), (.772, .020, .016))], lambda u, k, c, n: mz(O2, O0, lim_(.45 + .5*n[1] + .25*n[2])), 'Metal', jit=.02); [m.gema(q(0, .730, z*.031), Z*z, .0155, .012, T2, 'Pico', n=6, jit=.16) for z in (1, -1)]
    for s in (1, -1):
        for i, (a, L) in enumerate(((.92, .172), (.52, .150), (.12, .118), (-.30, .078))): d = V(s*math.cos(a), math.sin(a), 0); [m.mechon(q(s*.024, .738 - .012*i, z*(.004 - .001*i)), d, L, .0180, .0080, O2 if i % 2 else O1, O0, arriba=Z*z, dobla=V(-s*.02, .14, 0), perfil=((0, .5), (.30, 1.0), (.72, .72), (1, 0)), mat='Metal') for z in (1, -1)]
    # la hoja, ancha y con canal
    H = [(.752, .012), (.776, .024), (.806, .052), (.846, .060), (.900, .050), (.960, .034), (1.010, .018), (1.060, .0006)]; Q = []
    for y, w in H: t = .0155*min(1, w/.030); c = min(.0125, w*.40); Q.append(np.array([q(w, y), q(w*.55, y, t*.78), q(c, y, t), q(0, y, t*.45), q(-c, y, t), q(-w*.55, y, t*.78), q(-w, y), q(-w*.55, y, -t*.78), q(-c, y, -t), q(0, y, -t*.45), q(c, y, -t), q(w*.55, y, -t*.78)]))
    m.loft(Q, lambda u, k, c, n: A0 if k in (0, 5, 6, 11) else (mz(T3, T2, .5) if k in (2, 3, 8, 9) else mz(A2, A1, lim_(.5 + .5*n[0]))), 'Metal', jit=.02)
    m.pieza('LuzLanza', q(0, .900), 'Lanza', escala=.002); zz = [(0, .770), (.010, .806), (-.008, .836), (.010, .868), (-.007, .902), (.007, .934), (-.004, .966), (0, 1.010)]
    for z in (1, -1): m.tubo([q(x, y, z*.0125) for x, y in zz], [.0052, .0058, .0058, .0054, .0048, .0040, .0030, .0010], BLANCO, 'FxRayo', n=4, jit=0, jit_p=0)
    P = [q(w + .003, y) for y, w in H[1:]]; [m.tubo([V(o[0] + s*(p[0] - o[0]), p[1], p[2]) for p in P], [.0010] + [.0042]*(len(P) - 2) + [.0010], BLANCO, 'FxRayo', n=4, jit=0, jit_p=0) for s in (1, -1)]
    # dos cintas carmesí amarradas bajo la cruz
    aro(m.en('Lanza'), q(0, .668), Y, .0210, .0078, R1, 'Seda', n=12, n2=6)
    for nm, s, L in (('CintaA', 1, .105), ('CintaB', -1, .085)):
        b = q(s*.012, .664, -.016); pa = 'Lanza'
        for j in range(2):
            m.pieza(f'{nm}{j}', b, pa); pa = f'{nm}{j}'; w = .0165; F = [[b + X*x*w*(1 + .15*t) - Y*L*t + Z*(.007*math.sin(t*6 + j*2)*.8) for x in (-1, 0, 1)] for t in np.linspace(0, 1.04 if j == 0 else 1, 5)]
            if j == 1: F[-1][1] = F[-1][1] + Y*.024
            [malla(m, F, (lambda a, k, c, n: O1 if j == 1 and a == 3 else mz(R2, R1, lim_(.5 + .4*n[1] + .2*(a % 2)))) if z > 0 else R2, 'Seda', hacia=lambda c, z=z: Z*z) for z in (1, -1)]; b = b - Y*L

ESCUDO = V(-1.2, .9, .4); ES_R = .290
def escudo(m):
    """Redondo, de tablas, con un águila pintada, remaches y dos mordiscos del dragón. Adentro, la gallina de tiza."""
    c = ESCUDO; m.pieza('Escudo', c, RAIZ_P); NA, RR = 56, (.082, .110, .150, .190, .225, .252)
    def hueco(a):          # los mordiscos: qué radio queda en cada ángulo
        r = 1.0
        for a0, w, h in ((2.30, .15, .24), (2.62, .12, .18), (5.55, .10, .14)): d = abs((a - a0 + math.pi) % TAU - math.pi); r = min(r, 1 - h*max(0, 1 - (d/w)**2)*(1 - .12*math.cos((a - a0)*70)))
        return r
    z_ = lambda r: .056*(1 - (r/ES_R)**2) - .016; A = [TAU*i/NA for i in range(NA)]; u = lambda a: V(math.sin(a), math.cos(a), 0)
    def pinta(i, j, q, n):
        a = TAU*(j + .5)/NA; k = int(a/(TAU/8) + .5) % 8
        if i == 0: return O1
        if i in (5,): return R3
        return (R1 if k % 2 == 0 else W1)*(1 - .05*(i % 2))
    G = [[c + u(a)*min(r, ES_R*hueco(a) - .010) + Z*z_(r) for a in A] for r in RR + (.268,)]; malla(m, G, pinta, 'Seda', cierra=True, hacia=lambda q: Z, jit=.04)
    B = [[c + u(a)*min(r, ES_R*hueco(a) - .010) + Z*(z_(r) - .020) for a in A] for r in (.0, .06, .13, .20, .268)]; malla(m, B, lambda i, j, q, n: (M1_, M0_, M2_)[int((q[0] - c[0] + 1)/.052) % 3]*(.92 if abs(((q[0] - c[0] + 1)/.052) % 1 - .5) > .42 else 1), 'Seda', cierra=True, hacia=lambda q: -Z, jit=.05)
    P = [c + u(a)*(ES_R*hueco(a) - .008) + Z*(z_(.27) - .008) for a in A]; m.tubo(P + [P[0]], [.0165]*(NA + 1), lambda t, k, q, n: mz(A3, A0, lim_(.42 + .35*n[1] + .4*n[2])), 'Metal', n=7, arriba=Z, tapas=(False, False), jit=.03)
    for i in range(16):
        a = TAU*(i + .5)/16
        if hueco(a) > .97: m.gema(c + u(a)*(ES_R - .012) + Z*(z_(.27) + .008), Z, .0088, .006, O1, 'Metal', n=7)
    aro(m, c + Z*z_(.232), Z, .232, .0068, O2, 'Metal', n=48, n2=5)
    bola(m, c + Z*z_(.0)*.72, (.078, .042, .078), lambda t, k, q, n: mz(A3, A0, lim_(.40 + .35*n[1] + .4*n[2])), 'Metal', n=16, eje=Z, filas=(-.2, .10, .35, .62, .84, .97)); aro(m, c + Z*z_(.08), Z, .080, .0085, O1, 'Metal', n=26, n2=6); m.mechon(c + Z*.066, Z, .034, .0135, .0135, O1, O0, arriba=Y, perfil=((0, 1), (1, 0)), mat='Metal')          # umbo
    # el águila de oro pintada: alas a los lados, cola abajo, cabeza arriba (en relieve bajito)
    def pega(x, y): r = math.hypot(x, y); return c + V(x, y, z_(r) + .0035)
    for s in (1, -1):
        for i in range(6): a = math.radians(28 + 24*i); d = V(math.sin(a)*s, math.cos(a), 0); L = .132 - .010*abs(i - 1.5); p0 = pega(d[0]*.090, d[1]*.090); p1 = pega(d[0]*(.090 + L), d[1]*(.090 + L)); m.mechon(p0, p1 - p0, L, .0175, .0052, O2, O0, arriba=Z, perfil=((0, .45), (.45, 1.0), (.8, .7), (1, 0)), mat='Metal', jit=.02)
    for a in (-.22, 0, .22): d = V(math.sin(a), -math.cos(a), 0); m.mechon(pega(d[0]*.09, d[1]*.09), d + Z*-.18, .118, .0165, .0050, O2, O1, arriba=Z, perfil=((0, .5), (.7, 1.0), (1, .3)), mat='Metal')
    q = pega(0, .118); m.gema(q, Z, .024, .008, O1, 'Metal', n=10); m.mechon(q + V(.016, .004, .002), uni(V(1, -.25, 0)), .030, .0105, .0060, O0, O0, arriba=Z, dobla=V(-.1, -.9, 0), perfil=((0, 1), (.6, .7), (1, 0)), mat='Metal'); m.gema(q + V(.004, .006, .007), Z, .0050, .003, R1, 'Pico', n=6)
    # una flecha rota que nunca se sacó
    p = c + V(-.150, .120, z_(.19)); d = uni(V(-.30, .25, 1)); m.tubo([p, p + d*.105], [.0058, .0058], M1_, 'Seda', n=6); m.mechon(p + d*.100, uni(d + V(.1, .3, 0)), .018, .0070, .0050, M2_, M0_, arriba=Y)
    # adentro: manija y la gallina de tiza (se la dibujó Chisme; ella todavía no sabe)
    b = c - Z*.004; m.caja(b, Y, X, Z, (.120, .014, .008), A2, 'Metal', b=.3); m.tubo([c + V(0, y, z) for y, z in ((-.052, -.006), (-.046, -.036), (.046, -.036), (.052, -.006))], [.0110]*4, L2, 'Seda', n=7)
    t = lambda P_, g=.0038: m.tubo([c + V(-x, y, z_(math.hypot(x, y)) - .0225) for x, y in P_], [g]*len(P_), W0, 'Pelo', n=4, jit=0, jit_p=0); ox, oy, k = .130, -.075, .62
    f = lambda L: [(ox + x*k, oy + y*k) for x, y in L]
    t(f([(-.115, .060), (-.085, .000), (-.040, -.045), (.030, -.050), (.070, -.010), (.078, .050), (.092, .085), (.080, .118), (.052, .122), (.036, .098), (.030, .060), (-.010, .040), (-.060, .052), (-.085, .092), (-.115, .060)])); t(f([(.092, .098), (.122, .088), (.092, .080)])); t(f([(.048, .122), (.046, .146), (.060, .130), (.070, .150), (.080, .122)])); t(f([(-.010, -.048), (-.012, -.085), (-.030, -.092)])); t(f([(.022, -.050), (.022, -.086), (.006, -.094)])); t(f([(-.045, .012), (-.010, -.012), (.022, .010)])); m.gema(c + V(-(ox + .066*k), oy + .100*k, z_(.15) - .0235), -Z, .0052, .002, W0, 'Pelo', n=6)
CUERNO = V(-1.2, .5, -.3)


# ------------------------------------------------------------------------------ Chisme, la ardilla de los recados
CH = SILLA + V(0, .062, 0)          # centro del cuerpo
def chisme(m):
    o = CH; m.pieza('Chisme', o - Y*.055, RAIZ_P); q = lambda x, y, z: o + V(x, y, z)
    m.loft([ovalo(q(0, y, z), X, Z, w, a, b, n=12, p=2.2) for y, w, a, b, z in ((-.062, .020, .020, .022, -.004), (-.050, .044, .046, .044, -.002), (-.018, .052, .054, .048, .000), (.018, .042, .042, .038, .004), (.044, .030, .030, .026, .008), (.056, .020, .020, .018, .010))], lambda u, k, c, n: mz(W1, W0, lim_(.5 + .5*n[1])) if n[2] > .55 else mz(C3, C1, lim_(.50 + .5*n[1])), jit=.03)
    for i in range(5): f = (i - 2)/2; m.mechon(q(f*.022, .022 - .010*abs(f), .040), uni(V(f*.4, -1, .30)), .034, .012, .007, W1, W0, arriba=Z, perfil=CORTO)
    for l, s in (('D', 1), ('I', -1)):
        b = q(s*.034, -.040, .018); m.pieza('ChPie' + l, b, 'Chisme'); bola(m, b + V(s*.004, .004, -.006), (.026, .028, .030), lambda u, k, c, n: mz(C3, C1, lim_(.5 + .5*n[1])), n=9); m.loft([ovalo(b + V(s*.004, -.020, z), X, Y, w, h, .010, n=8, p=2.4) for z, w, h in ((-.012, .011, .010), (.010, .014, .013), (.036, .014, .011), (.046, .008, .006))], lambda u, k, c, n: mz(C3, C2, lim_(.5 + .5*n[1])), jit=.03)
        b = q(s*.034, .026, .012); m.pieza('ChBr' + l, b, 'Chisme'); d = uni(V(s*.35, -.55, .78)); m.tubo([b - d*.008, b + d*.020, b + d*.042], [.0135, .0125, .0095], lambda u, k, c, n: mz(C3, C1, lim_(.5 + .5*n[1])), n=7); bola(m, b + d*.050, .0125, C3, n=7); m.ch_mano = getattr(m, 'ch_mano', {}); m.ch_mano[l] = b + d*.054
    # el morral con los recados enrollados
    m.en('Chisme'); m.tubo([q(-.030, .040, .022), q(0, .006, .056), q(.036, -.024, .040)], [.0046]*3, L2, 'Seda', n=5); m.tubo([q(-.030, .040, .012), q(-.010, .010, -.040), q(.040, -.026, -.010)], [.0046]*3, L2, 'Seda', n=5); c = q(.050, -.030, .018); m.caja(c, V(0, 0, 1), Y, X, (.026, .020, .012), L1, 'Seda', b=.35); m.caja(c + V(.003, .010, 0), V(0, 0, 1), Y, X, (.027, .010, .013), L0, 'Seda', b=.35)
    for i, z in enumerate((-.012, .002, .015)): m.tubo([c + V(-.002, .004, z), c + V(.004 - .002*i, .040 + .006*(i % 2), z*1.5)], [.0070, .0070], (W0, W1, W0)[i], 'Seda', n=8); m.tubo([c + V(.001, .024, z*1.25), c + V(.0015, .029, z*1.3)], [.0082, .0082], (R1, T1, O1)[i], 'Seda', n=8)
    # la cabeza
    h = q(0, .092, .020); m.pieza('ChCab', q(0, .052, .010), 'Chisme'); m.ch_h = h
    m.loft([ovalo(h + V(0, dy, z), X, Y, w, a, b, n=14, p=2.15) for z, w, a, b, dy in ((-.046, .020, .020, .020, 0), (-.036, .040, .038, .038, 0), (-.010, .053, .049, .048, 0), (.018, .050, .045, .046, -.001), (.040, .036, .030, .034, -.006), (.056, .022, .016, .020, -.012), (.064, .010, .008, .009, -.013))], lambda u, k, c, n: mz(W1, W0, lim_(.5 + .5*n[1])) if (c[1] - h[1] < -.010 and n[2] > -.1) else mz(C3, C0 if n[1] > .4 else C1, lim_(.45 + .55*n[1])), jit=.03)
    for s in (1, -1):
        bola(m, h + V(s*.026, -.020, .034), (.020, .016, .018), lambda u, k, c, n: mz(W2, W0, lim_(.6 + .4*n[1])), n=9, jit=.02); b = h + V(s*.036, .036, -.012); d = uni(V(s*.42, 1, -.15)); m.mechon(b - d*.010, d, .044, .015, .009, C2, C1, arriba=Z, perfil=((0, .9), (.4, 1), (1, .15))); [m.mechon(b + d*.022 + X*s*.003*i, uni(d + X*s*.22*i), .040 - .006*abs(i), .0055, .0046, C2, C3, arriba=Z, perfil=((0, 1), (.4, .9), (1, 0))) for i in (-1, 0, 1)]          # pinceles de las orejas
        for a in (-.10, .16): p = h + V(s*.024, -.014, .050); m.tubo([p, p + V(s*.030, a*.10, .002), p + V(s*.052, a*.28, -.008)], [.0010, .0009, .0004], P3, n=3)
    m.gema(h + V(0, -.004, .066), uni(V(0, .3, 1)), .0075, .006, NEGRO, 'Seda', n=7); [m.caja(h + V(s*.0042, -.0275, .0530), X, Y, Z, (.0038, .0080, .0022), BLANCO, 'Pelo', b=.2, jit=0) for s in (1, -1)]
    m.pieza('ChBoca', h + V(0, -.022, .050), 'ChCab', escala=.002); m.gema(h + V(0, -.028, .0530), uni(V(0, -.2, 1)), .0135, .003, BOCA2, n=9, h2=.004, aplana=1.15); m.gema(h + V(0, -.034, .0552), uni(V(0, -.2, 1)), .0078, .002, LENGUA, n=7, aplana=.7)
    m.en('ChCab'); go = {s: m.pegar(['ChCab'], [h + V(s*.0240, .008, .3)], [-Z], .5)[0][0] for s in (1, -1)}; m.pieza('ChAbre', h + V(0, .008, .044), 'ChCab')
    for s in (1, -1): p = go[s]; e = uni(V(s*.55, .08, 1)); m.gema(p, e, .0165, .006, NEGRO, 'Seda', n=12, h2=.004, aplana=1.18); m.gema(p + e*.0056 + V(-.0040, .0062, 0), e, .0052, .0014, BLANCO, 'Brillo', n=7); m.gema(p + e*.0056 + V(.0045, -.0060, 0), e, .0026, .001, BLANCO, 'Brillo', n=5)
    for n0, f in (('ChCierra', -1), ('ChRisa', 1)):
        m.pieza(n0, h + V(0, .008, .044), 'ChCab', escala=.002)
        for s in (1, -1): p = go[s] + V(0, -.002, .003); m.tubo([p + V(x, f*.009*(1 - (x/.014)**2) - f*.003, -.45*s*x) for x in np.linspace(-.014, .014, 7)], [.0014, .0026, .0030, .0030, .0030, .0026, .0014], NEGRO, n=4)
    # casco de bellota con cuernos de ramita
    c = h + V(0, .030, -.006); m.pieza('ChCasco', c, 'ChCab'); S_ = [ovalo(c + V(0, y, 0), X, Z, r, r*.96, n=14, p=2) for y, r in ((-.004, .052), (.002, .058), (.014, .055), (.030, .042), (.040, .024), (.044, .008))]; m.loft(S_, lambda u, k, q_, n: (M1_ if (k + int(u*6)) % 2 else M2_), 'Seda', jit=.05); m.tubo([c + Y*.040, c + V(.004, .056, -.004), c + V(.010, .066, -.004)], [.0060, .0052, .0046], M3_, 'Seda', n=6)
    for s in (1, -1): b = c + V(s*.050, .012, 0); P = [b, b + V(s*.024, .010, .002), b + V(s*.038, .034, .004), b + V(s*.036, .060, .006)]; m.tubo(P, [.0066, .0060, .0048, .0010], [M3_, M1_], 'Seda', n=6); m.tubo([P[2], P[2] + V(s*.018, .014, .004)], [.0040, .0008], M1_, 'Seda', n=5)
    if True: m.mechon(c + V(-.050 - .036, .050, .006), uni(V(-.6, .6, .4)), .024, .009, .002, rgb('#a6d977'), rgb('#5da84f'), arriba=Z, mat='Seda')          # le quedó una hojita
    # la cola: una llamarada
    t0 = q(0, -.040, -.040); X_ = [t0, t0 + V(0, .014, -.062), t0 + V(0, .082, -.092), t0 + V(0, .156, -.074)]; R_ = (.030, .046, .050, .030); m.ch_cola = X_
    for i in range(3):
        a, b = X_[i], X_[i + 1]; nm = f'ChCola{i}'; m.pieza(nm, a, 'Chisme' if i == 0 else f'ChCola{i - 1}'); d = uni(b - a); L = np.linalg.norm(b - a); S_, N_ = marco(d, X); m.loft([ovalo(a + d*L*t, S_, N_, r, r, n=10, p=2.1) for t, r in ((-.15, R_[i]*.6), (.15, R_[i]*1.0), (.6, (R_[i] + R_[i + 1])/2*1.06), (1.05, R_[i + 1]*.9))], lambda u, k, c, n: mz(C2, C0, lim_(.45 + .5*n[1])), jit=.05)
        for j in range(12): g = TAU*(j + .5*(i % 2))/12; e = S_*math.cos(g) + N_*math.sin(g); m.mechon(a + d*L*(.25 + .45*((j*7) % 3)/3) + e*R_[i]*.72, uni(d*.85 + e*.75), .062, .017, .012, C2 if j % 2 else C1, C0, arriba=e, perfil=PLUMA)
    b = X_[3]; [m.mechon(b - V(0, .012, 0), uni(V(math.sin(g)*.5, 1, math.cos(g)*.5 - .15 + .25)), .078, .022, .015, C1, D0 if j % 2 else C0, arriba=V(math.sin(g), 0, math.cos(g)), perfil=PLUMA) for j, g in enumerate(TAU*k/7 for k in range(7))]
    # la lupa, para el examen
    p = m.ch_mano['D']; m.pieza('ChLupa', p, 'ChBrD', escala=.002); d = uni(V(.10, .75, .65)); m.tubo([p - d*.022, p + d*.022], [.0055, .0050], M2_, 'Seda', n=6); c = p + d*.052; n = uni(V(0, -.65, .75)); aro(m, c, n, .030, .0050, O1, 'Metal', n=16, n2=5); m.gema(c, n, .027, .004, T0, 'Pico', n=14)


# ------------------------------------------------------------------------------ el pergamino de los héroes: once tramos; al último lo escribió Chisme
PERG = V(1.2, .4, -.5); PH, PW, PN = .100, .120, 11
def pergamino(m):
    """Se ve el canto de arriba (Perg) y tramos que cuelgan uno del otro. Todos los nombres están tachados, menos el último."""
    c = PERG; m.pieza('Perg', c, RAIZ_P, escala=.002); m.loft([ovalo(c + X*x, Z, Y, r, r, n=10, p=2) for x, r in ((-PW - .004, .008), (-PW, .020), (PW, .020), (PW + .004, .008))], W1, 'Seda', jit=.03); [m.tubo([c + X*s*(PW + .002), c + X*s*(PW + .030)], [.012, .012], O1, 'Metal', n=8) for s in (1, -1)]; [m.gema(c + X*s*(PW + .036), X*s, .018, .012, O0, 'Metal', n=8) for s in (1, -1)]
    az = m.az; pa = 'Perg'
    for i in range(PN):
        q = c - Y*PH*i; nm = f'PergH{i}'; m.pieza(nm, q, RAIZ_P, escala=.002); G = lambda z: [[q + V(x*PW, -PH*t*1.02, z) for x in np.linspace(-1, 1, 5)] for t in (0, .5, 1)]
        malla(m, G(.0025), lambda a, j, p, n, i=i: mz(W1, W2, .18*((i + j) % 3)), 'Seda', hacia=lambda p: Z, jit=.03); malla(m, G(-.0025), W2, 'Seda', hacia=lambda p: -Z)
        for s in (1, -1): m.tubo([q + V(s*PW*.995, -PH*t, 0) for t in (0, .5, 1.0)], [.0035]*3, W3, 'Seda', n=4)
        if i < PN - 1:
            for k in range(2):          # renglones de letra apretada, y encima la raya roja
                y = -PH*(.27 + .48*k); L = .070 + .022*az.random(); P = [q + V(-PW*.72 + 2*L*t, y + .010*math.sin(t*(17 + 5*k) + i)*(.4 + .6*az.random()), .0045) for t in np.linspace(0, 1, 15)]; m.tubo(P, [.0028]*15, P4, 'Pelo', n=4, jit=0); m.tubo([q + V(-PW*.80, y - .004 + .010*az.random(), .0070), q + V(-PW*.80 + 2*L*1.12, y + .002 - .012*az.random(), .0070)], [.0040, .0030], R1, 'Pelo', n=4, jit=0)
        else:
            palabra(m, 'BRUNILDA', q + V(0, -PH*.50, .0050), X, Y, .034, .0036, P4, 'Pelo', sep=.82); m.pieza('LuzNombre', q + V(0, -PH*.5, 0), nm, escala=.002); palabra(m, 'BRUNILDA', q + V(0, -PH*.50, .0085), X, Y, .034, .0044, BLANCO, 'FxSol', sep=.82)
        pa = nm
    # con qué escribe: una pluma suya
    c = PERG + V(0, .2, .3); m.pieza('Tinta', c, RAIZ_P, escala=.002); m.mechon(c, uni(V(.12, 1, -.1)), .170, .024, .006, W0, D0, arriba=Z, dobla=V(.12, 0, -.15), perfil=((0, .15), (.25, .7), (.6, 1), (1, .05)), mat='Seda'); m.tubo([c - Y*.030, c + Y*.06], [.0010, .0040], S2, 'Pico', n=5)


SIN = ('Brillo', 'FxSol', 'FxRojo', 'FxRayo', 'FxAurora', 'FxVioleta', 'Sombra')
OCULTOS = ('Risa', 'Equis', 'Mareo', 'Luz', 'ChCierra', 'ChRisa', 'ChBoca', 'ChLupa', 'Perg', 'Tinta')
def construir(con_clips=True, solo=None, fx=True, procesos=4):
    m = Figura(NOMBRE, 23); materiales(m); m.angulo = ANGULO; m.pieza(RAIZ_P, (0, 0, 0)); tronco(m); peto(m); cuello(m); cinturon(m); faldas(m); piernas(m); brazos(m); hombrera(m); alas(m); cola(m); cabeza(m); ojos(m); casco(m); trenzas(m); agranda(m); bultos(m); lanza(m); escudo(m); chisme(m); pergamino(m)
    if fx: import valkiria_efectos as F; F.efectos(m)
    luz = dict(sin_mats=SIN, minimo=.50, gama=.80, tinte=(.94, .92, 1.0)); todo = set(m.orden); ap = [n for n in m.orden if n.startswith(('Fx',) + OCULTOS)]; gr = lambda *k: [n for n in m.orden if n.startswith(k)]
    Al = [f'Ala{l}{h}' for l in 'DI' for h in 'ham'] + [r[0] for r in m.rem]; Ca = gr('Casco', 'Alita'); Tr = gr('TrD', 'TrI'); Lz, Es, Cu, Ch = gr('Lanza', 'Cinta'), ['Escudo'], ['Cuerno'], [n for n in gr('Ch') if n not in ap]; m.ch_p = gr('Ch')
    m.hornear_luz(sin_piezas=set(ap + Al + Ca + Tr + Lz + Es + Cu + Ch), dist=.24, **luz)
    for g, d in ((Al, .05), (Ca, .10), (Tr, .05), (Lz, .06), (Es, .06), (Cu, .06), (Ch, .06), (gr('Perg', 'Tinta'), .05)): m.hornear_luz(sin_piezas=todo - set(g), dist=d, suelo=-1e9, **luz)
    if con_clips: import valkiria_ataques as A; A.animar(m, solo, procesos)
    return m
def guardar(m, ruta): os.makedirs(os.path.dirname(ruta) or '.', exist_ok=True); return m.escribir(ruta, piel=True, sueltas=[n for n in m.orden if n.startswith('Fx')])

if __name__ == '__main__':
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/aguila/Aguila_valkiria.glb'); quieto = len(sys.argv) > 2 and sys.argv[2] == '--quieto'
    m = construir(not quieto, None if quieto or len(sys.argv) <= 2 else set(sys.argv[2].split(',')), fx=not quieto); print(guardar(m, ruta), ruta, len(m.orden), 'piezas')
