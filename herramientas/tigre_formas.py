"""Colores y formas de Ocho, el Tigre Muay Thai: las mismas herramientas de la Pantera (pantera_formas.py) con su propia paleta.

Es lo contrario de Nin en todo: naranjo con rayas negras grandes contra el negro, satén azul noche con rayos de oro contra el rojo con flamas, tormenta fría contra luna roja.
Lo suyo se lee de lejos por tres cosas: las rayas, los colmillos de sable y la cola vendada con soga, su novena arma.
"""
import pantera_formas as _P
from pantera_formas import *

# ------------------------------------------------------------------------------ paleta
NA0, NA1, NA2, NA3, NA4 = C_('#ffb95e', '#f8902a', '#dd6812', '#9a3c0a', '#421706')          # naranjo quemado, de la luz a la sombra
NG0, NG1, NG2, NG3 = C_('#2d2b39', '#191721', '#0d0c13', '#060509')                         # las rayas: negro frío
BL0, BL1, BL2, BL3 = C_('#f2e8d6', '#d6c6aa', '#a18c74', '#5d4b3f')                         # hueso: crema curtida: cejas, bigoteras, barba, pecho y lo de adentro de brazos y piernas
NZ0, NZ1, NZ2, NZ3 = C_('#96685a', '#5f3b32', '#36201c', '#1a0f0d')                         # nariz ancha y almohadillas: cuero, nada de rosado
MA0, MA1, MA2, MA3, MA4 = C_('#6c82cf', '#1f2f74', '#101942', '#090f28', '#050714')          # satén azul noche
MO0, MO1, MO2, MO3 = C_('#c6d0ea', '#6b7db2', '#37467a', '#182242')                         # azul acero
AZ0, AZ1, AZ2 = C_('#e6dcc8', '#2c3a72', '#141d42')                                         # la faja a cuadros
CE0, CE1, CE2, CE3 = C_('#fff3b8', '#ffc42e', '#e08a0a', '#6e3403')                         # iris amarillo
ESCL, ESCL2 = C_('#e6bd72', '#8e5a26')                                                         # el ojo de un tigre no muestra blanco: es ámbar oscuro
if __import__('os').environ.get('OJO') == 'azul': CE0, CE1, CE2, CE3 = C_('#f4feff', '#9fe2ff', '#2f9be6', '#0d3a74'); ESCL, ESCL2 = C_('#cfe4f2', '#6d87a3')
FL0, FL1, FL2 = C_('#fffdf2', '#efe9c8', '#a8c46a')                                         # jazmín
MR0, MR1, MR2, MR3 = C_('#ffd23c', '#ff9d12', '#e26a04', '#8d3602')                         # caléndulas
TU0, TU1, TU2 = C_('#5fe0c8', '#17a596', '#0a5a58')                                         # turquesa: uno de los collares
CO0, CO1, CO2 = C_('#a87545', '#6f4522', '#3a2110')                                         # coco
_sua = suave

# ------------------------------------------------------------------------------ cómo recibe la luz cada cosa
def pelo(c, n, u=0, v=0, cla=0.0):
    """Naranjo: dorado donde mira al cielo, tostado abajo."""
    y = float(n[1]); b = mz(mz(NA4, NA3, lim_(.78 + .7*y)), NA2, lim_(.46 + .85*y)); b = mz(b, NA1, .80*lim_(y*1.25 + .02)); b = mz(b, NA0, .40*lim_(y*1.7 - .75)); return mz(b, crema(c, n), cla) if cla else b
def crema(c, n, u=0, v=0): y = float(n[1]); return mz(mz(mz(BL3, BL2, lim_(.70 + .8*y)), BL1, lim_(.42 + .95*y)), BL0, .75*lim_(y*1.5 - .20))
def raya(c, n, u=0, v=0): y = float(n[1]); return mz(mz(NG3, NG2, lim_(.55 + .7*y)), NG1, .60*lim_(y*1.5 - .10))
def cuero(c, n, u=0, v=0): return mz(mz(NZ3, NZ2, lim_(.55 + .8*float(n[1]))), NZ1, .75*lim_(float(n[1])*1.4 - .05))
def seda(c, n, u=0, v=0):
    """Seda: claros y oscuros muy marcados según hacia dónde mira el pliegue."""
    y, z = float(n[1]), float(n[2]); q = lim_(.46 + .55*y + .22*abs(z)); b = mz(mz(MA4, MA3, lim_(q*2.6)), MA2, lim_(q*2.4 - .75)); return mz(b, MA1, .90*lim_(y*1.9 - .10))
def lila(c, n, u=0, v=0): return mz(mz(MO3, MO2, lim_(.5 + .7*float(n[1]))), MO1, .7*lim_(float(n[1])*1.6 - .1))
def marfil(c, n, u=0, v=0): return mz(mz(VN2, VN1, lim_(.5 + .7*float(n[1]))), BL0, .7*lim_(float(n[1])*1.6 - .2))
_f = lambda F: (lambda u, k, c, n: F(c, n))
PELO, CREMA, RAYA, CUERO, SEDA, LILA_ = _f(pelo), _f(crema), _f(raya), _f(cuero), _f(seda), _f(lila)

# ------------------------------------------------------------------------------ pinceladas: rayas del cuerpo y de la tinta
def trazo(P, W, n=None):
    """Una pincelada: recorrido y medio ancho en cada punto. Devuelve pedazos cortos (contornos x, y) para que siga la piel."""
    P = [np.array(p, float) for p in P]; n = len(P); L = []
    for i in range(n): d = P[min(i + 1, n - 1)] - P[max(0, i - 1)]; d = d/(np.linalg.norm(d) + 1e-9); o = np.array([-d[1], d[0]]); L.append((P[i] - o*W[i], P[i] + o*W[i]))
    return [[tuple(L[i][0]), tuple(L[i + 1][0]), tuple(L[i + 1][1]), tuple(L[i][1])] for i in range(n - 1)]
def por(P, n):
    """n puntos sobre una curva suave que pasa por P (x, y)."""
    P = [np.array([*q, 0.0], float) for q in P]; return [q[:2] for q, _ in camino(P, n)]
def raya_tigre(P, w, n=12, gordo=.42, cola=.05, sem=0, ramas=1, vena=1.0):
    """Una raya de Ocho: un rayo. Nace gorda, avanza a quiebres, suelta una rama o dos y muere en punta. Apagada es una raya de tigre; encendida, un relámpago."""
    rn = np.random.default_rng(sem + 7); Q = np.array(por(P, 61)); largo = float(np.linalg.norm(np.diff(Q, axis=0), axis=1).sum()); K = int(np.clip(round(largo/(w*3.0)), 3, 6)); T = np.linspace(0, 1, K + 1); T[1:-1] += rn.uniform(-.22, .22, K - 1)/K; sg = 1 if rn.random() < .5 else -1
    en_ = lambda t: Q[int(round(lim_(t)*60))]; di = lambda t: (lambda d: d/(np.linalg.norm(d) + 1e-9))(en_(min(1, t + .06)) - en_(max(0, t - .06))); no = lambda t: (lambda d: np.array([-d[1], d[0]]))(di(t)); W = lambda t: w*vena*float(np.interp(t, (0, .10, .36, .70, 1), (.20, .92, 1.0, .60, .02)))
    N_ = [en_(t) + no(t)*(0 if k in (0, K) else sg*(-1)**k*w*rn.uniform(.62, 1.0)) for k, t in enumerate(T)]; pt, an = [], []
    for k in range(K):
        for u in (0, .5): pt.append(N_[k]*(1 - u) + N_[k + 1]*u); an.append(W(T[k]*(1 - u) + T[k + 1]*u)*(1.0 if u else 1.12))
    pt.append(N_[K]); an.append(w*.02); C = trazo(pt, an)
    for r in range(ramas if K > 3 else 0):          # las ramas salen del codo de un quiebre, hacia afuera
        k = (2, 3, 1)[r % 3]; t = T[k]; d, o = di(t), no(t)*sg*(-1)**k; a = math.radians(rn.uniform(34, 52)); v = d*math.cos(a) + o*math.sin(a); L_ = largo*rn.uniform(.13, .20); p0 = N_[k] + o*w*.35; v2 = d*math.cos(a*.35) + o*math.sin(a*.35); C += trazo([p0 - v*w*.3, p0 + v*L_*.50, p0 + v*L_*.50 + v2*L_*.55], [w*.42, w*.30, w*.02])
    return C
def pone(m, f, C_s, col, mat='Pelo', h=.0040, jit=.03):
    """Los pedazos de una pincelada sobre la piel f(x, y, alto)."""
    for P in C_s: mancha(m, f, P, col, mat, h, jit=jit)
def ocho_tai(k=1.0):
    """El ocho tailandés: ๘. Contornos de verdad, con alto 1."""
    return contornos('๘')

# ------------------------------------------------------------------------------ los mismos nombres de la Pantera, con los colores de Ocho: así las formas que comparten (manos, patas, sogas) se escriben una sola vez
NE0, NE1, NE2, NE3, NE4, NE5 = NA0, NA1, mz(NA1, NA2, .5), NA2, NA3, NA4
CN0, CN1, CN2, CN3 = BL0, BL1, BL2, BL3
HO0, HO1, HO2, HO3 = CN0, CN1, CN2, CN3
RS0, RS1, RS2, RS3 = NZ0, NZ1, NZ2, NZ3
FU0, FU1, FU2, FU3, FU4 = MA0, MA1, MA2, MA3, MA4
ES0, ES1, ES2, ES3 = CE0, CE1, CE2, CE3
VI0, VI1, VI2 = BL1, VN1, VN2                                   # la pretina: algodón claro, no negra
hocico, piel_rosa, saten, violeta = crema, cuero, seda, marfil
HOCICO, ROSA, SATEN, VIOLETA = _f(crema), _f(cuero), _f(seda), _f(marfil)
def materiales(m):
    _P.materiales(m)
    m.material('Raya', (.5, .5, .5), rug=.55); m.material('Laca', (.5, .5, .5), rug=.18); m.material('Seda', (.52, .52, .52), rug=.26)
    m.material('OroMojado', (.55, .30, .05), emis=(1.0, .34, .03), fuerza=.60, met=.10, rug=.10)          # el borde de las rayas: brasa que nunca se apaga del todo
    m.material('Prendido', (.10, .03, .01), emis=(1.0, .24, .015), fuerza=2.5, rug=.6); m.material('PrendidoB', (.10, .07, .02), emis=(1.0, .68, .18), fuerza=3.1, rug=.6)          # las rayas, ardiendo
SIN_LUZ = tuple(_P.SIN_LUZ) + ('OroMojado',)
def dedo(m, P, R, col=None, mat='Pelo', n=10, p=3.3, ancho=(1, 0, 0), alto=1.0, tapas=(True, True), jit=.03): return _P.dedo(m, P, R, col or PELO, mat, n, p, ancho, alto, tapas, jit)

# ------------------------------------------------------------------------------ brochazos: la misma pincelada para el muro, el piso y los golpes
def brochazo(m, f, P, w, hebras=5, sem=0, cols=None, mat='OroMojado', h=.004, n=14, perfil=None, seco=.30, dos=False, jit=.05):
    """Un brochazo sobre la superficie f(x, y, alto): varias hebras de cerda, cada una con su tono, su largo y su punta seca. P = por dónde pasa; w = medio ancho."""
    rn = np.random.default_rng(sem + 700); Q = por(P, n); T = np.linspace(0, 1, n); pf = perfil or ((0, .10, .34, .74, 1), (.55, .92, 1.0, .78, .42)); W = np.array([w*np.interp(t, *pf) for t in T]); D = [uni(np.array([*(Q[min(n - 1, i + 1)] - Q[max(0, i - 1)]), 0.0]))[:2] for i in range(n)]; cols = cols or (OR0, OR1, OR2, OR1)
    for j in range(hebras):
        c = (j - (hebras - 1)/2)/hebras*2; e = abs(c); t0 = .10*e*rn.random() + .03*rn.random(); t1 = 1 - seco*rn.random()**1.5 - .10*e*rn.random(); col = np.asarray(cols[int(rn.random()*len(cols)*.999)], float)*rn.uniform(.88, 1.06); on = rn.uniform(-.10, .10); I_ = [i for i in range(n) if t0 <= T[i] <= t1]
        if len(I_) < 3: continue
        R_ = [Q[i] + np.array([-D[i][1], D[i][0]])*(c + on*math.sin(3*T[i]))*W[i]*(1 - .5/hebras) for i in I_]; k = len(I_); an = [W[i]/hebras*1.10*(1.0 if 0 < q < k - 1 else .25 if q == 0 else .04) for q, i in enumerate(I_)]
        for C in trazo(R_, an):
            mancha(m, f, C, col, mat, h + .0016*(j % 2), jit=jit)
            if dos: mancha(m, lambda x, y, hh, f=f: f(x, y, -hh), C, col*.86, mat, h + .0016*(j % 2), jit=jit)
def gota(m, p, d, r, L=1.6, col=None, mat='OroMojado', n=8):
    """Una gota que vuela: redonda adelante y con cola. d = hacia dónde va."""
    d = uni(d); S_, N_ = marco(d, Y if abs(d[1]) < .9 else X); p = np.asarray(p, float); col = OR1 if col is None else col
    m.loft([np.array([p + d*r*z + (S_*math.cos(a) + N_*math.sin(a))*r*k for a in (TAU*i/n for i in range(n))]) for z, k in ((.95, .10), (.70, .68), (.20, 1.0), (-.35, .84), (-.9*L, .34), (-1.5*L, .03))], lambda u, k, c, nn: mz(np.asarray(col)*.72, col, lim_(.5 + .6*float(nn[1]))), mat, (True, False), jit=.02)
def salpicon(m, f, x, y, r, sem=0, col=None, mat='OroMojado', h=.004, dedos=9):
    """Una mancha de pintura que cayó: cuerpo redondo, brazos y gotas sueltas alrededor."""
    rn = np.random.default_rng(sem + 900); col = OR1 if col is None else col; K = []; N = dedos*4
    for i in range(N): a = TAU*i/N; q = i % 4; K.append((a, r*(1.0 + (.85*rn.random()**1.6 if q == 0 else .12 if q in (1, 3) else -.10)*(1.0))*rn.uniform(.92, 1.06)))
    mancha(m, f, [(x + math.cos(a)*b, y + math.sin(a)*b) for a, b in K], col, mat, h, jit=.04)
    for _ in range(dedos): a = TAU*rn.random(); b = r*rn.uniform(1.5, 2.9); q = r*rn.uniform(.05, .20); mancha(m, f, [(x + math.cos(a)*b + q*math.cos(t)*(1 + .5*abs(math.cos(t - a))), y + math.sin(a)*b + q*math.sin(t)) for t in (TAU*i/7 for i in range(7))], col, mat, h, jit=.04)
