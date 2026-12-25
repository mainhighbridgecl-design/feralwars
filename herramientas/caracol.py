"""Caracol ermitaño (Pantano Pulga, Nv 18), hecho desde cero.

Quién es: Siglo. Se fue a vivir solo al pantano para escuchar el silencio. Hace doce años llegó Ratito, una babosa sin casa, que dijo que se quedaba «un
ratito». Desde entonces el letrero de su puerta, «DÍAS SIN RUIDO», no pasa de cero.

Lo que lleva lo cuenta: la concha es su templo de barro (caracol_templo.py); la barba, las cejas y el flequillo son «barba de viejo», el musgo que cuelga
en los pantanos; en la cabeza le crecieron hongos de tanto estar quieto; en el farol del bastón duerme un fuego fatuo, la luz de los pantanos. No tiene
manos: agarra todo con los dos tentáculos de abajo, que le salen como bigotes de maestro. Y tiene catorce mil dientes en la lengua, como cualquier caracol.
Ratito lleva de concha un brote de helecho enrollado: cuando se asusta, se le desenrolla.

Es de piel blanda: el pie, el cuello, los tallos de los ojos y los bigotes son mallas que se doblan sobre una fila de huesos (caracol_actor.py).
Ejes: y arriba, +z adelante, «D» = +x. Medidas en bloques: 1,33 hasta los ojos y 1,62 con el campanario.

Uso: python3 herramientas/caracol.py [salida.glb] [--quieto | Clip1,Clip2]      (por defecto arte3d/pruebas/caracol/Caracol_ermitano.glb)
"""
from caracol_formas import *
from blando import Blando, marco3
import caracol_templo as T

RAIZ = os.path.dirname(AQUI); SALIDA = os.path.join(RAIZ, 'arte3d/pruebas/caracol/Caracol_ermitano.glb'); NOMBRE = 'Caracol_ermitano'

# ------------------------------------------------------------------------------ pie: una suela larga, con ruedo rizado
Z0, Z1, NP_ = -.90, .56, 10                                     # punta de la cola, frente y cuántos huesos
PIE = [(-.90, .010, .010), (-.86, .040, .034), (-.77, .085, .070), (-.64, .132, .112), (-.47, .180, .168), (-.28, .222, .222), (-.06, .244, .250), (.12, .246, .250), (.26, .236, .236), (.37, .212, .206), (.455, .172, .160), (.515, .118, .108), (.548, .062, .060), (.560, .018, .020)]
def pie_z(i): return Z0 + (Z1 - Z0)*i/(NP_ - 1)
def ancho_pie(z): return tuple(float(np.interp(z, [q[0] for q in PIE], [q[k] for q in PIE])) for k in (1, 2))
def pesos_fila(x, n, nombre):
    """Reparte cada punto entre los dos huesos vecinos de una fila (x = lugar en la fila, de 0 a n - 1), con paso suave."""
    x = np.clip(x, 0, n - 1 - 1e-6); i = np.floor(x).astype(int); f = x - i; f = f*f*(3 - 2*f); W = np.zeros((len(x), n)); W[np.arange(len(x)), i] = 1 - f; W[np.arange(len(x)), np.minimum(i + 1, n - 1)] += f; return [f'{nombre}{k}' for k in range(n)], W

def lunar(c, n, base):
    """Piel de caracol: manchas grandes más oscuras por el lomo, granitos claros y brillos de humedad."""
    r = ruido(c, 34.0, 1); g = ruido(c, 9.5, 7); q = mz(base, L3, .55*lim_((g - .50)*5)*lim_(.25 + float(n[1]))); q = mz(q, L0, lim_((r - .66)*5)*.50); return mz(q, L4, lim_((.27 - r)*4)*.40)
def pie(m):
    for i in range(NP_): m.pieza(f'Pie{i}', (0, .05, pie_z(i)), m.nombre)
    m.pieza('Pie', (0, 0, 0), m.nombre); zs = np.concatenate([np.linspace(-.90, .30, 25), np.linspace(.34, .56, 9)]); n = 15; G = []
    for z in zs:
        w, h = ancho_pie(z); f = [V(w*math.cos(a), h*max(0, math.sin(a))**.86, z) for a in np.linspace(0, math.pi, n)]; k = .85 + .15*math.sin(z*41); ru = .030*min(1, w/.1)
        G.append([V(-w - ru*k, .0, z), V(-w - ru*k*.95, .018, z)] + [V(-w*1.005, .036*min(1, h/.06), z)] + f[::-1][1:-1] + [V(w*1.005, .036*min(1, h/.06), z), V(w + ru*(1.7 - k)*.95, .018, z), V(w + ru*(1.7 - k), .0, z)])
    G = np.array(G); nb = G.shape[1]
    def col(c, nn, u, v):
        j = int(v*(nb - 1)); borde = min(j, nb - 2 - j)
        if borde <= 1: return mz(S1, S2, .75*(int(u*(len(zs) - 1)) % 2)) if borde else mz(S0, S2, .6*(int(u*(len(zs) - 1)) % 2))          # ruedo rizado, a rayas
        lomo = lim_(float(nn[1])*1.1); b = mz(mz(L2, L1, .25), L3, .55*lomo); b = mz(b, S1, lim_((.075 - c[1])/.05)*.55); return lunar(c, nn, b)
    malla(m, G, col, 'Piel', ref=lambda c: V(c[0], c[1] - .02, 0) + V(0, .02, .25*(c[2] > .45) - .25*(c[2] < -.8)), jit=.030); s = G[:, [0, -1]]; malla(m, s, S2, 'Piel', ref=lambda c: -Y)          # suela
    m.blandas['Pie'] = lambda P: pesos_fila((P[:, 2] - Z0)/(Z1 - Z0)*(NP_ - 1), NP_, 'Pie')

# ------------------------------------------------------------------------------ cuello
NC_ = 9
CUELLO = [V(0, .150, -.120), V(0, .250, .040), V(0, .375, .185), V(0, .520, .290), V(0, .665, .352), V(0, .800, .392), V(0, .905, .410)]
def _linea(P, n):
    cl = list(zip(np.linspace(0, 1, len(P)), P)); Q = np.array([curva(cl, t) for t in np.linspace(0, 1, 400)]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); return np.array([[np.interp(L, s, Q[:, k]) for k in range(3)] for L in np.linspace(0, s[-1], n)]), s[-1]
JC, LC = _linea(CUELLO, NC_)                                    # coyunturas del cuello, en reposo, y su largo
FC, _ = _linea(CUELLO, 200)
def en_cuello(P):
    """A qué altura del cuello (0 a NC_ - 1) queda cada punto."""
    d = ((np.asarray(P)[:, None] - FC[None])**2).sum(-1); return d.argmin(1)/199*(NC_ - 1)
def cuello(m):
    for i in range(NC_):
        d = uni(JC[min(i + 1, NC_ - 1)] - JC[max(i - 1, 0)])
        for q in ('Cuello', 'Ropa'): m.pieza(f'{q}{i}', JC[i], m.nombre); m.ejes[f'{q}{i}'] = marco3(d, X)          # Ropa: la misma fila, pero no se estira (el manto no es de goma)
    m.pieza('Cuello', JC[3], m.nombre); n = 26; Q, _ = _linea(CUELLO, n); G = []
    for i, p in enumerate(Q):
        d = uni(Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]); S, N = X, uni(np.cross(d, X)); r = float(np.interp(i/(n - 1), (0, .3, .5, .72, .86, 1), (.165, .160, .146, .126, .118, .120))); r *= 1 + .016*math.sin(i*2.6); G.append(ovalo(p, S, N, r*1.05, r, n=18, p=2.15))
    def col(c, nn, u, v): fr = lim_(float(nn[2])*1.3 - .1*float(nn[1]) + .1); b = mz(mz(L2, L3, lim_(-float(nn[2]))*.6), S1, .72*fr); return lunar(c, nn, b) if fr < .45 else mz(b, S2, .5*(int(u*25) % 3 == 0))
    malla(m, np.array(G), col, 'Piel', cv=True, ref=lambda c: c - FC[((FC - c)**2).sum(1).argmin()], jit=.03); m.blandas['Cuello'] = lambda P: pesos_fila(en_cuello(P), NC_, 'Cuello')

# ------------------------------------------------------------------------------ manto azafrán: remendado, con ribete ciruela
MANTO = [(.772, .398, .132, .124, .118), (.752, .396, .152, .146, .140), (.700, .382, .168, .160, .150), (.610, .352, .190, .176, .150), (.510, .328, .220, .190, .135), (.415, .314, .250, .198, .118), (.330, .310, .276, .200, .108), (.262, .312, .294, .200, .104)]
def _onda(a): return .55*math.sin(9*a + .9) + .30*math.sin(14*a + 2.6) + .25*math.sin(5*a + 2.1)          # pliegues disparejos
def anillo_manto(f, n=54, h=0.0, pliegue=True):
    y, z, rx_, ra, rb = (float(np.interp(f, np.linspace(0, 1, len(MANTO)), [q[k] for q in MANTO])) for k in range(5)); P = []
    for j in range(n):
        a = TAU*j/n; k = 1 + _onda(a)*(.018 + .085*max(0, f - .10))*(1 if pliegue else 0); c, s = math.cos(a), math.sin(a); x = math.copysign(abs(s)**.92, s)*(rx_*k + h); w = math.copysign(abs(c)**.92, c)*((ra if c > 0 else rb)*k + h); P.append(V(x, y - .018*max(0, c)*(f > .9) - .10*max(0, f - .55)*(1 - abs(c))*.35 + .020*_onda(a)*max(0, f - .7), z + w))
    return P
def en_manto(a, f, h=.010):
    """Punto y normal del manto: a = grados hacia la derecha del personaje (0 al frente), f = 0 cuello, 1 ruedo."""
    n = 54; j = (a % 360)/360*n; q = lambda f, jj: anillo_manto(f, n, h)[int(jj) % n]*(1 - jj % 1) + anillo_manto(f, n, h)[(int(jj) + 1) % n]*(jj % 1)
    p = q(f, j); t1 = q(min(1, f + .04), j) - q(max(0, f - .04), j); t2 = q(f, j + 1) - q(f, j - 1); nn = uni(np.cross(t1, t2)); return p, nn if np.dot(nn, p - V(0, p[1], .33)) > 0 else -nn
def _pesos_manto(P):
    n, W = pesos_fila(en_cuello(P), NC_, 'Ropa'); f = np.clip((.46 - P[:, 1])/.20, 0, 1)[:, None]*.80; n2, W2 = pesos_fila((P[:, 2] - Z0)/(Z1 - Z0)*(NP_ - 1), NP_, 'Pie'); return n + n2, np.concatenate([W*(1 - f), W2*f], 1)
def manto(m):
    m.pieza('Manto', JC[4], m.nombre); fs = (0, .035, .10, .20, .30, .40, .50, .60, .70, .80, .885, .925, 1.0); G = np.array([anillo_manto(f) for f in fs]); N = normales(G, (0, .5, .33), cv=True)
    def col(c, nn, u, v):
        k = int(u*(len(fs) - 1))
        if k >= len(fs) - 2: return mz(U1, U0, lim_(.4 + .5*float(nn[1]) + .4*float(nn[2])))
        if k == len(fs) - 3: return O1
        s = _onda(TAU*v)*(.25 + .75*fs[k]); return mz(mz(R1, R0, lim_(.12 + .40*float(nn[1]) + .35*s)), R2, lim_(.10 - .62*s + .22*ruido(c, 12, 4)))
    pano(m, G, N, .0085, col, 'Tela', cv=True, dorso=R3, borde=U2, jit=.035)
    # la orilla que cruza por delante: ribete ciruela con su filo de oro
    L_ = [en_manto(float(np.interp(f, (0, .3, .6, 1), (40, 16, -4, -17))), f, .0135) for f in np.linspace(.03, .985, 17)]; banda(m, [p for p, _ in L_], [n for _, n in L_], .0165, .0042, lambda u, k, c, nn: mz(U1, U0, lim_(.4 + .6*float(nn[1]))), 'Tela'); L2_ = [en_manto(float(np.interp(f, (0, .3, .6, 1), (40, 16, -4, -17))) + 5.2, f, .0145) for f in np.linspace(.03, .985, 17)]; banda(m, [p for p, _ in L2_], [n for _, n in L2_], .0042, .0040, O1, 'Tela')
    # parches con puntadas
    for a, f, w, h, c0, c1 in ((-46, .62, .040, .044, T2, S0), (63, .74, .046, .036, U0, R0), (24, .86, .026, .024, L2, S0)):
        q = lambda x, y, z=.0125: en_manto(a + math.degrees(x/.235), f + y/.52, z)[0]; g = [[q(x*w, y*h) for x in (-1, -.4, .4, 1)] for y in (-1, 0, 1)]; Np = np.array([[en_manto(a + math.degrees(x*w/.235), f + y*h/.52)[1] for x in (-1, -.4, .4, 1)] for y in (-1, 0, 1)]); pano(m, np.array(g), Np, .0045, c0, 'Tela', jit=.05)
        for t in range(5):
            for x0, y0, x1, y1 in ((-1 + .5*t, -1.18, -1 + .5*t, -.80), (-1 + .5*t, .80, -1 + .5*t, 1.18), (-1.18, -1 + .5*t, -.80, -1 + .5*t), (.80, -1 + .5*t, 1.18, -1 + .5*t)): m.tubo([q(x0*w, y0*h, .0185), q(x1*w, y1*h, .0185)], [.0021]*2, c1, 'Tela', n=4, jit=0)
    # cuello caído: dos rollos de tela cruzados y broche de bronce
    for k, (dy, r, g, t) in enumerate(((.008, .150, .030, 7), (-.024, .172, .027, -9))):
        P = []
        for j in range(27): a = TAU*j/26; P.append(V(r*1.02*math.sin(a), .752 + dy - .030*math.cos(a) + math.radians(t)*r*math.sin(a) + .006*math.sin(5*a + k), .392 + r*.96*math.cos(a)))
        m.tubo(P, [g*(1 + .10*math.sin(7*TAU*j/26 + k)) for j in range(27)], lambda u, kk, c, nn: mz(R2, R0, lim_(.35 + .55*float(nn[1]) + .2*float(nn[2]))), 'Tela', n=8, tapas=(False, False), jit=.05)
    m.blandas['Manto'] = _pesos_manto
    b, nb = en_manto(33, .045, .030); b = b + V(.004, -.028, .012); m.pieza('Broche', b, m.nombre); disco(m, b, nb, .030, .006, O2, 'Bronce', n=14, col_canto=O3); S, N = marco(nb, Y); m.tubo(espiral(b + nb*.0085, S, N, .003, .021, 1.9, 26), [.0036]*26, O0, 'Bronce', n=5)
    # collar de semillas: una cuenta por cada año de silencio que lleva buscando
    m.pieza('Collar', JC[4], m.nombre); nc = 23
    for i in range(nc):
        a = -118 + 236*i/(nc - 1); f = .235 + .34*(math.cos(math.radians(a*.72))**1.5 if abs(a) < 120 else 0); p, n = en_manto(a, f, .020); r = .0165 + .004*(i % 2); bola(m, p, r, (M0, B2, M1)[i % 3], 'Madera', n=7, eje=uni(np.cross(n, Y)), filas=(-.92, -.4, .4, .92), jit=.05)
    p, n = en_manto(0, .655, .022); m.gema(p, n, .034, .016, H2, 'Pelo', n=9, aplana=1.15); [m.gema(p + n*.013 + V(.0165*math.sin(g), .0165*math.cos(g), 0), n, .0058, .004, S1, 'Pelo', n=6) for g in (TAU*k/6 for k in range(6))]; m.gema(p + n*.016, n, .0058, .004, S1, 'Pelo', n=6)          # vaina de loto

# ------------------------------------------------------------------------------ cabeza
HC = V(0, .955, .470)
CAB = Masa(elip(HC + V(0, .018, -.034), (.168, .140, .166)), (elip(HC + V(0, -.044, .092), (.150, .088, .118)), .09), (elip(HC + V(.106, -.058, .040), (.080, .074, .090)), .06), (elip(HC + V(-.106, -.058, .040), (.080, .074, .090)), .06), (elip(HC + V(.084, .096, .004), (.050, .050, .050)), .07), (elip(HC + V(-.084, .096, .004), (.050, .050, .050)), .07))
def cara_(az, el, h=0.0): return CAB.desde(HC, az, el, h)
def boca_el(a): return -19.5 - 7.5*(min(abs(a), 58)/58)**1.7          # comisuras caídas: cara de «ya me despertaron»
def simetrico(L): return [-q for q in L[:0:-1]] + list(L)
MANCHAS = [(20, 62, .020), (-32, 52, .016), (4, 80, .014), (-60, 40, .018), (74, 30, .015), (150, 40, .022), (-140, 55, .020)]
_man = [(cara_(a, e), r) for a, e, r in MANCHAS]
def color_cara(c, n, u=0, v=0):
    q = c - HC; b = mz(mz(L2, L1, lim_(.42 + .55*float(n[1]))), L3, lim_(-float(n[1]))*.45); hoc = lim_((q[2] - .10)/.07)*lim_((.030 - q[1])/.05); b = mz(b, S1, .62*hoc); b = mz(b, L0, .5*lim_(float(n[1]) - .72)*3)
    for p, r in _man: b = mz(b, L3, .75*lim_((r - float(np.linalg.norm(c - p)))/.004))
    return lunar(c, n, b) if hoc < .5 else b
def cabeza(m):
    m.pieza('Cabeza', HC + V(0, -.075, -.050), m.nombre); az = simetrico([0, 4, 9, 14, 20, 27, 35, 44, 54, 64, 76, 90, 106, 122, 138, 152, 167]) + [180]
    lo = lambda a: boca_el(a) if abs(a) <= 58 else boca_el(58) - 62*suave((abs(a) - 58)/24); fr = (0, .05, .11, .18, .26, .34, .43, .53, .64, .76, .88, 1.0); P = np.array([[cara_(a, lo(a) + (89.8 - lo(a))*f) for a in az] for f in fr]); malla(m, P, color_cara, 'Piel', cv=True, ref=HC, jit=.028)
    # paladar y labio de arriba
    bo = np.array([cara_(a, boca_el(a), -.004) for a in np.linspace(-57, 57, 23)]); ce = HC + V(0, -.050, -.020); malla(m, np.array([bo*(1 - f) + (ce + V(0, .030*math.sin(math.pi*f), 0))*f for f in (0, .16, .5, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.8)), 'Piel', ref=lambda c: -Y, jit=.03)
    m.tubo([cara_(a, boca_el(a) + .6, .002) for a in np.linspace(-57, 57, 25)], [.004] + [.0085]*23 + [.004], lambda u, k, c, n: mz(S2, L3, .35), 'Piel', n=6, jit=.02)
    # arrugas: la frente, el entrecejo y los pliegues de la nariz a la boca
    piel = lambda A, h=.0004: [(cara_(a, e, h), CAB.normal(cara_(a, e))) for a, e in A]
    for e, w in ((22, 26), (30, 30), (38, 27)): m.trazo(piel([(a, e + 3.0*math.cos(math.radians(a*4)) - 1.6*math.sin(math.radians(a*11 + e))) for a in np.linspace(-w, w, 11)]), .0052, .0022, L4, 'Piel')
    for s in (1, -1): m.trazo(piel([(s*a, e) for a, e in ((15, 1), (24, -4), (32, -11), (38, -19), (41, -26))]), .0056, .0024, L4, 'Piel'); m.trazo(piel([(s*a, e) for a, e in ((62, -24), (66, -32), (66, -40))]), .0050, .0022, L4, 'Piel')
    # nariz de viejito
    c = cara_(0, -1.5, -.006); m.pieza('Nariz', c, 'Cabeza'); bola(m, c + Z*.012, (.040, .031, .032), lambda u, k, q, n: mz(mz(L1, ROSA, .42), L0, lim_(float(n[1]))) if n[1] > -.35 else mz(L2, ROSA3, .3), 'Piel', n=12, filas=(-.96, -.72, -.25, .30, .74, .96)); [m.gema(c + V(s*.016, -.013, .040), uni(V(s*.5, -.6, 1)), .0062, .002, L5, 'Piel', n=6) for s in (1, -1)]; m.gema(c + V(-.011, .021, .036), uni(V(-.3, .7, .7)), .0068, .002, BLANCO, 'Brillo', n=6)
    for l, s in (('D', 1), ('I', -1)): c = HC + V(s*.112, -.062, .060); m.pieza('Cachete' + l, c, 'Cabeza'); bola(m, c, (.066, .060, .074), lambda u, k, q, n: mz(color_cara(q, n), ROSA, .22), 'Piel', n=11)
    mandibula(m); flequillo(m)

def mandibula(m):
    m.pieza('Mandibula', HC + V(0, -.060, -.030), 'Cabeza'); az = simetrico([0, 5, 11, 18, 26, 35, 45, 56]); fr = (0, .10, .26, .48, .74, 1.0)
    malla(m, np.array([[cara_(a, boca_el(a) - 1.0 + (-78 - boca_el(a))*f, -.002) for a in az] for f in fr]), lambda c, n, u, v: mz(S1, S2, lim_(u*1.4)), 'Piel', ref=HC, jit=.03); m.tubo([cara_(a, boca_el(a) - 3.4, .001) for a in np.linspace(-54, 54, 23)], [.004] + [.0098]*21 + [.004], mz(S2, ROSA, .25), 'Piel', n=6, jit=.02)
    bo = np.array([cara_(a, boca_el(a) - 2.0, -.005) for a in np.linspace(-55, 55, 23)]); ce = HC + V(0, -.066, -.015); malla(m, np.array([bo*(1 - f) + (ce - V(0, .030*math.sin(math.pi*f), 0))*f for f in (0, .16, .5, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.6)), 'Piel', ref=lambda c: Y, jit=.03)
    # la lengua es un rallador: filas de dientes diminutos
    q = lambda z, a, h, y: ovalo((0, HC[1] + y, HC[2] + z), X, Y, a, h, h*.7, n=12, fase=.5, p=2.4); m.pieza('Lengua', HC + V(0, -.072, .010), 'Mandibula'); m.loft([q(z, a, h, y) for z, a, h, y in ((.000, .040, .010, -.074), (.050, .058, .014, -.078), (.105, .062, .015, -.080), (.150, .050, .013, -.082), (.172, .026, .009, -.083))], lambda u, k, c, n: LEN if n[1] > .3 else LEN2, 'Piel')
    for i in range(9):
        z = .018 + .0165*i; w = float(np.interp(z, (0, .05, .105, .15, .172), (.036, .052, .056, .044, .020)))
        for j in range(-3, 4): m.mechon(HC + V(w*j/3.6, -.066 - .010*(j/3.6)**2 - .035*max(0, z - .10), z), (0, .8, -.75), .0125, .0046, .0034, S0, BLANCO, arriba=-Z, quilla=1)

def flequillo(m):
    """Tonsura de barba de viejo alrededor de la pelada, y los hongos que le crecieron de tanto meditar."""
    m.pieza('Flequillo', HC + V(0, .05, -.10), 'Cabeza'); az = m.az
    for f, (el, L, n) in enumerate(((9, .125, 19), (20, .110, 18), (31, .085, 15), (41, .060, 12))):
        for i in range(n):
            a = 86 + 188*(i + .5*(f % 2) + az.uniform(-.25, .25))/(n - .5); p = cara_(a, el + az.uniform(-4, 4)); nn = CAB.normal(p); la = np.cross(nn, Y); fl = uni(V(0, -1, 0) + nn*.50 + la*az.uniform(-.28, .28)); fl = uni(fl - nn*np.dot(fl, nn)*.72)
            for j in range(2): hebra(m, p + la*(.012*(j - .5)) + Y*az.uniform(-.008, .010) - nn*.004, fl + la*(.24*(j - .5) + az.uniform(-.14, .14)) - nn*.10, L*az.uniform(.75, 1.55), az.uniform(.0085, .0115), la, nn, az.uniform(0, TAU), az.uniform(.05, .10), (0, 0, .012, -.012)[az.randrange(4)], ((V2, V1, V0), (V3, V2, V1), (V1, V0, V0))[az.randrange(3)], n=5)
    m.pieza('Hongos', cara_(168, 66), 'Cabeza')
    for a, e, h, r, c, d in ((168, 66, .060, .044, (K1, K2), (.10, 1, -.22)), (128, 58, .040, .029, (K1, K2), (.35, 1, -.25)), (206, 54, .034, .024, (R1, R2), (-.40, 1, -.35))): hongo(m, cara_(a, e, -.004), d, h, r, c)

# ------------------------------------------------------------------------------ ojos en sus tallos
NT_, LT = 5, .150
RO = .080
TALLO = {l: (HC + V(s*.084, .118, .010), uni(V(s*.40, 1, .12))) for l, s in (('D', 1), ('I', -1))}
EC = {l: b + d*(LT + .056) + Z*.012 for l, (b, d) in TALLO.items()}
def ojos(m):
    """Ojos grandes de párpado pesado, cejas de musgo que cuelgan. Miran al frente (+z) en reposo; los párpados giran sobre el eje de los costados."""
    m.ojo = {}
    capa = lambda c, r, f0, f1, nf, l0=-86, l1=86, nl=13: np.array([[c + r*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for b in np.radians(np.linspace(l0, l1, nl))] for a in np.radians(np.linspace(f0, f1, nf))])
    anillos = lambda c, r, an, n=24: np.array([[c + r*V(math.sin(math.radians(a))*math.cos(g), math.sin(math.radians(a))*math.sin(g), math.cos(math.radians(a))) for g in (TAU*(k + .5)/n for k in range(n))] for a in an])
    for l, s in (('D', 1), ('I', -1)):
        b, d = TALLO[l]; [(m.pieza(f'Tallo{l}{i}', b + d*LT*i/(NT_ - 1), m.nombre), m.ejes.__setitem__(f'Tallo{l}{i}', marco3(d, X))) for i in range(NT_)]; m.pieza('Tallo' + l, b, m.nombre); S, N = marco(d, Z); n = 12
        m.loft([ovalo(b + d*LT*t, S, N, r, r, n=12, p=2.1) for t, r in [(-.22, .052)] + [(k/n, float(np.interp(k/n, (0, .25, .7, .9, 1), (.044, .037, .031, .036, .046)))*(1 + .03*(k % 2))) for k in range(n + 1)] + [(1.12, .054), (1.22, .046)]], lambda u, k, q, nn: lunar(q, nn, mz(mz(L2, L3, .5*(int(u*15) % 2)), S1, .30*lim_(float(nn[2])))), 'Piel', jit=.03)
        m.blandas['Tallo' + l] = lambda P, b=b, d=d, l=l: pesos_fila(np.clip((P - b) @ d/LT, 0, 1)*(NT_ - 1), NT_, 'Tallo' + l)
        c = EC[l]; m.ojo[l] = dict(c=c, s=s); m.pieza('Ojo' + l, c, m.nombre); bola(m, c, (RO*1.065, RO*1.05, RO*1.065), lambda u, k, q, nn: mz(L3, L1, lim_(.4 + .5*float(nn[1]))) if nn[2] < .5 else L5, 'Piel', n=18, eje=-Z, filas=(-.09, .10, .36, .62, .83, .955))          # la cuenca: solo la mitad de atrás, siempre más grande que el globo
        m.pieza('Globo' + l, c, 'Ojo' + l); P = anillos(c, RO, (.4, 11, 20, 28, 33.5, 36.5, 50, 66, 88, 112, 136, 158)); cols = (IR0, IR0, IR1, IR2, IR3)
        for i in range(11): malla(m, P[i:i + 2], (lambda q, i=i: (lambda p, nn, u, v: mz(mz(q, IR0, .60*lim_((c[1] - p[1])/.03)), IR2, .35*(int(v*24) % 2 == 0)*(i in (2, 3))) if i < 4 else q))(cols[i]) if i < 5 else (lambda p, nn, u, v: mz(ESCL, ESCL2, lim_((p[1] - c[1])/.07))), 'Iris' if i < 5 else 'Ojo', cv=True, ref=c, jit=.035 if i < 4 else .01)
        Q = lambda x, y, h=0.0: c + (RO + h)*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y)))
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); f = lambda k, h: np.array([Q(16*k*math.cos(g), 17*k*math.sin(g), h) for g in (TAU*(j + .5)/16 for j in range(16))]); m.loft([f(1.0, -.001), f(1.0, .0030), f(.55, .0040), f(.05, .0043)], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-14, 15, 8.0), (12, -14, 4.0), (-1, 25, 2.4)): f = lambda k, h: np.array([Q(x + a*k*math.cos(t), y + a*k*math.sin(t), h) for t in (TAU*(j + .5)/9 for j in range(9))]); m.loft([f(1, .0050), f(1, .0072), f(.5, .0082)], BLANCO, 'Brillo', jit=0, jit_p=0)
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + (.0098 if sg > 0 else .0074); malla(m, capa(c, r, 0, sg*150, 10), lambda p, nn, u, v, sg=sg: L4 if u < .05 else (mz(L1, L3, lim_(u*2.0)) if sg > 0 else mz(L1, L2, .5*(int(u*9) % 2))), 'Piel', ref=c); malla(m, capa(c, r - .004, 0, sg*40, 3), L4, 'Piel', ref=c, dentro=True)
            bs = np.radians(np.linspace(-88, 88, 17)); m.tubo([c + (r + .0010)*V(math.sin(q), 0, math.cos(q)) for q in bs], [.004] + [.0088 if sg > 0 else .0062]*15 + [.004], mz(L4, L5, .5) if sg > 0 else L3, 'Piel', n=6, jit=.02)
            a = math.radians(26*sg); m.tubo([c + (r + .0012)*V(math.sin(q), math.cos(q)*math.sin(a), math.cos(q)*math.cos(a)) for q in np.radians(np.linspace(-62, 62, 11))], [.001] + [.0030]*9 + [.001], L4 if sg > 0 else L3, 'Piel', n=4, jit=0)          # el pliegue del párpado y la bolsa del ojo
        # ceja: manojo de barba de viejo que cae hacia afuera
        p0 = c + V(0, math.sin(math.radians(60)), math.cos(math.radians(60)))*(RO + .013); m.pieza('Ceja' + l, p0, 'Ojo' + l)
        for i, (x, L, caida) in enumerate(((-52, .050, .2), (-38, .062, .1), (-24, .070, .15), (-9, .078, .25), (6, .088, .40), (20, .100, .60), (33, .112, .85), (45, .120, 1.10), (55, .108, 1.35))):
            for j in range(2): a, e = math.radians(s*x), math.radians(60 - 9*j - .10*abs(x)); o = V(math.sin(a), math.cos(a)*math.sin(e), math.cos(a)*math.cos(e)); q = c + o*(RO + .010); dd = uni(V(s*(.95 + .1*j), .35 - .30*caida, .45 - .25*caida) - o*.0); m.mechon(q - dd*.012, dd, L*(1 - .15*j), .0140, .0090, V1 if (i + j) % 3 else V2, V0, arriba=o, dobla=V(s*.10, -.48*caida, 0), perfil=((0, .7), (.3, 1), (.66, .72), (1, 0)))
        fr = Q(0, 0); sup = lambda x, y, h=.022: Q(x, y, h)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -12 + 25*math.cos(math.radians(x*2.05))) for x in np.linspace(-40, 40, 9)], [.003] + [.0095]*7 + [.003], L5, 'Piel', n=5, jit=0)
        m.pieza('Paz' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, 2 - 17*math.cos(math.radians(x*2.05))) for x in np.linspace(-40, 40, 9)], [.003] + [.0095]*7 + [.003], L5, 'Piel', n=5, jit=0)
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); [m.tubo([sup(-26*k, -26), sup(0, 0, .025), sup(26*k, 26)], [.008, .010, .008], L5, 'Piel', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); m.loft([np.array([sup(38*math.cos(t), 38*math.sin(t), h) for t in (TAU*(j + .5)/18 for j in range(18))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0); m.tubo([sup((4 + k)*math.cos(k*.52), (4 + k)*math.sin(k*.52), .017) for k in range(31)], [.0052]*30 + [.002], L4, 'Piel', n=4, jit=0)
        m.pieza('Agua' + l, c, 'Ojo' + l, .002); m.tubo([c + (RO + .012)*V(math.sin(b_), -.32 - .20*math.cos(b_*1.1), math.cos(b_)*.92) for b_ in np.radians(np.linspace(-46, 46, 9))], [.003, .010, .014, .016, .017, .016, .014, .010, .003], BLANCO, 'FxAgua', n=6, jit=0, aplana=.8)

# ------------------------------------------------------------------------------ bigotes (sus manos) y barba
NB_, LB = 13, .80
BIG0 = {l: cara_(s*36, -8.5, -.018) for l, s in (('D', 1), ('I', -1))}
BIGD = {l: uni(V(s*.86, -.34, .40)) for l, s in (('D', 1), ('I', -1))}
GB = lambda t: float(np.interp(t, (0, .08, .3, .7, .93, .97, 1), (.036, .034, .027, .0185, .0150, .0165, .0085)))          # grueso a lo largo
def bigotes(m):
    for l, s in (('D', 1), ('I', -1)):
        b, d = BIG0[l], BIGD[l]; [(m.pieza(f'Bigote{l}{i}', b + d*LB*i/(NB_ - 1), m.nombre), m.ejes.__setitem__(f'Bigote{l}{i}', marco3(d, marco(d, Y)[0]))) for i in range(NB_)]; m.pieza('Bigote' + l, b, m.nombre); S, N = marco(d, Y); n = 40
        def col(u, k, q, nn): lo = lim_(.5 + .8*float(nn[1])); t = u; return mz(mz(mz(L1, L2, lo), S1, lim_(t*1.5 - .5)*.8), S2, .28*(int(t*40) % 3 == 0))
        m.loft([ovalo(b + d*LB*t, S, N, GB(t)*(1 + .025*(i % 2)), GB(t)*(1 + .025*(i % 2)), n=10, p=2.1) for i, t in enumerate([-.03] + list(np.linspace(0, 1, n)))], col, 'Piel', jit=.03); m.gema(b + d*LB*1.002, d, .0090, .006, S1, 'Piel', n=8)
        m.blandas['Bigote' + l] = lambda P, b=b, d=d, l=l: pesos_fila(np.clip((P - b) @ d/LB, 0, 1)*(NB_ - 1), NB_, 'Bigote' + l)
        m.pieza('Mota' + l, b, 'Cabeza')          # de dónde nacen: un puñado de musgo que cae como bigote de verdad
        az = m.az
        for i in range(15): a = -1.0 + 2.0*i/14; k = i % 3; p = cara_(s*(26 + 7*abs(a) + 1.5*k), -6 - 9*a*.6 - 1.2*k, -.004); hebra(m, p, V(s*(.66 + .30*a + az.uniform(-.10, .10)), -.66 - .22*a, .46 - .10*k), (.185, .140, .100)[k]*(1 - .14*abs(a)), (.0105, .0095, .0085)[k], uni(V(s*.5, .8, .1)), CAB.normal(p), az.uniform(0, TAU), .045, (0, .012*s, 0)[k], (V2, V1, V0) if k else (V1, V0, V0), n=6, abre=-.10)

BARBA = [(a, L) for a, L in ((-47, .17), (-31, .26), (-15.5, .34), (0, .40), (15.5, .35), (31, .27), (47, .18))]
def barba(m):
    """Siete mechones en dos tramos cada uno: cuelgan de la mandíbula y se mecen."""
    az = m.az; T1, T2_, T3 = (V2, V1, V0), (V3, V2, V1), (V1, V0, V0)
    for k, (a, L) in enumerate(BARBA):
        p = cara_(a, boca_el(a) - 17 - 5*math.cos(math.radians(a)), -.006); nn = CAB.normal(p); m.pieza(f'Barba{k}', p, 'Mandibula'); la = uni(np.cross(Y, nn)); ba = uni(-Y + nn*.30); med = p + ba*L*.50 - V(0, 0, .010); w = .031; to = lambda j: T2_ if j % 5 == 2 else (T3 if j % 3 == 0 else T1)
        for j in range(11): x = (j - 5)/5; q = p + la*x*w*.98 + Y*.016*(1 - abs(x)) - nn*.004*(j % 2); hebra(m, q, ba + la*(x*.10 + az.uniform(-.05, .05)) + nn*(.13*(j % 2)), L*az.uniform(.50, .74), az.uniform(.0085, .0115), la, nn, az.uniform(0, TAU), az.uniform(.035, .075), 0, to(j))
        for j in range(12):          # raíz: pelusa corta y despeinada junto al labio
            x = az.uniform(-1, 1); q = cara_(a + x*8.5, boca_el(a + x*8.5) - az.uniform(8, 18), -.004); hebra(m, q, -Y*az.uniform(.6, 1) + nn*az.uniform(.35, .85) + la*(x*.35 + az.uniform(-.35, .35)), az.uniform(.050, .115), az.uniform(.0070, .0095), la, nn, az.uniform(0, TAU), .10, (0, .011, -.011)[j % 3], to(j + 1), n=3, abre=az.uniform(-.25, .25))
        m.pieza(f'BarbaB{k}', med, f'Barba{k}')
        for j in range(10): x = (j - 4.5)/4.5; q = med + la*x*w*.84 + Y*.022*az.uniform(0, 1) - nn*.004*(j % 2); hebra(m, q, ba + la*(-x*.05 + az.uniform(-.06, .06)) - nn*.08, L*az.uniform(.40, .70), az.uniform(.0078, .0105), la, nn, az.uniform(0, TAU), az.uniform(.05, .11), (0, .013, 0, -.015)[j % 4]*(1 if L > .2 else .7), to(j + 2))

def suela(m):
    """Cuando la concha se acuesta, abajo se ve su pie enrollado como un rollo de canela: es la tapa con que se encierra."""
    c = T.CEN - T.EJE*.020; m.pieza('Suela', c, 'Templo', .002); S, N, e = T.EX, T.EZ, -T.EJE; R_ = .250
    m.loft([ovalo(c + e*y, S, N, r, r, n=26, p=2) for y, r in ((-.03, R_*1.02), (.012, R_*.99), (.030, R_*.80), (.040, R_*.45), (.044, .02))], L4, 'Piel', jit=.03)
    P = [(a, r) for a, r in ((TAU*3.05*u, .018 + (R_ - .030)*u) for u in np.linspace(0, 1, 92))]; Q = [c + S*math.sin(a)*r + N*math.cos(a)*r + e*(.052 - .020*(r/R_)**2) for a, r in P]
    m.tubo(Q, [.0330 + .0045*math.sin(i*1.9) for i in range(92)], lambda u, k, q, nn: mz(L3, mz(L1, S1, .35), lim_(.25 + .85*float(np.dot(nn, e)))) if int(u*92) % 7 else L2, 'Piel', n=8, jit=.04, aplana=.85)
    m.tubo([q + e*.030 + uni(np.cross(e, uni(Q[min(i + 1, 91)] - Q[max(i - 1, 0)])))*.0 for i, q in enumerate(Q)], [.0075]*92, S0, 'Piel', n=5, jit=.03)

# ------------------------------------------------------------------------------ bastón con farol y fuego fatuo
BA = V(.430, .0, .585)                                          # dónde se planta en reposo
Y_AG = .60                                                      # a qué altura lo agarra
def baston(m):
    g = BA + Y*Y_AG; m.pieza('Baston', g, m.nombre); q = lambda x, y, z=0.0: BA + V(x, y, z)
    P = [q(.004, .0), q(-.010, .16, .006), q(.010, .34, -.006), q(-.006, .52, .004), q(.006, .70), q(-.006, .90, .006), q(.006, 1.08, -.004), q(.000, 1.22)]; cu = [q(.092 - .092*math.cos(a)*(1 - .20*a/4.2), 1.22 + .100*math.sin(a)*(1 - .12*a/4.2)) for a in np.linspace(.35, 4.1, 13)]; n = len(P) + len(cu)
    m.tubo(P + cu, [float(np.interp(i/(n - 1), (0, .1, .35, .55, 1), (.0215, .0185, .0200, .0190, .0085))) for i in range(n)], lambda u, k, c, nn: mz(M1, M0, lim_(.35 + .4*float(nn[1]) + .35*(k % 2))), 'Madera', n=7, jit=.09)
    for y, a, L in ((.34, .5, .040), (.70, 2.6, .034), (.92, 4.4, .050)): d = uni(V(math.cos(a), .8, math.sin(a))); m.tubo([q(0, y), q(0, y) + d*L*.6, q(0, y) + d*L], [.0105, .0075, .005], M1, 'Madera', n=5)
    hojita(m, q(0, .92) + uni(V(math.cos(4.4), .8, math.sin(4.4)))*.05, uni(V(-.4, .7, -.5)), .060, .020, uni(V(0, .5, 1)), H2, H1, dobla=(0, -.4, 0)); m.tubo([q(0, -.004), q(0, .030)], [.0235, .0235], O2, 'Bronce', n=8); cordel(m, [q(.0215*math.cos(t*5.2), .565 + .075*t/6.2, .0215*math.sin(t*5.2)) for t in np.linspace(0, 6.2, 34)], .0058, (U0, U1), 'Tela', n=5); musgo(m, q(-.010, 1.18, .014), V(-.3, .4, .9), .026, 8)
    # farol: de cuatro postes, abierto, para que se vea quién duerme adentro
    h = cu[-1]; m.pieza('Farol', h, 'Baston'); aro(m, h - Y*.012, Z, .013, .0032, O1, n=10, n2=5); c = h - Y*.132; e = Y; sq = lambda y, r, n_=6: np.array([c + Y*y + V(math.cos(a), 0, math.sin(a))*r for a in (TAU*(k + .5)/n_ for k in range(n_))])
    m.loft([sq(.098, .012), sq(.092, .024), sq(.078, .052), sq(.060, .078), sq(.056, .080), sq(.050, .064)], lambda u, k, cc, nn: mz(T2, T1, lim_(.3 + .6*float(nn[1]))), 'Teja', jit=.05); [m.gema(c + Y*.058 + V(math.cos(a), 0, math.sin(a))*.081, V(math.cos(a), .2, math.sin(a)), .0075, .006, O1, 'Bronce', n=6) for a in (TAU*(k + .5)/6 for k in range(6))]; m.gema(c + Y*.104, Y, .0115, .012, O1, 'Bronce', n=7)
    m.loft([sq(-.078, .040), sq(-.072, .062), sq(-.060, .064), sq(-.054, .056)], lambda u, k, cc, nn: mz(M1, M0, lim_(.3 + .6*float(nn[1]))), 'Madera', jit=.05)
    for k in range(6): a = TAU*(k + .5)/6; o = V(math.cos(a), 0, math.sin(a)); m.tubo([c + o*.056 - Y*.056, c + o*.060 + Y*.052], [.0052, .0052], M1, 'Madera', n=5)
    for k in range(6): a, b = TAU*(k + .5)/6, TAU*(k + 1.5)/6; o1, o2 = V(math.cos(a), 0, math.sin(a))*.058, V(math.cos(b), 0, math.sin(b))*.058; m.tubo([c + o1 - Y*.022, c + o2 - Y*.022], [.0032]*2, O2, 'Bronce', n=4)
    cordel(m, [c - Y*.078, c - Y*.104], .0045, (U0, U1), 'Tela', n=5); [m.mechon(c - Y*.102, uni(V(math.sin(g)*.22, -1, math.cos(g)*.22)), .058, .0075, .005, U0, U1, arriba=V(math.sin(g), .2, math.cos(g)), mat='Tela') for g in (TAU*i/7 for i in range(7))]
    f = c - Y*.042; m.pieza('Fatuo', f, 'Farol'); az = m.az
    for k, (r, H_, mat) in enumerate(((.036, .082, 'Fatuo'), (.0245, .055, 'Fatuo2'))): m.loft([ovalo(f + V(.004*math.sin(y*60)*(y > .03), y*H_/.082 + .003*k, .006*k), X, Z, r*w, r*w, n=9, p=2) for y, w in ((-.004, .40), (.010, .92), (.024, 1.0), (.042, .70), (.060, .36), (.074, .13), (.082, .02))], BLANCO, mat, jit=0)
    for s in (1, -1): m.tubo([f + V(s*.0125 + x, .026 - .0045*math.cos(x*300), .0360 - 12*(x*x)) for x in np.linspace(-.0065, .0065, 5)], [.0008, .0019, .0021, .0019, .0008], TINTA, 'Tinta', n=4, jit=0)          # ojitos cerrados
    m.tubo([f + V(x, .0150 - .002*math.cos(x*260), .0372) for x in (-.005, 0, .005)], [.0008, .0016, .0008], TINTA, 'Tinta', n=4, jit=0); m.farol_c = c

# ------------------------------------------------------------------------------ Ratito
RT0 = V(0, 2.4, 0)                                              # se arma aparte (el actor la pone donde toque)
NF, LF = 9, .34
def ratito(m):
    o = RT0; q = lambda x, y, z: o + V(x, y, z); m.pieza('Ratito', o, m.nombre); [m.pieza(f'Rt{i}', q(0, .020, -.105 + .070*i), 'Ratito') for i in range(4)]
    m.pieza('RtPiel', o, 'Ratito'); K = [(-.150, .004, .004, 0), (-.138, .016, .013, 0), (-.105, .030, .028, 0), (-.060, .038, .040, 0), (-.010, .041, .046, 0), (.040, .040, .048, .002), (.078, .037, .046, .012), (.104, .034, .038, .030)]
    col = lambda u, k, c, n: S0 if n[1] < -.4 else mz(mz(A1, A0, lim_(.2 + .7*float(n[1]))), A2, lim_((.52 - ruido(c - o, 38, 9))*5)*.8 if n[1] > .1 else .25)
    m.loft([ovalo(q(0, h*.5 + y, z), X, Y, w, h*.62, h*.5, n=11, p=2.2) for z, w, h, y in K], col, 'Piel', jit=.03); m.blandas['RtPiel'] = lambda P: pesos_fila((P[:, 2] - o[2] + .105)/.070, 4, 'Rt')
    for i in range(13): z = -.13 + .018*i; w = float(np.interp(z, [k[0] for k in K], [k[1] for k in K])); [m.gema(q(s*(w + .002), .004, z), uni(V(s, .4, 0)), .0085, .003, S0 if i % 2 else A0, 'Piel', n=5) for s in (1, -1)] if 0 else None
    c = q(0, .086, .112); m.pieza('RtCabeza', q(0, .058, .098), 'Ratito'); bola(m, c, (.047, .040, .046), lambda u, k, p, n: mz(A1, A0, lim_(.35 + .6*float(n[1]))) if n[1] > -.35 else mz(S0, A0, .4), 'Piel', n=12, filas=(-.97, -.75, -.30, .22, .68, .95), jit=.03)
    for s in (1, -1): m.gema(c + V(s*.034, -.012, .030), uni(V(s*.8, 0, 1)), .0105, .002, ROSA, 'Piel', n=8); m.tubo([c + V(s*.018, -.022, .040), c + V(s*.030, -.030, .054), c + V(s*.036, -.032, .062)], [.0052, .0042, .0050], A1, 'Piel', n=6)
    f = lambda x, y: c + uni(V(x, y, 1))*np.array([.047, .040, .046])*1.03; m.pieza('RtRisa', f(0, -.35), 'RtCabeza'); m.tubo([f(x, -.42 + .9*x*x) for x in np.linspace(-.34, .34, 9)], [.0010] + [.0027]*7 + [.0010], TINTA, 'Tinta', n=4, jit=0)
    m.pieza('RtGrito', f(0, -.42), 'RtCabeza', .002); m.loft([np.array([f(.26*k*math.cos(a), -.44 + .30*k*math.sin(a)) + Z*h for a in (TAU*(j + .5)/12 for j in range(12))]) for k, h in ((1.12, .0), (1.0, .004), (.92, .005))], [TINTA, BOCA], 'Tinta', (False, True), jit=0); m.gema(f(0, -.60) + Z*.006, Z, .0075, .002, LEN, 'Piel', n=8)
    m.pieza('RtMuda', f(0, -.4), 'RtCabeza', .002); m.tubo([f(x, -.40 - .08*math.cos(x*9)) for x in (-.14, -.07, 0, .07, .14)], [.001, .0026, .0028, .0026, .001], TINTA, 'Tinta', n=4, jit=0)
    m.rt_ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        b = c + V(s*.020, .030, .006); e = b + V(s*.016, .052, .008); m.pieza('RtTallo' + l, b, 'RtCabeza'); m.tubo([b - V(0, .010, 0), mz(b, e, .5), e], [.0125, .0092, .0100], A1, 'Piel', n=8); p = e + V(0, .016, .004); r = .0265; bola(m, p, r, lambda u, k, q_, n: ESCL if n[2] > -.35 else A1, 'Ojo', n=12, jit=.01); m.pieza('RtPupila' + l, p, 'RtTallo' + l); d = uni(V(-s*.10, .03, 1)); m.gema(p + d*r*.93, d, .0172, .0035, NEGRO, 'Tinta', n=12, h2=.002); [m.gema(p + uni(d + V(x, y, 0))*r*1.05, uni(d + V(x, y, 0)), rr, .0016, BLANCO, 'Brillo', n=7) for x, y, rr in ((-.24, .30, .0062), (.22, -.22, .0032))]
        m.pieza('RtParpado' + l, p, 'RtTallo' + l, .002); bola(m, p, r*1.09, lambda u, k, q_, n: mz(A1, A0, lim_(.3 + .6*float(n[1]))), 'Piel', n=12); m.tubo([p + r*1.12*V(math.sin(a), -.25*math.cos(a*1.3), math.cos(a)) for a in np.radians(np.linspace(-50, 50, 7))], [.0008] + [.0026]*5 + [.0008], TINTA, 'Tinta', n=4, jit=0)
        m.pieza('RtFeliz' + l, p, 'RtTallo' + l, .002); bola(m, p, r*1.09, lambda u, k, q_, n: mz(A1, A0, lim_(.3 + .6*float(n[1]))), 'Piel', n=12); m.tubo([p + r*1.12*V(math.sin(a), .42*math.cos(a*1.5) - .10, math.cos(a)) for a in np.radians(np.linspace(-50, 50, 7))], [.0008] + [.0030]*5 + [.0008], TINTA, 'Tinta', n=4, jit=0); m.rt_ojo[l] = p
    # el brote de helecho que usa de concha: se modela derecho y el actor lo enrolla
    b = q(0, .044, -.010); up = uni(V(0, 1, -.35)); m.rt_h = dict(b=b, up=up); ant = 'Rt1'
    for i in range(NF):
        p = b + up*LF*i/NF; e = b + up*LF*(i + 1)/NF; m.pieza(f'RtH{i}', p, ant if i else 'Ratito'); ant = f'RtH{i}'; r0, r1 = (.0150 - .0095*k/NF for k in (i, i + 1)); fr = uni(np.cross(X, up)); fr = fr if fr[2] > 0 else -fr; m.tubo([p - up*.004, mz(p, e, .5), e + up*.004], [r0, (r0 + r1)/2, r1], mz(H2, H1, i/NF), 'Pelo', n=7, jit=.05); m.tubo([p + fr*r0*.8, e + fr*r1*.8], [r0*.45, r1*.45], H0, 'Pelo', n=4)
        for s in (1, -1):
            for t in (.2, .7): c_ = mz(p, e, t); m.mechon(c_ + X*s*r0*.6, uni(X*s + up*.35 - fr*.55), .030*(1 - .055*i), .0088, .0032, H1, H0, arriba=fr, dobla=-fr*.5)
    # maletita con su calcomanía, amarrada a la cola; y pañuelo
    k = q(0, .034, -.198); m.pieza('RtMaleta', q(0, .020, -.140), 'Ratito'); m.tubo([q(0, .022, -.138), q(0, .040, -.160), q(0, .056, -.186)], [.0022]*3, B1, 'Tela', n=4); m.caja(k, X, Y, Z, (.034, .025, .015), M0, 'Madera', b=.35); [m.caja(k + X*s*.020, X, Y, Z, (.0045, .0258, .0158), M2, 'Madera', b=.3) for s in (1, -1)]; aro(m, k + Y*.028, Z, .010, .0026, M2, 'Madera', n=8, n2=4, desde=0, hasta=.5); [m.gema(k + V(s_*.034, sy*.025, sz*.015), uni(V(s_, sy, sz)), .0055, .004, O1, 'Bronce', n=5) for s_ in (1, -1) for sy in (1, -1) for sz in (1, -1)]; m.gema(k + V(0, .002, -.0155), -Z, .0098, .0016, ROSA2, 'Pelo', n=8); m.gema(k + V(0, .002, .0155), Z, .0098, .0016, H1, 'Pelo', n=8)
    m.pieza('RtPanuelo', q(0, .062, .082), 'Ratito'); m.tubo([q(.041*math.sin(a), .060 + .008*math.cos(a), .082 + .036*math.cos(a)) for a in np.linspace(0, TAU, 13)], [.0085]*13, U0, 'Tela', n=6, tapas=(False, False)); [m.mechon(q(.030, .058, .100), uni(V(.5 + .5*k_, -1, .35)), .040, .013, .004, U0, U1, arriba=Z, mat='Tela') for k_ in (0, 1)]

# ------------------------------------------------------------------------------ armado
def construir(con_clips=True, solo=None, fx=True, procesos=2):
    m = Blando(NOMBRE, 11); m.jit, m.jit_p = .035, .04; materiales(m); m.pieza(NOMBRE, (0, 0, 0))
    pie(m); cuello(m); manto(m); cabeza(m); ojos(m); barba(m); bigotes(m); T.templo(m); suela(m); baston(m); ratito(m)
    if fx:
        import caracol_fx as F; F.piezas(m)
    hornear_luz(m)
    if con_clips:
        import caracol_clips as K; K.animar(m, solo, procesos)
    else: m.clip('Reposo', .1, lambda t: {'Pie0': dict(t=V(0, 3e-5, 0))})
    return m
def hornear_luz(m):
    """Sombra de contacto por grupos: lo que se mueve suelto no le deja mancha a lo demás."""
    luz = dict(sin_mats=SIN_LUZ, minimo=.42, gama=.82, tinte=(1.0, .92, .94)); viva = [n for n in m.orden if m.piezas[n]['escala'] > .5]; fuera = lambda *g: [n for n in m.orden if n not in viva or not any(n.startswith(q) for q in g)]
    tem = ('Templo', 'Suela', 'Puerta', 'Letrero', 'Cifra', 'Campana', 'Badajo', 'Cuerda', 'Fleco', 'Calcetin', 'Ampolletas', 'Luz'); cab = ('Cabeza', 'Mandibula', 'Nariz', 'Cachete', 'Flequillo', 'Hongos', 'Mota', 'Tallo', 'Ojo', 'Globo', 'Parpado', 'Bajo', 'Ceja', 'Barba')
    m.hornear_luz(sin_piezas=[n for n in fuera(*tem)] , dist=.30, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera(*cab), dist=.20, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera('Bigote'), dist=.10, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera('Baston', 'Farol'), dist=.12, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera('Rt', 'Ratito'), dist=.10, suelo=-1e9, **luz)
    from escultura import luz_contacto
    cu = [n for n in viva if n in ('Pie', 'Cuello', 'Manto', 'Broche', 'Collar')]; luz_contacto(m, cu, cu + ['Templo'], dist=.32, minimo=.40, gama=.82, tinte=(1.0, .92, .94), suelo=0.0, sin_mats=SIN_LUZ)
def sueltas(m): return [n for n in m.orden if n.startswith('Fx')]
def guardar(m, ruta): os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True); return m.escribir(ruta, sueltas=sueltas(m))

if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')]; quieto = '--quieto' in sys.argv; m = construir(not quieto, set(a[1].split(',')) if len(a) > 1 else None, fx=not quieto); print(guardar(m, a[0] if a else SALIDA), len(m.orden), 'piezas')
