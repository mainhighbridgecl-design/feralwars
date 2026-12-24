"""Lobo Feroz: el minijefe de la montaña, dos gatos de alto, modelado desde cero con caras biseladas (prismas.py y placas.py).

Es el lobo de todos los cuentos, y esta vez ganó. Lo que lleva encima son sus trofeos: la caperuza roja (se la mandó a hacer a su medida), el hacha del
leñador con el filo limado en dientes, los lentes y el gorro de dormir de la abuelita, y las tres casas de los chanchitos hechas armadura: la de paja en un
hombro, la de palos en el antebrazo y la esquina de la de ladrillos en el otro hombro, con su ventana prendida y su chimenea que humea. En la cintura lleva
amarrado su disfraz de oveja. En la panza, la costura de cuando le pusieron piedras; en la punta de la cola, la quemadura de la olla.

En la casita del hombro vive Merienda (lobo_feroz_oveja.py): la ovejita que guardó para después, hace años, y que se cree loba.

  python3 herramientas/lobo_feroz.py [salida.glb] [--quieto] [--solo=Clip,...]

--quieto: solo el modelo. Las animaciones están en lobo_feroz_clips.py. Mira hacia +Z; D es +X (su izquierda) e I es -X (su derecha, la mano del hacha).
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
import placas
from placas import superficie, linea, franja, region, placa, ribete, bisel
from raton_ladron import bola, escalar, aro, disco, tela, costura, nube, estrella, cuerda
from gallo_espartano import polar, tabla, anillos, alrededor, gau, lengua, polvareda, destello
from pano import Pano, elipsoide, capsula

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
NOMBRE = 'Lobo_Feroz'
ESCALA = 1.300                                                # 2,81 hasta la punta de las orejas -> 3,66 m: dos gatos

F0, F1, F2, F3, F4, F5, F6 = (rgb(c) for c in ('#f3f7fa', '#c6d0dc', '#97a5b8', '#6a7990', '#47546c', '#2e384e', '#1a2032'))      # pelaje: de plata a noche
P0, P1, P2, P3 = (rgb(c) for c in ('#fff8ea', '#ece0cb', '#c4b49d', '#8d7d6c'))                                      # panza, pecho y cara
R0, R1, R2, R3, R4 = (rgb(c) for c in ('#ff5a4c', '#e02631', '#b01526', '#780b1c', '#430613'))                       # la caperuza
B0, B1, B2, B3, B4 = (rgb(c) for c in ('#e08a62', '#c4633f', '#a04a30', '#7a3425', '#4a1e19'))                       # ladrillo
MO, MO2 = rgb('#d8ccb6'), rgb('#a59880')                                                                              # mezcla entre los ladrillos
T0, T1, T2, T3 = (rgb(c) for c in ('#7f9bb4', '#567390', '#3a526d', '#24364b'))                                      # tejas de pizarra
W0, W1, W2, W3, W4 = (rgb(c) for c in ('#e2b57a', '#bd8748', '#8e5f30', '#61401f', '#3a2615'))                       # madera
S0, S1, S2, S3 = (rgb(c) for c in ('#ffeaa0', '#f2c750', '#cd9730', '#8a5f1e'))                                      # paja
L0, L1, L2, L3 = (rgb(c) for c in ('#bd7a45', '#80482a', '#552c1b', '#2e1711'))                                      # cuero
A0, A1, A2, A3 = (rgb(c) for c in ('#f0f7ff', '#a3b9d3', '#5d7596', '#33455f'))                                      # acero
O0, O1, O2, O3 = (rgb(c) for c in ('#fff0a0', '#ffcc4c', '#d9912c', '#8c551c'))                                      # oro viejo
N0, N1, N2 = (rgb(c) for c in ('#ffffff', '#e6eff8', '#b9cde2'))                                                      # nieve
H0, H1, H2 = (rgb(c) for c in ('#fffaf0', '#f0e2c2', '#c9b288'))                                                      # colmillos
U0, U1, U2 = (rgb(c) for c in ('#5b5f6e', '#2a2c38', '#101219'))                                                      # uñas, nariz y pupila
K0, K1 = rgb('#d98f8b'), rgb('#9c5560')                                                                               # rosado de las orejas y las almohadillas
BOCA, LENGUA, ENCIA = rgb('#4e0c1c'), rgb('#e8566c'), rgb('#a02a40')
LUCES = ('Ojo', 'Iris', 'IrisLuz', 'Brillo', 'Luz', 'Fuego', 'Chispa', 'Sol', 'Tajo', 'Alerta', 'Viento', 'Luna', 'Colmillo', 'LunaC', 'Crater')


def materiales(m):
    m.material('Pelo', (0.56, 0.56, 0.56), rug=0.85)                       # pelo, tela, paja, madera: todo lo mate
    m.material('Metal', (0.62, 0.62, 0.62), met=0.42, rug=0.28)
    m.material('Piel', (0.56, 0.56, 0.56), rug=0.45)                       # nariz, uñas, encías: algo de lustre
    m.material('Ojo', (0.30, 0.30, 0.26), emis=(0.62, 0.58, 0.44), fuerza=1.0, rug=0.4)
    m.material('Iris', (0.10, 0.05, 0.01), emis=(1.0, 0.20, 0.01), fuerza=1.0, rug=0.4)
    m.material('IrisLuz', (0.10, 0.08, 0.02), emis=(1.0, 0.56, 0.04), fuerza=1.10, rug=0.4)
    m.material('Brillo', (0.10, 0.10, 0.10), emis=(1.0, 1.0, 1.0), fuerza=1.2, rug=0.4)
    m.material('Luz', (0.12, 0.08, 0.02), emis=(1.0, 0.48, 0.10), fuerza=1.25, rug=0.6)                              # la ventana prendida
    m.material('Fuego', (0.12, 0.05, 0.01), emis=(1.0, 0.075, 0.006), fuerza=1.30, rug=0.6)
    m.material('Chispa', (0.10, 0.07, 0.01), emis=(1.0, 0.34, 0.025), fuerza=1.30, rug=0.6)
    m.material('Sol', (0.12, 0.09, 0.02), emis=(1.0, 0.76, 0.22), fuerza=1.35, rug=0.6)
    m.material('Tajo', (0.05, 0.08, 0.10), emis=(0.42, 0.80, 1.0), fuerza=1.15, rug=0.6)                             # el filo del hacha en el aire
    m.material('Alerta', (0.10, 0.02, 0.01), emis=(1.0, 0.035, 0.03), fuerza=1.05, rug=0.6)
    m.material('Nieve', (0.64, 0.65, 0.67), rug=0.9)                                                         # sin luz propia: así conserva el celeste de las sombras
    m.material('Ventisca', (0.36, 0.42, 0.56), rug=0.9)                                                      # los lobos de nieve: más azules que la nieve, para que se les vea la cara
    m.material('Hielo', (0.52, 0.60, 0.70), rug=0.30)                                                        # los colmillos de hielo: cada cara con su tono
    m.material('Viento', (0.05, 0.08, 0.10), emis=(0.34, 0.62, 0.95), fuerza=1.0, rug=1.0, alfa=.22)                 # el soplido: deja ver a través
    m.material('Luna', (0.05, 0.08, 0.12), emis=(0.50, 0.78, 1.0), fuerza=1.15, rug=0.6)                             # el aullido y la manada
    m.material('Colmillo', (0.12, 0.12, 0.12), emis=(1.0, 0.97, 0.88), fuerza=1.1, rug=0.6)
    m.material('LunaC', (0.02, 0.02, 0.03), emis=(0.74, 0.82, 0.92), fuerza=1.0, rug=1.0); m.material('Crater', (0.02, 0.02, 0.03), emis=(0.40, 0.55, 0.80), fuerza=1.0, rug=1.0)                # la luna del aullido, para que se le vean las manchas


# ------------------------------------------------------------------------------ pelo
MECHA = ((0, .62), (.30, 1.0), (.66, .64), (1, 0))
def mechas(m, f, filas, L, w, g, cols, u0, u1, n, abre=.30, baja=-1, az=None, dobla=-.18, desv=.22, sin=None, quilla=.45, perfil=MECHA, hunde=.016, alterna=.5, var=.18):
    """Filas de mechones que se tapan, sobre la superficie f(u, v). cols(j, i) -> (raíz, punta); baja: hacia dónde cae el pelo en v; dobla: cuánto vuelve hacia
    el cuerpo; desv: cuánto se despeina."""
    az = az or random.Random(3)
    for j, v in enumerate(filas):
        N = n[j] if isinstance(n, (list, tuple)) else n; L_ = L[j] if isinstance(L, (list, tuple)) else L; w_ = w[j] if isinstance(w, (list, tuple)) else w; cerrado = abs(u1 - u0) >= 359.9
        for i in range(N):
            u = u0 + (u1 - u0)*(i + (alterna if j % 2 else 0) + (0 if cerrado else .25))/N + az.uniform(-.12, .12)*(u1 - u0)/N
            if sin and sin(u, v): continue
            p, nn = f(u, v); q, _ = f(u, v + baja*.02); dn = uni(q - p); la = np.cross(nn, dn); a, b = cols(j, i)
            m.mechon(p - nn*hunde - dn*.03, uni(dn + nn*abre + la*desv*az.uniform(-1, 1)), L_*(1 + var*az.uniform(-1, 1)), w_*(1 + .15*az.uniform(-1, 1)), g, a, b, arriba=nn, dobla=nn*dobla, quilla=quilla, perfil=perfil, jit_p=.08)
def tono(a, b, az=None, k=.5):
    """Dos tonos que se alternan, para que las filas no queden parejas."""
    return lambda j, i: (mz(a[0], a[1], ((i*7 + j*3) % 5)/4), mz(b[0], b[1], ((i*3 + j*5) % 4)/3))


# ------------------------------------------------------------------------------ cuerpo
#         y      z     lado  adelante atrás
TRONCO = [(1.270, -.030, .255, .230, .215), (1.340, -.025, .285, .270, .235), (1.440, -.010, .318, .310, .255), (1.550, .000, .355, .330, .285), (1.660, .005, .412, .345, .318), (1.780, .010, .474, .358, .345), (1.890, .015, .508, .348, .355), (1.985, .020, .472, .305, .335), (2.060, .030, .355, .240, .285), (2.120, .045, .235, .180, .215)]
CADERA = [(1.000, -.030, .120, .120, .120), (1.040, -.030, .235, .215, .230), (1.110, -.030, .305, .262, .275), (1.200, -.030, .315, .270, .270), (1.290, -.030, .285, .255, .240), (1.350, -.028, .270, .245, .230)]
P_T, P_C = tabla(TRONCO), tabla(CADERA)
en_tronco = superficie(lambda g, y: P_T(g, y), lambda g, y: P_T.eje(y)); en_cadera = superficie(lambda g, y: P_C(g, y), lambda g, y: P_C.eje(y))
def claro(y): return float(np.interp(y, (1.25, 1.45, 1.70, 1.95, 2.1), (.20, .235, .21, .17, .14)))                  # medio ancho de la pechera clara
def color_tronco(u, k, c, n):
    if n[2] > .15 and abs(c[0]) < claro(c[1]): return mz(P2, P1, .4 + .4*n[2])
    return mz(F3, F5, min(1, max(0, .45 - n[2]*.6)))

PIEDRAS = ((-.115, 1.505, .078), (.105, 1.455, .085), (-.045, 1.385, .072), (.045, 1.575, .062))
f_panza = superficie(lambda g, e: V(0, 1.470, .055) + V(math.sin(math.radians(g))*math.cos(math.radians(e))*.318, math.sin(math.radians(e))*.225, math.cos(math.radians(g))*math.cos(math.radians(e))*.312), V(0, 1.470, .055))
def cuerpo(m):
    az = random.Random(11)
    m.pieza(NOMBRE, (0, 0, 0)); m.pieza('Cadera', (0, 1.200, -.030), NOMBRE); anillos(CADERA, m, lambda u, k, c, n: mz(F4, F5, min(1, max(0, .45 - n[2]*.6))), jit=.04)
    mechas(m, en_cadera, (1.21, 1.13, 1.06), .165, .056, .030, tono((F4, F5), (F3, F4)), 60, 300, 12, az=az, dobla=-.25)
    mechas(m, en_cadera, (1.12, 1.19, 1.26, 1.33), (.150, .165, .165, .150), .048, .026, lambda j, i: ((P2, P1) if j else (F2, F1)), -42, 42, (3, 4, 5, 6), az=az, dobla=-.22, abre=.24)
    m.pieza('Torso', (0, 1.360, -.030), 'Cadera'); T_ = [q for q in TRONCO if q[0] < 1.60]; anillos(T_, m, color_tronco, jit=.04)
    # la panza va aparte: se infla cuando toma aire
    m.pieza('Panza', (0, 1.470, .000), 'Torso'); q = lambda e, k=1.0: np.array([f_panza(g, e)[0]*V(k, 1, 1) + V(0, 0, 0) for g in np.linspace(-105, 105, 22)] + [V(math.sin(math.radians(g))*.27, 1.470 + math.sin(math.radians(e))*.225, -.02) for g in (90, 45, 0, -45, -90)])
    m.loft([q(e) for e in (-80, -62, -42, -20, 0, 20, 42, 62, 80)], lambda u, k, c, n: mz(P2, P1, .45 + .45*n[1]) if abs(c[0]) < .235 and n[2] > -.2 else F3, jit=.05)
    for x, y, r in PIEDRAS:                                                                                            # los bultos de las piedras que le cosieron adentro
        z = math.sqrt(max(0, 1 - (x/.318)**2 - ((y - 1.470)/.225)**2))*.312 + .055; bola(m, V(x, y, z - r*.42), (r, r*.92, r*.80), lambda u, k, c, n: mz(P2, P0, .55 + .4*n[1]), n=9, eje=Z, giro_=az.uniform(0, 1), jit=.05)
    sin = lambda g, e: abs(g) < 34 and -46 < e < 52
    mechas(m, f_panza, (60, 34, 8, -18, -44), .120, .046, .022, tono((P2, P1), (P1, P0)), -84, 84, 11, abre=.22, az=az, dobla=-.20, sin=sin)
    m.pieza('Pecho', (0, 1.760, .010), 'Torso'); m.loft([ovalo((0, q[0], q[1]), X, Z, q[2], q[3], q[4], n=20, p=2.25, fase=.5) for q in TRONCO if q[0] > 1.50], color_tronco, jit=.04)
    for sg in (1, -1):                                                                                                 # pectorales y dorsales
        m.loft([ovalo(V(sg*x, y, z), X, Z, a, b, n=10, p=2.2, fase=.5) for y, x, z, a, b in ((1.690, .185, .225, .060, .050), (1.730, .190, .238, .160, .108), (1.820, .202, .238, .200, .134), (1.910, .208, .212, .190, .118), (1.975, .202, .172, .130, .087), (2.005, .195, .145, .055, .046))], lambda u, k, c, n: mz(P2, P1, .5 + .4*n[1]) if abs(c[0]) < .20 else mz(F2, F3, .4), jit=.05)
        m.loft([ovalo(V(sg*x, y, z), X, Z, a, b, n=9, p=2.2, fase=.5) for y, x, z, a, b in ((1.500, .280, -.040, .050, .060), (1.600, .340, -.045, .090, .124), (1.730, .405, -.045, .116, .170), (1.860, .446, -.040, .106, .176), (1.960, .434, -.030, .064, .114))], lambda u, k, c, n: mz(F3, F5, .3 + .3*(n[2] < 0)), jit=.05)
    mechas(m, en_tronco, (1.98, 1.90, 1.82, 1.74, 1.66), (.175, .170, .165, .150, .140), .058, .032, tono((P2, P1), (P1, P0)), -33, 33, (5, 6, 5, 6, 5), abre=.34, az=az, hunde=-.075)      # la pechera
    mechas(m, en_tronco, (1.92, 1.82, 1.72, 1.62, 1.52), .185, .062, .034, tono((F3, F4), (F2, F3)), 52, 112, 5, az=az, abre=.34, hunde=-.03)
    mechas(m, en_tronco, (1.92, 1.82, 1.72, 1.62, 1.52), .185, .062, .034, tono((F3, F4), (F2, F3)), 248, 308, 5, az=az, abre=.34, hunde=-.03)
    mechas(m, en_tronco, (2.06, 1.96, 1.86, 1.76), .200, .070, .036, tono((F5, F6), (F4, F5)), 122, 238, 7, az=az, abre=.30)
    costura_panza(m)

def costura_panza(m):
    """La cicatriz del cuento de los siete cabritillos: hilo negro, puntadas grandes y torcidas, y una que se está soltando."""
    m.en('Panza'); az = random.Random(5); L = [(3*math.sin(e*.045), e) for e in np.linspace(66, -62, 24)]; P = m.pegar(['Panza'], [V(0, 1.470, .055) + (f_panza(g, e)[0] - V(0, 1.470, .055))*2.2 for g, e in L], [V(0, 1.470, .055) - f_panza(g, e)[0] for g, e in L]); m.trazo(P, .014, .006, rgb('#a9756b'), 'Pelo', lambda u: .7 + .5*math.sin(u*17))
    P = [q for q in P if q is not None]
    for i in range(1, len(P) - 1, 2):
        p, n = P[i]; d = uni(P[i + 1][0] - P[i - 1][0]); s = np.cross(n, d); s = uni(s + d*az.uniform(-.35, .35)); w = .050*az.uniform(.85, 1.2); m.tubo([p - s*w - n*.004, p - s*w*.55 + n*.014, p + n*.019, p + s*w*.55 + n*.014, p + s*w - n*.004], [.0085]*5, U2, 'Pelo', n=5, jit=.03)
        for e in (1, -1): m.gema(p + s*w*e + n*.003, n, .011, .005, rgb('#a9756b'), 'Pelo', n=6)


# ------------------------------------------------------------------------------ cabeza
HC = V(0, 2.300, .300)
def h_(x, y, z): return HC + V(x, y, z)
#          z     y     lado  arriba abajo
CRANEO = [(-.310, .025, .100, .090, .095), (-.270, .025, .185, .165, .165), (-.170, .022, .250, .212, .210), (-.030, .016, .272, .222, .218), (.085, .002, .258, .204, .205), (.180, -.024, .222, .168, .182), (.265, -.054, .178, .130, .150), (.340, -.076, .147, .104, .106),
          (.440, -.090, .128, .092, .080), (.550, -.100, .118, .084, .072), (.640, -.108, .106, .074, .064), (.705, -.114, .082, .056, .052), (.745, -.118, .048, .034, .032)]
def color_cabeza(u, k, c, n):
    q = c - HC; z = q[2]; a = abs(math.degrees(math.atan2(n[0], n[1] + 1e-9)))                                      # 0 arriba, 90 al costado
    if n[1] < -.55: return P1
    if z > .20: w = float(np.interp(z, (.20, .45, .74), (62, 40, 30))); return mz(F4, F3, min(1, max(0, (z - .2)/.5))) if a < w else mz(F1, P0, min(1, max(0, (z - .22)/.25)))
    if a < 62: return mz(F5, F4, min(1, max(0, (z + .2)/.35)))
    return mz(F3, F1, min(1, max(0, (z + .10)/.28)))

def cabeza(m):
    az = random.Random(17); m.pieza('Cuello', (0, 2.040, .070), 'Torso')
    m.loft([ovalo((0, y, z), X, Z, a, b, c, n=12, fase=.5) for y, z, a, b, c in ((1.960, .035, .285, .235, .265), (2.080, .075, .255, .215, .240), (2.200, .125, .235, .200, .220), (2.300, .160, .220, .180, .200))], lambda u, k, c, n: F4 if n[2] < .2 else P2, jit=.05)
    m.pieza('Cabeza', (0, 2.170, .170), 'Cuello'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=18, p=2.25, fase=.5) for z, y, a, b, c in CRANEO], color_cabeza)
    for sg in (1, -1):                                                                                                 # pómulos y bigoteras
        m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, n=10, p=2.2, fase=.5) for z, x, y, a, b in ((-.050, .175, -.085, .055, .060), (.030, .182, -.098, .102, .108), (.130, .165, -.108, .118, .112), (.225, .132, -.114, .098, .090), (.310, .105, -.120, .066, .060), (.370, .090, -.122, .030, .030))], lambda u, k, c, n: mz(F1, P0, .3 + .6*u) if n[1] > -.4 else P1, jit=.05)
        m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, c, n=10, p=2.2, fase=.5) for z, x, y, a, b, c in ((.470, .058, -.112, .040, .034, .034), (.530, .066, -.118, .068, .058, .050), (.620, .062, -.124, .070, .060, .052), (.690, .050, -.128, .056, .048, .042), (.735, .038, -.130, .028, .024, .022))], lambda u, k, c, n: P0 if n[1] < .55 else mz(F1, P0, .5), jit=.04)
    # el ceño: dos lomos de pelo oscuro que bajan hacia la nariz
    for sg in (1, -1): m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, n=8, p=2.2, fase=.5) for z, x, y, a, b in ((.030, .130, .165, .050, .030), (.090, .125, .160, .090, .052), (.165, .100, .118, .088, .050), (.230, .066, .064, .058, .036), (.290, .040, .024, .024, .018))], lambda u, k, c, n: mz(F5, F4, u), jit=.05)
    hocico(m); patillas(m, az); mandibula(m); nariz(m)

LABIO = [(.002, -.152, .764), (.044, -.160, .752), (.080, -.168, .716), (.101, -.174, .655), (.114, -.180, .570), (.128, -.184, .470), (.143, -.180, .370), (.166, -.160, .285), (.196, -.122, .215), (.218, -.074, .165)]          # del centro a la comisura: una sonrisa que sube
def linea_labio(sg, u, dy=0.0): return h_(*(curva([(i/(len(LABIO) - 1), V(sg*x, y + dy, z)) for i, (x, y, z) in enumerate(LABIO)], u)))
DIENTES = ((.030, .030, .0130), (.078, .034, .0135), (.128, .038, .0140), (.262, .120, .0260), (.385, .046, .0150), (.470, .056, .0170), (.560, .064, .0185), (.650, .060, .0180), (.735, .046, .0155), (.812, .032, .0120))          # lugar en el labio, largo y medio ancho
def hocico(m):
    m.en('Cabeza'); m.loft([ovalo(h_(0, y, z), X, Y, a, .030, n=10, fase=.5) for z, y, a in ((.120, -.150, .120), (.300, -.168, .115), (.480, -.170, .100), (.620, -.166, .080), (.705, -.160, .050))], lambda u, k, c, n: BOCA if n[1] < 0 else ENCIA, 'Piel')      # paladar
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'; m.pieza('Labio' + l, h_(sg*.085, -.110, .480), 'Cabeza')                           # el labio se levanta y se le ven las encías
        for k, (dy, dn, col) in enumerate(((.006, .0, F6), (.034, -.003, P0))):
            S_ = []
            for i in range(15): u = i/14; p = linea_labio(sg, u, dy); o = uni(V(sg*(.35 + .65*min(1, u*2.2)), -.10, max(.05, .95 - u*1.5))); a, b = ((.0165, .0135) if k == 0 else (.036, .0150)); f = min(1, .60 + u*3)*min(1, (1 - u)*5 + .35); S_.append(np.array([p + o*(dn + a*.75*math.cos(t))*1.0 + Y*b*f*math.sin(t)*(1.35 if k else 1) for t in (2*math.pi*(q + .5)/6 for q in range(6))]))
            m.loft(S_, col, 'Piel' if k == 0 else 'Pelo', jit=.03, jit_p=.02)
        m.en('Cabeza')
        for i, (u, L, w) in enumerate(DIENTES):                                                                        # los de arriba
            p = linea_labio(sg, u, .002); q = linea_labio(sg, min(1, u + .03), .002); t = uni(q - p); o = uni(np.cross(t, Y))*sg; o = o if o[0]*sg > -.2 else -o; p = p - o*.010; w_ = w
            m.loft([np.array([p + Y*(.010 - y) + t*w_*f*a + o*w_*f*b*.85 + o*(.012*math.sin(y/L*1.6) if i == 3 else 0) for a, b in ((1, .3), (.45, 1), (-.45, 1), (-1, .3), (-.7, -.8), (.7, -.8))]) for y, f in ((0, 1.0), (.012, 1.05), (.012 + L*.35, .86), (.012 + L*.72, .48), (.012 + L, .04))], [H1, H0, H0, H0, H0], 'Piel', jit=.02, jit_p=.02)
        for k, (z, y, L) in enumerate(((.545, -.030, .052), (.470, -.022, .066))):              # las arrugas de gruñir
            q = m.pegar(['Cabeza'], [h_(sg*(.030 + .022*i), .30, z + .012*i) for i in range(5)], [V(0, -1, 0)]*5); m.trazo(q, .0100, .007, F4, 'Pelo', lambda u: 1.1 - .8*u)
        for dx, dz in ((.100, .560), (.106, .600), (.100, .640), (.098, .580), (.094, .622)):
            q = m.pegar(['Cabeza'], [h_(sg*.5, -.105 - .030*((dx*1000) % 3)/2, dz)], [V(-sg, 0, 0)])[0]
            if q: m.gema(q[0], q[1], .0072, .004, F5, 'Pelo', n=5)

def patillas(m, az):
    m.en('Cabeza')
    for sg in (1, -1):
        for (x, y, z), d, L, w, a, b in (((.205, .060, .030), (1, .42, -.40), .165, .056, F4, F3), ((.215, .000, .030), (1, .16, -.44), .235, .066, F3, F2), ((.228, -.060, .015), (1, -.08, -.52), .330, .074, F2, F1), ((.222, -.120, .030), (1, -.36, -.46), .330, .074, F1, F0), ((.200, -.178, .045), (.86, -.70, -.36), .290, .068, P1, P0), ((.160, -.215, .060), (.62, -.95, -.22), .240, .060, P1, P0),
                                         ((.205, -.045, .090), (1, .02, -.42), .240, .058, F1, F0), ((.205, -.105, .105), (1, -.22, -.38), .250, .058, F1, F0), ((.185, -.155, .120), (.90, -.52, -.34), .220, .054, P1, P0), ((.190, .020, .080), (1, .22, -.52), .190, .050, F3, F1)):
            m.mechon(h_(sg*(x - .050), y, z + .075), (sg*d[0], d[1], d[2]*.52), L*az.uniform(.94, 1.08), w, w*.50, a, b, arriba=(sg*.25, .6, .8), dobla=(0, -.18, -.22), quilla=.5, perfil=MECHA)
    for x, y, z, d, L, w, a, b in ((.0, .222, .100, (.10, .75, 1), .165, .040, F5, F3), (.055, .222, .085, (.42, .80, .90), .150, .038, F5, F3), (-.055, .222, .085, (-.34, .85, .90), .175, .040, F5, F2), (.100, .212, .060, (.60, .80, .60), .130, .036, F5, F4), (-.100, .212, .060, (-.62, .80, .60), .135, .036, F5, F4)): m.mechon(h_(x, y - .03, z), d, L, w, w*.55, a, b, arriba=(0, 1, -.6), dobla=(0, -.85, .10), quilla=.5, perfil=MECHA)
    # copete y nuca: van aparte porque con la capucha puesta no caben
    m.pieza('Nuca', h_(0, .050, -.120), 'Cabeza')
    for x, y, z, d, L, w in ((0, .205, .070, (0, .75, .60), .150, .048), (.050, .212, .020, (.26, 1, .16), .190, .054), (-.052, .212, .020, (-.30, 1, .12), .185, .054), (0, .225, -.040, (.06, 1, -.30), .220, .058), (.075, .200, -.110, (.32, .8, -.75), .230, .060), (-.075, .200, -.110, (-.32, .8, -.75), .230, .060), (0, .175, -.190, (0, .55, -1), .250, .062)): m.mechon(h_(x, y - .035, z), d, L, w, w*.58, F6, F4, arriba=(0, .2, 1), dobla=(0, 0, -.40), quilla=.6)
    for x, y, z, L in ((0, .06, -.28, .26), (.13, .05, -.26, .25), (-.13, .05, -.26, .25), (.07, -.07, -.28, .26), (-.07, -.07, -.28, .26), (.21, -.02, -.21, .24), (-.21, -.02, -.21, .24)): m.mechon(h_(x, y + .03, z + .03), (x*1.3, -.60, -1), L, .072, .040, F5, F4, arriba=(x, .5, -1), dobla=(0, -.35, .10), quilla=.4)

def mandibula(m):
    m.pieza('Mandibula', h_(0, -.130, .070), 'Cabeza'); az = random.Random(19)
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=12, p=2.3, fase=.5) for z, y, a, b, c in ((.010, -.200, .120, .034, .045), (.110, -.214, .152, .036, .064), (.240, -.226, .136, .030, .064), (.380, -.232, .112, .026, .054), (.520, -.234, .096, .024, .046), (.630, -.232, .080, .022, .040), (.695, -.228, .052, .018, .028), (.720, -.226, .024, .010, .014))], lambda u, k, c, n: BOCA if n[1] > .7 else mz(P2, P0, .3 + .6*u), jit=.05)
    for sg in (1, -1):
        m.tubo([h_(sg*x, y, z) for x, y, z in ((.150, -.196, .110), (.137, -.206, .240), (.114, -.212, .380), (.097, -.214, .520), (.078, -.212, .640), (.040, -.210, .708), (0, -.210, .720))], [.008, .013, .013, .013, .013, .012, .011], F6, 'Piel', n=6, jit=.03)      # labio de abajo
        for z, x, L, w in ((.668, .058, .096, .0205), (.580, .084, .040, .0135), (.500, .094, .046, .0150), (.415, .104, .050, .0160), (.330, .116, .044, .0150)):
            c = h_(sg*x, -.206, z); m.loft([np.array([c + V(0, y, 0) + V(math.cos(t)*w*f*.85, 0, math.sin(t)*w*f) + V(sg*.006*(y/L), 0, 0) for t in (2*math.pi*(q + .5)/6 for q in range(6))]) for y, f in ((-.012, 1), (L*.35, .86), (L*.72, .5), (L, .04))], [H1, H0, H0, H0], 'Piel', jit=.02, jit_p=.02)
        m.loft([biselada(h_(sg*.016, -.206 + y, .706), X, Z, .0135*f, .010*f, .4) for y, f in ((-.010, 1), (.022, 1), (.034, .7))], [H1, H0, H0], 'Piel', jit=.02)
    for j, (z, L, W) in enumerate(((.655, .120, .046), (.600, .185, .064), (.530, .225, .082), (.455, .200, .094), (.375, .160, .102))):                                # barba de chivo: cinco filas tupidas
        for i, x in enumerate((-1, -.34, .34, 1) if j % 2 else (-.7, 0, .7)): k = 1 - .30*abs(x); m.mechon(h_(x*W*.86, -.246, z), (x*.30, -1, .14 - .10*j), L*k*az.uniform(.92, 1.08), .036, .022, P2 if (i + j) % 2 else P1, P0, arriba=(x*.4, .1, 1), dobla=(-x*.10, 0, -.42), quilla=.5, perfil=((0, .95), (.35, 1), (.72, .58), (1, 0)))
    for sg in (1, -1):
        for z, L in ((.10, .20), (.22, .18), (.34, .15)): m.mechon(h_(sg*.115, -.262, z), (sg*.35, -1, -.30), L, .050, .028, P2, P0, arriba=(sg, 0, .6), dobla=(0, 0, -.3), quilla=.4)
    m.pieza('Lengua0', h_(0, -.200, .260), 'Mandibula'); Q = [(.250, -.196, .064, .014), (.380, -.192, .072, .018), (.470, -.194, .070, .018)]; f = lambda q: ovalo(h_(0, q[1], q[0]), X, Y, q[2], q[3], q[3]*.8, n=10, p=2.2, fase=.5); co = lambda u, k, c, n: LENGUA if n[1] > .2 else mz(LENGUA, BOCA, .45)
    m.loft([f(q) for q in Q], co, 'Piel', jit=.03); m.pieza('Lengua1', h_(0, -.194, .460), 'Lengua0'); m.loft([f(q) for q in ((.440, -.194, .068, .017), (.540, -.198, .066, .016), (.620, -.204, .054, .013), (.665, -.208, .030, .008))], co, 'Piel', jit=.03)

def nariz(m):
    m.pieza('Nariz', h_(0, -.085, .690), 'Cabeza'); c = h_(0, -.082, .765)
    m.loft([ovalo(c + V(0, y, z), X, Y, a, b, d, n=12, p=2.3, fase=.5) for z, y, a, b, d in ((-.070, -.004, .046, .040, .036), (-.030, .002, .072, .056, .050), (.012, .004, .070, .053, .046), (.040, .004, .046, .034, .030))], lambda u, k, cc, n: U0 if n[1] > .6 else U1 if n[1] > -.1 else U2, 'Piel', jit=.03)
    for sg in (1, -1): m.caja(c + V(sg*.028, -.012, .034), X, Y, uni(V(sg*.45, -.1, 1)), (.012, .014, .012), U2, 'Pelo', b=.4)
    m.gema(c + V(-.022, .036, .024), uni(V(-.2, .8, .6)), .015, .006, H0, 'Brillo', n=6); m.tubo([c + V(0, -.036, .022), c + V(0, -.075, .000)], [.007, .006], U2, 'Pelo', n=4)

def oreja(m, sg):
    """Oreja de lobo: triángulo hondo con pelusa. La derecha está mordida y la izquierda lleva un cencerro de aro."""
    l = 'D' if sg > 0 else 'I'; b = h_(sg*.150, .185, -.045); m.pieza('Oreja' + l, b, 'Cabeza'); U = uni(V(sg*.36, 1, -.10)); N = uni(V(sg*.34, .02, 1) - U*np.dot(V(sg*.34, .02, 1), U)); W = np.cross(U, N)*sg; H_ = .500
    fo = ((-.10, .066), (0, .088), (.16, .106), (.36, .114), (.58, .092), (.78, .053), (.92, .021), (1.0, .002)); an = lambda t: float(np.interp(t, [a for a, _ in fo], [q for _, q in fo])); K = 9
    muerde = lambda t, x: (.048*gau(t, .50, .055) + .030*gau(t, .64, .035)) if sg < 0 and x > .5 else 0.0
    def pt(t, x, k): w = an(t); return b + U*H_*t + W*(w*x - muerde(t, x)*max(0, x)) + N*((.030*(x*x) - .018)*min(1, w/.07) + k) - N*.040*t*t + W*.030*t
    ts = (-.10, 0, .12, .26, .40, .48, .55, .62, .72, .84, .94, 1.0); xs = np.linspace(-1, 1, K)
    atras = [np.array([pt(t, x, .0) for x in xs] + [pt(t, x, -(.066*(1 - x*x)*(1 - t)**.8 + .006*(1 - t))) for x in xs[::-1][1:-1]]) for t in ts]; m.loft(atras, lambda u, k, c, n: mz(F6, F5, .3 + .4*u) if np.dot(n, N) < .25 else F4, jit=.05)
    malla = [[(pt(t, x*.74, .006 - .020*(1 - (x)**2)*(1 - t)), N) for x in xs] for t in (.02, .14, .28, .42, .55, .68, .82)]; tela(m, malla, .004, lambda u, v, c, n: mz(K1, K0, .25 + .5*u + .35*abs(v - .5)), 'Piel', jit=.05)
    for x, d, L in ((-.55, -.10, .22), (-.20, -.02, .28), (.18, .04, .27), (.52, .12, .22)): m.mechon(pt(.20, x, .004), uni(U + W*d + N*.22), L, .032, .018, P1, P0, arriba=N, dobla=-N*.12, quilla=.4)
    for x, d in ((-.8, -.5), (0, 0), (.8, .5)): m.mechon(pt(-.04, x*.8, -.05), uni(U*.5 + W*d - N*.8), .180, .052, .030, F6, F5, arriba=-N, dobla=-Y*.3, quilla=.4)
    if sg > 0: p = pt(.52, .93, .0); m.pieza('Cencerro', p, 'OrejaD'); aro(m, p + uni(W*.6 - Y)*.026, uni(N + W*.4), .030, .0070, O1, n=10, n2=5); c = p + uni(W*.35 - Y)*.080; m.loft([ovalo(c + Y*y, X, Z, a, a*.72, n=8, p=2.6, fase=.5) for y, a in ((.036, .010), (.032, .022), (-.012, .031), (-.034, .040), (-.038, .034))], lambda u, k, cc, n: O2 if k % 2 else O1, 'Metal', jit=.04); bola(m, c - Y*.040, .011, O3, 'Metal', n=6)
    return b

TC = V(0, -.010, .040)
def en_cara(m, az, el): a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); return m.pegar(['Cabeza'], [HC + TC + d*1.4], [-d])[0]
def pelusa(m):
    """Pelo corto y tupido por toda la cara: nace en la nariz y corre hacia la nuca, con los colores de la máscara de un lobo."""
    m.en('Cabeza'); az = random.Random(29); foco = h_(0, -.060, .820)
    def mata(q, L, w, g, a, b, abre=.20, sube=0.0):
        if q is None: return
        p, n = q; d = p - foco; d = uni(d - n*np.dot(d, n) + Y*sube); r = m.pegar(['Cabeza'], [p + d*L*.72 + n*.30], [-n])[0]; d = uni(r[0] + n*.012 - p) if r is not None and np.linalg.norm(r[0] - p) < L*1.3 else d; la = np.cross(n, d); m.mechon(p - n*.012 - d*.018, uni(d + n*abre + la*az.uniform(-.16, .16)), L*az.uniform(.86, 1.14), w, g, a, b, arriba=n, dobla=-n*.16, quilla=.4, perfil=MECHA, jit_p=.07)
    for sg in (1, -1):
        for j, (e, cs) in enumerate(((40, (F5, F4)), (28, (F4, F3)), (16, (F3, F2)), (4, (F2, F1)), (-8, (F1, F0)), (-20, (P1, P0)), (-32, (P1, P0)))):                      # mejillas
            for i in range(5): a = 58 + 15*i + (7 if j % 2 else 0); mata(en_cara(m, sg*a, e), .125, .034, .018, cs[0], cs[1])
        for a, e, cs in ((66, 52, (F5, F4)), (82, 54, (F6, F4)), (52, 62, (F5, F4)), (70, 66, (F6, F5))): mata(en_cara(m, sg*a, e), .130, .036, .020, *cs)
        for j, (z, cs) in enumerate(((.560, (F3, F2)), (.500, (F3, F2)), (.440, (F4, F3)), (.380, (F4, F3)), (.320, (F5, F4)))):                                              # lomo del hocico
            for x in ((.020, .062) if j % 2 else (.0, .042, .080)):
                if x == 0 and sg < 0: continue
                q = m.pegar(['Cabeza'], [h_(sg*x, .35, z)], [V(0, -1, 0)])[0]; mata(q, .080, .022, .011, *cs, abre=.13)
        for z, y, cs in ((.500, -.070, (F1, F0)), (.440, -.060, (F1, F0)), (.380, -.085, (P1, P0)), (.380, -.045, (F2, F0)), (.320, -.062, (F1, P0)), (.300, -.100, (P1, P0)), (.260, -.050, (F1, F0)), (.250, -.095, (P1, P0))): mata(m.pegar(['Cabeza'], [h_(sg*.5, y, z)], [V(-sg, 0, 0)])[0], .095, .026, .013, *cs, abre=.15)
        # la raya oscura que baja del lagrimal por el costado del hocico, como en los lobos de verdad
        P = [en_cara(m, sg*a, e) for a, e in ((14, 22), (12.5, 16), (11.5, 10), (11, 5))]; m.trazo(P, .026, .007, F5, 'Pelo', lambda u: 1 - .85*u)
    for j, e in enumerate((66, 78, 90)):
        for i in range(5): mata(en_cara(m, (i - 2)*17 + (8 if j % 2 else 0), e), .115, .036, .020, F6, F5, sube=.06)

EJE_OJO = {}
def ojo(m, sg):
    """Ojo de lobo: rasgado, ámbar, con el borde negro. La pupila gira adentro y el párpado baja como una persiana."""
    l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*33, 24); n = uni(V(sg*.46, .16, 1)); R = .150; c = p + n*.004 - n*(R - .036); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R)
    def tapa(ang, r, col, mat, off=(0, 0), ex=1.0, ey=1.0, n_=16, anillos=(1, .66, .30), jit=.01, corte=None):
        def q(f):
            o = []
            for k in range(n_):
                a = 2*math.pi*(k + .5)/n_; x, y = math.cos(a)*ex*ang*f + off[0], math.sin(a)*ey*ang*f + off[1]
                if corte: x, y = corte(x, y)
                x, y = math.radians(x), math.radians(y); o.append(c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r)
            return np.array(o)
        m.loft([q(f) for f in anillos], col, mat, (False, True), jit, .0)
    def almendra(k): return lambda x, y: (x, max(-20*k + x*sg*.34, min(y + x*sg*.10, 24*k + x*sg*.40)))              # la punta de afuera, más alta: mirada de cazador
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(39.5, R + .005, U2, 'Pelo', ex=1.05, ey=1.0, anillos=(1, .9), corte=almendra(1.16)); tapa(35, R + .009, rgb('#fff3cf'), 'Ojo', ex=1.0, ey=1.0, corte=almendra(1.0))
    m.pieza('Pupila' + l, c, 'Cabeza'); off = (-sg*5.0, 2.5); tapa(19.5, R + .0125, U2, 'Pelo', off, anillos=(1, .8)); tapa(17.6, R + .0150, V(1, 1, 1), 'Iris', off, anillos=(1, .72)); tapa(13.4, R + .0170, V(1, 1, 1), 'IrisLuz', (off[0], off[1] - 3.2), anillos=(1, .72)); tapa(6.6, R + .0205, U2, 'Pelo', off, n_=12, anillos=(1, .6)); tapa(4.2, R + .0240, H0, 'Brillo', (off[0] + 5.6, off[1] + 7.6), n_=8, anillos=(1, .5)); tapa(2.0, R + .0240, H0, 'Brillo', (off[0] - 5.6, off[1] - 6.4), n_=6, anillos=(1, .5))
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .027; filas = []
    for e, k0 in ((26, 1.012), (31, 1.012), (38, 1), (50, 1), (64, .990), (80, .965), (98, .930), (112, .82), (128, .54)):
        f = []
        for x, k1 in ((-60, .70), (-52, .90), (-43, 1), (-33, 1), (-22, 1), (-11, 1), (0, 1), (11, 1), (22, 1), (33, 1), (43, 1), (52, .90), (60, .70)): xx = math.radians(x); y = math.radians(e + x*sg*(.36 if e < 36 else .20 if e < 45 else .06)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .008, lambda uu, v, cc, nor: F6 if uu < .16 else (F5 if uu < .30 else F4), jit=.05)

def equis(m, sg):
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; p = c + n*(R + .038); m.pieza('Equis' + l, p, 'Cabeza', .002)
    for a in (1, -1): d = uni(s + u*a); m.caja(p, np.cross(d, n), n, d, (.015, .010, .076), H0, 'Ojo', b=.5, jit=0)
    m.pieza('Feliz' + l, p, 'Cabeza', .002); q = []
    for x, y in ((-26, -9), (-19, 0), (-10, 7), (0, 10), (10, 7), (19, 0), (26, -9)): a, b = math.radians(x), math.radians(y + x*sg*.18); q.append(c + (s*math.sin(a) + (n*math.cos(b) + u*math.sin(b))*math.cos(a))*(R + .038))
    m.tubo(q, [.007, .012, .0145, .0155, .0145, .012, .007], H0, 'Ojo', n=6, jit=0)

def ceja(m, sg):
    l = 'D' if sg > 0 else 'I'; p, nn = en_cara(m, sg*32, 46); m.pieza('Ceja' + l, p, 'Cabeza'); P = [en_cara(m, sg*a, e) for a, e in ((9, 32), (18, 40), (30, 47), (43, 51), (57, 52))]
    for (q0, n0), (q1, n1), w in zip(P[:-1], P[1:], (.032, .040, .038, .032)): d = uni(q1 - q0); m.mechon(q0 + n0*.020 - d*.02, d + n0*.14, np.linalg.norm(q1 - q0)*1.95, w, .032, U2, F5, arriba=n0, dobla=-n0*.05, quilla=.3, perfil=((0, .75), (.35, 1), (.75, .66), (1, 0)))

def cicatriz(m):
    """Un tajo del leñador que le cruza el ojo izquierdo, de la frente a la mejilla."""
    m.en('Cabeza'); L = [(41, 62), (39, 55), (37, 48)]; L2 = [(29, 6), (27, -2), (24, -10), (22, -17)]
    for Q in (L, L2): P = [en_cara(m, a, e) for a, e in Q]; m.trazo(P, .013, .008, rgb('#e08d84'), 'Piel', lambda u: .55 + .6*math.sin(math.pi*u)); m.trazo(P, .020, .003, rgb('#8d5a64'), 'Pelo', lambda u: .55 + .6*math.sin(math.pi*u))

CK, KH = V(0, 2.190, .200), 1.13                                # la cabeza se modela cómoda y después crece: en estos monstruos la cara es lo que se mira
def hk(x, y, z): return CK + (h_(x, y, z) - CK)*KH
def de_cabeza(m):
    o = []
    for n in m.orden:
        q = n
        while q and q != 'Cabeza': q = m.piezas[q]['padre']
        if q: o.append(n)
    return o
def agranda(m):
    escalar(m, de_cabeza(m) + ['CapuchaC']*('CapuchaC' in m.piezas), CK, KH)
    for l, (c, n, s, u, R) in list(EJE_OJO.items()): EJE_OJO[l] = (CK + (c - CK)*KH, n, s, u, R*KH)

MELENA = {}; N_MEL = 15
def melena(m):
    """La gola de pelo: tres filas que cuelgan del cuello y se erizan con un solo número."""
    az = random.Random(23)
    for j, (y, r, L0_, w) in enumerate(((2.030, .235, .330, .078), (2.110, .225, .310, .074), (2.190, .210, .270, .068))):
        for i in range(N_MEL):
            g = 360*(i + (.5 if j % 2 else 0))/N_MEL; d = polar(g); c = math.cos(math.radians(g)); k = (1 - c)/2; A = V(d[0]*r, y, .055 + .050*j + d[2]*r*.92); v = uni(-Y*(.95 - .25*k) + d*(.40 + .22*abs(d[0]) + .10*k)); n = uni(d + Y*.35); L = L0_*(1.10 - .22*k + .10*az.uniform(-1, 1)); nom = f'Melena{j}_{i}'; m.pieza(nom, A, 'Cuello'); MELENA[j, i] = (g, v, n)
            a, b = ((P2, P0) if k < .10 else (P1, F0) if k < .20 else (F2, F1) if k < .42 else (F4, F3) if k < .66 else (F6, F5)); s = uni(np.cross(Y, d))
            for e, f, q in ((0, 1.0, 0), (.62, .80, .02), (-.62, .78, .02)): m.mechon(A - n*(.018 + q) + s*w*e*.8, uni(v + s*e*.34), L*f, w*(1 if e == 0 else .74), w*.50, mz(a, b, .15 if e == 0 else 0), mz(b, a, .0 if e == 0 else .35), arriba=n, dobla=-n*.22, quilla=.5, perfil=MECHA)


# ------------------------------------------------------------------------------ brazos
HOMBRO, CODO, MUNECA = V(.545, 1.950, .010), V(.935, 1.625, -.080), V(1.205, 1.260, .110); EJES_MANO, EJES = {}, {}
def brazo(m, sg):
    l = 'D' if sg > 0 else 'I'; az = random.Random(40 + sg); H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W - C); LB, LA = np.linalg.norm(C - H), np.linalg.norm(W - C)
    m.pieza('Hombro' + l, (sg*.220, 1.960, .015), 'Torso'); m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=12, fase=.5) for x, y, z, a, b in ((.260, 1.925, .010, .110, .150), (.385, 1.945, .010, .165, .195), (.505, 1.950, .010, .192, .208), (.612, 1.918, .005, .172, .188), (.692, 1.876, .000, .116, .126), (.725, 1.855, .000, .052, .058))], lambda u, k, c, n: mz(F3, F4, .3 + .4*(n[2] < 0)), jit=.05)
    m.pieza('Brazo' + l, H, 'Hombro' + l); rb = lambda t: float(np.interp(t, (-.05, .12, .38, .66, .90, 1.05), (.140, .172, .164, .130, .110, .102))); m.hueso(H - d*.03, C + d*.015, [(t, rb(t)*.96, rb(t)*1.04, rb(t)) for t in (0, .12, .38, .66, .90, 1)], lambda u, k, c, n: mz(F3, F4, .25 + .5*max(0, -n[1])), n=12, jit=.05)
    fb = alrededor(H, C, V(sg, .4, 0), lambda g, t: rb(t)); mechas(m, fb, (.05, .24, .43, .62, .80), (.200, .195, .185, .170, .150), .062, .034, tono((F4, F5), (F2, F3)), -115, 115, 7, baja=1, az=az, abre=.32, dobla=-.22); mechas(m, fb, (.10, .34, .58, .82), .130, .052, .026, tono((F2, F3), (F1, F2)), 128, 232, 4, baja=1, az=az, abre=.22)
    m.pieza('Antebrazo' + l, C, 'Brazo' + l); ra = lambda t: float(np.interp(t, (-.05, .10, .32, .62, .88, 1.02), (.106, .132, .146, .122, .092, .084))); m.hueso(C - e*.03, W + e*.010, [(t, ra(t), ra(t)*1.05, ra(t)) for t in (0, .10, .32, .62, .88, 1)], lambda u, k, c, n: mz(F2, F4, .2 + .5*max(0, -n[1])), n=12, jit=.05)
    fa = alrededor(C, W, V(sg, .35, -.35), lambda g, t: ra(t)); mechas(m, fa, (.04, .22, .40, .58, .76), (.210, .200, .180, .155, .130), .056, .032, tono((F4, F5), (F2, F3)), -110, 110, 7, baja=1, az=az, abre=.34, dobla=-.22); mechas(m, fa, (.12, .36, .60, .82), .120, .048, .024, tono((F2, F3), (F1, F2)), 125, 235, 4, baja=1, az=az, abre=.22)
    for g, L in ((150, .24), (180, .28), (210, .25), (165, .20), (195, .21)): o, n = fb(g - 60 if False else g, .98); m.mechon(C - n*.02 - e*.02, uni(n*.8 - e*.65), L, .056, .034, F5, F3, arriba=n, dobla=-Y*.30, quilla=.4)                      # el mechón del codo
    mano(m, sg, W, e)

def mano(m, sg, W, d):
    """Garra de lobo: palma ancha con almohadillas, tres dedos gruesos y pulgar, todos con uña negra. La izquierda va enharinada: así engañó a los cabritos."""
    l = 'D' if sg > 0 else 'I'; n = uni(-X*sg - d*np.dot(-X*sg, d)); s = np.cross(n, d)*sg; EJES_MANO[l] = (d, n, s); ha = sg > 0; c0, c1, c2 = (F3, F2, F4) if not ha else (N1, N0, rgb('#cfd3da')); az = random.Random(60 + sg)
    m.pieza('Mano' + l, W, 'Antebrazo' + l); b = lambda t, hs, hn, f=.45: biselada(W + d*t, s, n, hs, hn, f); m.loft([b(-.030, .072, .066), b(.014, .088, .072), b(.070, .108, .076), b(.120, .112, .068), b(.146, .096, .050)], lambda u, k, c, nn: mz(c0, c2, .5) if np.dot(nn, n) > .3 else mz(c0, c1, .4), jit=.05)
    for x, t, r in ((0, .050, .046), (.056, .108, .030), (0, .118, .031), (-.056, .108, .030)): bola(m, W + d*t + s*x + n*.062, (r, r*.85, .020), K1 if not ha else mz(K1, N0, .5), 'Piel', n=8, eje=n, jit=.04)
    for j, t in enumerate((-.010, .038, .086)):
        for i in range(4): m.mechon(W + d*t + s*(.052*(i - 1.5)) - n*(.060 - .004*j), uni(d - n*.20 + s*az.uniform(-.15, .15)), .125, .036, .018, mz(c2, c0, .5*(i % 2)), c1, arriba=-n, dobla=n*.18, quilla=.35, perfil=MECHA)
    A = W + d*.132; m.pieza('Dedos' + l, A, 'Mano' + l); cu = math.radians(14)
    def tramo(p, a, L, r0, r1, tapas=(True, True)):
        dd = uni(d*math.cos(a) + n*math.sin(a)); nn = uni(np.cross(s, dd)); m.loft([ovalo(p + dd*L*t, s, nn, r0*(1 - t) + r1*t if 0 < t < 1 else (r0 if t == 0 else r1)*.86, (r0*(1 - t) + r1*t)*(.95 if 0 < t < 1 else .82), n=8, p=2.2, fase=.5) for t in (0, .22, .78, 1)], lambda u, k, c, q: mz(c0, c1, .5) if np.dot(q, n) < .2 else mz(c0, K1, .4), 'Pelo', tapas, jit=.05); return p + dd*L
    fin = []
    for q, L, r in ((.074, .088, .0405), (0, .098, .0425), (-.074, .086, .0395)): tramo(A + s*q - d*.020, cu*.4, .052, r*1.16, r*1.12); fin.append((tramo(A + s*q, cu, L, r, r*.95), r))
    B = A + uni(d*math.cos(cu) + n*math.sin(cu))*.090; m.pieza('Puntas' + l, B, 'Dedos' + l)
    for p, r in fin: e = tramo(p - d*.005, cu*2.6, .064, r*.98, r*.84); dd = uni(d*math.cos(cu*2.6) + n*math.sin(cu*2.6)); m.mechon(e - dd*.018, dd, .118, r*.62, r*.78, U2, U0, arriba=uni(np.cross(s, dd))*-1, dobla=n*.55, quilla=1.0, mat='Piel', perfil=((0, .8), (.25, 1), (.65, .62), (1, 0)), jit_p=.02)
    T = W + s*.080 + d*.034 + n*.020; m.pieza('Pulgar' + l, T, 'Mano' + l); td = uni(s*.62 + d*.62 + n*.42); tn = uni(np.cross(td, np.cross(n, td))); ts = np.cross(td, tn); q = lambda t, r: ovalo(T + td*t, ts, tn, r, r, n=8, p=2.2, fase=.5)
    m.loft([q(-.020, .038), q(.006, .049), q(.058, .045), q(.110, .039), q(.130, .029)], lambda u, k, c, nn: mz(c0, c1, .5) if k % 2 else c0, jit=.04); m.mechon(T + td*.112, td, .105, .026, .031, U2, U0, arriba=-tn, dobla=tn*.5, quilla=1.0, mat='Piel', perfil=((0, .8), (.25, 1), (.65, .62), (1, 0)), jit_p=.02)


# ------------------------------------------------------------------------------ patas de lobo: rodilla adelante, corvejón atrás
INGLE, RODILLA, CORVEJON, PLANTA = V(.190, 1.170, -.030), V(.285, .800, .150), V(.275, .405, -.180), V(.285, .062, .045)
def pierna(m, sg):
    l = 'D' if sg > 0 else 'I'; az = random.Random(80 + sg); H, R, K, G = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, CORVEJON, PLANTA)); d, e, h = uni(R - H), uni(K - R), uni(G - K)
    m.pieza('Muslo' + l, H, 'Cadera'); rm = lambda t: float(np.interp(t, (-.08, .10, .36, .66, .90, 1.05), (.150, .186, .196, .160, .124, .100))); m.hueso(H - d*.045, R + d*.02, [(t, rm(t)*.90, rm(t), rm(t)*1.10) for t in (0, .10, .36, .66, .90, 1)], lambda u, k, c, n: mz(F3, F4, .3 + .4*(n[2] < 0)), n=12, jit=.05)
    fm = alrededor(H, R, V(sg, 0, 0), lambda g, t: rm(t)); mechas(m, fm, (.05, .22, .39, .56, .73, .90), (.205, .205, .200, .185, .165, .140), .062, .034, tono((F4, F5), (F2, F3)), 0, 360, (11, 11, 11, 10, 9, 8), baja=1, az=az, abre=.28, dobla=-.22, sin=lambda g, t: 140 < g % 360 < 215 and t < .5)
    m.pieza('Canilla' + l, R, 'Muslo' + l); rc = lambda t: float(np.interp(t, (-.05, .10, .30, .62, .90, 1.04), (.108, .126, .118, .084, .068, .062))); m.hueso(R - e*.03, K + e*.01, [(t, rc(t)*.92, rc(t), rc(t)*1.12) for t in (0, .10, .30, .62, .90, 1)], lambda u, k, c, n: mz(F2, F4, .3 + .4*(n[2] < 0)), n=11, jit=.05)
    fc = alrededor(R, K, V(sg, 0, 0), lambda g, t: rc(t)); mechas(m, fc, (.06, .26, .46, .66), (.190, .185, .165, .130), .054, .030, tono((F4, F5), (F2, F3)), 0, 360, (9, 9, 8, 7), baja=1, az=az, abre=.30, dobla=-.22)
    for g, L in ((-.5, .22), (0, .27), (.5, .23)): m.mechon(K - e*.10 + V(sg*g*.06, 0, -.04), uni(V(sg*g*.4, -.75, -1)), L, .050, .030, F5, F3, arriba=(0, .4, -1), dobla=(0, -.35, 0), quilla=.4)                                    # espolón de pelo del corvejón
    m.pieza('Pie' + l, K, 'Canilla' + l); LP = np.linalg.norm(G - K); rp = lambda t: float(np.interp(t, (-.05, .10, .5, .85, 1.0), (.066, .076, .066, .074, .080))); m.hueso(K - h*.02, G, [(t, rp(t), rp(t), rp(t)) for t in (0, .10, .5, .85, 1)], lambda u, k, c, n: mz(F1, F3, .3 + .4*(n[2] < 0)), n=10, jit=.05)
    fp = alrededor(K, G, V(sg, 0, 0), lambda g, t: rp(t)); mechas(m, fp, (.02, .28, .54), (.150, .140, .125), .042, .022, tono((F3, F4), (F1, F2)), 0, 360, 7, baja=1, az=az, abre=.24, dobla=-.2)
    # la pata: cuatro dedos anchos con uña
    c = G + V(0, 0, .012); m.loft([ovalo(V(G[0], y, z), X, Y, a, b, q, n=12, p=2.4, fase=.5) for z, y, a, b, q in ((G[2] - .075, .060, .060, .050, .058), (G[2] - .045, .068, .098, .070, .066), (G[2] + .040, .072, .126, .076, .070), (G[2] + .115, .066, .132, .062, .064), (G[2] + .150, .058, .112, .042, .054))], lambda u, k, cc, n: K1 if n[1] < -.6 else mz(F1, F2, .3), jit=.05)
    m.pieza('Garra' + l, V(G[0], .052, G[2] + .105), 'Pie' + l)
    for dx, L, r, ab in ((-.094, .125, .0410, -.24), (-.033, .160, .0440, -.07), (.033, .160, .0440, .07), (.094, .125, .0410, .24)):
        dr = uni(V(ab, 0, 1)); la = uni(np.cross(Y, dr)); b = V(G[0] + dx, .050, G[2] + .105); q = lambda t, y, w, k: ovalo(b + dr*t*L + Y*y, la, Y, r*w, r*k, r*k*.95, n=8, p=2.3, fase=.5)
        m.loft([q(-.20, .010, .85, .85), q(.10, .018, 1.0, 1.15), q(.45, .012, 1.04, 1.05), q(.75, .004, 1.0, .98), q(1.0, -.006, .74, .74)], lambda u, k, cc, n: K1 if n[1] < -.6 else mz(F1, F0, .5*max(0, n[1])), jit=.05); t = b + dr*L*.90 + Y*.008; m.mechon(t, uni(dr - Y*.16), .105, r*.50, r*.62, U2, U0, arriba=Y, dobla=-Y*.35, quilla=1.0, mat='Piel', perfil=((0, .8), (.25, 1), (.65, .62), (1, 0)), jit_p=.02)


# ------------------------------------------------------------------------------ cola: una escoba de pelo con la punta chamuscada y vendada
COLA = [V(0, 1.130, -.270), V(0, 1.080, -.420), V(.010, .960, -.560), V(.020, .810, -.660), V(.030, .650, -.710), V(.040, .490, -.705), V(.050, .340, -.660)]; PUNTA_COLA = V(.052, .250, -.620)
def cola(m):
    pa = 'Cadera'; az = random.Random(31); nT = len(COLA) - 1; rr = lambda u: float(np.interp(u, (0, .2, .5, .8, 1), (.080, .110, .125, .100, .055)))
    for i in range(nT):
        a, b = COLA[i], COLA[i + 1]; d = uni(b - a); nom = f'Cola{i}'; m.pieza(nom, a, pa); pa = nom; S, N = marco(d, V(0, .3, -1)); L = np.linalg.norm(b - a); q = lambda t: ovalo(mz(a, b, t), S, N, rr((i + t)/nT), rr((i + t)/nT), n=9, p=2.2, fase=.5); que = i == nT - 1
        m.loft([q(-.06), q(.3), q(.7), q(1.06)], F6 if que else F5, jit=.05); f = alrededor(a, b, N, lambda g, t: rr((i + t)/nT))
        if not que: mechas(m, f, (.0, .5), (.250 - .012*i, .235 - .012*i), .066, .036, tono(((F5, F6) if i > 3 else (F4, F5)), ((F3, F4) if i > 3 else (F2, F3))), 0, 360, (9, 9), baja=1, az=az, abre=.52, dobla=-.35)
        else:
            mechas(m, f, (.55, .95), (.120, .100), .030, .018, tono((U2, U2), (U1, F6)), 0, 360, (8, 7), baja=1, az=az, abre=.40, dobla=.2, desv=.7)                                 # pelo quemado, corto y crespo
            for k in range(4): t = -.05 + .16*k; r = rr((i + max(0, t))/nT) + .022; ld = .016*(1 if k % 2 else -1); qv = lambda tt, r_: np.array([p + d*ld*np.dot(uni(p - mz(a, b, tt)), S) for p in ovalo(mz(a, b, tt), S, N, r_, r_, n=10, p=2.2, fase=.5)]); m.loft([qv(t - .10, r - .014), qv(t - .07, r + .002), qv(t + .07, r), qv(t + .10, r - .014)], P0 if k % 2 else P1, jit=.03)
            o = mz(a, b, .25) + N*.105; [m.mechon(o, uni(N*.5 + S*e*1.0 + d*.15), .115, .030, .010, P1, P0, arriba=d, dobla=-Y*.35, perfil=((0, .5), (.55, 1), (1, .6))) for e in (1, -1)]; bola(m, o, .026, P1, n=7)                                      # el nudo


def efectos_de(m): return [n for n in m.orden if m.piezas[n]['escala'] < .5]

def ropa(n, modulo='lobo_feroz_ropa'):
    def f(m): import importlib; return getattr(importlib.import_module(modulo), n)(m)
    return f
PARTES = dict(cuerpo=cuerpo, cabeza=cabeza, orejas=lambda m: (oreja(m, 1), oreja(m, -1)), ojos=lambda m: [f(m, sg) for f in (ojo, equis, ceja) for sg in (1, -1)], cicatriz=cicatriz, pelusa=pelusa, caperuza=ropa('caperuza'), agranda=agranda, melena=melena, brazos=lambda m: (brazo(m, 1), brazo(m, -1)), patas=lambda m: (pierna(m, 1), pierna(m, -1)), cola=cola,
              baja=ropa('capucha_baja'), esclavina=ropa('esclavina'), lazo=ropa('lazo'), capa=ropa('capa'),
              **{n: ropa(n, 'lobo_feroz_trofeos') for n in ('casa', 'paja', 'palos', 'munequera', 'cinto', 'disfraz', 'alforjas', 'puestos', 'hacha')}, oveja=ropa('oveja', 'lobo_feroz_oveja'), efectos=ropa('efectos', 'lobo_feroz_efectos'))
def armar(m, partes=None):
    for d in (EJES, EJES_MANO, EJE_OJO, MELENA): d.clear()
    for n, f in PARTES.items():
        if partes is None or n in partes: f(m)

def construir(con_clips=True, escala=ESCALA, solo=None):
    m = Modelo(NOMBRE, 5); materiales(m); armar(m); m.hornear_luz(sin_mats=LUCES, sin_piezas=efectos_de(m), dirs=90)
    if con_clips: import lobo_feroz_clips as C; C.animar(m, sys.modules[__name__], escala, solo)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    m.escala = escala; return m

if __name__ == '__main__':
    import lobo_feroz as G                                                                                             # el mismo módulo que ven los otros archivos, no __main__
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(RAIZ, 'arte3d/pruebas/lobo/Lobo_Feroz.glb')); so = next((a[7:].split(',') for a in sys.argv if a.startswith('--solo=')), None); m = G.construir('--quieto' not in sys.argv, solo=so); print(m.escribir(sal, piel=True, sueltas=G.efectos_de(m)))
