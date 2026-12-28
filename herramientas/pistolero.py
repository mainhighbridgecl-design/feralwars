"""Escorpión pistolero (Escorpión del desierto, Nv 38), hecho desde cero como personaje con el estilo del Ratón ladrón.

Quién es: en el desierto le dicen SIETE TIROS; en la casa, «mi viejito». Es el marido de Doña Ponzoña (la Escorpiona sobreprotectora) y el papá de los siete.
Todos saben que un revólver tiene seis balas, y por eso todos salen de su escondite después de la sexta. La séptima la dispara la COLA.

Lo que lleva: un revólver más grande que su cabeza («La Señora», porque siempre tiene la última palabra), sombrero de ala ancha con dos hoyos de bala (abajo
lleva otro sombrerito, por si acaso), poncho carmesí que se echa al hombro cuando va en serio, canana, siete botas con espuelas y UNA pantufla de lobito (perdió
una bota y su señora le prestó), la cola con pañuelo de bandido, una montura puesta en su propio lomo con alforjas, dinamita y lazo, y un reloj de bolsillo que
toca la canción de cuna de ella y guarda su retrato.

Su compañero: RULO, una planta rodadora que se cree perro. Va sentado en la montura, trae lo que se cae y también lo que no debería.

Se modela en la pose de reposo en bloques; +z adelante, y arriba, "D" es +x. El poncho es tela (m.blandas) sobre una grilla de huesos. Las piezas Luz* son lo
que se enciende y las Fx los efectos: van escondidas (escala 0.002).

Uso: python3 herramientas/pistolero.py [salida.glb] [Clip1,Clip2 | --quieto]   (por defecto arte3d/pruebas/pistolero/Escorpion_pistolero.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from raton_ladron import bola, aro, disco, estrella, escalar

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
NOMBRE = 'Escorpion_pistolero'; RAIZ_P = 'Pistolero'
P_ = lambda *h: tuple(rgb(c) for c in h)

Q0, Q1, Q2, Q3, Q4 = P_('#ff9d4a', '#6a4e72', '#43304f', '#2b1f39', '#160e20')          # caparazón: berenjena casi negro con cantos de cobre
C0, C1, C2, C3 = P_('#ffe0b4', '#f8c691', '#dc9a62', '#98583a')                          # cara tostada
B0, B1, B2 = P_('#8a4630', '#401a1e', '#1f0b12')                                          # bigote y cejas
S0, S1, S2, S3 = P_('#fff6e2', '#f2dfba', '#cfae7f', '#8f6b49')                          # fieltro del sombrero
R0, R1, R2, R3 = P_('#ff6a55', '#d8323a', '#9a1c31', '#571022')                          # carmesí del poncho
T0, T1, T2, T3 = P_('#9af5e6', '#35c9bb', '#178c86', '#0c4c52')                          # el turquesa de ella
MO0, MO1, MO2 = P_('#ffe07a', '#f2b632', '#b97c16')                                       # mostaza
L0, L1, L2, L3 = P_('#e2a261', '#b06a35', '#7a4220', '#432010')                          # cuero
A0, A1, A2, A3 = P_('#d6e2f7', '#8ea2cc', '#50618f', '#293256')                          # acero pavonado
O0, O1, O2, O3 = P_('#fff0a6', '#ffc93f', '#d98f1f', '#8a5212')                          # oro
V0, V1, V2, V3 = P_('#f2ffb0', '#b2f03c', '#63c022', '#2b6c18')                          # veneno
AM0, AM1, AM2, AM3 = P_('#ffd36a', '#ffa326', '#ec6c18', '#8f3512')                      # ámbar del aguijón
PE0, PE1, PE2 = P_('#fffaf2', '#ffe4e2', '#e6b8c0')                                       # nácar
W0, W1, W2 = P_('#fffaf0', '#f0e4d4', '#d3bfae')                                          # lana cruda
G0, G1, G2 = P_('#eef1f8', '#b9c0d6', '#8089a8')                                          # lana gris (la pantufla)
K0, K1, K2, K3 = P_('#f7d48a', '#dba049', '#a56a2b', '#5e3517')                          # ramitas de Rulo
E0, E1, E2 = P_('#a6d977', '#5da84f', '#2c6b3f')                                          # cactus
I0, I1, I2, I3 = P_('#ffb648', '#ff8c22', '#cf4a1c', '#5a1c0c')                          # iris de ámbar
ROSA0, ROSA1, ROSA2 = P_('#ffd0d6', '#ff93a8', '#d9587c')
BLANCO, NEGRO, BOCA2, LENGUA = P_('#fffdf6', '#170b17', '#5a1028', '#ff8fa2')

CORTO = ((0, .62), (.42, 1.0), (1, 0)); LANA = ((0, .60), (.32, 1.0), (.74, .82), (1, .14)); PLUMA = ((0, .85), (.28, 1.0), (.64, .60), (1, 0))
HC = V(0, 1.130, .140)                                         # centro de la cabeza
HOM, COD, MUN = V(.232, .838, .080), V(.405, .650, .030), V(.420, .640, .255)          # hombro, codo y muñeca (lado D)
CADP = [V(.118, .452, .130), V(.148, .444, .030), V(.154, .444, -.088), V(.130, .452, -.205)]          # de dónde nace cada pata
PIEP = [V(.350, 0, .455), V(.585, 0, .185), V(.595, 0, -.205), V(.440, 0, -.575)]          # dónde pisa cada bota
YAWP = [22., 64., 112., 152.]          # hacia dónde apunta cada bota (0 = adelante, 90 = afuera)
FEM, TIB, TOBY = .330, .478, .100          # largos de la pata y alto del tobillo
NP = [f'{l}{i}' for i in range(4) for l in 'DI']
lado = lambda p, s: V(p[0]*s, p[1], p[2])
def lim_(x, a=0.0, b=1.0): return min(b, max(a, x))


class Figura(Modelo):
    def gema(s, c, eje, r, h, col, mat='Pelo', **k): return Modelo.gema(s, c, eje, r, h, col, mat, **k)

def materiales(m):
    m.material('Pelo', (.5, .5, .5), rug=.8)
    m.material('Quitina', (.56, .56, .56), met=.05, rug=.36)
    m.material('Seda', (.5, .5, .5), met=.04, rug=.55)
    m.material('Metal', (.55, .55, .55), met=.45, rug=.30)
    m.material('Brillo', (.03, .03, .03), emis=(1.0, .97, .94), fuerza=1.0, rug=.7)
    m.material('FxSol', (.03, .02, .01), emis=(1.0, .74, .16), fuerza=1.0, rug=.7)
    m.material('FxBrasa', (.03, .02, .01), emis=(1.0, .40, .06), fuerza=1.0, rug=.7)
    m.material('FxRojo', (.03, .01, .01), emis=(1.0, .12, .07), fuerza=1.0, rug=.7)
    m.material('FxVeneno', (.02, .03, .01), emis=(.56, 1.0, .13), fuerza=1.0, rug=.7)
    m.material('FxLuna', (.01, .03, .03), emis=(.20, .92, 1.0), fuerza=1.05, rug=.7)
    m.material('FxRosa', (.03, .01, .02), emis=(1.0, .42, .66), fuerza=1.0, rug=.7)
    m.material('Sombra', (.030, .020, .040), rug=1.0)


# ------------------------------------------------------------------------------ ayudas de forma
def quit_(n, z=0.0): return mz(Q3, Q1, lim_(.42 + .55*n[1] + z))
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

TRAZOS = {'0': [[(0, .50), (.24, .30), (.24, -.30), (0, -.50), (-.24, -.30), (-.24, .30), (0, .50)]], '1': [[(-.20, .28), (.04, .50), (.04, -.50)]], '2': [[(-.27, .24), (-.17, .43), (.04, .50), (.24, .40), (.26, .18), (.06, -.10), (-.28, -.47), (.30, -.47)]],
          '3': [[(-.27, .38), (-.05, .50), (.20, .42), (.23, .20), (-.02, .03), (.26, -.12), (.26, -.36), (.02, -.50), (-.28, -.38)]], '4': [[(.12, -.50), (.12, .50), (-.30, -.16), (.32, -.16)]], '5': [[(.26, .47), (-.20, .47), (-.24, .06), (.06, .12), (.27, -.10), (.22, -.38), (-.02, -.50), (-.28, -.38)]],
          '6': [[(.20, .48), (-.10, .26), (-.27, -.12), (-.20, -.40), (.04, -.50), (.26, -.32), (.22, -.08), (.0, .02), (-.24, -.12)]], '7': [[(-.28, .47), (.28, .47), (-.04, -.50)]],
          'S': [[(.24, .36), (.02, .50), (-.22, .38), (-.20, .14), (.18, -.10), (.24, -.34), (.0, -.50), (-.26, -.36)]], 'E': [[(.24, .48), (-.20, .48), (-.20, -.48), (.24, -.48)], [(-.20, .02), (.14, .02)]], 'B': [[(-.22, -.48), (-.22, .48), (.12, .46), (.20, .26), (.04, .04), (-.20, .02)], [(.04, .04), (.26, -.18), (.16, -.44), (-.22, -.48)]],
          'U': [[(-.24, .48), (-.24, -.26), (.0, -.50), (.24, -.26), (.24, .48)]], 'C': [[(.24, .34), (.02, .50), (-.24, .24), (-.24, -.24), (.02, -.50), (.24, -.34)]], 'A': [[(-.28, -.48), (.0, .50), (.28, -.48)], [(-.16, -.14), (.16, -.14)]], 'P': [[(-.20, -.48), (-.20, .48), (.14, .44), (.22, .20), (.10, .0), (-.20, -.02)]],
          '$': [[(.22, .30), (.02, .42), (-.20, .30), (-.18, .12), (.18, -.10), (.22, -.28), (.0, -.42), (-.24, -.30)], [(.0, .56), (.0, -.56)]], 'M': [[(-.30, -.48), (-.24, .48), (.0, -.10), (.24, .48), (.30, -.48)]], 'X': [[(-.24, .48), (.24, -.48)], [(.24, .48), (-.24, -.48)]], 'V': [[(-.26, .48), (.0, -.48), (.26, .48)]], 'I': [[(.0, .48), (.0, -.48)]]}
def cifra(m, q, c, ex, ey, alto, g, col, mat='Seda', n=5, aplana=.6):
    """Letra o número hecho de trazos gordos."""
    c, ex, ey = np.asarray(c, float), np.asarray(ex, float), np.asarray(ey, float); ez = uni(cruz(ex, ey))
    for T in TRAZOS[q]:
        P = [c + ex*x*alto + ey*y*alto for x, y in T]
        for a, b in zip(P[:-1], P[1:]): d = uni(b - a); m.tubo([a - d*g*.55, b + d*g*.55], [g, g], col, mat, n=n, arriba=ez, aplana=aplana, jit=0, jit_p=0)
def palabra(m, txt, c, ex, ey, alto, g, col, mat='Seda', sep=.80, **k):
    c = np.asarray(c, float); ex = np.asarray(ex, float); w = alto*sep
    for i, q in enumerate(txt):
        if q != ' ': cifra(m, q, c + ex*w*(i - (len(txt) - 1)/2), ex, ey, alto, g, col, mat, **k)
def corazon(m, c, eje, r, h, col, mat='Seda', arriba=Y):
    S, N = marco(eje, arriba); e = uni(eje); P = [c + S*r*x + N*r*y for x, y in ((0, -1.05), (.62, -.42), (1.0, .12), (.92, .56), (.52, .80), (.16, .66), (0, .36), (-.16, .66), (-.52, .80), (-.92, .56), (-1.0, .12), (-.62, -.42))]; n = len(P); o = c - N*r*.05
    for k in range(n):
        for z in (1, -1):
            t = np.array([P[k], P[(k + 1) % n], o + e*h*z]); q = Modelo._normal(t)
            if np.dot(q, e*z) < 0: t = t[::-1]; q = -q
            m.cara(t, uni(q), np.clip(np.asarray(col)*(1 + .08*((k % 3) - 1)), 0, 1), mat)
def rodela(m, c, eje, r, h, n, col, mat='Metal', hondo=.45, arriba=Y): estrella(m, c, r, h, col, mat, puntas=n, hondo=hondo, eje=eje)


# ------------------------------------------------------------------------------ la cola: el séptimo tiro
COLA_L = [.245, .262, .272, .274, .266, .245]; COLA_B = V(0, .555, -.585); COLA_G = V(0, 1.905, -.470); COLA_W = V(0, .22, -1); TEL_D = uni(V(0, -.36, 1)); TEL_L = .285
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
def tallo(m, p, e, n_, L, r, luz):
    """Un tramo de la cola: barril acampanado con canto de cobre, dos crestas arriba y remaches."""
    lat = uni(cruz(e, n_)); lat = lat if lat[0] > 0 else -lat
    col = lambda u, k, c, n: Q4 if u < .20 or u > .94 else (Q0 if .80 < u < .94 else mz(Q3, Q1, lim_(.30 + .55*np.dot(n, n_) + .20*n[1])))
    m.loft([ovalo(p + e*L*t, lat, n_, r*k, r*k*1.04, r*k*.90, n=11, p=2.9) for t, k in ((-.10, .44), (.0, .60), (.07, .64), (.16, .80), (.42, .90), (.70, 1.12), (.85, 1.26), (.94, 1.24), (.99, .98), (1.07, .56))], col, 'Quitina', jit=.03)
    for s in (1, -1): m.mechon(p + e*L*.74 + n_*r*1.02 + lat*s*r*.56, uni(e*.7 + n_*1.0 + lat*s*.35), .085, .026, .020, Q2, Q0, arriba=n_, perfil=CORTO, mat='Quitina'); m.gema(p + e*L*.52 + lat*s*r*.92, lat*s, r*.17, .010, O2, 'Metal', n=6)
    luz.append((p + e*L*.82, e, r*1.20, n_))
def cola(m):
    X_, E, N, _ = arco_cola(COLA_B, COLA_G, COLA_L, COLA_W); m.cola_x, m.cola_e, m.cola_n = X_, E, N; R_ = [.098, .093, .088, .083, .078, .072]; luz = []
    for i in range(6): m.pieza(f'Cola{i}', X_[i], 'Lomo' if i == 0 else f'Cola{i - 1}'); tallo(m, X_[i], E[i], N[i], COLA_L[i], R_[i], luz)
    m.luz_cola = luz; g, d = X_[-1], TEL_D; n_ = uni(Y - d*np.dot(Y, d)); m.telson_n = n_; m.pieza('Aguijon', g, 'Cola5'); q = lambda x, y, z: g + X*x + n_*y + d*z
    m.loft([ovalo(g + d*z, X, n_, w, u, b, n=12, p=2.2) for z, w, u, b in ((-.035, .034, .034, .034), (-.008, .066, .060, .062), (.045, .100, .090, .100), (.100, .104, .092, .108), (.150, .080, .072, .086), (.182, .048, .046, .050))], lambda u, k, c, n: Q4 if u < .22 else mz(AM3, AM0, lim_(.42 + .55*n[1])), 'Quitina', jit=.03)          # ampolla de ámbar
    # el cañón: el aguijón le sale por una boca de bronce con mira
    m.loft([ovalo(g + d*z, X, n_, r, r, n=12, p=2) for z, r in ((.172, .046), (.182, .056), (.198, .056), (.204, .044), (.244, .038), (.250, .046), (.264, .046), (.268, .034))], lambda u, k, c, n: O1 if u < .42 or u > .74 else mz(A3, A1, lim_(.5 + .5*n[1])), 'Metal', jit=.02)
    P = [g + d*z + n_*y for z, y in ((.258, .0), (.285, .004), (.315, -.004), (.340, -.030), (.352, -.062))]; m.tubo(P, [.024, .021, .015, .009, .0008], [Q4, Q4, NEGRO], 'Quitina', n=7, arriba=n_, jit=.02); m.punta = g + d*.268; m.caja(q(0, .050, .252), X, n_, d, (.006, .014, .010), O1, 'Metal', b=.3)
    # pañuelo de bandido: el aguijón tiene cara de asaltante
    for s in (1, -1): m.gema(q(s*.050, .056, .098), uni(X*s*.55 + n_*.62 + d*.55), .026, .008, BLANCO, 'Pelo', n=9, h2=.005); m.gema(q(s*.055, .063, .113), uni(X*s*.55 + n_*.62 + d*.55), .0125, .005, NEGRO, 'Pelo', n=8, h2=.003); m.mechon(q(s*.022, .096, .110), uni(X*s + n_*.40 - d*.05), .070, .013, .009, NEGRO, NEGRO, arriba=n_, perfil=((0, .6), (.4, 1), (1, .3)))
    G = [[g + d*z + (X*math.sin(a)*w - n_*math.cos(a)*u)*1.05 for a in np.linspace(-2.05, 2.05, 17)] for z, w, u in ((.062, .104, .104), (.100, .106, .108), (.138, .092, .098), (.176, .062, .066))]; malla(m, G, lambda i, j, c, n: R1 if (i + j) % 3 else BLANCO, 'Seda', hacia=lambda c: c - (g + d*np.dot(c - g, d)))
    m.tubo(G[0], [.011]*17, R2, 'Seda', n=5); b = q(0, .098, .040); m.gema(b, uni(n_ - d*.4), .024, .018, R1, 'Seda', n=8)
    for l, s in (('D', 1), ('I', -1)): a = uni(X*s*.75 - d*.85 + n_*.35); m.pieza('Punta' + l, b, 'Aguijon'); m.mechon(b, a, .135, .034, .008, R1, R0, arriba=n_, dobla=-n_*.25, perfil=((0, .3), (.55, 1.0), (.85, .9), (1, .1)), mat='Seda')
    m.pieza('LuzTelson', g + d*.10, 'Aguijon', escala=.002); aro(m, g + d*.046, d, .110, .0085, BLANCO, 'FxSol', n=18, n2=4); aro(m, g + d*.190, d, .062, .0080, BLANCO, 'FxSol', n=16, n2=4); m.gema(g + d*.274, d, .034, .020, BLANCO, 'FxSol', n=10, h2=.004)


# ------------------------------------------------------------------------------ lomo, torso y panza
LOMO = [(.170, .098, .068, .078, .458), (.130, .166, .098, .100, .460), (.030, .200, .110, .108, .462), (-.090, .216, .114, .110, .466), (-.220, .212, .112, .106, .472), (-.345, .190, .106, .096, .482), (-.460, .154, .094, .082, .498), (-.555, .108, .078, .068, .518), (-.612, .060, .050, .046, .532)]
def lomo(m):
    m.pieza('Cuerpo', (0, 0, 0), RAIZ_P); m.pieza('Cadera', (0, .468, .060), 'Cuerpo'); m.pieza('Lomo', (0, .478, .020), 'Cadera')
    m.loft([ovalo((0, y, z), X, Y, w, a, b, n=16, p=2.4) for z, w, a, b, y in LOMO], lambda u, k, c, n: mz(C3, C2, lim_(.55 + .45*n[1])) if n[1] < -.25 else mz(Q4, Q3, .5), 'Quitina', jit=.03)
    zs = [q[0] for q in LOMO[::-1]]; f = lambda z, i: float(np.interp(z, zs, [q[i] for q in LOMO[::-1]])); m.luz_lomo = []; m.f_lomo = f
    for i in range(7):
        z0, z1 = .150 - .101*i, .150 - .101*(i + 1) - .022; G = []
        for t in (0, .28, .60, .86, 1.0):
            z = z0 + (z1 - z0)*t; k = 1.015 + .065*t; w, a, y = f(z, 1)*k + .006, f(z, 2)*k + .004, f(z, 4); G.append([V(w*math.copysign(abs(math.sin(g))**.82, math.sin(g)), y + a*math.copysign(abs(math.cos(g))**.86, math.cos(g)), z) for g in np.linspace(-1.92, 1.92, 15)])
        malla(m, G, lambda r, j, c, n: Q0 if r == 3 else mz(Q3, Q1, lim_(.34 + .60*n[1] - .10*(r == 0) + .06*(j % 2))), 'Quitina', hacia=lambda c, y=f((z0 + z1)/2, 4): c - V(0, y, c[2]))
        malla(m, [G[-1], [V(p[0]*.95, f(z1, 4) + (p[1] - f(z1, 4))*.92, p[2] + .004) for p in G[-1]]], Q4, 'Quitina', hacia=lambda c: -Z); m.luz_lomo.append(G[3])
        for s in (1, -1): p = G[2][7 + s*5]; m.mechon(p, uni(V(s*1.0, .25, -.9)), .060, .022, .016, Q2, Q0, arriba=Y, perfil=CORTO, mat='Quitina')          # púas de los costados
TORSO = [(.450, .142, .112, .132, .060), (.488, .182, .162, .156, .066), (.560, .204, .192, .166, .072), (.640, .214, .198, .170, .080), (.720, .222, .192, .170, .086), (.790, .222, .176, .162, .092), (.850, .194, .150, .142, .098), (.905, .132, .108, .112, .106), (.945, .088, .080, .084, .110), (.968, .068, .062, .064, .112)]
def torso(m):
    m.pieza('Pecho', (0, .520, .050), 'Cadera'); m.pieza('Torso', (0, .660, .085), 'Pecho')
    m.loft([ovalo((0, y, z), X, Z, w, a, b, n=18, p=2.35) for y, w, a, b, z in TORSO], lambda u, k, c, n: (mz(C3, C1, lim_(.50 + .4*n[1] + .30*n[2])) if n[2] > .34 else mz(Q3, Q1, lim_(.45 + .5*n[1]))), 'Quitina', jit=.02)
    ys = [q[0] for q in TORSO]; f = lambda y, i: float(np.interp(y, ys, [q[i] for q in TORSO])); m.luz_torso = []; m.f_torso = f
    for i, (y0, y1) in enumerate(((.925, .805), (.830, .705), (.730, .600), (.625, .495))):
        G = []; ab = 2.24 - .06*i
        for t in (0, .30, .66, .88, 1.0): y = y0 + (y1 - y0)*t; k = 1.015 + .055*t; w, b, z, a_ = f(y, 1)*k + .005, f(y, 3)*k + .005, f(y, 4), f(y, 2)*k + .005; G.append([V(w*math.sin(g), y, z - (b if math.cos(g) > 0 else a_)*math.cos(g)) for g in np.linspace(-ab, ab, 17)])
        malla(m, G, lambda r, j, c, n: Q0 if r == 3 else mz(Q3, Q1, lim_(.42 + .52*n[1] - .08*(r == 0) + .06*(j % 2))), 'Quitina', hacia=lambda c: V(c[0], 0, c[2] - .08)); malla(m, [G[-1], [V(p[0]*.94, p[1] + .004, .08 + (p[2] - .08)*.94) for p in G[-1]]], Q4, 'Quitina', hacia=lambda c: -Y); m.luz_torso.append(G[3])
    for y in (.700, .770): P = [q[0] + q[1]*.0015 for q in m.pegar(['Torso'], [V(x, y - .012*(1 - (x/.1)**2), 1) for x in np.linspace(-.090, .090, 9)], [-Z]*9) if q]; m.tubo(P, [.0034]*len(P), C3, 'Pelo', n=4, jit=0, jit_p=0)


# ------------------------------------------------------------------------------ patas, botas y la pantufla prestada
def dir_yaw(a): a = math.radians(a); return V(math.sin(a), 0, math.cos(a))
def rodilla(H, A, s):
    d = A - H; D = float(np.linalg.norm(d)); u = d/D; x = (FEM**2 - TIB**2 + D*D)/(2*D); h = math.sqrt(max(0, FEM**2 - x*x)); fuera = uni(V(d[0], 0, d[2])); q = V(0, 1.0, 0) + fuera*.75; q = uni(q - u*np.dot(q, u)); return H + u*x + q*h
CUEROS = {'D0': (L0, L1, L2, T1), 'D1': (R0, R1, R2, O1), 'I1': (L1, L2, L3, W1), 'D2': (L1, L2, L3, T1), 'I2': (MO0, MO1, MO2, R1), 'D3': (A1, A2, A3, O1), 'I3': (L0, L1, L2, R1)}
def bota(m, c, d, cu, k=1.0, luz=None):
    """Bota de vaquero: taco alto, punta con chapa, caña con bordado y dos tiradores. c: centro en el piso; d: hacia dónde apunta."""
    L = uni(cruz(Y, d)); q = lambda x, y, z: c + (L*x + Y*y + d*z)*k; a, b, o, bo = cu
    m.loft([ovalo(q(0, y, z), L, Y, w*k, .009*k, .009*k, n=10, p=2.6) for z, w, y in ((-.082, .030, .036), (-.040, .036, .034), (.0, .040, .022), (.040, .046, .012), (.085, .038, .012), (.122, .012, .016))], L3, 'Pelo', jit=.03)          # suela
    m.loft([biselada(q(0, y, z), L, d, w*k, h*k, .4) for y, z, w, h in ((.0, -.056, .026, .024), (.020, -.058, .029, .027), (.034, -.056, .032, .030))], L3, 'Pelo', jit=.03)          # taco
    m.loft([ovalo(q(0, y, z), L, Y, w*k, h*k, .014*k, n=11, p=2.2) for z, y, w, h in ((-.088, .046, .024, .030), (-.070, .044, .037, .052), (-.020, .042, .043, .060), (.030, .032, .047, .050), (.075, .024, .041, .034), (.108, .020, .024, .022), (.134, .020, .006, .008))], lambda u, kk, cc, n: (O1 if u > .82 else mz(o, a, lim_(.42 + .60*n[1]))), 'Seda', jit=.03)
    m.loft([ovalo(q(0, y, z), L, d, w*k, f*k, f*k, n=11, p=2.2) for y, z, w, f in ((.056, -.036, .040, .044), (.090, -.036, .040, .043), (.130, -.036, .046, .049), (.158, -.036, .050, .053))], lambda u, kk, cc, n: (bo if u > .80 else mz(o, b if kk % 3 else a, lim_(.55 + .4*n[1] + .3*n[2]))), 'Seda', tapas=(True, False), jit=.03)
    m.loft([ovalo(q(0, y, z), L, d, w*k, f*k, f*k, n=11, p=2.2) for y, z, w, f in ((.158, -.036, .046, .049), (.110, -.036, .034, .036))], L3, 'Pelo', tapas=(False, True), hueco=True)
    for s in (1, -1):          # bordado: una V y un tirador
        P = [q(s*.043, .146, -.036), q(s*.0425, .100, -.036 + .020), q(s*.0425, .100, -.036 - .020)]; m.tubo([P[1], P[0], P[2]], [.0034*k]*3, bo, 'Seda', n=4, jit=0); m.caja(q(s*.050, .160, -.036), d, Y, L, (.010*k, .014*k, .004*k), b, 'Seda', b=.3)
def espuela(m, n, c, d, k=1.0):
    """La correa va en la bota; la rodaja gira sola."""
    L = uni(cruz(Y, d)); q = lambda x, y, z: c + (L*x + Y*y + d*z)*k
    m.tubo([q(.045*math.cos(a), .056, -.030 - .056*math.sin(a)) for a in np.linspace(-.35, math.pi + .35, 11)], [.0062*k]*11, O1, 'Metal', n=5); m.tubo([q(0, .056, -.084), q(0, .062, -.112)], [.0085*k, .0060*k], O2, 'Metal', n=6)
    p = q(0, .063, -.124); m.pieza('Esp' + n, p, 'Pantu' + n); rodela(m, p, L, .036*k, .007*k, 8, O0, hondo=.50); m.gema(p, L, .010*k, .010*k, O2, 'Metal', n=6)
def pantufla(m, c, d, k=1.0):
    """La pantufla de lobito de Doña Ponzoña."""
    L = uni(cruz(Y, d)); q = lambda x, y, z: c + (L*x + Y*y + d*z)*k
    m.loft([ovalo(q(0, .012, z), L, Y, w*k, .012*k, .012*k, n=10, p=2.6) for z, w in ((-.088, .026), (-.076, .044), (.0, .050), (.060, .056), (.092, .044), (.104, .022))], L1, 'Pelo', jit=.03)
    m.loft([ovalo(q(0, y, z), L, Y, w*k, a*k, .018*k, n=11, p=2.2) for z, y, w, a in ((-.084, .030, .024, .024), (-.070, .030, .043, .044), (-.020, .030, .049, .052), (.036, .028, .055, .050), (.078, .026, .049, .036), (.100, .024, .024, .016))], lambda u, kk, cc, n: mz(G2, G1, lim_(.45 + .55*n[1])), 'Pelo', jit=.04)
    for i in range(11): a = TAU*i/11; o = L*math.cos(a)*.040 + d*(math.sin(a)*.040 - .036); bola(m, c + (o + Y*.076)*k, .0165*k, G0 if i % 2 else G0*.93, n=6, jit=.03)
    m.loft([ovalo(q(0, .046, z), L, Y, w*k, a*k, a*k, n=8, p=2.2) for z, w, a in ((.070, .030, .024), (.104, .026, .020), (.126, .014, .012))], G0, 'Pelo', jit=.03); m.gema(q(0, .054, .126), uni(d + Y*.3), .012*k, .008*k, NEGRO, 'Seda', n=6)
    for s in (1, -1): m.mechon(q(s*.030, .070, .034), uni(Y + L*s*.35 - d*.25), .052*k, .020*k, .011*k, G2, G2, arriba=d); m.mechon(q(s*.030, .072, .040), uni(Y + L*s*.35 - d*.25), .036*k, .011*k, .008*k, ROSA1, ROSA0, arriba=d); m.gema(q(s*.024, .068, .070), uni(d + Y*.7 + L*s*.3), .0085*k, .003*k, NEGRO, 'Seda', n=7); m.gema(q(s*.024 + .002, .072, .073), uni(d + Y*.7 + L*s*.3), .0030*k, .002*k, BLANCO, 'Brillo', n=5)
PANTU = 'I0'
def patas(m):
    m.pata = {}
    for i in range(4):
        for l, s in (('D', 1), ('I', -1)):
            n = f'{l}{i}'; H, F = lado(CADP[i], s), lado(PIEP[i], s); d = dir_yaw(s*YAWP[i]); A = F - d*.036 + Y*TOBY; K = rodilla(H, A, s); m.pata[n] = dict(H=H, F=F, A=A, K=K, d=d, s=s)
            m.pieza('Femur' + n, H, 'Cadera'); e = uni(K - H); S_, N_ = marco(e, Y); L = np.linalg.norm(K - H)
            m.loft([ovalo(H + e*L*t, S_, N_, r*.76, r*1.16, r, n=9, p=2.5) for t, r in ((-.24, .028), (-.10, .050), (.14, .058), (.55, .050), (.80, .050), (.91, .057), (1.00, .050), (1.08, .026))], lambda u, k, c, n_: Q4 if u > .86 else (Q0 if .70 < u < .86 and n_[1] > -.2 else mz(Q3, Q1, lim_(.42 + .58*n_[1]))), 'Quitina', jit=.03)
            m.mechon(H + e*L*.90 + N_*.050, uni(N_ + e*.9), .062, .018, .016, Q2, Q0, arriba=N_, mat='Quitina', perfil=CORTO)
            m.pieza('Tibia' + n, K, 'Femur' + n); e = uni(A - K); S_, N_ = marco(e, Y); L = np.linalg.norm(A - K)
            m.loft([ovalo(K + e*L*t, S_, N_, r*.84, r, r, n=8, p=2.3) for t, r in ((-.09, .024), (-.01, .044), (.08, .048), (.16, .044), (.40, .037), (.46, .040), (.50, .035), (.80, .028), (1.02, .024))], lambda u, k, c, n_: Q0 if .12 < u < .25 else (Q4 if u < .12 or .50 < u < .62 else mz(Q3, Q1, lim_(.52 + .5*n_[1] - .30*(u - .5)))), 'Quitina', jit=.03)
            for t in (.28, .44): m.mechon(K + e*L*t + N_*.024, uni(N_ + e*.7), .040, .008, .007, Q3, Q0, arriba=N_, mat='Quitina')
            m.pieza('Pie' + n, A, 'Tibia' + n); m.tubo([A + Y*.030, A - Y*.030, F + Y*.020], [.022, .026, .020], [Q3, Q4], 'Quitina', n=7); m.pieza('Pantu' + n, A, 'Pie' + n)
            if n == PANTU: pantufla(m, F, d, 1.16)
            else: bota(m, F, d, CUEROS[n], 1.12 if i == 0 else 1.0); espuela(m, n, F, d, 1.12 if i == 0 else 1.0)


# ------------------------------------------------------------------------------ brazos y pinzas: la derecha fina para tirar, la izquierda grande para machucar
PZ_K = dict(D=1.12, I=1.38); AG = .245
def brazos(m):
    m.agarre = {}; m.luz_pinza = {}
    for l, s in (('D', 1), ('I', -1)):
        g = .92 if s > 0 else 1.10; hom, cod, mun = lado(HOM, s), lado(COD, s), lado(MUN, s); m.pieza('Brazo' + l, hom, 'Pecho'); d = uni(cod - hom); S, N = marco(d, V(0, 1, .2)); L = np.linalg.norm(cod - hom)
        m.loft([ovalo(hom + d*L*t, S, N, r*g, r*g, n=10, p=2.4) for t, r in ((-.36, .040), (-.16, .068), (.10, .074), (.55, .060), (.86, .058), (.98, .054), (1.10, .030))], lambda u, k, c, n: Q0 if .64 < u < .78 else (Q4 if u > .84 else mz(Q3, Q1, lim_(.44 + .54*n[1]))), 'Quitina', jit=.03)
        m.pieza('Antebrazo' + l, cod, 'Brazo' + l); d = uni(mun - cod); S, N = marco(d, Y); L = np.linalg.norm(mun - cod)
        m.loft([ovalo(cod + d*L*t, S, N, r*g, r*g, n=10, p=2.4) for t, r in ((-.24, .034), (-.08, .054), (.20, .064), (.60, .062), (.86, .052), (1.04, .042))], lambda u, k, c, n: Q4 if u < .10 else mz(Q3, Q1, lim_(.44 + .54*n[1])), 'Quitina', jit=.03)
        if s > 0:          # manga de cuero con flecos y una estrella
            m.loft([ovalo(cod + d*L*t, S, N, r, r, n=12, p=2.2) for t, r in ((.10, .066), (.14, .074), (.60, .070), (.80, .078), (.86, .070))], lambda u, k, c, n: L3 if u < .15 or u > .85 else mz(L2, L0, lim_(.45 + .5*n[1])), 'Pelo', jit=.03); [m.mechon(cod + d*L*(.16 + .085*j) - N*.066 + S*.020*s, uni(-N + S*s*.4 - d*.3), .058 + .012*(j % 2), .0085, .004, L1, L2, arriba=d, perfil=((0, .8), (.6, 1), (1, .3))) for j in range(8)]; rodela(m, cod + d*L*.42 + N*.074, N, .030, .009, 5, O1)
        else:          # muñequera tejida por ella, a rayas (igual a la suya)
            for j in range(5): t = .22 + .135*j; r = float(np.interp(t, (.20, .60, .86), (.064, .062, .052)))*g + .009; m.loft([ovalo(cod + d*L*(t + z), S, N, r*k, r*k, n=12, p=2) for z, k in ((-.066, .95), (-.032, 1.08), (.032, 1.08), (.066, .95))], lambda u, k, c, n, j=j: (R1, W0, T1)[j % 3]*(1.0 if k % 2 else .90), 'Pelo', jit=.04)
        K = PZ_K[l]; an = 1.0 if s < 0 else .84; m.pieza('Pinza' + l, mun, 'Antebrazo' + l); q = lambda x, y, z: mun + V(s*x*an, y, z)*K          # x: hacia afuera
        cq = lambda u, k, c, n: Q0 if n[1] > .88 and u < .7 else mz(Q3, Q1, lim_(.44 + .55*n[1] + .10*(k % 2)))
        m.loft([ovalo(q(x, 0, z), X*s, Y, w*K*an, h*K, h*K, n=13, p=2.5) for z, x, w, h in ((-.030, .0, .034, .032), (-.006, .0, .058, .052), (.050, .004, .092, .070), (.105, .006, .104, .076), (.155, .008, .096, .068), (.190, .012, .072, .052), (.205, .016, .046, .036))], cq, 'Quitina', jit=.03)
        for x, z in ((-.030, .060), (.040, .070), (.004, .112)): m.gema(q(x, .070 - .10*abs(x), z), Y, .014*K, .009*K, Q0, 'Quitina', n=6)
        P = [q(.052, 0, .150), q(.086, 0, .215), q(.092, 0, .280), q(.068, 0, .345), q(.026, 0, .398)]; m.tubo(P, [.048*K*an, .043*K*an, .035*K*an, .023*K*an, .001], lambda u, k, c, n: Q0 if u > .80 else (Q4 if u > .62 else mz(Q3, Q1, lim_(.48 + .5*n[1]))), 'Quitina', n=8, arriba=Y, jit=.03)
        for j, (z, x) in enumerate(((.225, .052), (.262, .056), (.300, .046), (.334, .032))): m.mechon(q(x + .008, 0, z), V(-s, 0, .1), .026*K, .010*K, .011*K, C1, C0, arriba=Y, perfil=CORTO, mat='Quitina')
        b = q(-.044, 0, .148); m.pieza('Dedo' + l, b, 'Pinza' + l); bola(m, b, .038*K*an, Q4, 'Quitina', n=8); P = [b, q(-.080, 0, .215), q(-.080, 0, .280), q(-.050, 0, .344), q(-.004, 0, .392)]; m.tubo(P, [.034*K*an, .038*K*an, .030*K*an, .020*K*an, .001], lambda u, k, c, n: Q0 if u > .80 else (Q4 if u > .62 else mz(Q3, Q2, lim_(.5 + .5*n[1]))), 'Quitina', n=8, arriba=Y, jit=.03)
        for j, (z, x) in enumerate(((.232, -.048), (.268, -.050), (.306, -.040))): m.mechon(q(x - .008, 0, z), V(s, 0, .1), .024*K, .010*K, .011*K, C1, C0, arriba=Y, perfil=CORTO, mat='Quitina')
        m.agarre[l] = V(s*.004, 0, AG)*K
        if s < 0:          # rayitas de los duelos que ganó, talladas en la pinza grande
            for j in range(6): p = q(-.020 + .021*j - .012*(j == 4), .0735 - .012*(j > 3), .130 + (.0 if j != 4 else 0)); m.caja(p, X, Y, uni(V(.12, 0, 1)), (.0030*K, .003*K, .020*K), C0, 'Pelo', b=.2, jit=0) if j != 4 else m.caja(q(.012, .076, .130), uni(V(1, 0, .55)), Y, uni(V(-.55, 0, 1)), (.052*K, .0032*K, .0032*K), C0, 'Pelo', b=.2, jit=0)
        m.luz_pinza[l] = ([q(x, .060, z) for x, z in ((.030, .0), (.075, .05), (.092, .10), (.090, .16), (.104, .215), (.108, .28), (.080, .350), (.034, .398))], [q(x, .040, z) for x, z in ((-.062, .155), (-.100, .215), (-.098, .28), (-.062, .348), (-.008, .394))])


# ------------------------------------------------------------------------------ la cabeza: curtida, de quijada ancha y mirada entornada
RO, HONDO, ALTO = .0760, .0500, 1.06; OJO = V(.0850, .026, 0)
CRANEO = [(-.200, .058, .055, .055, .010), (-.180, .112, .104, .110, .006), (-.125, .176, .158, .172, .002), (-.045, .212, .186, .204, 0), (.030, .220, .192, .214, 0), (.100, .210, .178, .210, -.002), (.152, .176, .142, .188, -.008), (.184, .122, .092, .140, -.018), (.200, .058, .044, .074, -.030)]
CAB_K, CAB_O = 1.13, V(0, .935, .112)          # la cabeza se modela cómoda y al final se agranda
cab = lambda p: CAB_O + (np.asarray(p, float) - CAB_O)*CAB_K
def color_cabeza(u, k, c, n):
    x, y, z = c - HC; cara = z > .015 and (x/.196)**2 + ((y + .046)/.178)**2 < 1.0
    if not cara: return mz(Q3, Q1, lim_(.48 + .50*n[1]))
    barba = lim_((-.100 - y)/.05)*.62; return mz(mz(C2, C0, lim_(.50 + .35*n[1] + .25*n[2])), C3*.86, barba)
def cabeza(m):
    m.pieza('Cabeza', (0, .945, .108), 'Pecho'); m.cabeza_c = HC.copy()
    m.loft([ovalo((0, y, z), X, Z, w, w*.92, n=12, p=2.1) for y, w, z in ((.905, .080, .108), (.940, .088, .112), (.990, .100, .122))], Q4, 'Quitina')
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=24, p=2.30) for z, w, a, b, dy in CRANEO], color_cabeza, 'Pelo', jit=.018)
    P = lambda O, D, t=.8: m.pegar(['Cabeza'], O, D, t); piel = lambda x, y, o=.0016: (lambda q: q[0] + q[1]*o)(P([HC + V(x, y, .7)], [-Z])[0]); m.piel = piel
    for s in (1, -1):
        bola(m, HC + V(s*.108, -.086, .108), (.074, .052, .062), lambda u, k, c, n: mz(C2, C0, lim_(.55 + .4*n[1] + .2*n[2])), n=13, eje=Y, filas=(-.95, -.72, -.30, .20, .66, .94), jit=.015)          # pómulos de galán gastado
        bola(m, HC + V(s*.062, -.180, .105), (.070, .044, .070), lambda u, k, c, n: mz(C3, C2, lim_(.40 + .4*n[1] + .2*n[2])), n=11, eje=Y, filas=(-.95, -.70, -.28, .22, .68, .94), jit=.015)          # la quijada
        for j, (a, y) in enumerate(((64, .030), (75, .004), (83, -.026))): d = V(s*math.sin(math.radians(a)), 0, math.cos(math.radians(a))); q = P([HC + d*.5 + Y*y], [-d])[0]; m.gema(q[0] + q[1]*.002, q[1], .0128 - .001*j, .006, NEGRO, 'Seda', n=8, h2=.004); m.gema(q[0] + q[1]*.008 + Y*.004, q[1], .0034, .001, BLANCO, 'Brillo', n=5)
        for j in range(3): m.mechon(HC + V(s*(.196 - .006*j), -.030 - .040*j, .010 + .022*j), uni(V(s*.42, -1, .20)), .070 - .008*j, .022, .012, B2, B1, arriba=uni(V(s, 0, .5)), perfil=LANA, mat='Seda')          # patillas
    # nariz de boxeador: ancha y quebrada
    m.loft([ovalo(HC + V(x, y, z), X, uni(V(0, .5, 1)), w, h, .02, n=9, p=2.2) for x, y, z, w, h in ((.000, .046, .176, .014, .012), (.005, .012, .200, .024, .026), (-.004, -.022, .212, .040, .038), (.000, -.052, .196, .034, .024))], lambda u, k, c, n: mz(mz(C2, C3, .35), mz(C1, ROSA1, .22), lim_(.45 + .55*n[1])), 'Pelo', jit=.02); m.caja(HC + V(.003, .010, .2265), uni(V(1, .22, 0)), Y, uni(V(0, .4, 1)), (.021, .0078, .003), W0, 'Seda', b=.4)          # con su parchecito
    # cicatriz: baja por la ceja izquierda y sigue en la mejilla
    for a, b in (((-.128, .104), (-.112, .068)), ((-.090, -.062), (-.078, -.092))):
        L = [q for q in P([HC + V(a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*t, .6) for t in np.linspace(0, 1, 6)], [-Z]*6) if q]; m.trazo([(p + n*.004, n) for p, n in L], .0062, .003, mz(C0, ROSA0, .5), 'Pelo')
    # cuatro bocas bajo el bigote, chuecas: media sonrisa, enojado, abierta y piquito
    b0 = piel(0, -.128, 0); m.boca = b0; linea = lambda P_, g, col=BOCA2: m.tubo([piel(x, y, .0022) for x, y in P_], g, col, 'Pelo', n=5, jit=0, jit_p=0)
    m.pieza('BocaS', b0, 'Cabeza'); linea([(x, -.130 + .16*x + 2.2*x*x) for x in np.linspace(-.044, .056, 11)], [.0020, .0040, .0050, .0054, .0056, .0056, .0056, .0054, .0050, .0044, .0024]); linea([(.054, -.108), (.062, -.112), (.066, -.120)], [.0022, .0034, .0014], C3)
    m.pieza('BocaM', b0, 'Cabeza', escala=.002); linea([(x, -.124 - 5.0*x*x + .003*math.sin(x*140)) for x in np.linspace(-.048, .048, 15)], [.0020, .0040] + [.0054]*11 + [.0040, .0020])
    m.pieza('BocaO', b0, 'Cabeza', escala=.002); aro(m, b0 + V(0, .002, .004), Z, .0130, .0062, C3, 'Pelo', n=14, n2=6, r2=.0150); m.gema(b0 + V(0, .002, .003), Z, .0125, .002, BOCA2, 'Pelo', n=12, h2=.004)
    m.pieza('BocaA', b0 + V(0, .012, 0), 'Cabeza', escala=.002); n_ = 20; an = lambda k, o, z: np.array([piel(k*.062*math.cos(a), -.122 + (.016*k if math.sin(a) > 0 else .054*k)*math.sin(a), o + z) for a in (TAU*(i + .5)/n_ for i in range(n_))])
    m.loft([an(1.10, .0005, 0), an(1.10, .0060, 0), an(1.0, .0066, 0), an(.96, .0030, 0)], C3, 'Pelo', tapas=(False, False), jit=.01, jit_p=0); m.loft([an(.99, .0020, 0), an(.60, .0026, 0), an(.10, .0028, 0)], BOCA2, 'Pelo', tapas=(False, True), jit=.01, jit_p=0)
    m.loft([np.array([piel(k*.034*math.cos(a), -.156 + (.013 if math.sin(a) > 0 else .016)*k*math.sin(a), .0040 + .004*(1 - k)) for a in (TAU*(i + .5)/12 for i in range(12))]) for k in (1.0, .6, .1)], LENGUA, 'Pelo', tapas=(False, True), jit=.01)
    for i, x in enumerate((-.036, -.013, .010, .033)): m.caja(piel(x, -.1130, .0055), X, Y, Z, (.0105, .0080, .0030), O0 if i == 2 else BLANCO, 'Metal' if i == 2 else 'Pelo', b=.35, jit=0)          # un diente de oro
    # quelíceros: la chiva
    for l, s in (('D', 1), ('I', -1)):
        b = HC + V(s*.024, -.214, .142); m.pieza('Quel' + l, b, 'Cabeza'); d = uni(V(s*.06, -.85, .62)); m.tubo([b - d*.03, b + d*.022, b + d*.040], [.019, .021, .015], lambda u, k, c, n: mz(Q3, Q1, lim_(.5 + .5*n[1])), 'Quitina', n=8); m.mechon(b + d*.034, uni(d + V(-s*.10, -.1, .1)), .058, .0115, .0110, Q2, Q0, arriba=Z, dobla=V(-s*.12, 0, .35), perfil=CORTO, mat='Quitina')
    # la ramita de paja en la boca
    b = piel(.040, -.128, 0); d = uni(V(.62, -.16, .80)); m.pieza('Paja', b, 'Cabeza'); m.tubo([b - d*.01, b + d*.07, b + d*.13 - Y*.004, b + d*.185 - Y*.016], [.0042, .0040, .0034, .0024], [MO1, MO0], 'Seda', n=5); e = b + d*.185 - Y*.016; [m.mechon(e + d*(.010*i - .02), uni(d + V(0, .9, 0)*(1 if i % 2 else -1)*.55), .034, .0075, .0055, MO0, MO1, arriba=Y, perfil=CORTO) for i in range(5)]; m.mechon(e, d, .046, .0075, .0055, MO0, MO1, perfil=CORTO)

def bigote(m):
    """El bigotazo: dos alas gruesas que terminan en rulo. Raíz y punta son piezas aparte: se lo retuerce, se le eriza y se le cae."""
    for l, s in (('D', 1), ('I', -1)):
        q = lambda x, y, z: HC + V(s*x, y - .016, z); b = q(.006, -.074, .200); m.pieza('Bigote' + l, b, 'Cabeza'); f = lambda u, k, c, n: mz(B2, B0, lim_(.30 + .62*n[1] + (.16 if k % 3 == 0 else 0)))
        m.tubo([q(-.004, -.070, .196), q(.026, -.078, .216), q(.066, -.098, .216), q(.112, -.106, .192), q(.150, -.094, .164)], [.014, .034, .037, .029, .020], f, 'Seda', n=9, arriba=Y, aplana=.80, jit=.05)
        for i, (x, y, z, L) in enumerate(((.040, -.082, .236, .085), (.052, -.100, .236, .090), (.076, -.112, .222, .080), (.030, -.096, .232, .060))): m.mechon(q(x, y, z), uni(V(s*1.0, -.20 + .05*i, -.45)), L, .014, .009, B1, B0, arriba=uni(V(0, .4, 1)), dobla=V(0, .25, -.1), perfil=LANA, mat='Seda')
        p = q(.146, -.096, .166); m.pieza('BigoteP' + l, p, 'Bigote' + l); R = [(p + V(s*(.030*math.sin(a)*(1 - .055*a) + .012*a), .046 - .046*math.cos(a)*(1 - .05*a) , -.010*a)) for a in np.linspace(0, 4.7, 13)]; m.tubo([q(.128, -.102, .180)] + R, [.0215, .0200, .0190, .0180, .0170, .0160, .0150, .0140, .0126, .0110, .0094, .0076, .0056, .0010], f, 'Seda', n=8, arriba=Z, jit=.05)

def ojos(m):
    """Ojos de ámbar entornados: párpado pesado, ojeras, y dos cejas de brocha que son media actuación. Mismos nombres que en la Escorpiona."""
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        p = m.pegar(['Cabeza'], [V(s*OJO[0], HC[1] + OJO[1], .9)], [V(0, 0, -1)], 1.2)[0][0]; e = uni(V(s*.30, .00, 1)); S, N = marco(e, Y); c = p - e*HONDO; m.ojo[l] = dict(S=S, N=N, e=e, s=s)
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a)); m.en('Cabeza'); aro_ = []
        for i in range(25): a = TAU*i/24; q = m.pegar(['Cabeza'], [p + (S*math.cos(a) + N*math.sin(a)*ALTO)*.0610 + e*.25], [-e], .5)[0]; aro_.append((q[0] if q else p) + e*.001)
        m.tubo(aro_, [.0064]*25, lambda u, k, x, n_: Q3 if x[1] > p[1] - .004 else C3, n=6, tapas=(False, False), jit=.02, jit_p=0)
        def casquete(aa, r, col, cierra=True, n=20, mat='Pelo'): m.loft([np.array([c + dirp(a, TAU*(k + .5)/n)*r for k in range(n)]) for a in aa], col, mat, tapas=(False, cierra), jit=.01, jit_p=0)
        def pinta(u, k, x, n_):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e)))))); y = float(np.dot(uni(x - c), N))
            if a > 41: return mz(BLANCO, C0, .18)*(.90 + .10*lim_(.7 - 1.6*y))
            if a > 35: return I3
            return mz(I1, I0, lim_(-y*2.9)) if y < 0 else mz(I1, I2, lim_(y*3.1))
        m.pieza('Ojo' + l, c, 'Cabeza')
        for a, b, r in ((-12, 13, .0125), (13, -13, .0062)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b))); m.gema(c + d*RO*1.012, d, r, .0012, BLANCO, 'Brillo', n=9, h2=.002, arriba=N)
        m.pieza('Globo' + l, c, 'Ojo' + l); casquete((106, 84, 62, 45, 39.5, 31, 18), RO, pinta); m.pieza('Pupila' + l, c + e*RO*1.010, 'Globo' + l); casquete((16.5, 10, 5), RO*1.010, NEGRO)
        def tapa(r, lado_, col):
            pt = lambda th, ph: c + (S*math.cos(th) + (e*math.cos(ph) + N*math.sin(ph))*math.sin(th))*r; TT = np.radians(np.linspace(6, 174, 13)); PH = np.radians((0, 14, 34, 58, 86, 116, 148))*lado_
            for i in range(12):
                for j in range(6):
                    q = np.array([pt(TT[i], PH[j]), pt(TT[i + 1], PH[j]), pt(TT[i + 1], PH[j + 1]), pt(TT[i], PH[j + 1])]); n_ = uni(Modelo._normal(q)); f = uni(q.mean(0) - c)
                    if np.dot(n_, f) < 0: q, n_ = q[::-1], -n_
                    m.cara(q, n_, np.clip(col(j)*(1 + m.az.uniform(-.02, .02)), 0, 1), 'Pelo')
            return pt
        m.pieza('Parpado' + l, c, 'Ojo' + l); pt = tapa(RO*1.080, 1, lambda j: mz(C2, C1, .35) if j < 1 else (mz(C2, C3, .45) if j < 3 else mz(Q2, C3, .3))); th = np.radians(np.linspace(6, 174, 15)); m.tubo([pt(a, .02) + uni(pt(a, 0) - c)*.002 for a in th], [.0072]*15, NEGRO, n=5, jit=0, jit_p=0)
        m.pieza('Bajo' + l, c, 'Ojo' + l); pt = tapa(RO*1.070, -1, lambda j: mz(C2, C3, .30)); m.tubo([pt(a, -.20) + uni(pt(a, 0) - c)*.001 for a in th[3:-3]], [.0010] + [.0030]*7 + [.0010], C3, n=4, jit=0, jit_p=0)          # ojeras
        m.pieza('Mareo' + l, c + e*RO, 'Ojo' + l, escala=.002); casquete((60, 48, 34, 20, 8), RO*1.034, BLANCO); m.tubo([c + dirp(3 + 36*u, TAU*2.5*u)*RO*1.042 for u in np.linspace(0, 1, 28)], [.0019 + .0040*u for u in np.linspace(0, 1, 28)], I2, n=4, jit=0, jit_p=0)
        m.pieza('Risa' + l, c + e*RO*1.05, 'Ojo' + l, escala=.002); m.tubo([c + dirp(math.degrees(math.atan2(math.hypot(x, y), 1)), math.atan2(y, x))*RO*1.115 for x, y in ((.70*math.cos(a), -.26 + .70*math.sin(a)) for a in np.linspace(.10, math.pi - .10, 13))], [.0036, .0070, .0086, .0094, .0098, .0100, .0100, .0100, .0098, .0094, .0086, .0070, .0036], NEGRO, n=5, jit=0, jit_p=0)
        m.pieza('Equis' + l, c + e*RO*1.09, 'Ojo' + l, escala=.002)
        for a in (45, 135): d = S*math.cos(math.radians(a)) + N*math.sin(math.radians(a)); m.caja(c + e*(RO*1.13), d, cruz(e, d), e, (.036, .0088, .0060), NEGRO, b=.3)
        q = m.pegar(['Cabeza'], [p + N*.070 + e*.3], [-e], .7)[0]; b, nc = q; nc = uni(nc + e*.8); lad = uni(S*s - nc*np.dot(S*s, nc)); alt = uni(cruz(nc, lad)); alt = alt*(1 if alt[1] > 0 else -1); m.pieza('Ceja' + l, b + nc*.016, 'Cabeza'); m.ojo[l].update(ceja=nc, alt=alt)
        tr = [((-.058, -.012, .006), .0100), ((-.036, .000, .009), .0165), ((-.008, .010, .008), .0170), ((.022, .014, .004), .0155), ((.050, .008, -.004), .0120), ((.078, -.006, -.018), .0020)]
        partes = [tr] if s > 0 else [tr[:3] + [((.012, .013, .005), .0110)], [((.030, .013, .002), .0110)] + tr[4:]]          # la izquierda está partida por la cicatriz
        for T_ in partes: m.tubo([b + lad*x + alt*y + nc*(.012 + z) for (x, y, z), g in T_], [g for _, g in T_], lambda u, k, c_, n: mz(B2, B1, lim_(.3 + .6*n[1])), 'Seda', n=7, arriba=nc, aplana=.70, jit=.05)
        for i in range(5): x = -.048 + .024*i; m.mechon(b + lad*x + alt*(.004 + .010*(i > 0)) + nc*.018, uni(lad*.9 + alt*.55 + nc*.25), .034, .0085, .0065, B2, B1, arriba=nc, perfil=CORTO, mat='Seda')


# ------------------------------------------------------------------------------ el sombrero (y el sombrerito de abajo)
SOM = HC + V(0, .128, -.034); SOM_X, SOM_Z = .218, .206          # la base de la copa
def ala_y(a, r): r = max(0.0, r); return .070*max(0, abs(math.sin(a)) - .25)**1.4*r**1.6 - .010*max(0, math.cos(a))*r**1.3 - .012*max(0, -math.cos(a))*r          # levantada a los lados, baja adelante
def sombrero(m):
    """Sombrero de ala ancha, crema, con cinta tejida por ella, seis cartuchos de veneno que se apagan al disparar, una pluma, dos hoyos de bala y un mordisco."""
    m.pieza('Sombrero', SOM, 'Cabeza'); c = SOM; N_ = 40; an = [TAU*i/N_ for i in range(N_)]
    def ala(r, o): return [c + V((SOM_X + (.205 if abs(math.sin(a)) > 0 else 0)*r*(1 + .10*abs(math.sin(a))) )*math.sin(a), ala_y(a, r) + o, (SOM_Z + .190*r)*math.cos(a)) for a in an]
    def borde(r, o):
        P = ala(r, o)
        if r > .8:          # el mordisco, atrás a la derecha del ala izquierda
            for i, a in enumerate(an):
                d = abs((a - 5.35 + math.pi) % TAU - math.pi)
                if d < .22: k = (1 - d/.22)*.26*(r - .5)*2; P[i] = P[i] + (c + V(SOM_X*math.sin(a), P[i][1] - c[1], SOM_Z*math.cos(a)) - P[i])*k
        return P
    malla(m, [borde(r, .0) for r in (.0, .30, .62, .90, 1.0)], lambda i, j, q, n: mz(S2, S1, lim_(.55 + .4*n[1])) if i < 3 else S1*.97, 'Seda', cierra=True, hacia=lambda q: Y, jit=.02); malla(m, [borde(r, -.016) for r in (-.1, .30, .62, .90, 1.0)], lambda i, j, q, n: mz(S3, S2, .35), 'Seda', cierra=True, hacia=lambda q: -Y, jit=.02)
    P = [q + Y*-.008 for q in borde(1.0, 0)]; m.tubo(P + [P[0]], [.0125]*(N_ + 1), L1, 'Seda', n=6, tapas=(False, False), jit=.03)          # ribete de cuero
    # copa con pellizco: dos hoyuelos adelante y un surco arriba
    def copa(y, k, h=0.0):
        O = []
        for a in an: x, z = math.sin(a), math.cos(a); pel = 1 - h*.26*math.exp(-((abs(math.degrees(math.atan2(x, z))) - 38)/17)**2); O.append(c + V(SOM_X*k*x*pel*(1 - .10*h*max(0, z)), y - .050*h*max(0, -z)*0 + .020*h*z, SOM_Z*k*z*pel))
        return np.array(O)
    m.loft([copa(-.012, 1.0), copa(.060, .985), copa(.120, .955, .2), copa(.175, .905, .6), copa(.212, .820, .9), copa(.226, .700, 1.0)], lambda u, k, q, n: mz(S2, S0, lim_(.40 + .45*n[1] + .30*n[2])), 'Seda', tapas=(False, False), jit=.02)
    m.loft([copa(.226, .700, 1.0), np.array([p*V(.62, 1, 1) + V(0, -.020, 0) + (c*V(1, 0, 1) - p*V(1, 0, 1))*V(0, 0, .28) for p in copa(.226, .700, 1.0)]), np.array([V(p[0]*.10, c[1] + .172 + .02*(p[2] - c[2])/.14, c[2] + (p[2] - c[2])*.62) for p in copa(.226, .700, 1.0)])], lambda u, k, q, n: mz(S2, S1, lim_(.25 + .6*n[1])), 'Seda', tapas=(False, True), jit=.02)
    # la cinta que le tejió su señora
    B = lambda y, o: np.array([p + uni((p - c)*V(1, 0, 1))*o for p in copa(y, .990)])
    m.loft([B(.004, .002), B(.008, .014), B(.056, .013), B(.062, .001)], lambda u, k, q, n: (T1, W0, R1, W0)[(k//2) % 4]*(1.0 if k % 2 else .92), 'Pelo', tapas=(False, False), jit=.03)
    for y in (.010, .056): m.tubo(list(B(y, .014)) + [B(y, .014)[0]], [.0062]*(N_ + 1), T2, 'Pelo', n=4, tapas=(False, False))
    m.cart = []
    for i in range(6):          # los seis cartuchos: bronce atrás y veneno que brilla
        a = math.radians(-50 + 20*i); n = uni(V(math.sin(a)/SOM_X, 0, math.cos(a)/SOM_Z)); p = c + V(SOM_X*math.sin(a), 0, SOM_Z*math.cos(a)) + n*.024; m.en('Sombrero')
        m.loft([ovalo(p + Y*y, uni(cruz(Y, n)), n, r, r, n=9, p=2) for y, r in ((-.002, .0150), (.004, .0160), (.008, .0135), (.040, .0135), (.043, .0150), (.048, .0150))], lambda u, k, q, n_: O1 if u > .2 else O2, 'Metal', jit=.02); m.caja(p + Y*.030 - n*.004, uni(cruz(Y, n)), Y, n, (.0180, .0085, .0165), L1, 'Seda', b=.3)
        m.loft([ovalo(p + Y*y, uni(cruz(Y, n)), n, r, r, n=9, p=2) for y, r in ((.046, .0125), (.060, .0118), (.074, .0080), (.082, .0020))], V3, 'Seda', jit=.02); m.pieza(f'Cart{i}', p + Y*.062, 'Sombrero'); m.loft([ovalo(p + Y*y, uni(cruz(Y, n)), n, r, r, n=9, p=2) for y, r in ((.0465, .0142), (.060, .0136), (.076, .0092), (.086, .0020))], BLANCO, 'FxVeneno', jit=0, jit_p=0); m.cart.append(p + Y*.062)
    m.en('Sombrero')
    for a, y, r in ((math.radians(27), .132, .019), (math.radians(-17), .158, .016)):          # hoyos de bala, con el fieltro abierto
        n = uni(V(math.sin(a), .10, math.cos(a))); q = m.pegar(['Sombrero'], [c + V(0, y, 0) + n*.5], [-n], .6)[0]; p, n = q; m.gema(p + n*.001, n, r, .0015, NEGRO, 'Pelo', n=9, h2=.002); S_, N2 = marco(n, Y); [m.mechon(p + (S_*math.cos(g) + N2*math.sin(g))*r*.86, uni(S_*math.cos(g) + N2*math.sin(g) + n*.9), .012 + .005*(i % 2), .0072, .0035, S2, S0, arriba=n, perfil=CORTO) for i, g in enumerate(np.linspace(0, TAU, 9)[:-1])]
    # pluma de halcón a la izquierda
    b = c + V(-SOM_X*.96, .034, -.030); d = uni(V(-.30, 1, -.62)); m.pieza('Pluma', b, 'Sombrero'); fu = lambda u: b + d*.30*u + V(-.10, -.06, -.16)*u*u*.30
    for t, (co, cp) in enumerate(((W0, R1), (R1, R2))): m.mechon(b + V(0, 0, -.012*t), uni(d + V(0, 0, -.35*t)), .30 - .05*t, .034 - .006*t, .007, co, cp, arriba=uni(V(-1, 0, .25)), dobla=V(-.10, -.06, -.16), perfil=((0, .12), (.20, .72), (.55, 1.0), (.82, .78), (1, .05)), mat='Seda')
    m.tubo([fu(u) + V(-.006, 0, .002) for u in (0, .3, .6, .9)], [.0042, .0036, .0028, .0010], L2, 'Seda', n=5)
    # el barbijo que cuelga atrás, con su cuenta turquesa
    m.sombrero_c = c.copy()
def sombrerito(m):
    """Por si acaso: abajo lleva otro, igualito y chiquitito."""
    c = HC + V(0, .172, -.012); m.pieza('Sombrerito', c, 'Cabeza', escala=.002); el = lambda y, rx_, rz_, o=0: np.array([c + V(rx_*math.sin(a), y + o*abs(math.sin(a)), rz_*math.cos(a)) for a in (TAU*i/20 for i in range(20))])
    m.loft([el(-.012, .040, .040), el(-.006, .118, .108, .022), el(.004, .120, .110, .024), el(.004, .062, .058)], lambda u, k, q, n: mz(S3, S1, lim_(.5 + .5*n[1])), 'Seda', tapas=(True, False), jit=.02); m.loft([el(.0, .064, .060), el(.050, .062, .056), el(.076, .052, .046), el(.084, .030, .026), el(.074, .008, .020)], lambda u, k, q, n: mz(S2, S0, lim_(.5 + .5*n[1])), 'Seda', jit=.02); m.loft([el(.004, .066, .062), el(.006, .070, .066), el(.022, .069, .065), el(.024, .064, .060)], R1, 'Seda', tapas=(False, False))
    q = c + V(.026, .052, .056); m.gema(q, uni(V(.35, .1, 1)), .0095, .001, NEGRO, 'Pelo', n=8, h2=.002)          # y también tiene un hoyo

def agranda(m):
    hij = lambda n: [n] + [h for q in m.orden if m.piezas[q]['padre'] == n for h in hij(q)]; escalar(m, hij('Cabeza'), CAB_O, CAB_K); m.cabeza_c = cab(HC); m.boca = cab(m.boca); m.cart = [cab(p) for p in m.cart]; m.sombrero_c = cab(m.sombrero_c)


# ------------------------------------------------------------------------------ el poncho: tela sobre 16 columnas y 4 filas de huesos
PON_C, PON_R = 16, 4; PON_Z = .108
_PR = [(.948, .108, .120, .102, .948), (.900, .284, .190, .162, .932), (.796, .392, .216, .192, .842), (.678, .432, .226, .208, .765), (.560, .452, .234, .220, .684)]          # (y adelante y atrás, medio ancho, adelante, atrás, y en los costados)
def poncho_p(f, r):
    """Punto del poncho quieto: f = vuelta (0 adelante, positivo hacia +x), r = fila de 0 (cuello) a 4 (ruedo)."""
    i = min(int(r), 3); t = r - i; a, b = _PR[i], _PR[i + 1]; y, hx, zf, zb, ys = (a[k]*(1 - t) + b[k]*t for k in range(5)); s, c = math.sin(f), math.cos(f); k = abs(s)**1.6
    pico = .050*max(0, r - 1)/3*max(0, abs(c) - .80)/.20; return V(hx*s*(1 + .02*math.sin(5*f)*r/4), y*(1 - k) + ys*k - pico, PON_Z + (zf if c > 0 else zb)*c*(1 + .012*math.sin(6*f)*r/4))
def poncho_f(j): return TAU*j/PON_C
def poncho(m):
    """Poncho carmesí con guardas turquesa, crema y mostaza, tejido por su señora: el mismo dibujo en punto cruz, un corazón remendado y dos hoyos de bala."""
    m.pon = {}
    for c in range(PON_C):
        for r in range(1, PON_R + 1): m.pieza(f'Pon{c}_{r}', poncho_p(poncho_f(c), r), 'Pecho')
    m.pieza('Poncho', poncho_p(0, 0), 'Pecho'); NC, NF = 96, 25
    def nor(f, r): a = poncho_p(f + .02, r) - poncho_p(f - .02, r); b = poncho_p(f, min(4, r + .05)) - poncho_p(f, max(0, r - .05)); n = uni(cruz(b, a)); return n if np.dot(n, V(math.sin(f), .35, math.cos(f))) > 0 else -n
    def dib(i, j):
        z = (j + 6) % 12; q = abs(z - 6)          # q: 0..6, zigzag
        if i == 0: return W1
        if i == 1: return T2
        if i in (5, 6, 7): return T1 if q//2 == (i - 5) or q//2 == 3 - (i - 5) and False else (MO1 if (q + i) % 6 == 0 else R2)
        if i in (4, 8): return W0
        if i == 13: return MO1
        if i == 14: return W0
        if 15 <= i <= 19: k = abs(i - 17); return W0 if q + k == 3 else (R1 if q + k < 2 else (MO0 if q + k == 2 else (T1 if q < 5 else T2)))
        if i == 20: return W0
        if i == 21: return MO1
        return R1 if (i + j//3) % 2 else mz(R1, R2, .35)
    F = [TAU*j/NC for j in range(NC)]; Rr = np.linspace(0, 4, NF); N0 = {}
    G = [[poncho_p(f, r) + nor(f, r)*.010 for f in F] for r in Rr]; malla(m, G, lambda i, j, c, n: dib(i, j), 'Seda', cierra=True, hacia=lambda c: V(c[0], .10, c[2] - PON_Z), jit=.025); malla(m, [[poncho_p(f, r) + nor(f, r)*-.004 for f in F[::2]] for r in Rr[::3]], lambda i, j, c, n: mz(R3, R2, .4), 'Seda', cierra=True, hacia=lambda c: V(-c[0], -.10, PON_Z - c[2]))
    malla(m, [[poncho_p(f, 4) + nor(f, 4)*o for f in F] for o in (-.004, .010)], R3, 'Seda', cierra=True, hacia=lambda c: -Y); C = [poncho_p(f, 0) + V(0, .006, 0) for f in F[::4]]; m.tubo(C + [C[0]], [.0135]*(len(C) + 1), W0, 'Pelo', n=6, tapas=(False, False))
    for j in range(0, NC, 2): f = F[j] + .5*TAU/NC; p = poncho_p(f, 3.97); m.mechon(p + nor(f, 4)*.004, uni(V(.06*math.sin(f), -1, .06*math.cos(f))), .060 + .010*((j//2) % 3), .0105, .0060, (W0, T0, MO0)[(j//2) % 3], W1, arriba=nor(f, 4), perfil=((0, .55), (.7, 1.0), (1, .55)), mat='Seda', jit=.02)          # flecos
    def pesos(Q):
        nom = ['Pecho'] + [f'Pon{c}_{r}' for c in range(PON_C) for r in range(1, PON_R + 1)]; W = np.zeros((len(Q), len(nom))); su = lambda f: f*f*(3 - 2*f)
        fs = np.linspace(0, TAU, 193)[:-1]; rs = np.linspace(0, 4, 41); T = np.array([[poncho_p(f, r) for r in rs] for f in fs])
        for i, q in enumerate(Q):
            d = ((T - q)**2).sum(2); k = np.unravel_index(np.argmin(d), d.shape); f = fs[k[0]]; r = rs[k[1]]; r = max(r, 4.0) if q[1] < T[k[0], -1, 1] - .004 else r; cf = f/TAU*PON_C; c0 = int(cf) % PON_C; u = su(cf - int(cf)); r0 = min(int(r), 3); v = su(r - r0)
            for c, a in ((c0, 1 - u), ((c0 + 1) % PON_C, u)):
                for rr, b in ((r0, 1 - v), (r0 + 1, v)): W[i, 0 if rr == 0 else 1 + c*PON_R + rr - 1] += a*b
        return nom, W
    m.blandas['Poncho'] = pesos
    def pega(c, r): m.en(f'Pon{c}_{r}'); f = poncho_f(c); n = nor(f, r); return poncho_p(f, r) + n*.014, n, uni(cruz(Y, n))
    p, n, x = pega(14, 2); y = uni(cruz(n, x)); rodela(m, p + n*.004, n, .052, .015, 5, O1, arriba=-y); m.gema(p + n*.010, n, .017, .010, O2, 'Metal', n=10); [bola(m, p + n*.004 + (x*math.sin(a) - y*math.cos(a))*.050, .0072, O0, 'Metal', n=6) for a in (TAU*i/5 for i in range(5))]          # la estrella de sheriff, al revés
    p, n, x = pega(2, 3); y = uni(cruz(n, x)); corazon(m, p, n, .034, .007, ROSA1, arriba=y); [m.caja(p + x*a*.037 + y*(b*.032 + .001) - n*.0005, uni(-x*b + y*a), uni(x*a + y*b), n, (.0062, .0015, .0018), W0, 'Seda', b=.2, jit=0) for a, b in [(math.cos(g), math.sin(g)) for g in np.linspace(0, TAU, 11)[:-1]]]
    for c, r in ((15, 3), (4, 3)): p, n, x = pega(c, r); m.gema(p - n*.002, n, .0125, .001, R3, 'Pelo', n=8, h2=.001); m.gema(p - n*.0015, n, .0085, .001, NEGRO, 'Pelo', n=8, h2=.001)
def correaje(m):
    """Debajo: la canana cruzada con doce balas y el cinturón con hebilla de escorpión."""
    m.en('Torso'); O, D = [], []
    for t in np.linspace(0, 1, 15): x = -.150 + .330*t; y = .905 - .375*t; O.append(V(x, y, 1)); D.append(-Z)
    A = [q[0]*V(1, 1, 1) + uni(q[1]*V(1, .3, 1))*.012 for q in m.pegar(['Torso', 'Pecho'], O, D) if q]; m.tubo(A, [.030]*len(A), L1, 'Seda', n=6, arriba=Z, aplana=.34, jit=.03); w = uni(A[-1] - A[0])
    for i in range(1, len(A) - 1):
        n = uni(V(A[i][0]*1.5, 0, 1)); s = uni(cruz(n, w)); p = A[i] + n*.016; m.tubo([p - s*.028, p - s*.012, p + s*.016], [.0100, .0106, .0106], O1, 'Metal', n=7); m.mechon(p + s*.014, s, .020, .0098, .0098, A1, A0, arriba=n, perfil=((0, 1), (.5, .8), (1, 0)), mat='Metal')
    O = [V(s_, .9, z) for s_, z in ((-.140, .12), (-.120, .02))]; P = [A[0], V(-.150, .955, .150), V(-.150, .950, .060), V(-.120, .880, -.045), V(-.030, .760, -.095), V(.080, .640, -.100), V(.170, .560, -.040), A[-1]]; m.tubo(P, [.028]*len(P), L2, 'Seda', n=6, arriba=Y, aplana=.36)
    m.en('Pecho'); Q = m.pegar(['Torso'], [V(math.sin(a), .520, .06 + math.cos(a)) for a in np.linspace(-TAU/2, TAU/2, 33)], [-V(math.sin(a), 0, math.cos(a)) for a in np.linspace(-TAU/2, TAU/2, 33)], 1.5)
    filas = [[q[0]*V(1, 0, 1) + V(0, .520 + dy - .020*max(0, q[0][2]), 0) + uni(q[1]*V(1, 0, 1))*o for q in Q] for dy, o in ((.030, .004), (.026, .018), (-.026, .018), (-.030, .004))]; malla(m, filas, lambda i, j, c, n: L2 if i != 1 else mz(L2, L1, .7), 'Seda', hacia=lambda c: V(c[0], 0, c[2] - .06), jit=.02)
    c = V(0, .516, max(q[0][2] for q in Q) + .024); m.gema(c, Z, .062, .012, O2, 'Metal', n=16, aplana=.72); m.gema(c + Z*.004, Z, .054, .012, O1, 'Metal', n=16, aplana=.70); m.gema(c + Z*.016, Z, .017, .008, Q3, 'Seda', n=8, aplana=1.3)          # hebilla de escorpión
    for s in (1, -1): m.tubo([c + V(s*x, y, .018) for x, y in ((.010, .012), (.026, .022), (.032, .010))], [.0045, .0055, .0050], Q3, 'Seda', n=5); [m.tubo([c + V(s*x, y0 + dy, .017) for x, dy in ((.012, 0), (.024, -.004), (.030, -.012))], [.0022]*3, Q3, 'Seda', n=4) for y0 in (.004, -.004, -.012)]
    m.tubo([c + V(x, y, .019) for x, y in ((0, -.016), (.010, -.026), (.022, -.022), (.022, -.012))], [.0050, .0044, .0038, .0060], Q3, 'Seda', n=5)


# ------------------------------------------------------------------------------ la montura: es su propio caballo
MON = V(0, .585, -.215); RULO = V(0, .795, -.262); RULO_R = .160
def montura(m):
    f = m.f_lomo; m.pieza('Montura', MON, 'Lomo'); zs = np.linspace(-.015, -.430, 12); G = []
    for z in zs:
        w, a, y = f(z, 1)*1.10 + .010, f(z, 2)*1.12 + .010, f(z, 4); G.append([V(w*math.copysign(abs(math.sin(g))**.85, g), y + a*math.copysign(abs(math.cos(g))**.86, math.cos(g)), z) for g in np.linspace(-2.02, 2.02, 27)])
    def man(i, j, c, n): return (T1, W0, R1, MO1, R1, W0, T1)[min(6, abs(j - 13)//2)] if 0 < i < 10 else (W0 if (i + j) % 2 else R1)
    malla(m, G, man, 'Pelo', hacia=lambda c: c - V(0, .47, c[2]), jit=.04)          # la manta de ella, a rayas
    for g in (0, -1): malla(m, [G[g], [p*V(.95, 1, 1) - V(0, .012, 0) for p in G[g]]], R2, 'Pelo', hacia=lambda c, g=g: Z if g == 0 else -Z)
    for s in (0, 26): malla(m, [[q[s] for q in G], [q[s]*V(.94, 1, 1) for q in G]], W1, 'Pelo', hacia=lambda c: -Y); [m.mechon(G[i][s] + Y*.004, V(0, -1, .1*(i % 2)), .042, .013, .006, (W0, T1, R1)[i % 3], arriba=X, perfil=((0, .6), (.7, 1), (1, .5)), mat='Pelo') for i in range(12)]
    # el asiento de cuero
    top = lambda z: f(z, 4) + f(z, 2)*1.12 + .010; S_ = []
    for z, w, h, o in ((-.060, .050, .060, .030), (-.085, .095, .052, .020), (-.130, .135, .028, .006), (-.215, .150, .024, .000), (-.300, .145, .034, .004), (-.350, .120, .062, .018), (-.376, .070, .078, .034)): S_.append(np.array([V(w*x, top(z) - .040*x*x*(w/.15) + (h if y > 0 else -.012)*1 + o*0, z) for x, y in ((-1, -1), (-1, 1), (-.75, 1.0), (-.38, 1), (0, 1), (.38, 1), (.75, 1), (1, 1), (1, -1), (0, -1))]))
    m.loft(S_, lambda u, k, c, n: mz(L2, L0, lim_(.35 + .6*n[1])), 'Seda', jit=.03); m.tubo([p + Y*.002 for p in (S_[-1][i] for i in range(1, 8))], [.012]*7, L2, 'Seda', n=6)
    b = V(0, top(-.062) + .055, -.066); m.tubo([b - Y*.03, b + Y*.030, b + V(0, .052, .014)], [.022, .017, .015], L2, 'Seda', n=8); m.gema(b + V(0, .058, .018), uni(V(0, 1, .35)), .030, .012, O1, 'Metal', n=12)          # el pomo
    for s in (1, -1):          # faldones, estribos sin nadie y cincha
        P = [G[i][13 + s*8]*V(1.05, 1, 1) for i in range(3, 9)]; Q_ = [G[i][13 + s*3]*V(1, 1.012, 1) for i in range(3, 9)]; malla(m, [[a*(1 - t) + q*t + V(s*.012, .008, 0) for a, q in zip(Q_, P)] for t in np.linspace(0, 1, 5)], lambda i, j, c, n: L1 if (i + j) % 5 else L0, 'Seda', hacia=lambda c, s=s: V(s, .5, 0))
        c = V(s*.248, .405, -.215); m.pieza('Estribo' + ('D' if s > 0 else 'I'), c + Y*.080, 'Montura'); m.tubo([c + Y*.080, c + Y*.030], [.010, .010], L2, 'Seda', n=5, aplana=.5); aro(m, c, X, .030, .0062, A1, 'Metal', n=14, n2=5); m.caja(c - Y*.026, X, Y, Z, (.016, .005, .026), L3, 'Seda', b=.3); m.en('Montura')
    # rollo de frazada con dos correas
    c = V(0, .648, -.432); m.pieza('Rollo', c, 'Lomo'); m.loft([ovalo(c + X*x, Z, Y, r, r, n=12, p=2) for x, r in ((-.190, .030), (-.184, .046), (-.090, .052), (0, .053), (.090, .052), (.184, .046), (.190, .030))], lambda u, k, q, n: (T1, W0, T2, W0, R1)[int(u*17) % 5], 'Pelo', jit=.03)
    for s in (1, -1): m.tubo([c + V(s*.191, .040*math.cos(a)*(1 - a/16), .040*math.sin(a)*(1 - a/16)) for a in np.linspace(0, 12, 26)], [.0044]*26, W1, 'Pelo', n=4, jit=0); aro(m, c + X*s*.085, X, .056, .0085, L2, 'Seda', n=16, n2=5); m.caja(c + V(s*.085, .034, .052), X, uni(V(0, 1, -.6)), uni(V(0, .6, 1)), (.013, .012, .005), O1, 'Metal', b=.3)
def bultos(m):
    """Alforjas distintas: a la izquierda la dinamita y el lazo; a la derecha la funda de La Señora y la cantimplora."""
    c = V(-.262, .470, -.360); m.pieza('AlforjaI', c + Y*.085, 'Lomo'); n = uni(V(-1, .12, 0)); m.loft([biselada(c + Y*y + n*o, Z, n, w, g, .35) for y, w, g, o in ((-.085, .066, .026, 0), (-.070, .084, .040, .004), (.030, .088, .042, .004), (.070, .082, .036, 0))], lambda u, k, q, nn: mz(L3, L1, lim_(.5 + .5*nn[1] - .35*nn[0])), 'Seda', jit=.03)
    malla(m, [[c + Z*z + V(-.012, .078, 0) + n*o - Y*y for z in np.linspace(-.090, .090, 9)] for y, o in ((-.006, .0), (.000, .030), (.030, .046), (.070, .048), (.098, .046))], lambda i, j, q, nn: L0 if j in (0, 7) else L1, 'Seda', hacia=lambda q: -X + Y*.3); m.caja(c + n*.053 - Y*.018, Z, Y, n, (.014, .016, .006), O1, 'Metal', b=.3); cifra(m, 'X', c + n*.046 - Y*.052, -Z*-1, Y, .034, .0036, W0, 'Seda')
    m.dina = []
    for i, (z, h, x) in enumerate(((-.046, .052, 0), (.002, .072, -.010), (.046, .046, .004))):          # tres cartuchos de dinamita
        p = c + V(x, .066, z); d = uni(V(-.10 + .06*i, 1, .14*(i - 1))); m.pieza(f'Dina{i}', p, 'AlforjaI'); dinamita(m, p, d, h + .045); m.dina.append((p, d))
    m.pieza('Lazo', V(-.222, .560, -.085), 'Montura'); c = V(-.236, .505, -.085); [aro(m, c + V(-.007*i, .002*i, .004*(i % 2)), uni(V(1, .06*i, .05*(i - 2))), .062 + .004*(i % 3), .0072, MO1 if i % 2 else MO0, 'Seda', n=20, n2=5) for i in range(5)]; m.caja(c + V(-.012, .060, 0), X, Y, Z, (.030, .014, .010), L2, 'Seda', b=.3)
    # la funda, larga, al costado derecho: queda a mano
    a, b = V(.236, .735, -.060), V(.262, .520, -.430); d = uni(b - a); n = uni(V(1, .22, 0) - d*np.dot(V(1, .22, 0), d)); s_ = uni(cruz(n, d)); m.pieza('Funda', a, 'Lomo'); m.funda = (a, d, n); L_ = np.linalg.norm(b - a)
    m.loft([biselada(a + d*L_*t, s_, n, w, g, .4) for t, w, g in ((.0, .072, .040), (.05, .078, .044), (.30, .066, .040), (.85, .046, .034), (.97, .044, .032), (1.0, .034, .024))], lambda u, k, q, nn: O2 if u > .93 else (L3 if u < .05 else mz(L3, L1, lim_(.5 + .5*nn[1] + .3*nn[0]))), 'Seda', jit=.03); corazon(m, a + d*L_*.30 + n*.041, n, .034, .009, R1, arriba=-d)
    for t in (.10, .62): m.tubo([a + d*L_*t + (s_*math.cos(g)*.070*(1 - .35*t) + n*math.sin(g)*.046) for g in np.linspace(0, TAU, 13)], [.0066]*13, L0, 'Seda', n=5, tapas=(False, False))
    for i in range(7): m.mechon(a + d*L_*(.18 + .10*i) - s_*(.064 - .004*i), uni(-Y + V(.25, 0, 0)), .060, .0085, .004, L1, L0, arriba=n, perfil=((0, .7), (.6, 1), (1, .3)), mat='Seda')
    c = V(.286, .425, -.350); m.pieza('Cantimplora', c + V(-.03, .100, 0), 'Lomo'); n = uni(V(1, .10, .05)); m.gema(c, n, .062, .034, A2, 'Metal', n=16, h2=.030); aro(m, c, n, .058, .0085, R1, 'Seda', n=18, n2=5); rodela(m, c + n*.024, n, .026, .012, 5, O1); m.tubo([c + Y*.056, c + Y*.074], [.014, .012], A1, 'Metal', n=8); m.gema(c + Y*.080, Y, .015, .008, L2, 'Seda', n=8); m.tubo([c + V(0, .050, .030), c + V(-.030, .100, .012), c + V(-.030, .100, -.012), c + V(0, .050, -.030)], [.0055]*4, L2, 'Seda', n=4)
def dinamita(m, p, d, h, r=.0185):
    S, N = marco(d, Y); m.loft([ovalo(p + d*z, S, N, q, q, n=9, p=2) for z, q in ((-.02, r*.9), (0, r), (h, r), (h + .005, r*.72))], lambda u, k, c, n: R1 if .15 < u < .90 else R0, 'Seda', jit=.03); aro(m, p + d*h*.55, d, r*1.04, .0042, W0, 'Seda', n=12, n2=4); m.tubo([p + d*h, p + d*(h + .018) + S*.004, p + d*(h + .030) + S*.014, p + d*(h + .034) + S*.026], [.0034]*4, W1, 'Seda', n=4)


# ------------------------------------------------------------------------------ La Señora
ARMA = V(1.1, .5, .6); BOCA_A = V(0, .152, .520); GAT = V(0, .092, .082)          # se modela aparte (el actor la lleva a la mano); adelante = +z, la mano la toma en su centro
def arma(m):
    """Revólver enorme: cachas de nácar con un corazón, armazón pavonado con filetes de oro, tambor de seis y un cañón que parece chimenea."""
    o = ARMA; m.pieza('Arma', o, RAIZ_P); q = lambda x, y, z: o + V(x, y, z)
    m.loft([ovalo(q(0, y, z), X, uni(V(0, .30, 1)), w, f, f, n=10, p=2.4) for y, z, w, f in ((-.128, -.062, .022, .026), (-.118, -.060, .030, .036), (-.080, -.038, .029, .034), (-.030, -.012, .026, .030), (.020, .000, .026, .031), (.062, .000, .027, .036), (.090, .002, .024, .034))], lambda u, k, c, n: O1 if u < .12 or u > .84 else mz(PE2, PE0, lim_(.45 + .5*n[1] + .25*abs(n[0]))), 'Seda', jit=.02)
    for s in (1, -1): corazon(m, q(s*.029, -.052, -.024), X*s, .023, .006, R1, arriba=uni(V(0, 1, .35))); m.gema(q(s*.029, .034, .000), X*s, .0085, .004, O0, 'Metal', n=7)
    aro(m, q(0, -.137, -.064), X, .013, .004, O1, 'Metal', n=12, n2=5)
    m.loft([biselada(q(0, y, z), X, Y, w, h, .35) for z, y, w, h in ((-.046, .126, .018, .026), (-.034, .130, .027, .046), (.020, .134, .030, .056), (.034, .136, .032, .058))], lambda u, k, c, n: mz(A3, A1, lim_(.45 + .55*n[1])), 'Metal', jit=.02); m.caja(q(0, .068, .092), X, Y, Z, (.021, .011, .078), A2, 'Metal', b=.3); m.caja(q(0, .206, .090), X, Y, Z, (.013, .009, .100), A2, 'Metal', b=.3); m.caja(q(0, .137, .176), X, Y, Z, (.030, .056, .014), A2, 'Metal', b=.3)
    m.tubo([q(0, y, z) for y, z in ((.060, .036), (.026, .046), (.014, .080), (.024, .114), (.060, .126))], [.0068]*5, O1, 'Metal', n=6, arriba=X); m.tubo([q(0, .062, .070), q(0, .042, .078), q(0, .028, .072)], [.0072, .0060, .0040], O0, 'Metal', n=5, arriba=X)          # guardamonte y gatillo
    m.loft([ovalo(q(0, .152, z), X, Y, r, r, n=12, p=2.6) for z, r in ((.186, .034), (.196, .040), (.214, .040), (.220, .033), (.440, .030), (.452, .031), (.458, .039), (.500, .041), (.512, .036))], lambda u, k, c, n: O1 if .10 < u < .34 or .72 < u < .93 else mz(A3, A0, lim_(.40 + .55*n[1])), 'Metal', jit=.02); m.loft([ovalo(q(0, .152, z), X, Y, r, r, n=12, p=2.2) for z, r in ((.512, .030), (.500, .027), (.470, .025))], NEGRO, 'Seda', tapas=(False, True), hueco=True)
    m.loft([ovalo(q(0, .103, z), X, Y, r, r, n=8, p=2) for z, r in ((.186, .012), (.192, .015), (.400, .014), (.408, .010))], A2, 'Metal'); m.mechon(q(0, .186, .486), Y, .030, .006, .014, O0, O1, arriba=Z, perfil=((0, 1), (.6, .9), (1, .3)), mat='Metal')
    for s in (1, -1):          # grabado: una cola que se enrosca a lo largo del cañón
        m.tubo([q(s*(.0315 + .002), .152 + .014*math.sin(t*7.5), .235 + .195*t) for t in np.linspace(0, 1, 15)], [.0030]*14 + [.0006], O0, 'Metal', n=4, jit=0)
    c = q(0, .137, .104); m.pieza('Tambor', c, 'Arma'); H = []
    for z, k in ((-.058, .90), (-.050, 1.0), (.0, 1.0), (.050, 1.0), (.060, .86)): H.append(np.array([c + V((.0560*k - (.0075 if abs(z) < .055 and z > -.04 else .002)*max(0, math.cos(6*a))**2)*math.sin(a), (.0560*k - (.0075 if abs(z) < .055 and z > -.04 else .002)*max(0, math.cos(6*a))**2)*math.cos(a), z) for a in (TAU*(i + .5)/36 for i in range(36))]))
    m.loft(H, lambda u, k, cc, n: O1 if u < .20 else mz(A2, A0, lim_(.40 + .5*n[1])), 'Metal', jit=.02)
    for i in range(6): a = TAU*(i + .5)/6; p = c + V(.034*math.sin(a), .034*math.cos(a), -.058); m.en('Tambor'); m.gema(p, -Z, .0150, .004, O2, 'Metal', n=10); m.pieza(f'Bala{i}', p, 'Tambor'); m.gema(p - Z*.0035, -Z, .0118, .003, BLANCO, 'FxVeneno', n=10, h2=.001)
    b = q(0, .166, -.044); m.pieza('Martillo', b, 'Arma'); m.tubo([b, b + V(0, .026, -.012), b + V(0, .044, -.030)], [.0130, .0110, .0075], O1, 'Metal', n=6, arriba=X, aplana=.8); m.caja(b + V(0, .046, -.038), X, uni(V(0, 1, .4)), uni(V(0, -.4, 1)), (.014, .004, .012), O0, 'Metal', b=.3)
    m.tubo([q(0, .137, -.064) + V(0, 0, 0)], [.001], O1) if False else None


# ------------------------------------------------------------------------------ Rulo, la planta rodadora que se cree perro
def rulo(m):
    c, R = RULO, RULO_R; m.pieza('Rulo', c, RAIZ_P); az = m.az; bola(m, c, R*.70, K3, 'Pelo', n=12, jit=.10)
    for i in range(92):          # ramitas curvas que envuelven la bola
        e = uni(V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1))); S, N = marco(e, Y); a0, an = az.uniform(0, TAU), az.uniform(1.3, 2.6); r = R*az.uniform(.80, 1.0); al = az.uniform(-.45, .45); P = []
        for u in np.linspace(0, 1, 8): a = a0 + an*u; P.append(c + (uni(S*math.cos(a) + N*math.sin(a) + e*al*(1 - u*.6)))*r*(1 + .05*math.sin(u*9 + i)))
        if any(p[2] - c[2] > R*.58 and abs(p[0]) < R*.62 and p[1] - c[1] > -R*.50 and p[1] - c[1] < R*.42 for p in P): continue          # deja libre la cara
        g = az.uniform(.0042, .0072); m.tubo(P, [g*.6] + [g]*5 + [g*.8, g*.2], [(K0, K1), (K1, K2), (K2, K1), (K1, K0)][i % 4], 'Pelo', n=4, jit=.05)
    for i in range(34):          # puntas sueltas
        e = uni(V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1)))
        if e[2] > .55 and abs(e[0]) < .7 and -.6 < e[1] < .55: continue
        t = uni(cruz(e, uni(V(az.gauss(0, 1), az.gauss(0, 1), .3)))); m.mechon(c + e*R*.86, uni(e*.75 + t*.8), R*az.uniform(.30, .52), .0050, .0042, K2 if i % 2 else K1, K0, arriba=e, dobla=t*.5, perfil=((0, 1), (.6, .7), (1, 0)), mat='Pelo')
    # hocico de ramitas claras, nariz y cara
    q = lambda x, y, z: c + V(x, y, z)*R; bola(m, q(0, -.06, .52), (R*.60, R*.52, R*.44), lambda u, k, cc, n: mz(K2, K1, lim_(.4 + .5*n[1])), n=14, eje=Y, jit=.05); m.loft([ovalo(q(0, y, z), X, Y, w*R, h*R, h*R, n=12, p=2.2) for z, y, w, h in ((.80, -.16, .34, .26), (.98, -.18, .30, .22), (1.10, -.18, .22, .16), (1.15, -.17, .10, .08))], lambda u, k, cc, n: mz(K1, K0, lim_(.4 + .6*n[1])), 'Pelo', jit=.03); m.gema(q(0, -.04, 1.13), uni(V(0, .35, 1)), .15*R, .08*R, NEGRO, 'Seda', n=10, aplana=.75); m.gema(q(-.04, .02, 1.20), uni(V(0, .5, 1)), .035*R, .01*R, BLANCO, 'Brillo', n=6)
    m.pieza('RuloAbre', q(0, .20, .80), 'Rulo')
    for s in (1, -1): p = q(s*.30, .24, .86); e = uni(V(s*.35, .10, 1)); m.gema(p, e, .225*R, .10*R, BLANCO, 'Pelo', n=14, h2=.10*R, aplana=1.12); g = p + (e*.095 + V(-s*.02, -.02, 0))*R; m.gema(g, e, .150*R, .035*R, NEGRO, 'Seda', n=12, h2=.02*R, aplana=1.1); m.gema(g + (e*.04 + V(-.045, .06, 0))*R, e, .052*R, .012*R, BLANCO, 'Brillo', n=7); m.gema(g + (e*.04 + V(.05, -.055, 0))*R, e, .024*R, .010*R, BLANCO, 'Brillo', n=5)
    for n0, f in (('RuloCierra', -1), ('RuloRisa', 1)):
        m.pieza(n0, q(0, .20, .80), 'Rulo', escala=.002)
        for s in (1, -1): p = q(s*.30, .22, .96); m.tubo([p + V(x, f*.10*(1 - (x/.20)**2) - f*.03, -.30*s*x)*R for x in np.linspace(-.20, .20, 9)], [.014*R, .034*R] + [.042*R]*5 + [.034*R, .014*R], NEGRO, n=5)
    for l, s in (('D', 1), ('I', -1)):          # cejas y orejas de ramas con hojitas
        m.pieza('RuloCe' + l, q(s*.30, .52, .90), 'Rulo'); m.tubo([q(s*.12, .50, .96), q(s*.28, .56, .95), q(s*.46, .50, .86)], [.030*R, .046*R, .016*R], K3, n=5)
        b = q(s*.52, .66, .28); m.pieza('RuloOr' + l, b, 'Rulo'); d = uni(V(s*.75, .55 if s > 0 else .95, .05)); m.mechon(b - d*.02, d, R*.62, R*.17, R*.07, K2, K1, arriba=Z, dobla=V(s*.10, -.60 if s > 0 else -.20, .10), perfil=((0, .6), (.35, 1), (.75, .75), (1, .05))); m.mechon(b + d*R*.12 + Z*R*.05, d, R*.40, R*.09, R*.03, K1, K0, arriba=Z, dobla=V(s*.10, -.60 if s > 0 else -.20, .10)); m.mechon(b + d*R*.30, uni(d + V(0, .6, -.2)), R*.26, R*.09, R*.025, E1, E0, arriba=Z, mat='Seda')
    m.pieza('RuloBoca', q(0, -.34, .96), 'Rulo'); m.gema(q(0, -.36, .94), uni(V(0, -.45, 1)), .17*R, .05*R, BOCA2, 'Pelo', n=12, h2=.03*R, aplana=.60); m.pieza('RuloLengua', q(0, -.38, .98), 'RuloBoca'); m.mechon(q(.03, -.37, .98), uni(V(.10, -.72, .60)), R*.42, R*.105, R*.035, LENGUA, ROSA0, arriba=uni(V(0, .5, 1)), dobla=V(0, -.5, -.1), perfil=((0, .8), (.6, 1.05), (.88, .85), (1, .35)), mat='Seda')
    b = q(0, .30, -.92); m.pieza('RuloCola', b, 'Rulo'); P = [b, b + V(0, .24, -.24)*R, b + V(.05, .56, -.30)*R, b + V(.12, .84, -.18)*R]; m.tubo(P, [.060*R, .054*R, .044*R, .020*R], [K2, K1], n=6)
    for s, t in ((1, 1.0), (-1, .72)): p = P[2]*(1 - t) + P[3]*t; m.mechon(p, uni(V(s*.8, .7, -.1)), R*.40, R*.15, R*.03, E1, E0, arriba=-Z, mat='Seda', perfil=((0, .3), (.45, 1), (1, .05)))
    # pañuelo rojo con su chapa de ayudante
    A = np.linspace(0, TAU, 25); m.tubo([c + V(.70*math.sin(a), -.58 - .10*math.cos(a), .10 + .70*math.cos(a))*R for a in A], [.105*R]*25, lambda u, k, cc, n: R1 if int(u*24) % 3 else W0, 'Seda', n=6, tapas=(False, False)); m.mechon(q(0, -.62, .82), uni(V(0, -1, .15)), R*.46, R*.34, R*.05, R1, R2, arriba=Z, perfil=((0, 1), (.5, .62), (1, .03)), mat='Seda'); rodela(m, q(0, -.72, .93), uni(V(0, -.1, 1)), R*.17, R*.05, 5, O1)

# ------------------------------------------------------------------------------ lo que saca de los bolsillos: escondido hasta que toca
RELOJ = V(1.1, .5, .1); CARTEL = V(1.1, .6, -.5); ARMON = V(1.1, .5, 1.0)
def bolsillos(m):
    # el reloj con el retrato de ella: al abrirlo suena la canción de cuna
    c = RELOJ; m.pieza('Reloj', c, RAIZ_P, escala=.002); m.gema(c, Z, .082, .016, O1, 'Metal', n=20, h2=.022); aro(m, c + Z*.006, Z, .078, .0095, O0, 'Metal', n=22, n2=6); m.gema(c + Z*.010, Z, .066, .006, W0, 'Seda', n=20, h2=.002); m.tubo([c + Y*.082, c + Y*.100], [.013, .015], O1, 'Metal', n=8); aro(m, c + Y*.120, Z, .020, .0050, O1, 'Metal', n=14, n2=5)
    for i in range(12): a = TAU*i/12; m.caja(c + V(.054*math.sin(a), .054*math.cos(a), .0165), uni(V(math.cos(a), -math.sin(a), 0)), uni(V(math.sin(a), math.cos(a), 0)), Z, (.0022, .0075 if i % 3 == 0 else .0045, .001), B2, 'Seda', b=.2, jit=0)
    m.pieza('AgujaM', c + Z*.018, 'Reloj'); m.mechon(c + Z*.018, Y, .050, .0050, .0020, Q3, Q3, arriba=Z, mat='Seda'); m.pieza('AgujaH', c + Z*.020, 'Reloj'); m.mechon(c + Z*.020, X, .034, .0065, .0020, R1, R1, arriba=Z, mat='Seda'); m.gema(c + Z*.021, Z, .0060, .003, O0, 'Metal', n=8)
    P = [c + V(0, .138, 0)]; [P.append(P[-1] + V(.018*(-1)**i*.6, .020, 0)) for i in range(6)]; [aro(m, p, uni(V(1, 0, 1)) if i % 2 else uni(V(1, 0, -1)), .0115, .0032, O1, 'Metal', n=10, n2=4) for i, p in enumerate(P)]
    b = c + V(-.082, 0, .006); m.pieza('RelojTapa', b, 'Reloj'); o = c; m.gema(o + Z*.010, Z, .080, .014, O1, 'Metal', n=20, h2=.004); m.gema(o + Z*.020, Z, .040, .008, O0, 'Metal', n=5)          # cerrada: tapa con estrella; adentro va el retrato
    f = lambda x, y, z=0.0: o + V(-x, y, .0055 - z); m.gema(o + Z*.0065, -Z, .066, .002, mz(ROSA0, W0, .5), 'Seda', n=18, h2=.0); m.gema(f(0, .004, .002), -Z, .034, .004, H_MOR, 'Seda', n=14); m.gema(f(0, -.004, .005), -Z, .029, .003, C0, 'Seda', n=14)
    for s in (1, -1): m.gema(f(s*.011, -.002, .008), -Z, .0090, .002, BLANCO, 'Seda', n=9); m.gema(f(s*.011, -.003, .010), -Z, .0055, .001, E1, 'Seda', n=8); m.mechon(f(s*.004, .034, .006), uni(V(-s, .7, 0)), .026, .011, .003, T1, T0, arriba=-Z, mat='Seda')
    m.tubo([f(.012*math.sin(a), -.016 - .004*math.cos(a), .009) for a in np.linspace(-1.2, 1.2, 7)], [.0016]*7, BOCA2, 'Seda', n=4); m.tubo([f(.034*math.cos(a), .008 + .026*math.sin(a), .006) for a in np.linspace(.2, math.pi - .2, 11)], [.0052]*11, T1, 'Seda', n=5)
    for i in range(7): a = math.radians(-66 + 22*i); p = f(.054*math.sin(a), -.054*math.cos(a), .003); m.gema(p, -Z, .0105, .003, mz(C0, MO0, .5), 'Seda', n=9); [m.gema(p + V(s*.0035, .001, -.003), -Z, .0018, .001, NEGRO, 'Seda', n=5) for s in (1, -1)]          # los siete, en ronda
    # el cartel de SE BUSCA: vale un peso
    c = CARTEL; m.pieza('Cartel', c, RAIZ_P, escala=.002); W_, H_ = .200, .265; G = [[c + V(x*W_, y*H_, .010*math.sin(x*3 + y*2) - .02*max(0, abs(x) - .8)) for x in np.linspace(-1, 1, 9)] for y in np.linspace(1, -1, 11)]; [malla(m, G, C_, 'Seda', hacia=lambda q, s=s: Z*s, jit=.03) for s, C_ in ((1, mz(S1, MO0, .25)), (-1, S2))]
    palabra(m, 'SE', c + V(0, .205, .016), X, Y, .072, .0075, Q3); palabra(m, 'BUSCA', c + V(0, .115, .016), X, Y, .078, .0080, Q3)
    p = c + V(0, -.020, .014); m.gema(p + Y*-.020, Z, .058, .006, C1, 'Seda', n=14); m.gema(p + Y*.028, Z, .098, .008, S3, 'Seda', n=16, aplana=.18); m.gema(p + V(0, .052, .002), Z, .048, .008, S3, 'Seda', n=10, aplana=.75)
    for s in (1, -1): m.mechon(p + V(0, -.036, .008), uni(V(s, .10, 0)), .062, .016, .004, B2, B2, arriba=Z, dobla=V(0, .35, 0), mat='Seda'); m.gema(p + V(s*.022, -.006, .007), Z, .008, .002, NEGRO, 'Seda', n=8); m.caja(p + V(s*.022, .010, .008), uni(V(1, -s*.35, 0)), uni(V(s*.35, 1, 0)), Z, (.017, .0045, .002), B2, 'Seda', b=.3)
    palabra(m, '$1', c + V(-.115, -.185, .016), X, Y, .092, .0095, R1, sep=.75)
    for i in range(3): p = c + V(-.012 + .074*i, -.185, .014); m.pieza(f'Cero{i}', p, 'Cartel', escala=.002); m.gema(p, Z, .031, .002, NEGRO, 'Pelo', n=11); [m.mechon(p + V(math.cos(g), math.sin(g), 0)*.029, uni(V(math.cos(g), math.sin(g), .7)), .016, .008, .003, S3, S1, arriba=Z, perfil=CORTO, mat='Seda') for g in np.linspace(0, TAU, 9)[:-1]]
    # la armónica
    c = ARMON; m.pieza('Armonica', c, RAIZ_P, escala=.002); m.caja(c, X, Y, Z, (.086, .020, .026), A1, 'Metal', b=.3); m.caja(c - Z*.012, X, Y, Z, (.080, .011, .020), R2, 'Seda', b=.2); [m.caja(c + V(-.063 + .018*i, 0, -.032), X, Y, Z, (.0055, .0060, .002), NEGRO, 'Seda', b=.2, jit=0) for i in range(8)]; [m.caja(c + V(s*.080, 0, 0), X, Y, Z, (.010, .023, .029), O1, 'Metal', b=.3) for s in (1, -1)]
    # la flor del séptimo tiro: sale del cañón de la cola
    g, d, n_ = m.piezas['Aguijon']['pivote'], TEL_D, m.telson_n; b = g + d*.262; m.pieza('Flor', b, 'Aguijon', escala=.002); m.tubo([b, b + d*.07 + n_*.008, b + d*.13], [.0070, .0062, .0060], E1, 'Seda', n=6); p = b + d*.140
    m.mechon(b + d*.06, uni(d + X*1.0), .060, .018, .004, E1, E0, arriba=n_, mat='Seda'); m.mechon(b + d*.08, uni(d - X*1.0), .054, .017, .004, E1, E0, arriba=n_, mat='Seda'); [m.mechon(p, uni((X*math.cos(a) + n_*math.sin(a)) + d*.45), .078, .030, .008, ROSA2, ROSA0, arriba=d, dobla=d*-.25, perfil=((0, .3), (.55, 1), (.85, .8), (1, .2)), mat='Seda') for a in (TAU*i/7 for i in range(7))]; m.gema(p + d*.012, d, .026, .016, MO0, 'Seda', n=10)


# ------------------------------------------------------------------------------ los cantos se le encienden cuando se enoja de verdad
H_MOR = rgb('#7d2f66')
def luces(m):
    def hebra(nm, padre, L, g=.0065): m.pieza(nm, m.piezas[padre]['pivote'], padre, escala=.002); [m.tubo(P, [g*.4] + [g]*(len(P) - 2) + [g*.4], BLANCO, 'FxBrasa', n=4, jit=0, jit_p=0) for P in L]
    fuera = lambda P, c, o=.006: [p + uni((p - c)*V(1, 1, 0))*o for p in P]
    hebra('LuzLomo', 'Lomo', [fuera(P, V(0, .47, 0)) for i, P in enumerate(m.luz_lomo) if i in (0, 5, 6)]); hebra('LuzTorso', 'Torso', [[p + uni((p - V(0, 0, .08))*V(1, 0, 1))*.006 for p in P] for P in m.luz_torso])
    for i, (c, e, r, n_) in enumerate(m.luz_cola): m.pieza(f'LuzCola{i}', c, f'Cola{i}', escala=.002); aro(m, c, e, r, .0065, BLANCO, 'FxBrasa', n=16, n2=4, arriba=n_)
    for l in 'DI': A, B = m.luz_pinza[l]; hebra('LuzPinza' + l, 'Pinza' + l, [[p + Y*.004 for p in A]], .0075); hebra('LuzDedo' + l, 'Dedo' + l, [[p + Y*.004 for p in B]], .0065)
    m.luces = [n for n in m.orden if n.startswith('Luz') and n != 'LuzTelson']


SIN = ('Brillo', 'FxSol', 'FxBrasa', 'FxRojo', 'FxVeneno', 'FxLuna', 'FxRosa', 'Sombra')
OCULTOS = ('Risa', 'Equis', 'Mareo', 'BocaM', 'BocaO', 'BocaA', 'Luz', 'Sombrerito', 'Reloj', 'AgujaM', 'AgujaH', 'Cartel', 'Cero', 'Armonica', 'Flor')
def construir(con_clips=True, solo=None, fx=True, procesos=4):
    m = Figura(NOMBRE, 31); materiales(m); m.pieza(RAIZ_P, (0, 0, 0)); lomo(m); torso(m); cola(m); patas(m); brazos(m); cabeza(m); bigote(m); ojos(m); sombrero(m); sombrerito(m); agranda(m); correaje(m); poncho(m); montura(m); bultos(m); arma(m); rulo(m); bolsillos(m); luces(m)
    if fx: import pistolero_efectos as F; F.efectos(m)
    luz = dict(sin_mats=SIN, minimo=.50, gama=.80, tinte=(1.0, .92, .90)); todo = set(m.orden); ap = [n for n in m.orden if n.startswith(('Fx',) + OCULTOS)]; gr = lambda *k: [n for n in m.orden if n.startswith(k)]
    Po, Ar, Ru, Bo, So = gr('Pon'), gr('Arma', 'Tambor', 'Bala', 'Martillo'), gr('Rulo'), gr('Pantu', 'Esp'), gr('Sombrero', 'Cart', 'Pluma'); So = [n for n in So if not n.startswith('Cartel')]; Ar = [n for n in Ar if n != 'Armonica']
    m.hornear_luz(sin_piezas=set(ap + Po + Ar + Ru + Bo + So), dist=.30, **luz)
    for g, d in ((Po, .06), (Ar, .08), (Ru, .07), (Bo, .10), (So, .12), (gr('Reloj', 'Aguja', 'Cartel', 'Armonica', 'Sombrerito'), .06)): m.hornear_luz(sin_piezas=todo - set(g), dist=d, suelo=-1e9, **luz)
    if con_clips: import pistolero_ataques as A; A.animar(m, solo, procesos)
    else:
        ab = {n + l: dict(r=eje_giro(m.ojo[l]['S'], -math.radians(a))) for l in 'DI' for n, a in (('Parpado', 12), ('Bajo', -40))}; ab['Sombrero'] = dict(r=rx(math.radians(-6))); ab['Arma'] = dict(t=V(-.1, -.02, .1) - 0*ARMA); m.clip('Reposo', .1, lambda t: {'Cuerpo': dict(t=V(0, 3e-5, 0)), **ab})
    return m
def guardar(m, ruta): os.makedirs(os.path.dirname(ruta) or '.', exist_ok=True); return m.escribir(ruta, piel=True, sueltas=[n for n in m.orden if n.startswith('Fx')])

if __name__ == '__main__':
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/pistolero/Escorpion_pistolero.glb'); quieto = len(sys.argv) > 2 and sys.argv[2] == '--quieto'
    m = construir(not quieto, None if quieto or len(sys.argv) <= 2 else set(sys.argv[2].split(',')), fx=not quieto); print(guardar(m, ruta), ruta, len(m.orden), 'piezas')
