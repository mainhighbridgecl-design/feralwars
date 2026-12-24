"""Gallo Espartano: el minijefe del campo, dos gatos de alto, modelado desde cero con caras biseladas (prismas.py y placas.py).

Un general del gallinero. Todo lo que lleva es de hoplita y todo tiene su chiste de gallo: la cresta es el penacho del casco, el emblema del escudo
es una pata de gallina que se lee como la lambda de Esparta, el dibujo que le hicieron los pollitos va pegado por dentro del escudo, donde solo lo ve
él, y en la cadera carga a su recluta más nuevo, que todavía es un huevo. El casco corintio gira sobre las orejas: tranquilo lo lleva levantado sobre
la frente y se le ve la cara; en guardia lo baja de golpe y solo quedan los ojos. La golilla se abre como un sol cuando se enoja.

El molde (la postura en que se modela) es con los brazos en cruz y el casco puesto.

  python3 herramientas/gallo_espartano.py [salida.glb] [--quieto] [--solo=Clip,...]

--quieto: solo el modelo. Las animaciones están en gallo_espartano_clips.py. Mira hacia +Z. La lanza va en su derecha (-X, lado I) y el escudo en
su izquierda (+X, lado D), como en la falange.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
import placas
from placas import superficie, linea, franja, region, placa, ribete, bisel
from raton_ladron import bola, escalar, aro, disco, tela, costura, nube, estrella
from pano import Pano, elipsoide, capsula

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
NOMBRE = 'Gallo_Espartano'
ESCALA = 1.285                                                # 2,85 hasta la punta de la cresta -> 3,66 m: dos gatos

B0, B1, B2, B3, B4 = (rgb(c) for c in ('#ffe49c', '#ffc65c', '#e0963a', '#ad6828', '#6b3b1b'))                        # bronce
PT, PT2 = rgb('#8fd8bd'), rgb('#3d8d80')                                                                              # pátina en los surcos
O0, O1, O2, O3 = (rgb(c) for c in ('#fff3a8', '#ffd04a', '#e39b2c', '#945a1c'))                                       # oro
C0, C1, C2, C3, C4 = (rgb(c) for c in ('#ff6f5a', '#e6333c', '#b51c2e', '#7d1024', '#480a19'))                        # carmesí: capa y cresta de tela
K0, K1, K2, K3, K4 = (rgb(c) for c in ('#ffe27a', '#ffbe38', '#f78a1e', '#cf4a1a', '#7c2212'))                        # golilla y caireles
M0, M1, M2, M3, M4 = (rgb(c) for c in ('#ee9a52', '#c4572e', '#8e3320', '#5e1e19', '#34110f'))                        # caoba: hombros y alas
T0, T1, T2, T3, T4, T5 = (rgb(c) for c in ('#a0f7cd', '#35c295', '#14796a', '#0e454d', '#0b2535', '#6450c4'))         # tornasol: cola y muslos
S0, S1, S2, S3 = (rgb(c) for c in ('#ffe9a8', '#f9bd4e', '#d18729', '#7c4415'))                                       # cuero de las patas
R0, R1, R2, R3 = (rgb(c) for c in ('#ff937a', '#f23434', '#bd1728', '#6d0a1c'))                                       # cresta, cara y barbillas
W0, W1, W2, W3 = (rgb(c) for c in ('#fffaf0', '#f2e5c8', '#cbb68e', '#8b7450'))                                       # hueso, lino y cáscara
L0, L1, L2, L3 = (rgb(c) for c in ('#bd7a45', '#80482a', '#552c1b', '#2e1711'))                                       # cuero curtido
U0, U1, U2 = (rgb(c) for c in ('#6a5862', '#30252d', '#130e14'))                                                      # uñas y pupila
A0, A1, A2 = (rgb(c) for c in ('#f1f6fb', '#a9b7c6', '#5a6876'))                                                      # acero de los espolones y la espada
BOCA, LENGUA = rgb('#6a1626'), rgb('#ee6a80')
LUCES = ('Ojo', 'Iris', 'IrisLuz', 'Brillo', 'Fuego', 'Chispa', 'Sol', 'Tajo', 'Alerta', 'Polvo', 'Halo')


def materiales(m):
    m.material('Pelo', (0.56, 0.56, 0.56), rug=0.85)                       # pluma, tela, cuero: todo lo mate
    m.material('Metal', (0.62, 0.62, 0.62), met=0.42, rug=0.28)            # bronce, oro y acero
    m.material('Piel', (0.56, 0.56, 0.56), rug=0.50)                       # cresta, cara, pico, patas: algo de lustre
    m.material('Ojo', (0.30, 0.30, 0.30), emis=(0.62, 0.60, 0.56), fuerza=1.0, rug=0.4)
    m.material('Iris', (0.10, 0.05, 0.01), emis=(1.0, 0.17, 0.01), fuerza=1.0, rug=0.4)
    m.material('IrisLuz', (0.10, 0.08, 0.02), emis=(1.0, 0.50, 0.035), fuerza=1.10, rug=0.4)
    m.material('Brillo', (0.10, 0.10, 0.10), emis=(1.0, 1.0, 1.0), fuerza=1.2, rug=0.4)
    m.material('Fuego', (0.12, 0.05, 0.01), emis=(1.0, 0.075, 0.006), fuerza=1.30, rug=0.6)
    m.material('Chispa', (0.10, 0.07, 0.01), emis=(1.0, 0.34, 0.025), fuerza=1.30, rug=0.6)
    m.material('Sol', (0.12, 0.09, 0.02), emis=(1.0, 0.76, 0.22), fuerza=1.35, rug=0.6)
    m.material('Tajo', (0.10, 0.05, 0.02), emis=(1.0, 0.22, 0.03), fuerza=1.2, rug=0.6)
    m.material('Alerta', (0.10, 0.02, 0.01), emis=(1.0, 0.035, 0.03), fuerza=1.05, rug=0.6)
    m.material('Polvo', (0.42, 0.42, 0.42), emis=(0.24, 0.19, 0.12), fuerza=1.0, rug=0.9)
    m.material('Halo', (0.10, 0.06, 0.01), emis=(1.0, 0.42, 0.05), fuerza=1.0, rug=1.0, alfa=.24)           # resplandor que deja ver a través


# ------------------------------------------------------------------------------ ayudas
def polar(g): g = math.radians(g); return V(math.sin(g), 0, math.cos(g))                                             # 0 = adelante, 90 = +x
def tabla(T, p=2.25):
    """De una tabla de secciones (y, z, lado, adelante, atrás) a una función punto(grados, y, afuera)."""
    ys = np.linspace(T[0][0], T[-1][0], 400); G = np.array([curva([(q[0], q[1:]) for q in T], y) for y in ys])
    def punto(g, y, k=0.0):
        z, a, f, b = (np.interp(y, ys, G[:, i]) for i in range(4)); s, c = math.sin(math.radians(g)), math.cos(math.radians(g)); r = ((abs(s)/a)**p + (abs(c)/(f if c >= 0 else b))**p)**(-1/p) + k
        return V(s*r, y, z + c*r)
    punto.eje = lambda y: V(0, y, np.interp(y, ys, G[:, 0])); return punto
def anillos(T, m, col, mat='Pelo', n=20, k=1.0, p=2.25, **kw): m.loft([ovalo((0, q[0], q[1]), X, Z, q[2]*k, q[3]*k, q[4]*k, n=n, p=p, fase=.5) for q in T], col, mat, **kw)
def alrededor(a, b, lado, radio):
    """Superficie en torno a un hueso a -> b: f(grados, t), con 0 grados hacia `lado`; radio(grados, t)."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); S = uni(np.asarray(lado, float) - d*np.dot(lado, d)); N = np.cross(d, S)
    return superficie(lambda g, t: a + (b - a)*t + (S*math.cos(math.radians(g)) + N*math.sin(math.radians(g)))*radio(g, t), lambda g, t: a + (b - a)*t)
def gau(x, c, s): return math.exp(-((x - c)/s)**2)
def gau4(x, c, s): return math.exp(-((x - c)/s)**4)

def tejas(m, f, filas, L, w, g, cols, u0, u1, n, abre=.16, punta=None, baja=-1, az=None, dobla=.06, alterna=.5, perfil=((0, .55), (.42, 1), (.78, .78), (1, 0)), sin=None, quilla=.25):
    """Filas de plumas cortas que se tapan como tejas sobre la superficie f. cols(j, i) -> (color de la base, color de afuera)."""
    az = az or random.Random(3)
    for j, v in enumerate(filas):
        N = n[j] if isinstance(n, (list, tuple)) else n; L_ = L[j] if isinstance(L, (list, tuple)) else L; cerrado = abs(u1 - u0) >= 359.9
        for i in range(N):
            u = u0 + (u1 - u0)*(i + (alterna if j % 2 else 0) + (0 if cerrado else .25))/(N if cerrado else N + .0)
            if sin and sin(u, v): continue
            p, nn = f(u, v); q, _ = f(u, v + baja*.02); dn = uni(q - p); a, b = cols(j, i)
            m.mechon(p - nn*.012 - dn*.03, uni(dn + nn*abre), L_*(1 + .09*az.uniform(-1, 1)), w, g, a, b, arriba=nn, dobla=nn*dobla, quilla=quilla, perfil=perfil, punta=None if punta is None else ('Pelo', punta(j, i)), jit_p=.10)

def pluma(m, p, d, n, L, w, col, curva_=0.0, grosor=.012, valle=.0, us=(0, .10, .26, .46, .66, .82, .93, 1.0), forma=((0, .28), (.10, .62), (.30, .96), (.55, 1.0), (.78, .86), (.92, .52), (1, .03)), raquis=None, tajos=(), sesgo=1.0, sec=None, tr=None, tapas=(True, False)):
    """Una pluma larga: hoja de dos paños con el raquis al medio y, si se le piden, tajos en el borde como los de una pluma usada.
    col(u, x, lado) -> color, x = -1 a 1 a lo ancho, lado = +1 la cara de afuera (hacia n). curva_: cuánto se comba hacia n (negativo = al otro lado)."""
    d, n = uni(d), uni(np.asarray(n, float)); n = uni(n - d*np.dot(n, d)); s = np.cross(n, d); fo = lambda u: float(np.interp(u, [q[0] for q in forma], [q[1] for q in forma]))
    ce = tr or (lambda u: p + d*L*u + n*curva_*L*u*u); us = list(us)
    def corte(u, ta=0.0):
        g = max(.03, fo(u))*(1 - ta); c = ce(u); return [c - s*w*g, c - s*w*g*.45 + n*(grosor*.8 - valle*.5)*min(1, g*2), c + n*grosor*1.3*min(1, g*2), c + s*w*g*.45*sesgo + n*(grosor*.8 - valle*.5)*min(1, g*2), c + s*w*g*sesgo, c - n*(grosor*.7 + valle)*min(1, g*2)]
    S = []
    for u in us:
        S.append((u, corte(u)))
        for ut, hondo in tajos:
            if abs(ut - u) < 1e-6: S[-1] = (u, corte(u, hondo))
    xs = [-.72, -.22, .22, .72, .5, -.5]
    m.loft([np.array(q) for _, q in S], lambda t, k, c, nn: col(float(np.interp(t*(len(S) - 1), range(len(S)), [u for u, _ in S])), xs[k] if k >= 0 else 0, 1 if k in (0, 1, 2, 3) else -1), 'Pelo', tapas, jit=.05, jit_p=.05)
    if raquis is not None: m.tubo([ce(u) + n*grosor*1.25*min(1, max(.03, fo(u))*2) for u in us if u < .95], [mz(.011, .003, u)*(w/.07)**.5 for u in us if u < .95], raquis, 'Pelo', n=4, jit=.02)


# ------------------------------------------------------------------------------ cuerpo: pecho de gallo y cintura de atleta
#         y      z     lado  adelante atrás
TRONCO = [(.900, -.012, .205, .200, .205), (.960, -.004, .224, .226, .220), (1.04, .008, .246, .264, .230), (1.14, .018, .290, .326, .250), (1.25, .026, .350, .398, .278), (1.36, .030, .404, .452, .300), (1.46, .028, .416, .440, .306), (1.54, .020, .360, .362, .276), (1.61, .010, .285, .268, .236), (1.68, .004, .205, .190, .190), (1.74, .002, .175, .165, .165)]
CADERA = [(.740, -.020, .120, .120, .130), (.780, -.018, .190, .180, .195), (.850, -.016, .232, .222, .238), (.920, -.014, .234, .226, .236), (.985, -.008, .226, .224, .222)]
P_T, P_C = tabla(TRONCO), tabla(CADERA)
en_pecho = superficie(lambda g, y: P_T(g, y), lambda g, y: P_T.eje(y))

def musculo(g, y):
    """La forma grande de la coraza: el pecho sale, la cintura entra. Los músculos van encima, tallados."""
    g = (g + 180) % 360 - 180; a = abs(g)
    if a < 95: return .030*gau(a, 24, 24)*gau(y, 1.43, .085) - .006*gau(a, 0, 6) + .008*gau(a, 0, 26)*gau(y, 1.16, .10)
    b = 180 - a; return .026*gau(b, 32, 22)*gau(y, 1.45, .090) - .010*gau(b, 0, 7)
f_cor = superficie(lambda g, y: P_T(g, y, .020 + musculo(g, y)), lambda g, y: P_T.eje(y)); f_lisa = superficie(lambda g, y: P_T(g, y, .020), lambda g, y: P_T.eje(y)); EC = (.0068, 1.0)

def bronce(base=.5, patina=0.0, canto=.016):
    """Bronce pulido: claro donde mira arriba y adelante, más claro todavía en los cantos gastados, verdoso donde se junta el agua."""
    def c(u, v, p, n, d):
        t = min(1, max(0, base + .34*n[1] + .14*n[2])); k = mz(B4, B3, t/.25) if t < .25 else mz(B3, B2, (t - .25)/.25) if t < .5 else mz(B2, B1, (t - .5)/.3) if t < .8 else mz(B1, B0, (t - .8)/.2*.7)
        if canto: k = mz(B0, k, .35 + .65*suave(d/canto))
        return mz(k, PT2, patina*max(0, -n[1])*1.6)
    return c

def cuerpo(m):
    m.pieza(NOMBRE, (0, 0, 0)); m.pieza('Cadera', (0, .93, -.02), NOMBRE); anillos(CADERA, m, lambda u, k, c, n: mz(M3, M4, .5), jit=.04)
    m.pieza('Torso', (0, 1.06, -.01), 'Cadera'); m.pieza('Pecho', (0, 1.32, .03), 'Torso'); m.loft([ovalo((0, q[0], q[1]), X, Z, q[2]*.985, q[3]*.985, q[4]*.985, n=20, p=2.25, fase=.5) for q in TRONCO[:-1]], lambda u, k, c, n: mz(M2, M3, .3 + .4*(n[2] < 0)), jit=.04)
    # plumas de los costados y del lomo: asoman por las sisas de la coraza
    tejas(m, en_pecho, (1.52, 1.46, 1.40, 1.34, 1.28), .135, .050, .020, lambda j, i: (mz(M1, M2, .4*(i % 2)), mz(M2, M3, .5)), 58, 122, 5, punta=lambda j, i: T3 if (i + j) % 2 else M4)
    tejas(m, en_pecho, (1.52, 1.46, 1.40, 1.34, 1.28), .135, .050, .020, lambda j, i: (mz(M1, M2, .4*(i % 2)), mz(M2, M3, .5)), 238, 302, 5, punta=lambda j, i: T3 if (i + j) % 2 else M4)
    tejas(m, en_pecho, (1.660, 1.625, 1.590, 1.555, 1.520, 1.485), .100, .036, .016, lambda j, i: ((K2, K3)[(i + j) % 2], (K3, M1)[(i + j) % 2]), -50, 50, 9, punta=lambda j, i: K1 if i % 2 else K2)          # la pechuga, en el escote
    coraza(m); tahali(m); cinto(m); faldar(m)

ESCOTE = [(0, 1.492), (13, 1.506), (24, 1.556), (31, 1.622)]; HOMBRERA = [(47, 1.612), (52, 1.545)]; SISA = [(61, 1.430), (72, 1.352), (86, 1.312)]; BAJO = [(86, 1.020), (62, .996), (36, .962), (0, .930)]
def mitades(L): return [(-g, y) for g, y in L[::-1] if g != 0] + list(L)
def coraza(m):
    m.en('Pecho'); der = linea([(0, 1.492), (13, 1.506), (24, 1.556), (31, 1.622, 1), (47, 1.612, 1), (52, 1.540), (60, 1.432), (72, 1.352), (86, 1.312, 1), (86, 1.020, 1), (62, .996), (36, .962), (0, .930)], n=5); borde = np.concatenate([der, (der*V(-1, 1, 0)[:2])[::-1][1:-1]])
    K = bronce(.50, .10); placa(m, f_cor, borde, du=6.0, dv=.045, grosor=.022, col=K, esc=EC, cara_interior=False, jit=.014, canto=B1)
    esp = linea([(94, 1.312, 1), (106, 1.352), (118, 1.432), (128, 1.545), (134, 1.622, 1), (150, 1.640, 1), (158, 1.585), (180, 1.560), (202, 1.585), (210, 1.640, 1), (226, 1.622, 1), (232, 1.545), (242, 1.432), (254, 1.352), (266, 1.312, 1), (266, 1.020, 1), (230, 1.000), (180, .992), (130, 1.000), (94, 1.020, 1)], cerrada=True, n=4)
    placa(m, f_cor, esp, du=6.0, dv=.045, grosor=.022, col=bronce(.40, .10), esc=EC, cara_interior=False, jit=.014, canto=B1)
    # músculos tallados: cada uno sube en dos biseles, así la luz le dibuja el contorno
    def mus(L, h=.022, w=.020, base=.56, n=4, **k):
        Q = linea(L, cerrada=True, n=n); bisel(m, f_cor, Q, [(0, -.004), (w*.45, h*.62), (w, h*.92), (w*2.1, h*1.12)], 7.0, .06, bronce(base, .30, 0), esc=EC, jit=.010, **k)
    for sg in (1, -1):
        e = lambda L: [(sg*q[0], *q[1:]) for q in L]
        mus(e([(2.6, 1.470), (12, 1.488), (26, 1.512), (41, 1.508), (52, 1.462), (50, 1.412), (39, 1.364), (23, 1.334), (9, 1.342), (2.6, 1.368)]), .032, .034)                       # pectoral
        dy = .011*sg                                                                                                   # abdominales: cuatro pares, corridos, para que las juntas no dibujen una cruz
        for y0, y1, w0, w1 in ((1.322, 1.272, 18.5, 20), (1.262, 1.214, 20, 19.5), (1.204, 1.154, 19, 17.5), (1.144, 1.050, 17, 9)): mus(e([(1.3, y0 + dy, 1), (w0 - 3, y0 - .002 + dy), (w0 + .5, (y0*.6 + y1*.4) + dy), (w1 - 2.5, y1 + .003 + dy), (1.3, y1 + dy, 1)]), .019, .013, .58)
        for j, L in enumerate(([(24, 1.318), (40, 1.342), (55, 1.322), (52, 1.296), (38, 1.296), (25, 1.284)], [(24, 1.262), (40, 1.276), (56, 1.262), (54, 1.236), (38, 1.238), (24.5, 1.226)], [(23.5, 1.204), (39, 1.216), (56, 1.206), (54, 1.180), (38, 1.180), (23, 1.168)])): mus(e(L), .015, .013, .54)   # costillas
        mus(e([(21, 1.142), (38, 1.150), (58, 1.146), (62, 1.090), (46, 1.052), (30, 1.052), (18, 1.082)]), .018, .018, .54)                                                       # oblicuo
        s2 = lambda L: [(180 - sg*q[0], *q[1:]) for q in L]
        mus(s2([(5, 1.505), (22, 1.520), (40, 1.505), (48, 1.440), (40, 1.372), (22, 1.350), (7, 1.400)]), .026, .028, .48); mus(s2([(4, 1.360), (20, 1.330), (44, 1.350), (56, 1.250), (40, 1.150), (18, 1.090), (4, 1.080)]), .018, .026, .44)      # espalda
    # borde enrollado y un hilo de oro que lo sigue por dentro
    ribete(m, f_cor, borde, .0135, lambda u, k, c, n: B0 if n[1] > .4 else B1, cerrada=True, alza=.004, esc=EC, paso=.05); ribete(m, f_cor, esp, .0135, B1, cerrada=True, alza=.004, esc=EC, paso=.06)
    R = region(borde); q = R.buffer(0)
    from shapely.affinity import scale as sc
    dentro = sc(sc(q, EC[0], 1, origin=(0, 0)).buffer(-.034), 1/EC[0], 1, origin=(0, 0)); ribete(m, f_cor, [p for p in dentro.exterior.coords[:-1]], .0046, O1, cerrada=True, alza=.0045, n=4, esc=EC, paso=.045)
    # greca de rayos bajo el escote: triángulos de oro como los rayos del sol
    for i in range(-5, 6):
        g = i*8.2; y0 = float(np.interp(abs(g), [q[0] for q in der[:16]], [q[1] for q in der[:16]])) - .052; h = .070 if i % 2 == 0 else .046; placa(m, f_cor, [(g - 2.7, y0), (g + 2.7, y0), (g*1.05, y0 - h)], du=9, dv=.2, grosor=.006, alza=.0075, col=O1 if i % 2 == 0 else O2, esc=EC, cara_interior=False)
    # medallón del pecho: un sol con un rubí
    p, n = f_cor(0, 1.424); u = uni(Y - n*n[1]); s = np.cross(u, n); c = p + n*.020
    for i in range(16): a = 2*math.pi*i/16; d = s*math.sin(a) + u*math.cos(a); L = .040 if i % 2 == 0 else .024; m.mechon(c + d*.040, d, L, .0115, .008, O1, O0 if i % 2 == 0 else O2, arriba=n, mat='Metal', quilla=.6, perfil=((0, 1), (1, 0)))
    disco(m, c, n, .047, .012, O1, n=18, col_canto=O0); aro(m, c + n*.012, n, .036, .0048, B3, n=18, n2=5); m.gema(c + n*.010, n, .024, .017, R1, 'Piel', n=8); m.gema(c + n*.0245 + u*.007 - s*.006, n, .0045, .003, W0, 'Brillo', n=5)
    # hebillas de los costados: dos correas de cuero que cierran las mitades
    for sg in (1, -1):
        for y in (1.235, 1.100):
            placa(m, f_lisa, [(sg*74, y - .020), (sg*108, y - .020), (sg*108, y + .020), (sg*74, y + .020)], du=8, dv=.1, grosor=.014, alza=.022, col=lambda u, v, p, n, d: L1 if d > .006 else L0, mat='Pelo', esc=EC)
            p, n = f_lisa(sg*79, y); s = np.cross(Y, n); q = p + n*.030; a_ = [q + s*.021 + Y*.027, q - s*.021 + Y*.027, q - s*.021 - Y*.027, q + s*.021 - Y*.027, q + s*.021 + Y*.027]; m.tubo(a_, [.0062]*5, O1, 'Metal', n=5); m.tubo([q + s*.020, q - s*.024 + n*.006], [.005, .004], O0, 'Metal', n=4)
            for g in (90, 98, 104): p, n = f_lisa(sg*g, y); m.gema(p + n*.024, n, .0062, .005, O2, 'Metal', n=6)
    # tirantes: las lengüetas que vienen de la espalda y se atan al pecho con un lazo rojo
    for sg in (1, -1):
        c1 = [P_T(sg*140, 1.625, .038), P_T(sg*112, 1.655, .066), V(sg*.262, 1.690, .005), P_T(sg*46, 1.655, .062), P_T(sg*39, 1.598, .046), P_T(sg*33, 1.520, .056)]; N_ = [uni(p - P_T.eje(p[1] - .16)) for p in c1]; secs = []; L_ = linea([(i, 0) for i in range(6)], n=5)[:, 0]
        for t in L_:
            i = min(4, int(t)); f = t - i; q = curva(list(enumerate(c1)), t); nn = uni(mz(N_[i], N_[i + 1], f)); d = uni(curva(list(enumerate(c1)), min(5, t + .08)) - curva(list(enumerate(c1)), max(0, t - .08))); s = uni(np.cross(nn, d)); w = float(np.interp(t, (0, 2, 4, 5), (.074, .060, .056, .050)))
            secs.append(np.array([q + s*w + nn*.006, q + s*w*.62 + nn*.016, q - s*w*.62 + nn*.016, q - s*w + nn*.006, q - s*w*.9 - nn*.008, q + s*w*.9 - nn*.008]))
        m.loft(secs, lambda u, k, c, n: B1 if k == 1 else B0 if k in (0, 2) else B3, 'Metal', jit=.03); q = secs[-1].mean(0); nn = N_[5]; aro(m, q + nn*.014, nn, .017, .0050, O1, n=12, n2=5)
        for k in range(3): t = 1.2 + k*1.05; i = int(t); o = curva(list(enumerate(c1)), t); nn = uni(mz(N_[i], N_[i + 1], t - i)); disco(m, o + nn*.018, nn, .017, .005, O1, n=10, col_canto=B2); m.gema(o + nn*.022, nn, .009, .005, R2, 'Piel', n=6)
        p, n = f_cor(sg*31, 1.462); aro(m, p + n*.010, n, .014, .0046, O1, n=12, n2=5); o = q + N_[5]*.016; m.tubo([o, mz(o, p + n*.016, .5) + n*.010, p + n*.014], [.0075]*3, C1, n=5)
        for e, l in ((1, .070), (-1, .058)): m.tubo([p + n*.014, p + n*.020 + X*e*.016 - Y*.022, p + n*.014 + X*e*.022 - Y*l], [.0070, .0062, .0052], C1 if e > 0 else C2, n=5); m.gema(p + n*.014 + X*e*.022 - Y*(l + .008), Y, .0080, .009, O1, 'Metal', n=6)

def encima(m, piezas, P, eje, alto=.010, radio=1.0):
    """Superficie que se apoya sobre lo que ya está modelado: tira rayos hacia el eje y toma lo más alto de alrededor. P(g, y, k) como la de tabla()."""
    gs = np.arange(-180, 181, 5.0); ys = np.arange(.96, 1.68, .02); O, D = [], []
    for y in ys:
        for g in gs: d = polar(g); e = eje(y); O.append(e + d*radio); D.append(-d)
    H = np.array([0 if q is None else np.linalg.norm((q[0] - eje(q[0][1]))[[0, 2]]) for q in m.pegar(piezas, O, D)]).reshape(len(ys), len(gs)); B = np.array([[np.linalg.norm((P(g, y) - eje(y))[[0, 2]]) for g in gs] for y in ys]); K = np.clip(H - B, 0, .16)
    from scipy.ndimage import maximum_filter, gaussian_filter
    K = gaussian_filter(maximum_filter(K, 3), .9)
    def k(g, y): g = (g + 180) % 360 - 180; i = min(len(ys) - 1.001, max(0, (y - ys[0])/.02)); j = min(len(gs) - 1.001, max(0, (g + 180)/5)); a, b = int(i), int(j); u, v = i - a, j - b; return (K[a, b]*(1 - v) + K[a, b + 1]*v)*(1 - u) + (K[a + 1, b]*(1 - v) + K[a + 1, b + 1]*v)*u
    return superficie(lambda g, y: P(g, y, k(g, y) + alto), lambda g, y: eje(y), .5, .01)
def tahali(m):
    """La correa de la espada: del hombro derecho a la cadera izquierda, con tachas de oro."""
    m.en('Pecho'); f = encima(m, ['Pecho'], P_T, P_T.eje, .012)
    for L_ in (linea([(-33, 1.575), (-20, 1.475), (0, 1.350), (26, 1.225), (54, 1.110), (80, 1.022)], n=5), linea([(214, 1.590), (200, 1.480), (180, 1.340), (150, 1.200), (120, 1.090), (96, 1.022)], n=4)):
        placa(m, f, franja(L_, .052, esc=EC), du=5, dv=.03, grosor=.013, col=lambda u, v, p, n, d: L1 if d > .009 else L2, mat='Pelo', esc=EC, canto=L2, jit=.05)
        for e in (-.0185, .0185):
            d = np.diff(L_*EC, axis=0); nn = np.array([(-b, a) for a, b in d]); nn = nn/np.linalg.norm(nn, axis=1)[:, None]; q = (L_[:-1]*EC + nn*e)/EC; costura(m, [(f(*a)[0] + f(*a)[1]*.001, f(*a)[1], f(*b)[0] - f(*a)[0]) for a, b in zip(q[:-1], q[1:])], .0085, .0035, W2)
        for i in range(2, len(L_) - 1, 4): p, n = f(*L_[i]); m.gema(p + n*.003, n, .0105, .009, O1, 'Metal', n=8)

def cinto(m):
    """Cinturón ancho de cuero con ribetes de bronce y la hebilla redonda: un huevo entre laureles."""
    m.en('Cadera'); q = lambda y, k: ovalo((0, y, -.008), X, Z, .237*k, .240*k, .234*k, n=28, p=2.25, fase=.5)
    m.loft([q(.902, 1.03), q(.910, 1.075), q(.968, 1.080), q(.976, 1.03)], lambda u, k, c, n: L1 if k % 2 else mz(L1, L2, .5), jit=.05)
    for y in (.904, .974): m.loft([q(y - .010, 1.05), q(y - .006, 1.105), q(y + .006, 1.105), q(y + .010, 1.05)], lambda u, k, c, n: B1 if k % 2 else B2, 'Metal', jit=.03)
    for i in range(18):
        g = 360*(i + .5)/18
        if min(g, 360 - g) < 20: continue
        d = polar(g); o = V(d[0]*.257, .939, -.008 + d[2]*.258); disco(m, o, d, .0175, .007, O1, n=10, col_canto=B2)
    c = V(0, .938, .250); disco(m, c, Z, .086, .017, B2, n=22, col_canto=B0); aro(m, c + Z*.015, Z, .073, .0075, O1, n=24, n2=6); disco(m, c + Z*.014, Z, .064, .006, C3, 'Pelo', n=20)
    for sg in (1, -1):
        for i in range(6): a = math.radians(28 + 24*i); o = c + V(sg*math.sin(a), -math.cos(a), 0)*.048 + Z*.022; t = V(sg*math.cos(a), math.sin(a), 0); m.mechon(o, uni(t*1.0 + V(sg*math.sin(a), -math.cos(a), 0)*.55), .027, .0072, .006, O1, O0, arriba=Z, mat='Metal', quilla=.4)
    m.loft([ovalo(c + Z*.020 + V(0, y, 0), X, Z, r, r*.55, 0.002, n=12, p=2.05) for y, r in ((-.034, .004), (-.030, .013), (-.016, .0225), (.002, .0245), (.018, .0190), (.030, .0100), (.036, .003))], lambda u, k, c_, n: mz(W1, W0, .5 + .5*n[1]), 'Piel', jit=.02)

N_FALDA = 14; FALDA = {}
def faldar(m):
    """Faldar de tiras de cuero: una fila larga, otra corta encima y, debajo, el plisado rojo de la túnica. Cada tira es una pieza que se mece."""
    az = random.Random(9)
    for i in range(N_FALDA):
        g = 360*i/N_FALDA; d = polar(g); s = uni(np.cross(Y, d)); r = 1/math.sqrt((d[0]/.262)**2 + (d[2]/(.252 if d[2] > 0 else .246))**2); p = V(d[0]*r, .912, -.008 + d[2]*r); m.pieza(f'Falda{i}', p, 'Cadera'); FALDA[i] = (g, d, s); caida = uni(-Y + d*.20)
        def tira(g0, w, L, h, col, punta, dy=0.0, r_=0.0):
            dd = polar(g + g0); ss = uni(np.cross(Y, dd)); k = 1/math.sqrt((dd[0]/.262)**2 + (dd[2]/(.252 if dd[2] > 0 else .246))**2); o = V(dd[0]*k, .912 + dy, -.008 + dd[2]*k) + dd*r_; ca = uni(-Y + dd*.20); nn = np.cross(ss, ca)*-1; nn = nn if np.dot(nn, dd) > 0 else -nn
            f = superficie(lambda u, v: o + ss*u*(1 + .22*v/L) + ca*v + nn*(.010*(1 - (u/w)**2) + .035*(v/L)**2), None); f2 = lambda u, v: (f(u, v)[0], f(u, v)[1] if np.dot(f(u, v)[1], nn) > 0 else -f(u, v)[1]); return f2, o, ss, ca, nn
        f, *_ = tira(0, .060, .400, 0, C2, C1, 0, -.016); W = .066
        placa(m, f, [(-W, 0), (W, 0), (W*1.04, .388), (0, .402), (-W*1.04, .388)], du=.033, dv=.10, grosor=.010, col=lambda u, v, p, n, d_: mz(C1, C2, .25 + .5*(abs(u) < .017)) if v < .36 else C3, mat='Pelo', dentro=C4, jit=.06)
        f, *_ = tira(0, .052, .345, 0, L1, B1, 0, .002); W = .050; larg = .318 + .012*az.uniform(-1, 1); bo = [(-W, 0), (W, 0), (W, larg - .045), (0, larg), (-W, larg - .045)]
        placa(m, f, bo, du=.025, dv=.075, grosor=.014, col=lambda u, v, p, n, d_: L0 if d_ < .007 else mz(L1, L2, .35*(v < .1) + .2), mat='Pelo', dentro=L3, canto=L2, jit=.05)
        placa(m, f, [(-W*1.02, larg - .090), (W*1.02, larg - .090), (W*1.02, larg - .043), (0, larg + .006), (-W*1.02, larg - .043)], du=.05, dv=.1, grosor=.010, alza=.008, col=lambda u, v, p, n, d_: B1 if d_ > .008 else B0, canto=B2)          # puntera de bronce
        p_, n_ = f(0, larg - .056); m.gema(p_ + n_*.012, n_, .013, .009, O1, 'Metal', n=8); p_, n_ = f(0, larg - .135); disco(m, p_ + n_*.004, n_, .0155, .006, B1, n=10, col_canto=B0); costura(m, [(f(e*W*.74, v)[0], f(e*W*.74, v)[1], Y) for e in (1, -1) for v in np.arange(.125, larg - .10, .027)], .0080, .0034, W2)
        f, *_ = tira(180/N_FALDA, .055, .16, 0, L1, B1, .012, .018); W = .055; bo = [(-W, 0), (W, 0), (W, .110), (0, .150), (-W, .110)]
        placa(m, f, bo, du=.0275, dv=.055, grosor=.012, col=lambda u, v, p, n, d_: C1 if d_ < .008 else mz(C2, C3, .4), mat='Pelo', dentro=L3, canto=C3, jit=.05); p_, n_ = f(0, .092); estrella(m, p_ + n_*.006, .021, .007, O1, 'Metal', 4, .46, eje=n_)


# ------------------------------------------------------------------------------ cabeza: cara roja, pico de gancho y ojos de fuego
CRANEO = [(1.800, .028, .115, .118, .128), (1.860, .034, .160, .172, .168), (1.935, .038, .190, .210, .204), (2.020, .036, .204, .222, .222), (2.105, .028, .194, .204, .218), (2.175, .018, .160, .160, .184), (2.225, .008, .100, .098, .124), (2.245, .004, .040, .040, .055)]
P_H = tabla(CRANEO); en_craneo = superficie(lambda g, y: P_H(g, y), lambda g, y: P_H.eje(y)); CARA, EJE_OJO = {}, {}
def cabeza(m):
    m.pieza('Cuello', (0, 1.62, .004), 'Pecho'); m.loft([ovalo((0, y, z), X, Z, a, b, c, n=14, p=2.2, fase=.5) for y, z, a, b, c in ((1.600, .004, .200, .188, .196), (1.700, .008, .168, .158, .168), (1.800, .018, .148, .146, .152), (1.880, .026, .140, .140, .148))], lambda u, k, c, n: mz(M2, M3, .5), jit=.04)
    m.pieza('Cabeza', (0, 1.86, .030), 'Cuello'); piel_ = lambda u, k, c, n: mz(R1, R2, min(1, max(0, .42 - .30*n[1] - .25*n[2] + .5*max(0, 1.95 - c[1])))) if c[2] > .02 - .10*(c[1] < 1.95) else mz(K2, K3, .5)
    m.loft([ovalo((0, q[0], q[1]), X, Z, q[2], q[3], q[4], n=18, p=2.25, fase=.5) for q in CRANEO], piel_, 'Piel', jit=.045)
    az = random.Random(4)
    for i in range(46):                                                                                                # verruguitas de la piel de la cara
        g, y = az.uniform(-88, 88), az.uniform(1.88, 2.16)
        if abs(g) < 40 and y > 1.95: continue
        p, n = en_craneo(g, y); m.gema(p, n, az.uniform(.0075, .0125), .006, mz(R0, R1, az.random()), 'Piel', n=6)
    tejas(m, en_craneo, (2.205, 2.150, 2.090, 2.030, 1.970, 1.910, 1.850), .105, .034, .014, lambda j, i: (mz(K1, K2, .35 + .3*(i % 2)), mz(K2, K3, .4)), 78, 282, 11, punta=lambda j, i: K3 if i % 2 else K2, dobla=.10)   # plumitas de la nuca
    for sg in (1, -1):
        for L_, r in (([(30, 1.985), (42, 1.962), (56, 1.958), (70, 1.972)], .0065), ([(34, 1.952), (47, 1.930), (62, 1.928)], .0055), ([(64, 2.075), (72, 2.055), (76, 2.030)], .0055), ([(28, 1.925), (40, 1.905), (54, 1.900)], .0050)): ribete(m, en_craneo, linea([(sg*a, y) for a, y in L_], n=4), r, mz(R1, R0, .35), 'Piel', alza=.001, r2=r*.35, n=5, esc=(.0035, 1), paso=.02); ribete(m, en_craneo, linea([(sg*a, y - .010) for a, y in L_], n=4), r*.55, R3, 'Piel', alza=-.001, r2=r*.2, n=4, esc=(.0035, 1), paso=.02)
    ci_ = linea([(-20, 2.165), (-29, 2.120), (-37, 2.050), (-41, 1.985), (-42, 1.930)], n=5); ribete(m, en_craneo, ci_, .0085, mz(R0, W0, .55), 'Piel', alza=.002, aplana=.6, r2=.003, n=5, esc=(.0035, 1), paso=.02)
    for l, sg in (('D', 1), ('I', -1)):                                                                                # orejillas de nácar
        p, n = en_craneo(sg*84, 1.955); u = uni(-Y + n*.12); s = np.cross(n, u); m.loft([ovalo(p + u*t + n*.006, s, n, a, b, .012, n=9, p=2.1) for t, a, b in ((-.042, .008, .006), (-.030, .026, .016), (.004, .038, .024), (.040, .034, .024), (.066, .018, .016), (.076, .004, .004))], lambda uu, k, c, nn: mz(W1, W0, .5 + .5*nn[1]), 'Piel', jit=.03)
        ojo(m, l, sg)
    pico(m); barbillas(m); cresta(m)

def ojo(m, l, sg):
    """Ojo de brasa: esfera de marfil dorado, iris encendido y pupila aparte, párpado de visera y ceja de plumas."""
    c0, n = V(sg*.112, 2.050, .196), uni(V(sg*.50, .02, 1)); u = uni(Y - n*n[1]); s = np.cross(u, n); R = .082; c = c0 - n*(R - .034); EJE_OJO[l] = (c, n, s, u, R); az = random.Random(12)
    def tapa(ang, r, col, mat, off=(0, 0), n_=16, anillos=(1, .66, .30), jit=.01, tapas=(False, True)):
        q = lambda f: np.array([c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r for x, y in ((math.radians(math.cos(a)*ang*f + off[0]), math.radians(math.sin(a)*ang*f + off[1])) for a in (2*math.pi*(k + .5)/n_ for k in range(n_)))]); m.loft([q(f) for f in anillos], col, mat, tapas, jit, .0)
    m.en('Cabeza'); o = c + n*(R*.42); m.loft([np.array([o + (s*math.cos(a)*1.16 + u*math.sin(a))*R*f + n*h for a in (2*math.pi*(k + .5)/16 for k in range(16))]) for f, h in ((1.34, -.034), (1.30, .002), (1.12, .020), (.90, .012), (.84, -.012))], lambda uu, k, cc, nn: mz(R1, R2, .3 + .5*uu) if uu < .7 else R3, 'Piel', (False, False), jit=.04)      # la cuenca
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(74, R - .003, U2, 'Pelo', n_=20, anillos=(1, .8)); tapa(62, R + .001, W0, 'Ojo', n_=20, anillos=(1, .9))
    m.pieza('Pupila' + l, c, 'Cabeza'); tapa(44, R + .003, U1, 'Pelo', n_=20, anillos=(1, .9)); tapa(39.5, R + .0045, lambda uu, k, cc, nn: O1 if k % 2 else O2, 'Iris', n_=20, anillos=(1, .78, .5)); tapa(28, R + .0065, lambda uu, k, cc, nn: O0, 'IrisLuz', n_=20, anillos=(1, .7, .4)); tapa(17, R + .0085, U2, 'Pelo', n_=16, anillos=(1, .75, .45, .15))
    tapa(7.4, R + .0125, W0, 'Brillo', (-sg*0 + 11, 14), n_=8, anillos=(1, .5)); tapa(3.4, R + .0125, W0, 'Brillo', (-9, -12), n_=6, anillos=(1, .5))
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .014; filas = []
    for e, k0 in ((52, 1.02), (57, 1.03), (64, 1.01), (76, 1), (92, .99), (110, .98), (130, .95), (154, .90)):
        f = []
        for x, k1 in ((-80, .80), (-68, .93), (-52, 1), (-36, 1), (-18, 1), (0, 1), (18, 1), (36, 1), (52, 1), (68, .93), (80, .80)): xx, y = math.radians(x), math.radians(e); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .008, lambda uu, v, cc, nor: R3 if uu < .16 else (R0 if uu < .32 else mz(R1, R2, .3 + .5*(uu > .6))), 'Piel', jit=.04)
    m.en('Cabeza'); filas = []                                                                                        # párpado de abajo, fijo: le da el ceño
    for e, k0 in ((-50, 1.03), (-58, 1.04), (-72, 1.02), (-92, .98), (-116, .92)):
        f = []
        for x, k1 in ((-78, .84), (-60, .97), (-40, 1), (-20, 1), (0, 1), (20, 1), (40, 1), (60, .97), (78, .84)): xx, y = math.radians(x), math.radians(e); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*(R + .009)*k0*k1, d))
        filas.append(f)
    tela(m, filas, .008, lambda uu, v, cc, nor: R3 if uu < .22 else mz(R1, R2, .35), 'Piel', jit=.04)
    m.pieza('Ceja' + l, c0 + u*.072 - n*.02, 'Cabeza'); P0 = c0 + u*.060 + n*.040                                       # ceja: abanico de plumas afiladas que sube hacia afuera
    for i, (a, L) in enumerate(((0, .100), (15, .128), (30, .140), (46, .126), (62, .092))):
        d = uni(s*sg*math.cos(math.radians(a*.62 + 4)) + u*math.sin(math.radians(a*.62 + 4)) - n*.30); q = P0 - s*sg*(.074 - .026*i) + u*(.004*i - .006) - n*.004*i; m.mechon(q, d, L, .0205, .015, mz(K2, K3, .5 + .1*i), K1 if i % 2 else K2, arriba=n + u*.4, dobla=u*.12 - n*.10, quilla=.7, perfil=((0, .5), (.25, 1), (.62, .8), (1, 0)))
    for i in range(3): q = P0 - s*sg*(.082 - .020*i) - u*.004 + n*.006; m.mechon(q, uni(s*sg*1.0 + u*(.05 + .12*i) - n*.2), .066, .014, .012, K3, K2, arriba=n, dobla=u*.10, quilla=.6)

def pico(m):
    """Pico ancho y ganchudo, con la punta oscura, los agujeros de la nariz y una melladura de batalla."""
    m.en('Cabeza'); col = lambda u, k, c, n: mz(mz(P0_, P1_, min(1, max(0, .55 - .5*n[1]))), P3_, suave((u - .66)/.30)) if u < .97 else P3_
    S_ = [(.170, 2.000, .078, .040, .060), (.215, 2.002, .080, .042, .062), (.262, 1.994, .074, .042, .056), (.312, 1.976, .062, .040, .048), (.360, 1.948, .046, .036, .042), (.402, 1.910, .031, .030, .036), (.432, 1.868, .018, .022, .030), (.448, 1.826, .006, .008, .012)]; q = []
    for i, (z, y, a, h1, h2) in enumerate(S_):
        d = uni(V(0, S_[min(i + 1, 7)][1] - S_[max(i - 1, 0)][1], S_[min(i + 1, 7)][0] - S_[max(i - 1, 0)][0])); N = uni(np.cross(d, X)); N = N if N[1] > 0 or N[2] > 0 else -N; q.append(np.array([V(0, y, z) + X*a*x + N*(h1*w if w > 0 else h2*w) for x, w in ((0, 1.10), (.42, .84), (.80, .36), (1.0, -.30), (.96, -.62), (.52, -.70), (0, -.72), (-.52, -.70), (-.96, -.62), (-1.0, -.30), (-.80, .36), (-.42, .84))]))
    m.loft(q, col, 'Piel', jit=.025); m.tubo([V(0, y + h1*1.06, z) for z, y, a, h1, h2 in S_[:6]], [.008, .0085, .008, .007, .0055, .003], P0_, 'Piel', n=5)                     # lomo del pico
    for sg in (1, -1): o = V(sg*.056, 2.012, .258); nn = uni(V(sg*.75, .55, .28)); m.loft([np.array([o + (uni(V(0, -.35, 1))*math.cos(a)*.0165 + np.cross(nn, uni(V(0, -.35, 1)))*math.sin(a)*.0085)*f + nn*h for a in (2*math.pi*k/8 for k in range(8))]) for f, h in ((1.45, -.004), (1.30, .006), (1.0, .0065), (.8, -.003))], lambda u, k, c, n: P1_ if u < .6 else P3_, 'Piel', (False, True), jit=.02)
    m.mechon(V(.0, 2.058, .206), uni(V(0, .18, 1)), .060, .030, .016, R1, R2, arriba=Y, dobla=-Y*.5, mat='Piel', quilla=.4)                                                                  # la carnosidad sobre el pico
    m.pieza('Mandibula', (0, 1.958, .150), 'Cabeza'); q = []
    for z, y, a, h1, h2 in ((.150, 1.944, .066, .014, .036), (.215, 1.940, .066, .016, .038), (.270, 1.932, .056, .015, .034), (.320, 1.920, .042, .013, .028), (.362, 1.904, .026, .010, .020), (.390, 1.892, .008, .004, .006)): q.append(ovalo(V(0, y, z), X, uni(V(0, 1, .22)), a, h1, h2, n=10, p=2.3, fase=.5))
    m.loft(q, lambda u, k, c, n: BOCA if n[1] > .55 else mz(mz(P1_, P2_, .45), P3_, suave((u - .55)/.45)), 'Piel', jit=.03)
    m.loft([ovalo(V(0, y, z), X, Y, a, .011, .008, n=8, p=2.2) for z, y, a in ((.170, 1.956, .020), (.225, 1.958, .026), (.285, 1.952, .022), (.330, 1.944, .010), (.345, 1.941, .002))], lambda u, k, c, n: LENGUA, 'Piel', jit=.02)
P0_, P1_, P2_, P3_ = (rgb(c) for c in ('#ffe9b8', '#f7c063', '#b8752e', '#33211f'))

def barbillas(m):
    """Las dos barbas rojas que cuelgan bajo el pico: cadenas de dos huesos; la izquierda lleva un arete de oro."""
    for l, sg in (('D', 1), ('I', -1)):
        A, B, C_ = V(sg*.040, 1.908, .222), V(sg*.052, 1.826, .238), V(sg*.056, 1.728, .236); m.pieza('Barba0' + l, A, 'Mandibula'); q = lambda y, a, b, z=0.0: ovalo(V(sg*(.040 + (1.908 - y)*.10), y, .226 + z), uni(V(1, 0, -sg*.25)), uni(V(sg*.25, 0, 1)), a, b, b, n=10, p=2.15, fase=.5); co = lambda u, k, c, n: mz(R1, R2, min(1, max(0, .35 - .35*n[1] + .25*(n[2] < 0))))
        m.loft([q(1.930, .018, .024), q(1.905, .026, .036), q(1.868, .031, .046, .003), q(1.836, .036, .053, .006), q(1.818, .037, .054, .007)], co, 'Piel', (True, False), jit=.05); m.pieza('Barba1' + l, B, 'Barba0' + l); m.loft([q(1.826, .036, .053, .007), q(1.796, .039, .056, .009), q(1.762, .036, .050, .010), q(1.734, .025, .036, .010), q(1.718, .008, .012, .009)], co, 'Piel', (False, True), jit=.05)
        if sg > 0: aro(m, V(sg*.062, 1.712, .252), uni(V(.35, 0, 1)), .024, .0050, O1, n=14, n2=5); m.gema(V(sg*.062, 1.686, .252), Y, .011, .014, R1, 'Piel', n=6)

#           grados del arranque, alto, medio ancho, cuánto se acuesta hacia atrás
PUAS = [(66, .150, .056, 0), (78, .225, .064, 8), (91, .290, .070, 18), (104, .315, .072, 30), (117, .290, .070, 44), (130, .230, .064, 60), (142, .155, .056, 78)]; SC_ = V(0, 2.010, .026)
def en_cresta(f, r=.226): return SC_ + V(0, math.sin(math.radians(f))*r, math.cos(math.radians(f))*r)
def cresta(m):
    """Siete puntas carnosas, cada una con su hueso. Asoman por la ranura del casco: son su penacho."""
    m.en('Cabeza'); m.loft([np.array([en_cresta(f, r) + X*x for r, x in ((.190, -.034), (.250, -.040), (.330, -.039), (r_, -.030), (r_ + .012, 0), (r_, .030), (.330, .039), (.250, .040), (.190, .034))]) for f, r_ in ((57, .240), (60, .300), (66, .352), (78, .372), (91, .382), (104, .386), (117, .382), (130, .372), (142, .352), (149, .300), (152, .240))], lambda u, k, c, n: mz(R1, R2, .30 + .4*(n[1] < .2)), 'Piel', jit=.05)
    for i, (f, L, w, ac) in enumerate(PUAS):
        A = en_cresta(f, .350); a = math.radians(90 - ac*.72 + 6); d = uni(V((-.03, .10, -.09, .08, -.11, .09, -.04)[i], math.sin(a), math.cos(a))); t = uni(np.cross(d, X)); m.pieza(f'Cresta{i}', A, 'Cabeza'); secs = []; cu = V(0, .02, -.10 - .06*i/6)
        for j, (u, g, e) in enumerate(((-.12, 1.0, .030), (.06, 1.10, .036), (.24, 1.0, .037), (.42, .84, .035), (.60, .66, .032), (.78, .46, .027), (.92, .27, .019), (1.0, .10, .008))):
            c = A + d*L*u + cu*L*u*u*(u > 0); g *= w; mu = .55 if i == 2 and j in (4,) else 1.0                      # la tercera, mordida
            secs.append(np.array([c + t*g, c + t*g*.62 + X*e*.86, c + X*e, c - t*g*.62*mu + X*e*.86, c - t*g*mu, c - t*g*.62*mu - X*e*.86, c - X*e, c + t*g*.62 - X*e*.86]))
        m.loft(secs, lambda u, k, c, n, i=i: mz(mz(R2, R1, suave(u*1.5)), R0, suave((u - .62)/.4)*.75), 'Piel', (True, True), jit=.05)
        for h, x in ((.30, 1), (.52, -1), (.44, 1)): m.gema(A + d*L*h + cu*L*h*h + X*x*.033, X*x, .008, .005, mz(R0, R1, .5), 'Piel', n=6)


# ------------------------------------------------------------------------------ el casco corintio
CC = V(0, 2.040, .020); AC = .268; ESC_C = (.0053, .0047)
R_C = [(-90, .345), (-66, .356), (-50, .342), (-28, .316), (0, .304), (40, .308), (90, .316), (135, .304), (180, .282), (205, .296), (222, .338), (240, .372), (256, .366), (270, .345)]
def f_casco(k=0.0):
    r = lambda f: curva(R_C, f) + k; return superficie(lambda f, v: CC + V((AC + k)*math.sin(math.radians(v)), r(f)*math.cos(math.radians(v))*math.sin(math.radians(f)), r(f)*math.cos(math.radians(v))*math.cos(math.radians(f))), lambda f, v: CC, .02, .02)
CARR = [(17, 51, 1), (15.5, 49), (6, 49.5), (-3.5, 42), (-9, 31), (-12.5, 22.5), (-20, 18.6), (-40, 17.2), (-60, 19.6, 1), (-68, 27), (-70.5, 38), (-77, 50), (-90, 60), (-103, 70, 1), (-90, 78), (-45, 80), (0, 78), (12, 64)]       # carrillera
NASAL = [(-10, 0, 1), (-7, 3.6), (4, 4.9), (9.5, 8.5), (13, 17), (18.5, 30), (20.5, 41), (18, 50), (25, 56, 1), (34, 45), (35, 30), (32, 17), (32, 8), (36, 0, 1)]                                                                          # ceja y nariz
CAPACETE = [(29.5, 0), (30, 26), (28.5, 40), (22, 52), (11, 63), (0, 72, 1), (0, 82, 1), (270, 82, 1), (270, 60, 1), (256, 52), (245, 38), (238, 20), (236, 0)]
SUBE_C, SUBE_N = 104.0, 24.0                                                                                            # grados que se levantan las carrilleras y la nariz
def entero(L): return np.concatenate([L, (L*np.array([1, -1]))[::-1][1:-1]])
def filete(m, f, R_, dentro, r, col, limite=None, alza=.004):
    """Un hilo que corre por dentro del borde de una región."""
    from shapely.affinity import scale as sc
    di = sc(sc(R_, *ESC_C, origin=(0, 0)).buffer(-dentro, join_style='mitre'), 1/ESC_C[0], 1/ESC_C[1], origin=(0, 0)); T_ = []
    for g in ([di] if di.geom_type == 'Polygon' else di.geoms):
        for a, b in zip(g.exterior.coords[:-1], g.exterior.coords[1:]):
            if limite is None or (limite(a) and limite(b)): T_ = T_ + [a, b] if not T_ else T_ + [b]
            elif len(T_) > 1: ribete(m, f, T_, r, col, alza=alza, n=4, esc=ESC_C, paso=.04); T_ = []
            else: T_ = []
        if len(T_) > 1: ribete(m, f, T_, r, col, alza=alza, n=4, esc=ESC_C, paso=.04)
        T_ = []
def remaches(m, f, L, paso, dentro, sg=1, r=.0066):
    q = L*np.array(ESC_C); S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); n_ = max(1, int(S[-1]/paso))
    for i in range(n_):
        x = (i + .5)/n_*S[-1]; a = np.array([np.interp(x, S, L[:, 0]), np.interp(x, S, L[:, 1])]); k = min(len(q) - 2, max(0, int(np.searchsorted(S, x)) - 1)); d = q[k + 1] - q[k]; nn = np.array([-d[1], d[0]])/np.linalg.norm(d); a = a + nn*dentro/np.array(ESC_C); p, n = f(a[0], sg*a[1]); m.gema(p + n*.001, n, r, .0055, O1, 'Metal', n=6)
def casco(m):
    """Casco de hoplita con la cresta de penacho. La nariz y las carrilleras giran sobre las rosetas: arriba se le ve la cara; abajo, solo los ojos."""
    m.pieza('Casco', CC, 'Cabeza'); f = f_casco(); cap = entero(linea(CAPACETE, n=4)); ran = franja([(60, 0), (150, 0)], .090, esc=ESC_C); K = bronce(.52, .12); oj = linea(CAPACETE[:6], n=4); nu = linea([(270, 60), (256, 52), (245, 38), (238, 20), (236, 0)], n=4)
    placa(m, f, cap, [ran], du=9.0, dv=9.0, grosor=.018, col=K, esc=ESC_C, jit=.018, dentro=L3, canto=B0, mat_dentro='Pelo')
    ribete(m, f, np.concatenate([(oj*np.array([1, -1]))[::-1], oj[1:]]), .0120, lambda u, k, c, n: B0 if n[1] + n[2] > .7 else B1, alza=.001, esc=ESC_C, paso=.040); ribete(m, f, np.concatenate([nu, (nu*np.array([1, -1]))[::-1][1:]]), .0140, B1, alza=.001, esc=ESC_C, paso=.045)
    filete(m, f, region(cap, [ran]), .032, .0040, O1, lambda q: abs(q[1]) < 60 and q[0] > 30)
    for sg in (1, -1):
        remaches(m, f, nu, .040, .0190, sg)
        E = [(48 + 14*math.cos(a)*(1 - a/11.5), sg*(39 + 14*math.sin(a)*(1 - a/11.5))) for a in np.linspace(-.6, 8.6, 34)]; ribete(m, f, E, .0064, O1, alza=.0035, n=5, r2=.0034, esc=ESC_C, paso=.03)              # voluta de la sien
        p = CC + X*sg*AC; disco(m, p - X*sg*.010, X*sg, .082, .014, B2, n=20, col_canto=B0, arriba=Y); m.loft([np.array([p + X*sg*x + (Y*math.cos(a) + Z*math.sin(a))*r for a in (2*math.pi*k/14 for k in range(14))]) for x, r in ((.0, .030), (.034, .030), (.038, .026))], B2, 'Metal', jit=.03)
        ribete(m, f, [(60, sg*10.8), (90, sg*10.8), (120, sg*10.8), (150, sg*10.8)], .0105, B0, alza=.002, esc=ESC_C, paso=.04)            # labio de la ranura
        for i in range(7): p, n = f(66 + 13*i, sg*16.0); m.gema(p + n*.001, n, .0066, .005, O1, 'Metal', n=6)
    for i in range(-6, 7):                                                                                             # sol naciente en la nuca
        a = math.radians(i*15); L = 31 if i % 2 == 0 else 22; q = lambda r, w: (200 - r*math.cos(a) - w*math.sin(a)*1.0, (r*math.sin(a) - w*math.cos(a))*1.12); placa(m, f, [q(11, -1.9), q(11, 1.9), q(L, 0)], du=12, dv=12, grosor=.006, alza=.0065, col=O1 if i % 2 == 0 else O2, esc=ESC_C, cara_interior=False)
    bisel(m, f, [(200 + 1 - 9*math.cos(t), 10*math.sin(t)) for t in np.linspace(-math.pi/2, math.pi/2, 11)], [(0, 0), (.008, .012), (.018, .017)], 9, 9, lambda u, v, p, n, d: O0 if n[1] > .2 else O1, esc=ESC_C)
    ribete(m, f, linea([(203, -52), (201.5, -26), (201, 0), (201.5, 26), (203, 52)], n=5), .0075, O1, alza=.003, n=5); ribete(m, f, linea([(212, -50), (209, -26), (208, 0), (209, 26), (212, 50)], n=5), .0045, O2, alza=.003, n=4)
    for x in (60, 150): ribete(m, f, [(x + (1 if x == 150 else -1)*2.2*math.cos(t), 10.8*math.sin(t)) for t in np.linspace(-math.pi/2, math.pi/2, 7)], .0105, B0, alza=.002)
    for k in range(3): ribete(m, f, linea([(56 + 9*k, -17), (68 + 9*k, -30), (78 + 9*k, -43), (85 + 9*k, -56)], n=4), .0068, B4, 'Pelo', alza=-.0005, aplana=.45, r2=.0022, n=5, esc=ESC_C); ribete(m, f, linea([(58.5 + 9*k, -16.5), (70.5 + 9*k, -29.5), (80.5 + 9*k, -42.5), (87 + 9*k, -56)], n=4), .0034, B0, alza=.0005, r2=.0012, n=4)   # tres zarpazos del zorro
    penacho(m, f)
    # la nariz, con la ceja que se abre hacia las sienes
    m.pieza('Nasal', CC, 'Casco'); g = f_casco(.013); na = entero(linea(NASAL, n=4)); placa(m, g, na, du=8, dv=8, grosor=.015, col=bronce(.60, .06), esc=ESC_C, jit=.018, dentro=L3, canto=B0, mat_dentro='Pelo'); ribete(m, g, na, .0105, lambda u, k, c, n: B0 if n[1] + n[2] > .5 else B1, cerrada=True, alza=.001, esc=ESC_C, paso=.035)
    for sg in (1, -1): bisel(m, g, linea([(a, sg*b, *c) for a, b, *c in ((14, 6.5, 1), (22, 18), (28.5, 31), (30, 42), (25, 51, 1), (23, 42), (21, 30), (16, 18))], cerrada=True, n=4), [(0, 0), (.005, .012), (.011, .017)], 8, 8, bronce(.74, 0, 0), esc=ESC_C, jit=.012)
    ribete(m, g, [(13, 0), (4, 0), (-7, 0)], .0095, B0, alza=.003, r2=.0060, n=5); p, n = g(24.0, 0); m.gema(p + n*.004, n, .021, .017, R1, 'Piel', n=4, arriba=Y, aplana=1.35); m.gema(p + n*.002, n, .031, .010, O0, 'Metal', n=4, arriba=Y, aplana=1.35)
    # las carrilleras: laurel, remaches y la roseta de la bisagra
    for l, sg in (('D', 1), ('I', -1)):
        m.pieza('Carrillera' + l, CC, 'Casco'); g = f_casco(.024); e = lambda L: L*np.array([1, sg]); ca_ = linea(CARR, cerrada=True, n=4); placa(m, g, e(ca_), du=9, dv=9, grosor=.017, col=bronce(.54, .10), esc=ESC_C, jit=.018, dentro=L3, canto=B0, mat_dentro='Pelo')
        bo = linea(CARR[:14], n=4); ribete(m, g, e(bo), .0130, lambda u, k, c, n: B0 if n[1] + n[2] > .7 else B1, alza=.001, esc=ESC_C, paso=.035); ribete(m, g, e(linea(CARR[13:] + CARR[:1], n=4)), .0080, B1, alza=.001, esc=ESC_C, paso=.045)
        filete(m, g, region(e(ca_)), .028, .0040, O1, lambda q: abs(q[1]) < 66); remaches(m, g, linea(CARR[8:14], n=4), .034, .0170, sg)
        ta = linea([(-58, 28), (-46, 30), (-32, 34), (-19, 41), (-7, 53)], n=5); ribete(m, g, e(ta), .0036, O2, alza=.003, n=4)
        for i in range(1, 9):
            j = int(i*(len(ta) - 1)/9); (a, b), (a2, b2) = ta[j], ta[min(j + 1, len(ta) - 1)]; p, n = g(a, sg*b); q, _ = g(a2, sg*b2); d = uni(q - p); s = np.cross(n, d)
            for h in (1, -1): m.mechon(p + n*.004, uni(d*1.0 + s*h*.85 + n*.10), .038, .0092, .006, O1, O0, arriba=n, mat='Metal', quilla=.5, jit_p=.03)
        p = CC + X*sg*(AC + .024); disco(m, p + X*sg*.002, X*sg, .076, .011, B2, n=20, col_canto=B0, arriba=Y); aro(m, p + X*sg*.013, X*sg, .064, .0062, O1, n=20, n2=5)
        for i in range(12): a = 2*math.pi*i/12; d = Y*math.cos(a) + Z*math.sin(a); m.mechon(p + X*sg*.013 + d*.018, d, .042, .0110, .008, O2, O0, arriba=X*sg, mat='Metal', quilla=.5, perfil=((0, .5), (.55, 1), (1, .1)))
        m.gema(p + X*sg*.014, X*sg, .021, .016, R1, 'Piel', n=8); aro(m, p + X*sg*.015, X*sg, .0225, .0045, O0, n=14, n2=5)

N_PEN = 13
def penacho(m, f):
    """Penacho de oficial: un abanico de plumas rojas de oreja a oreja, detrás de la cresta. Cada pluma es un hueso."""
    FI = 158; vs = np.linspace(-66, 66, 15); m.en('Casco')
    q = []                                                                                                             # el soporte
    for v in vs: p, n = f(FI, v); d = uni(f(FI, v + 1)[0] - f(FI, v - 1)[0]); s = np.cross(n, d); q.append(np.array([p + s*.030 - n*.004, p + s*.026 + n*.030, p + s*.013 + n*.040, p - s*.013 + n*.040, p - s*.026 + n*.030, p - s*.030 - n*.004]))
    m.loft(q, lambda u, k, c, n: B1 if k == 2 else B2 if k in (1, 3) else B3, 'Metal', jit=.03)
    for i in range(0, 15, 2): p, n = f(FI, vs[i]); m.gema(p + n*.040, n, .011, .008, O0, 'Metal', n=6)
    for i in range(N_PEN):
        v = -60 + 120*i/(N_PEN - 1); p, n = f(FI, v); a = math.radians(v*1.22); d = uni(V(math.sin(a), math.cos(a)*.96 + .10, -.34)); L = .345 - .070*abs(v/60)**1.6; A = p + n*.030; m.pieza(f'Penacho{i}', A, 'Casco'); cl = i % 3 == 0
        nn = uni(V(0, .30, 1) - d*np.dot(V(0, .30, 1), d))
        col = lambda u, x, lado, cl=cl: (W1 if u > .74 and cl else mz(C1, C2, .25 + .55*abs(x)) if u > .16 else C3) if u < .90 or cl else C3
        pluma(m, A, d, nn, L, .046, col, curva_=-.16, grosor=.010, forma=((0, .34), (.10, .55), (.30, .86), (.55, 1.0), (.78, .95), (.92, .70), (1, .10)), raquis=W1 if cl else C0)
        pluma(m, A - V(0, 0, .020), uni(d + V(0, 0, -.16)), nn, L*.80, .040, lambda u, x, lado: mz(C3, C4, .3 + .4*abs(x)), curva_=-.10, grosor=.008)          # la de atrás, más oscura, para que no se vea calado


# ------------------------------------------------------------------------------ golilla: tres vueltas de plumas largas que se abren como un sol
N_GOL = 18; GOLA = {}
def golilla(m):
    az = random.Random(21)
    for j, (y, r, f0) in enumerate(((1.715, .178, 0.0), (1.785, .166, .5), (1.850, .152, 0.0))):
        for i in range(N_GOL):
            g = 360*(i + f0)/N_GOL; d = polar(g); s = uni(np.cross(Y, d)); c = math.cos(math.radians(g)); k = (1 - c)/2                              # k: 0 adelante, 1 atrás
            ye = 1.590 - .130*k + .045*j; sal = .056 + .052*math.sin(math.radians(g))**2 + .010*(2 - j) + .085*suave((k - .42)/.3); e = P_T(g, min(1.66, ye), sal); A = V(d[0]*r, y, .010 + d[2]*r); v = e - A; L = np.linalg.norm(v)*(1.10 + .05*az.uniform(-1, 1)); v = uni(v); n = np.cross(v, s); n = n if np.dot(n, d + Y*.5) > 0 else -n
            m.pieza(f'Gola{j}_{i}', A, 'Cuello'); GOLA[j, i] = (g, v, n); w = .047 - .003*j
            col = lambda u, x, lado, j=j, i=i: (mz(K1, K0, .5*(j == 2)) if abs(x) > .5 else (mz(K2, K3, .35*(i % 2)) if u < .30 else mz(K3, K4, .5) if u < .82 else K2)) if lado > 0 else (mz(K1, K0, .4) if abs(x) > .4 and u > .25 else mz(K2, K3, .5*(j == 0) + .25*(i % 2)) if u < .86 else K3)
            pluma(m, A, v, n, L, w, col, curva_=-.12, grosor=.010, forma=((0, .55), (.12, .80), (.34, 1.0), (.58, .84), (.78, .56), (.92, .26), (1, .02)), us=(0, .14, .30, .48, .66, .82, .93, 1.0))


# ------------------------------------------------------------------------------ brazos que son alas: por fuera caoba y bronce, por dentro el amanecer
HOMBRO, CODO, MUNECA = V(.440, 1.500, -.040), V(.800, 1.500, -.062), V(1.160, 1.500, -.030); CAE, DENTRO = V(0, -1, 0), V(0, 0, 1); ALA, EJES_MANO = {}, {}
AM = [rgb(c) for c in ('#fff6c2', '#ffd858', '#ff9d3c', '#ff6148', '#d93a72', '#7f2f8f', '#38236b')]                    # del sol a la noche
def alba(i, u):
    """El color del amanecer en la pluma i, a la altura u: franjas que siguen de una pluma a la otra, con rayos."""
    x = min(1, max(0, u*1.03 - .02 + .045*math.sin(i*1.3))); f = x*(len(AM) - 1); k = min(int(f), len(AM) - 2); c = mz(AM[k], AM[k + 1], suave(f - k)); return mz(c, AM[0], .28*(i % 2 == 0)*(1 - x)**.7)
def hoja_ala(m, nb, npu, padre, c, d, n, L, w, idx, tipo):
    """Pluma de vuelo en dos tramos (la punta se dobla aparte). Afuera, según de cuál se trate; adentro, amanecer."""
    s = np.cross(n, d); us = [0, .08, .18, .32, .50, .64, .78, .89, .96, 1.0]; f = lambda u: curva([(0, .22), (.08, .30), (.18, .66), (.32, .95), (.55, 1.0), (.78, .97), (.90, .76), (.96, .46), (1, .06)], u); ctr = lambda u: c + d*L*u + n*.05*L*u*u; se = .70 if tipo == 'P' else .92
    az = random.Random(idx*7 + ord(tipo)); tj = {.64: .30, .89: .34} if az.random() < .4 else {.78: .28} if az.random() < .5 else {}
    def sec(u): p = ctr(u); g = f(u); h = min(1, g*1.7); a = 1 - tj.get(u, 0); return np.array([p + s*w*g*se, p + s*w*g*se*.45 + n*.0085*h, p - s*w*g*.45*a + n*.0085*h, p - s*w*g*a, p - s*w*g*.45*a - n*.0100*h, p + s*w*g*se*.45 - n*.0100*h])
    fuera = {'T': (M2, M1, M3), 'S': (mz(M1, K3, .35), M0, T4), 'P': (T4, T3, T2)}[tipo]
    def col(u0, u1):
        def g(u, k, q, nn):
            u = float(mz(u0, u1, u))
            if k in (0, 1, 2): return alba(idx, u) if k != 1 else mz(alba(idx, u), AM[0], .22)
            if tipo == 'S': return mz(T4, T3, .5*(k == 4)) if u > .80 else mz(fuera[0], fuera[1], .55*(k == 5) + .2*(idx % 2))                     # canela con la punta negra: el triángulo del ala
            if tipo == 'P': return mz(fuera[0], fuera[2], .55*(k == 4)*suave(u*1.4)) if k != 3 or u < .15 else mz(M1, M0, .4)                       # negras tornasol con el filo canela
            return mz(fuera[0], fuera[1], .5*(k == 4) + .2*(idx % 2)) if u < .84 else T3
        return g
    i0 = us.index(.50); m.pieza(nb, c, padre); m.loft([sec(u) for u in us[:i0 + 1]], col(0, .5), jit=.045, jit_p=.04); r = lambda a, h, q: m.tubo([ctr(u) + n*h for u in a], [q*(1.05 - .8*u) for u in a], W1 if h > 0 else S1, 'Pelo', n=4, jit=0); r((.02, .26, .50), .0095, .0068); r((.02, .26, .50), -.0110, .0072)
    m.pieza(npu, ctr(.5), nb); m.loft([sec(u) for u in us[i0:]], col(.5, 1), jit=.045, jit_p=.04); r((.50, .72, .93), .0095, .0068); r((.50, .72, .93), -.0110, .0072)
def cobertera(m, p, d, n, L, w, a, b, i, borde=None, dentro=None):
    s = np.cross(n, d); q = lambda u, g, z: (lambda o: np.array([o + s*w*g, o - n*.018*g, o - s*w*g, o + n*.012*g]))(p + d*L*u + n*z); de = dentro or (lambda u: alba(i, u*.42))
    m.loft([q(0, .5, 0), q(.30, 1, 0), q(.66, .94, 0), q(.90, .54, 0), q(1, .04, 0)], lambda u, k, c, nn: de(u) if k in (2, 3) else ((borde if borde is not None else b) if u > .62 else a), jit=.05, jit_p=.06)

def brazo(m, sg):
    l = 'D' if sg > 0 else 'I'; H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d_ = V(sg, 0, 0); az = random.Random(60 + sg); m.pieza('Hombro' + l, (sg*.260, 1.500, -.03), 'Torso'); L = ALA.setdefault(l, []); L.clear()
    # deltoides de plumas
    m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=12, p=2.2, fase=.5) for x, y, z, a, b in ((.220, 1.480, -.02, .110, .150), (.300, 1.500, -.025, .158, .176), (.385, 1.502, -.035, .160, .168), (.450, 1.500, -.040, .128, .134), (.500, 1.500, -.045, .070, .074))], lambda u, k, c, n: mz(M1, M2, .3 + .5*(n[1] < 0)), jit=.05)
    fd = alrededor(V(sg*.24, 1.500, -.028), V(sg*.60, 1.500, -.045), Y, lambda g, t: .168 - .075*max(0, t - .35)**1.2)
    tejas(m, lambda u, v: fd(u, v), (.10, .30, .50, .70), .150, .052, .020, lambda j, i: ((M0, M1)[(i + j) % 2], (M1, M2)[(i + j) % 2]), 0, 360, 11, baja=1, punta=lambda j, i: M3 if (i + j) % 3 else K2, dobla=-.02)
    hombrera(m, sg, l)
    # brazo: tejas de caoba y un brazalete de oro con forma de serpiente
    m.pieza('Brazo' + l, H, 'Hombro' + l); r_ = lambda t: float(np.interp(t, (0, .3, .75, 1), (.104, .112, .088, .076))); m.hueso(H - d_*.03, C + d_*.02, [(t, r_(t), r_(t)*.98, r_(t)*.98) for t in (0, .3, .75, 1)], lambda u, k, c, n: mz(M2, M3, .3 + .4*(n[2] < 0)), lado=Y, n=10); fb = alrededor(H, C, Y, lambda g, t: r_(t))
    tejas(m, fb, (.02, .20, .38, .56, .74), .115, .040, .016, lambda j, i: ((M1, M2)[(i + j) % 2], (M2, M3)[(i + j) % 2]), 0, 360, 9, baja=1, punta=lambda j, i: M0 if (i + j) % 3 == 0 else T3 if (i + j) % 3 == 1 else M3)
    ser = [(210 + 24*i, .52 + .022*i + .012*math.sin(i*1.2)) for i in range(25)]; ribete(m, superficie(lambda g, t: fb(g, t)[0], lambda g, t: H + (C - H)*t), ser, .0125, None, alza=.030, r2=.0060, n=6, esc=(.0019, .36), paso=.03, cada=lambda i: O1 if i % 2 else O2); p, n = fb(210, .52); m.gema(p + n*.034, V(sg*-.4, .5, .6), .020, .026, O0, 'Metal', n=6)
    for e in (1, -1): m.gema(p + n*.046 + Y*.004*e + Z*.012*e, n, .0050, .004, R1, 'Brillo' if False else 'Piel', n=5)
    # antebrazo y brazal
    m.pieza('Antebrazo' + l, C, 'Brazo' + l); r2 = lambda t: float(np.interp(t, (0, .25, .8, 1), (.074, .082, .062, .054))); m.hueso(C - d_*.02, W + d_*.01, [(t, r2(t), r2(t)*.96, r2(t)*.96) for t in (0, .25, .6, .8, 1)], lambda u, k, c, n: mz(M2, M3, .3 + .4*(n[2] < 0)), lado=Y, n=10); bola(m, C, (.080, .080, .080), M2, n=10, eje=X, jit=.05)
    brazal(m, sg, l, C, W, r2); mano(m, l, sg, W); hd = EJES_MANO[l][0]
    # terciarias, secundarias y primarias
    for i in range(4): t = .14 + .24*i; n = f'Ter{l}{i}'; hoja_ala(m, n, n + 'b', 'Brazo' + l, mz(H, C, t) - Y*.030, uni(CAE + V(-sg*(.12 - .04*i), 0, 0)), DENTRO, .400 + .030*i, .074, i, 'T'); L.append((n, 'T', i, 'Brazo' + l))
    for i in range(9): t = .03 + .112*i; n = f'Sec{l}{i}'; hoja_ala(m, n, n + 'b', 'Antebrazo' + l, mz(C, W, t) - Y*.022, uni(CAE + V(sg*.012*i, 0, 0)), DENTRO, .500 + .010*i, .066, 4 + i, 'S'); L.append((n, 'S', i, 'Antebrazo' + l))
    for i in range(8):
        a = math.radians(9 + 10.4*i); n = f'Pri{l}{i}'; hoja_ala(m, n, n + 'b', 'Mano' + l, W + hd*(.006 + .0145*i) - Y*.016, uni(CAE*math.cos(a) + d_*math.sin(a)), DENTRO, (.575, .610, .640, .660, .668, .660, .632, .580)[i], .062 - .002*i, 13 + i, 'P'); L.append((n, 'P', i, 'Mano' + l))
    # coberteras: tres placas que se acomodan al plano del ala; la barra tornasol cruza el antebrazo
    for nom, pa, a, b, k, LL, i0 in (('b', 'Brazo' + l, H, C, 5, .235, 0), ('a', 'Antebrazo' + l, C, W, 7, .250, 5), ('m', 'Mano' + l, W, W + hd*.125, 3, .250, 12)):
        m.pieza(f'Cob{l}{nom}', a, pa); D = b - a; tono = ((T4, T2, T1), (M2, M1, M0), (M1, K3, K2))
        for j, (dy, f, kk, z) in enumerate(((-.040, 1.0, k, -.014), (.000, .70, k + 1, -.030), (.046, .46, k + 1, -.046))):
            for i in range(kk): t = (i + .5)/kk; an = math.radians((52*t if nom == 'm' else 0) + 4); dd = uni(CAE*math.cos(an) + d_*math.sin(an)); q = tono[j]; cobertera(m, a + D*t + Y*dy + Z*z, dd, DENTRO, LL*f*(1 + .06*az.uniform(-1, 1)), .050 if nom != 'm' else .042, q[0] if (i + j) % 2 else mz(q[0], q[1], .5), q[1], i0 + i, borde=q[2] if j else mz(T1, T5, .5*(i % 3 == 0)))
        for j, (dy, f, z) in enumerate(((-.036, .82, .050), (.014, .58, .066))):
            for i in range(k): t = (i + .5)/k; an = math.radians((52*t if nom == 'm' else 0) + 4); dd = uni(CAE*math.cos(an) + d_*math.sin(an)); cobertera(m, a + D*t + Y*dy + Z*(z if nom != 'm' else z*.7), dd, DENTRO, LL*f, .054, AM[2], AM[1], i0 + i + j, dentro=lambda u, i=i: mz(AM[1], AM[2], min(1, .15 + u*.9 + .15*(i % 2))))

def hombrera(m, sg, l):
    """Las dos llevan tiras de cuero; la del brazo de la lanza, además, tres launas de bronce con un sol."""
    m.en('Hombro' + l); az = random.Random(5); c0 = V(sg*.300, 1.500, -.030)
    for j, (x, r, L) in enumerate(((.405, .178, .175), (.360, .186, .130))):
        for i in range(8):
            g = -100 + 200*(i + .5)/8 + (6 if j else 0); a = math.radians(g); o = V(sg*x, 1.500 + math.cos(a)*r, -.034 + math.sin(a)*r*1.02); nn = uni(V(sg*.10, math.cos(a), math.sin(a))); dd = uni(V(sg*1.0, -.16 - .20*abs(math.sin(a)), math.sin(a)*.10)); dd = uni(dd - nn*np.dot(dd, nn) + nn*.10); s = np.cross(nn, dd); W_ = .034 if j == 0 else .036
            f = lambda u, v, o=o, s=s, dd=dd, nn=nn: (o + s*u + dd*v + nn*(.006*(1 - (u/W_)**2) - .30*v*v), nn); bo = [(-W_, 0), (W_, 0), (W_, L - .030), (0, L), (-W_, L - .030)]
            placa(m, f, bo, du=.034, dv=.05, grosor=.012, col=(lambda u, v, p, n, d: L0 if d < .006 else mz(L1, L2, .25)) if j == 0 else (lambda u, v, p, n, d: C1 if d < .006 else mz(C2, C3, .35)), mat='Pelo', dentro=L3, canto=L2 if j == 0 else C3, jit=.05)
            if j == 0: placa(m, f, [(-W_*1.05, L - .066), (W_*1.05, L - .066), (W_*1.05, L - .030), (0, L + .004), (-W_*1.05, L - .030)], du=.036, dv=.08, grosor=.009, alza=.006, col=B1, canto=B2)
            else: p, n = f(0, L*.62); m.gema(p + n*.010, n, .011, .007, O1, 'Metal', n=6)
    m.loft([ovalo(V(sg*x, 1.500, -.030), Y, Z, a, a*1.03, n=16, p=2.1, fase=.5) for x, a in ((.300, .176), (.312, .198), (.352, .200), (.366, .186))], lambda u, k, c, n: B1 if .3 < u < .7 else B2, 'Metal', (False, False), jit=.03)      # aro que sujeta las tiras
    if sg > 0: return
    for j, (a, b, r, dx) in enumerate(((-6, 40, .236, 0), (34, 66, .246, -.004), (60, 92, .252, -.006))):                    # launas: casquetes que se pisan, de arriba hacia el brazo
        f = superficie(lambda g, e, r=r: c0 + V(sg*(math.sin(math.radians(e))*r*.98), math.cos(math.radians(e))*math.cos(math.radians(g))*r, math.cos(math.radians(e))*math.sin(math.radians(g))*r*1.06), c0)
        G_ = 84 - 8*j; bo = linea([(-G_, a + 6), (-G_, b - 6), (-G_*.6, b), (0, b + 2.5), (G_*.6, b), (G_, b - 6), (G_, a + 6), (G_*.5, a), (0, a - 1), (-G_*.5, a)], cerrada=True, n=3); es = (.0041, .0043)
        placa(m, f, bo, du=14, dv=9, grosor=.014, col=bronce(.56 - .05*j, .1), esc=es, jit=.02, dentro=L3, canto=B0, mat_dentro='Pelo'); ribete(m, f, bo, .0085, B0, cerrada=True, alza=.001, esc=es, paso=.05)
        for g in (-G_*.78, G_*.78): p, n = f(g, (a + b)/2); m.gema(p + n*.002, n, .0125, .009, O1, 'Metal', n=8)
        if j == 0:
            for i in range(9): g = -56 + 14*i; placa(m, f, [(g - 4.2, 17), (g + 4.2, 17), (g*1.12, 33 if i % 2 == 0 else 27)], du=9, dv=20, grosor=.006, alza=.007, col=O1, esc=es, cara_interior=False, canto=O2)
            bisel(m, f, [(28*math.cos(t), 8 + 8*math.sin(t)) for t in np.linspace(0, 2*math.pi, 14)[:-1]], [(0, 0), (.010, .014), (.020, .018)], 9, 9, lambda u, v, p, n, d: O0 if n[1] > .5 else O1, esc=es)

def brazal(m, sg, l, C, W, r2):
    """Brazal de bronce por fuera del antebrazo, atado con correas; el de la lanza lleva una venda en la muñeca."""
    d_ = uni(W - C); f = alrededor(C, W, -Z if sg > 0 else -Z, lambda g, t: r2(t) + .017 + .006*math.cos(math.radians(g))*gau(t, .38, .28)); G0 = 0; es = (.0014, .36); up = 1 if np.dot(np.cross(d_, -Z), Y) > 0 else -1
    bo = linea([(-70, .10, 1), (-34, .06), (0, .015), (34, .06), (92, .10, 1), (98, .50), (90, .93, 1), (30, .97), (-30, .97), (-66, .93, 1), (-74, .5)], cerrada=True, n=3); bo[:, 0] *= up
    placa(m, f, bo, du=20, dv=.12, grosor=.013, col=bronce(.55, .1), esc=es, jit=.02, dentro=L3, canto=B0, mat_dentro='Pelo'); ribete(m, f, bo, .0075, B0, cerrada=True, alza=.001, esc=es, paso=.045)
    bisel(m, f, [(a*up, b) for a, b in linea([(-46, .30), (0, .16), (50, .30), (58, .55), (24, .84), (-16, .84), (-54, .55)], cerrada=True, n=4)], [(0, 0), (.012, .010), (.022, .013)], 16, .10, bronce(.62, 0, 0), esc=es, jit=.012)
    ojo_ = [(up*(4 + 26*math.cos(a)), .50 + .17*math.sin(a)*(1 if abs(math.sin(a)) < .98 else 1)) for a in np.linspace(0, 2*math.pi, 17)[:-1]]; ribete(m, f, ojo_, .0052, O1, cerrada=True, alza=.015, esc=es, n=5); p, n = f(4*up, .50); m.gema(p + n*.017, n, .019, .012, C1 if sg < 0 else T1, 'Piel', n=8)                      # el ojo que espanta la mala suerte
    for i in range(8): a = 2*math.pi*i/8 + .4; g, t = 4 + 34*math.cos(a), .50 + .225*math.sin(a); p, n = f(g*up, t); m.gema(p + n*.014, n, .0062, .005, O0, 'Metal', n=5)
    for t in (.24, .74):                                                                                             # correas por debajo
        q = [f(g*up, t) for g in np.linspace(92, 292, 9)]; secs = []
        for i, (p, n) in enumerate(q): secs.append(np.array([p + d_*.016 - n*.004, p + d_*.012 + n*.009, p - d_*.012 + n*.009, p - d_*.016 - n*.004]) - n*.008)
        m.loft(secs, L1, jit=.05); p, n = q[4]; aro(m, p + n*.006, n, .0145, .0038, O1, n=10, n2=4)
    if sg < 0:
        for i, t in enumerate((.955, 1.005, 1.050)): q = lambda x, r: ovalo(C + (W - C)*x, Y, Z, r, r, n=12, p=2.1, fase=.5 + .3*i); m.loft([q(t - .030, .058), q(t - .018, .066), q(t + .012, .066), q(t + .026, .057)], W1 if i % 2 else W2, jit=.05)
        m.tubo([W + V(0, -.060, .02), W + V(.010, -.100, .032), W + V(.004, -.140, .026)], [.012, .010, .006], W1, n=4, aplana=.4)

def mano(m, l, sg, W):
    """Mano de gallo: dedos gruesos de escama dorada con uña, guante de plumas por el dorso."""
    d, n = V(sg, 0, 0), Z.copy(); s = np.cross(n, d)*sg; EJES_MANO[l] = (d, n, s); m.pieza('Mano' + l, W, 'Antebrazo' + l); b = lambda t, hs, hn, f=.45: biselada(W + d*t, s, n, hs, hn, f)
    m.loft([b(-.020, .050, .046), b(.014, .062, .052), b(.056, .076, .054), b(.092, .078, .048), b(.110, .066, .036)], lambda u, k, c, nn: mz(S1, S2, .4) if np.dot(nn, n) > .3 else M2, jit=.05)
    for j, t in enumerate((.000, .040, .078)):
        for i in range(3): m.mechon(W + d*t + s*(.044*(i - 1)) - n*(.044 - .004*j), uni(d - n*.12), .078, .028, .012, (M1, M2)[(i + j) % 2], (M0, M1, K2)[j], arriba=-n, dobla=n*.10, quilla=.3)
    A = W + d*.100; m.pieza('Dedos' + l, A, 'Mano' + l); cu = math.radians(14)
    def tramo(p, a, L, r0, r1, tapas=(True, True)):
        dd = uni(d*math.cos(a) + n*math.sin(a)); nn = uni(np.cross(s, dd)); m.loft([ovalo(p + dd*L*t, s, nn, r0*(1 - t) + r1*t if 0 < t < 1 else (r0 if t == 0 else r1)*.86, (r0*(1 - t) + r1*t)*(.95 if 0 < t < 1 else .82), n=8, p=2.2, fase=.5) for t in (0, .22, .78, 1)], lambda u, k, c, q: S0 if np.dot(q, n) < -.5 else S1 if np.dot(q, n) < .3 else S2, 'Piel', tapas, jit=.04)
        for t in (.26, .62): m.caja(p + dd*L*t - n*(r0*.93), s, -nn, dd, (r0*.62, .0036, L*.13), S0, 'Piel', b=.5, jit=.03)                                                              # escamas del dorso
        return p + dd*L
    fin = []
    for q, L, r in ((.052, .064, .0285), (0, .072, .0300), (-.052, .062, .0275)): tramo(A + s*q - d*.014, cu*.4, .038, r*1.18, r*1.14); fin.append((tramo(A + s*q, cu, L, r, r*.95), r))
    B = A + uni(d*math.cos(cu) + n*math.sin(cu))*.066; m.pieza('Puntas' + l, B, 'Dedos' + l)
    for p, r in fin: e = tramo(p - d*.004, cu*2.6, .046, r*.98, r*.84); dd = uni(d*math.cos(cu*3) + n*math.sin(cu*3)); m.mechon(e - dd*.012, dd, .066, r*.72, r*.80, U1, U0, arriba=uni(np.cross(s, dd))*-1, dobla=n*.55, quilla=1.0, mat='Piel', jit_p=.02)
    T = W + s*.058 + d*.024 + n*.014; m.pieza('Pulgar' + l, T, 'Mano' + l); td = uni(s*.62 + d*.62 + n*.42); tn = uni(np.cross(td, np.cross(n, td))); ts = np.cross(td, tn); q = lambda t, r: ovalo(T + td*t, ts, tn, r, r, n=8, p=2.2, fase=.5); m.loft([q(-.014, .028), q(.004, .036), q(.042, .033), q(.080, .029), q(.095, .021)], lambda u, k, c, nn: S1 if k % 2 else S0, 'Piel', jit=.03); m.mechon(T + td*.082, td, .064, .020, .022, U1, U0, arriba=-tn, dobla=tn*.5, quilla=1.0, mat='Piel', jit_p=.02)
def brazos(m): brazo(m, 1); brazo(m, -1)


# ------------------------------------------------------------------------------ patas de gallo de pelea: muslo de plumas, canilla de escamas con greba y espolón de acero
SUBE = .14; INGLE, CORVA, TOBILLO, PLANTA = V(.148, .920 + SUBE, 0), V(.196, .610, -.160), V(.215, .125, .015), V(.215, .035, .100)
def pierna(m, sg):
    l = 'D' if sg > 0 else 'I'; H, R, K, G = (q*V(sg, 1, 1) for q in (INGLE, CORVA, TOBILLO, PLANTA)); d, e = uni(R - H), uni(K - R); az = random.Random(80 + sg)
    m.pieza('Muslo' + l, H, 'Cadera'); rm = lambda t: float(np.interp(t, (-.05, .10, .32, .60, .85, 1.02), (.092, .120, .132, .112, .080, .060))); LM = np.linalg.norm(R - H); LC = np.linalg.norm(K - R)
    m.hueso(H - d*.02, R + d*.012, [(t, rm(t)*.94, rm(t), rm(t)) for t in (0, .1, .32, .6, .85, 1.0)], lambda u, k, c, n: mz(T3, T4, .4), n=12); bola(m, R, (.066, .066, .066), mz(K3, K4, .4), n=10, jit=.05); fm = alrededor(H, R, X, lambda g, t: rm(t)*.99)
    tejas(m, fm, (.02, .17, .32, .47, .62, .77), .120, .046, .018, lambda j, i: ((T3, T4)[(i + j) % 2], (T2, T3)[(i + j) % 2]), 0, 360, [12, 12, 12, 11, 10, 8], baja=1, punta=lambda j, i: (K3, T1, M1)[(i*2 + j) % 3], dobla=-.03)
    for i in range(9): g = 40*i; o, n = fm(g, .90); m.mechon(o - n*.012, uni(d + n*.42), .100, .030, .015, (K3, K2)[i % 2], K1, arriba=n, dobla=-n*.35, quilla=.3)                                  # pompón de la corva
    m.pieza('Canilla' + l, R, 'Muslo' + l); fr = uni(V(0, 0, 1) - e*e[2]); rc = lambda t: float(np.interp(t, (-.03, .06, .2, .7, .92, 1.0), (.050, .064, .050, .043, .052, .046))); m.hueso(R - e*.005, K, [(t, rc(t), rc(t)*1.08, rc(t)*1.05) for t in (0, .06, .2, .7, .92, 1)], lambda u, k, c, n: S2 if np.dot(n, fr) > .2 else mz(S1, S2, .3), 'Piel', n=10); fc = alrededor(R, K, fr, lambda g, t: rc(t)*1.05)
    for i in range(13):                                                                                                # escudetes de adelante, encajados como tejas
        t = .03 + .074*i; w = 34 + 3*(i % 2); placa(m, fc, [(-w, t), (w, t), (w*.86, t + .070), (0, t + .086), (-w*.86, t + .070)], du=34, dv=.1, grosor=.010, alza=.0055, col=(lambda u, v, p, n, dd, i=i: S0 if i % 2 else mz(S0, S1, .6)), mat='Piel', esc=(.0008, LC), cara_interior=False, canto=S2, jit=.04)
    for i in range(18): g = az.choice((-1, 1))*az.uniform(70, 150); p, n = fc(g, az.uniform(.08, .95)); m.gema(p, n, .0095, .004, mz(S1, S2, az.random()), 'Piel', n=6)
    greba(m, sg, l, R, K, fr, rc); espolon(m, sg, l, R, K, fr, rc); pie_(m, l, sg, K, G)
def greba(m, sg, l, R, K, fr, rc):
    e = K - R; LC = np.linalg.norm(e); f = alrededor(R, K, fr, lambda g, t: rc(max(.12, min(.8, t))) + .030 + .012*gau(t, .16, .13)*math.cos(math.radians(g)) - .004*gau(t, .75, .2)); es = (.0014, LC)
    bo = linea([(-66, .16, 1), (-40, .02), (0, -.075), (40, .02), (66, .16, 1), (74, .45), (62, .80, 1), (30, .86), (0, .885), (-30, .86), (-62, .80, 1), (-74, .45)], cerrada=True, n=3)
    placa(m, f, bo, du=20, dv=.10, grosor=.014, col=bronce(.52, .12), esc=es, jit=.02, dentro=L3, canto=B0, mat_dentro='Pelo'); ribete(m, f, bo, .0080, B0, cerrada=True, alza=.001, esc=es, paso=.045)
    bisel(m, f, linea([(0, .20, 1), (17, .32), (14, .60), (0, .82, 1), (-14, .60), (-17, .32)], cerrada=True, n=4), [(0, 0), (.007, .013), (.016, .017)], 12, .12, bronce(.66, 0, 0), esc=es, jit=.012)          # la canilla
    for s_ in (1, -1): ribete(m, f, linea([(s_*24, .30), (s_*40, .42), (s_*44, .58), (s_*34, .72), (s_*22, .78)], n=4), .0058, B1, alza=.003, r2=.0030, n=5, esc=es)
    p, n = f(0, .055); u = uni(-uni(e) - n*np.dot(-uni(e), n)); s = np.cross(u, n); c = p + n*.010; disco(m, c, n, .036, .010, O2, n=14, col_canto=O0)                                                    # un sol en la rodillera
    for i in range(12): a = 2*math.pi*i/12; dd = s*math.sin(a) + u*math.cos(a); m.mechon(c + dd*.022, dd, .036 if i % 2 == 0 else .024, .0095, .008, O1, O0, arriba=n, mat='Metal', quilla=.4, perfil=((0, 1), (1, 0)))
    m.gema(c + n*.006, n, .017, .012, R1, 'Piel', n=8)
    for t in (.30, .66):                                                                                             # correas
        q = [f(g, t) for g in np.linspace(70, 290, 9)]; q = [(R + e*t + uni((p - (R + e*t)))*(rc(t) + .012), n) for p, n in q]; ee = uni(e); m.loft([np.array([p + ee*.014 - n*.004, p + ee*.011 + n*.008, p - ee*.011 + n*.008, p - ee*.014 - n*.004]) for p, n in q], L1, jit=.05)
def espolon(m, sg, l, R, K, fr, rc):
    """Navaja de acero atada sobre el espolón: por dentro y hacia atrás, con vendas."""
    e = K - R; ee = uni(e); s_in = V(-sg, 0, 0); o = R + e*.60; b = uni(-fr*1.0 + s_in*.38 + V(0, .10, 0))
    for i, t in enumerate((.50, .55, .60, .65, .70)): q = lambda x, r: ovalo(R + e*x, X, fr, r, r*1.06, n=11, p=2.1, fase=.5 + .31*i); m.loft([q(t - .034, rc(t)), q(t - .018, rc(t) + .013), q(t + .018, rc(t) + .013), q(t + .034, rc(t))], (W1, W2, C2, W1, W2)[i] if l == 'D' else (L1, L2, L1, L2, L1)[i], jit=.05)
    m.loft([ovalo(o + b*z, uni(np.cross(b, ee)), ee, r, r*1.1, n=9, p=2.1, fase=.5) for z, r in ((.030, .034), (.060, .031), (.078, .026), (.086, .018))], lambda u, k, c, n: B1 if u > .5 else B2, 'Metal', jit=.03)
    P = [o + b*z + V(0, 1, 0)*h for z, h in ((.070, 0), (.110, .008), (.155, .030), (.195, .066), (.222, .112))]; w = (.020, .021, .0185, .0125, .001); secs = []; sd = uni(np.cross(b, V(0, 1, 0)))
    for i, p in enumerate(P): t = uni(P[min(4, i + 1)] - P[max(0, i - 1)]); u = uni(np.cross(sd, t)); secs.append(np.array([p + u*w[i], p + sd*w[i]*.42, p - u*w[i]*1.05, p - sd*w[i]*.42]))
    m.loft(secs, lambda u, k, c, n: A0 if k in (0, 3) else A1, 'Metal', jit=.02)
def pie_(m, l, sg, K, G):
    m.pieza('Pie' + l, K, 'Canilla' + l); q = lambda y, z, a, b: ovalo(V(K[0], y, z), X, Z, a, b, n=10, p=2.2, fase=.5); m.loft([q(K[1] + .035, K[2] - .012, .046, .048), q(K[1] + .004, K[2] + .002, .056, .060), q(.074, K[2] + .034, .062, .076), q(.034, K[2] + .050, .066, .086), q(.012, K[2] + .050, .052, .068)], lambda u, k, c, n: mz(S1, S2, .3 + .4*(n[1] < 0)), 'Piel', jit=.04)
    def dedo(p, d, L, r, garra=.105, k=3):
        s, n = marco(d, Y); q = lambda t, z, f: ovalo(p + d*L*t + Y*z, s, n, r*f, r*f*.92, r*f*.78, n=8, p=2.2, fase=.5); m.loft([q(-.05, .004, .84), q(.10, .010, 1.02), q(.28, .008, .90), q(.42, .016, 1.10), q(.62, .008, .88), q(.76, .013, 1.02), q(.92, .004, .84), q(1.0, .002, .70)], lambda u, k, c, nn: S1 if nn[1] > .3 else mz(S1, S2, .5) if nn[1] > -.3 else S2, 'Piel', jit=.04)
        for i in range(k*2 + 1): t = .08 + .86*i/(k*2); m.caja(p + d*L*t + Y*(.008 + r*.90), s, Y, d, (r*.66, .0050, L*.052), S0, 'Piel', b=.5, jit=.04)                                    # escudetes
        secs = []; P_ = [p + d*L*.94 + Y*.012, p + d*(L + garra*.42) + Y*.022, p + d*(L + garra*.80) + Y*.008, p + d*(L + garra) - Y*.018]
        for i, w in enumerate((r*.66, r*.60, r*.36, .001)): secs.append(ovalo(P_[i], s, Y, w*.82, w*1.0, w*.74, n=7, p=2.1, fase=.5))
        m.loft(secs, [U1, U0, U1], 'Piel', jit=.03, jit_p=.02)
    dedo(V(K[0], .042, K[2] - .004), uni(V(-sg*.16, 0, -1)), .105, .032, .080, 2); m.pieza('Garra' + l, G, 'Pie' + l)
    for a, L in ((-34, .165), (1, .205), (36, .170)): dedo(V(K[0], .040, K[2] + .066), polar(sg*a + sg*7), L, .038, .105)
    if sg > 0:                                                                                                         # la anilla de la granja: nº 300
        m.en('Canilla' + l); H, R_ = K, CORVA*V(sg, 1, 1); e = K - R_; fr = uni(V(0, 0, 1) - uni(e)*uni(e)[2]); f = alrededor(R_, K, fr, lambda g, t: .066); o = R_ + e*.930; ee = uni(e); s = uni(np.cross(ee, fr)); m.loft([ovalo(o + ee*z, s, fr, r, r, n=14, p=2.05, fase=.5) for z, r in ((-.026, .058), (-.022, .066), (.022, .066), (.026, .058))], lambda u, k, c, n: A1 if .2 < u < .8 else A0, 'Metal', jit=.02)
        numero(m, lambda x, y: (o + (fr*math.cos(x/.066) - s*math.sin(x/.066))*.0672 + ee*-y, fr*math.cos(x/.066) - s*math.sin(x/.066)), '300', .030, U1)
def numero(m, f, txt, h, col, mat='Pelo', sep=.80, gr=.17):
    """Cifras y letras de trazo sobre una superficie: f(x, y) -> (punto, normal)."""
    TR = {'3': [[(-.28, .40), (0, .5), (.28, .36), (.24, .12), (0, .02), (.28, -.10), (.28, -.36), (0, -.5), (-.28, -.40)]], '0': [[(0, .5), (.28, .3), (.28, -.3), (0, -.5), (-.28, -.3), (-.28, .3), (0, .5)]], 'P': [[(-.26, -.5), (-.26, .5), (.12, .5), (.28, .34), (.28, .14), (.12, 0), (-.26, 0)]], 'A': [[(-.32, -.5), (0, .5), (.32, -.5)], [(-.18, -.12), (.18, -.12)]], "'": [[(-.06, .62), (.10, .80)]]}
    x = -(len(txt) - 1)/2*h*sep
    for c in txt:
        for L in TR[c]: ribete(m, f, [(x + a*h, b*h) for a, b in L], h*gr*.5, col, mat, n=4, alza=0, aplana=.5, jit=0)
        x += h*sep
def patas(m):
    pierna(m, 1); pierna(m, -1); mover(m, [n + l for n in ('Muslo', 'Canilla', 'Pie', 'Garra') for l in 'DI'], V(0, -SUBE, 0))
def mover(m, nombres, d):
    for n in nombres:
        q = m.piezas[n]; q['pivote'] = q['pivote'] + d
        for f in q['caras']: f[0] = f[0] + d


# ------------------------------------------------------------------------------ cola: dos hoces largas, seis medianas, seis cortas y un abanico, verde tornasol
def curva_en(P0, L, a0, a1, lado=0.0, abre=0.0, n=33, pot=1.0):
    """Línea que nace en P0 hacia atrás con a0 grados sobre el horizonte y va cayendo hasta a1; abre: cuánto se va hacia el lado."""
    p = np.asarray(P0, float).copy(); Q = [p.copy()]
    for i in range(n - 1): u = (i + .5)/(n - 1); a = math.radians(a0 + (a1 - a0)*u**pot); d = uni(V(lado + abre*u, math.sin(a), -math.cos(a))); p = p + d*L/(n - 1); Q.append(p.copy())
    return np.array(Q)
def hoz(m, nom, padre, C_, n0, w, forma, col, huesos, grosor=.010, K=15, raquis=None, sierra=.05, sesgo=.80, az=None):
    """Pluma larga y curva: una sola malla que se dobla suave entre `huesos` tramos (nom0, nom1, ...). C_: su línea del medio."""
    az = az or random.Random(3); S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]); S /= S[-1]; en = lambda u: np.array([np.interp(u, S, C_[:, k]) for k in range(3)]); fo = lambda u: float(np.interp(u, [q[0] for q in forma], [q[1] for q in forma])); n0 = np.asarray(n0, float)
    tg = lambda u: uni(en(min(1, u + .02)) - en(max(0, u - .02))); us = [i/(K - 1) for i in range(K)]; secs = []
    for i, u in enumerate(us):
        d = tg(u); n = uni(n0 - d*np.dot(n0, d)); s = np.cross(n, d); c = en(u); g = max(.02, fo(u))*(1 + (sierra*(-1)**i if 0 < i < K - 1 else 0)); h = min(1, fo(u)*2)*grosor; secs.append(np.array([c - s*w*g, c - s*w*g*.45 + n*h*.7, c + n*h*1.2, c + s*w*g*.45*sesgo + n*h*.7, c + s*w*g*sesgo, c - n*h]))
    pa = padre
    for j in range(huesos): m.pieza(f'{nom}{j}', en(j/huesos), pa); pa = f'{nom}{j}'
    m.en(nom + '0'); xs = [-.72, -.22, .22, .72, .5, -.5]; m.loft(secs, lambda t, k, c, nn: col(t, xs[k] if k >= 0 else 0, 1 if k in (0, 1, 2, 3) else -1), 'Pelo', jit=.05, jit_p=.05)
    if raquis is not None:
        for sg in (1, -1): m.tubo([en(u) + uni(n0 - tg(u)*np.dot(n0, tg(u)))*sg*grosor*1.1*min(1, fo(u)*2) for u in us[:-1]], [mz(.0100, .0035, u) for u in us[:-1]], raquis, 'Pelo', n=4, jit=.02)
    B = [f'{nom}{j}' for j in range(huesos)]
    def pesos(P, C_=C_, S=S, B=B):
        d = np.linalg.norm(P[:, None] - V(0, ALTO[0], 0) - C_[None], axis=2); u = S[d.argmin(1)]*len(B); w = np.zeros((len(P), len(B)))
        for j in range(len(B)): w[:, j] = np.clip(1 - np.abs(u - (j + .5)), 0, 1)
        w[:, 0] += np.clip(.5 - u, 0, 1); w[:, -1] += np.clip(u - (len(B) - .5), 0, 1); return B, w
    m.blandas[nom + '0'] = pesos; return en(1.0)
def tornasol(i, base=0.0):
    def f(u, x, lado):
        k = .5 + .5*math.sin(u*7.5 + i*1.9 + x*1.6); c = mz(T4, T3, .35 + .5*k); c = mz(c, T2, .85*suave((abs(x) - .3)/.4)*(.35 + .65*k)); c = mz(c, T1, .75*suave((k - .62)/.3)*(abs(x) > .5)); c = mz(c, T5, .55*suave((.30 - k)/.25)*(x < 0)); return c if lado > 0 else mz(c, T4, .45)
    return f
HOCES, PUNTAS_H = {}, {}
F_HOZ = ((0, .16), (.08, .34), (.22, .72), (.42, 1.0), (.62, .98), (.80, .76), (.92, .42), (1, .02))
def cola(m):
    m.pieza('Cola', (0, 1.000, -.200), 'Cadera'); HOCES.clear(); PUNTAS_H.clear(); az = random.Random(41)
    m.loft([ovalo(V(0, y, z), X, uni(V(0, 1, .9)), a, b, n=12, p=2.2, fase=.5) for y, z, a, b in ((.955, -.150, .150, .120), (1.000, -.215, .150, .120), (1.055, -.290, .120, .098), (1.100, -.345, .078, .066), (1.125, -.380, .030, .026))], lambda u, k, c, n: mz(T4, M4, .4), jit=.05)
    fr = superficie(lambda g, t: mz(V(0, .985, -.190), V(0, 1.120, -.365), t) + (X*math.sin(math.radians(g)) + uni(V(0, 1, .9))*math.cos(math.radians(g))*.82)*mz(.150, .070, t), lambda g, t: mz(V(0, .985, -.190), V(0, 1.120, -.365), t))
    tejas(m, fr, (.02, .25, .48, .70), .150, .046, .018, lambda j, i: ((M2, M3, T3, T4)[j], (M1, M2, T2, T3)[j]), 0, 360, [12, 11, 10, 8], baja=1, punta=lambda j, i: (K2, T1, T1, T0)[j] if i % 2 else (M2, T2, T5, T2)[j], dobla=.10)
    def pon(nom, *a, **k): HOCES[nom] = a[4]; PUNTAS_H[nom] = hoz(m, nom, 'Cola', a[0], a[1], a[2], F_HOZ, a[3], a[4], raquis=T1, az=az, **k)
    for sg, l in ((1, 'D'), (-1, 'I')):
        no = lambda h, b=-.55: V(sg*.80, .10 + h, b)
        pon(f'Hoz{l}', curva_en(V(sg*.030, 1.105, -.330), 1.72 if sg > 0 else 1.60, 72, -84, sg*.05, sg*.26, pot=.92), no(.0), .078, tornasol(0 if sg > 0 else 1), 5, K=19, grosor=.013)
        for i, (L, a0, a1, la, ab, w, h) in enumerate(((1.32, 60, -84, .15, .32, .068, 4), (1.10, 46, -86, .26, .40, .062, 4), (.86, 28, -84, .36, .42, .054, 3), (.72, 16, -80, .44, .44, .050, 3))): pon(f'Men{l}{i}', curva_en(V(sg*(.045 + .014*i), 1.090 - .016*i, -.315 + .010*i), L*(1 + .05*az.uniform(-1, 1)), a0, a1, sg*la, sg*ab), no(.08*i, -.50), w, tornasol(2 + i*2 + (sg > 0)), h)
        for i in range(4):                                                                                             # abanico de timoneras: rectas y anchas, por debajo
            a = math.radians(58 - 15*i); d = uni(V(sg*(.12 + .13*i), math.sin(a), -math.cos(a))); A = V(sg*(.018 + .018*i), 1.085 - .012*i, -.320); n = f'Tim{l}{i}'; m.pieza(n, A, 'Cola'); nn = uni(V(sg*.75, .30, -.50)); pluma(m, A, d, nn, .60 - .035*i, .072, tornasol(9 + i), curva_=-.10*0 - .06, raquis=T2, tajos=((.82, .35),) if i % 2 else (), forma=((0, .20), (.12, .50), (.36, .90), (.62, 1.0), (.84, .92), (.95, .60), (1, .10)))
        for i in range(5):                                                                                             # caireles: lluvia de oro sobre las caderas
            g = 112 + 13*i; d = polar(sg*g); A = P_C(sg*g, .985, .012); n = f'Cai{l}{i}'; m.pieza(n, A, 'Cadera'); s = uni(np.cross(Y, d))
            for k, (dg, L) in enumerate(((-4.5, .40), (4.5, .46), (0, .34))): q = P_C(sg*g + dg, .990 + .012*k, .016 + .008*k); pluma(m, q, uni(-Y + d*(.34 + .05*k) + s*sg*.06), d, L*(1 + .08*az.uniform(-1, 1)), .036, lambda u, x, lado: (K1 if abs(x) > .5 else mz(K2, K3, .5) if u < .8 else K2) if lado > 0 else K4, curva_=-.20, grosor=.009, forma=((0, .5), (.15, .85), (.4, 1), (.7, .62), (.9, .28), (1, .02)), us=(0, .16, .36, .58, .80, 1.0))


# ------------------------------------------------------------------------------ la capa: paño de verdad, con greca, remiendo de mantel y un tajo para la cola
FC_, CC_, CORTE = 13, 14, (7, 5); LARGO_C = 1.300; CAPA = {}; FHC, CHC = (0, 2, 4, 6, 8, 10, 12), (0, 2, 4, 6, 7, 9, 11, 13)
U_C = [i/12 for i in range(7)] + [i/12 for i in range(6, 13)]                                                           # a lo ancho: la 6 y la 7 son la misma en el medio
ALTO = [0.0]                                                                                                           # cuánto se subió ya todo el cuerpo (las patas se alargan al final)
def agarre_capa(): return np.array([P_T(100 + 160*u, 1.632 + .030*math.sin(math.pi*u), .100 + .018*math.cos(u*2*math.pi*6)) for u in U_C]) + V(0, ALTO[0], 0)
def plano_capa(): return [[((u - .5)*(1.42 + .50*(f/(FC_ - 1))**.8), -LARGO_C*f/(FC_ - 1)) for u in U_C] for f in range(FC_)]
def choques_capa(P, W, pos):
    """Lo que la capa no puede atravesar: espalda, caderas, faldar, hombros y la base de la cola."""
    T, t0, K, k0 = W['Torso'], pos['Torso'], W['Cadera'], pos['Cadera']; S_ = V(0, ALTO[0], 0); a = lambda R, x, pv, c: x + R @ (np.asarray(c, float) + S_ - pv); Q = [elipsoide(a(T, t0, P['Torso'], V(0, 1.44, .030)), T, V(.480, .420, .405)), elipsoide(a(T, t0, P['Torso'], V(0, 1.10, .000)), T, V(.340, .300, .315)), elipsoide(a(K, k0, P['Cadera'], V(0, .86, -.010)), K, V(.330, .230, .315)), elipsoide(a(K, k0, P['Cadera'], V(0, .64, -.010)), K, V(.370, .200, .345))]
    if 'Cola' in W: R, r = W['Cola'], pos['Cola']; Q.append(capsula(a(R, r, P['Cola'], V(0, 1.00, -.20)), a(R, r, P['Cola'], V(0, 1.15, -.46)), .165, .110))
    for l in 'DI':
        if 'Brazo' + l in W: Q.append(capsula(pos['Brazo' + l], pos['Antebrazo' + l], .205, .120))
        if 'Muslo' + l in W: Q.append(capsula(pos['Muslo' + l], pos['Canilla' + l], .180, .110)); Q.append(capsula(pos['Canilla' + l], pos['Pie' + l], .100, .085))
    return Q
def molde_capa(m):
    import tempfile, hashlib
    P = {n: m.piezas[n]['pivote'] for n in m.orden}; I_ = np.eye(3); W = {n: I_ for n in P if n[:-1] not in ('Brazo',)}; ag = agarre_capa(); cl = hashlib.md5(repr((ag.round(4).tolist(), plano_capa(), LARGO_C, CORTE, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pano.py')).read(), 7)).encode()).hexdigest()[:12]; f = os.path.join(tempfile.gettempdir(), f'capa_{cl}.npy')
    p = Pano(plano_capa(), gravedad=9.8, aire=2.2, doblez=.10, roce=.30, corte=CORTE)
    if os.path.exists(f): x = np.load(f)
    else:
        k = [[ag[c] + V(0, -LARGO_C*q/(FC_ - 1)*.94, -.16 - .10*q/(FC_ - 1)) + V((U_C[c] - .5)*.5*q/(FC_ - 1), 0, 0) + V((c >= 7)*.02 - (c < 7)*.02, 0, 0)*(q >= CORTE[1] and c in (6, 7)) for c in range(CC_)] for q in range(FC_)]; p.poner(np.array(k)); ch = choques_capa(P, W, P)
        for i in range(1100): p.paso(ag, ch, 1/240, V(.10*math.sin(i*.011), 0, -.9 if i < 500 else .15))
        x = p.x.reshape(FC_, CC_, 3).astype(float).copy(); np.save(f, x)
    p.poner(x); return x, p.marcos(FHC, CHC)
def malla_fina(x, k=4):
    """La grilla de la tela afinada k veces, cada mitad por su lado; devuelve f(u, v) -> punto, con u de 0 a 1 (medio en .5) y v de 0 a 1."""
    from scipy.interpolate import RectBivariateSpline as RB
    v = np.linspace(0, 1, FC_); A = [RB(v, np.linspace(0, .5, 7), x[:, :7, i], kx=3, ky=3, s=0) for i in range(3)]; B = [RB(v, np.linspace(.5, 1, 7), x[:, 7:, i], kx=3, ky=3, s=0) for i in range(3)]
    return lambda u, w: np.array([float(q(w, u)[0, 0]) for q in (A if u <= .5 else B)])
def capa(m):
    placa_ = placas.placa
    x, M0 = molde_capa(m); pt = malla_fina(x); CAPA['malla'], CAPA['marcos'] = x, M0; ag = agarre_capa(); eje_ = lambda u, v: V(0, min(1.45, max(.4, pt(u, v)[1])), 0)
    # la forma grande sale de la tela simulada; los pliegues finos van tallados encima y se mueven con ella
    def g0(u, v):
        v_ = min(.9995, max(.0005, v)); u_ = min(.9995, max(.0005, u)); e = 2e-3; lim = (lambda q: min(.4999, q)) if u_ <= .5 else (lambda q: max(.5001, q)); a = pt(u_, v_); du = pt(lim(u_ + e) if u_ <= .5 else min(1, u_ + e), v_) - pt(max(0, u_ - e) if u_ <= .5 else lim(u_ - e), v_); dv = pt(u_, min(1, v_ + e)) - pt(u_, max(0, v_ - e)); return a, uni(np.cross(dv, du))
    q, nq = g0(.3, .3); vo = 1 if np.dot(nq, q - V(0, q[1], 0)) > 0 else -1; memo = {}
    def pliegue(u, v):
        """De -1 (fondo) a 1 (lomo): siete pliegues hondos que nacen fruncidos en los hombros y se abren hacia abajo, ninguno igual al otro."""
        w = u + .010*math.sin(v*5 + 1.2) + .012*math.sin(u*19)*v; h = .74*math.cos(2*math.pi*7.0*w + .6) + .26*math.cos(2*math.pi*12.0*w + 2.0 + 1.6*v); return math.copysign(abs(h)**.80, h)
    def g1(u, v):
        k = (round(u, 5), round(v, 5))
        if k not in memo: a, n = g0(u, v); memo[k] = a + n*vo*(.008 + .034*suave(v*1.25))*(pliegue(u, v) + .75)
        return memo[k]
    def f(u, v):
        e = 6e-3; iz = u <= .5; u0, u1 = (max(0, u - e), min(.5, u + e)) if iz else (max(.50001, u - e), min(1, u + e)); v0, v1 = max(0, v - e), min(1, v + e); n = uni(np.cross(g1(u, v1) - g1(u, v0), g1(u1, v) - g1(u0, v)))*vo; return g1(u, v), n
    m.pieza('Capa', ag[3], 'Pecho'); m.pieza('CapaI', ag[-4], 'Pecho'); ES = (1.20, LARGO_C); fi = f; f = lambda u, v: fi(u, v) if f.iz else fi(max(u, .50001), v); f.iz = True
    def placa(m, f_, borde, huecos=(), **k):                                                                           # lo que cruza el medio se reparte entre las dos
        R_ = region(borde, huecos)
        for n, a, b, iz in (('Capa', -.01, .5, True), ('CapaI', .5, 1.01, False)):
            q = R_.intersection(region([(a, -.01), (b, -.01), (b, 1.01), (a, 1.01)]))
            for z in ([q] if q.geom_type == 'Polygon' else getattr(q, 'geoms', [])):
                if z.geom_type == 'Polygon' and z.area > 1e-9: m.en(n); f.iz = iz; placa_(m, f, z, **k)
        m.en('Capa'); f.iz = True
    # ruedo gastado y con mordiscos; el tajo de la cola va por el medio
    hem = [(0, .955), (.035, .985), (.075, .962), (.10, .99), (.155, .972), (.175, .930), (.20, .982), (.255, .995), (.30, .975), (.345, .992), (.375, .948), (.395, .990), (.45, .978), (.4915, .965)]; hem2 = [(.5085, .985), (.55, .966), (.585, .992), (.62, .970), (.635, .905), (.655, .972), (.705, .990), (.75, .968), (.79, .994), (.835, .975), (.86, .940), (.885, .985), (.935, .965), (1, .950)]
    v0 = (CORTE[1] - .55)/(FC_ - 1); BO = [(0, 0), *hem, (.4915, v0 + .02), (.5, v0), (.5085, v0 + .02), *hem2, (1, 0)]; HU = [[(.232 + .010*math.cos(a), .80 + .014*math.sin(a)*1.0) for a in np.linspace(0, 2*math.pi, 7)[:-1]], [(.79 + .008*math.cos(a), .700 + .011*math.sin(a)) for a in np.linspace(.3, 2*math.pi + .3, 6)[:-1]]]
    Q1, Q2, Q3, Q4 = (rgb(c) for c in ('#e0303a', '#b31c2d', '#77101f', '#450813'))
    def col(u, v, p, n, d): k = pliegue(u, v)*.5 + .5; c = mz(Q4, Q3, k/.35) if k < .35 else mz(Q3, Q2, (k - .35)/.30) if k < .65 else mz(Q2, Q1, (k - .65)/.35); c = mz(c, Q3, .30*suave((v - .60)/.4)); return mz(c, rgb('#7a4a34'), .55*suave((v - .90)/.10))                                      # polvo del camino en el ruedo
    placa(m, f, BO, HU, du=1/50, dv=1/24, grosor=.014, col=col, mat='Pelo', dentro=lambda u, v, p, n, d: mz(Q4, Q3, .30 + .5*(.5 - .5*pliegue(u, v))), canto=Q2, jit=.030)
    # greca bordada en oro: dos hilos y la escalera entre ellos
    o_ = lambda u, v, p, n, d: O1 if (int(u*60) + int(v*60)) % 3 else O2
    for a, b in ((.018, .482), (.518, .982)):
        for y, w in ((.918, .013), (.812, .013)): placa(m, f, franja([(a, y), (b, y)], w, esc=ES), HU, du=1/50, dv=.2, grosor=.006, alza=.0075, col=o_, mat='Metal', esc=ES, cara_interior=False)
        n_ = 7; W_ = (b - a)/n_; H_ = .066; y1 = .898
        for i in range(n_): x0 = a + W_*(i + .06); k = W_*.88; placa(m, f, franja([(x0, y1 - .004), (x0, y1 - H_), (x0 + k*.86, y1 - H_), (x0 + k*.86, y1 - H_*.28), (x0 + k*.42, y1 - H_*.28), (x0 + k*.42, y1 - H_*.60)], .0125, True, ES), HU, du=1/50, dv=.2, grosor=.006, alza=.0075, col=o_, mat='Metal', esc=ES, cara_interior=False)
    for u in (.018, .982): placa(m, f, franja([(u, .03), (u, .925)], .013, esc=ES), du=.2, dv=1/34, grosor=.006, alza=.0075, col=o_, mat='Metal', esc=ES, cara_interior=False)
    # el emblema en la espalda: la pata de gallina dentro de un sol
    cu, cv = .5, .205; e2 = lambda x, y: (cu + x/ES[0]*1.0, cv - y/ES[1])
    for i in range(20): a = 2*math.pi*i/20; L = .172 if i % 2 == 0 else .150; w = .0135; q = lambda r, h: e2(math.sin(a)*r + math.cos(a)*h, math.cos(a)*r - math.sin(a)*h); placa(m, f, [q(.126, -w), q(.126, w), q(L, 0)], du=1/36, dv=1/34, grosor=.006, alza=.0075, col=O1 if i % 2 == 0 else O2, mat='Metal', esc=ES, cara_interior=False)
    aro_ = lambda r0, r1: region([e2(r1*math.sin(a), r1*math.cos(a)) for a in np.linspace(0, 2*math.pi, 29)[:-1]], [[e2(r0*math.sin(a), r0*math.cos(a)) for a in np.linspace(0, 2*math.pi, 29)[:-1]]]); placa(m, f, aro_(.106, .118), du=1/36, dv=1/34, grosor=.006, alza=.0075, col=O1, mat='Metal', esc=ES, cara_interior=False)
    for L_ in PATA: placa(m, f, [e2(x*.34, y*.34 - .008) for x, y in L_], du=1/36, dv=1/34, grosor=.007, alza=.008, col=o_, mat='Metal', esc=ES, cara_interior=False)
    # remiendo de mantel a cuadros, cosido a mano
    rm = [(.655, .515), (.765, .500), (.775, .610), (.668, .622)]; placa(m, f, rm, du=.0185, dv=.0171, grosor=.007, alza=.0085, col=lambda u, v, p, n, d: (W0 if (int(u/.0185) + int(v/.0171)) % 2 else rgb('#3f7fb8')), mat='Pelo', esc=ES, cara_interior=False, jit=.03)
    for a, b in zip(rm, rm[1:] + rm[:1]):
        for k in range(7): t_ = (k + .5)/7; q, n = f(mz(a[0], b[0], t_), mz(a[1], b[1], t_)); z, _ = f(mz(a[0], .715, .12) if False else mz(mz(a[0], b[0], t_), .715, .1), mz(mz(a[1], b[1], t_), .562, .1)); costura(m, [(q + n*.017, n, z - q)], .0125, .0042, W1)
    for a, b in (((.30, .55), (.345, .70)), ((.88, .42), (.862, .55))):                                               # tajos zurcidos
        for k in range(8): t_ = (k + .5)/8; q, n = f(mz(a[0], b[0], t_), mz(a[1], b[1], t_)); z, _ = f(mz(a[0], b[0], t_) + .01, mz(a[1], b[1], t_) + .002*(-1)**k*6); costura(m, [(q + n*.015, n, z - q)], .0125, .0038, W2)
        ribete(m, f, [a, b], .0045, C4, 'Pelo', n=4, alza=.013, esc=ES, paso=.05)
    B = [f'Capa{q}_{c}' for q in FHC for c in CHC]
    for (q, c), (p, R_) in M0.items(): m.pieza(f'Capa{q}_{c}', p, 'Pecho')
    def pesos(P_, iz, B=B):
        from scipy.spatial import cKDTree
        k_ = 'arbol' + str(iz)
        if k_ not in CAPA: G = [(u, v) for v in np.linspace(0, 1, 97) for u in (np.linspace(0, .5, 61) if iz else np.linspace(.50001, 1, 61))]; CAPA['uv' + str(iz)] = np.array(G); CAPA[k_] = cKDTree(np.array([g1(*q) for q in G]))
        uv = CAPA['uv' + str(iz)][CAPA[k_].query(P_ - V(0, ALTO[0], 0))[1]]; w = np.zeros((len(P_), len(B))); fi = uv[:, 1]*(FC_ - 1); co = uv[:, 0]*12 + (0 if iz else 1)
        fh, ch = np.array(FHC, float), np.array(CHC, float); i = np.clip(np.searchsorted(fh, fi, 'right') - 1, 0, len(fh) - 2); j = np.clip(np.searchsorted(ch, co, 'right') - 1, 0 if iz else 4, 2 if iz else len(ch) - 2); a = np.clip((fi - fh[i])/(fh[i + 1] - fh[i]), 0, 1); b = np.clip((co - ch[j])/(ch[j + 1] - ch[j]), 0, 1); n = np.arange(len(P_)); K = len(CHC)
        for di, dj, z in ((0, 0, (1 - a)*(1 - b)), (0, 1, (1 - a)*b), (1, 0, a*(1 - b)), (1, 1, a*b)): w[n, (i + di)*K + j + dj] += z
        return B, w
    m.blandas['CapaI'] = lambda P_: pesos(P_, False)
    m.blandas['Capa'] = lambda P_: pesos(P_, True); m.en('Pecho')
    for sg in (1, -1):                                                                                                 # broches: dos soles que sujetan la capa
        p = ag[0 if sg > 0 else -1]; n = uni(p - V(0, p[1] - .12, -.02)); c = p + n*.018; u = uni(Y - n*n[1]); s = np.cross(u, n)
        for i in range(14): a = 2*math.pi*i/14; d = s*math.sin(a) + u*math.cos(a); m.mechon(c + d*.040, d, .040 if i % 2 == 0 else .026, .0125, .010, O2, O0, arriba=n, mat='Metal', quilla=.5, perfil=((0, 1), (1, 0)))
        disco(m, c, n, .052, .016, O1, n=18, col_canto=O0); aro(m, c + n*.015, n, .040, .0050, B3, n=18, n2=5); m.gema(c + n*.012, n, .027, .020, R1, 'Piel', n=8)

#   la pata de gallina que se lee como una lambda: dos dedos largos, el del medio más corto y el de atrás
def _dedo(a, b, w0, w1, un=.13):
    a, b = np.array(a, float), np.array(b, float); d = (b - a)/np.linalg.norm(b - a); s = np.array([-d[1], d[0]]); L = np.linalg.norm(b - a); q = lambda t, w: a + d*L*t + s*w
    return [tuple(q(0, w0*.8)), tuple(q(.26, w0)), tuple(q(.36, w0*.80)), tuple(q(.56, w1*1.18)), tuple(q(.68, w1*.86)), tuple(q(.86, w1*1.10)), tuple(q(1, w1*.5)), tuple(q(1 + un/L, 0)), tuple(q(1, -w1*.5)), tuple(q(.86, -w1*1.10)), tuple(q(.68, -w1*.86)), tuple(q(.56, -w1*1.18)), tuple(q(.36, -w0*.80)), tuple(q(.26, -w0)), tuple(q(0, -w0*.8))]
PATA = [_dedo((-.012, .150), (-.200, -.190), .046, .036, .062), _dedo((.012, .150), (.200, -.190), .046, .036, .062), _dedo((0, .075), (0, -.160), .026, .024, .050), _dedo((0, .120), (0, .215), .032, .024, .045)]


# ------------------------------------------------------------------------------ el escudo: por fuera la pata de gallina; por dentro, el dibujo de los pollitos
R_E = .520; C_E = V(.955, 1.500, -.118); EJE_E = (V(-1, 0, 0), V(0, 1, 0), V(0, 0, -1))                                  # derecha, arriba y afuera, mirándolo de frente
def f_escudo(k=0.0, dentro=False):
    ex, ey, n0 = EJE_E; z = lambda x, y: .150*(1 - min(1, math.hypot(x, y)/.445)**2.3); return superficie(lambda x, y: C_E + ex*x + ey*y + n0*(z(x, y) + k), lambda x, y: C_E + ex*x*.2 + ey*y*.2 - n0*(1.2 if not dentro else -1.2), 1e-3, 1e-3)
def escudo(m):
    m.pieza('Escudo', C_E, 'AntebrazoD'); f = f_escudo(); ex, ey, n0 = EJE_E; ci = lambda r, n=40, f0=0.0: [(r*math.cos(a), r*math.sin(a)) for a in (2*math.pi*(k + f0)/n for k in range(n))]
    muerde = lambda g: .050*math.sin(math.pi*(g - 30)/20)**.7*(1 - .32*abs(math.sin((g - 30)/20*math.pi*3))) if 30 < g < 50 else 0.0           # mordida del zorro en el canto
    po = lambda g, r: f(r*math.cos(math.radians(g)), r*math.sin(math.radians(g))); poi = lambda g, r: (lambda q: (q[0], q[1]))(po(g, r)); GR = 360/32
    aros = (0, .045, .105, .170, .235, .300, .370, .446); placa(m, po, [(0, .002), (360, .002), (360, .446), (0, .446)], grosor=.030, col=lambda g, r, p, n, d: mz(mz(C1, C2, .30 + .5*r/.45), C3, .6*suave((r - .34)/.10)), mat='Pelo', dentro=lambda g, r, p, n, d: mz(L2, L1, .3 + .5*((int(g/GR) + int(r*16)) % 2)), canto=False, mat_dentro='Pelo', jit=.035, corte=[[GR*i for i in range(33)], aros], dv=.06, du=GR)
    G2 = 360/48; bor = [(G2*i/4, .440) for i in range(193)] + [(G2*i/4, R_E - muerde(G2*i/4)) for i in range(192, -1, -1)]
    placa(m, po, bor, grosor=.034, col=lambda g, r, p, n, d: bronce(.50, .1)(g, r, p, n, .02 if .455 < r < .505 else 0), dentro=B3, canto=B0, alza=.006, jit=.02, corte=[[G2*i for i in range(49)], (.440, .458, .502, .540)], du=G2, dv=.02)
    ribete(m, po, [(G2*i/2, R_E - .004 - muerde(G2*i/2)) for i in range(96)], .0150, lambda u, k, c, n: B0 if n[1] - n[2] > .6 else B1, cerrada=False, alza=-.008, tapas=(False, False)); ribete(m, f, ci(.440, 44), .0085, O1, cerrada=True, alza=.008)
    for i in range(44):                                                                                                # trenza del ruedo
        a0, a1 = 2*math.pi*i/44, 2*math.pi*(i + .8)/44; g = math.degrees((a0 + a1)/2)
        if 26 < g < 54: continue
        q = [(.456*math.cos(a0), .456*math.sin(a0)), (.468*math.cos(a0 + .3*(a1 - a0)), .468*math.sin(a0 + .3*(a1 - a0))), (.488*math.cos(a1 - .3*(a1 - a0)), .488*math.sin(a1 - .3*(a1 - a0))), (.500*math.cos(a1), .500*math.sin(a1))]; ribete(m, f, q, .0068, O1 if i % 2 else O2, alza=.008, n=5)
    for i in range(24):                                                                                                # rayos hundidos en la laca
        a = 2*math.pi*(i + .5)/24; w = .040 if i % 2 else .026; q = lambda r, h: (r*math.cos(a) - h*math.sin(a), r*math.sin(a) + h*math.cos(a)); placa(m, f, [q(.300, -.006), q(.428, -w), q(.428, w), q(.300, .006)], du=.07, dv=.07, grosor=.004, alza=.0035, col=mz(C2, C3, .55) if i % 2 else mz(C1, K2, .22), mat='Pelo', cara_interior=False, jit=.03)
    ribete(m, f, ci(.292, 40), .0060, O1, cerrada=True, alza=.003); ribete(m, f, ci(.278, 40), .0032, O2, cerrada=True, alza=.003)
    for L_ in PATA: bisel(m, f, [(x*1.12, y*1.12 - .010) for x, y in L_], [(0, .001), (.010, .020), (.022, .026)], .20, .20, lambda u, v, p, n, d: O0 if n[1] - n[0]*.4 > .35 else O1 if n[1] > -.35 else O2, jit=.015)
    for a, b, c, d in ((-.30, .28, .10, -.10), (-.245, .325, .155, -.055), (-.180, .355, .200, -.005)):               # tres zarpazos
        L_ = linea([(a, b), (mz(a, c, .35) + .015, mz(b, d, .35) + .02), (mz(a, c, .7) + .012, mz(b, d, .7) + .012), (c, d)], n=5); ribete(m, f, L_, .0095, C4, 'Pelo', alza=.0035, aplana=.45, r2=.002, n=5); ribete(m, f, L_ + np.array([.006, .006]), .0040, W3, 'Pelo', alza=.006, r2=.001, n=4)
    for x, y in ((.30, -.24), (-.33, -.17), (.12, -.33), (.33, .06)): p, n = f(x, y); m.gema(p + n*.001, n, .020, .003, C4, 'Pelo', n=7); m.gema(p + n*.002, n, .011, .003, B3, 'Metal', n=6)                                                            # abolladuras
    p, n = f(-.235, -.300); d = uni(n + V(.35, .55, .1)); s, u = marco(d, Y); m.loft([np.array([p + d*z + (s*math.cos(a) + u*math.sin(a))*.0085 for a in (2*math.pi*k/6 for k in range(6))]) for z in (-.02, .10, .118)], S2, jit=.05); m.mechon(p + d*.112, uni(d + u*.5), .030, .006, .005, S1, S0, arriba=u); m.mechon(p + d*.112, uni(d - u*.3 + s*.3), .022, .005, .004, S1, S0, arriba=u)                    # una flecha quebrada
    # ---- por dentro
    g = f_escudo(-.030, True); m.pieza('Porpax', C_E, 'Escudo'); m.loft([np.array([C_E - n0*z + (Y*math.cos(a)*r + n0*math.sin(a)*r*.92) + X*x for a in (2*math.pi*k/12 for k in range(12))]) for x, r, z in ((-.052, .092, .005), (-.046, .100, .005), (.046, .098, .005), (.052, .090, .005))], lambda u, k, c, n: B1 if .2 < u < .8 else B2, 'Metal', (False, False), jit=.03, hueco=False); m.en('Escudo')        # la abrazadera del antebrazo
    for i, a in enumerate(np.linspace(0, 2*math.pi, 13)[:-1]): p, n = g(.405*math.cos(a), .405*math.sin(a)); aro(m, p + n*.012, uni(V(-math.sin(a)*-1, math.cos(a), 0)), .016, .0045, O2, n=10, n2=4)
    pts = []
    for a in np.linspace(0, 2*math.pi, 49): h = .5 - .5*math.cos(a*12); p, n = g((.405 - .050*h)*math.cos(a), (.405 - .050*h)*math.sin(a)); pts.append(p + n*(.014 + .010*h))
    m.tubo(pts, [.0070]*len(pts), C1, n=5)
    dibujo(m, g)
def dibujo(m, g):
    """El dibujo de los pollitos: su papá con el escudo, ellos en fila, un sol y «PAPA'», clavado por dentro del escudo."""
    o, nn = g(-.015, .222); s = uni(X - nn*nn[0]); u = np.cross(nn, s); u = u if u[1] > 0 else -u; f = superficie(lambda x, y: o + s*x + u*y + nn*(.026 + .16*max(0, abs(x) - .07)**1.4 + .30*max(0, -y - .09)*(x > .03)), lambda x, y: C_E - EJE_E[2]*-3); fx = lambda x, y: (lambda p, n: (p, n if np.dot(n, -EJE_E[2]) > 0 else -n))(*f(x, y)); pa = lambda L, c, h=.003: placa(m, fx, L, du=.06, dv=.06, grosor=.003, alza=.0035 + h, col=c, mat='Pelo', cara_interior=False, jit=.02); ra = lambda L, c, r=.0032: ribete(m, fx, L, r, c, 'Pelo', n=4, alza=.0045, jit=0)
    placa(m, fx, [(-.115, -.140), (.050, -.146), (.112, -.128), (.118, .138), (-.020, .146), (-.112, .139)], du=.055, dv=.055, grosor=.004, col=lambda x, y, p, n, d: mz(W0, W1, .15 + .3*(d < .012)), mat='Pelo', jit=.015); ci = lambda x, y, r, n=10: [(x + r*math.cos(a), y + r*math.sin(a)) for a in (2*math.pi*k/n for k in range(n))]
    pa(ci(.078, .100, .020), O1)
    for i in range(8): a = 2*math.pi*i/8; ra([(.078 + .026*math.cos(a), .100 + .026*math.sin(a)), (.078 + .038*math.cos(a), .100 + .038*math.sin(a))], O1)
    az_, ro, am, ne, na = rgb('#2f6fc0'), R1, rgb('#ffc928'), U1, rgb('#f07a1c'); pa([(-.040, -.040), (.022, -.044), (.030, .010), (.012, .036), (-.030, .034), (-.048, .004)], rgb('#a8482a')); pa(ci(-.010, .056, .025), rgb('#d8622c'), .004); pa([(-.030, .074), (-.026, .098), (-.014, .084), (-.006, .106), (.004, .084), (.016, .098), (.014, .072)], ro, .005); pa([(.012, .058), (.034, .050), (.012, .044)], na, .005)
    for x in (-.018, .000): pa(ci(x, .060, .0045, 6), ne, .007)
    pa(ci(-.056, -.006, .030, 12), ro, .006); ra([(-.066, -.020), (-.056, .010), (-.046, -.020)], O0, .003); ra([(.036, -.060), (.050, .070)], L0, .0035); pa([(.044, .066), (.051, .092), (.058, .064)], ne, .004)
    for x in (-.022, .006): ra([(x, -.042), (x, -.070), (x + .010, -.072)], na)
    for i, x in enumerate((-.090, -.050, -.010, .030, .070)): pa(ci(x, -.098, .0135, 8), am, .004); pa([(x - .012, -.094), (x - .010, -.082), (x, -.076), (x + .010, -.082), (x + .012, -.094)], W2, .006); pa([(x + .011, -.099), (x + .021, -.102), (x + .011, -.106)], na, .005); pa(ci(x + .004, -.098, .0028, 5), ne, .008); ra([(x - .003, -.112), (x - .003, -.120)], na, .002); ra([(x + .004, -.112), (x + .004, -.120)], na, .002)
    numero(m, lambda x, y: (lambda p, n: (p + n*.005, n))(*fx(x - .040, y + .122)), "PAPA'", .026, az_, gr=.15); p, n = fx(0, .134); m.gema(p + n*.008, n, .012, .010, R1, 'Piel', n=8)


# ------------------------------------------------------------------------------ la lanza, con la cola del zorro que atacó el gallinero
EJES = {}; PUNTA_L, REGATON = 1.50, -1.34
def lanza(m):
    W = MUNECA*V(-1, 1, 1); d, n, s = EJES_MANO['I']; G = W + d*.072 + n*.040; m.pieza('Lanza', G, 'ManoI'); EJES['Lanza'] = (Y.copy(), Z.copy(), X.copy(), G); a = Y; q = lambda z, r, k=8, f=.5: np.array([G + a*z + (X*math.cos(t) + Z*math.sin(t))*r for t in (2*math.pi*(i + f)/k for i in range(k))])
    m.loft([q(z, r) for z, r in ((-1.10, .018), (-.80, .0205), (-.16, .0215), (.16, .0215), (.60, .0205), (1.02, .0185))], lambda u, k, c, nn: mz(L0, L1, .25 + .5*(k % 3 == 0)), jit=.05)
    for i in range(12): z = -.150 + .0255*i; m.loft([q(z, .023), q(z + .004, .0285), q(z + .020, .0285), q(z + .024, .023)], C2 if i % 2 else C1, jit=.05)                                                                       # empuñadura de cuero rojo
    for z in (-1.085, -.62, -.175, .175, .56, .985): m.loft([q(z - .020, .020), q(z - .015, .0275), q(z + .015, .0275), q(z + .020, .020)], lambda u, k, c, nn: O1 if .2 < u < .8 else O2, 'Metal', jit=.03)
    m.loft([q(1.000, .021), q(1.020, .0310), q(1.050, .0300), q(1.105, .0230), q(1.150, .0170)], lambda u, k, c, nn: B1 if u < .5 else B2, 'Metal', jit=.03)
    for g in (0, 90, 180, 270): t = math.radians(g + 45); o = X*math.cos(t) + Z*math.sin(t); m.gema(G + a*1.040 + o*.030, o, .008, .006, O0, 'Metal', n=6)
    # hoja de laurel con nervio y filo de luz
    H = ((1.100, .016), (1.130, .046), (1.180, .066), (1.250, .070), (1.330, .056), (1.420, .031), (1.480, .011), (PUNTA_L, .001)); m.loft([np.array([G + a*z + X*w, G + a*z + X*w*.62 + Z*.0075, G + a*z + Z*.0165*min(1, w/.03), G + a*z - X*w*.62 + Z*.0075, G + a*z - X*w, G + a*z - X*w*.62 - Z*.0075, G + a*z - Z*.0165*min(1, w/.03), G + a*z + X*w*.62 - Z*.0075]) for z, w in H], lambda u, k, c, nn: A0 if k in (0, 3, 4, 7) else mz(A1, A0, .4) if k in (1, 6) else A1, 'Metal', jit=.02)
    for sz in (1, -1): m.tubo([G + a*1.13 + Z*sz*.017, G + a*1.26 + Z*sz*.0180, G + a*1.40 + Z*sz*.013], [.0055, .0050, .0020], O1, 'Metal', n=4)
    m.loft([np.array([G + a*z + (X*math.cos(t) + Z*math.sin(t))*r for t in (math.pi/2*(i + .5) for i in range(4))]) for z, r in ((-1.080, .022), (-1.110, .036), (-1.150, .037), (-1.240, .026), (REGATON, .001))], lambda u, k, c, nn: B1 if k % 2 else B2, 'Metal', jit=.03)     # regatón
    A = G + a*.955 + Z*.004                                                                                            # la cola del zorro: tres tramos de mechones
    m.pieza('Zorro0', A, 'Lanza'); m.loft([q(.940, .026), q(.946, .034), q(.966, .034), q(.972, .026)], C1, jit=.05); dz = uni(V(-.30, -1, -.10)); fz = [rgb(c) for c in ('#ff9a45', '#e2651f', '#a83f14', '#6b2610')]; az = random.Random(8); LZ = .150
    for j in range(3):
        o = A + dz*LZ*j; 
        if j: m.pieza(f'Zorro{j}', o, f'Zorro{j-1}')
        R_ = (.030, .062, .066)[j]; m.loft([ovalo(o + dz*LZ*t, X, uni(np.cross(dz, X)), r, r, n=8, p=2.1, fase=.5) for t, r in (((0, .014), (.35, .026), (1.0, .046)) if j == 0 else ((0, .046), (.5, .052), (1.0, .044)) if j == 1 else ((0, .044), (.4, .040), (.9, .012)))], fz[2], jit=.05); S, N = marco(dz, Z)
        for k in range((12, 20, 24)[j]):
            t = az.uniform(0, .95); g = az.uniform(0, 2*math.pi); oo = S*math.cos(g) + N*math.sin(g); bl = j == 2 and t > .30; c0, c1 = (W2, W0) if bl else ((fz[1], fz[0]) if az.random() < .6 else (fz[2], fz[1])); m.mechon(o + dz*LZ*t + oo*R_*.42, uni(dz + oo*(.52 - .15*t)), .125 if not bl else .135, .026, .018, c0, c1, arriba=oo, dobla=-oo*.30, quilla=.4)
    EJES['Zorro'] = A + dz*(LZ*3 + .06)
    for e, L in ((1, .30), (-1, .24)):                                                                                # dos cintas rojas
        n_ = 'CintaL' + ('D' if e > 0 else 'I'); B = G + a*.956 + X*e*.026; m.pieza(n_, B, 'Lanza'); dd = uni(V(e*.45, -1, .30)); s_ = uni(np.cross(dd, Z)); m.loft([np.array([B + dd*L*u + Z*.018*math.sin(u*7) + s_*w, B + dd*L*u + Z*(.018*math.sin(u*7) + .003), B + dd*L*u + Z*.018*math.sin(u*7) - s_*w, B + dd*L*u + Z*(.018*math.sin(u*7) - .003)]) for u, w in ((0, .008), (.2, .016), (.45, .018), (.7, .019), (.9, .021), (1.0, .010))], [C1, C2], jit=.04)


# ------------------------------------------------------------------------------ el cinturón de un general: espada, recluta y maíz
def espada(m):
    """Kopis de vaina roja: la empuñadura es una cabeza de gallo de oro."""
    A = V(.262, .985, .050); d = uni(V(.20, -.90, -.44)); n = uni(np.cross(d, V(0, 0, 1))); n = n if n[0] > 0 else -n; s = np.cross(n, d); s = s if s[2] > 0 else -s; q = lambda z, w, g, c=0.0: np.array([A + d*z + s*(c + w), A + d*z + s*(c + w*.55) + n*g, A + d*z + s*(c - w*.55) + n*g, A + d*z + s*(c - w), A + d*z + s*(c - w*.55) - n*g, A + d*z + s*(c + w*.55) - n*g]); m.pieza('Vaina', A, 'Cadera')
    m.loft([q(-.010, .038, .020), q(.05, .040, .021, .002), q(.20, .043, .021, .010), (q(.36, .046, .020, .010)), q(.48, .034, .017, -.004), q(.53, .012, .010, -.018)], lambda u, k, c, nn: mz(C2, C3, .3 + .4*(k % 2)), jit=.05)
    for z, w, c in ((.000, .043, 0), (.115, .045, .005), (.300, .049, .011)): m.loft([q(z - .014, w*.92, .021, c), q(z - .010, w*1.06, .026, c), q(z + .010, w*1.06, .026, c), q(z + .014, w*.92, .021, c)], lambda u, k, cc, nn: O1 if .2 < u < .8 else O2, 'Metal', jit=.03)
    m.loft([q(.455, .040, .021, -.001), q(.470, .041, .023, -.002), q(.530, .020, .016, -.016), q(.552, .006, .006, -.022)], lambda u, k, c, nn: O1, 'Metal', jit=.03)
    for z in (.165, .250): p = A + d*z + n*.0235 + s*.008; m.gema(p, n, .013, .008, T1, 'Piel', n=6)
    m.tubo([A + d*.0 + s*.044, V(.225, .955, .118)], [.010, .010], L1, n=5); m.tubo([A + d*.115 + s*.050, V(.248, .950, .070)], [.009, .009], L1, n=5)
    B = A - d*.012; m.pieza('Espada', B, 'Vaina'); r = lambda z, w, g, c=0.0: np.array([B + d*z + s*(c + w), B + d*z + s*(c + w*.55) + n*g, B + d*z + s*(c - w*.55) + n*g, B + d*z + s*(c - w), B + d*z + s*(c - w*.55) - n*g, B + d*z + s*(c + w*.55) - n*g])
    m.loft([r(.004, .032, .0085), r(.10, .028, .0085, .002), r(.22, .030, .0085, .010), r(.35, .036, .0085, .012), r(.45, .026, .006, -.002), r(.52, .002, .001, -.020)], lambda u, k, c, nn: A0 if k in (0, 5) else A1, 'Metal', jit=.02)
    m.loft([r(-.022, .030, .018), r(-.016, .052, .024), r(.004, .050, .024), r(.010, .036, .018)], lambda u, k, c, nn: O1 if k % 2 else O2, 'Metal', jit=.03); m.loft([r(-.118, .017, .015, .002), r(-.090, .021, .018, .002), r(-.055, .023, .018), r(-.020, .020, .017)], lambda u, k, c, nn: L2 if k % 2 else L1, jit=.05)
    P_ = B - d*.150 + s*.006; bola(m, P_, (.034, .036, .030), O1, 'Metal', n=9, eje=-d, jit=.03); m.mechon(P_ + s*.022 - d*.004, uni(s + d*.25), .052, .017, .018, O2, O0, arriba=-d, dobla=d*.5, mat='Metal', quilla=.8)           # cabeza de gallo: pico, cresta, ojo y barbilla
    for i, (x, L) in enumerate(((.020, .030), (.004, .040), (-.013, .034))): m.mechon(P_ - d*.026 + s*x, uni(-d - s*.16*i), L, .0095, .0080, R2, R1, arriba=s, mat='Piel', quilla=1.0)
    for e in (1, -1): m.gema(P_ + n*e*.026 + s*.010 - d*.008, n*e, .0075, .006, R1, 'Piel', n=6)
    m.mechon(P_ + s*.020 + d*.012, uni(d + s*.2), .026, .009, .008, R1, R2, arriba=s, mat='Piel', quilla=1.0); EJES['Espada'] = (-d, n, s, B)

def huevo(m):
    """El recluta: un huevo en un cabestrillo de mantel, que espía por la grieta."""
    A = V(-.232, .935, .108); C_ = V(-.352, .742, .150); m.pieza('Cuna', A, 'Cadera'); ma = lambda u, v, c, n: rgb('#d8362f') if (int(u*9) + int(v*14)) % 2 else W0
    fu = superficie(lambda g, e: C_ + V(math.cos(math.radians(e))*math.sin(math.radians(g))*.106, math.sin(math.radians(e))*.128 - .004, math.cos(math.radians(e))*math.cos(math.radians(g))*.106), C_)
    L_ = [(g, 6 + 30*abs(math.sin(math.radians(g + 58)))**1.6*0 + 34*abs(math.cos(math.radians(g + 84)))**2.2 - 12) for g in np.linspace(-180, 180, 37)]; placa(m, fu, [(180, -88), *[(g, e) for g, e in L_[::-1]], (-180, -88)], du=20, dv=14, grosor=.010, col=lambda u, v, p, n, d: (rgb('#e0403a') if (int((u + 180)/20) + int((v + 98)/14)) % 2 else W0) if d > .002 else W1, mat='Pelo', dentro=W2, esc=(.0018, .0022), jit=.04)
    for g in (-84, 100): p, n = fu(g, 20); q = A + V(-.010, .010, .020 if g < 0 else -.03); m.loft([ovalo(mz(p, q, t) + V(-.02*math.sin(math.pi*t), 0, 0), Z, X, w, .008, n=6, p=2.2, fase=.5) for t, w in ((-.05, .040), (.25, .030), (.6, .022), (1.0, .018))], lambda u, k, c, nn: rgb('#e0403a') if int(u*7) % 2 else W0, jit=.04)
    bola(m, A + V(-.018, .012, -.004), .034, rgb('#e0403a'), n=8, jit=.05); m.mechon(A + V(-.03, .02, .01), uni(V(-.7, .5, .5)), .075, .024, .012, W0, rgb('#e0403a'), arriba=Y); m.mechon(A + V(-.03, .02, -.02), uni(V(-.6, .55, -.6)), .066, .022, .012, rgb('#e0403a'), W0, arriba=Y)
    m.pieza('Huevo', C_, 'Cuna'); R_ = lambda y: math.sqrt(max(0, 1 - (y/(.132 if y > 0 else .100))**2))*.088; dz = lambda k: .010 if k % 2 else -.006; hu = lambda y, d=0.0: np.array([C_ + V(math.sin(a)*(R_(y) + d), y, math.cos(a)*(R_(y) + d)) for a in (2*math.pi*k/14 for k in range(14))]); zz = lambda y, d=0.0: np.array([C_ + V(math.sin(a)*(R_(y + dz(k)) + d), y + dz(k), math.cos(a)*(R_(y + dz(k)) + d)) for k, a in ((k, 2*math.pi*k/14) for k in range(14))]); ca = lambda u, k, c, n: mz(W1, W0, .4 + .5*n[1]) if (int(c[0]*97) + int(c[1]*61)) % 7 else rgb('#e2b98a')
    m.loft([hu(-.100), hu(-.090), hu(-.064), hu(-.030), hu(.006), zz(.034)], ca, 'Piel', (True, False), jit=.03); m.loft([zz(.034, -.007), hu(.0, -.007), hu(-.03, -.007)], U2, 'Pelo', (False, True), jit=0, hueco=True)
    m.pieza('OjosH', C_ + V(0, .02, .02), 'Huevo'); bola(m, C_ + V(0, .030, .000), (.070, .060, .068), K1, n=10, jit=.03)
    for e in (1, -1): o = C_ + V(e*.026, .046, .062); nn = uni(V(e*.3, .1, 1)); m.gema(o, nn, .0185, .010, U2, 'Pelo', n=10); m.gema(o + nn*.0085 + Y*.006 + X*.004, nn, .0060, .004, W0, 'Brillo', n=6)
    m.mechon(C_ + V(0, .030, .064), V(0, -.1, 1), .026, .011, .009, rgb('#ffb238'), rgb('#f28a1c'), arriba=Y, quilla=.8, mat='Piel')
    m.pieza('TapaH', C_ + V(0, .036, -.080), 'Huevo'); m.loft([zz(.036), hu(.060), hu(.090), hu(.114), hu(.128), hu(.132)], ca, 'Piel', (False, True), jit=.03); m.loft([hu(.112, -.008), hu(.080, -.008), zz(.036, -.007)], W3, 'Pelo', (True, False), jit=0, hueco=True)
def bolsa(m):
    A = V(.140, .925, .215); m.pieza('Bolsa', A, 'Cadera'); d = uni(V(.10, -1, .10)); q = lambda z, a, b: ovalo(A + d*z + V(.006, 0, .036), X, Z, a, b, n=10, p=2.2, fase=.5); m.loft([q(.030, .026, .022), q(.045, .030, .026), q(.075, .052, .040), (q(.120, .062, .047)), q(.160, .052, .040), q(.178, .024, .020)], lambda u, k, c, n: mz(L0, L1, .3 + .4*(k % 2)), jit=.05); m.loft([q(.012, .034, .028), q(.030, .024, .020)], L2, jit=.05); m.tubo([A + V(-.02, .005, .02), A + d*.035 + V(.006, 0, .062), A + V(.03, .005, .02)], [.006]*3, C1, n=5); az = random.Random(2)
    for i in range(7): m.gema(A + d*.004 + V(.006 + az.uniform(-.022, .022), az.uniform(0, .012), .036 + az.uniform(-.016, .016)), uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), .0115, .012, (O0, O1, S1)[i % 3], 'Piel', n=6)
    parche(m, A + d*.118 + V(.006, 0, .036 + .047), uni(V(.05, .1, 1)))
def parche(m, p, n): s, u = marco(n, Y); m.loft([np.array([p + s*x*.020*f + u*y*.024*f + n*h for x, y in ((.55, .9), (1, .1), (.6, -.8), (-.5, -.9), (-1, -.1), (-.6, .8))]) for f, h in ((1, -.004), (1, .003), (.85, .005))], O1, 'Metal', (False, True), jit=.03)


# ------------------------------------------------------------------------------ efectos: esperan escondidos (escala .002)
def lengua(m, p, d, L, w, col, mat, onda=.10, fase=0.0, lado=X, K=7, pun=.02, hueco=False):
    """Una lengua de fuego: angosta, ondulada y con punta."""
    d = uni(d); S = uni(np.asarray(lado, float) - d*np.dot(lado, d)); N = np.cross(d, S); fo = ((0, .42), (.12, .82), (.30, 1.0), (.52, .74), (.74, .40), (.90, .16), (1, pun)); q = []
    for i in range(K): u = i/(K - 1); g = float(np.interp(u, [a for a, _ in fo], [b for _, b in fo])); o = p + d*L*u + S*onda*L*math.sin(u*5.2 + fase)*u; q.append(np.array([o + (S*math.cos(a) + N*math.sin(a)*.80)*w*g for a in (2*math.pi*(k + .5)/6 for k in range(6))]))
    m.loft(q, col, mat, hueco=hueco, jit=0, jit_p=0)
def llama(m, p, d, L, w, onda=.10, fase=0.0, lado=X):
    for k, a, mt, hu in ((1.0, 1.0, 'Fuego', True), (.80, .70, 'Chispa', True), (.56, .40, 'Sol', False)): lengua(m, p, d, L*k, w*a, V(1, 1, 1), mt, onda*k, fase, lado, hueco=hu)
def efectos(m):
    esc = lambda n, p, pa=NOMBRE: m.pieza(n, p, pa, .002); B1_ = V(1, 1, 1); az = random.Random(33)
    for i, (f, L, w, ac) in enumerate(PUAS):                                                                           # la cresta encendida, punta por punta
        A = m.piezas[f'Cresta{i}']['pivote']; a = math.radians(90 - ac*.72 + 6); d = uni(V(0, math.sin(a), math.cos(a))); at = uni(d + V(0, .55, -.35)); esc(f'CrestaF{i}', A, f'Cresta{i}')
        for x, k, ww, dx in ((0, 2.15, .064, 0), (.030, 1.35, .042, .34), (-.030, 1.20, .042, -.34)): llama(m, A + X*x - d*.02, uni(at + X*dx), L*k + .06, ww, fase=i*1.7 + x*40, lado=np.cross(at, X) if x == 0 else X)
    for l, sg in (('D', 1), ('I', -1)):                                                                                # brasas en los ojos
        c0, n, *_ = EJE_OJO[l]; o = c0 + n*.095; esc('Brasa' + l, o, 'Cabeza'); bola(m, o - n*.012, (.050, .034, .030), B1_, 'Chispa', n=10, jit=0); bola(m, o + n*.006, (.028, .018, .022), B1_, 'Sol', n=8, jit=0)
        for k, (a, L, w) in enumerate(((.25, .34, .034), (.62, .24, .025), (-.12, .20, .020))): llama(m, o - n*.01, uni(V(sg*1.0, a, -.55)), L, w, onda=.14, fase=k*2.0 + sg, lado=Y)
    o = V(0, 1.30, -.9); esc('SolN', o)                                                                                # el sol que sale detrás de él
    q = lambda r, z, n=40: np.array([o + V(math.cos(a)*r, math.sin(a)*r, z) for a in (2*math.pi*k/n for k in range(n))]); m.loft([q(1.0, 0), q(.985, .02), q(.90, .05), q(.60, .10), q(.15, .12)], lambda u, k, c, n: B1_, 'Sol', jit=0, jit_p=0); m.loft([q(1.09, -.02), q(1.09, .0), q(1.03, .015), q(1.03, -.02)], B1_, 'Chispa', (False, False), jit=0)
    for r, z in ((1.42, -.05), (1.95, -.08)): m.loft([q(r, z, 48), q(r*.98, z + .004, 48)], B1_, 'Halo', (False, True), jit=0, jit_p=0)
    esc('SolR', o)
    for k in range(32):
        a = 2*math.pi*k/32; L = (.95, .34, .60, .34)[k % 4]; d = V(math.cos(a), math.sin(a), 0); m.mechon(o + d*1.16 - Z*.02, d, L, .066 if k % 2 == 0 else .040, .014, B1_, B1_, arriba=Z, mat=('Chispa', 'Fuego', 'Chispa', 'Fuego')[k % 4], quilla=1, perfil=((0, .8), (.2, 1), (1, 0)), jit=0, jit_p=0)
    for i in range(3):                                                                                                 # el canto: arcos que salen del pico
        o = V(0, 2.0, .5); esc(f'Grito{i}', o); K_ = 15; q = lambda r, z: [o + V(math.sin(a)*r, math.cos(a)*r, z) for a in (2*math.pi*k/36 for k in range(36))]
        m.loft([np.array(q(.300, 0)), np.array(q(.312, .020)), np.array(q(.330, 0)), np.array(q(.312, -.020))][:3], B1_, 'Sol' if i == 0 else 'Chispa', (False, False), jit=0)
        for k in range(12): a = 2*math.pi*(k + .5*(i % 2))/12; d = V(math.sin(a), math.cos(a), 0); m.mechon(o + d*.345, d, .085, .020, .010, B1_, B1_, arriba=Z, mat='Chispa', quilla=1, perfil=((0, 1), (1, 0)), jit=0, jit_p=0)
def destello(m, o, r, mats=('Sol', 'Chispa'), n=4, ancho=.13):
    """Estrella de púas de luz hacia todos lados: se ve igual desde cualquier parte."""
    for i, d in enumerate((X, -X, Y, -Y, Z, -Z)): m.mechon(o, d, r, r*ancho, r*ancho, V(1, 1, 1), V(1, 1, 1), arriba=marco(d, V(.3, .8, .5))[1], mat=mats[0], quilla=1, perfil=((0, 1), (.18, .62), (1, 0)), jit=0, jit_p=0)
    for a in (1, -1):
        for b in (1, -1):
            for e in (1, -1): d = uni(V(a, b, e)); m.mechon(o, d, r*.52, r*ancho*.8, r*ancho*.8, V(1, 1, 1), V(1, 1, 1), arriba=marco(d, V(.3, .8, .5))[1], mat=mats[1], quilla=1, perfil=((0, 1), (1, 0)), jit=0, jit_p=0)
def polvareda(m, c, r, a, b, az, n=9):
    """Bocanada de polvo: muchas bolitas con algo de luz propia. Pocas y facetadas parecen piedras."""
    co = lambda u, k, cc, nn: mz(b, a, .5 + .5*nn[1]); bola(m, c, r*.66, co, 'Polvo', n=8, filas=(-.92, -.45, .45, .92), jit=.02); g = math.pi*(3 - math.sqrt(5)); f = az.uniform(0, 6)
    for k in range(n): y = 1 - 2*(k + .5)/n; h = math.sqrt(1 - y*y); d = V(h*math.cos(g*k + f), y*.85, h*math.sin(g*k + f)); bola(m, c + d*r*.60, r*az.uniform(.40, .58), co, 'Polvo', n=7, eje=d, filas=(-.85, -.1, .60, .95), jit=.02)
def lambda_luz(m, f, k, mat='Sol', grosor=.014):
    """La pata de gallina hecha luz, sobre la superficie f(x, y)."""
    for L_ in PATA: placa(m, f, [(x*k, y*k - .01) for x, y in L_], du=9, dv=9, grosor=grosor, col=V(1, 1, 1), mat=mat, canto=V(1, 1, 1))
def efectos_pelea(m):
    esc = lambda n, p=V(0, 1.3, 0), pa=NOMBRE: m.pieza(n, p, pa, .002); U = V(1, 1, 1); az = random.Random(55); o = V(0, 1.3, 0); D1, D2 = rgb('#ecd2a6'), rgb('#b98f62')
    for i in range(12): esc(f'Polvo{i}'); polvareda(m, o, .125, D1, D2, az)
    # choques: púas de luz desparejas alrededor de un corazón blanco
    for nom, R_, n_ in (('Choque', .52, 14), ('ChoqueV', .80, 20)):
        esc(nom); bola(m, o, R_*.20, U, 'Sol', n=9, jit=0); g = math.pi*(3 - math.sqrt(5))
        for k in range(n_): y = 1 - 2*(k + .5)/n_; h = math.sqrt(1 - y*y); d = V(h*math.cos(g*k), y, h*math.sin(g*k)); L = R_*(.55 + .45*((k*7) % 5)/4); m.mechon(o + d*R_*.12, d, L, R_*.085, R_*.085, U, U, arriba=marco(d, V(.3, .8, .5))[1], mat=('Sol', 'Chispa', 'Fuego')[k % 3], quilla=1, perfil=((0, .7), (.25, 1), (1, 0)), jit=0, jit_p=0)
    for i in range(4): esc(f'Destello{i}'); destello(m, o, .20)
    for i in range(14): esc(f'Esquirla{i}'); m.mechon(o - Z*.09, Z, .19*az.uniform(.7, 1.3), .016, .016, U, U, arriba=Y, mat=('Chispa', 'Sol', 'Fuego')[i % 3], quilla=1, perfil=((0, .2), (.35, 1), (1, 0)), jit=0, jit_p=0)
    # ondas del suelo: una de luz con rayos, otra de polvo
    q = lambda r, y, K=60: np.array([o + V(math.sin(2*math.pi*k/K)*r, y, math.cos(2*math.pi*k/K)*r) for k in range(K)]); esc('Onda'); m.loft([q(1.0, 0), q(.985, .045), q(.945, 0)], U, 'Sol', (False, False), jit=0, jit_p=0); m.loft([q(.935, 0), q(.925, .030), q(.890, 0)], U, 'Fuego', (False, False), jit=0, jit_p=0)
    for k in range(28): a = 2*math.pi*k/28; d = V(math.sin(a), 0, math.cos(a)); m.mechon(o + d*1.0 + Y*.012, d, .20 if k % 2 else .11, .034, .016, U, U, arriba=Y, mat='Chispa', quilla=.6, perfil=((0, 1), (1, 0)), jit=0, jit_p=0)
    esc('OndaP')
    for k in range(20): a = 2*math.pi*k/20; d = V(math.sin(a), 0, math.cos(a)); bola(m, o + d*(1.0 + .05*(k % 3)) + Y*.03, (.13, .085 + .03*(k % 2), .11), D1 if k % 2 else D2, 'Polvo', n=7, jit=.05)
    esc('Grieta')
    for k in range(9):                                                                                                # el suelo que se parte
        a = 2*math.pi*(k + az.uniform(-.25, .25))/9; p = o + V(0, .012, 0); L = az.uniform(.55, 1.05); P = [p]
        for s_ in range(5): a += az.uniform(-.38, .38); p = p + V(math.sin(a), 0, math.cos(a))*L/5; P.append(p)
        m.tubo(P, [.045, .040, .032, .024, .014, .001], U2, 'Pelo', n=4, aplana=.25, jit=0); m.tubo([x + Y*.006 for x in P[:5]], [.020, .018, .014, .009, .001], U, 'Fuego', n=4, aplana=.3, jit=0)
    for i in range(12): esc(f'Plumon{i}'); a, b = ((K2, K1), (C2, C0), (T2, T1), (M1, K2))[i % 4]; m.mechon(o - Z*.085, Z, .17, .036, .012, a, b, arriba=Y, dobla=Y*.45, quilla=.5); m.tubo([o - Z*.10, o + Z*.05 + Y*.02], [.005, .003], W1, n=3)
    for i in range(3): esc(f'Maiz{i}'); m.gema(o, Y, .030, .034, (O0, O1, S1)[i], 'Piel', n=6)
    esc('Lagrima'); m.loft([ovalo(o + Y*y, X, Z, a, a, n=8) for y, a in ((-.030, .004), (-.020, .020), (.002, .024), (.024, .012), (.046, .001))], rgb('#e8fbff'), 'Brillo', jit=0)
    for i in range(3):                                                                                                # zeta
        esc(f'Zeta{i}'); [m.caja(o + V(0, y, 0), X, Y, Z, (.080, .017, .016), W0, 'Brillo', b=.3, jit=0) for y in (.075, -.075)]; dz = uni(V(.12, .14, 0)); m.caja(o, dz, np.cross(Z, dz), Z, (.092, .017, .014), W0, 'Brillo', b=.3, jit=0)
    esc('Admira'); m.loft([ovalo(o + Y*y, X, Z, r, r, n=8, p=2.3, fase=.5) for y, r in ((-.05, .030), (-.03, .046), (.24, .070), (.27, .052))], U, 'Alerta', jit=0); bola(m, o - Y*.135, .048, U, 'Alerta', n=8, jit=0)
    for i in range(5):                                                                                                # mareado: estrellas y pollitos dando vueltas
        esc(f'Vuelta{i}')
        if i % 2: estrella(m, o, .085, .030, U, 'Sol', 5, .45)
        else:
            bola(m, o, (.075, .070, .072), K1, 'Piel', n=10, jit=.03); m.mechon(o + Z*.066, Z, .040, .018, .014, rgb('#ff9a2a'), rgb('#e8701a'), arriba=Y, mat='Piel', quilla=.7); [m.gema(o + V(e*.030, .018, .062), uni(V(e*.4, .2, 1)), .013, .008, U2, 'Pelo', n=7) for e in (1, -1)]
            for e in (1, -1): m.mechon(o + V(e*.060, 0, -.005), uni(V(e, .35, -.2)), .080, .034, .012, K1, K0, arriba=Y, quilla=.4)
    # la punzada: la lanza hecha luz, y las rayas de la velocidad
    esc('Punzada'); q2 = lambda z, r, n=8: np.array([o + Z*z + (X*math.cos(a) + Y*math.sin(a))*r for a in (2*math.pi*(k + .5)/n for k in range(n))]); m.loft([q2(-1.25, .002), q2(-.70, .055), q2(.05, .085), q2(.32, .060), q2(.62, .001)], U, 'Chispa', hueco=True, jit=0, jit_p=0); m.loft([q2(-1.0, .002), q2(-.5, .024), q2(.10, .044), q2(.34, .030), q2(.55, .001)], U, 'Sol', jit=0, jit_p=0)
    for i in range(6): a = 2*math.pi*i/6 + .3; d = X*math.cos(a) + Y*math.sin(a); m.mechon(o + d*.16 - Z*(.95 - .12*(i % 3)), Z, .85, .014, .012, U, U, arriba=d, mat='Chispa' if i % 2 else 'Sol', quilla=1, perfil=((0, 0), (.6, 1), (1, 0)), jit=0, jit_p=0)
    # marcas en el suelo: un aro rojo con la pata de gallina adentro
    for i in range(7):
        esc(f'Marca{i}'); K_ = 28; w = lambda r, y: np.array([o + V(math.sin(2*math.pi*k/K_)*r, y, math.cos(2*math.pi*k/K_)*r) for k in range(K_)]); m.loft([w(.50, 0), w(.50, .012), w(.455, .012), w(.455, 0)], U, 'Alerta', (False, False), jit=0, jit_p=0)
        for L_ in PATA: placa(m, lambda x, z: (o + V(x*1.35, .008, -z*1.35), Y), L_, du=9, dv=9, grosor=.006, col=U, mat='Alerta', cara_interior=False)
    for i in range(7): esc(f'Jab{i}'); jabalina(m, o, i)
    # el rayo del escudo: a lo largo de Z, de largo 1; y el charco de sol donde pega
    esc('Rayo'); q3 = lambda z, r, n=16: np.array([o + Z*z + (X*math.cos(a) + Y*math.sin(a))*r for a in (2*math.pi*(k + .5)/n for k in range(n))]); m.loft([q3(0, .27), q3(.15, .17), q3(.7, .18), q3(1.0, .25)], U, 'Sol', (False, False), jit=0, jit_p=0)
    for r, mt in ((.30, 'Halo'), (.44, 'Halo')): m.loft([q3(0, r), q3(.15, r*.86), q3(.7, r*.92), q3(1.0, r*1.12)], U, mt, (False, False), jit=0, jit_p=0)
    for k in range(3): P = [o + Z*s + (X*math.cos(2.1*k + 9*s) + Y*math.sin(2.1*k + 9*s))*(.33 - .05*math.sin(math.pi*s)) for s in np.linspace(0, 1, 25)]; m.tubo(P, [.004] + [.022]*23 + [.004], U, ('Chispa', 'Fuego', 'Chispa')[k], n=4, jit=0)                          # hilos de fuego que se enroscan
    esc('Quema'); w = lambda r, y, K=26: np.array([o + V(math.sin(2*math.pi*k/K)*r*(1 + .10*math.sin(k*2.4)), y, math.cos(2*math.pi*k/K)*r*(1 + .10*math.sin(k*2.4))) for k in range(K)]); m.loft([w(.62, 0), w(.56, .030)], U, 'Chispa', (False, True), jit=0); m.loft([w(.40, .028), w(.34, .050)], U, 'Sol', (False, True), jit=0); m.loft([w(1.05, .004), w(1.0, .010)], U, 'Halo', (False, True), jit=0)
    for k in range(9): a = 2*math.pi*k/9; d = V(math.sin(a), 0, math.cos(a)); llama(m, o + d*.50, uni(Y + d*.35), (.62, .42, .52)[k % 3], .085, fase=k*1.9, lado=V(d[2], 0, -d[0]))
    for i in range(10): esc(f'Brasita{i}'); m.gema(o, Y, .026, .040, U, ('Chispa', 'Fuego', 'Sol')[i % 3], n=5, jit=0)
    for i in range(6): esc(f'Flama{i}'); llama(m, o, Y, .55, .085, fase=i*1.3); llama(m, o + X*.05, uni(V(.35, 1, 0)), .32, .050, fase=i*2.1 + 1); llama(m, o - X*.05, uni(V(-.35, 1, .1)), .30, .050, fase=i*2.7 + 2)
    for i in range(6):                                                                                                 # la falange fantasma: gallos de luz detrás de sus escudos
        esc(f'Egida{i}'); aro(m, o, Z, .50, .019, U, 'Chispa', n=34, n2=4); aro(m, o, Z, .430, .008, U, 'Fuego', n=30, n2=4); lambda_luz(m, lambda x, y: (o + V(x, y, .01), Z), 1.12); disco(m, o - Z*.012, Z, .49, .004, U, 'Halo', n=30)
        m.tubo([o + V(.46, .56, -.9), o + V(.46, .56, .75)], [.014, .014], U, 'Chispa', n=4, jit=0); m.mechon(o + V(.46, .56, .75), Z, .34, .055, .018, U, U, arriba=Y, mat='Sol', quilla=1, perfil=((0, .3), (.25, 1), (1, 0)), jit=0, jit_p=0)
        h = o + V(0, .80, -.30); L_ = [(-.075, -.31), (-.180, -.21), (-.225, .0), (-.170, .165), (0, .235), (.170, .165), (.225, .0), (.180, -.21), (.075, -.31)]; m.tubo([h + V(x, y, .06*(1 - (x/.23)**2)) for x, y in L_], [.018]*9, U, 'Chispa', n=4, jit=0); m.loft([np.array([h + V(x*k, y*k, .03) for x, y in L_]) for k in (.99, .5, .05)], U, 'Halo', (False, True), jit=0, jit_p=0)
        m.mechon(h + V(0, .15, .09), -Y, .30, .026, .014, U, U, arriba=Z, mat='Chispa', quilla=1, perfil=((0, .6), (.2, 1), (1, .1)), jit=0, jit_p=0)
        for e in (1, -1): m.mechon(h + V(e*.036, .0, .10), uni(V(e, .24, -.15)), .125, .036, .014, U, U, arriba=Z, mat='Sol', quilla=1, perfil=((0, .35), (.4, 1), (1, 0)), jit=0, jit_p=0); m.tubo([h + V(e*.10, -.31, -.02), h + V(e*.28, -.38, -.06), h + V(e*.46, -.58, -.05)], [.013, .016, .010], U, 'Chispa', n=4, jit=0)
        for k in range(15): a = math.radians(-84 + 12*k); d = V(math.sin(a), math.cos(a), 0); m.mechon(h + V(math.sin(a)*.215, .02 + math.cos(a)*.205, -.02), d, .235 + .035*math.cos(a), .034, .010, U, U, arriba=Z, mat='Fuego', quilla=1, perfil=((0, .62), (.75, 1), (1, .45)), jit=0, jit_p=0)          # el penacho atravesado
        m.tubo([h + V(math.sin(a)*.265, .02 + math.cos(a)*.255, -.01) for a in np.radians(np.linspace(-88, 88, 15))], [.010]*15, U, 'Chispa', n=4, jit=0)
    # la tortuga: un caparazón de escudos de luz
    esc('Domo'); aro(m, o, Y, 1.0, .018, U, 'Sol', n=44, n2=4, arriba=Z); D_ = [(12, 9, .325, 0), (47, 6, .345, .5), (90, 1, .36, 0)]
    for h, n_, r, f0 in D_:
        for k in range(n_):
            a, b = 2*math.pi*(k + f0)/n_, math.radians(h); n = V(math.sin(a)*math.cos(b), math.sin(b), math.cos(a)*math.cos(b)); s, u = (X, -Z) if h == 90 else (uni(np.cross(Y, n)), None); u = uni(np.cross(n, s)); p = o + n; f = lambda x, y, p=p, s=s, u=u, n=n: (p + s*x + u*y - n*(x*x + y*y)*.45, n); aro(m, p - n*r*r*.45, n, r, .014, U, 'Chispa', n=22, n2=4, arriba=u); lambda_luz(m, f, r*2.15, 'Sol', .010); m.loft([np.array([f(r*z*math.cos(g), r*z*math.sin(g))[0] for g in (2*math.pi*q_/18 for q_ in range(18))]) for z in (.98, .5, .05)], U, 'Halo', (False, True), jit=0, jit_p=0)
    cascaron(m, o, esc)
def jabalina(m, o, i):
    """Las que llueven son las armas de los pollitos: fósforos, lápices, clavos y mondadientes. Punta hacia -Y."""
    q = lambda y, r, n=7: np.array([o + V(math.cos(a)*r, y, math.sin(a)*r) for a in (2*math.pi*(k + .5)/n for k in range(n))]); t = i % 4
    if t == 0: m.loft([q(.45, .030, 4), q(-.38, .030, 4)], L0, jit=.05); m.loft([q(-.35, .030), q(-.38, .052), q(-.45, .062), q(-.52, .050), q(-.56, .018)], R1, 'Piel', jit=.04); llama(m, o - Y*.42, Y, .42, .075, fase=i)
    elif t == 1: m.loft([q(.42, .040, 6), q(-.34, .040, 6)], lambda u, k, c, n: O1 if k % 2 else S1, 'Piel', jit=.03); m.loft([q(-.34, .040, 6), q(-.48, .014, 6)], W1, jit=.03); m.loft([q(-.475, .015, 6), q(-.54, .001, 6)], U2, jit=0); m.loft([q(.52, .030), q(.50, .040), q(.42, .042)], C0, 'Piel', jit=.03)
    elif t == 2: m.loft([q(.45, .070), q(.43, .072), q(.42, .026), q(-.36, .026), q(-.54, .001)], lambda u, k, c, n: A1 if k % 3 else A0, 'Metal', jit=.03)
    else: m.loft([q(.46, .002), q(.40, .020), q(-.36, .022), q(-.55, .001)], S1, jit=.04); bola(m, o + Y*.20, (.060, .070, .060), O1, 'Piel', n=8, jit=.03)
def cascaron(m, o, esc):
    """El huevo gigante del que vuelve, pintado como un escudo: abajo, arriba y los pedazos."""
    R_, H_ = 1.02, 1.42; b = V(0, H_*.92, 0); r = lambda y: math.sqrt(max(0, 1 - (y/(H_*1.05 if y > 0 else H_*.92))**2))*R_; K = 32; dz = lambda k: (.10 if k % 2 else -.07) + .04*math.sin(k*2.7); az = random.Random(7); pu = lambda x, y, d=0.0: b + V(math.sin(x/R_)*(r(y) + d), y, math.cos(x/R_)*(r(y) + d)); f = superficie(pu, b)
    an = lambda y, zz=0, d=0.0: np.array([b + V(math.sin(a)*(r(y + zz*dz(k)) + d), y + zz*dz(k), math.cos(a)*(r(y + zz*dz(k)) + d)) for k, a in ((k, 2*math.pi*k/K) for k in range(K))]); ca = lambda u, k, c, n: mz(W1, W0, .45 + .5*n[1])
    def pecas(L):
        for _ in range(L[2]):
            x, y, g = az.uniform(-3.2, 3.2), az.uniform(L[0], L[1]), az.uniform(.022, .060)
            if y > .2 and abs(x) < .46 and .25 < y < 1.05 or -.60 < y < -.22: continue
            placa(m, f, [(x + g*az.uniform(.75, 1.15)*math.cos(a)*R_/max(.3, r(y)), y + g*az.uniform(.75, 1.15)*math.sin(a)) for a in (2*math.pi*k/8 for k in range(8))], du=9, dv=9, grosor=.004, alza=.003, col=rgb('#d79f6c'), mat='Pelo', cara_interior=False, jit=.05)
    esc('HuevoA', V(0, 0, 0)); m.loft([an(y) for y in (-H_*.915, -H_*.86, -H_*.70, -H_*.45, -H_*.18)] + [an(.10, 1)], ca, 'Piel', (True, False), jit=.012); m.loft([an(.10, 1, -.05), an(-H_*.2, 0, -.05), an(-H_*.6, 0, -.05)], W3, 'Pelo', (False, True), hueco=True, jit=.03); pecas((-1.15, -.05, 44)); C_ = 2*math.pi*R_
    for y in (-.245, -.565): placa(m, f, franja([(-C_/2, y), (C_/2, y)], .034), du=C_/K, dv=.2, grosor=.006, alza=.004, col=O1, mat='Metal', cara_interior=False)
    for i in range(12): w = C_/12; x0 = -C_/2 + w*(i + .08); k = w*.86; placa(m, f, franja([(x0, -.50), (x0, -.31), (x0 + k*.86, -.31), (x0 + k*.86, -.45), (x0 + k*.42, -.45), (x0 + k*.42, -.385)], .034, True), du=.12, dv=.2, grosor=.006, alza=.004, col=C1, mat='Pelo', cara_interior=False)                 # greca pintada
    esc('HuevoB', b + Y*.10); m.loft([an(.10, 1)] + [an(y) for y in (H_*.35, H_*.62, H_*.84, H_*.97, H_*1.03, H_*1.045)], ca, 'Piel', (False, True), jit=.012); m.loft([an(H_*.8, 0, -.05), an(H_*.4, 0, -.05), an(.10, 1, -.05)], W3, 'Pelo', (True, False), hueco=True, jit=.03); pecas((.25, 1.25, 40))
    for L_ in PATA: placa(m, f, [(x*1.75, y*1.75 + .64) for x, y in L_], du=.10, dv=.12, grosor=.006, alza=.004, col=lambda u, v, p, n, d: mz(C1, C2, .5 + .5*math.sin(u*31 + v*17)), mat='Pelo', cara_interior=False)
    for i in range(9): esc(f'Trozo{i}'); q = [V(math.cos(a)*az.uniform(.10, .21), 0, math.sin(a)*az.uniform(.10, .21)) for a in (2*math.pi*k/6 for k in range(6))]; m.loft([np.array([o + x for x in q]), np.array([o + x*.96 + Y*.030 for x in q])], lambda u, k, c, n: W3 if n[1] < -.5 else mz(W1, W0, .7), 'Piel', jit=.04)
def efectos_de(m): return [n for n in m.orden if m.piezas[n]['escala'] < .5]

PARTES = dict(cuerpo=cuerpo, cabeza=cabeza, casco=casco, golilla=golilla, brazos=brazos, patas=patas, cola=cola, capa=capa, escudo=escudo, lanza=lanza, espada=espada, huevo=huevo, bolsa=bolsa, efectos=efectos, efectos_pelea=efectos_pelea)
def armar(m, partes=None):
    ALTO[0] = 0.0; EJES.clear(); PUNTAS_H.clear(); CAPA.clear()
    for n, f in PARTES.items():
        if partes is None or n in partes: f(m)
    S_ = V(0, SUBE, 0); mover(m, [n for n in m.orden if n != NOMBRE], S_); ALTO[0] = SUBE                            # el cuerpo sube a la altura de sus patas
    for n in PUNTAS_H: PUNTAS_H[n] = PUNTAS_H[n] + S_
    for n, q in list(EJES.items()): EJES[n] = q + S_ if isinstance(q, np.ndarray) else (*q[:3], q[3] + S_)
    if CAPA: CAPA['malla'] = CAPA['malla'] + S_; CAPA['marcos'] = {k: (x + S_, R_) for k, (x, R_) in CAPA['marcos'].items()}; CAPA['sube'] = SUBE

def construir(con_clips=True, escala=ESCALA, solo=None):
    m = Modelo(NOMBRE, 5); materiales(m); armar(m); m.hornear_luz(sin_mats=LUCES, sin_piezas=efectos_de(m), dirs=90)
    if con_clips: import gallo_espartano_clips as C; C.animar(m, sys.modules[__name__], escala, solo)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    m.escala = escala; return m

if __name__ == '__main__':
    import gallo_espartano as G                                                                                        # el mismo módulo que ven los otros archivos, no __main__
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(RAIZ, 'arte3d/pruebas/gallo/Gallo_Espartano.glb')); so = next((a[7:].split(',') for a in sys.argv if a.startswith('--solo=')), None); m = G.construir('--quieto' not in sys.argv, solo=so); print(m.escribir(sal, piel=True, sueltas=G.efectos_de(m)))
