"""Maine Coon, corazón de león: boceto en 3D del guerrero que uno juega, con el estilo del ratón ladrón (prismas.py y placas.py).

Creció oyendo que los Maine Coon vienen de los leones, y se lo tomó muy en serio: se peina la melena, lleva un león de oro en el hombro y se guarda la
mantita de cuando era gatito, que antes lo tapaba entero y ahora apenas le sirve de capa. En el mandoble cuelga el cascabel de su primer collar.

Es el mismo de hoy: naranjo atigrado, gola crema, pinceles negros en las orejas, ojos amarillos, armadura azul con oro y mandoble celeste.

  python3 herramientas/maine_coon.py salida.glb [--pose=heroe] [--partes=cabeza,ojos]

Se arma ya en su pose (no trae animaciones): las piezas rígidas las acomoda bipedo.py y lo blando (melena, cola, mantita) se hace en el lugar.
Mira hacia +Z; D es +X (su izquierda, la del león) e I es -X (su derecha, la del mandoble).
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from placas import superficie, linea, franja, region, placa, ribete, bisel
from raton_ladron import bola, escalar, aro, disco, tela, costura, estrella, cuerda
from gallo_espartano import polar, tabla, anillos, alrededor, gau, lengua
from lobo_feroz import mechas, tono, MECHA

X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
NOMBRE = 'Maine_Coon'
O0, O1, O2, O3, O4, O5, O6 = (rgb(c) for c in ('#ffd58e', '#f9ad4c', '#ec8426', '#cb5f16', '#8d3a10', '#5a230d', '#29120b'))      # pelaje: de miel a tizón
C0, C1, C2, C3 = (rgb(c) for c in ('#fff6e6', '#fbe6c2', '#e8c997', '#c39a64'))                                      # crema
A0, A1, A2, A3, A4 = (rgb(c) for c in ('#b9cae6', '#6d85b2', '#41568a', '#2b3b66', '#182241'))                       # acero azul
G0, G1, G2, G3 = (rgb(c) for c in ('#fff3ae', '#ffd25c', '#dd9b30', '#8c581b'))                                      # oro
B0, B1, B2, B3, B4 = (rgb(c) for c in ('#f7fdff', '#c6ecff', '#8ccff5', '#4f97d2', '#2c5e96'))                       # la hoja del mandoble
L0, L1, L2, L3 = (rgb(c) for c in ('#c07c49', '#874d2c', '#58331e', '#301b12'))                                      # cuero
T0, T1, T2, T3, T4 = (rgb(c) for c in ('#6fd0c4', '#35a39f', '#227b80', '#155460', '#0c313b'))                       # la mantita
R0, R1, R2, R3 = (rgb(c) for c in ('#ff7a63', '#e23a32', '#a81f28', '#64111b'))                                      # cinta y lana roja
K0, K1, K2 = (rgb(c) for c in ('#ffbcae', '#ea8d88', '#b4585e'))                                                      # rosado
U0, U1, U2 = (rgb(c) for c in ('#5a4a48', '#2c2020', '#120c0d'))                                                      # negro tibio: pinceles, borde de los ojos
BOCA, LENGUA, ENCIA = rgb('#4e0c1c'), rgb('#ee6d7c'), rgb('#a63a46')
LUCES = ('Ojo', 'Iris', 'IrisMedio', 'IrisLuz', 'Brillo', 'Filo', 'Fuego', 'Chispa', 'Sol', 'Ambar', 'Hojas')


def materiales(m):
    m.material('Pelo', (0.56, 0.56, 0.56), rug=0.85)
    m.material('Metal', (0.62, 0.62, 0.62), met=0.42, rug=0.28)
    m.material('Hoja', (0.66, 0.68, 0.72), met=0.50, rug=0.20)
    m.material('Piel', (0.56, 0.56, 0.56), rug=0.45)
    m.material('Ojo', (0.30, 0.30, 0.26), emis=(0.62, 0.58, 0.44), fuerza=1.0, rug=0.4)
    m.material('Iris', (0.10, 0.05, 0.01), emis=(0.95, 0.26, 0.012), fuerza=1.0, rug=0.4)
    m.material('IrisMedio', (0.10, 0.07, 0.01), emis=(1.0, 0.47, 0.025), fuerza=1.0, rug=0.4)
    m.material('IrisLuz', (0.10, 0.08, 0.02), emis=(1.0, 0.74, 0.12), fuerza=1.05, rug=0.4)
    m.material('Brillo', (0.10, 0.10, 0.10), emis=(1.0, 1.0, 1.0), fuerza=1.2, rug=0.4)
    m.material('Filo', (0.10, 0.14, 0.18), emis=(0.30, 0.66, 1.0), fuerza=1.05, rug=0.4)
    m.material('Fuego', (0.12, 0.05, 0.01), emis=(1.0, 0.095, 0.006), fuerza=1.30, rug=0.6)
    m.material('Chispa', (0.10, 0.07, 0.01), emis=(1.0, 0.36, 0.025), fuerza=1.35, rug=0.6)
    m.material('Sol', (0.12, 0.09, 0.02), emis=(1.0, 0.78, 0.26), fuerza=1.45, rug=0.6)
    m.material('Ambar', (0.12, 0.05, 0.01), emis=(1.0, 0.30, 0.02), fuerza=0.9, rug=0.3)
    m.material('Hojas', (0.05, 0.12, 0.02), emis=(0.10, 0.62, 0.05), fuerza=1.0, rug=0.6)


# ------------------------------------------------------------------------------ pelo largo
GUEDEJA = ((0, .50), (.10, .78), (.24, .98), (.42, 1.0), (.60, .84), (.78, .56), (.91, .26), (1, 0))
def guedeja(m, p, d0, d1, n0, L, w, g, c0, c1, perfil=GUEDEJA, mat='Pelo', quilla=.55, ese=0.0, jit=None, jit_p=.08, punta=None):
    """Mechón largo que se curva: sale hacia d0 y termina yendo hacia d1. n0: hacia dónde mira la quilla. ese: vuelta contraria en la punta, para que haga una S."""
    d0, d1 = uni(d0), uni(d1); K = 28; x = np.asarray(p, float).copy(); P, D = [x.copy()], [d0]; lado = uni(cruz(d0, d1)) if np.linalg.norm(cruz(d0, d1)) > 1e-3 else marco(d0, n0)[0]; q = cruz(lado, uni(d0 + d1))
    for i in range(K): u = (i + .5)/K; d = uni(mz(d0, d1, suave(min(1, u*1.15))) - q*ese*math.sin(math.pi*u)*(u - .45)*2.2); x = x + d*L/K; P.append(x.copy()); D.append(d)
    secs = []; N = np.asarray(n0, float)
    for u, f in perfil:
        i = u*K; a = int(min(K - 1, i)); c = mz(P[a], P[a + 1], i - a); S, N = marco(D[min(K, a + 1)], N); secs.append(np.array([c + S*w*f, c + N*g*f, c - S*w*f, c - N*g*quilla*f]))
    if punta is None: m.loft(secs, [c0, mz(c0, c1, .35), c1], mat, (True, False), jit, jit_p)
    else: m.loft(secs[:-2], [c0, mz(c0, c1, .35), c1], mat, (True, True), jit, jit_p); m.loft(secs[-3:], punta, mat, (False, False), jit, jit_p)
    return P[-1]


# ------------------------------------------------------------------------------ cabeza
HC = V(0, 1.760, .100)
def h_(x, y, z): return HC + V(x, y, z)
#          z     y     lado  arriba abajo
CRANEO = [(-.305, .015, .095, .090, .090), (-.275, .015, .190, .165, .160), (-.185, .018, .292, .245, .225), (-.060, .018, .345, .280, .252), (.060, .008, .348, .275, .258), (.155, -.008, .318, .248, .245), (.225, -.028, .270, .205, .210), (.280, -.046, .205, .150, .160), (.312, -.058, .140, .095, .105)]
def color_cabeza(u, k, c, n):
    q = c - HC
    if GESTO.get('boca') == 'abierta' and n[1] < -.30 and q[2] > .02 and abs(q[0]) < .165: return BOCA
    if q[1] < -.13 or (q[2] > .16 and q[1] < -.02): return C1
    return mz(O2, O1, min(1, max(0, q[2]*2.2)))

TC = V(0, -.010, .020)
def en_cara(m, az, el, piezas=('Cabeza',)):
    a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); return m.pegar(list(piezas), [HC + TC + d*1.2], [-d])[0]

def cabeza(m):
    m.pieza('Cuello', (0, 1.420, .010), 'Torso')
    m.loft([ovalo((0, y, z), X, Z, a, b, c, n=12, fase=.5) for y, z, a, b, c in ((1.340, -.005, .230, .175, .200), (1.430, .010, .205, .165, .190), (1.520, .035, .190, .165, .180), (1.600, .055, .190, .160, .175)) for b in (min(b, dict(abierta=.02 if y > 1.5 else .10 if y > 1.4 else 1).get(GESTO.get('boca'), 1)),)], lambda u, k, c, n: C1 if n[2] > .2 else O3, jit=.05)
    m.pieza('Cabeza', (0, 1.540, .050), 'Cuello'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=20, p=2.25, fase=.5) for z, y, a, b, c in (CRANEO if GESTO.get('boca') != 'abierta' else CRANEO[:4] + [(.060, .008, .348, .275, .200), (.155, -.008, .318, .248, .150), (.225, -.028, .270, .205, .124), (.280, -.046, .205, .150, .104), (.312, -.058, .140, .095, .088)])], color_cabeza)
    for sg in (1, -1):                                                                                                 # pómulos altos y bigoteras cuadradas
        m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, n=10, p=2.2, fase=.5) for z, x, y, a, b in ((-.060, .235, -.070, .060, .070), (.020, .236, -.080, .108, .118), (.115, .214, -.088, .112, .118), (.195, .172, -.094, .090, .090), (.250, .132, -.098, .050, .050))], lambda u, k, c, n: O1 if n[1] > .25 else (BOCA if GESTO.get('boca') == 'abierta' and n[1] < -.30 and abs(c[0]) < .150 and c[2] > HC[2] + .06 else C1), jit=.05)
        m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, c, n=12, p=2.6, fase=.5) for z, x, y, a, b, c in ((.180, .062, -.094, .060, .052, .056), (.240, .076, -.100, .094, .072, .078), (.310, .080, -.104, .098, .076, .082), (.362, .075, -.106, .084, .064, .072), (.392, .064, -.106, .054, .042, .048))], lambda u, k, c, n: C1 if n[1] > .3 else C0, jit=.035)
    # el puente de la nariz: ancho y recto, con la franja clara que le sube a la frente
    P = [(0, .150, .236), (0, .070, .276), (0, .000, .322), (0, -.044, .372), (0, -.060, .398)]; W_ = (.052, .062, .064, .060, .046); H_ = (.012, .030, .040, .042, .032); secs = []
    for i, (q, w, h) in enumerate(zip(P, W_, H_)): a, b = np.array(P[max(0, i - 1)]), np.array(P[min(4, i + 1)]); S, N = marco(uni(b - a), Z + Y*.6); secs.append(ovalo(h_(*q), S, N, w, h, .05, n=10, p=2.4, fase=.5))
    m.loft(secs, lambda u, k, c, n: mz(O1, C1, min(1, max(0, .35 + u*.9))) if abs(n[0]) < .75 else mz(O2, C2, min(1, u*1.1)), jit=.04)
    if GESTO.get('boca') == 'abierta':
        for sg in (1, -1):
            for j, (y0, y1) in enumerate(((-.012, .022), (.026, .062), (.064, .098))): m.trazo(m.pegar(['Cabeza'], [h_(sg*x, y0 + (y1 - y0)*t, .8) for x, t in ((.020, 0), (.046, .40), (.074, .86), (.100, 1.0))], [V(0, 0, -1)]*4), .0095 - .001*j, .006, O4, 'Pelo', lambda w: math.sin(math.pi*(.12 + .76*w)))
    mandibula(m); nariz(m)

GESTO = {}                                                    # lo que cambia en la cara según la pose: boca = sonrisa, abierta o feliz; ojos = feliz
LABIO = [(.000, -.150, .398), (.030, -.166, .396), (.062, -.174, .380), (.094, -.174, .348), (.124, -.163, .302), (.150, -.142, .248), (.168, -.114, .190)]
SONRISA = {1: .060, -1: .024}                                 # la comisura izquierda sube más: media sonrisa
def labio(sg, u, dy=0.0, dz=0.0): q = curva([(i/(len(LABIO) - 1), V(sg*x, y, z)) for i, (x, y, z) in enumerate(LABIO)], u); return h_(q[0], q[1] + dy + SONRISA[sg]*max(0, u - .35)**1.4*2.0, q[2] + dz)
def mandibula(m):
    m.en('Cabeza'); m.loft([ovalo(h_(0, y, z), X, Y, a, .024, n=10, fase=.5) for z, y, a in ((.060, -.130, .130), (.180, -.150, .130), (.290, -.156, .105), (.370, -.150, .060))], lambda u, k, c, n: BOCA if n[1] < 0 else ENCIA, 'Piel')
    abierta = GESTO.get('boca') == 'abierta'
    for sg in (1, -1):
        if abierta: m.tubo([labio(sg, i/12, -.002, .004 - .010*(i/12)) for i in range(13)], [.0110 + .0045*math.sin(math.pi*min(1, i/10)) if i < 12 else .0060 for i in range(13)], U1, 'Piel', n=6, jit=.03)
        else:                                                                                                          # la raya de la boca: media sonrisa, sube más del lado izquierdo
            L = [(.000, -.148), (.022, -.162), (.052, -.170), (.086, -.166), (.118, -.150), (.146, -.124), (.166, -.092), (.176, -.062)] if sg > 0 or GESTO.get('boca') == 'feliz' else [(.000, -.148), (.022, -.162), (.052, -.170), (.086, -.169), (.116, -.160), (.140, -.144), (.158, -.122)]
            P = m.pegar(['Cabeza'], [h_(sg*x, y, .70) for x, y in linea(L, n=3)], [V(0, 0, -1)]*(3*(len(L) - 1) + 1)); m.trazo(P, .0125, .0075, U1, 'Piel', lambda u: 1.0 - .72*max(0, u - .35)/.65)
        # los colmillos: el de la sonrisa se le asoma entero, del otro apenas la punta
        k = (.128, .128) if abierta else (.078, .040); L = k[0] if sg > 0 else k[1]; p = labio(sg, .335, .012, .008) if abierta else h_(sg*.060, -.160, .402); m.loft([np.array([p + V(math.cos(t)*w, -y, math.sin(t)*w*.8 + .010*(y/L)) for t in (2*math.pi*(q + .5)/7 for q in range(7))]) for y, w in ((-.012, .0190), (.004, .0195), (L*.45, .0150), (L*.80, .0070), (L, .0008))], [C1, C0, C0, C0, C0], 'Piel', jit=.02, jit_p=.01)
        if abierta:
            for x in (.012, .032): m.loft([biselada(h_(sg*x, -.160 - y, .378), X, Z, .0095*f, .008*f, .4) for y, f in ((-.012, 1), (.016, 1), (.024, .7))], [C1, C0, C0], 'Piel', jit=.02)
            for z, L_ in ((.262, .040), (.205, .034)): p = h_(sg*(.140 + (.262 - z)*.2), -.150, z); m.gema(p - Y*.012, -Y, .017, L_, C0, 'Piel', n=6)
    m.tubo([h_(0, -.082, .412), h_(0, -.118, .412), h_(0, -.150, .402)], [.0075, .0085, .0095], U1, 'Piel', n=5)          # el surco de la nariz a la boca
    m.pieza('Mandibula', h_(0, -.120, .060), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=12, p=2.4, fase=.5) for z, y, a, b, c in ((.020, -.190, .150, .030, .052), (.110, -.202, .160, .030, .060), (.200, -.212, .140, .034, .058), (.280, -.216, .110, .040, .054), (.340, -.214, .078, .040, .046), (.372, -.210, .042, .026, .028))], lambda u, k, c, n: mz(BOCA, C1, .0) if n[1] > .92 else mz(C1, C0, .4), jit=.04)
    if abierta: m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=12, p=2.3, fase=.5) for z, y, a, b, c in ((.040, -.140, .050, .020, .020), (.110, -.122, .078, .024, .022), (.190, -.116, .090, .024, .020), (.262, -.126, .084, .020, .016), (.318, -.138, .060, .015, .012), (.346, -.142, .028, .009, .007))], lambda u, k, c, n: mz(LENGUA, K2, .55) if abs(c[0]) < .018 and n[1] > .5 else mz(K2, LENGUA, min(1, .25 + u)), 'Piel', jit=.03)
    else: m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=10, p=2.3, fase=.5) for z, y, a, b, c in ((.110, -.166, .060, .012, .012), (.200, -.166, .066, .014, .012), (.290, -.166, .054, .012, .010), (.330, -.166, .026, .007, .006))], lambda u, k, c, n: LENGUA, 'Piel', jit=.03)
    if abierta:
        for sg in (1, -1):
            p = h_(sg*.058, -.172, .318); m.loft([np.array([p + V(math.cos(t)*w, y, math.sin(t)*w*.8) for t in (2*math.pi*(q + .5)/7 for q in range(7))]) for y, w in ((-.010, .0190), (.024, .0170), (.062, .0095), (.086, .0008))], [C1, C0, C0, C0], 'Piel', jit=.02)
            m.loft([biselada(h_(sg*.020, -.176 + y, .336), X, Z, .015*f, .008*f, .4) for y, f in ((-.006, 1), (.016, 1), (.022, .7))], [C1, C0, C0], 'Piel', jit=.02); m.tubo([h_(sg*x, y, z) for x, y, z in ((.142, -.170, .110), (.128, -.176, .200), (.100, -.178, .280), (.066, -.178, .336), (.0, -.180, .358))], [.008, .011, .011, .011, .010], U1, 'Piel', n=5)
    az = random.Random(12)
    for j, (z, L, W) in enumerate(((.335, .110, .040), (.280, .150, .062), (.215, .165, .084), (.150, .150, .100))):                                                   # la barbita
        for i, x in enumerate((-1, -.34, .34, 1) if j % 2 else (-.7, 0, .7)): m.mechon(h_(x*W*.86, -.244, z), (x*.34, -1, .10 - .10*j), L*(1 - .22*abs(x))*az.uniform(.92, 1.08), .032, .020, C1, C0, arriba=(x*.4, .1, 1), dobla=(-x*.1, 0, -.35), quilla=.5, perfil=((0, .95), (.35, 1), (.72, .58), (1, 0)))

def nariz(m):
    m.pieza('Nariz', h_(0, -.055, .390), 'Cabeza'); q = lambda z, k, dy=0.0: np.array([h_(x*k, -.058 + (y*k) + dy, z) for x, y in ((.030, .026), (.052, .018), (.056, .002), (.034, -.018), (.012, -.034), (-.012, -.034), (-.034, -.018), (-.056, .002), (-.052, .018), (-.030, .026))])
    m.loft([q(.372, 1.02), q(.404, 1.0), q(.428, .80, .001), q(.436, .48, .003)], lambda u, k, c, n: mz(K1, K0, .75) if n[1] > .45 else (mz(K1, K0, .25) if n[1] > -.1 else mz(K2, K1, .3)), 'Piel', jit=.03)
    for sg in (1, -1): m.tubo([h_(sg*.018, -.066, .431), h_(sg*.034, -.060, .422), h_(sg*.046, -.050, .408)], [.0055, .0080, .0045], mz(BOCA, U1, .5), 'Piel', n=5, aplana=.6)
    m.gema(h_(-.018, -.040, .430), uni(V(-.2, .7, .8)), .010, .004, C0, 'Brillo', n=6)

EJE_OJO = {}
def ojo(m, sg):
    """Ojo de gato: ámbar de lado a lado, pupila de raya, borde negro y la punta de afuera más alta."""
    l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*31, 9); n = uni(V(sg*.40, .10, 1)); R = .152; c = p + n*.012 - n*(R - .030); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R)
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
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(40.5, R + .004, U2, 'Pelo', anillos=(1, .9), corte=almendra(1.17)); tapa(35, R + .009, V(1, 1, 1), 'Iris', corte=almendra(1.0)); tapa(29, R + .0115, V(1, 1, 1), 'IrisMedio', (0, -3.5), ey=.86, corte=almendra(.96)); tapa(20, R + .0135, V(1, 1, 1), 'IrisLuz', (0, -7.0), ex=1.15, ey=.70, corte=almendra(.90))
    m.pieza('Pupila' + l, c, 'Cabeza'); raya = lambda x, y: (max(-11.0*(1 - (abs(y)/25)**1.8), min(11.0*(1 - (abs(y)/25)**1.8), x)) - sg*3.0, y - .5); tapa(24, R + .0165, U2, 'Pelo', ex=.7, anillos=(1, .6), corte=raya)
    tapa(6.6, R + .0215, C0, 'Brillo', (-sg*3 + 9.5, 10.5), n_=8, anillos=(1, .5)); tapa(3.0, R + .0215, C0, 'Brillo', (-sg*3 - 8.0, -9.0), n_=6, anillos=(1, .5))
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .018; filas = []
    for e, k0 in ((32, 1.016), (36, 1.018), (43, 1.002), (54, .996), (67, .980), (82, .950), (99, .905), (113, .80), (129, .54)):
        f = []
        for x, k1 in ((-62, .70), (-54, .90), (-44, 1), (-33, 1), (-22, 1), (-11, 1), (0, 1), (11, 1), (22, 1), (33, 1), (44, 1), (54, .90), (62, .70)): xx = math.radians(x); y = math.radians(e - (.0045*x*x if e < 45 else .002*x*x) + x*sg*(.13 if e < 36 else .10 if e < 45 else .05)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .008, lambda uu, v, cc, nor: U1 if uu < .16 else (O3 if uu < .28 else O2), jit=.05)
    # la ojera crema de abajo: le abre la mirada
    m.en('Cabeza'); q = []
    for x in np.linspace(-33, 33, 9): y = -31*math.sqrt(max(0, 1 - (x/46)**2)) + x*sg*.20; a, b = math.radians(x), math.radians(y); d = n*math.cos(a)*math.cos(b) + s*math.sin(a)*math.cos(b) + u*math.sin(b); q.append((c + d*(R + .002), d))
    m.trazo(q, .018, .012, C0, 'Pelo', lambda w: .35 + .75*math.sin(math.pi*w))

def feliz(m, sg):
    """Los ojos cerrados de contento: ^ ^"""
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; m.en('Cabeza')
    for k in ('Ojo', 'Pupila', 'Parpado'): m.piezas[k + l]['caras'] = []
    tapa = [[(c + (s*math.sin(a)*math.cos(b) + n*math.cos(a)*math.cos(b) + u*math.sin(b))*(R + .012), uni(s*math.sin(a)*math.cos(b) + n*math.cos(a)*math.cos(b) + u*math.sin(b))) for a in (math.radians(x) for x in np.linspace(-40, 40, 11))] for b in (math.radians(y) for y in np.linspace(34, -34, 8))]; tela(m, tapa, .004, lambda uu, v, cc, nn: mz(O1, C1, min(1, max(0, uu*1.4 - .2))), jit=.04)
    q = []
    for x, y in ((-34, -13), (-26, -3), (-15, 6), (0, 10), (15, 6), (26, -3), (34, -13)): a, b = math.radians(x), math.radians(y + x*sg*.14); q.append(c + (s*math.sin(a) + (n*math.cos(b) + u*math.sin(b))*math.cos(a))*(R + .021))
    m.tubo(q, [.008, .013, .0165, .0175, .0165, .013, .008], U2, 'Pelo', n=6, jit=0)
    if sg < 0:                                                                                                         # el tajo también se ve con el ojo cerrado
        P = []
        for x, y in linea([(10, 38), (3, 28), (-5, 17)], n=4): a, b = math.radians(x), math.radians(y); d = s*math.sin(a) + (n*math.cos(b) + u*math.sin(b))*math.cos(a); P.append((c + d*(R + .019), d))
        m.trazo(P, .0120, .012, K0, 'Piel', lambda w: math.sin(math.pi*min(1, .10 + .82*w))**.7)

def ceja(m, sg):
    l = 'D' if sg > 0 else 'I'; p, nn = en_cara(m, sg*31, 45); m.pieza('Ceja' + l, p, 'Cabeza'); P = [en_cara(m, sg*a, e) for a, e in ((11, 36), (20, 43), (31, 47), (43, 48), (56, 45))]
    for i, ((q0, n0), (q1, n1), w) in enumerate(zip(P[:-1], P[1:], (.026, .031, .029, .023))):
        d = uni(q1 - q0); L = np.linalg.norm(q1 - q0)*(1.75 if not (sg < 0 and i == 2) else 1.05)                       # la ceja derecha tiene un corte: la cicatriz
        m.mechon(q0 + n0*.016 - d*.015, d + n0*.12, L, w, .024, O5, O6, arriba=n0, dobla=-n0*.04, quilla=.3, perfil=((0, .75), (.35, 1), (.75, .66), (1, 0)))

def cicatriz(m):
    """Un tajo viejo que le cruza el párpado derecho y le sigue en la mejilla."""
    c, n, s, u, R = EJE_OJO['I']; pf = lambda w: math.sin(math.pi*min(1, .10 + .82*w))**.7
    def q(x, y): a, b = math.radians(x), math.radians(y); d = s*math.sin(a) + (n*math.cos(b) + u*math.sin(b))*math.cos(a); return c + d*(R + float(np.interp(y, [34, 44, 60, 76], [.036, .034, .031, .026]))), d
    m.en('ParpadoI'); m.trazo([q(x, y) for x, y in linea([(11, 74), (3, 61), (-6, 48), (-15, 35)], n=4)], .0125, .012, K0, 'Piel', pf)
    m.en('Cabeza'); m.trazo([en_cara(m, a, e) for a, e in linea([(-47, -3), (-50, -9), (-54, -16)], n=4)], .0115, .024, K1, 'Piel', pf)

def rayas(m):
    """El atigrado: la M de la frente, las dos rayas que salen de cada ojo y las de la coronilla."""
    m.en('Cabeza')
    def ra(L, w, col=O5, alto=.009, pf=lambda u: .30 + .80*math.sin(math.pi*min(1, .12 + .80*u))): m.trazo([en_cara(m, a, e) for a, e in linea(L, n=4)], w, alto, col, 'Pelo', pf)
    for sg in (1, -1):
        ra([(sg*8, 26), (sg*9, 38), (sg*10, 52), (sg*13, 68)], .019); ra([(sg*8, 27), (sg*14, 38), (sg*21, 46), (sg*25, 44)], .015); ra([(sg*25, 43), (sg*28, 54), (sg*36, 66)], .019)
        ra([(sg*54, 8), (sg*64, 3), (sg*76, -4), (sg*90, -12)], .024, O4); ra([(sg*52, -13), (sg*63, -18), (sg*75, -25), (sg*88, -34)], .022, O3)

def pelusa(m):
    """Pelo corto por toda la cara: nace en la nariz y corre hacia atrás, con el color de cada zona."""
    m.en('Cabeza'); az = random.Random(29); foco = h_(0, -.040, .520)
    def mata(q, L, w, g, a, b, abre=.18, sube=0.0):
        if q is None: return
        p, n = q; d = p - foco; d = uni(d - n*np.dot(d, n) + Y*sube); la = np.cross(n, d); m.mechon(p - n*.012 - d*.016, uni(d + n*abre + la*az.uniform(-.14, .14)), L*az.uniform(.88, 1.14), w, g, a, b, arriba=n, dobla=-n*.20, quilla=.4, perfil=MECHA, jit_p=.07)
    for sg in (1, -1):
        for j, e in enumerate((44, 31, 18, 5, -8, -21, -34, -46)):
            cs = ((O3, O2), (O3, O2), (O2, O1), (O2, O1), (O2, O1), (C2, C1), (C1, C0), (C1, C0))[j]; os_ = ((O5, O4), (O4, O3), (O4, O3), (O5, O4), (O4, O3), (O3, O2), (C2, C1), (C1, C0))[j]
            for i in range(5): a = 61 + 15*i + (7 if j % 2 else 0); mata(en_cara(m, sg*a, e), .125, .034, .018, *(os_ if (i + j) % 3 == 0 else cs))
        for a, e in ((44, 56), (60, 58), (76, 56), (52, 69), (72, 72)): mata(en_cara(m, sg*a, e), .120, .036, .020, O3, O2)
        for a, e in ((18, -1), (45, -12), (56, -9)): mata(en_cara(m, sg*a, e), .070, .024, .010, C1, C0, abre=.12)
    for j, e in enumerate((63, 76, 88)):
        for i in range(5): mata(en_cara(m, (i - 2)*17 + (8 if j % 2 else 0), e), .115, .034, .020, O4 if i % 2 else O3, O3 if i % 2 else O2, sube=.06)

def oreja(m, sg, sana=False):
    """Oreja de Maine Coon: alta, ancha de abajo, con su pincel negro y la pelusa que se le sale. La derecha tiene un mordisco (salvo que sea sana); la izquierda, dos argollas."""
    l = 'D' if sg > 0 else 'I'; b = h_(sg*.196, .170, -.030); m.pieza('Oreja' + l, b, 'Cabeza'); U = uni(V(sg*.30, 1, -.04)); N = uni(V(sg*.30, .02, 1) - U*np.dot(V(sg*.30, .02, 1), U)); W = np.cross(U, N)*sg; H_ = .430
    fo = ((-.14, .098), (0, .134), (.14, .148), (.32, .138), (.52, .108), (.72, .068), (.88, .034), (1.0, .006)); an = lambda t: float(np.interp(t, [a for a, _ in fo], [q for _, q in fo])); K = 9
    muerde = lambda t, x: (.050*gau(t, .52, .050) + .028*gau(t, .64, .030)) if sg < 0 and x > .4 and not sana else 0.0
    def pt(t, x, k): w = an(t); return b + U*H_*t + W*(w*x - muerde(t, x)*max(0, x)) + N*((.040*(x*x) - .022)*min(1, w/.07) + k) - N*.050*t*t + W*.026*t
    ts = (-.14, -.03, .10, .24, .38, .47, .54, .61, .72, .84, .94, 1.0); xs = np.linspace(-1, 1, K)
    atras = [np.array([pt(t, x, .0) for x in xs] + [pt(t, x, -(.072*(1 - x*x)*(1 - t)**.8 + .006*(1 - t))) for x in xs[::-1][1:-1]]) for t in ts]; m.loft(atras, lambda u, k, c, n: mz(O2, O4, max(0, u - .35)*1.4) if np.dot(n, N) < .25 else O2, jit=.05)
    m.loft([np.array([pt(t, x, -.002 - .010*(j > 8)) for j, x in enumerate(np.r_[xs, xs[::-1][1:-1]])]) + N*0 for t in (.80, .94, 1.0)], U1, jit=.04)
    malla = [[(pt(t, x*.80, .008), N) for x in xs] for t in (-.02, .12, .26, .40, .54, .68, .82)]; tela(m, malla, .004, lambda u, v, c, n: mz(K1, K0, .25 + .5*u + .35*abs(v - .5)), 'Piel', jit=.05)
    for x, d, L, w, t0 in ((-.80, .10, .200, .024, .02), (-.62, .22, .235, .026, .00), (-.40, .30, .215, .024, -.02), (.44, -.22, .180, .022, .00), (.66, -.14, .200, .024, .02), (.84, -.02, .180, .022, .06)): guedeja(m, pt(t0, x*.92, .006), U*.8 + W*d*.5 + N*.42, U*1.0 + W*d*1.5 - N*.02, N, L, w, .013, C1, C0, ese=.2)
    for x, d, L in ((-.9, -.7, .17), (.9, .7, .17), (0, 0, .16)): m.mechon(pt(-.08, x*.8, -.04), uni(U*.4 + W*d - N*.7), L, .046, .026, O3, O2, arriba=-N, dobla=-Y*.3, quilla=.4)
    T = pt(.93, 0, -.006)                                                                                              # el pincel
    for a, dd, L, w in ((0, 0, .200, .024), (.45, -.02, .160, .020), (-.45, -.02, .165, .020), (.15, -.05, .185, .021)): guedeja(m, T - U*.030 + N*dd*.4, U + W*a*.35 - N*.10, U*.72 + W*(a*.6 + .30) - N*.42, N, L, w, .017, U1, U2, ese=.25)
    if sg > 0:
        for t, r in ((.40, .034), (.56, .027)): p = pt(t, .97, -.004); aro(m, p + W*r*.55, uni(U*.5 + N*.35), r, .0072, G1, n=12, n2=5, arriba=W)
    return b

def bigotes(m):
    m.en('Cabeza')
    for sg in (1, -1):
        for i, (x, y, z, a, b, L) in enumerate(((.128, -.076, .345, .30, .16, .44), (.140, -.098, .332, .10, .02, .50), (.138, -.120, .322, -.12, -.16, .47), (.126, -.140, .318, -.34, -.34, .38))):
            p = h_(sg*x, y, z); q = [p + V(sg*L*t, L*(a*t - (a - b)*t*t*.5 - .10*t*t), -.22*L*t - .16*L*t*t) for t in np.linspace(0, 1, 8)]; m.tubo(q, [.0046*(1 - t)**.7 + .0006 for t in np.linspace(0, 1, 8)], C0, 'Pelo', n=4, jit=.0)
            r = m.pegar(['Cabeza'], [p + V(sg*.2, 0, .12)], [V(-sg*.2, 0, -.12)])[0]
            if r: m.gema(r[0], r[1], .0085, .003, O4, 'Pelo', n=5)
        for a, b, L in ((.35, .8, .22), (.62, .62, .20)): p, n = en_cara(m, sg*26, 41); q = [p + n*.01 + V(sg*L*a*t, L*b*t, L*.7*t - L*.75*t*t) for t in np.linspace(0, 1, 6)]; m.tubo(q, [.0038*(1 - t)**.7 + .0006 for t in np.linspace(0, 1, 6)], C0, 'Pelo', n=4, jit=0)

def copete(m):
    """El jopo: se peina para atrás para parecer león."""
    m.pieza('Copete', h_(0, .240, .060), 'Cabeza')
    az = random.Random(8)
    for j, (z, n, L, w) in enumerate(((.100, 5, .230, .036), (.045, 6, .270, .040), (-.020, 6, .300, .044), (-.095, 6, .310, .048))):
        for i in range(n):
            x = (i - (n - 1)/2)*.050 + az.uniform(-.008, .008); osc = (i + j) % 3 == 0; k = x/.13
            guedeja(m, h_(x, .262 - 1.05*x*x - max(0, abs(z) - .06)*.45, z), (k*.45 + .06, 1, .42 - .25*j), (k*.40 + .22, .30 - .16*j, -1), uni(V(x*2.0, 1, .25)), L*az.uniform(.88, 1.12)*(1 - .22*abs(k)), w, w*.55, O5 if osc else O4, O3 if osc else O2 if (i + j) % 2 else O1, ese=.30)


# ------------------------------------------------------------------------------ cuerpo
#         y      z     lado  adelante atrás
TRONCO = [(.900, -.005, .232, .190, .190), (.980, .000, .262, .222, .205), (1.080, .010, .298, .252, .222), (1.180, .014, .335, .268, .238), (1.280, .012, .348, .255, .242), (1.360, .006, .318, .215, .222), (1.430, .008, .225, .165, .178), (1.480, .012, .150, .130, .142)]
CADERA = [(.680, -.010, .100, .110, .110), (.720, -.010, .205, .178, .180), (.790, -.010, .264, .214, .216), (.870, -.008, .264, .210, .206), (.960, -.005, .244, .198, .194)]
P_T, P_C = tabla(TRONCO), tabla(CADERA)
en_tronco = superficie(lambda g, y: P_T(g, y), lambda g, y: P_T.eje(y)); en_cadera = superficie(lambda g, y: P_C(g, y), lambda g, y: P_C.eje(y))
ESC_T = (math.radians(1)*.30, 1.0)
def oro(u, k, c, n): return mz(G2, G1, min(1, max(0, .55 + .6*n[1])))
def dorado(u, v, p, n, d): return G0 if d < .006 else mz(G2, G1, min(1, max(0, .55 + .5*n[1])))
def acero(base=.35, canto=.012): return lambda u, v, p, n, d: A0 if d < canto else mz(A2, A1, min(1, max(0, base + .45*n[1] + .15*n[2])))
def espejado(L): return [(-g, y, *r) for g, y, *r in L[::-1] if g != 0] + list(L)

def cuerpo(m):
    m.pieza(NOMBRE, (0, 0, 0)); m.pieza('Cadera', (0, .800, -.010), NOMBRE); anillos(CADERA, m, lambda u, k, c, n: mz(L3, A4, .5), jit=.05)
    acol = lambda u, k, c, n: mz(A4, A3, .55 if k % 2 else .15)                                                         # el acolchado de abajo de la coraza
    m.pieza('Torso', (0, .930, -.005), 'Cadera'); anillos([q for q in TRONCO if q[0] < 1.20], m, acol, jit=.05); m.pieza('Pecho', (0, 1.180, .010), 'Torso'); anillos([q for q in TRONCO if q[0] > 1.15], m, acol, jit=.05)

HUELLA = linea([(0, -.50), (.30, -.62), (.62, -.44), (.56, -.06), (.26, .20), (0, .28), (-.26, .20), (-.56, -.06), (-.62, -.44), (-.30, -.62)], cerrada=True, n=3)
DEDOS_H = ((-.72, .30, .19, .27, 22), (-.27, .72, .20, .29, 7), (.27, .72, .20, .29, -7), (.72, .30, .19, .27, -22))
def huella(m, f, u0, v0, r, col, esc, alza=0.0, gira=0.0, mat='Metal', alto=.012, du=4, dv=.02):
    """La pata de león: el escudo de los gatos de Miraluna."""
    c, s = math.cos(math.radians(gira)), math.sin(math.radians(gira)); pol = lambda P: [(u0 + (x*c - y*s)*r/esc[0], v0 + (x*s + y*c)*r/esc[1]) for x, y in P]
    perf = [(0, 0), (.10*r, alto*.8), (.24*r, alto)]; bisel(m, f, pol(HUELLA), perf, du, dv, col, mat, esc, alza)
    for x, y, a, b, g in DEDOS_H: g = math.radians(g); bisel(m, f, pol([(x + a*math.cos(t)*math.cos(g) - b*math.sin(t)*math.sin(g), y + a*math.cos(t)*math.sin(g) + b*math.sin(t)*math.cos(g)) for t in np.linspace(0, 2*math.pi, 11)[:-1]]), perf, du, dv, col, mat, esc, alza)

def peto(m):
    """La coraza: una placa grande con quilla y dos láminas que se montan en la panza, con filo de oro y la pata de león."""
    f = superficie(lambda g, y: P_T(g, y, .034 + .016*gau(g, 0, 11)*min(1, max(0, (y - .95)/.12))), lambda g, y: P_T.eje(y)); m.pieza('Peto', (0, 1.180, .010), 'Pecho')
    for a0 in (0, 180): B = linea([(g + a0, y, *r) for g, y, *r in espejado([(0, 1.020, 1), (30, 1.032), (62, 1.052), (90, 1.082, 1), (90, 1.160), (78, 1.250), (64, 1.330, 1), (44, 1.352), (20, 1.322), (0, 1.312)])], cerrada=True, n=4); placa(m, f, B, du=9, dv=.046, grosor=.024, col=acero(), esc=ESC_T); ribete(m, f, B, .0095, oro, cerrada=True, alza=.004, paso=.045, esc=ESC_T, n=5)
    for y in (1.095, 1.205): [m.gema(p + n*.004, n, .013, .007, G1, 'Metal', n=6) for p, n in (f(g, y) for g in (74, 82, -74, -82))]                                          # remaches
    for j, (y0, y1, k, W) in enumerate(((.905, .985, .016, 80), (.965, 1.052, .025, 84))):
        fl = superficie(lambda g, y, k=k: P_T(g, y, k + .012*gau(g, 0, 11)), lambda g, y: P_T.eje(y)); m.en('Torso'); B = linea(espejado([(0, y0 - .016, 1), (26, y0 + .004), (W*.72, y0 + .004), (W, y0 + .020, 1), (W + 3, y1, 1), (W*.5, y1), (0, y1)]), cerrada=True, n=3); placa(m, fl, B, du=9, dv=.04, grosor=.016, col=acero(.22), esc=ESC_T)
        ribete(m, fl, [q for q in linea(espejado([(0, y0 - .016, 1), (26, y0 + .004), (W*.72, y0 + .004), (W, y0 + .020, 1)]), n=4)], .0078, oro, alza=.004, paso=.04, esc=ESC_T, n=5)
    m.en('Peto'); huella(m, f, 0, 1.108, .072, dorado, ESC_T, alza=.004, alto=.014, du=5, dv=.024)


# ------------------------------------------------------------------------------ hombreras
def leon(m, c, F, U, r, mat='Metal'):
    """La cara de león de la hombrera: melena de hojas de oro, ceño, ojos de ámbar y los colmillos que muerden el brazo."""
    F = uni(F); U = uni(np.asarray(U, float) - F*np.dot(U, F)); S = np.cross(U, F); q = lambda x, y, z: c + (S*x + U*y + F*z)*r; d = lambda x, y, z: S*x + U*y + F*z; az = random.Random(4)
    for n, r0, L, w, z, a, b, fa in ((17, .78, .74, .24, -.10, G3, G2, 0), (15, .66, .62, .23, .06, G2, G1, .5), (13, .52, .48, .20, .20, G1, G0, 0)):
        for i in range(n):
            t = 2*math.pi*(i + fa)/n + math.pi/2; ca, sa = math.cos(t), math.sin(t)
            if sa < -.80: continue                                                                                     # abajo queda la boca
            m.mechon(q(ca*r0, sa*r0, z), uni(d(ca, sa, .12)), L*r*az.uniform(.90, 1.10), w*r, .085*r, a, b, arriba=F, dobla=-F*.30 - U*.10, quilla=.3, mat=mat, perfil=((0, .70), (.35, 1), (.72, .62), (1, 0)), jit_p=.05)
    ov = lambda x, y, z, a, b, e=None: ovalo(q(x, y, z), S, U, a*r, b*r, None if e is None else e*r, n=14, p=2.3, fase=.5)
    m.loft([ov(0, 0, -.10, .74, .70), ov(0, .02, .16, .72, .70, .62), ov(0, .02, .36, .60, .60, .50), ov(0, .04, .50, .42, .44, .34)], lambda u, k, cc, n: mz(G2, G1, min(1, max(0, .45 + .5*np.dot(n, U)))), mat, jit=.03)
    m.loft([ovalo(q(0, y, z), S, uni(U*.4 + F), a*r, b*r, n=8, p=2.4, fase=.5) for y, z, a, b in ((.52, .40, .10, .08), (.26, .58, .15, .12), (-.02, .74, .19, .13), (-.16, .80, .17, .10))], lambda u, k, cc, n: G1 if k % 2 else mz(G1, G0, .5), mat, jit=.03)
    m.loft([np.array([q(x*k_, -.20 + y*k_, z) for x, y in ((.20, .12), (.23, .02), (.07, -.14), (-.07, -.14), (-.23, .02), (-.20, .12))]) for z, k_ in ((.72, 1), (.88, .95), (.93, .6))], G3, mat, jit=.02)
    for sg in (1, -1):
        bola(m, q(sg*.19, -.34, .66), (.225*r, .17*r, .20*r), lambda u, k, cc, n: mz(G2, G1, min(1, max(0, .5 + .5*np.dot(n, U)))), mat, n=9, eje=U, jit=.03); bola(m, q(sg*.52, -.10, .34), (.17*r, .17*r, .16*r), G2, mat, n=8, eje=U, jit=.03)
        m.loft([ovalo(q(sg*x, y, z), S, U, a*r, b*r, n=8, p=2.3, fase=.5) for x, y, z, a, b in ((.10, .16, .52, .08, .06), (.24, .27, .56, .15, .10), (.42, .36, .46, .13, .09), (.58, .38, .30, .06, .05))], G1, mat, jit=.03)                                  # el ceño
        m.gema(q(sg*.31, .10, .545), uni(d(sg*.35, -.05, 1)), .135*r, .05*r, G3, mat, n=8, aplana=.72); m.gema(q(sg*.31, .095, .575), uni(d(sg*.35, -.05, 1)), .092*r, .06*r, V(1, 1, 1), 'Ambar', n=7, aplana=.72)
        for x, y, L, w in ((.17, -.44, .40, .085), (.34, -.40, .22, .060)): m.mechon(q(sg*x, y, .70), uni(d(sg*.05, -1, .10)), L*r, w*r, w*r, C1, C0, arriba=F, dobla=-F*.35, quilla=1.0, mat='Piel', perfil=((0, .9), (.3, 1), (.7, .6), (1, 0)), jit_p=.02)
        bola(m, q(sg*.60, .66, .12), (.20*r, .20*r, .11*r), G1, mat, n=9, eje=U, jit=.03); m.gema(q(sg*.60, .65, .22), F, .115*r, .03*r, G3, mat, n=7)
    m.loft([ov(0, -.46, .20, .42, .10), ov(0, -.48, .50, .34, .10), ov(0, -.47, .62, .20, .06)], rgb('#3a1a0c'), mat, jit=.02)

def lamina(m, c, ex, ey, ez, a, b, g0, g1, t0, t1, col, grosor=.016, n=9, filo=True, sale=.10):
    """Lámina curva de hombrera: una banda de elipsoide alrededor del brazo. g en grados alrededor de ey; t: alto (0 a 1)."""
    f = superficie(lambda g, t: c + (ez*math.cos(math.radians(g))*b + ex*math.sin(math.radians(g))*a)*(1 + sale*(1 - t)) + ey*t, lambda g, t: c + ey*t); esc = (math.radians(1)*(a + b)/2, 1.0); B = linea([(g0, t1, 1), (g0 + 4, t0 + .012, 1), ((g0*2 + g1)/3, t0), ((g0 + g1)/2, t0 - .012), ((g0 + g1*2)/3, t0), (g1 - 4, t0 + .012, 1), (g1, t1, 1)], cerrada=True, n=3)
    placa(m, f, B, du=(g1 - g0)/n, dv=max(.02, (t1 - t0)/2), grosor=grosor, col=col, esc=esc)
    if filo: ribete(m, f, linea([(g0, t1, 1), (g0 + 4, t0 + .012, 1), ((g0*2 + g1)/3, t0), ((g0 + g1)/2, t0 - .012), ((g0 + g1*2)/3, t0), (g1 - 4, t0 + .012, 1), (g1, t1, 1)], n=3), .0080, oro, alza=.003, paso=.05, esc=esc, n=5)

HOMBRO, CODO, MUNECA = V(.345, 1.330, -.005), V(.560, 1.085, -.055), V(.705, .835, .070); EJES_MANO, EJES = {}, {}
def hombrera(m, sg):
    l = 'D' if sg > 0 else 'I'; H = HOMBRO*V(sg, 1, 1); m.pieza('Hombrera' + l, H, 'Hombro' + l); ex = uni(V(sg, .22, 0)); ey = uni(np.cross(Z, ex)*sg); c = H + V(sg*.020, .010, 0)
    k = 1.10 if sg > 0 else .98; cu = lambda y, a, b: ovalo(c + ey*y*k, ex, Z, a*k, b*k, n=18, p=2.2, fase=.5)
    m.loft([cu(-.020, .182, .196), cu(.030, .186, .200), cu(.085, .170, .184), cu(.130, .132, .146), cu(.158, .080, .092), cu(.168, .030, .036)], lambda u, q, cc, n: mz(A2, A1, min(1, max(0, .30 + .55*n[1] + .15*n[2]))), 'Metal', jit=.03)
    P = [c + ey*(-.020)*k + (ex*math.cos(t)*.186 + Z*math.sin(t)*.200)*k for t in np.linspace(0, 2*math.pi, 25)]; m.tubo(P, [.0100]*25, oro, 'Metal', n=5, tapas=(False, False), jit=.02)
    for j, (t0, t1, a, b) in enumerate(((-.110, -.030, .176, .190), (-.190, -.110, .164, .178), (-.262, -.186, .150, .162))[:3 if sg > 0 else 2]): lamina(m, c, ex, ey, Z, a*k, b*k, -34, 214, t0*k, t1*k, acero(.25), sale=.13)
    if sg > 0: leon(m, c + uni(V(.66, .20, .74))*.170, V(.62, .10, .80), Y, .190)
    else:                                                                                                              # la derecha es simple: ahí descansa el mandoble. Una cresta y tres remaches
        m.loft([np.array([c + ey*y + ex*x + Z*z for x, y, z in ((a - w, h, -.004), (a, h + .030, 0), (a + w, h, .004))] + [c + ey*(h - .02) + ex*a]) for a, h, w in ((-.10, .118, .010), (-.03, .156, .016), (.05, .150, .017), (.12, .104, .014), (.165, .040, .008))], G1, 'Metal', jit=.03)
        for z in (-.12, .12): p = c + ex*.085 + Z*z + ey*.096; m.gema(p, uni(ex*.6 + ey + Z*z*4), .017, .010, G1, 'Metal', n=6)


# ------------------------------------------------------------------------------ brazos
def pelaje(osc=3, claro=((O2, O1), (O1, O0)), oscuro=((O5, O4), (O4, O3))):
    """Filas atigradas: una de cada `osc` va oscura."""
    return lambda j, i: tuple(mz(a, b, ((i*7 + j*3) % 5)/4) for a, b in (oscuro if j % osc == osc - 1 else claro))
def brazo(m, sg, con_brazal=True):
    l = 'D' if sg > 0 else 'I'; az = random.Random(40 + sg); H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W - C)
    m.pieza('Hombro' + l, (sg*.130, 1.350, .000), 'Torso'); m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=10, fase=.5) for x, y, z, a, b in ((.150, 1.320, .000, .085, .110), (.250, 1.330, .000, .110, .130), (.345, 1.325, -.005, .115, .125), (.410, 1.295, -.010, .080, .090))], O2, jit=.05)
    m.pieza('Brazo' + l, H, 'Hombro' + l); rb = lambda t: float(np.interp(t, (-.05, .12, .40, .70, .92, 1.05), (.100, .118, .110, .092, .082, .078))); m.hueso(H - d*.02, C + d*.012, [(t, rb(t)*.96, rb(t)*1.04, rb(t)) for t in (0, .12, .40, .70, .92, 1)], lambda u, k, c, n: O4 if int(u*7) % 3 == 2 else O2, n=11, jit=.05)
    fb = alrededor(H, C, V(sg, .4, 0), lambda g, t: rb(t)); mechas(m, fb, (.18, .32, .46, .60, .74, .88), (.120, .120, .115, .110, .105, .100), .040, .021, pelaje(), 0, 360, 12, baja=1, az=az, abre=.22, dobla=-.20)
    m.pieza('Antebrazo' + l, C, 'Brazo' + l); ra = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .90, 1.02), (.078, .094, .098, .084, .070, .066))); m.hueso(C - e*.02, W + e*.010, [(t, ra(t), ra(t)*1.05, ra(t)) for t in (0, .10, .34, .66, .90, 1)], lambda u, k, c, n: O4 if int(u*7) % 3 == 1 else O2, n=11, jit=.05)
    fa = alrededor(C, W, V(sg, .35, -.35), lambda g, t: ra(t)); mechas(m, fa, (.00, .10, .20), (.120, .115, .110), .040, .021, pelaje(3), 0, 360, 11, baja=1, az=az, abre=.24, dobla=-.20)
    for g, L in ((150, .15), (180, .17), (210, .15)): o, n = fb(g, .98); m.mechon(C - n*.02 - e*.02, uni(n*.8 - e*.65), L, .040, .024, O4, O2, arriba=n, dobla=-Y*.30, quilla=.4)
    if con_brazal: brazal(m, sg)
    mano(m, sg, W, e)

def brazal(m, sg):
    """Lo que lleva en el antebrazo: a la izquierda, acero con aleta; a la derecha, vendas de cuero y una pulsera de lana roja."""
    C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); e = uni(W - C); ra = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .90, 1.02), (.078, .094, .098, .084, .070, .066))); m.en('AntebrazoD' if sg > 0 else 'AntebrazoI')
    f2 = lambda k: alrededor(C, W, V(sg, .35, -.35), lambda g, t: ra(t) + k); esc = (math.radians(1)*.095, float(np.linalg.norm(W - C)))
    if sg > 0:                                                                                                         # izquierda: brazal de acero con aleta
        f = f2(.022); B = linea([(-178, .30, 1), (-90, .26), (0, .22), (90, .26), (178, .30, 1), (178, .90, 1), (90, .93), (0, .97), (-90, .93), (-178, .90, 1)], cerrada=True, n=3); placa(m, f, B, du=24, dv=.10, grosor=.018, col=acero(.35), esc=esc)
        for L_ in (((-178, .30, 1), (-90, .26), (0, .22), (90, .26), (178, .30, 1)), ((-178, .90, 1), (-90, .93), (0, .97), (90, .93), (178, .90, 1))): ribete(m, f, linea(L_, n=5), .0090, oro, alza=.003, paso=.05, esc=esc, n=5)
        P = [(t, h) for t, h in ((.26, .0), (.36, .040), (.58, .052), (.80, .030), (.92, .0))]; m.loft([np.array([f(-6, t)[0], f(0, t)[0] + f(0, t)[1]*h, f(6, t)[0]] + [f(0, t)[0] - f(0, t)[1]*.004]) for t, h in P], G1, 'Metal', jit=.03)
        for t in (.42, .74): [m.gema(p + n*.004, n, .011, .006, G1, 'Metal', n=6) for p, n in (f(g, t) for g in (50, -50))]
    else:                                                                                                              # derecha: vendas de cuero y una pulsera de lana roja
        for i, t in enumerate(np.arange(.34, .94, .085)): r = ra(t) + .016; S, N = marco(e, V(sg, .35, -.35)); q = lambda tt, r_: np.array([p + e*.014*(1 if i % 2 else -1)*np.dot(uni(p - mz(C, W, tt)), S) for p in ovalo(mz(C, W, tt), S, N, r_, r_, n=12, p=2.2, fase=.5)]); m.loft([q(t - .052, r - .012), q(t - .036, r + .001), q(t + .036, r - .001), q(t + .052, r - .013)], L1 if i % 2 else L2, jit=.05)
        S, N = marco(e, Y); P = [mz(C, W, .955) + (S*math.cos(t) + N*math.sin(t))*(ra(.95) + .016) for t in np.linspace(0, 2*math.pi, 20)]; cuerda(m, P, .012, R1, R2, n=5)

AGARRE = lambda W, d, n: W + d*.098 + n*.074
def mano(m, sg, W, d):
    """Manaza de guante blanco: palma ancha con almohadillas rosadas, tres dedos gorditos y pulgar, con las uñas apenas asomadas."""
    l = 'D' if sg > 0 else 'I'; n = uni(-X*sg - d*np.dot(-X*sg, d)); s = np.cross(n, d)*sg; EJES_MANO[l] = (d, n, s); az = random.Random(60 + sg); c0, c1, c2 = C1, C0, C2
    m.pieza('Mano' + l, W, 'Antebrazo' + l); b = lambda t, hs, hn, f=.45: biselada(W + d*t, s, n, hs, hn, f); m.loft([b(-.026, .062, .058), b(.012, .080, .066), b(.062, .098, .070), b(.108, .102, .062), b(.132, .086, .046)], lambda u, k, c, nn: mz(c0, c2, .4) if np.dot(nn, n) > .3 else mz(c0, c1, .4), jit=.045)
    for x, t, r in ((0, .046, .042), (.052, .098, .027), (0, .107, .028), (-.052, .098, .027)): bola(m, W + d*t + s*x + n*.056, (r, r*.85, .019), K1, 'Piel', n=8, eje=n, jit=.04)
    for j, t in enumerate((-.030, .010, .056)):
        for i in range(5): m.mechon(W + d*t + s*(.040*(i - 2)) - n*(.056 - .004*j), uni(d - n*.24 + s*az.uniform(-.15, .15)), .095, .029, .015, mz(c2, c0, .5*(i % 2)), c1, arriba=-n, dobla=n*.18, quilla=.35, perfil=MECHA)
    A = W + d*.118; m.pieza('Dedos' + l, A, 'Mano' + l); cu = math.radians(14)
    def tramo(p, a, L, r0, r1, tapas=(True, True)):
        dd = uni(d*math.cos(a) + n*math.sin(a)); nn = uni(np.cross(s, dd)); m.loft([ovalo(p + dd*L*t, s, nn, (r0*(1 - t) + r1*t if 0 < t < 1 else (r0 if t == 0 else r1)*.84), (r0*(1 - t) + r1*t)*(.95 if 0 < t < 1 else .80), n=9, p=2.2, fase=.5) for t in (0, .22, .78, 1)], lambda u, k, c, q: mz(c0, c1, .5) if np.dot(q, n) < .2 else mz(c0, K0, .5), 'Pelo', tapas, jit=.04); return p + dd*L
    fin = []
    for q, L, r in ((.068, .076, .0385), (0, .086, .0405), (-.068, .074, .0375)): tramo(A + s*q - d*.018, cu*.4, .046, r*1.14, r*1.10); fin.append((tramo(A + s*q, cu, L, r, r*.96), r))
    B = A + uni(d*math.cos(cu) + n*math.sin(cu))*.078; m.pieza('Puntas' + l, B, 'Dedos' + l)
    for p, r in fin: e = tramo(p - d*.005, cu*2.6, .056, r*1.0, r*.88); dd = uni(d*math.cos(cu*2.6) + n*math.sin(cu*2.6)); m.mechon(e - dd*.014, dd, .044, r*.42, r*.52, C2, C1, arriba=uni(np.cross(s, dd))*-1, dobla=n*.55, quilla=1.0, mat='Piel', perfil=((0, .8), (.25, 1), (.65, .62), (1, 0)), jit_p=.02)
    T = W + s*.072 + d*.030 + n*.018; m.pieza('Pulgar' + l, T, 'Mano' + l); td = uni(s*.62 + d*.62 + n*.42); tn = uni(np.cross(td, np.cross(n, td))); ts = np.cross(td, tn); q = lambda t, r: ovalo(T + td*t, ts, tn, r, r, n=9, p=2.2, fase=.5)
    m.loft([q(-.018, .034), q(.006, .044), q(.050, .042), q(.094, .037), q(.112, .026)], lambda u, k, c, nn: mz(c0, c1, .5) if k % 2 else c0, jit=.04); m.mechon(T + td*.098, td, .042, .016, .019, C2, C1, arriba=-tn, dobla=tn*.5, quilla=1.0, mat='Piel', perfil=((0, .8), (.25, 1), (.65, .62), (1, 0)), jit_p=.02)


# ------------------------------------------------------------------------------ piernas: botas de placas con los dedos afuera
INGLE, RODILLA, TOBILLO, PLANTA = V(.150, .785, -.010), V(.200, .470, .055), V(.212, .165, -.035), V(.215, .045, .110)
def pierna(m, sg):
    l = 'D' if sg > 0 else 'I'; az = random.Random(80 + sg); H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R)
    m.pieza('Muslo' + l, H, 'Cadera'); rm = lambda t: float(np.interp(t, (-.08, .10, .40, .72, .92, 1.05), (.118, .142, .138, .116, .100, .092))); m.hueso(H - d*.03, R + d*.015, [(t, rm(t)*.94, rm(t), rm(t)*1.06) for t in (0, .10, .40, .72, .92, 1)], lambda u, k, c, n: O4 if int(u*7) % 3 == 2 else O2, n=12, jit=.05)
    fm = alrededor(H, R, V(sg, 0, 0), lambda g, t: rm(t)); mechas(m, fm, (.10, .25, .40, .55, .70, .85), (.140, .140, .135, .130, .120, .110), .046, .024, pelaje(), 0, 360, 12, baja=1, az=az, abre=.22, dobla=-.20)
    m.pieza('Canilla' + l, R, 'Muslo' + l); rc = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .92, 1.04), (.090, .102, .100, .086, .078, .078))); m.hueso(R - e*.02, K + e*.01, [(t, rc(t)*.94, rc(t), rc(t)*1.08) for t in (0, .10, .34, .66, .92, 1)], mz(A4, L3, .4), n=11, jit=.05)
    fr = V(0, .1, 1); fc = lambda k: alrededor(R, K, fr, lambda g, t: rc(t) + k + .016*gau(((g + 180) % 360) - 180, 0, 22)); esc = (math.radians(1)*.10, float(np.linalg.norm(K - R))); f = fc(.020)
    mechas(m, fc(-.004), (-.06, .04), (.150, .130), .044, .024, pelaje(2), 0, 360, 12, baja=1, az=az, abre=.62, dobla=-.55)                                                      # el pelo que se sale por arriba de la greba
    LA, LB = ((-150, .22, 1), (-80, .16), (-34, .06), (0, .00), (34, .06), (80, .16), (150, .22, 1)), ((150, .94, 1), (80, .98), (0, 1.02), (-80, .98), (-150, .94, 1)); placa(m, f, linea(LA + LB, cerrada=True, n=3), du=17, dv=.11, grosor=.018, col=acero(.32), esc=esc); [ribete(m, f, linea(q, n=5), .0088, oro, alza=.003, paso=.045, esc=esc, n=5) for q in (LA, LB)]
    for t in (.40, .72): tt = [mz(R, K, t) + (f(g, t)[0] - mz(R, K, t))*1.0 for g in range(150, 211, 12)]; m.tubo(tt, [.011]*len(tt), L1, 'Pelo', n=5, aplana=1.6)                             # correas de atrás
    # rodillera
    m.pieza('Rodillera' + l, R, 'Canilla' + l); c = R + V(0, .010, .060); D_ = uni(V(sg*.08, .12, 1)); S, N = marco(D_, Y); q = lambda z, r: ovalo(c + D_*z, S, N, r*.98, r*1.06, r*1.16, n=12, p=2.3, fase=.5)
    m.loft([q(-.012, .098), q(.020, .096), q(.052, .074), q(.070, .044), q(.076, .014)], lambda u, k, cc, n: mz(A2, A1, min(1, max(0, .35 + .5*n[1]))), 'Metal', jit=.03); P = [*q(-.008, .100), q(-.008, .100)[0]]; m.tubo(P, [.0085]*len(P), oro, 'Metal', n=5, tapas=(False, False)); m.gema(c + D_*.076, D_, .024, .018, G1, 'Metal', n=6)
    # bota
    m.pieza('Pie' + l, K, 'Canilla' + l); x = K[0]; bo = lambda z, y, a, b, q_: ovalo(V(x + sg*.004, y, z), X, Y, a, b, q_, n=12, p=2.5, fase=.5)
    m.loft([ovalo(V(K[0], y, z), X, Z, a, b, n=11, p=2.2, fase=.5) for y, z, a, b in ((.215, -.030, .084, .090), (.160, -.025, .088, .098), (.105, -.010, .094, .112))], lambda u, k, c, n: L2 if k % 2 else L1, jit=.05)
    m.loft([bo(-.140, .070, .060, .046, .060), bo(-.112, .078, .092, .066, .068), bo(-.030, .086, .108, .080, .076), bo(.060, .080, .120, .070, .070), bo(.128, .070, .126, .056, .060)], lambda u, k, c, n: L3 if n[1] < -.5 else mz(L2, L1, .4), jit=.05)
    for i, (z0, z1, h, w) in enumerate(((.075, .150, .072, .134), (.020, .098, .092, .128), (-.035, .042, .112, .116))):                                                          # tres láminas sobre el empeine
        fp = superficie(lambda g, t, z0=z0, z1=z1, h=h, w=w: V(x + sg*.004 + math.sin(math.radians(g))*w*(1 + .04*t), .060 + math.cos(math.radians(g))*(h + .014*(1 - t)), z0 + (z1 - z0)*t), lambda g, t: V(x, .03, (z0 + z1)/2)); ec = (math.radians(1)*w, z1 - z0); B = linea([(-92, 0, 1), (92, 0, 1), (96, .7, 1), (40, 1.0), (0, 1.12), (-40, 1.0), (-96, .7, 1)], cerrada=True, n=3); placa(m, fp, B, du=23, dv=.5, grosor=.014, col=acero(.30), esc=ec); ribete(m, fp, linea([(96, .7, 1), (40, 1.0), (0, 1.12), (-40, 1.0), (-96, .7, 1)], n=4), .0075, oro, alza=.003, paso=.04, esc=ec, n=5)
    G = V(PLANTA[0]*sg, .045, PLANTA[2]); m.pieza('Garra' + l, V(G[0], .050, .125), 'Pie' + l)
    for dx, L, r, ab in ((-.094, .098, .0440, -.26), (-.033, .128, .0480, -.08), (.033, .128, .0480, .08), (.094, .098, .0440, .26)):
        dr = uni(V(ab, 0, 1)); la = uni(np.cross(Y, dr)); b = V(G[0] + dx, .048, .115); q = lambda t, y, w, k: ovalo(b + dr*t*L + Y*y, la, Y, r*w, r*k, r*k*.95, n=9, p=2.3, fase=.5)
        m.loft([q(-.10, .006, .92, .95), q(.20, .012, 1.0, 1.12), q(.55, .008, 1.04, 1.04), q(.82, .000, .96, .92), q(1.0, -.008, .66, .62)], lambda u, k, cc, n: K1 if n[1] < -.6 else mz(C1, C0, .5 + .5*max(0, n[1])), jit=.04)
        m.mechon(b + dr*L*.93 + Y*.000, uni(dr - Y*.20), .046, r*.30, r*.40, C3, C2, arriba=Y, dobla=-Y*.35, quilla=1.0, mat='Piel', perfil=((0, .8), (.25, 1), (.65, .62), (1, 0)), jit_p=.02)
        for a_, Lm in ((-.3, .060), (.3, .062)): m.mechon(b + dr*L*.30 + la*a_*r + Y*.040, uni(dr + Y*.25 + la*a_*.4), Lm, .018, .011, C2, C0, arriba=Y, dobla=-Y*.5, quilla=.4)


# ------------------------------------------------------------------------------ cinto, faldones y lo que lleva colgado
def cinto(m):
    m.pieza('Cinto', (0, .880, -.005), 'Cadera'); fk = lambda k: superficie(lambda g, y: P_C(g, y, k), lambda g, y: P_C.eje(y)); esc = (math.radians(1)*.26, 1.0); az = random.Random(21)
    q = lambda y, k: np.array([P_C(g, y, k) for g in np.linspace(0, 360, 25)[:-1]]); m.loft([q(.838, .012), q(.846, .024), q(.920, .026), q(.930, .012)], lambda u, k, c, n: mz(L2, L1, .5 + .4*n[1]), jit=.05); f = fk(.027)
    for y in (.852, .914): costura(m, [(*f(g, y), f(g + 1, y)[0] - f(g, y)[0]) for g in range(-170, 180, 14) if abs(g) > 20], .014, .0036, L0)
    # hebilla: escudo de oro con la pata
    fh = superficie(lambda x, y: P_C(x/.0046, .884 + y*.6, .036) + V(0, y*.4, .010*math.cos(x*8)), lambda x, y: V(0, .88, 0)); B = linea([(0, -.082, 1), (.054, -.046), (.074, .010), (.066, .060, 1), (0, .074), (-.066, .060, 1), (-.074, .010), (-.054, -.046)], cerrada=True, n=3); placa(m, fh, B, du=.036, dv=.036, grosor=.020, col=lambda u, v, p, n, d: G0 if d < .008 else mz(G2, G1, .35 + .5*n[1]), esc=(1, 1)); huella(m, fh, 0, .002, .044, lambda u, v, p, n, d: mz(A3, A2, .5 + .5*n[1]), (1, 1), alza=.002, alto=.009, du=.02, dv=.02)
    # faldones de placas: dos por lado, de escamas de acero
    for i, (g, w, L) in enumerate(((36, 17, .250), (72, 17, .235), (-36, 17, .250), (-72, 17, .235), (108, 16, .215), (-108, 16, .215))):
        d = polar(g); A = P_C(g, .850, .030); nom = f'Faldon{i}'; m.pieza(nom, A, 'Cadera'); s_ = uni(np.cross(Y, d)); ab = .20
        fl = superficie(lambda x, t, A=A, d=d, s_=s_, L=L: A + s_*x*(1 + .16*t) - Y*L*t + d*(ab*L*t + .012 - (x/.075)**2*.016), lambda x, t, A=A, d=d, L=L: A - Y*L*t - d*.2)
        B = linea([(-.074, .02, 1), (-.080, .70), (-.052, .92), (0, 1.03, 1), (.052, .92), (.080, .70), (.074, .02, 1)], cerrada=True, n=3); placa(m, fl, B, du=.030, dv=.20, grosor=.014, col=acero(.30), esc=(1, L)); ribete(m, fl, linea([(-.074, .02, 1), (-.080, .70), (-.052, .92), (0, 1.03, 1), (.052, .92), (.080, .70), (.074, .02, 1)], n=4), .0074, oro, alza=.003, paso=.04, esc=(1, L), n=5)
        for t in (.30, .62): ribete(m, fl, [(-.070, t), (0, t + .06), (.070, t)], .0050, A0, alza=.002, n=4)
        m.gema(fl(0, .16)[0] + d*.004, d, .013, .008, G1, 'Metal', n=6)
    # la tira de tela del frente, con ruedo de oro
    m.pieza('Tabardo', (0, .850, .215), 'Cadera'); K_ = 7; N_ = 9; Lt = .330; malla = []
    for i in range(N_): t = i/(N_ - 1); malla.append([(V((j/(K_ - 1) - .5)*.150*(1 + .18*t) + .010*math.sin(t*3), .848 - Lt*t, .232 + .055*t + .014*math.sin(j*1.9 + t*4)*t - .030*((j/(K_ - 1) - .5)*2)**2*(1 - t)), Z) for j in range(K_)])
    tela(m, malla, .010, lambda u, v, c, n: G1 if u > .88 or v < .10 or v > .90 else mz(A3, A2, .5 + .3*math.sin(v*20)), jit=.04)
    ft = superficie(lambda x, y: V(x + .006, .640 + y, .232 + .055*((.848 - .640 - y)/Lt) + .012), lambda x, y: V(0, .64, 0)); huella(m, ft, 0, 0, .040, lambda u, v, p, n, d: G1, (1, 1), alto=.006, du=.02, dv=.02, mat='Pelo')

def colgados(m):
    """En la cadera: una sardina para el camino y el ovillo con el que juega cuando nadie lo ve."""
    from raton_ladron import pescado, ovillo
    d = polar(64); c = P_C(64, .800, .120); m.pieza('Ovillo', P_C(64, .850, .050), 'Cadera')
    r = .068; bola(m, c + V(0, -.040, 0), r, R2, n=12, jit=.04); az = random.Random(6)
    for i in range(9):                                                                                                 # las vueltas de lana
        e = uni(V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))); S, N = marco(e, Y); h = az.uniform(-.5, .5)*r; q = math.sqrt(max(0, 1 - (h/r)**2))*r + .004; m.tubo([c + V(0, -.040, 0) + e*h + (S*math.cos(t) + N*math.sin(t))*q for t in np.linspace(0, 2*math.pi, 17)], [.0062]*17, R1 if i % 3 else R0, 'Pelo', n=4, tapas=(False, False), jit=.04)
    m.tubo([P_C(64, .872, .046), c + V(0, .060, 0) - d*.03, c + V(0, .024, 0)], [.007]*3, R1, 'Pelo', n=5); q = [c + V(.02, -.095, .03), c + V(.05, -.15, .04), c + V(.03, -.21, .03), c + V(.055, -.27, .045)]; m.tubo(q, [.0055, .005, .005, .003], R1, 'Pelo', n=4)
    g = -62; d = polar(g); a = P_C(g, .850, .045); m.pieza('Bolsa', a, 'Cadera'); c = a + V(0, -.085, 0) + d*.030; s_ = uni(np.cross(Y, d))
    m.loft([ovalo(c + Y*y, s_, d, w, t, n=10, p=2.8, fase=.5) for y, w, t in ((-.085, .040, .022), (-.076, .070, .040), (-.010, .078, .048), (.050, .072, .042), (.072, .062, .034))], lambda u, k, cc, n: mz(L2, L1, .6 + .3*n[1]), jit=.05); tapa = [[(c + s_*x*(.080 - .012*t) + Y*(.082 - .115*t - .030*(1 - (x)**2)*t) + d*(.050 + .012*math.sin(math.pi*t) - .016*x*x), uni(d + Y*(.9 - t))) for x in np.linspace(-1, 1, 7)] for t in np.linspace(0, 1, 5)]; tela(m, tapa, .010, lambda u, v, cc, n: L0 if u > .84 else L1, jit=.05); m.gema(c + d*.070 + Y*(-.040), d, .016, .008, G1, 'Metal', n=7)
    m.pieza('Sardina', c + Y*.080, 'Bolsa'); b = c + Y*.095 - s_*.018; e = uni(Y*1.0 - s_*.42 + d*.10); m.loft([ovalo(b + e*t, uni(np.cross(e, d)), d, w, .014 + .5*w*.3, n=8, p=2.1, fase=.5) for t, w in ((-.030, .030), (.030, .034), (.075, .020), (.095, .010))], lambda u, k, cc, n: A0 if k % 2 else rgb('#8fb7d6'), 'Piel', jit=.05)
    for sg in (1, -1): m.mechon(b + e*.088, uni(e + uni(np.cross(e, d))*sg*.75), .070, .020, .007, rgb('#6f9fc6'), A0, arriba=d, quilla=1, mat='Piel')


# ------------------------------------------------------------------------------ en su pose: lo rígido lo acomoda el esqueleto
import bipedo
from bipedo import Bipedo, posturas
from raton_ladron_huesos import pie, mano as man
BASE = dict(cadera=(0, -.020, 0), giro=(2, 0, 0), torso=(3, 0, 0), cabeza=(0, 0, 0), parpadoD=.10, parpadoI=.10, cenoD=0, cenoI=0, respira=.4, pieD=pie(.020, 0, .020, 0, 14), pieI=pie(-.020, 0, -.020, 0, -16), manoD=man((.560, .800, .120), (.3, .3, .9), (.10, -.98, .15), .35), manoI=man((-.560, .800, .120), (-.3, .3, .9), (-.10, -.98, .15), .35), gola=1.0)
con, mas, claves = posturas(BASE, {})

def P_D(e, n): d = (e.P[n] - e.P['Cadera'])*V(1, 0, 1); return uni(d)
class Pose:
    """El cuerpo ya resuelto: dónde quedó cada pieza. mundo(pieza, punto del reposo) y giro(pieza, dirección) sirven para lo que se hace en el lugar."""
    def __init__(s, m, p):
        e = Bipedo(m, NOMBRE, EJES_MANO, EJE_OJO, centro=(0, .80, 0), planta=(0, *(PLANTA - TOBILLO)[1:]), parpado=60, extras=s._extras, rodillas=.22, lado='I'); s.e, s.p, s.P = e, p, e.P; s.o, s.W, s.pos = e.resolver(p)
        for n in m.orden:
            if n not in s.W: pa = m.piezas[n]['padre']; s.W[n] = s.W[pa]; s.pos[n] = s.pos[pa] + s.W[pa] @ (s.P[n] - s.P[pa])
            R, x, k, P = s.W[n], s.pos[n], np.ones(3)*np.asarray(s.o.get(n, {}).get('s', 1.0), float), s.P[n]
            for f in m.piezas[n]['caras']: f[0] = x + ((f[0] - P)*k) @ R.T; f[1] = uni(R @ (f[1]/k))
        for n in m.orden: m.piezas[n]['pivote'] = np.zeros(3); m.piezas[n]['padre'] = None
    @staticmethod
    def _extras(e, p, poner, o, W, pos):
        for l, sg in (('D', 1), ('I', -1)):                                                                            # las hombreras acompañan a medias al brazo
            d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az_ = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); poner('Hombrera' + l, ry(math.radians(-sg*.30*az_)) @ rz(sg*math.radians(max(-16, min(30, .45*(el + 48))))))
        Mu = {l: W['Cadera'].T @ uni(pos['Canilla' + l] - pos['Muslo' + l]) for l in 'DI'}                              # los faldones se levantan con el muslo que tienen debajo
        for n in [n for n in e.m.orden if n.startswith('Faldon') or n == 'Tabardo']:
            d = P_D(e, n); l = 'D' if d[0] > 0 else 'I'; q = Mu[l] if abs(d[0]) > .05 else (Mu['D'] if Mu['D'][2] > Mu['I'][2] else Mu['I']); an = math.atan2(max(-.2, float(np.dot(q, d))), -q[1]); poner(n, eje_giro(cruz(Y, d), -max(0, an - (.10 if abs(d[0]) > .05 else .30))*(.95 if abs(d[0]) > .05 else .55)))
    def mundo(s, n, x): return s.pos[n] + s.W[n] @ (np.asarray(x, float) - s.P[n])
    def giro(s, n, d): return s.W[n] @ np.asarray(d, float)


def melena(m, E, viento=V(0, 0, 0), eriza=0.0, colores=None, mat=None):
    """La gola de león: cinco vueltas de mechones largos, crema adelante, miel a los lados y tizón atrás. viento la peina hacia un lado; eriza la abre."""
    m.pieza('Melena', (0, 0, 0)); az = random.Random(23); vi = np.asarray(viento, float); abre_boca = GESTO.get('boca') == 'abierta'
    def tinte(g, i, j):
        a = abs(((g + 180) % 360) - 180)
        if a < 34: return (C2, C0) if i % 3 else (C1, C0)
        if a < 58: return ((O2, O0), (C3, C1), (O2, O1))[i % 3]
        if a < 108: return ((O4, O2), (O3, O1), (O4, O1), (O5, O2))[(i + j) % 4]
        return ((O5, O3), (O4, O2), (O6, O4), (O5, O2))[(i + j) % 4]
    def mata(p, d0, d1, n, L, w, a, b):
        s = uni(cruz(d0, n)) if np.linalg.norm(cruz(d0, n)) > .05 else uni(cruz(n, Y)); d1 = d1 + vi*(.55 + .45*az.random())
        for e, f, ww in ((0, 1.0, 1.0), (.72, .80, .72), (-.70, .76, .70)): guedeja(m, p + s*w*e*.8 - n*(.014 if e else 0), d0 + s*e*.30, d1 + s*e*.24 + V(*(az.uniform(-.10, .10) for _ in 'xyz')), n, L*f*az.uniform(.92, 1.10), w*ww, w*.50*ww, mz(a, b, .0 if e == 0 else .12), mz(b, a, .0 if e == 0 else .30), ese=.25)
    #        pieza    y      z     lado  adel  atrás  n   largo(adelante, lado, atrás)  ancho  abre
    for j, (pz, y, z, a, f, b, N, La, Ll, Lt, w, ab) in enumerate((('Pecho', 1.372, .004, .270, .205, .222, 20, .285, .270, .180, .058, .30), ('Pecho', 1.425, .006, .240, .185, .205, 20, .290, .310, .230, .060, .55), ('Cuello', 1.500, .020, .222, .185, .200, 19, .300, .330, .270, .058, .80), ('Cuello', 1.575, .035, .215, .180, .195, 18, .270, .330, .280, .054, 1.0))):
        for i in range(N):
            g = 360*(i + (.5 if j % 2 else 0))/N + az.uniform(-4, 4); d = polar(g); c = math.cos(math.radians(g)); q = E.mundo(pz, V(d[0]*a, y, z + d[2]*(f if c > 0 else b))); D = E.giro(pz, d); L = Ll + (La - Ll)*max(0, c)**1.5 + (Lt - Ll)*max(0, -c)**1.5; ab_ = ab*(1.0 - .45*max(0, c)**2) + eriza
            if abre_boca and abs(((g + 180) % 360) - 180) < (62 if pz == 'Cuello' else 0): continue             # con la boca abierta, la quijada baja hasta aquí
            u, v = tinte(g, i, j); mata(q - D*.030, uni(D*(.75 + ab_) + Y*(.10*ab_ - .30)), uni(-Y*(1.0 - .5*eriza) + D*(.18 + .22*ab_ + .6*eriza)), uni(D + Y*.55), L, w, u, v)
    for sg in (1, -1):                                                                                                 # las patillas: nacen en la mejilla y bajan a juntarse con la gola
        for i, (x, y, z, dx, dy, dz, L, a, b) in enumerate(((.300, .130, -.050, 1, .30, -.55, .210, O4, O2), (.322, .070, -.030, 1, .10, -.50, .260, O3, O1), (.330, .005, -.015, 1, -.12, -.46, .300, O4, O2), (.322, -.060, .000, 1, -.34, -.42, .320, O2, O0), (.298, -.120, .020, .95, -.62, -.36, .310, C2, C0), (.258, -.170, .045, .80, -.90, -.24, .290, C2, C0), (.205, -.205, .080, .55, -1, -.10, .260, C1, C0), (.310, .040, -.120, 1, .05, -.8, .290, O5, O3), (.312, -.050, -.110, 1, -.25, -.8, .320, O5, O2), (.280, -.140, -.090, .9, -.6, -.6, .320, O4, O1))):
            if abre_boca and y < -.10 and z > 0: x, y, z, dx, dz, L = x*1.10, y + .050, z - .070, 1.2, -.7, L*.8          # las de adelante se abren para que se vea la boca
            p = E.mundo('Cabeza', h_(sg*x*.90, y, z)); d = E.giro('Cabeza', V(sg*dx, dy, dz)); mata(p, uni(d + Y*.10 + eriza*Y*.3), uni(d*.45 - Y*(.85 - .7*eriza)), uni(E.giro('Cabeza', V(sg*.6, .35, .75))), L, .046, a, b)
    for j, (y, r, zz, L, nn, w) in enumerate(((.235, .150, .95, .420, 5, .058), (.180, .225, .95, .460, 6, .062), (.090, .268, .92, .440, 7, .062), (-.020, .280, .90, .380, 7, .060), (-.125, .245, .90, .300, 7, .056))):   # la nuca: mechones largos que caen hasta los hombros
        for i in range(nn):
            t = (i + (.25 if j % 2 else .5))/nn; g = 108 + 144*t; d = polar(g); p = E.mundo('Cabeza', h_(d[0]*r, y, -.040 + d[2]*r*zz)); D = E.giro('Cabeza', d); u, v = ((O5, O3), (O4, O2), (O4, O1), (O5, O2), (O3, O1))[(i*2 + j) % 5]
            mata(p, uni(D*.9 + Y*(.40 - .14*j)), uni(D*(.40 - .04*j) - Y*1.0 + V((t - .5)*-.5, 0, 0)), uni(D + Y*.7), L*az.uniform(.90, 1.10), w, u, v)

def trenza(m, pts, r, c0, c1):
    P = [np.asarray(q, float) for q in pts]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = list(zip(L, P)); n = int(L[-1]/(r*.92)); N = Z
    for i in range(n):
        u = L[-1]*(i + .5)/n; c = curva(cl, u); d = uni(curva(cl, min(L[-1], u + .01)) - curva(cl, max(0, u - .01))); S, N = marco(d, N); sg = 1 if i % 2 else -1; k = 1 - .35*i/n; bola(m, c + S*sg*r*.42*k, (r*.70*k, r*1.05*k, r*.72*k), c0 if i % 3 else c1, n=7, eje=uni(d - S*sg*.75), jit=.05)
    for t in (.30, .86):
        c = curva(cl, L[-1]*t); d = uni(curva(cl, L[-1]*t + .01) - curva(cl, L[-1]*t - .01)); S, N = marco(d, Z); k = 1 - .35*t; m.loft([ovalo(c + d*h, S, N, r*q*k, r*q*k, n=9, p=2.1, fase=.5) for h, q in ((-.020, 1.05), (-.014, 1.28), (.014, 1.28), (.020, 1.05))], lambda u, k_, cc, n_: oro(u, k_, cc, n_), 'Metal', jit=.02)
    d = uni(P[-1] - P[-2]); [m.mechon(P[-1] - d*.012 + V(a, 0, b), uni(d + V(a*9, 0, b*9)), .085, .016, .012, c1, c0, arriba=Z, quilla=.6) for a, b in ((0, .006), (.008, -.004), (-.008, -.004))]

def cola(m, pts, viento=V(0, 0, 0)):
    """La cola de Maine Coon: un plumero enorme de anillos oscuros."""
    m.pieza('Cola', (0, 0, 0)); az = random.Random(31); P = [np.asarray(q, float) for q in pts]; cl = [(i/(len(P) - 1), q) for i, q in enumerate(P)]; K = 22; X_ = [curva(cl, i/K) for i in range(K + 1)]; rr = lambda u: float(np.interp(u, (0, .08, .22, .45, .70, .88, 1), (.050, .072, .108, .140, .146, .105, .035)))
    N = Z; M = []
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); S, N = marco(d, N); M.append((x, d, S, N))
    osc = lambda u: u > .93 or (u*7.2) % 1 > .56
    m.loft([ovalo(x, S, N_, rr(i/K)*.86, rr(i/K)*.86, n=9, p=2.1, fase=.5) for i, (x, d, S, N_) in enumerate(M)], lambda u, k, c, n: O5 if osc(u) else O3, jit=.05)
    for i in range(1, K + 1):
        x, d, S, N_ = M[i]; u = i/K; r = rr(u); n = 9 if u < .2 else 12; L = float(np.interp(u, (0, .2, .5, .85, 1), (.105, .185, .235, .235, .20))); o = osc(u + .02)
        for k in range(n):
            t = 2*math.pi*(k + (.5 if i % 2 else 0))/n; e = S*math.cos(t) + N_*math.sin(t); a, b = ((O6, O5), (O6, O4))[k % 2] if o else ((O2, O1), (O2, O0), (O3, O1), (O1, O0))[(k + i) % 4]
            guedeja(m, x + e*r*.55 - d*.02, uni(d*.55 + e*.95), uni(d*1.0 + e*.42 + viento*.5 - Y*.12), e, L*az.uniform(.88, 1.12), .046*(.8 + .4*r/.146), .024, a, b, ese=.15)
    x, d, S, N_ = M[-1]; [guedeja(m, x + (S*a + N_*b)*.02, uni(d + (S*a + N_*b)*.4), uni(d + (S*a + N_*b)*.1 + viento*.4), S*a + N_*b + Z*.01, .24, .036, .020, O6, U1) for a, b in ((1, 0), (-.5, .8), (-.5, -.8), (0, 0))]


# ------------------------------------------------------------------------------ el mandoble
def mandoble(m, G, a, f, largo=1.560, cinta=True):
    """G: dónde lo agarra; a: hacia la punta; f: hacia dónde mira el filo. Guarda con dos patas de león, y del pomo cuelga su primer cascabel."""
    a = uni(a); f = uni(np.asarray(f, float) - a*np.dot(f, a)); n = np.cross(a, f); q = lambda u, x=0.0, z=0.0: G + a*u + f*x + n*z; m.pieza('Mandoble', (0, 0, 0)); az = random.Random(12)
    for i, u in enumerate(np.arange(-.225, .200, .034)): r = .0285 + .003*math.sin(u*9); m.loft([ovalo(q(u + h), f, n, r*k, r*k*.88, n=8, p=2.2, fase=.5) for h, k in ((-.020, .80), (-.012, 1.02), (.012, 1.06), (.021, .84))], L1 if i % 2 else L2, jit=.05)                                  # empuñadura encordada
    m.loft([ovalo(q(u), f, n, r, r*.9, n=8, p=2.2, fase=.5) for u, r in ((-.262, .024), (-.250, .038), (-.236, .038), (-.222, .028))], oro, 'Metal', jit=.02); bola(m, q(-.298), (.048, .046, .048), oro, 'Metal', n=12, eje=a, jit=.02); aro(m, q(-.298), a, .0485, .0065, G2, n=14, n2=5)
    for s in (1, -1): m.loft([ovalo(q(-.298, 0, s*z), f, a, r, r, n=10, p=2.0, fase=.5) for z, r in ((.030, .030), (.046, .028), (.049, .022))], oro, 'Metal', jit=.02); m.gema(q(-.298, 0, s*.045), n*s, .0215, .012, R1, 'Piel', n=8)
    u0 = .230                                                                                                          # la guarda
    m.loft([np.array([q(u0 + u, x*k, z*k) for u, x, z in ((-.034, -.060, -.030), (-.034, .060, -.030), (-.034, .060, .030), (-.034, -.060, .030))]) + a*h for h, k in ((-.004, .72), (.006, 1.0), (.052, 1.06), (.070, .80))], oro, 'Metal', jit=.03)
    for s in (1, -1): m.gema(q(u0, 0, s*.036), n*s, .026, .018, B2, 'Filo', n=6)
    for sg in (1, -1):
        L = [(.040, .000), (.110, -.012), (.180, -.010), (.238, .014), (.272, .052)]; m.loft([ovalo(q(u0 + h, sg*x), uni(a - f*sg*(.10 + .9*i/4)*.9), n, w, w*.86, n=8, p=2.4, fase=.5) for i, ((x, h), w) in enumerate(zip(L, (.034, .029, .028, .034, .040)))], oro, 'Metal', jit=.03)
        c = q(u0 + .070, sg*.282); d = uni(a*.86 - f*sg*.50); bola(m, c, (.046, .042, .040), lambda u, k, cc, nn: mz(G2, G1, .6 + .4*np.dot(nn, a)), 'Metal', n=9, eje=d, jit=.03)
        for z in (-.028, 0, .028): p = c + d*.030 + n*z; bola(m, p, (.0165, .026, .0165), G1, 'Metal', n=7, eje=d, jit=.03); m.mechon(p + d*.018, uni(d - f*sg*.12), .034, .0080, .0080, C1, C0, arriba=f*sg, dobla=-f*sg*.3, quilla=1, mat='Piel')
    # la hoja: ancha, con canal al medio, dos mellas de pelea y tres zarpazos grabados
    u1 = u0 + .040; perfil = ((0, .066), (.10, .066), (.13, .118), (.20, .128), (.55, .120), (1.05, .106), (largo - .26, .098), (largo - .10, .060), (largo - .02, .014), (largo, .002)); wi = lambda u: float(np.interp(u, [x for x, _ in perfil], [w for _, w in perfil])); us = sorted(set([x for x, _ in perfil] + list(np.linspace(.24, largo - .30, 11)) + [.735, .760, .785, 1.010, 1.030, 1.050]))
    mella = lambda u, sg: (.020*max(0, 1 - abs(u - .760)/.024) if sg > 0 else .015*max(0, 1 - abs(u - 1.030)/.020)); g = .0150
    def secc(u): w1, w2 = wi(u) - mella(u, 1), wi(u) - mella(u, -1); k = min(1, wi(u)/.05); ca = .026*k*(1 if u < largo - .40 else max(0, (largo - .26 - u)/.14)); return np.array([q(u1 + u, x, z) for x, z in ((w1, 0), (w1 - .034*k, g*k), (ca, g*1.05*k), (0, g*(.45 if ca > .004 else 1.05)*k), (-ca, g*1.05*k), (-w2 + .034*k, g*k), (-w2, 0), (-w2 + .034*k, -g*k), (-ca, -g*1.05*k), (0, -g*(.45 if ca > .004 else 1.05)*k), (ca, -g*1.05*k), (w1 - .034*k, -g*k))])
    m.loft([secc(u) for u in us], lambda u, k, c, nn: B0 if k in (0, 5, 6, 11) else B3 if k in (2, 3, 8, 9) else (B1 if (k in (1, 10)) != (.50 < u + (.03 if k > 5 else 0) < .60 or .645 < u + (.03 if k > 5 else 0) < .68) else B2), 'Hoja', jit=.02, jit_p=.0)      # una cara clara y la otra oscura, con un reflejo cruzado
    for s in (1, -1):
        for i in range(3): t = .235 + .050*i; P = [(q(u1 + t + .085*v, (v - .5)*.150, s*(g*1.10)), n*s) for v in np.linspace(0, 1, 6)]; m.trazo(P, .0085, .0035, B3, 'Hoja', lambda w: math.sin(math.pi*min(1, .1 + .85*w))**.7)
        for sg in (1, -1): L = [q(u1 + u, sg*(wi(u) - (mella(u, sg))) + sg*.0015, 0) for u in us if .13 <= u <= largo]; m.tubo(L, [.0042]*len(L), V(1, 1, 1), 'Filo', n=4, jit=0) if s > 0 else None
    if cinta:                                                                                                          # la cinta roja y el cascabel: cuelgan derecho, no importa cómo esté la espada
        A = q(-.338); m.tubo([A + V(.0, .01, 0), A + V(.012, -.050, .010), A + V(.004, -.105, .006)], [.0075]*3, R1, 'Pelo', n=5)
        for sg in (1, -1): m.mechon(A + V(0, -.004, 0), uni(V(sg*.9, .30, .3)), .070, .026, .010, R1, R0, arriba=Z, dobla=V(0, -.35, 0), quilla=.5, perfil=((0, .3), (.35, 1), (.7, .95), (1, .30))); guedeja(m, A, V(sg*.5, -.6, .3), V(sg*.30, -1, .1), Z, .150 + .03*sg, .020, .007, R2, R1, perfil=((0, .5), (.4, 1), (.8, 1), (1, .5)), ese=.5)
        c = A + V(.004, -.150, .006); r = .046; bola(m, c, r, oro, 'Metal', n=12, jit=.03); aro(m, c, Y, r*1.02, .0055, G2, n=14, n2=5); m.loft([biselada(c + V(0, -.020 + y, 0) + Z*(r*.93), X, Y, .026*k, .0045*k + .001, .3) for y, k in ((0, 1), (.002, .9))], U2, 'Piel'); m.gema(c + V(0, -.034, r*.70), Z, .010, .005, U2, 'Piel', n=6); aro(m, c + Y*(r + .008), Z, .012, .0040, G1, n=9, n2=4)


# ------------------------------------------------------------------------------ la mantita
def manta(m, E, viento=V(.6, 0, -1.6), largo=.800, segundos=3.0, agarre=None):
    """La mantita de cuando era gatito, anudada bajo la melena: cuadros tejidos, una luna con la pata de león bordada a mano, pescaditos, un parche y flecos."""
    from pano import Pano, elipsoide, capsula
    F, C = 16, 21; U = np.linspace(0, 1, C); pl = [[((u - .5)*(.98 + .22*f/(F - 1)), -largo*f/(F - 1)) for u in U] for f in range(F)]; pa = Pano(pl, gravedad=13.0, aire=3.0, doblez=.12, roce=.2, freno=1.2); ag = np.array([E.mundo('Pecho', V(.285*math.cos(math.pi*u), 1.425 - .015*math.sin(math.pi*u), .030 - .262*math.sin(math.pi*u))) + E.giro('Pecho', V(math.cos(math.pi*u), 0, -math.sin(math.pi*u)))*.010*math.cos(u*2*math.pi*5) for u in U])
    T = E.W['Pecho']; ab = uni(-T[:, 1] - T[:, 2]*.30); X0 = np.array([[ag[c] + ab*largo*f/(F - 1) - T[:, 2]*.02 for c in range(C)] for f in range(F)]); pa.poner(X0); b = lambda pz, x, r: elipsoide(E.mundo(pz, x), E.W[pz], r)
    ch = [b('Pecho', V(0, 1.250, .000), (.375, .26, .285)), b('Torso', V(0, 1.040, .000), (.325, .22, .262)), b('Cadera', V(0, .860, -.005), (.300, .16, .262)), b('Cuello', V(0, 1.480, .01), (.21, .12, .21))]
    for l, sg in (('D', 1), ('I', -1)): H = E.mundo('Hombrera' + l, HOMBRO*V(sg, 1, 1)); ch += [elipsoide(H, np.eye(3), (.225, .205, .225) if sg > 0 else (.205, .195, .215)), capsula(E.pos['Brazo' + l], E.pos['Antebrazo' + l], .155, .115)]
    if 'cola' in E.__dict__: ch += [capsula(E.cola[i], E.cola[i + 1], .10, .13) for i in range(min(3, len(E.cola) - 1))]
    for i in range(int(segundos*60)): t = i/60; pa.paso(ag, ch, 1/60, np.asarray(viento, float)*(1 + .30*math.sin(t*3.1) + .12*math.sin(t*7.3)))
    Q = pa.malla(); du = np.gradient(Q, axis=1); dv = np.gradient(Q, axis=0); N = np.cross(du, dv); N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True)); N *= np.sign(np.sum(N*(Q - E.mundo('Pecho', V(0, 1.1, 0))), axis=2).mean() or 1)
    m.pieza('Manta', (0, 0, 0)); mal = [[(Q[f, c], N[f, c]) for c in range(C)] for f in range(F)]
    def cuadros(u, v, c, n):
        if u > .945 or v < .045 or v > .955: return C1 if int(v*40 + u*30) % 2 else C2
        i, j = int(u/.945*5), int((v - .045)/.91*7)
        return (T1, T2, T3)[(i*2 + j) % 3] if (i, j) not in ((3, 1), (1, 5)) else ((R2, R1) if (int(u*60) + int(v*60)) % 2 else (R3, R2))[0] if (i, j) == (3, 1) else mz(O1, C2, .3)
    tela(m, mal, .014, cuadros, jit=.05)
    def f(v, u):                                                                                                       # v a lo ancho (0 a 1), u de arriba abajo: la superficie de la tela, por fuera
        x, y = min(C - 1.001, max(0, v*(C - 1))), min(F - 1.001, max(0, u*(F - 1))); i, j = int(y), int(x); a, b_ = y - i, x - j; w = ((1 - a)*(1 - b_), (1 - a)*b_, a*(1 - b_), a*b_); I = ((i, j), (i, j + 1), (i + 1, j), (i + 1, j + 1)); return sum(k*Q[q] for k, q in zip(w, I)) + uni(sum(k*N[q] for k, q in zip(w, I)))*.015, uni(sum(k*N[q] for k, q in zip(w, I)))
    esc = (1.08, largo); lado = 1.0 if np.dot(Q[2, -1] - Q[2, 0], E.giro('Pecho', X)) < 0 else -1.0                                    # al mirarla de atrás, que el dibujo quede derecho
    def bord(P, cv, cu, k, col, alto=.010): r = region([(cv + lado*x*k/esc[0], cu - y*k/esc[1]) for x, y in P]); bisel(m, f, r, [(0, 0), (.006, alto), (.02, alto)], .05, .066, col, 'Pelo', esc=esc, jit=.05)
    lu = [(math.cos(t), math.sin(t)) for t in np.linspace(math.radians(42), math.radians(318), 22)] + [(.36 + .80*math.cos(t), .80*math.sin(t)) for t in np.linspace(math.radians(292), math.radians(68), 18)]; bord([(x*.96 - .02, y) for x, y in lu], .47, .62, .170, lambda *q: G1)
    c0 = (.47 + lado*.052/esc[0], .626); k = .077; bord(HUELLA, *c0, k, lambda *q: C0)
    for x, y, a, b_, g in DEDOS_H: g = math.radians(g); bord([(x + a*math.cos(t)*math.cos(g) - b_*math.sin(t)*math.sin(g), y + a*math.cos(t)*math.sin(g) + b_*math.sin(t)*math.cos(g)) for t in np.linspace(0, 2*math.pi, 11)[:-1]], *c0, k, lambda *q: C0)
    pez = [(-1, .55), (-.62, .12), (-.2, .46), (.35, .42), (.85, 0), (.35, -.42), (-.2, -.46), (-.62, -.12), (-1, -.55)]; est = [(math.cos(math.pi*i/5 + math.pi/2)*(1 if i % 2 == 0 else .42), math.sin(math.pi*i/5 + math.pi/2)*(1 if i % 2 == 0 else .42)) for i in range(10)]
    for P, v, u, k, col in ((pez, .165, .40, .046, O0), (pez, .80, .82, .046, O0), (pez, .84, .30, .040, C1), (pez, .30, .86, .042, C1), (est, .26, .22, .030, G0), (est, .72, .16, .026, G0), (est, .86, .58, .030, G0), (est, .15, .70, .026, G0), (est, .56, .87, .026, G0)): bord(P, v, u, k, (lambda *q, c=col: c), .007)
    az = random.Random(3)
    for c in np.linspace(0, 1, 42): p, n = f(c, .999); q, _ = f(c, .93); d = uni(p - q); m.mechon(p - n*.015 - d*.01, uni(d + V(az.uniform(-.2, .2), -.15, 0)), .066*az.uniform(.85, 1.15), .012, .008, C1, C0, arriba=n, quilla=.8, perfil=((0, .6), (.5, 1), (.85, .9), (1, .3)))           # flecos
    # el nudo: dos puntas que asoman por delante, sobre el hombro izquierdo
    A = E.mundo('Pecho', V(.205, 1.330, .268)); m.en('Manta'); bola(m, A, (.062, .050, .046), lambda u, k, cc, n: T1 if k % 3 else T2, n=9, jit=.06)
    for d0, d1, L, w in ((V(.35, -.75, .55), V(.10, -1, .16), .330, .066), (V(-.15, -.85, .5), V(-.16, -1, .20), .265, .058)):
        d0, d1 = E.giro('Pecho', d0), E.giro('Pecho', d1); x = A.copy(); K = 9; P = []
        for i in range(K + 1): u = i/K; d = uni(mz(d0, d1, suave(u))); P.append((x.copy(), d)); x = x + d*L/K
        malla = []
        for i, (q, d) in enumerate(P): u = i/K; S = uni(cruz(Z, -d) + V(0, 0, .25*math.sin(u*5))); n_ = uni(cruz(S, d)); n_ = n_ if n_[2] > 0 else -n_; malla.append([(q + S*v*w*(.42 + .58*suave(u*1.8)) + n_*(.012*math.cos(v*5 + u*3)), n_) for v in np.linspace(-1, 1, 6)])
        tela(m, malla, .012, lambda u, v, c, n: C1 if u > .90 else (T1 if (int(u*4) + int(v*2)) % 2 else T2), jit=.05); q, d = P[-1]
        for v in np.linspace(-.9, .9, 8): m.mechon(q + X*v*w, uni(d + V(v*.12, 0, .1)), .050, .010, .007, C1, C0, arriba=Z, quilla=.8, perfil=((0, .6), (.5, 1), (.85, .9), (1, .3)))



# ------------------------------------------------------------------------------ poses
PARTES = ('cuerpo', 'peto', 'cabeza', 'orejas', 'ojos', 'pelo', 'brazos', 'piernas', 'cinto')
def armar(m):
    for d in (EJES, EJES_MANO, EJE_OJO): d.clear()
    cuerpo(m); peto(m); cabeza(m); [oreja(m, s) for s in (1, -1)]; [f(m, s) for f in (ojo, ceja) for s in (1, -1)]; cicatriz(m); [feliz(m, s) for s in (1, -1) if GESTO.get('ojos') == 'feliz']; rayas(m); pelusa(m); bigotes(m); copete(m)
    for s in (1, -1): brazo(m, s); hombrera(m, s); pierna(m, s)
    cinto(m); colgados(m)

def heroe():
    """El mandoble al hombro, la otra mano en la cintura, un pie sobre la roca y la media sonrisa: así espera."""
    p = con(raiz=(0, 0, 0), cadera=(-.045, -.028, 0), giro=(-1, 8, 3), torso=(-3, 4, -5), cabeza=(-4, 4, 4), parpadoD=.09, parpadoI=.20, cejaD=.16, cejaI=.0, cenoD=-3, cenoI=2, orejaI=(0, 6, 0), pieD=pie(.075, .215, .200, 0, 20), pieI=pie(-.030, 0, -.060, 0, -20),
            manoD=man((.430, .960, .070), (-.10, .35, .95), (-.86, -.28, .42), .85, polo=(1.0, .10, -.75)), manoI=man((-.470, 1.090, .275), (-.20, .80, -.57), (.72, .36, .42), 1.0, polo=(.9, -.55, -.35)))
    return dict(p=p, viento=V(.30, .05, -.16), manta=V(.5, .1, -1.1), cola=[(-.030, .800, -.215), (.040, .720, -.380), (.220, .690, -.520), (.450, .830, -.560), (.580, 1.080, -.500), (.610, 1.330, -.430), (.740, 1.540, -.400)], arma='I')
def quieto():
    """Parado como en el juego: el mandoble derecho en la mano, para compararlo con el de hoy."""
    p = con(cadera=(0, -.018, 0), giro=(0, 0, 0), torso=(0, 0, 0), cabeza=(-2, 0, 0), parpadoD=.10, parpadoI=.12, cejaD=.06, cenoD=-2, cenoI=-1, pieD=pie(.030, 0, .015, 0, 16), pieI=pie(-.030, 0, -.015, 0, -16), manoD=man((.590, .800, .110), (-.30, .10, .95), (.05, -.98, .12), .45, polo=(1.0, -.2, -.6)), manoI=man((-.575, .930, .235), (-.10, .990, -.05), (.93, .09, .34), 1.0, polo=(.9, -.7, -.5)))
    return dict(p=p, viento=V(.06, 0, -.05), manta=V(.10, 0, -.55), cola=[(0, .800, -.215), (.020, .700, -.370), (.130, .620, -.520), (.340, .660, -.610), (.530, .860, -.590), (.590, 1.110, -.520), (.700, 1.330, -.490)], arma='I', gesto=dict(boca='feliz'))

def rugido():
    """Furia del bosque: ruge, se le eriza la melena y se le prende, y las hojas le giran alrededor."""
    p = con(cadera=(0, -.075, 0), giro=(3, -10, 0), torso=(9, 8, 0), cabeza=(-23, 8, -4), boca=56, nariz=-6, parpadoD=.26, parpadoI=.26, cejaD=-.06, cejaI=-.06, cenoD=15, cenoI=15, orejaD=(-14, 14, -10), orejaI=(-14, 14, -10), pieD=pie(.075, 0, .150, 0, 26), pieI=pie(-.085, 0, -.120, 0, -30), manoD=man((-.120, .860, .500), (-.72, .69, .08), (-.52, -.60, .60), 1.0, polo=(1.0, -.5, -.3)), manoI=man((-.360, 1.050, .400), (-.72, .69, .08), (.58, .62, .53), 1.0, polo=(1.0, -.2, -.5)))
    return dict(p=p, viento=V(0, .55, -.35), eriza=.42, manta=V(.9, .8, -2.4), cola=[(0, .790, -.215), (-.030, .760, -.400), (.060, .860, -.590), (.260, 1.060, -.680), (.420, 1.340, -.640), (.440, 1.620, -.540), (.560, 1.860, -.480)], arma='I', gesto=dict(boca='abierta'), furia=True)

def tierno():
    """Cuando nadie lo ve: sentado en el pasto, jugando con el ovillo."""
    p = con(cadera=(0, -.560, -.060), giro=(-7, 0, 3), torso=(12, 0, -4), cabeza=(15, 4, 7), pieD=pie(.110, .045, .420, 0, 34, -62), pieI=pie(-.110, .045, .420, 0, -34, -62), manoD=man((.210, .640, .470), (.10, .72, .60), (-.62, .30, .55), .42, 'R', polo=(1.0, -.4, -.4)), manoI=man((-.250, .570, .480), (-.10, .72, .60), (.62, .22, .60), .42, 'R', polo=(1.0, -.4, -.4)), orejaD=(4, 8, 6), orejaI=(4, 8, 6))
    return dict(p=p, viento=V(.05, 0, -.05), manta=V(.05, 0, -.35), cola=[(.030, .260, -.270), (.200, .170, -.420), (.480, .150, -.400), (.730, .160, -.160), (.790, .170, .180), (.660, .180, .500), (.400, .200, .720)], gesto=dict(boca='feliz', ojos='feliz'), ovillo=(-.010, .690, .660))
POSES = dict(heroe=heroe, quieto=quieto, rugido=rugido, tierno=tierno)

def fauces(m, E):
    """Lo hondo de la boca abierta: un embudo que va de los labios y la quijada a la garganta. Se arma con la pose puesta, porque une dos piezas."""
    m.pieza('Fauces', (0, 0, 0)); H = lambda q: E.mundo('Cabeza', q); M_ = lambda q: E.mundo('Mandibula', q); ar = [(1, u) for u in (.96, .80, .60, .40, .20)] + [(1, 0)] + [(-1, u) for u in (.20, .40, .60, .80, .96)]; ab = ((.146, -.176, .080), (.138, -.180, .150), (.118, -.184, .235), (.084, -.186, .305), (.040, -.188, .345))
    R = np.array([H(labio(sg, u, .014, -.016)) for sg, u in ar] + [M_(h_(-x, y, z)) for x, y, z in ab] + [M_(h_(x, y, z)) for x, y, z in ab[::-1]]); T = E.mundo('Cabeza', h_(0, -.165, -.030)); m.loft([T + (R - T)*k + E.giro('Cabeza', V(0, 0, dz)) for k, dz in ((1, 0), (.90, -.010), (.66, -.012), (.36, 0))], [ENCIA, mz(ENCIA, BOCA, .75), BOCA, mz(BOCA, U2, .75)], 'Piel', tapas=(False, True), hueco=True, jit=.03, jit_p=0)
    for sg in (1, -1):                                                                                                 # la piel de la comisura, que se estira
        a, b, c = H(labio(sg, .98, .0, .0)), M_(h_(sg*.150, -.180, .075)), H(h_(sg*.150, -.150, .050)); m.tubo([a, mz(mz(a, b, .5), c, .30), b], [.016, .010, .016], ENCIA, 'Piel', n=6, jit=.02)

def furia(m, E):
    """La melena en llamas y las hojas que giran, como dice la habilidad Furia del bosque."""
    m.pieza('Furia', (0, 0, 0)); az = random.Random(44); P = E.mundo('Cabeza', h_(0, .02, -.05)); A = E.W['Cabeza']
    for j, (r, L, w, mat, n, pr) in enumerate(((.400, .66, .056, 'Fuego', 34, -.10), (.350, .50, .044, 'Chispa', 30, -.02), (.300, .31, .031, 'Sol', 24, .05))):
        for i in range(n):
            t = -.32*math.pi + 1.64*math.pi*(i + .5*(j % 2))/(n - 1) + az.uniform(-.06, .06); d = A @ V(math.cos(t), math.sin(t), 0); k = .80 + .35*max(0, math.sin(t)); p = P + d*V(r*1.05, r*.98, r) + A @ V(0, 0, pr + az.uniform(-.06, .06)); guedeja(m, p, uni(d + A @ V(0, 0, -.35)), uni(d*.30 + Y*1.1 + V(az.uniform(-.75, .75), 0, -.25)), uni(A @ V(0, .2, 1)), L*k*az.uniform(.55, 1.28), w*az.uniform(.8, 1.2), w*.45, V(1, 1, 1), V(1, 1, 1), mat=mat, ese=az.uniform(.3, 1.3)*az.choice((-1, 1)), jit=0, jit_p=0, perfil=((0, .3), (.14, .8), (.34, 1), (.56, .72), (.76, .38), (.90, .14), (1, 0)))
    for i in range(46): t = az.uniform(0, 2*math.pi); r = az.uniform(.3, .75); p = P + V(math.cos(t)*r, az.uniform(.25, 1.0), math.sin(t)*r*.6 - .1); m.gema(p, uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), az.uniform(.006, .015), az.uniform(.010, .026), V(1, 1, 1), az.choice(('Fuego', 'Chispa', 'Sol')), n=5)
    if hasattr(E, 'arma'):                                                                                             # el filo prendido
        G, a, f = E.arma; a = uni(a); f = uni(f - a*np.dot(f, a)); n = np.cross(a, f)
        FL = ((0, .55), (.12, .95), (.30, 1), (.52, .74), (.74, .40), (.90, .15), (1, 0)); up = 1.0 if f[1] > 0 else -1.0; ancho_ = lambda u: .105 if u < 1.5 else max(.012, .105*(1.86 - u)/.36)
        for mat, N, L0, L1_, w0, dz, x0 in (('Fuego', 34, .16, .46, .046, -.030, .70), ('Chispa', 28, .12, .32, .036, .000, .82), ('Sol', 22, .07, .19, .024, .026, .92)):
            for i in range(N):                                                                                         # el lado de arriba: altas, cada una por su cuenta
                u = .36 + 1.46*((i + az.uniform(-.45, .45))/(N - 1)); u = min(1.84, max(.34, u)); k = .30 + .70*abs(math.sin(u*7.3 + 1.1)*math.sin(u*17.1 + .4))**.5; L = (L0 + (L1_ - L0)*k)*az.uniform(.70, 1.15); t = az.uniform(-.40, .40); guedeja(m, G + a*u + f*up*ancho_(u)*x0*az.uniform(.75, 1.05) + n*dz, uni(f*up + a*(.55 + t)), uni(Y*1.0 + a*(.10 + t*.7) + X*az.uniform(-.25, .25)), n, L, w0*az.uniform(.7, 1.15), w0*.42, V(1, 1, 1), V(1, 1, 1), mat=mat, ese=az.uniform(-.9, .9), jit=0, jit_p=0, perfil=FL)
            for i in range(N//2):                                                                                      # el lado de abajo: cortas y pegadas, corren hacia la punta
                u = .36 + 1.40*((i + az.uniform(-.4, .4))/(N//2 - 1)); u = min(1.80, max(.34, u)); guedeja(m, G + a*u - f*up*ancho_(u)*.90 + n*dz, uni(-f*up*.8 + a), uni(a*1.0 + Y*.35), n, (L0 + (L1_ - L0)*.35)*az.uniform(.7, 1.2), w0*.66, w0*.30, V(1, 1, 1), V(1, 1, 1), mat=mat, ese=.6, jit=0, jit_p=0, perfil=FL)
            for j in (-1, 0, 1): guedeja(m, G + a*1.74 + f*j*.018 + n*dz, uni(a + f*j*.4), uni(a*.5 + Y*.8 + X*.2*j), n, L1_*(1.15 - .3*abs(j)), w0, w0*.42, V(1, 1, 1), V(1, 1, 1), mat=mat, ese=.5*j, jit=0, jit_p=0, perfil=FL)
    for k in range(3):                                                                                                 # tres vueltas de hojas
        for i in range(17):
            t = 2*math.pi*(i/17*.82 + k/3) + .4*k; r = .98 + .10*math.sin(t*2 + k) - .06*k; y = .42 + .56*k + .30*(i/17) + az.uniform(-.05, .05)
            if math.sin(t) > .10 and abs(math.cos(t)*r) < .62 and y > 1.05: continue
            d = V(-math.sin(t), .22, math.cos(t)); m.mechon(V(math.cos(t)*r, y, math.sin(t)*r), uni(d + V(0, az.uniform(-.2, .3), 0)), .150*az.uniform(.75, 1.2), .044, .009, V(1, 1, 1), V(1, 1, 1), arriba=uni(V(math.cos(t), .5, math.sin(t))), dobla=(0, -.2, 0), quilla=.9, mat='Hojas', perfil=((0, .12), (.3, .9), (.55, 1), (.85, .45), (1, 0)), jit=0, jit_p=0)

def ovillo_suelto(m, c, r=.112):
    m.pieza('OvilloG', (0, 0, 0)); c = np.asarray(c, float); az = random.Random(6); bola(m, c, r, R2, n=13, jit=.04)
    for i in range(15): e = uni(V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))); S, N = marco(e, Y); h = az.uniform(-.55, .55)*r; q = math.sqrt(max(0, 1 - (h/r)**2))*r + .005; m.tubo([c + e*h + (S*math.cos(t) + N*math.sin(t))*q for t in np.linspace(0, 2*math.pi, 21)], [.0082]*21, R1 if i % 3 else R0, 'Pelo', n=5, tapas=(False, False), jit=.04)
    q = [c + V(.06, -.085, .05), c + V(.10, -.25, .10), c + V(.05, -.45, .14), c + V(.02, -.66, .16), c + V(.12, -.682, .28), c + V(.30, -.684, .30), c + V(.42, -.684, .18), c + V(.36, -.684, .04)]; cl = [(i/7, a) for i, a in enumerate(q)]; m.tubo([curva(cl, u) for u in np.linspace(0, 1, 30)], [.0075]*30, R1, 'Pelo', n=5)

def construir(pose='heroe', luz=90, sin=()):
    d = POSES[pose](); GESTO.clear(); GESTO.update(d.get('gesto', {})); m = Modelo(NOMBRE, 5); materiales(m); armar(m); E = Pose(m, d['p']); E.cola = [np.array(q, float) for q in d['cola']]
    if 'melena' not in sin: melena(m, E, d['viento'], d.get('eriza', 0.0)); q = lambda *x: E.mundo('Pecho', V(*x)); trenza(m, [q(-.150, 1.420, .215), q(-.185, 1.330, .290), q(-.180, 1.220, .325), q(-.172, 1.110, .322)], .030, O2, O4)
    if 'cola' not in sin: cola(m, E.cola, d['viento'])
    if 'manta' not in sin: manta(m, E, d['manta'])
    if d.get('arma') and 'arma' not in sin: l = d['arma']; dd, n, s = EJES_MANO[l]; W0 = MUNECA*V(-1 if l == 'I' else 1, 1, 1); E.arma = (E.mundo('Mano' + l, AGARRE(W0, dd, n)), E.giro('Mano' + l, s), E.giro('Mano' + l, dd)); mandoble(m, *E.arma)
    if GESTO.get('boca') == 'abierta': fauces(m, E)
    if d.get('furia'): furia(m, E)
    if d.get('ovillo'): m.piezas['Ovillo']['caras'] = []; ovillo_suelto(m, d['ovillo'])
    if luz: m.hornear_luz(sin_mats=LUCES, dirs=luz)
    return m

if __name__ == '__main__':
    import maine_coon as G
    sal = next(a for a in sys.argv[1:] if not a.startswith('--')); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G.construir(op.get('pose', 'heroe'), int(op.get('luz', 90)), tuple(op.get('sin', '').split(','))); print(m.escribir(sal))
