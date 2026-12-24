"""Oso forzudo (Oso de las nieves, Picos del Aullido, Nv 19), rehecho desde cero como personaje con el estilo del Ratón ladrón.

Quién es: Tonelada, campeón de sumo de los Picos del Aullido. Es tan fuerte que no se da cuenta: se le rompen las tazas de té, se le hunde el
piso y, para entrenar, anda con una MONTAÑA amarrada a la espalda (con su pino, su nieve y hasta su propia nubecita).

Lo que lleva: moño de campeón, cejotas negras, pintura roja de pelea en la cara, parche en el hocico, un colmillo de oro, el cinturón rojo de
sumo, la soga dorada de gran campeón con sus papelitos en zigzag y el delantal de gala con la montaña bordada. Vendas en el brazo derecho y
cuentas de madera en el izquierdo.

Su compañero: Gramo, un lemming de treinta gramos que es su entrenador y árbitro. Viaja parado arriba del moño, con vincha, pito y paleta de
árbitro, lo reta, lo cuenta y lo declara ganador siempre. Cada vez que Tonelada levanta algo, Gramo prueba con una piedrita... y no puede.

Se modela en la pose de reposo en bloques; +z adelante, y arriba, "D" es +x. El delantal es tela (m.blandas) con cuatro huesos que mueve
oso_actor.py. Las piezas Fx van escondidas (escala 0.002).

Uso: python3 herramientas/oso.py [salida.glb] [Clip1,Clip2 | --quieto]   (por defecto arte3d/pruebas/oso/Oso_forzudo.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
try: from prismas import cruz          # la rápida; las prismas.py que no la traen usan la de numpy
except ImportError: from numpy import cross as cruz
from ardilla import peinar, vuelta, cinta
from raton_ladron import bola, aro, disco, estrella, escalar

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
NOMBRE = 'Oso_forzudo'; RAIZ_P = 'Tonelada'

F0, F1, F2, F3, F4 = (rgb(c) for c in ('#ffffff', '#f0f5fe', '#cfdef5', '#a3bce4', '#7690c6'))               # pelo blanco con sombra celeste
C0, C1, C2 = (rgb(c) for c in ('#fffaf0', '#f8ead6', '#e2c9ae'))                                                 # hocico y panza, blanco tibio
H0, H1, H2 = (rgb(c) for c in ('#4a5173', '#252a45', '#11142a'))                                                 # moño y cejas
R0, R1, R2, R3 = (rgb(c) for c in ('#ff7a5c', '#ea3528', '#b01d24', '#6d1020'))                                 # cinturón y pintura
A0, A1, A2, A3 = (rgb(c) for c in ('#4f7fd8', '#2a55ab', '#1b3a7e', '#10234f'))                                 # delantal azul noche
O0, O1, O2, O3 = (rgb(c) for c in ('#fff0a6', '#ffc93f', '#d98f1f', '#8a5212'))                                 # oro
S0, S1, S2, S3 = (rgb(c) for c in ('#fff0c4', '#f0cf86', '#c99a4e', '#8b622c'))                                 # soga
B0, B1 = rgb('#f6e3bd'), rgb('#cfa972')                                                                           # vendas
M0, M1, M2 = (rgb(c) for c in ('#c98a4e', '#8f5327', '#542c14'))                                                 # madera
K0, K1, K2, K3 = (rgb(c) for c in ('#a9b6cf', '#7887a8', '#54607f', '#363e58'))                                 # piedra
G0, G1, G2, G3 = (rgb(c) for c in ('#8fdc7a', '#3fa45b', '#1f7350', '#0f4a40'))                                 # pino
N0, N1, N2 = (rgb(c) for c in ('#ffffff', '#dfeafb', '#aec5ea'))                                                 # nieve
P0, P1, P2 = (rgb(c) for c in ('#6b7391', '#3b4160', '#1e2238'))                                                 # nariz, almohadillas y garras
I0, I1, I2, I3 = (rgb(c) for c in ('#c9fbff', '#38c8f2', '#1277c4', '#0a2c5c'))                                 # iris de hielo
L0, L1, L2, L3 = (rgb(c) for c in ('#ffc36b', '#ee9238', '#bb601f', '#6f3512'))                                 # Gramo
J0, J1, J2 = (rgb(c) for c in ('#b9ffe0', '#38cf9e', '#12805f'))                                                 # jade
ROSA0, ROSA1 = rgb('#ffc0bd'), rgb('#f28d95')
BLANCO, NEGRO, BOCA, BOCA2, LENGUA = (rgb(c) for c in ('#fffdf6', '#0d1020', '#c8405a', '#571228', '#f58a9e'))

CORTO = ((0, .62), (.42, 1.0), (1, 0)); LANA = ((0, .60), (.32, 1.0), (.74, .82), (1, .14)); PLUMA = ((0, .85), (.28, 1.0), (.64, .60), (1, 0))
HC = V(0, 1.285, .075)                                         # centro de la cabeza
HOM, COD, MUN = V(.350, 1.010, .000), V(.560, .800, -.030), V(.590, .600, .140)          # hombro, codo y muñeca (lado D)
CAD, ROD, TOB = V(.190, .420, -.010), V(.275, .255, .070), V(.262, .105, -.010)          # cadera, rodilla y tobillo
lado = lambda p, s: V(p[0]*s, p[1], p[2])
def lim_(x, a=0.0, b=1.0): return min(b, max(a, x))


def materiales(m):
    m.material('Pelo', (.5, .5, .5), rug=.8)
    m.material('Seda', (.5, .5, .5), met=.06, rug=.45)
    m.material('Metal', (.55, .55, .55), met=.45, rug=.30)
    m.material('Piedra', (.5, .5, .5), rug=.9)
    m.material('Brillo', (.03, .03, .03), emis=(1.0, .97, .94), fuerza=1.0, rug=.7)
    m.material('FxSol', (.03, .02, .01), emis=(1.0, .74, .16), fuerza=1.0, rug=.7)

    m.material('FxRojo', (.03, .01, .01), emis=(1.0, .12, .07), fuerza=1.0, rug=.7)
    m.material('FxHielo', (.02, .03, .04), emis=(.42, .84, 1.0), fuerza=1.1, rug=.7)
    m.material('FxAurora', (.01, .03, .02), emis=(.22, 1.0, .66), fuerza=1.05, rug=.7)
    m.material('FxVioleta', (.02, .01, .03), emis=(.60, .36, 1.0), fuerza=1.1, rug=.7)
    m.material('Sombra', (.020, .024, .050), rug=1.0)


def pelo(n, z=0.0): return mz(F3, F0, lim_(.50 + .52*n[1] + z))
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


# ------------------------------------------------------------------------------ tronco: panza de campeón
#          y     ancho adelante atrás  corrimiento z
CADERA = [(.262, .110, .100, .110, -.010), (.290, .200, .175, .190, -.010), (.340, .285, .245, .265, -.008), (.400, .322, .280, .295, -.004), (.460, .336, .300, .300, .000), (.520, .330, .300, .295, .004)]
PANZA = [(.470, .250, .240, .220, .000), (.505, .335, .340, .284, .004), (.555, .382, .412, .304, .010), (.620, .406, .450, .312, .014), (.690, .398, .430, .306, .012), (.770, .372, .376, .292, .006), (.840, .330, .300, .262, .000), (.880, .240, .200, .200, .000)]
PECHO = [(.690, .280, .240, .240, .000), (.750, .364, .322, .288, .002), (.830, .392, .342, .300, .004), (.910, .398, .336, .300, .004), (.990, .380, .300, .284, .002), (1.060, .330, .246, .252, .000), (1.120, .250, .186, .202, .000), (1.165, .150, .120, .130, .000)]

def color_panza(u, k, c, n):
    if c[2] > .06 and abs(c[0]) < .27 - .55*abs(c[1] - .64): return mz(C2, C0, lim_(.50 + .55*n[1] + .5*n[2]*.5))          # la panza, blanco tibio
    return pelo(n, .06*n[2])
def color_pecho(u, k, c, n): return pelo(n, .10*n[2])

def tronco(m):
    m.pieza(RAIZ_P, (0, 0, 0)); m.pieza('Cuerpo', (0, 0, 0), RAIZ_P)
    m.pieza('Cadera', (0, .400, -.005), 'Cuerpo'); m.loft([ovalo((0, y, z), X, Z, w, f, b, n=18, p=2.15) for y, w, f, b, z in CADERA], lambda u, k, c, n: pelo(n, -.12))
    m.pieza('Panza', (0, .620, .000), 'Cadera'); m.loft([ovalo((0, y, z), X, Z, w, f, b, n=20, p=2.15) for y, w, f, b, z in PANZA], color_panza)
    q = m.pegar(['Panza'], [V(0, .600, 1)], [V(0, 0, -1)])[0]; m.gema(q[0], q[1], .020, .003, C2, 'Pelo', n=8, h2=.004); m.gema(q[0] + q[1]*.0015, q[1], .011, .003, mz(C2, M1, .5), 'Pelo', n=6, h2=.003)          # ombligo
    m.pieza('Pecho', (0, .760, -.010), 'Cadera'); m.pieza('Torso', (0, .860, -.010), 'Pecho'); m.loft([ovalo((0, y, z), X, Z, w, f, b, n=20, p=2.2) for y, w, f, b, z in PECHO], color_pecho)
    for s in (1, -1): m.loft([ovalo(V(s*.155, .935, .215) + V(s*.02, .10, 1)*z, X, Y, w, h, h*1.1, n=11, p=2.3) for z, w, h in ((-.03, .150, .110), (.03, .145, .100), (.065, .115, .076), (.085, .060, .040))], lambda u, k, c, n: pelo(n, .16*n[2]))          # pectorales

def pelo_tronco(m):
    ab = V(0, -1, 0); m.en('Torso'); e = V(0, 0, 0)
    for y, n, k, L in ((.985, 9, .4, .130), (1.045, 8, .75, .120), (1.090, 7, 1, .105)): peinar(m, 'Torso', vuelta(e, y, 0, 1.0 - .12*k, n, .9), ab, L, .056, mz(F3, F2, k), mz(F1, F0, k), alza=.30, t=.024, perfil=LANA)          # la pechera
    for y, n, k in ((.800, 9, .2), (.900, 9, .5), (1.000, 8, .8), (1.075, 7, 1)): peinar(m, 'Torso', vuelta(e, y, math.pi, 1.35, n, .9), ab, .130, .064, mz(F4, F3, .4 + .6*k), mz(F2, F1, k), alza=.14, t=.026, adentro=.14, perfil=LANA)
    m.en('Panza')
    for y, n, k in ((.600, 9, .2), (.700, 9, .5), (.780, 8, .8)): peinar(m, 'Panza', vuelta(e, y, math.pi, 1.25, n, .9), ab, .120, .064, mz(F4, F3, .4 + .6*k), mz(F2, F1, k), alza=.12, t=.026, adentro=.14, perfil=LANA)
    for s in (1, -1):
        for y, k in ((.585, .2), (.670, .6), (.755, 1)): peinar(m, 'Panza', vuelta(e, y, s*1.22, .30, 3, .9), V(-s*.10, -1, 0), .100, .052, mz(F3, F2, k), mz(F1, F0, k), alza=.13, t=.022, adentro=.14, perfil=LANA)


# ------------------------------------------------------------------------------ cinturón, soga de campeón y delantal
def faja(m):
    """El cinturón de sumo: vueltas de seda gruesa, el nudo atrás y el paso entre las piernas."""
    m.pieza('Faja', (0, .420, 0), 'Cadera')
    for j, (y, h, k) in enumerate(((.356, .036, 1.16), (.412, .036, 1.15), (.466, .034, 1.12))):
        w, f, b, z = (np.interp(y, [q[0] for q in CADERA], [q[i] for q in CADERA]) for i in (1, 2, 3, 4)); m.loft([ovalo((0, y + d, z), X, Z, w*k*q, f*k*q, b*k*q, n=24, p=2.15) for d, q in ((-h, .985), (-h*.55, 1.02), (h*.55, 1.02), (h, .985))], lambda u, kk, c, n, j=j: mz(R2, R1, lim_(.55 + .5*n[1] + .15*(kk % 2))) if j != 1 else mz(R2, R0, lim_(.45 + .4*n[1] + .15*(kk % 2))), 'Seda', jit=.03)
    P = [(a, r) for a, r in ((0, 1), (28, 1), (56, 1), (84, 1), (112, 1), (140, 1), (168, 1))]; Q = []          # la pieza que pasa por debajo
    for t in np.linspace(0, 1, 11):
        an = math.pi*t; y = .345 - .100*math.sin(an); z = .262*math.cos(an) - .008; d = uni(V(0, -.100*math.cos(an), -.262*math.sin(an) - 1e-4)); N = uni(cruz(X, d)); N = N if N[1] < 0 or abs(z) > .2 else -N; Q.append(np.array([V(x, y, z) + (V(0, -1, 0)*math.sin(an) + V(0, 0, 1)*math.cos(an))*o for x, o in ((.085, .012), (.075, .026), (-.075, .026), (-.085, .012), (-.075, -.02), (.075, -.02))]))
    m.loft(Q, lambda u, k, c, n: mz(R3, R1, lim_(.45 + .3*(k % 2) + .3*n[1])), 'Seda', jit=.04)
    c = V(0, .425, -.318)          # el nudo de atrás
    m.caja(c, X, Y, Z, (.062, .070, .034), R1, 'Seda', b=.45)
    for s in (1, -1): m.mechon(c + V(s*.03, .045, -.012), uni(V(s*.8, .8, -.35)), .120, .044, .024, R2, R0, arriba=-Z, dobla=V(s*.1, -.3, 0), perfil=((0, .6), (.5, 1), (1, .75)), mat='Seda')

def soga(m):
    """La soga blanca de gran campeón, aquí dorada de tan usada: tres cabos torcidos, más gorda adelante, con papelitos en zigzag."""
    m.pieza('Soga', (0, .525, 0), 'Cadera'); n = 84; y0 = .530; w, f, b, z = (np.interp(.51, [q[0] for q in CADERA], [q[i] for q in CADERA]) for i in (1, 2, 3, 4))
    for h, cols in enumerate(((S0, S1), (S1, S2), (S0, S1))):
        P, R = [], []
        for i in range(n + 1):
            a = TAU*i/n; g = .038 + .016*(.5 + .5*math.cos(a)); an = a*13 + TAU*h/3; o = V(math.sin(a), 0, math.cos(a)); rr = V((w + .062)*math.sin(a), 0, ((f if math.cos(a) > 0 else b) + .066)*math.cos(a)); P.append(V(0, y0 - .012*math.cos(a), z) + rr + o*g*.62*math.sin(an) + Y*g*.62*math.cos(an)); R.append(g*.74)
        m.tubo(P, R, lambda u, k, c, n_, cols=cols: mz(cols[1], cols[0], lim_(.5 + .6*n_[1])) if k % 3 else S2, 'Seda', n=7, tapas=(False, False), jit=.05)
    c = V(0, .535, -.385)          # las dos vueltas del nudo de atrás
    for s in (1, -1): Q = [c + V(s*(.02 + .115*math.sin(a)), .075 - .085*math.cos(a), -.012) for a in np.linspace(.1, TAU - .1, 15)]; m.tubo(Q, [.026]*15, lambda u, k, c_, n_: S0 if (int(u*22) + k) % 3 else S2, 'Seda', n=7, jit=.05)
    m.gema(c + V(0, .010, -.03), -Z, .050, .024, S1, 'Seda', n=8)
    m.shide = []
    for i, a in enumerate((-58, -32, 32, 58)):          # papelitos en zigzag: relámpagos blancos
        g = math.radians(a); o = uni(V(math.sin(g), 0, math.cos(g))); p = V((w + .095)*math.sin(g), .500, z + (f + .108)*math.cos(g)); T_ = uni(cruz(Y, o)); nm = f'Papel{i}'; m.pieza(nm, p, 'Soga'); q = p.copy()
        for j in range(4): s = 1 if j % 2 else -1; h_ = .030; q0 = p + V(0, -.012 - j*h_*1.55, 0) + T_*s*.013 + o*.004*j; m.caja(q0, T_, uni(Y + T_*s*.55), o, (.026, h_, .0035), W_(j), 'Pelo', b=.12, jit=.02)
        m.shide.append(nm)
def W_(j): return mz(BLANCO, F1, .35*(j % 2))

DEL_Y = (.440, .345, .255, .170)          # los cuatro huesos del delantal
def delantal(m):
    """El delantal de gala, de tela: azul noche con la montaña, el sol y la zarpa bordados, guarda de oro y flecos."""
    yb = .085; w0, w1 = .148, .176; z0 = .362
    for i, y in enumerate(DEL_Y): m.pieza(f'Del{i}', (0, y, z0 - .010 + .010*i), 'Cadera' if i == 0 else f'Del{i - 1}')
    m.pieza('Delantal', (0, DEL_Y[0], z0), 'Cadera'); F, C = 15, 13; ys = np.linspace(.462, yb, F)
    def pt(y, u, o=0.0): t = (.462 - y)/(.462 - yb); w = w0 + (w1 - w0)*t; x = u*w; return V(x, y, z0 + .030*t - .055*u*u + .006*math.sin(u*7)*t + o)
    def bordado(x, y, u, t):
        if abs(u) > .86 or t < .05 or t > .90: return O1 if (int(abs(u)*40) + int(t*40)) % 3 else O0          # guarda
        if abs(u) > .78 or t > .85: return R1
        return A2 if (int((x + 1)*26) % 2) else mz(A2, A1, .45)
    def figura(cont, col, o, mat='Seda'):
        """Un contorno [(x, y)] bordado sobre la tela, en triángulos que se doblan con ella."""
        import mapbox_earcut as ec
        for (x0, y0), (x1, y1) in [((b_, a_), (b_ + .026, a_ + .030)) for a_ in np.arange(.06, .47, .030) for b_ in np.arange(-.182, .182, .026)]:          # por celdas, para que se doble
            from shapely.geometry import Polygon, box
            g = Polygon(cont).intersection(box(x0, y0, x1, y1))
            for q in (getattr(g, 'geoms', None) or [g]):
                if q.is_empty or q.geom_type != 'Polygon': continue
                v = np.array(q.exterior.coords)[:-1]; t = ec.triangulate_float64(v, np.array([len(v)], np.uint32)).reshape(-1, 3)
                for k in t:
                    P = np.array([pt(y, x/(w0 + (w1 - w0)*(.462 - y)/(.462 - yb)), .009 + o) for x, y in v[k]]); n = Modelo._normal(P); P = P if n[2] > 0 else P[::-1]; m.cara(P, uni(abs(n)*V(0, 0, 1) + V(0, 0, 1e-9)), np.clip(np.asarray(col)*(1 + m.az.uniform(-.04, .04)), 0, 1), mat)
    U = np.linspace(-1, 1, 25); Yf = np.linspace(.462, yb, 33)
    malla(m, [[pt(y, u, .009) for u in U] for y in Yf], lambda i, j, c, n: bordado(c[0], c[1], (U[j] + U[j + 1])/2, i/31), 'Seda', hacia=lambda c: Z, jit=.03)
    malla(m, [[pt(y, u, -.004) for u in np.linspace(-1, 1, 9)] for y in np.linspace(.462, yb, 12)], A3, 'Seda', hacia=lambda c: -Z)
    for u in (-1, 1): malla(m, [[pt(y, u, o) for o in (-.004, .009)] for y in np.linspace(.462, yb, 12)], O2, 'Seda', hacia=lambda c, u=u: V(u, 0, 0))
    c_ = lambda r, x, y, n=16: [(x + r*math.sin(TAU*i/n), y + r*math.cos(TAU*i/n)) for i in range(n)]
    figura(c_(.047, .040, .352), O1, .0012); figura(c_(.038, .040, .352), R1, .0020)          # el sol
    figura([(-.125, .165), (-.092, .232), (-.075, .222), (-.030, .330), (-.012, .306), (.006, .318), (.052, .222), (.070, .236), (.122, .165)], mz(A0, K0, .55), .0028)
    figura([(-.068, .238), (-.030, .330), (-.012, .306), (.006, .318), (.034, .259), (.018, .268), (.004, .250), (-.012, .272), (-.030, .246), (-.046, .262)], BLANCO, .0036)
    figura([(-.099, .218), (-.092, .232), (-.085, .228), (-.080, .205), (-.092, .213)], BLANCO, .0036); figura([(.058, .230), (.070, .236), (.090, .208), (.076, .214), (.066, .204)], BLANCO, .0036)
    figura([(-.128, .172), (-.118, .180), (-.100, .170), (-.080, .181), (-.060, .170), (-.040, .181), (-.020, .170), (0, .181), (.020, .170), (.040, .181), (.060, .170), (.080, .181), (.100, .170), (.118, .180), (.128, .172), (.128, .142), (-.128, .142)], O1, .0042)
    # la zarpa que sostiene el pico: una almohadilla y cuatro dedos de oro, en relieve
    c = pt(.196, 0, .014); m.gema(c, Z, .027, .004, O0, 'Metal', n=9, h2=.004, aplana=.85); [m.gema(c + V(math.sin(a)*.040, math.cos(a)*.040, 0), Z, .0115, .004, O0, 'Metal', n=7, h2=.004) for a in (-.95, -.32, .32, .95)]
    for i in range(21): u = -1 + 2*i/20; p = pt(yb + .006, u, .002); m.mechon(p, V(u*.06, -1, .06), .060 + .006*(i % 2), .0105, .0075, O2, O0 if i % 2 else O1, arriba=Z, perfil=((0, .8), (.6, 1.0), (1, .55)), mat='Seda', jit=.03)          # flecos
    m.caja(pt(.462, 0, .006) + V(0, .004, 0), X, Y, Z, (w0*1.02, .016, .014), O1, 'Metal', b=.35)
    ys_ = np.array(DEL_Y); mid = np.array([.392, .300, .212])
    def pesos(Q):
        W = np.zeros((len(Q), 4)); y = Q[:, 1]; cen = np.array([.44, .335, .235, .13])
        for i, v in enumerate(y):
            if v >= cen[0]: W[i, 0] = 1; continue
            if v <= cen[-1]: W[i, 3] = 1; continue
            k = int(np.searchsorted(-cen, -v)) - 1; f = (cen[k] - v)/(cen[k] - cen[k + 1]); f = f*f*(3 - 2*f); W[i, k] = 1 - f; W[i, k + 1] = f
        return [f'Del{i}' for i in range(4)], W
    m.blandas['Delantal'] = pesos


# ------------------------------------------------------------------------------ piernas: cortas, gordas y con zarpas
def patas(m):
    m.pies = {}
    for l, s in (('D', 1), ('I', -1)):
        cad, rod, tob = lado(CAD, s), lado(ROD, s), lado(TOB, s); m.pieza('Muslo' + l, cad, 'Cadera')
        m.hueso(cad, rod, [(-.22, .080, .085, .090), (-.02, .130, .134, .142), (.24, .156, .158, .164), (.60, .152, .154, .154), (.95, .126, .128, .124), (1.20, .080, .080, .080)], lambda u, k, c, n: pelo(n, .02), n=13, p=2.2)
        ce = mz(cad, rod, .5)
        for y, n_, k in ((.275, 6, .3), (.325, 7, .8)): peinar(m, 'Muslo' + l, vuelta(ce, y, s*1.35, 1.7, n_, .5), V(s*.10, -1, -.05), .095, .052, mz(F4, F3, .3 + .7*k), mz(F2, F1, k), alza=.13, t=.022, adentro=.14, perfil=LANA)
        m.pieza('Pantorrilla' + l, rod, 'Muslo' + l)
        m.hueso(rod, tob, [(-.35, .070, .072, .072), (-.08, .112, .114, .114), (.30, .122, .122, .126), (.75, .114, .112, .116), (1.10, .100, .098, .100)], lambda u, k, c, n: pelo(n, -.04), n=12, p=2.2)
        ce = mz(rod, tob, .7)
        for y, n_, k in ((.150, 11, .3), (.205, 11, .9)): peinar(m, 'Pantorrilla' + l, vuelta(ce, y, s*.4, math.pi*.95, n_, .5), V(0, -1, 0), .088, .048, mz(F3, F2, k), mz(F1, F0, k), alza=.24, t=.020, adentro=.05, perfil=LANA)          # polainas de pelo
        m.pieza('Pie' + l, tob, 'Pantorrilla' + l); b = V(s*.268, 0, 0)
        m.loft([ovalo(b + V(s*x, y, z), X, Y, w, h1, h2, n=12, p=2.4) for z, x, y, w, h1, h2 in ((-.118, 0, .050, .050, .042, .040), (-.098, 0, .052, .086, .062, .050), (-.030, 0, .054, .106, .078, .054), (.040, .003, .050, .116, .062, .050), (.098, .006, .044, .114, .044, .044), (.128, .007, .040, .096, .030, .036))], lambda u, k, c, n: P1 if n[1] < -.7 else pelo(n, .02), jit=.03)
        for i, dx in enumerate((-.082, -.028, .028, .082)):          # dedos con garra
            c = b + V(s*.007 + dx, .038, .132 - .16*dx*dx*4); bola(m, c, (.031, .033, .036), lambda u, k, q, n: pelo(n, .05), n=8, eje=Y, jit=.03); m.mechon(c + V(0, -.004, .022), uni(V(dx*.6, -.25, 1)), .048, .0115, .0105, P1, P2, arriba=Y, dobla=V(0, -.25, 0), perfil=((0, .8), (.3, 1), (1, 0)), mat='Metal')
        m.pies[l] = dict(bola=V(s*.272, 0, .110), taco=V(s*.268, 0, -.085))


# ------------------------------------------------------------------------------ brazos: troncos con manazas (dedos que se cierran)
def brazos(m):
    m.palma_off = {}; m.dedo_eje = {}
    for l, s in (('D', 1), ('I', -1)):
        hom, cod, mun = lado(HOM, s), lado(COD, s), lado(MUN, s); m.pieza('Brazo' + l, hom, 'Pecho')
        m.hueso(hom, cod, [(-.42, .070, .080, .080), (-.18, .134, .142, .142), (.12, .152, .158, .158), (.50, .142, .144, .146), (.85, .118, .118, .120), (1.12, .084, .084, .084)], lambda u, k, c, n: pelo(n, .02), n=13, p=2.15)
        d = uni(cod - hom); S, N = marco(d, V(s, .3, 0))
        for t, L, n_, k in ((-.16, .130, 7, .9), (.24, .125, 8, .6), (.62, .115, 7, .3)):
            Q = []
            for i in range(n_): g = (i/(n_ - 1) - .5)*3.9; o = N*math.cos(g) + S*math.sin(g); Q.append((mz(hom, cod, t) + o*.45, -o, (i/(n_ - 1) - .5)*2))
            peinar(m, 'Brazo' + l, Q, d, L, .054, mz(F4, F3, .3 + .7*k), mz(F2, F0, k), alza=.16, t=.022, perfil=LANA)
        m.pieza('Antebrazo' + l, cod, 'Brazo' + l); d = uni(mun - cod); L = np.linalg.norm(mun - cod)
        m.hueso(cod, mun, [(-.28, .076, .078, .078), (-.05, .112, .114, .114), (.30, .128, .126, .128), (.65, .118, .114, .116), (.92, .096, .092, .094), (1.02, .086, .082, .084)], lambda u, k, c, n: pelo(n, .02), n=12, p=2.15)
        S, N = marco(d, Y); q = []
        for i in range(8): g = TAU*i/8 + .2; o = N*math.cos(g) + S*math.sin(g); q.append((mz(cod, mun, .02) + o*.4, -o, 0))
        peinar(m, 'Antebrazo' + l, q, d, .110, .052, F3, F1, alza=.18, t=.022, perfil=LANA)
        if s > 0:          # vendas: vueltas que se montan, con una punta suelta
            for i in range(5): t = .50 + .115*i; r = np.interp(t, (.3, .65, .92, 1.02), (.128, .118, .096, .088)); e = uni(d + N*.10*(-1)**i + S*.06*(-1)**i); S_, N_ = marco(e, Y); m.loft([ovalo(mz(cod, mun, t) + e*z, S_, N_, r*k, r*k, n=14, p=2.1) for z, k in ((-.019, 1.02), (-.014, 1.075), (.014, 1.075), (.019, 1.02))], lambda u, k, c, n: mz(B1, B0, lim_(.55 + .5*n[1] + .12*(k % 2))) if .2 < u < .8 else B1, 'Seda', jit=.03)
            p = mz(cod, mun, .62) + N*-.120 + S*.02; m.mechon(p, uni(V(.3, -1, -.2)), .105, .022, .006, B1, B0, arriba=uni(V(1, 0, .4)), dobla=V(.1, 0, -.3), perfil=((0, .8), (.9, 1), (1, .4)), mat='Seda')
        else:          # cuentas gordas de madera, con una de jade
            e = uni(d + N*.12); S_, N_ = marco(e, Y); c = mz(cod, mun, .84); r = .112
            for i in range(11): g = TAU*i/11; o = S_*math.cos(g) + N_*math.sin(g); jade = i == 3; bola(m, c + o*r, .0300 if not jade else .0370, (lambda u, k, q, n: mz(J2, J0, lim_(.5 + .5*n[1]))) if jade else (lambda u, k, q, n: mz(M2, M0, lim_(.45 + .55*n[1]))), 'Metal' if jade else 'Seda', n=8, eje=uni(cruz(e, o)), jit=.04)
            m.mechon(c - N_*r*1.18, V(0, -1, 0), .075, .016, .012, R2, R0, arriba=Z, perfil=((0, .4), (.3, 1), (1, .8)), mat='Seda')
        # la mano: palma ancha con almohadilla, cuatro dedos gordos en dos tramos y el pulgar
        m.pieza('Mano' + l, mun, 'Antebrazo' + l); c0 = mun; p_ = -s          # la palma mira hacia adentro (-s*X); los dedos hacia +z
        m.loft([ovalo(mun + V(-s*x, 0, z), Y, X*s, h, w, w, n=11, p=2.4) for z, x, w, h in ((-.030, 0, .066, .070), (.010, .002, .066, .094), (.060, .006, .060, .108), (.100, .008, .050, .108), (.118, .008, .036, .094))], lambda u, k, c, n: pelo(n, .04), jit=.03)
        cp = mun + V(-s*.060, .000, .056); m.gema(cp, V(-s, 0, 0), .060, .014, P0, 'Pelo', n=10, h2=.020, arriba=Y, aplana=1.0)
        m.pieza('Dedos' + l, mun + V(-s*.012, 0, .108), 'Mano' + l); m.dedo_eje[l] = V(0, s, 0)          # se cierran girando sobre y
        for i, (y, L_) in enumerate(((.078, .92), (.027, 1.0), (-.027, 1.0), (-.078, .90))):
            P = [mun + V(-s*.010, y, .096), mun + V(-s*.012, y*1.05, .130), mun + V(-s*.016, y*1.08, .130 + .030*L_)]; m.tubo(P, [.0300, .0305, .0290], lambda u, k, c, n: pelo(n, .04), n=8, jit=.03)
        m.pieza('Puntas' + l, mun + V(-s*.018, 0, .160), 'Dedos' + l)
        for i, (y, L_) in enumerate(((.078, .92), (.027, 1.0), (-.027, 1.0), (-.078, .90))):
            P = [mun + V(-s*.016, y*1.08, .148), mun + V(-s*.020, y*1.10, .172*L_ + .010), mun + V(-s*.026, y*1.10, .172*L_ + .034), mun + V(-s*.030, y*1.10, .172*L_ + .046)]; m.tubo(P, [.0288, .0285, .0230, .0110], lambda u, k, c, n: pelo(n, .06), n=8, jit=.03); m.gema(P[1] + V(-s*.024, 0, .008), V(-s, 0, .15), .0190, .008, P0, 'Pelo', n=7, h2=.008)
            m.mechon(P[2] + V(s*.006, 0, -.002), uni(V(-s*.20, 0, 1)), .056, .0105, .0100, P1, P2, arriba=V(s, 0, 0), dobla=V(-s*.35, 0, 0), perfil=((0, .8), (.3, 1), (1, 0)), mat='Metal')
        m.pieza('Pulgar' + l, mun + V(-s*.020, .070, .020), 'Mano' + l); P = [mun + V(-s*.016, .066, .016), mun + V(-s*.040, .108, .040), mun + V(-s*.056, .124, .070), mun + V(-s*.060, .126, .086)]; m.tubo(P, [.0310, .0300, .0250, .0110], lambda u, k, c, n: pelo(n, .05), n=8, jit=.03); m.mechon(P[2], uni(V(-s*.2, .15, 1)), .048, .0100, .0095, P1, P2, arriba=Y, dobla=V(0, -.3, 0), perfil=((0, .8), (.3, 1), (1, 0)), mat='Metal')
        escalar(m, [n + l for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar')], mun, 1.22); m.palma_off[l] = V(-s*.075, .000, .070)*1.22


# ------------------------------------------------------------------------------ cabeza
CRANEO = [(-.215, .060, .060, .060, .000), (-.195, .126, .120, .120, .000), (-.135, .206, .180, .176, .000), (-.050, .246, .208, .200, .000), (.030, .252, .208, .206, .000), (.095, .230, .186, .196, -.002), (.142, .186, .148, .168, -.006), (.170, .132, .102, .122, -.012), (.182, .080, .060, .072, -.018)]
HOCICO = [(.110, -.054, .140, .086, .070), (.170, -.058, .128, .080, .062), (.216, -.062, .112, .070, .054), (.248, -.064, .092, .056, .045), (.268, -.066, .062, .038, .032), (.276, -.066, .030, .020, .018)]
def color_cabeza(u, k, c, n):
    z = c[2] - HC[2]; return pelo(n, .9*max(0, z) + .02)

def cabeza(m):
    m.pieza('Cabeza', (0, 1.105, .020), 'Pecho'); m.cabeza_c = HC.copy()
    m.loft([ovalo((0, y, z), X, Z, w, w*.92, n=14, p=2.1) for y, w, z in ((1.040, .150, .010), (1.100, .200, .016), (1.170, .214, .030))], lambda u, k, c, n: pelo(n, -.10))
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=20, p=2.15) for z, w, a, b, dy in CRANEO], color_cabeza)
    for s in (1, -1): bola(m, HC + V(s*.158, -.092, .050), (.108, .088, .112), lambda u, k, c, n: pelo(n, .10*n[2] + .06), n=13, eje=Y, filas=(-.95, -.72, -.30, .20, .66, .94), jit=.02)          # los cachetes
    m.loft([ovalo(HC + V(0, y, z), X, Y, w, a, b, n=14, p=2.25) for z, y, w, a, b in HOCICO], lambda u, k, c, n: BOCA2 if n[1] < -.72 and abs(c[0]) < .075 else mz(C2, C0, lim_(.50 + .55*n[1] + .2*n[2])), jit=.02)
    nz = HC + V(0, -.030, .272); m.loft([ovalo(nz + V(0, dy, z), X, Y, w, a, b, n=10, p=2.2) for z, w, a, b, dy in ((-.030, .050, .030, .024, .000), (-.004, .060, .036, .028, .000), (.016, .052, .030, .024, -.002), (.026, .026, .014, .012, -.003))], lambda u, k, c, n: mz(P2, P0, lim_(.25 + .75*n[1])), 'Seda', jit=.03)
    for s in (1, -1): m.gema(nz + V(s*.024, -.008, .0195), uni(V(s*.35, -.25, 1)), .0095, .003, NEGRO, 'Pelo', n=6, h2=.004, aplana=.8)
    m.gema(nz + V(-.016, .020, .012), uni(V(-.2, .8, .8)), .0090, .002, BLANCO, 'Brillo', n=6, h2=.003, aplana=.6)
    piel = lambda x, y: (lambda q: q[0] + q[1]*.0016)(m.pegar(['Cabeza'], [HC + V(x, y, .7)], [V(0, 0, -1)], .8)[0])
    m.tubo([piel(0, y) for y in (-.060, -.076, -.094)], [.0038, .0042, .0042], P1, n=4, jit=0, jit_p=0)
    for s in (1, -1): m.tubo([piel(s*x, y) for x, y in ((0, -.094), (.020, -.104), (.044, -.106), (.066, -.098), (.082, -.082), (.092, -.064))], [.0042, .0048, .0050, .0048, .0040, .0016], P1, n=4, jit=0, jit_p=0)
    m.loft([ovalo(HC + V(0, -.106, z), X, Y, w, h, h, n=11, p=2.2) for z, w, h in ((.040, .088, .026), (.110, .098, .030), (.180, .088, .026), (.226, .060, .016), (.240, .034, .010))], BOCA2, jit=.02)          # el fondo de la boca
    m.pieza('Mandibula', HC + V(0, -.104, .040), 'Cabeza')
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=12, p=2.25) for z, w, a, b, dy in ((.030, .118, .010, .070, -.118), (.090, .124, .011, .070, -.120), (.160, .112, .011, .058, -.122), (.212, .088, .010, .044, -.122), (.240, .058, .009, .030, -.120), (.250, .030, .005, .016, -.120))], lambda u, k, c, n: BOCA if n[1] > .5 else mz(C2, C0, lim_(.55 + .5*n[1] + .3*n[2])), jit=.02)
    for s, col in ((1, O1), (-1, BLANCO)):          # los colmillos de abajo asoman: uno es de oro
        m.mechon(HC + V(s*.064, -.122, .212), uni(V(s*.10, 1, .30)), .088, .0210, .0195, col if s > 0 else F1, col if s < 0 else O0, arriba=Z, dobla=V(-s*.02, 0, -.10), perfil=((0, .85), (.30, 1), (1, 0)), mat='Metal' if s > 0 else 'Seda', jit=.01)
    m.pieza('Lengua', HC + V(0, -.112, .070), 'Mandibula', escala=.002); m.loft([ovalo(HC + V(0, dy, z), X, Y, w, .010, n=9, p=2) for z, w, dy in ((.060, .044, -.106), (.130, .054, -.102), (.190, .048, -.104), (.222, .024, -.110))], [LENGUA, LENGUA], jit=.02)
    m.en('Cabeza')
    for s in (1, -1):          # patillas: el pelo de los cachetes hacia abajo y atrás
        for i, (a, L, w) in enumerate(((.95, .085, .044), (.45, .100, .050), (-.05, .110, .054), (-.55, .105, .052), (-1.05, .085, .046))):
            p = HC + V(s*(.232 - .035*abs(a)), math.sin(a)*.100 - .062, .010 - .016*i); m.mechon(p, uni(V(s*.62, math.sin(a)*.55 - .25, -.45)), L, w, .024, F3, F1 if i % 2 else F0, arriba=uni(V(s*.5, .3, .8)), dobla=V(0, .08, -.08), perfil=LANA)
    peinar(m, 'Cabeza', [(HC + V(x, y, -.8), Z, x*6) for y, n_ in ((-.10, 5), (-.04, 6), (.02, 6)) for x in np.linspace(-.11, .11, n_)], V(0, -1, -.1), .090, .046, F3, F1, alza=.16, t=.022, perfil=LANA)
    for z, n_, L, k in ((-.185, 6, .085, .2), (-.140, 8, .100, .5), (-.080, 8, .105, .9)): peinar(m, 'Cabeza', [(HC + V(0, -.04, z) + V(math.cos(a), math.sin(a), 0)*.5, -V(math.cos(a), math.sin(a), 0), f) for f in np.linspace(-1, 1, n_) for a in [-math.pi/2 + f*2.05]], V(0, -.45, -1), L, .050, mz(F4, F3, .3 + .7*k), mz(F2, F1, k), alza=.18, t=.022, perfil=LANA)

def pintura(m):
    """La pintura roja de pelea: dos rayas que nacen junto al hocico y suben por los cachetes, y un rombo en la frente. La gemela que brilla se prende en la rabieta."""
    def raya(s, pts, w, alto, mat, cols):
        n_ = len(pts); C_ = np.array(pts, float); A = []
        for i in range(n_):
            d = C_[min(i + 1, n_ - 1)] - C_[max(i - 1, 0)]; d = d/np.linalg.norm(d); p_ = np.array([-d[1], d[0]]); u = i/(n_ - 1); f = w*(.25 + 1.0*math.sin(math.pi*min(1, .10 + .82*u))**.7*(1 - .30*u))*(1 if i < n_ - 1 else .08)
            Q = m.pegar(['Cabeza'], [HC + V(s*(C_[i] + p_*f*k)[0], (C_[i] + p_*f*k)[1], .8) for k in (1, .35, -.35, -1)], [V(0, 0, -1)]*4, 1.2); P = [q[0] + uni(uni(q[0] - HC) + Z)*h for q, h in zip(Q, (.0012, alto, alto, .0012)) if q]
            if len(P) == 4: A.append(np.array(P + [P[3] - Z*.012, P[0] - Z*.012]))
        m.loft(A, cols, mat, jit=.02, jit_p=0)
    R_ = [[(.098 + .16*t - .02*math.sin(3*t), -.036 - .032*math.sin(math.pi*t*.9) + .052*t*t) for t in np.linspace(0, .80, 13)], [(.128 + .105*t, -.100 - .014*math.sin(math.pi*t) + .046*t*t) for t in np.linspace(0, .80, 12)]]
    for nm, mat, col, alto, k in (('Pintura', 'Seda', R1, .0040, 1.0), ('PinturaLuz', 'FxRojo', R0, .0065, 1.12)):
        m.pieza(nm, HC + V(0, 0, .10), 'Cabeza', escala=1.0 if k == 1.0 else .002)
        for s in (1, -1): raya(s, R_[0], .0200*k, alto, mat, col); raya(s, R_[1], .0150*k, alto, mat, col)
        for s in (0,): q = m.pegar(['Cabeza'], [HC + V(0, .118, .8)], [V(0, 0, -1)], 1.2)[0]; m.gema(q[0], q[1], .024*k, alto, col, mat, n=4, h2=.004, arriba=V(1, 1, 0), aplana=1.0)

def parche(m):
    """El parche en cruz de la panza."""
    m.en('Panza'); q = m.pegar(['Panza'], [V(-.235, .660, 1)], [V(0, 0, -1)], 1.4)[0]; n = q[1]; S_, N_ = marco(n, Y)
    for a in (45, -45): d = S_*math.cos(math.radians(a)) + N_*math.sin(math.radians(a)); m.caja(q[0] + n*.005, d, uni(cruz(n, d)), n, (.062, .0200, .0055), B0, 'Pelo', b=.4, jit=.01); m.caja(q[0] + n*.009, d, uni(cruz(n, d)), n, (.020, .0202, .0030), B1, 'Pelo', b=.2, jit=.01)

def peinado(m):
    """El pelo de campeón: negro, engominado hacia arriba, y el moño doblado hacia adelante como hoja de ginkgo, con su cinta roja."""
    m.en('Cabeza'); e = HC + V(0, 0, 0); g = .012
    def pt(a, v): f = abs(math.degrees(a)); borde = 44 + 7*math.cos(math.radians(f*2)) - 10*math.exp(-((f - 90)/26.0)**2) - 44*lim_((f - 96)/60)**1.2; el = math.radians(borde + (90 - borde)*v); return uni(V(math.sin(a)*math.cos(el), math.sin(el), math.cos(a)*math.cos(el)))
    A = np.radians(np.linspace(-180, 180, 41)[:-1]); Vv = (0, .08, .30, .58, .86); G = []
    for v in Vv:
        O = [pt(a, v) for a in A]; Q = m.pegar(['Cabeza'], [e + o*.6 for o in O], [-o for o in O], 1.0); G.append([(q[0] if q else e + o*.2) + o*(g*(.2 if v == 0 else 1.0) + .010*v) for q, o in zip(Q, O)])
    malla(m, G, lambda i, j, c, n: mz(H2, H0, lim_(.25 + .45*n[1] + .30*(j % 2))), 'Seda', cierra=True, hacia=lambda c: c - e, jit=.05); m.cara(np.array(G[-1]), Y, H1, 'Seda')
    t = max(p[1] for p in G[-1]); c = V(0, t - .006, HC[2] - .085); m.pieza('Mono', c + V(0, -.012, 0), 'Cabeza'); m.mono_c = c
    m.loft([ovalo(c + V(0, y, z), X, Z, w, w*.9, n=12, p=2) for y, z, w in ((-.040, .010, .090), (-.012, .004, .066), (.010, .000, .046), (.034, -.006, .038))], lambda u, k, q, n: mz(H2, H0, lim_(.3 + .5*n[1] + .3*(k % 2))), 'Seda')
    m.loft([ovalo(c + V(0, y, -.003), X, Z, r, r*.92, n=12, p=2) for y, r in ((.006, .046), (.010, .056), (.028, .054), (.032, .046))], lambda u, k, q, n: mz(R2, R0, lim_(.5 + .5*n[1])), 'Seda')          # la cinta
    for s in (1, -1): m.mechon(c + V(s*.040, .018, -.030), uni(V(s*.8, .35, -.6)), .100, .022, .009, R2, R0, arriba=Y, dobla=V(0, -.6, 0), perfil=((0, .5), (.6, 1), (1, .6)), mat='Seda')
    F = [(.034, -.012, .038, .034), (.060, -.012, .046, .034), (.076, .022, .058, .030), (.070, .070, .070, .027), (.052, .120, .088, .023), (.038, .164, .106, .017), (.040, .192, .108, .010)]          # la hoja, doblada hacia adelante sobre la cabeza
    Q = []
    for i, (y, z, w, h) in enumerate(F): d = uni(V(0, F[min(i + 1, 6)][0] - F[max(i - 1, 0)][0], F[min(i + 1, 6)][1] - F[max(i - 1, 0)][1])); N = uni(cruz(d, X)); N = N if N[1] > 0 or i == 0 else -N; Q.append(ovalo(c + V(0, y, z), X, N, w, h, n=12, p=2.2))
    m.loft(Q, lambda u, k, q, n: mz(H2, H0, lim_(.25 + .55*n[1] + .28*(k % 2))), 'Seda', jit=.05); m.mono_top = c + V(0, .098, .052)

def orejas(m):
    for l, s in (('D', 1), ('I', -1)):
        b = HC + V(s*.176, .148, -.030); m.pieza('Oreja' + l, b, 'Cabeza'); d = uni(V(s*.62, 1, -.05)); fr = uni(V(s*.12, .05, 1)); S, N = marco(d, fr); S = S*(1 if S[0]*s > 0 else -1); secs = []
        for u, w, t in ((-.30, .060, .046), (.10, .078, .046), (.45, .078, .040), (.75, .058, .030), (.94, .030, .018), (1.0, .008, .008)):
            if s < 0 and .4 < u < .8: w *= .94
            c = b + d*u*.112; secs.append(np.array([c + S*w*x + N*t*z for x, z in ((-1, .10), (-.80, .74), (-.45, .20), (0, -.10), (.45, .20), (.80, .74), (1, .10), (.62, -.80), (0, -1.10), (-.62, -.80))]))
        m.loft(secs, lambda u, k, c, n: mz(ROSA1, ROSA0, lim_(.2 + u)) if k in (1, 2, 3, 4) else (F0 if k in (0, 5) else mz(F3, F1, lim_(.5 + .5*n[1]))), jit=.03)
        for i in range(4): f = (i - 1.5)/1.5; m.mechon(b + S*.036*f + N*.020 + d*.006, uni(d + S*.4*f + N*.45), .062 - .008*abs(f), .018, .012, F2, F0, arriba=N, perfil=LANA)
        if s > 0:          # la oreja mordida, con su puntada
            c = b + d*.080 + S*.052 + N*.026
            for a in (40, -40): dd = S*math.cos(math.radians(a)) + d*math.sin(math.radians(a)); m.caja(c, dd, uni(cruz(N, dd)), N, (.022, .0042, .0035), R1, 'Pelo', b=.3)


RO, HONDO, ALTO = .0640, .0400, 1.08
ANGULO = dict(arriba=30.0, abajo=-48.0)
def ojos(m):
    """Los del ratón (esferas con párpados que giran), iris de hielo y unas cejotas negras que son media actuación. La derecha está cortada por una cicatriz."""
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        p = m.pegar(['Cabeza'], [V(s*.106, HC[1] + .034, .9)], [V(0, 0, -1)], 1.2)[0][0]; e = uni(V(s*.36, .03, 1)); S, N = marco(e, Y); c = p - e*HONDO; m.ojo[l] = dict(S=S, N=N, e=e, s=s)
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a)); m.en('Cabeza'); aro_ = []
        for i in range(21): a = TAU*i/20; q = m.pegar(['Cabeza'], [p + (S*math.cos(a) + N*math.sin(a)*ALTO)*.0585 + e*.25], [-e], .5)[0]; aro_.append((q[0] if q else p) + e*.001)
        m.tubo(aro_, [.0072]*21, lambda u, k, x, n_: mz(P1, F4, .35) if x[1] > p[1] - .01 else F2, n=6, tapas=(False, False), jit=.02, jit_p=0)
        def casquete(aa, r, col, cierra=True, n=18, mat='Pelo'): m.loft([np.array([c + dirp(a, TAU*(k + .5)/n)*r for k in range(n)]) for a in aa], col, mat, tapas=(False, cierra), jit=.01, jit_p=0)
        def pinta(u, k, x, n_):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e)))))); y = float(np.dot(uni(x - c), N))
            if a > 41: return BLANCO*(.80 + .20*lim_(.7 - 1.6*y))
            if a > 35: return I3
            return mz(I1, I0, lim_(-y*2.6)) if y < 0 else mz(I1, I2, lim_(y*2.9))
        m.pieza('Ojo' + l, c, 'Cabeza')
        for a, b, r in ((-15, 21, .0145), (16, -15, .0064)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b))); m.gema(c + d*RO*1.012, d, r, .0012, BLANCO, 'Brillo', n=8, h2=.002, arriba=N)
        m.pieza('Globo' + l, c, 'Ojo' + l); casquete((106, 84, 62, 43, 40, 32, 20), RO, pinta); m.pieza('Pupila' + l, c + e*RO*1.010, 'Globo' + l); casquete((18, 11, 5), RO*1.010, NEGRO)
        def tapa(r, lado_, col):
            pt = lambda th, ph: c + (S*math.cos(th) + (e*math.cos(ph) + N*math.sin(ph))*math.sin(th))*r; TT = np.radians(np.linspace(6, 174, 12)); PH = np.radians((0, 18, 38, 60, 86, 116, 148))*lado_
            for i in range(11):
                for j in range(6):
                    q = np.array([pt(TT[i], PH[j]), pt(TT[i + 1], PH[j]), pt(TT[i + 1], PH[j + 1]), pt(TT[i], PH[j + 1])]); n_ = uni(Modelo._normal(q)); f = uni(q.mean(0) - c)
                    if np.dot(n_, f) < 0: q, n_ = q[::-1], -n_
                    m.cara(q, n_, np.clip(col(j)*(1 + m.az.uniform(-.03, .03)), 0, 1), 'Pelo')
            return pt
        m.pieza('Parpado' + l, c, 'Ojo' + l); pt = tapa(RO*1.080, 1, lambda j: mz(F2, F1, .3*j)); th = np.radians(np.linspace(8, 172, 13)); m.tubo([pt(a, .02) + uni(pt(a, 0) - c)*.002 for a in th], [.0058]*13, P2, n=5, jit=0, jit_p=0)
        m.pieza('Bajo' + l, c, 'Ojo' + l); tapa(RO*1.072, -1, lambda j: mz(F2, F1, .4))
        m.pieza('Mareo' + l, c + e*RO, 'Ojo' + l, escala=.002); casquete((60, 48, 34, 20, 8), RO*1.034, BLANCO); m.tubo([c + dirp(3 + 36*u, TAU*2.5*u)*RO*1.042 for u in np.linspace(0, 1, 28)], [.0019 + .0040*u for u in np.linspace(0, 1, 28)], I2, n=4, jit=0, jit_p=0)
        m.pieza('Risa' + l, c + e*RO*1.05, 'Ojo' + l, escala=.002); m.tubo([c + dirp(math.degrees(math.atan2(math.hypot(x, y), 1)), math.atan2(y, x))*RO*1.115 for x, y in ((.70*math.cos(a), -.26 + .70*math.sin(a)) for a in np.linspace(.10, math.pi - .10, 11))], [.0040, .0078, .0092, .0098, .0102, .0104, .0102, .0098, .0092, .0078, .0040], P2, n=5, jit=0, jit_p=0)
        m.pieza('Equis' + l, c + e*RO*1.09, 'Ojo' + l, escala=.002)
        for a in (45, 135): d = S*math.cos(math.radians(a)) + N*math.sin(math.radians(a)); m.caja(c + e*(RO*1.13), d, cruz(e, d), e, (.040, .0092, .0060), P2, b=.3)
        q = m.pegar(['Cabeza'], [p + N*.082 + e*.3], [-e], .7)[0]; b, nc = q; nc = uni(nc + e*.8); lad = uni(S*s - nc*np.dot(S*s, nc)); alt = uni(cruz(nc, lad)); alt = alt*(1 if alt[1] > 0 else -1); m.pieza('Ceja' + l, b + nc*.014, 'Cabeza'); m.ojo[l].update(ceja=nc, alt=alt)
        # cejota: tres mechones gordos que se montan
        for i, (dx, dy, L, w) in enumerate(((-.066, -.004, .090, .030), (-.030, .006, .094, .033), (.012, .008, .086, .027))):
            if s > 0 and i == 2: dx += .012          # la cicatriz: un corte entre los mechones
            m.mechon(b + lad*dx + alt*dy + nc*(.016 + .003*i), uni(lad + alt*(.30 - .16*i)), L, w, .019, H2, H1 if i % 2 else H0, arriba=nc, dobla=-alt*.40 - nc*.18, perfil=((0, .70), (.32, 1.0), (.72, .70), (1, .06)), mat='Seda')
        if s > 0: m.en('Cabeza'); q0 = m.pegar(['Cabeza'], [p + N*(.115 - .05*i) + S*s*(.018 + .014*i) + e*.3 for i in range(3)], [-e]*3, .7); m.trazo([(q[0] + q[1]*.002, q[1]) for q in q0 if q], .0055, .004, ROSA1, 'Pelo')


# ------------------------------------------------------------------------------ la montaña que carga
def montana(m):
    """Un pico entero, con sus peñascos, su nieve, un pino torcido y una nubecita que le da vueltas. Va amarrada con soga gruesa."""
    o = V(0, .900, -.330); m.pieza('Montana', o, RAIZ_P); m.montana_o = o.copy()
    AZ = __import__('random')
    def pico(c, h, r, n, fase, inc=(0, 0), nieve=.58, sem=0, prof=1.0, esc=7):
        """Risco: aristas que bajan desde la punta (radio alto y bajo alternados), escalones donde se junta la nieve y un perfil que se quiebra."""
        az = AZ.Random(sem); n = 2*(n//2); an = [TAU*(k + fase + .26*az.uniform(-1, 1))/n for k in range(n)]; ar = [(1.13 if k % 2 else .87)*az.uniform(.92, 1.08) for k in range(n)]; G = []
        for i in range(esc + 1):
            t = i/esc; q = ((.74 if i == 0 else 1.0)*(1 - t)**1.0*(1 + .13*math.sin(TAU*t*1.6 + sem)) + .012)*(.94 if t < .3 else .90)
            G.append([c + V(inc[0]*t*h + math.sin(a)*r*q*w*az.uniform(.93, 1.07), (t + (.028*az.uniform(-1, 1) if 0 < i < esc else 0))*h, inc[1]*t*h + math.cos(a)*r*q*w*prof*az.uniform(.93, 1.07)) for a, w in zip(an, ar)])
        ln = [nieve + (.09 if k % 2 else -.09) + az.uniform(-.05, .05) for k in range(n)]
        def col(i, j, q, nn):
            t = (q[1] - c[1])/h
            if t > ln[j] or (nn[1] > .66 and t > .10): return mz(N2, N0, lim_(.50 + .6*nn[1] + .15*(j % 2)))
            return mz(K3, K1, lim_(.30 + .60*nn[1] + .30*(j % 2) + .14*((i*3 + j) % 3)))
        malla(m, G, col, 'Piedra', cierra=True, hacia=lambda q: q - (c + V(inc[0]*(q[1] - c[1]), min(h*.8, max(0, q[1] - c[1])) - .02, inc[1]*(q[1] - c[1]))), jit=.05); m.cara(np.array(G[0]), -Y, K3, 'Piedra')
    pico(V(-.090, .480, -.545), 1.300, .390, 12, 0, (-.10, .02), .56, 3, .72, 8)          # el pico grande
    pico(V(.180, .490, -.520), .800, .275, 10, .3, (.14, -.02), .70, 8, .84, 6)          # el de al lado
    pico(V(-.280, .480, -.470), .640, .190, 8, .1, (-.22, .0), .66, 12, 1.0, 4)
    pico(V(.040, .470, -.700), .640, .270, 10, .6, (.02, -.10), .64, 15, .72, 5)
    for c, r in ((V(.330, .620, -.430), .085), (V(-.350, .590, -.560), .075), (V(.215, .560, -.740), .080), (V(-.140, .560, -.760), .070)): bola(m, c, (r, r*.8, r), lambda u, k, q, n: mz(K3, K0, lim_(.4 + .6*n[1])) if n[1] < .55 else N1, 'Piedra', n=7, jit=.07)
    for x, y, z, L in ((-.36, .90, -.52, .10), (-.33, .86, -.44, .07), (.36, .92, -.50, .09), (.30, .86, -.42, .06), (.10, .84, -.86, .10), (.00, .82, -.88, .07)): m.mechon(V(x, y, z), V(0, -1, 0), L, .018, .016, N1, rgb('#a9dcff'), arriba=Z, perfil=((0, 1), (.5, .6), (1, 0)), mat='Metal')          # carámbanos
    # el pino torcido, en la saliente de la derecha
    b = V(.300, 1.215, -.520); m.pieza('Pino', b, 'Montana'); P = [b + V(-.03, -.09, 0), b, b + V(.050, .080, .010), b + V(.060, .190, .010), b + V(.030, .310, .010), b + V(.040, .420, .010)]; m.tubo(P, [.036, .032, .027, .022, .016, .008], [M2, M1], n=7, jit=.06)
    for i, (p, r, h) in enumerate(((P[2] + V(.01, .03, 0), .165, .135), (P[3] + V(0, -.01, 0), .140, .130), (P[4] + V(0, -.03, 0), .105, .115), (P[5] + V(0, -.04, 0), .068, .110))):
        n = 11
        for j in range(n): a = TAU*(j + .5*(i % 2))/n; o_ = V(math.sin(a), 0, math.cos(a)); m.mechon(p + V(0, h*.45, 0) + o_*r*.10, uni(o_ + V(0, -.50, 0)), r*1.10, r*.34, r*.13, G2 if j % 2 else G3, G1 if j % 2 else G2, arriba=Y, dobla=V(0, -.16, 0), perfil=((0, .40), (.55, 1.0), (1, .12)), jit=.05)
        for j in range(0, n, 3): a = TAU*(j + .7*i)/n; o_ = V(math.sin(a), 0, math.cos(a)); m.gema(p + V(0, h*.22, 0) + o_*r*.62, uni(o_*.4 + Y), r*.30, .014, N0, 'Pelo', n=7, h2=.006)          # copos en las ramas
        m.loft([ovalo(p + V(0, y*h, 0), X, Z, r*q, r*q, n=9, p=2) for y, q in ((.10, .34), (.45, .26), (1.05, .03))], G2, jit=.06)
    m.gema(P[5] + V(0, .085, 0), Y, .020, .030, N0, 'Pelo', n=6)
    # la nubecita que le da vueltas al pico
    c = V(-.215, 1.600, -.270); m.pieza('Nube', c, 'Montana'); m.nube_c = c.copy(); m.nube_eje = V(-.215, 1.600, -.520)
    for d, r in (((0, 0, 0), .070), ((.075, -.008, .006), .052), ((-.078, -.010, -.004), .055), ((.030, .034, .004), .050), ((-.035, .030, 0), .048), ((.125, -.018, 0), .032), ((-.128, -.020, 0), .034)): bola(m, c + V(*d), (r, r*.80, r*.9), lambda u, k, q, n: mz(N2, N0, lim_(.55 + .5*n[1])), n=9, eje=Y, jit=.02)
    # las sogas: dos tirantes por los hombros y la vuelta que abraza la piedra
    m.pieza('Tirantes', o, 'Pecho')
    for s in (1, -1):
        A = [V(s*.330, .700, -.420), V(s*.418, .690, -.200)]; R_ = [(1, .690, 90), (1, .700, 66), (1, .725, 47), (1, .790, 33)]          # sale de la piedra, pasa por debajo del brazo, cruza el pecho y sube por el hombro
        O = [V(s*math.sin(math.radians(a)), y, math.cos(math.radians(a))) for _, y, a in R_]; D = [V(-q[0], 0, -q[2]) for q in O]; O += [V(s*.215, .880, 1), V(s*.215, .965, 1)]; D += [V(0, 0, -1)]*2; O += [V(s*.215, 1.6, .150), V(s*.215, 1.6, .050), V(s*.205, 1.6, -.060), V(s*.195, 1.6, -.160)]; D += [V(0, -1, 0)]*4
        for q in m.pegar(['Torso', 'Panza'], O, D, 2.0):
            if q: A.append(q[0] + q[1]*.030)
        A += [V(s*.190, 1.030, -.280), V(s*.175, .980, -.400)]
        L = [0]; [L.append(L[-1] + np.linalg.norm(b_ - a_)) for a_, b_ in zip(A, A[1:])]; cl = list(zip(L, A)); n = 54; cen = [curva(cl, L[-1]*i/n) for i in range(n + 1)]
        for h in range(2): m.tubo([c_ + V(math.cos(i*1.05 + math.pi*h)*.013*s, math.sin(i*1.05 + math.pi*h)*.013, math.cos(i*1.05 + math.pi*h)*.006) for i, c_ in enumerate(cen)], [.0240]*(n + 1), lambda u, k, c_, n_, h=h: mz(S2, S0 if h else S1, lim_(.5 + .5*n_[1])), 'Seda', n=6, jit=.05)
    q = m.pegar(['Torso'], [V(0, .905, 1)], [V(0, 0, -1)])[0]; A = [V(s_*.205, .905, .0) for s_ in (1, -1)]; P = [(q_[0] + q_[1]*.030) for q_ in m.pegar(['Torso'], [V(x, .900 - .02*math.cos(x*8), 1) for x in np.linspace(.20, -.20, 13)], [V(0, 0, -1)]*13) if q_]          # la que cruza el pecho, con su nudo
    m.tubo(P, [.0200]*len(P), lambda u, k, c_, n_: S0 if (int(u*26) + k) % 3 else S2, 'Seda', n=7); c = P[len(P)//2] + V(0, 0, .010); m.gema(c, Z, .040, .022, S1, 'Seda', n=8)
    for s in (1, -1): m.mechon(c + V(s*.012, -.016, .006), uni(V(s*.35, -1, .25)), .100, .014, .012, S2, S0, arriba=Z, perfil=((0, .8), (.8, 1), (1, .7)), mat='Seda')
    m.en('Montana')
    for y0, k in ((.760, 1.0), (.985, .86)):          # vueltas alrededor de la piedra
        Q = m.pegar(['Montana'], [V(-.02 + math.sin(a)*1.2, y0 + .02*math.sin(3*a), -.54 + math.cos(a)*1.2) for a in np.linspace(0, TAU, 29)], [V(-math.sin(a), 0, -math.cos(a)) for a in np.linspace(0, TAU, 29)], 2.0); Q = [q_[0] + q_[1]*.012 for q_ in Q if q_]; m.tubo(Q, [.021]*len(Q), lambda u, k_, c_, n_: S0 if (int(u*58) + k_) % 3 else S2, 'Seda', n=6, tapas=(False, False))


# ------------------------------------------------------------------------------ Gramo, el lemming entrenador
def gramo(m):
    o = m.mono_top.copy(); m.pieza('Gramo', o, RAIZ_P); m.gramo0 = o - V(0, 0, 0); q = lambda x, y, z: o + V(x, y, z)
    pl = lambda u, k, c, n: C0 if n[2] > .30 and abs(c[0] - o[0]) < .034 else mz(L2, L0, lim_(.45 + .55*n[1]))
    m.loft([ovalo(q(0, y, z), X, Z, w, f, b, n=12, p=2.1) for y, w, f, b, z in ((.016, .030, .030, .030, 0), (.024, .050, .048, .048, 0), (.046, .060, .060, .056, .002), (.070, .057, .055, .052, .002), (.090, .044, .042, .042, .002))], pl, jit=.03)
    m.loft([ovalo(q(0, y, .001), X, Z, w, w*.98, n=14, p=2.1) for y, w in ((.024, .0535), (.028, .0600), (.044, .0640), (.048, .0610))], lambda u, k, c, n: mz(A2, A0, lim_(.5 + .5*n[1])), 'Seda'); m.caja(q(0, .034, .062), X, Y, Z, (.017, .022, .004), A0, 'Seda', b=.3)          # su cinturón azul
    m.tubo([q(math.sin(a)*.047, .090 - .010*math.cos(a), math.cos(a)*.046) for a in np.linspace(0, TAU, 13)], [.0028]*13, R1, n=4, tapas=(False, False)); c = q(.010, .068, .061); m.tubo([c + V(-.010, 0, 0), c + V(.012, 0, .004)], [.0075, .0075], O1, 'Metal', n=7); m.gema(c + V(-.008, -.003, 0), Z, .0095, .006, O0, 'Metal', n=8)          # el pito
    for l, s in (('D', 1), ('I', -1)):
        b = q(s*.024, .024, .004); m.pieza('GPie' + l, b, 'Gramo'); m.loft([ovalo(b + V(s*.002, y, z), X, Z, w, f, f, n=8, p=2) for y, w, f, z in ((-.024, .017, .024, .012), (-.016, .018, .024, .012), (-.006, .015, .016, .004), (.008, .013, .013, 0))], [ROSA0, L1], jit=.03)
        b = q(s*.050, .076, .006); m.pieza('GBrazo' + l, b, 'Gramo'); d = uni(V(s*.55, -.80, .35)); m.tubo([b, b + d*.022, b + d*.044], [.0150, .0145, .0120], [L1, L0], n=7); bola(m, b + d*.052, .0135, ROSA0, n=7); m.gmano = getattr(m, 'gmano', {}); m.gmano[l] = b + d*.054
    h = q(0, .134, .006); m.pieza('GCab', q(0, .092, .002), 'Gramo'); m.gcab_c = h.copy()
    m.loft([ovalo(h + V(0, dy, z), X, Y, w, a, b, n=14, p=2.1) for z, w, a, b, dy in ((-.052, .020, .018, .020, 0), (-.044, .042, .036, .038, 0), (-.018, .060, .048, .048, 0), (.014, .062, .046, .050, 0), (.038, .050, .036, .042, -.002), (.052, .030, .020, .026, -.006))], lambda u, k, c, n: C0 if c[1] < h[1] - .006 and n[2] > -.15 else (L3 if abs(c[0]) < .012 and n[1] > .3 else mz(L2, L0, lim_(.45 + .55*n[1]))), jit=.03)
    for s in (1, -1): bola(m, h + V(s*.036, -.022, .022), (.030, .024, .028), lambda u, k, c, n: mz(C2, C0, lim_(.6 + .5*n[1])), n=9, eje=Y, jit=.02); m.gema(h + V(s*.047, -.010, .040), uni(V(s*.7, .1, 1)), .0100, .002, ROSA1, 'Pelo', n=7); bola(m, h + V(s*.046, .040, -.012), (.018, .018, .010), lambda u, k, c, n: ROSA0 if n[2] > .4 else L2, n=8, eje=Y)
    m.gema(h + V(0, -.010, .058), uni(V(0, .2, 1)), .0085, .006, ROSA1, 'Pelo', n=7, aplana=.75)
    for s in (1, -1): m.caja(h + V(s*.0055, -.0300, .0500), X, Y, Z, (.0048, .0085, .0025), BLANCO, 'Pelo', b=.2, jit=0)          # paletas
    for s in (1, -1):
        for a in (-.12, .18): p = h + V(s*.034, -.016, .046); m.tubo([p, p + V(s*.030, a*.03, .004), p + V(s*.056, a*.075, -.004)], [.0010, .0009, .0004], L3, n=3)
    Q = [ovalo(h + V(0, y, -.001), X, Z, w, w*.93, n=16, p=2.1) for y, w in ((.012, .0635), (.016, .0665), (.030, .0635), (.033, .0600))]; m.loft(Q, lambda u, k, c, n: BLANCO if n[2] > .72 and abs(c[0]) < .022 else mz(R2, R1, lim_(.6 + .4*n[1])), 'Seda', jit=.02); m.gema(h + V(0, .022, .0610), Z, .0085, .002, R1, 'Seda', n=9)          # la vincha con su sol
    m.pieza('GVincha', h + V(0, .022, -.062), 'GCab'); b = h + V(0, .022, -.062); m.gema(b, -Z, .012, .008, R1, 'Seda', n=6)
    for s in (1, -1): m.mechon(b, uni(V(s*.45, -.30, -1)), .085 + .015*(s > 0), .012, .004, R2, R0, arriba=uni(V(0, 1, -.3)), dobla=V(0, -.25, 0), perfil=((0, .5), (.6, 1), (1, .8)), mat='Seda')
    # ojos: abiertos, cerrados de fuerza y en ^ ^; la boca abierta
    m.en('GCab'); go = {s: m.pegar(['GCab'], [h + V(s*.0250, .001, .3)], [-Z], .5)[0][0] for s in (1, -1)}; m.pieza('GAbre', h + V(0, .004, .044), 'GCab')
    for s in (1, -1): p = go[s]; e = uni(V(s*.42, .05, 1)); m.gema(p, e, .0175, .006, NEGRO, 'Seda', n=10, h2=.004, aplana=1.15); m.gema(p + e*.0055 + V(-.0045, .006, 0), e, .0050, .0014, BLANCO, 'Brillo', n=6); m.gema(p + e*.0055 + V(.005, -.006, 0), e, .0026, .001, BLANCO, 'Brillo', n=5); m.mechon(p + V(-s*.011, .0165, .004), uni(V(s, .32, -.42)), .026, .0046, .0040, L3, L3, arriba=Z, perfil=((0, 1), (1, .3)))
    m.pieza('GCierra', h + V(0, .004, .044), 'GCab', escala=.002)
    for s in (1, -1): p = go[s] + Z*.003; [m.caja(p + V(-s*.001, y, 0), uni(V(s, y*42, -.25)), Y, Z, (.0125, .0030, .0030), NEGRO, 'Pelo', b=.2) for y in (.0045, -.0045)]          # > <
    m.pieza('GRisa', h + V(0, .004, .044), 'GCab', escala=.002)
    for s in (1, -1): p = go[s] + V(0, -.004, .003); m.tubo([p + V(x, .010*(1 - (x/.013)**2), -.25*s*x) for x in np.linspace(-.013, .013, 7)], [.0014, .0026, .0030, .0030, .0030, .0026, .0014], NEGRO, n=4)
    m.pieza('GBoca', h + V(0, -.030, .046), 'GCab', escala=.002); m.gema(h + V(0, -.034, .0485), uni(V(0, -.15, 1)), .0165, .003, BOCA2, 'Pelo', n=9, h2=.004, aplana=1.1); m.gema(h + V(0, -.041, .0510), uni(V(0, -.1, 1)), .0085, .002, LENGUA, 'Pelo', n=7, aplana=.7)
    # la paleta de árbitro (en la mano derecha) y la piedrita que nunca pudo levantar
    p = m.gmano['D']; m.pieza('GPaleta', p, 'GBrazoD'); d = uni(V(.25, 1, .20)); S_, N_ = marco(d, Z); m.tubo([p - d*.022, p + d*.030], [.0042, .0042], M1, n=6)
    c = p + d*.066; F = [(-.042, .010), (-.034, .030), (-.016, .040), (-.004, .034), (.004, .034), (.018, .042), (.034, .034), (.042, .012)]; m.loft([np.array([c + d*y + S_*w*x + N_*.0045*z for x, z in ((-1, 0), (-.85, 1), (.85, 1), (1, 0), (.85, -1), (-.85, -1))]) for y, w in F], lambda u, k, q_, n: O1 if k in (0, 2, 3, 5) else (R1 if abs(np.dot(q_ - c, d)) < .024 and abs(np.dot(q_ - c, S_)) < .030 else H2), 'Seda', jit=.02); [m.gema(c + N_*.0055*z, N_*z, .015, .002, O0, 'Metal', n=10) for z in (1, -1)]
    m.pieza('GPiedra', o + V(0, .010, .10), RAIZ_P, escala=.002); bola(m, o + V(0, .010, .10), (.040, .032, .036), lambda u, k, c_, n: mz(K3, K0, lim_(.45 + .55*n[1])), 'Piedra', n=7, jit=.08)


GRAMO_P = ('G',); SIN = ('Brillo', 'FxSol', 'FxRojo', 'FxHielo', 'FxAurora', 'FxVioleta', 'Sombra')
def construir(con_clips=True, solo=None, fx=True, procesos=4):
    m = Modelo(NOMBRE, 19); materiales(m); m.angulo = ANGULO
    tronco(m); pelo_tronco(m); faja(m); soga(m); delantal(m); patas(m); brazos(m); cabeza(m); pintura(m); parche(m); ojos(m); peinado(m); orejas(m); montana(m); gramo(m)
    if fx: import oso_efectos as F; F.efectos(m)
    luz = dict(sin_mats=SIN, minimo=.48, gama=.80, tinte=(.90, .94, 1.0)); G = [n for n in m.orden if n.startswith(('Gramo', 'GPie', 'GBrazo', 'GCab', 'GVincha', 'GPaleta', 'GPiedra', 'GAbre', 'GCierra', 'GRisa', 'GBoca'))]; MO = ['Montana', 'Pino', 'Nube']; ap = [n for n in m.orden if n.startswith(('Fx', 'Risa', 'Equis', 'Mareo', 'Lengua', 'PinturaLuz', 'Del', 'Papel'))]; m.gramo_p = G; todo = set(m.orden)
    m.hornear_luz(sin_piezas=set(ap + G + MO + ['Tirantes']), dist=.34, **luz)
    for g, d in ((MO, .34), (G, .05), (['Delantal'] + [f'Papel{i}' for i in range(4)], .10), (['Tirantes'], .05)): m.hornear_luz(sin_piezas=todo - set(g), dist=d, suelo=-1e9, **luz)
    if con_clips: import oso_ataques as A; A.animar(m, solo, procesos)
    else:
        ab = {n + l: dict(r=eje_giro(m.ojo[l]['S'], -math.radians(a))) for l in 'DI' for n, a in (('Parpado', 24), ('Bajo', -48))}; m.clip('Reposo', .1, lambda t: {'Cuerpo': dict(t=V(0, 3e-5, 0)), **ab})
    return m
def guardar(m, ruta): os.makedirs(os.path.dirname(ruta) or '.', exist_ok=True); return m.escribir(ruta, piel=True, sueltas=[n for n in m.orden if n.startswith('Fx')])

if __name__ == '__main__':
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/oso/Oso_forzudo.glb'); quieto = len(sys.argv) > 2 and sys.argv[2] == '--quieto'
    m = construir(not quieto, None if quieto or len(sys.argv) <= 2 else set(sys.argv[2].split(',')), fx=not quieto); print(guardar(m, ruta), ruta, len(m.orden), 'piezas')
