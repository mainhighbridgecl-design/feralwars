"""El Maine Coon sin armadura: lo que hay debajo del rey.

Le dicen corazón de león, y es verdad: lo tiene dibujado en el pecho, en el pelo, justo donde la coraza lleva la pata de oro. Solo se le ve cuando se la saca.
Sin armadura se nota que todo lo de rey se lo inventó él, y que igual le queda: la corona es de papel y la pintó con crayones, el taparrabo es un retazo de su
mantita, y en la muñeca izquierda lleva de pulsera el primer collar que tuvo (el cascabel de ese collar es el que cuelga del mandoble).

Cada parte va en su ranura («sin_armadura», «sin_pantalones», «sin_zapatos», «sin_casco») y se cambia sola por la pieza de verdad cuando el jugador la consigue.
Lo que se ve siempre (cara, melena, manos, cola, mantita y lo que cuelga del cinto) sigue en maine_coon_vivo.py.

El pelo no va al azar: el largo, el color y hacia dónde cae salen de un dibujo (espinazo, rayas, anillos, pechera y calcetines), para que de lejos se lea limpio.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maine_coon import *

frente = lambda g: abs(((g + 180) % 360) - 180)                # 0 adelante, 180 en el espinazo
lado_ = lambda g: 1.0 if ((g + 180) % 360) - 180 >= 0 else -1.0  # +1 hacia su izquierda
#           y      z     lado  adelante atrás: hombros y pecho de león, cintura angosta
TRONCO_L = [(.900, -.005, .224, .190, .188), (.965, .000, .236, .202, .194), (1.040, .008, .270, .230, .210), (1.130, .014, .324, .264, .234), (1.220, .014, .360, .286, .250), (1.300, .012, .360, .268, .252), (1.370, .006, .320, .218, .226), (1.430, .008, .225, .165, .178), (1.480, .012, .150, .130, .142)]
CADERA_L = [(.680, -.010, .100, .110, .110), (.720, -.010, .205, .178, .180), (.790, -.010, .266, .214, .218), (.850, -.008, .258, .206, .206), (.890, -.006, .222, .184, .184), (.930, -.005, .170, .140, .140)]
P_TL, P_CL = tabla(TRONCO_L), tabla(CADERA_L)
en_torso = superficie(lambda g, y: P_TL(g, y), lambda g, y: P_TL.eje(y)); en_cad = superficie(lambda g, y: P_CL(g, y), lambda g, y: P_CL.eje(y))
def ancho(y): return float(np.interp(y, (.70, .82, .92, 1.03, 1.14, 1.24, 1.34), (16, 22, 27, 34, 42, 46, 48)))               # medio ancho de la pechera clara, en grados
BASE_P, RAYA_P = (O3, O2), (O5, O4)


TRENZA_G = -33.0
def bajo_trenza(g, y): return max(0.0, 1 - abs(((g - TRENZA_G + 180) % 360) - 180)/15.0) if 1.00 < y < 1.36 else 0.0     # 1 justo debajo de la trenza
espalda = lambda g, y=1.2: min(1.0, max(0.0, (frente(g) - 92)/26))*min(1.0, max(0.0, (y - .99)/.10))      # 1 donde se apoya la mantita: ahí el pelo va echado, o las puntas la cruzan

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
CLARO, OSCURO, CREMA = ((O3, O1), (O2, O1), (O3, O2)), ((O6, O4), (O5, O4)), ((C2, C0), (C1, C0))

def raya(m, f, P, n, L, w, az, c=RAYA_P, fin=.40, alza=.012, pz=None, cuelga=.12):
    """Una raya del atigrado: mechones que corren uno detrás del otro por la línea P = [(u, v), ...] y se van afinando."""
    cl = [(i/(len(P) - 1), V(q[0], q[1], 0)) for i, q in enumerate(P)]
    for i in range(n):
        t = i/max(1, n - 1)*.93; a, b = curva(cl, t), curva(cl, min(1, t + .06)); (p, nn), q = f(a[0], a[1]), f(b[0], b[1])[0]; d = uni(q - p) if np.linalg.norm(q - p) > 1e-5 else uni(np.cross(nn, Y)); k = 1 - (1 - fin)*t
        if pz: m.en(pz(a[1]))
        m.mechon(p + nn*alza*(1 - .9*espalda(a[0], a[1])) - d*L*.30, uni(d + nn*(.18 - .15*espalda(a[0], a[1])) - Y*cuelga + V(*(az.uniform(-.05, .05) for _ in 'xyz'))), L*(.75 + .25*k), w*k, .024*(.5 + .5*k)*(1 - .45*espalda(a[0], a[1])), c[0], c[1], arriba=nn, dobla=-nn*.26, quilla=.4, perfil=((0, .55), (.26, 1), (.64, .80), (1, 0)), jit_p=.04)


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
    def col(g, y, j, i):                                                                                               # el lomo y los costados: naranjo parejo, más claro cerca de la pechera
        a, w = frente(g), ancho(y)
        if a < w or _cerca_tajo(g, y): return None
        k = min(1, (a - w)/34); return mz(O2, O3, k), mz(O1, O2, k)
    pelo(m, en_torso, (1.340, 1.265, 1.190, 1.115, 1.040, .980, .935, .905), 15, lambda g, y: _hasta_tajo(g, y, min(.200 - .035*espalda(g, y), y - .832)), .070, col, az, pz=pz, abre=lambda g, y: .25 - .21*espalda(g, y) - .16*bajo_trenza(g, y), desv=.10, g=lambda g, y: .028 - .012*espalda(g, y))
    for sg in (1, -1):                                                                                                 # cuatro rayas por lado, del espinazo hacia adelante
        for y0, g1, L in ((1.300, 74, .185), (1.205, 66, .185), (1.110, 60, .170), (1.015, 56, .150)):
            if sg < 0 and .98 < y0 < 1.25: g1 = 84                                                                    # las del costado de los tajos quedan cortadas por ahí
            raya(m, en_torso, [(sg*170, y0 + .030), (sg*140, y0 + .012), (sg*108, y0 - .016), (sg*g1, y0 - .030)], 6 if g1 < 80 else 5, L, .050, az, pz=pz)
    for j, y in enumerate((1.385, 1.330, 1.270, 1.210, 1.150, 1.090, 1.030, .970, .915)): m.en(pz(y)); p, nn = en_torso(180 + (4 if j % 2 else -4), y); m.mechon(p + nn*.004, uni(-Y + nn*.03 + X*(.10 if j % 2 else -.10)), .125, .058, .015, O6, O5, arriba=nn, dobla=-nn*.16, quilla=.5, perfil=MECHA, jit_p=.03)
    pechera(m, az, pz)
    # tres garras viejas: ahí el pelo no volvió a crecer
    pf = lambda u: math.sin(math.pi*min(1, .10 + .84*u))**.7
    for T in TAJOS:
        P = [(g, y) for g, y in linea(T, n=5)[:, :2]]; m.en('Torso'); m.trazo([(p + n*.010, n) for p, n in (en_torso(g, y) for g, y in P)], .0115, .013, mz(K2, O5, .30), 'Piel', pf); m.trazo([(p + n*.018, n) for p, n in (en_torso(g, y) for g, y in P)], .0056, .007, mz(K1, R0, .40), 'Piel', pf)

def pechera(m, az, pz):
    """La pechera crema: guedejas largas que se abren del medio hacia los lados. En el centro dejan un claro, y ahí está el corazón."""
    for j, y in enumerate((1.250, 1.190, 1.125, 1.060, 1.000, .955, .918, .895)):
        w = ancho(y); n = max(4, int(round(w*2/11.5))); m.en(pz(y))
        for i in range(n):
            u = (i + .5)/n*2 - 1; g = u*w*.98 + az.uniform(-1.2, 1.2); x = g/K_C - CORAZON[0]; L = _hasta_tajo(g, y, min(.190, y - .834)*az.uniform(.90, 1.10))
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
    R = lambda h: float(np.interp(h, [a for a, _ in perf], [b for _, b in perf])); at = lambda t: max(0.0, -math.sin(math.radians(t))); aro_ = lambda t, h, r: c + (ex*math.cos(math.radians(t)) + Z*math.sin(math.radians(t))*(1.06 - .30*at(t)))*r + ey*h; f = superficie(lambda t, h: aro_(t, h, R(h)), lambda t, h: c + ey*h); m.en('Hombrera' + l)
    m.loft([np.array([aro_(360*(i + .5)/12, h, r) for i in range(12)]) for h, r in perf], lambda u, k, cc, n: O4 if u < .45 else O3, jit=.05)
    tin = (((O3, O1), (O2, O0), (O4, O2)), ((O4, O2), (O3, O1), (O4, O1)), ((O5, O2), (O4, O2), (O4, O1)), ((O5, O3), (O4, O2), (O5, O2)))
    for j, (h, n, L, w) in enumerate(((.104, 7, .150, .050), (.052, 10, .190, .054), (-.012, 12, .210, .056), (-.078, 12, .215, .054))):
        for i in range(n):
            t = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-6, 6); ct = math.cos(math.radians(t))
            if ct < (-.62 if j < 2 else -.30): continue                                                                # del lado del cuello ya está la gola
            p, nn = f(t, h); dn = uni(f(t, h - .02)[0] - p); a, b = tin[j][(i*2 + j) % 3]; guedeja(m, p - nn*.022, nn*(.80 - .62*at(t)) + dn*(.55 + .4*at(t)) + Y*.10*(1 - at(t)), -Y*1.0 + nn*((.34 - .04*j) - .32*at(t)) + dn*.25, nn, L*az.uniform(.88, 1.12)*(.86 + .14*max(0, ct))*(1 - .30*at(t)), w, .028 - .012*at(t), a, b, ese=.24*(1 - .7*at(t)), jit_p=.05)

def brazos(m):
    for sg, l in ((1, 'D'), (-1, 'I')):
        az = random.Random(60 + sg); H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); hombro_peludo(m, sg); m.en('Brazo' + l); fb = alrededor(H, C, V(sg, .4, 0), lambda g, t: float(np.interp(t, (-.30, -.10, .12, .40, .70, .92, 1.05), (.075, .108, .122, .114, .096, .086, .082))))
        d = uni(C - H)
        for t, n, L, cols in ((.10, 9, .130, CLARO), (.30, 10, .130, CLARO), (.48, 10, .125, OSCURO), (.66, 10, .120, CLARO), (.82, 9, .110, OSCURO)): anillo(m, fb, d, t, n, L, .050, cols, az, .72, .32, giro_=.5*(int(t*6) % 2), g=.022)
    # el antebrazo izquierdo, con sus anillos, y el collar de cuando era gatito
    C, W = CODO, MUNECA; e = uni(W - C); az = random.Random(63); m.en('AntebrazoD'); ra = lambda t: float(np.interp(t, (.10, .34, .66, .90, 1.02), (.096, .104, .090, .076, .070))); fa = alrededor(C, W, V(1, .35, -.35), lambda g, t: ra(t))
    for t, n, L, cols in ((.27, 9, .120, CLARO), (.41, 9, .118, OSCURO), (.55, 9, .112, CLARO), (.66, 9, .095, OSCURO), (.74, 9, .060, ((O2, C0), (C2, C0)))): anillo(m, fa, e, t, n, L, .046, cols, az, .72, .30, giro_=.5*(int(t*8) % 2), g=.021)
    r = ra(.93) + .026; S, N = marco(e, V(1, .35, -.35)); q = lambda t, k: ovalo(mz(C, W, t), S, N, r + k, r + k, n=14, p=2.1, fase=.5); m.loft([q(.835, -.014), q(.848, .003), q(.978, .001), q(.988, -.016)], lambda u, k, c, n: R1 if k % 7 else R2, 'Pelo', jit=.04)
    for t in (.862, .964): m.tubo([mz(C, W, t) + (S*math.cos(a) + N*math.sin(a))*(r + .0035) for a in np.linspace(0, 2*math.pi, 21)], [.0042]*21, R3, 'Pelo', n=4, tapas=(False, False), jit=.02)
    o = uni(V(.45, .15, 1) - e*np.dot(V(.45, .15, 1), e)); p = mz(C, W, .913) + o*(r + .006); s = np.cross(o, e); P = [p + s*x + e*y for x, y in ((-.030, -.030), (.030, -.030), (.030, .030), (-.030, .030), (-.030, -.030))]; m.tubo(P, [.0068]*5, G1, 'Metal', n=5, tapas=(False, False), jit=.02); m.tubo([p - s*.030, p + s*.020], [.0045, .0040], G2, 'Metal', n=5)
    o2 = uni(o*.80 - s*.60); p2 = mz(C, W, .950) + o2*(r + .004); aro(m, p2 + o2*.010 - Y*.006, s*.3 + e*.6 + o2*.2, .013, .0036, G1, n=9, n2=4); d = uni(-Y + o2*.25); ce = p2 + o2*.020 + d*.054; disco(m, ce, o2, .040, .0070, G1, n=12, col_canto=G2); [bola(m, ce + o2*.0075 + (uni(np.cross(Y, o2))*x + d*y)*.040, (.0088*k, .0088*k, .0040), G3, 'Metal', n=6, eje=o2, jit=.02) for x, y, k in ((0, .26, 1.35), (-.46, -.16, .72), (0, -.40, .72), (.46, -.16, .72))]


# ------------------------------------------------------------------------------ caderas y piernas: ranura pantalones
def caderas(m):
    az = random.Random(71); m.en('Cadera'); anillos(CADERA_L, m, lambda u, k, c, n: C1 if c[1] > .845 and frente(math.degrees(math.atan2(c[0], c[2]))) < ancho(c[1]) - 2 else O3, jit=.04)
    def col(g, y, j, i):
        a, w = frente(g), ancho(y)
        if a < w + 16: return O3, O2
        return RAYA_P if j == 1 and a > 60 and i % 2 else (O3, O2) if a > 90 else (O3, O1)
    bajo = lambda g, y: frente(g) < ancho(y) + 16; pelo(m, en_cad, (.838, .790, .742), 15, lambda g, y: .055 if bajo(g, y) else .100 if 40 < frente(g) < 88 else .165, .062, col, az, abre=lambda g, y: .02 if bajo(g, y) else .30, desv=.10, g=.026); cuerda_cinto(m); retazo(m)

def cuerda_cinto(m):
    """El cinto es un cordel de dos vueltas, con el nudo sobre la cadera derecha."""
    m.en('Cadera'); yy = lambda g, k: .874 + k + .010*math.cos(math.radians(g - 40)); c0, c1 = mz(C3, L0, .25), mz(C2, C3, .5)
    for k in (-.013, .015): cuerda(m, [P_CL(g, yy(g, k), .046) for g in np.linspace(-32, 328, 41)], .0155, c0, c1, n=5)
    g = -32; d = polar(g); s = uni(np.cross(Y, d)); p = P_CL(g, yy(g, 0), .058); bola(m, p, (.030, .026, .022), c1, n=8, eje=uni(s + Y*.3), jit=.05); cuerda(m, [p + s*x + Y*y + d*z for x, y, z in ((-.026, .020, .004), (0, .030, .014), (.026, .014, .010), (.020, -.016, .012), (-.010, -.026, .010))], .0105, c1, c0, n=5)
    for x, L in ((-.018, .150), (.016, .115)):
        q = [p + s*(x + .020*math.sin(t*3 + x*40)*t) - Y*(.012 + L*t) + d*(.012 + .018*math.sin(math.pi*t)) for t in np.linspace(0, 1, 7)]; cuerda(m, q, .0095, c0, c1, n=5)
        for a in (-1, 0, 1): m.mechon(q[-1] + Y*.006, uni(-Y + s*a*.35 + d*.05), .034, .006, .005, c1, C2, arriba=d, quilla=.8)

def retazo(m):
    """Un pedazo de la mantita: el que le sobró cuando la cortó para que le cupiera de capa."""
    m.en('Tabardo'); F, C = 10, 8; Lt = .262; z0 = P_CL(0, .860, .066)[2]; malla = []
    for i in range(F):
        t = i/(F - 1); f = []
        for j in range(C): x = j/(C - 1) - .5; f.append((V(x*(.215 + .030*t) + .006*math.sin(t*3), .888 - (Lt + .040*x)*t, z0 + .046*t + .013*math.sin(j*1.5 + t*3.4)*t - .115*x*x*(1 - .35*t)), Z))
        malla.append(f)
    cu = lambda u, v, c, n: (C1 if int(v*40 + u*30) % 2 else C2) if u > .90 or v < .07 or v > .93 else (T1, T2, T3)[(int(u*3.4)*2 + int(v*3.2)) % 3] if (int(u*3.4), int(v*3.2)) != (1, 2) else R2
    tela(m, malla, .012, cu, jit=.05); P = [malla[-1][j][0] for j in range(C)]
    for x in np.linspace(.02, .98, 15): k = x*(C - 1); a = min(C - 2, int(k)); q = mz(P[a], P[a + 1], k - a); m.mechon(q + Z*.006 + Y*.008, uni(-Y + X*(x - .5)*.2 + Z*.15), .046, .010, .007, C1, C0, arriba=Z, quilla=.8, perfil=((0, .6), (.5, 1), (.85, .9), (1, .3)))
    f = superficie(lambda x, y: V(x, .755 + y, np.interp(x, [malla[5][j][0][0] for j in range(C)], [malla[5][j][0][2] for j in range(C)]) + .012 - y*.17), lambda x, y: V(0, .755, 0))
    est = [(.038*math.sin(math.pi*i/5)*(1 if i % 2 == 0 else .46) - .034, .038*math.cos(math.pi*i/5)*(1 if i % 2 == 0 else .46) + .008) for i in range(10)]; bisel(m, f, est, [(0, 0), (.005, .008), (.014, .010)], .020, .020, lambda *q: G1, 'Pelo', (1, 1))
    m.tubo([malla[0][j][0] + Y*.006 + Z*.006 for j in range(C)], [.012, .016, .017, .017, .017, .017, .016, .012], T2, 'Pelo', n=6, jit=.05)                  # la vuelta que da por encima del cordel

def piernas(m):
    """Los «pantalones» del Maine Coon son de pelo: largos por atrás, con anillos como los de la cola, y se le abren sobre la rodilla. Abajo, calcetín blanco."""
    for sg, l in ((1, 'D'), (-1, 'I')):
        az = random.Random(75 + sg); H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R); atras = lambda g: max(0.0, -math.sin(math.radians(g*sg))); fuera = lambda g: max(0.0, math.cos(math.radians(g))); cuelga_ = lambda g, t: .50 if t < .45 and 5 < ((g*sg + 180) % 360) - 180 < 88 else 1.0
        rm = lambda t: float(np.interp(t, (-.08, .10, .40, .72, .92, 1.05), (.122, .150, .148, .128, .108, .098))); fm = alrededor(H, R, V(sg, 0, 0), lambda g, t: rm(t)); m.en('Muslo' + l); L = lambda k: (lambda g: k + .070*atras(g) + .030*fuera(g)); ing = lambda g: math.cos(math.radians(g)) < -.80
        for t, n, k, w, cols, ab, ca in ((.00, 10, .150, .058, CLARO, .85, .40), (.17, 11, .160, .060, CLARO, .85, .42), (.35, 11, .155, .058, OSCURO, .85, .42), (.52, 11, .155, .056, CLARO, .85, .44), (.69, 11, .145, .054, OSCURO, .85, .46), (.85, 12, .150, .052, ((O3, O0), (O2, O0), (O2, C1)), .95, .62)): anillo(m, fm, d, t, n, lambda g, t=t, k=k: L(k)(g)*cuelga_(g, t), w, cols, az, ab, ca, giro_=.5*(int(t*6) % 2), sin=ing if t < .3 else None)
        rc = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .92, 1.04), (.092, .104, .102, .088, .082, .084))); m.en('Canilla' + l); m.hueso(R - e*.03, K + e*.01, [(t, rc(t)*.94, rc(t), rc(t)*1.08) for t in (0, .10, .34, .66, .92, 1)], lambda u, k, c, n: C1 if u > .52 else O3, n=11, jit=.04)
        fc = alrededor(R, K, V(0, .1, 1), lambda g, t: rc(t)); venda = sg < 0
        for t, n, L_, w, cols in ((.00, 10, .125, .048, CLARO), (.15, 10, .120, .047, OSCURO), (.29, 10, .115, .046, CLARO), (.42, 10, .120, .046, ((O2, C0), (O1, C0), (C2, C0)))) + (() if venda else ((.58, 10, .115, .046, CREMA), (.74, 10, .110, .045, CREMA), (.89, 10, .105, .044, CREMA))): anillo(m, fc, e, t, n, L_, w, cols, az, .70, .30, giro_=.5*(int(t*7) % 2), g=.021)
        if venda:                                                                                                      # la derecha va vendada: entrena todos los días
            S, N = marco(e, Z)
            for i, t in enumerate(np.arange(.62, .97, .078)): r = rc(t) + .018; q = lambda tt, r_: np.array([p + e*.016*(1 if i % 2 else -1)*np.dot(uni(p - mz(R, K, tt)), S) for p in ovalo(mz(R, K, tt), S, N, r_, r_, n=12, p=2.2, fase=.5)]); m.loft([q(t - .050, r - .012), q(t - .034, r + .002), q(t + .034, r), q(t + .050, r - .013)], mz(C1, C2, .45) if i % 2 else mz(C0, C1, .6), jit=.05)
            a = uni(V(-1, 0, .5)); p = mz(R, K, .72) + a*(rc(.7) + .026); s = uni(np.cross(Y, a)); bola(m, p, (.020, .017, .013), C2, n=7, eje=a, jit=.05)
            for x, L_ in ((-.45, .095), (.35, .075)): m.mechon(p, uni(-Y + s*x + a*.35), L_, .015, .006, C1, C2, arriba=a, dobla=-a*.3, quilla=.8, perfil=((0, .6), (.3, 1), (.9, .85), (1, .5)))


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
    """El jopo sale por adentro de la corona y se va para atrás en cresta, a lo león."""
    m.pieza('Copete', h_(0, .240, .060), 'Cabeza'); az = random.Random(8)
    for j, (z, n, dx, L, w, sube, sigue) in enumerate(((.150, 3, .050, .185, .036, 1.0, .10), (.090, 4, .046, .235, .040, 1.2, .10), (.030, 4, .046, .255, .042, 1.1, .00), (-.060, 5, .052, .300, .050, .26, -.10), (-.125, 5, .060, .330, .054, .22, -.16), (-.190, 5, .066, .330, .056, .16, -.26), (-.245, 4, .076, .300, .056, .06, -.42))):
        for i in range(n):
            x = (i - (n - 1)/2)*dx + az.uniform(-.006, .006); osc = (i + j) % 3 == 0; k = x/.13; y = .262 - 1.05*x*x - (.45*max(0, abs(z) - .06) if z > -.15 else .040 + 1.0*(-.15 - z))
            guedeja(m, h_(x, y - .012, z), (k*.42 + .04, .30 + sube, .30 - .22*j if j < 3 else -.9), (k*.50 + .08, sigue, -1), uni(V(x*2.0, 1, .15)), L*az.uniform(.90, 1.12)*(1 - .16*abs(k)), w, w*.60, O5 if osc else O4, O2 if osc else O0 if (i + j) % 2 else O1, ese=.30, jit_p=.05)

def corona(m):
    """La corona del rey: una tira de papel cortada con tijera, pegada con cinta y pintada con crayones. Le queda chica y ladeada, y una punta ya se le dobló."""
    m.en('Copete'); c = h_(.016, .258, .092); ey = uni(V(.24, 1, .12)); ex = uni(X - ey*ey[0]); ez = np.cross(ex, ey); r0, r1, h0, h1 = .124, .164, .080, .192; N = 7; dob = 2.5
    def f_(g, h):
        a = math.radians(g); t = h/h1; r = r0 + (r1 - r0)*t; k = max(0.0, (h - h0)/(h1 - h0)); d = ex*math.sin(a) + ez*math.cos(a); i = g/360*N; q = max(0.0, 1 - abs(((i - dob + N/2) % N) - N/2)*2)
        return c + ey*(h - .055*k*k*(q > 0)) + d*(r + .085*k*k*(q > 0) + .003*math.sin(3*a))
    f = superficie(f_, lambda g, h: c + ey*h); esc = (math.radians(1)*.144, 1.0); P = [(0, 0, 1)]
    for i in range(N + 1): P.append((360*i/N, 0, 1))
    for i in range(N, 0, -1): a, w = 360*(i - .5)/N, 360/N; P += [(a + w*.5, h0 - .006, 1), (a + w*.05, h1 - .010*((i*3) % 4)/3, 1), (a - w*.04, h1 - .010*((i*3) % 4)/3, 1)]
    P += [(0, h0 - .006, 1)]; papel = lambda u, v, p, n, d: mz(C0, C1, .35 + .35*((int(u/17) + int(v/.03)) % 2)); placa(m, f, [q[:2] for q in P[1:]], du=360/21, dv=.044, grosor=.0060, col=papel, mat='Pelo', dentro=C2, esc=esc, jit=.02)
    alza = .0035; cra = lambda L, col, w=.0062: m.trazo([(p + n*alza, n) for p, n in (f(g, h) for g, h in L)], w, .0030, col, 'Pelo', lambda u: .75 + .25*math.sin(u*23))
    for i in range(N): a, w = 360*(i + .5)/N, 360/N; cra([(a - w*.43, .062), (a - w*.24, .096), (a - w*.02, .136), (a + w*.02, .136), (a + w*.24, .096), (a + w*.43, .062)], R1 if i % 2 == 0 else mz(R1, R2, .4), .0078)       # el borde de las puntas, en crayón rojo
    cra([(g, .016 + .003*math.sin(g*.11)) for g in np.linspace(2, 358, 44)], B4, .0076); cra([(g, .035 + .003*math.sin(g*.13 + 1)) for g in np.linspace(2, 358, 44)], B3, .0054)
    for i in range(N):                                                                                                 # las joyas: un manchón de cada color
        a = 360*(i + .5)/N; p, n = f(a, .073); S = uni(np.cross(Y, n)); U = np.cross(n, S); col = (G1, T1, R1, G1, B3, T1, G2)[i]; m.loft([np.array([p + n*(.004 + z) + (S*math.cos(t)*(1 + .10*math.sin(3*t + i)) + U*math.sin(t))*rr for t in (2*math.pi*(q + .5)/9 for q in range(9))]) for z, rr in ((-.004, .0225), (.002, .0215), (.0040, .0135))], col, 'Pelo', jit=.05)
    p, n = f(162, .044); S = uni(np.cross(Y, n)); U = np.cross(n, S); q = lambda x, y, z=0: p + n*(.0075 + z) + (S*x + U*y)*1.25; Q = [q(-.030, -.030), q(.026, -.036), q(.032, .030), q(-.024, .036)]; tela(m, [[(Q[0], n), (Q[1], n)], [(Q[3], n), (Q[2], n)]], .002, mz(C3, C1, .35), 'Pelo', jit=.02)                                          # la cinta de pegar, atrás


def ovillo_afuera(m):
    """El ovillo, sin faldón que lo sostenga: más gordo y colgando por afuera del pelo del muslo."""
    az = random.Random(6); m.en('Ovillo'); d = polar(64); c = P_CL(64, .765, .195); r = .084; bola(m, c, r, R2, n=12, jit=.04)
    for i in range(10): e = uni(V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))); S, N = marco(e, Y); h = az.uniform(-.5, .5)*r; q = math.sqrt(max(0, 1 - (h/r)**2))*r + .004; m.tubo([c + e*h + (S*math.cos(t) + N*math.sin(t))*q for t in np.linspace(0, 2*math.pi, 17)], [.0072]*17, R1 if i % 3 else R0, 'Pelo', n=4, tapas=(False, False), jit=.04)
    m.tubo([P_CL(64, .876, .052), P_CL(64, .862, .110), c + Y*(r + .030), c + Y*(r - .010)], [.0085]*4, R1, 'Pelo', n=5); m.tubo([c + V(.02, -.060, .05), c + V(.05, -.125, .055), c + V(.03, -.190, .04), c + V(.06, -.255, .055)], [.0065, .006, .006, .0035], R1, 'Pelo', n=4)

def cuelga(m):
    """El ovillo, la bolsa y la sardina van con él también sin pantalones: los mismos, colgando del cordel (un poco más afuera, que el pelo abulta)."""
    ovillo_afuera(m)
    for n, g in (('Bolsa', -62), ('Sardina', -62)): d = polar(g)*.070 - Y*.006; m.piezas[n]['caras'] += [[c[0] + d, c[1].copy(), c[2].copy(), c[3].split('|')[0]] for c in list(m.piezas[n]['caras'])]

def sin_armadura(m, viste):
    """Todo lo de este archivo, cada cosa en su ranura. viste(m, ranura, función, ...) es el de maine_coon_vivo.py."""
    viste(m, 'sin_pantalones', cuelga, m)
    viste(m, 'sin_armadura', torso, m); viste(m, 'sin_armadura', brazos, m); viste(m, 'sin_pantalones', caderas, m); viste(m, 'sin_pantalones', piernas, m); viste(m, 'sin_zapatos', patas, m)
