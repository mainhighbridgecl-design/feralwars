"""Lo que lleva puesto el Lobo Feroz: la caperuza roja con su capa de tela, el lazo, el cinto de la nariz de chancho y el disfraz de oveja amarrado a la cintura.

La capucha tiene dos agujeros cosidos para las orejas y la capa un tajo para la cola: se la mandó a hacer a su medida. En la espalda, bordada, la luna llena
con un lobo que aúlla. Capucha puesta = anda disfrazado; capucha atrás (CapuchaBaja) = se acabó el cuento.
"""
import math, os, random
import numpy as np
from lobo_feroz import *
from placas import superficie, linea, franja, region, ribete, bisel

AQUI = os.path.dirname(os.path.abspath(__file__))
HILO = rgb('#f6e3c0')


# ------------------------------------------------------------------------------ ayudas
def remiendo(m, piezas, o, d, w, h, ang, col, hilo=HILO, nu=5, nv=4, alza=.005, grosor=.007, arriba=Y, puntada=.050):
    """Parche amoldado a lo que haya debajo: tira rayos desde o hacia d y cose los bordes. col: color o función (u, v, centro, normal)."""
    S_, N_ = marco(uni(d), arriba); R = eje_giro(uni(d), math.radians(ang)); s, u = R @ S_, R @ N_; o = np.asarray(o, float); az = m.az
    G_ = [[o + s*w*(2*i/nu - 1)*(1 + .08*az.uniform(-1, 1)) + u*h*(2*j/nv - 1)*(1 + .08*az.uniform(-1, 1)) for i in range(nu + 1)] for j in range(nv + 1)]
    Q = m.pegar(piezas, [p for f in G_ for p in f], [uni(d)]*((nu + 1)*(nv + 1)))
    if any(q is None for q in Q): return False
    M_ = [[(Q[j*(nu + 1) + i][0] + Q[j*(nu + 1) + i][1]*alza, Q[j*(nu + 1) + i][1]) for i in range(nu + 1)] for j in range(nv + 1)]; tela(m, M_, grosor, col, jit=.03); B = [M_[0][i] for i in range(nu + 1)] + [M_[j][nu] for j in range(1, nv + 1)] + [M_[nv][i] for i in range(nu - 1, -1, -1)] + [M_[j][0] for j in range(nv - 1, 0, -1)]; ce = np.mean([p for p, _ in B], 0); L = 0
    for (p, n), (q, n2) in zip(B, B[1:] + B[:1]):
        k = max(1, int(np.linalg.norm(q - p)/puntada + .5))
        for i in range(k): t = (i + .5)/k; c = mz(p, q, t); nn = uni(mz(n, n2, t)); costura(m, [(c + nn*(grosor + .001), nn, (ce - c) + (q - p)*.25*az.uniform(-1, 1))], .0150, .0045, hilo)
    return True
def cuadros(a, b, nu, nv): return lambda u, v, c, n: a if (int(u*nv - 1e-6) + int(v*nu - 1e-6)) % 2 else b
def tira(m, P, N, w, col, grosor=.010, mat='Pelo', valle=0.0, jit=.03):
    """Cinta de tela por una línea de puntos: N, hacia dónde mira en cada uno; w: medio ancho (número o lista); valle: canaleta al medio."""
    M_ = []
    for i, p in enumerate(P):
        p = np.asarray(p, float); d = uni(np.asarray(P[min(i + 1, len(P) - 1)], float) - np.asarray(P[max(i - 1, 0)], float)); n = np.asarray(N[i] if isinstance(N, list) else N, float); n = uni(n - d*np.dot(n, d)); s = np.cross(n, d); a = w[i] if isinstance(w, (list, tuple)) else w; M_.append([(p + s*a*x - n*valle*a*(1 - x*x), n) for x in (-1, -.4, .4, 1)])
    tela(m, M_, grosor, col, mat, jit)


# ------------------------------------------------------------------------------ la capucha, en medidas de la cabeza antes de agrandarla
#      ángulo desde arriba: borde de la cara, lo más ancho y la costura de atrás
RIM = [(0, (0, .350, .170)), (30, (.158, .290, .135)), (60, (.288, .200, .050)), (90, (.340, .050, -.030)), (120, (.342, -.115, -.055)), (150, (.304, -.262, -.010)), (180, (.190, -.400, .090))]
BUL = [(0, (0, .430, -.120)), (30, (.185, .365, -.130)), (60, (.325, .235, -.160)), (90, (.388, .045, -.190)), (120, (.396, -.140, -.190)), (150, (.372, -.300, -.150)), (180, (.300, -.445, -.050))]
ESP = [(0, (0, .400, -.440)), (30, (0, .270, -.500)), (60, (0, .130, -.500)), (90, (0, .030, -.465)), (120, (0, -.110, -.425)), (150, (0, -.275, -.390)), (180, (0, -.430, -.370))]
def p_cap(a, s):
    sg = 1 if a >= 0 else -1; A = min(180, abs(a)); R, B, S_ = (curva([(q, V(*x)) for q, x in L], A) for L in (RIM, BUL, ESP)); R[0] *= min(1, A/8 + .0) if A < 8 else 1
    if s < .40: w = s/.40*math.pi/2; P = R + (B - R)*V(math.sin(w), math.sin(w), 1 - math.cos(w))
    else: w = min(1, (s - .40)/.60)*math.pi/2; C = V(0, B[1], B[2]); P = C + V(B[0], 0, 0)*math.cos(w) + (S_ - C)*math.sin(w)
    k = math.sin(math.pi*min(1, max(0, s))); c = P - V(0, -.02, -.15); f = .014*math.sin(A*.105 + s*9.0 + sg*.8)*k*suave(A/50) + .012*math.sin(s*19 + A*.03)*k*suave((s - .45)/.3)      # pliegues
    return HC + (P + uni(c)*f)*V(sg, 1, 1)
f_cap = superficie(p_cap, HC + V(0, -.02, -.15), eu=.5, ev=4e-3)

def caperuza(m):
    az = random.Random(41); m.pieza('CapuchaC', h_(0, -.330, -.180), 'Cuello'); m.pieza('Capucha', h_(0, -.200, -.300), 'Cabeza')
    A = np.linspace(-180, 180, 41); S_ = (0, .045, .11, .19, .28, .38, .48, .58, .68, .78, .87, .94, 1.0); o_ = HC + V(0, -.02, -.12)
    def col(u, v, c, n):
        if np.dot(n, c - o_) < 0: return mz(R3, R4, .35 + .5*u)                                                         # por dentro, casi negra
        a = abs(v*360 - 180); k = math.sin(a*.105 + u*9.0 + (.8 if v > .5 else -.8)); return mz(mz(R2, R1, .5 + .45*n[1]), R3, .30*max(0, -k)) if u > .06 else R1
    tela(m, [[f_cap(a, s) for a in A] for s in S_], .014, col, jit=.035)
    # borde enrollado, más claro, con su puntada
    B = [f_cap(a, 0.0) for a in np.linspace(-180, 180, 37)]; m.tubo([p + n*.006 for p, n in B], [.013] + [.0195]*35 + [.013], lambda u, k, c, n: R0 if k % 2 else R1, n=6, arriba=(0, 0, 1), jit=.03)
    costura(m, [(p + n*.015, n, f_cap(a + 3, .085)[0] - p) for a in np.linspace(-172, 172, 34) for p, n in (f_cap(a, .085),)], .0155, .0050, HILO)
    # la costura del medio, de la frente a la punta
    m.tubo([f_cap(.01, s)[0] + f_cap(.01, s)[1]*.012 for s in np.linspace(.05, .97, 12)], [.009]*12, R3, n=5, jit=.02)
    for s in np.linspace(.12, .90, 9): p, n = f_cap(.01, s); costura(m, [(p + n*.020, n, X)], .0220, .0050, HILO)
    # los agujeros de las orejas, con el borde cosido
    for sg in (1, -1):
        L = []
        for i in range(17): t = 2*math.pi*i/16; L.append(m.pegar(['Capucha'], [h_(sg*.212 + .118*math.cos(t), .90, -.062 + .062*math.sin(t))], [V(0, -1, 0)])[0])
        if all(q is not None for q in L):
            m.tubo([p + n*.010 for p, n in L], [.0165]*17, lambda u, k, c, n: R0 if k % 2 else R1, n=6, arriba=(0, 1, 0), jit=.03); ce = np.mean([p for p, _ in L[:-1]], 0)
            for i in range(0, 16, 2): p, n = L[i]; d = uni(p - ce); costura(m, [(p + d*.024 + n*.010, n, d)], .0170, .0048, HILO)
    # un remiendo de mantel y un corazón
    remiendo(m, ['Capucha'], h_(1.0, .020, -.270), V(-1, -.06, .20), .072, .060, 14, cuadros(rgb('#fdf3dc'), rgb('#3f8f5a'), 5, 4), nu=5, nv=4)
    remiendo(m, ['Capucha'], h_(-1.0, .100, -.200), V(1, -.20, .10), .052, .044, -20, lambda u, v, c, n: rgb('#e8a02e') if int(v*5) % 2 else rgb('#f4bd4a'), nu=5, nv=3)
    m.blandas['Capucha'] = lambda P: (['Capucha', 'CapuchaC'], np.stack([1 - (w := np.clip((2.190 - P[:, 1])/.330, 0, 1)**1.3*.85), w], 1))
    # la punta: larga, se va para atrás y cuelga
    Q = [((0, .320, -.320), .165), ((0, .368, -.430), .128), ((0, .388, -.530), .098), ((.004, .372, -.620), .074), ((.012, .322, -.692), .056), ((.022, .246, -.738), .042), ((.032, .160, -.760), .029), ((.040, .070, -.762), .010)]
    co = lambda u, k, c, n: mz(mz(R2, R1, .5 + .45*n[1]), R3, .35*(k % 3 == 0)); m.pieza('PuntaCap', h_(*Q[1][0]), 'Capucha'); m.tubo([h_(*p) for p, _ in Q[:5]], [r for _, r in Q[:5]], co, n=9, arriba=(0, 1, 0), jit=.04, jit_p=.02)
    m.pieza('PuntaCap2', h_(*Q[4][0]), 'PuntaCap'); m.tubo([h_(*p) for p, _ in Q[4:]], [r for _, r in Q[4:]], co, n=9, arriba=(0, 1, 0), jit=.04, jit_p=.02)
    for a in range(5): e = V(math.cos(a*1.26), 0, math.sin(a*1.26)); m.mechon(h_(.039, .085, -.762) + e*.006, uni(-Y + e*.35), .085 + .02*(a % 2), .012, .006, R1, R2, arriba=e, quilla=1.0, perfil=((0, 1), (.6, .7), (1, 0)))              # deshilachada

def capucha_baja(m):
    """La capucha echada hacia atrás: tres vueltas de tela alrededor del cuello y la punta sobre la espalda."""
    m.pieza('CapuchaBaja', (0, 2.060, -.240), 'Pecho', .002)
    for k, (r0, r1, y, dz, ex) in enumerate(((.115, .085, 2.115, .00, 1.0), (.100, .070, 2.190, .055, .90), (.075, .050, 2.250, .105, .78))):
        S_ = []
        for i, g in enumerate(np.linspace(38, 322, 25)):
            d = polar(g); c = (1 - math.cos(math.radians(g)))/2; e = min(1, min(g - 38, 322 - g)/36 + .25); w = 1 + .13*math.sin(i*1.9 + k); C = V(d[0]*.400*ex, y - .06*(1 - c) + .015*math.sin(i*1.3 + k*2), .030 + dz + d[2]*(.330 if d[2] > 0 else .390)*ex); rr = mz(r1, r0, c)*e*w; t = uni(np.cross(Y, d)); S_.append(ovalo(C, d, Y, rr*1.15, rr*.90, n=9, p=2.2, fase=.5))
        m.loft(S_, lambda u, q, c, n: mz(mz(R3, R1, .5 + .5*n[1]), R4, .35*(n[1] < -.3)), jit=.05)
    Q = [((0, 2.120, -.400), .150), ((0, 2.060, -.480), .140), ((.010, 1.960, -.520), .110), ((.020, 1.840, -.530), .076), ((.030, 1.730, -.525), .046), ((.034, 1.650, -.515), .016)]; m.tubo([V(*p) for p, _ in Q], [r for _, r in Q], lambda u, k, c, n: mz(mz(R2, R1, .5 + .45*n[1]), R3, .4*(k % 2)), n=9, arriba=(0, 0, -1), jit=.05)

def esclavina(m):
    """El cuello de la capa: un volado sobre los hombros que tapa de dónde cuelga."""
    m.pieza('Esclavina', (0, 2.060, .000), 'Pecho'); GO = [(30, 1.870), (55, 2.000), (80, 2.118), (100, 2.128), (125, 2.085), (155, 1.995), (180, 1.965)]; n_ = 46
    def f(g, s):
        s = min(1.0, max(0.0, s)); a = g if g <= 180 else 360 - g; d = polar(g); I_ = V(d[0]*.245, 2.185 - .035*(d[2] > 0)*d[2], .075 + d[2]*.215); O_ = V(d[0]*.500, curva(GO, a), .010 + d[2]*(.430 if d[2] > 0 else .455)); w = math.sin(math.radians(g)*17); return mz(I_, O_, s) + V(0, .055*math.sin(math.pi*s**.8), 0) + d*(.020*w*s) + V(0, -.016*(w > 0)*s**3, 0)
    ff = superficie(lambda g, s: f(g, s), V(0, 1.90, .02), eu=.5, ev=.01); G = np.linspace(30, 330, n_); M_ = [[ff(g, s) for g in G] for s in (0, .2, .42, .64, .84, 1.0)]
    tela(m, M_, .013, lambda u, v, c, n: R4 if n[1] < -.15 else mz(R2, R1, .35 + .45*math.sin(math.radians(30 + 300*v)*17)) if u < .84 else mz(R1, R0, .4), jit=.035)
    costura(m, [(p + n*.015, n, ff(g + 2, .80)[0] - p) for g in np.linspace(36, 324, 40) for p, n in (ff(g, .80),)], .0150, .0048, HILO)

def lazo(m):
    """El lazo rojo del pecho, enorme, con las puntas mordidas."""
    c = V(.045, 1.800, .520); m.pieza('Mono', c, 'Pecho'); n = uni(V(.05, .05, 1)); az = random.Random(3); co = lambda u, v, cc, nn: mz(R1, R0, .5 + .5*nn[1]) if .16 < v < .84 else R2
    bola(m, c + n*.012, (.046, .054, .040), lambda u, k, cc, nn: mz(R1, R0, .5 + .5*nn[1]), n=8, eje=Y, jit=.05)
    for x in (-.018, .018): m.tubo([c + V(x, y, .036 - abs(y)*.35) for y in (-.045, 0, .045)], [.006, .008, .006], R3, n=4)
    for sg, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Mono' + l, c, 'Mono'); P, W_ = [], []; T = uni(V(sg, .24 if sg > 0 else .14, .02)); LL = .270 if sg > 0 else .250
        for t in np.linspace(0, 1, 13): a = 2*math.pi*t; r = math.sin(math.pi*t)**.85; P.append(c + T*LL*r*(1.0) + n*(.056*math.sin(a)*r + .012) + Y*(-.020*r)); W_.append(.030 + .072*r)
        N_ = [uni(np.cross(uni(P[min(i + 1, 12)] - P[max(i - 1, 0)]), np.cross(n, T)*sg)) for i in range(13)]; N_ = [q if np.dot(q, P[i] - (c + T*LL*.55)) > 0 else -q for i, q in enumerate(N_)]; tira(m, P, N_, W_, co, grosor=.010, valle=.20)
    for i, (sg, L, a) in enumerate(((1, .270, .34), (-1, .230, -.40))):
        d = uni(V(a, -1, .14)); p1 = c + d*L*.5 + n*.012; m.pieza(f'Cinta{i}a', c, 'Mono'); tira(m, [c + d*L*t + n*(.020 + .018*math.sin(t*5)) for t in (0, .14, .28, .42, .54)], n, [.026, .040, .050, .055, .057], co, grosor=.009); m.pieza(f'Cinta{i}b', p1, f'Cinta{i}a'); q = lambda t: c + d*L*t + n*(.020 + .018*math.sin(t*5)); s = np.cross(n, d)
        tira(m, [q(.48), q(.62), q(.76), q(.88)], n, [.056, .059, .061, .062], co, grosor=.009)
        for k in range(4): x = -.75 + .5*k; e = q(.87) + s*x*.062; m.mechon(e, uni(d + s*x*.15), L*(.16 + .05*(k % 2)), .0165, .0055, R1, R2, arriba=n, quilla=1.0, perfil=((0, 1), (.6, .7), (1, 0)))              # deshilachada
    for sg in (1, -1): tira(m, [V(sg*.270, 1.990, .350), V(sg*.175, 1.920, .440), V(.045 + sg*.070, 1.850, .500), c], [uni(V(sg*.4, .3, 1))]*4, [.030, .032, .030, .024], co, grosor=.010)


# ------------------------------------------------------------------------------ la capa: paño de verdad, con la luna bordada y un tajo para la cola
FC_, CC_, CORTE = 13, 14, (7, 6); LARGO_C = 1.560; CAPA = {}; FHC, CHC = (0, 2, 4, 6, 8, 10, 12), (0, 2, 4, 6, 7, 9, 11, 13)
U_C = [i/12 for i in range(7)] + [i/12 for i in range(6, 13)]                                                           # a lo ancho: la 6 y la 7 son la misma en el medio
def agarre_capa(): return np.array([V(.375*math.cos(math.pi*u), 2.090 - .050*math.sin(math.pi*u), -.190 - .200*math.sin(math.pi*u)) + V(math.cos(math.pi*u), 0, -math.sin(math.pi*u))*.016*math.cos(u*2*math.pi*6) for u in U_C])
def plano_capa(): return [[((u - .5)*(1.16 + .74*(f/(FC_ - 1))**.9), -LARGO_C*f/(FC_ - 1)) for u in U_C] for f in range(FC_)]
def choques_capa(P, W, pos):
    """Lo que la capa no puede atravesar: espalda, caderas con el disfraz amarrado, hombros, brazos, patas y el comienzo de la cola."""
    T, t0, K, k0 = W['Torso'], pos['Torso'], W['Cadera'], pos['Cadera']; a = lambda R, x, pv, c: x + R @ (np.asarray(c, float) - pv); Q = [elipsoide(a(T, t0, P['Torso'], V(0, 1.780, -.010)), T, V(.480, .400, .390)), elipsoide(a(T, t0, P['Torso'], V(0, 1.460, -.010)), T, V(.390, .320, .335)), elipsoide(a(K, k0, P['Cadera'], V(0, 1.190, -.030)), K, V(.430, .200, .400)), elipsoide(a(K, k0, P['Cadera'], V(0, 1.060, -.050)), K, V(.360, .200, .330))]
    if 'Cola0' in W: Q.append(capsula(pos['Cola0'], pos['Cola2'], .150, .175)); Q.append(capsula(pos['Cola2'], pos['Cola4'], .170, .140))
    for l, sg in (('D', 1), ('I', -1)):
        Q.append(capsula(a(T, t0, P['Torso'], V(sg*.230, 1.930, .000)), a(T, t0, P['Torso'], V(sg*.520, 1.930, .000)), .200, .195))
        if 'Brazo' + l in W: Q.append(capsula(pos['Brazo' + l], pos['Antebrazo' + l], .185, .140)); Q.append(capsula(pos['Antebrazo' + l], pos['Mano' + l], .145, .100))
        if 'Muslo' + l in W: Q.append(capsula(pos['Muslo' + l], pos['Canilla' + l], .220, .150)); Q.append(capsula(pos['Canilla' + l], pos['Pie' + l], .150, .105))
    return Q
def molde_capa(m):
    import tempfile, hashlib
    P = {n: m.piezas[n]['pivote'] for n in m.orden}; I_ = np.eye(3); W = {n: I_ for n in P if n[:-1] not in ('Brazo',)}; ag = agarre_capa(); cl = hashlib.md5(repr((ag.round(4).tolist(), plano_capa(), LARGO_C, CORTE, open(os.path.join(AQUI, 'pano.py')).read(), 9)).encode()).hexdigest()[:12]; f = os.path.join(tempfile.gettempdir(), f'capa_lobo_{cl}.npy')
    p = Pano(plano_capa(), gravedad=9.8, aire=2.2, doblez=.10, roce=.30, corte=CORTE)
    if os.path.exists(f): x = np.load(f)
    else:
        k = [[ag[c] + V(0, -LARGO_C*q/(FC_ - 1)*.94, -.05*min(1, q) - .22*q/(FC_ - 1)) + V((U_C[c] - .5)*.75*q/(FC_ - 1), 0, 0) + V((c >= 7)*.03 - (c < 7)*.03, 0, 0)*(q >= CORTE[1] and c in (6, 7)) for c in range(CC_)] for q in range(FC_)]; p.poner(np.array(k)); ch = choques_capa(P, W, P)
        for i in range(1200): p.paso(ag, ch, 1/240, V(.10*math.sin(i*.011), 0, -.5 if i < 500 else .10))
        x = p.x.reshape(FC_, CC_, 3).astype(float).copy(); np.save(f, x)
    p.poner(x); return x, p.marcos(FHC, CHC)
def malla_fina(x):
    """La grilla de la tela afinada, cada mitad por su lado; devuelve f(u, v) -> punto, con u de 0 a 1 (medio en .5) y v de 0 a 1."""
    from scipy.interpolate import RectBivariateSpline as RB
    v = np.linspace(0, 1, FC_); A = [RB(v, np.linspace(0, .5, 7), x[:, :7, i], kx=3, ky=3, s=0) for i in range(3)]; B = [RB(v, np.linspace(.5, 1, 7), x[:, 7:, i], kx=3, ky=3, s=0) for i in range(3)]
    return lambda u, w: np.array([float(q(w, u)[0, 0]) for q in (A if u <= .5 else B)])

LOBO_AULLA = [(-.75, -1.2), (-.78, -.72), (-.60, -.62), (-.74, -.38), (-.54, -.30), (-.64, -.06), (-.44, -.02), (-.52, .16), (-.76, .46), (-.40, .38), (-.24, .40), (-.06, .46), (.04, .56), (.22, .84), (.30, .97), (.42, .98), (.46, .88), (.36, .74), (.24, .50), (.14, .30), (.30, .40), (.48, .58), (.56, .54), (.54, .44), (.40, .24), (.30, .10), (.30, -.10), (.42, -.22), (.32, -.34), (.50, -.50), (.40, -.62), (.62, -.82), (.66, -1.2)]
def capa(m):
    from shapely.geometry import Polygon, Point
    placa_ = placas.placa; x, M0 = molde_capa(m); pt = malla_fina(x); CAPA['malla'], CAPA['marcos'] = x, M0; ag = agarre_capa()
    def g0(u, v):
        v_ = min(.9995, max(.0005, v)); u_ = min(.9995, max(.0005, u)); e = 2e-3; lim = (lambda q: min(.4999, q)) if u_ <= .5 else (lambda q: max(.5001, q)); a = pt(u_, v_); du = pt(lim(u_ + e) if u_ <= .5 else min(1, u_ + e), v_) - pt(max(0, u_ - e) if u_ <= .5 else lim(u_ - e), v_); dv = pt(u_, min(1, v_ + e)) - pt(u_, max(0, v_ - e)); return a, uni(np.cross(dv, du))
    q, nq = g0(.3, .3); vo = 1 if np.dot(nq, q - V(0, q[1], 0)) > 0 else -1; memo = {}
    def pliegue(u, v): w = u + .012*math.sin(v*5 + 1.2) + .012*math.sin(u*17)*v; h = .74*math.cos(2*math.pi*7.0*w + .6) + .26*math.cos(2*math.pi*12.0*w + 2.0 + 1.6*v); return math.copysign(abs(h)**.80, h)          # siete pliegues hondos, ninguno igual al otro
    def g1(u, v):
        k = (round(u, 5), round(v, 5))
        if k not in memo: a, n = g0(u, v); lu = math.hypot((u - .5)*1.55, (v - .235)*LARGO_C); memo[k] = a + n*vo*(.008 + .036*suave(v*1.25))*(pliegue(u, v)*(1 - .75*gau(lu, 0, .30)) + .75)          # donde va la luna, más lisa
        return memo[k]
    def f(u, v):
        e = 6e-3; iz = u <= .5; u0, u1 = (max(0, u - e), min(.5, u + e)) if iz else (max(.50001, u - e), min(1, u + e)); v0, v1 = max(0, v - e), min(1, v + e); n = uni(np.cross(g1(u, v1) - g1(u, v0), g1(u1, v) - g1(u0, v)))*vo; return g1(u, v), n
    m.pieza('Capa', ag[3], 'Pecho'); m.pieza('CapaI', ag[-4], 'Pecho'); ES = (1.40, LARGO_C); fi = f; f = lambda u, v: fi(u, v) if f.iz else fi(max(u, .50001), v); f.iz = True
    def placa(m, f_, borde, huecos=(), **k):                                                                           # lo que cruza el medio se reparte entre las dos
        R_ = region(borde, huecos)
        for n, a, b, iz in (('Capa', -.01, .5, True), ('CapaI', .5, 1.01, False)):
            q = R_.intersection(region([(a, -.01), (b, -.01), (b, 1.01), (a, 1.01)]))
            for z in ([q] if q.geom_type == 'Polygon' else getattr(q, 'geoms', [])):
                if z.geom_type == 'Polygon' and z.area > 1e-9: m.en(n); f.iz = iz; placa_(m, f, z, **k)
        m.en('Capa'); f.iz = True
    # el ruedo: gastado, con jirones y tres mordiscos de verdad
    def mordisco(u, r, n=9): return [(u + (r + (.012 if i % 2 else 0))*math.cos(math.pi + math.pi*i/(n - 1))/ES[0]*-1, 1.0 - (r + (.012 if i % 2 else 0))*math.sin(math.pi*i/(n - 1))/ES[1]*1.15) for i in range(n)]
    hem = [(0, .930), (.030, .975), (.062, .945), (.085, .985), *sorted(mordisco(.155, .080)), (.232, .990), (.262, .955), (.290, .995), (.335, .965), (.362, .990), (.395, .940), (.420, .985), (.455, .960), (.4915, .985)]; hem2 = [(.5085, .955), (.545, .990), *sorted(mordisco(.610, .070)), (.675, .990), (.705, .950), (.735, .985), (.790, .960), *sorted(mordisco(.860, .060)), (.930, .985), (.965, .945), (1, .965)]
    v0 = (CORTE[1] - .55)/(FC_ - 1); BO = [(0, 0), *hem, (.4915, v0 + .02), (.5, v0), (.5085, v0 + .02), *hem2, (1, 0)]; HU = [[(.300 + .014*math.cos(a), .700 + .016*math.sin(a)) for a in np.linspace(0, 2*math.pi, 8)[:-1]], [(.735 + .010*math.cos(a), .610 + .013*math.sin(a)) for a in np.linspace(.3, 2*math.pi + .3, 7)[:-1]], [(.765 + .006*math.cos(a), .655 + .008*math.sin(a)) for a in np.linspace(.3, 2*math.pi + .3, 6)[:-1]]]
    def col(u, v, p, n, d): k = pliegue(u, v)*.5 + .5; c = mz(R4, R3, k/.30) if k < .30 else mz(R3, R2, (k - .30)/.28) if k < .58 else mz(R2, R1, (k - .58)/.42); c = mz(c, R3, .30*suave((v - .60)/.4)); return mz(c, rgb('#8a5a4c'), .45*suave((v - .90)/.10))
    placa(m, f, BO, HU, du=1/50, dv=1/26, grosor=.015, col=col, mat='Pelo', dentro=lambda u, v, p, n, d: mz(R4, R3, .30 + .5*(.5 - .5*pliegue(u, v))), canto=R2, jit=.030)
    k = dict(du=1/42, dv=1/40, grosor=.006, esc=ES, cara_interior=False)
    # la luna llena bordada, con sus manchas, y el lobo que aúlla
    cu, cv, RL = .5, .232, .262; e2 = lambda x, y: (cu + x/ES[0], cv - y/ES[1]); cir = lambda r, n=40, x=0, y=0, w=0: [e2(x + (r + w*(i % 2))*math.sin(2*math.pi*i/n), y + (r + w*(i % 2))*math.cos(2*math.pi*i/n)) for i in range(n)]
    placa(m, f, region(cir(RL)), alza=.0085, col=lambda u, v, p, n, d: mz(rgb('#fff4cf'), rgb('#f0d48c'), min(1, max(0, .5 + (u - cu)*2.2 - (v - cv)*-1.2))), **k)
    for r, x, y in ((.052, -.135, .115), (.034, .150, .080), (.028, -.180, -.020), (.022, .185, -.050), (.020, -.050, .195), (.026, .110, .185)): placa(m, f, region(cir(r, 12, x, y)), alza=.0115, col=rgb('#dcb96c'), **{**k, 'grosor': .004})
    lo = Polygon([(a*RL*.98, b*RL*.98 - .010) for a, b in LOBO_AULLA]).buffer(0).intersection(Point(0, 0).buffer(RL - .008)); lo = max(lo.geoms, key=lambda g: g.area) if lo.geom_type != 'Polygon' else lo; placa(m, f, region([e2(a, b) for a, b in lo.exterior.coords[:-1]]), alza=.0130, col=lambda u, v, p, n, d: mz(F6, F5, min(1, max(0, .3 + (cv - v)*2))), **{**k, 'du': 1/70, 'dv': 1/70})
    placa(m, f, region([e2(a, b) for a, b in ((-.060, .092), (-.034, .108), (-.010, .106), (-.028, .092))]), alza=.0170, col=rgb('#ffcf4a'), **{**k, 'du': .02, 'dv': .02, 'grosor': .004})                                      # el ojo
    placa(m, f, region(cir(RL + .020), [cir(RL + .003)]), alza=.0090, col=O2, **{**k, 'mat': 'Metal'})
    for i in range(26):
        a = 2*math.pi*i/26; q, n = f(*e2(math.sin(a)*(RL + .040), math.cos(a)*(RL + .040))); f.iz = math.sin(a) <= 0; m.en('Capa' if math.sin(a) <= 0 else 'CapaI'); z, _ = f(*e2(math.sin(a)*(RL + .055), math.cos(a)*(RL + .055))); costura(m, [(q + n*.010, n, z - q)], .0130, .0052, HILO)
    f.iz = True; m.en('Capa')
    for i in range(15):                                                                                                # la costura del medio: une las dos mitades hasta donde empieza el tajo
        v = .045 + (v0 - .070)*i/14; q, n = f(.4995, v); z, _ = f(.480, v + .004*(-1)**i); costura(m, [(q + n*(.020 if abs(v - cv)*ES[1] < RL else .008), n, z - q)], .0260, .0052, HILO)
    # cenefa: una fila de pinos bordados, como el bosque del cuento
    for a, b in ((.020, .480), (.520, .980)):
        n_ = 9; W_ = (b - a)/n_
        for i in range(n_):
            u0 = a + W_*(i + .5); h = .092 if i % 2 else .070; y1 = .872
            for j, (yy, ww) in enumerate(((0, .020), (.30, .016), (.58, .0115))): placa(m, f, region([(u0 - ww, y1 - h*yy), (u0 + ww, y1 - h*yy), (u0, y1 - h*(yy + .46))], HU), alza=.0085 + .002*j, col=(rgb('#f1d79a'), rgb('#e6bf6a'), rgb('#f7e6bb'))[j], **{**k, 'du': .02, 'dv': .03})
            placa(m, f, region([(u0 - .0035, y1 + .014), (u0 + .0035, y1 + .014), (u0 + .0035, y1), (u0 - .0035, y1)], HU), alza=.0085, col=rgb('#c99a4a'), **{**k, 'du': .02, 'dv': .03})
        placa(m, f, region(franja([(a, .894), (b, .894)], .011, esc=ES), HU), alza=.0085, col=lambda u, v, p, n, d: O1 if int(u*70) % 3 else O2, **{**k, 'mat': 'Metal'}); placa(m, f, region(franja([(a, .764), (b, .764)], .008, esc=ES), HU), alza=.0085, col=O2, **{**k, 'mat': 'Metal'})
    # remiendos cosidos a mano
    for rm, c0, c1, du, dv in (([(.655, .465), (.760, .450), (.772, .555), (.664, .568)], rgb('#fdf3dc'), rgb('#3f8f5a'), .0180, .0172), ([(.175, .520), (.262, .508), (.268, .592), (.182, .600)], rgb('#f4bd4a'), rgb('#e0932a'), .0145, .2)):
        ce = np.mean(rm, 0); placa(m, f, rm, du=du, dv=dv, grosor=.007, alza=.0100, col=lambda u, v, p, n, d: (c0 if (int(u/du) + int(v/dv)) % 2 else c1), mat='Pelo', esc=ES, cara_interior=False, jit=.03); iz = ce[0] <= .5; f.iz = iz; m.en('Capa' if iz else 'CapaI')
        for a, b in zip(rm, rm[1:] + rm[:1]):
            for i in range(7): t_ = (i + .5)/7; uv = V(mz(a[0], b[0], t_), mz(a[1], b[1], t_), 0); q, n = f(uv[0], uv[1]); z, _ = f(mz(uv[0], ce[0], .12), mz(uv[1], ce[1], .12)); costura(m, [(q + n*.018, n, z - q)], .0150, .0048, HILO)
    f.iz = True; m.en('Capa')
    B = [f'Capa{q}_{c}' for q in FHC for c in CHC]
    for (q, c), (p, R_) in M0.items(): m.pieza(f'Capa{q}_{c}', p, 'Pecho')
    def pesos(P_, iz, B=B):
        from scipy.spatial import cKDTree
        k_ = 'arbol' + str(iz)
        if k_ not in CAPA: G = [(u, v) for v in np.linspace(0, 1, 97) for u in (np.linspace(0, .5, 61) if iz else np.linspace(.50001, 1, 61))]; CAPA['uv' + str(iz)] = np.array(G); CAPA[k_] = cKDTree(np.array([g1(*q) for q in G]))
        uv = CAPA['uv' + str(iz)][CAPA[k_].query(P_)[1]]; w = np.zeros((len(P_), len(B))); fi = uv[:, 1]*(FC_ - 1); co = uv[:, 0]*12 + (0 if iz else 1)
        fh, ch = np.array(FHC, float), np.array(CHC, float); i = np.clip(np.searchsorted(fh, fi, 'right') - 1, 0, len(fh) - 2); j = np.clip(np.searchsorted(ch, co, 'right') - 1, 0 if iz else 4, 2 if iz else len(ch) - 2); a = np.clip((fi - fh[i])/(fh[i + 1] - fh[i]), 0, 1); b = np.clip((co - ch[j])/(ch[j + 1] - ch[j]), 0, 1); n = np.arange(len(P_)); K = len(CHC)
        for di, dj, z in ((0, 0, (1 - a)*(1 - b)), (0, 1, (1 - a)*b), (1, 0, a*(1 - b)), (1, 1, a*b)): w[n, (i + di)*K + j + dj] += z
        return B, w
    m.blandas['CapaI'] = lambda P_: pesos(P_, False)
    m.blandas['Capa'] = lambda P_: pesos(P_, True); m.en('Pecho')
