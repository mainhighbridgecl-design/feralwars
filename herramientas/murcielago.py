"""Murciélago dramático (Fortaleza del Huargo, Nv 19), rehecho desde cero como personaje con el estilo del Ratón ladrón.

Quién es: el Conde. Nadie sabe de qué. Vive en lo más alto de la torre, se cree un vampiro de seiscientos años y todo, absolutamente todo, le
parece una tragedia: una luciérnaga es el sol, un rasguño es la muerte, un silencio es una traición. Se desmaya a cada rato, siempre con
una mano en la frente y siempre mirando de reojo si alguien lo está viendo.

Lo que lleva: sus alas SON la capa (negra violeta por fuera, carmesí por dentro, con sus varillas y su ruedo en puntas), un cuello alto que se
eriza cuando se ofende, chorrera de encaje, chaleco con reloj de bolsillo que siempre marca medianoche (las agujas están pintadas), medias
blancas y zapatos con hebilla. La espada es un fierro de asar de la cocina del Huargo con un platillo de vela por cazoleta. La copa trae «sangre»...
con una frutilla en el borde: es jugo. La sangre de verdad lo desmaya.

Su compañera: Crescendo, una araña violinista que vive colgada de su oreja como si fuera un aro. Le pone música a cada tragedia, lo ataja con
un hilo cuando se desmaya y después levanta un cartel con el puntaje. Nunca le ha puesto un diez.

Se modela en la pose de reposo en bloques; +z adelante, y arriba, "D" es +x. Las alas son una membrana con esqueleto (m.blandas): una grilla de
huesos por ala (columnas y filas) que mueve murcielago_actor.py. Las piezas Fx van escondidas (escala 0.002).

Uso: python3 herramientas/murcielago.py [salida.glb] [Clip1,Clip2 | --quieto]   (por defecto arte3d/pruebas/murcielago/Murcielago_dramatico.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from ardilla import peinar, vuelta, cinta
from raton_ladron import bola, aro, disco, estrella

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
NOMBRE = 'Murcielago_dramatico'; RAIZ_P = 'Conde'

F0, F1, F2, F3, F4 = (rgb(c) for c in ('#d9c6fb', '#b496ea', '#8f6cd0', '#6748a6', '#42306f'))               # pelo lila
C0, C1, C2 = (rgb(c) for c in ('#fbf2ff', '#e6d4fa', '#c3a8e6'))                                                 # cara y panza
H0, H1, H2 = (rgb(c) for c in ('#4b4470', '#2b2544', '#17122a'))                                                 # el peinado engominado
A0, A1, A2, A3 = (rgb(c) for c in ('#5a4a94', '#413373', '#2f2457', '#1f173d'))                                 # capa por fuera
R0, R1, R2, R3 = (rgb(c) for c in ('#ff6a63', '#ec2f49', '#b3173e', '#74102f'))                                 # forro carmesí
VA0, VA1 = rgb('#a48ce0'), rgb('#7359b4')                                                                         # varillas del ala
W0, W1, W2, W3 = (rgb(c) for c in ('#ffffff', '#f1eefb', '#d5cfec', '#a9a2cc'))                                 # encaje y camisa
N0, N1, N2 = (rgb(c) for c in ('#4a4468', '#2c2744', '#191528'))                                                 # chaleco y zapatos
O0, O1, O2, O3 = (rgb(c) for c in ('#fff0a6', '#ffc93f', '#d98f1f', '#8a5212'))                                 # oro
P0, P1, P2, P3 = (rgb(c) for c in ('#f4f7ff', '#c3cde2', '#8793b2', '#4d5674'))                                 # fierro y plata
S0, S1, S2 = (rgb(c) for c in ('#ffb7c3', '#ff7f9c', '#cf4a78'))                                                 # orejas por dentro y nariz
I0, I1, I2, I3 = (rgb(c) for c in ('#ffc2d2', '#ff4f7b', '#d0144a', '#4a0519'))                                 # iris
SOM0, SOM1 = rgb('#8a4bb8'), rgb('#57288a')                                                                       # sombra de ojos
RU0, RU1, RU2 = (rgb(c) for c in ('#ff8fa0', '#f0193f', '#8c0b28'))                                             # rubí y jugo
FR0, FR1, FR2, HO0, HO1 = (rgb(c) for c in ('#ff6b5e', '#ee2f33', '#b01526', '#7fd44c', '#3f9434'))             # frutilla
T0, T1, T2, T3, T4 = (rgb(c) for c in ('#c9fff0', '#6fe8cf', '#2fb8a6', '#167a7c', '#0c474e'))                 # la araña
VI0, VI1, VI2 = (rgb(c) for c in ('#f0a35a', '#c26a2c', '#6d3315'))                                             # violín
PA0, PA1, PA2 = (rgb(c) for c in ('#fff8e2', '#f1e2b8', '#c8ae78'))                                             # papel y vela
BLANCO, NEGRO, BOCA, BOCA2, LENGUA = (rgb(c) for c in ('#fffdf6', '#120d18', '#c23a5c', '#4f0f28', '#f58a9e'))
HILO = rgb('#f4f6ff')

PLUMA = ((0, .85), (.28, 1.0), (.64, .60), (1, 0)); CORTO = ((0, .62), (.42, 1.0), (1, 0)); REDONDA = ((0, .55), (.30, 1.0), (.75, .80), (1, .16))
HC = V(0, .800, .030)                                           # centro de la cabeza
HOM, COD, MUN = V(.122, .562, -.012), V(.214, .452, -.040), V(.204, .392, .082)          # hombro, codo y muñeca (lado D)
lado = lambda p, s: V(p[0]*s, p[1], p[2])


def materiales(m):
    m.material('Pelo', (.5, .5, .5), rug=.8)
    m.material('Seda', (.5, .5, .5), met=.08, rug=.45)             # capa, forro y zapatos
    m.material('Metal', (.55, .55, .55), met=.45, rug=.30)
    m.material('Brillo', (.03, .03, .03), emis=(1.0, .97, .94), fuerza=1.0, rug=.7)
    m.material('Jugo', (.5, .5, .5), met=.10, rug=.25)
    m.material('FxSol', (.03, .02, .01), emis=(1.0, .74, .16), fuerza=1.0, rug=.7)
    m.material('FxRojo', (.03, .01, .01), emis=(1.0, .09, .12), fuerza=1.0, rug=.7)
    m.material('FxRosa', (.03, .01, .02), emis=(1.0, .36, .52), fuerza=1.0, rug=.7)
    m.material('FxLila', (.02, .01, .03), emis=(.62, .36, 1.0), fuerza=1.1, rug=.7)
    m.material('FxAzul', (.01, .02, .03), emis=(.25, .72, 1.0), fuerza=1.1, rug=.7)
    m.material('Sombra', (.028, .020, .050), rug=1.0)


# ------------------------------------------------------------------------------ ayudas
def malla(m, P, col, mat='Pelo', cierra=False, hacia=None, jit=.03, parte=False):
    """Superficie de una grilla de puntos [fila][columna]; col(i, j, centro, normal). parte: cada cuadro en dos triángulos (si se va a doblar)."""
    F, C = len(P), len(P[0]); base = 1 + m.az.uniform(-.03, .03)
    for i in range(F - 1):
        for j in range(C if cierra else C - 1):
            Q = [P[i][j], P[i][(j + 1) % C], P[i + 1][(j + 1) % C], P[i + 1][j]]; k = 1 + m.az.uniform(-jit, jit)
            for q in ([Q] if not parte else [[Q[0], Q[1], Q[2]], [Q[0], Q[2], Q[3]]]):
                u = [q[0]] + [q[k_] for k_ in range(1, len(q)) if np.linalg.norm(q[k_] - q[k_ - 1]) > 1e-6]
                if len(u) > 2 and np.linalg.norm(u[0] - u[-1]) < 1e-6: u.pop()
                if len(u) < 3: continue
                u = np.array(u); n = Modelo._normal(u); a = np.linalg.norm(n)
                if a < 1e-10: continue
                n = n/a; c = u.mean(0)
                if hacia is not None and np.dot(n, hacia(c)) < 0: u, n = u[::-1], -n
                m.cara(u, n, np.clip(np.asarray(col(i, j, c, n) if callable(col) else col)*base*k, 0, 1), mat)
def giro_a(e, arriba=Y): S, N = marco(e, arriba); return np.column_stack([S, N, uni(e)])
def lim_(x, a=0.0, b=1.0): return min(b, max(a, x))


# ------------------------------------------------------------------------------ tronco: pechito inflado, cintura de avispa
#          y     ancho adelante atrás  corrimiento z
CADERA = [(.262, .030, .030, .034, -.008), (.274, .068, .064, .070, -.008), (.300, .088, .080, .086, -.008), (.332, .086, .078, .080, -.006), (.362, .076, .070, .070, -.004), (.392, .072, .067, .064, -.002)]
PECHO = [(.366, .070, .064, .062, -.004), (.396, .077, .074, .068, .000), (.436, .096, .098, .078, .006), (.486, .114, .116, .086, .010), (.532, .118, .110, .084, .006), (.572, .098, .084, .074, .000), (.604, .062, .056, .054, .000)]

def color_chaleco(u, k, c, n):
    a = math.degrees(math.atan2(abs(c[0]), c[2] + .001))
    if c[2] > 0 and abs(c[0]) < .020 + max(0, c[1] - .46)*.42: return mz(W2, W0, .55 + .45*n[1])          # la camisa que asoma
    if c[2] > 0 and abs(c[0]) < .040 + max(0, c[1] - .46)*.46 and c[1] > .47: return R1                     # solapa carmesí
    return mz(N1, N0, lim_(.42 + .4*n[1] + .25*(int(a/11) % 2)))                                              # rayas finas

def tronco(m):
    m.pieza(RAIZ_P, (0, 0, 0)); m.pieza('Cuerpo', (0, 0, 0), RAIZ_P)
    m.pieza('Cadera', (0, .300, -.008), 'Cuerpo'); m.pieza('Panza', (0, .300, -.008), 'Cadera'); m.loft([ovalo((0, y, z), X, Z, w, f, b, n=16, p=2.2) for y, w, f, b, z in CADERA], lambda u, k, c, n: mz(N2, N1, lim_(.5 + .5*n[1])) if c[1] < .345 else color_chaleco(u, k, c, n))
    m.pieza('Pecho', (0, .390, -.002), 'Cadera'); m.pieza('Torso', (0, .390, -.002), 'Pecho'); m.loft([ovalo((0, y, z), X, Z, w, f, b, n=18, p=2.2) for y, w, f, b, z in PECHO], color_chaleco)
    # fajín carmesí con nudo y dos caídas
    m.en('Panza'); Q = []
    for y, k in ((.326, 1.02), (.332, 1.09), (.352, 1.11), (.366, 1.05)): Q.append(ovalo((0, y, -.005), X, Z, .083*k, .076*k, .078*k, n=20, p=2.2))
    m.loft(Q, lambda u, k, c, n: (R1, R2)[(k + int(u*3)) % 2], 'Seda', (False, False), jit=.05)
    c = V(.062, .346, .060); e = uni(V(.65, 0, 1)); bola(m, c, (.020, .020, .014), R1, 'Seda', n=8, eje=Y)
    for dx, L in ((.010, .110), (.026, .086)): m.mechon(c + V(dx - .014, -.008, .006), uni(V(.22 + dx*6, -1, .20)), L, .021, .006, R2, R1, arriba=e, dobla=V(.05, 0, -.10), perfil=((0, .45), (.5, .9), (.96, 1.0), (1, .75)), mat='Seda')
    for y in (.410, .440, .470): f = m.pegar(['Torso'], [V(.034, y, .4)], [V(0, 0, -1)])[0]; m.en('Torso'); disco(m, f[0] + f[1]*.002, f[1], .0085, .004, O1, 'Metal', n=8, col_canto=O2)          # botones
    # el reloj de bolsillo: cadena colgada en dos ondas y la tapa con la medianoche pintada
    m.en('Torso'); P = []
    for i in range(15):
        u = i/14; x = .034 - .118*u; y = .440 - .034*math.sin(math.pi*u) - .010*u; q = m.pegar(['Torso'], [V(x, y, .4)], [V(0, 0, -1)])[0]; P.append(q[0] + q[1]*.005)
    for i in range(14): m.gema(mz(P[i], P[i + 1], .5), P[i + 1] - P[i], .0050 if i % 2 else .0040, .0070, O1 if i % 2 else O0, 'Metal', n=5)
    q = P[-1]; m.pieza('Reloj', q, 'Torso'); n = uni(V(-.45, -.05, 1)); c = q + V(-.004, -.030, .008); disco(m, c, n, .026, .006, O1, 'Metal', n=14, col_canto=O2); disco(m, c + n*.0045, n, .0205, .003, PA0, 'Pelo', n=14, col_canto=PA1); S_, N_ = marco(n, Y)
    for w, L in ((.0022, .0155), (.0034, .0105)): m.caja(c + n*.0082 + N_*L*.5, S_, N_, n, (w, L*.55, .0008), N2, b=.3, jit=0, jit_p=0)          # las dos agujas, arriba: siempre medianoche
    for k in range(4): a = TAU*k/4; m.gema(c + n*.0078 + (S_*math.sin(a) + N_*math.cos(a))*.0170, n, .0022, .0008, R1, 'Pelo', n=5)
    aro(m, c + N_*.030, S_, .0055, .0020, O1, 'Metal', n=8, n2=4)


def chorrera(m):
    """La chorrera de encaje en tres volados y el rubí del cuello."""
    m.pieza('Chorrera', (0, .592, .070), 'Pecho')
    for j, (y, w, L, z) in enumerate(((.496, .038, .062, .118), (.532, .052, .066, .112), (.570, .060, .066, .092))):
        k = 7
        for i in range(k):
            f = (i - (k - 1)/2)/((k - 1)/2); p = V(f*w*.72, y + .010*(1 - f*f), z - .020*f*f); m.mechon(p, uni(V(f*.55, -1, .32 + .16*(i % 2))), L*(1 - .20*f*f), .017, .010, W1 if i % 2 else W2, W0, arriba=uni(V(f*.4, .25, 1)), dobla=V(0, 0, -.22 + .28*(i % 2)), perfil=((0, .55), (.5, 1.0), (.92, 1.05), (1, .55)), jit=.03)
    Q = [ovalo((0, y, .002), X, Z, w, f, f*.92, n=16, p=2.2) for y, w, f in ((.586, .070, .070), (.594, .080, .080), (.616, .078, .077), (.630, .068, .066))]; m.en('Pecho'); m.loft(Q, lambda u, k, c, n: (W0, W1)[k % 2], 'Pelo', jit=.03)          # corbatín
    m.en('Chorrera'); c = V(0, .598, .090); n = uni(V(0, .05, 1)); m.gema(c, n, .023, .008, O1, 'Metal', n=10, h2=.010); m.gema(c + n*.006, n, .0155, .011, RU1, 'Jugo', n=8, h2=.004); m.gema(c + n*.0165 + V(-.004, .005, 0), n, .0035, .001, BLANCO, 'Brillo', n=5)
    for k in range(8): a = TAU*k/8; m.gema(c + V(math.sin(a), math.cos(a), 0)*.0215 + n*.004, n, .0040, .003, O0, 'Metal', n=5)


def cuello_alto(m):
    """El cuello de conde: dos alas de tela que suben detrás de la cabeza y terminan en punta. Se erizan (cuello)."""
    hb = lambda a: .070 + .235*math.exp(-((a - 78)/30.0)**2) + .040*math.exp(-((a - 125)/22.0)**2)                    # alto según el ángulo desde atrás
    for l, s in (('D', 1), ('I', -1)):
        m.pieza('Cuello' + l, (s*.050, .588, -.040), 'Pecho'); A = np.array([-17, -6, 5, 16, 28, 40, 51, 62, 72, 82, 93, 106, 119, 132.]); K = np.linspace(0, 1, 6); o1 = .0035*(s > 0)          # atrás una mitad monta sobre la otra: al erizarse no se abre
        def pt(a, k, o=0.0):
            h = hb(max(a, 2)); r0 = o1*max(0, 1 - a/30) + .088 + .006*math.sin(math.radians(a)); fl = .118*math.exp(-((a - 78)/42.0)**2) + .040; r = r0 + fl*(k**1.25) + o; g = math.radians(a); return V(s*math.sin(g)*r, .582 + h*k, .004 - math.cos(g)*r*.96)
        malla(m, [[pt(a, k, .007) for a in A] for k in K], lambda i, j, c, n: mz(A2, A1, .35 + .4*(j % 2) + .2*i/5), 'Seda', hacia=lambda c: V(c[0], .0, c[2]))
        malla(m, [[pt(a, k) for a in A] for k in K], lambda i, j, c, n: mz(R3, R1, lim_(.25 + .17*i + .10*(j % 2))), 'Seda', hacia=lambda c: -V(c[0], .0, c[2] - .01))
        bo = [pt(a, 1.0, .0035) for a in A]; m.tubo([pt(A[0], 1, .0035)] + bo[1:-1] + [pt(A[-1], k, .0035) for k in (1.0, .6, .2, 0)], [.0045] + [.0062]*(len(bo) - 2) + [.0060, .0055, .0050, .0040], O1, 'Metal', n=5, jit=.03)


# ------------------------------------------------------------------------------ piernas: calzón corto, medias blancas y zapatos de hebilla
def patas(m):
    for l, s in (('D', 1), ('I', -1)):
        cad, rod, tob = V(s*.046, .288, -.006), V(s*.056, .168, .026), V(s*.054, .052, -.008); m.pieza('Muslo' + l, cad, 'Cadera')
        m.hueso(cad, rod, [(-.25, .036, .036, .038), (0, .046, .046, .050), (.40, .045, .044, .047), (.80, .040, .039, .040), (.98, .036, .036, .036), (1.04, .028, .028, .028)], lambda u, k, c, n: mz(N2, N0, lim_(.35 + .5*n[1] + .2*(k % 2))), n=10, p=2.2)
        d = uni(rod - cad); m.loft([ovalo(mz(cad, rod, t0), X, Z, r, r, n=10, p=2) for t0, r in ((.86, .041), (.90, .043), (1.0, .041), (1.04, .036))], R1, 'Seda', jit=.04); q = mz(cad, rod, .94) + V(s*.040, 0, .008); disco(m, q, V(s, 0, .3), .010, .004, O1, 'Metal', n=7, col_canto=O2)
        m.pieza('Pantorrilla' + l, rod, 'Muslo' + l); m.hueso(rod, tob, [(-.10, .025, .025, .026), (.10, .028, .027, .031), (.40, .027, .025, .032), (.75, .020, .020, .021), (1.10, .017, .018, .018)], lambda u, k, c, n: mz(W2, W0, lim_(.45 + .55*n[1] + .4*n[2])), n=9, p=2.1)
        m.pieza('Pie' + l, tob, 'Pantorrilla' + l); b = V(s*.056, 0, 0)          # zapato: taco rojo, punta larga
        m.loft([ovalo(b + V(s*x, y, z), X, Y, w, h1, h2, n=11, p=2.4) for z, x, y, w, h1, h2 in ((-.046, 0, .028, .020, .020, .010), (-.036, 0, .029, .029, .026, .014), (-.008, 0, .027, .032, .030, .015), (.024, .001, .021, .034, .024, .016), (.056, .002, .016, .031, .018, .013), (.086, .003, .013, .020, .013, .010), (.106, .003, .017, .007, .007, .006))], lambda u, k, c, n: mz(N2, N0, lim_(.25 + .75*n[1])), 'Seda', jit=.04)
        m.caja(b + V(0, .008, -.026), X, Y, Z, (.022, .009, .016), R1, 'Seda', b=.3); c = b + V(0, .050, .018); e = uni(V(0, .80, .60)); aro(m, c, e, .017, .0042, O1, 'Metal', n=4, n2=4, arriba=uni(V(1, 1, 0) - e*np.dot(V(1, 1, 0), e))); m.caja(c, X, uni(np.cross(e, X)), e, (.018, .0035, .003), O0, 'Metal', b=.3)
        m.loft([ovalo(tob + V(0, y, 0), X, Z, r, r, n=9, p=2) for y, r in ((-.008, .020), (.002, .024), (.010, .021))], N1, 'Seda')


# ------------------------------------------------------------------------------ brazos: manga abullonada, puño de encaje y garra fina
def brazos(m):
    m.palma_off = {}
    for l, s in (('D', 1), ('I', -1)):
        hom, cod, mun = lado(HOM, s), lado(COD, s), lado(MUN, s); m.pieza('Brazo' + l, hom, 'Pecho')
        m.hueso(hom, cod, [(-.24, .022, .024, .024), (-.10, .040, .042, .042), (.20, .050, .050, .050), (.55, .046, .046, .046), (.85, .036, .036, .036), (1.06, .027, .027, .027)], lambda u, k, c, n: mz(W2, W0, lim_(.40 + .5*n[1] + .16*(k % 2))), n=11, p=2.1)
        m.pieza('Antebrazo' + l, cod, 'Brazo' + l); d = uni(mun - cod)
        m.hueso(cod, mun, [(-.14, .022, .022, .022), (.05, .030, .030, .030), (.35, .032, .031, .031), (.66, .027, .026, .026), (.80, .024, .024, .024)], lambda u, k, c, n: mz(W2, W0, lim_(.40 + .5*n[1] + .16*(k % 2))), n=10, p=2.1)
        S_, N_ = marco(d, Y); q = mz(cod, mun, .74); m.loft([ovalo(q + d*z, S_, N_, r, r, n=10, p=2) for z, r in ((-.010, .026), (-.004, .032), (.010, .033), (.016, .028))], N1, 'Seda', jit=.04); m.gema(q + d*.003 + uni(V(s, .4, 0))*.032, uni(V(s, .4, 0)), .008, .004, O1, 'Metal', n=7)
        for i in range(11): a = TAU*i/11; o = S_*math.cos(a) + N_*math.sin(a); m.mechon(q + d*.012 + o*.022, uni(d + o*.75), .036, .0115, .006, W1, W0, arriba=o, dobla=o*.10, perfil=((0, .5), (.6, 1), (1, .55)), jit=.03)          # encaje
        m.pieza('Mano' + l, mun, 'Antebrazo' + l); c = mun + V(0, 0, .026)
        m.loft([ovalo(mun + V(-s*x, 0, z), X, Y, w, h, h, n=9, p=2.3) for z, x, w, h in ((-.012, 0, .014, .015), (.006, 0, .018, .021), (.030, .001, .019, .026), (.046, .002, .015, .024), (.052, .002, .010, .018))], lambda u, k, cc, n: mz(F3, F1, lim_(.45 + .55*n[1])), jit=.04)
        for i, (y, L) in enumerate(((.016, .92), (.000, 1.0), (-.016, .88))):          # tres dedos curvados hacia la palma y el pulgar
            P = [mun + V(-s*.001, y, .046), mun + V(-s*.004, y*1.10, .046 + .024*L), mun + V(-s*.017, y*1.08, .046 + .037*L), mun + V(-s*.030, y*1.0, .046 + .034*L)]; m.tubo(P, [.0095, .0090, .0080, .0062], [F2, F1], n=6, jit=.04); m.mechon(P[-1] - V(-s*.002, 0, 0), uni(V(-s*1, -.1, -.25)), .018, .0055, .0050, H0, H2, arriba=Y, perfil=((0, 1), (1, 0)))
        P = [mun + V(-s*.008, .016, .014), mun + V(-s*.024, .026, .026), mun + V(-s*.034, .024, .042)]; m.tubo(P, [.0100, .0090, .0066], [F2, F1], n=6, jit=.04); m.mechon(P[-1], uni(V(-s*.4, -.1, 1)), .017, .0055, .0050, H0, H2, arriba=Y, perfil=((0, 1), (1, 0)))
        m.palma_off[l] = V(-s*.022, .002, .036)


# ------------------------------------------------------------------------------ alas: una capa que se abre
NC, NF = 8, 6                                                   # columnas (de la espalda a la primera varilla) y filas (del brazo al ruedo)
TH = np.array([0., 27., 54., 82., 105., 124., 141., 157.])     # dónde cae cada columna en el ruedo: 0 = espalda, 90 = costado, 180 = adelante
LA = np.array([.32, .33, .33, .34, .38, .47, .60, .60])        # largo abierta
FI = np.array([0., 0., 0., 0., 0., -56., -22., 9.])            # abanico de las tres varillas, en grados respecto del brazo
ALA0 = dict(abre=0.0, cierra=.30, grande=1.0, vuelo=1.0, atras=0.0, fan=0.0, hem=.050, hoja=1.0)
def ala(**k): q = dict(ALA0); q.update(k); return q

def meta_ala(s, hom, cod, mun, fp, fc, q):
    """Dónde quiere estar cada nudo (NC, NF, 3). s = 1 (D) o -1 (I); fp y fc llevan puntos del reposo al pecho y al cuerpo de ahora."""
    dn = fc(V(0, 0, 0)) - fc(V(0, 1, 0)); dn = uni(dn); bk = uni(fp(V(0, .5, -1)) - fp(V(0, .5, 0))); k = q['abre']; g = q['grande']; u = np.linspace(0, 1, NF)[None, :, None]
    R = np.array([fp(V(0, .592, -.096)), fp(V(s*.082, .584, -.082)), mz(hom, cod, .40) + bk*.036 + dn*-.012, cod + bk*.030, mz(cod, mun, .55) + bk*.018 + dn*.010, mun + dn*.008, mun + dn*.004, mun])
    # como capa: de cada raíz al ruedo, con pliegues
    th = np.radians(TH*(.70 + .56*q['cierra'])); v = q['vuelo']; pl = 1 + .07*(-1)**np.arange(NC)
    H = np.array([fc(V(s*math.sin(a)*.262*v*f, q['hem'] + .012*abs(math.sin(2*a)), -.012 - math.cos(a)*(.262 if math.cos(a) > 0 else .235)*v*f)) for a, f in zip(th, pl)])
    rad = np.array([fc(V(s*math.sin(a), 0, -math.cos(a))) - fc(V(0, 0, 0)) for a in th]); cap = R[:, None]*(1 - u) + H[:, None]*u + rad[:, None]*(np.sin(np.pi*u)*.040*v)
    if k <= .001: return cap
    # como ala: abanico de varillas en el plano del brazo
    a = uni(mun - hom*.55 - cod*.45); b = uni(dn - a*np.dot(dn, a)); n = np.cross(a, b)*s; b = eje_giro(a, math.radians(q['atras'])*s) @ b; E = np.zeros((NC, 3)); f_ = q['fan']
    for c in range(NC):
        if c >= 5: an = math.radians(FI[c] + f_*(1 + .25*(c - 5))); d = a*math.cos(an) - b*math.sin(an)
        elif c <= 1: d = uni(dn*.94 + bk*.34)
        else: d = uni(b + a*(.05*(c - 2)) + bk*.10*(4 - c))
        E[c] = R[c] + d*LA[c]*g*(1.0 if c > 1 else .85)
    com = np.cross(a, b)*s; w = R[:, None]*(1 - u) + E[:, None]*u + bk[None, None]*(np.sin(np.pi*u)*.030*g*q['hoja']); return cap*(1 - k) + w*k

def ejes_ala(P, s, otra=None):
    """Un marco por nudo (NC, NF, 3, 3): bajando por la columna, cruzando columnas y hacia afuera. otra: la columna 1 de la otra ala
    (las dos van cosidas en la espalda y ahí comparten el marco, si no se abre la costura)."""
    tr = np.empty_like(P); tr[:, 1:-1] = P[:, 2:] - P[:, :-2]; tr[:, 0] = P[:, 1] - P[:, 0]; tr[:, -1] = P[:, -1] - P[:, -2]
    tc = np.empty_like(P); tc[1:-1] = P[2:] - P[:-2]; tc[0] = P[1] - (P[0] if otra is None else otra); tc[-1] = P[-1] - P[-2]; tc[4:, 0] = tc[4:, 1]
    nor = lambda A: A/np.maximum(1e-9, np.linalg.norm(A, axis=-1, keepdims=True)); tr = nor(tr); n = nor(np.cross(tc, tr))*s; return np.stack([tr, np.cross(n, tr), n], -1)

def festones(U):
    """Hasta dónde llega el ruedo en la columna U (con puntas en las varillas y arcos entre ellas)."""
    c = min(NC - 2, int(U)); f = U - c; return 1 - (.10 if c < 4 else .20)*math.sin(math.pi*f)**.75

def alas(m):
    m.ala = {}; quieto = lambda p: np.asarray(p, float)
    for l, s in (('D', 1), ('I', -1)):
        P = meta_ala(s, lado(HOM, s), lado(COD, s), lado(MUN, s), quieto, quieto, ala()); E = ejes_ala(P, s, P[1]*V(-1, 1, 1)); m.ala[l] = dict(P=P, E=E); nom = [[f'Ala{l}{c}_{r}' for r in range(NF)] for c in range(NC)]
        for c in range(NC):
            for r in range(NF): m.pieza(nom[c][r], P[c, r], 'Cuerpo')
        SU, SV = 3, 2; Us = np.linspace(0, NC - 1, (NC - 1)*SU + 1); Vs = np.linspace(0, 1, (NF - 1)*SV + 1); reg = []          # vértices: guardan su lugar en la grilla
        def pes(U, Vv):
            c = min(NC - 2, int(U)); f = U - c; y = Vv*(NF - 1); r = min(NF - 2, int(y)); h = y - r; return [((c, r), (1 - f)*(1 - h)), ((c + 1, r), f*(1 - h)), ((c, r + 1), (1 - f)*h), ((c + 1, r + 1), f*h)]
        def pto(U, Vv, o): W = pes(U, Vv); p = sum(P[i]*w for i, w in W); n = uni(sum(E[i][:, 2]*w for i, w in W)); r = p + n*o; return V(0, r[1], r[2]) if U == 0 else r
        for nm, o, cara_ in (('Membrana', .0045, 1), ('Forro', -.0045, -1)):
            pz = f'{nm}{l}'; m.pieza(pz, P[0, 0], 'Cuerpo'); G = [[pto(U, Vv*festones(U), o) for U in Us] for Vv in Vs]; W = [[pes(U, Vv*festones(U)) for U in Us] for Vv in Vs]; KP = np.array([p for f in G for p in f]); KW = [w for f in W for w in f]
            def pinta(i, j, c, n, nm=nm):
                q = i/(len(Vs) - 2); f = (j % SU)
                if nm == 'Membrana': return R2 if i == len(Vs) - 2 else mz(A2, A0, lim_(.18 + .30*(f == 1) + .42*q + .16*((j//SU) % 2)))
                return mz(R3, R1, lim_(.30 + .55*q + .28*(f == 1) - .10*((j//SU) % 2))) if i < len(Vs) - 2 else R0
            nn = E.reshape(-1, 3, 3)[:, :, 2]; PP = P.reshape(-1, 3); hacia = lambda c, PP=PP, nn=nn, k=cara_: nn[np.argmin(((PP - c)**2).sum(1))]*k
            malla(m, G, pinta, 'Seda', hacia=hacia, jit=.035, parte=True)
            m.blandas[pz] = _pesos_de(KP, KW, nom)
        for c in (5, 6, 7):          # las tres varillas, con uñita
            pz = f'Varilla{l}{c}'; m.pieza(pz, P[c, 0], 'Cuerpo'); T_ = np.linspace(0, 1, 11); C_ = [mz(P[c, min(NF - 2, int(t*(NF - 1)))], P[c, min(NF - 2, int(t*(NF - 1))) + 1], t*(NF - 1) - min(NF - 2, int(t*(NF - 1)))) for t in T_]; N_ = [E[c, min(NF - 1, int(round(t*(NF - 1))))][:, 2] for t in T_]; ra = [.0105 - .0050*t + (.0035 if i in (0, 4, 7) else 0) for i, t in enumerate(T_)]
            m.tubo([p + n*.006 for p, n in zip(C_, N_)], ra, lambda u, k, x, n: mz(VA1, VA0, .5 + .5*n[1]), n=6, arriba=N_[0], jit=.03); d = uni(P[c, -1] - P[c, -2]); m.mechon(P[c, -1] + N_[-1]*.006 - d*.004, d, .026, .0070, .0065, W2, W0, arriba=N_[-1], perfil=((0, 1), (1, 0)))
            KP = np.array(C_ + [P[c, -1] + d*.024]); KW = [[((c, min(NF - 2, int(t*(NF - 1)))), 1 - (t*(NF - 1) - min(NF - 2, int(t*(NF - 1))))), ((c, min(NF - 2, int(t*(NF - 1))) + 1), t*(NF - 1) - min(NF - 2, int(t*(NF - 1))))] for t in T_] + [[((c, NF - 1), 1.0)]]; m.blandas[pz] = _pesos_de(KP, KW, nom)

def _pesos_de(KP, KW, nom):
    """Cada punto toma los pesos del vértice de la grilla que le queda más cerca."""
    usa = sorted({n for w in KW for n, v in w if v > 0}); ix = {n: i for i, n in enumerate(usa)}; T = np.zeros((len(KW), len(usa)))
    for i, w in enumerate(KW):
        for n, v in w: T[i, ix[n]] += v if v > 0 else 0
    B = [nom[c][r] for c, r in usa]
    def f(Q): return B, np.concatenate([T[((Q[i:i + 3000, None] - KP[None])**2).sum(-1).argmin(1)] for i in range(0, len(Q), 3000)])
    return f


# ------------------------------------------------------------------------------ cabeza
CRANEO = [(-.150, .034, .032, .034, .004), (-.138, .072, .068, .070, .004), (-.108, .118, .112, .108, .002), (-.056, .152, .144, .130, .002), (.004, .166, .150, .136, .000), (.060, .160, .138, .132, -.004), (.104, .136, .112, .116, -.010), (.130, .098, .080, .088, -.018), (.144, .056, .044, .054, -.024)]
def color_cabeza(u, k, c, n):
    x, y, z = c[0], c[1] - HC[1], c[2] - HC[2]
    if z > .05 and y < .070 - abs(abs(x) - .070)*.5 and abs(x) < .128: return mz(C2, C0, lim_(.55 + .5*n[1] + .2*(z - .1)*8))          # la máscara clara
    if n[1] < -.55: return F3
    return mz(F3, F1, lim_(.42 + .55*n[1] + 1.2*z))

def cabeza(m):
    m.pieza('Cabeza', (0, .640, .004), 'Pecho'); m.cabeza_c = HC.copy()
    m.loft([ovalo((0, y, .002), X, Z, w, w*.95, n=10, p=2) for y, w in ((.590, .050), (.640, .050), (.690, .060))], F3)
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=18, p=2.15) for z, w, a, b, dy in CRANEO], color_cabeza)
    # hocico corto con dos bigoteras, nariz de hoja y colmillos de verdad (él jura que son de vampiro)
    for s in (1, -1): bola(m, HC + V(s*.030, -.052, .136), (.044, .032, .040), lambda u, k, c, n: mz(C1, C0, lim_(.5 + .6*n[1])), n=11, eje=Y, filas=(-.95, -.70, -.25, .25, .70, .95), jit=.02)
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=9, p=2.1) for z, w, a, b, dy in ((.140, .026, .018, .016, -.034), (.164, .030, .022, .018, -.030), (.178, .025, .018, .014, -.028), (.186, .012, .009, .007, -.028))], lambda u, k, c, n: mz(S2, S0, lim_(.45 + .6*n[1])), 'Seda', jit=.03)
    m.mechon(HC + V(0, -.016, .160), uni(V(0, 1, .10)), .062, .021, .010, S1, S2, arriba=Z, dobla=V(0, 0, -.25), perfil=((0, .55), (.35, 1.0), (.7, .62), (1, 0)), mat='Seda')          # la hoja de la nariz
    for s in (1, -1): m.gema(HC + V(s*.0115, -.030, .185), uni(V(s*.25, -.1, 1)), .0052, .001, BOCA2, 'Pelo', n=6, aplana=1.3)
    m.loft([ovalo(HC + V(0, -.068, z), X, Y, w, h, h, n=10, p=2.2) for z, w, h in ((.060, .052, .022), (.110, .050, .024), (.150, .036, .018), (.160, .020, .010))], BOCA2, jit=.02)          # el fondo de la boca
    for s in (1, -1): m.mechon(HC + V(s*.036, -.070, .158), uni(V(s*.05, -1, .04)), .042, .0085, .0080, W1, BLANCO, arriba=Z, dobla=V(-s*.05, 0, -.08), perfil=((0, .85), (.25, 1), (1, 0)), mat='Seda', jit=.01)
    m.pieza('Mandibula', HC + V(0, -.070, .070), 'Cabeza')
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=11, p=2.2) for z, w, a, b, dy in ((.058, .054, .008, .034, -.082), (.090, .054, .009, .036, -.084), (.124, .046, .009, .030, -.084), (.148, .031, .008, .020, -.083), (.158, .014, .004, .009, -.083))], lambda u, k, c, n: BOCA if n[1] > .5 else mz(C2, C0, lim_(.6 + .5*n[1] + .3*n[2])), jit=.02)
    for s in (1, -1): m.mechon(HC + V(s*.022, -.078, .142), uni(V(s*.1, 1, .05)), .015, .0048, .0045, W1, BLANCO, arriba=Z, perfil=((0, 1), (1, 0)), jit=.01)
    m.pieza('Lengua', HC + V(0, -.076, .092), 'Mandibula', escala=.002); m.loft([ovalo(HC + V(0, dy, z), X, Y, w, .0055, n=8, p=2) for z, w, dy in ((.086, .020, -.074), (.120, .024, -.071), (.150, .021, -.073), (.166, .010, -.078))], [LENGUA, LENGUA], jit=.02)
    m.en('Cabeza')
    for s in (1, -1):          # mejillas de pelo hacia atrás y mechones bajo la oreja
        for i, (a, L, w) in enumerate(((.65, .070, .030), (.10, .080, .034), (-.45, .058, .032), (-.95, .044, .028))):
            p = HC + V(s*(.138 - .012*abs(a)), math.sin(a)*.070 - .030, .010 - .01*i); m.mechon(p, uni(V(s*.80, math.sin(a)*.5 + .02, -.55)), L, w, .018, F2, F0 if i == 1 else F1, arriba=uni(V(s*.5, .3, .8)), dobla=V(0, .10, -.10), perfil=CORTO)
    ab = V(0, -1, 0)
    for z, n_, L, k in ((-.140, 5, .054, .1), (-.110, 7, .066, .3), (-.066, 7, .072, .6)): peinar(m, 'Cabeza', [(HC + V(0, -.03, z) + V(math.cos(a), math.sin(a), 0)*.4, -V(math.cos(a), math.sin(a), 0), f) for f in np.linspace(-1, 1, n_) for a in [-math.pi/2 + f*2.0]], V(0, -.3, -1), L, .034, mz(F3, F2, k), mz(F2, F1, k), alza=.22, perfil=REDONDA)


def peinado(m):
    """Engominado hacia atrás, con el pico de viuda bien marcado y un mechón blanco (dice que fue de un susto en 1432)."""
    m.en('Cabeza'); e = HC + V(0, 0, 0); g = .0085
    def pt(a, v):          # a: ángulo alrededor (0 = frente), v: 0 en la línea del pelo, 1 en la nuca
        f = abs(math.degrees(a)); borde = 40 + 26*math.exp(-(f/17.0)**2)*-1.0 + 22*math.exp(-((f - 52)/20.0)**2) + min(f, 150)*-.34; el = math.radians(borde + (90 - borde)*min(1, v)); return uni(V(math.sin(a)*math.cos(el), math.sin(el), math.cos(a)*math.cos(el)))
    A = np.radians(np.linspace(-168, 168, 37)); Vv = (0, .10, .26, .46, .70, .97); G = []
    for v in Vv:
        O = [pt(a, v) for a in A]; Q = m.pegar(['Cabeza'], [e + o*.42 for o in O], [-o for o in O], .8); G.append([(q[0] if q else e + o*.15) + o*(g*(.35 if v == 0 else 1.0) + .010*math.sin(math.pi*min(1, v*1.1))) for q, o in zip(Q, O)])
    malla(m, G, lambda i, j, c, n: (mz(W2, W0, .5 + .5*n[1]) if 21 <= j <= 22 else mz(H2, H0, lim_(.30 + .55*n[1] + .30*(j % 2)))), 'Seda', cierra=True, hacia=lambda c: c - e, jit=.05)
    c = [p for p in G[-1]]; m.cara(np.array(c), Y, H1, 'Seda')
    for x, a, L in ((-.030, -.35, .085), (.000, .0, .098), (.032, .35, .082)): m.mechon(HC + V(x, .070, -.128), uni(V(a*.5, -.25, -1)), L, .026, .016, H1, H0, arriba=Y, dobla=V(a*.3, .75, .1), perfil=CORTO, mat='Seda')          # las puntas rebeldes de la nuca

def coleta(m):
    """La coleta de conde, con su moño de cinta roja: cuelga y se mece."""
    p = HC + V(0, -.034, -.142); m.pieza('Coleta', p, 'Cabeza'); d = uni(V(0, -.86, -.52)); S = X; N = uni(np.cross(S, d))
    m.loft([ovalo(p + d*z + N*(-.030*(z/.20)**2) + V(0, 0, .0), S, N, w, h, n=9, p=2.1) for z, w, h in ((-.030, .030, .020), (-.006, .021, .017), (.020, .030, .022), (.070, .036, .026), (.120, .029, .021), (.165, .015, .011), (.196, .003, .003))], lambda u, k, c, n: W1 if k == 2 and u > .12 else mz(H2, H0, lim_(.25 + .5*n[1] + .4*(k % 2))), 'Seda', jit=.04)
    c = p + d*.004 + N*0; b = -uni(N if N[2] > 0 else -N)          # b: hacia atrás
    for s in (1, -1):
        m.mechon(c + b*.014 + S*s*.004, uni(S*s + Y*.42), .078, .030, .014, R2, R1, arriba=b, dobla=V(0, -.10, 0), perfil=((0, .30), (.35, .85), (.75, 1.0), (.95, .72), (1, .35)), mat='Seda')
        m.mechon(c + b*.012 + S*s*.004, uni(V(s*.34, -1, -.18)), .105, .017, .007, R1, R0, arriba=b, dobla=V(s*.08, 0, 0), perfil=((0, .5), (.4, .9), (.92, 1.0), (1, .5)), mat='Seda')
    m.gema(c + b*.020, b, .015, .009, R1, 'Seda', n=8)


def orejas(m):
    m.oreja_punta = {}
    for l, s in (('D', 1), ('I', -1)):
        b = HC + V(s*.098, .092, -.012); m.pieza('Oreja' + l, b, 'Cabeza'); d = uni(V(s*.46, 1, -.05)); fr = uni(V(s*.10, .05, 1)); S, N = marco(d, fr); S = S*(1 if S[0]*s > 0 else -1); L = .300; secs = []; PF = ((-.10, .040, .030), (.06, .062, .036), (.24, .080, .040), (.45, .078, .036), (.66, .058, .026), (.84, .032, .015), (.95, .013, .007), (1.0, .002, .002))
        g = V(s*.16, 0, -.10)
        for u, w, t in PF:
            c = b + (d*u + g*u*u)*L; secs.append(np.array([c + S*w*x + N*t*z for x, z in ((-1, .10), (-.86, .62), (-.50, .10), (0, -.28), (.50, .10), (.86, .62), (1, .10), (.62, -.80), (0, -1.10), (-.62, -.80))]))
        m.loft(secs, lambda u, k, c, n: (mz(S2, S1, lim_(.35 + u*.4)) if k in (2, 3) else mz(S1, S0, lim_(.2 + u*.5)) if k in (1, 4) else mz(F2, F1, lim_(.5 + .5*n[1])) if k in (0, 5) else mz(F4, F2, lim_(.45 + .4*u))), jit=.03)
        for v in (.20, .36, .52): c = b + (d*v + g*v*v)*L; w = .052*(1 - v*.55); m.tubo([c + S*w*x - N*(.006 + .004*abs(x)) for x in (-1, -.4, .4, 1)], [.0016, .0040, .0040, .0016], S2, n=4, jit=.02, jit_p=0)          # costillas de la oreja
        for i in range(4): f = (i - 1.5)/1.5; m.mechon(b + S*.030*f + N*.024 - d*.01, uni(d + S*.35*f + N*.35), .058 - .008*abs(f), .013, .009, F1, F0, arriba=N, perfil=CORTO)
        m.oreja_punta[l] = b + (d + g)*L
        if l == 'D':          # mordida y con dos aritos: dice que fue en un duelo
            c = b + (d*.52 + g*.27)*L + S*.070; aro(m, c, uni(N + S*.2), .017, .0036, O1, 'Metal', n=12, n2=5); aro(m, b + (d*.38 + g*.144)*L + S*.082, uni(N + S*.2), .013, .0032, O1, 'Metal', n=12, n2=5)
        else: c = b + (d*.30 + g*.09)*L + S*.082 + N*.010; m.gancho = c + V(0, -.012, 0); aro(m, c, uni(N + S*.1), .013, .0034, P1, 'Metal', n=12, n2=5)          # de aquí cuelga la araña


RO, HONDO, ALTO = .0610, .0370, 1.12
ANGULO = dict(arriba=30.0, abajo=-50.0)
def ojos(m):
    """Los del ratón (esferas con párpados que giran), con sombra violeta, iris carmesí y cejas de actor de cine mudo."""
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        p = m.pegar(['Cabeza'], [V(s*.072, HC[1] + .012, .6)], [V(0, 0, -1)], 1.0)[0][0]; e = uni(V(s*.34, .02, 1)); S, N = marco(e, Y); c = p - e*HONDO; m.ojo[l] = dict(S=S, N=N, e=e, s=s)
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a))
        m.en('Cabeza'); aro_ = []
        for i in range(21): a = TAU*i/20; q = m.pegar(['Cabeza'], [p + (S*math.cos(a) + N*math.sin(a)*ALTO)*.0560 + e*.2], [-e], .4)[0]; aro_.append((q[0] if q else p) + e*.001)
        m.tubo(aro_, [.0068]*21, lambda u, k, x, n_: SOM1 if x[1] > p[1] - .02 else mz(SOM0, C1, .4), n=6, tapas=(False, False), jit=.02, jit_p=0)          # ojeras de no dormir en seiscientos años
        def casquete(aa, r, col, cierra=True, n=18, mat='Pelo'): m.loft([np.array([c + dirp(a, TAU*(k + .5)/n)*r for k in range(n)]) for a in aa], col, mat, tapas=(False, cierra), jit=.01, jit_p=0)
        def pinta(u, k, x, n_):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e)))))); y = float(np.dot(uni(x - c), N))
            if a > 40: return BLANCO*(.82 + .18*lim_(.7 - 1.6*y))
            if a > 34.5: return I3
            return mz(I1, I0, lim_(-y*2.6)) if y < 0 else mz(I1, I2, lim_(y*2.9))
        m.pieza('Ojo' + l, c, 'Cabeza')
        for a, b, r in ((-15, 21, .0140), (16, -15, .0062)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b))); m.gema(c + d*RO*1.012, d, r, .0012, BLANCO, 'Brillo', n=8, h2=.002, arriba=N)
        m.pieza('Globo' + l, c, 'Ojo' + l); casquete((106, 84, 62, 42, 39, 32, 20), RO, pinta); m.pieza('Pupila' + l, c + e*RO*1.010, 'Globo' + l); casquete((17.5, 11, 5), RO*1.010, NEGRO)
        def tapa(r, lado_, col):
            pt = lambda th, ph: c + (S*math.cos(th) + (e*math.cos(ph) + N*math.sin(ph))*math.sin(th))*r; TT = np.radians(np.linspace(6, 174, 12)); PH = np.radians((0, 18, 38, 60, 86, 116, 148))*lado_
            for i in range(11):
                for j in range(6):
                    q = np.array([pt(TT[i], PH[j]), pt(TT[i + 1], PH[j]), pt(TT[i + 1], PH[j + 1]), pt(TT[i], PH[j + 1])]); n_ = uni(Modelo._normal(q)); f = uni(q.mean(0) - c)
                    if np.dot(n_, f) < 0: q, n_ = q[::-1], -n_
                    m.cara(q, n_, np.clip(col(j)*(1 + m.az.uniform(-.03, .03)), 0, 1), 'Pelo')
            return pt
        m.pieza('Parpado' + l, c, 'Ojo' + l); pt = tapa(RO*1.080, 1, lambda j: mz(SOM1, SOM0, .5*j) if j < 3 else F2)
        th = np.radians(np.linspace(8, 172, 13)); m.tubo([pt(a, .02) + uni(pt(a, 0) - c)*.002 for a in th], [.0058]*13, H2, n=5, jit=0, jit_p=0)          # delineado
        a_ = math.radians(166 if s < 0 else 14); b0 = pt(a_, .04); m.mechon(b0, uni((b0 - c)*.6/RO + S*s*.9 + N*.55), .032, .0060, .0050, H2, H2, arriba=e, perfil=((0, 1), (1, 0)), jit=0)          # la colita del delineado
        m.pieza('Bajo' + l, c, 'Ojo' + l); tapa(RO*1.072, -1, lambda j: mz(C1, SOM0, .35) if j == 0 else mz(C1, C2, .5))
        m.pieza('Mareo' + l, c + e*RO, 'Ojo' + l, escala=.002); casquete((60, 48, 34, 20, 8), RO*1.034, BLANCO); m.tubo([c + dirp(3 + 36*u, TAU*2.5*u)*RO*1.042 for u in np.linspace(0, 1, 28)], [.0019 + .0036*u for u in np.linspace(0, 1, 28)], I2, n=4, jit=0, jit_p=0)
        m.pieza('Risa' + l, c + e*RO*1.05, 'Ojo' + l, escala=.002); m.tubo([c + dirp(math.degrees(math.atan2(math.hypot(x, y), 1)), math.atan2(y, x))*RO*1.115 for x, y in ((.66*math.cos(a), -.26 + .66*math.sin(a)) for a in np.linspace(.10, math.pi - .10, 11))], [.0036, .0070, .0082, .0088, .0092, .0094, .0092, .0088, .0082, .0070, .0036], H2, n=5, jit=0, jit_p=0)
        m.pieza('Equis' + l, c + e*RO*1.09, 'Ojo' + l, escala=.002)
        for a in (45, 135): d = S*math.cos(math.radians(a)) + N*math.sin(math.radians(a)); m.caja(c + e*(RO*1.13), d, np.cross(e, d), e, (.035, .0078, .0055), H2, b=.3)
        q = m.pegar(['Cabeza'], [p + N*.076 + e*.3], [-e], .6)[0]; b, nc = q; nc = uni(nc + e*.8); lad = uni(S*s - nc*np.dot(S*s, nc)); alt = uni(np.cross(nc, lad)); alt = alt*(1 if alt[1] > 0 else -1); m.pieza('Ceja' + l, b + nc*.010, 'Cabeza'); m.ojo[l].update(ceja=nc, alt=alt)
        for dx, dy, L, w in ((-.050, .000, .112, .0165),): m.mechon(b + lad*dx + alt*dy + nc*.014, uni(lad + alt*.34), L, w, .012, H2, H1, arriba=nc, dobla=-alt*.50 - nc*.22, perfil=((0, .55), (.30, 1.0), (.66, .58), (1, 0)), mat='Seda')


# ------------------------------------------------------------------------------ lo que lleva
def frutilla(m, c, r, e=-Y):
    """Una frutilla: el secreto."""
    c = np.asarray(c, float); S, N = marco(e, Z); e = uni(e); m.loft([ovalo(c + e*z*r, S, N, w*r, w*r, n=9, p=2) for z, w in ((-.95, .30), (-.80, .78), (-.35, 1.0), (.25, .82), (.80, .46), (1.20, .08))], lambda u, k, q, n: mz(FR2, FR0, lim_(.5 + .5*n[1] + .1*(k % 2))), 'Jugo', jit=.04)
    for i in range(9): a = i*2.4; z = -.45 + .15*i; w = np.interp(z, (-.8, -.35, .25, .8), (.78, 1.0, .82, .46)); o = S*math.cos(a) + N*math.sin(a); m.gema(c + e*z*r + o*w*r, o, r*.085, r*.04, PA0, 'Pelo', n=5, arriba=e, aplana=1.0)
    for i in range(6): a = TAU*i/6; o = S*math.cos(a) + N*math.sin(a); m.mechon(c - e*.92*r, uni(o - e*.10), r*.95, r*.30, r*.10, HO1, HO0, arriba=-e, dobla=e*.30, perfil=((0, .5), (.45, 1), (1, 0)))
    m.tubo([c - e*.9*r, c - e*1.45*r + S*r*.12], [r*.12, r*.09], HO1, n=5)

def espada(m):
    """Un fierro de asar de la cocina del Huargo: cazoleta de platillo de vela (con su cera), mango forrado y rubí de vidrio. La hoja va hacia +y."""
    o = V(-.092, .345, .020); m.pieza('Espada', o, 'Cuerpo'); q = lambda x, y, z: o + V(x, y, z)
    m.loft([ovalo(q(0, y, 0), X, Z, r, r, n=8, p=2) for y, r in ((-.036, .0095), (-.030, .0125), (.030, .0115), (.036, .0135))], lambda u, k, c, n: (R2, N1)[int(u*7 + k*.25) % 2], 'Seda', jit=.05)
    m.gema(q(0, -.048, 0), Y, .016, .012, RU1, 'Jugo', n=8, h2=.012); aro(m, q(0, -.040, 0), Y, .013, .003, O1, 'Metal', n=10, n2=4, arriba=Z)
    m.loft([ovalo(q(0, y, 0), X, Z, r, r, n=14, p=2) for y, r in ((.034, .016), (.036, .040), (.030, .054), (.034, .060), (.041, .056), (.043, .020))], lambda u, k, c, n: mz(O2, O0, .5 + .5*n[1]) if k % 2 else mz(O2, O1, .5 + .5*n[1]), 'Metal', jit=.03)          # el platillo
    m.tubo([q(.056, .036, 0), q(.066, .012, 0), q(.052, -.024, 0), q(.014, -.042, 0)], [.0045, .0055, .0050, .0035], O1, 'Metal', n=5)          # guardamano: el asa del candil
    for a, L in ((.4, .030), (1.5, .018), (2.6, .036), (3.9, .022), (5.2, .030)): p = q(math.sin(a)*.054, .038, math.cos(a)*.054); m.tubo([p, p + V(math.sin(a)*.006, -.006, math.cos(a)*.006), p + V(math.sin(a)*.007, -L, math.cos(a)*.007)], [.0080, .0070, .0045], PA0, n=6, jit=.02); bola(m, p + V(math.sin(a)*.007, -L, math.cos(a)*.007), .0062, PA0, n=6, filas=(-.9, 0, .9))
    n = 13; P = []          # la hoja: cuadrada y retorcida abajo, como fierro forjado, y en punta
    for i, y in enumerate(np.linspace(.042, .470, n)): t = i/(n - 1); r = (.0105 - .0040*t) if i < n - 1 else .0008; a = min(i, 6)*.42; P.append(np.array([q(math.cos(a + g)*r, y, math.sin(a + g)*r) for g in (0, math.pi/2, math.pi, 3*math.pi/2)]))
    m.loft(P, lambda u, k, c, nn: P0 if (k % 2) else mz(P1, P2, .35), 'Metal', jit=.03); m.punta_espada = V(0, .470, 0)
    m.pieza('Vaina', o + V(0, .036, 0), 'Cadera'); w = o + V(0, .036, 0); d = uni(V(-.30, -.64, -.70)); S_, N_ = marco(d, Y); m.vaina_d = d; m.loft([ovalo(w + d*z, S_, N_, a, b, n=8, p=2) for z, a, b in ((.004, .016, .013), (.02, .0175, .0145), (.20, .0150, .0125), (.34, .0115, .0100), (.37, .0060, .0060))], lambda u, k, c, nn: O1 if u < .12 or u > .86 else mz(N2, N0, lim_(.4 + .5*nn[1])), 'Seda', jit=.03)

def copa(m):
    """La copa de plata, con jugo de frutilla hasta arriba y una frutilla en el borde."""
    o = V(-.150, .470, .220); m.pieza('Copa', o, 'Cuerpo'); q = lambda y: o + V(0, y, 0)
    m.loft([ovalo(q(y), X, Z, r, r, n=13, p=2) for y, r in ((-.074, .030), (-.070, .033), (-.064, .024), (-.054, .0085), (-.030, .0070), (-.016, .0105), (-.010, .0080), (.000, .018), (.014, .034), (.038, .042), (.066, .041))], lambda u, k, c, n: mz(P2, P0, lim_(.45 + .5*n[1] + .25*(k % 2))), 'Metal', tapas=(True, False), jit=.03)
    m.loft([ovalo(q(y), X, Z, r, r, n=13, p=2) for y, r in ((.066, .041), (.052, .038), (.020, .030))], P2, 'Metal', tapas=(False, False), jit=.02, hueco=True); aro(m, q(.066), Y, .040, .0032, O1, 'Metal', n=14, n2=4, arriba=Z); [m.gema(o + V(math.sin(a)*.041, .036, math.cos(a)*.041), V(math.sin(a), 0, math.cos(a)), .0070, .004, RU1, 'Jugo', n=6) for a in (TAU*i/5 + .3 for i in range(5))]
    m.pieza('Jugo', q(.052), 'Copa'); m.loft([ovalo(q(y), X, Z, r, r, n=13, p=2) for y, r in ((.040, .034), (.054, .0375), (.055, .002))], lambda u, k, c, n: mz(RU1, RU0, .35*(k % 2)), 'Jugo', jit=.02)
    m.pieza('Frutilla', q(.070), 'Copa'); frutilla(m, o + V(.034, .080, .020), .024, uni(V(.35, -1, .15)))


# ------------------------------------------------------------------------------ Crescendo, la araña violinista
def arana(m):
    o = m.gancho + V(-.010, -.215, .012); m.arana0 = o - m.gancho; m.pieza('Arana', o, 'Cuerpo'); ab = o + V(0, .012, -.036)
    bola(m, ab, (.044, .040, .048), lambda u, k, c, n: mz(T3, T1, lim_(.45 + .55*n[1])), 'Seda', n=12, eje=Y, filas=(-.95, -.74, -.32, .18, .62, .93)); 
    for a in (-.6, 0, .6): p = ab + V(math.sin(a)*.026, .036, -.018 - .006*math.cos(a)); m.gema(p, uni(p - ab), .0085, .003, T0, 'Pelo', n=7)
    bola(m, o + V(0, 0, .008), (.024, .021, .024), lambda u, k, c, n: mz(T4, T2, lim_(.45 + .55*n[1])), 'Seda', n=9, eje=Y)
    # moño
    for s in (1, -1): m.mechon(o + V(0, -.008, .030), uni(V(s, .10, .1)), .024, .011, .006, R2, R1, arriba=Z, perfil=((0, .35), (.7, 1), (1, .8)), mat='Seda')
    m.gema(o + V(0, -.008, .034), Z, .0055, .004, R0, 'Seda', n=6)
    m.pieza('AranaCab', o + V(0, .012, .022), 'Arana'); h = o + V(0, .026, .036); bola(m, h, (.030, .027, .026), lambda u, k, c, n: mz(T3, T1, lim_(.45 + .55*n[1])), 'Seda', n=11, eje=Y)
    for s in (1, -1): e = uni(V(s*.35, .10, 1)); c = h + V(s*.0135, .006, .017); bola(m, c, .0125, BLANCO, n=10, eje=Y); m.gema(c + e*.0112, e, .0065, .0016, NEGRO, 'Pelo', n=8); m.gema(c + e*.0128 + V(-.002, .003, 0), e, .0020, .0006, BLANCO, 'Brillo', n=5); m.gema(h + V(s*.0215, .016, .012), uni(V(s*.7, .4, 1)), .0045, .003, NEGRO, 'Pelo', n=6); m.gema(h + V(s*.0110, .0235, .013), uni(V(s*.2, .8, 1)), .0036, .003, NEGRO, 'Pelo', n=6)
    aro(m, h + V(.0135, .006, .0270), uni(V(.35, .1, 1)), .0155, .0018, O1, 'Metal', n=14, n2=4); m.tubo([h + V(.028, .000, .026), h + V(.034, -.020, .018), h + V(.020, -.034, .010)], [.0011]*3, O1, 'Metal', n=4)          # monóculo
    m.tubo([h + V(-.010, -.0125, .024), h + V(0, -.0155, .0255), h + V(.010, -.0115, .024)], [.0012, .0018, .0012], T4, n=4)
    c = h + V(-.004, .026, -.002); R = giro(-8, 0, 12); q = lambda y: c + R @ V(0, y, 0); m.loft([ovalo(q(y), R @ X, R @ Z, r, r, n=12, p=2) for y, r in ((-.002, .024), (.001, .025), (.003, .015), (.026, .0165), (.028, .014))], lambda u, k, cc, n: R1 if .45 < u < .62 else mz(N2, N0, lim_(.4 + .6*n[1])), 'Seda', jit=.03)          # sombrero de copa
    # patas: dos adelante hacen de brazos, las otras seis cuelgan
    m.pata = {}
    for l, s in (('D', 1), ('I', -1)):
        for i, (az, up) in enumerate(((42, 30), (76, 34), (108, 34), (140, 26))):
            a = math.radians(az); d = V(s*math.sin(a), 0, math.cos(a)); b = o + d*.018 + V(0, -.002, .004); m.pieza(f'Pata{l}{i}', b, 'Arana'); r = b + d*.036 + V(0, .030, 0); f = b + d*.074 + V(0, -.034, 0); m.tubo([b, mz(b, r, .5) + V(0, .006, 0), r], [.0052, .0050, .0048], [T3, T2], 'Seda', n=6); bola(m, r, .0062, T1, 'Seda', n=6, filas=(-.9, 0, .9)); m.tubo([r, mz(r, f, .55), f], [.0044, .0038, .0018], lambda u, k, c, n: T0 if .30 < u < .70 else T3, 'Seda', n=5); m.pata[f'{l}{i}'] = dict(b=b, d=d, f=f - b)
    # violín y arco
    m.pieza('Violin', o + V(-.030, -.010, .046), 'Arana', escala=.002); v = o + V(-.030, -.010, .046); d = uni(V(-.85, .30, .35)); nn = uni(V(-.15, .35, 1) - d*np.dot(V(-.15, .35, 1), d)); S_ = np.cross(nn, d); q = lambda x, y, z: v + d*x + S_*y + nn*z
    SIL = ((-.034, .010), (-.030, .020), (-.018, .0225), (-.008, .0150), (.000, .0140), (.010, .0185), (.022, .0195), (.032, .0150), (.036, .006)); m.loft([np.array([q(x, w, .000), q(x, w*.9, .008), q(x, -w*.9, .008), q(x, -w, .0), q(x, -w*.9, -.007), q(x, w*.9, -.007)]) for x, w in SIL], lambda u, k, c, n: mz(VI1, VI0, lim_(.4 + .6*np.dot(n, nn))), 'Seda', jit=.04)
    m.caja(q(.058, 0, .008), d, S_, nn, (.026, .0036, .0026), N2, b=.3); m.gema(q(.088, 0, .008), d, .006, .008, VI1, 'Seda', n=6); m.caja(q(-.010, 0, .011), d, S_, nn, (.0016, .0090, .0030), PA0, b=.3); [m.tubo([q(-.030, y, .0115), q(.080, y*.6, .0125)], [.0007, .0007], HILO, 'Brillo', n=3) for y in (-.0040, 0, .0040)]
    for y in (.010, -.010): m.tubo([q(-.018, y, .0088), q(-.012, y*.86, .0090), q(-.004, y, .0088)], [.0007, .0014, .0007], N2, n=4)
    m.violin = dict(d=d, n=nn, s=S_); m.pieza('Arco', q(-.002, 0, .016), 'Arana', escala=.002); a = q(-.002, 0, .016); m.tubo([a - S_*.062 + nn*.007, a + nn*.011, a + S_*.062 + nn*.006], [.0018, .0020, .0016], VI2, n=5); m.tubo([a - S_*.060, a + S_*.060], [.0014, .0014], PA0, n=4)
    # el cartel del jurado: palito, tabla y los números
    m.pieza('Cartel', o + V(-.046, .006, .040), 'Arana', escala=.002); k = o + V(-.046, .006, .040); m.tubo([k + V(0, -.020, 0), k + V(0, .080, 0)], [.0042, .0042], VI1, n=6); c = k + V(0, .140, .004); m.cartel_c = c
    m.caja(c, X, Y, Z, (.074, .070, .0050), PA0, b=.5); [m.caja(c + V(x, y, .0052), X, Y, Z, (a_, b_, .0016), R1, b=.3, jit=0) for x, y, a_, b_ in ((0, .064, .070, .0035), (0, -.064, .070, .0035), (.068, 0, .0035, .062), (-.068, 0, .0035, .062))]
    SEG = dict(a=(0, 1, 1), b=(1, .5, 0), c=(1, -.5, 0), d=(0, -1, 1), e=(-1, -.5, 0), f=(-1, .5, 0), g=(0, 0, 1)); DIG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
    m.numeros = []
    for num in ('0', '2', '3', '5', '6', '8', '9', '10'):
        nm = f'Num{num}'; m.pieza(nm, c, 'Cartel', escala=.002); m.numeros.append(nm); w = .021 if len(num) > 1 else .025; h = .036
        for j, dg in enumerate(num):
            x0 = 0.0 if len(num) == 1 else (-.058, .017)[j]
            for g in DIG[dg]: gx, gy, hor = SEG[g]; m.caja(c + V(x0 + gx*w, gy*h, .0078), X, Y, Z, (w + .0055, .0068, .0022) if hor else (.0068, h*.5 + .0055, .0022), N2 if num != '10' else R1, b=.45, jit=0, jit_p=0)
    # los hilos: el suyo (de la oreja a la araña) y el que ataja al Conde
    m.pieza('Gancho', m.gancho, 'Cuerpo'); m.pieza('Hilo', m.gancho, 'Cuerpo'); T_ = o + V(0, .030, -.010); m.tubo([T_, m.gancho], [.0016, .0016], HILO, 'Brillo', n=4, jit=0); g_, t_ = m.gancho.copy(), T_.copy()
    m.blandas['Hilo'] = lambda Q: (['Arana', 'Gancho'], np.array([[1 - f, f] for f in ((float(np.dot(q - t_, g_ - t_)/np.dot(g_ - t_, g_ - t_)) > .5)*1.0 for q in Q)]))
    n0, n1 = V(0, .600, -.110), V(0, 1.6, -.110); m.pieza('AtajaA', n0, 'Cuerpo', escala=.002); m.pieza('AtajaB', n1, 'Cuerpo', escala=.002); m.pieza('Ataja', n0, 'Cuerpo'); m.tubo([n0, n1], [.0042, .0042], HILO, 'Brillo', n=5, jit=0); [bola(m, n0 + V(0, .012*i, 0), .009 - .002*i, HILO, 'Brillo', n=6, filas=(-.9, 0, .9)) for i in range(2)]
    m.blandas['Ataja'] = lambda Q: (['AtajaA', 'AtajaB'], np.array([[1 - f, f] for f in ((q[1] > 1.1)*1.0 for q in Q)]))


ALAS_P = ('Membrana', 'Forro', 'Varilla', 'Ala'); ARANA_P = ('Arana', 'Pata', 'Violin', 'Arco', 'Cartel', 'Num', 'Gancho', 'Hilo', 'Ataja'); SIN = ('Brillo', 'FxSol', 'FxRojo', 'FxRosa', 'FxLila', 'FxAzul', 'Sombra')
def construir(con_clips=True, solo=None, fx=True, procesos=4):
    m = Modelo(NOMBRE, 19); materiales(m); m.angulo = ANGULO
    tronco(m); chorrera(m); cuello_alto(m); patas(m); brazos(m); cabeza(m); ojos(m); peinado(m); coleta(m); orejas(m); alas(m); espada(m); copa(m); arana(m)
    if fx: import murcielago_efectos as F; F.efectos(m)
    luz = dict(sin_mats=SIN, minimo=.46, gama=.80, tinte=(.97, .90, .98)); solo_ = lambda *g: [n for n in m.orden if not n.startswith(g)]; ap = ('Fx', 'Espada', 'Copa', 'Jugo', 'Frutilla', 'Vaina', 'Risa', 'Equis', 'Mareo', 'Lengua') + ALAS_P + ARANA_P
    m.hornear_luz(sin_piezas=[n for n in m.orden if n.startswith(ap)], dist=.24, **luz)
    for g in (('Espada',), ('Copa', 'Frutilla'), ('Arana', 'Pata')): m.hornear_luz(sin_piezas=solo_(*g), dist=.06, suelo=-1e9, **luz)
    if con_clips:
        import murcielago_ataques as A; A.animar(m, solo, procesos)
    else: m.clip('Reposo', .1, lambda t: {'Cuerpo': dict(t=V(0, 3e-5, 0))})
    return m
def guardar(m, ruta): os.makedirs(os.path.dirname(ruta) or '.', exist_ok=True); return m.escribir(ruta, piel=True, sueltas=[n for n in m.orden if n.startswith('Fx')])

if __name__ == '__main__':
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/murcielago/Murcielago_dramatico.glb'); quieto = len(sys.argv) > 2 and sys.argv[2] == '--quieto'
    m = construir(not quieto, None if quieto or len(sys.argv) <= 2 else set(sys.argv[2].split(',')), fx=not quieto); print(guardar(m, ruta), ruta, len(m.orden), 'piezas')
