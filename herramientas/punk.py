"""Hiena Punk (Ciudadela del León y Fortaleza del Huargo), hecha desde cero: la rebelde con mejores modales del mundo.

Quién es: no le hace caso a ningún letrero, así que se los lleva todos. Anda en una patineta hecha con el cartel «NO PISAR», usa conos de tránsito de
hombrera y cinta de peligro de pañuelo, y a todo le puso una etiqueta: «devolver el lunes». Raya las murallas de la fortaleza, y abajito, con letra
chica, pide perdón. Se ríe de todo, pero la risa le sale sola: cuando está nerviosa, y también cuando está triste.
La acompaña Pelusa, un buitre bebé sin una sola pluma en la cabeza, que se muere por tener cresta y mientras tanto usa un tenedor. Es el que le pasa las
latas: las agita antes de cada ataque, y el color de la pintura (que ella también se pone en las puntas de la cresta) avisa qué viene.

Lo que lleva: una cadena con un candado enorme, latas de pintura en el cinturón, polera rota que dice NO, falda escocesa, una pierna con media a rayas y
la otra con rodillera de tapa de olla, zapatillas con las garras afuera, imperdibles en la oreja y frenillos hechos con clips.

Se modela parada, en bloques (mide 1,55 hasta la frente y 1,90 con la cresta). Piezas rígidas con su punto de giro. Ejes: y arriba, +z adelante; «D» es +x.
Lo que empieza con Fx son efectos que esperan escondidos (escala 0,002).

    punk.py          el modelo                             punk_tabla.py    los ataques: daño, estado y cómo se esquivan
    punk_cuerpo.py   guardia, caras, cadena y Pelusa       punk_fx.py       pintura, marcas y señales
    punk_clips.py    esperas, paseos y emociones           punk_ataques.py  la pelea (ella y el recluta, a la vez)
    punk_campo.py    la muralla rayada                     punk_video.py, punk_sonido.py, punk_lamina.py

Uso: python3 herramientas/punk.py [salida.glb] [Clip,Clip...|-]     («-» = sin animaciones; por defecto arte3d/pruebas/punk/Hiena_punk.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from escultura import *
from raton_ladron import bola, aro, disco, costura
from zorrillo import Masa, malla, esp, simetrico, lim_, corazon_
import zorrillo as _Z

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SALIDA = os.path.join(RAIZ, 'arte3d/pruebas/punk/Hiena_punk.glb')
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

P0, P1, P2, P3, P4 = (rgb(c) for c in ('#f0dcb0', '#d3ac74', '#ab8152', '#785637', '#4a3427'))          # pelaje arena
K0, K1, K2 = (rgb(c) for c in ('#5b4744', '#3d2d2e', '#281d21'))                                        # manchas, manos y hocico
C0, C1, C2, C3 = (rgb(c) for c in ('#ff7cc0', '#ff2e93', '#c0126a', '#5c0c3e'))                          # cresta magenta
L0, L1, L2, L3 = (rgb(c) for c in ('#efff8a', '#c8f02e', '#86b81c', '#3f6414'))                          # verde limón
T0, T1, T2, T3 = (rgb(c) for c in ('#fff6e2', '#ece0c6', '#c9b999', '#8f8068'))                          # polera, papel
N0, N1, N2, N3 = (rgb(c) for c in ('#635a70', '#443c50', '#2e2838', '#1c1824'))                          # negro con forma (medias, goma)
S0, S1, S2, S3, S4 = (rgb(c) for c in ('#f4f7fa', '#c3ccd6', '#8a95a2', '#535c69', '#2d333d'))          # acero
O0, O1, O2, O3 = (rgb(c) for c in ('#ffe79a', '#f5b93a', '#b9751c', '#74430f'))                          # latón
A0, A1, A2 = (rgb(c) for c in ('#ffe45e', '#ffc61a', '#d18c06'))                                        # amarillo señal
R0, R1, R2, R3 = (rgb(c) for c in ('#ff8a5a', '#f0381f', '#b01a14', '#5e0d10'))                          # rojo
J0, J1, J2 = (rgb(c) for c in ('#ffa04a', '#ff6f1a', '#c04a08'))                                        # cono de tránsito
B0, B1, B2 = (rgb(c) for c in ('#f7b7a6', '#dc8c7c', '#a35a52'))                                        # piel del buitre, encías
G0, G1, G2 = (rgb(c) for c in ('#8d8496', '#5e5568', '#3c3546'))                                        # plumas de Pelusa
BOCA, BOCA2, LEN, LEN2, NEGRO, BLANCO, ESCL, ESCL2 = (rgb(c) for c in ('#5a0f2a', '#b0385a', '#ff8aa0', '#d9566e', '#120d13', '#ffffff', '#fffbe6', '#e8dfc6'))
DIEN0, DIEN1 = rgb('#fffbea'), rgb('#e6d6b0')
IR = tuple(rgb(c) for c in ('#fff27a', '#ffc21a', '#f07d0c', '#6e2c06'))                                # iris ámbar
# los colores de la pintura: la tapa de la lata y las puntas de la cresta. El orden es el número que usa «tinta»
TINTAS = ('limon', 'amarillo', 'rojo', 'morado', 'negro', 'azul')
TINTA = dict(limon=(L1, L0), amarillo=(rgb('#f2c22e'), rgb('#ffe88a')), rojo=(rgb('#ff4a1e'), rgb('#ff9a5a')), morado=(rgb('#9a52e6'), rgb('#cfa0ff')), negro=(rgb('#2a2433'), rgb('#6a607c')), azul=(rgb('#4f9af0'), rgb('#a8d4ff')))

def materiales(m):
    m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Tela', (.5, .5, .5), rug=.95); m.material('Goma', (.5, .5, .5), rug=.5); m.material('Tinta', (.10, .10, .10), rug=.35)
    m.material('Metal', (.60, .60, .62), met=.42, rug=.28); m.material('Oro', (.60, .58, .54), met=.36, rug=.34); m.material('Laca', (.54, .54, .54), met=.10, rug=.22); m.material('Ojo', (.42, .42, .42), emis=(.26, .25, .22), fuerza=1.0, rug=.3); m.material('Iris', (.40, .26, .06), emis=(.34, .20, .03), fuerza=1.0, rug=.3)
    m.material('Brillo', (.05, .05, .05), emis=(1.0, 1.0, 1.0), fuerza=1.15, rug=.4); m.material('Humo', (.44, .44, .44), emis=(.20, .19, .17), rug=1.0); m.material('Pintura', (.52, .52, .52), rug=.25)
    E = lambda n, c, f=1.0: m.material(n, tuple(.05*x + .008 for x in c), emis=c, fuerza=f, rug=.7)
    E('FxRojo', (1.0, .060, .040), 1.1); E('FxNaranja', (1.0, .36, .05), 1.1); E('FxSol', (1.0, .76, .18), 1.1); E('FxAgua', (.20, .66, 1.0), 1.0); E('FxRosa', (1.0, .16, .46), 1.05); E('FxLimon', (.56, .92, .05), 1.05); E('FxHueso', (.96, .90, .76), 1.0)

# ------------------------------------------------------------------------------ colores que dependen del lugar
def mancha(c, esc=13.5, corte=.545, sem=11): r = ruido(c*np.array([1.0, .85, 1.0]), esc, sem); return lim_((r - corte)/.035)
def pelo(c, n, claro=0.0, osc=0.0, mota=1.0, sem=0):
    """Arena con manchas de tinta: más clara en la panza, más oscura en las puntas."""
    f = .5 + .5*float(n[1]); r = ruido(c*np.array([1.0, .5, 1.0]), 27, 3 + sem); b = mz(P3, P2, lim_(.30 + f*1.2)); b = mz(b, P1, lim_((f - .28)*1.1 + (r - .5)*.8)); b = mz(b, P4, lim_((.30 - r)*1.8)); b = mz(b, P0, claro); b = mz(b, K1, osc)
    return mz(b, mz(K1, K0, lim_(f)), .92*mancha(c, sem=11 + sem)*mota*(1 - .75*claro))
def tela(c, n, u=0, v=0): f = .5 + .5*float(n[1]); r = ruido(c, 14, 5); b = mz(T2, T1, lim_(f*1.9)); b = mz(b, T0, lim_((f - .45)*1.6)); return mz(b, T3, .28) if r > .76 else b
def goma(c, n, u=0, v=0): f = .5 + .5*float(n[1]); return mz(mz(N3, N2, lim_(f*1.8)), N1, lim_((f - .5)*1.6))
def rayas(q, n, a=C1, a2=C2, b=N1, b2=N3):
    """Media a rayas: q = cuántas rayas van."""
    f = lim_(.25 + .75*(.5 + .5*float(n[1]))); return mz(a2, a, f) if int(math.floor(q)) % 2 == 0 else mz(b2, b, f)
def escoces(i, j, n):
    """Tela escocesa propia, por hilos: i = fila, j = columna."""
    f = .74 + .30*(.5 + .5*float(n[1])); a, b = j % 6, i % 6; k = int(a in (1, 2)) + int(b in (1, 2)); c = (L2, mz(L3, L2, .30), mz(L3, N3, .55))[k]
    if a == 4 or b == 4: c = L1 if k == 0 else mz(L1, L3, .5)
    if (a == 5 and j % 12 == 5) or (b == 5): c = C1
    return c*f

def letras():
    T = _Z.letras(); T['O'] = [[(.50, 1.0), (.14, .84), (.02, .50), (.14, .16), (.50, 0), (.86, .16), (.98, .50), (.86, .84), (.50, 1.0)]]; T['J'] = [[(.30, 1.0), (.92, 1.0)], [(.70, 1.0), (.70, .26), (.50, 0), (.22, .04), (.06, .28)]]; T['H'] = [[(.10, 1.0), (.10, 0)], [(.90, 1.0), (.90, 0)], [(.10, .50), (.90, .50)]]
    T['V'] = [[(.02, 1.0), (.50, 0), (.98, 1.0)]]; T['L'] = [[(.12, 1.0), (.12, 0), (.88, 0)]]; T['U'] = [[(.08, 1.0), (.08, .28), (.34, 0), (.66, 0), (.92, .28), (.92, 1.0)]]; T['Ó'] = T['O'] + [[(.48, 1.16), (.72, 1.40)]]; T['7'] = [[(.08, 1.0), (.92, 1.0), (.36, 0)]]; T['X'] = [[(.06, 1.0), (.94, 0)], [(.94, 1.0), (.06, 0)]]; T['W'] = [[(.02, 1.0), (.22, 0), (.50, .62), (.78, 0), (.98, 1.0)]]; T['¡'] = [[(.40, -.05), (.36, .64)], [(.33, .94), (.32, 1.0)]]; return T
def escribe(m, punto, texto, alto, ancho, paso, r, col, mat='Tinta', n=4): letras(); _Z.escribe(m, punto, texto, alto, ancho, paso, r, col, mat, n)

# ------------------------------------------------------------------------------ cabeza
CUE = V(0, 1.235, .070); HC = V(0, 1.400, .130); TOE = 12.0; RO = .0700; EC = {'D': V(.092, 1.456, .206), 'I': V(-.092, 1.456, .206)}
CAB = Masa(elip((0, 1.430, .080), (.186, .150, .172)), (elip((.112, 1.338, .115), (.092, .094, .120)), .06), (elip((-.112, 1.338, .115), (.092, .094, .120)), .06), (cono((0, 1.362, .200), (0, 1.322, .338), .116, .096), .06), (cono((0, 1.292, .170), (0, 1.268, .312), .096, .076), .05), (elip((.080, 1.505, .170), (.074, .036, .056)), .04), (elip((-.080, 1.505, .170), (.074, .036, .056)), .04))
def cara_(az, el, sube_=0.0): return CAB.desde(HC, az, el, sube_)
AB_ = 78.0
def boca_y(a): return 1.288 + .070*(min(abs(a), AB_)/AB_)**2.0          # la sonrisa: sube hasta los cachetes
def boca_p(a, sube_=0.0, dy=0.0): return CAB.rayo(V(0, boca_y(a) + dy, HC[2]), rumbo(a, 0), .9, sube_)
def boca_el(a, dy=0.0): d = boca_p(a, 0, dy) - HC; return math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
AZ_ = simetrico([0, 3, 6, 9, 12, 15, 18, 21.5, 25, 29, 34, 40, 47, 55, 63, 71, 78, 86, 95, 106, 120, 135, 150, 165]) + [180]

def color_cara(c, n, u=0, v=0):
    q = c - HC; ax = abs(q[0]); b = pelo(c, n, mota=.95*lim_((.05 - q[2])/.05))
    k = lim_((q[2] - .125)/.075)*lim_((.115 - ax)/.03)*lim_((.075 - q[1])/.03); b = mz(b, mz(K1, K0, lim_(.2 + .7*float(n[1]))), .96*k)          # el hocico negro
    for l in 'DI': d = np.linalg.norm((c - EC[l])[:2]*np.array([1.0, .95])); b = mz(b, K1, .92*lim_((.094 - d)/.012)*(q[2] > 0))              # antifaz oscuro alrededor de los ojos
    if q[1] < -.02 and ax > .08 and q[2] > -.06: b = mz(b, P0, .55*lim_((ax - .08)/.05)*lim_((-.02 - q[1])/.05)*(1 - k))
    if q[2] > .02 and q[1] > .07 and ax < .05: b = mz(b, P4, .55)
    return b

def cabeza(m):
    m.pieza('Cuello', (0, 1.130, .010), 'Pecho'); G = np.array([[V(0, y, z) + V(math.sin(a)*w, 0, math.cos(a)*w*.95) for a in (TAU*j/20 for j in range(20))] for y, z, w in ((1.070, -.035, .150), (1.120, -.020, .152), (1.175, .000, .146), (1.235, .030, .138), (1.290, .055, .128))]); malla(m, G, lambda c, n, u, v: pelo(c, n, .5*lim_((c[2] - .08)/.05)), 'Pelo', cv=True, ref=(0, 1.18, 0))
    m.pieza('Cabeza', tuple(CUE), 'Cuello'); az = AZ_; bo = {a: boca_el(a) for a in az if abs(a) <= AB_}
    lo = lambda a: bo[a] if abs(a) <= AB_ else bo[AB_] - (bo[AB_] + 74)*suave((abs(a) - AB_)/22); fr = (0, .035, .08, .14, .21, .29, .38, .48, .59, .71, .84, 1.0)
    P = np.array([[cara_(a, lo(a) + (88 - lo(a))*f) for a in az] for f in fr]); malla(m, P, color_cara, cv=True, ref=HC, jit=.035)
    # paladar, labio de arriba y encía
    as_ = np.linspace(-76, 76, 33); bp = np.array([boca_p(a, -.003) for a in as_]); ce = V(0, 1.318, .100); malla(m, np.array([bp*(1 - f) + (ce + V(0, .020*math.sin(math.pi*f), 0))*f for f in (0, .10, .40, .97)]), lambda c, n, u, v: mz(B2, BOCA, min(1, u*2.2)), ref=lambda c: -Y, jit=.03)
    m.tubo([boca_p(a, .0005) for a in np.linspace(-76, 76, 37)], [.002] + [.0052]*35 + [.002], K2, 'Pelo', n=5, jit=.02); dientes(m, 1); nariz(m); mandibula(m); ojos(m); orejas(m); pelambre(m); cresta(m)

# ángulo, largo, ancho: adelante chicos, colmillo, y atrás las muelas de romper huesos
FILA = ((4.0, .021, .0088), (11.5, .022, .0088), (19.5, .040, .0112), (28.5, .024, .0100), (38, .026, .0125), (48, .027, .0140), (58, .022, .0125), (67, .014, .0100))
def dientes(m, sg):
    """Una fila entera, de arriba (1) o de abajo (-1). Se asoma siempre: tiene la sonrisa más grande de la isla."""
    for i, (a, L, w) in enumerate(FILA):
        for s in (1, -1):
            a_ = s*(a + (0 if sg > 0 else 4.2)); L_ = L*(1 if sg > 0 else .86); p = boca_p(a_, -.0085, .007*sg); f = uni(rumbo(a_, 0)); m.mechon(p, uni(V(0, -sg, 0) + f*.10), L_, w, w*.62, DIEN1, DIEN0, arriba=f, perfil=((0, 1), (.45, .95), (.80, .60), (1, .12)), quilla=1, mat='Pelo', jit=.02)
    if sg > 0:                                                                     # los frenillos: cuatro clips doblados y un alambre
        k = lambda a, h=.0: boca_p(a, .0010 + h, -.0050); m.tubo([k(a, .002) for a in np.linspace(-23, 23, 13)], [.0018]*13, S0, 'Metal', n=4, jit=0)
        for a in (-19.5, -11.5, -4, 4, 11.5, 19.5): f = uni(rumbo(a, 0)); m.caja(k(a, .0025), uni(np.cross(Y, f)), Y, f, (.0052, .0052, .0030), S1, 'Metal', b=.2, jit=.02); m.gema(k(a, .0065), f, .0030, .0020, C1 if int(abs(a)) % 2 else L1, 'Goma', n=5)

NA = V(0, 1.378, .428)
def nariz(m):
    """Nariz ancha y negra, que olfatea sola."""
    m.pieza('Nariz', NA - Z*.040, 'Cabeza'); q = lambda z, w, h, dy=0.0: ovalo(NA + V(0, dy, z), X, Y, w, h, h*.86, n=14, p=2.7); m.loft([q(-.034, .058, .040, .000), q(-.012, .063, .045, .004), q(.006, .056, .038, .006), q(.016, .036, .022, .008)], lambda u, k, c, n: mz(N3, N0, lim_(-.1 + .9*float(n[1]))), 'Goma', jit=.03)
    for s in (1, -1): c = NA + V(s*.027, -.006, .010); f = lambda k, z: np.array([c + V(math.cos(a)*.0135*k, math.sin(a)*.0110*k, z) for a in (TAU*(j + .5)/10 for j in range(10))]); m.loft([f(1.15, -.004), f(1.0, .0035), f(.2, .0040)], NEGRO, 'Tinta', (False, True), jit=0)
    m.tubo([NA + V(0, -.020, .012), NA + V(0, -.046, -.010), NA + V(0, -.070, -.030)], [.0024, .0030, .0018], NEGRO, 'Tinta', n=4, jit=0); m.gema(NA + V(-.020, .028, .010), uni(V(-.2, .8, .6)), .0095, .003, BLANCO, 'Brillo', n=6, aplana=.6); m.en('Cabeza')
    for s in (1, -1):
        for z, y, L in ((.335, 1.338, .085), (.312, 1.318, .100), (.282, 1.333, .090)): q = CAB.rayo(V(0, y, z), X*s, .4); m.tubo([q, q + V(s*L*.6, .008, .006), q + V(s*L, -.004, -.006)], [.0020, .0015, .0004], K2, 'Pelo', n=4, jit=0)

def mandibula(m):
    m.pieza('Mandibula', (0, 1.352, .070), 'Cabeza'); az = simetrico([0, 3, 6, 9, 12, 15, 18.5, 23, 29, 36, 44, 53, 62, 70, 77]); fr = (0, .07, .18, .36, .62, 1.0); bo = {a: boca_el(a, -.0035) for a in az}
    malla(m, np.array([[cara_(a, bo[a] + (-79 - bo[a])*f, -.002) for a in az] for f in fr]), lambda c, n, u, v: mz(mz(K1, K0, .5), pelo(c, n, .35, mota=0), lim_((abs(c[0]) - .070)/.04 + lim_((.22 - c[2])/.05))), 'Pelo', ref=HC, jit=.035)
    m.tubo([boca_p(a, .000, -.004) for a in np.linspace(-75, 75, 35)], [.002] + [.0052]*33 + [.002], K2, 'Pelo', n=5, jit=.02)
    bp = np.array([boca_p(a, -.004, -.004) for a in np.linspace(-74, 74, 29)]); ce = V(0, 1.292, .100); malla(m, np.array([bp*(1 - f) + (ce - V(0, .030*math.sin(math.pi*f), 0))*f for f in (0, .10, .42, .97)]), lambda c, n, u, v: mz(B2, BOCA, min(1, u*2.0)), ref=lambda c: Y, jit=.03); dientes(m, -1)
    m.pieza('Lengua', (0, 1.280, .140), 'Mandibula'); q = lambda z, a, h, y: ovalo((0, y, z), X, Y, a, h, h*.7, n=10, fase=.5, p=2.4); m.loft([q(.120, .040, .012, 1.278), q(.200, .052, .015, 1.274), q(.280, .052, .015, 1.270), q(.345, .042, .012, 1.267), q(.375, .021, .007, 1.265)], lambda u, k, c, n: LEN if n[1] > .3 else LEN2, 'Goma'); m.gema(V(0, 1.288, .332), Y, .0115, .0085, S1, 'Metal', n=8)          # una bolita de acero en la lengua
    m.en('Mandibula')
    for k, (a, e, L) in enumerate(((0, -34, .060), (18, -32, .056), (-18, -32, .056), (36, -30, .060), (-36, -30, .060), (54, -26, .070), (-54, -26, .070), (10, -52, .070), (-10, -52, .070), (34, -52, .075), (-34, -52, .075))): m.mechon(cara_(a, e, -.008), uni(V(math.sin(math.radians(a))*.7, -1, .20)), L, .030, .014, P1 if k % 2 else P2, P0, arriba=Z, dobla=(0, 0, -.25), mat='Pelo')
    for s, l in ((1, 'D'), (-1, 'I')):
        p = boca_p(s*76, .002); m.pieza('Comisura' + l, p, 'Cabeza'); n = CAB.normal(p); d = uni(V(s*.10, .55, -1) - n*np.dot(V(s*.10, .55, -1), n)); m.tubo([p - d*.018, p + d*.010, p + d*.026 + Y*.006, p + d*.038 + Y*.016], [.0044, .0062, .0050, .0008], K2, 'Pelo', n=5, jit=.02)
        c = V(s*.146, 1.362, .140); m.pieza('Cachete' + l, c, 'Cabeza'); bola(m, c, (.052, .050, .062), lambda u, k, q, n: color_cara(q, n), 'Pelo', n=11)

def ojos(m):
    """Ojos ámbar enormes, con párpados de sombra magenta y unas cejas que se pasan de la cara."""
    m.ojo = {}
    def capa(c, r, f0, f1, nf, l0=-84, l1=84, nl=13): return np.array([[c + r*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for b in np.radians(np.linspace(l0, l1, nl))] for a in np.radians(np.linspace(f0, f1, nf))])
    def anillos(c, r, an, n=22): return np.array([[c + r*V(math.sin(math.radians(a))*math.cos(g), math.sin(math.radians(a))*math.sin(g), math.cos(math.radians(a))) for g in (TAU*(k + .5)/n for k in range(n))] for a in an])
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l]; m.ojo[l] = dict(c=c, s=s); I0, I1, I2, I3 = IR; m.pieza('Ojo' + l, c, 'Cabeza'); m.pieza('Globo' + l, c, 'Ojo' + l); P = anillos(c, RO, (.4, 10, 18, 25, 31, 35.5, 54, 74, 100, 140, 179)); cols = (I0, I0, I1, I2, I3)
        for i in range(10): malla(m, P[i:i + 2], (lambda q, i=i: (lambda p, n, u, v: mz(mz(q, I0, .60*lim_((c[1] - p[1])/.03)), I2, .45*(int(v*22) % 2 == 0)*(i in (2, 3))) if q is not I3 else I3))(cols[i]) if i < 5 else (ESCL if i < 7 else ESCL2), 'Iris' if i < 5 else 'Ojo', cv=True, ref=c, jit=.04 if i < 4 else .01)
        S = lambda x, y, h=0.0: c + (RO + h)*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y)))
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); f = lambda k, h: np.array([S(12.5*k*math.cos(g), 15*k*math.sin(g), h) for g in (TAU*(j + .5)/16 for j in range(16))]); m.loft([f(1.0, -.001), f(1.0, .0030), f(.55, .0040), f(.05, .0043)], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-14, 16, 7.6), (12, -13, 3.8), (-1, 26, 2.4)): f = lambda k, h: np.array([S(x + a*k*math.cos(t), y + a*k*math.sin(t), h) for t in (TAU*(j + .5)/9 for j in range(9))]); m.loft([f(1, .0050), f(1, .0072), f(.5, .0082)], BLANCO, 'Brillo', jit=0, jit_p=0)
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):          # arriba, sombra magenta a brochazos; abajo, una línea hecha con el dedo
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + .0085; malla(m, capa(c, r, 0, sg*150, 9), lambda p, n, u, v, sg=sg: K2 if u < .14 else ((C1 if u < .42 else mz(C2, K1, lim_((u - .42)*4))) if sg > 0 else mz(K1, P3, lim_((u - .10)*4))), 'Pelo', ref=c); malla(m, capa(c, r - .004, 0, sg*40, 3), K2, 'Pelo', ref=c, dentro=True)
            bs = np.radians(np.linspace(-88, 88, 15)); m.tubo([c + (r + .0010)*V(math.sin(b), 0, math.cos(b)) for b in bs], [.003] + [.0080 if sg > 0 else .0060]*13 + [.003], K2, 'Tinta', n=5, jit=.02)
        m.en('Parpado' + l)
        for k, (g, L) in enumerate(((52, .040), (66, .048), (80, .052))): b = math.radians(s*g); q = c + (RO + .010)*V(math.sin(b), 0, math.cos(b)); m.mechon(q - V(s*.010, 0, -.004), uni(V(s*(.55 + .2*k), .85 - .22*k, .35)), L, .0075, .0045, K2, K2, arriba=Y, dobla=(0, .30, 0), mat='Tinta')          # tres pestañas tiesas
        # cejas: tres brochazos gruesos que se salen de la cara; la derecha está partida por un imperdible
        m.pieza('Ceja' + l, c, 'Ojo' + l); r = RO + .021
        for k, (x0, x1, a0, a1, w) in enumerate(((-46, -4, 42, 55, .0165), (-10, 30, 53, 55, .0190), (22, 74, 54, 44, .0150))):
            if s > 0 and k == 1: x1 = 16
            if s > 0 and k == 2: x0 = 31
            secs = []
            for u in np.linspace(0, 1, 4): b, e = math.radians((x0 + (x1 - x0)*u)*s), math.radians(a0 + (a1 - a0)*u); o = V(math.sin(b), math.cos(b)*math.sin(e), math.cos(b)*math.cos(e)); up = uni(V(0, math.cos(e), -math.sin(e))); w_ = w*(.55 + .45*math.sin(math.pi*min(1, .25 + u*.75))) if k < 2 else w*(1 - .80*u); secs.append(np.array([c + o*(r - .012) + up*w_, c + o*(r + .010) + up*w_*.35, c + o*(r + .007) - up*w_*.6, c + o*(r - .012) - up*w_]))
            m.loft(secs, lambda u, k_, q, n: K1 if n[1] > -.1 else K2, 'Pelo', jit=.05)
        if s > 0: b, e = math.radians(23.5), math.radians(54); o = V(math.sin(b), math.cos(b)*math.sin(e), math.cos(b)*math.cos(e)); imperdible(m, c + o*(r + .012), uni(V(.25, 1, -.25)), o, .050, S0)
        fr = S(0, 0); sup = lambda x, y, h=.022: S(x, y, h)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -10 + 26*math.cos(math.radians(x*2.05))) for x in np.linspace(-42, 42, 9)], [.003] + [.0098]*7 + [.003], K2, 'Tinta', n=5, jit=0)
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); [m.tubo([sup(-29*k, -29), sup(0, 0, .025), sup(29*k, 29)], [.007, .0095, .007], C1, 'Pelo', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); m.loft([np.array([sup(40*math.cos(t), 40*math.sin(t), h) for t in (TAU*(j + .5)/18 for j in range(18))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0); m.tubo([sup((4 + k)*math.cos(k*.52), (4 + k)*math.sin(k*.52), .017) for k in range(33)], [.0050]*32 + [.002], C2, 'Pelo', n=4, jit=0)
        m.pieza('Corazon' + l, fr, 'Ojo' + l, .002); H = corazon_(); m.loft([np.array([sup(x*2.3*k, (y + 1.5)*2.3*k, h) for x, y in H]) for k, h in ((1, .006), (1, .017), (.72, .023), (.05, .025))], [C2, C1, C0], 'FxRosa', (False, True), jit=.02)
        m.pieza('Agua' + l, c, 'Ojo' + l, .002); m.tubo([c + (RO + .012)*V(math.sin(b), -.30 - .20*math.cos(b*1.1), math.cos(b)*.92) for b in np.radians(np.linspace(-46, 46, 9))], [.003, .010, .014, .016, .017, .016, .014, .010, .003], BLANCO, 'FxAgua', n=6, jit=0, aplana=.8)

def imperdible(m, c, d, fuera, L, col=S1, mat='Metal'):
    """Un imperdible: el alambre, el seguro y el ojito. d = hacia dónde va el largo; fuera = hacia dónde mira."""
    c = np.asarray(c, float); d = uni(d); f = uni(np.asarray(fuera, float) - d*np.dot(fuera, d)); t = np.cross(d, f); q = lambda a, b, h=0.0: c + d*L*a + t*L*b + f*h; r = L*.045
    m.tubo([q(.50, .14), q(-.38, .16), q(-.52, .02), q(-.38, -.12), q(.46, -.12)], [r]*5, col, mat, n=5, jit=.02); m.loft([biselada(q(a, .01), t, f, L*w, L*.07, .4) for a, w in ((.36, .20), (.44, .24), (.58, .20), (.64, .10))], O1, 'Oro', jit=.03)

def orejas(m):
    """Orejas redondas y enormes, de murciélago: una con tres imperdibles, la otra mordida y con un parche de cinta."""
    m.oreja = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        b = V(s*.140, 1.542, .030); up = uni(V(s*.62, .86, -.08)); fr = uni(V(s*.30, .05, 1)); fr = uni(fr - up*np.dot(fr, up)); la = np.cross(up, fr); m.pieza('Oreja' + l, b, 'Cabeza'); m.oreja[l] = dict(up=up, la=la, fr=fr); H_ = .250
        F = (-.14, 0, .14, .30, .46, .62, .77, .89, .97, 1.0); an = lambda f: float(np.interp(f, F, (.034, .048, .070, .086, .093, .089, .073, .050, .026, .003))); gs = np.radians(np.linspace(-96, 96, 15)); G = np.array([[b + up*(H_*f - .012) + la*math.sin(g)*an(f) - fr*(math.cos(g)*an(f)*.42 - .030*f*f) for g in gs] for f in F])
        if s < 0: G[5:7, -4:] = G[5:7, -4:]*.55 + G[5:7, 8:9]*.45; G[6, -4:] -= up*.012          # el mordisco
        N = normales(G, b + up*H_*.4 + fr*.03); N = N*np.sign((N*(G - (b + up*H_*.4))).sum(-1, keepdims=True) + 1e-9); pano(m, G, N, .0100, lambda c, n, u, v: mz(pelo(c, n, mota=.8), K1, .75*lim_((u - .70)/.2)), 'Pelo', dorso=lambda c, n, u, v: mz(B1, mz(B2, K1, .4), lim_(u*.9 + abs(v - .5)*.7)), borde=K1)
        [m.mechon(b + up*.012 + la*s*x + fr*.004, uni(up + fr*.28 - la*s*x*5), L, .017, .008, P1, P0, arriba=fr, mat='Pelo') for x, L in ((-.040, .090), (-.014, .120), (.014, .125), (.040, .095))]
        if s > 0:
            for f in (.40, .58, .74): p = b + up*H_*f + la*an(f)*.97 - fr*.004; imperdible(m, p + la*.010, uni(la*.9 - up*.35), fr, .062, (S0, S1, S0)[int(f*10) % 3])
        else: aro(m, b + up*H_*.34 - la*an(.34)*1.00 - fr*.008, uni(up + fr*.2), .0200, .0042, L1, 'Laca', n=12, n2=5, arriba=la); p = b + up*H_*.50 - la*.030 - fr*(an(.5)*.36 - .008) + fr*.012; banda(m, [p - la*.030 - up*.012, p, p + la*.030 + up*.012], [fr]*3, .0135, .0022, A1, 'Tela')

def pelambre(m):
    """Patillas, y la melena gruesa del cuello: es lo que la hace hiena."""
    for s, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Patilla' + l, V(s*.170, 1.370, .040), 'Cabeza')
        for k, (a, e, L, w, ox, oy) in enumerate(((86, 4, .085, .036, 1.0, -.35), (74, -10, .105, .038, .95, -.65), (96, -10, .115, .038, .9, -.80), (114, 0, .100, .036, .8, -.6), (84, -28, .120, .038, .7, -1.0), (106, -26, .120, .038, .6, -1.1), (126, -16, .110, .036, .5, -1.0), (96, -46, .105, .034, .4, -1.2))): q = cara_(s*a, e, -.014); m.mechon(q, uni(V(s*ox, oy, .05)), L, w, .018, P2 if k % 3 == 0 else P3, P0 if k % 3 == 0 else (P1 if k % 2 else P2), arriba=CAB.normal(q), dobla=(-s*.16, -.24, 0), mat='Pelo', jit=.06)
        m.en('Cabeza')
        for a, e, L in ((140, 20, .11), (152, 2, .13), (140, -24, .12), (160, -26, .13)): q = cara_(s*a, e, -.012); n = CAB.normal(q); m.mechon(q, uni(n*.6 + V(s*.20, -1, -.25)), L, .042, .017, P4, P2, arriba=n, mat='Pelo')
    m.en('Pecho'); r = np.random.default_rng(6)          # el morrillo
    for i, (y, z, w) in enumerate(((1.215, -.090, .125), (1.165, -.140, .150), (1.110, -.172, .160))):
        for x in np.linspace(-w, w, 7):
            if abs(x) > .03: m.mechon(V(x, y - abs(x)*.30, z + abs(x)*.42), uni(V(x*3.0, .15 - .35*i, -1)), .115 + r.uniform(-.015, .02), .040, .018, P3 if (i + int(x*40)) % 2 else P4, P1 if i == 0 else P2, arriba=Y, dobla=(0, -.45, 0), mat='Pelo')

# elevación (pasa por arriba hacia la nuca), largo, inclinación hacia atrás, grupo
CRES = [(58, .185, .52, 0), (73, .250, .22, 0), (89, .305, -.04, 1), (106, .325, -.32, 1), (124, .315, -.62, 2), (143, .275, -.98, 2), (162, .230, -1.40, 2)]
def pincho(m, b, d, L, w, at, grupo, tintas=True, sem=0):
    """Una púa de pelo engominado: cono de seis caras, plano a los lados, con la punta teñida (una pieza por color de pintura)."""
    d = uni(d); at = uni(np.asarray(at, float) - d*np.dot(at, d)); la = np.cross(d, at); r = np.random.default_rng(sem); tor_ = r.uniform(-.25, .25); sec = lambda u, f, k=1.0: np.array([b + d*L*u + at*L*.06*u*u + (la*math.cos(g + tor_*u) + at*math.sin(g + tor_*u)*1.25)*w*f*k*(1 + .10*(j % 2)) for j, g in enumerate(TAU*(j + .5)/8 for j in range(8))])
    m.en(f'Cresta{grupo}'); m.loft([sec(-.10, .78), sec(.06, 1.0), sec(.24, .88), sec(.44, .68), sec(.66, .44)], lambda u, k, c, n: mz(mz(C3, C2, lim_(u*3.2)), C1 if k % 2 else C0, lim_((u - .30)*2.4))*(1.0 if k % 2 else .90), 'Pelo', jit=.05)
    [m.mechon(b + la*s*w*.72 + d*L*.02, uni(d + la*s*.30), L*.42, w*.42, w*.20, C3, C1 if s > 0 else C2, arriba=la*s, mat='Pelo') for s in (1, -1)]          # mechones que no alcanzaron la gomina
    for i, t in enumerate(TINTAS):
        m.en(f'Punta{grupo}_{t}'); a, a2 = TINTA[t]; e = 1.0 if i == 0 else 1.10; m.loft([sec(.60, .505, e), sec(.70, .425, e), sec(.84, .245, e), sec(1.0, .02, e)], lambda u, k, c, n: a if k % 2 else mz(a, a2, .7), 'Pelo' if i == 0 else 'Pintura', jit=.04)
def cresta(m):
    """Siete púas en la cabeza y cuatro por el lomo. Las puntas toman el color de la pintura que viene."""
    m.cresta = []; pb = {0: 66, 1: 98, 2: 134}
    for g in (0, 1, 2):
        e = pb[g]; b = cara_(0, e, -.024) if e <= 90 else cara_(180, 180 - e, -.024); m.pieza(f'Cresta{g}', b, 'Cabeza'); m.cresta.append(b)
        for i, t in enumerate(TINTAS): m.pieza(f'Punta{g}_{t}', b, f'Cresta{g}', 1.0 if i == 0 else .002)
    b = V(0, 1.200, -.120); m.pieza('Cresta3', b, 'Pecho')
    for i, t in enumerate(TINTAS): m.pieza(f'Punta3_{t}', b, 'Cresta3', 1.0 if i == 0 else .002)
    for i, (e, L, inc, g) in enumerate(CRES): b = cara_(0, e, -.022) if e <= 90 else cara_(180, 180 - e, -.022); pincho(m, b, V(0, 1, inc), L, .040, -Z if e < 130 else -Y, g, sem=i)
    for i, (y, z, L, inc) in enumerate(((1.262, -.052, .205, -1.35), (1.222, -.112, .185, -1.9), (1.165, -.158, .155, -2.7), (1.105, -.182, .120, -4.0))): pincho(m, V(0, y, z), V(0, 1, inc), L, .036, -Y, 3, sem=20 + i)

# ------------------------------------------------------------------------------ tronco: hombros grandes, cintura chica
TOR = Masa(elip((0, .700, -.030), (.142, .112, .122)), (elip((0, .840, .000), (.122, .130, .106)), .07), (elip((0, 1.020, .008), (.196, .165, .162)), .09), (elip((.158, 1.108, -.004), (.096, .082, .092)), .06), (elip((-.158, 1.108, -.004), (.096, .082, .092)), .06), (elip((0, 1.140, -.085), (.142, .105, .112)), .07), (elip((.070, .665, -.080), (.085, .085, .080)), .05), (elip((-.070, .665, -.080), (.085, .085, .080)), .05))
def tor(y, az, sube_=0.0): return TOR.rayo(V(0, y, 0), rumbo(az, 0), .6, sube_)
def tope(az, el, sube_=0.0): return TOR.desde(V(0, 1.040, -.01), az, el, sube_, .7)
VUELTA = [360*k/32 for k in range(32)]
def _placa(c, n): n = uni(n); t = uni(np.cross(Y, n)); u = np.cross(n, t); return lambda x, y, h=0.0: np.asarray(c, float) + t*x + u*y + n*h

def tronco(m):
    m.pieza('Cadera', (0, .700, -.030), 'Hiena'); P = np.array([[V(0, .585, -.03)]*32] + [[tor(y, a, .006) for a in VUELTA] for y in (.600, .630, .670, .710, .745)]); P[1] = V(0, .600, -.03) + (P[1] - V(0, .600, -.03))*.80; malla(m, P, goma, 'Tela', cv=True, ref=(0, .68, -.03)); falda(m); cinturon(m); cola(m)
    m.pieza('Cintura', (0, .795, -.010), 'Cadera'); malla(m, np.array([[tor(y, a, .001) for a in VUELTA] for y in (.735, .770, .810, .850, .890, .925)]), lambda c, n, u, v: pelo(c, n, .70*lim_((.105 - abs(c[0]))/.05)*(c[2] > 0)), 'Pelo', cv=True, ref=(0, .82, 0))
    m.pieza('Pecho', (0, .905, .000), 'Cintura'); m.pieza('Torax', (0, 1.030, .010), 'Pecho'); polera(m); cinta(m)

def polera(m):
    """La polera: sin mangas, rota, manchada y con un NO enorme pintado con brocha."""
    borde = lambda a: .010*math.sin(math.radians(a*7)) + .016*math.sin(math.radians(a*3 + 40)) + .012*math.sin(math.radians(a*13)); F_ = [('y', y) for y in (.838, .875, .915, .960, 1.005)] + [('e', q) for q in (0, 14, 28, 41, 53)]; P = np.array([[tor(q + (borde(a) if i == 0 else 0), a, .012 + .004*math.sin(math.radians(a*5) + i)*(i < 4) + (.010 if i == 0 else 0)) if k == 'y' else tope(a, q, .012) for a in VUELTA] for i, (k, q) in enumerate(F_)]); N = normales(P, (0, 1.02, 0), cv=True)
    man = lambda c: C1 if mancha(c, 19, .66, 41) > .5 else (L1 if mancha(c, 21, .68, 52) > .5 else (rgb('#9a52e6') if mancha(c, 20, .69, 63) > .5 else None))
    def col(c, n, u, v): q = man(c) if c[2] < .02 or c[1] < .90 else None; return tela(c, n) if q is None else q*(.72 + .28*(.5 + .5*float(n[1])))
    pano(m, P, N, .009, col, cv=True, dorso=T3, borde=T2); m.polera = P
    for k in range(26):                                                            # el ruedo deshilachado
        a = 360*k/26 + 5; p = tor(.838 + borde(a), a, .020); m.mechon(p + Y*.014, uni(rumbo(a, 0)*.30 - Y), .036 + .022*((k*7) % 5)/5, .0125, .004, T1, T2, arriba=rumbo(a, 0), mat='Tela', perfil=((0, 1), (.4, .8), (.85, .5), (1, .1)))
    q = [tope(a, 51 + 2*math.sin(math.radians(a*3)), .018) for a in VUELTA]; m.tubo(q + [q[0]], [.0105]*33, T2, 'Tela', n=5, tapas=(False, False))          # el cuello
    for s in (1, -1):                                                              # sisas arrancadas
        c = V(s*.236, 1.108, -.004); aro(m, c, X, .088, .0100, T2, 'Tela', n=18, n2=5)
        for k in range(12): g = TAU*k/12; o = Y*math.cos(g) + Z*math.sin(g); m.mechon(c + o*.086 - X*s*.008, uni(X*s*.85 + o*.45 + V(0, 0, .3*math.sin(k*2.1))), .034 + .012*(k % 3), .020, .005, T1, T2, arriba=o, mat='Tela', perfil=((0, 1), (.5, .8), (.9, .45), (1, .15)))
    # NO, con brocha gorda y chorreando
    f = lambda x, y, h=.0275: TOR.rayo(V(x*.82, .995 + y, -.02), uni(V(x*1.9, 0, 1)), .5, h); escribe(m, lambda x, y: f(x, y), 'NO', .132, .098, .138, .0155, C1, 'Pintura', n=6)
    for x, y, L in ((-.112, -.062, .050), (-.026, -.064, .072), (.050, -.064, .040), (.094, -.050, .064)): m.tubo([f(x, y), f(x, y - L*.6), f(x, y - L)], [.0060, .0045, .0068], C1, 'Pintura', n=5, jit=0)
    # atrás: la pisada de Pelusa en verde y un parche cosido con hilo de pescar
    q = tor(.945, 205, .024); E = _placa(q, rumbo(205, 0)); [m.tubo([E(0, 0, 0), E(math.sin(g)*.040, math.cos(g)*.040, .001)], [.0085, .0055], L1, 'Pintura', n=5, jit=0) for g in (-.75, 0, .75)]; m.tubo([E(0, 0, 0), E(.004, -.026, .001)], [.0075, .0045], L1, 'Pintura', n=5, jit=0)
    q = tor(.925, 48, .023); E = _placa(q, rumbo(48, 0)); m.loft([np.array([E(x*k, y*k, h) for x, y in ((-.036, -.030), (.034, -.034), (.038, .030), (-.032, .034))]) for k, h in ((1, -.010), (1, .003), (.9, .0045))], lambda u, k, c, n: escoces(int((c[1] - .80)*70), int((c[0] + .5)*70), n), 'Tela', (False, True), jit=.03); costura(m, [(E(x, y, .004), rumbo(48, 0), E(1, 0, 0) - E(0, 0, 0) if abs(y) > .025 else Y) for x, y in ((-.02, .031), (.016, .030), (-.018, -.030), (.018, -.032), (-.034, .0), (.036, 0))], .010, .0026, C1, 'Tela')
    for a, y, g in ((-34, .905, .4), (-30, .880, -.5), (148, .99, .2)): p = tor(y, a, .026); imperdible(m, p, V(math.cos(g)*math.cos(math.radians(a)), math.sin(g), -math.cos(g)*math.sin(math.radians(a))), rumbo(a, 0), .066, S0)
    # la hombrera: un pedazo de neumático con tres conos de tránsito
    m.pieza('Hombrera', V(.215, 1.140, -.004), 'Pecho'); G = np.array([[V(.172 + .098*math.sin(b), 1.100 + .112*math.cos(b), -.004 + z*(1 - .15*math.sin(b))) for z in np.linspace(-.098, .098, 7)] for b in np.radians(np.linspace(-26, 78, 7))]); pano(m, G, normales(G, (.165, 1.06, 0)), .024, lambda c, n, u, v: N1 if (int(u*7) + int(v*6)) % 2 else N3, 'Goma', dorso=N3, borde=N2)
    for z, b, k in ((.004, 26, 1.0), (-.066, 20, .72), (.070, 22, .72)): b = math.radians(b); d = uni(V(math.sin(b), math.cos(b), z*2.0)); cono_transito(m, V(.172 + .118*math.sin(b), 1.100 + .134*math.cos(b), -.004 + z), d, .135*k)
def cono_transito(m, p, d, h):
    d = uni(d); S_, N_ = marco(d, Z); an = lambda r, z, n=10: np.array([p + d*z*h + (S_*math.cos(a) + N_*math.sin(a))*r*h for a in (TAU*(j + .5)/n for j in range(n))])
    m.loft([biselada(p + d*h*z, S_, N_, h*.36, h*.36, .3) for z in (-.06, .06)], J2, 'Goma', jit=.03)
    for z0, z1, r0, r1, c in ((.05, .34, .28, .205, J1), (.34, .56, .205, .148, T0), (.56, .78, .148, .092, J1), (.78, 1.0, .092, .042, J0)): m.loft([an(r0, z0), an(r1, z1)], c, 'Goma', (False, z1 > .99), jit=.05)

def cinta(m):
    """Cinta de peligro amarrada al cuello, con las dos puntas al viento."""
    fr = lambda k: A1 if k % 2 else N3; pt = lambda g, h, s: V(math.sin(g)*(.158 + s), 1.158 + .030*math.cos(g)*-1 + h, .000 + math.cos(g)*(.152 + s)); m.en('Pecho')
    for v, (h, s) in enumerate(((0, .010), (.026, .000))):
        n_ = 26
        for k in range(n_): a, b = TAU*k/n_, TAU*(k + 1)/n_; sk = .10; q = [pt(a, h - .021, s + .003), pt(b, h - .021, s + .003), pt(b + sk, h + .021, s - .004), pt(a + sk, h + .021, s - .004)]; o = uni(sum(q)/4 - V(0, 1.150, 0)); m.loft([np.array([p + o*z for p in q]) for z in (0, .007)], fr(k), 'Laca', jit=.03)
    p = pt(-.62, -.006, .018); m.gema(p, uni(V(-.6, 0, 1)), .026, .018, A1, 'Laca', n=8)
    for i, (d, L) in enumerate(((V(-.30, -1, .42), .150), (V(-.75, -.8, .30), .115))): m.pieza(f'Cinta{i}', p, 'Pecho'); d = uni(d); t = uni(np.cross(d, V(-.4, .1, 1))); [m.loft([np.array([p + d*L*(z + (w > 0)*.10) + t*w*.017 + V(0, 0, .006*math.sin(z*6 + i)) + np.cross(t, d)*h for w, h in ((-1, -.002), (1, -.002), (1, .002), (-1, .002))]) for z in (k/5, (k + 1)/5)], fr(k), 'Laca', jit=.03) for k in range(5)]

def falda(m):
    """Falda escocesa corta, en cuatro paños que cuelgan cada uno por su cuenta."""
    m.en('Cadera'); A = [360*j/32 for j in range(32)]
    for nom, a0, a1 in (('FaldaF', -48, 48), ('FaldaD', 42, 138), ('FaldaT', 132, 228), ('FaldaI', 222, 318)):
        am = math.radians((a0 + a1)/2); p = tor(.742, (a0 + a1)/2, .004); m.pieza(nom, p, 'Cadera'); az = np.linspace(a0, a1, 17); G = []
        for f in np.linspace(0, 1, 10): y = .756 - .165*f; G.append([tor(max(.700, y), a, .012 + .058*f + (.013*f + .002)*(1 if j % 4 in (1, 2) else -1)) *V(1, 0, 1) + Y*(y + .006*f*math.sin(math.radians(a*5))) for j, a in enumerate(az)])
        G = np.array(G); N = normales(G, (0, .70, -.03)); pano(m, G, N, .0065, lambda c, n, u, v, a0=a0: escoces(int(u*9), int(v*16) + int(a0)//6 + 16, n), 'Tela', dorso=L3, borde=L3)
        [m.tubo([G[-1][j] + N[-1][j]*.006, G[-1][j] + N[-1][j]*.004 - Y*.016 + V(.003*math.sin(j*3), 0, 0)], [.0032, .0010], L1 if j % 3 else C1, 'Tela', n=4) for j in range(0, 17, 1)]
def cinturon(m):
    A = [360*j/36 for j in range(36)]; m.en('Cadera'); P = np.array([[tor(.752 + h, a, .018) for a in A] for h in (-.022, -.018, .018, .022)]); pano(m, P, normales(P, (0, .752, 0), cv=True), .0080, lambda c, n, u, v: N1 if abs(u - .5) < .34 else N3, 'Goma', cv=True, dorso=N3)
    for k in range(22):                                                            # tachas cuadradas; faltan dos
        if k in (6, 15): continue
        a = 16 + 328*k/21; q = tor(.752, a, .027); E = _placa(q, rumbo(a, 0)); m.loft([np.array([E(x*w, y*w, h) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for w, h in ((.0115, 0), (.0100, .004), (.001, .012))], [S2, S0], 'Metal', (False, True), jit=.03)
    p = tor(.752, 0, .030); aro(m, p + Z*.006, Z, .026, .0052, S1, 'Metal', n=8, n2=5); m.caja(p + V(.010, 0, .010), X, Y, Z, (.024, .0040, .0035), S0, 'Metal', b=.3)
    # el portalatas: tres latas en el costado izquierdo, y una cuarta casi vacía por atrás
    for a, t in ((-62, 'amarillo'), (-90, 'rojo'), (-118, 'morado'), (152, 'azul')):
        q = tor(.735, a, .052); E = _placa(q, rumbo(a, 0)); lata_(m, lambda x, y, z: E(x, y - .012, z), .029, .100, TINTA[t][0]); an = [E(math.cos(g)*.0315, -.012, math.sin(g)*.0315) for g in np.linspace(0, TAU, 13)]; m.tubo(an, [.0058]*13, N1, 'Goma', n=5, tapas=(False, False), aplana=1.6); m.caja(E(0, -.006, -.034), E(1, 0, 0) - E(0, 0, 0), Y, rumbo(a, 0), (.012, .030, .006), N2, 'Goma', b=.3)
def lata_(m, E, r, h, col, tapa=True):
    """Lata de pintura: E(x, y, z) da el lugar; crece hacia +y."""
    an = lambda k, y, n=14: np.array([E(math.cos(a)*r*k, y, math.sin(a)*r*k) for a in (TAU*(j + .5)/n for j in range(n))]); m.loft([an(.86, -h*.5), an(1.0, -h*.46), an(1.0, h*.30), an(.96, h*.34), an(.62, h*.42)], [S2, S1, S1, S0], 'Metal', jit=.03); m.loft([an(1.02, -h*.30), an(1.03, -h*.28), an(1.03, h*.14), an(1.02, h*.16)], col, 'Pintura', (False, False), jit=.03)
    if tapa: m.loft([an(.50, h*.42), an(.62, h*.44), an(.60, h*.62), an(.40, h*.66)], col, 'Pintura', jit=.03)

def cola(m):
    p = V(0, .715, -.140); pa = 'Cadera'
    for i in range(4):
        m.pieza(f'Cola{i}', p, pa); pa = f'Cola{i}'; q = p + V(0, (-.030, -.062, -.066, -.050)[i], (-.062, -.030, -.012, .004)[i]); m.tubo([p + (p - q)*.12, mz(p, q, .5), q], [.0260 - .003*i, .0245 - .003*i, .0215 - .003*i], lambda u, k, c, n: pelo(c, n), 'Pelo', n=8)
        [m.mechon(mz(p, q, .2) + V(math.cos(g), 0, math.sin(g))*.018, uni(uni(q - p) + V(math.cos(g), 0, math.sin(g))*.45), .085 + .02*i, .024, .011, (P3, P3, K1, K2)[i], (P1, P2, K0, K1)[i], arriba=V(math.cos(g), 0, math.sin(g)), mat='Pelo') for g in (TAU*(j + .5*(i % 2))/6 for j in range(6))]
        if i == 1: aro(m, mz(p, q, .75), uni(q - p), .0265, .0080, A1, 'Laca', n=10, n2=4)
        p = q
    [m.mechon(p + V(.007*math.cos(g), .012, .007*math.sin(g)), uni(V(.30*math.cos(g), -1, .30*math.sin(g) - .10)), .120, .026, .015, K2, K1, arriba=V(math.cos(g), 0, math.sin(g)), mat='Pelo') for g in np.linspace(0, TAU, 7)[:-1]]

# ------------------------------------------------------------------------------ brazos largos y manos con los dedos manchados
S_J, E_J, W_J = V(.222, 1.108, -.004), V(.318, .888, -.050), V(.372, .672, .046)
def brazos(m):
    m.brazo, m.mano = {}, {}
    for s, l in ((1, 'D'), (-1, 'I')):
        Ho, E0, W0 = esp(S_J, s), esp(E_J, s), esp(W_J, s); d = uni(E0 - Ho); d2 = uni(W0 - E0); m.brazo[l] = dict(S=Ho, E=E0, W=W0); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; eje = lambda A, D: (lambda c: c - A - D*float((c - A) @ D)); an = lambda A, B, t, w, h, a, b, n=16: np.array([mz(A, B, t) + a*math.cos(g)*w + b*math.sin(g)*h for g in (TAU*j/n for j in range(n))])
        m.pieza('Brazo' + l, Ho, 'Pecho'); sec = [(-.32, .034, .034), (-.20, .062, .060), (-.02, .080, .078), (.18, .080, .080), (.42, .068, .072), (.66, .056, .060), (.86, .050, .050), (1.03, .042, .042)]; malla(m, np.array([an(Ho, E0, t, w, h, o, f) for t, w, h in sec]), lambda c, n, u, v: pelo(c, n), 'Pelo', cv=True, ref=eje(Ho, d)); m.loft([ovalo(mz(Ho, E0, t), o, f, .040, .040, n=14) for t in (1.03, 1.045)], P3, 'Pelo'); r_ = lambda t: float(np.interp(t, [q[0] for q in sec], [q[1] for q in sec]))
        for k in range(16): g = TAU*(k + .5*(k // 8))/8; t = .24 + .30*(k // 8); q = o*math.cos(g) + f*math.sin(g); c = mz(Ho, E0, t) + q*r_(t)*.90; m.mechon(c, uni(d + q*.36), .080, .030, .012, pelo(c, q), pelo(c + d*.05, q, .15), arriba=q, mat='Pelo')
        m.pieza('Antebrazo' + l, E0, 'Brazo' + l); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; sec2 = [(-.18, .032, .032), (0, .047, .047), (.22, .061, .060), (.46, .058, .056), (.70, .048, .046), (.90, .041, .040), (1.04, .037, .036)]; r2 = lambda t: float(np.interp(t, [q[0] for q in sec2], [q[1] for q in sec2]))
        malla(m, np.array([an(E0, W0, t, w, h, o2, f2, 15) for t, w, h in sec2]), lambda c, n, u, v: pelo(c, n), 'Pelo', cv=True, ref=eje(E0, d2)); m.loft([ovalo(mz(E0, W0, t), o2, f2, .030, .030, n=12) for t in (-.185, -.18)], P3, 'Pelo')
        [m.mechon(E0 - f2*.034 + o2*x, uni(-d2*.2 - f2*.8 + d2*.9), .072, .026, .012, P4, P2, arriba=-f2, mat='Pelo') for x in (-.020, .018)]
        if s > 0:                                                                  # la cadena da cuatro vueltas y se amarra en la muñeca
            n_ = 46; K = [mz(E0, W0, .40 + .50*k/n_) + (o2*math.cos(TAU*4*k/n_) + f2*math.sin(TAU*4*k/n_))*(r2(.40 + .50*k/n_) + .010) for k in range(n_ + 1)]; [eslabon(m, mz(K[k], K[k + 1], .5), uni(K[k + 1] - K[k]), uni(mz(K[k], K[k + 1], .5) - mz(E0, W0, .40 + .50*(k + .5)/n_)), .0225, .0125, .0044, k) for k in range(n_)]
            aro(m, mz(E0, W0, .97), d2, .0415, .0060, L1, 'Goma', n=14, n2=5, arriba=f2)
        else:                                                                      # manga larga a rayas, sin polera
            T_ = np.linspace(.10, 1.02, 15); G = np.array([an(E0, W0, t, r2(t) + .007 + (.006 if i in (0, 14) else 0), r2(t) + .007 + (.006 if i in (0, 14) else 0), o2, f2, 15) for i, t in enumerate(T_)]); malla(m, G, lambda c, n, u, v: rayas(u*7, n), 'Tela', cv=True, ref=eje(E0, d2), jit=.03); [m.mechon(mz(E0, W0, .10) + (o2*math.cos(g) + f2*math.sin(g))*(r2(.1) + .008), uni(-d2 + (o2*math.cos(g) + f2*math.sin(g))*.35), .026, .013, .004, C2, C1, arriba=o2*math.cos(g) + f2*math.sin(g), mat='Tela') for g in np.linspace(0, TAU, 11)[:-1]]
            aro(m, mz(E0, W0, 1.0), d2, .045, .0060, A1, 'Goma', n=14, n2=5, arriba=f2)
        mano(m, l, s, W0, d2)

def eslabon(m, c, d, n, L, w, r, k=0, mat='Metal'):
    """Un eslabón ovalado a lo largo de d; los pares van acostados y los impares de canto."""
    d = uni(d); n = uni(np.asarray(n, float) - d*np.dot(n, d)); t = np.cross(d, n); a = n if k % 2 else t; b = t if k % 2 else n; P = [c + d*L*x + a*w*y for x, y in ((-.62, -1), (.62, -1), (1.0, -.45), (1.0, .45), (.62, 1), (-.62, 1), (-1.0, .45), (-1.0, -.45), (-.62, -1))]; m.tubo(P, [r]*9, S1 if k % 2 else S2, mat, n=5, arriba=b, tapas=(False, False), jit=.05)

UÑAS = {'D': (L1, C1, L1, C1), 'I': (rgb('#9a52e6'), rgb('#f2c22e'), rgb('#ff4a1e'), rgb('#4f9af0'))}
def mano(m, l, s, W0, f0):
    """Mano negra de dedos largos, con las uñas pintadas (la izquierda, de tanto apretar latas, quedó de todos colores)."""
    p0 = uni(-X*s - f0*np.dot(-X*s, f0)); t0 = np.cross(f0, p0); t0 = t0 if t0[2] > 0 else -t0; at = lambda f, t, p=0.0: W0 + f0*f + t0*t + p0*p; m.pieza('Mano' + l, W0, 'Antebrazo' + l); piel = lambda u, k, q, n: mz(B2, K0, .55) if float(n @ p0) > .5 else mz(K2, K0, lim_(.2 + .8*float(n[1])))
    m.loft([biselada(at(f, t), t0, -p0, w, h, .55) for f, t, w, h in ((-.018, 0, .033, .031), (.008, .001, .040, .032), (.040, .001, .049, .031), (.066, 0, .050, .027), (.082, 0, .042, .019))], piel, 'Pelo', jit=.05)
    [m.mechon(at(.000 + .014*(k % 2), x, -.027), uni(f0 - p0*.30), .050, .018, .008, K1, K0, arriba=-p0, mat='Pelo') for k, x in enumerate((-.026, -.009, .010, .027))]; m.gema(at(.036, 0, .0300), p0, .019, .005, B2, 'Goma', n=8); D = []
    for i, (b, dr, La, Lb, r) in enumerate(((at(.012, .042, .006), uni(f0*.60 + t0*.80 + p0*.14), .036, .030, .0160), (at(.076, .034, 0), uni(f0 + t0*.15), .040, .034, .0158), (at(.082, .001, 0), uni(f0), .043, .037, .0162), (at(.075, -.033, 0), uni(f0 - t0*.17), .037, .031, .0150))):
        a, c = f'Dedo{l}{i}a', f'Dedo{l}{i}b'; lado = uni(np.cross(dr, p0)); m.pieza(a, b, 'Mano' + l); e = b + dr*La; g = e + dr*Lb; col = UÑAS[l][i]
        m.loft([ovalo(b - dr*.012, lado, p0, r*.92, r*.92, n=9), ovalo(b + dr*La*.45, lado, p0, r, r, n=9), ovalo(e - dr*.002, lado, p0, r*.95, r*.95, n=9), ovalo(e + dr*.007, lado, p0, r*.66, r*.66, n=9)], piel, 'Pelo')
        if i == 1 and s < 0: aro(m, b + dr*La*.5, dr, r*1.04, .0045, O1, 'Oro', n=12, n2=5, arriba=-p0)
        m.pieza(c, e, a); tip = (lambda u, k, q, n, col=col: mz(piel(u, k, q, n), col, .85) if u > .52 else piel(u, k, q, n)) if s < 0 else piel; m.loft([ovalo(e - dr*.008, lado, p0, r*.64, r*.64, n=9), ovalo(e + dr*.004, lado, p0, r*.94, r*.94, n=9), ovalo(e + dr*Lb*.55, lado, p0, r*.92, r*.90, n=9), ovalo(e + dr*Lb*.88, lado, p0, r*.74, r*.70, n=9), ovalo(g, lado, p0, r*.40, r*.38, n=9)], tip, 'Pelo', jit=.03); m.mechon(e + dr*Lb*.70 - p0*r*.45, uni(dr + p0*.10), .040, r*.66, r*.40, mz(col, NEGRO, .25), col, arriba=-p0, dobla=p0*.35, mat='Pintura', perfil=((0, .8), (.4, .9), (.8, .5), (1, .06)))
        ej = uni(np.cross(dr, p0)); ej = uni(np.cross(dr, uni(p0*.75 - t0*.55 + f0*.15))) if i == 0 else ej; D.append((a, c, ej, i, float(np.sign(np.dot(np.cross(ej, dr), p0)))))
    m.mano[l] = dict(f=f0, p=p0, t=t0, c=at(.054, 0, .026), dedos=D, s=s)

# ------------------------------------------------------------------------------ piernas de animal: el talón va en el aire
H_J, K_J, A_J = V(.098, .655, -.035), V(.136, .440, .078), V(.142, .222, -.082); GPIE = 11.0; PLANTA = .125; ATRAS = -.030          # PLANTA y ATRAS: de la canilla a la punta y al borde de atrás de la suela
def piernas(m):
    m.pata = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        H, K, A = esp(H_J, s), esp(K_J, s), esp(A_J, s); m.pata[l] = dict(H=H, K=K, A=A); d = uni(K - H); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; eje = lambda A_, D: (lambda c: c - A_ - D*float((c - A_) @ D))
        an = lambda A_, B_, t, w, a, b, o_, f_, n=18: np.array([mz(A_, B_, t) + o_*math.cos(g)*w + f_*math.sin(g)*(a if math.sin(g) > 0 else b) for g in (TAU*j/n for j in range(n))])
        m.pieza('Muslo' + l, H, 'Cadera'); sec = [(-.24, .050, .050, .054), (-.08, .082, .084, .090), (.14, .096, .098, .102), (.38, .092, .094, .094), (.64, .076, .080, .076), (.86, .062, .066, .064), (1.06, .052, .054, .052)]; media = s > 0
        malla(m, np.array([an(H, K, t, w, a, b, o, f) for t, w, a, b in sec]), (lambda c, n, u, v: rayas(u*6.0, n)) if media else (lambda c, n, u, v: pelo(c, n)), 'Tela' if media else 'Pelo', cv=True, ref=eje(H, d), jit=.05); m.loft([ovalo(mz(H, K, t), o, f, .050, .052, n=14) for t in (1.055, 1.065)], C2 if media else P3, 'Tela')
        if not media:
            for k in range(10): g = TAU*(k + .5)/10; q = o*math.cos(g) + f*math.sin(g); c = mz(H, K, .46) + q*.078; m.mechon(c, uni(d + q*.34), .085, .034, .013, pelo(c, q), pelo(c + d*.06, q, .1), arriba=q, mat='Pelo')
        else: hoyo(m, lambda x, y: mz(H, K, .52) - d*y + (f*math.cos(x/.085) + o*math.sin(x/.085))*.0875, .034, .026, f)
        m.pieza('Pierna' + l, K, 'Muslo' + l); d2 = uni(A - K); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; sec = [(-.17, .038, .038, .038), (-.05, .054, .054, .056), (.12, .058, .054, .066), (.34, .052, .048, .062), (.58, .040, .038, .046), (.82, .034, .034, .038), (1.04, .034, .034, .038)]
        malla(m, np.array([an(K, A, t, w, a, b, o2, f2) for t, w, a, b in sec]), (lambda c, n, u, v: rayas(u*7.0 + 1, n)) if media else (lambda c, n, u, v: pelo(c, n, osc=lim_((u - .5)*1.6))), 'Tela' if media else 'Pelo', cv=True, ref=eje(K, d2), jit=.05); m.loft([ovalo(mz(K, A, t), o2, f2, .038, .038, n=14) for t in (-.175, -.17)], C2 if media else P3, 'Tela')
        if not media:                                                              # rodillera de tapa de olla
            c = K + uni(f + f2)*.056 - Y*.004; n_ = uni(f + f2 + Y*.1); disco(m, c, n_, .062, .009, S1, 'Metal', n=16, col_canto=S2); disco(m, c + n_*.010, n_, .040, .005, S0, 'Metal', n=14, col_canto=S2); m.tubo([c + n_*.012, c + n_*.024, c + n_*.032], [.010, .008, .013], R1, 'Goma', n=8); [m.tubo([c + (o*math.cos(g) - n_*(1 - 0)*0)*.052*k + Y*h, K + o*k*.058 + Y*h - n_*.03, K - n_*.052 + Y*h], [.0058]*3, N2, 'Goma', n=5, aplana=1.5) for k in (1, -1) for h in (.024, -.030) for g in (0,)]
        zapatilla(m, l, s, K, A, o2, f2)

def hoyo(m, S, a, b, hacia):
    """Un hoyo en la media: pelo adentro y el borde corrido."""
    N = uni(hacia); q = lambda x, y, h: S(x, y) + N*h; bo = lambda k, h: np.array([q(math.cos(g)*a*k*(1 + .10*math.sin(g*5)), math.sin(g)*b*k*(1 + .12*math.sin(g*7 + 1)), h) for g in (TAU*(j + .5)/14 for j in range(14))]); m.loft([bo(1.0, .001), bo(.95, .0050), bo(.02, .0065)], lambda u, k, c, n_: pelo(c, n_, .10), 'Pelo', (False, True), jit=.05)
    for j in range(12): g = TAU*j/12; c = q(math.cos(g)*a, math.sin(g)*b, .0045); o = uni(c - S(0, 0)); m.mechon(c - o*.004, uni(o*.8 + N*.5), .014, .0060, .0025, C1, C0, arriba=N, mat='Tela')

def zapatilla(m, l, s, K, A, o2, f2):
    """Zapatilla de caña alta, cada una de un color, cortada adelante para que salgan las garras."""
    a = math.radians(s*GPIE); F, La = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); at = lambda f, w, y: V(A[0], 0, A[2]) + F*f + La*w*s + Y*y; m.pata[l].update(F=F, La=La); c0, c1, c2 = (L0, L1, L2) if s > 0 else (C0, C1, C2); lona = lambda u, k, c, n: mz(mz(c2, N3, .15), mz(c1, c0, .15), lim_(.30 + .75*(.5 + .5*float(n[1]))))
    m.pieza('Pie' + l, A, 'Pierna' + l); mt = [(.000, .222, .045, .046), (.012, .190, .044, .045), (.028, .155, .044, .044), (.052, .115, .047, .044), (.082, .082, .053, .042)]          # la canilla: del talón en el aire a la punta
    dp = uni(at(.082, 0, .082) - at(0, 0, .222)); no = uni(np.cross(La*s, dp)); no = no if no[2] > 0 else -no; m.loft([ovalo(at(f, 0, y), La, no, w, h, h, n=14, p=2.6) for f, y, w, h in mt], lona, 'Tela', jit=.05); aro(m, at(-.001, 0, .226), -dp, .0470, .0085, mz(c2, N3, .3), 'Tela', n=14, n2=5, arriba=no)
    m.mechon(at(-.030, 0, .232), uni(V(0, 1, 0) - F*.5), .040, .014, .006, c1, c0, arriba=-F, mat='Tela', perfil=((0, 1), (.6, 1), (1, .7)))          # la lengüeta de atrás
    for i, (f, y) in enumerate(((.018, .186), (.032, .156), (.050, .126), (.072, .100))):          # cordones cruzados, cada uno de lo que encontró
        c = at(f, 0, y) + no*.0465; [m.tubo([c - La*.026*k - dp*.006, c + no*.005, c + La*.026*k + dp*.010], [.0042]*3, (T0, T0) [i % 2] if s > 0 else (A1, T0)[i % 2], 'Tela', n=5) for k in (1, -1)]
    c = at(.018, 0, .200) + no*.050; [m.tubo([c, c + La*k*.028 + no*.014 + Y*.010, c + La*k*.036 + no*.012 - Y*.012, c], [.0040]*4, T0 if s > 0 else A1, 'Tela', n=4) for k in (1, -1)]
    ancho = lambda f: float(np.interp(f, (.028, .045, .080, .125, .170, .205, .225), (.030, .048, .055, .061, .062, .052, .030)))
    def su(y, k, f0, f1): t = np.linspace(0, 1, 8); R_ = [(f0 + (f1 - f0)*q, ancho(f0 + (f1 - f0)*q)) for q in t]; return np.array([at(f, w*k, y) for f, w in R_ + [(f, -w) for f, w in R_[::-1]]])
    m.loft([ovalo(at(f, 0, y), La, Y, w, h1, h2, n=14, p=2.6) for f, y, w, h1, h2 in ((.032, .062, .032, .034, .026), (.050, .062, .046, .040, .030), (.085, .058, .053, .036, .030), (.128, .052, .057, .030, .028))], lona, 'Tela', jit=.04)
    m.loft([su(.003, .94, .026, .130), su(.008, 1.0, .026, .132), su(.032, 1.05, .026, .132), su(.038, 1.0, .028, .130)], lambda u, k, c, n: N1 if n[1] < -.5 else (T0 if u < .8 else T1), 'Goma', jit=.04); m.tubo([at(f, ancho(f)*1.06, .020) for f in (.04, .07, .10, .13)], [.0032]*4, C1 if s > 0 else L1, 'Goma', n=4); m.tubo([at(f, -ancho(f)*1.06, .020) for f in (.04, .07, .10, .13)], [.0032]*4, C1 if s > 0 else L1, 'Goma', n=4)
    b = at(PLANTA, 0, .030); m.pieza('Punta' + l, b, 'Pie' + l); m.loft([su(.003, .94, .124, .222), su(.008, 1.0, .122, .228), su(.026, 1.05, .122, .228), su(.031, 1.0, .124, .222)], lambda u, k, c, n: N1 if n[1] < -.5 else (T0 if u < .8 else T1), 'Goma', jit=.04)
    m.loft([ovalo(at(f, 0, y), La, Y, w, h1, h2, n=14, p=2.6) for f, y, w, h1, h2 in ((.112, .052, .054, .028, .028), (.140, .050, .058, .028, .024), (.158, .048, .058, .024, .020))], lona, 'Tela', jit=.04)
    for i, w0 in enumerate((-.036, 0, .036)):                                      # tres dedos negros con garra
        r = .0205 if w0 == 0 else .0185; L = .012 if w0 == 0 else 0; m.loft([ovalo(at(f + L, w0*k, y), La, Y, r*q, r*q*.92, r*q*.8, n=9) for f, y, q, k in ((.146, .048, .85, 1), (.176, .049, 1.05, 1.04), (.200, .045, .98, 1.06), (.214, .041, .60, 1.06))], lambda u, k, c, n: mz(K2, K0, lim_(.2 + .8*float(n[1]))), 'Pelo'); m.mechon(at(.204 + L, w0*1.07, .046), uni(F - Y*.35), .036, .0105, .0085, T2, T0, arriba=Y, dobla=(0, -.5, 0), mat='Pelo', perfil=((0, .9), (.4, .85), (.8, .45), (1, .05)))

# ------------------------------------------------------------------------------ la cadena, el candado y las latas
ESL, PASO_E = 40, .072          # cuántos eslabones hay y cada cuánto va uno (estirada llega a 2,9 bloques)
def cadena(m):
    """Los eslabones se modelan acostados a lo largo de z; punk_cuerpo.py los pone uno por uno sobre la cuerda simulada."""
    for k in range(ESL): m.pieza(f'Eslabon{k}', V(0, 0, 0), 'Hiena', .002); eslabon(m, V(0, 0, 0), Z, Y, .044, .0235, .0082, k)
    m.pieza('Candado', V(0, 0, 0), 'Hiena', .002)          # cuelga del arco: origen arriba, el cuerpo hacia -y
    m.tubo([V(math.sin(g)*.050, -.052 + math.cos(g)*.052, 0) for g in np.linspace(-1.75, 1.75, 11)] , [.0135]*11, [S0, S2], 'Metal', n=8, arriba=Z); [m.tubo([V(s*.0495, -.060, 0), V(s*.050, -.100, 0)], [.0135]*2, S1, 'Metal', n=8) for s in (1, -1)]
    F = [(-.082, -.088), (.082, -.088), (.090, -.100), (.090, -.215), (.070, -.240), (-.070, -.240), (-.090, -.215), (-.090, -.100)]; c = V(0, -.164, 0); an = lambda k, z: np.array([V(x*k, c[1] + (y - c[1])*k, z) for x, y in F])
    m.loft([an(.90, -.044), an(1.0, -.034), an(1.0, .034), an(.90, .044)], lambda u, k, q, n: O2 if ruido(q, 30, 3) > .66 else (O1 if n[1] > -.4 else O2), 'Oro', jit=.05); [m.caja(V(0, y, 0), X, Y, Z, (.0925, .0045, .0470), O3, 'Oro', b=.2) for y in (-.118, -.212)]
    for z, sg in ((.0455, 1), (-.0455, -1)):                                       # la cerradura es una boca que se ríe
        e = V(0, 0, sg); m.gema(V(0, -.146, z), e, .0155, .003, NEGRO, 'Tinta', n=10); m.loft([np.array([V(x*w, y, z + sg*h) for x, y, w in ((-.010, -.150, 1), (.010, -.150, 1), (.017, -.186, 1), (-.017, -.186, 1))]) for h in (0, .0028)], NEGRO, 'Tinta', (False, True), jit=0)
        [m.tubo([V(s*(.044 + .0145*math.cos(g)), -.132 + .0145*math.sin(g), z + sg*.001) for g in np.linspace(math.pi*(.05 if s > 0 else -.05), math.pi*(1.05 if s > 0 else .95), 8)] + [V(s*(.044 + .0145*math.cos(math.pi*(.05 if s > 0 else -.05))), -.132, z + sg*.001)], [.0034]*9, C1, 'Pintura', n=4, jit=0) for s in (1, -1)]; m.tubo([V(-.060 + .0109*j, (-.193 if j % 2 else -.207), z + sg*.001) for j in range(12)], [.0032]*12, L1, 'Pintura', n=4, jit=0)          # ojos entrecerrados y una hilera de dientes
    [m.gema(V(x, y, .043), Z, .0065, .004, O0, 'Oro', n=6) for x in (-.074, .074) for y in (-.101, -.226)]

def latas(m):
    """La lata que tiene en la mano. La tapa y la franja cambian de color (una pieza por pintura)."""
    m.pieza('Lata', V(0, 0, 0), 'Hiena', .002); E = lambda x, y, z: V(x, y, z); r, h = .036, .150; an = lambda k, y, n=14: np.array([E(math.cos(a)*r*k, y, math.sin(a)*r*k) for a in (TAU*(j + .5)/n for j in range(n))])
    m.loft([an(.84, -h*.5), an(1.0, -h*.46), an(1.0, h*.32), an(.96, h*.36), an(.62, h*.44), an(.60, h*.46)], [S2, S1, S1, S0], 'Metal', jit=.03); m.loft([an(.30, h*.46), an(.30, h*.54), an(.16, h*.56)], T0, 'Goma', jit=.03); m.gema(E(0, h*.52, r*.30), Z, .0045, .003, NEGRO, 'Tinta', n=6); escribe(m, lambda x, y: E(math.sin(x/r)*(r*1.075), y - .012, math.cos(x/r)*(r*1.075)), 'JA', .040, .022, .028, .0036, NEGRO)
    for t in TINTAS: m.pieza('Lata_' + t, V(0, 0, 0), 'Lata', .002 if t != 'limon' else 1.0); a, a2 = TINTA[t]; m.loft([an(1.02, -h*.32), an(1.045, -h*.30), an(1.045, h*.18), an(1.02, h*.20)], lambda u, k, c, n: a, 'Pintura', (False, False), jit=.03); m.loft([an(.44, h*.465), an(.46, h*.50), an(.36, h*.505)], a2, 'Pintura', (False, False), jit=.02); m.tubo([E(r*1.03, h*.10, 0), E(r*1.05, -h*.10, 0), E(r*1.04, -h*.36, 0)], [.0050, .0040, .0062], a, 'Pintura', n=5, jit=0)

# ------------------------------------------------------------------------------ la patineta: el cartel «NO PISAR»
TL, TW, RR = .335, .102, .034          # medio largo, medio ancho, radio de la rueda
def alto_tabla(z): return .050*max(0, abs(z) - TL*.58)**1.5/(TL*.42)**1.5*1.0
def patineta(m):
    """Origen = el centro de la tabla, por arriba; rueda hacia +z. Las ruedas tocan el piso en y = -.092."""
    m.pieza('Tabla', V(0, 0, 0), 'Hiena', .002); w = lambda z: TW*(1 - max(0, (abs(z) - TL*.70)/(TL*.30))**2.6*.62); zs = np.linspace(-TL, TL, 17); xs = (-1, -.90, -.45, 0, .45, .90, 1)
    G = np.array([[V(x*w(z), alto_tabla(z)*.95 + (.004 if abs(x) == 1 else 0), z) for x in xs] for z in zs]); N = np.broadcast_to(Y, G.shape)
    pano(m, G - Y*.014, N, .014, lambda c, n, u, v: (N3 if abs(v - .5) > .425 or not .035 < u < .965 else (A1 if ruido(c, 13, 4) < .70 else A2)), 'Laca', dorso=lambda c, n, u, v: mz(S2, S3, ruido(c, 11, 9)), borde=S3, jit=.03)
    f = lambda x, y, h=.0030: V(y, alto_tabla(x)*.95 + h, x); escribe(m, lambda x, y: f(x - .062, y), 'NO PISAR', .064, .040, .0500, .0066, N3, 'Pintura', n=5)          # se lee de costado
    c = f(.222, 0); ci = lambda r, h: np.array([V(math.cos(a)*r, c[1] + h, .222 + math.sin(a)*r) for a in (TAU*(j + .5)/18 for j in range(18))]); m.tubo([V(math.cos(a)*.046, c[1] + .003, .222 + math.sin(a)*.046) for a in np.linspace(0, TAU, 21)], [.0058]*21, R1, 'Pintura', n=5, tapas=(False, False)); m.gema(V(.006, c[1] + .001, .222), Y, .0165, .003, N3, 'Pintura', n=9); [m.gema(V(-.014 - .004*math.cos(g*1.0), c[1] + .001, .222 + g), Y, .0068, .0025, N3, 'Pintura', n=7) for g in (-.018, 0, .018)]; m.tubo([V(.030, c[1] + .0045, .190), V(-.030, c[1] + .0045, .254)], [.0052]*2, R1, 'Pintura', n=5)          # prohibidas las patas
    [m.gema(V(sx*.026, .001, sz*.180 + dz), Y, .0055, .003, S1, 'Metal', n=6) for sx in (1, -1) for sz in (1, -1) for dz in (-.022, .022)]          # los pernos
    for i, sz in enumerate((1, -1)):                                               # ejes y ruedas
        z = sz*.190; m.en('Tabla'); m.caja(V(0, -.022, z), X, Y, Z, (.030, .008, .034), S3, 'Metal', b=.3); m.loft([biselada(V(0, -.030, z), X, Z, .024, .022, .4), biselada(V(0, -.052, z), X, Z, .046, .012, .4), biselada(V(0, -.062, z), X, Z, .058, .010, .4)], [S2, S1], 'Metal'); m.tubo([V(-.100, -.058, z), V(.100, -.058, z)], [.0072]*2, S2, 'Metal', n=6)
        m.pieza(f'Rueda{i}', V(0, -.092 + RR, z), 'Tabla')
        for s in (1, -1): c = V(s*.082, -.092 + RR, z); an = lambda r_, x: np.array([c + V(x*s, math.cos(a)*r_, math.sin(a)*r_) for a in (TAU*(j + .5)/14 for j in range(14))]); m.loft([an(RR*.84, -.021), an(RR, -.013), an(RR, .013), an(RR*.84, .021), an(RR*.46, .020), an(RR*.44, .012)], lambda u, k, q, n: (C1 if k % 7 else C3), 'Goma', jit=.03); m.gema(c + X*s*.013, X*s, RR*.38, .008, S0, 'Metal', n=6)
    # por abajo: el papelito (se escribe al revés en z porque se mira desde el otro lado)
    m.en('Tabla'); q = lambda x, y, h=0.0: V(y, -.0155 - h, x); m.loft([np.array([q(x*k, y*k, h) for x, y in ((-.118, -.052), (.120, -.046), (.116, .050), (-.112, .046))]) for k, h in ((1, 0), (1, .0025), (.98, .0035))], T0, 'Tela', (False, True), jit=.02); escribe(m, lambda x, y: q(-x, y + .020, .0048), 'DEVOLVER', .026, .0165, .0225, .0024, C2); escribe(m, lambda x, y: q(-x, y - .016, .0048), 'EL LUNES', .026, .0165, .0225, .0024, C2); [m.caja(q(x, y, .004), Z, X, Y, (.020, .009, .0015), A1, 'Tela', b=.2) for x, y in ((-.116, 0), (.118, 0))]

# ------------------------------------------------------------------------------ Pelusa, el buitre calvo
def pelusa(m):
    """Se modela parado, con las patas en y = 0. Mide un gato chico sentado; la cabeza es media guagua."""
    m.pieza('Pelusa', V(0, 0, 0), 'Hiena'); plu = lambda c, n: mz(mz(G2, G1, lim_(.2 + 1.2*(.5 + .5*float(n[1])))), G0, .5*(ruido(c, 60, 4) > .62))
    for s, l in ((1, 'D'), (-1, 'I')):
        p = V(s*.026, .046, .000); m.pieza('PePata' + l, p, 'Pelusa'); m.tubo([p + Y*.012, p - Y*.030, V(s*.028, .008, .004)], [.0085, .0068, .0072], B1, 'Goma', n=6); [m.tubo([V(s*.028, .009, .004), V(s*.028 + x*.018, .007, .004 + z*.024), V(s*.028 + x*.026, .004, .004 + z*.036)], [.0072, .0062, .0020], [B1, N2], 'Goma', n=5) for x, z in ((-.75, .9), (0, 1.15), (.75, .9), (0, -.9))]
    m.pieza('PeCuerpo', V(0, .060, .002), 'Pelusa'); m.loft([ovalo(V(0, y, z), X, Z, w, f, b, n=14, p=2.2) for y, z, w, f, b in ((.034, -.004, .020, .018, .022), (.046, -.002, .046, .040, .046), (.074, .000, .056, .050, .052), (.104, .002, .050, .044, .046), (.126, .006, .032, .028, .030))], lambda u, k, c, n: mz(plu(c, n), T1, .75*lim_((float(n[2]) - .55)/.2)), 'Pelo', jit=.06)
    for i in range(3):          # panza y lomo de plumón
        for j in range(10): a = TAU*(j + .5*(i % 2))/10; q = V(math.sin(a)*(.054 - .003*i), .062 + .024*i, math.cos(a)*(.049 - .003*i)); m.mechon(q, uni(V(math.sin(a)*.6, -1, math.cos(a)*.6)), .036, .015, .007, T2 if math.cos(a) > .55 else G2, T0 if math.cos(a) > .55 else (G0 if (i + j) % 3 == 0 else G1), arriba=V(math.sin(a), 0, math.cos(a)), mat='Pelo')
    [m.mechon(V(0, .060, -.046) + X*x, uni(V(x*8, -.25, -1)), .060, .017, .005, G2, G1, arriba=Y, mat='Pelo', perfil=((0, .6), (.4, 1), (.85, .9), (1, .4))) for x in (-.020, 0, .020)]
    m.pieza('PeCuello', V(0, .118, .006), 'PeCuerpo'); [m.gema(V(math.sin(a)*.036, .126 + .004*math.sin(a*3), .006 + math.cos(a)*.034), uni(V(math.sin(a), .5, math.cos(a))), .0165, .013, T0 if j % 2 else T1, 'Pelo', n=7) for j, a in enumerate(TAU*k/11 for k in range(11))]          # el cuello de plumón blanco
    m.tubo([V(0, .118, .004), V(0, .144, .012), V(0, .166, .020)], [.0200, .0165, .0180], B1, 'Goma', n=9)
    m.pieza('PeCabeza', V(0, .162, .018), 'PeCuello'); c = V(0, .205, .026); bola(m, c, (.050, .046, .048), lambda u, k, q, n: mz(B1, B0, lim_(.25 + .8*(.5 + .5*float(n[1])))), 'Goma', n=16, filas=(-.96, -.75, -.36, .06, .45, .78, .96)); m.gema(c + V(-.018, .036, .022), uni(V(-.4, .8, .5)), .012, .003, BLANCO, 'Brillo', n=7)          # la pelada brilla
    m.loft([ovalo(c + V(0, y, z), X, Y, w, h, h2, n=9, p=2.3) for y, z, w, h, h2 in ((-.006, .036, .024, .018, .014), (-.007, .054, .020, .016, .010), (-.012, .070, .014, .013, .006), (-.024, .080, .007, .010, .006), (-.034, .081, .002, .003, .003))], lambda u, k, q, n: mz(J1, J0, lim_(.5 + .6*float(n[1]))) if u < .62 else N2, 'Goma')
    m.pieza('PePico', c + V(0, -.018, .034), 'PeCabeza'); m.loft([ovalo(c + V(0, y, z), X, Y, w, .003, h, n=9, p=2.3) for y, z, w, h in ((-.019, .032, .019, .010), (-.020, .052, .015, .008), (-.022, .070, .006, .004))], J2, 'Goma')
    for s, l in ((1, 'D'), (-1, 'I')):
        e = c + V(s*.0235, .0085, .0355); d = uni(V(s*.42, .08, 1)); m.pieza('PeOjo' + l, e, 'PeCabeza'); m.gema(e, d, .0190, .0090, ESCL, 'Ojo', n=14); m.gema(e + d*.0080 - X*s*.002, d, .0098, .0030, NEGRO, 'Tinta', n=11); m.gema(e + d*.0110 + V(-.0032, .0040, 0), d, .0034, .0015, BLANCO, 'Brillo', n=6)
        m.pieza('PeFeliz' + l, e, 'PeCabeza', .002); S_ = np.cross(Y, d); m.gema(e, d, .0185, .0080, B0, 'Goma', n=13); m.tubo([e + d*.0092 + S_*x*.0125 + Y*(.0076*math.cos(x*1.4) - .003) for x in (-1, -.5, 0, .5, 1)], [.0016, .0030, .0033, .0030, .0016], NEGRO, 'Tinta', n=4)
        m.pieza('PeCeja' + l, e + Y*.020, 'PeCabeza'); m.tubo([e + V(-s*.013, .0205, .008), e + V(s*.003, .0245, .009), e + V(s*.016, .0215, .001)], [.0030, .0042, .0026], K1, 'Tinta', n=5)
        m.pieza('PeParp' + l, e, 'PeCabeza', .002); m.gema(e + d*.001, d, .0198, .0098, B1, 'Goma', n=14); m.tubo([e + d*.0095 + S_*x*.0150 - Y*.002 for x in (-1, 0, 1)], [.0012, .0024, .0012], K1, 'Tinta', n=4)
        a0 = V(s*.044, .106, .000); m.pieza('PeAla' + l, a0, 'PeCuerpo'); m.loft([ovalo(a0 + V(s*x, y, z), Z, Y, w, t, t, n=8) for x, y, z, w, t in ((-.012, .000, 0, .018, .012), (.010, -.010, -.002, .026, .012), (.020, -.034, -.006, .027, .010), (.022, -.056, -.012, .018, .006))], lambda u, k, q, n: plu(q, n), 'Pelo')
        m.pieza('PeMano' + l, a0 + V(s*.021, -.050, -.010), 'PeAla' + l); [m.mechon(a0 + V(s*.021, -.042, -.010 + z*.4), uni(V(s*.10, -1, z*7)), L, .014, .0045, G2, G0 if k == 1 else G1, arriba=X*s, mat='Pelo', perfil=((0, .7), (.45, 1), (.85, .85), (1, .3))) for k, (z, L) in enumerate(((.020, .040), (.000, .052), (-.022, .050), (-.040, .042)))]
    p = c + V(0, .043, -.002); m.pieza('PeTenedor', p, 'PeCabeza'); m.tubo([p - Y*.010, p + Y*.016, p + V(0, .030, -.002)], [.0052, .0046, .0060], S1, 'Metal', n=6); m.caja(p + V(0, .034, -.002), Z, Y, X, (.022, .0055, .0040), S1, 'Metal', b=.3); [m.tubo([p + V(0, .034, z), p + V(0, .058, z*1.05), p + V(0, .082, z*1.15)], [.0040, .0036, .0010], S0, 'Metal', n=5) for z in (-.020, -.007, .006, .019)]; [m.caja(p + V(0, .000, .0) + V(x, 0, 0), X, Y, Z, (.012, .0030, .030), A1, 'Tela', b=.3) for x in (0,)]          # el tenedor, pegado con cinta
    m.pieza('PeCresta', p, 'PeCabeza', .002); [m.mechon(p + V(0, -.008 - 9*z*z, z), uni(V(0, 1, z*14 - .15)), L, .014, .012, L2, L1, arriba=Z, mat='Pintura', perfil=((0, .8), (.35, 1), (.75, .6), (1, .06))) for z, L in ((.028, .030), (.012, .042), (-.006, .050), (-.024, .044), (-.038, .030))]          # la cresta de sus sueños
PK = 1.30          # cuánto se agranda

# ------------------------------------------------------------------------------ cosas que saca en las esperas
def utileria(m):
    R_ = 'Hiena'; o = V(0, 0, 0); cadena(m); latas(m); patineta(m); pelusa(m); from raton_ladron import escalar; escalar(m, [n for n in m.orden if n.startswith('Pe') and n not in ('Pecho', 'Pelusa')] + ['Pelusa'], o, PK)
    # el globo de chicle de arándano: una esfera de radio 1 que crece desde la boca (origen = donde lo sopla, hacia +z)
    az0, az1, az2 = rgb('#a9d0ff'), rgb('#5b9df2'), rgb('#2f62b8')
    for n, r0 in (('Chicle', 1.0), ('Chicle2', 1.0)): m.pieza(n, o, R_, .002); bola(m, V(0, 0, .94), (1.0, 1.0, 1.0), lambda u, k, q, n_: mz(mz(az2, az1, lim_(.25 + .75*(.5 + .5*float(n_[1])))), az0, lim_((float(n_[1]) - .3)*.9)), 'Pintura', n=18, filas=(-.98, -.86, -.62, -.28, .08, .42, .72, .92, .99), eje=Z); m.gema(V(-.42, .58, 1.52), uni(V(-.45, .62, .62)), .22, .05, BLANCO, 'Brillo', n=8, aplana=.6); m.gema(V(-.16, .82, 1.32), uni(V(-.18, .88, .40)), .10, .04, BLANCO, 'Brillo', n=7)
    m.pieza('ChicleCara', o, R_, .002); r = np.random.default_rng(2); [m.loft([np.array([V(math.cos(a)*(.075 + .030*math.sin(a*5 + i) + .018*math.sin(a*8))*k, math.sin(a)*(.060 + .022*math.sin(a*4 + 1) + .016*math.cos(a*7))*k, h - .9*(k*.075)**2*3) for a in (TAU*j/26 for j in range(26))]) for k, h in ((1, -.004), (.96, .010), (.6, .017), (.03, .019))], [az2, az1, az0], 'Pintura', (False, True), jit=.04) for i in (0,)]
    # el cartel de «PINTURA FRESCA»: se para solo en el piso
    m.pieza('Cartel', o, R_, .002)
    for sg in (1, -1): R = rx(math.radians(-13*sg)); T_ = lambda x, y, z=0.0, R=R, sg=sg: V(0, .50, 0) + R @ V(x*sg, y - .50, z*sg) ; m.loft([np.array([T_(x*k, .245 + (y - .245)*k, z) for x, y in ((-.150, .030), (.150, .030), (.150, .470), (.130, .492), (-.130, .492), (-.150, .470))]) for k, z in ((.97, -.010), (1, -.006), (1, .006), (.97, .010))], A1, 'Laca', jit=.03); escribe(m, lambda x, y: T_(x, .385 + y, .0125), 'OJO!', .080, .046, .062, .0075, N3, 'Pintura'); escribe(m, lambda x, y: T_(x, .270 + y, .0125), 'PINTURA', .044, .026, .0360, .0048, C2, 'Pintura'); escribe(m, lambda x, y: T_(x, .200 + y, .0125), 'FRESCA', .044, .026, .0380, .0048, C2, 'Pintura'); escribe(m, lambda x, y: T_(x, .110 + y, .0125), 'PERDÓN', .026, .016, .0230, .0028, N1, 'Pintura')
    m.tubo([V(-.155, .497, 0), V(.155, .497, 0)], [.012]*2, S2, 'Metal', n=6)
    # la tapa de basurero, de espejo
    m.pieza('Tapa', o, R_, .002); an = lambda r_, z, n=22: np.array([V(math.cos(a)*r_, math.sin(a)*r_, z) for a in (TAU*(j + .5)/n for j in range(n))]); m.loft([an(.176, -.012), an(.186, -.004), an(.182, .010), an(.150, .016), an(.146, .010), an(.02, .012)], lambda u, k, c, n: mz(S2, S1, ruido(c, 22, 3)) if u < .6 else mz(rgb('#cfe2ee'), S0, .5 + .5*math.sin(c[0]*20 + c[1]*14)), 'Metal', (True, True), jit=.03); [m.tubo([V(-.050 + d, .020 + d, .0150), V(.010 + d, .085 + d*.5, .0150)], [.0045]*2, BLANCO, 'Brillo', n=4, jit=0) for d in (0, .030)]; m.tubo([V(-.045, 0, -.012), V(-.040, 0, -.040), V(.040, 0, -.040), V(.045, 0, -.012)], [.009]*4, S2, 'Metal', n=6)
    # su hueso de siempre (y las dos mitades, para cuando se le quiebra)
    h0, h1 = rgb('#fff3d6'), rgb('#d9c49a')
    for n, x0, x1 in (('Hueso', -.115, .115), ('Hueso0', -.115, 0), ('Hueso1', 0, .115)):
        m.pieza(n, o, R_, .002); m.tubo([V(x, 0, 0) for x in np.linspace(x0, x1, 5)], [.022 if abs(x) < .06 else .027 for x in np.linspace(x0, x1, 5)], [h1, h0, h1], 'Tela', n=9, jit=.05, arriba=Z); [m.gema(V(s*.122, y, 0), uni(V(s*.6, y*30, 0)), .034, .030, h0, 'Tela', n=9) for s in ((1, -1) if n == 'Hueso' else ((-1,) if x1 == 0 else (1,))) for y in (.024, -.024)]
        if n != 'Hueso': s = 1 if x1 == 0 else -1; [m.mechon(V(0, math.cos(g)*.013, math.sin(g)*.013), uni(V(s, math.cos(g)*.2, math.sin(g)*.2)), .020 + .012*(k % 2), .009, .006, h1, h0, arriba=Z, mat='Tela') for k, g in enumerate(np.linspace(0, TAU, 7)[:-1])]
        else: aro(m, V(.040, 0, 0), X, .0255, .0055, C1, 'Tela', n=12, n2=4)
    # la nota de «VUELVO EL LUNES» y el puntaje de Pelusa
    m.pieza('Aviso', o, R_, .002); m.tubo([V(0, -.02, -.006), V(0, .42, -.006)], [.012, .010], O3, 'Tela', n=6); m.loft([np.array([V(x*k, .435 + y*k, z) for x, y in ((-.185, -.100), (.180, -.108), (.190, .098), (-.180, .108))]) for k, z in ((1, -.006), (1, .004), (.985, .007))], T0, 'Tela', jit=.03); escribe(m, lambda x, y: V(x, .478 + y, .0100), 'VUELVO', .062, .036, .0480, .0062, C1, 'Pintura'); escribe(m, lambda x, y: V(x, .395 + y, .0100), 'EL LUNES', .050, .027, .0385, .0050, N2, 'Pintura')
    m.pieza('Siete', o, R_, .002); m.tubo([V(0, -.03, 0), V(0, .055, 0)], [.0045]*2, O3, 'Tela', n=5); m.loft([np.array([V(x, .095 + y, z) for x, y in ((-.044, -.046), (.044, -.046), (.044, .046), (-.044, .046))]) for z in (-.003, .003)], T0, 'Tela', jit=.02); escribe(m, lambda x, y: V(x, .095 + y, .0050), '7', .058, .036, .04, .0062, R1, 'Pintura')
    # el tacho de reciclar
    m.pieza('Tacho', o, R_, .002); aa = lambda r_, y, n=18: np.array([V(math.cos(a)*r_, y, math.sin(a)*r_) for a in (TAU*(j + .5)/n for j in range(n))]); m.loft([aa(.150, .0), aa(.158, .012), aa(.182, .400), aa(.196, .404), aa(.196, .428), aa(.182, .432), aa(.170, .300), aa(.02, .295)], lambda u, k, c, n: (L2 if k % 3 else mz(L2, L3, .5)) if u < .8 else N3, 'Metal', (True, True), jit=.04)
    en = lambda x, y: V(x, .222 + y, math.sqrt(.1755**2 - x*x) + .0035); ve = [V(math.sin(g)*.088, math.cos(g)*.088, 0) for g in (0, TAU/3, 2*TAU/3)]
    for i in range(3): a, b = ve[i], ve[(i + 1) % 3]; q = lambda u: en(*(a + (b - a)*u)[:2]); m.tubo([q(u) for u in (.16, .32, .48, .64)], [.0085]*4, T0, 'Tela', n=6, jit=0); m.mechon(q(.60), uni(q(.90) - q(.60)), .052, .024, .005, T0, T0, arriba=Z, mat='Tela', perfil=((0, 1), (.5, .55), (1, .03)))          # tres flechas que se persiguen
    escarabajos(m)

def escarabajos(m):
    """Una escarabaja con cartera y sus tres hijos en fila: los únicos que la hacen frenar."""
    for i in range(4):
        k = 1.0 if i == 0 else .56; n = f'Bicho{i}'; m.pieza(n, V(0, 0, 0), 'Hiena', .002); c0, c1 = (rgb('#2fb7a8'), rgb('#146a68')) if i == 0 else ((rgb('#59d0c0'), rgb('#1f8a84')) if i != 2 else (rgb('#ffb347'), rgb('#c26a10')))
        for s in (1, -1): [m.tubo([V(s*.040*k, .034*k, z*k), V(s*.072*k, .040*k, z*1.2*k), V(s*.086*k, .004, z*1.35*k)], [.0065*k, .0055*k, .0030*k], N2, 'Goma', n=5) for z in (-.036, 0, .036)]
        bola(m, V(0, .046*k, -.008*k), (.052*k, .040*k, .068*k), lambda u, q, p, nn: (N2 if abs(p[0]) < .005*k and nn[1] > .2 else mz(c1, c0, lim_(.2 + .9*float(nn[1])))), 'Laca', n=14); m.gema(V(-.018*k, .080*k, .010*k), uni(V(-.3, 1, .2)), .010*k, .003, BLANCO, 'Brillo', n=6); h = V(0, .046*k, .070*k); bola(m, h, (.030*k, .027*k, .026*k), N2, 'Goma', n=11)
        for s in (1, -1): m.gema(h + V(s*.013, .011, .019)*k, uni(V(s*.3, .2, 1)), .0100*k, .005*k, ESCL, 'Ojo', n=9); m.gema(h + V(s*.0125, .011, .0245)*k, uni(V(s*.3, .2, 1)), .0052*k, .002, NEGRO, 'Tinta', n=7); m.tubo([h + V(s*.010, .022, .010)*k, h + V(s*.022, .048, .026)*k], [.0030*k, .0020*k], N2, 'Goma', n=4); m.gema(h + V(s*.022, .049, .026)*k, Y, .0050*k, .005*k, c0, 'Laca', n=6)
        if i == 0: m.caja(V(.070, .050, -.010), X, Y, Z, (.010, .020, .024), C1, 'Laca', b=.4); m.tubo([V(.066, .068, -.028), V(.040, .094, -.010), V(.066, .068, .010)], [.0028]*3, C2, 'Goma', n=4); m.loft([ovalo(V(0, y, .066), X, Z, r, r, n=11) for y, r in ((.071, .034), (.074, .034), (.076, .020), (.092, .016))], C1, 'Tela')          # sombrero

SIN_LUZ = ('Ojo', 'Iris', 'Brillo', 'Tinta', 'FxRojo', 'FxNaranja', 'FxSol', 'FxAgua', 'FxRosa', 'FxLimon', 'FxHueso')
FANTASMAS = [n + l for l in 'DI' for n in ('Risa', 'Equis', 'Mareo', 'Corazon', 'Agua', 'PeFeliz', 'PeParp')] + ['PeCresta'] + [f'Punta{g}_{t}' for g in range(4) for t in TINTAS[1:]]
def hornear_luz(m):
    fx = [n for n in m.orden if n.startswith('Fx') or n in FANTASMAS]; pe = [n for n in m.orden if n.startswith('Pe') and n != 'Pecho' and n not in fx]; esl = [n for n in m.orden if n.startswith('Eslabon')]; sueltas = ['Candado', 'Lata', 'Tabla', 'Rueda0', 'Rueda1', 'Chicle', 'Chicle2', 'ChicleCara', 'Cartel', 'Tapa', 'Hueso', 'Hueso0', 'Hueso1', 'Aviso', 'Siete', 'Tacho'] + [f'Bicho{i}' for i in range(4)] + ['Lata_' + t for t in TINTAS]
    ex = set(fx) | set(pe) | set(esl) | set(sueltas); cu = [n for n in m.orden if n not in ex]; k = dict(sin_mats=SIN_LUZ, dist=.18, minimo=.48, gama=.9, tinte=(1.0, .93, .95)); luz_contacto(m, cu, cu, **k)
    for g, d, mi in ((pe, .06, .6), (['Tabla', 'Rueda0', 'Rueda1'], .06, .6), (['Candado'], .05, .6), (['Tacho'], .12, .55), (['Cartel'], .10, .6)): luz_contacto(m, g, g, sin_mats=SIN_LUZ, dist=d, minimo=mi)

def construir(con_clips=False, solo=None):
    m = Modelo('Hiena_punk', 61); materiales(m); m.pieza('Hiena', (0, 0, 0)); tronco(m); cabeza(m); brazos(m); piernas(m); utileria(m)
    try: import punk_fx
    except ImportError: punk_fx = None
    if punk_fx: punk_fx.piezas(m)
    try: import punk_cuerpo
    except ImportError: punk_cuerpo = None
    if punk_cuerpo: punk_cuerpo.montar(m)
    if con_clips: hornear_luz(m); import punk_clips; m.rival = punk_clips.animar(m, solo)
    return m

def poda(m):
    """Saca las piezas de efecto que ningún clip muestra: pesan y no se ven nunca."""
    vi = set()
    for _, T, pose, fps in m.clips:
        for i in range(int(round(T*fps)) + 1):
            for n, q in pose(i/fps).items():
                if n not in vi and n.startswith('Fx') and 's' in q and float(np.max(np.abs(q['s']))) > .02: vi.add(n)
    fu = [n for n in m.orden if n.startswith('Fx') and n not in vi and not any(m.piezas[h]['padre'] == n for h in m.orden)]
    for n in fu: m.orden.remove(n); del m.piezas[n]
    return len(fu)

if __name__ == '__main__':
    a = sys.argv[1:]; f = a[0] if a else SALIDA; cl = a[1] if len(a) > 1 else ''; os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True)
    if cl == '-': m = construir(); hornear_luz(m); print(m.escribir(f))
    else:
        from shinobi import aliviar
        m = construir(True, set(cl.split(',')) if cl else None); print('sin uso:', poda(m)); print(m.escribir(f), aliviar(f))
        if m.rival is not None and any(m.rival.clips): r = os.path.join(os.path.dirname(f), 'Recluta_del_punk.glb'); print(m.rival.escribir(r), aliviar(r))          # el recluta sale al lado, con los mismos clips
    print(len(m.orden), 'piezas', len([n for n in m.orden if not n.startswith('Fx')]), 'del cuerpo')
