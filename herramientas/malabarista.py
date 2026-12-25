"""Salamandra Malabarista (Ciudadela del León y Fortaleza del Huargo), hecha desde cero: la reina del semáforo.

Quién es: una artista callejera de malabares con fuego. Como en la fortaleza no hay semáforos, anda con el suyo, hecho con tres faroles, y donde lo planta
empieza la función. Vanidosa y con ritmo: jura que nunca se le ha caído una bola (se le caen cuando nadie mira). Hace el número completo aunque el público
sea una piedra, y guarda como un tesoro la única moneda que le dieron, en la cinta del sombrero. Si alguien la aplaude, se le mojan los ojos.
La acompaña Foquito, una luciérnaga que se cree fuego: usa un gorro de papel con forma de llama y se mete entre las bolas para que también la lancen.
Después de la función pasa la gorra.

Lo que lleva: bolas de lava, tres clavas encendidas en un carcaj, aros de fuego que guarda en la cola, una pelota de circo para andar parada arriba, bombín,
gola, traje de rombos, pantalón bombacho con un parche, cascabeles en un tobillo y dos rombos pintados bajo los ojos.

Se modela parada en el piso, en bloques (mide 1,32 hasta la cabeza y 1,46 con el bombín; arriba de la pelota, medio bloque más). Piezas rígidas con su
punto de giro. Ejes: y arriba, +z adelante; «D» es +x. Lo que empieza con Fx son efectos que esperan escondidos (escala 0,002).

    malabarista.py          el modelo                      malabarista_cuerpo.py    guardia, caras, cola, juegos en el aire y Foquito

Uso: python3 herramientas/malabarista.py [salida.glb] [Clip,Clip...|-]     («-» = sin animaciones; por defecto arte3d/pruebas/malabarista/Salamandra_malabarista.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from escultura import *
from escultura import _quad
from raton_ladron import bola, aro, disco, costura, estrella
from zorrillo import Masa, malla, esp, simetrico, lim_, corazon_, escribe

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SALIDA = os.path.join(RAIZ, 'arte3d/pruebas/malabarista/Salamandra_malabarista.glb')
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

K0, K1, K2, K3, K4 = (rgb(c) for c in ('#9486b2', '#65597f', '#463b5c', '#2f273f', '#1c1628'))          # piel negra de volcán (con forma: nunca negro puro)
G0, G1, G2 = (rgb(c) for c in ('#bdaab8', '#968393', '#66566c'))                                        # garganta de ceniza
F0, F1, F2, F3 = (rgb(c) for c in ('#fff2a0', '#ffc62e', '#ff8a18', '#d2430c'))                          # manchas de lava
T0, T1, T2, T3 = (rgb(c) for c in ('#8ff2e2', '#34cbbb', '#1b9096', '#10565e'))                          # calipso
B0, B1, B2, B3 = (rgb(c) for c in ('#fffaea', '#f1e4c6', '#cdb98f', '#94805a'))                          # crema
R0, R1, R2, R3 = (rgb(c) for c in ('#ff9a86', '#f4543f', '#c02f28', '#741a1c'))                          # coral
O0, O1, O2, O3 = (rgb(c) for c in ('#ffe9a8', '#f4b83c', '#bc7c2a', '#764812'))                          # bronce
S0, S1, S2, S3, S4 = (rgb(c) for c in ('#f3f6fa', '#b8c0cb', '#7d8794', '#4c5460', '#2b303a'))          # acero
H0, H1, H2, H3 = (rgb(c) for c in ('#6e6a78', '#4a4654', '#322e3b', '#1e1b25'))                          # fierro
L0, L1, L2, L3 = (rgb(c) for c in ('#d99a5e', '#a86f3c', '#744826', '#402614'))                          # cuero y madera
A0, A1, A2 = (rgb(c) for c in ('#ffe06a', '#f6b81c', '#b97e0c'))                                        # amarillo semáforo
V0, V1, V2 = (rgb(c) for c in ('#e6ff9a', '#b4f03c', '#5c9a1c'))                                        # la luz de Foquito
BOCA, BOCA2, LEN, LEN2, NEGRO, BLANCO, ESCL, ESCL2 = (rgb(c) for c in ('#4a1020', '#b04438', '#ff9c7c', '#de664e', '#120d13', '#ffffff', '#fffdf0', '#e6dcd2'))
DIEN0, DIEN1 = rgb('#fffbea'), rgb('#e9d9b4')
IR = tuple(rgb(c) for c in ('#dcfcff', '#6fe2ff', '#1f9cea', '#0d3a78'))                                 # iris celeste: la parte más caliente de la llama

def materiales(m):
    m.material('Piel', (.5, .5, .5), rug=.38); m.material('Garganta', (.5, .5, .5), emis=(.040, .030, .040), rug=.45); m.material('Pinta', (.47, .47, .47), emis=(.30, .115, .010), fuerza=1.0, rug=.45)
    m.material('Tela', (.5, .5, .5), rug=.95); m.material('Cuero', (.5, .5, .5), rug=.6); m.material('Madera', (.5, .5, .5), rug=.7); m.material('Tinta', (.10, .10, .10), rug=.35); m.material('Laca', (.54, .54, .54), met=.08, rug=.24)
    m.material('Metal', (.60, .60, .62), met=.42, rug=.28); m.material('Fierro', (.52, .52, .54), met=.18, rug=.55); m.material('Oro', (.60, .58, .54), met=.36, rug=.34)
    m.material('Ojo', (.42, .42, .42), emis=(.26, .25, .24), fuerza=1.0, rug=.3); m.material('Iris', (.26, .36, .42), emis=(.05, .25, .36), fuerza=1.0, rug=.3)
    m.material('Brillo', (.05, .05, .05), emis=(1.0, 1.0, 1.0), fuerza=1.15, rug=.4); m.material('Humo', (.44, .44, .44), emis=(.20, .19, .18), rug=1.0); m.material('Papel', (.50, .50, .50), emis=(.10, .055, .010), rug=.9)
    E = lambda n, c, f=1.0: m.material(n, tuple(.05*x + .008 for x in c), emis=c, fuerza=f, rug=.7)
    E('Lava', (1.0, .34, .035), 1.1); E('Sol', (1.0, .74, .20), 1.12); E('Brasa', (1.0, .12, .020), 1.0); E('Bicho', (.62, 1.0, .16), 1.0)
    E('FarolR', (1.0, .070, .045), 1.12); E('FarolA', (1.0, .62, .060), 1.12); E('FarolV', (.12, .95, .26), 1.05)
    E('FxRojo', (1.0, .060, .040), 1.1); E('FxNaranja', (1.0, .36, .05), 1.1); E('FxSol', (1.0, .76, .18), 1.1); E('FxAgua', (.20, .66, 1.0), 1.0); E('FxRosa', (1.0, .22, .42), 1.05); E('FxHueso', (.96, .92, .82), 1.0)

# ------------------------------------------------------------------------------ colores que dependen del lugar
def piel(c, n, sem=0):
    f = .5 + .5*float(n[1]); r = ruido(c, 21, 3 + sem); b = mz(K4, K3, lim_(f*2.4)); b = mz(b, K2, lim_((f - .22)*2.0)); b = mz(b, K1, lim_((f - .50)*1.7 + .25*(r - .5))); return mz(b, K0, .32) if r > .74 and f > .45 else b
def ceniza(c, n, u=0, v=0): f = .5 + .5*float(n[1]); b = mz(mz(G2, G1, lim_(.25 + f*1.6)), G0, lim_((f - .30)*1.4)); return mz(b, G2, .35) if ruido(c, 24, 7) > .72 else b
def lava(k, n):
    """k = qué tan adentro de la mancha: 0 en el borde, 1 al medio."""
    f = .78 + .26*(.5 + .5*float(n[1])); return mz(mz(F3, F2, lim_(k*4)), mz(F1, F0, lim_((k - .55)*1.4)), lim_((k - .12)*3.2))*f
def tono(a, b, n, f0=.30, f1=.95): return mz(b, a, lim_(f0 + f1*(.5 + .5*float(n[1]))))
def cuero(c, n, u=0, v=0): f = .5 + .5*float(n[1]); r = ruido(c, 16, 5); b = mz(L3, mz(L2, L1, lim_((f - .40)*1.6)), lim_(f*1.9)); return mz(b, L0, .30) if r < .24 else b
def fierro(c, n, u=0, v=0): f = .5 + .5*float(n[1]); r = ruido(c, 26, 8); b = mz(mz(H3, H2, lim_(f*1.9)), H1, lim_((f - .40)*1.4)); return mz(b, H0, .35) if r > .74 else b
def veta(c, n, u=0, v=0): r = ruido(np.asarray(c)*V(1, .16, 1), 60, 6); f = .5 + .5*float(n[1]); return mz(mz(L2, L1, lim_(.25 + f)), L3 if r > .66 else L0, .45 if r > .66 or r < .30 else .0)
def quemado(b, c, q): return mz(b, rgb('#1a0f0c'), lim_(q))

def pellejo(m, P, cu=False, cv=False, ref=(0, 0, 0), jit=.035, col=piel, mat='Piel'): malla(m, P, lambda c, n, u, v: col(c, n), mat=mat, cu=cu, cv=cv, ref=ref, jit=jit)
def manchas(m, pieza, L, h=.0024, mat='Pinta', cols=(F3, F2, F1, F0)):
    """Manchas de lava de contorno irregular, pegadas a la piel de esa pieza (se buscan con rayos). L = [(centro, normal, radio[, estira, giro])].
    Llevan el borde quemado, el medio encendido y dos o tres gotitas alrededor."""
    if not L: return
    O, D, K = [], [], []; AN = (1.0, .80, .42, 0.0)
    for c, n, r, *k in L:
        c, n = np.asarray(c, float), uni(n); es, gi = (list(k) + [1.0, 0.0][len(k):])[:2]; S_, U_ = marco(n, Y if abs(n[1]) < .9 else Z); q = np.random.default_rng(int(abs(c @ V(7919, 104729, 1299709)*1e3)) % 100003); f = q.uniform(0, TAU, 3); nb = int(min(18, max(9, round(r/.0036)))); g0 = q.uniform(0, TAU); go = [(q.uniform(0, TAU), q.uniform(1.35, 1.75), q.uniform(.13, .24)) for _ in range(3 if r > .024 else 2 if r > .015 else 0)]
        e = lambda a, w: (lambda x, y: (S_*(x*math.cos(gi) - y*math.sin(gi)) + U_*(x*math.sin(gi) + y*math.cos(gi)))*r)(math.cos(a)*w*es, math.sin(a)*w/math.sqrt(es)); fo = lambda a: 1 + .19*math.sin(2*a + f[0]) + .13*math.sin(3*a + f[1]) + .07*math.sin(5*a + f[2])
        P = [e(g0 + TAU*j/nb, fo(g0 + TAU*j/nb)*w) for w in AN for j in range(nb)] + [e(a + dx, w) for a, w, z in go for dx in (0,)]; K.append((c, n, r, nb, go, len(O), len(P))); O += [c + p for p in P]; D += [n]*len(P)
    O0 = np.array(O); D = np.array(D); R = [None]*len(O0); ce = np.concatenate([np.repeat(k[0][None], k[6], 0) for k in K])
    for enc in (1.0, .82, .62, .40, .05):          # lo que cae fuera de la pieza se encoge hacia el centro hasta que toque
        i_ = [i for i, x in enumerate(R) if x is None]
        if not i_: break
        Q = ce[i_] + (O0[i_] - ce[i_])*enc; T = m.pegar([pieza], Q + D[i_]*.085, -D[i_], .175)
        for i, x in zip(i_, T): R[i] = x
    m.en(pieza)
    for c, n, r, nb, go, i0, _ in K:
        G = [[R[i0 + a*nb + j] for j in range(nb)] for a in range(len(AN))]
        if any(x is None for y in G for x in y): continue
        hs = (-.0040, .55*h, h, h*1.2); P = [np.array([x[0] + uni(x[1] + n)*hs[a] for x in y]) for a, y in enumerate(G)]
        for a in range(3):
            for j in range(nb):
                p = [P[a][j], P[a][(j + 1) % nb], P[a + 1][(j + 1) % nb], P[a + 1][j]]; ca, cb = cols[a], cols[a + 1]; _quad(m, p, n, lambda q, nn, u, v, ca=ca, cb=cb, j=j: mz(ca, cb, .35 + .30*((j*7) % 3)/2)*(.84 + .20*(.5 + .5*float(nn[1]))), mat, 0, 0, 1.0, .03)
        for (a, w, z), x in zip(go, R[i0 + 4*nb:]):
            if x is not None: m.gema(x[0], x[1], r*z, r*z*.40, cols[2], mat, n=7, h2=r*z*.3)
def verruga(m, p, n, r, col=F1): m.gema(np.asarray(p, float), n, r, r*.42, col, 'Pinta', n=7, h2=r*.3)
def placa_(c, n, arriba=Y):
    """Un plano apoyado en la superficie: E(x, y, h)."""
    n = uni(n); t = uni(np.cross(arriba, n)); u = np.cross(n, t); return lambda x, y, h=0.0: np.asarray(c, float) + t*x + u*y + n*h
def remache(m, p, n, r=.0095, col=O1, mat='Oro'): m.gema(p, n, r, r*.62, col, mat, n=8)
def pompon(m, c, r, a=R1, b=R0, mat='Tela', sem=0, n=34):
    """Un pompón de lana: una bola con mechones cortos y gordos para todos lados."""
    c = np.asarray(c, float); bola(m, c, r*.80, lambda u, k, q, n_: tono(a, R2 if a is R1 else a*.7, n_), mat, n=10); g = math.pi*(3 - math.sqrt(5))
    for i in range(n): y = 1 - 2*(i + .5)/n; h = math.sqrt(1 - y*y); d = V(h*math.cos(g*i + sem), y, h*math.sin(g*i + sem)); m.mechon(c + d*r*.62, uni(d + V(.10*math.sin(i*2.3), .10*math.cos(i*1.7), 0)), r*.46, r*.40, r*.26, a, b if i % 3 else a, arriba=Y if abs(y) < .8 else X, mat=mat, perfil=((0, .9), (.45, 1), (.8, .72), (1, .30)), jit=.06)
def llama(m, p, d, L, w, n=5, sem=0, mats=('Lava', 'Sol'), fuera=.55, grupo=None):
    """Una llama de lenguas: las de afuera naranjas y la de adentro clara. grupo = en qué pieza va."""
    if grupo: m.en(grupo)
    p, d = np.asarray(p, float), uni(d); S_, N_ = marco(d, Z if abs(d[2]) < .9 else Y); r = np.random.default_rng(sem)
    for k in range(n): g = TAU*(k + r.uniform(-.2, .2))/n; o = S_*math.cos(g) + N_*math.sin(g); q = r.uniform(.68, 1.0); m.mechon(p + o*w*.38, uni(d + o*fuera*.55), L*q, w*.62, w*.34, F2, F1, arriba=o, dobla=-o*.24*L/max(L, 1e-6) + S_*r.uniform(-.12, .12), mat=mats[0], perfil=((0, .60), (.26, 1), (.62, .62), (1, .02)), jit=0, jit_p=0)
    m.mechon(p, d, L*1.10, w*.58, w*.50, F1, F0, arriba=N_, dobla=S_*r.uniform(-.10, .10), mat=mats[1], perfil=((0, .70), (.28, 1), (.62, .58), (1, .02)), quilla=1, jit=0, jit_p=0)

# ------------------------------------------------------------------------------ cabeza de salamandra: ancha, aplastada y sonriente
CUE = V(0, 1.005, -.015); HC = V(0, 1.155, .035); TOE = 13.0; RO = .0770; EC = {'D': V(.134, 1.222, .156), 'I': V(-.134, 1.222, .156)}
CAB = Masa(elip((0, 1.172, .010), (.222, .152, .190)), (elip((0, 1.108, .150), (.186, .092, .154)), .10), (elip((.140, 1.102, .068), (.102, .089, .136)), .07), (elip((-.140, 1.102, .068), (.102, .089, .136)), .07),
           (elip((.112, 1.266, .096), (.082, .046, .080)), .05), (elip((-.112, 1.266, .096), (.082, .046, .080)), .05), (elip((.150, 1.192, -.100), (.074, .070, .104)), .06), (elip((-.150, 1.192, -.100), (.074, .070, .104)), .06))
def cara_(az, el, sube_=0.0): return CAB.desde(HC, az, el, sube_)
AB_ = 82.0
def boca_y(a): return 1.070 + .076*(min(abs(a), AB_)/AB_)**2.2
def boca_p(a, sube_=0.0, dy=0.0): return CAB.rayo(V(0, boca_y(a) + dy, HC[2]), rumbo(a, 0), .9, sube_)
def boca_el(a, dy=0.0): d = boca_p(a, 0, dy) - HC; return math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
AZ_ = simetrico([0, 4, 8, 12, 16, 20.5, 25, 30, 36, 42, 49, 57, 65, 73, 82, 91, 101, 112, 124, 137, 151, 166]) + [180]
P_CAB = [(s*a, e, r, *k) for s in (1, -1) for a, e, r, *k in ((128, 14, .064, 1.35, s*.2), (106, -12, .030, 1.6, s*.3), (146, 48, .046, 1.35, s*.5), (73, -4, .0200, 1.6, -s*.5), (62, 66, .036, 1.4), (156, -8, .036, 1.4), (98, 44, .030, 1.2), (14, 22, .0165, 1.6, s*.9))] + [(0, 42, .030, .60), (180, 74, .042, 1.3), (180, 24, .042, 1.5), (180, -22, .030, 1.5), (47, 11, .0090), (-50, 13, .0100)]

def cabeza(m):
    m.pieza('Cuello', (0, .930, .000), 'Pecho'); G_ = np.array([[V(math.sin(a)*w, y, z + math.cos(a)*w*.92) for a in (TAU*j/20 for j in range(20))] for y, z, w in ((.890, .000, .092), (.930, .002, .088), (.970, .008, .092), (1.010, .016, .104), (1.050, .026, .118))]); pellejo(m, G_, cv=True, ref=(0, .97, 0), col=lambda c, n: ceniza(c, n) if c[2] > .04 else piel(c, n))
    m.pieza('Cabeza', tuple(CUE), 'Cuello'); az = AZ_; bo = {a: boca_el(a) for a in az if abs(a) <= AB_}
    lo = lambda a: bo[a] if abs(a) <= AB_ else bo[AB_] - (bo[AB_] + 74)*suave((abs(a) - AB_)/24); fr = (0, .035, .08, .14, .21, .29, .38, .48, .59, .71, .84, 1.0)
    P = np.array([[cara_(a, lo(a) + (88 - lo(a))*f) for a in az] for f in fr]); pellejo(m, P, cv=True, ref=HC, col=lambda c, n: mz(piel(c, n), K1, .35*lim_((c[2] - .18)/.10))); manchas(m, 'Cabeza', [(cara_(a, e), CAB.normal(cara_(a, e)), *k) for a, e, *k in P_CAB])
    m.tubo([boca_p(a, .0010) for a in np.linspace(-80, 80, 37)], [.0025] + [.0066]*35 + [.0025], [K2, K1, K1, K2], 'Piel', n=5, jit=.02); as_ = np.linspace(-80, 80, 33); bp = np.array([boca_p(a, -.003) for a in as_]); ce = V(0, 1.102, .035)
    malla(m, np.array([bp*(1 - f) + (ce + V(0, .020*math.sin(math.pi*f), 0))*f for f in (0, .10, .40, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*2.2)), 'Piel', ref=lambda c: -Y, jit=.03); dientes(m, 1); malla(m, np.array([[V(x, y, -.050 + .55*abs(x)) for x in np.linspace(-.185, .185, 9)] for y in (1.015, 1.06, 1.11, 1.17)]), lambda c, n, u, v: mz(BOCA, NEGRO, .45), 'Piel', ref=lambda c: Z, jit=.02)
    for s in (1, -1):                                                              # ollares con una brasa adentro
        p = cara_(s*9.5, 7.5); n = CAB.normal(p); t = uni(V(s*.8, .30, .1) - n*np.dot(V(s*.8, .30, .1), n)); w = np.cross(n, t); m.loft([ovalo(p - n*.004, t, w, .0165, .0114, n=10), ovalo(p + n*.0055, t, w, .0140, .0092, n=10), ovalo(p + n*.0060, t, w, .0105, .0062, n=10), ovalo(p + n*.0020, t, w, .0085, .0046, n=10)], lambda u, k, c, n_: K1 if u < .6 else K4, 'Piel', (True, True), jit=.03); m.loft([ovalo(p + n*.0024, t, w, .0060, .0028, n=7), ovalo(p + n*.0034, t, w, .0045, .0018, n=7)], F3, 'Brasa', jit=0)
    for s in (1, -1):
        for a, e, r in ((112, 20, .0110), (124, 26, .0135), (138, 20, .0115), (130, 2, .0110), (144, 6, .0090), (116, 4, .0090)): q = cara_(s*a, e); verruga(m, q, CAB.normal(q), r, F0 if r > .011 else F1)          # la glándula de atrás del ojo
        for a, e, r in ((24, 1, .0045), (30, 6, .0038), (35, -2, .0036)): q = cara_(s*a, e); m.gema(q, CAB.normal(q), r, .0022, K0, 'Piel', n=6)
        # la pintura de la función: un rombo largo bajo cada ojo
        q = lambda x, y, h: CAB.desde(HC, s*39 + x, 1.5 + y, h); m.loft([np.array([q(x*k, y*k, h) for x, y in ((0, 11.5), (4.4, 0), (0, -13.5), (-4.4, 0))]) for k, h in ((1, -.002), (1, .0022), (.80, .0030))], T1 if s > 0 else R1, 'Laca', (False, True), jit=0)
    mandibula(m); ojos(m); bombin(m)

FILA = ((4.6, .017, .0088), (13.5, .018, .0090), (22.5, .021, .0092), (32, .018, .0092), (42, .016, .0088), (52, .014, .0082), (62, .011, .0072))
def dientes(m, sg):
    for i, (a, L, w) in enumerate(FILA):
        for s in (1, -1):
            if sg < 0 and i in (0, 3): continue
            a_ = s*(a + (0 if sg > 0 else 4.0)); oro = sg > 0 and i == 2 and s < 0; L_ = L*(1.15 if oro else (1 if sg > 0 else .80)); p = boca_p(a_, -.0078, .006*sg); f = uni(rumbo(a_, 0)); m.mechon(p, uni(V(0, -sg, 0) + f*.12), L_, w*(1.12 if oro else 1), w*.66, O2 if oro else DIEN1, O0 if oro else DIEN0, arriba=f, perfil=((0, 1), (.45, .95), (.80, .66), (1, .18)), quilla=1, mat='Oro' if oro else 'Tela', jit=.02)

def mandibula(m):
    m.pieza('Mandibula', (0, 1.124, -.010), 'Cabeza'); az = simetrico([0, 4, 8, 12.5, 17, 22, 28, 35, 43, 52, 61, 70, 79]); fr = (0, .07, .18, .36, .62, 1.0); bo = {a: boca_el(a, -.0032) for a in az}
    malla(m, np.array([[cara_(a, bo[a] + (-80 - bo[a])*f, -.0015) for a in az] for f in fr]), lambda c, n, u, v: mz(ceniza(c, n), piel(c, n), .75*lim_((abs(c[0]) - .130)/.05)), 'Garganta', ref=HC, jit=.035)
    m.tubo([boca_p(a, .0006, -.0035) for a in np.linspace(-79, 79, 35)], [.0025] + [.0064]*33 + [.0025], [G2, G1, G1, G2], 'Garganta', n=5, jit=.02)
    bp = np.array([boca_p(a, -.004, -.0035) for a in np.linspace(-78, 78, 29)]); ce = V(0, 1.074, .035); malla(m, np.array([bp*(1 - f) + (ce - V(0, .027*math.sin(math.pi*f), 0))*f for f in (0, .10, .42, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*2.0)), 'Piel', ref=lambda c: Y, jit=.03); dientes(m, -1)
    m.pieza('Lengua', (0, 1.064, .060), 'Mandibula'); q = lambda z, a, h, y: ovalo((0, y, z), X, Y, a, h, h*.7, n=10, fase=.5, p=2.4); m.loft([q(.044, .052, .011, 1.062), q(.124, .068, .014, 1.060), q(.190, .066, .014, 1.057), q(.238, .050, .011, 1.055), q(.264, .026, .007, 1.054)], lambda u, k, c, n: LEN if n[1] > .3 else LEN2, 'Garganta')
    for s, l in ((1, 'D'), (-1, 'I')):
        p = boca_p(s*79, .002); m.pieza('Comisura' + l, p, 'Cabeza'); n = CAB.normal(p); d = uni(V(s*.15, .45, -1) - n*np.dot(V(s*.15, .45, -1), n)); m.tubo([p - d*.014 - n*.003, p + d*.004 - n*.002, p + d*.013 + Y*.002 - n*.002, p + d*.020 + Y*.007 - n*.003], [.0045, .0064, .0050, .0010], K2, 'Piel', n=5, jit=.02)
        c = V(s*.166, 1.156, .092); m.pieza('Cachete' + l, c, 'Cabeza'); bola(m, c, (.040, .036, .052), lambda u, k, q, n: piel(q, n), 'Piel', n=11)
        for i, (a, e, r) in enumerate(((0, .10, .0135), (.42, -.30, .0076), (-.40, -.34, .0085))): d = uni(V(s*(.70 + a*.5), e + .25, .62 - a*.6)); verruga(m, c + d*V(.040, .036, .052), d, r*.8, F1)

def ojos(m):
    """Ojos celestes grandes, medio saltones; la ceja es la mancha de lava que tienen las salamandras de fuego sobre el ojo."""
    m.ojo = {}
    def capa(c, r, f0, f1, nf, l0=-84, l1=84, nl=13): return np.array([[c + r*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for b in np.radians(np.linspace(l0, l1, nl))] for a in np.radians(np.linspace(f0, f1, nf))])
    def anillos(c, r, an, n=22): return np.array([[c + r*V(math.sin(math.radians(a))*math.cos(g), math.sin(math.radians(a))*math.sin(g), math.cos(math.radians(a))) for g in (TAU*(k + .5)/n for k in range(n))] for a in an])
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l]; m.ojo[l] = dict(c=c, s=s); I0, I1, I2, I3 = IR; m.pieza('Ojo' + l, c, 'Cabeza'); malla(m, anillos(c, RO + .0110, (66, 80, 98, 120, 145, 179), 20), lambda p, n, u, v: K3 if u < .2 else piel(p, n), 'Piel', cv=True, ref=c)
        m.pieza('Globo' + l, c, 'Ojo' + l); P = anillos(c, RO, (.4, 11, 20, 28, 35, 39.5, 56, 76, 100, 140, 179)); cols = (I0, I0, I1, I2, I3)
        for i in range(10): malla(m, P[i:i + 2], (lambda q, i=i: (lambda p, n, u, v: mz(mz(q, I0, .55*lim_((c[1] - p[1])/.03)), I2, .40*(int(v*22) % 2 == 0)*(i in (2, 3))) if q is not I3 else I3))(cols[i]) if i < 5 else (ESCL if i < 7 else ESCL2), 'Iris' if i < 5 else 'Ojo', cv=True, ref=c, jit=.04 if i < 4 else .01)
        S = lambda x, y, h=0.0: c + (RO + h)*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y)))
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); f = lambda k, h: np.array([S(14.5*k*math.cos(g), 16.5*k*math.sin(g), h) for g in (TAU*(j + .5)/16 for j in range(16))]); m.loft([f(1.0, -.001), f(1.0, .0030), f(.55, .0040), f(.05, .0043)], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-14, 17, 8.4), (12, -14, 4.2), (-1, 28, 2.6)): f = lambda k, h: np.array([S(x + a*k*math.cos(t), y + a*k*math.sin(t), h) for t in (TAU*(j + .5)/9 for j in range(9))]); m.loft([f(1, .0050), f(1, .0072), f(.5, .0082)], BLANCO, 'Brillo', jit=0, jit_p=0)
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + .0080; malla(m, capa(c, r, 0, sg*150, 9), lambda p, n, u, v, sg=sg: K4 if u < .10 else (mz(K1, K2, lim_(u*1.6)) if sg > 0 else mz(K1, K2, .5)), 'Piel', ref=c); malla(m, capa(c, r - .004, 0, sg*40, 3), K4, 'Piel', ref=c, dentro=True)
            bs = np.radians(np.linspace(-88, 88, 15)); m.tubo([c + (r + .0010)*V(math.sin(b), 0, math.cos(b)) for b in bs], [.003] + [.0072 if sg > 0 else .0056]*13 + [.003], K4 if sg > 0 else K3, 'Piel', n=5, jit=.02)
            if sg > 0:
                for a, b, k in ((30, -30, .0078), (46, 6, .0092), (34, 34, .0074)): a, b = math.radians(a), math.radians(b); d = V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)); verruga(m, c + d*r, d, k, F2)
                for k, (g, L) in enumerate(((54, .030), (68, .037), (82, .040))): b = math.radians(s*g); q = c + (RO + .009)*V(math.sin(b), 0, math.cos(b)); m.mechon(q - V(s*.008, 0, -.004), uni(V(s*(.55 + .2*k), .85 - .22*k, .35)), L, .0062, .0040, K4, K4, arriba=Y, dobla=(0, .30, 0), mat='Tinta')          # pestañas de artista
        m.pieza('Ceja' + l, c, 'Ojo' + l); r = RO + .022
        for k, (x0, x1, a0, a1, w) in enumerate(((-50, -14, 44, 57, .0175), (-20, 26, 56, 58, .0235), (20, 60, 57, 44, .0170))):
            secs = []
            for u in np.linspace(0, 1, 5): b, e = math.radians((x0 + (x1 - x0)*u)*s), math.radians(a0 + (a1 - a0)*u); o = V(math.sin(b), math.cos(b)*math.sin(e), math.cos(b)*math.cos(e)); up = uni(V(0, math.cos(e), -math.sin(e))); w_ = w*(.50 + .50*math.sin(math.pi*min(1, .15 + u*.70))) if k == 1 else w*(.36 + .64*(u if k == 0 else 1 - u)); secs.append(np.array([c + o*(r - .013) + up*w_, c + o*(r + .010) + up*w_*.40, c + o*(r + .008) - up*w_*.55, c + o*(r - .013) - up*w_]))
            m.loft(secs, lambda u, k_, q, n, k=k: lava(.95 if k == 1 else .62, n), 'Pinta', jit=.06)
        fr = S(0, 0); sup = lambda x, y, h=.022: S(x, y, h)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -10 + 26*math.cos(math.radians(x*2.05))) for x in np.linspace(-42, 42, 9)], [.003] + [.0105]*7 + [.003], F2, 'Pinta', n=5, jit=0)
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); [m.tubo([sup(-29*k, -29), sup(0, 0, .025), sup(29*k, 29)], [.008, .0100, .008], F2, 'Pinta', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); m.loft([np.array([sup(40*math.cos(t), 40*math.sin(t), h) for t in (TAU*(j + .5)/18 for j in range(18))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0); m.tubo([sup((4 + k)*math.cos(k*.52), (4 + k)*math.sin(k*.52), .017) for k in range(33)], [.0054]*32 + [.002], IR[3], 'Piel', n=4, jit=0)
        m.pieza('Corazon' + l, fr, 'Ojo' + l, .002); Q = corazon_(); m.loft([np.array([sup(x*2.3*k, (y + 1.5)*2.3*k, h) for x, y in Q]) for k, h in ((1, .006), (1, .017), (.72, .023), (.05, .025))], [F3, F2, F1], 'FxRojo', (False, True), jit=.02)
        m.pieza('Estrella' + l, fr, 'Ojo' + l, .002); st = lambda k, h: np.array([sup((34 if j % 2 == 0 else 15)*k*math.sin(TAU*j/10), (34 if j % 2 == 0 else 15)*k*math.cos(TAU*j/10), h) for j in range(10)]); m.loft([st(1, .006), st(1, .016), st(.6, .022), st(.05, .025)], [O1, O0, O0], 'FxSol', (False, True), jit=0)
        m.pieza('Agua' + l, c, 'Ojo' + l, .002); m.tubo([c + (RO + .012)*V(math.sin(b), -.30 - .20*math.cos(b*1.1), math.cos(b)*.92) for b in np.radians(np.linspace(-46, 46, 9))], [.003, .010, .014, .016, .017, .016, .014, .010, .003], BLANCO, 'FxAgua', n=6, jit=0, aplana=.8)

BOM, BEJE = V(-.034, 1.300, .012), uni(V(-.20, 1, -.10))
def bombin(m):
    """El bombín, chueco a propósito: calipso, con cinta coral, un hoyo quemado y en la cinta la única moneda que le han dado."""
    m.pieza('Bombin', BOM, 'Cabeza'); e = BEJE; S_, N_ = marco(e, Z); r = .118; an = lambda k, y, n=22, a=1.0: np.array([BOM + e*y + (S_*math.cos(g) + N_*math.sin(g)*1.10)*r*k for g in (TAU*(j + .5)/n for j in range(n))]); col = lambda u, k, c, n: tono(T1, T3, n, .05, 1.0)
    m.loft([an(.98, -.004), an(1.02, .022), an(1.02, .050), an(.95, .080), an(.76, .106), an(.46, .122), an(.05, .127)], col, 'Tela', (False, True), jit=.045)
    al = lambda g: 1.0 if False else (.010*abs(math.cos(g))**1.5)                  # el ala, doblada a los lados
    ala = lambda k, y: np.array([BOM + e*(y + (k - 1)*.10*abs(math.cos(g))**1.6) + (S_*math.cos(g) + N_*math.sin(g)*1.12)*r*k for g in (TAU*(j + .5)/26 for j in range(26))]); m.loft([ala(.96, -.012), ala(1.30, -.012), ala(1.52, -.004), ala(1.55, .004), ala(1.50, .007), ala(1.28, .000), ala(1.00, .002)], lambda u, k, c, n: tono(T2, T3, n, .15, .95), 'Tela', (False, False), jit=.045)
    q = ala(1.555, .000); m.tubo(list(q) + [q[0]], [.0062]*27, T0, 'Tela', n=5, tapas=(False, False)); cin = lambda k, y: an(k, y, 22); m.loft([cin(1.035, .004), cin(1.060, .007), cin(1.056, .046), cin(1.030, .049)], lambda u, k, c, n: tono(R1, R2, n), 'Tela', (False, False), jit=.04)
    g = math.atan2(1.0, -.36); o = S_*math.cos(g) + N_*math.sin(g)*1.10; p = BOM + e*.040 + o*r*1.075; n = uni(o + e*.10); disco(m, p + n*.004, n, .0345, .0044, O1, 'Oro', n=20, col_canto=O2, arriba=e); aro(m, p + n*.0082, n, .0315, .0032, O0, 'Oro', n=20, n2=5, arriba=e); t_ = np.cross(e, n); st = lambda k, h: np.array([p + n*h + (t_*math.sin(TAU*j/10) + e*math.cos(TAU*j/10))*(.0215 if j % 2 == 0 else .0092)*k for j in range(10)]); m.loft([st(1, .0080), st(1, .0104), st(.55, .0122)], O3, 'Oro', (False, True), jit=.02)          # la moneda
    g = math.radians(152); o = S_*math.cos(g) + N_*math.sin(g)*1.10; p = BOM + e*.082 + o*r*.93; n = uni(o + e*.45); E = placa_(p, n); bo = lambda k, h: np.array([E(math.cos(a)*.0190*k*(1 + .18*math.sin(a*5)), math.sin(a)*.0175*k*(1 + .14*math.sin(a*4 + 1)), h) for a in (TAU*(j + .5)/12 for j in range(12))]); m.loft([bo(1.2, .0010), bo(1.08, .0040), bo(.88, .0044)], F2, 'Brasa', (False, False), jit=0); m.loft([bo(.95, .0024), bo(.05, .0030)], K4, 'Tinta', (False, True), jit=0)

# ------------------------------------------------------------------------------ tronco de acróbata
TOR = Masa(elip((0, .540, -.006), (.148, .086, .126)), (elip((0, .640, .000), (.112, .092, .098)), .06), (elip((0, .790, .002), (.150, .126, .120)), .08), (elip((.128, .880, -.006), (.063, .056, .062)), .05), (elip((-.128, .880, -.006), (.063, .056, .062)), .05), (elip((0, .945, .002), (.085, .070, .080)), .05))
def tor(y, az, sube_=0.0): return TOR.rayo(V(0, y, 0), rumbo(az, 0), .6, sube_)
def tope(az, el, sube_=0.0): return TOR.desde(V(0, .810, 0), az, el, sube_, .7)
VUELTA = [360*k/32 for k in range(32)]
P_TOR = [(y, 180 + s*a, *k) for s in (1, -1) for y, a, *k in ((.866, 36, .046, 1.35, s*.6), (.790, 17, .032, 1.3), (.768, 52, .036, 1.4, -s*.3), (.704, 28, .034, 1.3))]

def rombos(m, f, nj, vs, cols, mat='Tela', ref=(0, 0, 0), jit=.05, si=None):
    """Tela de rombos cosidos: f(ángulo, altura) da la superficie; vs = alturas de las puntas. Cada rombo es una sola cara doblada al medio."""
    da = 360/nj; r = np.asarray(ref, float)
    for i in range(len(vs) - 2):
        for j in range(nj):
            a = da*(j + .5*(i % 2)); c = cols[(j*2 + (i % 2)*3 + (i//2)*2) % len(cols)] if not callable(cols) else cols(i, j)
            A, B, C, D = f(a, vs[i]), f(a + da/2, vs[i + 1]), f(a, vs[i + 2]), f(a - da/2, vs[i + 1])
            if si is not None and not si((A + B + C + D)/4): continue
            for t in ((A, B, C), (A, C, D)): ce = sum(t)/3; _quad(m, list(t), ce - V(r[0], ce[1], r[2]), lambda c_, n, u, v, c=c: tono(c, c*.62, n, .25, .95), mat, 0, 0, 1.0, jit)

def tronco(m):
    m.pieza('Cadera', (0, .530, -.005), 'Salamandra'); m.pieza('Cintura', (0, .620, .000), 'Cadera'); m.pieza('Pecho', (0, .720, .000), 'Cintura'); m.pieza('Torax', (0, .800, .004), 'Pecho')
    col = (T1, A1, T2, B0); f = lambda a, y: tor(y, a, .006); esc = lambda c: c[2] > -.045 or c[1] < .66          # espalda descubierta
    m.en('Cintura'); pellejo(m, np.array([[tor(y, a, -.002) for a in VUELTA] for y in (.560, .600, .640, .680, .715, .745)]), cv=True, ref=(0, .65, 0)); rombos(m, f, 14, np.linspace(.545, .765, 9), col, ref=(0, .65, 0), si=esc)
    m.en('Pecho'); g = lambda a, v: tor(v, a, .007) if v <= .860 else tope(a, (v - .860)*420, .007); P = np.array([[tor(y, a, -.001) for a in VUELTA] for y in (.700, .735, .770, .805, .840)] + [[tope(a, e, -.001) for a in VUELTA] for e in (10, 24, 38, 52, 66, 80)]); pellejo(m, P, cv=True, ref=(0, .81, 0)); manchas(m, 'Pecho', [(tor(y, a), TOR.normal(tor(y, a)), *k) for y, a, *k in P_TOR]); rombos(m, g, 14, np.linspace(.705, .985, 11), col, ref=(0, .80, 0), si=lambda c: c[2] > -.030)
    for s in (1, -1):                                                              # ribete del escote de atrás y botones de concha
        Q = [tor(y, s*a, .012) for y, a in ((.655, 172), (.690, 150), (.730, 128), (.780, 114), (.830, 108))] + [tope(s*106, e, .012) for e in (16, 34)]; m.tubo(Q, [.0055]*7, R1, 'Tela', n=5)
    pantalon(m); faja(m); tirantes(m); gola(m); carcaj(m)
    m.en('Torax')
    for i, y in enumerate((.868, .800, .732)): pompon(m, tor(y, 0, .026), .031 - .002*i, sem=i*1.3)          # tres pompones

def rayas(k, n): return tono(R1, R2, n, .20, .95) if (k // 2) % 2 == 0 else tono(B0, B2, n, .25, .95)
def pantalon(m):
    """La parte de arriba del bombacho; cada pierna lleva la suya."""
    m.en('Cadera'); A = [360*j/36 for j in range(36)]; P = np.array([[V(0, .452, -.004)]*36] + [[tor(max(.505, y), a, .020 + .010*math.sin(math.radians(a*9)))*V(1, 0, 1) + Y*y for a in A] for y in (.462, .490, .525, .565, .602)]); P[1] = V(0, .462, -.004) + (P[1] - V(0, .462, -.004))*.86
    malla(m, P, lambda c, n, u, v: rayas(int(v*36), n), 'Tela', cv=True, ref=(0, .53, 0), jit=.05)

def faja(m):
    """La faja coral: tres vueltas, un nudo al costado y dos puntas con flecos."""
    m.en('Cadera'); A = [360*j/34 for j in range(34)]
    for k, (y, h, sb, ti) in enumerate(((.590, .018, .026, 5), (.612, .019, .031, -6), (.634, .015, .026, 4))): yy = lambda a: y + math.sin(math.radians(a + 50*k))*ti*.0011; P = np.array([[tor(yy(a) + h*f, a, sb + .003*math.sin(math.radians(a*5 + 90*k))) for a in A] for f in (-1, -.35, .35, 1)]); pano(m, P, normales(P, (0, y, 0), cv=True), .0070, lambda c, n, u, v, k=k: tono(R1, R2, n) if abs(u - .5) < .3 else R2, cv=True, dorso=R3)
    p = tor(.608, -64, .046); m.pieza('NudoFaja', p, 'Cadera'); bola(m, p, (.030, .027, .022), lambda u, k, c, n: tono(R0, R1, n), 'Tela', eje=Y, n=10); o = uni(V(p[0], 0, p[2]))
    for i, (d, L) in enumerate(((V(-.34, -1, .20), .215), (V(-.62, -.85, -.10), .170))):
        d = uni(d); m.pieza(f'Punta{"XY"[i]}', p + d*.012, 'NudoFaja'); S_, N_ = marco(d, o); secs = [biselada(p + d*L*u + N_*.012*math.sin(u*5 + i), S_, N_, .017 + .016*u, .0042, .5) for u in (0, .25, .5, .75, 1)]; m.loft(secs, lambda u, k, c, n: quemado(tono(R1, R2, n), c, (u - .72)*3), 'Tela', jit=.05); [m.tubo([p + d*L + S_*x, p + d*(L + .022 + .006*(j % 2)) + S_*x*1.15], [.0040, .0030], [mz(R3, NEGRO, .5), NEGRO], 'Tela', n=4) for j, x in enumerate(np.linspace(-.028, .028, 7))]; [m.gema(p + d*(L + .025) + S_*x, d, .0050, .0050, F2, 'Lava', n=5) for x in (-.020, .010)]

def tirantes(m):
    m.en('Pecho')
    for s in (1, -1):
        Q = [tor(.628, s*34, .036), tor(.680, s*33, .024), tor(.740, s*33, .022), tor(.800, s*35, .021)] + [tope(s*a, e, .021) for a, e in ((40, 16), (50, 36), (72, 54), (112, 56), (140, 40), (152, 18))] + [tor(y, s*a, .020) for y, a in ((.780, 158), (.710, 166), (.640, 172))]; banda(m, Q, [TOR.normal(q) for q in Q], .0145, .0042, lambda u, k, c, n: tono(R1, R2, n), 'Tela'); q = tor(.640, s*34, .044); disco(m, q, TOR.normal(q), .0150, .0040, O1, 'Oro', n=12, col_canto=O2); [m.gema(q + TOR.normal(q)*.0045 + uni(np.cross(Y, TOR.normal(q)))*x, TOR.normal(q), .0024, .0010, O3, 'Tinta', n=5) for x in (.0045, -.0045)]

def gola(m):
    """El cuello de payaso: dos pisos de tela plisada, con el borde coral."""
    m.pieza('Gola', (0, .958, .004), 'Pecho'); N_ = 16
    for piso, (y, r0, r1, amp, fase) in enumerate(((.948, .082, .212, .0215, 0.0), (.982, .080, .168, .0170, .5))):
        nc = N_*6; F_ = (0, .22, .5, .78, .94, 1.0); P = np.array([[V(math.sin(a)*(r0 + (r1 - r0)*f), y - .030*f*f + amp*(.25 + .75*f)*math.sin(N_*a + fase*TAU + .5*math.sin(N_*a)), .004 + math.cos(a)*(r0 + (r1 - r0)*f)*.95) for a in (TAU*j/nc for j in range(nc))] for f in F_])
        ul = normales(P, (0, y - .5, 0), cv=True); ul = ul*np.sign(ul[..., 1:2] + 1e-9); pano(m, P, ul, .0050, lambda c, n, u, v: tono(R1, R2, n) if u > .84 else tono(B0, B2, n, .10, 1.05), 'Tela', cv=True, dorso=lambda c, n, u, v: R2 if u > .84 else B2, borde=R1, jit=.03)
    aro(m, V(0, .966, .004), Y, .088, .0125, R1, 'Tela', n=20, n2=6)

CARC, CARE = V(.004, .640, -.150), uni(V(.46, 1, -.14))
def carcaj(m):
    """Un carcaj de cuero chamuscado para las tres clavas, cruzado en la espalda."""
    m.pieza('Carcaj', V(.02, .78, -.130), 'Pecho'); e = CARE; S_, N_ = marco(e, Z); an = lambda k, y, n=14: np.array([CARC + e*y + (S_*math.cos(g)*1.25 + N_*math.sin(g))*.054*k for g in (TAU*(j + .5)/n for j in range(n))]); m.loft([an(.62, -.010), an(.84, .000), an(.96, .080), an(1.04, .190), an(1.10, .262), an(1.02, .262), an(.90, .200)], lambda u, k, c, n: quemado(cuero(c, n), c, (u - .52)*2.2), 'Cuero', (True, False), jit=.05); [m.tubo(list(an(k, y)) + [an(k, y)[0]], [.0080]*15, c, 'Cuero', n=5, tapas=(False, False)) for k, y, c in ((.90, .022, L3), (1.12, .256, L0))]
    m.loft([an(.94, .200), an(.05, .202)], K4, 'Tinta', (False, True), jit=0); [remache(m, CARC + e*.110 + (S_*math.cos(g)*1.25 + N_*math.sin(g))*.056, S_*math.cos(g) + N_*math.sin(g), .0085) for g in np.radians((200, 250, 290, 340))]
    Q = [CARC + e*.215 + V(-.03, .012, .040)] + [tope(a, el, .030) for a, el in ((118, 52), (78, 62), (44, 50), (26, 24))] + [tor(y, a, .030) for y, a in ((.800, 8), (.735, -14), (.690, -44), (.665, -84), (.655, -128))] + [CARC + e*.030 + V(-.03, .010, .030)]; m.en('Pecho'); banda(m, Q, [TOR.normal(q) for q in Q], .0130, .0046, lambda u, k, c, n: L2 if k in (1, 2) else L3, 'Cuero'); m.carcaj = dict(c=CARC + e*.060, e=e, S=S_, N=N_)

# ------------------------------------------------------------------------------ brazos largos, con mangas cortas a rayas, y manos de yemas encendidas
S_J, E_J, W_J = V(.186, .884, -.006), V(.300, .690, -.042), V(.344, .486, .058)
def brazos(m):
    m.brazo, m.mano = {}, {}
    for s, l in ((1, 'D'), (-1, 'I')):
        Ho, E0, W0 = esp(S_J, s), esp(E_J, s), esp(W_J, s); d = uni(E0 - Ho); d2 = uni(W0 - E0); m.brazo[l] = dict(S=Ho, E=E0, W=W0); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; eje = lambda A, D: (lambda c: c - A - D*float((c - A) @ D)); an = lambda A, B, t, w, h, a, b, n=16: np.array([mz(A, B, t) + a*math.cos(g)*w + b*math.sin(g)*h for g in (TAU*j/n for j in range(n))])
        m.pieza('Brazo' + l, Ho, 'Pecho'); sec = [(-.30, .030, .030), (-.18, .052, .051), (-.02, .061, .060), (.20, .058, .059), (.45, .049, .053), (.70, .043, .045), (.90, .040, .040), (1.02, .037, .037), (1.10, .026, .026), (1.14, .012, .012)]; 
        pellejo(m, np.array([an(Ho, E0, t, w, h, o, f) for t, w, h in sec]), cv=True, ref=eje(Ho, d)); manchas(m, 'Brazo' + l, [(mz(Ho, E0, t) + uni(o*a + f*b)*.040, o*a + f*b, *k) for t, a, b, *k in ((.60, .9, .45, .035, .70), (.72, .1, -1, .031, .7), (.88, .1, .95, .018, .8))]); m.loft([ovalo(mz(Ho, E0, t), o, f, .011, .011, n=14) for t in (1.138, 1.146)], K3, 'Piel')
        r1 = lambda t: float(np.interp(t, [q[0] for q in sec], [q[1] for q in sec])); G_ = np.array([an(Ho, E0, t, r, r, o, f, 24) for t, r in ((-.26, .056), (-.14, .078), (.02, .087), (.16, .086), (.28, .072), (.33, .060))]); malla(m, G_, lambda c, n, u, v: rayas(int(v*24), n), 'Tela', cv=True, ref=eje(Ho, d), jit=.05); q = an(Ho, E0, .335, r1(.335) + .010, r1(.335) + .010, o, f); m.tubo(list(q) + [q[0]], [.0080]*17, T1, 'Tela', n=5, tapas=(False, False), aplana=1.3)          # manga abullonada
        m.pieza('Antebrazo' + l, E0, 'Brazo' + l); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; sec2 = [(-.215, .012, .012), (-.19, .026, .026), (-.13, .035, .035), (0, .041, .041), (.20, .050, .049), (.44, .048, .046), (.70, .040, .038), (.90, .035, .034), (1.04, .032, .031)]; r2 = lambda t: float(np.interp(t, [q[0] for q in sec2], [q[1] for q in sec2]))
        pellejo(m, np.array([an(E0, W0, t, w, h, o2, f2, 15) for t, w, h in sec2]), cv=True, ref=eje(E0, d2)); manchas(m, 'Antebrazo' + l, [(mz(E0, W0, t) + uni(o2*a + f2*b)*.045, o2*a + f2*b, *k) for t, a, b, *k in ((.15, .9, .5, .028, .8), (.17, .1, -1, .026, .8))]); m.loft([ovalo(mz(E0, W0, t), o2, f2, .011, .011, n=12) for t in (-.225, -.214)], K3, 'Piel')
        T_ = np.linspace(.36, .96, 13); G_ = np.array([an(E0, W0, t, r2(t) + .0075 + .002*(i % 2), r2(t) + .0075 + .002*(i % 2), o2, f2, 15) for i, t in enumerate(T_)]); malla(m, G_, lambda c, n, u, v, s=s: quemado(tono((T1, B0)[int(u*7) % 2], (T3, B2)[int(u*7) % 2], n, .2, .95), c, (.10 - u)*7), 'Tela', cv=True, ref=eje(E0, d2), jit=.05); [m.mechon(mz(E0, W0, .37) + (o2*math.cos(g) + f2*math.sin(g))*(r2(.37) + .007), uni(-d2 + (o2*math.cos(g) + f2*math.sin(g))*.40), .020, .0085, .0030, mz(T3, NEGRO, .6), NEGRO, arriba=o2*math.cos(g) + f2*math.sin(g), mat='Tela') for g in np.linspace(0, TAU, 12)[:-1]]          # calentadores, con el borde de arriba quemado
        if s > 0: [aro(m, mz(E0, W0, 1.0 + .045*k), d2, .0400 - .001*k, .0052, (R1, O1)[k], ('Tela', 'Oro')[k], n=14, n2=5, arriba=f2) for k in (0, 1)]
        else: [m.gema(mz(E0, W0, 1.02) + (o2*math.cos(g) + f2*math.sin(g))*.0395, o2*math.cos(g) + f2*math.sin(g), .0085, .0075, (L0, R1, T1)[k % 3], 'Laca', n=7) for k, g in enumerate(np.linspace(0, TAU, 13)[:-1])]          # cuentas de madera
        mano_(m, l, s, W0, d2)

def mano_(m, l, s, W0, f0):
    """Cuatro dedos largos, como todas las salamandras, con las yemas encendidas de tanto agarrar fuego."""
    p0 = uni(-X*s - f0*np.dot(-X*s, f0)); t0 = np.cross(f0, p0); t0 = t0 if t0[2] > 0 else -t0; at = lambda f, t, p=0.0: W0 + f0*f + t0*t + p0*p; m.pieza('Mano' + l, W0, 'Antebrazo' + l); piel_ = lambda u, k, q, n: mz(piel(q, n), G1, .75) if float(n @ p0) > .5 else piel(q, n)
    m.loft([biselada(at(f, t), t0, -p0, w, h, .55) for f, t, w, h in ((-.018, 0, .030, .029), (.008, .001, .040, .032), (.040, .001, .049, .031), (.066, 0, .050, .027), (.082, 0, .041, .018))], piel_, 'Piel', jit=.05); verruga(m, at(.034, .003, -.0325), -p0, .020, F1); verruga(m, at(.055, -.024, -.028), -p0, .010, F2); m.gema(at(.036, 0, .0305), p0, .019, .0045, G0, 'Garganta', n=8); D = []
    for i, (b, dr, La, Lb, r) in enumerate(((at(.012, .043, .007), uni(f0*.60 + t0*.80 + p0*.14), .035, .031, .0158), (at(.076, .034, 0), uni(f0 + t0*.15), .042, .038, .0148), (at(.083, .001, 0), uni(f0), .045, .041, .0152), (at(.076, -.033, 0), uni(f0 - t0*.17), .038, .035, .0140))):
        a, c = f'Dedo{l}{i}a', f'Dedo{l}{i}b'; lado = uni(np.cross(dr, p0)); m.pieza(a, b, 'Mano' + l); e = b + dr*La; g = e + dr*Lb
        m.loft([ovalo(b - dr*.012, lado, p0, r*.92, r*.92, n=9), ovalo(b + dr*La*.45, lado, p0, r, r, n=9), ovalo(e - dr*.002, lado, p0, r*.96, r*.96, n=9), ovalo(e + dr*.007, lado, p0, r*.66, r*.66, n=9)], piel_, 'Piel'); m.pieza(c, e, a)
        m.loft([ovalo(e - dr*.008, lado, p0, r*.66, r*.66, n=9), ovalo(e + dr*.004, lado, p0, r*.95, r*.95, n=9), ovalo(e + dr*Lb*.42, lado, p0, r*.90, r*.88, n=9), ovalo(e + dr*Lb*.62, lado, p0, r*1.02, r*.98, n=9)], piel_, 'Piel', (True, False), jit=.03); m.loft([ovalo(e + dr*Lb*.60, lado, p0, r*1.02, r*.98, n=9), ovalo(e + dr*Lb*.86, lado, p0, r*1.10, r*1.04, n=9), ovalo(g + dr*r*.10, lado, p0, r*.74, r*.70, n=9), ovalo(g + dr*r*.34, lado, p0, r*.20, r*.20, n=9)], lambda u, k, c_, n: lava(.75, n), 'Pinta', (False, True), jit=.03)
        ej = lado; ej = uni(np.cross(dr, uni(p0*.75 - t0*.55 + f0*.15))) if i == 0 else ej; D.append((a, c, ej, i, float(np.sign(np.dot(np.cross(ej, dr), p0)))))
    m.mano[l] = dict(f=f0, p=p0, t=t0, c=at(.054, 0, .026), dedos=D, s=s)

# ------------------------------------------------------------------------------ piernas: bombacho hasta media canilla y pies pelados de cinco dedos
H_J, K_J, A_J = V(.092, .500, -.004), V(.134, .296, .052), V(.130, .078, -.026); GPIE = 13.0; PLANTA = .090; ATRAS = -.040
def piernas(m):
    m.pata = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        H, K, A = esp(H_J, s), esp(K_J, s), esp(A_J, s); m.pata[l] = dict(H=H, K=K, A=A); d = uni(K - H); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; eje = lambda A_, D: (lambda c: c - A_ - D*float((c - A_) @ D)); an = lambda A_, B_, t, w, h, o_, f_, n=28, on=0.0: np.array([mz(A_, B_, t) + (o_*math.cos(g)*w + f_*math.sin(g)*h)*(1 + on*math.sin(g*7 + t*3)) for g in (TAU*j/n for j in range(n))])
        m.pieza('Muslo' + l, H, 'Cadera'); G_ = np.array([an(H, K, t, w, h, o, f, on=.030) for t, w, h in ((-.26, .060, .060), (-.12, .088, .092), (.08, .101, .106), (.32, .110, .114), (.58, .118, .122), (.82, .123, .126), (1.00, .117, .120), (1.14, .098, .100), (1.24, .066, .067), (1.29, .025, .025))]); malla(m, G_, lambda c, n, u, v: rayas(int(v*28), n), 'Tela', cv=True, ref=eje(H, d), jit=.05); m.loft([ovalo(mz(H, K, t), o, f, .024, .024, n=12) for t in (1.288, 1.295)], R2, 'Tela')
        m.pieza('Pierna' + l, K, 'Muslo' + l); d2 = uni(A - K); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2
        G_ = np.array([an(K, A, t, w, h, o2, f2, on=.030) for t, w, h in ((-.47, .025, .025), (-.42, .060, .060), (-.33, .092, .092), (-.18, .116, .117), (.00, .126, .128), (.16, .131, .133), (.31, .122, .124), (.42, .096, .098), (.49, .068, .070), (.53, .055, .057))]); malla(m, G_, lambda c, n, u, v: rayas(int(v*28), n), 'Tela', cv=True, ref=eje(K, d2), jit=.05); m.loft([ovalo(mz(K, A, t), o2, f2, .024, .024, n=12) for t in (-.475, -.468)], R2, 'Tela')
        for t, c in ((.525, T1), (.565, T2)): q = an(K, A, t, .0565, .0575, o2, f2, 16); m.tubo(list(q) + [q[0]], [.0090]*17, c, 'Tela', n=5, tapas=(False, False), aplana=1.2)          # el puño
        sec = [(.44, .046, .048), (.60, .044, .046), (.80, .040, .042), (.96, .040, .042), (1.10, .041, .043)]; pellejo(m, np.array([an(K, A, t, w, h, o2, f2, 16) for t, w, h in sec]), cv=True, ref=eje(K, d2)); manchas(m, 'Pierna' + l, [(mz(K, A, t) + uni(o2*a + f2*b)*.042, o2*a + f2*b, *k) for t, a, b, *k in ((.78, .35, .9, .029, .75), (.80, .4, -.9, .026, .8))])
        if s < 0:                                                                  # parche de rombo en la rodilla, con puntadas
            c = K + f*.066 + f2*.066 + d2*.010; n_ = uni(f + f2); E = placa_(c, n_); m.loft([np.array([E(x*k, y*k, h - .5*(x*x + y*y)*k*k*6) for x, y in ((0, .058), (.047, 0), (0, -.058), (-.047, 0))]) for k, h in ((1, -.010), (1, .004), (.9, .006))], lambda u, k, q, n: tono(T1, T3, n), 'Tela', (False, True), jit=.03); costura(m, [(E(x, y, .0045 - .5*(x*x + y*y)*6), n_, E(dx, dy, 0) - E(0, 0, 0)) for x, y, dx, dy in ((.016, .036, -.8, 1), (.033, .016, -.8, 1), (.033, -.016, .8, 1), (.016, -.036, .8, 1), (-.016, .036, .8, 1), (-.033, .016, .8, 1), (-.033, -.016, -.8, 1), (-.016, -.036, -.8, 1))], .0085, .0026, B0, 'Tela')
        else:                                                                      # y cascabeles en el tobillo derecho
            q = an(K, A, .98, .047, .049, o2, f2, 16); m.tubo(list(q) + [q[0]], [.0055]*17, L2, 'Cuero', n=5, tapas=(False, False))
            for k in range(7): g = TAU*k/7; w = o2*math.cos(g) + f2*math.sin(g); c = mz(K, A, 1.02) + w*.056; bola(m, c, .0135, lambda u, k_, q_, n: tono(O0, O1, n), 'Oro', n=9); m.caja(c + w*.0118, uni(np.cross(d2, w)), d2, w, (.0085, .0016, .0016), O3, 'Tinta', b=.1)
        pie_(m, l, s, A)

def pie_(m, l, s, A):
    a = math.radians(s*GPIE); F, La = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); at = lambda f, w, y: V(A[0], 0, A[2]) + F*f + La*w*s + Y*y; m.pata[l].update(F=F, La=La); m.pieza('Pie' + l, A, 'Pierna' + l); col = lambda u, k, c, n: mz(piel(c, n), G2, .6) if n[1] < -.4 else piel(c, n)
    m.loft([ovalo(at(f, 0, y), La, Y, w, h1, h2, n=14, p=2.4) for f, y, w, h1, h2 in ((-.050, .030, .020, .019, .026), (-.040, .034, .037, .032, .032), (-.010, .042, .046, .048, .039), (.028, .036, .052, .040, .034), (.066, .028, .059, .029, .026), (.094, .023, .062, .022, .021))], col, 'Piel', jit=.04); [verruga(m, at(f, w, y), uni(V(0, 1, .4)), r, c) for f, w, y, r, c in ((.046, .008, .068, .017, F1), (.070, -.024, .052, .010, F2), (.068, .030, .050, .009, F2))]
    b = at(PLANTA, 0, .021); m.pieza('Punta' + l, b, 'Pie' + l); m.loft([ovalo(at(f, 0, y), La, Y, w, h1, h2, n=14, p=2.4) for f, y, w, h1, h2 in ((.084, .022, .057, .019, .019), (.102, .020, .062, .019, .018), (.116, .018, .056, .015, .016))], col, 'Piel', jit=.04)
    for i, (w0, an, L, r) in enumerate(((-.050, -24, .042, .0138), (-.027, -10, .057, .0146), (.000, 1, .064, .0154), (.027, 12, .057, .0146), (.049, 27, .042, .0134))):          # cinco dedos de yema redonda
        g = math.radians(an); d = F*math.cos(g) + La*s*math.sin(g); q = at(.102 - .010*abs(i - 2), w0, .0170); m.loft([ovalo(q + d*L*t + Y*dy, np.cross(Y, d), Y, r*k, r*k*.92, r*k*.80, n=9) for t, k, dy in ((-.15, .85, .002), (.30, .90, .002), (.62, .92, -.001))], col, 'Piel', (True, False)); m.loft([ovalo(q + d*L*t + Y*dy, np.cross(Y, d), Y, r*k, r*k*.92, r*k*.80, n=9) for t, k, dy in ((.60, .93, -.001), (.80, 1.16, -.001), (1.0, 1.04, -.002), (1.14, .42, -.003))], lambda u, k, c, n: lava(.70, n), 'Pinta', (False, True), jit=.04)

# ------------------------------------------------------------------------------ la cola: larga y con pulso propio; ahí guarda y hace girar los aros
COLA = [V(0, .505, -.105), V(0, .405, -.228), V(0, .300, -.345), V(0, .222, -.475), V(0, .182, -.615), V(0, .182, -.760), V(0, .222, -.898), V(0, .300, -1.018), V(0, .406, -1.112), V(0, .530, -1.170), V(0, .664, -1.190)]
CR = [.086, .080, .072, .064, .056, .049, .042, .036, .030, .024, .018]; NCOLA = 10
def cola(m):
    pa = 'Cadera'
    for i in range(NCOLA):
        p, q = COLA[i], COLA[i + 1]; nom = f'Cola{i}'; m.pieza(nom, p, pa); pa = nom; d0 = uni(COLA[i + 1] - COLA[max(0, i - 1)]); d1 = uni(COLA[min(NCOLA, i + 2)] - COLA[i]); G_ = []; n = 14; L = float(np.linalg.norm(q - p)); arr = Y if i < 7 else -Z
        for t, k in ((-.12, .92), (.0, 1.0), (.33, 1.0), (.66, 1.0), (1.0, .995), (1.12, .88)):
            d = uni(mz(d0, d1, lim_(t))); S_ = X; U_ = uni(np.cross(X, d)); c = p + (q - p)*t; r = CR[i] + (CR[i + 1] - CR[i])*lim_(t); G_.append([c + (S_*math.cos(g) + U_*math.sin(g)*1.06)*r*k for g in (TAU*(j + .5)/n for j in range(n))])
        d = uni(q - p); U_ = uni(np.cross(X, d)); r = CR[i]; pellejo(m, np.array(G_), cv=True, ref=lambda c, p=p, d=d: c - p - d*float((c - p) @ d), col=lambda c, n, U=U_: mz(piel(c, n), G2, .7) if float(n @ U) < -.55 else piel(c, n)); manchas(m, nom, [(mz(p, q, .36 + .26*((i + (x > 0)) % 2)) + uni(U_*.70 + X*x)*r, U_*.70 + X*x, min(r*.62, L*.52), 1.0, 0) for x in ((1, -1) if i < 7 else (.55 if i % 2 else -.55,))])
        b = mz(p, q, .42) + U_*r*1.04
        if i < 8: m.mechon(b - d*r*.30, uni(U_*.75 + d*.65), r*.56, r*.30, r*.16, K2, F2 if i % 2 else F1, arriba=U_, mat='Piel', perfil=((0, .8), (.35, 1), (.75, .5), (1, .05)))          # una cresta baja
        if i == 1: c = mz(p, q, .75); aro(m, c, d, CR[2]*1.12, .0100, R1, 'Tela', n=18, n2=6, arriba=X); [m.mechon(c + U_*CR[2]*1.2, uni(U_*.7 + X*x), .060, .020, .006, R2, R1, arriba=U_, mat='Tela', perfil=((0, .3), (.45, 1), (1, .8))) for x in (.8, -.8)]          # un moño
    p, q = COLA[-2], COLA[-1]; d = uni(q - p); U_ = uni(np.cross(d, X)); m.loft([ovalo(q + d*t, X, U_, CR[-1]*k, CR[-1]*k, n=12) for t, k in ((-.004, .98), (.020, 1.10), (.044, .95), (.060, .40))], lambda u, k, c, n: lava(.8, n), 'Pinta', (False, True), jit=.05)

# ------------------------------------------------------------------------------ los juegos: bolas de lava, clavas, aros, la pelota
RB = .058; NB = 5
def bolas(m):
    """Bolas de lava: el centro encendido, la costra partida y una cola de fuego que sigue el vuelo (parte en el centro y va hacia +y)."""
    for i in range(NB):
        o = V(-.6 + .3*i, 2.0, .9); m.pieza(f'Bola{i}', o, 'Salamandra'); bola(m, o, RB*.95, lambda u, k, c, n: mz(F2, F1, .5 + .5*math.sin(k*2.4 + u*9)), 'Lava', n=14, jit=0); r = np.random.default_rng(40 + i); C = [uni(r.normal(size=3))]
        for _ in range(13):          # placas de roca bien repartidas: entre una y otra se ve la lava
            q = [uni(r.normal(size=3)) for _ in range(60)]; C.append(max(q, key=lambda d: min(float(np.linalg.norm(d - e)) for e in C)))
        for k, d in enumerate(C):
            S_, N_ = marco(d, Y if abs(d[1]) < .9 else X); nl = 9; ot = [e for j, e in enumerate(C) if j != k]
            def lim_r(a):          # hasta dónde llega la placa: justo antes de la vecina
                u = S_*math.cos(a) + N_*math.sin(a); x = .02
                while x < .95 and min(float(np.linalg.norm(uni(d + u*x) - e)) for e in ot) - float(np.linalg.norm(uni(d + u*x) - d)) > .115: x += .03
                return x
            R_ = [lim_r(TAU*(j + .5)/nl) for j in range(nl)]; an = lambda q, z: np.array([o + uni(d + (S_*math.cos(TAU*(j + .5)/nl) + N_*math.sin(TAU*(j + .5)/nl))*R_[j]*q)*(RB*z) for j in range(nl)])
            m.loft([an(1.0, .94), an(.97, 1.015), an(.70, 1.055), an(.05, 1.065)], lambda u, k_, c, n: tono(K0, K3, n, .10, .95), 'Piel', (False, True), jit=.09)
        m.pieza(f'Fuego{i}', o, f'Bola{i}'); llama(m, o + Y*RB*.30, Y, RB*2.6, RB*1.20, 7, 7 + i, fuera=.35)

CLA = .350
def clavas(m):
    """Clavas encendidas: el origen está en el mango y crecen hacia +y. Giran en el aire y siempre caen por el mango."""
    for i in range(3):
        o = V(-.5 + .5*i, 1.6, .9); m.pieza(f'Clava{i}', o, 'Salamandra'); an = lambda y, r, n=12: np.array([o + V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/n for j in range(n))]); c0, c1 = ((T1, T3), (R1, R3), (A1, A2))[i]
        m.loft([an(-.074, .008), an(-.070, .0165), (an(-.058, .0165)), an(-.052, .0105)], lambda u, k, c, n: tono(c0, c1, n), 'Laca', jit=.03); m.loft([an(-.054, .0100), an(.000, .0108), an(.060, .0125), an(.110, .0190), an(.160, .0300), an(.200, .0355), an(.232, .0330), an(.252, .0240)], lambda u, k, c, n: tono(c0, c1, n) if (int(u*9) + (k // 3)) % 2 == 0 else tono(B0, B2, n), 'Laca', jit=.03); [m.tubo([o + V(math.cos(a)*.0118, y, math.sin(a)*.0118) for a, y in zip(np.linspace(0, TAU*5, 41), np.linspace(-.046, .040, 41))], [.0034]*41, L2, 'Cuero', n=4, jit=.03)]
        aro(m, o + Y*.252, Y, .0255, .0060, O1, 'Oro', n=14, n2=5); m.loft([an(.254, .0235), an(.262, .0300), an(.292, .0310), an(.302, .0220)], lambda u, k, c, n: K3 if (k + int(u*3)) % 2 else F3, 'Brasa', jit=.0); m.pieza(f'Mecha{i}', o + Y*.285, f'Clava{i}'); llama(m, o + Y*.282, Y, .150, .046, 6, 20 + i, fuera=.40)

RAR = .150; NAR = 3
def aros(m):
    """Aros de fierro forrados en trapo encendido: el eje es +y y las llamas salen hacia afuera."""
    for i in range(NAR):
        o = V(-.5 + .5*i, 1.0, 1.1); m.pieza(f'Aro{i}', o, 'Salamandra'); n = 24; P = [o + V(math.sin(a)*RAR, 0, math.cos(a)*RAR) for a in np.linspace(0, TAU, n + 1)]; m.tubo(P, [.0088]*(n + 1), S3, 'Fierro', n=6, tapas=(False, False)); r = np.random.default_rng(60 + i)
        for k in range(8):
            a = TAU*k/8; Q = [o + V(math.sin(a + x)*RAR, 0, math.cos(a + x)*RAR) for x in np.linspace(-.20, .20, 6)]; m.tubo(Q, [.0125, .0165, .0175, .0175, .0165, .0125], lambda u, k_, c, n_: K3 if (k_ + int(u*5)) % 3 else F3, 'Brasa', n=6, jit=0)
        m.pieza(f'LlamaAro{i}', o, f'Aro{i}'); nl = 34
        for k in range(nl): a = TAU*(k + r.uniform(-.30, .30))/nl; d = V(math.sin(a), 0, math.cos(a)); t = V(math.cos(a), 0, -math.sin(a)); L = r.uniform(.034, .062)*(1.45 if k % 5 == 0 else 1); w = r.uniform(.0105, .0150); u = Y*r.uniform(-.9, .9); m.mechon(o + d*(RAR + .004) + u*.008, uni(d*.55 + t*1.0 + u*.25), L, w, w*.75, F2, F1, arriba=Y, dobla=d*.42*L/.05*.05/L, mat='Lava' if k % 3 else 'Sol', perfil=((0, .75), (.28, 1), (.62, .58), (1, .02)), jit=0, jit_p=0)

RP = .250
def pelota(m):
    """La pelota de circo: gajos de madera pintada, una franja con estrellas y dos tapas de bronce."""
    o = V(0, RP, 1.4); m.pieza('Pelota', o, 'Salamandra'); ng = 12; E = [-86, -72, -56, -40, -25, -13]; f = lambda a, e, r=RP: o + V(math.sin(math.radians(a))*math.cos(math.radians(e)), math.sin(math.radians(e)), math.cos(math.radians(a))*math.cos(math.radians(e)))*r
    for s in (1, -1):
        for g in range(ng): c0, c1 = ((T1, T3), (B0, B2), (R1, R3), (B0, B2))[g % 4]; malla(m, np.array([[f(360*(g + x)/ng, s*e) for x in (0, .5, 1)] for e in E]), lambda c, n, u, v, c0=c0, c1=c1: tono(c0, c1, n, .30, .85), 'Laca', ref=o, jit=.03)
        disco(m, f(0, s*90, RP*.985), Y*s, .040, .010, O1, 'Oro', n=16, col_canto=O2, arriba=Z); m.gema(f(0, s*90, RP*1.02), Y*s, .018, .010, O0, 'Oro', n=8)
    malla(m, np.array([[f(360*j/36, e, RP*1.004) for j in range(37)] for e in (-13, -6, 6, 13)]), lambda c, n, u, v: tono(A1, A2, n, .35, .75), 'Laca', ref=o, jit=.03); [m.tubo([f(360*j/36, e, RP*1.008) for j in range(37)], [.0058]*37, O1, 'Oro', n=5, tapas=(False, False)) for e in (-13.5, 13.5)]
    manchas(m, 'Pelota', [(f(a, e), f(a, e) - o, r_, es, g) for a, e, r_, es, g in ((26, 44, .046, 1.5, .4), (142, 52, .034, 1.2, 0), (238, 36, .052, 1.4, -.5), (318, 60, .030, 1.2, 0), (70, -40, .050, 1.4, .3), (196, -34, .040, 1.5, -.4), (296, -46, .046, 1.3, .2))], h=.0016, mat='Tela', cols=(rgb('#8a5a3a'), rgb('#3a241c'), rgb('#1c1212'), rgb('#120c0e')))
    for k in range(9): a = 40*k; d = uni(f(a, 0) - o); st = lambda q, h: np.array([o + uni(d + (uni(np.cross(Y, d))*math.sin(b) + Y*math.cos(b))*(.150 if j % 2 == 0 else .064)*q)*(RP*h) for j, b in enumerate(TAU*j/10 for j in range(10))]); m.loft([st(1, 1.0), st(1, 1.018), st(.70, 1.026)], lambda u, k_, c, n: tono(B0, B2, n, .4, .7) if k % 2 else tono(R1, R2, n, .4, .7), 'Laca', (False, True), jit=.02)

# ------------------------------------------------------------------------------ el semáforo: tres faroles en un poste
FAR = {'R': 1.560, 'A': 1.420, 'V': 1.280}
def semaforo(m):
    """Se ve desde todos lados: verde, está tranquila; amarillo, viene un ataque; rojo, función. El punto de giro es la punta de abajo del poste."""
    o = V(-.9, 0, 1.0); m.pieza('Semaforo', o, 'Salamandra'); P = lambda x, y, z: o + V(x, y, z); an = lambda y, r, n=14: np.array([P(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/n for j in range(n))])
    m.loft([an(.000, .005), an(.050, .018), an(.100, .0215), an(1.190, .0205)], lambda u, k, c, n: fierro(c, n), 'Fierro', jit=.04); k_ = 16; m.tubo([P(math.cos(a)*.0225, .16 + .95*a/(TAU*9), math.sin(a)*.0225) for a in np.linspace(0, TAU*9, 9*k_ + 1)], [.0110]*(9*k_ + 1), lambda u, k, c, n: tono(A1, A2, n), 'Laca', n=5, jit=.02, aplana=.55)          # franja amarilla en espiral
    for a in np.radians((20, 140, 260)): d = V(math.sin(a), 0, math.cos(a)); m.tubo([P(0, .150, 0) + d*.018, P(0, .110, 0) + d*.080, P(0, .022, 0) + d*.150, P(0, .010, 0) + d*.176], [.0110, .0105, .0095, .0120], H1, 'Fierro', n=6)          # tres patas
    q = lambda y, w, b=.28: biselada(P(0, y, 0), X, Z, w, w, b); [m.loft([q(y - .010, w*.92), q(y - .006, w), q(y + .006, w), q(y + .010, w*.92)], lambda u, k, c, n: tono(A1, A2, n, .25, .9), 'Laca', jit=.03) for y, w in ((1.205, .072), (1.350, .070), (1.490, .070), (1.632, .076))]; m.loft([q(1.640, .080), q(1.654, .070), q(1.690, .030), q(1.700, .008)], lambda u, k, c, n: tono(H0, H2, n), 'Fierro', jit=.04); m.gema(P(0, 1.712, 0), Y, .0125, .016, O1, 'Oro', n=8)
    for x in (-1, 1):
        for z in (-1, 1): m.caja(P(x*.056, 1.420, z*.056), X, Z, Y, (.0085, .0085, .215), H2, 'Fierro', b=.3)
    for l, y in FAR.items():
        col, mat = dict(R=(rgb('#8e2a24'), 'FarolR'), A=(rgb('#9a7018'), 'FarolA'), V=(rgb('#226a38'), 'FarolV'))[l]; m.en('Semaforo'); cu = lambda k, yy, n=14: np.array([P(math.cos(a)*.047*k, y + yy, math.sin(a)*.047*k) for a in (TAU*(j + .5)/n for j in range(n))]); m.loft([cu(.90, -.058), cu(1.0, -.040), cu(1.0, .040), cu(.90, .058)], lambda u, k, c, n: tono(mz(col, BLANCO, .10), col*.72, n), 'Laca', jit=.05)
        for z, t in ((Z, X), (-Z, X), (X, Z), (-X, Z)): b = P(0, y + .054, 0) + z*.058; m.loft([np.array([b + t*xx*.040 + z*zz + Y*(yy) for xx, yy in ((-1, -.020), (-.72, .002), (0, .010), (.72, .002), (1, -.020), (.72, -.004), (0, .003), (-.72, -.004))]) for zz in (0, .034)], H2, 'Fierro', jit=.04)          # viseras por los cuatro lados
        m.pieza('Luz' + l, P(0, y, 0), 'Semaforo', .002 if l != 'V' else 1.0); m.loft([cu(.92, -.056), cu(1.05, -.040), cu(1.05, .040), cu(.92, .056)], BLANCO, mat, jit=0)
    # el cartel de cartón, colgado con un cordel
    c = P(.0, 1.000, .030); m.pieza('Cartel', c + Y*.105, 'Semaforo'); w, h = .148, .072; E = lambda x, y, z=0.0: c + V(x, y, z); m.loft([np.array([E(x*w, y*h + .004*math.sin(x*3), z) for x, y in ((-1, -.94), (-.2, -1), (.4, -.96), (1, -1), (.98, .2), (1, .96), (.3, 1), (-.5, .95), (-1, 1), (-1.01, 0))]) for z in (0, .0085)], lambda u, k, q, n: mz(rgb('#c79a62'), rgb('#e0b980'), .5 + .5*float(n[1])), 'Tela', jit=.05)
    [m.tubo([E(s*.105, h*.82, .010), E(0, h + .070, -.004)], [.0030]*2, B1, 'Tela', n=4) for s in (1, -1)]; escribe(m, lambda x, y: E(x, .034 + y, .0100), 'HOY', .040, .034, .048, .0050, K3, 'Tinta', n=5); escribe(m, lambda x, y: E(x, -.034 + y, .0100), 'FUNCION', .038, .026, .0365, .0044, R2, 'Tela', n=5); m.tubo([E(.0365*2 - .003, .0005, .0100), E(.0365*2 + .009, .0115, .0100)], [.0044, .0036], R2, 'Tela', n=5)

# ------------------------------------------------------------------------------ Foquito, la luciérnaga que se cree fuego
def foquito(m):
    """Mide como una bola. El punto de giro es su centro; mira hacia +z."""
    o = V(.62, 1.86, .20); m.pieza('Foquito', o, 'Salamandra'); m.pieza('FoCuerpo', o, 'Foquito'); P = lambda x, y, z: o + V(x, y, z)
    m.loft([ovalo(P(0, y, z), X, uni(V(0, .55, -.84)), w, h, n=12) for y, z, w, h in ((.012, .020, .016, .016), (.008, .006, .026, .025), (.002, -.012, .028, .027), (-.004, -.026, .022, .021))], lambda u, k, c, n: tono(H0, H3, n), 'Laca', jit=.05); m.pieza('FoLuz', P(0, -.008, -.028), 'FoCuerpo'); bola(m, P(0, -.022, -.054), (.034, .038, .032), lambda u, k, c, n: V0, 'Bicho', eje=uni(V(0, .5, .86)), n=12, jit=0); [aro(m, P(0, -.022, -.054) + uni(V(0, .5, .86))*z, uni(V(0, .5, .86)), r, .0030, H2, 'Laca', n=14, n2=4) for z, r in ((.020, .0275), (.002, .0345))]          # el foco de atrás
    m.pieza('FoCabeza', P(0, .018, .022), 'FoCuerpo'); c = P(0, .034, .034); bola(m, c, (.034, .029, .029), lambda u, k, q, n: tono(R1, R3, n, .15, 1.0), 'Laca', n=13)
    for l, s in (('D', 1), ('I', -1)):
        q = c + V(s*.0155, .003, .0215); m.pieza('FoOjo' + l, q, 'FoCabeza'); bola(m, q, (.0135, .0155, .0110), ESCL, 'Ojo', n=11, jit=.01); m.pieza('FoPupila' + l, q + Z*.0102, 'FoOjo' + l); m.gema(q + V(-s*.0012, 0, .0102), Z, .0078, .0018, NEGRO, 'Tinta', n=10, aplana=1.15); m.gema(q + V(-s*.0012 - .0022, .0036, .0118), Z, .0027, .0010, BLANCO, 'Brillo', n=7)
        m.pieza('FoFeliz' + l, q, 'FoOjo' + l, .002); m.tubo([q + V(math.sin(a)*.0115, -.004 + .0115*math.cos(a), .0125) for a in np.radians(np.linspace(-75, 75, 7))], [.0012] + [.0030]*5 + [.0012], K4, 'Tinta', n=5, jit=0); m.pieza('FoParp' + l, q, 'FoOjo' + l, .002); bola(m, q, (.0145, .0165, .0120), R2, 'Laca', n=11)
        b = c + V(s*.014, .025, .010); m.pieza('FoAntena' + l, b, 'FoCabeza'); m.tubo([b, b + V(s*.008, .020, .008), b + V(s*.020, .030, .018)], [.0026, .0022, .0018], K3, 'Tinta', n=5); m.gema(b + V(s*.021, .031, .019), Y, .0050, .0050, V1, 'Bicho', n=7)
        b = P(s*.016, .016, -.008); m.pieza('FoAla' + l, b, 'FoCuerpo'); [m.mechon(b, uni(V(s*1.0, .55 - .55*k, -.25)), .075 - .018*k, .024 - .004*k, .0022, mz(BLANCO, T0, .35), BLANCO, arriba=V(0, .4, 1), mat='Papel', perfil=((0, .25), (.35, .85), (.75, 1), (1, .45))) for k in (0, 1)]
        for k, (z, y) in enumerate(((.012, -.010), (-.004, -.014))): b = P(s*.018, y, z); m.pieza(f'FoPata{l}{k}', b, 'FoCuerpo'); m.tubo([b, b + V(s*.014, -.010, .008), b + V(s*.018, -.024, .012)], [.0030, .0026, .0034], K3, 'Tinta', n=5); m.gema(b + V(s*.018, -.027, .012), Y, .0055, .0050, B0, 'Tela', n=7)          # guantecitos blancos
    m.pieza('FoBoca', c + V(0, -.012, .026), 'FoCabeza'); m.tubo([c + V(math.sin(a)*.0115, -.0075 - .0065*math.cos(a), .0262) for a in np.radians(np.linspace(-70, 70, 7))], [.0010] + [.0022]*5 + [.0010], K4, 'Tinta', n=5, jit=0)
    m.pieza('FoGorro', c + V(0, .020, -.004), 'FoCabeza'); b = c + V(0, .020, -.004); g = lambda a, r, y: b + V(math.sin(a)*r, y, math.cos(a)*r*.95)          # el gorro: dos llamas de cartulina cruzadas, pegadas a un cintillo
    LL = ((-.46, 0), (.46, 0), (.62, .22), (.55, .46), (.70, .82), (.36, .60), (.27, .84), (.02, 1.36), (-.10, .98), (-.30, .72), (-.66, 1.02), (-.58, .56), (-.66, .26)); IN = ((-.26, .06), (.26, .06), (.36, .28), (.24, .48), (.04, .86), (-.08, .58), (-.26, .46), (-.36, .28)); k_ = .056
    for eje, e2, q in ((X, Z, 1.0), (Z, -X, .90)):
        for z0, z1, F, cc in ((-.0020, .0020, LL, (rgb('#ff5a2a'), rgb('#ff8a2a'))), (.0018, .0034, IN, (A1, A0)), (-.0034, -.0018, IN, (A1, A0))): m.loft([np.array([b + eje*x*k_*q + Y*(y*k_*q - .004) + e2*z for x, y in (F if z1 > z0 else F[::-1])]) for z in (z0, z1)], lambda u, k, p_, n, cc=cc: mz(cc[0], cc[1], lim_((p_[1] - b[1])/(k_*1.0))), 'Papel', jit=.03)
    m.loft([np.array([g(a, .0315, y) for a in np.linspace(0, TAU, 17)[:-1]]) for y in (-.004, .0075)], lambda u, k, p_, n: B0 if k % 2 else R1, 'Papel', (False, False), jit=.02); m.tubo([g(.9, .031, .000), c + V(.024, -.016, .016), c + V(0, -.030, .014), c + V(-.024, -.016, .016), g(-.9, .031, .000)], [.0014]*5, B0, 'Tela', n=4)

# ------------------------------------------------------------------------------ la utilería: lo que saca de los bolsillos
def utileria(m):
    """Ají, pañuelo, espejito y pincel, el botón que le regala Foquito, su silbato y tres piedras con cara: el público más fiel que tiene."""
    o = V(.6, .3, 1.6); m.pieza('Aji', o, 'Salamandra'); C = [(0, 0, .0085), (.018, .002, .0165), (.045, .007, .0185), (.075, .017, .0150), (.102, .032, .0090), (.120, .047, .0022)]; m.tubo([o + V(z, y, 0) for y, z, r in C], [r for *_, r in C], lambda u, k, c, n: tono(R1, R2, n), 'Laca', n=9, jit=.03); m.tubo([o + V(0, .004, 0), o + V(-.002, -.010, 0), o + V(-.009, -.026, 0)], [.0095, .0045, .0040], [V2, V1, V2], 'Laca', n=6)
    o = V(.8, .6, 1.6); nx, ny = 9, 5; fo = lambda u, v: o + V((u - .5)*.05*(1 + 3.4*v), -.225*v - .030*abs(u - .5)*v, .016*math.sin(u*9)*v + .008*math.sin(u*17 + 1)*v)          # pañuelo de cueca, tomado de la punta
    m.pieza('Panuelo', o, 'Salamandra'); P = np.array([[fo(u, v) for u in np.linspace(0, 1, nx)] for v in np.linspace(0, .52, ny)]); pano(m, P, normales(P, o - Z), .0030, lambda c, n, u, v: tono(BLANCO, B2, n, .45, .65), 'Tela', borde=B1); m.gema(o, Y, .013, .012, BLANCO, 'Tela', n=7)
    m.pieza('PanueloB', o + V(0, -.112, 0), 'Panuelo'); P = np.array([[fo(u, v) for u in np.linspace(0, 1, nx)] for v in np.linspace(.48, 1, ny)]); pano(m, P, normales(P, o - Z), .0030, lambda c, n, u, v: tono(R1, R2, n) if v > .9 or v < .1 or u > .86 else tono(BLANCO, B2, n, .45, .65), 'Tela', borde=R1)
    o = V(1.0, .4, 1.6); m.pieza('Espejo', o, 'Salamandra'); c = o + V(0, .105, 0); disco(m, c, Z, .052, .008, O1, 'Oro', n=18, col_canto=O2); m.loft([np.array([c + V(math.cos(t)*.043*k, math.sin(t)*.043*k, z) for t in (TAU*j/18 for j in range(18))]) for k, z in ((1, .0085), (.96, .0098), (.05, .0104))], [T1, mz(BLANCO, T0, .55), BLANCO], 'Brillo', (False, True), jit=0); m.tubo([c - Y*.050, o + Y*.02, o - Y*.03], [.0085, .0070, .0095], O1, 'Oro', n=7)
    o = V(1.15, .4, 1.6); m.pieza('Pincel', o, 'Salamandra'); m.tubo([o - Y*.060, o, o + Y*.050], [.0040, .0062, .0052], L1, 'Madera', n=6); m.tubo([o + Y*.046, o + Y*.062], [.0070, .0064], S1, 'Metal', n=7); m.loft([ovalo(o + Y*y, X, Z, r_, r_, n=7) for y, r_ in ((.060, .0062), (.074, .0085), (.092, .0010))], [B1, T1, T1], 'Laca')
    o = V(1.3, .4, 1.6); m.pieza('Boton', o, 'Salamandra'); disco(m, o, Y, .024, .0045, B0, 'Laca', n=14, col_canto=B1, arriba=Z); aro(m, o + Y*.0045, Y, .0195, .0026, B1, 'Laca', n=14, n2=4, arriba=Z); [m.gema(o + V(x, .0050, z), Y, .0036, .0012, L3, 'Tinta', n=6) for x in (-.0065, .0065) for z in (-.0065, .0065)]
    p = m.piezas['FoBoca']['pivote'] + V(0, -.010, .012); m.pieza('FoSilbato', p, 'FoBoca', .002); m.loft([ovalo(p + V(x, 0, .012), Y, Z, .0095, .0095, n=9) for x in (-.0062, .0062)], O1, 'Oro'); m.caja(p + V(0, .004, -.002), X, Y, Z, (.0058, .0040, .0100), O1, 'Oro', b=.3)
    CP = (rgb('#a8a2ae'), rgb('#847d8c'), rgb('#5e5868'))
    for i, (r, al, sem) in enumerate(((.150, .215, 3), (.120, .260, 8), (.175, .165, 14))):          # el público: piedras con la cara dibujada con tiza
        o = V(-1.0 - .4*i, 0, 1.6); m.pieza(f'Piedra{i}', o, 'Salamandra'); g = np.random.default_rng(sem); bo = [1 + g.uniform(-.09, .09) for _ in range(12)]; an = lambda y, k, d=0.0: np.array([o + V(math.sin(t)*r*k*bo[j], y*al, math.cos(t)*r*.86*k*bo[(j + 3) % 12]) for j, t in enumerate(TAU*q/12 for q in range(12))])
        m.loft([an(0, .84), an(.10, .98), an(.42, 1.04), an(.74, .86), an(.94, .52), an(1.0, .10)], lambda u, k, c, n: tono(CP[0] if ruido(c, 9, sem) > .5 else CP[1], CP[2], n, .15, 1.0), 'Fierro', jit=.05); T_ = m._tris([f'Piedra{i}'])
        def cae(x, y): return m.pegar([f'Piedra{i}'], [o + V(x*r, y*al, .6)], [-Z], 1.2)[0]
        def tiza(L, w=.0075, col=BLANCO): Q = [q for q in (cae(x, y) for x, y in L) if q is not None]; len(Q) > 1 and m.trazo(Q, w, .0036, col, 'Tela', perfil=lambda u: 1.0)
        for s in (1, -1): tiza([(s*.36 + math.cos(t)*.13, .60 + math.sin(t)*(.12, .15, .02)[i]) for t in np.linspace(0, TAU, 11)] if i < 2 else [(s*.36 + x, .56 - .06*math.cos(x*9)) for x in np.linspace(-.17, .17, 6)])
        tiza((lambda: [(x, .30 - .10*math.cos(x*4.4)) for x in np.linspace(-.34, .34, 9)], lambda: [(math.cos(t)*.13, .28 + math.sin(t)*.09) for t in np.linspace(0, TAU, 11)], lambda: [(x, .30) for x in np.linspace(-.22, .22, 5)])[i]())
        if i == 0: [tiza([(s*.62, .36), (s*.74, .42)], .016, R0) for s in (1, -1)]
        if i == 1: m.gema(o + V(0, al*1.01, 0), Y, .055, .012, O1, 'Tela', n=9); [m.gema(o + V(0, al*1.02 + .020*k, 0), Y, .040 - .010*k, .018, (R1, B0, R1)[k], 'Tela', n=9) for k in range(3)]; m.gema(o + V(0, al*1.02 + .070, 0), Y, .012, .012, A1, 'Tela', n=7)          # gorrito de fiesta

SIN_LUZ = ('Ojo', 'Iris', 'Brillo', 'Tinta', 'Lava', 'Sol', 'Brasa', 'Bicho', 'FarolR', 'FarolA', 'FarolV', 'FxRojo', 'FxNaranja', 'FxSol', 'FxAgua', 'FxRosa', 'FxHueso')
FANTASMAS = [n + l for l in 'DI' for n in ('Risa', 'Equis', 'Mareo', 'Corazon', 'Estrella', 'Agua', 'FoFeliz', 'FoParp')]
def hornear_luz(m):
    fx = [n for n in m.orden if n.startswith('Fx') or n in FANTASMAS]; fo = [n for n in m.orden if n.startswith('Fo') and n not in fx]; ju = [[n for n in m.orden if n.startswith(p)] for p in ('Bola', 'Clava', 'Aro', 'Pelota')] + [[n for n in m.orden if n in ('Semaforo', 'Cartel', 'LuzR', 'LuzA', 'LuzV')]]; ll = [n for n in m.orden if n.startswith(('Fuego', 'Mecha', 'LlamaAro'))]; ut = [n for n in m.orden if n.startswith(('Aji', 'Panuelo', 'Espejo', 'Pincel', 'Boton', 'Piedra'))]; ex = set(fx) | set(fo) | set(ll) | set(ut) | {n for g in ju for n in g}; cu = [n for n in m.orden if n not in ex]
    k = dict(sin_mats=SIN_LUZ, minimo=.52, gama=.9, tinte=(1.0, .93, .94)); luz_contacto(m, cu, cu, dist=.16, **k); luz_contacto(m, fo, fo, dist=.03, **dict(k, minimo=.65)); luz_contacto(m, ju[4], ju[4], dist=.06, **dict(k, minimo=.62)); luz_contacto(m, ut, ut, dist=.05, **dict(k, minimo=.60))

def construir(con_clips=False, solo=None):
    m = Modelo('Salamandra_malabarista', 81); materiales(m); m.pieza('Salamandra', (0, 0, 0)); tronco(m); cabeza(m); brazos(m); piernas(m); cola(m); bolas(m); clavas(m); aros(m); pelota(m); semaforo(m); foquito(m); utileria(m)
    import malabarista_fx; malabarista_fx.piezas(m)
    try: import malabarista_cuerpo
    except ImportError: malabarista_cuerpo = None
    if malabarista_cuerpo: malabarista_cuerpo.montar(m)
    if con_clips: hornear_luz(m); import malabarista_clips; m.rival = malabarista_clips.animar(m, solo)
    return m

if __name__ == '__main__':
    a = sys.argv[1:]; f = a[0] if a else SALIDA; cl = a[1] if len(a) > 1 else ''; os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True)
    if cl == '-': m = construir(); hornear_luz(m); print(m.escribir(f))
    else:
        from shinobi import aliviar; m = construir(True, set(cl.split(',')) if cl else None); print(m.escribir(f), aliviar(f))
        if getattr(m, 'rival', None) and m.rival.clips: r = os.path.join(os.path.dirname(os.path.abspath(f)), 'Recluta_de_la_malabarista.glb'); print(m.rival.escribir(r), aliviar(r))
    print(len(m.orden), 'piezas', sum(len(q['caras']) for q in m.piezas.values()), 'caras')
