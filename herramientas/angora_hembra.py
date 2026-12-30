"""Angora, ella: corazón de bailarina. Aquí está la gata sola; la ropa de sus tres clases, en angora_hembra_ropa.py.

Aprendió a bailar mirando a la bailarina de una caja de música. Un día la caja se quedó muda y la bailarina dejó de girar; desde entonces baila ella en su lugar, para que
la caja no esté triste. La música que se oye cuando cura o pelea la tararea ella, y nadie ha tenido corazón para decirle que la caja no suena.

Su llave de cuerda es a ella lo que la pluma es a él: la lleva en la espalda en las tres clases, y gira cuando baila.
Los gatos blancos con un ojo azul suelen no oír de ese lado: la otra mitad de la música la inventa.

Es la misma de hoy: blanca, un ojo azul y uno ámbar, pestañas, rubor y rosado. No es él con pestañas: cintura fina, cuello largo, un moño de su propio pelo, el pelo de las
caderas que se le abre como un tutú y un plumero de cisne en la cola.

Este archivo cambia, solo en este proceso, las medidas y los colores de los módulos de él (angora.py, angora_pelaje.py, angora_ojos.py, angora_porte.py) ANTES de que los lea
angora_vivo.py: el oficio es el mismo, el cuerpo es otro. Por eso tiene que importarse primero, y nunca junto con el macho.

    import angora_hembra as H; m = H.construir()          la gata y su ropa, por piezas y por ranuras, como la lee angora_hembra_juego.py
"""
import math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
assert 'angora' not in sys.modules, 'angora_hembra se importa antes que angora: le cambia las medidas'
from prismas import *
import angora_pelo as PL

# ------------------------------------------------------------------------------ colores: el mismo blanco, con la sombra rosa y no celeste
NACAR = ('#ffffff', '#fff8f9', '#f6e8ee', '#e9d3df', '#d2b4c9', '#a98aa9', '#7d6184')
PL.W0, PL.W1, PL.W2, PL.W3, PL.W4, PL.W5, PL.W6 = (rgb(c) for c in NACAR)
PL.C0, PL.C1, PL.C2 = (rgb(c) for c in ('#fffdfa', '#fdf0ec', '#ecd6d8'))
PL.N0, PL.N1, PL.N2, PL.N3, PL.N4, PL.N5, PL.M0, PL.M1 = PL.W0, PL.W1, PL.W2, PL.W3, PL.W4, PL.W5, PL.C0, PL.C1
import angora_pelaje as PJ, angora as A
from maine_coon import guedeja
from raton_ladron import bola, tela
from lobo_feroz import MECHA
from gallo_espartano import polar, tabla
from angora_pelo import Peine, spl, W0, W1, W2, W3, W4, W5, W6, C0, C1, C2
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
A.NOMBRE = 'Angora_Hembra'
RUBOR0, RUBOR1 = rgb('#ffb7bd'), rgb('#ff94a3'); PESTANA = rgb('#1d1226')

# ------------------------------------------------------------------------------ medidas: cintura fina, cadera ancha, cuello y brazos largos
A.TRONCO = [(.900, -.005, .180, .152, .162), (.970, .000, .142, .128, .132), (1.050, .006, .130, .122, .122), (1.145, .014, .166, .160, .142), (1.245, .016, .192, .168, .152), (1.328, .008, .184, .140, .142), (1.405, .006, .124, .102, .112), (1.460, .008, .086, .080, .090)]
A.CADERA = [(.690, -.010, .080, .085, .090), (.735, -.012, .158, .130, .160), (.800, -.014, .212, .156, .206), (.870, -.012, .208, .156, .194), (.950, -.006, .158, .138, .150)]
A.P_T, A.P_C = tabla(A.TRONCO), tabla(A.CADERA)
A.HOMBRO, A.CODO, A.MUNECA = V(.222, 1.322, -.005), V(.352, 1.062, -.060), V(.470, .806, .046)
A.INGLE, A.RODILLA, A.TOBILLO, A.PLANTA = V(.106, .802, -.010), V(.128, .474, .048), V(.128, .165, -.035), V(.131, .042, .098)
A.R_BRAZO = lambda t: float(np.interp(t, (-.05, .12, .40, .70, .92, 1.05), (.068, .078, .070, .060, .054, .052)))
A.R_ANTE = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .90, 1.02), (.052, .060, .059, .051, .045, .044)))
A.R_MUSLO = lambda t: float(np.interp(t, (-.08, .10, .40, .72, .92, 1.05), (.092, .108, .100, .080, .066, .061)))
A.R_CANILLA = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .92, 1.04), (.066, .078, .074, .058, .050, .052)))
import angora_porte as PO
D3 = PO.D3
PO.TRONCO, PO.CADERA, PO.CUELLO = D3(1.10, 1, 1.08), D3(1.16, 1, 1.14), D3(1.06, 1.55, 1.06)          # el cuello, medio palmo más largo
PO.GOLA = D3(1.12, 1.02, 1.12); PO.CABEZA, PO.CACHETE = .955, .97
PO.BRAZO, PO.ANTE, PO.MANO = 1.10, 1.10, 1.14
PO.MUSLO, PO.CANILLA, PO.PIE = 1.08, 1.04, D3(1.12, 1.06, 1.14)
PO.CINTURA = ((.70, 1.0), (1.24, 1.0)); PO.COLA, PO.ARMA, PO.ARCO, PO.ADORNO = 1.18, 1.10, 1.06, 1.08
PO.CODO_ = V(.148, -.262, -.056); PO.MUNECA_ = V(.128, -.258, .112)
PO.RODILLA, PO.TOBILLO = V(.142, .474, .050), V(.146, .186, -.034)

import angora_ojos as O
O.FORMAS['gacela'] = dict(O.FORMAS['leon'], incl=.30, U=26.5, D=22.5, linea=(7.0, 3.2, 5.5), ceja='fina')               # la forma que eligió Rober para él, con la línea de arriba más gruesa y en punta
O.CEJAS['fina'] = ((15, 29, .150, .028, .20), (26, 33, .125, .021, -.20)); O.ESTILO = 'gacela'
import angora_vivo as G; G.COSTADOS = False; G.BARBITA = 0; G.BOCA_X, G.PALADAR, G.GARGANTA, G.COMISURA = .092, (.07, .105), ((0, -.146, .014), (.106, .070, .066)), G.mz(G.C1, G.ENCIA, .30)
from angora_vivo import *
from angora import h_, H_, HC, KC
CAB = PJ.CAB = h_


# ------------------------------------------------------------------------------ la cara
def afina(P):
    """Cara de corazón: de los pómulos para abajo se angosta. Vale para todo lo que cuelga de la cabeza, en las medidas de antes del porte."""
    P = np.asarray(P, float); k = sm((HC[1] - .015 - P[..., 1])/.24); ce = sm((P[..., 2] - HC[2] + .30)/.25); return np.stack([P[..., 0]*(1 - .13*k*ce), P[..., 1] + .018*k*ce*sm((P[..., 1] - HC[1] + .34)/.10), P[..., 2] - .020*sm((P[..., 2] - HC[2] - .20)/.18)], -1)
def pestanas(m, sg):
    """Tres pestañas por ojo, en el filo del párpado: bajan con él cuando cierra. Las de los ojos cerrados van en sus propias piezas."""
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = A.EJE_OJO[l]; F = O.FORMAS[O.ESTILO]; g = O.Globo(m, sg, c + n*(R - F['asoma']), F); cu = (F['U']*.92)/(F['A']**2)
    filo = lambda x: g.c + g.dp(x, F['U'] + 2.2 - cu*x*x + x*F['incl'])*(g.R + O.AIRE + .004)
    m.en('Parpado' + l)
    for x, a, L in ((23, .42, .070), (30, .16, .086), (36, -.10, .076)):
        d = uni(g.s*sg*(.90 - .25*a) + g.u*(.35 + .9*a) + g.n*.35); m.mechon(filo(x) - d*.006, d, L, .0125, .0090, PESTANA, PESTANA, arriba=uni(g.u + g.n*.6), dobla=g.u*.60, quilla=.8, perfil=((0, .8), (.25, 1), (.6, .62), (1, 0)), jit_p=0)
    for nom, sube in (('Feliz', 1), ('Sereno', -1)):
        m.en(nom + l)
        for x, y, L in ((27, 0 if sube > 0 else -6, .070), (35, -8 if sube > 0 else 0, .085)):
            p = g.c + g.dp(x*F['A']/37, y*.80 + x*F['incl']*.7)*(g.R + .0170); d = uni(g.s*sg*.9 + g.u*(.55 if sube > 0 else -.55) + g.n*.30); m.mechon(p, d, L, .0115, .0085, PESTANA, PESTANA, arriba=g.n, dobla=g.u*(.5 if sube > 0 else .75), quilla=.8, perfil=((0, .8), (.25, 1), (.6, .62), (1, 0)), jit_p=0)
def rubor(m):
    """Siempre un poco colorada, como la de hoy: tres mechoncitos rosados en cada pómulo. Y un lunar debajo del ojo ámbar."""
    m.en('Cabeza'); foco = h_(0, -.040, .520)
    for sg in (1, -1):
        for a, e, L in ((37, -9.5, .070), (45, -7.5, .078), (53, -6.5, .070)):
            p, n = A.en_cara(m, sg*a, e); d = p - foco; d = uni(d - n*np.dot(d, n) + Y*.25); m.mechon(p + n*.004 - d*.016, uni(d + n*.14), L, .024, .013, RUBOR1, RUBOR0, arriba=n, dobla=-n*.20, quilla=.4, perfil=MECHA, jit_p=.02)
    p, n = A.en_cara(m, 30, -15.5); m.gema(p + n*.016, n, .0085, .006, W6, 'Piel', n=7)


def pelo_ojos(m):
    """El pelo corto de alrededor de los ojos, sin las siete guedejas donde a él le nace el jopo."""
    q = Modelo('uno', 1); q.mats = m.mats; q.pieza('a', (0, 0, 0)); q.mechon(V(0, 0, 0), Y, .1, .04, .02, W3, W0, arriba=Z, quilla=.4, perfil=((0, .50), (.22, 1), (.55, .78), (1, 0))); O.marco(m); del m.piezas['Cabeza']['caras'][-7*len(q.piezas['a']['caras']):]

# ------------------------------------------------------------------------------ el peinado: todo hacia arriba, al moño
MONO = h_(0, .440, -.090); R_MONO = .185                          # dónde va el moño y de qué porte
def hacia_mono(p, k=1.0): return uni(MONO - np.asarray(p, float))
def peinado(m, k=1.0):
    """El pelo de la cabeza, tirante hacia el moño. Desde la nuca, las sienes y la frente."""
    az = random.Random(14)
    def tira(p, n, L, w, a, b, pz, la=0.0):
        d = hacia_mono(p); d = uni(d - n*np.dot(d, n)); s = np.cross(n, d); m.en(pz); m.mechon(p - n*.010 - d*.02, uni(d + n*.16 + s*la), L, w, .024, a, b, arriba=n, dobla=-n*.16, quilla=.45, perfil=((0, .40), (.18, .92), (.45, 1), (.78, .62), (1, 0)), jit_p=.05)
    for j, (el, L, n_, cols) in enumerate(((-34, .200, 13, (W5, W2)), (-20, .215, 13, (W4, W0)), (-5, .215, 13, (W5, W1)), (11, .205, 12, (W4, W0)), (27, .185, 11, (W5, W2)), (43, .160, 9, (W4, W0)), (58, .130, 7, (W4, W1)))):      # la nuca y los lados, por vueltas
        for i in range(n_):
            a = 180 + (i + .5*(j % 2) - (n_ - 1)/2)*(196/n_) + az.uniform(-2, 2); q = A.en_cara(m, a, el + 6*abs(a - 180)/90)
            if q[0] is None: continue
            tira(*q, L*az.uniform(.92, 1.10), .046, *(cols if (i + j) % 4 else (W5, W3)), 'Cabeza', az.uniform(-.06, .06))
    for j, (el, L, xs, cols) in enumerate(((52, .170, (-44, -30, -15, 0, 15, 30, 44), (W4, W0)), (66, .150, (-52, -30, -8, 14, 36, 56), (W4, W1)), (78, .120, (-70, -35, 0, 35, 70), (W5, W1)))):          # desde la frente
        for a in xs:
            q = A.en_cara(m, a, el)
            if q[0] is not None: tira(*q, L*az.uniform(.94, 1.08), .044, *cols, 'Cabeza', a*.002)
def mono(m):
    """El moño: una bola de pelo con guedejas que le dan la vuelta en espiral, y un par de puntas que se le escaparon."""
    az = random.Random(5); m.pieza('Mono', MONO - Y*.10, 'Cabeza'); c = MONO; r = R_MONO; m.loft([ovalo(c + Y*u, X, Z, a, a*.95, n=14, p=2.05, fase=.5) for u, a in ((-r*.95, r*.52), (-r*.62, r*.80), (-r*.15, r*.93), (r*.32, r*.86), (r*.68, r*.58), (r*.88, r*.22))], lambda u, k, cc, n: W3, jit=.04)
    sup = lambda th, ph: c + V(math.sin(th)*math.cos(ph), math.sin(ph)*.94, math.cos(th)*math.cos(ph)*.97)*r
    for j, (ph, n_, L, sube) in enumerate(((-.62, 9, .200, .10), (-.22, 10, .215, .16), (.20, 9, .200, .24), (.60, 7, .165, .34), (.98, 5, .120, .40))):
        for i in range(n_):
            th = 2*math.pi*(i + .5*(j % 2))/n_ + az.uniform(-.08, .08); p = sup(th, ph); n = uni(p - c); t = uni(np.cross(Y, n)); d0 = uni(t + Y*sube + n*.42); d1 = uni(t*.75 + Y*(sube + .10) - n*.95); guedeja(m, p - n*.030, d0, d1, n, L*az.uniform(.94, 1.08), .047 - .004*j, .034, *((W4, W0), (W4, W1), (W5, W2), (W3, W0))[(i*3 + j) % 4], ese=.10, jit_p=.04)
    p = c + Y*r*.80; [guedeja(m, p, uni(V(math.cos(a), .35, math.sin(a))), uni(V(-math.sin(a), -.25, math.cos(a))), Y, .105, .036, .024, W3, W0, ese=.15) for a in (.4, 2.5, 4.6)]
def mechones(m):
    """Los dos mechones que se deja sueltos delante de las orejas, el flequillo barrido y los rulitos de la nuca. Se mecen."""
    az = random.Random(9)
    for sg, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Rizo' + l, h_(sg*.262, .135, .085), 'Cabeza'); O_ = h_(sg*.262, .135, .085)
        for (dx, dy, dz), L, w, e, cc in (((.0, .0, .0), .400, .038, .42, (W4, W0)), ((.014, .004, -.022), .330, .032, .36, (W5, W1)), ((-.012, .010, .012), .270, .025, .48, (W3, W0))):
            guedeja(m, O_ + V(sg*dx, dy, dz), uni(V(sg*.30, -.20, .62)), uni(V(-sg*.10, -1, -.10)), uni(V(sg*.8, .1, .6)), L, w, .020, *cc, ese=e, jit_p=.03)
    m.piezas['Copete']['pivote'] = h_(.060, .240, .130); m.en('Copete')                                                                    # el flequillo: nace a un lado y cruza la frente
    for i, (x, y, z, L, w, d0, d1) in enumerate(((.110, .222, .150, .330, .052, (-.55, .42, .62), (-.86, -.66, .12)), (.085, .240, .124, .330, .052, (-.65, .55, .42), (-1.0, -.42, -.12)), (.055, .256, .090, .300, .050, (-.60, .72, .20), (-.95, -.20, -.45)), (.135, .218, .128, .230, .046, (.62, .42, .50), (.82, -.72, .10)), (.150, .226, .092, .220, .044, (.70, .50, .20), (.95, -.50, -.25)))):
        guedeja(m, h_(x, y - .012, z), uni(V(*d0)), uni(V(*d1)), uni(V(x*1.2, 1, .6)), L, w, w*.50, *((W4, W0), (W3, W0), (W4, W1))[i % 3], ese=.20, jit_p=.03)
    for i in range(5): a = 180 + (i - 2)*17; p, n = A.en_cara(m, a, -40); la = uni(np.cross(Y, n)); m.en('Cabeza'); m.mechon(p - n*.01, uni(n*.75 - Y*.65 + la*.25*(i - 2)), .125, .026, .016, W5, W1, arriba=n, dobla=n*.55 + Y*.55, quilla=.6, perfil=MECHA, jit_p=.05)


# ------------------------------------------------------------------------------ el pelaje del cuerpo
_mata, _anillo, _guedeja, _pierna, _brazo = PJ.mata, PJ.anillo, PJ.guedeja, PJ.pierna, PJ.brazo
def corta(k, w=1.0):
    """Las mismas matas de él, más cortas y más finas."""
    def f(m, pe, p, d0, d1, n, L, w_, a, b, az, mg=(0, .03), tres=True, ese=.25): return _mata(m, pe, p, d0, d1, n, L*k, w_*w, a, b, az, mg, tres, ese)
    return f
def atras(k, w=1.0):
    """De la melena, solo lo de la espalda: a él se lo tapa la capa; a ella, que no lleva, le quedaba la piel a la vista."""
    f = corta(k, w)
    def g(m, pe, p, d0, d1, n, L, w_, a, b, az, mg=(0, .03), tres=True, ese=.25): return f(m, pe, p, d0, d1, n, L, w_, a, b, az, (.012, .040), tres, ese) if p[2] < -.30*math.hypot(p[0], p[2]) and p[1] < 1.45 else None
    return g
PJ.LARGO = 1.02
def pierna(m, sg, H, R, K, rm, rc):
    """Piernas largas y lisas: las vueltas de él, más cortas; los calzones los hace el tutú."""
    def an(m, f, d, t, n, L, w, cols, az, abre=.90, cae=.42, g=.024, giro_=0.0, sin=None, largo=None): L0 = L; return _anillo(m, f, d, t, n, (lambda u: L0(u)*.60) if callable(L) else L*.80, w*.88, cols, az, abre*.60, cae*.50, g*.85, giro_, sin, largo)
    PJ.anillo = an
    try: _pierna(m, sg, H, R, K, rm, rc)
    finally: PJ.anillo = _anillo
def brazo(m, sg, H, D, W_, rb, ra):
    def an(m, f, d, t, n, L, w, cols, az, abre=.90, cae=.42, g=.024, giro_=0.0, sin=None, largo=None): return _anillo(m, f, d, t, n, L if callable(L) else L*.88, w*.90, cols, az, abre*.80, cae*.75, g*.90, giro_, sin, largo)
    def gd(m, p, d0, d1, n, L, *a, **k): return None if k.get('ese') == .28 else _guedeja(m, p, d0, d1, n, L*.74, *a, **k)          # sin los flecos largos del antebrazo
    PJ.anillo, PJ.guedeja = an, gd
    try: _brazo(m, sg, H, D, W_, rb, ra)
    finally: PJ.anillo, PJ.guedeja = _anillo, _guedeja
def hombro(m, sg, H):
    """Hombros angostos y redondos: tres vueltas cortas, peinadas hacia abajo."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(90 + sg); PJ.parte(m, 'brazos', 'Hombro' + l); c = H + V(-sg*.012, .000, 0)
    for j, (ph, n, L, w, cols) in enumerate(((1.15, 5, .110, .040, PJ.CLARO), (.72, 8, .130, .043, PJ.CLARO), (.28, 9, .135, .043, PJ.PERLA), (-.12, 9, .130, .042, PJ.CLARO))):
        for i in range(n):
            t = 2*math.pi*(i + (.5 if j % 2 else 0))/n; d = V(math.cos(t)*math.cos(ph)*sg, math.sin(ph), math.sin(t)*math.cos(ph))
            if d[0]*sg < -.55: continue
            guedeja(m, c + d*V(.074, .070, .080), uni(d*.80 - Y*.45), uni(-Y + d*.30), d, L*az.uniform(.90, 1.10), w, .022, *cols[(i*2 + j) % 3], ese=.2, jit_p=.05)
def caderas(m, f):
    """El tutú de su propio pelo: tres vueltas que salen casi derechas hacia afuera y caen en la punta. Por delante y entre las piernas, cortas, para que sentada no cuelgue nada."""
    az = random.Random(71)
    for j, (y0, n, L, sale, cae, cols) in enumerate(((.905, 12, .170, .55, .50, PJ.CLARO), (.862, 14, .240, 1.05, .95, PJ.PERLA), (.822, 14, .275, 1.30, 1.10, PJ.CLARO), (.782, 13, .235, 1.15, .75, PJ.PERLA), (.742, 9, .130, .70, .30, PJ.CLARO))):
        PJ.parte(m, 'caderas2' if PJ.FINO and j > 3 else 'caderas', 'Cadera')
        for i in range(n):
            g = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-3, 3); a = PJ.frente(g); de = min(1.0, max(0.0, (46 - a)/24)); at = min(1.0, max(0.0, (a - 150)/20)); p, nn = f(g, y0); c0, c1 = cols[(i*2 + j) % len(cols)]; s_ = sale*(1 - .45*de)
            guedeja(m, p - nn*.022, uni(-Y*.30 + nn*s_), uni(-Y*(.85 + .5*de) + nn*cae*(1 - .75*de)), nn, L*(1 - .42*de - .15*at)*az.uniform(.93, 1.08), .056, .028 - .007*de, c0, c1, ese=.16*(1 - .5*de), jit_p=.05)
def alitas(m, f): pass                                         # las alitas de la espalda son de él: a ella le va la llave
PJ.hombro, PJ.caderas, PJ.alitas, PJ.pierna, PJ.brazo = hombro, caderas, alitas, pierna, brazo
PJ.ancho = lambda y: float(np.interp(y, (.70, .82, .92, 1.03, 1.14, 1.24, 1.34), (20, 24, 26, 32, 42, 48, 50)))

def oreja(m, sg):
    """Las de él, un poco más chicas y paradas. Oye de un solo lado, pero ella no lo disimula: ladea la cabeza."""
    return A.oreja(m, sg)

def cola_viva(m):
    """Plumero de cisne: nace fina, casi lisa, y se abre cada vez más hacia la punta."""
    f = curva_cola(); az = random.Random(31); K = 27; X_ = [f(i/K) for i in range(K + 1)]; rr = lambda u: float(np.interp(u, (0, .08, .22, .45, .70, .88, 1), (.036, .044, .056, .080, .100, .084, .030))); N = Z; M = []; pa = 'Cadera'; tr = lambda u: min(N_COLA - 1, int(max(0, u)*N_COLA + 1e-6))
    for i in range(N_COLA): pa = m.pieza(f'Cola{i}', JUNTAS_0[i], pa)
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); S, N = marco(d, N); M.append((x, d, S, N))
    for i in range(N_COLA):
        a, b = i/N_COLA, (i + 1)/N_COLA; m.en(f'Cola{i}'); secs = []
        for u in np.linspace(a - .012 if i else 0, b + .030 if i < N_COLA - 1 else 1, 4): j = min(K - 1, int(min(K, max(0, u*K)))); secs.append(ovalo(f(u), M[j][2], M[j][3], rr(u)*.84, rr(u)*.84, n=9, p=2.1, fase=.5))
        m.loft(secs, lambda u, q, c, n: W1, jit=.04)
    for i in range(1, K + 1):
        x, d, S, N_ = M[i]; u = i/K; r = rr(u); n = 7 if u < .3 else 12; L = float(np.interp(u, (0, .12, .28, .50, .78, 1), (.095, .120, .190, .330, .420, .400))); ab = float(np.interp(u, (0, .3, .6, .9, 1), (.42, .66, 1.05, 1.30, 1.0))); m.en(f'Cola{tr(u - .03)}')
        for h in range(n):
            t = 2*math.pi*(h + (.5 if i % 2 else 0))/n; e = S*math.cos(t) + N_*math.sin(t); a, b = ((W2, W0), (W1, W0), (W2, W1), (W3, W0))[(h*3 + i) % 4 if (h + i) % 5 == 0 else (h + i) % 3]
            guedeja(m, x + e*r*.55 - d*.02, uni(d*.60 + e*ab), uni(d*1.0 + e*.55*ab), e, L*az.uniform(.90, 1.12), .046*(.84 + .42*r/.100), .025, a, b, ese=.22)
    x, d, S, N_ = M[-1]; m.en(f'Cola{N_COLA - 1}'); [guedeja(m, x + (S*a + N_*b)*.02, uni(d + (S*a + N_*b)*.5), uni(d + (S*a + N_*b)*.10), S*a + N_*b + Z*.01, .40, .046, .024, W3, W0) for a, b in ((1, 0), (-.5, .8), (-.5, -.8), (0, 0), (.3, -.7))]
    for i in range(1, N_COLA):
        m.pieza(f'ColaE{i}', (JUNTAS_0[i] + JUNTAS_0[i + 1])/2, f'Cola{i}', .002)
        for h in (.25, .75):
            u = (i + h)/N_COLA; x, d, S, N_ = M[int(u*K)]; x = f(u); r = rr(u)
            for k in range(11): t = 2*math.pi*(k + h)/11; e = S*math.cos(t) + N_*math.sin(t); m.mechon(x + e*r*.7, uni(e + d*.10), .36*az.uniform(.85, 1.15), .042, .030, W4, W0, arriba=d, quilla=1.0, perfil=((0, .8), (.35, 1), (.75, .5), (1, 0)))


# ------------------------------------------------------------------------------ el cuerpo armado
TODO = ('',)
VE = {('brazos', 'Hombro'): G.SA, ('brazos', 'Brazo'): TODO, ('punos', 'Antebrazo'): TODO, ('antebrazos', 'Antebrazo'): TODO, ('muslos', 'Muslo'): TODO, ('canillas', 'Canilla'): TODO, ('tobillos', 'Canilla'): ('sin_zapatos',)}
LISO = {**{n: G.SA for n in ('Torso', 'Pecho')}, 'Cadera': (G.NADIE,), **{n + l: ('sin_zapatos',) for n in ('Pie', 'Garra') for l in 'DI'}}
def cuerpo_vivo(m):
    """El de él (angora_vivo.cuerpo_vivo) con su peinado: el moño se ve siempre; los mechones de la nuca y la melena no existen."""
    A.cuerpo(m); G.cabeza_viva(m); [oreja(m, s) for s in (1, -1)]; [O.ojo_vivo(m, s) for s in (1, -1)]; O.montura(m); [O.ceja(m, s) for s in (1, -1)]; A.pelusa(m); pelo_ojos(m); G.bigotes_vivos(m); rubor(m); [pestanas(m, s) for s in (1, -1)]; [f(m, s) for f in (A.brazo, A.pierna) for s in (1, -1)]
    for n, L in LISO.items():
        C_ = [c for c in m.piezas[n]['caras']]
        for r in L[1:]: m.piezas[n]['caras'] += [copia(c, r, m) for c in C_]
        for c in C_: marca(m, c, L[0])
    PJ.FINO = True
    try: A.pelaje(m)
    finally: PJ.FINO = False
    for n in [n for n in m.orden if n.startswith('Pelo.')]:
        _, parte, hueso = n.split('.'); L = VE.get((parte, hueso.rstrip('DI')), G.PELO[parte]); C_ = m.piezas[n]['caras']
        for r in L[1:]: m.piezas[hueso]['caras'] += [copia(c, r, m) for c in C_]
        for c in C_: marca(m, c, L[0])
        m.piezas[hueso]['caras'] += C_; del m.piezas[n]; m.orden.remove(n)
    PJ.mata = corta(.66, .86); G.gajos(m); viste(m, S_, G.gola_viva, m, False); PJ.mata = corta(.46, .80); viste(m, 'con_armadura', G.gola_viva, m, True); PJ.mata = atras(.80, .92); viste(m, 'con_armadura', G.gola_viva, m, False); PJ.mata = corta(.60, .80); G.patillas(m); PJ.mata = _mata
    peinado(m); mono(m); mechones(m); cola_viva(m)
S_ = G.S_
def capas_(ropa): return [(a, b, ra*.92 + (.030 if ropa and i >= 3 else 0), rb*.92 + (.030 if ropa and i >= 3 else 0)) for i, (a, b, ra, rb) in enumerate(A.capsulas(G.Reposo_))]
G.capas = capas_

def armar(m, ropa=True):
    for d in (G.EJES_MANO, G.EJE_OJO, G.EJE_COM): d.clear()
    G.GESTO.clear(); G.TELAS.clear(); G.CADENAS.clear(); G.NUEVO.clear(); G.JUNTAS[:] = G.JUNTAS_0; cuerpo_vivo(m)
    if ropa: import angora_hembra_ropa as RO; RO.vestir(m, G)
    G.efectos(m); q = G.sin_madre(m); assert not q, q
    # la cara más fina, antes de que el porte mueva todo
    de = {n for n in m.orden if n in de_cabeza(m)}
    for n in de:
        for c in m.piezas[n]['caras']: c[0] = afina(c[0])
        m.piezas[n]['pivote'] = afina(m.piezas[n]['pivote'])
    for l, (c, n, s, u, R) in list(A.EJE_OJO.items()): A.EJE_OJO[l] = (afina(c), n, s, u, R)
    PO.agranda(m, G)
def de_cabeza(m):
    """Lo que cuelga de la cabeza y es de la cara (los adornos y las telas, no)."""
    q = {'Cabeza'}
    for n in m.orden:
        if m.piezas[n]['padre'] in q and not n.startswith(('Oreja', 'Mono', 'Rizo', 'Copete')) and m.piezas[n]['escala'] > .5: q.add(n)
    return q | {n for n in m.orden if m.piezas[n]['padre'] in q and n.startswith(('Feliz', 'Sereno', 'Rubor', 'BocaO', 'Arrugas', 'Dientes', 'PupilaG'))}
def construir(ropa=True, escala=G.ESCALA, luz_=60):
    m = Modelo(A.NOMBRE, 5); G.materiales_vivos(m)
    if ropa: import angora_hembra_ropa as RO; RO.materiales(m)
    armar(m, ropa)
    if luz_: G.luz(m, luz_)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    m.escala = escala; return m
