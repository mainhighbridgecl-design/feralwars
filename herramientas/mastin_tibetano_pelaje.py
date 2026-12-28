"""El Mastín tibetano sin nada puesto: solo él, con su pelo. Es la base de todo jugador y lo que asoma entre las piezas de la armadura.

Mismo oficio que maine_coon_pelaje.py: pocos mechones y grandes, en vueltas trabadas como ladrillos, una clara y una oscura, que caen a lo largo de cada hueso. El
largo, el color y hacia dónde cae salen de un dibujo, nunca al azar. En vez de rayas de gato, el manto de los mastines negro y fuego: lomo de chocolate amargo con
las puntas canela, pechera dorada desde la garganta hasta la panza (la de hoy, en vóxeles, también es clara), guantes y calcetines de fuego, «pantalones» de pelo
largo y dorado por atrás, y la cola con el fleco dorado por dentro.

Marcas suyas: el mechón blanco sobre la oreja izquierda, que le quedó desde la noche de la avalancha, y una muesca en la oreja derecha. En el pecho no va ningún dibujo.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mastin_tibetano import *

frente = lambda g: abs(((g + 180) % 360) - 180)                # 0 adelante, 180 en el espinazo
#           y      z     lado  adelante atrás: pecho hondo, cintura más angosta. Siempre más chico que la armadura
TRONCO_L = [(.870, -.005, .286, .250, .238), (.940, .000, .296, .264, .244), (1.030, .008, .334, .300, .264), (1.130, .014, .388, .330, .290), (1.230, .012, .424, .334, .304), (1.320, .008, .414, .300, .296), (1.395, .006, .352, .246, .264), (1.465, .012, .270, .200, .222), (1.530, .018, .200, .168, .182)]
CADERA_L = [(.630, -.010, .120, .130, .130), (.685, -.010, .256, .222, .232), (.765, -.010, .324, .268, .272), (.840, -.008, .314, .258, .256), (.890, -.006, .284, .238, .234), (.940, -.005, .220, .182, .184)]
P_TL, P_CL = tabla(TRONCO_L), tabla(CADERA_L)
en_torso = superficie(lambda g, y: P_TL(g, y), lambda g, y: P_TL.eje(y)); en_cad = superficie(lambda g, y: P_CL(g, y), lambda g, y: P_CL.eje(y))
def ancho(y): return float(np.interp(y, (.70, .82, .92, 1.03, 1.14, 1.24, 1.36), (17, 23, 29, 36, 43, 48, 54)))               # medio ancho de la pechera, en grados

CLARO, OSCURO = ((P4, P1), (P5, P0), (P4, P0)), ((P6, P5), (P6, P4), (P6, P4))
PASO = ((P4, F2), (P3, F1), (P4, P0))                          # donde el chocolate se vuelve fuego
FU1, FU2 = ((F3, F0), (F2, F0), (F3, F1)), ((F4, F2), (F4, F2), (F4, F3))
DORADO = ((F2, F0), (F1, F0), (F3, F0), (F2, F1))

def anillo(m, f, d, t, n, L, w, cols, az, abre=.80, cae=.36, g=.028, giro_=0.0, sin=None, tinte=None, ese=.18):
    """Una vuelta de guedejas alrededor de un hueso: salen hacia afuera y caen a lo largo de d. tinte(u) -> colores propios para ese lado, o None."""
    for i in range(n):
        u = 360*(i + giro_)/n + az.uniform(-.10, .10)*360/n
        if sin and sin(u): continue
        p, e = f(u, t); q = tinte(u) if tinte else None; q = q or cols; a, b = q[(i*2 + int(t*10)) % len(q)]; guedeja(m, p - e*.024, uni(d*.55 + e*abre), uni(d + e*cae - Y*.12), e, (L(u) if callable(L) else L)*az.uniform(.90, 1.10), w, g, a, b, ese=ese, jit_p=.05)


# ------------------------------------------------------------------------------ pecho, lomo y hombros
def torso(m):
    az = random.Random(52); pz = lambda y: 'Pecho' if y > 1.17 else 'Torso'; piel = lambda u, k, c, n: F3 if frente(math.degrees(math.atan2(c[0], c[2] - .010))) < ancho(c[1]) - 3 else P5
    m.en('Torso'); anillos([q for q in TRONCO_L if q[0] < 1.20], m, piel, n=24, jit=.04); m.en('Pecho'); anillos([q for q in TRONCO_L if q[0] > 1.12], m, piel, n=24, jit=.04)
    # el lomo y los costados: vueltas de guedejas, clara y oscura, más altas en el espinazo: de espaldas se leen en punta
    for j, (y0, n, L, w, cols) in enumerate(((1.345, 15, .220, .074, CLARO), (1.265, 15, .220, .074, OSCURO), (1.185, 15, .215, .074, CLARO), (1.105, 15, .210, .073, OSCURO), (1.028, 14, .200, .072, CLARO), (.955, 14, .190, .070, OSCURO), (.885, 14, .165, .066, CLARO))):
        for i in range(n):
            u = -1 + 2*(i + (.5 if j % 2 else 0))/(n - .5); y = y0 + .055*math.cos(math.radians(u*150)) - .030; g = 180 + u*(180 - ancho(y) + 4) + az.uniform(-2, 2)
            if y0 < .94 and abs(u) > .80: continue                                                                       # abajo, por delante, nada que cuelgue entre las piernas
            p, nn = en_torso(g, y); a, b = cols[(i*2 + j) % len(cols)]; borde = abs(u) > .90; m.en(pz(y)); guedeja(m, p - nn*.024, uni(-Y*.55 + nn*.78), uni(-Y + nn*.30), nn, L*az.uniform(.92, 1.10), w, .032, mz(P3, F4, .5) if borde else a, F1 if borde else b, ese=.18, jit_p=.05)
    for j, y in enumerate((1.300, 1.215, 1.135, 1.055, .980, .910)): m.en(pz(y)); p, nn = en_torso(180 + (3 if j % 2 else -3), y); guedeja(m, p + nn*.004, uni(-Y*.55 + nn*.80), uni(-Y + nn*.36 + X*(.10 if j % 2 else -.10)), nn, .205, .058, .036, P6, P5, ese=.2, jit_p=.04)      # el espinazo
    pechera(m, az, pz)

def pechera(m, az, pz):
    """La pechera dorada, lisa, sin ningún dibujo: una capa trabada como ladrillos y, encima, mechones largos que se juntan en punta hacia la panza."""
    baja = lambda y: min(1.0, max(0.0, (1.16 - y)/.30))
    def una(g, y, L, w, g_, u, c0, c1, alza, junta, k):
        q = .62*baja(y); c0, c1 = mz(c0, F4, q), mz(c1, F2, q)
        p, nn = en_torso(g, y); la = uni(np.cross(Y, nn))
        if L > .03: m.en(pz(y)); guedeja(m, p + nn*alza, -Y*.55 + nn*.80 + la*(u*.40 + k), -Y + nn*.05 + la*(u*junta + k*1.4), nn, L, w, g_, c0, c1, ese=.22, jit_p=.04)
    for j, y in enumerate((1.360, 1.290, 1.220, 1.150, 1.080, 1.015, .955, .908, .880)):
        w = ancho(y); n = max(5, int(round(w*2/13)))
        for i in range(n + j % 2):
            u = (i + (0 if j % 2 else .5))/n*2 - 1; b = abs(u) > .80; r = az.random()
            una(u*w*.98 + az.uniform(-1.6, 1.6), y + az.uniform(-.010, .010), min(.215, y - .790 + .026*(1 - abs(u)))*az.uniform(.80, 1.16), .058*az.uniform(.90, 1.12), .030, u, mz(P3, F3, .60) if b else mz(F4, F2, r), F1 if b or r < .35 else F0, -.022, .34, az.uniform(-.10, .10))
    for j, (y, w, n, L) in enumerate(((1.335, 38, 7, .275), (1.255, 33, 7, .275), (1.175, 27, 6, .265), (1.095, 21, 5, .250), (1.020, 13, 3, .215))):      # los largos, que se van juntando
        for i in range(n): u = (i + .5)/n*2 - 1; r = az.random(); una(u*w + az.uniform(-2, 2), y + az.uniform(-.014, .014), L*az.uniform(.84, 1.12), .066*az.uniform(.88, 1.10), .034, u, mz(F3, F2, r), F0 if r < .55 else mz(F0, C1, .55), .002, -.16, az.uniform(-.12, .12))

def lomo(m, E):
    """La melena sigue por la espalda, como un manto. Con armadura no va: ahí cae la frazada."""
    az = random.Random(77); tin = ((P5, P1), (P4, P0), (P6, P2), (P4, P1), (P6, P3)); m.en('Melena')
    for j, (y, g0, n, L, w, k0, k1) in enumerate(((1.215, 30, 5, .290, .070, .55, .16), (1.300, 50, 8, .350, .074, .72, .24), (1.385, 72, 11, .380, .074, .88, .32))):
        for i in range(n):
            g = 180 + g0*(2*(i + .5)/n - 1) + az.uniform(-3, 3); p, nn = en_torso(g, y); d = polar(g); a, b = tin[(i*2 + j*3) % 5]; q = lambda v: E.giro('Pecho', v)
            guedeja(m, E.mundo('Pecho', p - nn*.030), uni(q(d*k0 + Y*.12)), uni(q(-Y + d*k1 + X*az.uniform(-.10, .10))), uni(q(d + Y*.35)), L*az.uniform(.90, 1.12)*(1 - .18*abs(g - 180)/90), w, .036, a, b, ese=.24, jit_p=.05)

def hombro_peludo(m, sg):
    """Donde la armadura pone la hombrera, él tiene un manojo grande de melena: le ensancha los hombros, que es lo que hace un tanque."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(90 + sg); H = HOMBRO*V(sg, 1, 1); ex = uni(V(sg, .22, 0)); ey = uni(np.cross(Z, ex)*sg); c = H + V(sg*.010, -.004, 0); perf = [(-.170, .152), (-.100, .186), (-.022, .202), (.054, .192), (.114, .152), (.156, .098), (.176, .032)]
    R = lambda h: float(np.interp(h, [a for a, _ in perf], [b for _, b in perf])); aro_ = lambda t, h, r: c + (ex*math.cos(math.radians(t)) + Z*math.sin(math.radians(t))*1.06)*r + ey*h; f = superficie(lambda t, h: aro_(t, h, R(h)), lambda t, h: c + ey*h); m.pieza('Hombrera' + l, H, 'Hombro' + l)
    m.loft([np.array([aro_(360*(i + .5)/14, h, r) for i in range(14)]) for h, r in perf], lambda u, k, cc, n: P5 if u < .45 else P4, jit=.05)
    tin = (((P4, P0), (P4, P1), (P5, P1)), ((P5, P2), (P4, P0), (P5, P1)), ((P6, P2), (P5, P2), (P6, P3)), ((P5, P0), (P5, P1), (P6, P2)))
    for j, (h, n, L, w) in enumerate(((.134, 8, .180, .060), (.070, 11, .225, .066), (-.012, 13, .250, .068), (-.096, 13, .250, .066))):
        for i in range(n):
            t = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-6, 6); ct = math.cos(math.radians(t))
            if ct < (-.62 if j < 2 else -.30): continue                                                                # del lado del cuello ya está la melena
            p, nn = f(t, h); dn = uni(f(t, h - .02)[0] - p); a, b = tin[j][(i*2 + j) % 3]; guedeja(m, p - nn*.026, nn*.80 + dn*.55 + Y*.10, -Y*1.0 + nn*(.34 - .04*j) + dn*.25, nn, L*az.uniform(.88, 1.12)*(.86 + .14*max(0, ct)), w, .034, a, b, ese=.24, jit_p=.05)


# ------------------------------------------------------------------------------ brazos y piernas: lo mismo sirve vestido, en lo que queda a la vista
def brazo_pelo(m, sg, desnudo):
    """Vueltas de chocolate hasta medio antebrazo; ahí se vuelve fuego y empiezan los guantes. En el codo, un fleco largo."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(60 + sg); H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W - C); fb = alrededor(H, C, V(sg, .4, 0), lambda g, t: RB(t)*.93); fa = alrededor(C, W, V(sg, .35, -.35), lambda g, t: RA(t)*.92)
    m.en('Brazo' + l)
    for j, (t, n, L, cols) in enumerate(((.04, 11, .165, CLARO), (.22, 11, .165, OSCURO), (.40, 11, .160, CLARO), (.58, 11, .152, OSCURO), (.76, 11, .142, CLARO), (.92, 10, .130, OSCURO))):
        if not desnudo and t < (.70 if sg > 0 else .30): continue                                                       # debajo de la hombrera no asoma nada
        anillo(m, fb, d, t, n, L, .060, cols, az, .72, .32, giro_=.5*(j % 2))
    for g, L, a, b in () if not desnudo and sg > 0 else ((128, .21, P5, P1), (150, .26, P4, P0), (172, .28, P6, P2), (194, .28, P4, P0), (216, .26, P5, P1), (236, .21, P6, P3)): o, n = fb(g, .96); guedeja(m, o - n*.02 - e*.03, uni(n*.85 - e*.45), uni(n*.30 - Y*.95), n, L*(1 if desnudo else .70), .056, .030, a, b, ese=.2, jit_p=.05)
    m.en('Antebrazo' + l); hasta = 1.0 if desnudo else (.16 if sg > 0 else .30)
    for j, (t, n, L, cols) in enumerate(((-.12, 11, .150, OSCURO), (.03, 11, .150, CLARO), (.17, 11, .148, OSCURO), (.31, 11, .142, PASO), (.44, 10, .134, FU1), (.56, 10, .128, FU2), (.68, 10, .120, FU1), (.80, 10, .112, FU2), (.905, 10, .096, FU1))):
        if (desnudo or t > 0) and t < hasta: anillo(m, fa, e, t, n, L if desnudo or sg < 0 else .080, .054, cols, az, .72 if desnudo or sg < 0 else .40, .30 if desnudo or sg < 0 else .10, giro_=.5*(j % 2), g=.025)      # el codo del escudo: corto, que el brazal empieza ahí mismo

def pierna_pelo(m, sg, desnudo):
    """Los «pantalones» del mastín son de pelo: largos y dorados por atrás, y se le abren sobre la rodilla. Abajo, calcetín de fuego."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(75 + sg); H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R); atras = lambda g: max(0.0, -math.sin(math.radians(g*sg))); fuera = lambda g: max(0.0, math.cos(math.radians(g)))
    fm = alrededor(H, R, V(sg, 0, 0), lambda g, t: RM(t)*.95); m.en('Muslo' + l); L = lambda k: (lambda g: k + .095*atras(g) + .030*fuera(g)); ing = lambda g: math.cos(math.radians(g)) < -.80
    for j, (t, n, k, w, cols, ab, ca) in enumerate(((.00, 12, .175, .068, CLARO, .85, .40), (.16, 13, .185, .070, OSCURO, .85, .42), (.33, 13, .182, .068, CLARO, .85, .42), (.50, 13, .180, .066, OSCURO, .85, .44), (.67, 13, .170, .064, CLARO, .85, .46), (.84, 13, .172, .062, PASO, .95, .60), (.99, 12, .140, .058, OSCURO, .62, .28))):
        if not desnudo and t > .8: continue                                                                             # la rodillera, a la vista
        q = 1 if desnudo or t < .3 else .80 if t < .6 else .62; anillo(m, fm, d, t, n, (lambda g, k=k, q=q: L(k)(g)*(1 if atras(g) > .55 else q)), w, cols, az, ab, ca if desnudo else ca*.7, giro_=.5*(j % 2), sin=ing if t < .3 else None, g=.031, tinte=(lambda u, j=j: ((F3, F0), (F4, F1), (F3, F1)) if atras(u) > .62 and j % 2 == 0 else ((F4, F2), (P3, F2)) if atras(u) > .62 else None))
    if not desnudo: return
    fc = alrededor(R, K, V(0, .1, 1), lambda g, t: RC(max(-.05, t))*.94); m.en('Canilla' + l); at = lambda g: max(0.0, -math.cos(math.radians(g)))
    for j, (t, n, L_, w, cols) in enumerate(((-.10, 12, .165, .060, OSCURO), (.02, 12, .150, .058, CLARO), (.14, 12, .148, .057, OSCURO), (.26, 12, .142, .056, PASO), (.39, 11, .138, .055, FU1), (.52, 11, .134, .055, FU2), (.65, 11, .130, .054, FU1), (.78, 11, .124, .053, FU2), (.90, 11, .112, .052, FU1))): anillo(m, fc, e, t, n, lambda g, L_=L_: L_ + .055*at(g)**2, w, cols, az, .70, .30, giro_=.5*(j % 2), g=.026)

def caderas(m):
    """Siguen las vueltas del lomo y calzan con las de los muslos. Por delante son cortas, para que sentado o tendido no cuelgue nada."""
    az = random.Random(71); m.en('Cadera'); m.piezas['Cadera']['caras'] = []; anillos(CADERA_L, m, lambda u, k, c, n: P4, n=22, jit=.04)
    for j, (y0, n, L, cols) in enumerate(((.862, 16, .175, OSCURO), (.808, 16, .178, CLARO), (.752, 15, .170, OSCURO), (.700, 13, .135, CLARO))):
        for i in range(n):
            g = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-3, 3); a = frente(g); de = min(1.0, max(0.0, (54 - a)/22)); p, nn = en_cad(g, y0); c0, c1 = (P6, P5) if a > 170 else (mz(P3, F3, .6), F1) if a < 24 and j < 1 else cols[(i*2 + j) % len(cols)]
            guedeja(m, p - nn*(.024 - .012*de), uni(-Y*(.55 + .15*de) + nn*(.78 - .20*de)), uni(-Y + nn*(.30 - .20*de)), nn, L*(1 - .30*de)*az.uniform(.92, 1.10), .072, .031 - .006*de, c0, c1, ese=.18*(1 - .5*de), jit_p=.05)

def pata_pelo(m, sg, x):
    """Patas de nieve: anchas, con pelo entre los dedos, flecos en el talón y el espolón por dentro, que los mastines del Tíbet tienen de verdad."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(85 + sg); m.en('Pie' + l); PAD2 = mz(U1, U0, .85)
    for j, z in enumerate((-.098, -.030, .038, .104)):                                                                   # el empeine
        for i in range(7): t = math.radians((i - 3)*30 + (9 if j % 2 else 0)); d = V(math.sin(t), math.cos(t), 0); m.mechon(V(x, .092, z) + V(d[0]*.134, d[1]*.082, 0), uni(d*.42 + Z - Y*.06), .142 - .022*(j == 3), .050, .026, F3 if (i + j) % 2 else F2, F0 if (i + j) % 3 else F1, arriba=d, dobla=-d*.34, quilla=.45, perfil=MECHA)
    for i in range(10): t = math.radians(95 + 170*(i + .5)/10); d = V(math.sin(t), 0, math.cos(t)); guedeja(m, V(x, .185, -.030) + d*.100, uni(d*.75 - Y*.55), uni(d*.35 - Y), d, .165*az.uniform(.9, 1.1), .048, .026, (F4, F3)[i % 2], (F1, F0, F2)[i % 3], ese=.2, jit_p=.05)
    for a, L in ((-.076, .100), (0, .112), (.076, .100)): m.mechon(V(PLANTA[0]*sg + a, .076, .172), uni(V(a*1.2, .30, 1)), L, .026, .016, F2, F0, arriba=Y, dobla=-Y*.35, quilla=.6)      # el pelo entre los dedos
    bola(m, V(x + sg*.003, .018, .060), (.090, .018, .066), PAD2, 'Piel', n=11, jit=.04); [bola(m, V(x + sg*.003 + a, .021, .016), (.042, .015, .038), PAD2, 'Piel', n=9, jit=.04) for a in (-.056, .056)]; bola(m, V(x + sg*.002, .017, -.092), (.066, .017, .050), PAD2, 'Piel', n=10, jit=.04)
    c = V(x - sg*.112, .150, .012); d = uni(V(-sg*.55, -.55, .62)); m.loft([ovalo(c + d*t, uni(np.cross(Y, d)), uni(np.cross(d, np.cross(Y, d))), r, r, n=8, fase=.5) for t, r in ((-.030, .018), (.004, .029), (.036, .027), (.054, .017))], F1, jit=.04); m.mechon(c + d*.048, uni(d - Y*.35), .050, .013, .016, U1, U0, arriba=Y, dobla=-Y*.35, quilla=1.0, mat='Piel', perfil=((0, .85), (.25, 1), (.65, .66), (1, 0)), jit_p=.02)      # el espolón


# ------------------------------------------------------------------------------ cabeza: donde iría el casco
def jopo(m):
    """La melena se parte al medio: los mechones nacen en la raya, suben apenas y se peinan hacia los lados y hacia atrás, enmarcándole la cara. Adelante, un remolino que
    nunca se deja peinar."""
    m.pieza('Copete', h_(0, .260, .060), 'Cabeza'); az = random.Random(8); alto_ = lambda z: float(np.interp(z, (-.32, -.20, -.07, .055, .15, .215), (.150, .262, .296, .294, .268, .226))); sk = superficie(lambda x, z: h_(x, .026 + alto_(z)*max(.05, 1 - (abs(x)/.41)**2.3)**(1/2.3), z), lambda x, z: h_(0, -.1, 0)); T = ((P4, P0), (P6, P3), (P5, P0), (P5, P1), (P6, P2))
    for j, (z, L, w, at) in enumerate(((.176, .330, .046, .22), (.128, .400, .056, .36), (.068, .430, .064, .54), (.006, .450, .070, .72), (-.056, .450, .074, .90), (-.118, .450, .076, 1.12), (-.180, .440, .076, 1.4), (-.240, .420, .074, 1.8))):
        for sg in (1, -1):
            for i, x0 in enumerate((.020, .100, .185)):
                if j == 0 and i: continue                                                                               # la primera fila es un solo mechón largo por lado, como una cortina
                x = sg*(x0 + .034*(j % 2)*(i > 0)) + az.uniform(-.005, .005); p, nn = sk(x, z - .014*i); a, b = T[(i*2 + j + (sg < 0)*2) % 5]
                if sg > 0 and i == 1 and j in (1, 2, 3): a, b = BLANCO[j % 3]                                            # aquí nace el mechón blanco
                guedeja(m, p - nn*(.012 + .012*i), uni(nn*(.60 - .10*i) + V(sg*.80, 0, -.20*at)), uni(V(sg*(1.0 - .26*i), -.62 - .30*i, -.62*at)), uni(nn + Y*.3), L*(1 - .15*i)*az.uniform(.93, 1.09), w, w*.42, a, b, perfil=RAIZ, ese=.22, jit_p=.05)
    for k, (x, L, dx, dz) in enumerate(((-.030, .165, -.55, .20), (.012, .205, .35, .35), (.040, .150, .85, .10), (-.006, .150, -.10, .60))): p, nn = sk(x, .186); guedeja(m, p - nn*.016, uni(V(dx*.3, 1, .10)), uni(V(dx, .45, dz)), Z + Y*.2, L, .036, .022, P5 if k % 2 else P4, P1 if k % 2 else P0, ese=.45, jit_p=.05)
