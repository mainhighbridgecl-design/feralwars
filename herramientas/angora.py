"""Angora, corazón de ángel: boceto en 3D, con el estilo del Maine Coon (prismas.py y placas.py). Aquí está el gato solo; la ropa de sus tres clases, en angora_ropa.py.

Nació blanco sobre la nieve y nadie lo veía. Una pluma le cayó en la nariz, estornudó, y así lo encontraron. Desde entonces quiere saber de quién era esa pluma:
el Clérigo cree que de un ángel, el Mago la estudia (escribe con ella) y el Arquero encontró al dueño, un halcón. Todos lo miran como a un ángel... y pasa una
pluma y se le olvida.

Es el mismo de hoy: blanco entero, el ojo izquierdo ámbar y el derecho azul, orejas rosadas, gola larga y una cola enorme. Los gatos blancos con un ojo azul suelen
no oír de ese lado: por eso la oreja derecha la lleva caída y siempre ofrece la izquierda.

    python3 herramientas/angora.py salida.glb [--pose=solo]

Mira hacia +Z; D es +X (su izquierda, la del ojo ámbar) e I es -X (su derecha, la del ojo azul y la del arma).
El pelo largo se peina con la postura ya puesta: cuelga de verdad hacia abajo.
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
import angora_pelo as PL
from angora_pelo import N0, N1, N2, N3, N4, N5, M0, M1, TONOS, PLATA, SEDA, LLAMA, CORTA, PLUMA, Peine, cinta, mecha, filas, lacio, spl

X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
NOMBRE = 'Angora'
S0, S1, S2, S3, S4, S5 = N0, N1, N2, N3, N4, N5                                                                       # pelaje: de nieve a sombra lila
P0, P1 = rgb('#fff3ee'), rgb('#f7dcd9')                                                                               # la piel que se asoma: hocico y párpados
K0, K1, K2 = (rgb(c) for c in ('#ffc4c0', '#f0959f', '#b75a70'))                                                      # rosado: nariz, orejas, almohadillas
U0, U1, U2 = (rgb(c) for c in ('#6a5b78', '#33263f', '#170f1f'))                                                      # ciruela: borde de los ojos
G0, G1, G2, G3 = (rgb(c) for c in ('#fff3ae', '#ffd25c', '#dd9b30', '#8c581b'))                                      # oro, el mismo de los demás gatos
BOCA, LENGUA = rgb('#5a1526'), rgb('#f07c8a')
LUCES = ['Ojo', 'Iris', 'IrisMedio', 'IrisLuz', 'IrisZ', 'IrisMedioZ', 'IrisLuzZ', 'Brillo']                          # lo que tiene luz propia: no se sombrea


def materiales(m):
    m.material('Pelo', (0.68, 0.68, 0.68), rug=0.85)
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


# ------------------------------------------------------------------------------ cabeza: una cuña fina, pómulos altos y hocico chico
HC, KC = V(0, 1.742, .085), 1.10                              # KC: la cabeza se modela cómoda y se agranda al final
def h_(x, y, z): return HC + V(x, y, z)
def H_(x, y, z): return HC + V(x, y, z)*KC                    # el mismo lugar, ya agrandado: para lo que se hace con la pose puesta
#           z     y     lado  arriba abajo
CRANEO = [(-.285, .020, .085, .085, .080), (-.255, .024, .170, .158, .140), (-.170, .030, .258, .234, .200), (-.055, .030, .302, .268, .226), (.050, .018, .306, .262, .226), (.140, .000, .280, .238, .212), (.210, -.024, .230, .194, .182), (.264, -.046, .172, .140, .142), (.298, -.062, .112, .086, .094)]
GESTO = {}                                                    # lo de la cara que cambia con la pose: boca = o; pupila = 1 (raya) a 2.4 (redonda); mira = (x, y) en grados; bizco

def color_cabeza(u, k, c, n):
    q = c - HC; r = min(1, max(0, (q[2] - .10)/.18))*min(1, max(0, 1 - abs(q[0])/.20))                                # entre los ojos y el hocico se asoma la piel rosada
    return mz(nieve(n, .04), P0, .55*r)
def en_cara(m, az, el, piezas=('Cabeza',)):
    a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); return m.pegar(list(piezas), [HC + V(0, -.004, .015) + d*1.2], [-d])[0]

SONRISA = [(.000, -.146), (.017, -.159), (.040, -.167), (.066, -.165), (.090, -.153), (.110, -.134), (.124, -.110)]
def cabeza(m):
    m.pieza('Cuello', (0, 1.430, .000), 'Torso')
    m.loft([ovalo((0, y, z), X, Z, a, b, c, n=12, fase=.5) for y, z, a, b, c in ((1.340, -.008, .150, .125, .140), (1.420, .004, .132, .115, .130), (1.500, .025, .126, .118, .125), (1.590, .045, .140, .130, .140))], lambda u, k, c, n: mz(S2, S3, .5), jit=.03)
    m.pieza('Cabeza', (0, 1.530, .035), 'Cuello'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=20, p=2.2, fase=.5) for z, y, a, b, c in CRANEO], color_cabeza, jit=.02)
    for sg in (1, -1):
        m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, n=10, p=2.2, fase=.5) for z, x, y, a, b in ((-.050, .212, -.040, .050, .060), (.030, .212, -.050, .088, .096), (.110, .188, -.066, .090, .094), (.180, .146, -.080, .070, .070), (.228, .108, -.090, .038, .038))], lambda u, k, c, n: nieve(n, .02), jit=.02)      # pómulos
        m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, c, n=12, p=2.5, fase=.5) for z, x, y, a, b, c in ((.165, .050, -.092, .050, .044, .050), (.222, .061, -.098, .078, .060, .066), (.282, .064, -.102, .082, .063, .070), (.328, .060, -.104, .070, .054, .061), (.354, .051, -.104, .044, .035, .041))], lambda u, k, c, n: mz(S0, P0, .5) if n[1] > -.3 else mz(S1, P1, .5), jit=.02)
    P = [(0, .140, .222), (0, .062, .254), (0, -.010, .292), (0, -.052, .336), (0, -.068, .358)]; W_ = (.038, .046, .050, .046, .036); H_n = (.010, .024, .033, .035, .027); secs = []      # el puente de la nariz, recto
    for i, (q, w, h) in enumerate(zip(P, W_, H_n)): a, b = np.array(P[max(0, i - 1)]), np.array(P[min(4, i + 1)]); S, N = marco(uni(b - a), Z + Y*.6); secs.append(ovalo(h_(*q), S, N, w, h, .05, n=10, p=2.4, fase=.5))
    m.loft(secs, lambda u, k, c, n: mz(S0, P0, min(1, .3 + u)), jit=.02)
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=12, p=2.3, fase=.5) for z, y, a, b, c in ((.060, -.150, .100, .040, .050), (.140, -.168, .092, .040, .052), (.210, -.182, .076, .038, .048), (.268, -.188, .058, .036, .040), (.312, -.188, .040, .030, .031), (.334, -.186, .020, .017, .018))], lambda u, k, c, n: mz(S0, S2, .3 - .3*n[1]), jit=.02)      # el mentón, chico: lo ancho de la cara son los pómulos
    # nariz
    m.pieza('Nariz', h_(0, -.060, .352), 'Cabeza'); q = lambda z, k, dy=0.0: np.array([h_(x*k*.80, -.064 + y*k*.80 + dy, z) for x, y in ((.030, .026), (.052, .018), (.056, .002), (.034, -.018), (.012, -.034), (-.012, -.034), (-.034, -.018), (-.056, .002), (-.052, .018), (-.030, .026))])
    m.loft([q(.334, 1.02), q(.362, 1.0), q(.382, .80, .001), q(.388, .48, .003)], lambda u, k, c, n: mz(K1, K0, .8) if n[1] > .45 else mz(K1, K0, .30) if n[1] > -.1 else mz(K2, K1, .4), 'Piel', jit=.02)
    for sg in (1, -1): m.tubo([h_(sg*.014, -.070, .385), h_(sg*.027, -.066, .377), h_(sg*.037, -.057, .365)], [.0042, .0062, .0034], mz(BOCA, U1, .5), 'Piel', n=5, aplana=.6)
    m.gema(h_(-.013, -.049, .384), uni(V(-.2, .7, .8)), .008, .003, S0, 'Brillo', n=6)
    # boca: una sonrisa tranquila, pareja de los dos lados
    m.en('Cabeza'); m.tubo([h_(0, -.088, .372), h_(0, -.118, .370), h_(0, -.146, .360)], [.0055, .0062, .0070], U1, 'Piel', n=5)
    if GESTO.get('boca') == 'o': boca_o(m)
    if GESTO.get('boca') == 'abierta': boca_abierta(m)
    for sg in (1, -1):
        L = SONRISA if GESTO.get('boca') != 'seria' else SONRISA[:3] + [(.064, -.168), (.086, -.168), (.104, -.164)]; Q = m.pegar(['Cabeza'], [h_(sg*x, y, .70) for x, y in linea(L, n=3)], [-Z]*(3*(len(L) - 1) + 1)); m.trazo(Q, .0098, .0062, U1, 'Piel', lambda u: 1.0 - .75*max(0, u - .35)/.65)
def boca_o(m):
    """La boca chiquita y redonda de cuando algo lo deja sin palabras (o está por estornudar)."""
    c = h_(0, -.186, .336); q = lambda z, k: ovalo(c + Z*z, X, uni(Y - Z*.35), .036*k, .030*k, .038*k, n=12, p=2.1, fase=.5)
    m.loft([q(-.02, 1.15), q(.020, 1.12), q(.024, .92)], U1, 'Piel', jit=0); m.loft([q(.022, .92), q(.016, .60)], BOCA, 'Piel', tapas=(False, True), jit=0); m.loft([q(.020, .62) - Y*.010, q(.027, .40) - Y*.012], LENGUA, 'Piel', jit=0)
def boca_abierta(m):
    """Risa: la boca abierta en media luna, con los colmillos chicos y la lengua."""
    c = h_(0, -.176, .318); D = [(-.082, .016), (-.040, .004), (0, .010), (.040, .004), (.082, .016), (.064, -.030), (.034, -.058), (0, -.066), (-.034, -.058), (-.064, -.030)]; q = lambda z, k, dy=0.0: np.array([c + V(x*k, (y + .02)*k - .02 + dy, z - .55*x*x*9*.12) for x, y in D[::-1]])
    m.loft([q(-.05, 1.10), q(.034, 1.10), q(.038, .94)], U1, 'Piel', jit=0); m.loft([q(.037, .94), q(.010, .78)], BOCA, 'Piel', tapas=(False, True), jit=0); bola(m, c + V(0, -.044, .022), (.036, .018, .022), LENGUA, 'Piel', n=10, jit=.01)
    for sg in (1, -1): m.mechon(c + V(sg*.046, .006, .034), -Y + Z*.05, .034, .0085, .008, P0, S0, arriba=Z, quilla=1.0, mat='Piel')

EJE_OJO, EJES_MANO = {}, {}
def ojo(m, sg):
    """Ojo almendrado, más rasgado que el del Maine Coon. El izquierdo (D) es ámbar; el derecho (I), azul."""
    l = 'D' if sg > 0 else 'I'; z = '' if sg > 0 else 'Z'; p, _ = en_cara(m, sg*30, 6); n = uni(V(sg*.44, .08, 1)); R = .146; c = p + n*.010 - n*(R - .028); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R)
    def tapa(ang, r, col, mat, off=(0, 0), ex=1.0, ey=1.0, n_=20, vueltas=(1, .66, .30), corte=None):
        def q(f):
            o = []
            for k in range(n_):
                a = 2*math.pi*(k + .5)/n_; x, y = math.cos(a)*ex*ang*f + off[0], math.sin(a)*ey*ang*f + off[1]
                if corte: x, y = corte(x, y)
                x, y = math.radians(x), math.radians(y); o.append(c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r)
            return np.array(o)
        m.loft([q(f) for f in vueltas], col, mat, (False, True), .01, .0)
    def almendra(k): return lambda x, y: (x, max(-21.5*k*math.sqrt(max(0, 1 - (x/(39*k))**2))**.8 + x*sg*.22, min(y + x*sg*.12, 27.5*k*math.sqrt(max(0, 1 - (x/(39*k))**2))**.72 + x*sg*.22)))
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(43, R + .004, U2, 'Pelo', vueltas=(1, .9), corte=almendra(1.17)); tapa(37.5, R + .009, V(1, 1, 1), 'Iris' + z, corte=almendra(1.0)); tapa(31, R + .0115, V(1, 1, 1), 'IrisMedio' + z, (0, -3.5), ey=.84, corte=almendra(.95)); tapa(21, R + .0135, V(1, 1, 1), 'IrisLuz' + z, (0, -7.0), ex=1.18, ey=.66, corte=almendra(.88))
    gp = GESTO.get('pupila', 1.25); mx, my = GESTO.get('mira', (0, 0)); mx = mx - sg*(3.0 + GESTO.get('bizco', 0)); w = 9.5*gp if gp < 2 else 9.5*gp*.92; h = 23.0 if gp < 2 else 22.0
    m.pieza('Pupila' + l, c, 'Cabeza'); raya = lambda x, y: (max(-w*(1 - (abs(y)/25)**1.8), min(w*(1 - (abs(y)/25)**1.8), x)) + mx, y + my); tapa(h, R + .0165, U2, 'Pelo', ex=.7 if gp < 1.6 else 1.0, vueltas=(1, .6), corte=raya if gp < 1.9 else (lambda x, y: (x*.96 + mx, y + my)))
    b = 1.0 if gp < 1.9 else 1.45; tapa(6.6*b, R + .0215, S0, 'Brillo', (mx + 8.5*b, my + 9.5*b), n_=8, vueltas=(1, .5)); tapa(3.1*b, R + .0215, S0, 'Brillo', (mx - 7.5*b, my - 8.5*b), n_=6, vueltas=(1, .5))
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .017; filas_ = []                                                  # la visera del párpado: un arco sereno, apenas más alto hacia afuera
    for e, k0 in ((31.0, 1.016), (34.5, 1.018), (41, 1.002), (52, .994), (65, .978), (80, .948), (97, .900), (112, .795), (128, .54)):
        f = []
        for x, k1 in [(x*sg, k_) for x, k_ in ((-58, .66), (-50, .80), (-42, .93), (-33, .985), (-22, 1), (-11, 1), (0, 1), (11, 1), (23, 1), (34, 1), (45, 1), (55, .92), (63, .74))][::sg]: xx = math.radians(x); y = math.radians(e - (.0076*x*x if e < 44 else .0035*x*x) + x*sg*(.055 if e < 44 else .03)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas_.append(f)
    tela(m, filas_, .008, lambda uu, v, cc, nor: U1 if uu < .15 else (mz(P1, S2, .4) if uu < .27 else nieve(nor, .06)), jit=.02)
    m.en('Cabeza'); q = []                                                                                             # el borde de abajo, y la punta de afuera un poco más larga
    for x in np.linspace(-34, 34, 9): y = -28.5*math.sqrt(max(0, 1 - (x/47)**2)) + x*sg*.22; a, b = math.radians(x), math.radians(y); d = n*math.cos(a)*math.cos(b) + s*math.sin(a)*math.cos(b) + u*math.sin(b); q.append((c + d*(R + .002), d))
    m.trazo(q, .016, .011, mz(S0, P0, .4), 'Pelo', lambda w: .35 + .75*math.sin(math.pi*w))
    q = []
    for x, y in ((36, 8.5), (43, 12.5), (50, 17.5), (57, 24.0)): a, b = math.radians(x*sg), math.radians(y); d = n*math.cos(a)*math.cos(b) + s*math.sin(a)*math.cos(b) + u*math.sin(b); q.append((c + d*(R + .006), d))
    m.trazo(q, .011, .009, U1, 'Pelo', lambda w: 1.0 - .85*w)

def feliz(m, sg):
    """Los ojos cerrados de contento: ^ ^"""
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; m.en('Cabeza')
    for k in ('Ojo', 'Pupila', 'Parpado'): m.piezas[k + l]['caras'] = []
    tapa = [[(c + (s*math.sin(a)*math.cos(b) + n*math.cos(a)*math.cos(b) + u*math.sin(b))*(R + .012), uni(s*math.sin(a)*math.cos(b) + n*math.cos(a)*math.cos(b) + u*math.sin(b))) for a in (math.radians(x) for x in np.linspace(-41, 41, 11))] for b in (math.radians(y) for y in np.linspace(34, -34, 8))]; tela(m, tapa, .004, lambda uu, v, cc, nn: nieve(nn, .06), jit=.02)
    q = []; cu = GESTO.get('ojos') == 'sereno'
    for x, y in (((-35, 6), (-27, -4), (-15, -10), (0, -12), (15, -10), (27, -4), (35, 6)) if cu else ((-35, -12), (-27, -2), (-15, 6), (0, 9), (15, 6), (27, -2), (35, -12))): a, b = math.radians(x), math.radians(y + x*sg*.16); q.append(c + (s*math.sin(a) + (n*math.cos(b) + u*math.sin(b))*math.cos(a))*(R + .020))
    m.tubo(q, [.007, .012, .0150, .0158, .0150, .012, .007], U2, 'Pelo', n=6, jit=0)

def ceja(m, sg):
    """Cejas largas y finas, de plata, en un arco alto: serenas. Sin ellas, blanco sobre blanco, no se le lee el gesto."""
    l = 'D' if sg > 0 else 'I'; m.pieza('Ceja' + l, en_cara(m, sg*30, 47)[0], 'Cabeza'); Q = [en_cara(m, sg*a, e) for a, e in ((10, 47), (16, 50.5), (24, 52.5), (34, 52), (44, 48.5), (53, 43), (60, 36.5))]; Q = [q for q in Q if q is not None]
    P = spl([p + n*.010 for p, n in Q], 12); N = spl([n for _, n in Q], 12); cinta(m, P, [uni(n) for n in N], .0175, .010, (S4, S3, S3), ((0, .34), (.18, .86), (.40, 1), (.64, .80), (.84, .46), (1, 0)))
    P2 = spl([p + n*.012 + Y*.006 for p, n in Q[:5]], 9); cinta(m, P2, [uni(n) for n in spl([n for _, n in Q[:5]], 9)], .010, .009, (S3, S2, S2), ((0, .2), (.3, 1), (.7, .8), (1, 0)))

def oreja(m, sg):
    """Oreja alta y puntiaguda, rosada por dentro, con la pelusa que se le sale. La derecha (la del ojo azul) no oye: la lleva caída hacia afuera."""
    l = 'D' if sg > 0 else 'I'; b = h_(sg*.170, .178, -.035); m.pieza('Oreja' + l, b, 'Cabeza'); U = uni(V(sg*.20, 1, -.03)); N = uni(V(sg*.34, .02, 1) - U*np.dot(V(sg*.34, .02, 1), U)); W = np.cross(U, N)*sg; L_ = .425
    fo = ((-.14, .100), (0, .134), (.14, .146), (.32, .134), (.52, .106), (.72, .066), (.88, .032), (1.0, .004)); an = lambda t: float(np.interp(t, [a for a, _ in fo], [q for _, q in fo])); K = 9
    def pt(t, x, k): w = an(t); return b + U*L_*t + W*(w*x) + N*((.046*(x*x) - .026)*min(1, w/.07) + k) - N*.045*t*t + W*(.030*t + .030*t*t)
    ts = (-.14, -.03, .10, .24, .38, .50, .62, .73, .84, .94, 1.0); xs = np.linspace(-1, 1, K)
    atras = [np.array([pt(t, x, .0) for x in xs] + [pt(t, x, -(.066*(1 - x*x)*max(0, 1 - t)**.8 + .005*(1 - t))) for x in xs[::-1][1:-1]]) for t in ts]; m.loft(atras, lambda u, k, c, n: mz(nieve(n), S3, .10*(1 if np.dot(n, N) < 0 else 0)), jit=.02)
    malla = [[(pt(t, x*.80, .008), N) for x in xs] for t in (-.02, .12, .26, .40, .54, .68, .82, .92)]; tela(m, malla, .004, lambda u, v, c, n: mz(K1, K0, min(1, .20 + .55*u + .45*abs(v - .5))), 'Piel', jit=.02)
    az = random.Random(40 + sg)
    for x, x1, t1, w, t0 in ((-.86, -.42, .62, .022, .02), (-.66, -.18, .66, .025, .00), (-.44, .02, .60, .023, -.03), (.44, .10, .44, .020, -.02), (.66, .30, .52, .022, .02), (.86, .50, .56, .020, .06)):      # la pelusa que se sale
        P = spl([pt(t0, x*.92, .006), pt(mz(t0, t1, .38), mz(x, x1, .22), .058), pt(mz(t0, t1, .75), mz(x, x1, .66), .066), pt(t1, x1, .046)], 9); mecha(m, P, [N]*10, w, (N2, N0, N0), az, lados=0)
    return b

def bigotes(m):
    m.en('Cabeza')
    for sg in (1, -1):
        for x, y, z, a, b, L in ((.106, -.082, .312, .34, .10, .40), (.114, -.100, .302, .12, -.06, .47), (.112, -.118, .294, -.10, -.26, .44)):
            p = h_(sg*x, y, z); q = [p + V(sg*L*t, L*(a*t - (a - b)*t*t*.5 - .16*t*t), -.22*L*t - .18*L*t*t) for t in np.linspace(0, 1, 9)]; m.tubo(q, [.0040*(1 - t)**.7 + .0006 for t in np.linspace(0, 1, 9)], S0, 'Pelo', n=4, jit=.0)
            r = m.pegar(['Cabeza'], [p + V(sg*.2, 0, .12)], [V(-sg*.2, 0, -.12)])[0]
            if r: m.gema(r[0], r[1], .0066, .0025, S3, 'Pelo', n=5)
        for a, b, L in ((.42, .72, .20), (.70, .58, .18)): p, n = en_cara(m, sg*40, 47); q = [p + n*.01 + V(sg*L*a*t, L*b*t, L*.7*t - L*.75*t*t) for t in np.linspace(0, 1, 6)]; m.tubo(q, [.0032*(1 - t)**.7 + .0006 for t in np.linspace(0, 1, 6)], S0, 'Pelo', n=4, jit=0)

def pelusa(m):
    """El pelo corto de la cara: hebras acostadas que nacen junto al ojo y corren hacia atrás hasta perderse en la gola. Por delante, la piel limpia."""
    m.en('Cabeza'); az = random.Random(29); T = []
    for sg in (1, -1):
        for j, e in enumerate((46, 37, 28, 19, 10, 1, -8, -17, -26, -35)):
            for i in range(4): a = 62 + 19*i + (9 if j % 2 else 0) + az.uniform(-4, 4); T.append((sg*a, e + az.uniform(-2, 2), sg*36, -4 - .12*(e + 10), .024, i + j))
        for a, e in ((38, 58), (50, 62), (62, 58), (76, 62)): T.append((sg*a, e, sg*30, -8, .024, a))
    R_ = [(a + da*t, e + de*t) for a, e, da, de, w, k in T for t in np.linspace(0, 1, 6)]; d = [V(math.sin(math.radians(a))*math.cos(math.radians(e)), math.sin(math.radians(e)), math.cos(math.radians(a))*math.cos(math.radians(e))) for a, e in R_]; q = m.pegar(['Cabeza'], [HC + V(0, -.004, .015) + x*1.2 for x in d], [-x for x in d])
    for i, (a, e, da, de, w, k) in enumerate(T):
        r = q[i*6:i*6 + 6]
        if any(x is None for x in r): continue
        P = [p + n*(.001 + .015*t) for (p, n), t in zip(r, np.linspace(0, 1, 6))]; cinta(m, P, [n for _, n in r], w*az.uniform(.85, 1.15), w*.26, ((N1, N0, N0), (N1, N1, N0), (N1, M0, N0))[k % 3], SEDA)

def agranda(m):
    """La cabeza entera, KC veces más grande alrededor de su centro."""
    for n in m.orden:
        if n == 'Cabeza' or n[:-1] in ('Ojo', 'Pupila', 'Parpado', 'Ceja', 'Oreja') or n == 'Nariz':
            for f in m.piezas[n]['caras']: f[0] = HC + (f[0] - HC)*KC
            if n != 'Cabeza': m.piezas[n]['pivote'] = HC + (m.piezas[n]['pivote'] - HC)*KC
    for l, (c, n, s, u, R) in list(EJE_OJO.items()): EJE_OJO[l] = (HC + (c - HC)*KC, n, s, u, R*KC)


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
BASE = dict(cadera=(0, -.016, 0), giro=(0, 0, 0), torso=(0, 0, 0), cabeza=(0, 0, 0), parpadoD=.12, parpadoI=.12, cenoD=-5, cenoI=-5, cejaD=.0, cejaI=.0, respira=.4, orejaI=(4, 25, -18), orejaD=(0, 2, 4), pieD=pie(.012, 0, .030, 0, 14), pieI=pie(-.012, 0, -.020, 0, -16), manoD=man((.420, .800, .110), (.35, .3, .9), (.12, -.98, .15), .30), manoI=man((-.420, .800, .110), (-.35, .3, .9), (-.12, -.98, .15), .30))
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
    for x in (-.055, .055): C.append((M('Cabeza', *H_(x, .012, -.075)), M('Cabeza', *H_(x, .000, .070)), .262*KC, .238*KC))
    C.append((M('Cuello', 0, 1.36, .000), M('Cuello', 0, 1.56, .035), .142, .135))
    for sg, l in ((1, 'D'), (-1, 'I')):
        H, D, W, I_, R, K = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA, INGLE, RODILLA, TOBILLO)); e = lambda n, a, b, ra, rb: C.append((E.mundo(n, a), E.mundo(n, b), ra, rb))
        e('Pecho', V(sg*.072, 1.170, .008), V(sg*.080, 1.300, .004), .176, .160); e('Torso', V(sg*.040, .950, .000), V(sg*.066, 1.130, .008), .146, .170); e('Cadera', V(sg*.060, .790, -.010), V(sg*.052, .900, -.008), .162, .152)
        if 'brazos' not in sin: e('Hombro' + l, V(sg*.170, 1.330, .0), H, .092, .098); e('Brazo' + l, H, D, .092, .066); e('Antebrazo' + l, D, W, .070, .056)
        if 'piernas' not in sin: e('Muslo' + l, I_, R, .122, .082); e('Canilla' + l, R, K, .080, .062)
    return C


# ------------------------------------------------------------------------------ el pelo largo, con la pose puesta
def cerca(g, c=0.0): return abs(((g - c + 180) % 360) - 180)
def gola(m, E, C, vi=V(0, 0, 0), k=1.0, sin=(), frente=1.0):
    """La gola: una chorrera de seda. Los mechones grandes nacen a los lados del cuello y bajan en diagonal hasta juntarse en punta sobre el pecho; atrás apenas
    cubre los hombros, para que se vean las alitas."""
    m.pieza('Gola', (0, 0, 0)); az = random.Random(23); pe = Peine(C); Up = E.giro('Pecho', Y); Xp = E.giro('Pecho', X)
    #     pieza     y     z     lado  adel  atrás  n   largo: adelante, lado, atrás  ancho  sale  peso  margen
    for j, (pz, y, z, a, f, b, n, La, Ll, Lt, w, sale, peso, mg) in enumerate((('Pecho', 1.335, .004, .208, .160, .165, 13, .66, .24, .19, .052, .50, .74, .020), ('Pecho', 1.390, .004, .174, .140, .150, 13, .60, .29, .21, .054, .74, .70, .042), ('Cuello', 1.450, .012, .150, .130, .142, 11, .47, .31, .25, .053, .98, .64, .066), ('Cuello', 1.512, .026, .140, .125, .138, 10, .33, .30, .28, .048, 1.15, .58, .092))):
        for i in range(n):
            g = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-5, 5); d = polar(g); c = math.cos(math.radians(g)); r = 1/math.sqrt((d[0]/a)**2 + (d[2]/(f if c > 0 else b))**2); p = E.mundo(pz, V(d[0]*r, y, z + d[2]*r)); D = E.giro(pz, d)
            if ('atras' in sin and c < -.55) or (j == 1 and c < -.45): continue
            if frente < 1: La = Ll + (La - Ll)*frente
            L = (Ll + (La - Ll)*max(0, c)**2.6 + (Lt - Ll)*max(0, -c)**1.4)*k*az.uniform(.90, 1.12); al = max(0, c + .25)/1.25; ha = uni(D*.30 - Up - Xp*d[0]*al*1.25); P, N = pe.cae(p - D*.03, uni(D*sale + Up*(.46 - .10*j) + Xp*d[0]*.25), D, L, peso, .60, (mg, mg + .032), vi, ha, .75, (.26 if d[0] > 0 else -.26)*al + az.uniform(-.09, .09), K=12)
            mecha(m, P, N, w*az.uniform(.84, 1.20), TONOS[(i*2 + j*3) % 5], az, g=.40)
    q = lambda *x: E.mundo('Cabeza', H_(*x)); gi = lambda *x: E.giro('Cabeza', V(*x)); pc = Peine(C)
    for i, (x, L) in enumerate(((-.096, .20), (.094, .21), (-.050, .27), (.052, .26), (.004, .26 + .14*max(0, frente*2 - 1)))):                     # la perita: nace bajo el mentón y cierra el cuello
        P, N = pe.cae(q(x, -.190, .150 - abs(x)*.5), gi(x*2.2, -.62, .80), gi(x, .2, 1), L*k*az.uniform(.94, 1.06), .66, .66, (.110, .128), vi, uni(gi(-x*4.0, -1, .20)), .75, .30*np.sign(x), K=10); mecha(m, P, N, .046, TONOS[(i*2 + 1) % 5], az, g=.42)
    for sg in (1, -1):                                                                                                 # las patillas
        for i, (x, y, z, dx, dy, dz, L, w) in enumerate(((.262, .110, -.070, 1, .22, -.62, .25, .036), (.284, .050, -.045, 1, .04, -.50, .30, .040), (.288, -.012, -.025, 1, -.16, -.42, .34, .043), (.276, -.072, -.005, 1, -.42, -.34, .36, .044), (.246, -.122, .020, .90, -.72, -.24, .35, .043), (.200, -.158, .050, .66, -1, -.12, .31, .040), (.268, .020, -.130, 1, -.04, -.85, .33, .042), (.262, -.060, -.120, 1, -.36, -.72, .35, .042))):
            P, N = pc.cae(q(sg*x*.90, y, z), gi(sg*dx, dy + .25, dz), gi(sg*.62, .30, .62), L*k**.5*az.uniform(.94, 1.06), .50, .70, (.0, .045), vi, gi(sg*dx*.7, dy, dz), .95, 0.0, K=10); mecha(m, P, N, w, TONOS[i % 5], az)

def nuca(m, E, C, vi=V(0, 0, 0), k=1.0, filas_=6):
    """El pelo de la nuca: nace en la coronilla y cae liso por atrás hasta los hombros."""
    m.pieza('Nuca', (0, 0, 0)); az = random.Random(12); pe = Peine(C); q = lambda *x: E.mundo('Cabeza', H_(*x)); gi = lambda *x: E.giro('Cabeza', V(*x))
    for j, (y, z, n, an, L, w, mg) in enumerate(((-.110, -.190, 7, 82, .20, .046, .010), (-.030, -.215, 7, 80, .25, .048, .020), (.050, -.215, 7, 78, .31, .050, .032), (.125, -.190, 7, 76, .36, .050, .044), (.190, -.145, 6, 70, .40, .048, .056), (.240, -.080, 5, 62, .42, .046, .068))[:filas_]):
        for i in range(n):
            a = math.radians(180 - an + 2*an*(i + .5)/n + az.uniform(-3, 3)); d = V(math.sin(a), 0, math.cos(a)); r = math.sqrt(max(.012, .285**2 - y*y*1.05)); p = q(d[0]*r, y + .02, -.045 + d[2]*r*.92); D = gi(d[0], .35 + y*1.6, d[2]); P, N = pe.cae(p - D*.02, uni(gi(d[0]*.6, .20, d[2]) + Y*.1), D, L*k*az.uniform(.92, 1.10), .70, .60, (mg, mg + .030), vi, uni(gi(d[0]*.70, -1, d[2]*.4)), .70, (.10 if d[0] > 0 else -.10) + az.uniform(-.06, .06), K=10); mecha(m, P, N, w, TONOS[(i*2 + j) % 5], az)

def jopo(m, E, vi=V(0, 0, 0), k=1.0):
    """El flequillo: una sola ola que nace sobre el ojo ámbar, sube y cae peinada hacia el azul, con un mechón de plata: la mancha de los gatitos blancos, que a él no se le borró."""
    m.pieza('Copete', (0, 0, 0)); az = random.Random(8); q = lambda x, y, z: E.mundo('Cabeza', H_(x, y, z)); cen = q(0, .02, -.02); gz = E.giro('Cabeza', Z)
    #       raíz                  sube                  lomo de la ola         cae                    punta, que se levanta
    ola = [((.098, .214, .122), (.070, .282, .188), (-.006, .292, .246), (-.080, .232, .270), (-.128, .182, .268), (-.158, .176, .262)),
           ((.104, .230, .088), (.072, .316, .160), (-.020, .328, .222), (-.122, .258, .246), (-.188, .184, .236), (-.226, .172, .222)),
           ((.104, .242, .046), (.066, .340, .114), (-.034, .358, .176), (-.150, .292, .200), (-.238, .196, .188), (-.284, .174, .166)),
           ((.098, .250, -.004), (.054, .354, .052), (-.048, .380, .104), (-.170, .324, .126), (-.274, .226, .108), (-.330, .200, .080)),
           ((.084, .252, -.054), (.036, .352, -.016), (-.060, .382, .020), (-.178, .338, .034), (-.284, .254, .010), (-.350, .232, -.030)),
           ((.064, .248, -.102), (.012, .334, -.092), (-.070, .360, -.080), (-.170, .324, -.080), (-.264, .244, -.108), (-.330, .206, -.152))]
    if k < 1: ola = [tuple((x, .205 + (y - .205)*(k if y > .205 else 1), z + (.03 if y > .205 else 0)) for x, y, z in L) for L in ola]; q0, q = q, lambda x, y, z: q0(x, min(y, .226), z)
    for i, L in enumerate(ola):
        P = spl([q(*x) for x in L], 13); N = [uni(uni(p - cen) + (gz if i < 3 else 0)*.35) for p in P]; mecha(m, P, N, (.056, .062, .064, .060, .056, .052)[i], PLATA if i == 1 else TONOS[(i*2 + 1) % 5], az, g=.40)
        P = spl([q(x*.98, (.262 - .9*x*x - max(0, abs(z) - .05)*.40 + (y - .262)*.40) if x > -.15 else y - .030, z - .016) for x, y, z in L], 9); cinta(m, P, [uni(p - cen) for p in P], .056, .014, (N4, N3, N1), LLAMA, k=.94)      # el forro de la ola: si no, por debajo se ve la frente pelada
        if k < 1 and i == 2: break
    der = () if k < 1 else [((.102, .226, .100), (.150, .270, .128), (.206, .250, .132), (.252, .190, .112)), ((.106, .240, .052), (.158, .298, .070), (.222, .278, .068), (.274, .210, .044)), ((.100, .250, .000), (.154, .318, .002), (.220, .298, -.008), (.270, .228, -.034)), ((.090, .250, -.056), (.140, .316, -.070), (.204, .296, -.086), (.252, .226, -.116))]
    for i, L in enumerate(der): P = spl([q(*x) for x in L], 9); mecha(m, P, [uni(p - cen) for p in P], .038, TONOS[(i*3 + 2) % 5], az, g=.42)
    for x, L, d in ((.040, .13, (-.5, 1, .9)), (.074, .11, (.2, 1, .8))) if k >= 1 else ():                                            # dos puntas sueltas, que la ola no termina de domar
        a = q(x, .262, .080); P = spl([a, a + uni(E.giro('Cabeza', V(*d)))*L*.55, a + uni(E.giro('Cabeza', V(d[0]*1.4, .45, d[2]*1.2)))*L], 7); cinta(m, P, [uni(p - cen) for p in P], .017, .008, (N3, N0, N0))

def alitas(m, E, vi=V(0, 0, 0), k=1.0, abre=0.0):
    """Los remolinos de los omóplatos: el pelo se le peina solo como dos alitas plegadas. De ahí viene lo del ángel."""
    m.pieza('Alitas', (0, 0, 0)); T = lambda x, y, z: E.mundo('Pecho', V(x, y, z)); az = random.Random(17)
    for sg in (1, -1):
        O = V(sg*.050, 1.258, -.192); ca, sa = math.cos(math.radians(sg*abre)), math.sin(math.radians(sg*abre)); q = lambda x, y, z: T(*(O + V(sg*x*ca*k - y*sa*k, sg*x*sa*k + y*ca*k, -z*k)))       # en el plano del ala: x afuera, y arriba, z hacia atrás
        hu = spl([(0, 0, .0), (.044, .066, .030), (.108, .104, .048), (.170, .088, .044), (.202, .038, .030)], 20)      # el borde de adelante
        def pl(u, L, an, w, z, tono, cu=.10):
            b = hu[int(round(u*20))]; a = math.radians(an); d = V(math.sin(a), -math.cos(a), 0); s = V(math.cos(a), math.sin(a), 0); P = spl([q(b[0] + d[0]*L*t + s[0]*cu*L*t*t, b[1] + d[1]*L*t + s[1]*cu*L*t*t, b[2] + z + .05*math.sin(math.pi*min(1, t*1.1))*L*2 + .10*L*t*t) for t in (0, .3, .65, 1)], 9); N = [E.giro('Pecho', V(sg*.10, .05, -1))]*10; cinta(m, P, N, w*k, w*k*.20, tono, PLUMA, plano=.60)
        for i in range(5): u = 1 - i*.075; pl(u, .47 - .042*i, 17 - 6*i, .036, .000 + .006*i, (N4, N1, N0) if i % 2 else (N3, N0, N0), .16)       # primarias
        for i in range(5): u = .62 - i*.13; pl(u, .290 - .012*i, -6 - 5*i, .036, .028 + .004*i, (N4, N1, N0) if i % 2 == 0 else (N3, N0, N0), .06)      # secundarias
        for i in range(7): u = 1 - i*.145; pl(max(0, u), .185 - .008*i, 24 - 10*i, .030, .046 + .003*i, (N3, N0, N0) if i % 2 else (N3, M0, N0), .08)       # cobertoras
        for i in range(6): u = .97 - i*.165; pl(max(0, u), .105, 30 - 12*i, .025, .062 + .003*i, (N2, N0, N0) if i % 2 else (N3, N0, N0), .05)

def tronco(E):
    """Todo el tronco de corrido, en su pose: f(grados, y). El pelo de la cintura sigue por la cadera sin cortarse, y la ropa se corta sobre esto."""
    fT, fP, fC = E.en('Torso', en_tronco), E.en('Pecho', en_tronco), E.en('Cadera', en_cadera)
    def f(u, v):
        if v > 1.13: return fP(u, v)
        if v > .95: return fT(u, v)
        if v < .88: return fC(u, v)
        (a, na), (b, nb) = fC(u, v), fT(u, v); k = (v - .88)/.07; return a*(1 - k) + b*k, uni(na*(1 - k) + nb*k)
    return f
def manto(m, E, C, vi=V(0, 0, 0), sin=()):
    """El cuerpo sin nada puesto: liso y peinado en el torso y las piernas; largo en la pechera, los codos y las caderas."""
    az = random.Random(5); fT, fP, fC = E.en('Torso', en_tronco), E.en('Pecho', en_tronco), E.en('Cadera', en_cadera); fr = lambda u: max(0, math.cos(math.radians(u))); pe = Peine(C); abajo = lambda n: -E.giro(n, Y)
    fK = tronco(E); liso = ((N2, N0, N0), (N2, N1, N0), (N1, M0, N0), (N2, N1, N1)); lk = dict(tonos=liso, perfil=SEDA, K=6, g=.22)
    if 'torso' not in sin:
        m.pieza('MantoT', (0, 0, 0)); filas(m, fK, (.940, .990, 1.040, 1.090, 1.140, 1.190), (15, 15, 16, 16, 16, 17), -.24, .040, az, mg=(.004, .040), **lk); filas(m, fK, (1.240, 1.285, 1.330), (17, 17, 15), -.24, .041, az, mg=(.002, .036), sin=lambda u, v: v > 1.28 and (cerca(u, 90) < 24 or cerca(u, -90) < 24), **lk)
    if 'pechera' not in sin:                                                                                          # debajo de la chorrera, para que la punta llegue a la panza
        m.pieza('Pechera', (0, 0, 0))
        for j, (y, an, n, L) in enumerate(((1.100, 24, 3, .27), (1.190, 36, 5, .32))):
            for i in range(n): u = -an + 2*an*(i + .5)/n + az.uniform(-3, 3); p, nn = (fT if y < 1.13 else fP)(u, y); ha = uni(abajo('Pecho') - E.giro('Pecho', X)*u*.0150); P, N = pe.cae(p, uni(nn*.55 + ha), nn, L*az.uniform(.92, 1.08), .50, .60, (.016 + .010*j, .042 + .010*j), vi*.6, ha, .55, .10*np.sign(u), K=9); mecha(m, P, N, .046, TONOS[(i*2 + j) % 5], az)
    if 'caderas' not in sin:                                                                                          # los faldones: cortos adelante, largos a los lados y atrás
        m.pieza('MantoC', (0, 0, 0))
        for j, (y, n, L) in enumerate(((.760, 5, .13), (.805, 8, .17), (.850, 9, .19), (.895, 9, .20))):              # adelante corto y pegado: de la panza a los muslos sin costura
            for i in range(n): u = -72 + 144*(i + .5)/n + az.uniform(-4, 4); p, nn = fC(u, y); P, N = pe.cae(p, uni(abajo('Cadera') - nn*.15), nn, L*az.uniform(.90, 1.10), .86, .50, (.000 + .003*j, .016 + .004*j), 0, abajo('Cadera'), 0, az.uniform(-.05, .05), K=8); cinta(m, P, N, .036, .009, liso[(i + j) % 4], SEDA)
        for j, (y, n, L1, w, a0) in enumerate(((.775, 9, .30, .044, 58), (.825, 10, .35, .047, 50), (.875, 11, .37, .047, 56), (.925, 10, .34, .044, 70))):
            for i in range(n):
                u = a0 + (360 - 2*a0)*(i + .5)/n + az.uniform(-4, 4); p, nn = fC(u, y); at = min(1, (1 - fr(u))*1.3)
                if cerca(u, 180) < 15 and j < 2: continue
                P, N = pe.cae(p, uni(nn*(.10 + .46*at) + abajo('Cadera')), nn, L1*(.62 + .38*at)*az.uniform(.90, 1.10), .74, .64, (-.004 + .006*j, .030 + .022*at + .010*j), vi*.7, uni(abajo('Cadera') + nn*.20*at), .20 + .60*at, az.uniform(-.14, .14), K=10); mecha(m, P, N, w*az.uniform(.88, 1.12), TONOS[(i*2 + j*3) % 5], az)
    for sg, l in ((1, 'D'), (-1, 'I')):
        H, D, W, I_, R, K = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA, INGLE, RODILLA, TOBILLO)); fb = E.en('Brazo' + l, alrededor(H, D, V(sg, .4, 0), lambda g, t: R_BRAZO(t))); fa = E.en('Antebrazo' + l, alrededor(D, W, V(0, 0, -1), lambda g, t: R_ANTE(t))); fm = E.en('Muslo' + l, alrededor(I_, R, V(0, 0, 1), lambda g, t: R_MUSLO(t))); fc = E.en('Canilla' + l, alrededor(R, K, V(0, 0, 1), lambda g, t: R_CANILLA(t)))
        if 'brazos' not in sin:
            m.pieza('MantoB' + l, (0, 0, 0)); filas(m, fb, (.88, .70, .52, .34, .16), 9, .55, .034, az, mg=(.002, .026), **lk); c = E.mundo('Hombro' + l, V(sg*.246, 1.332, -.004)); G = lambda *x: E.giro('Hombro' + l, V(*x))
            for j, (e, n, L) in enumerate(((10, 9, .22), (40, 8, .23), (68, 4, .22))):                                # la capucha del hombro
                for i in range(n): a = 2*math.pi*(i + .5*(j % 2))/n; ce = math.radians(e); d = uni(G(sg*(math.sin(ce)*.35 + .30) + math.cos(a)*math.cos(ce)*.85, math.sin(ce), math.sin(a)*math.cos(ce))); P, N = pe.cae(c + d*.080, uni(d*.35 + G(sg*.45, -.7, 0)), d, L*az.uniform(.92, 1.08), .55, .60, (.004 + .010*j, .034 + .010*j), vi*.4, G(sg*.45, -1, 0), .2, 0, K=8); mecha(m, P, N, .040, TONOS[(i + j*2) % 5], az, lados=0 if j == 2 else 2)
        if 'antebrazos' not in sin:
            m.pieza('MantoA' + l, (0, 0, 0)); filas(m, fa, (.76, .57, .38, .19, .00), 8, .50, .030, az, mg=(.002, .020), **lk)
            for j, t in enumerate(np.linspace(.80, -.06, 8)): p, nn = fa(az.uniform(-16, 16), t); P, N = pe.cae(p, uni(nn*.9 + E.giro('Antebrazo' + l, uni(W - D))*.6), nn, (.17 + .19*math.sin(math.pi*(.12 + .80*(1 - t)))) *az.uniform(.94, 1.06), .72, .62, (.010, .040), vi, uni(nn*.5 - Y), .60, .05, K=10); mecha(m, P, N, .036, TONOS[(j*2 + 1) % 5], az)
        if 'muslos' not in sin:
            m.pieza('MantoM' + l, (0, 0, 0)); filas(m, fm, (.90, .74, .58, .42, .26), 11, .50, .036, az, mg=(.002, .028), **lk)
            for j, t in enumerate((.72, .50, .28)):                                                                   # los calzones: por atrás y por afuera, hasta media canilla
                for i, u in enumerate((180, 180 - sg*38, 180 + sg*34, sg*100)): p, nn = fm(u + az.uniform(-8, 8), t); P, N = pe.cae(p, uni(nn*.7 - Y*.8), nn, (.20 + .08*(1 - t))*az.uniform(.92, 1.08), .76, .62, (.008 + .008*j, .040 + .010*j), vi*.6, uni(nn*.30 - Y), .65, 0, K=9); mecha(m, P, N, .040, TONOS[(i*2 + j) % 5], az)
        if 'canillas' not in sin:
            m.pieza('MantoN' + l, (0, 0, 0)); filas(m, fc, (.84, .68, .52, .36, .20, .04), 9, .46, .031, az, mg=(.002, .022), **lk)
        if 'patas' not in sin:                                                                                        # los flecos del tobillo, que caen sobre el pie como una campanita
            m.pieza('MantoP' + l, (0, 0, 0)); q = lambda x, y, z: E.mundo('Pie' + l, V(K[0] + x, y, z)); g = lambda x, y, z: E.giro('Pie' + l, V(x, y, z))
            for j, (y, n, L, r) in enumerate(((.150, 11, .125, .066), (.205, 10, .150, .062))):
                for i in range(n):
                    a = math.radians(360*(i + .5*j)/n); d = V(math.sin(a), 0, math.cos(a)); fre = max(0, d[2]); P = spl([q(d[0]*r*.96, y, -.034 + d[2]*r), q(d[0]*(r + .030), y - L*.30, -.034 + d[2]*(r + .034 + .030*fre)), q(d[0]*(r + .046), max(.030, y - L*.70), -.034 + d[2]*(r + .046 + .085*fre)), q(d[0]*(r + .060), max(.016 + .052*fre, y - L), -.034 + d[2]*(r + .056 + .130*fre))], 8); mecha(m, P, [uni(g(d[0], .25 + .6*fre, d[2]))]*9, .030, TONOS[(i*2 + j) % 5], az, lados=0)

def cola(m, pts, vi=V(0, 0, 0), k=1.0, cae=1.0, C=()):
    """La cola: un plumero enorme de seda. Cada hebra sale casi a lo largo de la cola y recién después se abre y cae: por eso se ve llena y no como una palmera."""
    m.pieza('Cola', (0, 0, 0)); az = random.Random(31); K = 30; X_ = spl(pts, K); rr = lambda u: float(np.interp(u, (0, .08, .22, .50, .78, 1), (.050, .060, .070, .070, .050, .018))); pe = Peine(C) if C else Peine(()); M = []; N = None
    for i, x in enumerate(X_):
        d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)])
        if N is None: N = uni(Y - d*np.dot(Y, d))
        N = uni(N - d*np.dot(N, d)); af = uni(V(x[0], 0, x[2] + .10)); q = uni(Y*.55 + af*.85); q = q - d*np.dot(q, d); N = uni(N*.6 + uni(q)*.4) if np.linalg.norm(q) > .2 else N; M.append((x, d, cruz(d, N), N))
    m.loft([ovalo(x, S, N, rr(i/K), rr(i/K), n=9, p=2.1, fase=.5) for i, (x, d, S, N) in enumerate(M)], lambda u, q, c, n: mz(S2, S3, .5), jit=.03)
    for i in range(1, K + 1):
        x, d, S, N = M[i]; u = i/K; r = rr(u); L = k*float(np.interp(u, (0, .08, .22, .46, .74, .90, 1), (.14, .22, .38, .52, .54, .46, .38))); ab = float(np.interp(u, (0, .15, .5, .85, 1), (.35, .55, .85, .80, .55)))
        n = 9; giro_ = (i*137.5) % 360
        for h in range(n):
            a = giro_/n + 360*h/n + az.uniform(-9, 9); t = math.radians(a); e = S*math.sin(t) + N*math.cos(t); ar = .5 + .5*math.cos(t)                             # ar: 1 en el lomo, 0 por debajo
            tono = TONOS[(i*2 + h*3) % 5] if (i*5 + h*3) % 11 else (N4, N3, N1); f = az.uniform(.80, 1.12)*(.86 + .14*(1 - ar))
            P, Q = pe.cae(x + e*r*.55 - d*.03, uni(d*.80 + e*ab), e, L*f, .30*cae, .84, (.01, .02), vi*.7, uni(d + e*.42*ab), .35, az.uniform(-.10, .10), K=9, choca=bool(C)); cinta(m, P, Q, .066*(.72 + .34*min(1, u*3))*(1 - .30*max(0, u - .8)/.2), .017, tono, LLAMA)
    x, d, S, N = M[-1]
    for i, (a, b) in enumerate(((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7))): e = S*a + N*b; P, Q = pe.cae(x + e*.010, uni(d + e*.40), uni(e + N*.2), .36*k*az.uniform(.9, 1.1), .30*cae, .84, (.01, .02), vi*.7, uni(d + e*.22), .4, 0, K=9, choca=False); cinta(m, P, Q, .048, .013, TONOS[i % 5], LLAMA)


# ------------------------------------------------------------------------------ posturas
def ase(sg, Q, a, d, cierra=1.0, polo=(.9, -.55, -.35), w='R'):
    """La mano sg toma en el punto Q algo que va hacia a (hacia el pulgar), con los dedos yendo hacia d. Devuelve la postura de la mano, con la muñeca donde corresponde."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); n = uni(np.cross(a, d))*sg; return man(tuple(np.asarray(Q, float) - d*.098*KM - n*.074*KM), tuple(a), tuple(d), cierra, w, polo=polo)
COLA = [(0, .845, -.165), (.040, .745, -.330), (.170, .720, -.500), (.400, .830, -.600), (.600, 1.060, -.600), (.690, 1.340, -.560), (.740, 1.600, -.560), (.860, 1.800, -.590)]
def solo():
    """Sin nada puesto, parado como en el juego: liviano, el peso en una pierna y la oreja que oye hacia uno."""
    return dict(p=con(cadera=(.012, -.018, 0), giro=(0, 2, 1.2), torso=(-1, -2, -1.5), cabeza=(-3, 2, 4), pieD=pie(.020, 0, .050, 0, 14), pieI=pie(-.006, 0, -.030, 0, -22), manoD=man((.440, .830, .150), (.10, .55, .85), (.38, -.86, .34), .22, 'R', polo=(1.0, -.4, -.5)), manoI=man((-.430, .800, .110), (-.35, .3, .9), (-.14, -.98, .15), .28)), viento=V(.05, 0, -.05), cola=COLA)
def pluma_nariz():
    """Su secreto: sentado, bizco, con una pluma en la nariz y a punto de estornudar."""
    return dict(p=con(cadera=(0, -.595, -.040), giro=(-6, 0, 0), torso=(8, 0, 0), cabeza=(-7, 0, 5), parpadoD=.02, parpadoI=.02, cenoD=-9, cenoI=-9, cejaD=.12, cejaI=.12, orejaD=(-8, 6, 0), orejaI=(2, 30, -10), pieD=pie(.120, .040, .420, 0, 28, -62), pieI=pie(-.120, .040, .420, 0, -28, -62), manoD=man((.235, .600, .400), (-.30, .90, .20), (-.20, .55, .80), .30, 'R', polo=(1.0, -.5, -.4)), manoI=man((-.255, .560, .420), (.30, .90, .20), (.20, .45, .85), .30, 'R', polo=(1.0, -.5, -.4))),
                viento=V(.03, .02, -.03), cola=[(.030, .260, -.250), (.200, .170, -.420), (.480, .160, -.420), (.760, .200, -.220), (.860, .260, .120), (.780, .330, .420)], cae=.5, gesto=dict(pupila=2.3, bizco=13, mira=(0, -7), boca='o'))
def baston(x, z, y, inc=(0, 0), sg=-1, d=(0, 0, 1), f=(1, 0, 0), cierra=1.0, **k):
    """Un bastón parado en el suelo, en (x, z), y la mano que lo toma a la altura y. Devuelve la postura de la mano y los datos del arma."""
    a = uni(V(inc[0], 1, inc[1])); Q = V(x, 0, z) + a*(y/a[1]); return ase(sg, Q, a, d, cierra, **k), dict(G_=Q, a=a, f=f, base=-y/a[1] + .012)
def clerigo():
    """De pie, con el cayado: la otra mano ofrece, con la palma hacia arriba. La cabeza un poco ladeada, para oír con la oreja buena."""
    ma, ar = baston(-.660, .235, .985, (-.050, .015), d=(.34, 0, 1), f=(.90, 0, .45), polo=(1.0, -.7, -.2)); ar['k'] = 1.12
    return dict(traje='clerigo', arma=ar, p=con(cadera=(.010, -.014, 0), giro=(0, 3, 1.0), torso=(-1, -3, -1), cabeza=(-2, 3, 5), pieD=pie(.020, 0, .055, 0, 16), pieI=pie(-.010, 0, -.030, 0, -20), manoI=ma, manoD=man((.470, 1.010, .330), (.80, .05, .50), (.10, .12, 1), .16, 'R', polo=(1.0, -.8, -.3))), viento=V(.05, 0, -.06), cola=COLA)
def mago():
    """Curioso: una ceja arriba, el bastón de un lado y una llamita que le baila en la otra mano."""
    ma, ar = baston(-.660, .215, .960, (-.045, .010), d=(.34, 0, 1), f=(.94, 0, .34), polo=(1.0, -.7, -.2)); ar['k'] = 1.08
    return dict(traje='mago', arma=ar, p=con(cadera=(-.010, -.014, 0), giro=(0, -3, -1.0), torso=(-1, 3, 1), cabeza=(-3, -3, -5), cejaD=.10, cenoD=-9, parpadoD=.06, parpadoI=.16, pieD=pie(.020, 0, .060, 0, 20), pieI=pie(-.010, 0, -.030, 0, -18), manoI=ma, manoD=man((.500, 1.120, .300), (.70, .55, .40), (.18, .62, .76), .10, 'R', polo=(1.0, -.9, -.2))), viento=V(.05, 0, -.06), cola=COLA)
def arquero():
    """El arco en una mano y, en el guante de la otra, el halcón: se miran como dos que ya se conocen."""
    Q = V(-.600, .930, .230); a = uni(V(-.10, 1, .06)); f = V(-.45, 0, 1)
    return dict(traje='arquero', arma=dict(G_=Q, a=a, f=f, k=1.0), p=con(cadera=(.012, -.014, 0), giro=(0, 4, 1.2), torso=(-1, -2, -1), cabeza=(-3, 8, 4), pieD=pie(.020, 0, .060, 0, 18), pieI=pie(-.012, 0, -.030, 0, -20), manoI=ase(-1, Q, a, (.30, 0, 1), polo=(1.0, -.6, -.4)), manoD=man((.500, 1.060, .330), (.10, 1, .10), (.10, .06, 1), .85, 'R', polo=(.8, -1.0, -.3))),
                halcon=lambda E: dict(P0=E.pos['ManoD'] + V(-.004, .066, .020), d=(-.35, 0, 1), mira=(-22, 0), k=1.18), viento=V(.05, 0, -.06), cola=COLA)
POSES = dict(solo=solo, secreto=pluma_nariz, clerigo=clerigo, mago=mago, arquero=arquero)


# ------------------------------------------------------------------------------ armar
def armar(m, partes=None):
    for d in (EJES_MANO, EJE_OJO): d.clear()
    cuerpo(m); cabeza(m); [oreja(m, s) for s in (1, -1)]; [f(m, s) for f in (ojo, ceja) for s in (1, -1)]; pelusa(m); bigotes(m); [feliz(m, s) for s in (1, -1) if GESTO.get('ojos') in ('feliz', 'sereno')]; agranda(m)
    for s in (1, -1): brazo(m, s); pierna(m, s)

def construir(pose='solo', luz=90, sin=()):
    d = POSES[pose](); GESTO.clear(); GESTO.update(d.get('gesto', {})); m = Modelo(NOMBRE, 5); materiales(m); armar(m); E = Pose(m, d['p']); m.pose = E; vi = np.asarray(d['viento'], float); E.vi = vi; tapa, C, medida = (), capsulas(E), {}
    if d.get('traje'):
        import angora_ropa as R; tapa, C, medida = R.vestir(m, E, d, sin, C)
    if 'pelo' not in sin:
        'gola' in tapa or gola(m, E, C, vi, medida.get('gola', d.get('gola', 1.0)), tapa, medida.get('frente', .86)); 'nuca' in tapa or nuca(m, E, C, vi, medida.get('nuca', 1.0), medida.get('nuca_filas', 6)); 'copete' in tapa or jopo(m, E, vi, medida.get('copete', 1.0)); 'alitas' in tapa or alitas(m, E, vi); manto(m, E, C, vi, tapa); cola(m, d['cola'], vi, cae=d.get('cae', 1.0))
    for f in d.get('extra', ()): f(m, E)
    if luz: m.hornear_luz(sin_mats=LUCES, dirs=luz, minimo=.46, tinte=(.84, .86, 1.0))
    return m

if __name__ == '__main__':
    import angora as G
    sal = next(a for a in sys.argv[1:] if not a.startswith('--')); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G.construir(op.get('pose', 'solo'), int(op.get('luz', 90)), tuple(op.get('sin', '').split(','))); print(m.escribir(sal))
