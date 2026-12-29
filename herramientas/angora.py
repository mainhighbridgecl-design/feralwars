"""Angora, corazón de ángel: boceto en 3D, con el estilo del Maine Coon (prismas.py y placas.py). Aquí está el gato solo; la ropa de sus tres clases, en angora_ropa.py.

Nació blanco sobre la nieve y nadie lo veía. Una pluma le cayó en la nariz, estornudó, y así lo encontraron. Desde entonces quiere saber de quién era esa pluma:
el Clérigo cree que de un ángel, el Mago la estudia (escribe con ella) y el Arquero encontró al dueño, un halcón. Todos lo miran como a un ángel... y pasa una
pluma y se le olvida.

Es el mismo de hoy: blanco entero, el ojo izquierdo ámbar y el derecho azul, orejas rosadas, gola larga y una cola enorme. Los gatos blancos con un ojo azul suelen
no oír de ese lado: por eso la oreja derecha la lleva caída y siempre ofrece la izquierda.

    python3 herramientas/angora.py salida.glb [--pose=solo]

Mira hacia +Z; D es +X (su izquierda, la del ojo ámbar) e I es -X (su derecha, la del ojo azul y la del arma).
La cabeza es la del Maine Coon (cráneo, ojos, párpados, orejas y mejillas), más fina de hocico; el pelaje, el mismo de él en blanco: angora_pelaje.py.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from placas import superficie, linea, region, placa, ribete, bisel
from raton_ladron import bola, aro, tela
from raton_ladron_huesos import pie, mano as man
from gallo_espartano import polar, tabla, anillos, alrededor, gau
from lobo_feroz import MECHA
from maine_coon import espejado
import bipedo
from bipedo import Bipedo, posturas
from angora_pelo import W0, W1, W2, W3, W4, W5, W6, C0, C1, C2, Peine, spl
from maine_coon import guedeja
import angora_pelaje as PJ
from angora_pelaje import CLARO, PERLA, NIEVE, gola, nuca, jopo, cola

X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
NOMBRE = 'Angora'
S0, S1, S2, S3, S4, S5 = W0, W1, W2, W3, W4, W5                                                                       # pelaje: de nieve a sombra
PARP0, PARP1 = rgb('#cdcfe1'), rgb('#8488ad')                                                                         # la piel del párpado, que en los gatos blancos se asoma
P0, P1 = rgb('#fff3ee'), rgb('#f7dcd9')                                                                               # la piel que se asoma: hocico y párpados
K0, K1, K2 = (rgb(c) for c in ('#ffc4c0', '#f0959f', '#b75a70'))                                                      # rosado: nariz, orejas, almohadillas
U0, U1, U2 = (rgb(c) for c in ('#6a5b78', '#33263f', '#170f1f'))                                                      # ciruela: borde de los ojos
G0, G1, G2, G3 = (rgb(c) for c in ('#fff3ae', '#ffd25c', '#dd9b30', '#8c581b'))                                      # oro, el mismo de los demás gatos
BOCA, LENGUA, ENCIA = rgb('#5a1526'), rgb('#f07c8a'), rgb('#a8485a')
LUCES = ['Ojo', 'Iris', 'IrisMedio', 'IrisLuz', 'IrisZ', 'IrisMedioZ', 'IrisLuzZ', 'Brillo'] + [f'{n}{k}' for n in ('Ambar', 'Hielo') for k in range(7)]                          # lo que tiene luz propia: no se sombrea


def materiales(m):
    m.material('Pelo', (0.74, 0.74, 0.74), rug=0.85)
    m.material('Metal', (0.62, 0.62, 0.62), met=0.42, rug=0.28)
    m.material('Piel', (0.58, 0.58, 0.58), rug=0.45)
    m.material('Tela', (0.58, 0.58, 0.58), rug=0.8)
    m.material('Cuero', (0.56, 0.56, 0.56), rug=0.6)
    m.material('Iris', (0.10, 0.05, 0.01), emis=(0.95, 0.24, 0.010), fuerza=1.0, rug=0.4)
    m.material('IrisMedio', (0.10, 0.07, 0.01), emis=(1.0, 0.47, 0.025), fuerza=1.0, rug=0.4)
    m.material('IrisLuz', (0.10, 0.08, 0.02), emis=(1.0, 0.76, 0.14), fuerza=1.05, rug=0.4)
    m.material('IrisZ', (0.01, 0.04, 0.10), emis=(0.010, 0.13, 0.62), fuerza=1.0, rug=0.4)
    m.material('IrisMedioZ', (0.01, 0.06, 0.10), emis=(0.035, 0.34, 0.95), fuerza=1.0, rug=0.4)
    m.material('IrisLuzZ', (0.02, 0.08, 0.10), emis=(0.20, 0.72, 1.0), fuerza=1.05, rug=0.4)
    m.material('Brillo', (0.10, 0.10, 0.10), emis=(1.0, 1.0, 1.0), fuerza=1.2, rug=0.4)


def nieve(n, k=0.0):
    """El blanco según hacia dónde mira: arriba nieve, abajo lila. Así el volumen se lee aunque todo sea del mismo color."""
    return mz(S0, S2, min(1, max(0, .28 - .62*n[1] - .10*n[2] + k)))
def oro(u, k, c, n): return mz(G2, G1, min(1, max(0, .55 + .6*n[1])))


# ------------------------------------------------------------------------------ cabeza: la del Maine Coon, con el hocico más fino
HC, KC = V(0, 1.742, .085), 1.10                              # KC: la ropa de la cabeza se midió sobre un cráneo más chico; H_ la lleva a este
def h_(x, y, z): return HC + V(x, y, z)
def H_(x, y, z): return HC + V(x, y, z)*KC
PJ.CAB = h_
#           z     y     lado  arriba abajo
CRANEO = [(-.305, .015, .092, .090, .090), (-.275, .015, .184, .165, .160), (-.185, .018, .282, .245, .225), (-.060, .018, .332, .280, .252), (.060, .008, .334, .275, .254), (.155, -.008, .304, .248, .238), (.225, -.028, .254, .205, .200), (.280, -.046, .190, .150, .152), (.312, -.058, .128, .095, .100)]
GESTO = {}                                                    # lo de la cara que cambia con la pose: boca = o, lengua, abierta o seria; ojos = feliz, sereno o guino (cierra solo el azul); pupila = 1 (raya) a 2.4 (redonda); mira = (x, y) en grados; bizco

def color_cabeza(u, k, c, n):
    q = c - HC
    if GESTO.get('boca') == 'abierta' and n[1] < -.30 and q[2] > .02 and abs(q[0]) < .150: return BOCA
    d = uni(q - V(0, -.010, .020)); cu = max(0.0, max(float(np.dot(d, e)) for e in CUENCA) - .80)/.20                    # la cuenca de los ojos, en sombra
    return mz(C1, C0, .5) if q[1] < -.13 or (q[2] > .16 and q[1] < -.02 and cu < .3) else mz(mz(W1, W0, min(1, max(0, q[2]*2.2))), W4, min(1, cu*1.1))
CUENCA = [uni(V(sg*math.sin(math.radians(31))*math.cos(math.radians(13)), math.sin(math.radians(13)), math.cos(math.radians(31))*math.cos(math.radians(13)))) for sg in (1, -1)]
def en_cara(m, az, el, piezas=('Cabeza',)):
    a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); return m.pegar(list(piezas), [HC + V(0, -.010, .020) + d*1.2], [-d])[0]

def cabeza(m):
    abierta = GESTO.get('boca') == 'abierta'; m.pieza('Cuello', (0, 1.430, .000), 'Torso')
    m.loft([ovalo((0, y, z), X, Z, a, b, c, n=12, fase=.5) for y, z, a, b, c in ((1.340, -.008, .160, .135, .150), (1.420, .004, .146, .125, .142), (1.500, .025, .140, .124, .136), (1.590, .045, .150, .134, .150))], lambda u, k, c, n: C1 if n[2] > .2 else W4, jit=.04)
    m.pieza('Cabeza', (0, 1.530, .035), 'Cuello'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=20, p=2.25, fase=.5) for z, y, a, b, c in (CRANEO if not abierta else CRANEO[:4] + [(.060, .008, .334, .275, .200), (.155, -.008, .304, .248, .150), (.225, -.028, .254, .205, .124), (.280, -.046, .190, .150, .104), (.312, -.058, .128, .095, .088)])], color_cabeza)
    for sg in (1, -1):                                                                                                 # pómulos altos y bigoteras
        m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, n=10, p=2.2, fase=.5) for z, x, y, a, b in ((-.060, .226, -.070, .060, .070), (.020, .226, -.078, .104, .114), (.115, .204, -.086, .106, .112), (.190, .162, -.092, .084, .084), (.242, .124, -.096, .046, .046))], lambda u, k, c, n: W1 if n[1] > .25 else (BOCA if abierta and n[1] < -.30 and abs(c[0]) < .140 and c[2] > HC[2] + .06 else C1), jit=.04)
        m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, c, n=12, p=2.6, fase=.5) for z, x, y, a, b, c in ((.180, .056, -.094, .054, .048, .052), (.240, .068, -.100, .084, .066, .072), (.306, .071, -.104, .088, .070, .076), (.354, .066, -.106, .075, .059, .066), (.382, .057, -.106, .048, .038, .044))], lambda u, k, c, n: C1 if n[1] > .3 else C0, jit=.035)
    P = [(0, .150, .236), (0, .070, .274), (0, .000, .316), (0, -.044, .362), (0, -.060, .388)]; W_ = (.044, .053, .055, .051, .040); H_n = (.012, .028, .037, .039, .030); secs = []      # el puente de la nariz, recto
    for i, (q, w, h) in enumerate(zip(P, W_, H_n)): a, b = np.array(P[max(0, i - 1)]), np.array(P[min(4, i + 1)]); S, N = marco(uni(b - a), Z + Y*.6); secs.append(ovalo(h_(*q), S, N, w, h, .05, n=10, p=2.4, fase=.5))
    m.loft(secs, lambda u, k, c, n: mz(W2, C1, min(1, max(0, .35 + u*.9))) if abs(n[0]) < .75 else mz(W2, C2, min(1, u*1.1)), jit=.04)
    mandibula(m); nariz(m)

LABIO = [(.000, -.150, .388), (.027, -.166, .386), (.056, -.174, .371), (.085, -.174, .341), (.113, -.163, .298), (.138, -.142, .246), (.156, -.114, .190)]
def labio(sg, u, dy=0.0, dz=0.0): q = curva([(i/(len(LABIO) - 1), V(sg*x, y, z)) for i, (x, y, z) in enumerate(LABIO)], u); return h_(q[0], q[1] + dy + .036*max(0, u - .35)**1.4*2.0, q[2] + dz)
def mandibula(m):
    """La boca del Maine Coon, tranquila y pareja: los colmillos apenas se asoman."""
    m.en('Cabeza'); b_ = GESTO.get('boca'); abierta = b_ == 'abierta'; cie = .0 if abierta else .016; m.loft([ovalo(h_(0, y, z), X, Y, a, .024, n=10, fase=.5) for z, y, a in ((.060, -.130, .120), (.180, -.150, .120), (.290, -.156, .096), (.362, -.150, .054))[:4 if abierta else 2]], lambda u, k, c, n: BOCA if n[1] < 0 else ENCIA, 'Piel')
    for sg in (1, -1):
        if abierta: m.tubo([labio(sg, i/12, -.002, .004 - .010*(i/12)) for i in range(13)], [.0100 + .0040*math.sin(math.pi*min(1, i/10)) if i < 12 else .0055 for i in range(13)], U1, 'Piel', n=6, jit=.03)
        else:
            L = {'seria': [(.000, -.148), (.020, -.158), (.048, -.163), (.078, -.163), (.104, -.164), (.126, -.168)], 'feliz': [(.000, -.148), (.022, -.162), (.050, -.170), (.082, -.166), (.112, -.150), (.138, -.124), (.156, -.092)]}.get(b_, [(.000, -.148), (.021, -.161), (.048, -.169), (.080, -.167), (.108, -.156), (.131, -.138), (.148, -.114)])
            m.trazo(m.pegar(['Cabeza'], [h_(sg*x, y, .70) for x, y in linea(L, n=3)], [-Z]*(3*(len(L) - 1) + 1)), .0115, .0070, U1, 'Piel', lambda u: 1.0 - .72*max(0, u - .35)/.65)
        L_ = .064 if abierta else .030; p = labio(sg, .335, .012, .008) if abierta else h_(sg*.054, -.158, .388); (abierta or b_ == 'seria') and m.loft([np.array([p + V(math.cos(t)*w, -y, math.sin(t)*w*.8 + .010*(y/L_)) for t in (2*math.pi*(q + .5)/7 for q in range(7))]) for y, w in ((-.012, .0160), (.004, .0165), (L_*.45, .0125), (L_*.80, .0060), (L_, .0008))], [C1, C0, C0, C0, C0], 'Piel', jit=.02, jit_p=.01)
        if abierta:
            for x in (.011, .029): m.loft([biselada(h_(sg*x, -.160 - y, .368), X, Z, .0088*f, .0075*f, .4) for y, f in ((-.012, 1), (.014, 1), (.021, .7))], [C1, C0, C0], 'Piel', jit=.02)
    m.tubo([h_(0, -.082, .402), h_(0, -.118, .402), h_(0, -.150, .392)], [.0068, .0078, .0086], U1, 'Piel', n=5)          # el surco de la nariz a la boca
    if b_ == 'o': boca_o(m)
    if b_ == 'lengua': lengua_afuera(m)
    m.pieza('Mandibula', h_(0, -.120, .060), 'Cabeza')
    m.loft([ovalo(h_(0, y + cie, z + cie*.5), X, Y, a, b, c, n=12, p=2.4, fase=.5) for z, y, a, b, c in ((.020, -.190, .140, .030, .050), (.110, -.202, .148, .030, .056), (.200, -.211, .128, .034, .054), (.280, -.214, .098, .038, .050), (.336, -.212, .068, .037, .042), (.364, -.208, .036, .024, .026))], lambda u, k, c, n: BOCA if abierta and n[1] > .92 else mz(C1, C0, .4), jit=.04)
    if abierta:
        m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=12, p=2.3, fase=.5) for z, y, a, b, c in ((.040, -.140, .046, .020, .020), (.110, -.122, .072, .024, .022), (.190, -.116, .083, .024, .020), (.262, -.126, .077, .020, .016), (.312, -.138, .055, .015, .012), (.338, -.142, .026, .009, .007))], lambda u, k, c, n: mz(LENGUA, K2, .55) if abs(c[0]) < .018 and n[1] > .5 else mz(K2, LENGUA, min(1, .25 + u)), 'Piel', jit=.03)
        for sg in (1, -1):
            p = h_(sg*.053, -.172, .310); m.loft([np.array([p + V(math.cos(t)*w, y, math.sin(t)*w*.8) for t in (2*math.pi*(q + .5)/7 for q in range(7))]) for y, w in ((-.010, .0165), (.020, .0145), (.050, .0080), (.070, .0008))], [C1, C0, C0, C0], 'Piel', jit=.02)
            m.tubo([h_(sg*x, y, z) for x, y, z in ((.132, -.170, .110), (.118, -.176, .200), (.092, -.178, .276), (.060, -.178, .330), (.0, -.180, .350))], [.008, .010, .010, .010, .009], U1, 'Piel', n=5)
    az = random.Random(12)
    for j, (z, L, W) in enumerate(((.328, .095, .036), (.274, .130, .056), (.210, .145, .076), (.146, .135, .092))):  # la barbita
        for i, x in enumerate((-1, -.34, .34, 1) if j % 2 else (-.7, 0, .7)): m.mechon(h_(x*W*.86, -.240, z), (x*.34, -1, .10 - .10*j), L*(1 - .22*abs(x))*az.uniform(.92, 1.08), .030, .019, C1, C0, arriba=(x*.4, .1, 1), dobla=(-x*.1, 0, -.35), quilla=.5, perfil=((0, .95), (.35, 1), (.72, .58), (1, 0)))
def fauces(m, E):
    """Lo hondo de la boca abierta: un embudo de los labios y la quijada a la garganta. Une dos piezas, así que se arma con la pose puesta."""
    m.pieza('Fauces', (0, 0, 0)); H = lambda q: E.mundo('Cabeza', q); M_ = lambda q: E.mundo('Mandibula', q); ar = [(1, u) for u in (.96, .80, .60, .40, .20)] + [(1, 0)] + [(-1, u) for u in (.20, .40, .60, .80, .96)]; ab = ((.135, -.176, .080), (.127, -.180, .150), (.109, -.184, .230), (.077, -.186, .298), (.037, -.188, .338))
    R = np.array([H(labio(sg, u, .014, -.016)) for sg, u in ar] + [M_(h_(-x, y, z)) for x, y, z in ab] + [M_(h_(x, y, z)) for x, y, z in ab[::-1]]); T = E.mundo('Cabeza', h_(0, -.165, -.030)); m.loft([T + (R - T)*k + E.giro('Cabeza', V(0, 0, dz)) for k, dz in ((1, 0), (.90, -.010), (.66, -.012), (.36, 0))], [ENCIA, mz(ENCIA, BOCA, .75), BOCA, mz(BOCA, U2, .75)], 'Piel', tapas=(False, True), hueco=True, jit=.03, jit_p=0)
    for sg in (1, -1): a, b, c = H(labio(sg, .98, .0, .0)), M_(h_(sg*.139, -.180, .075)), H(h_(sg*.139, -.150, .050)); m.tubo([a, mz(mz(a, b, .5), c, .30), b], [.015, .009, .015], ENCIA, 'Piel', n=6, jit=.02)
def nariz(m):
    m.pieza('Nariz', h_(0, -.055, .380), 'Cabeza'); q = lambda z, k, dy=0.0: np.array([h_(x*k*.88, -.058 + (y*k*.88) + dy, z) for x, y in ((.030, .026), (.052, .018), (.056, .002), (.034, -.018), (.012, -.034), (-.012, -.034), (-.034, -.018), (-.056, .002), (-.052, .018), (-.030, .026))])
    m.loft([q(.362, 1.02), q(.394, 1.0), q(.417, .80, .001), q(.425, .48, .003)], lambda u, k, c, n: mz(K1, K0, .75) if n[1] > .45 else (mz(K1, K0, .25) if n[1] > -.1 else mz(K2, K1, .3)), 'Piel', jit=.03)
    for sg in (1, -1): m.tubo([h_(sg*.016, -.066, .420), h_(sg*.030, -.060, .411), h_(sg*.041, -.050, .398)], [.0050, .0072, .0040], mz(BOCA, U1, .5), 'Piel', n=5, aplana=.6)
    m.gema(h_(-.016, -.040, .420), uni(V(-.2, .7, .8)), .009, .0036, C0, 'Brillo', n=6)
def boca_o(m):
    """La boca chiquita y redonda de cuando algo lo deja sin palabras."""
    c = h_(0, -.190, .372); q = lambda z, k: ovalo(c + Z*z, X, uni(Y - Z*.35), .031*k, .026*k, .033*k, n=12, p=2.1, fase=.5)
    m.loft([q(-.03, 1.18), q(.018, 1.16), q(.024, .98)], mz(C1, K1, .35), 'Piel', jit=0); m.loft([q(.0235, .98), q(.004, .80)], BOCA, 'Piel', tapas=(False, True), jit=0); m.loft([q(.010, .56) - Y*.008, q(.020, .34) - Y*.010], LENGUA, 'Piel', jit=0)
def lengua_afuera(m):
    """La puntita de la lengua, que se le queda afuera cuando se concentra mucho."""
    P = [h_(0, -.158, .374), h_(0, -.174, .402), h_(0, -.196, .412), h_(0, -.218, .411), h_(0, -.233, .402)]; m.loft([ovalo(p, X, uni(Z + Y*.35), w, g, n=10, p=2.2, fase=.5) for p, w, g in zip(P, (.024, .030, .032, .026, .011), (.008, .010, .011, .010, .006))], lambda u, k, c, n: mz(LENGUA, K0, .35 + .4*max(0, n[2])), 'Piel', jit=.01); m.tubo([p + Z*.011 for p in P[1:4]], [.0024, .0028, .0015], mz(LENGUA, K2, .55), 'Piel', n=4)

EJE_OJO, EJES_MANO = {}, {}
def ojo(m, sg):
    """El ojo del Maine Coon, más metido en la cuenca. El izquierdo (D) es ámbar; el derecho (I), azul."""
    l = 'D' if sg > 0 else 'I'; z = '' if sg > 0 else 'Z'; p, _ = en_cara(m, sg*31, 9); n = uni(V(sg*.40, .10, 1)); R = .138; c = p + n*.006 - n*(R - .026); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R)
    def tapa(ang, r, col, mat, off=(0, 0), ex=1.0, ey=1.0, n_=18, anillos=(1, .66, .30), jit=.01, corte=None):
        def q(f):
            o = []
            for k in range(n_):
                a = 2*math.pi*(k + .5)/n_; x, y = math.cos(a)*ex*ang*f + off[0], math.sin(a)*ey*ang*f + off[1]
                if corte: x, y = corte(x, y)
                x, y = math.radians(x), math.radians(y); o.append(c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r)
            return np.array(o)
        m.loft([q(f) for f in anillos], col, mat, (False, True), jit, .0)
    def almendra(k): return lambda x, y: (x, max(-24*k*math.sqrt(max(0, 1 - (x/(37*k))**2))**.8 + x*sg*.20, min(y + x*sg*.12, 27*k*math.sqrt(max(0, 1 - (x/(37*k))**2))**.7 + x*sg*.24)))
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(40.5, R + .004, U2, 'Pelo', anillos=(1, .9), corte=almendra(1.17)); tapa(35, R + .009, V(1, 1, 1), 'Iris' + z, corte=almendra(1.0)); tapa(29, R + .0115, V(1, 1, 1), 'IrisMedio' + z, (0, -3.5), ey=.86, corte=almendra(.96)); tapa(20, R + .0135, V(1, 1, 1), 'IrisLuz' + z, (0, -7.0), ex=1.15, ey=.70, corte=almendra(.90))
    gp = GESTO.get('pupila', 1.0); mx, my = GESTO.get('mira', (0, 0)); mx = mx - sg*(3.0 + GESTO.get('bizco', 0)); w = 11.0*gp if gp < 2 else 10.6*gp*.86; h = 24.0 if gp < 2 else 21.5
    m.pieza('Pupila' + l, c, 'Cabeza'); raya = lambda x, y: (max(-w*(1 - (abs(y)/25)**1.8), min(w*(1 - (abs(y)/25)**1.8), x)) + mx, y - .5 + my); tapa(h, R + .0165, U2, 'Pelo', ex=.7 if gp < 1.6 else 1.0, anillos=(1, .74, .46, .20), corte=raya if gp < 1.9 else (lambda x, y: (x*.96 + mx, y + my)))
    b = 1.0 if gp < 1.9 else 1.35; tapa(6.6*b, R + .0215, C0, 'Brillo', (mx + 9.5*b, my + 10.5*b), n_=8, anillos=(1, .5)); tapa(3.0*b, R + .0215, C0, 'Brillo', (mx - 8.0*b, my - 9.0*b), n_=6, anillos=(1, .5))
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .018; filas = []
    for e, k0 in ((32, 1.016), (36, 1.018), (43, 1.000), (53, .986), (64, .958), (78, .915), (96, .85), (112, .74), (129, .52)):
        f = []
        for x, k1 in ((-62, .70), (-54, .90), (-44, 1), (-33, 1), (-22, 1), (-11, 1), (0, 1), (11, 1), (22, 1), (33, 1), (44, 1), (54, .90), (62, .70)): xx = math.radians(x); y = math.radians(e - (.0048*x*x if e < 45 else .002*x*x) + x*sg*(.035 if e < 45 else .02)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .008, lambda uu, v, cc, nor: U1 if uu < .16 else (W4 if uu < .28 else mz(PARP0, PARP1, min(1, (uu - .28)*1.5 + .55*max(0, abs(v - .5)*2 - .55)))), jit=.05)      # claro en el filo y en sombra hacia la cuenca: así se hunde en vez de saltar
    m.en('Cabeza'); q = []                                                                                             # la ojera clara de abajo: le abre la mirada
    for x in np.linspace(-33, 33, 9): y = -31*math.sqrt(max(0, 1 - (x/46)**2)) + x*sg*.20; a, b = math.radians(x), math.radians(y); d = n*math.cos(a)*math.cos(b) + s*math.sin(a)*math.cos(b) + u*math.sin(b); q.append((c + d*(R + .002), d))
    m.trazo(q, .018, .012, C0, 'Pelo', lambda w: .35 + .75*math.sin(math.pi*w))

def feliz(m, sg):
    """Los ojos cerrados: de contento (^ ^) o serenos."""
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; m.en('Cabeza')
    for k in ('Ojo', 'Pupila', 'Parpado'): m.piezas[k + l]['caras'] = []
    di = lambda a, b: uni(s*math.sin(a)*math.cos(b) + n*math.cos(a)*math.cos(b) + u*math.sin(b)); m.loft([np.array([c + di(math.radians(e*1.06*math.cos(t)), math.radians(e*.98*math.sin(t) + e*math.cos(t)*sg*.10))*(R + k) for t in (2*math.pi*(i + .5)/20 for i in range(20))]) for e, k in ((56, -.034), (47, -.010), (37, .003), (25, .009), (13, .011), (3, .0115))], lambda uu, k, cc, nn: mz(PARP1, PARP0, min(1, max(0, uu*1.5 + .25*nn[1]))), 'Pelo', (False, True), .03, .0)
    q = []; cu = GESTO.get('ojos') != 'feliz'
    for x, y in (((-34, 7), (-26, -3), (-15, -9), (0, -11), (15, -9), (26, -3), (34, 7)) if cu else ((-34, -13), (-26, -3), (-15, 6), (0, 10), (15, 6), (26, -3), (34, -13))): a, b = math.radians(x), math.radians(y + x*sg*.14); q.append(c + (s*math.sin(a) + (n*math.cos(b) + u*math.sin(b))*math.cos(a))*(R + .016))
    m.tubo(q, [.008, .013, .0160, .0170, .0160, .013, .008], U2, 'Pelo', n=6, jit=0)

def ceja(m, sg):
    """Las cejas de mechones del Maine Coon, en perla: sin ellas, blanco sobre blanco, no se le lee el gesto."""
    l = 'D' if sg > 0 else 'I'; p, nn = en_cara(m, sg*31, 45); m.pieza('Ceja' + l, p, 'Cabeza'); P = [en_cara(m, sg*a, e) for a, e in ((11, 34), (19, 41), (31, 45), (44, 45.5), (59, 41))]
    for (q0, n0), (q1, n1), w in zip(P[:-1], P[1:], (.024, .029, .027, .021)): d = uni(q1 - q0); m.mechon(q0 + n0*.024 - d*.015, d + n0*.12, np.linalg.norm(q1 - q0)*1.75, w, .021, W5, W6, arriba=n0, dobla=-n0*.04, quilla=.3, perfil=((0, .75), (.35, 1), (.75, .66), (1, 0)))

def pelusa(m):
    """El pelo corto de la cara: nace en la nariz y corre hacia atrás."""
    m.en('Cabeza'); az = random.Random(29); foco = h_(0, -.040, .520)
    def mata(q, L, w, g, a, b, abre=.18, sube=0.0):
        if q is None: return
        p, n = q; d = p - foco; d = uni(d - n*np.dot(d, n) + Y*sube); la = np.cross(n, d); m.mechon(p - n*.012 - d*.016, uni(d + n*abre + la*az.uniform(-.14, .14)), L*az.uniform(.88, 1.14), w, g, a, b, arriba=n, dobla=-n*.20, quilla=.4, perfil=MECHA, jit_p=.07)
    for sg in (1, -1):
        for j, e in enumerate((44, 31, 18, 5, -8, -21, -34, -46)):
            cs = ((W4, W1), (W3, W1), (W3, W0), (W2, W0), (W3, W0), (C2, C0), (C1, C0), (C1, C0))[j]; os_ = ((W5, W2), (W4, W2), (W4, W2), (W4, W2), (W4, W2), (W3, W1), (C2, C1), (C1, C0))[j]
            for i in range(5): a = 61 + 15*i + (7 if j % 2 else 0); mata(en_cara(m, sg*a, e), .125, .034, .018, *(os_ if (i + j) % 3 == 0 else cs))
        for a, e in ((44, 56), (60, 58), (76, 56), (52, 69), (72, 72)): mata(en_cara(m, sg*a, e), .120, .036, .020, W4, W1)
        for a, e in ((18, -1), (45, -12), (56, -9)): mata(en_cara(m, sg*a, e), .070, .024, .010, C1, C0, abre=.12)
        for a, e, L in ((13, 53, .090), (23, 56, .100), (33, 57, .100), (43, 55, .100), (54, 50, .100)): mata(en_cara(m, sg*a, e), L, .027, .016, W4 if a % 2 else W3, W1, abre=.26, sube=.10)      # nacen detrás del párpado y lo cosen a la frente
    for j, e in enumerate((63, 76, 88)):
        for i in range(5): mata(en_cara(m, (i - 2)*17 + (8 if j % 2 else 0), e), .115, .034, .020, W4 if i % 2 else W3, W2 if i % 2 else W1, sube=.06)

def oreja(m, sg):
    """La oreja del Maine Coon, sin pincel ni mordisco: alta, rosada por dentro, con la pelusa que se le sale. La derecha (la del ojo azul) no oye: la lleva caída hacia afuera."""
    l = 'D' if sg > 0 else 'I'; b = h_(sg*.190, .172, -.032); m.pieza('Oreja' + l, b, 'Cabeza'); U = uni(V(sg*.27, 1, -.04)); N = uni(V(sg*.30, .02, 1) - U*np.dot(V(sg*.30, .02, 1), U)); W = np.cross(U, N)*sg; L_ = .455
    fo = ((-.14, .098), (0, .136), (.14, .150), (.32, .138), (.52, .108), (.72, .068), (.88, .033), (1.0, .005)); an = lambda t: float(np.interp(t, [a for a, _ in fo], [q for _, q in fo])); K = 9
    def pt(t, x, k): w = an(t); return b + U*L_*t + W*(w*x) + N*((.040*(x*x) - .022)*min(1, w/.07) + k) - N*.050*t*t + W*.026*t
    ts = (-.14, -.03, .10, .24, .38, .50, .62, .73, .84, .94, 1.0); xs = np.linspace(-1, 1, K)
    atras = [np.array([pt(t, x, .0) for x in xs] + [pt(t, x, -(.072*(1 - x*x)*max(0, 1 - t)**.8 + .006*(1 - t))) for x in xs[::-1][1:-1]]) for t in ts]; m.loft(atras, lambda u, k, c, n: mz(W1, W3, .20 + .5*max(0, u - .35)) if np.dot(n, N) < .25 else W1, jit=.05)
    malla = [[(pt(t, x*.80, .008), N) for x in xs] for t in (-.02, .12, .26, .40, .54, .68, .82, .91)]; tela(m, malla, .004, lambda u, v, c, n: mz(K1, K0, min(1, .25 + .5*u + .35*abs(v - .5))), 'Piel', jit=.05)
    for x, d, L, w, t0 in ((-.80, .10, .200, .024, .02), (-.62, .22, .235, .026, .00), (-.40, .30, .215, .024, -.02), (.44, -.22, .180, .022, .00), (.66, -.14, .200, .024, .02), (.84, -.02, .180, .022, .06)): guedeja(m, pt(t0, x*.92, .006), U*.8 + W*d*.5 + N*.42, U*1.0 + W*d*1.5 - N*.02, N, L, w, .013, C1, C0, ese=.2)
    for x, d, L in ((-.9, -.7, .17), (.9, .7, .17), (0, 0, .16)): m.mechon(pt(-.08, x*.8, -.04), uni(U*.4 + W*d - N*.7), L, .046, .026, W4, W1, arriba=-N, dobla=-Y*.3, quilla=.4)
    return b

def bigotes(m):
    m.en('Cabeza')
    for sg in (1, -1):
        for x, y, z, a, b, L in ((.117, -.076, .336, .30, .16, .44), (.128, -.098, .323, .10, .02, .50), (.126, -.120, .313, -.12, -.16, .47), (.115, -.140, .309, -.34, -.34, .38)):
            p = h_(sg*x, y, z); q = [p + V(sg*L*t, L*(a*t - (a - b)*t*t*.5 - .10*t*t), -.22*L*t - .16*L*t*t) for t in np.linspace(0, 1, 8)]; m.tubo(q, [.0046*(1 - t)**.7 + .0006 for t in np.linspace(0, 1, 8)], C0, 'Pelo', n=4, jit=.0)
            r = m.pegar(['Cabeza'], [p + V(sg*.2, 0, .12)], [V(-sg*.2, 0, -.12)])[0]
            if r: m.gema(r[0], r[1], .0075, .003, W5, 'Pelo', n=5)
        for a, b, L in ((.35, .8, .22), (.62, .62, .20)): p, n = en_cara(m, sg*26, 41); q = [p + n*.01 + V(sg*L*a*t, L*b*t, L*.7*t - L*.75*t*t) for t in np.linspace(0, 1, 6)]; m.tubo(q, [.0038*(1 - t)**.7 + .0006 for t in np.linspace(0, 1, 6)], C0, 'Pelo', n=4, jit=0)


# ------------------------------------------------------------------------------ cuerpo: largo, fino, de bailarín
#          y      z     lado  adelante atrás
TRONCO = [(.900, -.005, .186, .160, .158), (.970, .000, .168, .150, .148), (1.060, .008, .186, .170, .158), (1.160, .014, .228, .194, .176), (1.255, .012, .248, .192, .182), (1.335, .006, .232, .166, .166), (1.405, .006, .168, .128, .138), (1.460, .008, .118, .104, .114)]
CADERA = [(.690, -.010, .080, .085, .090), (.735, -.010, .150, .126, .148), (.800, -.010, .194, .148, .182), (.870, -.008, .198, .150, .176), (.950, -.005, .176, .148, .152)]
P_T, P_C = tabla(TRONCO), tabla(CADERA)
en_tronco = superficie(lambda g, y: P_T(g, y), lambda g, y: P_T.eje(y)); en_cadera = superficie(lambda g, y: P_C(g, y), lambda g, y: P_C.eje(y))
HOMBRO, CODO, MUNECA = V(.262, 1.328, -.005), V(.400, 1.068, -.062), V(.514, .806, .050)
INGLE, RODILLA, TOBILLO, PLANTA = V(.112, .802, -.010), V(.146, .474, .052), V(.152, .165, -.035), V(.155, .042, .098)
R_BRAZO = lambda t: float(np.interp(t, (-.05, .12, .40, .70, .92, 1.05), (.078, .092, .084, .070, .062, .060)))
R_ANTE = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .90, 1.02), (.060, .070, .070, .060, .051, .049)))
R_MUSLO = lambda t: float(np.interp(t, (-.08, .10, .40, .72, .92, 1.05), (.098, .120, .114, .092, .078, .072)))
R_CANILLA = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .92, 1.04), (.070, .080, .077, .063, .056, .057)))

def cuerpo(m):
    m.pieza(NOMBRE, (0, 0, 0)); m.pieza('Cadera', (0, .815, -.010), NOMBRE); lila = lambda u, k, c, n: mz(S1, S3, .55 if k % 2 else .25); anillos(CADERA, m, lila, jit=.03)
    m.pieza('Torso', (0, .930, -.005), 'Cadera'); anillos([q for q in TRONCO if q[0] < 1.17], m, lila, jit=.03); m.pieza('Pecho', (0, 1.160, .010), 'Torso'); anillos([q for q in TRONCO if q[0] > 1.13], m, lila, jit=.03)

def brazo(m, sg):
    l = 'D' if sg > 0 else 'I'; H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W - C); lila = lambda u, k, c, n: mz(S1, S3, .35 if k % 2 else .15)
    m.pieza('Hombro' + l, (sg*.100, 1.346, .000), 'Torso'); m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=10, fase=.5) for x, y, z, a, b in ((.110, 1.324, .000, .070, .090), (.190, 1.332, .000, .088, .104), (.262, 1.326, -.005, .092, .100), (.312, 1.300, -.010, .064, .072))], lila, jit=.03)
    m.pieza('Brazo' + l, H, 'Hombro' + l); m.hueso(H - d*.02, C + d*.012, [(t, R_BRAZO(t)*.96, R_BRAZO(t)*1.04, R_BRAZO(t)) for t in (0, .12, .40, .70, .92, 1)], lila, n=11, jit=.03)
    m.pieza('Antebrazo' + l, C, 'Brazo' + l); m.hueso(C - e*.02, W + e*.010, [(t, R_ANTE(t), R_ANTE(t)*1.05, R_ANTE(t)) for t in (0, .10, .34, .66, .90, 1)], lila, n=11, jit=.03); mano(m, sg, W, e)

KM = .80                                                      # manos y patas finas: cuatro quintos de las del Maine Coon
AGARRE = lambda W, d, n: W + d*.098*KM + n*.074*KM
def mano(m, sg, W, d):
    """Guante de nieve: palma con almohadillas rosadas, tres dedos y pulgar, con las uñas apenas asomadas."""
    l = 'D' if sg > 0 else 'I'; n = uni(-X*sg - d*np.dot(-X*sg, d)); s = np.cross(n, d)*sg; EJES_MANO[l] = (d, n, s); az = random.Random(60 + sg); k_ = KM
    m.pieza('Mano' + l, W, 'Antebrazo' + l); b = lambda t, hs, hn, f=.45: biselada(W + d*t*k_, s, n, hs*k_, hn*k_, f); m.loft([b(-.026, .062, .058), b(.012, .078, .064), b(.062, .094, .067), b(.108, .098, .060), b(.132, .084, .044)], lambda u, k, c, nn: mz(S0, P1, .5) if np.dot(nn, n) > .3 else mz(S0, S2, .25), jit=.03)
    for x, t, r in ((0, .046, .042), (.050, .098, .026), (0, .107, .027), (-.050, .098, .026)): bola(m, W + (d*t + s*x + n*.054)*k_, (r*k_, r*.85*k_, .019*k_), K1, 'Piel', n=8, eje=n, jit=.03)
    for j, t in enumerate((-.030, .010, .056)):
        for i in range(5): m.mechon(W + (d*t + s*(.038*(i - 2)) - n*(.054 - .004*j))*k_, uni(d - n*.20 + s*az.uniform(-.12, .12)), .100*k_, .029*k_, .013*k_, mz(S2, S1, .5*(i % 2)), S0, arriba=-n, dobla=n*.18, quilla=.3, perfil=MECHA)
    A = W + d*.118*k_; m.pieza('Dedos' + l, A, 'Mano' + l); cu = math.radians(14)
    def tramo(p, a, L, r0, r1, tapas=(True, True)):
        dd = uni(d*math.cos(a) + n*math.sin(a)); nn = uni(np.cross(s, dd)); m.loft([ovalo(p + dd*L*t, s, nn, (r0*(1 - t) + r1*t if 0 < t < 1 else (r0 if t == 0 else r1)*.84), (r0*(1 - t) + r1*t)*(.95 if 0 < t < 1 else .80), n=9, p=2.2, fase=.5) for t in (0, .22, .78, 1)], lambda u, k, c, q: mz(S0, S2, .22) if np.dot(q, n) < .2 else mz(S0, K0, .4), 'Pelo', tapas, jit=.03); return p + dd*L
    fin = []
    for q, L, r in ((.066, .078, .0365), (0, .090, .0385), (-.066, .076, .0355)): tramo(A + (s*q - d*.018)*k_, cu*.4, .046*k_, r*1.14*k_, r*1.10*k_); fin.append((tramo(A + s*q*k_, cu, L*k_, r*k_, r*.94*k_), r*k_))
    B = A + uni(d*math.cos(cu) + n*math.sin(cu))*.080*k_; m.pieza('Puntas' + l, B, 'Dedos' + l)
    for p, r in fin: e = tramo(p - d*.005, cu*2.6, .058*k_, r*1.0, r*.84); dd = uni(d*math.cos(cu*2.6) + n*math.sin(cu*2.6)); m.mechon(e - dd*.012, dd, .034*k_, r*.38, r*.46, P1, S0, arriba=uni(np.cross(s, dd))*-1, dobla=n*.55, quilla=1.0, mat='Piel', perfil=((0, .8), (.25, 1), (.65, .62), (1, 0)), jit_p=.02)
    T = W + (s*.070 + d*.030 + n*.018)*k_; m.pieza('Pulgar' + l, T, 'Mano' + l); td = uni(s*.62 + d*.62 + n*.42); tn = uni(np.cross(td, np.cross(n, td))); ts = np.cross(td, tn); q = lambda t, r: ovalo(T + td*t*k_, ts, tn, r*k_, r*k_, n=9, p=2.2, fase=.5)
    m.loft([q(-.018, .034), q(.006, .042), q(.050, .040), q(.094, .035), q(.112, .024)], lambda u, k, c, nn: mz(S0, S2, .25) if k % 2 else S0, jit=.03); m.mechon(T + td*.098*k_, td, .036*k_, .015*k_, .017*k_, P1, S0, arriba=-tn, dobla=tn*.5, quilla=1.0, mat='Piel', perfil=((0, .8), (.25, 1), (.65, .62), (1, 0)), jit_p=.02)

def pierna(m, sg):
    l = 'D' if sg > 0 else 'I'; H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R); lila = lambda u, k, c, n: mz(S1, S3, .35 if k % 2 else .15)
    m.pieza('Muslo' + l, H, 'Cadera'); m.hueso(H - d*.03, R + d*.015, [(t, R_MUSLO(t)*.94, R_MUSLO(t), R_MUSLO(t)*1.06) for t in (0, .10, .40, .72, .92, 1)], lila, n=12, jit=.03)
    m.pieza('Canilla' + l, R, 'Muslo' + l); m.hueso(R - e*.02, K + e*.01, [(t, R_CANILLA(t)*.94, R_CANILLA(t), R_CANILLA(t)*1.08) for t in (0, .10, .34, .66, .92, 1)], lila, n=11, jit=.03); pata(m, sg, K)

KP = .82
def pata(m, sg, K):
    """Patas finas de nieve: cuatro dedos, pelo entre ellos y las almohadillas rosadas."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(85 + sg); x = K[0]; k_ = KP; z0 = -.030; m.pieza('Pie' + l, K, 'Canilla' + l); bo = lambda z, y, a, b, q_: ovalo(V(x + sg*.004, y, z0 + z*k_*1.04), X, Y, a*k_, b*k_, q_*k_, n=12, p=2.5, fase=.5)
    m.loft([ovalo(V(x, y, z), X, Z, a, b, n=11, p=2.2, fase=.5) for y, z, a, b in ((.205, -.033, .062, .068), (.155, -.032, .066, .076), (.100, -.026, .074, .088))], lambda u, k, c, n: S1, jit=.03)
    m.loft([bo(-.120, .068, .058, .044, .056), bo(-.090, .076, .088, .064, .064), bo(-.010, .086, .104, .082, .078), bo(.076, .080, .116, .070, .072), bo(.142, .070, .120, .056, .060)], lambda u, k, c, n: mz(S2, S1, .5) if n[1] < -.6 else mz(S1, S0, .6), jit=.03)
    G = V(PLANTA[0]*sg, .040, PLANTA[2]); m.pieza('Garra' + l, V(G[0], .044, .108), 'Pie' + l)
    for dx, L, r, ab in ((-.088, .092, .0410, -.24), (-.031, .122, .0450, -.08), (.031, .122, .0450, .08), (.088, .092, .0410, .24)):
        dr = uni(V(ab, 0, 1)); la = uni(np.cross(Y, dr)); b = V(G[0] + dx*k_, .042, .092); r *= k_; L *= k_; q = lambda t, y, w, k: ovalo(b + dr*t*L + Y*y*k_, la, Y, r*w, r*k, r*k*.95, n=9, p=2.3, fase=.5)
        m.loft([q(-.10, .006, .92, .95), q(.20, .012, 1.0, 1.12), q(.55, .008, 1.04, 1.04), q(.82, .000, .96, .92), q(1.0, -.008, .66, .62)], lambda u, k, cc, n: K1 if n[1] < -.6 else mz(S1, S0, .5 + .5*max(0, n[1])), jit=.03)
        m.mechon(b + dr*L*.93, uni(dr - Y*.20), .036*k_, r*.28, r*.38, P1, S0, arriba=Y, dobla=-Y*.35, quilla=1.0, mat='Piel', perfil=((0, .8), (.25, 1), (.65, .62), (1, 0)), jit_p=.02)
    m.en('Pie' + l); bola(m, V(x + sg*.003, .014, z0 + .080), (.062, .013, .046), K1, 'Piel', n=10, jit=.03); [bola(m, V(x + sg*.003 + a, .016, z0 + .048), (.029, .011, .026), mz(K1, K0, .35), 'Piel', n=8, jit=.03) for a in (-.038, .038)]


# ------------------------------------------------------------------------------ en su pose: lo rígido lo acomoda el esqueleto
BASE = dict(cadera=(0, -.016, 0), giro=(0, 0, 0), torso=(0, 0, 0), cabeza=(0, 0, 0), parpadoD=.20, parpadoI=.20, cenoD=-13, cenoI=-13, cejaD=.0, cejaI=.0, respira=.4, orejaI=(4, 25, -18), orejaD=(0, 2, 4), pieD=pie(.012, 0, .030, 0, 14), pieI=pie(-.012, 0, -.020, 0, -16), manoD=man((.420, .800, .110), (.35, .3, .9), (.12, -.98, .15), .30), manoI=man((-.420, .800, .110), (-.35, .3, .9), (-.12, -.98, .15), .30))
con, mas, claves = posturas(BASE, {})

class Pose:
    """El cuerpo ya resuelto: dónde quedó cada pieza. mundo(pieza, punto del reposo) y giro(pieza, dirección) sirven para lo que se hace en el lugar."""
    def __init__(s, m, p):
        e = Bipedo(m, NOMBRE, EJES_MANO, EJE_OJO, centro=(0, .80, 0), planta=(0, *(PLANTA - TOBILLO)[1:]), parpado=60, rodillas=.16, lado='I'); s.e, s.p, s.P = e, p, e.P; s.o, s.W, s.pos = e.resolver(p)
        for n in m.orden:
            if n not in s.W: pa = m.piezas[n]['padre']; s.W[n] = s.W[pa]; s.pos[n] = s.pos[pa] + s.W[pa] @ (s.P[n] - s.P[pa])
            R, x, k, P = s.W[n], s.pos[n], np.ones(3)*np.asarray(s.o.get(n, {}).get('s', 1.0), float), s.P[n]
            for f in m.piezas[n]['caras']: f[0] = x + ((f[0] - P)*k) @ R.T; f[1] = uni(R @ (f[1]/k))
        for n in m.orden: m.piezas[n]['pivote'] = np.zeros(3); m.piezas[n]['padre'] = None
    def mundo(s, n, x): return s.pos[n] + s.W[n] @ (np.asarray(x, float) - s.P[n])
    def giro(s, n, d): return s.W[n] @ np.asarray(d, float)
    def en(s, n, sup):
        """Una superficie del reposo, llevada a donde quedó la pieza n."""
        def f(u, v): p, q = sup(u, v); return s.mundo(n, p), s.giro(n, q)
        return f

def capsulas(E, sin=()):
    """El cuerpo hecho de cápsulas, donde quedó con la pose: encima de esto se peina el pelo largo."""
    M = lambda n, *x: E.mundo(n, V(*x)); C = []
    for x in (-.060, .060): C.append((M('Cabeza', *h_(x, .012, -.082)), M('Cabeza', *h_(x, .000, .078)), .278, .262))
    C.append((M('Cuello', 0, 1.36, .000), M('Cuello', 0, 1.56, .035), .142, .135))
    for sg, l in ((1, 'D'), (-1, 'I')):
        H, D, W, I_, R, K = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA, INGLE, RODILLA, TOBILLO)); e = lambda n, a, b, ra, rb: C.append((E.mundo(n, a), E.mundo(n, b), ra, rb))
        e('Pecho', V(sg*.072, 1.170, .008), V(sg*.080, 1.300, .004), .176, .160); e('Torso', V(sg*.040, .950, .000), V(sg*.066, 1.130, .008), .146, .170); e('Cadera', V(sg*.060, .790, -.010), V(sg*.052, .900, -.008), .162, .152)
        if 'brazos' not in sin: e('Hombro' + l, V(sg*.170, 1.330, .0), H, .092, .098); e('Brazo' + l, H, D, .092, .066); e('Antebrazo' + l, D, W, .070, .056)
        if 'piernas' not in sin: e('Muslo' + l, I_, R, .122, .082); e('Canilla' + l, R, K, .080, .062)
    return C


def cerca(g, c=0.0): return abs(((g - c + 180) % 360) - 180)
def tronco(E):
    """Todo el tronco de corrido, en su pose: f(grados, y). El pelo de la cintura sigue por la cadera sin cortarse, y la ropa se corta sobre esto."""
    fT, fP, fC = E.en('Torso', en_tronco), E.en('Pecho', en_tronco), E.en('Cadera', en_cadera)
    def f(u, v):
        if v > 1.13: return fP(u, v)
        if v > .95: return fT(u, v)
        if v < .88: return fC(u, v)
        (a, na), (b, nb) = fC(u, v), fT(u, v); k = (v - .88)/.07; return a*(1 - k) + b*k, uni(na*(1 - k) + nb*k)
    return f
def pelaje(m):
    """El cuerpo sin nada puesto, en reposo: cada parte en su pieza, para que la ropa la saque entera."""
    f = lambda g, y: en_tronco(g, y); PJ.torso(m, f); PJ.caderas(m, en_cadera); PJ.alitas(m, f)
    for sg in (1, -1):
        H, D, W, I_, R, K = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA, INGLE, RODILLA, TOBILLO)); PJ.brazo(m, sg, H, D, W, R_BRAZO, R_ANTE); PJ.pierna(m, sg, I_, R, K, R_MUSLO, R_CANILLA); PJ.pata(m, sg, K[0], K, PLANTA)


# ------------------------------------------------------------------------------ posturas
def ase(sg, Q, a, d, cierra=1.0, polo=(.9, -.55, -.35), w='R'):
    """La mano sg toma en el punto Q algo que va hacia a (hacia el pulgar), con los dedos yendo hacia d. Devuelve la postura de la mano, con la muñeca donde corresponde."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); n = uni(np.cross(d, a))*sg; return man(tuple(np.asarray(Q, float) - d*.098*KM - n*.074*KM), tuple(a), tuple(d), cierra, w, polo=polo)
COLA = [(0, .845, -.165), (.040, .745, -.330), (.170, .720, -.500), (.400, .830, -.600), (.600, 1.060, -.600), (.690, 1.340, -.560), (.740, 1.600, -.560), (.860, 1.800, -.590)]
POSES = {}                                                    # se llenan en angora_poses.py


# ------------------------------------------------------------------------------ armar
def armar(m, partes=None):
    for d in (EJES_MANO, EJE_OJO): d.clear()
    cuerpo(m); cabeza(m); [oreja(m, s) for s in (1, -1)]; [f(m, s) for f in (ojo, ceja) for s in (1, -1)]; pelusa(m); bigotes(m); [feliz(m, s) for s in (1, -1) if GESTO.get('ojos') in ('feliz', 'sereno') or (s < 0 and GESTO.get('ojos') == 'guino')]
    for s in (1, -1): brazo(m, s); pierna(m, s)
    pelaje(m)

def construir(pose='solo', luz=90, sin=()):
    import angora_poses                                       # llena POSES
    d = POSES[pose](); GESTO.clear(); GESTO.update(d.get('gesto', {})); m = Modelo(NOMBRE, 5); materiales(m); armar(m); E = Pose(m, d['p']); m.pose = E; vi = np.asarray(d['viento'], float); E.vi = vi; tapa, C, medida = (), capsulas(E), {}
    if d.get('traje'):
        import angora_ropa as R; tapa, C, medida = R.vestir(m, E, d, sin, C)
    for n in m.orden:                                                                                                  # lo que tapa la ropa
        if n.startswith('Pelo.') and (n.split('.')[1] in tapa or 'pelo' in sin): m.piezas[n]['caras'] = []
    if GESTO.get('boca') == 'abierta': fauces(m, E)
    if 'pelo' not in sin:
        'gola' in tapa or gola(m, E, C, vi, medida.get('gola', d.get('gola', 1.0)), tapa, medida.get('frente', 1.0)); 'nuca' in tapa or nuca(m, E, C, vi, medida.get('nuca', 1.0), medida.get('nuca_filas', 5)); 'copete' in tapa or jopo(m, E, vi, medida.get('copete', 1.0)); cola(m, d['cola'], vi, cae=d.get('cae', 1.0))
    if d.get('extra'):
        import angora_ropa as R; R.materiales(m); LUCES[:] = list(dict.fromkeys(LUCES + R.LUCES)); [f(m, E) for f in d['extra']]
    if luz: m.hornear_luz(sin_mats=LUCES, dirs=luz, minimo=.44, tinte=(.90, .92, 1.0))
    return m

if __name__ == '__main__':
    import angora as G
    sal = next(a for a in sys.argv[1:] if not a.startswith('--')); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G.construir(op.get('pose', 'solo'), int(op.get('luz', 90)), tuple(op.get('sin', '').split(','))); print(m.escribir(sal))
