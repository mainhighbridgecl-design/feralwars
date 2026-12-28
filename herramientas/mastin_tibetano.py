"""Mastín tibetano, corazón de montaña: boceto en 3D del tanque de los perros, con las mismas herramientas del Maine Coon (prismas.py y placas.py) y el cuerpo
hecho desde cero.

Se cree una montaña, y las montañas no se mueven. Una avalancha se llevó el refugio que cuidaba y solo quedó en pie la puerta: desde entonces es su escudo, y
donde la planta, hay casa. Todo lo que lleva puesto salió de ahí: las tejas del techo (los faldones), la frazada roja, el mazo con que tocaba la campana para
avisar y el farol. Esa noche la pasó a oscuras bajo la nieve; por eso el farol no lo apaga nunca, y duerme con él prendido.

Es el mismo de hoy: pelaje chocolate con marcas color fuego, melena enorme, cola enroscada, ojos miel, armadura gris con oro, capa roja, maza de cabeza cuadrada
y escudo grande.

  python3 herramientas/mastin_tibetano.py salida.glb [--pose=heroe] [--luz=90] [--sin=melena,capa]

Se arma ya en su pose (no trae animaciones): las piezas rígidas las acomoda bipedo.py y lo blando (melena, cola, frazada) se hace en el lugar.
Mira hacia +Z; D es +X (su izquierda, la del escudo) e I es -X (su derecha, la de la maza).
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from placas import superficie, linea, franja, region, placa, ribete, bisel
from raton_ladron import bola, aro, disco, tela, costura, estrella, cuerda
from gallo_espartano import polar, tabla, anillos, alrededor, gau, gau4, lengua, pluma
from lobo_feroz import mechas, MECHA
from maine_coon import guedeja, GUEDEJA, materiales as _materiales

X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
NOMBRE = 'Mastin_Tibetano'
c_ = lambda *h: tuple(rgb(q) for q in h)
P0, P1, P2, P3, P4, P5, P6 = c_('#c08560', '#94603f', '#734630', '#593525', '#43271d', '#2f1b15', '#1c100e')            # pelaje: de canela a chocolate amargo
F0, F1, F2, F3, F4 = c_('#ffd49b', '#eda65a', '#d1823c', '#a85f2c', '#74401f')                                           # las marcas color fuego
C0, C1, C2, C3 = c_('#fff5e2', '#f6e4c4', '#dcc297', '#ab8c60')                                                       # lana cruda
A0, A1, A2, A3, A4 = c_('#e6edf6', '#adb9ca', '#7c889e', '#515d74', '#2e3649')                                           # acero gris
G0, G1, G2, G3 = c_('#fff3ae', '#ffd25c', '#dd9b30', '#8c581b')                                                       # oro
L0, L1, L2, L3 = c_('#c07c49', '#8a5030', '#5b3520', '#321c13')                                                       # cuero
M0, M1, M2, M3, M4 = c_('#bd9068', '#8f6544', '#6a4832', '#473022', '#2c1c15')                                           # madera de la puerta
R0, R1, R2, R3, R4 = c_('#ff8468', '#e2402f', '#b4262b', '#7d1824', '#4b0e1a')                                           # lana roja
N0, N1, N2, N3 = c_('#ffffff', '#e8f3ff', '#c0dbf4', '#86aed8')                                                       # nieve
U0, U1, U2 = c_('#5c4a47', '#2b1f1f', '#110b0c')                                                                    # trufa, borde de los ojos, uñas
BOCA, LENGUA, LENGUA2, ENCIA = c_('#43101a', '#f07f8a', '#c44f62', '#7c3a40')
LUCES = ('Ojo', 'Iris', 'IrisMedio', 'IrisLuz', 'Brillo', 'Filo', 'Fuego', 'Chispa', 'Sol', 'Llama', 'Vidrio')


def materiales(m):
    _materiales(m)
    m.material('Metal', (0.60, 0.60, 0.60), met=0.42, rug=0.30)
    m.material('Ojo', (0.34, 0.32, 0.28), emis=(0.34, 0.30, 0.23), fuerza=1.0, rug=0.4)
    m.material('Iris', (0.10, 0.04, 0.01), emis=(0.30, 0.070, 0.006), fuerza=1.0, rug=0.4)
    m.material('IrisMedio', (0.10, 0.06, 0.01), emis=(0.72, 0.235, 0.014), fuerza=1.0, rug=0.4)
    m.material('IrisLuz', (0.10, 0.08, 0.02), emis=(1.0, 0.52, 0.060), fuerza=1.0, rug=0.4)
    m.material('Trufa', (0.60, 0.60, 0.60), rug=0.25, met=.31)
    m.material('Llama', (0.12, 0.08, 0.02), emis=(1.0, 0.62, 0.16), fuerza=1.7, rug=0.6)
    m.material('Vidrio', (0.12, 0.09, 0.03), emis=(1.0, 0.46, 0.085), fuerza=1.05, rug=0.2)


GESTO = {}                                                    # lo que cambia en la cara según la pose: boca = abierta | feliz | gruñe; ojos = feliz | dormido
# ------------------------------------------------------------------------------ cabeza
HC = V(0, 1.800, .150)
def h_(x, y, z): return HC + V(x, y, z)
#          z      y     lado  arriba abajo
CRANEO = [(-.335, .010, .110, .100, .100), (-.300, .012, .230, .185, .190), (-.205, .020, .352, .265, .270), (-.070, .026, .410, .296, .305), (.055, .022, .414, .294, .308), (.150, .004, .386, .272, .290), (.215, -.018, .334, .232, .250), (.262, -.042, .258, .176, .195), (.292, -.060, .170, .110, .125)]
TC = V(0, -.005, .020)
def en_cara(m, az, el, piezas=('Cabeza',)):
    a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); return m.pegar(list(piezas), [HC + TC + d*1.3], [-d])[0]
def fuego(q):
    """Cuánto fuego hay en ese punto de la cabeza (0 = chocolate, 1 = fuego): el hocico, las mejillas y la quijada."""
    x, y, z = q; return suave((-.035 - y + .55*max(0, z - .10) - .10*max(0, .16 - z))/.10)
ABIERTA = ('abierta', 'feliz', 'gruñe')
def color_cabeza(u, k, c, n):
    q = c - HC; f = fuego(q)
    if GESTO.get('boca') in ABIERTA and n[1] < -.35 and q[2] > .02 and abs(q[0]) < .24: return BOCA
    return mz(mz(P4, P2, min(1, max(0, .20 + .55*n[1] + .9*q[2]))), mz(F3, F1, min(1, max(0, .55 + .35*n[1]))), f)

def hocico(m, sg):
    """Media boca: el belfo que cuelga. Es la mitad de la cara de un mastín."""
    B = ((.140, .188, -.150, .036, .050, .062), (.205, .196, -.168, .066, .088, .118), (.290, .190, -.182, .084, .106, .150), (.375, .170, -.186, .096, .110, .152), (.445, .138, -.180, .104, .106, .128), (.500, .104, -.166, .096, .090, .090), (.535, .078, -.152, .076, .068, .058), (.556, .060, -.140, .050, .042, .032), (.564, .050, -.134, .022, .020, .014))
    al = GESTO.get('labio', 0.0)                                                                                          # cuánto levanta el labio (gruñir)
    m.loft([ovalo(h_(sg*(x + .012*al), y + .020*al, z), X, Y, a, b, c*(1 - .42*al), n=16, p=2.3, fase=.5) for z, x, y, a, b, c in B], lambda u, k, c, n: mz(F3, F1, min(1, max(0, .56 + .42*n[1] + .18*n[2]))) if n[1] > -.55 and not (GESTO.get('boca') in ABIERTA and n[0]*sg < -.45 and n[1] < .1 and c[2] - HC[2] < .53) else (mz(BOCA, ENCIA, .5) if GESTO.get('boca') in ABIERTA else F4), jit=.045)

LABIO = ((.004, .560), (.040, .556), (.078, .534), (.112, .494), (.140, .436), (.160, .362), (.172, .284), (.178, .206), (.176, .150))
def labios(m):
    """El borde negro del belfo: la raya de la boca. Se busca por abajo de cada belfo, así lo sigue aunque se levante."""
    for sg in (1, -1):
        L = curva([(i/(len(LABIO) - 1), V(sg*x, 0, z)) for i, (x, z) in enumerate(LABIO)], 0); P = [curva([(i/(len(LABIO) - 1), V(sg*x, 0, z)) for i, (x, z) in enumerate(LABIO)], u) for u in np.linspace(0, 1, 19)]; d = uni(V(0, .80, -.60)); q = m.pegar(['Cabeza'], [h_(p[0], -.300, p[2]) - d*.8 for p in P], [d]*len(P)); m.trazo([x for x in q if x is not None], .0125, .0105, U1, 'Piel', lambda w: 1.0 - .55*w)

def craneo(m):
    """Cuello, cráneo y caño del hocico: lo que no gesticula."""
    m.pieza('Cuello', (0, 1.440, .020), 'Torso'); m.loft([ovalo((0, y, z), X, Z, a, b, c, n=14, fase=.5) for y, z, a, b, c in ((1.340, .000, .300, .230, .250), (1.440, .015, .285, .220, .240), (1.540, .045, .270, .210, .230), (1.640, .075, .262, .205, .225))], lambda u, k, c, n: P4 if n[2] > .2 else P5, jit=.05)
    m.pieza('Cabeza', (0, 1.560, .070), 'Cuello'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=24, p=2.25, fase=.5) for z, y, a, b, c in CRANEO], color_cabeza)
    # el caño del hocico: ancho, corto y cuadrado, con el puente que baja de la frente
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=16, p=2.9, fase=.5) for z, y, a, b, c in ((.180, -.090, .220, .118, .100), (.260, -.098, .214, .108, .100), (.350, -.106, .200, .100, .092), (.430, -.112, .182, .092, .084), (.492, -.116, .152, .080, .070), (.524, -.118, .110, .058, .052))], lambda u, k, c, n: mz(F2, F1, min(1, max(0, .5 + .5*n[1]))) if n[1] > -.4 else BOCA if GESTO.get('boca') in ABIERTA else F3, jit=.045)
    P = [(0, .118, .236), (0, .046, .274), (0, .004, .332), (0, -.016, .410), (0, -.026, .488)]; W_ = (.050, .072, .084, .084, .074); H_ = (.020, .038, .036, .030, .024); secs = []
    for i, (q, w, h) in enumerate(zip(P, W_, H_)): a, b = np.array(P[max(0, i - 1)]), np.array(P[min(4, i + 1)]); S, N = marco(uni(b - a), Z + Y*.6); secs.append(ovalo(h_(*q), S, N, w, h, .05, n=12, p=2.4, fase=.5))
    m.loft(secs, lambda u, k, c, n: mz(P3, F3, min(1, max(0, .10 + u*1.1))) if abs(n[0]) < .80 else mz(P2, F2, min(1, .2 + u*1.1)), jit=.045)
def cabeza(m):
    craneo(m)
    for sg in (1, -1): hocico(m, sg)
    labios(m); mandibula(m); trufa(m)

def diente(m, p, d, L, r, n=7):
    d = uni(d); S, N = marco(d, Z); m.loft([np.array([p + d*L*t + (S*math.cos(a) + N*math.sin(a)*.85)*r*w for a in (2*math.pi*(k + .5)/n for k in range(n))]) for t, w in ((-.15, .95), (.10, 1.0), (.50, .78), (.82, .36), (1, .04))], [C1, C0, C0, C0], 'Piel', jit=.02, jit_p=.01)
def mandibula(m):
    """La quijada, que asoma entre los belfos: el mentón claro y el labio negro. Cerrada, la boca es una raya que sigue el borde del belfo; abierta, se le ven los
    colmillos y la lengua, que cuando está contento le cuelga."""
    bo = GESTO.get('boca'); ab = bo in ABIERTA
    if ab:                                                                                                              # el paladar, el fondo y los dientes de arriba
        m.en('Cabeza'); bola(m, h_(0, -.205, .075), (.185, .115, .120), BOCA, 'Piel', n=12, jit=.03); m.loft([ovalo(h_(0, y, z), X, Y, a, .030, n=10, fase=.5) for z, y, a in ((.120, -.190, .150), (.260, -.200, .150), (.390, -.204, .132), (.480, -.200, .094), (.515, -.194, .050))], lambda u, k, c, n: ENCIA if n[1] < .2 else BOCA, 'Piel', jit=.04)
        for sg in (1, -1): diente(m, h_(sg*.082, -.212, .474), V(sg*.05, -1, .10), .070 if bo == 'feliz' else .112, .0245); [diente(m, h_(sg*x, -.216, z), V(0, -1, .05), L, r) for x, z, L, r in ((.018, .506, .040, .0150), (.047, .500, .046, .0160)) if bo != 'feliz']; [diente(m, h_(sg*x, -.214, z), V(0, -1, 0), L, r) for x, z, L, r in ((.118, .400, .048, .021), (.134, .335, .044, .022), (.142, .268, .040, .022))]
    m.pieza('Mandibula', h_(0, -.160, .060), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=14, p=2.5, fase=.5) for z, y, a, b, c in ((.040, -.238, .210, .040, .060), (.140, -.254, .206, .040, .066), (.240, -.262, .184, .040, .066), (.340, -.264, .156, .040, .062), (.420, -.258, .122, .040, .056), (.468, -.248, .084, .034, .044), (.488, -.242, .046, .022, .026))], lambda u, k, c, n: BOCA if n[1] > .55 and ab else mz(F2, F0, min(1, max(0, .35 + .5*u - .25*n[1]))), jit=.045)
    if not ab: return
    bor = [(sg*x, y, z) for sg, L in ((1, ((.186, -.224, .060), (.182, -.222, .180), (.162, -.226, .290), (.134, -.226, .380), (.100, -.222, .448), (.052, -.216, .482))),) for x, y, z in L]; bor = bor + [(0, -.214, .490)] + [(-x, y, z) for x, y, z in bor[::-1]]; m.tubo([h_(*q) for q in bor], [.0125]*len(bor), U1, 'Piel', n=6, jit=.03)
    for sg in (1, -1): diente(m, h_(sg*.074, -.228, .440), V(sg*.10, 1, .10), .088, .0215); [diente(m, h_(sg*x, -.226, z), V(0, 1, .05), L, r) for x, z, L, r in ((.016, .470, .034, .0135), (.043, .464, .038, .0140))]; [diente(m, h_(sg*x, -.232, z), V(0, 1, 0), .036, .019) for x, z in ((.120, .350), (.140, .275))]
    L = [(0, V(0, -.232, .080)), (.22, V(0, -.206, .190)), (.45, V(0, -.198, .320)), (.66, V(.004, -.204, .420)), (1, V(.006, -.224, .474))] if bo != 'feliz' else [(0, V(0, -.232, .080)), (.18, V(0, -.204, .200)), (.36, V(.004, -.190, .340)), (.54, V(.014, -.190, .455)), (.68, V(.026, -.226, .540)), (.84, V(.036, -.310, .572)), (1, V(.040, -.392, .566))]
    K = 11; an = lambda t: float(np.interp(t, (0, .2, .5, .75, .92, 1), (.070, .092, .096, .094, .066, .020))); g = lambda t: .024*(1 - .35*t); secs = []
    for i in range(K):
        t = i/(K - 1); c = curva(L, t); d = uni(curva(L, min(1, t + .04)) - curva(L, max(0, t - .04))); N = uni(np.cross(d, X)); N = N if N[1] > -.2 and (N[1] > 0 or N[2] > 0) else -N; c = h_(*c); w = an(t); secs.append(np.array([c + X*w*x + N*(g(t)*h - .012*(1 - abs(x))*(h > 0)*(abs(x) < .3)) for x, h in ((-1, 0), (-.72, .85), (-.30, 1), (0, .72), (.30, 1), (.72, .85), (1, 0), (.6, -.7), (0, -.9), (-.6, -.7))]))
    m.loft(secs, lambda u, k, c, n: mz(LENGUA2, LENGUA, min(1, .25 + .95*u)) if k not in (2, 3) else LENGUA2, 'Piel', jit=.03)

def trufa(m):
    """La nariz: grande, negra y húmeda."""
    m.pieza('Nariz', h_(0, -.050, .500), 'Cabeza'); per = ((.034, .046), (.066, .036), (.082, .008), (.070, -.022), (.040, -.036), (.014, -.052), (-.014, -.052), (-.040, -.036), (-.070, -.022), (-.082, .008), (-.066, .036), (-.034, .046))
    q = lambda z, k, dy=0.0, ky=1.0: np.array([h_(x*k, -.052 + y*k*ky + dy, z - .10*max(0, y)*k) for x, y in per])
    m.loft([q(.486, 1.04), q(.530, 1.04), q(.566, .92, .002), q(.584, .62, .006), q(.590, .26, .010)], lambda u, k, c, n: mz(U1, U0, min(1, max(0, .10 + .75*n[1]))), 'Trufa', jit=.03)
    for sg in (1, -1): m.tubo([h_(sg*.026, -.066, .586), h_(sg*.046, -.056, .574), h_(sg*.066, -.040, .548)], [.0085, .0125, .0070], U2, 'Piel', n=6, aplana=.7)
    m.gema(h_(-.030, -.016, .574), uni(V(-.25, .75, .62)), .017, .005, mz(N2, U0, .10), 'Brillo', n=7, aplana=.5); m.gema(h_(.028, -.014, .574), uni(V(.25, .75, .62)), .008, .003, N2, 'Brillo', n=6, aplana=.6)
    m.tubo([h_(0, -.098, .574), h_(0, -.130, .556), h_(0, -.190, .536)], [.0090, .0085, .0075], U2, 'Piel', n=5)

EJE_OJO = {}
ESTILO = 'grande'                                               # qué ojos lleva: uno de mastin_tibetano_ojos.BOTON, o 'miel' (los del primer boceto)
def ojo(m, sg):
    """Ojo de mastín: hondo, color miel, con la punta de afuera caída y el párpado pesado. El iris se mueve con la pupila."""
    if ESTILO != 'miel': import mastin_tibetano_ojos as OJ; return OJ.ojo(m, sg)
    l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*25, 9); n = uni(V(sg*.30, .02, 1)); R = .154; c = p + n*.012 - n*(R - .034); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); an = GESTO.get('pupila', 13.0); mi = GESTO.get('mirada', (0, 0))
    def tapa(ang, r, col, mat, off=(0, 0), ex=1.0, ey=1.0, n_=20, anillos=(1, .66, .30), jit=.01, corte=None):
        def q(f):
            o = []
            for k in range(n_):
                a = 2*math.pi*(k + .5)/n_; x, y = math.cos(a)*ex*ang*f + off[0], math.sin(a)*ey*ang*f + off[1]
                if corte: x, y = corte(x, y)
                x, y = math.radians(x), math.radians(y); o.append(c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r)
            return np.array(o)
        m.loft([q(f) for f in anillos], col, mat, (False, True), jit, .0)
    def forma(k): return lambda x, y: (x, max(-27*k*math.sqrt(max(0, 1 - (x/(39*k))**2))**.85 - x*sg*.10, min(y, 27*k*math.sqrt(max(0, 1 - (x/(39*k))**2))**.75 - x*sg*.12)))
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(43, R + .004, U2, 'Pelo', anillos=(1, .9), corte=forma(1.18)); tapa(38, R + .009, C0, 'Ojo', corte=forma(1.0))
    m.pieza('Pupila' + l, c, 'Cabeza'); o = (-sg*2.0 + mi[0], .5 + mi[1]); tapa(26.5, R + .0110, U1, 'Pelo', o, corte=forma(.985)); tapa(24, R + .0125, V(1, 1, 1), 'Iris', o, corte=forma(.97)); tapa(21, R + .0145, V(1, 1, 1), 'IrisMedio', (o[0], o[1] - 2.0), ey=.90, corte=forma(.955)); tapa(15, R + .0165, V(1, 1, 1), 'IrisLuz', (o[0], o[1] - 6.5), ex=1.12, ey=.72, corte=forma(.93))
    tapa(an, R + .0195, U2, 'Pelo', o, anillos=(1, .6), n_=16); tapa(5.6, R + .0245, C0, 'Brillo', (o[0] + 9.0, o[1] + 10.5), n_=9, anillos=(1, .5)); tapa(2.6, R + .0245, C0, 'Brillo', (o[0] - 8.5, o[1] - 8.0), n_=7, anillos=(1, .5))
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .021; filas = []
    for e, k0 in ((33, 1.018), (37, 1.022), (44, 1.006), (55, .998), (68, .982), (83, .950), (99, .905), (113, .80), (129, .54)):
        f = []
        for x, k1 in ((-64, .70), (-56, .90), (-46, 1), (-34, 1), (-23, 1), (-11, 1), (0, 1), (11, 1), (23, 1), (34, 1), (46, 1), (56, .90), (64, .70)): xx = math.radians(x); y = math.radians(e - (.0046*x*x if e < 46 else .002*x*x) - x*sg*(.15 if e < 40 else .12 if e < 50 else .05)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .009, lambda uu, v, cc, nor: U1 if uu < .15 else (P2 if uu < .30 else P3), jit=.05)
    # el párpado de abajo: una bolsa que le cuelga un poco
    m.en('Cabeza'); q = []; q2 = []
    for x in np.linspace(-38, 38, 11): y = -28.5*math.sqrt(max(0, 1 - (x/46)**2)) - x*sg*.12; f = lambda xx, yy: s*math.sin(math.radians(xx))*math.cos(math.radians(yy)) + n*math.cos(math.radians(xx))*math.cos(math.radians(yy)) + u*math.sin(math.radians(yy)); d = f(x, y); q.append((c + d*(R + .006), d)); d = f(x*1.04, y*1.16 - 2.5); q2.append(c + d*(R + .002))
    m.trazo(q[1:-1], .0125, .014, U1, 'Piel', lambda w: .16 + .90*math.sin(math.pi*w)); m.tubo(q2, [.008, .013, .017, .020, .022, .023, .022, .020, .017, .013, .008], lambda uu, k, cc, nn: mz(P3, F3, .45 + .3*nn[1]), 'Pelo', n=6)

def cerrados(m, sg, contento=True):
    """Los ojos cerrados: de contento (^ ^) o de sueño (u u)."""
    if ESTILO != 'miel': import mastin_tibetano_ojos as OJ; return OJ.cerrados(m, sg, contento)
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; m.en('Cabeza')
    for k in ('Ojo', 'Pupila', 'Parpado'): m.piezas[k + l]['caras'] = []
    di = lambda x, y: s*math.sin(math.radians(x))*math.cos(math.radians(y)) + n*math.cos(math.radians(x))*math.cos(math.radians(y)) + u*math.sin(math.radians(y)); tela(m, [[(c + di(x, y)*(R + .012), di(x, y)) for x in np.linspace(-44, 44, 11)] for y in np.linspace(37, -34, 8)], .005, lambda uu, v, cc, nn: mz(P3, F2, min(1, max(0, uu*1.5 - .35))), jit=.05)
    L = ((-37, -13), (-28, -2), (-15, 7), (0, 11), (15, 7), (28, -2), (37, -13)) if contento else ((-37, 0), (-28, -10), (-15, -17), (0, -20), (15, -17), (28, -10), (37, 0)); m.tubo([c + di(x, y - x*sg*.10)*(R + .023) for x, y in L], [.009, .015, .0190, .0200, .0190, .015, .009], U2, 'Pelo', n=6, jit=0)

def mancha(m, sg):
    """Las manchas de fuego de la frente le hacen de cejas: dos botones de pelo que suben, bajan y se fruncen. Con eso dice casi todo."""
    l = 'D' if sg > 0 else 'I'; p, nn = en_cara(m, sg*23, 37 if ESTILO == 'miel' else 37.5); m.pieza('Ceja' + l, p, 'Cabeza'); a = uni(X*sg - nn*np.dot(X*sg, nn)); b = np.cross(nn, a)*sg; b = b if b[1] > 0 else -b
    m.loft([ovalo(p + nn*h - b*.004, a, b, .070*k, .046*k, n=12, p=2.1, fase=.5) for h, k in ((-.012, 1.0), (.012, 1.0), (.028, .80), (.037, .42))], lambda u, k, c, n: mz(F2, F1, .5 + .4*n[1]), jit=.04); az = random.Random(15 + sg)
    for j, (dy, L, w, nn_) in enumerate(((-.014, .098, .034, 3), (.018, .092, .034, 3))):
        for i in range(nn_): t = (i - (nn_ - 1)/2)/((nn_ - 1)/2) + (.18 if j else -.12); q = p + a*(t*.038 - .012) + b*dy + nn*(.030 - .012*abs(t)); m.mechon(q, uni(a*(.75 + .25*t) + b*(.22 + .40*j) + nn*.10), L*az.uniform(.90, 1.10), w, .013, F1 if (i + j) % 2 else F2, F0, arriba=nn, dobla=-nn*.30, quilla=.4, perfil=MECHA)

def arrugas(m):
    """La piel le sobra: el surco del entrecejo, los pliegues sobre las manchas y el que va del ojo a la comisura."""
    m.en('Cabeza')
    def ra(L, w, col=P6, alto=.010, pf=lambda u: .25 + .85*math.sin(math.pi*min(1, .10 + .82*u))): q = [en_cara(m, a, e) for a, e in linea(L, n=4)]; m.trazo(q, w, alto, col, 'Pelo', pf)
    ra([(0, 31), (0, 42), (0, 54)], .0125)
    for sg in (1, -1): ra([(sg*6, 30), (sg*8, 40), (sg*14, 50), (sg*24, 57)], .0115); ra([(sg*7, 52), (sg*14, 60), (sg*26, 66)], .0100)

RAIZ = ((0, .10), (.08, .46), (.22, .92), (.40, 1.0), (.60, .84), (.78, .56), (.91, .26), (1, 0))      # mechón que nace angosto: para donde la raíz queda a la vista
OREJA_C = [(0, V(.262, .176, .016)), (.12, V(.328, .222, .046)), (.28, V(.396, .196, .092)), (.50, V(.440, .086, .138)), (.72, V(.458, -.036, .168)), (.90, V(.464, -.138, .188)), (1, V(.467, -.194, .197))]      # por dónde corre, de la base a la punta
def oreja(m, sg):
    """Triangular, gruesa y caída hacia adelante, de terciopelo oscuro con el canto canela: se tiene que leer de una mirada sobre la melena. Fleco solo en la mitad de abajo. La
    derecha tiene una muesca."""
    l = 'D' if sg > 0 else 'I'; b = h_(sg*.300, .196, .010); m.pieza('Oreja' + l, b, 'Cabeza'); az = random.Random(33 + sg)
    C_ = OREJA_C; an = lambda t: float(np.interp(t, (0, .10, .24, .42, .62, .82, .94, 1), (.080, .112, .130, .122, .094, .054, .023, .004)))
    ce = lambda t: h_(*(curva(C_, t)*V(sg, 1, 1))); mu = lambda t, x: 1 - (.56*max(0, 1 - abs(t - .655)/.058) if sg < 0 and x*sg > .5 else 0)
    def ejes(t): d = uni(ce(min(1, t + .03)) - ce(max(0, t - .03))); N = uni(V(sg*.60, .30*(1 - t), .80)); N = uni(N - d*np.dot(N, d)); return d, np.cross(d, N), N
    ts = (0, .06, .13, .21, .30, .40, .50, .58, .62, .655, .69, .73, .80, .87, .94, 1.0); K = 11; xs = np.linspace(-1, 1, K); se = []; bo = lambda x: 1 - .80*x*x - (.10*math.cos(x*9.4) if abs(x) < .5 else 0)
    for t in ts: d, W, N = ejes(t); w = an(t); g = .046*(1 - .50*t); se.append(np.array([ce(t) + W*w*x*mu(t, x) + N*g*bo(x) for x in xs] + [ce(t) + W*w*x*mu(t, x) - N*g*(.40 - .30*x*x) for x in xs[::-1][1:-1]]))
    m.loft(se, lambda u, k, c, n: (P1 if k in (0, 9) else mz(P6, P5, min(1, max(0, .20 + .7*n[1] + .75*u)))) if k < 10 else P6, jit=.05)
    d, W, N = ejes(.93)
    for x, L, w, u0, c0, c1 in ((-.50, .120, .017, .90, P4, P1), (.50, .125, .017, .90, P4, P1), (0, .165, .023, .87, P5, P1)):         # el pincel de la punta: pelo largo que sigue la línea de la oreja
        d, W, N = ejes(u0); guedeja(m, ce(u0) + W*an(u0)*x*.62 + N*.004, uni(d + W*x*.10 + N*.10), uni(d*1.0 - W*x*.22 - Y*.35), N, L*az.uniform(.94, 1.06), w, .012, c0, c1, perfil=RAIZ, ese=.16, jit_p=.04)
    for x, L, a, c in ((-.62, .15, P5, P2), (.0, .17, P4, P1), (.60, .15, P5, P2)): d, W, N = ejes(.04); guedeja(m, ce(.01) + W*.084*x + N*.004, uni(d*.9 + N*.20 + Y*.10), uni(d*1.0 + W*x*.25 - Y*.9), N, L, .044, .016, a, c, ese=.12)      # tres mechones que le nacen en la base
    return b

def bigotes(m):
    """Pocos, cortos y negros, de perro: cuatro por lado, cada uno con su punto."""
    m.en('Cabeza')
    for sg in (1, -1):
        for i, (x, y, dx, dy, L) in enumerate(((.158, -.122, 1, .02, .110), (.182, -.158, 1, -.12, .130), (.158, -.192, 1, -.26, .120), (.186, -.216, 1, -.42, .100))):
            q = m.pegar(['Cabeza'], [h_(sg*x, y, 1.0)], [V(0, 0, -1)])[0]
            if q: p, n = q; m.gema(p + n*.001, n, .0090, .004, F4, 'Pelo', n=6); d = uni(V(sg*dx, dy, .22)); m.tubo([p + d*L*t + V(0, -.20, -.34)*L*t*t for t in np.linspace(0, 1, 6)], [.0038*(1 - t)**.6 + .0004 for t in np.linspace(0, 1, 6)], U1, 'Pelo', n=4, jit=0)

def pelusa(m):
    """El pelo de la cara nace en la nariz y corre hacia atrás. Adelante, entre los ojos y el hocico, va la piel limpia: ahí se lee la expresión. Los mechones empiezan detrás
    del ojo, cortos y pegados, y se alargan hasta entrar en la melena; llevan el color de su zona, fuego en la mejilla y chocolate arriba."""
    m.en('Cabeza'); az = random.Random(52); foco = h_(0, -.050, .500)
    for sg in (1, -1): m.trazo([q for q in (en_cara(m, sg*a, e) for a, e in linea([(43.5, 9.0) if ESTILO == 'miel' else (38.5, 10.0), (49 if ESTILO == 'miel' else 45, 6.8), (56, 4.8), (64, 6.4)], n=5)) if q], .0160, .014, P6, 'Pelo', lambda w: 1.0 - .90*w)      # la raya negra que le sale del ojo, hacia abajo: mirada de bueno
    def mata(q, L, w, g, a, b, abre=.17, sube=0.0):
        if q is None: return
        p, n = q; d = p - foco; d = uni(d - n*np.dot(d, n) + Y*sube); r = m.pegar(['Cabeza'], [p + d*L*.72 + n*.30], [-n])[0]; d = uni(r[0] + n*.010 - p) if r is not None and np.linalg.norm(r[0] - p) < L*1.3 else d; la = np.cross(n, d)
        m.mechon(p - n*min(.012, g*.42) - d*.018, uni(d + n*abre + la*az.uniform(-.12, .12)), L*az.uniform(.90, 1.12), w, g, a, b, arriba=n, dobla=-n*.18, quilla=.4, perfil=MECHA, jit_p=.06)
    Q = []
    for j, e in enumerate((40, 27, 14, -12, -25, -38, -50)):
        for i in range(1 if e < 0 else 0, 4): Q.append((j, i, 66 + 13*i + (6.5 if j % 2 else 0) - (8 if e < -20 else 0), e, .125 + .022*i, .038 + .004*i))
    pega = [[en_cara(m, sg*q[2], q[3]) for sg in (1, -1)] for q in Q]                                                    # primero la piel de todos: si no, cada fila se apoya en la anterior
    for (j, i, a, e, L, w), dos_ in zip(Q, pega):
        for q in dos_:
            if q is None: continue
            f = fuego(q[0] - HC); k = (i + j) % 3 == 0; mata(q, L, w, .019, mz(P5 if k else P4, F4 if k else F3, f), mz(P2 if k else P1, F2 if k else F1, f))
    for sg in (1, -1):                                                                                                  # el lunar de la mejilla, con sus dos pelos: los perros lo tienen de verdad
        q = en_cara(m, sg*51, -13)
        if q: p, n = q; m.gema(p + n*.001, n, .0130, .006, P5, 'Pelo', n=7); [m.tubo([p + uni(V(sg*.9, y, .25) + n*.4)*.075*t + V(0, -.012, -.020)*t*t for t in np.linspace(0, 1, 5)], [.0034*(1 - t)**.6 + .0004 for t in np.linspace(0, 1, 5)], U1, 'Pelo', n=4, jit=0) for y in (.10, -.45)]
    P_ = [(i, sg, en_cara(m, sg*a, e), L) for i, (a, e, L) in enumerate(((84, 34, .22), (86, 20, .24), (86, 6, .26), (84, -8, .27), (80, -21, .27), (73, -33, .26), (63, -43, .23), (52, -50, .19))) for sg in (1, -1)]      # la patilla: detrás de la oreja, de la sien a la garganta, le enmarca la cara
    for i, sg, q, L in P_:
        if q is None: continue
        p, n = q; f = fuego(p - HC) if i < 4 else 1.0; guedeja(m, p - n*.020, uni(n*.75 + V(sg*.15, -.55 + .10*i, -.25)), uni(V(sg*(.40 - .05*i), -1, -.42 + .03*i) + n*.12), n, L*az.uniform(.94, 1.08), .050, .026, mz(P5 if i % 2 else P4, F4 if i % 2 else F3, f), mz(P1 if i % 2 else P0, F1 if i % 2 else F0, f), ese=.20, jit_p=.05)
    T_ = [(a, e, sg, en_cara(m, sg*a, e)) for a, e in ((47, 47), (60, 46), (38, 60), (56, 62)) for sg in (1, -1)]          # la sien
    for i, (a, e, sg, q) in enumerate(T_): mata(q, .125, .040, .018, P5 if i//2 % 2 else P4, P2 if i//2 % 2 else P1, sube=.05)

def barba(m):
    """La barbita del mentón: un solo pincel, corto y en punta, que cae del medio."""
    m.en('Mandibula'); az = random.Random(12)
    for x, z, L, w, a, b, abre_ in ((-.046, .395, .125, .030, F3, F1, -.34), (.046, .395, .130, .030, F3, F1, .34), (-.024, .412, .160, .034, F3, F0, -.14), (.024, .412, .155, .034, F2, F0, .14), (0, .428, .185, .038, F2, F0, 0)): guedeja(m, h_(x, -.276, z), uni(V(abre_*.7, -.80, .50)), uni(V(-abre_*.55, -1, -.16)), Z + X*x*3, L, w, .024, a, b, ese=.20, jit_p=.04)


# ------------------------------------------------------------------------------ cuerpo de tanque
#          y      z     lado  adelante atrás
TRONCO = [(.900, -.005, .344, .290, .272), (.980, .000, .364, .316, .282), (1.080, .008, .396, .340, .300), (1.180, .012, .424, .344, .312), (1.280, .010, .436, .328, .312), (1.370, .006, .408, .288, .292), (1.450, .010, .328, .230, .246), (1.520, .016, .244, .186, .204)]
CADERA = [(.630, -.010, .130, .130, .130), (.685, -.010, .268, .232, .240), (.770, -.010, .342, .284, .284), (.860, -.008, .348, .288, .278), (.960, -.005, .338, .284, .268)]
P_T, P_C = tabla(TRONCO), tabla(CADERA)
en_tronco = superficie(lambda g, y: P_T(g, y), lambda g, y: P_T.eje(y)); en_cadera = superficie(lambda g, y: P_C(g, y), lambda g, y: P_C.eje(y))
ESC_T = (math.radians(1)*.38, 1.0)
HOMBRO, CODO, MUNECA = V(.462, 1.372, -.005), V(.690, 1.108, -.060), V(.842, .832, .075)
INGLE, RODILLA, TOBILLO, PLANTA = V(.196, .760, -.010), V(.264, .462, .060), V(.276, .172, -.035), V(.280, .045, .125)
EJES_MANO = {}
def dos(a, b): return lambda j, i: (mz(a[0], a[1], ((i*7 + j*3) % 5)/4), mz(b[0], b[1], ((i*3 + j*5) % 4)/3))
CHOCO, CHOCO2, CANELA = dos((P4, P3), (P2, P1)), dos((P5, P4), (P3, P2)), dos((P3, P2), (P1, P0))
FUEGO = dos((F3, F2), (F1, F0))

def cuerpo(m, desnudo=False):
    m.pieza(NOMBRE, (0, 0, 0)); acol = lambda u, k, c, n: mz(L3, P5, .5) if not desnudo else P4
    m.pieza('Cadera', (0, .790, -.010), NOMBRE); anillos(CADERA, m, acol, n=24, jit=.05); m.pieza('Torso', (0, .930, -.005), 'Cadera'); anillos([q for q in TRONCO if q[0] < 1.20], m, acol, n=24, jit=.05); m.pieza('Pecho', (0, 1.180, .010), 'Torso'); anillos([q for q in TRONCO if q[0] > 1.15], m, acol, n=24, jit=.05)

RB = lambda t: float(np.interp(t, (-.05, .12, .40, .70, .92, 1.05), (.140, .164, .156, .130, .116, .112)))
RA = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .90, 1.02), (.112, .132, .136, .116, .096, .092)))
def brazo(m, sg, desnudo=False):
    l = 'D' if sg > 0 else 'I'; H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W - C)
    m.pieza('Hombro' + l, (sg*.180, 1.390, .000), 'Torso'); m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=12, fase=.5) for x, y, z, a, b in ((.200, 1.350, .000, .115, .150), (.330, 1.362, .000, .150, .176), (.455, 1.362, -.005, .160, .172), (.545, 1.322, -.010, .112, .126))], P4, jit=.05)
    m.pieza('Brazo' + l, H, 'Hombro' + l); m.hueso(H - d*.02, C + d*.012, [(t, RB(t)*.90, RB(t)*.97, RB(t)*.93) for t in (0, .12, .40, .70, .92, 1)], P4, n=12, jit=.05)
    m.pieza('Antebrazo' + l, C, 'Brazo' + l); m.hueso(C - e*.02, W + e*.010, [(t, RA(t)*.93, RA(t)*.97, RA(t)*.93) for t in (0, .10, .34, .66, .90, 1)], lambda u, k, c, n: P4 if u < .45 else F3, n=12, jit=.05)
    mano(m, sg, W, e)

KM = 1.17                                                      # manos grandes: un sexto más que las del Maine Coon
AGARRE = lambda W, d, n: W + (d*.098 + n*.074)*KM
def mano(m, sg, W, d):
    """Manaza de perro: palma ancha color fuego, almohadillas oscuras y uñas negras que no se esconden."""
    l = 'D' if sg > 0 else 'I'; n = uni(-X*sg - d*np.dot(-X*sg, d)); s = np.cross(n, d)*sg; EJES_MANO[l] = (d, n, s); az = random.Random(60 + sg); k = KM; c0, c1, c2 = F1, F0, F2; PAD, PAD2 = mz(U1, U0, .35), mz(U1, U0, .85)
    m.pieza('Mano' + l, W, 'Antebrazo' + l); b = lambda t, hs, hn, f=.45: biselada(W + d*t*k, s, n, hs*k, hn*k, f); m.loft([b(-.030, .070, .066), b(.012, .084, .070), b(.062, .100, .073), b(.108, .104, .065), b(.132, .088, .048)], lambda u, q, c, nn: mz(c0, c2, .5) if np.dot(nn, n) > .3 else mz(c0, c1, .3), jit=.045)
    for x, t, r, r2, h in ((0, .048, .050, .040, .064), (.036, .026, .032, .028, .061), (-.036, .026, .032, .028, .061), (.056, .101, .027, .025, .059), (0, .110, .028, .026, .059), (-.056, .101, .027, .025, .059)): m.loft([ovalo(W + (d*t + s*x + n*(h + dh))*k, s, d, r*f*k, r2*f*k, n=10, p=2.1, fase=.5) for dh, f in ((-.012, 1), (.006, 1), (.014, .80), (.018, .40))], lambda u, k_, c, nn: PAD2 if u < .5 else mz(PAD2, U0, .6), 'Piel', jit=.03)      # las almohadillas
    for i in range(10):                                                                                                 # la vuelta de la muñeca: calza con los guantes del antebrazo
        a_ = 2*math.pi*(i + .5)/10; e = s*math.cos(a_) + n*math.sin(a_); pal = max(0.0, float(np.dot(e, n))); guedeja(m, W - d*.034*k + e*.052*k, uni(d*.75 + e*.60), uni(d + e*.10), e, (.112 - .034*pal)*k*az.uniform(.94, 1.08), .036*k, .019*k, F3 if i % 2 else F2, F0 if i % 2 else F1, ese=.14, jit_p=.04)
    for j, t in enumerate((-.034, .008, .054)):
        for i in range(4 + j % 2): m.mechon(W + (d*t + s*(.046*(i - (3 + j % 2)/2)) - n*(.058 - .004*j))*k, uni(d - n*.26 + s*az.uniform(-.12, .12)), .118*k, .037*k, .019*k, F3 if (i + j) % 2 else c2, c1 if (i + j) % 3 else c0, arriba=-n, dobla=n*.18, quilla=.35, perfil=MECHA)
    raya_ = lambda p, dd, L, r: m.mechon(p + dd*L*.16 - uni(n - dd*np.dot(n, dd))*r*.97, dd, L*.92, r*.25, .007, P4, P6, arriba=-uni(n - dd*np.dot(n, dd)), quilla=.1, perfil=((0, .15), (.35, 1), (.85, .95), (1, .55)), jit=.02, jit_p=.02)
    A = W + d*.118*k; m.pieza('Dedos' + l, A, 'Mano' + l); cu = math.radians(14)
    def tramo(p, a, L, r0, r1, tapas=(True, True)):
        dd = uni(d*math.cos(a) + n*math.sin(a)); nn = uni(np.cross(s, dd)); m.loft([ovalo(p + dd*L*t, s, nn, (r0*(1 - t) + r1*t if 0 < t < 1 else (r0 if t == 0 else r1)*.84), (r0*(1 - t) + r1*t)*(.95 if 0 < t < 1 else .80), n=10, p=2.2, fase=.5) for t in (0, .22, .78, 1)], lambda u, q_, c, q: mz(c0, c1, .4) if np.dot(q, n) < .2 else mz(c2, PAD2, .55), 'Pelo', tapas, jit=.04); return p + dd*L
    fin = []
    for q, L, r in ((.070, .076, .0400), (0, .086, .0425), (-.070, .074, .0390)): tramo(A + (s*q - d*.018)*k, cu*.4, .046*k, r*1.14*k, r*1.10*k); fin.append((tramo(A + s*q*k, cu, L*k, r*k, r*.98*k), r*k)); raya_(A + s*q*k, uni(d*math.cos(cu) + n*math.sin(cu)), L*k, r*k)
    B = A + uni(d*math.cos(cu) + n*math.sin(cu))*.078*k; m.pieza('Puntas' + l, B, 'Dedos' + l)
    for p, r in fin: e = tramo(p - d*.005, cu*2.6, .056*k, r*1.0, r*.90); dd = uni(d*math.cos(cu*2.6) + n*math.sin(cu*2.6)); nd = uni(np.cross(s, dd)); m.loft([ovalo(e - dd*.030*k + nd*r*(.80 + h), s, dd, r*.66*f, r*.60*f, n=8, p=2.1, fase=.5) for h, f in ((-.20, 1), (.16, .92), (.30, .45))], PAD2, 'Piel', jit=.04); m.mechon(e - dd*.016, dd, .062, r*.44, r*.54, U1, U0, arriba=uni(np.cross(s, dd))*-1, dobla=n*.50, quilla=1.0, mat='Piel', perfil=((0, .85), (.25, 1), (.65, .66), (1, 0)), jit_p=.02)
    T = W + (s*.074 + d*.030 + n*.018)*k; m.pieza('Pulgar' + l, T, 'Mano' + l); td = uni(s*.62 + d*.62 + n*.42); tn = uni(np.cross(td, np.cross(n, td))); ts = np.cross(td, tn); q = lambda t, r: ovalo(T + td*t*k, ts, tn, r*k, r*k, n=10, p=2.2, fase=.5)
    m.loft([q(-.018, .036), q(.006, .046), q(.050, .044), q(.094, .039), q(.112, .028)], lambda u, k_, c, nn: mz(c0, c1, .4) if k_ % 2 else c0, jit=.04); m.mechon(T + td*.098*k, td, .058, .019, .022, U1, U0, arriba=-tn, dobla=tn*.5, quilla=1.0, mat='Piel', perfil=((0, .85), (.25, 1), (.65, .66), (1, 0)), jit_p=.02)

RM = lambda t: float(np.interp(t, (-.08, .10, .40, .72, .92, 1.05), (.168, .198, .190, .158, .134, .124)))
RC = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .92, 1.04), (.122, .136, .130, .112, .102, .100)))
def pierna(m, sg, desnudo=False):
    l = 'D' if sg > 0 else 'I'; az = random.Random(80 + sg); H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R)
    m.pieza('Muslo' + l, H, 'Cadera'); m.hueso(H - d*.03, R + d*.015, [(t, RM(t)*.90, RM(t)*.95, RM(t)*1.0) for t in (0, .10, .40, .72, .92, 1)], P4, n=13, jit=.05)
    m.pieza('Canilla' + l, R, 'Muslo' + l); m.hueso(R - e*.02, K + e*.01, [(t, RC(t)*.92, RC(t)*.96, RC(t)*1.02) for t in (0, .10, .34, .66, .92, 1)], (lambda u, k, c, n: P4 if u < .40 else F3) if desnudo else mz(L3, P5, .4), n=12, jit=.05)
    fr = V(0, .1, 1); fc = alrededor(R, K, fr, lambda g, t: RC(max(-.05, t))); pie_(m, sg, l, K, az, desnudo); return fc, fr, R, K, e

def pie_(m, sg, l, K, az, desnudo):
    """Pata ancha de montaña: cuatro dedos gordos color fuego con uñas negras, que siempre se ven."""
    m.pieza('Pie' + l, K, 'Canilla' + l); x = K[0]; bo = lambda z, y, a, b, q_: ovalo(V(x + sg*.004, y, z), X, Y, a, b, q_, n=13, p=2.5, fase=.5); PAD2 = mz(U1, U0, .85)
    m.loft([ovalo(V(x, y, z), X, Z, a, b, n=12, p=2.2, fase=.5) for y, z, a, b in ((.225, -.032, .098, .106), (.165, -.026, .106, .118), (.105, -.008, .114, .134))], F2, jit=.04); m.loft([bo(-.160, .072, .068, .050, .062), bo(-.128, .082, .106, .074, .072), bo(-.034, .092, .128, .092, .082), bo(.070, .086, .142, .080, .076), bo(.146, .074, .148, .062, .062)], lambda u, k, c, n: mz(F2, F1, .55) if n[1] < -.5 else mz(F2, F1, .4), jit=.045)
    G = V(PLANTA[0]*sg, .045, PLANTA[2]); m.pieza('Garra' + l, V(G[0], .050, .140), 'Pie' + l)
    for dx, L, r, ab in ((-.112, .112, .0530, -.26), (-.039, .146, .0575, -.08), (.039, .146, .0575, .08), (.112, .112, .0530, .26)):
        dr = uni(V(ab, 0, 1)); la = uni(np.cross(Y, dr)); b = V(G[0] + dx, .056, .130); q = lambda t, y, w, k: ovalo(b + dr*t*L + Y*y, la, Y, r*w, r*k, r*k*.95, n=10, p=2.3, fase=.5)
        m.loft([q(-.10, .007, .92, .95), q(.20, .014, 1.0, 1.12), q(.55, .009, 1.04, 1.04), q(.82, .000, .96, .92), q(1.0, -.010, .66, .62)], lambda u, k, cc, n: (PAD2 if .30 < u < .92 else F1) if n[1] < -.6 else mz(F1, F0, .4 + .6*max(0, n[1])), jit=.04)
        m.mechon(b + dr*L*.90 + Y*.004, uni(dr - Y*.24), .070, r*.32, r*.42, U1, U0, arriba=Y, dobla=-Y*.42, quilla=1.0, mat='Piel', perfil=((0, .85), (.25, 1), (.65, .66), (1, 0)), jit_p=.02)
        yt = lambda t: float(np.interp(t, (.20, .55, .82, 1.0), (.014 + r*1.12, .009 + r*1.04, r*.92, -.010 + r*.62))); m.tubo([b + dr*t*L + Y*(yt(t) - .0015) for t in (.36, .48, .60, .72, .84)], [.0035, .0100, .0125, .0110, .0050], P6, 'Pelo', n=6, aplana=.42, jit=.02)      # la raya negra del dedo, de mastín negro y fuego
        for a_, Lm in ((-.52, .070), (.52, .074)): m.mechon(b + dr*L*.22 + la*a_*r + Y*.046, uni(dr + Y*.22 + la*a_*.5), Lm, .021, .012, F2, F0, arriba=Y, dobla=-Y*.5, quilla=.4)


# ------------------------------------------------------------------------------ en su pose: lo rígido lo acomoda el esqueleto
from bipedo import Bipedo, posturas
from raton_ladron_huesos import pie, mano as man
BASE = dict(cadera=(0, -.020, 0), giro=(2, 0, 0), torso=(3, 0, 0), cabeza=(0, 0, 0), parpadoD=.16, parpadoI=.16, cenoD=0, cenoI=0, respira=.4, pieD=pie(.020, 0, .020, 0, 14), pieI=pie(-.020, 0, -.020, 0, -16), manoD=man((.760, .830, .140), (-.3, .3, .9), (.12, -.98, .15), .30), manoI=man((-.760, .830, .140), (.3, .3, .9), (-.12, -.98, .15), .30))
con, mas, claves = posturas(BASE, {})

class Pose:
    """El cuerpo ya resuelto: dónde quedó cada pieza. mundo(pieza, punto del reposo) y giro(pieza, dirección) sirven para lo que se hace en el lugar."""
    def __init__(s, m, p):
        e = Bipedo(m, NOMBRE, EJES_MANO, EJE_OJO, centro=(0, .80, 0), planta=(0, *(PLANTA - TOBILLO)[1:]), parpado=60, extras=s._extras, rodillas=.24, lado='I'); s.e, s.p, s.P = e, p, e.P; s.o, s.W, s.pos = e.resolver(p)
        for n in m.orden:
            if n not in s.W: pa = m.piezas[n]['padre']; s.W[n] = s.W[pa]; s.pos[n] = s.pos[pa] + s.W[pa] @ (s.P[n] - s.P[pa])
            R, x, k, P = s.W[n], s.pos[n], np.ones(3)*np.asarray(s.o.get(n, {}).get('s', 1.0), float), s.P[n]
            for f in m.piezas[n]['caras']: f[0] = x + ((f[0] - P)*k) @ R.T; f[1] = uni(R @ (f[1]/k))
        for n in m.orden: m.piezas[n]['pivote'] = np.zeros(3); m.piezas[n]['padre'] = None
    @staticmethod
    def _extras(e, p, poner, o, W, pos):
        for l, sg in (('D', 1), ('I', -1)):                                                                            # las hombreras acompañan a medias al brazo
            d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az_ = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); poner('Hombrera' + l, ry(math.radians(-sg*.30*az_)) @ rz(sg*math.radians(max(-16, min(30, .45*(el + 48))))))
        for l, sg in (('D', 1), ('I', -1)): c, n, la, _, _ = e.ojos[l]; ce, up, pa_ = float(p['ceno' + l][0]), float(p['ceja' + l][0]), float(p['parpado' + l][0]); poner('Ceja' + l, eje_giro(n, math.radians(sg*ce*1.15)) @ eje_giro(la, math.radians(-90*up + 13*max(-.6, pa_ - .25))), n*(.14*max(0, up) + .0016*abs(ce)))
        Mu = {l: W['Cadera'].T @ uni(pos['Canilla' + l] - pos['Muslo' + l]) for l in 'DI'}                              # los faldones se levantan con el muslo que tienen debajo
        for n in [n for n in e.m.orden if n.startswith('Faldon')]:
            d = uni((e.P[n] - e.P['Cadera'])*V(1, 0, 1)); l = 'D' if d[0] > 0 else 'I'; q = Mu[l] if abs(d[0]) > .05 else (Mu['D'] if Mu['D'][2] > Mu['I'][2] else Mu['I']); an = math.atan2(max(-.2, float(np.dot(q, d))), -q[1]); poner(n, eje_giro(cruz(Y, d), -max(0, an - (.10 if abs(d[0]) > .05 else .30))*(.95 if abs(d[0]) > .05 else .55)))
    def mundo(s, n, x): return s.pos[n] + s.W[n] @ (np.asarray(x, float) - s.P[n])
    def giro(s, n, d): return s.W[n] @ np.asarray(d, float)


# ------------------------------------------------------------------------------ la melena y la cola
def mata(m, az, p, d0, d1, n, L, w, a, b, tres=True, ese=.24):
    """Un manojo: tres mechones largos que nacen juntos y se abren un poco."""
    s = uni(cruz(d0, n)) if np.linalg.norm(cruz(d0, n)) > .05 else uni(cruz(n, Y))
    for e, f, ww in (((0, 1.0, 1.0), (.74, .80, .74), (-.72, .76, .72)) if tres else ((0, 1.0, 1.0),)): guedeja(m, p + s*w*e*.85 - n*(.027 if e else 0), d0 + s*e*.34, d1 + s*e*.22 + V(*(az.uniform(-.10, .10) for _ in 'xyz')), n, L*f*az.uniform(.92, 1.10), w*ww, w*.50*ww, mz(a, b, .0 if e == 0 else .12), mz(b, a, .0 if e == 0 else .30), ese=ese)

TON = (((P4, F1), (P3, P0), (P5, P1), (F4, F1)), ((P5, P0), (P6, P3), (P4, P0), (P5, P1)), ((P6, P2), (P5, P0), (P6, P4), (P5, P1)), ((P6, P3), (P5, P1), (P6, P4)))
TON_N = ((P6, P3), (P5, P0), (P6, P2), (P4, P0), (P6, P4), (P5, P1))
BLANCO = ((C2, C0), (C1, C0), (C3, C1))                       # el mechón que le quedó blanco desde la noche de la avalancha: arriba de la oreja izquierda
def melena(m, E, viento=V(0, 0, 0), eriza=0.0, vestido=True):
    """La montaña: un aro de mechones claros alrededor de la cara y vueltas cada vez más largas y oscuras que caen sobre los hombros. Siempre uno oscuro al lado de uno claro,
    para que cada mechón se lea."""
    m.pieza('Melena', (0, 0, 0)); az = random.Random(29); vi = np.asarray(viento, float); ca = lambda d: E.giro('Cabeza', np.asarray(d, float)); er = eriza
    #        z     medio ancho, alto   n   largo  ancho  hacia atrás  sale
    for j, (z, rx_, ry_, N, L, w, atr, ab) in enumerate(((.030, .384, .262, 23, .320, .064, .22, 1.10), (-.070, .392, .276, 23, .450, .074, .38, 1.10), (-.180, .350, .256, 21, .500, .076, .75, .95), (-.285, .245, .195, 16, .470, .074, 1.2, .70))):
        for i in range(N):
            t = -.36*math.pi + 1.72*math.pi*(i + (.5 if j % 2 else 0))/N; c, s_ = math.cos(t), math.sin(t); r = V(c, s_, 0); p = E.mundo('Cabeza', h_(c*rx_*.96, s_*ry_*.96 + .012, z)); alto_ = max(0, s_); k = 1 + .10*max(0, -s_) - .26*alto_**2
            if s_ > ((.72, .72, .66, .60) if vestido else (.86, .90, .90, .90))[j]: continue                              # ahí va el casco, o la cresta
            co = math.exp(-((s_ + .28)/.50)**4)*(c > .1) if vestido else 0.0                                                # sobre la cordillera se abre, para que se vea
            a, b = TON[j][(i*3 + j) % len(TON[j])]
            if j == 0: a, b = ((F3, F0), (F4, F2), (F2, F0))[i % 3] if s_ < -.25 else TON[0][i % 4] if s_ < .30 else ((P4, P0), (P5, P1), (P3, P0))[i % 3]      # el dorado, solo de la mejilla para abajo
            bl = c > 0 and abs(t - .60) < (.17, .15, .16, 0)[j]
            if bl: a, b = BLANCO[(i + j) % 3]
            d0 = uni(ca(r*ab + V(0, .16 + .18*alto_ - (.75*alto_ if vestido else 0), -atr*.55))); d1 = uni(ca(V(c*(.72 + .4*er), 0, -atr*(.55 + .55*alto_))) + Y*(-.92 + 1.05*alto_**1.5*(1 if j < 2 else .45)*(.10 if vestido else 1) + 1.1*er) + vi*(.45 + .35*az.random()) + ca(V(-.55, 0, -.75))*co)
            n_ = uni(ca(r + V(0, .25, .35 - .5*j))); mata(m, az, p + n_*(.016 if bl else 0), d0, d1, n_, L*k*(1 - .36*co)*az.uniform(.93, 1.07), w*(1.12 if bl else 1), a, b, tres=not bl)      # el mechón blanco, de a uno: limpio
    for j, (y, r, zz, L, nn, w) in enumerate(((.205, .200, .95, .480, 6, .074), (.120, .262, .92, .510, 7, .078), (.015, .300, .90, .490, 8, .078), (-.095, .300, .88, .440, 8, .076), (-.190, .262, .88, .380, 8, .072))):          # la nuca, hasta los hombros
        for i in range(nn):
            if vestido and j == 0: continue
            t = (i + (.25 if j % 2 else .5))/nn; g = 104 + 152*t; d = polar(g); p = E.mundo('Cabeza', h_(d[0]*r, y, -.050 + d[2]*r*zz)); D = ca(d); a, b = TON_N[(i*2 + j) % 6]
            bl = t < .22 and j in (1, 2) and i == 1
            if bl: a, b = BLANCO[(i + j) % 3]
            mata(m, az, p + D*(.012 if bl else 0), uni(D*.9 + Y*(.36 - .12*j + er*.5)), uni(D*(.42 - .04*j + .5*er) - Y*(1.0 - .8*er) + V((t - .5)*-.5, 0, 0) + vi*.5), uni(D + Y*.7), L*az.uniform(.90, 1.10)*(1 - (.34*max(0, 1 - t/.34) if vestido else 0)), w, a, b, tres=not bl)
    # el cuello y el pecho: adelante sigue la pechera dorada; con el collar puesto va corta
    filas = (('Pecho', 1.420, .006, .330, .245, .262, 20, .300 if vestido else .420, .340, .230, .072, .34), ('Pecho', 1.485, .012, .290, .216, .235, 20, .280 if vestido else .410, .370, .280, .074, .55), ('Cuello', 1.560, .040, .268, .205, .226, 19, .240 if vestido else .360, .380, .320, .072, .80), ('Cuello', 1.635, .065, .262, .200, .222, 18, .200 if vestido else .280, .360, .330, .068, 1.0))
    for j, (pz, y, z, a, f, b, N, La, Ll, Lt, w, ab) in enumerate(filas):
        for i in range(N):
            g = 360*(i + (.5 if j % 2 else 0))/N + az.uniform(-4, 4); d = polar(g); c = math.cos(math.radians(g)); G_ = abs(((g + 180) % 360) - 180)
            if vestido and j < 2: continue                                                                              # adelante va el collar de lana y atrás la frazada: el pelo de más abajo la atravesaba
            q = E.mundo(pz, V(d[0]*a, y, z + d[2]*(f if c > 0 else b))); D = E.giro(pz, d); L = Ll + (La - Ll)*max(0, c)**1.5 + (Lt - Ll)*max(0, -c)**1.5; ab_ = ab*(1.0 - .45*max(0, c)**2) + er; L *= 1 - (.40*math.exp(-((g - 92)/46)**4) if vestido else 0)
            u, v = ((F3, F0), (F2, F0), (F3, F1))[(i + j) % 3] if G_ < 44 else ((P4, F1), (P3, P0), (F4, F1))[(i + j) % 3] if G_ < 70 else TON_N[(i*2 + j) % 6]
            mata(m, az, q - D*.030, uni(D*(.75 + ab_) + Y*(.10*ab_ - .30)), uni(-Y*(1.0 - .5*er) + D*(.18 + .22*ab_ + .6*er) + vi*(.5 + .4*az.random())), uni(D + Y*.55), L, w, u, v)
    if not vestido: import mastin_tibetano_pelaje as PJ; PJ.lomo(m, E)

COLA_ALTA = [(0, .850, -.235), (.004, .872, -.395), (.004, .955, -.550), (-.028, 1.080, -.645), (-.110, 1.190, -.682), (-.232, 1.220, -.668), (-.345, 1.145, -.650), (-.408, 1.020, -.650)]      # en el reposo de la cadera
def cola(m, pts, viento=V(0, 0, 0), k=1.0, vent=None, cae=1.0, lado=-1):
    """La cola de los mastines del Tíbet: nace alta, sube, da una sola vuelta floja sobre el lomo y cae para un lado. Arriba y por dentro es de pelo corto y chocolate; de lo
    demás le cuelga un penacho larguísimo color fuego, que es el pelo de abajo cuando la lleva suelta. Todo peinado para el mismo lado, como una ola."""
    m.pieza('Cola', (0, 0, 0)); az = random.Random(31); P = [np.asarray(q, float) for q in pts]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = [(l/L[-1], q) for l, q in zip(L, P)]; K = 18; X_ = [curva(cl, i/K) for i in range(K + 1)]; rr = lambda u: k*float(np.interp(u, (0, .10, .30, .60, .85, 1), (.076, .084, .098, .094, .070, .032))); ce = np.mean(X_[5:], 0); M = []; vi = np.asarray(viento, float)
    for i, x in enumerate(X_):
        d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); o = np.asarray(vent, float) if vent is not None else x - ce; o = uni(o - d*np.dot(o, d)); M.append((x, d, o, np.cross(d, o)))                      # o: hacia afuera de la vuelta; S: hacia atrás, a la vista
    m.loft([ovalo(x, S, o, rr(i/K), rr(i/K), n=10, p=2.1, fase=.5) for i, (x, d, o, S) in enumerate(M)], P5, jit=.05)
    for i in range(0, K):                                                                                               # el pelo corto, peinado hacia la punta: todo el contorno en la raíz; más arriba, por dentro
        x, d, o, S = M[i]; u = i/K; r = rr(u); n = 9
        for q in range(n):
            t = 2*math.pi*(q + (.5 if i % 2 else 0))/n; e = o*math.cos(t) + S*math.sin(t); g = math.degrees(t) % 360
            if u > .20 and not 120 < g < 330: continue
            a, b = ((P4, P0), (P5, P1), (P4, P1))[(q*2 + i) % 3] if i % 2 else ((P6, P4), (P6, P3), (P5, P2))[(q*2 + i) % 3]; guedeja(m, x + e*r*.55 - d*.02, uni(d*.70 + e*(.75 + .45*min(0, math.sin(t)))), uni(d*1.0 + e*.22*(1 + min(0, math.sin(t))) - Y*.10), e, k*float(np.interp(u, (0, .3, 1), (.150, .185, .170)))*(1 - .30*max(0, -math.sin(t)))*az.uniform(.90, 1.10), .050, .028, a, b, ese=.16, jit_p=.05)
    for i in range(3, K + 1):                                                                                           # el penacho
        x, d, o, S = M[i]; u = i/K; r = rr(u); la = k*float(np.interp(u, (.16, .32, .55, .80, 1), (.220, .330, .440, .460, .380)))
        for q in range(8 + i % 2):
            g = -16 + 145*(q + (0 if i % 2 else .5))/8 + az.uniform(-5, 5); t = math.radians(g); e = o*math.cos(t) + S*math.sin(t); lj = la*(.74 + .26*math.cos(math.radians(g - 62)))*az.uniform(.88, 1.12); bo = g < 14
            a, b = ((P5, P1), (P4, P0), (P6, P2))[(q + i) % 3] if bo else ((P4, F1), (F4, F1), (P3, F2))[(q + i) % 3] if g < 34 or g > 116 else ((F3, F0), (F2, F0), (F4, F1), (F3, F1))[(q*3 + i) % 4]
            guedeja(m, x + e*r*.50, uni(e*.95 + d*.42 + Y*(.22 if bo else .06)), uni(e*.26 + X*lado*(.62 - .22*u) - Y*(.80 if bo else 1.0)*cae + V(az.uniform(-.08, .08), 0, 0) + vi*.55), uni(e + Y*.35), lj, .056, .031, a, b, ese=.20, jit_p=.05)
    x, d, o, S = M[-1]; [guedeja(m, x + (S*a + o*b)*.018, uni(d*.9 + (S*a + o*b)*.45), uni(d*.5 + (S*a + o*b)*.15 - Y*.7*cae + vi*.4), S*a + o*b + Z*.01, .32*k*az.uniform(.9, 1.1), .050, .028, F3 if j % 2 else F2, F0) for j, (a, b) in enumerate(((1, 0), (.3, 1), (-.8, .6), (-.8, -.6), (.3, -1), (0, 0)))]


# ------------------------------------------------------------------------------ materiales de la ropa
def oro(u, k, c, n): return mz(G2, G1, min(1, max(0, .55 + .6*n[1])))
def dorado(u, v, p, n, d): return G0 if d < .006 else mz(G2, G1, min(1, max(0, .55 + .5*n[1])))
def acero(base=.40, canto=.012): return lambda u, v, p, n, d: A0 if d < canto else mz(A3, A1, min(1, max(0, base - .06 + .50*n[1] + .16*n[2])))
def grabado(m, f, P, esc, r=.0052, col=None, alza=.002, suave_=False):
    """Un surco en el acero: la raya oscura y, pegado abajo, el filo que agarra la luz."""
    P = linea(P, n=5) if suave_ else list(P); ribete(m, f, P, r, A4 if col is None else col, alza=alza, paso=.045, esc=esc, n=4)
    if col is None: ribete(m, f, [(u, v - 1.7*r/esc[1]) for u, v in P], r*.62, A0, alza=alza, paso=.045, esc=esc, n=4)
def cerros(u0, u1, v, alto, picos, semilla=1):
    """El perfil de una cordillera, para grabarlo en el acero: puntos (u, v) en zigzag, ninguno igual al otro."""
    az = random.Random(semilla); o = [(u0, v)]; w = (u1 - u0)/picos
    for i in range(picos): h = alto*az.uniform(.62, 1.0); o += [(u0 + w*(i + .5 + az.uniform(-.12, .12)), v + h)] + ([(u0 + w*(i + 1), v + alto*az.uniform(.05, .30))] if i < picos - 1 else [(u1, v)])
    return o
def espejado(L): return [(-g, y, *r) for g, y, *r in L[::-1] if g != 0] + list(L)
DEDOS_H = ((-.74, .34, .19, .26, 24), (-.27, .74, .20, .28, 8), (.27, .74, .20, .28, -8), (.74, .34, .19, .26, -24))
MONTE = [(-.86, -.62, 1), (-.52, -.16, 1), (-.38, -.24, 1), (-.02, .34, 1), (.20, .02, 1), (.32, .14, 1), (.86, -.62, 1)]
CUMBRE = [(-.19, .07, 1), (-.02, .34, 1), (.125, .13, 1), (.07, .03, 1), (.01, .11, 1), (-.07, .01, 1), (-.12, .10, 1)]
def huella(m, f, u0, v0, r, col, esc, alza=0.0, mat='Metal', alto=.012, du=4, dv=.02, nieve=None):
    """La pata de los perros de Bastión del Alba, con una montaña de almohadilla: el escudo del refugio."""
    pol = lambda P: [(u0 + x*r/esc[0], v0 + y*r/esc[1]) for x, y, *_ in P]; perf = [(0, 0), (.10*r, alto*.8), (.22*r, alto)]
    bisel(m, f, pol(MONTE), perf, du, dv, col, mat, esc, alza)
    if nieve is not None: bisel(m, f, pol(CUMBRE), [(0, 0), (.05*r, alto*.5)], du, dv, nieve, 'Pelo', esc, alza + alto*.75)
    for x, y, a, b, g in DEDOS_H: g = math.radians(g); bisel(m, f, pol([(x + a*math.cos(t)*math.cos(g) - b*math.sin(t)*math.sin(g), y + a*math.cos(t)*math.sin(g) + b*math.sin(t)*math.cos(g)) for t in np.linspace(0, 2*math.pi, 11)[:-1]]), perf, du, dv, col, mat, esc, alza)


# ------------------------------------------------------------------------------ armadura: peto, collar de lana y hombreras
def peto(m):
    """Una plancha ancha con la pata y la montaña, y tres láminas que le envuelven la panza."""
    f = superficie(lambda g, y: P_T(g, y, .036 + .012*gau(g, 0, 16)), lambda g, y: P_T.eje(y)); m.pieza('Peto', (0, 1.180, .010), 'Pecho')
    fr = [(0, 1.088), (34, 1.100), (64, 1.124), (88, 1.156, 1), (92, 1.240), (84, 1.318), (62, 1.384, 1), (30, 1.398), (0, 1.402)]; B = linea(espejado(fr), cerrada=True, n=4); placa(m, f, B, du=8, dv=.048, grosor=.024, col=acero(.46), esc=ESC_T); ribete(m, f, B, .0115, oro, cerrada=True, alza=.004, paso=.045, esc=ESC_T, n=6)
    at = [(180 + g, y, *r) for g, y, *r in espejado([(0, 1.060), (40, 1.080), (80, 1.140, 1), (80, 1.230), (70, 1.320), (54, 1.390, 1), (0, 1.392)])]; B2 = linea(at, cerrada=True, n=4); placa(m, f, B2, du=8, dv=.048, grosor=.024, col=acero(.40), esc=ESC_T); ribete(m, f, B2, .0100, oro, cerrada=True, alza=.004, paso=.045, esc=ESC_T, n=5)
    for j, (y0, y1, k, W_) in enumerate(((.892, .980, .016, 96), (.956, 1.044, .024, 98), (1.018, 1.112, .032, 100))):
        fl = superficie(lambda g, y, k=k: P_T(g, y, k + .010*gau(g, 0, 16)), lambda g, y: P_T.eje(y)); m.en('Torso' if j < 2 else 'Peto'); bajo = [(0, y0 - .010), (40, y0 + .004), (W_, y0 + .024, 1)]; B = linea(espejado(bajo + [(W_ + 2, y1 + .010, 1), (W_*.5, y1), (0, y1 - .004)]), cerrada=True, n=3); placa(m, fl, B, du=8, dv=.044, grosor=.017, col=acero(.30 + .06*j), esc=ESC_T); ribete(m, fl, linea(espejado(bajo), n=4), .0085, oro, alza=.004, paso=.04, esc=ESC_T, n=5)
        Ba = linea([(180 + g, y, *r) for g, y, *r in espejado([(0, y0), (40, y0 + .008), (80, y0 + .024, 1), (82, y1 + .010, 1), (40, y1), (0, y1)])], cerrada=True, n=3); placa(m, fl, Ba, du=8, dv=.044, grosor=.017, col=acero(.26 + .06*j), esc=ESC_T)
        for g in (-78, 78): p, n = fl(g, (y0 + y1)/2 + .018); m.gema(p + n*.004, n, .0145, .010, G1, 'Metal', n=6)
    m.en('Peto'); huella(m, f, 0, 1.196, .112, lambda u, v, p, n, d=0: mz(G2, G1, min(1, max(0, .35 + .8*n[1]))), ESC_T, alza=.004, alto=.018, du=4, dv=.022, nieve=N0)
    for sg in (1, -1): [grabado(m, f, [(sg*g, y - k) for g, y in cerros(24, 84, 1.150, .072, 4, 3 + sg)], ESC_T, r) for k, r in ((0, .0062), (.020, .0036))]
    for g, y in ((58, 1.340), (-58, 1.340), (76, 1.180), (-76, 1.180)): p, n = f(g, y); m.gema(p + n*.004, n, .0165, .011, G1, 'Metal', n=7)

def anillo_collar(t):
    """El centro del collar de lana: t en grados, 0 = adelante. Va más abajo adelante que atrás."""
    d = polar(t); return V(d[0]*.372, 1.440 - .046*d[2], .012 + d[2]*(.325 if d[2] > 0 else .300))
LANA = ((0, .80), (.35, 1.0), (.75, .80), (1, .10))
def collar(m):
    """El collar de lana roja de los mastines que cuidan rebaños: gordo, tupido y hecho en casa. Le protege la garganta y se le nota de lejos."""
    m.pieza('Collar', (0, 1.440, .010), 'Pecho'); az = random.Random(77); m.tubo([anillo_collar(-124 + 248*i/20) for i in range(21)], [.050, .072] + [.082]*17 + [.072, .050], lambda u, k, c, n: mz(R3, R2, .5 + .4*n[1]), 'Pelo', n=9)
    for k, (a, L, N) in enumerate(((128, .070, 44), (96, .084, 50), (66, .098, 56), (38, .110, 60), (12, .120, 62), (-14, .126, 62), (-40, .124, 60), (-66, .112, 56))):
        for i in range(N):
            t = 360*(i + .5*(k % 2))/N + az.uniform(-2, 2)
            if abs(((t + 180) % 360) - 180) > 108: continue                                                              # atrás va por debajo de la frazada: ahí no hace falta lana, y sus puntas la atravesaban
            c = anillo_collar(t); d = polar(t); d = uni(V(d[0]/.372, 0, d[2]/.325)); ta = uni(np.cross(Y, d)); a_ = math.radians(a + az.uniform(-8, 8)); e = uni(d*math.cos(a_) + Y*math.sin(a_) + ta*az.uniform(-.26, .26))
            m.mechon(c + e*.060, e, L*az.uniform(.80, 1.20)*(1 - (.56 if a < 0 else .25)*gau4(((t + 180) % 360) - 180, 0, 44)), .0185, .0125, (R3, R2, R2, R1)[(i*3 + k) % 4], (R1, R2, R1, R0, R1)[(i + k*2) % 5], arriba=uni(Y*math.cos(a_) - d*math.sin(a_)), dobla=-Y*.55 + ta*az.uniform(-.25, .25), quilla=.7, perfil=LANA, jit_p=.10)

def cordillera(m, c, ex, ey, ez, r):
    """Los cerros de la hombrera: roca de acero con la punta nevada. El más alto es él."""
    az = random.Random(9); up = uni(ey*.90 + ex*.52); la = uni(ex - up*np.dot(ex, up))
    for x, z, h, w in ((.02, .04, 1.26, .50), (-.06, -.56, .98, .42), (-.04, .62, .92, .40), (.40, -.26, .78, .36), (.40, .34, .70, .34), (-.36, -.22, .72, .34), (-.36, .30, .62, .32)):
        y0 = math.sqrt(max(.05, 1 - (x*x + z*z)*.92))*.86 - .16; b = c + (la*x + ez*z + up*y0)*r; n = 8; fa = az.random(); pun = (az.uniform(-.07, .07), az.uniform(-.07, .07)); lin = [.52 + .07*(-1)**i + az.uniform(-.09, .09) for i in range(n)]
        q = lambda u, corte=None: np.array([b + (la*(math.cos(a)*w*(1 - uu)**.92*(1 + .15*(-1)**i) + pun[0]*uu) + ez*(math.sin(a)*w*(1 - uu)**.92*(1 + .15*(-1)**i) + pun[1]*uu) + up*h*uu)*r for i, a in enumerate(2*math.pi*(k + fa)/n for k in range(n)) for uu in ((lin[i] if corte else u),)])
        m.loft([q(0), q(.30), q(0, 1)], lambda u, k, cc, nn: mz(A4, A2, min(1, max(0, .16 + .70*np.dot(nn, ey) + .30*(k % 2)))), 'Metal', (False, False), jit=.06); m.loft([q(0, 1), q(.82), q(.985)], lambda u, k, cc, nn: mz(N2, N0, min(1, max(0, .45 + .9*np.dot(nn, ey)))), 'Pelo', (False, True), jit=.02)

def hombrera(m, sg):
    """A la izquierda, la del escudo, una cordillera nevada sobre tres láminas. A la derecha, una copa lisa: la maza necesita el brazo suelto."""
    l = 'D' if sg > 0 else 'I'; H = HOMBRO*V(sg, 1, 1); m.pieza('Hombrera' + l, H, 'Hombro' + l); ex = uni(V(sg, .24, 0)); ey = uni(np.cross(Z, ex)*sg); k = 1.16 if sg > 0 else .98; c = H + (V(.062, .000, 0) if sg > 0 else V(-.030, .010, 0))
    cu = lambda y, a, b: ovalo(c + ey*y*k, ex, Z, a*k, b*k, n=20, p=2.2, fase=.5); m.loft([cu(-.030, .206, .222), cu(.030, .214, .230), cu(.090, .196, .212), cu(.142, .150, .166), cu(.172, .088, .102), cu(.184, .030, .038)], lambda u, q, cc, n: mz(A3, A1, min(1, max(0, .30 + .55*n[1] + .15*n[2]))), 'Metal', jit=.035)
    P = [c + ey*(-.030)*k + (ex*math.cos(t)*.212 + Z*math.sin(t)*.228)*k for t in np.linspace(0, 2*math.pi, 27)]; m.tubo(P, [.0125]*27, oro, 'Metal', n=6, tapas=(False, False), jit=.02)
    for j in range(3 if sg > 0 else 1):                                                                                 # láminas que bajan por el brazo
        o = -.020 - .068*j; r1, r2 = .204 - .006*j, .222 - .008*j
        fl = superficie(lambda g, t, o=o, r1=r1, r2=r2: c + ey*(o - .100*t)*k + (ex*math.cos(math.radians(g))*(r1 + .020*t) + Z*math.sin(math.radians(g))*(r2 + .020*t))*k, lambda g, t, o=o: c + ey*(o - .100*t)*k); W_ = 98 - 6*j; e_ = (math.radians(1)*.22, .11)
        placa(m, fl, linea([(-W_, 0, 1), (W_, 0, 1), (W_ - 4, .82, 1), (0, 1.0), (-W_ + 4, .82, 1)], cerrada=True, n=5), du=17, dv=.5, grosor=.016, col=acero(.30 + .05*(2 - j)), esc=e_); ribete(m, fl, linea([(W_ - 4, .82, 1), (0, 1.0), (-W_ + 4, .82, 1)], n=8), .0088, oro, alza=.003, paso=.05, esc=e_, n=5)
        for g in (-66, 66): p, n = fl(g, .45); m.gema(p + n*.004, n, .0135, .009, G1, 'Metal', n=6)
    fc = superficie(lambda t, h: c + ey*h*k + (ex*math.cos(math.radians(t)) + Z*math.sin(math.radians(t))*1.07)*float(np.interp(h, (-.030, .030, .090, .142, .172), (.206, .214, .196, .150, .088)))*k, lambda t, h: c); ep = (math.radians(1)*.22, 1.0)
    [grabado(m, fc, [(t, h - q_) for t, h in cerros(-88, 88, .034, .066, 6, 11 + sg)], ep, r, alza=.004) for q_, r in ((0, .0060), (.022, .0036))]
    if sg > 0: cordillera(m, c + ey*.006 + ex*.045, ex, ey, Z, .222*k)
    else: disco(m, c + ey*.186*k, ey, .046, .012, G1, n=10, col_canto=G2); m.gema(c + ey*(.186*k + .010), ey, .026, .018, A1, 'Metal', n=6)

def brazal(m, sg):
    """El brazo del escudo, forrado en acero. El de la maza, con vendas de cuero y una muñequera de la misma lana roja."""
    C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); e = uni(W - C); m.en('AntebrazoD' if sg > 0 else 'AntebrazoI'); f2 = lambda k: alrededor(C, W, V(sg, .35, -.35), lambda g, t: RA(t) + k); esc = (math.radians(1)*.125, float(np.linalg.norm(W - C)))
    if sg > 0:
        f = f2(.026); LA, LB = ((-178, .24, 1), (-90, .20), (0, .12), (90, .20), (178, .24, 1)), ((178, .90, 1), (90, .93), (0, .98), (-90, .93), (-178, .90, 1)); placa(m, f, linea(LA + LB, cerrada=True, n=3), du=20, dv=.10, grosor=.020, col=acero(.38), esc=esc); [ribete(m, f, linea(q, n=5), .0110, oro, alza=.003, paso=.05, esc=esc, n=5) for q in (LA, LB)]
        for t in (.40, .70): [m.gema(p + n*.004, n, .0145, .009, G1, 'Metal', n=6) for p, n in (f(g, t) for g in (55, -55))]
    else:
        for i, t in enumerate(np.arange(.30, .74, .088)): r = RA(t) + .020; S, N = marco(e, V(sg, .35, -.35)); q = lambda tt, r_: np.array([p + e*.016*(1 if i % 2 else -1)*np.dot(uni(p - mz(C, W, tt)), S) for p in ovalo(mz(C, W, tt), S, N, r_, r_, n=13, p=2.2, fase=.5)]); m.loft([q(t - .054, r - .014), q(t - .038, r + .001), q(t + .038, r - .001), q(t + .054, r - .015)], L1 if i % 2 else L2, jit=.05)
        az = random.Random(4); fw = f2(.004)
        for j, t in enumerate((.76, .84, .92)):
            for i in range(15): o, n = fw(360*(i + .5*(j % 2))/15, t); m.mechon(o, uni(n*.75 + e*.55), .062*az.uniform(.85, 1.2), .026, .018, R2 if (i + j) % 3 else R3, R1 if (i + j) % 2 else R0, arriba=n, dobla=-n*.15, quilla=.7, perfil=MECHA)


# ------------------------------------------------------------------------------ pantalones: cinto, tejas y lo que cuelga
def teja(m, c, s, dn, n, w, h, g, col, claro, mat='Metal'):
    """Una teja de pizarra: plana, con el borde de abajo redondo y el canto biselado."""
    P = [(-1, 0), (1, 0), (1, .62), (.80, .86), (.40, .98), (0, 1.02), (-.40, .98), (-.80, .86), (-1, .62)]; q = lambda z, k: np.array([c + s*x*w*k + dn*h*(.45 + (y - .45)*k) + n*z for x, y in P])
    m.loft([q(0, .97), q(g*.55, 1.0), q(g, .86)], lambda u, k, cc, nn: col if np.dot(nn, n) > .80 else claro, mat, jit=.05)

def cinto(m):
    m.pieza('Cinto', (0, .870, -.005), 'Cadera'); fk = lambda k: superficie(lambda g, y: P_C(g, y, k), lambda g, y: P_C.eje(y)); q = lambda y, k: np.array([P_C(g, y, k) for g in np.linspace(0, 360, 29)[:-1]])
    m.loft([q(.812, .014), q(.822, .028), q(.912, .030), q(.924, .014)], lambda u, k, c, n: mz(L2, L1, .5 + .4*n[1]), jit=.05); f = fk(.031)
    for y in (.830, .904): costura(m, [(*f(g, y), f(g + 1, y)[0] - f(g, y)[0]) for g in range(-170, 180, 12) if abs(g) > 18], .015, .0040, L0)
    # la hebilla: cuadrada y grande, como la de hoy, con el refugio grabado
    fh = superficie(lambda x, y: P_C(x/.0061, .866 + y*.6, .040) + V(0, y*.4, .008*math.cos(x*8)), lambda x, y: V(0, .86, 0)); B = linea([(-.086, -.066), (-.070, -.082), (.070, -.082), (.086, -.066), (.086, .066), (.070, .082), (-.070, .082), (-.086, .066)], cerrada=True, n=1); placa(m, fh, B, du=.036, dv=.036, grosor=.024, col=lambda u, v, p, n, d: G0 if d < .009 else mz(G2, G1, .35 + .5*n[1]), esc=(1, 1)); ribete(m, fh, B, .0090, oro, cerrada=True, alza=.004, n=5)
    casa = [(-.034, -.052, 1), (.034, -.052, 1), (.034, .004, 1), (.052, .004, 1), (0, .052, 1), (-.052, .004, 1), (-.034, .004, 1)]; bisel(m, fh, [(x, y) for x, y, _ in casa], [(0, 0), (.006, .009), (.014, .010)], .02, .02, lambda *a: mz(G2, G3, .45), 'Metal', (1, 1), .002); bisel(m, fh, [(-.012, -.040), (.012, -.040), (.012, -.008), (-.012, -.008)], [(0, 0), (.004, .004)], .02, .02, lambda *a: V(1, 1, 1), 'Vidrio', (1, 1), .012)
    # los faldones: tejas del techo del refugio, cosidas con lana roja sobre cuero
    for i, (g, w, L) in enumerate(((36, .106, .290), (-36, .106, .290), (74, .108, .275), (-74, .108, .275), (112, .106, .250), (-112, .106, .250))):
        d = polar(g); A = P_C(g, .840, .034); m.pieza(f'Faldon{i}', A, 'Cadera'); s_ = uni(np.cross(Y, d)); ab = .22; fl = superficie(lambda x, t, A=A, d=d, s_=s_, L=L: A + s_*x*(1 + .10*t) - Y*L*t + d*(ab*L*t + .010 - (x/.11)**2*.020), lambda x, t, A=A, d=d, L=L: A - Y*L*t - d*.2)
        placa(m, fl, linea([(-w, .0, 1), (w, .0, 1), (w, .90, 1), (0, .96), (-w, .90, 1)], cerrada=True, n=3), du=.05, dv=.25, grosor=.012, col=lambda *a: L2, mat='Pelo', esc=(1, L)); az = random.Random(5 + i)
        for j, t in enumerate((.70, .39, .06)):                                                                        # de abajo hacia arriba: cada fila tapa la de abajo
            nt = 3; ww = w*1.02/nt
            for q_ in range(nt):
                x = (q_ - 1)*ww*2; p, n = fl(x, t); p2, _ = fl(x, t + .06); dn = uni(p2 - p); n = uni(n*1.0 - dn*.10); teja(m, p + n*(.006 + .007*j), uni(np.cross(dn, n))*(1 if np.dot(np.cross(dn, n), s_) > 0 else -1), dn, n, ww*.95, L*.40, .016, mz(A4, A2, az.uniform(.15, .62)), A1)
                m.caja(p + dn*.026 + n*(.024 + .007*j), s_, dn, n, (.0055, .018, .005), R1, b=.4, jit=.04)
        ribete(m, fl, [(-w*1.02, .02), (0, .02), (w*1.02, .02)], .0115, oro, alza=.022, n=5, esc=(1, L), paso=.05)
        for q_ in range(7): x = (q_ - 3)/3*w; p, n = fl(x, .90); m.mechon(p - n*.004, uni(-Y + d*.25 + s_*az.uniform(-.2, .2)), .058*az.uniform(.85, 1.2), .023, .015, C2, C0, arriba=n, dobla=-n*.1, quilla=.7, perfil=((0, .8), (.4, 1), (.8, .7), (1, .2)))

def panio(m):
    """Entre las tejas de adelante, un retazo de la misma frazada, con su zigzag y sus flecos."""
    m.pieza('FaldonM', (0, .845, .270), 'Cadera'); K_, N_, Lt = 7, 9, .330; malla = []; az = random.Random(14)
    for i in range(N_): t = i/(N_ - 1); malla.append([(V((j/(K_ - 1) - .5)*.170*(1 + .20*t) + .008*math.sin(t*3), .846 - Lt*t, .292 + .075*t + .014*math.sin(j*1.9 + t*4)*t - .026*((j/(K_ - 1) - .5)*2)**2*(1 - t)), Z) for j in range(K_)])
    tela(m, malla, .013, lambda u, v, c, n: (G1 if int(v*9) % 2 else R4) if .74 < u < .88 else C1 if u > .88 else mz(R3, R2, .45 + .30*(int(u*12) % 2)), jit=.05)
    for j in range(9): x = (j/8 - .5)*.200; m.mechon(V(x, .846 - Lt + .008, .372 - .02*(abs(x)*10)**2*.3), uni(V(az.uniform(-.15, .15), -1, .15)), .062*az.uniform(.85, 1.2), .012, .009, C2, C0, arriba=Z, quilla=.8, perfil=((0, .6), (.5, 1), (.85, .9), (1, .3)))

def hueso_(m, a, b, r):
    """El hueso que guarda para después."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); S, N = marco(d, Z); m.loft([ovalo(mz(a, b, t), S, N, r*k, r*k*.85, n=8, p=2.2, fase=.5) for t, k in ((0, .9), (.2, .62), (.5, .55), (.8, .62), (1, .9))], [C1, C0, C0, C1], jit=.03)
    for p, s in ((a, -1), (b, 1)): [bola(m, p + d*s*r*.35 + S*q*r*.72, (r*.86, r*.80, r*.78), C0, n=8, eje=uni(d*s + S*q*.5), jit=.04) for q in (1, -1)]

def colgados(m):
    """En la cadera: la llave de una casa que ya no está, y una bolsa con un hueso para el camino."""
    g = 55; d = polar(g); a = P_C(g, .832, .050); m.pieza('Llave', a, 'Cadera'); s_ = uni(np.cross(Y, d)); c = a - Y*.055 + d*.052; aro(m, a + d*.012 - Y*.010, s_, .026, .0062, G2, n=12, n2=5); U_ = uni(Y + s_*.14); S_ = uni(np.cross(U_, d))
    aro(m, c - U_*.028, d, .040, .0125, G1, n=14, n2=6); aro(m, c - U_*.028, d, .015, .0060, G0, n=9, n2=5); m.tubo([c - U_*.066, c - U_*.215], [.0125, .0115], oro, 'Metal', n=7); [m.loft([ovalo(c - U_*(y + h), S_, d, r, r, n=8, p=2.1, fase=.5) for h, r in ((-.010, .012), (-.004, .018), (.004, .018), (.010, .012))], G1, 'Metal', jit=.02) for y in (.078, .150)]
    for y, L in ((.168, .040), (.190, .050), (.210, .036)): m.caja(c - U_*y + S_*(L*.5 + .008), S_, U_, d, (L*.5, .0078, .0085), G1, 'Metal', b=.2, jit=.03)
    g = -56; d = polar(g); a = P_C(g, .850, .048); m.pieza('Bolsa', a, 'Cadera'); c = a - Y*.090 + d*.040; s_ = uni(np.cross(Y, d))
    m.loft([ovalo(c + Y*y, s_, d, w, t, n=12, p=2.7, fase=.5) for y, w, t in ((-.105, .052, .030), (-.094, .088, .052), (-.010, .098, .062), (.058, .088, .052), (.084, .078, .044))], lambda u, k, cc, n: mz(L2, L1, .55 + .3*n[1]), jit=.05); hueso_(m, c + Y*.030 - s_*.020, c + Y*.190 + s_*.050 + d*.020, .034)
    tapa = [[(c + s_*x*(.098 - .014*t) + Y*(.090 - .125*t - .030*(1 - x*x)*t) + d*(.058 + .014*math.sin(math.pi*t) - .018*x*x), uni(d + Y*(.9 - t))) for x in np.linspace(-1, 1, 7)] for t in np.linspace(0, 1, 5)]; tela(m, tapa, .011, lambda u, v, cc, n: L0 if u > .82 else L1, jit=.05); m.gema(c + d*.082 - Y*.044, d, .019, .010, G1, 'Metal', n=7)


# ------------------------------------------------------------------------------ zapatos
def bota(m, sg, fc, fr, R, K, e):
    """Greba de acero forrada en lana cruda, rodillera y láminas sobre el pie. Los dedos quedan afuera: así se agarra del hielo."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(90 + sg); m.en('Canilla' + l); bu = lambda g: .016*gau(((g + 180) % 360) - 180, 0, 24); f = alrededor(R, K, fr, lambda g, t: RC(max(-.05, t)) + .026 + bu(g)); esc = (math.radians(1)*.135, float(np.linalg.norm(K - R)))
    LA, LB = ((-160, .24, 1), (-84, .20), (-34, .12), (0, .08), (34, .12), (84, .20), (160, .24, 1)), ((160, .96, 1), (80, 1.00), (0, 1.04), (-80, 1.00), (-160, .96, 1)); placa(m, f, linea(LA + LB, cerrada=True, n=3), du=16, dv=.11, grosor=.020, col=acero(.36), esc=esc); [ribete(m, f, linea(q, n=5), .0112, oro, alza=.003, paso=.045, esc=esc, n=5) for q in (LA, LB)]
    [grabado(m, f, [(g, t) for g, t in cerros(-66, 66, t0, -.13, 4, 21 + i)], esc, .0056) for i, t0 in enumerate((.60, .84))]
    fz = alrededor(R, K, fr, lambda g, t: RC(max(-.05, t)) + .012)                                                                        # el forro de lana, que se sale por arriba
    for j, t in enumerate((.17, .07, -.03)):
        for i in range(17): g = 360*(i + .5*(j % 2))/17; o, n = fz(g, t); m.mechon(o - n*.012, uni(n*.85 - e*(.55 - .3*j) + V(az.uniform(-.2, .2), 0, 0)), .082*az.uniform(.85, 1.2), .034, .022, C2 if (i + j) % 3 == 0 else C1, C0, arriba=n, dobla=e*.45, quilla=.7, perfil=((0, .8), (.35, 1), (.75, .75), (1, .15)))
    for t in (.44, .76): tt = [mz(R, K, t) + (f(g, t)[0] - mz(R, K, t))*1.0 for g in range(150, 211, 12)]; m.tubo(tt, [.014]*len(tt), L1, 'Pelo', n=5, aplana=1.6)
    m.pieza('Rodillera' + l, R, 'Canilla' + l); c = R + V(0, .012, .086); D_ = uni(V(sg*.08, .12, 1)); S, N = marco(D_, Y); q = lambda z, r: ovalo(c + D_*z, S, N, r*1.0, r*1.02, r*1.12, n=12, p=2.6, fase=.5)
    m.loft([q(-.014, .124), q(.022, .122), q(.060, .094), q(.082, .056), q(.090, .018)], lambda u, k, cc, n: mz(A3, A1, min(1, max(0, .30 + .5*n[1]))), 'Metal', jit=.03); P = [*q(-.010, .126), q(-.010, .126)[0]]
    for i in range(6): a_ = math.pi*i/3 + .52; v_ = S*math.cos(a_) + N*math.sin(a_); rp = lambda r_: c + v_*r_*1.02 + D_*float(np.interp(r_, (0, .018, .056, .094, .122), (.090, .090, .082, .060, .022))) + D_*.004; m.tubo([rp(.034), rp(.066), rp(.100)], [.0052]*3, A0, 'Metal', n=4, jit=0); [m.tubo([rp(.066), rp(.066) + (v_*.020 + np.cross(D_, v_)*s_*.020) - D_*.006], [.0044]*2, A0, 'Metal', n=4, jit=0) for s_ in (1, -1)]
    P = P; m.tubo(P, [.0105]*len(P), oro, 'Metal', n=5, tapas=(False, False)); m.gema(c + D_*.090, D_, .030, .024, G1, 'Metal', n=6)
    m.en('Pie' + l); x = K[0]
    for i, (z0, z1, h, w) in enumerate(((.086, .172, .084, .158), (.022, .112, .106, .152), (-.042, .048, .130, .138))):
        fp = superficie(lambda g, t, z0=z0, z1=z1, h=h, w=w: V(x + sg*.004 + math.sin(math.radians(g))*w*(1 + .04*t), .064 + math.cos(math.radians(g))*(h + .016*(1 - t)), z0 + (z1 - z0)*t), lambda g, t: V(x, .03, (z0 + z1)/2)); ec = (math.radians(1)*w, z1 - z0); B = linea([(-94, 0, 1), (94, 0, 1), (98, .7, 1), (40, 1.0), (0, 1.10), (-40, 1.0), (-98, .7, 1)], cerrada=True, n=3); placa(m, fp, B, du=22, dv=.5, grosor=.016, col=acero(.34), esc=ec); ribete(m, fp, linea([(98, .7, 1), (40, 1.0), (0, 1.10), (-40, 1.0), (-98, .7, 1)], n=4), .0092, oro, alza=.003, paso=.04, esc=ec, n=5)
    bo = lambda z, y, a, b, q_: ovalo(V(x + sg*.004, y, z), X, Y, a, b, q_, n=13, p=2.5, fase=.5); m.loft([bo(-.176, .040, .084, .036, .034), bo(-.136, .038, .124, .042, .034), bo(-.034, .036, .144, .042, .032), bo(.076, .036, .156, .042, .032), bo(.150, .038, .158, .036, .032)], lambda u, k, c, n: L3 if n[1] < -.4 else L2, jit=.05)
    m.loft([ovalo(V(x, y, z), X, Z, a, b, n=13, p=2.2, fase=.5) for y, z, a, b in ((.250, -.034, .116, .126), (.180, -.030, .122, .136), (.110, -.034, .130, .150), (.060, -.040, .132, .156))], lambda u, k, c, n: L2 if k % 2 else L1, jit=.05)


# ------------------------------------------------------------------------------ casco: la cumbre y su banderita
def casco(m, bandera=True, viento=V(.6, 0, -.3)):
    """La cumbre. Los cachorros del refugio lo escalaban para jugar, y el primero que llegó arriba le clavó una banderita. Nunca se la quiso sacar."""
    m.pieza('Casco', h_(0, .20, -.02), 'Cabeza'); az = random.Random(3); n = 18; cz, yt = -.045, .540; an = [2*math.pi*(i + .5)/n for i in range(n)]; R_ = lambda h: float(np.interp(h, (0, .10, .22, .45, .70, .90, 1), (1.0, 1.0, .95, .66, .37, .145, .04)))
    def pu(t, h, k=0.0, sale=0.0): yb = .150 + .150*max(0, math.sin(t))**1.7; r = R_(h)*(1 + k) + sale; return h_(math.cos(t)*.334*r + .02*h, yb + (yt - yb)*h, cz + math.sin(t)*(.200 if math.sin(t) > 0 else .318)*r)
    fil = lambda h, k=0.0: np.array([pu(t, h if np.isscalar(h) else h[i], k*(-1)**i) for i, t in enumerate(an)]); lin = [.47 + .085*(-1)**i + az.uniform(-.045, .045) for i in range(n)]
    m.loft([fil(0), fil(.11), fil(.19)], lambda u, k, c, nn: mz(A2, A1, min(1, max(0, .30 + .6*nn[1] + .20*nn[2]))), 'Metal', (False, False), jit=.04); m.loft([fil(.19), fil(.32, .055), fil(lin, .080)], lambda u, k, c, nn: mz(A4, A2, min(1, max(0, .30 + .70*nn[1] + .28*(k % 2)))), 'Metal', (False, False), jit=.06)
    m.loft([fil(lin, .080), fil(.74, .10), fil(.93, .08), fil(1.0)], lambda u, k, c, nn: mz(N2, N0, min(1, max(0, .42 + .85*nn[1]))), 'Pelo', (False, True), jit=.02)
    m.loft([fil(.30, -.10), fil(.15, -.05), fil(.0, -.030)], L3, 'Pelo', (False, False), hueco=True, jit=.05)                                       # el forro, para que no se vea vacío por delante
    for h, r in ((.0, .0155), (.175, .0100)): P = [pu(t, h, 0, .012) for t in np.linspace(0, 2*math.pi, 37)]; m.tubo(P, [r]*37, oro, 'Metal', n=6, tapas=(False, False), jit=.02)
    for i in range(14): t = 2*math.pi*(i + .5)/14; p = pu(t, .085, 0, .010); m.gema(p, uni(V(math.cos(t), .1, math.sin(t))), .0145, .010, G1, 'Metal', n=6)
    if not bandera: return
    A = h_(.022, .515, cz); U_ = uni(V(.20, 1, -.12)); T_ = A + U_*.300; m.pieza('Bandera', A, 'Casco'); m.tubo([A - U_*.05, T_], [.0105, .0085], M1, 'Pelo', n=6); bola(m, T_ + U_*.008, .016, G1, 'Metal', n=7); vi = uni(np.asarray(viento, float)*V(1, .2, 1)); L_ = .260; al = .150; S_ = uni(np.cross(U_, vi)); malla = []; F_ = []
    for i in range(9):
        t = i/8; c = T_ - U_*(.018 + .5*al*(1 - .35*t)) + vi*L_*t + S_*.026*math.sin(t*6.5)*t**.7 - Y*.030*t*t; F_.append([(c + U_*al*.5*(1 - .55*t)*v, S_) for v in (-1, -.5, 0, .5, 1)])
    tela(m, F_, .008, lambda u, v, c, nn: mz(G1, G2, .15 + .35*(int(u*8) % 2)) if .10 < v < .90 else R1, jit=.04)
    def ft(x, y):
        t = min(.999, max(0, x/L_)); i = min(7, int(t*8)); a = t*8 - i; v = min(3.999, max(0, (y/al + .5)*4)); j = int(v); b = v - j; g = lambda i, j: F_[i][j][0]; return (g(i, j)*(1 - a)*(1 - b) + g(i + 1, j)*a*(1 - b) + g(i, j + 1)*(1 - a)*b + g(i + 1, j + 1)*a*b)
    for s in (1, -1):                                                                                                   # la patita pintada con el dedo, por los dos lados
        fs = superficie(lambda x, y, s=s: ft(x, y) + S_*(.0085 if s > 0 else -.0005), lambda x, y, s=s: ft(x, y) - S_*s); r = .034; x0 = .095
        for x, y, a, b in ((0, -.30, .62, .50), (-.80, .42, .22, .28), (-.28, .86, .24, .30), (.30, .84, .22, .30), (.82, .38, .22, .26)): placa(m, fs, [(x0 + (x + a*math.cos(t))*r, (y + b*math.sin(t))*r) for t in np.linspace(0, 2*math.pi, 11)[:-1]], du=.02, dv=.02, grosor=.003, col=lambda *q: R1, mat='Pelo', cara_interior=False, alza=.002, jit=0)


# ------------------------------------------------------------------------------ el escudo: la puerta del refugio
PW, PH, ARCO = .440, .760, .085                               # medio ancho, medio alto y cuánto sube el arco de arriba
def contorno_puerta(k=0.0, roto=True):
    """El borde de la puerta, k más adentro. Abajo a su derecha le falta un pedazo: fue la avalancha."""
    w, h = PW - k, PH - k; T = [(w*math.cos(t), h - ARCO + (ARCO)*math.sin(t)**.85) for t in np.linspace(0, math.pi, 15)]; ab = [(-w, -h), (w - .120 + k*.4, -h), (w - .085, -h + .034), (w - .040, -h + .042), (w - .022, -h + .096), (w, -h + .122 - k*.4)] if roto else [(-w, -h), (w, -h)]
    return ab + T
VENTANA = (0.0, .405, .128, .098)                             # la mirilla: centro y medias medidas
def arco_v(k=0.0): x0, y0, a, b = VENTANA; a, b = a + k, b + k; return [(x0 - a, y0 - b), (x0 + a, y0 - b)] + [(x0 + a*math.cos(t), y0 + b*.45 + b*.55*math.sin(t)) for t in np.linspace(0, math.pi, 9)]

def aldaba(m, c, F, U, r, abre=0.0, suelta=None):
    """La aldaba: su propia cara en oro, con la argolla en la boca. Con ella golpea para provocar: toc, toc."""
    F = uni(F); U = uni(np.asarray(U, float) - F*np.dot(U, F)); S = np.cross(U, F); q = lambda x, y, z: c + (S*x + U*y + F*z)*r; ov = lambda x, y, z, a, b, e=None: ovalo(q(x, y, z), S, U, a*r, b*r, None if e is None else e*r, n=14, p=2.3, fase=.5); li = lambda a, b: lambda u, k, cc, n: mz(a, b, min(1, max(0, .50 + .5*np.dot(n, U) + .15*np.dot(n, F))))
    for i in range(20):                                                                                                 # la melena, en dos vueltas
        t = 2*math.pi*(i + .5)/20; d = S*math.cos(t) + U*math.sin(t); m.mechon(q(math.cos(t)*.62, math.sin(t)*.60, -.05), uni(d + F*.22), r*(.66 if i % 2 else .52), r*.17, r*.10, G3, G1 if i % 2 else G2, arriba=F, dobla=-F*.30, quilla=.4, mat='Metal', perfil=MECHA)
    m.loft([ov(0, .02, -.10, .80, .74), ov(0, .04, .20, .78, .70, .66), ov(0, .05, .40, .62, .54, .52), ov(0, .06, .52, .38, .34, .34)], li(G2, G1), 'Metal', jit=.03)
    for sg in (1, -1):
        m.loft([ovalo(q(sg*x, y, z), S, U, a*r, b*r, n=8, p=2.4, fase=.5) for x, y, z, a, b in ((.52, .52, .20, .20, .10), (.70, .40, .26, .19, .16), (.78, .12, .28, .13, .16), (.80, -.14, .28, .04, .06))], li(G3, G2), 'Metal', jit=.04)                      # orejas caídas
        m.loft([ovalo(q(sg*x, y, z), S, U, a*r, b*r, n=10, p=2.3, fase=.5) for z, x, y, a, b in ((.20, .30, -.26, .18, .20), (.52, .28, -.28, .26, .24), (.78, .20, -.26, .22, .19), (.90, .13, -.22, .11, .10))], li(G2, G1), 'Metal', jit=.03); bola(m, q(sg*.33, .16, .50), (.115*r, .10*r, .07*r), G3, 'Metal', n=8, eje=U, jit=.02); bola(m, q(sg*.32, .37, .47), (.13*r, .075*r, .07*r), G0, 'Metal', n=8, eje=U, jit=.02)
    bola(m, q(0, -.05, .92), (.17*r, .12*r, .12*r), G3, 'Metal', n=8, eje=U, jit=.02)
    m.tubo([q(-.40, -.44, .56), q(0, -.50, .86), q(.40, -.44, .56)], [.055*r]*3, G3, 'Metal', n=6)
    c2 = q(0, -.46, .74); ej = uni(F*math.cos(abre) - U*math.sin(abre)); dw = uni(-U*math.cos(abre) - F*math.sin(abre)); ac = m.act
    if suelta: m.pieza(suelta, c2, ac)
    aro(m, c2 + dw*r*.86, uni(np.cross(dw, S)), r*.86, r*.115, G1, n=22, n2=7, arriba=dw); bola(m, c2 + dw*r*1.74, (r*.20, r*.20, r*.20), G0, 'Metal', n=8, jit=.02); m.en(ac)

def farol(m, a, cae=-Y, k=1.0, S=None):
    """El farol del refugio, siempre prendido. a: de dónde cuelga."""
    d = uni(cae); u = -d; S = uni((S if S is not None else X) - u*np.dot(S if S is not None else X, u)); N = np.cross(S, u); q = lambda y, r, n=6: np.array([a - u*y*k + (S*math.cos(t) + N*math.sin(t))*r*k for t in (2*math.pi*(i + .5)/n for i in range(n))]); br = lambda uu, kk, cc, nn: mz(G3, G1, min(1, max(0, .45 + .55*nn[1])))
    aro(m, a - u*.030*k, N, .032*k, .0060*k, G2, n=14, n2=5, arriba=u); m.loft([q(.058, .012), q(.070, .030), q(.082, .020)], br, 'Metal', jit=.02)
    m.loft([q(.080, .022), q(.112, .060), q(.128, .100), q(.140, .104), q(.146, .070)], br, 'Metal', jit=.03)                      # techito de casa
    m.loft([q(.146, .064), q(.262, .064)], V(1, 1, 1), 'Vidrio', (False, False), jit=.02, jit_p=0)
    for i in range(6): t = 2*math.pi*(i + .5)/6; p = (S*math.cos(t) + N*math.sin(t))*.067*k; m.tubo([a - u*.142*k + p, a - u*.266*k + p], [.0070*k]*2, G2, 'Metal', n=5)
    m.loft([q(.262, .066), q(.268, .086), q(.290, .088), q(.300, .060), q(.306, .030)], br, 'Metal', jit=.03); aro(m, a - u*.204*k, u, .069*k, .0050*k, G2, n=12, n2=4)
    lengua(m, a - u*.252*k, u, .085*k, .028*k, V(1, 1, 1), 'Llama', onda=.05); return a - u*.205*k

def puerta(m, c, N, U=Y, luz=True, nieve=0.0, ventana_luz=0.0, letrero=None, correas=True):
    """Por delante, acero con ribete de oro, la mirilla y la aldaba donde hoy va la placa dorada. Por detrás, las tablas de la casa, el cerrojo, las marcas de lo
    que crecían los cachorros y el farol colgado de su gancho: detrás de su puerta siempre hay luz."""
    N = uni(N); U = uni(np.asarray(U, float) - N*np.dot(U, N)); S = np.cross(U, N); c = np.asarray(c, float); q = lambda x, y, z=0.0: c + S*x + U*y + N*z; f = lambda z: superficie(lambda x, y: q(x, y, z), lambda x, y: q(x, y, z - 1)); fa = superficie(lambda x, y: q(x, y, -.030), lambda x, y: q(x, y, 1)); az = random.Random(12); m.pieza('Puerta', (0, 0, 0))
    alto_ = lambda x: PH - ARCO + ARCO*math.sin(math.acos(max(-1, min(1, x/PW))))**.85; e1 = (1, 1)
    # las tablas, que se ven por detrás
    nt = 5; wt = PW*2/nt
    for i in range(nt):
        x0, x1 = -PW + wt*i, -PW + wt*(i + 1); xc = (x0 + x1)/2; co = (M1, M2, M1, mz(M1, M2, .5), M2)[i]; r = region([(x0 + .004, -PH), (x1 - .004, -PH)] + [(x, alto_(x) - .012) for x in np.linspace(x1 - .004, x0 + .004, 5)], [arco_v(.004)]).intersection(region(contorno_puerta(.010)))
        placa(m, fa, r, du=wt*1.01, dv=.26, grosor=.034, col=lambda u, v, p, n, d, co=co: mz(co, M3, .75) if d < .008 else mz(co, M0, az.uniform(0, .30)), mat='Pelo', esc=e1, cara_interior=False, desfase=(x0, az.uniform(0, .2)), jit=.08, canto=lambda *a: M3)
        for _ in range(3): x = xc + az.uniform(-.055, .055); y = az.uniform(-.68, .55); L = az.uniform(.10, .26); m.trazo([(q(x + .006*math.sin(t*5), y + L*t, -.0305), -N) for t in np.linspace(0, 1, 5)], .0040, .0030, M3, 'Pelo') if not (abs(y + L/2 - VENTANA[1]) < .22 and abs(x) < .17) else None         # la veta
    B = contorno_puerta(); placa(m, f(.018), region(B, [arco_v()]), du=.0626, dv=.0634, grosor=.026, col=lambda u, v, p, n, d: mz(A3, A1, min(1, max(0, .44 + (.10, -.10, .04, -.12, .08)[min(4, max(0, int((u + PW)/wt)))] + .16*math.sin(v*6.1 + u*3) + .08*math.sin(v*17 + u*23)))), esc=e1, jit=.06, dentro=lambda *a: M4, canto=lambda *a: A2)
    for i in range(1, nt):                                                                                              # las juntas, y un remache cada tanto
        x = -PW + wt*i; y1 = alto_(x) - .085; tr = [(-PH + .085, y1)] if abs(x) > .17 else [(-PH + .085, VENTANA[1] - .130), (VENTANA[1] + .150, y1)]
        for a_, b_ in tr:
            if b_ - a_ > .03: m.tubo([q(x, a_, .019), q(x, b_, .019)], [.0050]*2, A4, 'Metal', n=4, jit=0)
        for y in np.arange(-.60, .62, .134):
            if not any(a_ < y < b_ for a_, b_ in tr) or abs(y - .170) < .06 or abs(y + .480) < .06: continue
            [m.gema(q(x + dx, y, .0185), N, .0088, .0060, A0, 'Metal', n=5) for dx in (-.018, .018)]
    # marco, trancas y ribetes
    marco_ = region(B).difference(region(contorno_puerta(.072))); bisel(m, f(.018), marco_, [(0, 0), (.010, .016), (.026, .018)], .13, .13, lambda u, v, p, n, d=0: mz(A4, A3, min(1, max(0, .55 + .45*n[1] + .25*float(np.dot(n, S))))), esc=e1)
    ribete(m, f(.018), contorno_puerta(.004), .0165, oro, cerrada=True, alza=.004, paso=.08, esc=e1, n=6); ribete(m, f(.018), contorno_puerta(.076), .0085, oro, cerrada=True, alza=.012, paso=.08, esc=e1, n=5)
    for i, (x, y) in enumerate([(sg*(PW - .037), y) for sg in (1, -1) for y in (-.52, -.26, 0, .26, .52)] + [(x, -PH + .037) for x in (-.27, 0, .21)]): m.gema(q(x, y, .036), N, .0160, .012, G1, 'Metal', n=6)
    for y in (.170, -.480):                                                                                             # las bisagras, con su voluta
        tr = [(-PW + .070, y - .040), (.120, y - .034), (.215, y - .012), (.215, y + .012), (.120, y + .034), (-PW + .070, y + .040)]; bisel(m, f(.018), tr, [(0, 0), (.008, .014), (.018, .016)], .12, .06, lambda u, v, p, n, d=0: mz(A4, A3, min(1, max(0, .35 + .55*n[1]))), esc=e1)
        for sg in (1, -1): P = [(.195 + .030*math.cos(t)*(1 - .10*t) + .045, y + sg*(.018 + .034 - .034*math.cos(t*1.0))) for t in np.linspace(0, 4.2, 9)]; m.tubo([q(.200 + .058*t, y + sg*(.004 + .050*math.sin(t*2.6)), .030) for t in np.linspace(0, 1, 8)], [.0120 - .0050*t for t in np.linspace(0, 1, 8)], A3, 'Metal', n=5)
        for x in (-.31, -.17, -.03, .10): m.gema(q(x, y, .034), N, .0150, .011, G1, 'Metal', n=6)
    # la placa de oro del medio, como en el escudo de hoy, con la aldaba
    pl = linea([(-.118, -.270), (-.090, -.300), (.090, -.300), (.118, -.270), (.118, .058), (.090, .088), (-.090, .088), (-.118, .058)], cerrada=True, n=1); bisel(m, f(.018), pl, [(0, 0), (.010, .020), (.022, .022), (.030, .016), (.040, .016)], .06, .06, lambda u, v, p, n, d=0: mz(G3, G1, min(1, max(0, .62 + .55*n[1] + .20*float(np.dot(n, S))))), esc=e1); [m.gema(q(x, y, .036), N, .0140, .010, G0, 'Metal', n=6) for x in (-.088, .088) for y in (-.268, .056)]
    aldaba(m, q(0, -.050, .044), N, U, .092)
    # la mirilla: por aquí espía, y de noche se ve la luz del farol
    x0, y0, a, b = VENTANA; ribete(m, f(.018), arco_v(.014), .0185, lambda u, k, cc, n: mz(G2, G1, min(1, max(0, .55 + .6*n[1]))), cerrada=True, alza=.008, paso=.07, esc=e1, n=6)
    for x in (-.052, .052): m.tubo([q(x0 + x, y0 - b - .010, .012), q(x0 + x, y0 + b*.98, .012)], [.0125]*2, A4, 'Metal', n=6)
    m.tubo([q(x0 - a - .010, y0 + .010, .012), q(x0 + a + .010, y0 + .010, .012)], [.0115]*2, A4, 'Metal', n=6)
    if ventana_luz: placa(m, f(-.012), arco_v(.004), du=.09, dv=.08, grosor=.004, col=lambda *q_: V(1, 1, 1)*ventana_luz, mat='Vidrio', esc=e1, jit=.10, cara_interior=False)
    # los golpes de la avalancha: tres rayones y una abolladura
    for i in range(3): m.trazo([(q(-.300 + .045*i + .115*t, -.215 - .150*t - .018*i, .0185), N) for t in np.linspace(0, 1, 7)], .0085, .0045, A4, 'Metal', lambda w: math.sin(math.pi*(.08 + .84*w))**.6)
    # ---- por detrás
    v = lambda x, y, z=0.0: q(x, y, -.066 - z)
    for y in (.150, -.500): m.caja(v(0, y, .018), S, U, N, (PW - .030, .044, .020), lambda u, k, cc, n: mz(M2, M1, .5 + .4*n[1]), b=.25, jit=.06); [m.gema(v(x, y, .038), -N, .013, .008, A3, 'Metal', n=6) for x in (-.33, -.16, .16, .33)]
    d = uni(V(.66, .56, 0)); m.caja(v(0, -.175, .014), S*d[0] + U*d[1], uni(-S*d[1] + U*d[0]), N, (.415, .038, .016), lambda u, k, cc, n: mz(M2, M1, .45 + .4*n[1]), b=.25, jit=.06)
    # el cerrojo y las correas del brazo
    for x in (.215, .345): m.caja(v(x, .020, .022), S, U, N, (.017, .038, .026), A3, 'Metal', b=.3)
    m.tubo([v(.150, .020, .030), v(.420, .020, .030)], [.0150]*2, A1, 'Metal', n=7); m.tubo([v(.265, .020, .030), v(.265, -.030, .062)], [.0110, .0125], A1, 'Metal', n=6); bola(m, v(.265, -.034, .066), .0190, A0, 'Metal', n=7)
    for x, al in ((-.205, .085), (.075, .075)) if correas else (): P = [v(x, .062 - .135*t, .004 + al*math.sin(math.pi*t)**.8) for t in np.linspace(0, 1, 9)]; m.tubo(P, [.0100]*9, lambda u, k, cc, n: L1 if k % 2 else L2, 'Pelo', n=6, arriba=S, aplana=2.6)
    # las marcas de lo que crecían los cachorros, con su patita de tiza
    for i, (y, x) in enumerate(((-.390, -.330), (-.315, -.336), (-.215, -.328), (-.095, -.334), (.035, -.330), (.262, -.332), (.420, -.328))):
        m.trazo([(q(x - .045 + .090*t, y + .004*math.sin(t*4 + i), -.0665), -N) for t in np.linspace(0, 1, 5)], .0062, .0042, C0, 'Pelo', lambda w: .8)
        if i in (1, 3, 4, 6): k = .0150; [m.gema(q(x + .072 + a_*k, y + b_*k, -.0665), -N, r*k, .003, C0, 'Pelo', n=7) for a_, b_, r in ((0, -.35, .80), (-.85, .45, .36), (-.30, .95, .36), (.30, .95, .36), (.85, .45, .36))]
    m.luz_farol = None
    if luz: g = v(.250, .375, .0); m.tubo([v(.250, .400, -.006), v(.250, .398, .050), v(.250, .372, .064), v(.250, .356, .052)], [.0105, .0095, .0090, .0070], A3, 'Metal', n=6); m.luz_farol = farol(m, v(.250, .366, .062) + V(0, .014, 0), k=1.12, S=S)
    if nieve:                                                                                                           # nieve posada en el canto de arriba y arrimada abajo
        for i in range(15): x = -PW + PW*2*(i + .5)/15; bola(m, q(x, alto_(x) + .012, -.016 + az.uniform(-.008, .008)), (.044*az.uniform(.9, 1.3), .024*az.uniform(.8, 1.5)*nieve, .046), lambda u, k, cc, n: mz(N2, N0, min(1, max(0, .5 + .6*n[1]))), n=8, jit=.02)
        for i in range(26): a_ = az.uniform(-1, 1); l_ = 1 if i % 2 else -1; b = q(a_*(PW + .03), 0, l_*az.uniform(.03, .13)); g = az.uniform(.05, .11); m.gema(V(b[0], az.uniform(-.01, .02), b[2]), uni(V(az.uniform(-.25, .25), 1, az.uniform(-.25, .25))), g*1.5, g*.8*nieve, lambda u, k, cc, n: mz(N2, N0, min(1, max(0, .45 + .6*n[1]))), 'Pelo', n=7, h2=.03)
    m.puerta = q; return q

def borla(m, A, f, n, az, k=1.0):
    """La borla de lana roja que cuelga del pomo."""
    [guedeja(m, A + (f*math.cos(t) + n*math.sin(t))*.008, uni(-Y*.9 + (f*math.cos(t) + n*math.sin(t))*.5), -Y + f*.1, f*math.cos(t) + n*math.sin(t), .150*az.uniform(.8, 1.15), .014, .010, R2, R0 if i % 3 == 0 else R1, ese=.3) for i, t in enumerate(np.linspace(0, 2*math.pi, 10)[:-1])]; aro(m, A + Y*.004, Y, .018, .0085, G1, n=10, n2=5)

def maza(m, G, a, f, k=1.0, suelta=None):
    """La maza de siempre, de cabeza cuadrada y blanca: era el mazo con que tocaba la campana para avisar que venía la nieve."""
    a = uni(a); f = uni(np.asarray(f, float) - a*np.dot(f, a)); n = np.cross(a, f); q = lambda u, x=0.0, z=0.0: G + (a*u + f*x + n*z)*k; m.pieza('Maza', (0, 0, 0)); az = random.Random(8)
    m.tubo([q(-.250), q(.430)], [.030*k, .034*k], lambda u, i, c, nn: mz(M2, M1, .4 + .4*(i % 2)), n=8, jit=.06)
    for i, u in enumerate(np.arange(-.190, .185, .040)): m.loft([ovalo(q(u + h), f, n, r*k, r*k, n=9, p=2.2, fase=.5) for h, r in ((-.024, .030), (-.014, .0385), (.014, .0395), (.024, .031))], (L1, L2, R2)[0 if i % 4 else 2] if i % 2 == 0 else L2, jit=.05)
    m.loft([ovalo(q(u), f, n, r*k, r*k, n=9, p=2.2, fase=.5) for u, r in ((-.310, .024), (-.296, .046), (-.262, .050), (-.244, .036))], oro, 'Metal', jit=.02); aro(m, q(-.342), n, .034*k, .0110*k, G1, n=14, n2=6, arriba=a)
    for u, r in ((.205, .044), (.405, .050)): m.loft([ovalo(q(u + h), f, n, r*k*z, r*k*z, n=10, p=2.2, fase=.5) for h, z in ((-.018, .82), (-.010, 1.0), (.010, 1.0), (.018, .82))], oro, 'Metal', jit=.02)
    # la cabeza: un cubo de acero claro con bandas de oro y una punta de diamante en cada cara
    u0, u1, w = .425, .770, .158; sec = lambda u, z, b=.20: biselada(q(u), f, n, w*z*k, w*z*k, b); m.loft([sec(u0, .84), sec(u0 + .022, 1.0), sec(u1 - .022, 1.0), sec(u1, .84)], lambda u, i, c, nn: mz(A1, A0, min(1, max(0, .45 + .40*nn[1] + az.uniform(-.10, .10)))), 'Metal', jit=.03)
    for u in (u0 + .046, u1 - .046): m.loft([sec(u - .024, 1.0), sec(u - .019, 1.055), sec(u + .019, 1.055), sec(u + .024, 1.0)], oro, 'Metal', (False, False), jit=.03)
    um = (u0 + u1)/2
    for d, s_ in ((f, n), (-f, n), (n, f), (-n, f)): o = q(um); h = .064; r = .074; m.loft([np.array([o + (d*(w + z) + a*x*r*g + s_*y*r*g)*k for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]) for z, g in ((-.004, 1.0), (.008, 1.0), (h, .06))], lambda u, i, c, nn: mz(A2, A0, min(1, max(0, .45 + .5*nn[1] + .12*(i % 2)))), 'Metal', jit=.05)
    m.loft([sec(u1 - .002, .60, .25), sec(u1 + .020, .56, .25), sec(u1 + .062, .16, .25)], oro, 'Metal', jit=.03)
    if suelta is None: borla(m, q(-.376), f, n, az)
    return q(um)


# ------------------------------------------------------------------------------ la frazada
def ajedrez(t, n): return int(math.floor(t*n)) % 2
AGARRA_F = [V(.405*math.cos(math.pi*u), 1.452 - .020*math.sin(math.pi*u), .070 - .392*math.sin(math.pi*u)) for u in np.linspace(0, 1, 9)]
def frazada(m, E, viento=V(.4, 0, -1.4), largo=1.140, segundos=2.8, choca=()):
    """La frazada roja del refugio, de lana gruesa: la montaña con su nieve, el sol que le sale por detrás y, al pie, la casita con la ventana prendida. Así la
    recuerda. Atrás va abierta desde la cintura, con el tajo ribeteado en lana y un botón arriba: por ahí le sale la cola, y nada se atraviesa."""
    from pano import Pano, elipsoide, capsula
    F_, C_, CO, R0 = 19, 28, 14, 7; U = np.r_[np.linspace(0, .5, CO), np.linspace(.5, 1, CO)]; base = [curva(list(zip(np.linspace(0, 1, 9), AGARRA_F)), u) for u in U]; an = 1.248; pl = [[((u - .5)*an*(1 + .24*r/(F_ - 1)), -largo*r/(F_ - 1)) for u in U] for r in range(F_)]; pa = Pano(pl, gravedad=13.0, aire=3.0, doblez=.16, roce=.2, freno=1.3, corte=(CO, R0))
    fu = [uni((b - V(0, b[1], 0))*V(1, 0, 1)) for b in base]; ag = np.array([E.mundo('Pecho', b) + E.giro('Pecho', d)*(.010 + .010*math.cos(u*2*math.pi*5)) for b, d, u in zip(base, fu, U)]); T_ = E.W['Pecho']; X0 = np.array([[ag[c] - T_[:, 1]*largo*r/(F_ - 1)*.98 + E.giro('Pecho', fu[c])*(.10*min(1, r/3)) + E.giro('Pecho', X)*(.10*min(1, max(0, r - R0 + 1)/3)*(1 if c < CO else -1)*max(0, 1 - abs(c - CO + .5)/6)) for c in range(C_)] for r in range(F_)]); pa.poner(X0); b = lambda pz, x, r: elipsoide(E.mundo(pz, x), E.W[pz], r)
    ch = [b('Pecho', V(0, 1.260, .000), (.468, .28, .368)), b('Pecho', V(0, 1.340, -.005), (.440, .15, .350)), b('Torso', V(0, 1.040, .000), (.418, .24, .352)), b('Cadera', V(0, .830, -.005), (.392, .19, .345)), b('Cuello', V(0, 1.520, .01), (.30, .13, .26))]
    for l, sg in (('D', 1), ('I', -1)): ch += [elipsoide(E.mundo('Hombrera' + l, HOMBRO*V(sg, 1, 1)), np.eye(3), (.262, .240, .262) if sg > 0 else (.236, .225, .244)), capsula(E.pos['Brazo' + l], E.pos['Antebrazo' + l], .205, .155), capsula(E.pos['Muslo' + l], E.pos['Canilla' + l], .235, .185)]
    ch += list(choca)
    if E.cola_w is not None:                                                                                             # la cola: la raíz abre el tajo y la vuelta queda por fuera de la tela
        q = [curva([(i/(len(E.cola_w) - 1), x) for i, x in enumerate(E.cola_w)], i/9) for i in range(10)]; ch += [capsula(q[i], q[i + 1], (.125, .140, .150, .160, .165, .165, .160, .150, .135)[i], (.140, .150, .160, .165, .165, .160, .150, .135, .11)[i]) for i in range(9)]
    for i in range(int(segundos*60)): t = i/60; pa.paso(ag, ch, 1/60, np.asarray(viento, float)*(1 + .30*math.sin(t*3.1) + .12*math.sin(t*7.3)))
    return teje(m, pa.malla(), E.mundo('Pecho', V(0, 1.1, 0)), E.giro('Pecho', X), an, largo)

def teje(m, Q, centro, ejex, an=1.248, largo=1.140, pieza='Frazada'):
    """La frazada dibujada sobre su forma Q (19 filas por 28 columnas; las dos del medio van juntas hasta la fila 7 y ahí empieza el tajo)."""
    F_, C_ = Q.shape[:2]; CO, R0 = C_//2, 7; U = np.r_[np.linspace(0, .5, CO), np.linspace(.5, 1, CO)]; du = np.gradient(Q, axis=1); dv = np.gradient(Q, axis=0); N = np.cross(du, dv); N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True)); N *= np.sign(np.sum(N*(Q - centro), axis=2).mean() or 1); m.pieza(pieza, (0, 0, 0))
    def tono(u, v, c, n):
        if u > .955: return C1
        if u > .895: return G1 if ajedrez(v, 26) else R4
        if v < .040 or v > .960 or (abs(v - .5) < .030 and u > (R0 - .02)/(F_ - 1)): return C1
        if v < .075 or v > .925 or (abs(v - .5) < .050 and u > (R0 - .9)/(F_ - 1)): return R4
        return mz(R2, R1, .30 + .35*(int(u*17) % 2) + .20*(int(v*27) % 2))
    for r0, r1, c0, c1 in ((0, R0, 0, C_), (R0, F_ - 1, 0, CO), (R0, F_ - 1, CO, C_)):                                  # entera arriba y, desde la cintura, dos paños
        cs = [c for c in range(c0, c1) if not (r0 == 0 and c == CO)]; u0, u1, v0, v1 = r0/(F_ - 1), r1/(F_ - 1), U[c0], U[c1 - 1]; tela(m, [[(Q[r, c], N[r, c]) for c in cs] for r in range(r0, r1 + 1)], .018, lambda u, v, cc, n, u0=u0, u1=u1, v0=v0, v1=v1: tono(u0 + u*(u1 - u0), v0 + v*(v1 - v0), cc, n), jit=.06)
    def f(v, u):                                                                                                       # v a lo ancho (0 a 1), u de arriba abajo: la tela por fuera
        x, y = (min(CO - 1.001, max(0, v*2*(CO - 1))) if v < .5 else min(C_ - 1.001, CO + (v - .5)*2*(CO - 1))), min(F_ - 1.001, max(0, u*(F_ - 1))); i, j = int(y), int(x); a, b_ = y - i, x - j; w = ((1 - a)*(1 - b_), (1 - a)*b_, a*(1 - b_), a*b_); I = ((i, j), (i, j + 1), (i + 1, j), (i + 1, j + 1)); return sum(k*Q[q] for k, q in zip(w, I)) + uni(sum(k*N[q] for k, q in zip(w, I)))*.019, uni(sum(k*N[q] for k, q in zip(w, I)))
    esc = (an*1.08, largo); la = 1.0 if np.dot(Q[2, -1] - Q[2, 0], ejex) < 0 else -1.0                         # al mirarla de atrás, que el dibujo quede derecho
    cv, cu, es = .248, .640, .76                                                                                        # el dibujo va en el paño de su izquierda: al otro lado cae la cola
    def bord(P, col, alto=.008, alza=0.0, mat='Pelo'): r = region([(cv + la*x*es/esc[0], cu - y*es/esc[1]) for x, y in P]); bisel(m, f, r, [(0, 0), (.005, alto), (.016, alto)], 1/26, 1/18, (lambda *q: col) if not callable(col) else (lambda u, v, p, n, d=0: col(la*(u - cv)*esc[0]/es, (cu - v)*esc[1]/es)), mat, esc=esc, jit=.05, alza=alza)
    so = [(.095 + .118*math.cos(t), .135 + .118*math.sin(t)) for t in np.linspace(0, 2*math.pi, 21)[:-1]]; bord(so, G1, .007)
    for i in range(11): t = math.radians(-22 + 224*i/10); r0, r1 = .140, .185 if i % 2 else .205; d_ = V(math.cos(t), math.sin(t), 0); e_ = V(-d_[1], d_[0], 0)*.0125; o = V(.095, .135, 0); bord([tuple((o + d_*r0 + e_)[:2]), tuple((o + d_*r1)[:2]), tuple((o + d_*r0 - e_)[:2])], G1, .006)
    MO = [(-.330, -.205), (-.225, -.050), (-.180, -.085), (-.040, .160), (.045, .030), (.085, .060), (.160, -.060), (.200, -.030), (.330, -.205)]; bord(MO, lambda x, y: mz(A3, A2, min(1, max(0, .5 - 2.2*x + .6*y))), .011, .004)
    bord([(-.113, .032), (-.040, .160), (.014, .077), (-.008, .040), (-.030, .066), (-.056, .018), (-.080, .050)], C0, .006, .014); bord([(-.254, -.093), (-.225, -.050), (-.203, -.067), (-.216, -.094), (-.232, -.080)], C0, .005, .014); bord([(.183, -.042), (.200, -.030), (.226, -.065), (.208, -.078), (.196, -.060)], C0, .005, .014)
    bord([(-.330, -.205), (.330, -.205), (.330, -.232), (-.330, -.232)], C0, .008, .006)
    ca = lambda P: [(x*1.0 + .060, y - .152) for x, y in P]; bord(ca([(-.048, -.052), (.048, -.052), (.048, .016), (-.048, .016)]), M1, .007, .016); bord(ca([(-.068, .012), (.068, .012), (0, .070)]), M3, .009, .018); bord(ca([(-.014, -.038), (.014, -.038), (.014, -.004), (-.014, -.004)]), V(1, 1, 1), .003, .026, 'Vidrio')
    for v, u, k in ((.13, .36, .024), (.84, .26, .024), (.60, .60, .020), (.87, .52, .024), (.36, .30, .020), (.70, .36, .022), (.74, .74, .024), (.61, .82, .020), (.88, .80, .020)): P = [(math.cos(math.pi*i/6 + math.pi/2)*(1 if i % 2 == 0 else .40)*k, math.sin(math.pi*i/6 + math.pi/2)*(1 if i % 2 == 0 else .40)*k) for i in range(12)]; r = region([(v + x/esc[0], u - y/esc[1]) for x, y in P]); bisel(m, f, r, [(0, 0), (.004, .005)], 1/26, 1/16, lambda *q: C0, 'Pelo', esc=esc, jit=.04)              # copos de nieve
    p, n = f(.499, (R0 - .55)/(F_ - 1)); p2, _ = f(.501, (R0 - .55)/(F_ - 1)); p = (p + p2)/2; m.gema(p - n*.002, n, .026, .016, G1, 'Metal', n=8); m.gema(p + n*.012, n, .012, .006, G2, 'Metal', n=6)      # el botón que cierra el tajo por arriba
    for sg, v0 in ((-1, .470), (1, .530)):                                                                              # puntadas de lana a los dos lados
        for r in np.arange(R0 + .6, F_ - 2.4, .95): a_, n = f(v0, r/(F_ - 1)); b_, _ = f(v0 + sg*.022, (r + .28)/(F_ - 1)); m.tubo([a_ + n*.001, (a_ + b_)/2 + n*.007, b_ + n*.001], [.0052, .0062, .0052], R1, 'Pelo', n=5, jit=.03)
    az = random.Random(3)
    for c in np.r_[np.linspace(0, .494, 23), np.linspace(.506, 1, 23)]: p, n = f(c, .999); q, _ = f(c, .93); d = uni(p - q); m.mechon(p - n*.017 - d*.01, uni(d + V(az.uniform(-.2, .2), -.15, 0)), .078*az.uniform(.85, 1.15), .014, .009, C2, C0, arriba=n, quilla=.8, perfil=((0, .6), (.5, 1), (.85, .9), (1, .3)))                  # flecos
    return Q


def armar(m, desnudo=False):
    import mastin_tibetano_pelaje as PJ
    for d in (EJES_MANO, EJE_OJO): d.clear()
    cuerpo(m, desnudo); cabeza(m)
    for f in (oreja, ojo, mancha):
        for s in (1, -1): f(m, s)
    [cerrados(m, s, GESTO['ojos'] == 'feliz') for s in (1, -1) if GESTO.get('ojos') in ('feliz', 'dormido')]; arrugas(m); pelusa(m); barba(m); bigotes(m)
    for s in (1, -1):
        brazo(m, s, desnudo); q = pierna(m, s, desnudo); PJ.brazo_pelo(m, s, desnudo); PJ.pierna_pelo(m, s, desnudo)
        if desnudo: PJ.hombro_peludo(m, s); PJ.pata_pelo(m, s, TOBILLO[0]*s)
        else: brazal(m, s); bota(m, s, *q); hombrera(m, s)
    if desnudo: [m.piezas[n].update(caras=[]) for n in ('Torso', 'Pecho')]; PJ.torso(m); PJ.caderas(m); PJ.jopo(m)
    else: peto(m); collar(m); cinto(m); panio(m); colgados(m); casco(m, viento=GESTO.get('bandera', V(.6, 0, -.3)))

def ase(sg, Q, a, d, cierra=1.0, polo=(.9, -.55, -.35), w='R'):
    """La mano en un mango: Q es el punto del mango, a hacia dónde apunta el pulgar y d hacia dónde van los dedos."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); n = np.cross(d, a)*sg; return man(tuple(np.asarray(Q, float) - (d*.098 + n*.074)*KM), tuple(a), tuple(d), cierra, w, polo=polo)
def en_puerta(P, x, y, z): c, N, U = (np.asarray(k, float) for k in P); N = uni(N); U = uni(U - N*np.dot(U, N)); return c + np.cross(U, N)*x + U*y + N*z

def quieto():
    """Parado como en el juego: la puerta en el brazo izquierdo y la maza derecha en la mano, para compararlo con el de hoy."""
    P = (V(.930, .800, .130), V(.74, 0, .67), Y); p = con(cadera=(0, -.018, 0), giro=(0, 0, 0), torso=(0, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.030, 0, .015, 0, 16), pieI=pie(-.030, 0, -.015, 0, -16), manoD=ase(1, en_puerta(P, -.075, .010, -.200), (-.25, .15, .95), (.10, -.98, .12), .95, polo=(1.0, -.2, -.6)), manoI=ase(-1, V(-.800, .985, .330), uni(V(-.26, .95, .10)), (.55, .10, .80), polo=(.9, -.7, -.5)))
    return dict(p=p, viento=V(.05, 0, -.05), frazada=V(.10, 0, -.55), puerta=P, maza=1, gesto=dict(labio=.22))

def heroe():
    """Plantado: la puerta clavada en la nieve, la maza apoyada en el suelo y los pies abiertos. Todo vuela con la ventisca menos él. (Se mira girado 22 grados.)"""
    P = (V(1.110, .715, .080), V(-.40, .03, .92), V(-.050, 1, -.04)); p = con(cadera=(.020, -.050, 0), giro=(-2, 0, 1), torso=(-4, -4, 0), cabeza=(-3, -17, 2), parpadoD=.32, parpadoI=.32, cejaD=-.01, cejaI=-.01, cenoD=9, cenoI=9, orejaD=(-6, 4, 4), orejaI=(-6, 10, 4), pieD=pie(.095, 0, .090, 0, 12), pieI=pie(-.105, 0, -.030, 0, -30),
            manoD=man(tuple(en_puerta(P, -.270, .805, -.165)), (-.86, .16, -.10), (.02, -.34, .94), .34, 'R', polo=(.55, -.05, -1.25)), manoI=ase(-1, V(-.830, .800, .330), uni(V(.05, 1, -.06)), (.62, -.10, .78), polo=(1.0, -.25, -.65)))
    return dict(p=p, viento=V(-.42, .10, -.20), frazada=V(-3.9, -.2, -2.5), puerta=P, maza=-1, op_puerta=dict(nieve=1.0, ventana_luz=1.0), gesto=dict(labio=.32, bandera=V(-1, .10, -.45)))

def portazo():
    """Golpe de escudo: mete el hombro y le cierra la puerta en la cara al rival."""
    P = (V(.400, .840, 1.200), V(.22, .10, 1), V(.03, 1, -.12)); p = con(raiz=(0, 0, 0), cadera=(-.040, -.190, .060), giro=(15, -16, 0), torso=(14, -14, 0), cabeza=(-2, 6, -5), boca=30, parpadoD=.24, parpadoI=.24, cejaD=-.03, cejaI=-.03, cenoD=13, cenoI=13, orejaD=(-26, 16, -8), orejaI=(-26, 16, -8), pieD=pie(.020, 0, .470, 0, 8), pieI=pie(-.120, 0, -.450, 34, -34),
            manoD=ase(1, en_puerta(P, .000, .140, -.215), (-.95, .20, .10), (.05, .25, .95), 1.0, polo=(1.0, -.1, -.5)), manoI=ase(-1, V(-.960, 1.310, -.420), uni(V(-.50, .72, -.48)), (-.30, .30, .85), polo=(1.0, .2, -.5)))
    return dict(p=p, viento=V(.10, .30, -.75), frazada=V(-.5, 1.3, -3.2), puerta=P, maza=1, op_puerta=dict(luz=False), gesto=dict(boca='abierta', labio=.5, bandera=V(.10, .15, -1)))

def noche():
    """Su secreto: de noche, sentado al reparo de su puerta, abrazado al farol. No le teme a nada… menos a la oscuridad."""
    P = (V(.980, .735, -.060), V(-.72, 0, -.70), V(.02, 1, .02)); L = V(.010, 1.020, .640)
    p = con(cadera=(0, -.520, -.040), giro=(-6, 0, 2), torso=(13, 0, -3), cabeza=(10, 2, 6), parpadoD=.34, parpadoI=.34, cejaD=.06, cejaI=.06, cenoD=-13, cenoI=-13, orejaD=(8, -4, 2), orejaI=(8, -4, 2), pieD=pie(.080, .045, .460, 0, 26, -60), pieI=pie(-.080, .045, .460, 0, -26, -60), manoD=man((.250, .690, .520), (.05, .80, .55), (-.80, .10, .55), .46, 'R', polo=(1.0, -.4, -.4)), manoI=man((-.250, .690, .520), (-.05, .80, .55), (.80, .10, .55), .46, 'R', polo=(1.0, -.4, -.4)))
    return dict(p=p, viento=V(.04, 0, -.05), frazada=V(.05, 0, -.30), cola=[(-.020, .300, -.300), (-.160, .230, -.460), (-.420, .200, -.480), (-.680, .200, -.300), (-.780, .210, .020), (-.700, .210, .320), (-.500, .220, .520), (-.300, .240, .620)], op_cola=dict(vent=(-.25, .75, .25), cae=.55), puerta=P, op_puerta=dict(luz=False), farol=(L, 1.45), gesto=dict(pupila=15.0, mirada=(0, -5)))

def mirilla():
    """¿Quién es? Tocaron la aldaba y se asoma a mirar. Cree que detrás de la puerta no se le ve nada."""
    P = (V(-.140, .725, 1.080), V(0, .02, 1), V(.015, 1, -.02)); p = con(cadera=(0, -.515, -.200), giro=(17, 0, 0), torso=(20, 0, 0), cabeza=(6, 0, 0), parpadoD=.05, parpadoI=.02, cejaD=.08, cejaI=.10, orejaD=(0, 0, 10), orejaI=(0, 0, 10), pieD=pie(.120, 0, .040, 0, 26), pieI=pie(-.120, 0, .040, 0, -26), manoD=man(tuple(en_puerta(P, PW + .125, .230, -.135)), (.05, .99, -.05), (.02, .05, 1), .42, 'R', polo=(1.0, -.4, -.3)), manoI=man((-.720, .620, .260), (.3, .3, .9), (-.12, -.98, .15), .35, polo=(1.0, -.2, -.5)))
    return dict(p=p, viento=V(.04, 0, -.05), frazada=V(.05, 0, -.45), puerta=P, op_puerta=dict(nieve=.7, luz=False), gesto=dict(pupila=10.0, mirada=(0, 2), bandera=V(.5, 0, -.2)))

def caras():
    """Las caras: las manchas de fuego suben, bajan y se fruncen, los belfos se levantan, y las orejas dicen el resto. Todas sobre la misma postura."""
    o = {}
    for n, g, k in (('contento', dict(boca='feliz', ojos='feliz'), dict(boca=24, cejaD=.10, cejaI=.10, cabeza=(-3, 0, 9), orejaD=(-4, 6, 6), orejaI=(-4, 6, 6))),
                    ('gruñe', dict(boca='gruñe', labio=.85), dict(boca=9, cenoD=16, cenoI=16, cejaD=-.04, cejaI=-.04, parpadoD=.30, parpadoI=.30, cabeza=(6, 0, 0), orejaD=(-14, 10, -4), orejaI=(-14, 10, -4))),
                    ('ladra', dict(boca='abierta', labio=.45), dict(boca=40, cenoD=8, cenoI=8, parpadoD=.18, parpadoI=.18, cabeza=(-12, 0, -4), orejaD=(-20, 14, -6), orejaI=(-20, 14, -6))),
                    ('asustado', dict(pupila=6.5, mirada=(10, 4)), dict(cenoD=-27, cenoI=-27, cejaD=.13, cejaI=.13, parpadoD=-.12, parpadoI=-.12, cabeza=(13, -9, -7), torso=(6, 0, 0), orejaD=(16, -16, 0), orejaI=(16, -16, 0)))):
        d = quieto(); d['p'] = con(d['p'], **k); d['gesto'] = g; o[n] = (lambda d=d: d)
    return o

def solo():
    """Sin nada puesto: solo él."""
    d = quieto(); d['p'] = con(d['p'], manoD=BASE['manoD'], manoI=BASE['manoI']); [d.pop(k) for k in ('puerta', 'maza', 'frazada')]; d['desnudo'] = True; return d

def firme():
    """Sin nada, igual es una montaña: los puños en la cintura, el pecho afuera y el viento que le pasa por el lado."""
    p = con(cadera=(.030, -.022, 0), giro=(-3, 0, 2), torso=(-7, -5, -2), cabeza=(-5, 1, 2), parpadoD=.30, parpadoI=.30, cejaD=.01, cejaI=.01, cenoD=9, cenoI=9, orejaD=(-4, 5, 4), orejaI=(-6, 8, 4), pieD=pie(.060, 0, .070, 0, 18), pieI=pie(-.075, 0, -.040, 0, -28),
            manoD=man((.545, .925, .130), (.10, .55, -.80), (-.80, -.42, .40), .92, polo=(1.0, .05, -.55)), manoI=man((-.500, .915, .130), (-.10, .55, -.80), (.80, -.42, .40), .92, polo=(1.0, .05, -.55)))
    return dict(p=p, viento=V(-.34, .08, -.22), desnudo=True, gesto=dict(labio=.42, mirada=(0, -3)))

def sentado():
    """Sentado y contento, saludando: se le ven las almohadillas y las patas de nieve."""
    p = con(cadera=(0, -.560, -.040), giro=(-9, 0, 0), torso=(8, 0, -2), cabeza=(-3, -4, 8), boca=22, parpadoD=.10, parpadoI=.10, cejaD=.09, cejaI=.07, orejaD=(-6, 6, 8), orejaI=(2, 0, 2), pieD=pie(.150, .045, .470, 0, 30, -62), pieI=pie(-.150, .045, .470, 0, -30, -62),
            manoD=man((.800, 1.230, .330), (-.80, .30, -.10), (.16, 1, .10), .12, polo=(1.0, -.7, -.1)), manoI=man((-.300, .470, .330), (.55, .60, .20), (.42, -.42, .80), .34, 'R', polo=(1.0, -.1, -.5)))
    return dict(p=p, viento=V(.04, .04, -.06), desnudo=True, gesto=dict(boca='feliz'))

def ladrido():
    """El ladrido que baja por el valle: se le eriza la melena y retumba todo."""
    p = con(cadera=(0, -.130, .050), giro=(15, 10, 0), torso=(10, 10, 0), cabeza=(-19, -9, -3), boca=44, parpadoD=.20, parpadoI=.20, cenoD=10, cenoI=10, cejaD=.02, cejaI=.02, orejaD=(20, -46, 10), orejaI=(20, -46, 10), pieD=pie(.060, 0, .330, 0, 14), pieI=pie(-.120, 0, -.330, 24, -32),
            manoD=man((.930, .800, .020), (-.10, .35, .95), (.42, -.86, .28), .55, polo=(1.0, .1, -.8)), manoI=man((-.900, .860, -.260), (.10, .35, .95), (-.42, -.86, .28), .55, polo=(1.0, .1, -.8)))
    return dict(p=p, viento=V(0, .22, -.42), eriza=.34, desnudo=True, gesto=dict(boca='abierta', labio=.5))
POSES = dict(quieto=quieto, heroe=heroe, portazo=portazo, noche=noche, mirilla=mirilla, solo=solo, firme=firme, sentado=sentado, ladrido=ladrido, **caras())

def construir(pose='quieto', luz=90, sin=()):
    d = POSES[pose](); GESTO.clear(); GESTO.update(d.get('gesto', {})); m = Modelo(NOMBRE, 5); materiales(m); des = d.get('desnudo', False); armar(m, des); E = Pose(m, d['p']); E.cola = [np.array(q, float) for q in d['cola']] if d.get('cola') else [E.mundo('Cadera', q) for q in COLA_ALTA]; E.cola_w = E.cola if not d.get('cola') and 'cola' not in sin else None
    if 'melena' not in sin: melena(m, E, d['viento'], d.get('eriza', 0.0), not des)
    if 'cola' not in sin: cola(m, E.cola, d['viento'], **d.get('op_cola', {}))
    if d.get('frazada') is not None and 'frazada' not in sin: frazada(m, E, d['frazada'])
    if d.get('puerta') is not None and 'puerta' not in sin: puerta(m, *d['puerta'], **d.get('op_puerta', {}))
    if d.get('maza') and 'maza' not in sin:
        if d['maza'] in (1, -1): dd, n, t = EJES_MANO['I']; W0 = MUNECA*V(-1, 1, 1); E.maza = (E.mundo('ManoI', AGARRE(W0, dd, n)), E.giro('ManoI', t)*d['maza'], E.giro('ManoI', dd))
        else: E.maza = d['maza']
        maza(m, *E.maza)
    if d.get('farol'): m.pieza('Farol', (0, 0, 0)); E.luz = farol(m, d['farol'][0], k=d['farol'][1])
    if luz: m.hornear_luz(sin_mats=LUCES, dirs=luz)
    m.pose = E; return m

if __name__ == '__main__':
    import mastin_tibetano as G
    sal = next(a for a in sys.argv[1:] if not a.startswith('--')); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G.construir(op.get('pose', 'quieto'), int(op.get('luz', 90)), tuple(op.get('sin', '').split(','))); print(m.escribir(sal))
