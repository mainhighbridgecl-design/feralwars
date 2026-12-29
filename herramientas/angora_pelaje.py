"""El pelaje del Angora: el mismo oficio que el del Maine Coon (maine_coon_pelaje.py), en blanco.

Rober, 28-dic-2026: «¿Por qué no se parece al pelaje del Maine Coon? Y ese tiene que ser el pelaje de todos. Con variable obviamente». El primer boceto llevaba hebras
finas de seda: solo, se veía suave; al lado del Maine Coon parecía de otro juego. Ahora son las mismas guedejas, del mismo porte: hojas con quilla, en vueltas
trabadas como ladrillos, una clara y una en sombra. Lo que lo hace Angora es el color (nieve y perla), la gola larga, los calzones, la cola de plumero y dos
remolinos en los omóplatos que se le peinan solos como alitas.

Lo que va pegado al cuerpo se hace en reposo y cuelga de su hueso, igual que en el juego. Lo largo (gola, nuca, jopo, cola) se peina con la postura ya puesta.
"""
import math, random
import numpy as np
from prismas import *
from gallo_espartano import polar, alrededor, anillos
from placas import superficie
from lobo_feroz import MECHA
from maine_coon import guedeja, GUEDEJA
from angora_pelo import Peine, spl, W0, W1, W2, W3, W4, W5, W6, C0, C1, C2

X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
CLARO, PERLA, NIEVE = ((W4, W0), (W3, W0), (W4, W1)), ((W5, W2), (W5, W1), (W5, W3)), ((C2, C0), (C1, C0))            # raíz y punta: las vueltas claras, las que van en sombra y lo que en el Maine Coon es crema
PLATA = (W3, W3)                                                                                                       # el mechón que no se le borró
frente = lambda g: abs(((g + 180) % 360) - 180)                # 0 adelante, 180 en el espinazo
LARGO = 1.30                                                   # el cuerpo creció a lo ancho (angora_porte.py): con el largo de antes las guedejas de brazos y piernas quedaban como escamas
FINO = False                                                  # el que se mueve (angora_vivo.py) parte más fino: los puños, los tobillos y la vuelta de abajo de las caderas van aparte, porque asoman de la ropa


# ------------------------------------------------------------------------------ guedejas peinadas sobre lo que haya debajo
def arco(p, d0, d1, L, ese=0.0, K=14):
    """La misma curva de una guedeja: sale hacia d0 y termina yendo hacia d1."""
    d0, d1 = uni(d0), uni(d1); x = np.asarray(p, float).copy(); P = [x.copy()]; la = uni(cruz(d0, d1)) if np.linalg.norm(cruz(d0, d1)) > 1e-3 else marco(d0, Y)[0]; q = cruz(la, uni(d0 + d1))
    for i in range(K): u = (i + .5)/K; x = x + uni(mz(d0, d1, suave(min(1, u*1.15))) - q*ese*math.sin(math.pi*u)*(u - .45)*2.2)*L/K; P.append(x.copy())
    return P
def peina(pe, P, n0, mg=(.0, .03)):
    """Saca la curva de adentro del cuerpo y de la ropa: la raíz se queda donde nace y la punta cae por encima."""
    K = len(P) - 1; Q, N = [P[0]], [uni(np.asarray(n0, float))]
    for i in range(1, K + 1):
        u = i/K; y, n, hon = pe.fuera(P[i] + (Q[-1] - P[i - 1])*.65, mg[0] + (mg[1] - mg[0])*u); Q.append(y); k = min(1, max(0, 1 + hon/.10)) if n is not None else 0; N.append(uni(N[-1]*(1 - .35*k) + (n if n is not None else N[-1])*.35*k))
    for _ in range(2): Q = [Q[0]] + [(Q[i - 1] + Q[i]*2 + Q[i + 1])/4 for i in range(1, K)] + [Q[-1]]
    return Q, N
def por(m, P, N, w, g, c0, c1, perfil=GUEDEJA, mat='Pelo', quilla=.55, jit=None, jit_p=.08):
    """Una guedeja del Maine Coon por una curva ya peinada."""
    K = len(P) - 1; secs = []
    for u, f in perfil:
        i = u*K; a = int(min(K - 1, i)); c = mz(P[a], P[a + 1], i - a); d = uni(P[min(K, a + 1)] - P[max(0, a - (1 if a else 0))]); n = mz(N[a], N[a + 1], i - a); n = uni(n - d*np.dot(n, d)); S = np.cross(n, d); secs.append(np.array([c + S*w*f, c + n*g*f, c - S*w*f, c - n*g*quilla*f]))
    m.loft(secs, [c0, mz(c0, c1, .35), c1], mat, (True, False), jit, jit_p)
def mata(m, pe, p, d0, d1, n, L, w, a, b, az, mg=(0, .03), tres=True, ese=.25):
    """Tres guedejas que nacen juntas: la del medio larga y dos más cortas que se abren. Es la mata de la melena del Maine Coon."""
    s = uni(cruz(d0, n)) if np.linalg.norm(cruz(d0, n)) > .05 else uni(cruz(n, Y))
    for e, f, ww in ((0, 1.0, 1.0), (.72, .80, .72), (-.70, .76, .70))[:3 if tres else 1]:
        P = arco(p + s*w*e*.8 - n*(.014 if e else 0), d0 + s*e*.30, d1 + s*e*.24 + V(*(az.uniform(-.10, .10) for _ in 'xyz')), L*f*az.uniform(.92, 1.10), ese); P, N = peina(pe, P, n, mg) if pe is not None else (P, [n]*len(P)); por(m, P, N, w*ww, w*.50*ww, mz(a, b, .0 if e == 0 else .12), mz(b, a, .0 if e == 0 else .20))


# ------------------------------------------------------------------------------ el cuerpo, en reposo: cada parte en su pieza, colgada del hueso
def ancho(y): return float(np.interp(y, (.70, .82, .92, 1.03, 1.14, 1.24, 1.34), (20, 26, 30, 36, 42, 46, 48)))        # medio ancho de la pechera, en grados
def parte(m, nombre, hueso):
    """La pieza de una parte del pelaje: la ropa que la tapa la saca entera."""
    n = f'Pelo.{nombre}.{hueso}'
    if n not in m.piezas: m.pieza(n, m.piezas[hueso]['pivote'], hueso)
    m.en(n)
def anillo(m, f, d, t, n, L, w, cols, az, abre=.90, cae=.42, g=.024, giro_=0.0, sin=None, largo=None):
    """Una vuelta de guedejas alrededor de una pierna o un brazo: salen hacia afuera y caen a lo largo del hueso d."""
    for i in range(n):
        u = 360*(i + giro_)/n + az.uniform(-.12, .12)*360/n
        if sin and sin(u): continue
        p, e = f(u, t); a, b = cols[(i*2 + int(t*10)) % len(cols)]; la = uni(cruz(d, e))*az.uniform(-.20, .20); k = az.uniform(.82, 1.20); guedeja(m, p - e*.020, uni(d*.55 + e*(abre + .08) + la*.6), uni(d + e*(cae + .10*(k - 1)) - Y*.12 + la), e, (L(u) if callable(L) else L)*(largo or LARGO)*k, w*(.90 + .10*k), g*1.15, a, b, ese=.22, jit_p=.05)

def torso(m, f):
    """El lomo y los costados: vueltas claras y en sombra, más altas en el espinazo; adelante, la pechera de nieve, lisa, sin ningún dibujo."""
    az = random.Random(52); pz = lambda y: 'Pecho' if y > 1.13 else 'Torso'
    for j, (y0, n, L, w, cols) in enumerate(((1.318, 10, .165, .057, CLARO), (1.254, 10, .165, .057, PERLA), (1.190, 10, .160, .056, CLARO), (1.126, 9, .160, .056, PERLA), (1.064, 9, .155, .054, CLARO), (1.004, 9, .150, .053, PERLA), (.946, 9, .145, .053, CLARO), (.892, 9, .130, .052, PERLA))):
        for i in range(n):
            u = -1 + 2*(i + (.5 if j % 2 else 0))/(n - .5); y = y0 + .042*math.cos(math.radians(u*150)) - .024; g = 180 + u*(180 - ancho(y) + 4) + az.uniform(-2, 2)
            if (y0 < .96 and abs(u) > .80) or (y > 1.27 and 55 < frente(g) < 125): continue                           # abajo por delante, nada que cuelgue entre las piernas; arriba al costado va el hombro
            p, nn = f(g, y); a, b = cols[(i*2 + j) % len(cols)]; borde = abs(u) > .90; parte(m, 'torso', pz(y)); guedeja(m, p - nn*.020, uni(-Y*.55 + nn*.78), uni(-Y + nn*.30), nn, L*az.uniform(.92, 1.10), w, .027, mz(W2, C2, .5) if borde else a, C0 if borde else b, ese=.18, jit_p=.05)
    for j, y in enumerate((1.250, 1.170, 1.095, 1.020, .950)): parte(m, 'torso', pz(y)); p, nn = f(180 + (4 if j % 2 else -4), y); guedeja(m, p + nn*.004, uni(-Y*.55 + nn*.80), uni(-Y + nn*.34 + X*(.10 if j % 2 else -.10)), nn, .155, .046, .030, W5, W2, ese=.2, jit_p=.04)      # el espinazo
    def uno(g, y, L, w, g_, u, c0, c1, alza, junta, k): p, nn = f(g, y); la = uni(np.cross(Y, nn)); parte(m, 'pechera', pz(y)); guedeja(m, p + nn*alza, -Y*.55 + nn*.80 + la*(u*.40 + k), -Y + nn*.04 + la*(u*junta + k*1.4), nn, L, w, g_, c0, c1, ese=.22, jit_p=.04)
    for j, y in enumerate((1.250, 1.190, 1.130, 1.070, 1.012, .960, .918, .886)):
        w = ancho(y); n = max(3, int(round(w*2/15)))
        for i in range(n + j % 2): u = (i + (0 if j % 2 else .5))/n*2 - 1; r = az.random(); uno(u*w*.98 + az.uniform(-1.6, 1.6), y + az.uniform(-.010, .010), min(.170, y - .800 + .024*(1 - abs(u)))*az.uniform(.80, 1.14), .047*az.uniform(.90, 1.12), .026, u, mz(W3, C2, .5) if abs(u) > .80 else mz(C2, C1, .5*r), C0 if r > .25 else W1, -.018, .34, az.uniform(-.10, .10))

def hombro(m, sg, H):
    """Donde la ropa pone la manga, él tiene melena: un mechón grande que le ensancha el hombro."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(90 + sg); ex = uni(V(sg, .22, 0)); ey = uni(np.cross(Z, ex)*sg); c = H + V(-sg*.006, .004, 0); perf = [(-.100, .078), (-.058, .098), (-.014, .108), (.030, .102), (.066, .082), (.090, .052), (.100, .018)]
    R = lambda h: float(np.interp(h, [a for a, _ in perf], [b for _, b in perf])); aro_ = lambda t, h, r: c + (ex*math.cos(math.radians(t)) + Z*math.sin(math.radians(t))*1.04)*r + ey*h; f = superficie(lambda t, h: aro_(t, h, R(h)), lambda t, h: c + ey*h); parte(m, 'brazos', 'Hombro' + l)
    m.loft([np.array([aro_(360*(i + .5)/12, h, r) for i in range(12)]) for h, r in perf], lambda u, k, cc, n: W4 if u < .45 else W3, jit=.04)
    for j, (h, n, L, w, cols) in enumerate(((.078, 6, .125, .045, CLARO), (.040, 8, .160, .049, CLARO), (-.008, 9, .180, .051, PERLA), (-.056, 9, .185, .050, CLARO))):
        for i in range(n):
            t = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-6, 6); ct = math.cos(math.radians(t))
            if ct < (-.62 if j < 2 else -.30): continue
            p, nn = f(t, h); dn = uni(f(t, h - .02)[0] - p); a, b = cols[(i*2 + j) % 3]; guedeja(m, p - nn*.020, nn*.80 + dn*.55 + Y*.10, -Y*1.0 + nn*(.34 - .04*j) + dn*.25, nn, L*az.uniform(.88, 1.12)*(.86 + .14*max(0, ct)), w, .026, a, b, ese=.24, jit_p=.05)

def brazo(m, sg, H, D, W_, rb, ra):
    """Vueltas como las de la cola hasta la muñeca, y por atrás del antebrazo los flecos largos de los Angora."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(60 + sg); d, e = uni(D - H), uni(W_ - D); hombro(m, sg, H); parte(m, 'brazos', 'Brazo' + l); fb = alrededor(H, D, V(sg, .4, 0), lambda g, t: rb(t) + .004)
    for t, n, L, cols in ((.14, 8, .125, CLARO), (.34, 8, .125, PERLA), (.52, 8, .120, CLARO), (.69, 8, .115, PERLA), (.85, 8, .110, CLARO), (.98, 7, .100, PERLA)): anillo(m, fb, d, t, n, L, .046, cols, az, .72, .32, giro_=.5*(int(t*6) % 2), g=.021)
    parte(m, 'antebrazos', 'Antebrazo' + l); fa = alrededor(D, W_, V(sg, .35, -.35), lambda g, t: ra(t) + .004)
    for t, n, L, cols in ((-.06, 8, .115, CLARO), (.10, 8, .115, CLARO), (.26, 8, .110, PERLA), (.41, 8, .108, CLARO), (.55, 8, .102, PERLA), (.68, 7, .096, CLARO), (.80, 7, .090, NIEVE), (.91, 7, .080, NIEVE)): parte(m, 'punos' if FINO and t > .5 else 'antebrazos', 'Antebrazo' + l); anillo(m, fa, e, t, n, L, .041, cols, az, .72, .30, giro_=.5*(int(t*8) % 2), g=.020)
    parte(m, 'antebrazos', 'Antebrazo' + l)
    for i, t in enumerate((.02, .15, .28, .41, .54, .67)): p, nn = fa(az.uniform(-20, 4), t); a, b = CLARO[i % 3]; guedeja(m, p - nn*.02, uni(nn*.95 + e*.20), uni(e*.55 + nn*.50 - Y*.55), nn, (.175, .195, .190, .175, .155, .130)[i]*az.uniform(.94, 1.06), .044, .023, a, b, ese=.28, jit_p=.05)

def caderas(m, f):
    """Siguen las vueltas del lomo y calzan con las de los muslos. Por delante son cortas, para que sentado o tendido no cuelgue nada."""
    az = random.Random(71); parte(m, 'caderas', 'Cadera')
    for j, (y0, n, L, cols) in enumerate(((.872, 11, .140, CLARO), (.826, 11, .145, PERLA), (.778, 11, .145, CLARO), (.738, 9, .120, PERLA))):
        parte(m, 'caderas2' if FINO and j > 1 else 'caderas', 'Cadera')
        for i in range(n):
            g = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-3, 3); a = frente(g); de = min(1.0, max(0.0, (52 - a)/22)); p, nn = f(g, y0); c0, c1 = cols[(i*2 + j) % len(cols)]
            guedeja(m, p - nn*.022, uni(-Y*(.55 + .35*de) + nn*(.78 - .42*de)), uni(-Y + nn*(.30 - .24*de)), nn, L*(1 - .40*de)*az.uniform(.92, 1.10), .055, .026 - .007*de, c0, c1, ese=.18*(1 - .5*de), jit_p=.05)

def pierna(m, sg, H, R, K, rm, rc):
    """Los calzones: largos por atrás, con las mismas vueltas, y se le abren sobre la rodilla."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(75 + sg); d, e = uni(R - H), uni(K - R); atras = lambda g: max(0.0, -math.sin(math.radians(g*sg))); fuera = lambda g: max(0.0, math.cos(math.radians(g))); ing = lambda g: math.cos(math.radians(g)) < -.80
    fm = alrededor(H, R, V(sg, 0, 0), lambda g, t: rm(t) + .012); L = lambda k: (lambda g: k + .085*atras(g) + .012*fuera(g)); parte(m, 'muslos', 'Muslo' + l)
    for t, n, k, w, cols, ab, ca in ((.00, 9, .140, .053, CLARO, .85, .40), (.17, 9, .150, .055, PERLA, .85, .42), (.35, 9, .145, .053, CLARO, .85, .42), (.52, 9, .145, .052, PERLA, .85, .44), (.69, 9, .140, .050, CLARO, .85, .46), (.85, 10, .140, .049, CLARO, .95, .62), (.98, 9, .115, .047, PERLA, .80, .50)): anillo(m, fm, d, t, n, L(k), w, cols, az, ab*.86, ca*.80, giro_=.5*(int(t*6) % 2), sin=ing if t < .3 else None, largo=1.20)
    parte(m, 'canillas', 'Canilla' + l); fc = alrededor(R, K, V(0, .1, 1), lambda g, t: rc(t) + .008)
    for t, n, L_, w, cols in ((-.06, 9, .115, .045, CLARO), (.10, 9, .115, .045, PERLA), (.25, 9, .110, .044, CLARO), (.40, 9, .110, .043, PERLA), (.55, 8, .108, .043, CLARO), (.70, 8, .105, .043, NIEVE), (.85, 8, .100, .042, NIEVE)): parte(m, 'tobillos' if FINO and t > .6 else 'canillas', 'Canilla' + l); anillo(m, fc, e, t, n, L_, w, cols, az, .70, .30, giro_=.5*(int(t*7) % 2), g=.020)

def pata(m, sg, x, K, pz, k=.82, z0=-.030):
    """Patas de nieve, con pelo entre los dedos y la campanita del tobillo."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(85 + sg); parte(m, 'patas', 'Pie' + l); fz = lambda z: z0 + z*k*1.04
    for j, z in enumerate((-.080, -.022, .036, .094)):
        for i in range(6): t = math.radians((i - 2.5)*33 + (10 if j % 2 else 0)); d = V(math.sin(t), math.cos(t), 0); m.mechon(V(x, .078, fz(z)) + V(d[0]*.104*k, d[1]*.072*k, 0), uni(d*.42 + Z*1.0 - Y*.06), .110*k, .040*k, .021*k, mz(C1, C0, .5*(i % 2)), C0, arriba=d, dobla=-d*.32, quilla=.45, perfil=MECHA)
    for i in range(9): t = math.radians(95 + 170*(i + .5)/9); d = V(math.sin(t), 0, math.cos(t)); m.mechon(V(x, .150, -.032) + d*.066, uni(d*.62 - Y*.80), .125, .036, .020, mz(C2, C1, .5), C0, arriba=d, dobla=d*.20 - Y*.05, quilla=.45, perfil=MECHA)
    for i in range(8): t = math.radians(360*(i + .5)/8); d = V(math.sin(t), 0, math.cos(t)); fr = max(0, d[2]); m.mechon(V(x, .190, -.034) + d*.058, uni(d*(.62 + .5*fr) - Y*.80), .115 - .02*fr, .038, .020, *CLARO[i % 3], arriba=d, dobla=d*.22 - Y*.04, quilla=.45, perfil=MECHA)
    for a, L in ((-.066, .080), (0, .088), (.066, .080)): m.mechon(V(pz[0]*sg + a*k, .056, pz[2] + .030), uni(V(a*1.2, .30, 1)), L*k, .020, .012, C1, C0, arriba=Y, dobla=-Y*.35, quilla=.6)

def alitas(m, f):
    """Los remolinos de los omóplatos: ahí el pelo se le peina solo hacia afuera, como dos alitas plegadas. De ahí viene lo del ángel."""
    az = random.Random(17); parte(m, 'alitas', 'Pecho')
    for sg in (1, -1):
        O = V(sg*.052, 1.262, -.196); hu = spl([(-.012, -.010, .014), (.036, .066, .046), (.106, .106, .066), (.172, .086, .060), (.206, .026, .040)], 20); q = lambda x, y, z: O + V(sg*x, y, -z)       # en el plano del ala: x afuera, y arriba, z hacia atrás
        def pl(u, L, an, w, z, a, b, g=.021): p = hu[int(round(max(0, u)*20))]; t = math.radians(an); d = V(sg*math.sin(t), -math.cos(t), 0); guedeja(m, q(p[0], p[1], p[2] + z), uni(d - Z*.42), uni(d*1.0 + V(sg*.16, -.10, -.02)), uni(V(sg*.12, .22, -1)), L*az.uniform(.95, 1.05), w, g, a, b, ese=.10, jit_p=.04)
        for i in range(5): pl(1 - i*.09, .390 - .036*i, 20 - 7*i, .043, .004 + .006*i, W5, W0)       # las largas
        for i in range(5): pl(.60 - i*.14, .250 - .010*i, -4 - 5*i, .043, .024 + .004*i, W5, W0 if i % 2 else W1)
        for i in range(6): pl(1 - i*.17, .175 - .007*i, 28 - 11*i, .040, .040 + .003*i, W4, W0)                       # las cobertoras
        for i in range(5): pl(.94 - i*.20, .108, 32 - 14*i, .034, .054 + .003*i, W3, W0)


# ------------------------------------------------------------------------------ lo largo, con la pose puesta
def gola(m, E, C, vi=V(0, 0, 0), k=1.0, sin=(), adelante=1.0):
    """La gola, como la melena del Maine Coon pero de Angora: angosta en los hombros y larga adelante, donde baja en punta."""
    m.pieza('Gola', (0, 0, 0)); az = random.Random(23); pe = Peine(C); ropa = 'torso' in sin
    #        hueso     y      z     lado  adel  atrás  n   largo: adelante, lado, atrás   ancho  abre  margen
    for j, (pz, y, z, a, f, b, N, La, Ll, Lt, w, ab, mg) in enumerate((('Pecho', 1.330, .004, .205, .165, .165, 14, .400, .240, .170, .054, .30, .006), ('Pecho', 1.392, .006, .180, .148, .155, 14, .400, .270, .200, .056, .55, .022), ('Cuello', 1.462, .016, .170, .146, .155, 13, .350, .290, .230, .054, .80, .044), ('Cuello', 1.530, .030, .168, .145, .155, 12, .270, .290, .240, .050, 1.0, .066))):
        for i in range(N):
            g = 360*(i + (.5 if j % 2 else 0))/N + az.uniform(-4, 4); d = polar(g); c = math.cos(math.radians(g))
            if 'atras' in sin and c < -.60 and j < 2: continue
            q = E.mundo(pz, V(d[0]*a, y, z + d[2]*(f if c > 0 else b))); D = E.giro(pz, d); L = (Ll + (Ll + (La - Ll)*adelante - Ll)*max(0, c)**1.6 + (Lt - Ll)*max(0, -c)**1.5)*k; ab_ = ab*(1 - .40*max(0, c)**2)
            u, v = (NIEVE[i % 2] if c > .55 else CLARO[(i + j) % 3]) if (i + j) % 3 else PERLA[(i + j) % 3 if c < .55 else 1]; al = max(0, c)*1.0
            mata(m, pe, q - D*.030, uni(D*(.75 + ab_) + Y*(.10*ab_ - .30)), uni(-Y + D*(.18 + .22*ab_) - E.giro(pz, X)*d[0]*al*.55 + vi*(.55 + .45*az.random())*2.0), uni(D + Y*.55), L, w, u, v, az, (mg*.3, mg + .012))
    pc = Peine(C); q = lambda x, y, z: E.mundo('Cabeza', CAB(x, y, z)); gi = lambda *x: E.giro('Cabeza', V(*x))
    for sg in (1, -1):                                                                                                 # las patillas: nacen en la mejilla y bajan a juntarse con la gola
        for i, (x, y, z, dx, dy, dz, L, a, b) in enumerate(((.300, .130, -.050, 1, .30, -.55, .180, W4, W1), (.322, .070, -.030, 1, .10, -.50, .225, W3, W0), (.330, .005, -.015, 1, -.12, -.46, .265, W4, W1), (.322, -.060, .000, 1, -.34, -.42, .290, W3, W0), (.298, -.120, .020, .95, -.62, -.36, .290, C2, C0), (.258, -.170, .045, .80, -.90, -.24, .270, C2, C0), (.205, -.205, .080, .55, -1, -.10, .240, C1, C0), (.310, .040, -.120, 1, .05, -.8, .250, W5, W2), (.312, -.050, -.110, 1, -.25, -.8, .280, W4, W1), (.280, -.140, -.090, .9, -.6, -.6, .280, W4, W1))):
            d = gi(sg*dx, dy, dz); mata(m, pc, q(sg*x*.90, y, z), uni(d + Y*.10), uni(d*.45 - Y*.85 + vi*1.2), uni(gi(sg*.6, .35, .75)), L*(.55 + .45*k), .045, a, b, az, (-.02, .012))

def nuca(m, E, C, vi=V(0, 0, 0), k=1.0, filas_=5):
    """La nuca: guedejas largas que caen hasta los hombros. Más cortas que las del Maine Coon, para que se le vean las alitas."""
    m.pieza('Nuca', (0, 0, 0)); az = random.Random(12); pe = Peine(C); q = lambda x, y, z: E.mundo('Cabeza', CAB(x, y, z)); gi = lambda *x: E.giro('Cabeza', V(*x))
    for j, (y, r, zz, L, nn, w) in list(enumerate(((.235, .150, .95, .330, 5, .056), (.180, .225, .95, .350, 6, .060), (.090, .268, .92, .330, 7, .060), (-.020, .280, .90, .280, 7, .058), (-.125, .245, .90, .230, 7, .054))))[5 - filas_:]:
        for i in range(nn):
            t = (i + (.25 if j % 2 else .5))/nn; d = polar(108 + 144*t); D = gi(*d); u, v = (CLARO[0], PERLA[0], CLARO[1], CLARO[2], PERLA[2])[(i*2 + j) % 5]
            mata(m, pe, q(d[0]*r, y, -.040 + d[2]*r*zz), uni(D*.9 + Y*(.40 - .14*j)), uni(D*(.40 - .04*j) - Y + gi((t - .5)*-.5, 0, 0) + vi*1.6), uni(D + Y*.7), L*k*az.uniform(.90, 1.10), w, u, v, az, (-.02, .030 + .008*(4 - j)))

def jopo(m, E, vi=V(0, 0, 0), k=1.0):
    """El jopo del Maine Coon, peinado para el otro lado: nace en la frente, se levanta y se va hacia atrás y hacia el ojo azul. Lleva un mechón de plata: la mancha de los gatitos blancos, que a él no se le borró."""
    m.pieza('Copete', (0, 0, 0)); az = random.Random(8); q = lambda x, y, z: E.mundo('Cabeza', CAB(x, y, z)); gi = lambda *x: E.giro('Cabeza', V(*x))
    #                       z     n   dx    L     w     arranca hacia         termina hacia
    for j, (z, n, dx, L, w, d0, d1) in enumerate(((.172, 3, .050, .190, .037, (-.22, .80, .60), (-.95, -.05, .50)), (.122, 4, .052, .270, .045, (-.16, 1.0, .34), (-.90, .10, -.30)), (.062, 5, .052, .310, .049, (-.10, .95, .05), (-.62, .00, -.85)), (-.005, 5, .056, .300, .053, (-.06, .70, -.45), (-.34, -.30, -1)),
                                                  (-.060, 5, .060, .300, .056, (-.04, .40, -.80), (-.18, -.55, -1)), (-.115, 6, .056, .300, .057, (0, .16, -1), (-.06, -.80, -.85)), (-.160, 6, .060, .300, .058, (0, .00, -1), (0, -.95, -.70)), (-.200, 6, .062, .300, .058, (0, -.20, -1), (0, -1, -.55)), (-.250, 5, .070, .270, .057, (0, -.45, -.90), (0, -1, -.30)))):
        if k < 1 and j > 2: break
        if j == 0: continue                                                                                          # caían sobre la frente y de frente se veían como una mancha negra
        for i in range(n):
            x = (i - (n - 1)/2)*dx + az.uniform(-.006, .006) + (.022 if j < 3 else 0); u = x/.13; y = .262 - 1.05*x*x - (.45*max(0, abs(z) - .06) if z > -.15 else .040 + 1.0*(-.15 - z)); a, b = PLATA if (j, i) in ((1, 2), (2, 3)) else ((W3, W0), (W2, W0), (W3, W1))[(i + j) % 3] if j < 3 else (W5, W1) if (i*2 + j) % 5 == 0 else CLARO[(i + j) % 3]
            e0 = V(u*.36 + d0[0], d0[1]*(1 if k >= 1 else .40), d0[2] + (.35 if k < 1 else 0)); e1 = V(u*.30 + d1[0], d1[1] - (.35 if k < 1 else 0), d1[2]); guedeja(m, q(x, y - .014, z), gi(*e0), uni(gi(*e1) + vi*.8), uni(gi(x*2.0, 1, .15)), L*(.62 if k < 1 else 1)*az.uniform(.90, 1.12)*(1 - .14*abs(u)), w, w*.56, a, b, ese=.30, jit_p=.05)

def cola(m, pts, vi=V(0, 0, 0), k=1.0, cae=1.0):
    """La cola: el plumero más grande de todos los gatos. Las mismas hojas de la cola del Maine Coon, más largas, en vueltas claras y en sombra."""
    m.pieza('Cola', (0, 0, 0)); az = random.Random(31); K = 27; X_ = spl(pts, K); rr = lambda u: float(np.interp(u, (0, .08, .22, .45, .70, .88, 1), (.046, .060, .086, .108, .106, .076, .026))); N = Z; M = []
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); S, N = marco(d, N); M.append((x, d, S, N))
    osc = lambda u: u < .94 and (u*8.4) % 1 > .52
    m.loft([ovalo(x, S, N_, rr(i/K)*.84, rr(i/K)*.84, n=9, p=2.1, fase=.5) for i, (x, d, S, N_) in enumerate(M)], lambda u, q, c, n: W3, jit=.04)
    for i in range(1, K + 1):
        x, d, S, N_ = M[i]; u = i/K; r = rr(u); n = 8 if u < .2 else 12; L = float(np.interp(u, (0, .10, .24, .50, .82, 1), (.110, .170, .260, .330, .330, .280))); o = osc(u + .02)
        for h in range(n):
            t = 2*math.pi*(h + (.5 if i % 2 else 0))/n; e = S*math.cos(t) + N_*math.sin(t); a, b = (((W3, W1), (W4, W1), (W3, W1)) if o else ((W2, W0), (W2, W0), (W3, W0)))[(h + i) % 3]
            guedeja(m, x + e*r*.55 - d*.02, uni(d*.60 + e*.95), uni(d*1.0 + e*.50 + vi*.8 - Y*.14*cae), e, L*k*az.uniform(.88, 1.12), .047*(.86 + .40*r/.108), .025, a, b, ese=.18)
    x, d, S, N_ = M[-1]; [guedeja(m, x + (S*a + N_*b)*.02, uni(d + (S*a + N_*b)*.4), uni(d + (S*a + N_*b)*.12 + vi*.5), S*a + N_*b + Z*.01, .32*k, .044, .022, W3, W0) for a, b in ((1, 0), (-.5, .8), (-.5, -.8), (0, 0))]

CAB = None                                                    # el lugar en la cabeza, en las medidas del cráneo: lo pone angora.py
