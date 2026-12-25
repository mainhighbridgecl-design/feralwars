"""El Maine Coon sin nada puesto: solo él, con su pelo.

Es la base de todo jugador. Aquí no va ningún objeto (Rober, 24-dic-2026: «la versión sin nada puesto, incluso sin la corona, porque los personajes se van a ir
actualizando sus ítems, depende de lo que tengan equipado»): capa, brazales, cinto, bolsa, ovillo, aros y cuentas vienen con la pieza que corresponde y se
reparten en maine_coon_vivo.armar(). Así que quién es lo tiene que decir el pelo: melena de león que le cae por el lomo, un corazón dibujado en el pecho, tres
garras viejas al lado, espinazo y rayas de atigrado, anillos en brazos y piernas como los de la cola, guantes y calcetines blancos.

Cada parte va en la ranura de la pieza que la tapa («sin_armadura», «sin_pantalones», «sin_zapatos», «sin_casco»). El largo, el color y hacia dónde cae el pelo
salen de un dibujo, nunca al azar: al azar parecía camuflaje.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maine_coon import *

frente = lambda g: abs(((g + 180) % 360) - 180)                # 0 adelante, 180 en el espinazo
lado_ = lambda g: 1.0 if ((g + 180) % 360) - 180 >= 0 else -1.0  # +1 hacia su izquierda
#           y      z     lado  adelante atrás: hombros y pecho de león, cintura angosta. Siempre más chico que la armadura: así las animaciones y los ajustes de la espada sirven igual
TRONCO_L = [(.900, -.005, .224, .190, .188), (.965, .000, .236, .202, .194), (1.040, .008, .270, .230, .210), (1.130, .014, .324, .264, .234), (1.220, .014, .360, .286, .250), (1.300, .012, .360, .268, .252), (1.370, .006, .320, .218, .226), (1.430, .008, .225, .165, .178), (1.480, .012, .150, .130, .142)]
CADERA_L = [(.680, -.010, .100, .110, .110), (.720, -.010, .205, .178, .180), (.790, -.010, .266, .214, .218), (.850, -.008, .258, .206, .206), (.890, -.006, .222, .184, .184), (.930, -.005, .170, .140, .140)]
P_TL, P_CL = tabla(TRONCO_L), tabla(CADERA_L)
en_torso = superficie(lambda g, y: P_TL(g, y), lambda g, y: P_TL.eje(y)); en_cad = superficie(lambda g, y: P_CL(g, y), lambda g, y: P_CL.eje(y))
def ancho(y): return float(np.interp(y, (.70, .82, .92, 1.03, 1.14, 1.24, 1.34), (16, 22, 27, 34, 42, 46, 48)))               # medio ancho de la pechera clara, en grados
BASE_P, RAYA_P = (O3, O2), (O5, O4)


TRENZA_G = -33.0
def bajo_trenza(g, y): return max(0.0, 1 - abs(((g - TRENZA_G + 180) % 360) - 180)/15.0) if 1.00 < y < 1.36 else 0.0     # 1 justo debajo de la trenza

def pelo(m, f, filas, N, L, w, col, az, pz=None, abre=.24, dobla=-.24, desv=.13, u0=0.0, u1=360.0, baja=-1, cae=None, g=.024, quilla=.45, hunde=.016, ladrillo=True):
    """Filas de mechones sobre la superficie f(u, v). col(u, v, fila, i) -> (raíz, punta) o None para no poner; L y w pueden ser funciones (u, v); cae(u, v): cuánto se van de lado."""
    va = lambda q, u, v: q(u, v) if callable(q) else q
    for j, v in enumerate(filas):
        n = N[j] if isinstance(N, (list, tuple)) else N
        for i in range(n):
            u = u0 + (u1 - u0)*(i + (.5 if j % 2 and ladrillo else 0))/n + az.uniform(-.10, .10)*(u1 - u0)/n; c = col(u, v, j, i)
            if c is None or va(L, u, v) < .03: continue
            p, nn = f(u, v); dn = uni(f(u, v + baja*.02)[0] - p); la = np.cross(nn, dn)
            if pz: m.en(pz(v))
            m.mechon(p - nn*hunde - dn*.03, uni(dn + nn*va(abre, u, v) + la*((cae(u, v) if cae else 0) + desv*az.uniform(-1, 1))), va(L, u, v)*az.uniform(.90, 1.10), va(w, u, v)*az.uniform(.92, 1.08), va(g, u, v), c[0], c[1], arriba=nn, dobla=nn*dobla, quilla=quilla, perfil=MECHA, jit_p=.05)

def anillo(m, f, d, t, n, L, w, cols, az, abre=.90, cae=.42, g=.024, giro_=0.0, sin=None):
    """Una vuelta de guedejas alrededor de una pierna o un brazo, como los anillos de la cola: salen hacia afuera y caen a lo largo del hueso d."""
    for i in range(n):
        u = 360*(i + giro_)/n + az.uniform(-.12, .12)*360/n
        if sin and sin(u): continue
        p, e = f(u, t); a, b = cols[(i*2 + int(t*10)) % len(cols)]; guedeja(m, p - e*.020, uni(d*.55 + e*abre), uni(d + e*cae - Y*.12), e, (L(u) if callable(L) else L)*az.uniform(.90, 1.10), w, g, a, b, ese=.18, jit_p=.05)
CLARO, OSCURO, CREMA = ((O2, O1), (O3, O1), (O2, O0)), ((O6, O5), (O6, O4)), ((C2, C0), (C1, C0))      # los mismos de la cola: con menos contraste, de espaldas y a la sombra era una sola mancha café

def raya(m, f, P, n, L, w, az, c=RAYA_P, fin=.40, alza=.012, pz=None, cuelga=.12):
    """Una raya del atigrado: mechones que corren uno detrás del otro por la línea P = [(u, v), ...] y se van afinando."""
    cl = [(i/(len(P) - 1), V(q[0], q[1], 0)) for i, q in enumerate(P)]
    for i in range(n):
        t = i/max(1, n - 1)*.93; a, b = curva(cl, t), curva(cl, min(1, t + .06)); (p, nn), q = f(a[0], a[1]), f(b[0], b[1])[0]; d = uni(q - p) if np.linalg.norm(q - p) > 1e-5 else uni(np.cross(nn, Y)); k = 1 - (1 - fin)*t
        if pz: m.en(pz(a[1]))
        m.mechon(p + nn*alza - d*L*.30, uni(d + nn*.18 - Y*cuelga + V(*(az.uniform(-.05, .05) for _ in 'xyz'))), L*(.75 + .25*k), w*k, .026*(.5 + .5*k), c[0], c[1], arriba=nn, dobla=-nn*.26, quilla=.4, perfil=((0, .55), (.26, 1), (.64, .80), (1, 0)), jit_p=.04)


# ------------------------------------------------------------------------------ pecho, hombros y brazos: ranura armadura
CORAZON = V(.006, 1.032, 0); K_C = 1/(math.radians(1)*.245)       # dónde va el corazón, y grados por metro a esa altura
def _corazon(k, n=28):
    """El borde del corazón, en metros desde su centro."""
    q = []
    for i in range(n): t = 2*math.pi*i/n; q.append((k*16*math.sin(t)**3/16.5, k*(13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t))/16.5 + k*.10))
    return q
def _junto(x, y, r=.030):
    """Si un punto (en metros desde el centro del corazón) está encima o muy cerca de él."""
    if _junto.g is None: from shapely.geometry import Polygon; _junto.g = Polygon(_corazon(.104*1.10)).buffer(r)
    from shapely.geometry import Point; return _junto.g.contains(Point(x, y))
_junto.g = None
TAJOS = [[(-63 + 3*k, 1.112 - .034*k), (-53 + 3*k, 1.086 - .034*k), (-43 + 3*k, 1.056 - .034*k), (-34 + 3*k, 1.020 - .034*k)] for k in range(3)]      # tres garras viejas, a la derecha del corazón
_TJ = [np.array([(a*.0046, b) for a, b in linea(T, n=5)[:, :2]]) for T in TAJOS]
def _tajo(g, y): x = (((g + 180) % 360) - 180)*.0046; return min(float(np.hypot(q[:, 0] - x, q[:, 1] - y).min()) for q in _TJ)
def _cerca_tajo(g, y, r=.018): return _tajo(g, y) < r
def _hasta_tajo(g, y, L):
    """Hasta dónde puede llegar un mechón que nace en (g, y) sin taparle la cicatriz."""
    k = 0.0
    while k < L*.92:
        if _tajo(g, y - k) < .019: return max(0.0, k - .010)
        k += .012
    return L

def torso(m):
    az = random.Random(52); pz = lambda y: 'Pecho' if y > 1.17 else 'Torso'; skin = lambda u, k, c, n: C1 if frente(math.degrees(math.atan2(c[0], c[2] - .010))) < ancho(c[1]) - 3 else O3
    m.en('Torso'); anillos([q for q in TRONCO_L if q[0] < 1.20], m, skin, jit=.04); m.en('Pecho'); anillos([q for q in TRONCO_L if q[0] > 1.12], m, skin, jit=.04)
    # el lomo y los costados: vueltas de guedejas, clara y oscura, como las de la cola; más altas en el espinazo, así de espaldas se leen como rayas en punta
    for j, (y0, n, L, w, cols) in enumerate(((1.290, 13, .190, .064, CLARO), (1.215, 13, .190, .064, OSCURO), (1.140, 13, .185, .064, CLARO), (1.065, 12, .180, .063, OSCURO), (.995, 12, .175, .062, CLARO), (.930, 12, .165, .060, OSCURO), (.872, 12, .140, .058, CLARO))):
        for i in range(n):
            u = -1 + 2*(i + (.5 if j % 2 else 0))/(n - .5); y = y0 + .050*math.cos(math.radians(u*150)) - .030; g = 180 + u*(180 - ancho(y) + 4) + az.uniform(-2, 2); L_ = _hasta_tajo(g, y, L*az.uniform(.92, 1.10))
            if _cerca_tajo(g, y) or L_ < .04 or (y0 < .94 and abs(u) > .80): continue                                  # abajo, por delante, nada que cuelgue entre las piernas
            p, nn = en_torso(g, y); a, b = cols[(i*2 + j) % len(cols)]; borde = abs(u) > .90; m.en(pz(y)); guedeja(m, p - nn*.022, uni(-Y*.55 + nn*.78), uni(-Y + nn*.30), nn, L_, w, .028, mz(O1, C2, .35) if borde else a, C1 if borde else b, ese=.18, jit_p=.05)
    for j, y in enumerate((1.250, 1.170, 1.095, 1.020, .950, .885)): m.en(pz(y)); p, nn = en_torso(180 + (3 if j % 2 else -3), y); guedeja(m, p + nn*.004, uni(-Y*.55 + nn*.80), uni(-Y + nn*.34 + X*(.10 if j % 2 else -.10)), nn, .180, .050, .032, O6, O5, ese=.2, jit_p=.04)      # el espinazo
    melena_lomo(m); pechera(m, az, pz)
    # tres garras viejas: ahí el pelo no volvió a crecer
    pf = lambda u: math.sin(math.pi*min(1, .10 + .84*u))**.7
    for T in TAJOS:
        P = [(g, y) for g, y in linea(T, n=5)[:, :2]]; m.en('Torso'); m.trazo([(p + n*.010, n) for p, n in (en_torso(g, y) for g, y in P)], .0115, .013, mz(K2, O5, .30), 'Piel', pf); m.trazo([(p + n*.018, n) for p, n in (en_torso(g, y) for g, y in P)], .0056, .007, mz(K1, R0, .40), 'Piel', pf)

def melena_lomo(m):
    """La melena sigue por la espalda, como la de un león viejo. Con armadura no se ve: ahí va la mantita. Cuelga de los gajos de la gola, así se mece y se eriza con ella."""
    az = random.Random(77); tin = ((O4, O1), (O3, O0), (O5, O2), (O3, O1), (O5, O3))
    for j, (y, g0, n, L, w, k0, k1) in enumerate(((1.250, 34, 5, .250, .060, .55, .16), (1.335, 56, 8, .310, .064, .75, .24), (1.405, 76, 11, .330, .064, .90, .32))):
        for i in range(n):
            g = 180 + g0*(2*(i + .5)/n - 1) + az.uniform(-3, 3); p, nn = en_torso(g, y); d = polar(g); a, b = tin[(i*2 + j*3) % 5]; m.en('Gola%d' % (int(round(g/45)) % 8))
            guedeja(m, p - nn*.030, uni(d*k0 + Y*.12), uni(-Y + d*k1 + X*az.uniform(-.10, .10)), uni(d + Y*.35), L*az.uniform(.90, 1.12)*(1 - .18*abs(g - 180)/90), w, .032, a, b, ese=.24, jit_p=.05)

def pechera(m, az, pz):
    """La pechera crema: guedejas largas que se abren del medio hacia los lados. En el centro dejan un claro, y ahí está el corazón."""
    for j, y in enumerate((1.250, 1.190, 1.125, 1.060, 1.000, .955, .918, .895)):
        w = ancho(y); n = max(4, int(round(w*2/11.5))); m.en(pz(y))
        for i in range(n):
            u = (i + .5)/n*2 - 1; g = u*w*.98 + az.uniform(-1.2, 1.2); x = g/K_C - CORAZON[0]; L = _hasta_tajo(g, y, min(.190, y - .806 + .026*(1 - abs(u)))*az.uniform(.90, 1.10))
            if _junto(x, y - CORAZON[1]): continue
            if abs(x) < .110 and y > CORAZON[1]: k = 0.0
            while abs(x) < .110 and y > CORAZON[1] and k < L and not _junto(x, y - k - CORAZON[1]): k += .008
            if abs(x) < .110 and y > CORAZON[1]: L = min(L, k + .012)
            if L < .03: continue
            p, nn = en_torso(g, y); la = uni(np.cross(Y, nn)); b = abs(u) > .80
            tr = bajo_trenza(g, y); guedeja(m, p - nn*.020, -Y*(.55 + .5*tr) + nn*(.80 - .62*tr) + la*u*.40, -Y + nn*(.04 - .06*tr) + la*u*.34, nn, L, .050, .027 - .010*tr, mz(O1, C2, .45) if b else mz(C2, C1, .5*(i % 2)), C1 if b else C0, ese=.22, jit_p=.04)
    corazon(m, az)

def corazon(m, az, k=.104):
    """El corazón de león: una mancha de pelo con forma de corazón. Una almohadilla de borde nítido y, encima, mechones que bajan de los dos lóbulos a la punta."""
    alza = .040; f = superficie(lambda x, y: P_TL((x + CORAZON[0])*K_C, y + CORAZON[1], alza + .010*math.cos(min(1.5, abs(x)/k*1.1))), lambda x, y: P_TL.eje(y + CORAZON[1])); m.en('Torso'); B = _corazon(k)
    bisel(m, f, _corazon(k*1.10), [(0, -.034), (.010, .004), (.020, .008)], .030, .030, lambda u, v, p, n, d: mz(O6, O5, .55), 'Pelo', (1, 1), jit=.03)
    bisel(m, f, B, [(0, .004), (.012, .020), (.030, .026)], .028, .028, lambda u, v, p, n, d: mz(R2, O3, .60), 'Pelo', (1, 1), jit=.03)
    q = _adentro(B)
    for j, (y, xs, L, w) in enumerate(((.050, (-.066, -.034, .034, .066), .088, .026), (.018, (-.062, -.030, 0, .030, .062), .088, .027), (-.020, (-.038, 0, .038), .080, .026), (-.052, (-.012, .012), .056, .020))):
        for i, x in enumerate(xs):
            x, y_ = x*k/.096, y*k/.096
            if not q(x, y_): continue
            p, n = f(x, y_); me = uni(f(x*.12, -k*1.02)[0] - p); s = np.cross(n, me); c0, c1 = ((mz(R1, O3, .55), mz(R1, O1, .62)) if (i + j) % 2 else (mz(R2, O3, .45), mz(R1, O2, .55))); m.mechon(p + n*(.022 + .003*j), uni(me + n*.20 + s*az.uniform(-.06, .06)), L*az.uniform(.94, 1.06), w, .016, c0, c1, arriba=n, dobla=-n*.18, quilla=.5, perfil=((0, .62), (.30, 1), (.66, .74), (1, 0)), jit_p=.03)
def _adentro(B):
    from shapely.geometry import Point, Polygon
    g = Polygon(B).buffer(.004); return lambda x, y: g.contains(Point(x, y))

def hombro_peludo(m, sg):
    """Donde la armadura pone la hombrera, él tiene melena: un mechón grande que le ensancha los hombros. El mandoble descansa ahí."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(90 + sg); H = HOMBRO*V(sg, 1, 1); ex = uni(V(sg, .22, 0)); ey = uni(np.cross(Z, ex)*sg); c = H + V(sg*.012, .000, 0); perf = [(-.135, .118), (-.080, .144), (-.020, .156), (.040, .148), (.090, .118), (.122, .076), (.138, .024)]
    R = lambda h: float(np.interp(h, [a for a, _ in perf], [b for _, b in perf])); aro_ = lambda t, h, r: c + (ex*math.cos(math.radians(t)) + Z*math.sin(math.radians(t))*1.06)*r + ey*h; f = superficie(lambda t, h: aro_(t, h, R(h)), lambda t, h: c + ey*h); m.en('Hombrera' + l)
    m.loft([np.array([aro_(360*(i + .5)/12, h, r) for i in range(12)]) for h, r in perf], lambda u, k, cc, n: O4 if u < .45 else O3, jit=.05)
    tin = (((O3, O1), (O2, O0), (O4, O2)), ((O4, O2), (O3, O1), (O4, O1)), ((O5, O2), (O4, O2), (O4, O1)), ((O5, O3), (O4, O2), (O5, O2)))
    for j, (h, n, L, w) in enumerate(((.104, 7, .150, .050), (.052, 10, .190, .054), (-.012, 12, .210, .056), (-.078, 12, .215, .054))):
        for i in range(n):
            t = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-6, 6); ct = math.cos(math.radians(t))
            if ct < (-.62 if j < 2 else -.30): continue                                                                # del lado del cuello ya está la gola
            p, nn = f(t, h); dn = uni(f(t, h - .02)[0] - p); a, b = tin[j][(i*2 + j) % 3]; guedeja(m, p - nn*.022, nn*.80 + dn*.55 + Y*.10, -Y*1.0 + nn*(.34 - .04*j) + dn*.25, nn, L*az.uniform(.88, 1.12)*(.86 + .14*max(0, ct)), w, .028, a, b, ese=.24, jit_p=.05)

def brazos(m):
    """Anillos como los de la cola hasta la muñeca, y ahí empiezan los guantes blancos."""
    for sg, l in ((1, 'D'), (-1, 'I')):
        az = random.Random(60 + sg); H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); hombro_peludo(m, sg); m.en('Brazo' + l); fb = alrededor(H, C, V(sg, .4, 0), lambda g, t: float(np.interp(t, (-.30, -.10, .12, .40, .70, .92, 1.05), (.075, .108, .122, .114, .096, .086, .082))))
        d = uni(C - H)
        for t, n, L, cols in ((.10, 9, .130, CLARO), (.30, 10, .130, CLARO), (.48, 10, .125, OSCURO), (.66, 10, .120, CLARO), (.82, 9, .110, OSCURO)): anillo(m, fb, d, t, n, L, .050, cols, az, .72, .32, giro_=.5*(int(t*6) % 2), g=.022)
        e = uni(W - C); m.en('Antebrazo' + l); ra = lambda t: float(np.interp(t, (.10, .34, .66, .90, 1.02), (.096, .104, .090, .076, .070))); fa = alrededor(C, W, V(sg, .35, -.35), lambda g, t: ra(t))
        for t, n, L, cols in ((.27, 9, .120, CLARO), (.41, 9, .118, OSCURO), (.55, 9, .112, CLARO), (.68, 9, .105, OSCURO), (.80, 9, .098, CLARO), (.90, 9, .085, ((O1, C0), (C2, C0)))): anillo(m, fa, e, t, n, L, .046, cols, az, .72, .30, giro_=.5*(int(t*8) % 2), g=.021)


# ------------------------------------------------------------------------------ caderas y piernas: ranura pantalones
def caderas(m):
    """Siguen las vueltas del lomo y calzan con las de los muslos. Por delante son cortas, para que sentado o tendido no cuelgue nada."""
    az = random.Random(71); m.en('Cadera'); anillos(CADERA_L, m, lambda u, k, c, n: O3, jit=.04)
    for j, (y0, n, L, cols) in enumerate(((.858, 14, .150, OSCURO), (.808, 14, .155, CLARO), (.756, 13, .150, OSCURO))):
        for i in range(n):
            g = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-3, 3); a = frente(g); de = min(1.0, max(0.0, (52 - a)/22)); p, nn = en_cad(g, y0); c0, c1 = (O6, O5) if a > 170 else cols[(i*2 + j) % len(cols)]
            guedeja(m, p - nn*.022, uni(-Y*(.55 + .35*de) + nn*(.78 - .42*de)), uni(-Y + nn*(.30 - .24*de)), nn, L*(1 - .42*de)*az.uniform(.92, 1.10), .062, .027 - .007*de, c0, c1, ese=.18*(1 - .5*de), jit_p=.05)

def piernas(m):
    """Los «pantalones» del Maine Coon son de pelo: largos por atrás, con anillos como los de la cola, y se le abren sobre la rodilla. Abajo, calcetín blanco."""
    for sg, l in ((1, 'D'), (-1, 'I')):
        az = random.Random(75 + sg); H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R); atras = lambda g: max(0.0, -math.sin(math.radians(g*sg))); fuera = lambda g: max(0.0, math.cos(math.radians(g)))
        rm = lambda t: float(np.interp(t, (-.08, .10, .40, .72, .92, 1.05), (.122, .150, .148, .128, .108, .098))); fm = alrededor(H, R, V(sg, 0, 0), lambda g, t: rm(t)); m.en('Muslo' + l); L = lambda k: (lambda g: k + .070*atras(g) + .030*fuera(g)); ing = lambda g: math.cos(math.radians(g)) < -.80
        for t, n, k, w, cols, ab, ca in ((.00, 10, .150, .058, CLARO, .85, .40), (.17, 11, .160, .060, CLARO, .85, .42), (.35, 11, .155, .058, OSCURO, .85, .42), (.52, 11, .155, .056, CLARO, .85, .44), (.69, 11, .145, .054, OSCURO, .85, .46), (.85, 12, .150, .052, ((O3, O0), (O2, O0), (O2, C1)), .95, .62)): anillo(m, fm, d, t, n, L(k), w, cols, az, ab, ca, giro_=.5*(int(t*6) % 2), sin=ing if t < .3 else None)
        rc = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .92, 1.04), (.092, .104, .102, .088, .082, .084))); m.en('Canilla' + l); m.hueso(R - e*.03, K + e*.01, [(t, rc(t)*.94, rc(t), rc(t)*1.08) for t in (0, .10, .34, .66, .92, 1)], lambda u, k, c, n: C1 if u > .52 else O3, n=11, jit=.04)
        fc = alrededor(R, K, V(0, .1, 1), lambda g, t: rc(t))
        for t, n, L_, w, cols in ((.00, 10, .125, .048, CLARO), (.15, 10, .120, .047, OSCURO), (.29, 10, .115, .046, CLARO), (.42, 10, .120, .046, ((O2, C0), (O1, C0), (C2, C0))), (.58, 10, .115, .046, CREMA), (.74, 10, .110, .045, CREMA), (.89, 10, .105, .044, CREMA)): anillo(m, fc, e, t, n, L_, w, cols, az, .70, .30, giro_=.5*(int(t*7) % 2), g=.021)


# ------------------------------------------------------------------------------ patas: ranura zapatos
def patas(m):
    """Patas de nieve: anchas, con pelo entre los dedos (los Maine Coon las tienen así) y las almohadillas rosadas, que se le ven a cada paso."""
    for sg, l in ((1, 'D'), (-1, 'I')):
        az = random.Random(85 + sg); K = TOBILLO*V(sg, 1, 1); x = K[0]; m.en('Pie' + l); bo = lambda z, y, a, b, q_: ovalo(V(x + sg*.004, y, z), X, Y, a, b, q_, n=12, p=2.5, fase=.5)
        m.loft([ovalo(V(x, y, z), X, Z, a, b, n=11, p=2.2, fase=.5) for y, z, a, b in ((.215, -.030, .086, .094), (.160, -.025, .092, .104), (.105, -.010, .098, .116))], C1, jit=.04)
        m.loft([bo(-.148, .072, .058, .044, .056), bo(-.116, .080, .092, .066, .066), bo(-.030, .090, .110, .082, .078), bo(.060, .084, .122, .072, .072), bo(.130, .072, .126, .056, .060)], lambda u, k, c, n: mz(C2, C1, .5) if n[1] < -.6 else mz(C1, C0, .5), jit=.04)
        for j, z in enumerate((-.080, -.022, .036, .094)):                                                             # el pelo del empeine, que le tapa el nacimiento de los dedos
            for i in range(6): t = math.radians((i - 2.5)*33 + (10 if j % 2 else 0)); d = V(math.sin(t), math.cos(t), 0); m.mechon(V(x, .086, z) + V(d[0]*.108, d[1]*.070, 0), uni(d*.42 + Z*1.0 - Y*.06), .118, .040, .022, mz(C2, C0, .5*(i % 2)), C0, arriba=d, dobla=-d*.34, quilla=.45, perfil=MECHA)
        for i in range(8): t = math.radians(100 + 160*(i + .5)/8); d = V(math.sin(t), 0, math.cos(t)); m.mechon(V(x, .165, -.028) + d*.088, uni(d*.62 - Y*.80), .125, .040, .022, mz(C2, C1, .5), C0, arriba=d, dobla=d*.20 - Y*.05, quilla=.45, perfil=MECHA)      # los flecos del talón
        for a, L in ((-.066, .080), (0, .088), (.066, .080)): m.mechon(V(PLANTA[0]*sg + a, .060, .150), uni(V(a*1.2, .30, 1)), L, .022, .014, C1, C0, arriba=Y, dobla=-Y*.35, quilla=.6)                                        # y los de entre los dedos
        bola(m, V(x + sg*.003, .017, .058), (.078, .016, .056), K1, 'Piel', n=10, jit=.04); [bola(m, V(x + sg*.003 + a, .019, .022), (.036, .013, .032), mz(K1, K0, .35), 'Piel', n=8, jit=.04) for a in (-.048, .048)]; bola(m, V(x + sg*.002, .025, -.086), (.046, .014, .040), mz(K1, K2, .25), 'Piel', n=8, jit=.04)


# ------------------------------------------------------------------------------ cabeza: ranura casco
def jopo(m):
    """El jopo: nace en la frente, se levanta y se va para atrás y hacia su izquierda, peinado a lo león."""
    m.pieza('Copete', h_(0, .240, .060), 'Cabeza'); az = random.Random(8)
    #                       z     n   dx    L     w     arranca hacia         termina hacia
    for j, (z, n, dx, L, w, d0, d1) in enumerate(((.168, 3, .046, .150, .032, (.16, .80, .55), (.55, .10, .60)), (.115, 4, .050, .225, .040, (.10, 1.0, .34), (.42, .52, -.70)), (.055, 5, .050, .275, .045, (.08, 1.0, .10), (.34, .42, -1)), (-.010, 5, .054, .310, .050, (.06, 1.0, -.10), (.24, .22, -1)),
                                                  (-.080, 5, .058, .330, .053, (.04, .85, -.40), (.14, .02, -1)), (-.150, 5, .062, .330, .055, (0, .60, -.80), (.06, -.20, -1)), (-.215, 5, .068, .320, .056, (0, .35, -.95), (0, -.40, -1)), (-.262, 4, .078, .290, .056, (0, .10, -1), (0, -.60, -1)))):
        for i in range(n):
            x = (i - (n - 1)/2)*dx + az.uniform(-.006, .006); osc = (i + j) % 3 == 0; k = x/.13; y = .262 - 1.05*x*x - (.45*max(0, abs(z) - .06) if z > -.15 else .040 + 1.0*(-.15 - z))
            guedeja(m, h_(x, y - .014, z), (k*.45 + d0[0], d0[1], d0[2]), (k*.50 + d1[0], d1[1], d1[2]), uni(V(x*2.0, 1, .15)), L*az.uniform(.90, 1.12)*(1 - .16*abs(k)), w, w*.60, O4 if osc else O3 if j < 4 else O2, O2 if osc else O0 if (i + j) % 2 else O1, ese=.30, jit_p=.05)


def sin_armadura(m, viste):
    """Todo lo de este archivo, cada cosa en su ranura. viste(m, ranura, función, ...) es el de maine_coon_vivo.py."""
    viste(m, 'sin_casco', jopo, m); viste(m, 'sin_armadura', torso, m); viste(m, 'sin_armadura', brazos, m); viste(m, 'sin_pantalones', caderas, m); viste(m, 'sin_pantalones', piernas, m); viste(m, 'sin_zapatos', patas, m)
