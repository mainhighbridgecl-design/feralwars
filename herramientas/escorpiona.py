"""Escorpiona sobreprotectora (Escorpión, Fortaleza del Huargo, Nv 18), rehecha desde cero como personaje con el estilo del Ratón ladrón.

Quién es: Doña Ponzoña, mamá de siete. Se mudó a la fortaleza de los lobos porque «tiene buenas murallas para criar». Para ella todo es
peligroso: hasta su propio aguijón, y por eso le puso un CORCHO, para que los niños no se pinchen. Cuando lo saca, ¡pop!, es porque va en serio.

Lo que lleva: moño con palillos de tejer, pañuelo de lunares con nudo, delantal con bolsillo (mamadera, chupete), el manojo de llaves de la
fortaleza, ocho pantuflas (las de adelante, de lobito) y dos ojos en la nuca, porque una mamá ve todo. La cuna es un escudo del Huargo dado vuelta,
y la cola le sirve de móvil: cuelgan una luna, una estrella, un corazón y un lobito. A la luz de la luna brilla, como los escorpiones de verdad.

Sus hijos: Uno (casco de olla), Dos (bufanda hasta los ojos), Tres (salvavidas), Cuatro (almohadones amarrados), Cinco (duerme siempre), Seis (lentes y
parches) y Siete, el más chico, que se sacó todo, usa el babero de capa y se escapa cada vez que ella los cuenta.

Se modela en la pose de reposo en bloques; +z adelante, y arriba, "D" es +x. La falda del delantal es tela (m.blandas) con cuatro huesos. Las piezas
Luz* son los filos que brillan y las Fx los efectos: van escondidas (escala 0.002).

Uso: python3 herramientas/escorpiona.py [salida.glb] [Clip1,Clip2 | --quieto]   (por defecto arte3d/pruebas/escorpiona/Escorpiona_sobreprotectora.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
try: from prismas import cruz          # la rápida; las prismas.py que no la traen usan la de numpy
except ImportError: from numpy import cross as cruz
from raton_ladron import bola, aro, disco, estrella, escalar

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
NOMBRE = 'Escorpiona_sobreprotectora'; RAIZ_P = 'Ponzona'

Q0, Q1, Q2, Q3, Q4 = (rgb(c) for c in ('#ffdf92', '#fdb244', '#ea8426', '#b34c1c', '#5e2116'))               # caparazón: miel a café tostado
C0, C1, C2, C3 = (rgb(c) for c in ('#fff4df', '#ffdfb8', '#eeb586', '#b9734c'))                                 # cara y panza
H0, H1, H2 = (rgb(c) for c in ('#8d3f62', '#5a2146', '#2c0e28'))                                                 # pelo ciruela
T0, T1, T2, T3 = (rgb(c) for c in ('#9af5e6', '#35c9bb', '#178c86', '#0c4c52'))                                 # turquesa: delantal y pañuelo
R0, R1, R2, R3 = (rgb(c) for c in ('#ff7d74', '#dd3a4e', '#9d1f3c', '#5a1028'))                                 # rojo del Huargo
O0, O1, O2, O3 = (rgb(c) for c in ('#fff0a6', '#ffc93f', '#d98f1f', '#8a5212'))                                 # oro
A0, A1, A2, A3 = (rgb(c) for c in ('#dfe7f7', '#a3b1d1', '#6a779f', '#3b4469'))                                 # acero
G0, G1, G2, G3 = (rgb(c) for c in ('#eef1f8', '#b9c0d6', '#8089a8', '#4b5272'))                                 # lana gris (lobitos)
V0, V1, V2, V3 = (rgb(c) for c in ('#f2ffb0', '#b2f03c', '#63c022', '#2b6c18'))                                 # veneno
M0, M1, M2 = (rgb(c) for c in ('#d9a066', '#9a6236', '#5a3318'))                                                 # madera y corcho
L0, L1, L2 = (rgb(c) for c in ('#fffaf0', '#f0e4d4', '#d3bfae'))                                                 # lana clara, lunares
B0, B1, B2 = (rgb(c) for c in ('#fff1cf', '#ffd99c', '#eea163'))                                                 # crías recién nacidas
MO0, MO1, MO2 = (rgb(c) for c in ('#ffe07a', '#f2b632', '#b97c16'))                                              # mostaza
AZ0, AZ1, AZ2 = (rgb(c) for c in ('#a9d4ff', '#4d8fe0', '#264f9c'))                                              # azul
ROSA0, ROSA1, ROSA2 = (rgb(c) for c in ('#ffd0d6', '#ff93a8', '#d9587c'))
I0, I1, I2, I3 = (rgb(c) for c in ('#e4ff9a', '#7fe04a', '#1f9a52', '#0b3d2c'))                                 # iris verde veneno
BLANCO, NEGRO, BOCA, BOCA2, LENGUA = (rgb(c) for c in ('#fffdf6', '#1a0a18', '#cf3f5c', '#5a1028', '#ff8fa2'))

CORTO = ((0, .62), (.42, 1.0), (1, 0)); LANA = ((0, .60), (.32, 1.0), (.74, .82), (1, .14)); PLUMA = ((0, .85), (.28, 1.0), (.64, .60), (1, 0))
HC = V(0, 1.050, .125)                                         # centro de la cabeza
HOM, COD, MUN = V(.205, .752, .085), V(.385, .590, .050), V(.415, .650, .265)          # hombro, codo y muñeca (lado D)
CADP = [V(.120, .405, .130), V(.150, .398, .030), V(.156, .398, -.085), V(.132, .405, -.200)]          # de dónde nace cada pata
PIEP = [V(.345, 0, .430), V(.560, 0, .170), V(.570, 0, -.200), V(.430, 0, -.540)]          # dónde pisa cada pantufla
YAWP = [24., 66., 112., 150.]          # hacia dónde apunta cada pantufla (0 = adelante, 90 = afuera)
FEM, TIB, TOBY = .300, .440, .088          # largos de la pata y alto del tobillo
NP = [f'{l}{i}' for i in range(4) for l in 'DI']          # D0 I0 D1 I1...
lado = lambda p, s: V(p[0]*s, p[1], p[2])
def lim_(x, a=0.0, b=1.0): return min(b, max(a, x))


class Figura(Modelo):
    def gema(s, c, eje, r, h, col, mat='Pelo', **k): return Modelo.gema(s, c, eje, r, h, col, mat, **k)

def materiales(m):
    m.material('Pelo', (.5, .5, .5), rug=.8)
    m.material('Quitina', (.52, .52, .52), met=.05, rug=.42)
    m.material('Seda', (.5, .5, .5), met=.04, rug=.55)
    m.material('Metal', (.55, .55, .55), met=.45, rug=.30)
    m.material('Brillo', (.03, .03, .03), emis=(1.0, .97, .94), fuerza=1.0, rug=.7)
    m.material('FxSol', (.03, .02, .01), emis=(1.0, .74, .16), fuerza=1.0, rug=.7)
    m.material('FxRojo', (.03, .01, .01), emis=(1.0, .12, .07), fuerza=1.0, rug=.7)
    m.material('FxVeneno', (.02, .03, .01), emis=(.56, 1.0, .13), fuerza=1.0, rug=.7)
    m.material('FxLuna', (.01, .03, .03), emis=(.20, .92, 1.0), fuerza=1.05, rug=.7)
    m.material('FxRosa', (.03, .01, .02), emis=(1.0, .42, .66), fuerza=1.0, rug=.7)
    m.material('Sombra', (.030, .020, .040), rug=1.0)


def quit_(n, z=0.0, claro=0.0): return mz(Q3, Q1, lim_(.46 + .50*n[1] + z)) if claro == 0 else mz(mz(Q3, Q1, lim_(.46 + .50*n[1] + z)), Q0, claro)
def malla(m, P, col, mat='Pelo', cierra=False, hacia=None, jit=.03):
    """Superficie de una grilla de puntos [fila][columna]; col(i, j, centro, normal)."""
    F, C = len(P), len(P[0]); base = 1 + m.az.uniform(-.03, .03)
    for i in range(F - 1):
        for j in range(C if cierra else C - 1):
            Q = [P[i][j], P[i][(j + 1) % C], P[i + 1][(j + 1) % C], P[i + 1][j]]; k = 1 + m.az.uniform(-jit, jit); u = [Q[0]] + [Q[q] for q in range(1, 4) if np.linalg.norm(Q[q] - Q[q - 1]) > 1e-6]
            if len(u) > 2 and np.linalg.norm(u[0] - u[-1]) < 1e-6: u.pop()
            if len(u) < 3: continue
            u = np.array(u); n = Modelo._normal(u); a = np.linalg.norm(n)
            if a < 1e-10: continue
            n = n/a; c = u.mean(0)
            if hacia is not None and np.dot(n, hacia(c)) < 0: u, n = u[::-1], -n
            m.cara(u, n, np.clip(np.asarray(col(i, j, c, n) if callable(col) else col)*base*k, 0, 1), mat)

TRAZOS = {'1': [[(-.20, .28), (.04, .50), (.04, -.50)]], '2': [[(-.27, .24), (-.17, .43), (.04, .50), (.24, .40), (.26, .18), (.06, -.10), (-.28, -.47), (.30, -.47)]],
          '3': [[(-.27, .38), (-.05, .50), (.20, .42), (.23, .20), (-.02, .03), (.26, -.12), (.26, -.36), (.02, -.50), (-.28, -.38)]], '4': [[(.12, -.50), (.12, .50), (-.30, -.16), (.32, -.16)]], '5': [[(.26, .47), (-.20, .47), (-.24, .06), (.06, .12), (.27, -.10), (.22, -.38), (-.02, -.50), (-.28, -.38)]],
          '6': [[(.20, .48), (-.10, .26), (-.27, -.12), (-.20, -.40), (.04, -.50), (.26, -.32), (.22, -.08), (.0, .02), (-.24, -.12)]], '7': [[(-.28, .47), (.28, .47), (-.04, -.50)]], '?': [[(-.24, .26), (-.12, .46), (.10, .48), (.25, .30), (.18, .10), (.0, -.04), (.0, -.22)], [(.0, -.42), (.0, -.50)]]}
def cifra(m, q, c, ex, ey, alto, g, col, mat='Seda', n=5, aplana=.6):
    """Un número hecho de trazos gordos; q: '1'..'7'."""
    c, ex, ey = np.asarray(c, float), np.asarray(ex, float), np.asarray(ey, float); ez = uni(cruz(ex, ey))
    for T in TRAZOS[q]:
        P = [c + ex*x*alto + ey*y*alto for x, y in T]
        for a, b in zip(P[:-1], P[1:]): d = uni(b - a); m.tubo([a - d*g*.55, b + d*g*.55], [g, g], col, mat, n=n, arriba=ez, aplana=aplana, jit=0, jit_p=0)
def corazon(m, c, eje, r, h, col, mat='Seda', arriba=Y):
    """Corazón plano con volumen."""
    S, N = marco(eje, arriba); e = uni(eje); P = [c + S*r*x + N*r*y for x, y in ((0, -1.05), (.62, -.42), (1.0, .12), (.92, .56), (.52, .80), (.16, .66), (0, .36), (-.16, .66), (-.52, .80), (-.92, .56), (-1.0, .12), (-.62, -.42))]; n = len(P); o = c - N*r*.05
    for k in range(n):
        for z in (1, -1):
            t = np.array([P[k], P[(k + 1) % n], o + e*h*z]); q = Modelo._normal(t)
            if np.dot(q, e*z) < 0: t = t[::-1]; q = -q
            m.cara(t, uni(q), np.clip(np.asarray(col)*(1 + .08*((k % 3) - 1)), 0, 1), mat)


# ------------------------------------------------------------------------------ la cola: tramos de largo fijo sobre un arco
COLA_L = [.235, .252, .260, .262, .256, .235]; COLA_B = V(0, .505, -.560); COLA_G = V(0, 1.755, -.365); COLA_W = V(0, .25, -1); TEL_D = uni(V(0, -.42, 1)); TEL_L = .270
def arco_cola(b, g, L, comba, q=1.0):
    """Puntos de una cadena que va de b a g doblándose parejo, con la panza hacia "comba". q > 1 junta la curva hacia la punta."""
    b, g = np.asarray(b, float), np.asarray(g, float); L = np.asarray(L, float); d = g - b; D = float(np.linalg.norm(d)); u = d/max(D, 1e-6); w = np.asarray(comba, float); w = uni(w - u*np.dot(w, u)); tot = L.sum(); k = max(1.0, D/(tot*.997)); L = L*k; tot *= k; t = (np.cumsum(L) - L/2)/tot; f = t**q
    def R(A): a = A*(.5 - f); return np.array([(L*np.cos(a)).sum(), (L*np.sin(a)).sum()]), a
    lo, hi = 0.0, 5.6
    for _ in range(40):
        A = (lo + hi)/2
        if np.linalg.norm(R(A)[0]) > D: lo = A
        else: hi = A
    r, a = R((lo + hi)/2); a = a - math.atan2(r[1], r[0]); X_ = [b]; E, N = [], []
    for ai, li in zip(a, L): e = u*math.cos(ai) + w*math.sin(ai); E.append(e); N.append(w*math.cos(ai) - u*math.sin(ai)); X_.append(X_[-1] + e*li)
    return X_, E, N, k

def tallo(m, p, e, n_, L, r, i, luz):
    """Un tramo de la cola: barrilito con quilla, canto claro y dos espinas arriba."""
    lat = uni(cruz(e, n_)); lat = lat if lat[0] > 0 else -lat; col = lambda u, k, c, n: Q4 if u < .22 or u > .93 else (Q0 if .78 < u < .93 else mz(Q3 if u < .36 else Q2, Q1, lim_(.40 + .45*np.dot(n, n_) + .18*n[1] + .25*(u - .4))) if np.dot(n, n_) > -.45 else mz(C2, Q1, .60))
    m.loft([ovalo(p + e*L*t, lat, n_, r*k, r*k*1.02, r*k*.92, n=11, p=2.5) for t, k in ((-.10, .46), (.0, .64), (.07, .68), (.15, .86), (.42, .96), (.70, 1.12), (.84, 1.22), (.93, 1.20), (.99, .98), (1.07, .58))], col, 'Quitina', jit=.03)
    for s in (1, -1): m.mechon(p + e*L*.78 + n_*r*1.02 + lat*s*r*.52, uni(e*.8 + n_*.9 + lat*s*.3), .070, .026, .020, Q2, Q4, arriba=n_, perfil=CORTO, mat='Quitina')
    luz.append((p + e*L*.80, e, r*1.13, n_))

def cola(m):
    X_, E, N, _ = arco_cola(COLA_B, COLA_G, COLA_L, COLA_W); m.cola_x, m.cola_e, m.cola_n = X_, E, N; R_ = [.098, .094, .089, .085, .080, .075]; luz = []
    for i in range(6): m.pieza(f'Cola{i}', X_[i], 'Lomo' if i == 0 else f'Cola{i - 1}'); tallo(m, X_[i], E[i], N[i], COLA_L[i], R_[i], i, luz)
    m.luz_cola = luz; g, d = X_[-1], TEL_D; n_ = uni(Y - d*np.dot(Y, d)); m.telson_n = n_; m.pieza('Aguijon', g, 'Cola5')
    m.loft([ovalo(g + d*z, X, n_, w, u, b, n=12, p=2.2) for z, w, u, b in ((-.030, .034, .034, .034), (-.005, .062, .056, .060), (.045, .094, .082, .096), (.095, .098, .084, .104), (.140, .074, .066, .080), (.168, .040, .040, .044), (.180, .026, .028, .028))], lambda u, k, c, n: mz(V3, V0, lim_(.40 + .55*n[1])) if .36 < u < .80 else mz(Q4, Q1, lim_(.45 + .5*n[1])), 'Quitina', jit=.03)
    P = [g + d*z + n_*y for z, y in ((.170, .000), (.205, .010), (.240, .006), (.268, -.016), (.284, -.050))]; m.tubo(P, [.027, .024, .018, .011, .0008], [Q4, Q4, NEGRO], 'Quitina', n=7, arriba=n_, jit=.02); m.punta = P[-1]
    for s in (1, -1): m.gema(g + d*.075 + X*s*.050 + n_*.066, uni(X*s*.6 + Y), .017, .004, BLANCO, 'Brillo', n=6, h2=.003)
    # el corcho: puesto en la punta, y colgando de su hilo cuando se lo saca
    c = P[-1]; e = uni(P[-1] - P[-2] + d*.02); m.pieza('Corcho', c - e*.018, 'Aguijon'); corcho(m, c - e*.018, e, 1.0)
    k = g + d*.150 - n_*.070; m.pieza('CorchoC', k, 'Aguijon', escala=.002); m.tubo([k, k - Y*.075], [.0040, .0040], L1, n=4); corcho(m, k - Y*.098, -Y, .92)
    m.pieza('LuzTelson', g + d*.07, 'Aguijon', escala=.002); aro(m, g + d*.045, d, .100, .0075, BLANCO, 'FxLuna', n=16, n2=4); aro(m, g + d*.118, d, .098, .0075, BLANCO, 'FxLuna', n=16, n2=4)
def corcho(m, c, e, k):
    S, N = marco(e, X); m.loft([ovalo(c + e*z*k, S, N, r*k, r*k, n=9, p=2) for z, r in ((-.026, .024), (-.020, .029), (.022, .035), (.030, .030))], lambda u, kk, q, n: M0 if kk % 3 else mz(M0, M1, .5), jit=.10)
    for a, z in ((.5, 0), (2.2, .012), (4.1, -.008)): d = S*math.cos(a) + N*math.sin(a); m.gema(c + d*.031*k + e*z*k, d, .0065*k, .001, M2, 'Pelo', n=5, h2=.003)
    m.tubo([c + S*.030*k*math.cos(a) + N*.030*k*math.sin(a) - e*.010*k for a in np.linspace(0, TAU, 10)], [.0042*k]*10, R1, 'Seda', n=4, tapas=(False, False))

def movil(m):
    """El móvil de cuna: una cruceta de madera que cuelga del cuarto tramo de la cola, con luna, estrella, corazón y un lobito."""
    X_, N = m.cola_x, m.cola_n; a = mz(X_[4], X_[5], .50) - N[4]*.075; b = a - Y*.115; m.pieza('Movil', a, 'Cola4'); m.tubo([a, b], [.0040, .0040], L1, n=4); bola(m, b, .017, O1, 'Metal', n=7)
    m.movil_b = b; r = .135; br = [uni(V(math.sin(g), 0, math.cos(g))) for g in (math.pi/4, 3*math.pi/4, 5*math.pi/4, 7*math.pi/4)]
    for d in br[:2]: m.tubo([b - d*r, b + d*r], [.0085, .0085], M1, n=5); [bola(m, b + d*r*s, .012, R1, 'Seda', n=6) for s in (1, -1)]
    m.colgantes = []
    for i, d in enumerate(br):
        p = b + d*r*.96; h = (.085, .120, .070, .105)[i]; c = p - Y*h; nm = f'Mov{i}'; m.pieza(nm, p, 'Movil'); m.colgantes.append(c); m.tubo([p, c + Y*.025], [.0028, .0028], L1, n=3)
        if i == 0:          # luna
            A = [(math.cos(w), math.sin(w)) for w in np.linspace(-2.05, 2.05, 9)]; P = [V(-x*.036 + .010, y*.036, 0) for x, y in A]; I = [V(-x*.030 + .024 - .0, y*.0355, 0)*V(1, 1, 1) for x, y in A]
            m.loft([np.array([c + p1 + Z*.0075, c + p2 + Z*.0060, c + p2 - Z*.0060, c + p1 - Z*.0075]) for p1, p2 in zip(P, [q*V(.62, .86, 1) + V(.004, 0, 0) for q in P])], O0, 'Metal', jit=.03)
        elif i == 1: estrella(m, c, .040, .012, O1, 'Metal')
        elif i == 2: corazon(m, c, Z, .034, .015, R1)
        else:          # lobito de fieltro
            bola(m, c, (.034, .028, .024), lambda u, k, q, n: G2 if q[1] > c[1] - .004 else G0, n=9, eje=Y, jit=.03); m.gema(c + V(0, -.008, .024), Z, .011, .010, G0, n=6); m.gema(c + V(0, -.004, .036), Z, .0055, .003, NEGRO, n=5)
            for s in (1, -1): m.mechon(c + V(s*.018, .020, 0), uni(V(s*.35, 1, 0)), .028, .011, .006, G2, G3, arriba=Z); m.gema(c + V(s*.013, .004, .022), Z, .0040, .002, NEGRO, n=5)
    m.pieza('LuzMovil', b, 'Movil', escala=.002); aro(m, b, Y, r*.98, .0055, BLANCO, 'FxRosa', n=22, n2=4, arriba=Z); aro(m, b, Y, r*.60, .0040, BLANCO, 'FxRosa', n=18, n2=4, arriba=Z)


# ------------------------------------------------------------------------------ lomo, torso y panza
LOMO = [(.170, .100, .070, .080, .410), (.130, .170, .100, .105, .412), (.030, .205, .112, .112, .414), (-.090, .222, .116, .114, .418), (-.220, .218, .114, .110, .424), (-.340, .196, .108, .100, .434), (-.450, .158, .096, .086, .450), (-.540, .110, .080, .070, .470), (-.590, .060, .050, .046, .482)]
def lomo(m):
    m.pieza('Cuerpo', (0, 0, 0), RAIZ_P); m.pieza('Cadera', (0, .420, .060), 'Cuerpo'); m.pieza('Lomo', (0, .430, .020), 'Cadera')
    m.loft([ovalo((0, y, z), X, Y, w, a, b, n=16, p=2.3) for z, w, a, b, y in LOMO], lambda u, k, c, n: mz(C3, C1, lim_(.62 + .45*n[1])) if n[1] < -.25 else mz(Q4, Q3, .5), 'Quitina', jit=.03)
    zs = [q[0] for q in LOMO[::-1]]; f = lambda z, i: float(np.interp(z, zs, [q[i] for q in LOMO[::-1]])); m.luz_lomo = []
    for i in range(7):          # placas que se montan, cada una con su canto claro
        z0, z1 = .150 - .098*i, .150 - .098*(i + 1) - .022; G = []
        for t in (0, .28, .60, .86, 1.0):
            z = z0 + (z1 - z0)*t; k = 1.015 + .055*t; w, a, y = f(z, 1)*k + .006, f(z, 2)*k + .004, f(z, 4); G.append([V(w*math.copysign(abs(math.sin(g))**.86, math.sin(g)), y + a*math.copysign(abs(math.cos(g))**.90, math.cos(g)), z) for g in np.linspace(-1.92, 1.92, 15)])
        malla(m, G, lambda r, j, c, n: Q0 if r == 3 else mz(Q3, Q1, lim_(.40 + .55*n[1] - .10*(r == 0) + .06*(j % 2))), 'Quitina', hacia=lambda c, y=f((z0 + z1)/2, 4): c - V(0, y, c[2]))
        malla(m, [G[-1], [V(p[0]*.95, f(z1, 4) + (p[1] - f(z1, 4))*.92, p[2] + .004) for p in G[-1]]], Q4, 'Quitina', hacia=lambda c: -Z); m.luz_lomo.append(G[3])
TORSO = [(.405, .150, .120, .140, .060), (.440, .200, .180, .165, .066), (.500, .226, .214, .176, .072), (.565, .228, .218, .176, .078), (.630, .214, .198, .168, .084), (.700, .192, .166, .156, .090), (.765, .166, .138, .140, .096), (.820, .128, .108, .116, .100), (.865, .090, .078, .084, .102), (.890, .070, .062, .066, .102)]
def torso(m):
    m.pieza('Pecho', (0, .470, .050), 'Cadera'); m.pieza('Torso', (0, .600, .080), 'Pecho')
    m.loft([ovalo((0, y, z), X, Z, w, a, b, n=18, p=2.2) for y, w, a, b, z in TORSO], lambda u, k, c, n: (mz(C2, C0, lim_(.55 + .4*n[1] + .25*n[2])) if n[2] > .30 else mz(Q3, Q1, lim_(.45 + .5*n[1]))), 'Quitina', jit=.02)
    ys = [q[0] for q in TORSO]; f = lambda y, i: float(np.interp(y, ys, [q[i] for q in TORSO])); m.luz_torso = []
    for i, (y0, y1) in enumerate(((.840, .735), (.760, .645), (.670, .545), (.570, .450))):          # las placas de la espalda y los costados: abiertas adelante, como un chaleco
        G = []; ab = 2.20 - .06*i
        for t in (0, .30, .66, .88, 1.0): y = y0 + (y1 - y0)*t; k = 1.015 + .055*t; w, b, z, a_ = f(y, 1)*k + .005, f(y, 3)*k + .005, f(y, 4), f(y, 2)*k + .005; G.append([V(w*math.sin(g), y, z - (b if math.cos(g) > 0 else a_)*math.cos(g)) for g in np.linspace(-ab, ab, 17)])
        malla(m, G, lambda r, j, c, n: Q0 if r == 3 else mz(Q3, Q1, lim_(.46 + .50*n[1] - .08*(r == 0) + .06*(j % 2))), 'Quitina', hacia=lambda c: V(c[0], 0, c[2] - .08)); malla(m, [G[-1], [V(p[0]*.94, p[1] + .004, .08 + (p[2] - .08)*.94) for p in G[-1]]], Q4, 'Quitina', hacia=lambda c: -Y); m.luz_torso.append(G[3])
    for y in (.625, .695, .760): P = [q[0] + q[1]*.0015 for q in m.pegar(['Torso'], [V(x, y - .012*(1 - (x/.1)**2), 1) for x in np.linspace(-.100, .100, 9)], [-Z]*9) if q]; m.tubo(P, [.0034]*len(P), C3, 'Pelo', n=4, jit=0, jit_p=0)          # rayitas de la panza


# ------------------------------------------------------------------------------ patas y pantuflas
def dir_yaw(a): a = math.radians(a); return V(math.sin(a), 0, math.cos(a))
def rodilla(H, A, s):
    """Dónde dobla la pata: hacia arriba y afuera."""
    d = A - H; D = float(np.linalg.norm(d)); u = d/D; x = (FEM**2 - TIB**2 + D*D)/(2*D); h = math.sqrt(max(0, FEM**2 - x*x)); fuera = uni(V(d[0], 0, d[2])); q = V(0, 1.0, 0) + fuera*.75; q = uni(q - u*np.dot(q, u)); return H + u*x + q*h
def pantufla(m, c, d, tipo, k=1.0):
    """Pantufla de lana: suela, empeine gordo, ribete peludo y su gracia. c: centro en el piso; d: hacia dónde apunta."""
    L = uni(cruz(Y, d)); P = {0: (G2, G1, G0), 1: (R1, R0, L0), 2: (MO1, MO0, L0), 3: (AZ1, AZ0, L0), 4: (T1, T0, L0)}[tipo]; q = lambda x, y, z: c + (L*x + Y*y + d*z)*k
    m.loft([ovalo(q(0, .012, z), L, Y, w*k, .012*k, .012*k, n=10, p=2.6) for z, w in ((-.088, .026), (-.076, .044), (.0, .050), (.060, .056), (.092, .044), (.104, .022))], M1, 'Pelo', jit=.03)
    m.loft([ovalo(q(0, y, z), L, Y, w*k, a*k, .018*k, n=11, p=2.2) for z, y, w, a in ((-.084, .030, .024, .024), (-.070, .030, .043, .044), (-.020, .030, .049, .052), (.036, .028, .055, .050), (.078, .026, .049, .036), (.100, .024, .024, .016))], lambda u, kk, cc, n: mz(P[0], P[1], lim_(.45 + .55*n[1])), 'Pelo', jit=.04)
    for i in range(11): a = TAU*i/11; o = L*math.cos(a)*.040 + d*(math.sin(a)*.040 - .036); bola(m, c + (o + Y*.076)*k, .0165*k, P[2] if i % 2 else P[2]*.93, n=6, jit=.03)          # ribete
    if tipo == 0:          # lobito
        m.loft([ovalo(q(0, .046, z), L, Y, w*k, a*k, a*k, n=8, p=2.2) for z, w, a in ((.070, .030, .024), (.104, .026, .020), (.126, .014, .012))], G0, 'Pelo', jit=.03); m.gema(q(0, .054, .126), uni(d + Y*.3), .012*k, .008*k, NEGRO, 'Seda', n=6)
        for s in (1, -1): m.mechon(q(s*.030, .070, .034), uni(Y + L*s*.35 - d*.25), .052*k, .020*k, .011*k, G2, G3, arriba=d); m.mechon(q(s*.030, .072, .040), uni(Y + L*s*.35 - d*.25), .036*k, .011*k, .008*k, ROSA1, ROSA0, arriba=d); m.gema(q(s*.024, .068, .070), uni(d + Y*.7 + L*s*.3), .0085*k, .003*k, NEGRO, 'Seda', n=7); m.gema(q(s*.024 + .002, .072, .073), uni(d + Y*.7 + L*s*.3), .0030*k, .002*k, BLANCO, 'Brillo', n=5)
    elif tipo in (1, 3): bola(m, q(0, .078, .052), .022*k, lambda u, kk, cc, n: L0 if (kk + int(u*6)) % 2 else L1, n=8, jit=.05)          # pompón
    elif tipo == 2: corazon(m, q(0, .074, .050), uni(Y + d*.5), .022*k, .010*k, R1, arriba=d)
    else: estrella(m, q(0, .074, .050), .024*k, .008*k, MO0, 'Seda', eje=uni(Y + d*.5))
TIPOS = {'D0': 0, 'I0': 0, 'D1': 1, 'I1': 3, 'D2': 2, 'I2': 1, 'D3': 3, 'I3': 4}
def patas(m):
    m.pata = {}
    for i in range(4):
        for l, s in (('D', 1), ('I', -1)):
            n = f'{l}{i}'; H, F = lado(CADP[i], s), lado(PIEP[i], s); d = dir_yaw(s*YAWP[i]); A = F - d*.036 + Y*TOBY; K = rodilla(H, A, s); m.pata[n] = dict(H=H, F=F, A=A, K=K, d=d, s=s)
            m.pieza('Femur' + n, H, 'Cadera'); e = uni(K - H); S_, N_ = marco(e, Y); L = np.linalg.norm(K - H)
            m.loft([ovalo(H + e*L*t, S_, N_, r*.80, r*1.12, r, n=9, p=2.3) for t, r in ((-.24, .030), (-.10, .052), (.14, .061), (.55, .054), (.80, .052), (.90, .056), (1.00, .050), (1.08, .026))], lambda u, k, c, n_: Q4 if u > .84 else (Q0 if .68 < u < .84 and n_[1] > -.2 else mz(Q3, Q1, lim_(.45 + .55*n_[1]))), 'Quitina', jit=.03)
            m.pieza('Tibia' + n, K, 'Femur' + n); e = uni(A - K); S_, N_ = marco(e, Y); L = np.linalg.norm(A - K)
            m.loft([ovalo(K + e*L*t, S_, N_, r*.86, r, r, n=8, p=2.2) for t, r in ((-.09, .024), (-.01, .046), (.08, .050), (.16, .046), (.40, .040), (.46, .042), (.50, .037), (.80, .029), (1.02, .024))], lambda u, k, c, n_: Q0 if .12 < u < .25 else (Q4 if u < .12 or .50 < u < .62 else mz(Q3, Q1, lim_(.55 + .5*n_[1] - .35*(u - .5)))), 'Quitina', jit=.03)
            for t in (.30, .52): m.mechon(K + e*L*t + N_*.024, uni(N_ + e*.7), .036, .008, .007, Q3, Q4, arriba=N_, mat='Quitina')          # espinitas
            m.pieza('Pie' + n, A, 'Tibia' + n); m.tubo([A + Y*.014, F - d*.030 + Y*.030, F + d*.024 + Y*.016], [.023, .026, .012], [Q3, Q4], 'Quitina', n=7)
            for x in (1, -1): m.mechon(F + d*.010 + Y*.018 + cruz(Y, d)*x*.012, uni(d + cruz(Y, d)*x*.35 - Y*.12), .050, .010, .009, Q4, NEGRO, arriba=Y, mat='Quitina')          # la uña partida, debajo de la pantufla
            m.pieza('Pantu' + n, A, 'Pie' + n); pantufla(m, F, d, TIPOS[n], 1.10 if i == 0 else 1.0)


# ------------------------------------------------------------------------------ brazos y pinzas
PZ_K = dict(D=1.36, I=1.24); AG = .245          # tamaño de cada pinza y a cuánto de la muñeca agarra
def brazos(m):
    m.agarre = {}; m.luz_pinza = {}
    for l, s in (('D', 1), ('I', -1)):
        hom, cod, mun = lado(HOM, s), lado(COD, s), lado(MUN, s); m.pieza('Brazo' + l, hom, 'Pecho'); d = uni(cod - hom); S, N = marco(d, V(0, 1, .2)); L = np.linalg.norm(cod - hom)
        m.loft([ovalo(hom + d*L*t, S, N, r, r, n=10, p=2.3) for t, r in ((-.36, .040), (-.16, .070), (.10, .078), (.55, .064), (.86, .060), (.98, .056), (1.10, .030))], lambda u, k, c, n: Q0 if .64 < u < .78 else (Q4 if u > .84 else mz(Q3, Q1, lim_(.46 + .52*n[1]))), 'Quitina', jit=.03)
        m.mechon(hom + d*L*.10 + N*.062, uni(N + V(s*.4, .2, -.2)), .060, .030, .022, Q2, Q4, arriba=uni(d), mat='Quitina', perfil=CORTO)
        m.pieza('Antebrazo' + l, cod, 'Brazo' + l); d = uni(mun - cod); S, N = marco(d, Y); L = np.linalg.norm(mun - cod)
        m.loft([ovalo(cod + d*L*t, S, N, r, r, n=10, p=2.3) for t, r in ((-.24, .034), (-.08, .056), (.20, .068), (.60, .064), (.86, .054), (1.04, .042))], lambda u, k, c, n: Q4 if u < .10 else mz(Q3, Q1, lim_(.46 + .52*n[1])), 'Quitina', jit=.03)
        if s < 0:          # el calentador tejido que le regaló la abuela, a rayas
            for j in range(6): t = .16 + .125*j; r = float(np.interp(t, (.20, .60, .86), (.068, .064, .054))) + .010; m.loft([ovalo(cod + d*L*(t + z), S, N, r*k, r*k, n=12, p=2) for z, k in ((-.062, .95), (-.030, 1.08), (.030, 1.08), (.062, .95))], lambda u, k, c, n, j=j: (R1, L0, T1)[j % 3]*(1.0 if k % 2 else .90), 'Pelo', jit=.04)
        else:          # el hilo atado para no olvidarse de algo (ya no sabe de qué)
            c = cod + d*L*.74; aro(m, c, d, .064, .0070, R1, 'Seda', n=14, n2=5, arriba=N); b = c + N*.066
            for x in (1, -1): Q = [b, b + S*x*.030 + N*.026, b + S*x*.052 + N*.010, b + S*x*.026 - N*.004, b]; m.tubo(Q, [.0055, .0065, .0070, .0065, .0055], R0, 'Seda', n=5); m.tubo([b, b + S*x*.026 + N*.006 + d*.034, b + S*x*.032 - N*.006 + d*.060], [.0055, .0050, .0030], R1, 'Seda', n=4)
        # la pinza: palma de almendra, dedo fijo afuera y dedo que se cierra adentro, con dientes y puntas oscuras
        K = PZ_K[l]; m.pieza('Pinza' + l, mun, 'Antebrazo' + l); q = lambda x, y, z: mun + V(s*x, y, z)*K          # x: hacia afuera
        cq = lambda u, k, c, n: Q0 if n[1] > .86 and u < .7 else mz(Q3, Q1, lim_(.48 + .50*n[1] + .10*(k % 2)))
        m.loft([ovalo(q(x, 0, z), X*s, Y, w*K, h*K, h*K, n=13, p=2.35) for z, x, w, h in ((-.030, .0, .034, .032), (-.006, .0, .058, .052), (.050, .004, .092, .072), (.105, .006, .104, .078), (.155, .008, .096, .070), (.190, .012, .072, .054), (.205, .016, .046, .036))], cq, 'Quitina', jit=.03)
        for x, z in ((-.030, .060), (.040, .070), (.004, .112)): m.gema(q(x, .072 - .10*abs(x), z), Y, .014*K, .008*K, Q4, 'Quitina', n=6)          # granitos
        P = [q(.052, 0, .150), q(.086, 0, .215), q(.092, 0, .280), q(.068, 0, .345), q(.026, 0, .398)]; m.tubo(P, [.050*K, .046*K, .038*K, .025*K, .001], lambda u, k, c, n: mz(Q4, NEGRO, .4) if u > .74 else (Q3 if u > .55 else mz(Q3, Q1, lim_(.5 + .5*n[1]))), 'Quitina', n=8, arriba=Y, jit=.03)
        for j, (z, x) in enumerate(((.225, .052), (.262, .056), (.300, .046), (.334, .032))): m.mechon(q(x + .008, 0, z), V(-s, 0, .1), .026*K, .010*K, .011*K, C1, C0, arriba=Y, perfil=CORTO, mat='Quitina')
        b = q(-.044, 0, .148); m.pieza('Dedo' + l, b, 'Pinza' + l); bola(m, b, .040*K, Q4, 'Quitina', n=8); P = [b, q(-.080, 0, .215), q(-.080, 0, .280), q(-.050, 0, .344), q(-.004, 0, .392)]; m.tubo(P, [.036*K, .040*K, .033*K, .022*K, .001], lambda u, k, c, n: mz(Q4, NEGRO, .4) if u > .74 else (Q3 if u > .55 else mz(Q3, Q2, lim_(.5 + .5*n[1]))), 'Quitina', n=8, arriba=Y, jit=.03)
        for j, (z, x) in enumerate(((.232, -.048), (.268, -.050), (.306, -.040))): m.mechon(q(x - .008, 0, z), V(s, 0, .1), .024*K, .010*K, .011*K, C1, C0, arriba=Y, perfil=CORTO, mat='Quitina')
        m.agarre[l] = V(s*.004, 0, AG)*K
        if s > 0:          # un parche con corazón (se pinchó tejiendo)
            c = q(.030, .066, .120); n = uni(V(s*.30, 1, .05))
            for a in (35, -35): S_, N_ = marco(n, Z); dd = S_*math.cos(math.radians(a)) + N_*math.sin(math.radians(a)); m.caja(c + n*.008, dd, uni(cruz(n, dd)), n, (.040, .0125, .0040), C1, b=.4, jit=.01)
            corazon(m, c + n*.013, n, .012, .004, R1, arriba=Z)
        m.luz_pinza[l] = ([q(x, .060, z) for x, z in ((.030, .0), (.075, .05), (.092, .10), (.090, .16), (.104, .215), (.108, .28), (.080, .350), (.034, .398))], [q(x, .040, z) for x, z in ((-.062, .155), (-.100, .215), (-.098, .28), (-.062, .348), (-.008, .394))])


# ------------------------------------------------------------------------------ la cabeza: cara de crema, caparazón de miel, pelo recogido
RO, HONDO, ALTO = .0820, .0530, 1.10; OJO = V(.0925, .002, 0)
CRANEO = [(-.205, .060, .055, .055, .010), (-.185, .118, .108, .105, .008), (-.130, .186, .166, .160, .004), (-.050, .228, .198, .188, 0), (.030, .240, .205, .196, 0), (.105, .226, .190, .188, -.002), (.160, .186, .152, .164, -.008), (.193, .126, .098, .118, -.018), (.208, .060, .046, .060, -.026)]
def color_cabeza(u, k, c, n):
    x, y, z = c - HC; cara = z > .02 and (x/.205)**2 + ((y + .040)/.158)**2 < 1.0
    return mz(C2, C0, lim_(.58 + .35*n[1] + .25*n[2])) if cara else mz(Q3, Q1, lim_(.48 + .50*n[1]))
def cabeza(m):
    m.pieza('Cabeza', (0, .880, .095), 'Pecho'); m.cabeza_c = HC.copy()
    m.loft([ovalo((0, y, z), X, Z, w, w*.92, n=12, p=2.1) for y, w, z in ((.850, .070, .100), (.880, .078, .105), (.930, .092, .112))], Q4, 'Quitina')
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=24, p=2.15) for z, w, a, b, dy in CRANEO], color_cabeza, 'Pelo', jit=.018)
    for s in (1, -1):          # los cachetes, con su rubor
        bola(m, HC + V(s*.122, -.082, .118), (.076, .062, .060), lambda u, k, c, n: mz(C2, C0, lim_(.60 + .4*n[1] + .2*n[2])), n=13, eje=Y, filas=(-.95, -.72, -.30, .20, .66, .94), jit=.015)
        q = m.pegar(['Cabeza'], [HC + V(s*.146, -.070, .6)], [V(0, 0, -1)], .8)[0]; m.gema(q[0] + q[1]*.001, q[1], .034, .003, ROSA0, 'Pelo', n=11, h2=.004, aplana=.66); [m.trazo([(p[0] + p[1]*.003, p[1]) for p in m.pegar(['Cabeza'], [HC + V(s*(.134 + .014*j) + s*d*.006, -.070 + d*.011, .6) for d in (-1, 0, 1)], [-Z]*3, .8) if p], .0028, .003, ROSA1, 'Pelo') for j in range(3)]
        for j, (a, y) in enumerate(((66, .040), (76, .012), (84, -.018))): q = m.pegar(['Cabeza'], [HC + V(s*math.sin(math.radians(a)), 0, math.cos(math.radians(a)))*.5 + Y*y], [-V(s*math.sin(math.radians(a)), 0, math.cos(math.radians(a)))], .8)[0]; m.gema(q[0] + q[1]*.002, q[1], .0135 - .001*j, .006, NEGRO, 'Seda', n=8, h2=.004); m.gema(q[0] + q[1]*.008 + Y*.004, q[1], .0034, .001, BLANCO, 'Brillo', n=5)          # los ojitos de los costados
        # aro: una perla en un anillo de oro
        q = HC + V(s*.236, -.062, -.012); m.pieza('Aro' + ('D' if s > 0 else 'I'), q, 'Cabeza'); aro(m, q - Y*.026 + X*s*.004, X, .024, .0046, O1, 'Metal', n=14, n2=5); bola(m, q - Y*.054 + X*s*.004, .0135, L0, 'Seda', n=8); m.en('Cabeza')
    piel = lambda x, y, o=.0016: (lambda q: q[0] + q[1]*o)(m.pegar(['Cabeza'], [HC + V(x, y, .7)], [V(0, 0, -1)], .8)[0])
    for s in (1, -1): m.gema(piel(s*.012, -.050, .001), Z, .0042, .002, C3, 'Pelo', n=6, aplana=.7)          # nariz: dos puntitos
    # cuatro bocas: sonrisa, preocupada, abierta y piquito; se prende una a la vez
    b0 = piel(0, -.100, 0); m.boca = b0; linea = lambda P, g, col=BOCA2: m.tubo([piel(x, y, .0022) for x, y in P], g, col, 'Pelo', n=5, jit=0, jit_p=0)
    m.pieza('BocaS', b0, 'Cabeza'); linea([(x, -.098 + 3.4*x*x) for x in np.linspace(-.062, .062, 11)], [.0020, .0040, .0050, .0054, .0056, .0056, .0056, .0054, .0050, .0040, .0020]); [linea([(s*.058, -.080), (s*.066, -.084), (s*.071, -.092)], [.0022, .0030, .0014], C3) for s in (1, -1)]
    m.pieza('BocaM', b0, 'Cabeza', escala=.002); linea([(x, -.094 - 4.2*x*x + .0035*math.sin(x*150)) for x in np.linspace(-.050, .050, 15)], [.0020, .0040] + [.0052]*11 + [.0040, .0020])
    m.pieza('BocaO', b0, 'Cabeza', escala=.002); aro(m, b0 + V(0, .002, .004), Z, .0130, .0062, ROSA2, 'Pelo', n=14, n2=6, r2=.0150); m.gema(b0 + V(0, .002, .003), Z, .0125, .002, BOCA2, 'Pelo', n=12, h2=.004)
    m.pieza('BocaA', b0 + V(0, .012, 0), 'Cabeza', escala=.002); n_ = 20; an = lambda k, o, z: np.array([piel(k*.056*math.cos(a), -.092 + (.022*k if math.sin(a) > 0 else .056*k)*math.sin(a), o + z) for a in (TAU*(i + .5)/n_ for i in range(n_))])
    m.loft([an(1.10, .0005, 0), an(1.10, .0060, 0), an(1.0, .0066, 0), an(.96, .0030, 0)], ROSA2, 'Pelo', tapas=(False, False), jit=.01, jit_p=0); m.loft([an(.99, .0020, 0), an(.60, .0026, 0), an(.10, .0028, 0)], BOCA2, 'Pelo', tapas=(False, True), jit=.01, jit_p=0)
    m.loft([np.array([piel(k*.032*math.cos(a), -.126 + (.014 if math.sin(a) > 0 else .017)*k*math.sin(a), .0040 + .004*(1 - k)) for a in (TAU*(i + .5)/12 for i in range(12))]) for k in (1.0, .6, .1)], LENGUA, 'Pelo', tapas=(False, True), jit=.01)
    for s in (1, -1): m.caja(piel(s*.0125, -.0775, .0055), X, Y, Z, (.0115, .0085, .0030), BLANCO, 'Pelo', b=.35, jit=0)
    # quelíceros: las dos pincitas de la boca de los escorpiones, que tejen solas cuando piensa
    for l, s in (('D', 1), ('I', -1)):
        b = HC + V(s*.036, -.160, .142); m.pieza('Quel' + l, b, 'Cabeza'); d = uni(V(s*.10, -.45, 1)); m.tubo([b - d*.02, b + d*.022, b + d*.040], [.017, .021, .015], lambda u, k, c, n: mz(Q3, Q1, lim_(.5 + .5*n[1])), 'Quitina', n=8); m.mechon(b + d*.036 + X*s*.008, uni(d + V(s*.05, .30, 0)), .036, .0095, .0095, Q3, Q4, arriba=Y, dobla=V(-s*.35, 0, 0), perfil=CORTO, mat='Quitina'); m.mechon(b + d*.036 - X*s*.006, uni(d + V(-s*.05, -.15, 0)), .030, .0080, .0080, Q3, Q4, arriba=Y, dobla=V(s*.20, 0, 0), perfil=CORTO, mat='Quitina')

def ojos(m):
    """Ojazos verdes de esfera con párpados que giran (sombra turquesa y tres pestañas), cejas finas de ciruela que son media actuación."""
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        p = m.pegar(['Cabeza'], [V(s*OJO[0], HC[1] + OJO[1], .9)], [V(0, 0, -1)], 1.2)[0][0]; e = uni(V(s*.34, .02, 1)); S, N = marco(e, Y); c = p - e*HONDO; m.ojo[l] = dict(S=S, N=N, e=e, s=s)
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a)); m.en('Cabeza'); aro_ = []
        for i in range(25): a = TAU*i/24; q = m.pegar(['Cabeza'], [p + (S*math.cos(a) + N*math.sin(a)*ALTO)*.0660 + e*.25], [-e], .5)[0]; aro_.append((q[0] if q else p) + e*.001)
        m.tubo(aro_, [.0052]*25, lambda u, k, x, n_: H2 if x[1] > p[1] - .004 else C2, n=6, tapas=(False, False), jit=.02, jit_p=0)
        def casquete(aa, r, col, cierra=True, n=20, mat='Pelo'): m.loft([np.array([c + dirp(a, TAU*(k + .5)/n)*r for k in range(n)]) for a in aa], col, mat, tapas=(False, cierra), jit=.01, jit_p=0)
        def pinta(u, k, x, n_):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e)))))); y = float(np.dot(uni(x - c), N))
            if a > 45: return BLANCO*(.90 + .10*lim_(.7 - 1.6*y))
            if a > 39: return I3
            return mz(I1, I0, lim_(-y*2.9)) if y < 0 else mz(I1, I2, lim_(y*3.1))
        m.pieza('Ojo' + l, c, 'Cabeza')
        for a, b, r in ((-13, 19, .0150), (14, -14, .0068)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b))); m.gema(c + d*RO*1.012, d, r, .0012, BLANCO, 'Brillo', n=9, h2=.002, arriba=N)
        m.pieza('Globo' + l, c, 'Ojo' + l); casquete((106, 84, 62, 47.5, 43.5, 35, 20), RO, pinta); m.pieza('Pupila' + l, c + e*RO*1.010, 'Globo' + l); casquete((21, 13, 6), RO*1.010, NEGRO)
        def tapa(r, lado_, col):
            pt = lambda th, ph: c + (S*math.cos(th) + (e*math.cos(ph) + N*math.sin(ph))*math.sin(th))*r; TT = np.radians(np.linspace(6, 174, 13)); PH = np.radians((0, 14, 34, 58, 86, 116, 148))*lado_
            for i in range(12):
                for j in range(6):
                    q = np.array([pt(TT[i], PH[j]), pt(TT[i + 1], PH[j]), pt(TT[i + 1], PH[j + 1]), pt(TT[i], PH[j + 1])]); n_ = uni(Modelo._normal(q)); f = uni(q.mean(0) - c)
                    if np.dot(n_, f) < 0: q, n_ = q[::-1], -n_
                    m.cara(q, n_, np.clip(col(j)*(1 + m.az.uniform(-.02, .02)), 0, 1), 'Pelo')
            return pt
        m.pieza('Parpado' + l, c, 'Ojo' + l); pt = tapa(RO*1.075, 1, lambda j: mz(T1, T0, .15) if j < 2 else mz(C1, Q0, .3)); th = np.radians(np.linspace(6, 174, 15)); m.tubo([pt(a, .02) + uni(pt(a, 0) - c)*.002 for a in th], [.0062]*15, NEGRO, n=5, jit=0, jit_p=0)
        for i, (g, L) in enumerate(((20, .050), (36, .046), (52, .036))):          # pestañas, en la comisura de afuera
            a = math.radians(g if s > 0 else 180 - g); b = pt(a, .03); d = uni(uni(b - c)*.55 + S*math.copysign(1.0, math.cos(a))*(.85 - .2*i) + N*(.42 + .22*i)); m.mechon(b, d, L, .0072, .0050, NEGRO, NEGRO, arriba=e, dobla=N*.45, perfil=((0, 1.0), (.5, .75), (1, 0)))
        m.pieza('Bajo' + l, c, 'Ojo' + l); tapa(RO*1.068, -1, lambda j: mz(C2, C1, .5))
        m.pieza('Mareo' + l, c + e*RO, 'Ojo' + l, escala=.002); casquete((60, 48, 34, 20, 8), RO*1.034, BLANCO); m.tubo([c + dirp(3 + 36*u, TAU*2.5*u)*RO*1.042 for u in np.linspace(0, 1, 28)], [.0019 + .0040*u for u in np.linspace(0, 1, 28)], I2, n=4, jit=0, jit_p=0)
        m.pieza('Risa' + l, c + e*RO*1.05, 'Ojo' + l, escala=.002); m.tubo([c + dirp(math.degrees(math.atan2(math.hypot(x, y), 1)), math.atan2(y, x))*RO*1.115 for x, y in ((.70*math.cos(a), -.26 + .70*math.sin(a)) for a in np.linspace(.10, math.pi - .10, 13))], [.0036, .0070, .0086, .0094, .0098, .0100, .0100, .0100, .0098, .0094, .0086, .0070, .0036], NEGRO, n=5, jit=0, jit_p=0)
        for g, L in ((16, .036), (32, .030)): a = math.radians(g if s > 0 else 180 - g); x, y = .70*math.cos(a), -.26 + .70*math.sin(a); b = c + dirp(math.degrees(math.atan2(math.hypot(x, y), 1)), math.atan2(y, x))*RO*1.115; m.mechon(b, uni(S*math.copysign(1, math.cos(a)) + N*.35 + e*.2), L, .0060, .0045, NEGRO, NEGRO, arriba=e, dobla=N*.4, perfil=((0, 1), (1, 0)))
        m.pieza('Equis' + l, c + e*RO*1.09, 'Ojo' + l, escala=.002)
        for a in (45, 135): d = S*math.cos(math.radians(a)) + N*math.sin(math.radians(a)); m.caja(c + e*(RO*1.13), d, cruz(e, d), e, (.040, .0088, .0060), NEGRO, b=.3)
        q = m.pegar(['Cabeza'], [p + N*.084 + e*.3], [-e], .7)[0]; b, nc = q; nc = uni(nc + e*.8); lad = uni(S*s - nc*np.dot(S*s, nc)); alt = uni(cruz(nc, lad)); alt = alt*(1 if alt[1] > 0 else -1); m.pieza('Ceja' + l, b + nc*.014, 'Cabeza'); m.ojo[l].update(ceja=nc, alt=alt)
        m.tubo([b + lad*x + alt*y + nc*(.012 + z) for x, y, z in ((-.050, -.010, .002), (-.034, .001, .003), (-.010, .010, .003), (.018, .012, .001), (.044, .004, -.004), (.066, -.012, -.014))], [.0046, .0088, .0098, .0086, .0062, .0014], H1, 'Seda', n=6, arriba=nc, aplana=.75, jit=.02)

CAB_K, CAB_O = 1.13, V(0, .872, .100)          # la cabeza se modela cómoda y al final se agranda
cab = lambda p: CAB_O + (np.asarray(p, float) - CAB_O)*CAB_K
MONO = HC + V(0, .222, -.115)          # el moño
def peinado(m):
    """Pelo ciruela recogido: ondas a los lados de la frente, nuca tirante y un moño con dos palillos de tejer; encima, el pañuelo de lunares."""
    m.en('Cabeza'); K = 1.045; f = lambda z, i: float(np.interp(z, [q[0] for q in CRANEO], [q[i] for q in CRANEO]))
    # casquete de pelo: desde la frente hasta la nuca
    G = []
    for a in np.linspace(8, 172, 21):          # vuelta: 0 = lado derecho, 90 = arriba, 180 = izquierdo
        r = math.radians(a); G.append([uni(V(math.cos(r)*1.0, math.sin(r)*math.cos(math.radians(b)), math.sin(r)*math.sin(math.radians(b)))) for b in np.linspace(66, -128, 15)])
    def sale(d):
        q = m.pegar(['Cabeza'], [HC + d*.9], [-d], 1.2)[0]; return q[0] + d*.014
    base = [[sale(d) for d in fila] for fila in G]; malla(m, base, lambda i, j, c, n: mz(H2, H0, lim_(.30 + .45*n[1] + (.18 if i % 2 else 0))), 'Seda', hacia=lambda c: c - HC)
    for i in range(0, 21):          # mechones tirantes que suben al moño
        for j in (8, 12):
            p = base[i][j]; d = uni(MONO - p); n = uni(p - HC); d = uni(d - n*np.dot(d, n)); m.mechon(p - n*.004, d, .120 + .02*(i % 3), .024, .008, H1 if i % 2 else H2, H0 if i % 3 == 0 else H1, arriba=n, dobla=-n*.25, perfil=((0, .3), (.4, 1), (1, .1)), mat='Seda')
    for s in (1, -1):          # dos ondas que enmarcan la cara y un rizo suelto
        P = [HC + V(s*x, y, z) for x, y, z in ((.020, .186, .100), (.085, .168, .128), (.150, .118, .138), (.200, .050, .108), (.232, -.020, .062), (.240, -.078, .030), (.226, -.118, .034), (.206, -.116, .054))]
        m.tubo(P, [.024, .038, .040, .034, .027, .020, .013, .002], lambda u, k, c, n: H0 if k in (1, 2) and u < .8 else mz(H2, H1, lim_(.55 + .5*n[1])), 'Seda', n=8, arriba=uni(V(s*.3, 0, 1)), aplana=.62, jit=.03)
    for s in (1, -1):          # dos rollos de pelo sobre la frente, a la antigua
        c = HC + V(s*.078, .150, .128); e = uni(V(s*.50, .28, .82)); S, N = marco(e, Y); g = .062 if s > 0 else .054; bola(m, c - e*.012, (g*.92, .030, g*.92), H2, 'Seda', n=12, eje=e)
        for k in range(3): m.tubo([c + (S*math.cos(a*s + 1.2) + N*math.sin(a*s + 1.2))*g*(1.06 - .30*k - .046*a) + e*(.004 + .012*k) for a in np.linspace(0, TAU, 19)], [.0150 - .002*k]*19, (H1, H0, H1)[k], 'Seda', n=6, arriba=e, jit=.03, tapas=(False, False))
    P = [HC + V(x, y, z) for x, y, z in ((.012, .150, .168), (-.004, .118, .196), (-.014, .090, .212), (-.006, .070, .217), (.006, .074, .215))]; m.tubo(P, [.010, .0105, .0085, .0055, .0012], H0, 'Seda', n=6, jit=.02)          # el mechón rebelde
    # pañuelo: cinta ancha con lunares, nudo y dos orejas arriba
    C = []; A = np.linspace(-14, 194, 27); B = (90, 83, 76, 69, 62)          # b: altura sobre la frente
    pan = [[sale(uni(V(math.cos(math.radians(a)), math.sin(math.radians(a))*math.sin(math.radians(b)), math.sin(math.radians(a))*math.cos(math.radians(b)) - .16*(1 - math.sin(math.radians(max(0, min(180, a)))))))) for b in B] for a in A]
    cen = [np.mean(q, 0) for q in pan]; pan = [[p + uni(p - HC)*(.008 + .011*math.sin(math.pi*j/4)) for j, p in enumerate(fila)] for fila in pan]
    malla(m, pan, lambda i, j, c, n: T2 if j in (0, 3) else mz(T1, T0, lim_(.2 + .5*n[1])), 'Seda', hacia=lambda c: c - HC); [malla(m, [[q[j] for q in pan], [q[j] - uni(q[j] - HC)*.030 for q in pan]], T3, 'Seda', hacia=lambda c, j=j: -Z if j == 0 else Z) for j in (0, 4)]
    for i in range(1, 26, 2):
        for j in ((1, 3) if i % 4 == 1 else (2,)): p = pan[i][j]; n = uni(p - HC); m.gema(p + n*.001, n, .0095, .002, L0, 'Seda', n=8, h2=.004)
    t = pan[13][2]; n = uni(t - HC); m.gema(t + n*.012, n, .034, .024, T1, 'Seda', n=9, h2=.01)
    for l, s in (('D', 1), ('I', -1)):
        m.pieza('Nudo' + l, t + n*.010, 'Cabeza'); d = uni(V(s*.80, .72, .20)); m.mechon(t + n*.010, d, .150 if s > 0 else .128, .050, .017, T1, T0, arriba=uni(V(-s*.25, .3, 1)), dobla=V(s*.10, -.34, .05), perfil=((0, .25), (.35, .95), (.70, 1.0), (.92, .55), (1, .12)), mat='Seda'); [m.gema(t + n*.010 + (d*u + V(s*.10, -.34, .05)*u*u)*.140 + uni(V(-s*.25, .3, 1))*.016, uni(V(-s*.25, .3, 1)), .0100, .002, L0, 'Seda', n=7, h2=.004) for u in (.38, .68)]
    # moño
    m.pieza('Mono', MONO - V(0, .05, -.03), 'Cabeza'); c = MONO; bola(m, c, (.098, .086, .094), H2, 'Seda', n=14, eje=uni(V(0, 1, -.35)))
    e = uni(V(0, 1, -.35)); S, N = marco(e, Z)
    for k in range(9):          # vueltas de pelo en espiral
        a0 = TAU*k/9; P = [c + (S*math.cos(a0 + 2.3*u) + N*math.sin(a0 + 2.3*u))*.104*math.sin(math.pi*(.12 + .80*u)) + e*.096*math.cos(math.pi*(.12 + .80*u)) for u in np.linspace(0, 1, 9)]; m.tubo(P, [.006, .017, .023, .026, .027, .025, .021, .015, .005], H1 if k % 3 else H0, 'Seda', n=6, arriba=e, jit=.03)
    aro(m, c - e*.072, e, .066, .012, R1, 'Seda', n=16, n2=6)
    for (d, L0_, col, pom) in ((uni(V(.92, .42, .10)), .215, A1, R1), (uni(V(-.90, .46, .14)), .200, M0, T1)):          # los palillos
        m.tubo([c - d*.165, c - d*.145, c + d*L0_], [.0015, .0075, .0080], col, 'Metal' if col is A1 else 'Seda', n=7); bola(m, c + d*(L0_ + .012), .0185, pom, 'Seda', n=9)
    d = uni(V(.92, .42, .10)); p = c - d*.140; m.pieza('Hebra', p, 'Mono'); P = [p, p + V(-.014, -.050, .004), p + V(-.004, -.100, -.004), p + V(-.016, -.150, 0)]; m.tubo(P, [.0040]*4, R0, 'Pelo', n=4)          # quedó un tejido a medias colgando
    q = P[-1]; [m.tubo([q + V(-.030 + .012*i, -.010*j - .002*(i % 2), 0) for i in range(6)], [.0072]*6, (R0, L0)[j//2 % 2], 'Pelo', n=5) for j in range(5)]
    # los ojos de la nuca: una mamá ve todo
    m.nuca = {}
    for l, s in (('D', 1), ('I', -1)):
        d = uni(V(s*.42, -.10, -1)); q = m.pegar(['Cabeza'], [HC + d*.8], [-d], 1.0)[0]; p = HC + d*(np.dot(q[0] - HC, d) + .012); S, N = marco(d, Y); r = .046; c = p - d*.026; m.nuca[l] = dict(S=S, N=N, e=d)
        m.pieza('Nuca' + l, c, 'Cabeza'); dirp = lambda a, g: d*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a)); cas = lambda aa, rr, col, mat='Pelo': m.loft([np.array([c + dirp(a, TAU*(k + .5)/16)*rr for k in range(16)]) for a in aa], col, mat, tapas=(False, True), jit=.01, jit_p=0)
        aro(m, c + d*.020, d, r*.98, .0060, H2, 'Seda', n=18, n2=5); cas((96, 74, 52, 30, 10), r, BLANCO); m.pieza('NucaP' + l, c, 'Nuca' + l); cas((34, 30, 18), r*1.008, lambda u, k, x, n: I3 if u < .3 else I1); cas((17, 9), r*1.016, NEGRO); g = uni(d + S*.18 + N*.26); m.gema(c + g*r*1.02, g, .0070, .001, BLANCO, 'Brillo', n=7, h2=.002)
        m.pieza('NucaT' + l, c, 'Nuca' + l); pt = lambda th, ph: c + (S*math.cos(th) + (d*math.cos(ph) + N*math.sin(ph))*math.sin(th))*r*1.09; TT = np.radians(np.linspace(6, 174, 10)); PH = np.radians((0, 24, 54, 90, 130)); malla(m, [[pt(a, b) for b in PH] for a in TT], T1, 'Pelo', hacia=lambda x: x - c); m.tubo([pt(a, .02) for a in TT], [.0046]*10, NEGRO, n=4, jit=0, jit_p=0)
        for g in (30, 55): a = math.radians(g if s < 0 else 180 - g); b = pt(a, .02); m.mechon(b, uni(uni(b - c) + N*.5), .022, .0045, .003, NEGRO, NEGRO, arriba=d, perfil=((0, 1), (1, 0)))


def agranda(m):
    hij = lambda n: [n] + [h for q in m.orden if m.piezas[q]['padre'] == n for h in hij(q)]; escalar(m, hij('Cabeza'), CAB_O, CAB_K); m.cabeza_c = cab(HC); m.boca = cab(m.boca)


# ------------------------------------------------------------------------------ delantal, lazo, llaves
DEL_Y = (.585, .470, .370, .275)          # los cuatro huesos del delantal
def delantal(m):
    """Delantal de tela turquesa con lunares, volado de crema, un corazón remendado y un bolsillo con mamadera y chupete."""
    y0, yb = .600, .195; w0, w1 = .150, .188
    zc = lambda y: float(np.interp(y, (.195, .30, .42, .50, .56, .61), (.345, .338, .322, .314, .316, .304)))
    for i, y in enumerate(DEL_Y): m.pieza(f'Del{i}', (0, y, zc(y) - .012), 'Pecho' if i == 0 else f'Del{i - 1}')
    m.pieza('Delantal', (0, y0, zc(y0)), 'Pecho')
    def pt(y, u, o=0.0): t = (y0 - y)/(y0 - yb); w = w0 + (w1 - w0)*t - .030*max(0, 1 - t/.12)**2*0; return V(u*w, y, zc(y) - .072*u*u*(1 - .35*t) + .010*math.sin(u*9)*t + o)
    U = np.linspace(-1, 1, 19); Yf = np.linspace(y0, yb, 17); malla(m, [[pt(y, u, .008) for u in U] for y in Yf], lambda i, j, c, n: mz(T1, T0, .10 + .12*((i + j) % 2)) if i < 14 else T2, 'Seda', hacia=lambda c: Z, jit=.02); malla(m, [[pt(y, u, -.004) for u in U[::2]] for y in Yf[::2]], T3, 'Seda', hacia=lambda c: -Z)
    for u in (-1, 1): malla(m, [[pt(y, u, o) for o in (-.004, .008)] for y in Yf], T2, 'Seda', hacia=lambda c, u=u: V(u, 0, 0))
    for i in range(8):          # lunares
        for j in range(5):
            u = -.80 + .40*j + (.20 if i % 2 else 0); y = y0 - .040 - .040*i
            if abs(u) < .92 and y > yb + .050: c = pt(y, u, .0095); m.cara([c + V(.0105*math.cos(a), .0105*math.sin(a), 0) for a in np.linspace(0, TAU, 8)[:-1]], Z, L0, 'Seda')
    for i in range(17): u = -1 + 2*i/16; p = pt(yb + .010, u, .004); m.mechon(p + Y*.006, uni(V(u*.10, -1, .16)), .052 + .006*(i % 2), .0190, .0085, L1, L0, arriba=Z, perfil=((0, .75), (.6, 1.05), (1, .80)), mat='Seda', jit=.02)          # volado
    m.tubo([pt(yb + .014, u, .010) for u in U], [.0055]*19, R1, 'Seda', n=5)
    c = pt(.330, -.50, .012); [m.gema(c + V(math.sin(a)*.020, math.cos(a)*.020, 0), Z, .0125, .004, L0, 'Seda', n=7, h2=.003) for a in np.linspace(0, TAU, 6)[:-1]]; m.gema(c + Z*.002, Z, .0110, .006, O1, 'Seda', n=8, h2=.003)          # una margarita bordada
    # bolsillo
    B = [[pt(y, u, .022 + .012*math.sin(math.pi*(u - .02)/.86)) for u in np.linspace(.02, .88, 9)] for y in np.linspace(.420, .285, 6)]; malla(m, B, mz(T2, T1, .55), 'Seda', hacia=lambda c: Z)
    for k in (0, 8): malla(m, [[q[k], q[k] - Z*.022] for q in B], T2, 'Seda', hacia=lambda c, k=k: X if k else -X)
    malla(m, [B[-1], [q - Z*.022 for q in B[-1]]], T3, 'Seda', hacia=lambda c: -Y); m.tubo([q + Z*.001 for q in B[0]], [.0070]*9, R1, 'Seda', n=5); m.tubo([q[0] for q in B] + B[-1] + [q[-1] for q in B[::-1]], [.0032]*21, L0, 'Seda', n=4)
    c = pt(.430, .24, .018); d = uni(V(-.16, 1, .12)); S_, N_ = marco(d, Z); m.loft([ovalo(c + d*z, S_, N_, r, r, n=11, p=2) for z, r in ((-.09, .020), (-.02, .023), (.030, .023), (.042, .018))], lambda u, k, q, n: mz(L1, L0, lim_(.5 + .5*n[0])), 'Seda', jit=.02); m.loft([ovalo(c + d*z, S_, N_, r, r, n=11, p=2) for z, r in ((.038, .024), (.056, .024), (.060, .018))], O1, 'Metal'); m.loft([ovalo(c + d*z, S_, N_, r, r, n=9, p=2) for z, r in ((.058, .017), (.070, .013), (.078, .0075), (.092, .0078), (.097, .004))], ROSA1, 'Pelo'); [m.caja(c + d*z + N_*.0232, S_, d, N_, (.007, .0015, .001), AZ1, 'Seda', b=.1, jit=0) for z in (.0, .012, .024)]          # la mamadera
    c = pt(.428, .66, .020); m.gema(c + V(0, .018, .004), Z, .020, .006, AZ0, 'Seda', n=10, h2=.006); aro(m, c + V(.006, .040, .006), uni(V(.3, 0, 1)), .0165, .0038, AZ1, 'Seda', n=14, n2=5); bola(m, c + V(0, .016, -.010), .010, ROSA1, n=7)          # el chupete
    def pesos(Q):
        W = np.zeros((len(Q), 4)); cen = np.array([.565, .455, .345, .240])
        for i, v in enumerate(Q[:, 1]):
            if v >= cen[0]: W[i, 0] = 1; continue
            if v <= cen[-1]: W[i, 3] = 1; continue
            k = int(np.searchsorted(-cen, -v)) - 1; f = (cen[k] - v)/(cen[k] - cen[k + 1]); f = f*f*(3 - 2*f); W[i, k] = 1 - f; W[i, k + 1] = f
        return [f'Del{i}' for i in range(4)], W
    m.blandas['Delantal'] = pesos
def peto(m):
    """La pechera del delantal, con escote de corazón, volado y un corazón remendado; dos tirantes cruzan los hombros."""
    m.en('Pecho'); U = np.linspace(-1, 1, 13); T_ = np.linspace(0, 1, 9); w = lambda t: .118 + .016*t; alto = lambda u: .772 + .020*math.cos(u*TAU*.5*2) - .012*u*u; G = []
    for t in T_:
        O = [V(u*w(t), .592 + (alto(u) - .592)*t, 1) for u in U]; G.append([q[0] + (q[1]*V(1, .2, 1))*.012 + Z*.004 for q in m.pegar(['Torso', 'Pecho'], O, [-Z]*13)])
    malla(m, G, lambda i, j, c, n: mz(T1, T0, .10 + .12*((i + j) % 2)), 'Seda', hacia=lambda c: Z, jit=.02); bd = [q[0] for q in G] + G[-1] + [q[-1] for q in G[::-1]]; m.tubo(bd, [.0068]*len(bd), R1, 'Seda', n=5)
    for q, a in zip(G[-1], U): m.mechon(q - Y*.004, uni(V(a*.25, 1, .35)), .026, .0165, .005, BLANCO, BLANCO, arriba=Z, perfil=((0, .8), (.6, 1.05), (1, .7)), mat='Seda')
    for i, j in ((1, 2), (1, 10), (3, 1), (3, 11), (5, 2), (5, 10), (6, 4), (6, 8)): c = G[i][j] + Z*.0016; m.cara([c + V(.0100*math.cos(a), .0100*math.sin(a), 0) for a in np.linspace(0, TAU, 8)[:-1]], Z, L0, 'Seda')
    c = G[4][6] + Z*.006; corazon(m, c, Z, .044, .012, R1); [m.caja(c + V(x*.047, y*.041 + .001, -.001), uni(V(-y, x, 0)), uni(V(x, y, 0)), Z, (.0070, .0017, .0020), L0, 'Seda', b=.2, jit=0) for x, y in [(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 12)[:-1]]]
    for s in (1, -1):
        A = [G[-1][-2 if s > 0 else 1]]; O = [V(s*.124, .80, 1), V(s*.128, 1.3, .150), V(s*.128, 1.3, .090), V(s*.120, 1.3, .030), V(s*.105, .76, -1), V(s*.080, .70, -1), V(s*.050, .62, -1)]; D = [-Z, -Y, -Y, -Y, Z, Z, Z]; A += [q[0] + q[1]*.012 for q in m.pegar(['Torso', 'Pecho'], O, D) if q]; m.tubo(A, [.0170]*len(A), mz(T1, T2, .5), 'Seda', n=6, arriba=Z, aplana=.4); m.gema(A[0] + Z*.008, Z, .0135, .005, O1, 'Metal', n=9)
def lazo(m):
    """La cinta de la cintura, con moño atrás, y el manojo de llaves de la fortaleza."""
    m.en('Pecho'); A = np.linspace(-TAU/2, TAU/2, 33); Q = m.pegar(['Torso'], [V(math.sin(a), .600, .08 + math.cos(a)) for a in A], [-V(math.sin(a), 0, math.cos(a)) for a in A], 1.5)
    filas = []
    for dy, o in ((.020, .010), (.010, .018), (-.010, .018), (-.022, .010)): filas.append([q[0]*V(1, 0, 1) + V(0, .600 + dy, 0) + uni(q[1]*V(1, 0, 1))*(o + .012) for q in Q])
    malla(m, filas, lambda i, j, c, n: R2 if i != 1 else R1, 'Seda', hacia=lambda c: V(c[0], 0, c[2] - .08), jit=.02)
    b = V(0, .600, float(min(q[0][2] for q in Q)) - .024); m.gema(b, -Z, .026, .018, R1, 'Seda', n=8)
    for s in (1, -1):
        P = [b, b + V(s*.050, .034, -.014), b + V(s*.100, .036, -.016), b + V(s*.112, .004, -.014), b + V(s*.090, -.018, -.012), b + V(s*.040, -.012, -.008), b]; m.tubo(P, [.010, .020, .023, .023, .022, .018, .010], R1 if s > 0 else mz(R1, R2, .3), 'Seda', n=6, arriba=-Z, aplana=.35); m.mechon(b, uni(V(s*.55, -.75, -.10)), .115, .024, .006, R2, R1, arriba=-Z, dobla=V(s*.15, 0, 0), perfil=((0, .5), (.7, 1.0), (1, .9)), mat='Seda')
    q = m.pegar(['Torso'], [V(-1, .592, .150)], [X], 1.5)[0]; c = q[0] + V(-.034, -.020, .010); m.pieza('Llaves', c, 'Pecho'); aro(m, c - Y*.026, uni(V(.35, 0, 1)), .030, .0052, A2, 'Metal', n=16, n2=5)
    for i, (a, L, col, dd) in enumerate(((-.42, .120, O1, .004), (.02, .142, A1, .012), (.44, .108, M1, -.002))):
        d = uni(V(math.sin(a)*.8, -1, .06*i)); b = c - Y*.050 + V(math.sin(a)*.020, 0, dd); n_ = uni(V(.35, 0, 1)); l_ = uni(cruz(n_, d)); aro(m, b + d*.016, n_, .016, .0052, col, 'Metal', n=12, n2=5); m.tubo([b + d*.030, b + d*L], [.0060, .0055], col, 'Metal', n=6); [m.caja(b + d*(L - z) + l_*.012, l_, d, n_, (.0125, .0055, .0042), col, 'Metal', b=.2) for z in (.008, .026)]


# ------------------------------------------------------------------------------ la cuna: un escudo del Huargo dado vuelta
CUNA = V(0, .640, -.330); CUX, CUZ = .232, .290
def cuna(m):
    m.pieza('Cuna', (0, .560, -.300), 'Lomo'); c = CUNA; el = lambda y, k, n=28: np.array([c + V(CUX*k*math.sin(a), y, CUZ*k*math.cos(a)) for a in (TAU*(i + .5)/n for i in range(n))]); q28 = lambda k: (k % 28)//2 % 2
    m.loft([el(-.112, .40), el(-.100, .62), el(-.060, .82), el(-.010, .94), el(.034, 1.0)], lambda u, k, p, n: R3 if u < .25 else (mz(R2, R1, lim_(.55 + .5*n[1])) if q28(k) else mz(R3, R2, lim_(.7 + .5*n[1]))), 'Seda', tapas=(True, False), jit=.03); m.loft([el(.034, .965), el(-.030, .90), el(-.070, .66)], M1, 'Pelo', tapas=(False, True), hueco=True)
    aro(m, c + Y*.036, Y, CUX*1.0, .0165, A1, 'Metal', n=32, n2=7, arriba=Z, r2=CUZ*1.0)
    for i in range(16): a = TAU*(i + .5)/16; d = V(math.sin(a)*CUX, 0, math.cos(a)*CUZ); m.gema(c + Y*.038 + d*1.055, uni(d + Y*.4), .0100, .007, O1, 'Metal', n=7)
    for s in (1, -1):          # el lobo del Huargo, en oro, a cada costado
        n = uni(V(s, -.35, 0)); p = c + V(s*CUX*.975, -.018, 0); u = uni(Y - n*Y.dot(n)); r = uni(cruz(u, n)); f = lambda x, y, o=.004: p + r*x + u*y + n*o
        cont = [(0, -.046), (.018, -.026), (.034, -.012), (.050, .006), (.044, .044), (.026, .026), (0, .030), (-.026, .026), (-.044, .044), (-.050, .006), (-.034, -.012), (-.018, -.026)]; m.loft([np.array([f(x*k, y*k, o) for x, y in cont]) for k, o in ((1, .0), (1, .008), (.86, .013))], O1, 'Metal', jit=.03)
        for x in (1, -1): m.gema(f(x*.017, .006, .013), n, .0060, .002, R3, 'Seda', n=5)
        m.gema(f(0, -.030, .013), n, .0065, .003, R3, 'Seda', n=5)
    for z in (.12, -.14):          # las correas que la amarran al lomo
        P = [V(math.sin(a)*(.226 if abs(a) < 2 else .20), .425 + (.128 if math.cos(a) > 0 else .10)*math.cos(a), c[2] + z) for a in np.linspace(-1.75, 1.75, 21)]; m.en('Lomo'); m.tubo(P, [.013]*21, M2, 'Pelo', n=5, aplana=.6); bx = V(.231, .455, c[2] + z); m.caja(bx, Z, Y, X, (.022, .018, .008), O1, 'Metal', b=.3)
    # la colcha de parches: tapa a los niños hasta la panza y cuelga por un costado
    m.pieza('Colcha', c + V(0, .02, 0), 'Cuna'); CO = [MO1, R1, L0, T1, AZ1, ROSA1, MO0, R0, L1, T2]; nx, nz = 9, 11
    def p_(i, j):
        x = -1.0 + 2.32*i/(nx - 1); z = -1 + 2*j/(nz - 1); xx = max(-1, min(1.02, x)); e_ = math.sqrt(max(0, 1 - .80*min(1, xx*xx))); zz = c[2] + z*CUZ*.98*e_; y = c[1] + .052*(1 - .55*xx*xx)*(1 - .6*z*z) + .010*math.sin(i*2.1 + j*1.7) + .012
        if x > 1.02: k = (x - 1.02)/.30; return V(CUX*1.09 + .010*k + .006*math.sin(j*1.9), c[1] + .040 - .125*k, zz)
        return V(xx*CUX*(.985 if x < 1 else 1.03), y, zz)
    G = [[p_(i, j) for j in range(nz)] for i in range(nx)]; malla(m, G, lambda i, j, q, n: CO[(i*3 + j*7 + i*j) % 10], 'Pelo', hacia=lambda q: V(q[0]*1.2, .5, 0), jit=.05)
    for i in range(1, nx - 1): m.tubo([q + V(.002 if i > nx - 3 else 0, .0025, 0) for q in G[i]], [.0026]*nz, L0, 'Pelo', n=3, jit=0)
    for j in range(1, nz - 1): m.tubo([G[i][j] + V(.002 if i > nx - 3 else 0, .0025, 0) for i in range(nx)], [.0026]*nx, L0, 'Pelo', n=3, jit=0)


# ------------------------------------------------------------------------------ los siete
KC = [1.30, 1.22, 1.32, 1.34, 1.26, 1.24, 1.04]          # tamaño de cada uno
SITIO = [V(-.140, .690, -.150), V(.145, .688, -.180), V(.010, .712, -.205), V(-.130, .698, -.365), V(.110, .684, -.405), V(-.005, .694, -.490), V(.012, 1.425, .034)]          # dónde va cada uno en el reposo
MIRA = [-28., 34., 6., -62., 40., -160., 8.]
CRIAS = [f'C{i}' for i in range(7)]
def cria(m, i):
    """Una cría en su propio lugar del suelo, mirando a +z; el actor la lleva a la cuna. Cabezota, manoplas de pinza y una colita con pelotita."""
    k = KC[i]; o = V(-.9 + .3*i, 0, 1.2); m.cria0 = getattr(m, 'cria0', {}); m.cria0[i] = o.copy(); q = lambda x, y, z: o + V(x, y, z)*k; n0 = f'C{i}'; col = lambda u, kk, c, n: mz(B2, B0, lim_(.55 + .50*n[1])); m.pieza(n0, o, RAIZ_P)
    m.loft([ovalo(q(0, y, z), X, Y, w*k, a*k, b*k, n=12, p=2.2) for z, y, w, a, b in ((-.052, .034, .016, .014, .012), (-.042, .034, .032, .026, .020), (-.010, .036, .042, .034, .024), (.024, .036, .036, .030, .022), (.038, .036, .018, .014, .012))], col, jit=.02)
    for z in (-.034, -.016, .002): m.tubo([q(.040*math.sin(a)*(1 + z*2), .037 + .034*math.cos(a), z) for a in np.linspace(-1.5, 1.5, 9)], [.0022*k]*9, B2, n=3, jit=0)
    for g, zs in (('A', ((1, .016), (-1, -.004), (1, -.026))), ('B', ((-1, .016), (1, -.004), (-1, -.026)))):          # patitas: dos grupos que se alternan
        m.pieza(f'{n0}P{g}', q(0, .024, -.004), n0)
        for s, z in zs: m.tubo([q(s*.030, .024, z), q(s*.050, .022, z*1.2), q(s*.056, .004, z*1.3)], [.0085*k, .0080*k, .0062*k], [B2, B1], n=6)
    for l, s in (('D', 1), ('I', -1)):
        b = q(s*.034, .042, .022); m.pieza(f'{n0}Pin{l}', b, n0); m.tubo([b, q(s*.050, .044, .036)], [.0090*k, .0085*k], B2, n=6); c = q(s*.056, .046, .050); bola(m, c, (.0175*k, .0150*k, .0190*k), col, n=9, jit=.02)
        m.mechon(c + V(s*.005, 0, .010)*k, uni(V(-s*.05, 0, 1)), .025*k, .0095*k, .0090*k, B1, Q0, dobla=V(-s*.25, 0, 0), perfil=CORTO); m.mechon(c + V(-s*.007, 0, .010)*k, uni(V(-s*.20, 0, 1)), .019*k, .0070*k, .0070*k, B1, Q0, dobla=V(s*.2, 0, 0), perfil=CORTO)
    b = q(0, .044, -.046); m.pieza(n0 + 'Cola', b, n0); P = [b, q(0, .066, -.070), q(0, .098, -.080), q(0, .126, -.066), q(0, .138, -.044)]; m.tubo(P, [.0125*k, .0125*k, .0115*k, .0105*k, .0095*k], lambda u, kk, c, n: B2 if int(u*9) % 2 else B0, n=8, jit=.02); bola(m, q(0, .136, -.030), .0165*k, mz(V1, V0, .4), 'Seda', n=9); m.mechon(q(0, .134, -.018), uni(V(0, -.5, 1)), .020*k, .0050*k, .0050*k, V2, V3, perfil=((0, 1), (1, .15)))
    h = q(0, .092, .020); m.pieza(n0 + 'Cab', q(0, .056, .016), n0); m.cria_h = getattr(m, 'cria_h', {}); m.cria_h[i] = h.copy(); H = lambda x, y, z: h + V(x, y, z)*k
    m.loft([ovalo(H(0, dy, z), X, Y, w*k, a*k, b_*k, n=16, p=2.12) for z, w, a, b_, dy in ((-.046, .016, .016, .014, .002), (-.038, .034, .032, .028, .002), (-.014, .053, .047, .040, 0), (.014, .054, .046, .041, 0), (.036, .040, .032, .032, -.002), (.046, .020, .015, .016, -.005))], col, jit=.015)
    for s in (1, -1): m.gema(H(s*.035, -.014, .034), uni(V(s*.75, -.1, 1)), .0095*k, .002*k, ROSA1, 'Pelo', n=8, aplana=.75)
    cara = {s: m.pegar([n0 + 'Cab'], [H(s*.0205, .004, .3)], [-Z], .6)[0][0] for s in (1, -1)}; pb = m.pegar([n0 + 'Cab'], [H(0, -.014, .3)], [-Z], .6)[0][0]
    m.pieza(n0 + 'Abre', H(0, .004, .036), n0 + 'Cab')
    for s in (1, -1): p = cara[s]; e = uni(V(s*.38, .02, 1)); m.gema(p, e, .0155*k, .005*k, NEGRO, 'Seda', n=11, h2=.004*k, aplana=1.18); m.gema(p + (e*.0048 + V(-.0042, .0062, 0))*k, e, .0050*k, .0014, BLANCO, 'Brillo', n=7); m.gema(p + (e*.0048 + V(.0048, -.0060, 0))*k, e, .0026*k, .001, BLANCO, 'Brillo', n=5)
    m.pieza(n0 + 'Cierra', H(0, .004, .036), n0 + 'Cab', escala=.002)
    for s in (1, -1): p = cara[s] + Z*.003; m.tubo([p + V(x, (-.0055*(1 - (x/.0135)**2)), -.30*s*x)*k for x in np.linspace(-.0135, .0135, 7)], [g*k for g in (.0010, .0022, .0026, .0027, .0026, .0022, .0010)], NEGRO, n=4)          # dormido: arquitos
    m.pieza(n0 + 'Risa', H(0, .004, .036), n0 + 'Cab', escala=.002)
    for s in (1, -1): p = cara[s] + V(0, -.004, .003); m.tubo([p + V(x, .0105*(1 - (x/.0135)**2), -.30*s*x)*k for x in np.linspace(-.0135, .0135, 7)], [g*k for g in (.0012, .0026, .0031, .0032, .0031, .0026, .0012)], NEGRO, n=4)
    m.pieza(n0 + 'Boca', pb, n0 + 'Cab', escala=.002); m.gema(pb + V(0, -.002, .001)*k, uni(V(0, -.12, 1)), .0135*k, .003*k, BOCA2, 'Pelo', n=10, h2=.004*k, aplana=1.1); m.gema(pb + V(0, -.008, .0034)*k, Z, .0070*k, .002*k, LENGUA, 'Pelo', n=7, aplana=.7); m.caja(pb + V(0, .0088, .0036)*k, X, Y, Z, (.0040*k, .0030*k, .0014*k), BLANCO, b=.2, jit=0)
    m.en(n0 + 'Cab'); m.tubo([pb + V(x, 60*x*x*.10 - .001, .0012)*k for x in np.linspace(-.009, .009, 5)], [.0008*k, .0016*k, .0018*k, .0016*k, .0008*k], BOCA2, n=4)
    # cada uno con lo suyo, puesto por mamá
    etiqueta = lambda c, n, g=.013: (disco(m, c, n, g*1.25*k, .0028*k, L0, 'Seda', n=12), cifra(m, str(i + 1), c + uni(n)*.0040*k, uni(cruz(Y, n)), uni(cruz(n, uni(cruz(Y, n)))), .0150*k, .0021*k, R1, 'Seda', n=4))
    if i == 0:          # Uno: casco de olla
        m.loft([ovalo(H(0, y, -.004), X, Z, w*k, w*k*.93, n=16, p=2.05) for y, w in ((.012, .0560), (.016, .0605), (.022, .0590), (.054, .0545), (.064, .0470), (.067, .0300))], lambda u, kk, c, n: A2 if u < .25 else mz(A2, A0, lim_(.35 + .5*n[1] + .35*n[0])), 'Metal', jit=.03); d = uni(V(.55, .10, -1)); m.tubo([H(.028, .036, -.042), H(.028, .036, -.042) + d*.028*k, H(.028, .036, -.042) + d*.075*k], [.0060*k, .0056*k, .0078*k], [A2, M2], 'Seda', n=6); etiqueta(H(0, .036, .0520), uni(V(0, .10, 1)))
        m.tubo([H(.052*math.cos(a), .010 - .050*math.sin(a), .010) for a in np.linspace(0, math.pi, 11)], [.0030*k]*11, M2, n=4)
    elif i == 1:          # Dos: la bufanda más larga del mundo
        for j, (y, r) in enumerate(((-.040, .046), (-.026, .054), (-.012, .057))): m.tubo([H(r*math.sin(a), y + .003*math.sin(3*a + j), .004 + r*.92*math.cos(a)) for a in np.linspace(0, TAU, 21)], [.0125*k]*21, lambda u, kk, c, n: R1 if int(u*12) % 2 else L0, 'Pelo', n=7, tapas=(False, False), jit=.03)
        m.pieza(n0 + 'Buf', H(-.030, -.026, -.044), n0 + 'Cab'); p = H(-.030, -.026, -.044); m.tubo([p, p + V(-.020, -.004, -.030)*k, p + V(-.026, -.030, -.044)*k, p + V(-.034, -.056, -.050)*k], [.0100*k, .0125*k, .0130*k, .0120*k], lambda u, kk, c, n: R1 if int(u*6) % 2 else L0, 'Pelo', n=6, aplana=.5); etiqueta(H(.034, -.028, .056), uni(V(.5, 0, 1)), .011)
    elif i == 2:          # Tres: salvavidas
        m.en(n0); m.tubo([q(.047*math.sin(a), .040, -.004 + .050*math.cos(a)) for a in np.linspace(0, TAU, 25)], [.0150*k]*25, lambda u, kk, c, n: R1 if int(u*8) % 2 else L0, 'Seda', n=8, tapas=(False, False), jit=.02); etiqueta(q(0, .040, .061), Z, .0115)
        m.en(n0 + 'Cab'); m.loft([ovalo(H(0, y, .001), X, Z, w*k, w*.95*k, n=16, p=2.1) for y, w in ((.026, .0535), (.031, .0545), (.044, .0400), (.052, .0180))], lambda u, kk, c, n: AZ1 if kk % 4 < 2 else AZ0, 'Seda', jit=.02)          # gorra de baño
    elif i == 3:          # Cuatro: almohadones atrás y adelante
        m.en(n0); r_ = lambda c, d, w, h, g, col: m.loft([biselada(c + d*z*g, X, uni(cruz(d, X)), w*f*k, h*f*k, .5) for z, f in ((-1*k, .55), (-.6*k, .92), (0, 1.0), (.6*k, .92), (1*k, .55))], col, 'Pelo', jit=.03)
        r_(q(0, .046, .058), uni(V(0, -.25, 1)), .040, .030, .0135, lambda u, kk, c, n: MO1 if kk % 2 else MO0); r_(q(0, .060, -.052), uni(V(0, .55, -1)), .044, .034, .0150, lambda u, kk, c, n: ROSA1 if kk % 2 else ROSA0); r_(q(0, .076, -.018)*V(1, 1, 1), Y, .040, .026, .0100, lambda u, kk, c, n: AZ0)
        for y in (.030, .056): m.tubo([q(.050*math.sin(a), y, .003 + .070*math.cos(a)) for a in np.linspace(0, TAU, 21)], [.0032*k]*21, M1, n=4, tapas=(False, False))
        etiqueta(q(0, .046, .0745), uni(V(0, -.15, 1)), .0125)
    elif i == 4:          # Cinco: gorro de dormir y chupete
        m.loft([ovalo(H(0, y, -.004), X, Z, w*k, w*.94*k, n=14, p=2.1) for y, w in ((.012, .0560), (.020, .0600), (.026, .0590), (.030, .0550))], L0, 'Pelo'); P = [H(0, .028, -.004), H(.004, .058, -.010), H(.020, .082, -.018), H(.050, .086, -.026), H(.074, .064, -.028)]; m.tubo(P, [.0540*k, .0400*k, .0250*k, .0150*k, .0080*k], lambda u, kk, c, n: AZ1 if int(u*9) % 2 else AZ0, 'Pelo', n=11, jit=.02); bola(m, H(.080, .054, -.028), .0140*k, L0, n=8, jit=.05); etiqueta(H(-.012, .046, .040), uni(V(-.1, .55, 1)), .0115)
        p = pb + V(0, .002, .004)*k; m.pieza(n0 + 'Chup', p, n0 + 'Cab'); m.gema(p, Z, .0150*k, .004*k, T1, 'Seda', n=10, aplana=.8); aro(m, p + V(0, -.006, .008)*k, uni(V(0, .5, 1)), .0085*k, .0022*k, MO0, 'Seda', n=12, n2=4)
    elif i == 5:          # Seis: lentes gordos y parches
        for s in (1, -1): p = cara[s] + V(0, 0, .012)*k; e = uni(V(s*.16, 0, 1)); aro(m, p, e, .0205*k, .0044*k, H1, 'Seda', n=16, n2=5); m.tubo([p + V(s*.019, .002, -.002)*k, H(s*.052, .008, .010)], [.0030*k]*2, H1, n=4)
        m.tubo([cara[1] + V(-.018, .002, .013)*k, cara[-1] + V(.018, .002, .013)*k], [.0036*k]*2, H1, n=4)
        for (x, y, z), a in (((.020, .040, .022), 30), ((-.034, .026, .024), -40)): nn = uni(V(x, y, z)); p = m.pegar([n0 + 'Cab'], [h + nn*.3], [-nn], .5)[0][0]; S_, N_ = marco(nn, Y); dd = S_*math.cos(math.radians(a)) + N_*math.sin(math.radians(a)); [m.caja(p + nn*.002, u_, uni(cruz(nn, u_)), nn, (.0125*k, .0042*k, .0014), C2, b=.4) for u_ in (dd, uni(cruz(nn, dd)))]
        m.en(n0); etiqueta(q(0, .038, .040), Z, .0125)
        m.en(n0 + 'Cab'); [m.mechon(H(x, .043, -.004), uni(V(x*12, 1, .1)), .020*k, .0042*k, .0036*k, H1, H0, dobla=V(x*6, 0, 0)) for x in (-.010, 0, .011)]          # tres pelos
    else:          # Siete: se sacó todo y el babero es su capa
        p = H(0, -.034, .004); m.tubo([H(.036*math.sin(a), -.032 + .004*math.cos(a), .002 + .036*math.cos(a)) for a in np.linspace(0, TAU, 17)], [.0052*k]*17, R2, 'Seda', n=5, tapas=(False, False)); m.gema(H(0, -.034, .042), Z, .0085*k, .005*k, O1, 'Metal', n=8)
        for s in (1, -1): m.mechon(cara[s] + V(-s*.012, .0155, .004)*k, uni(V(s, .42, -.30)), .028*k, .0052*k, .0042*k, H1, H1, arriba=Z, perfil=((0, 1), (1, .3)))          # ceño de héroe
        m.mechon(H(0, .040, .004), uni(V(.2, 1, .2)), .040*k, .0100*k, .0080*k, H1, H0, dobla=V(.9, -.5, .3), perfil=LANA); m.mechon(H(-.006, .040, -.004), uni(V(-.3, 1, -.1)), .028*k, .0080*k, .0070*k, H1, H0, dobla=V(-.5, -.3, 0), perfil=LANA)
        b = H(0, -.030, -.036); m.pieza(n0 + 'Capa', b, n0); w = lambda t: (.022 + .034*t)*k; F_ = [[b + V(u*w(t), (-.062*t)*k, (-.012 - .034*t - .006*math.cos(u*6)*t)*k) for u in np.linspace(-1, 1, 7)] for t in np.linspace(0, 1, 6)]; malla(m, F_, lambda i_, j, c, n: O1 if i_ == 4 else R1, 'Seda', hacia=lambda c: -Z); malla(m, F_, R2, 'Seda', hacia=lambda c: Z)
        c = mz(F_[2][3], F_[3][3], .4); n = uni(V(0, .45, -1)); cifra(m, '7', c + n*.004, -X, uni(cruz(n, -X)), .034*k, .0042*k, O0, 'Metal', n=5)


# ------------------------------------------------------------------------------ los filos que brillan a la luz de la luna
def luces(m):
    def hebra(nm, padre, L, g=.0065):
        m.pieza(nm, m.piezas[padre]['pivote'], padre, escala=.002); [m.tubo(P, [g*.4] + [g]*(len(P) - 2) + [g*.4], BLANCO, 'FxLuna', n=4, jit=0, jit_p=0) for P in L]
    fuera = lambda P, c, o=.006: [p + uni((p - c)*V(1, 1, 0))*o for p in P]
    hebra('LuzLomo', 'Lomo', [fuera(P, V(0, .42, 0)) for P in m.luz_lomo]); hebra('LuzTorso', 'Pecho', [[p + uni((p - V(0, 0, .08))*V(1, 0, 1))*.006 for p in P] for P in m.luz_torso])
    for i, (c, e, r, n_) in enumerate(m.luz_cola): m.pieza(f'LuzCola{i}', c, f'Cola{i}', escala=.002); aro(m, c, e, r, .0065, BLANCO, 'FxLuna', n=16, n2=4, arriba=n_)
    for l in 'DI': A, B = m.luz_pinza[l]; hebra('LuzPinza' + l, 'Pinza' + l, [[p + Y*.004 for p in A]], .0075); hebra('LuzDedo' + l, 'Dedo' + l, [[p + Y*.004 for p in B]], .0065)
    m.luces = [n for n in m.orden if n.startswith('Luz') and n != 'LuzMovil']


SIN = ('Brillo', 'FxSol', 'FxRojo', 'FxVeneno', 'FxLuna', 'FxRosa', 'Sombra')
def construir(con_clips=True, solo=None, fx=True, procesos=4):
    m = Figura(NOMBRE, 23); materiales(m); m.pieza(RAIZ_P, (0, 0, 0)); lomo(m); torso(m); cola(m); movil(m); patas(m); brazos(m); cabeza(m); ojos(m); peinado(m); agranda(m); delantal(m); peto(m); lazo(m); cuna(m); [cria(m, i) for i in range(7)]; luces(m)
    if fx: import escorpiona_efectos as F; F.efectos(m)
    luz = dict(sin_mats=SIN, minimo=.50, gama=.80, tinte=(1.0, .90, .88)); todo = set(m.orden); ch = {i: [n for n in m.orden if n.startswith(f'C{i}')] for i in range(7)}; hijos = [n for L in ch.values() for n in L]; Mv = [n for n in m.orden if n.startswith('Mov')]; caras = ('Risa', 'Equis', 'Mareo', 'Boca', 'Luz', 'CorchoC'); ap = [n for n in m.orden if n.startswith(('Fx',) + caras)]; Dl = [n for n in m.orden if n.startswith('Del')]; Pa = [n for n in m.orden if n.startswith('Pantu')]
    m.hornear_luz(sin_piezas=set(ap + hijos + Mv + Dl + Pa), dist=.30, **luz)
    for g, d in ((Mv, .05), (Dl, .06), (Pa, .10)): m.hornear_luz(sin_piezas=todo - set(g), dist=d, suelo=-1e9, **luz)
    for i in range(7): m.hornear_luz(sin_piezas=todo - set(n for n in ch[i] if not n.endswith(('Risa', 'Boca', 'Cierra'))), dist=.05, suelo=-1e9, **luz)
    if con_clips: import escorpiona_ataques as A; A.animar(m, solo, procesos)
    else:
        ab = {n + l: dict(r=eje_giro(m.ojo[l]['S'], -math.radians(a))) for l in 'DI' for n, a in (('Parpado', 30), ('Bajo', -52))}; ab.update({'NucaT' + l: dict(r=eje_giro(m.nuca[l]['S'], -math.radians(28))) for l in 'DI'})
        for i in range(7): ab[f'C{i}'] = dict(t=SITIO[i] - m.cria0[i], r=ry(math.radians(MIRA[i])))
        ab['C4Cierra'] = dict(s=1.0); ab['C4Abre'] = dict(s=.002); m.clip('Reposo', .1, lambda t: {'Cuerpo': dict(t=V(0, 3e-5, 0)), **ab})
    return m
def guardar(m, ruta): os.makedirs(os.path.dirname(ruta) or '.', exist_ok=True); return m.escribir(ruta, piel=True, sueltas=[n for n in m.orden if n.startswith('Fx')])

if __name__ == '__main__':
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/escorpiona/Escorpiona_sobreprotectora.glb'); quieto = len(sys.argv) > 2 and sys.argv[2] == '--quieto'
    m = construir(not quieto, None if quieto or len(sys.argv) <= 2 else set(sys.argv[2].split(',')), fx=not quieto); print(guardar(m, ruta), ruta, len(m.orden), 'piezas')
