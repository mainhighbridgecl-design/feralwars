"""Búho Hechicero (108 de la lista): el primer élite, un gato y medio de alto, modelado desde cero con caras biseladas (prismas.py).

Un mago viejo que estudia de noche. El sombrero lleva cinco velas encendidas, la barba y las cejas son plumas, y el bastón es una pluma
gigante de escribir con la que dibuja los hechizos. Las alas son su capa: por fuera, plumas de búho; por dentro, la noche entera, con
estrellas y una fase de la luna en cada pluma larga. Lo siguen tres libros vivos: un grimorio con dientes, un atlas y un librito torpe.

El molde (la postura en que se modela) es con las alas abiertas de frente: ahí se ve la noche y es fácil revisar cada pluma.

  python3 herramientas/buho_hechicero.py [salida.glb] [--quieto] [--solo=Clip,...]

--quieto: solo el modelo. Las animaciones están en buho_hechicero_clips.py. Mira hacia +Z; +X es la mano del bastón (D).
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from raton_ladron import bola, escalar, aro, disco, tela, costura, nube, estrella
from pano import Pano, elipsoide, capsula

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
NOMBRE = 'Buho_Hechicero'
ESCALA = 1.10                                                  # 2,5 hasta el doblez del sombrero -> 2,75 m: un gato y medio

P0, P1, P2, P3, P4, P5 = (rgb(c) for c in ('#fff3dc', '#efd3a6', '#c8985f', '#8f6340', '#5c3c2b', '#35231f'))        # plumas
G0, G1, G2, G3 = (rgb(c) for c in ('#f7f4fb', '#d9d6e8', '#a9a5c4', '#7a7699'))                                                      # canas: barba y cejas
R0, R1, R2, R3, R4 = (rgb(c) for c in ('#6f5fe6', '#3d33a8', '#28236f', '#1a184f', '#100e36'))                        # paño de noche
V0, V1, V2, V3, V4 = (rgb(c) for c in ('#d765f2', '#7a3fd6', '#3727a0', '#1a1560', '#0b0930'))                        # la noche de las alas
O0, O1, O2, O3 = (rgb(c) for c in ('#ffe591', '#f9bd3d', '#d08722', '#84501a'))                                       # oro
H0, H1, H2, H3 = (rgb(c) for c in ('#ffe2a0', '#eab04c', '#b87428', '#6d4120'))                                       # pico y patas
U0, U1, U2 = (rgb(c) for c in ('#544a63', '#2b2436', '#15111d'))                                                      # garras, pupila
F0, F1, F2, F3 = (rgb(c) for c in ('#ff7d9c', '#dc3a68', '#9c1f4b', '#5c102f'))                                       # frambuesa
W0, W1, W2, W3 = (rgb(c) for c in ('#fffbea', '#fbedc4', '#e3cb95', '#ab8a57'))                                       # cera y papel
T0, T1, T2, T3 = (rgb(c) for c in ('#9ff3f0', '#35b9c9', '#1b7596', '#123f63'))                                       # atlas
L0, L1, L2, L3 = (rgb(c) for c in ('#a868d8', '#6c3aa8', '#432274', '#271246'))                                       # cuero del grimorio
E0, E1, E2 = (rgb(c) for c in ('#e8f6ff', '#a9d8ff', '#5f8fe0'))                                                      # luna
BOCA, LENGUA = rgb('#5a1a2e'), rgb('#e0607c')
LUCES = ('Ojo', 'Iris', 'IrisLuz', 'Brillo', 'Luna', 'Fuego', 'Magia', 'Chispa', 'Nube', 'Alerta')


def materiales(m):
    m.material('Pelo', (0.56, 0.56, 0.56), rug=0.85)                       # pluma, paño, papel: todo lo mate
    m.material('Metal', (0.62, 0.62, 0.62), met=0.35, rug=0.32)            # oro
    m.material('Ojo', (0.30, 0.30, 0.30), emis=(0.62, 0.60, 0.56), fuerza=1.0, rug=0.4)
    m.material('Iris', (0.10, 0.05, 0.01), emis=(1.0, 0.36, 0.02), fuerza=1.0, rug=0.4)
    m.material('IrisLuz', (0.10, 0.08, 0.02), emis=(1.0, 0.74, 0.14), fuerza=1.1, rug=0.4)
    m.material('Brillo', (0.10, 0.10, 0.10), emis=(1.0, 1.0, 1.0), fuerza=1.2, rug=0.4)
    m.material('Luna', (0.06, 0.09, 0.12), emis=(0.52, 0.82, 1.0), fuerza=1.15, rug=0.5)
    m.material('Fuego', (0.12, 0.05, 0.01), emis=(1.0, 0.30, 0.02), fuerza=1.25, rug=0.6)
    m.material('Chispa', (0.10, 0.07, 0.01), emis=(1.0, 0.68, 0.12), fuerza=1.25, rug=0.6)
    m.material('Magia', (0.05, 0.01, 0.12), emis=(0.36, 0.05, 1.0), fuerza=1.25, rug=0.6)
    m.material('Nube', (0.42, 0.42, 0.42), emis=(0.20, 0.07, 0.42), fuerza=1.0, rug=0.9)                       # humo de hechizo
    m.material('Alerta', (0.10, 0.02, 0.01), emis=(1.0, 0.035, 0.03), fuerza=1.05, rug=0.6)


def polar(g): g = math.radians(g); return V(math.sin(g), 0, math.cos(g))                                             # 0 = adelante, 90 = +x
def chispita(m, p, n, r, mat='Brillo', giro_=0.0, col=G0, largo=1.5):
    """Estrellita de cuatro caras pegada a una superficie."""
    n = uni(n); S, N = marco(n, Y if abs(n[1]) < .9 else X); a = [giro_ + math.pi*k/2 for k in range(4)]; q = [p + (S*math.cos(b) + N*math.sin(b))*r*(largo if k % 2 else 1) for k, b in enumerate(a)]
    for k in range(4):
        t = np.array([q[k], q[(k + 1) % 4], p + n*r*.35]); nn = np.cross(t[1] - t[0], t[2] - t[0]); t = t if np.dot(nn, n) > 0 else t[::-1]; m.cara(t, uni(nn if np.dot(nn, n) > 0 else -nn), col, mat)
def fase_luna(m, c, n, up, r, f, h=.004):
    """Una fase de la luna: f de 0 (nueva) a 1 (nueva otra vez), .5 = llena. El disco oscuro y, encima, la parte con luz."""
    n = uni(n); up = uni(up - n*np.dot(up, n)); s = np.cross(up, n); K = 10
    disco(m, c, n, r*1.16, h, V4, 'Pelo', n=12, col_canto=O1, arriba=up); m.cara
    cre = f <= .5; k = math.cos(2*math.pi*f)                                                                        # borde de la sombra: de +1 (nueva) a -1 (llena)
    A = []
    for i in range(K + 1): a = -math.pi/2 + math.pi*i/K; x1, x0, y = math.cos(a), k*math.cos(a), math.sin(a); A.append((c + (s*(x1 if cre else -x1) + up*y)*r + n*h*1.6, c + (s*(x0 if cre else -x0) + up*y)*r + n*h*1.6))
    for (a, b), (a2, b2) in zip(A[:-1], A[1:]):
        q = [p for p in (a, a2, b2, b)]; z = [q[0]]
        for p in q[1:]:
            if np.linalg.norm(p - z[-1]) > 1e-5: z.append(p)
        if len(z) > 1 and np.linalg.norm(z[0] - z[-1]) < 1e-5: z.pop()
        if len(z) < 3: continue
        t = np.array(z); nn = np.cross(t[1] - t[0], t[2] - t[0])
        if np.linalg.norm(nn) < 1e-9: continue
        m.cara(t if np.dot(nn, n) > 0 else t[::-1], n, E0, 'Luna')


# ------------------------------------------------------------------------------ cuerpo: un huevo con túnica
#         y     z     lado  adelante atrás
TRONCO = [(.580, .000, .360, .360, .340), (.680, .010, .425, .440, .395), (.800, .016, .465, .492, .415), (.930, .018, .470, .500, .412), (1.060, .012, .436, .456, .382), (1.180, .006, .376, .380, .334), (1.280, .006, .300, .296, .276), (1.360, .010, .220, .212, .208)]
CADERA = [(.400, -.006, .200, .200, .200), (.460, -.004, .320, .320, .305), (.560, .000, .405, .415, .380), (.660, .008, .425, .440, .395), (.740, .012, .400, .420, .370)]
def en_tronco(m, g, y, pz=('Pecho',), c=V(0, 0, .015)):
    L = []
    for e in (0, .7, -.8):                                    # un rayo que cae justo en una arista se cuela y pega adentro: se queda el de más afuera
        d = polar(g + e); r = m.pegar(list(pz), [V(c[0], y + e*.003, c[2]) + d*1.4], [-d])[0]
        if r: L.append((float(np.dot(r[0]*V(1, 0, 1), d)), r))
    if not L: return V(0, y, 0) + polar(g)*.45, polar(g)
    L.sort(key=lambda q: -q[0]); return L[0][1]
def cuerpo(m):
    m.pieza(NOMBRE, (0, 0, 0)); m.pieza('Cadera', (0, .56, 0), NOMBRE); an = lambda q, k=1.0, n=18: ovalo((0, q[0], q[1]), X, Z, q[2]*k, q[3]*k, q[4]*k, n=n, p=2.25, fase=.5)
    m.loft([an(q) for q in CADERA], P3, jit=.04)
    m.pieza('Torso', (0, .74, 0), 'Cadera'); m.pieza('Pecho', (0, .95, 0), 'Torso'); m.loft([an(q) for q in TRONCO], lambda u, k, c, n: mz(P2, P3, .3 + .4*(n[2] < 0)), jit=.04)
    # pechera: escamas de pluma crema con punta tostada, en filas que bajan
    az = random.Random(5); filas = 9
    for j in range(filas):
        y = 1.300 - .068*j; n = 7 + (j % 2)
        for i in range(n):
            g = (i - (n - 1)/2)*(11.0 - .30*j); p, nn = en_tronco(m, g, y); dn = uni(-Y + nn*.16); L = .118 + .012*az.random(); osc = min(1, j/filas*1.1)
            m.mechon(p - nn*.012 + Y*.030, dn, L, .046, .020, mz(P0, P1, .25 + .5*osc), mz(P1, P2, osc*.8), arriba=nn, dobla=nn*.10 - Y*.0, quilla=.2, perfil=((0, .55), (.42, 1), (.78, .78), (1, 0)), punta=('Pelo', mz(P3, P4, az.random())))
    m.en('Cadera')
    for j in range(4):                                            # el plumón sigue por la panza: se ve por la abertura de la túnica
        y = .640 - .058*j; n = 7 + (j % 2)
        for i in range(n):
            g = (i - (n - 1)/2)*(9.4 + 1.2*j); p, nn = en_tronco(m, g, y, ('Cadera',), V(0, 0, 0)); m.mechon(p - nn*.012 + Y*.028, uni(-Y + nn*.12), .112, .043, .020, mz(P1, P2, .30 + .16*j), mz(P2, P3, .5), arriba=nn, dobla=nn*.06, quilla=.2, perfil=((0, .55), (.42, 1), (.78, .78), (1, 0)), punta=('Pelo', mz(P3, P4, az.random())))


# ---- túnica: arriba un chaleco abierto de paño azul noche; abajo, faldón de tela de verdad
def ap(y): return 27 - 9*min(1, max(0, (1.32 - y)/.60))                                                               # grados de la abertura: se cierra hacia la faja
def chaleco(m):
    ys = [1.330, 1.290, 1.220, 1.130, 1.030, .930, .830, .740, .680]; C = 25; malla = []
    for y in ys:
        a = ap(y); f = []
        for i in range(C):
            g = mz(a, 360 - a, i/(C - 1)); p, nn = en_tronco(m, float(g), y); f.append((p + nn*.012, nn))
        malla.append(f)
    m.en('Pecho'); tela(m, malla, .026, lambda u, v, c, n: mz(R2, R3, .25 + .5*(int(v*24 + .5) % 2)) if n[1] > -.5 else R3, jit=.05)
    for lado in (0, -1):                                                                                            # vueltas de oro con ribete
        q = [(f[lado][0] + f[lado][1]*.032, f[lado][1]) for f in malla]; m.trazo(q, .022, .016, O1, 'Metal', perfil=lambda u: 1.0)
    az = random.Random(3)
    for g, y, r in ((52, 1.10, .040), (-55, 1.02, .046), (78, .90, .030), (-84, .86, .028), (48, .82, .024), (-42, .84, .020), (120, 1.10, .040), (-128, 1.05, .044), (165, .95, .050), (-160, 1.16, .030), (95, 1.14, .022), (-98, 1.12, .026), (145, .84, .028), (-145, .80, .024), (180, 1.14, .026)):
        p, nn = en_tronco(m, g, y); estrella(m, p + nn*.034, r, .008, O1, 'Metal', 5 if r > .03 else 4, .42, eje=nn)
    # broche: media luna de oro que cierra el cuello
    # cuello de capa: gola de plumas claras y oscuras alrededor
    m.pieza('Cuello', (0, 1.245, .0), 'Torso')
    for j, (y, r, L, n, a, b) in enumerate(((1.255, .335, .19, 24, P3, P4), (1.300, .300, .17, 22, P1, P2), (1.340, .262, .15, 20, P0, P1))):
        for i in range(n):
            g = 360*(i + .5*(j % 2))/n; d = polar(g); m.mechon(V(0, y, .006) + d*r*V(1, 1, .98), uni(d*.62 - Y*.80), L*(1 + .10*az.uniform(-1, 1)), .050, .022, a, b, arriba=uni(d + Y*.6), dobla=-Y*.16 + d*.05, quilla=.3)
    m.loft([ovalo((0, y, .006), X, Z, r, r*.98, r*.95, n=16, p=2.2, fase=.5) for y, r in ((1.20, .33), (1.30, .31), (1.40, .24))], P3)

FA, FC, FH, FCH = 9, 28, (2, 5, 8), (0, 3, 6, 9, 12, 15, 18, 21, 24, 27)                                              # faldón: filas, columnas y los nudos que son hueso
TUN = {}
TC = [0, .020, *(.055 + .89*i/(FC - 5) for i in range(FC - 4)), .980, 1.0]                                            # dónde cae cada columna: las de la orilla, angostas
def agarre_faldon():
    q = []
    for c in range(FC): g = math.radians(mz(17, 343, TC[c])); r = V(.452*math.sin(g), 0, (.468 if math.cos(g) > 0 else .418)*math.cos(g)); q.append(V(0, .690, .010) + r*(1 + .050*(c % 2)*(0 < c < FC - 1)))
    return np.array(q)
def molde_faldon():
    """Un abanico: más vuelo abajo que arriba."""
    a, r0, L = 1.85, 1.50, .625; return [[(math.sin((TC[c] - .5)*a)*(r0 + L*f/(FA - 1)), -math.cos((TC[c] - .5)*a)*(r0 + L*f/(FA - 1))) for c in range(FC)] for f in range(FA)]
def choques_faldon(P, W, pos):
    at = lambda n, p: pos[n] + W[n] @ (np.asarray(p, float) - P[n]); D = [elipsoide(at('Cadera', (0, .560, .004)), W['Cadera'], (.440, .235, .440))]
    for l in 'DI': D.append(capsula(pos['Muslo' + l], pos['Canilla' + l], .135, .120)); D.append(capsula(pos['Canilla' + l], pos['Pie' + l], .110, .070))
    return D
def faldon(m):
    P = {n: q['pivote'] for n, q in m.piezas.items()}; ag = agarre_faldon(); p = Pano(molde_faldon(), gravedad=9.8/ESCALA*1.15, aire=3.4, doblez=.16); X0 = np.array([[ag[c]*V(1 + .24*f/(FA - 1), 1, 1 + .24*f/(FA - 1)) - Y*.073*f for c in range(FC)] for f in range(FA)]); p.poner(X0); ch = choques_faldon(P, {n: np.eye(3) for n in P}, P)
    for i in range(int(3.0*240)): p.paso(ag, ch, 1/240)
    G = p.malla(); TUN.update(malla=G, marcos=p.marcos(FH, FCH)); m.pieza('Faldon', (0, .69, 0), 'Cadera')
    for f in FH:
        for c in FCH: m.pieza(f'Fal{f}_{c}', G[f, c], 'Cadera')
    N = np.zeros_like(G)
    for f in range(FA):
        for c in range(FC): du = G[f, min(FC - 1, c + 1)] - G[f, max(0, c - 1)]; dv = G[max(0, f - 1), c] - G[min(FA - 1, f + 1), c]; n = uni(np.cross(du, dv)); N[f, c] = n if np.dot(n, G[f, c]*V(1, 0, 1)) > 0 else -n
    m.en('Faldon'); malla = [[(G[f, c], N[f, c]) for c in range(FC)] for f in range(FA)]
    def col(u, v, c, n):
        f, k = u*(FA - 1), v*(FC - 1); fuera = np.dot(n, N[min(FA - 1, int(f)), min(FC - 1, int(k))]) > 0
        if not fuera: return mz(F2, F3, .25 + .5*(int(k) % 2))
        if u > .875 or k < 1 or k > FC - 2: return O1 if k < 1 or k > FC - 2 or int(k) % 2 else O2
        return mz(mz(R1, R2, .25), R3, min(1, .10 + .42*(int(k) % 2) + .35*(1 - u)))
    tela(m, malla, .016, col, jit=.05)
    def en(f, c):
        f, c = min(FA - 1.001, max(0, f)), min(FC - 1.001, max(0, c)); i, j = int(f), int(c); a, b = f - i, c - j; g = lambda A: (A[i, j]*(1 - b) + A[i, j + 1]*b)*(1 - a) + (A[i + 1, j]*(1 - b) + A[i + 1, j + 1]*b)*a; return g(G), uni(g(N))
    TUN['en'] = en; az = random.Random(12)
    for f, c, r in ((3.0, 3.2, .044), (5.0, 5.6, .030), (2.4, 8.0, .034), (4.6, 10.2, .050), (3.0, 13.4, .040), (5.4, 15.2, .028), (4.0, 18.0, .048), (2.6, 20.6, .030), (5.2, 22.6, .036), (3.2, 24.6, .042), (5.6, 1.4, .024), (5.6, 25.8, .024), (5.7, 12.0, .022), (5.8, 19.8, .024)):
        p_, nn = en(f, c); estrella(m, p_ + nn*.020, r, .007, O0 if r > .035 else O1, 'Metal', 5 if r > .032 else 4, .42, eje=nn)
    for f0, f1, c0, c1 in ((4.2, 6.0, 7.1, 8.7),):                                                                    # un remiendo: hasta los magos zurcen
        k = 4; q = [[en(mz(f0, f1, i/(k - 1)), mz(c0, c1, j/(k - 1))) for j in range(k)] for i in range(k)]; tela(m, [[(p_ + n*.017, n) for p_, n in fi] for fi in q], .010, F1, jit=.05); pt = []
        for i in range(k):
            for (p_, n), (z, _), d in ((q[0][i], q[1][i], 1), (q[-1][i], q[-2][i], 1), (q[i][0], q[i][1], 0), (q[i][-1], q[i][-2], 0)): pt.append((mz(p_, z, .22) + n*.028, n, z - p_))
        costura(m, pt, .018, .006, W1)
    idx = [(f, c) for f in FH for c in FCH]
    def pesos(Pt):
        """Cada punto del paño sigue a los cuatro huesos que lo rodean; la fila de arriba queda en la cadera."""
        d = np.linalg.norm(Pt[:, None, :] - G.reshape(-1, 3)[None], axis=2) if len(Pt)*G.size < 4e7 else None; W_ = np.zeros((len(Pt), len(idx) + 1)); k = d.argmin(1); fr, cr = (k//FC).astype(float), (k % FC).astype(float)
        for r in range(2):                                                                                          # lugar fino en la grilla
            for eje, tam in ((0, FA), (1, FC)):
                a = (fr if eje == 0 else cr); lo = np.clip(np.floor(a - 1e-6), 0, tam - 2).astype(int); f_, c_ = fr.round().astype(int).clip(0, FA - 1), cr.round().astype(int).clip(0, FC - 1); A = G[lo, c_] if eje == 0 else G[f_, lo]; B = G[lo + 1, c_] if eje == 0 else G[f_, lo + 1]; e = B - A; t = ((Pt - A)*e).sum(1)/np.maximum(1e-12, (e*e).sum(1)); v = np.clip(lo + t, 0, tam - 1)
                if eje == 0: fr = v
                else: cr = v
        FK = [-1.0, *FH]; CK = list(FCH)
        for i in range(len(Pt)):
            a = min(len(FK) - 2, max(0, int(np.searchsorted(FK, fr[i], 'right')) - 1)); b = min(len(CK) - 2, max(0, int(np.searchsorted(CK, cr[i], 'right')) - 1)); s = min(1, max(0, (fr[i] - FK[a])/(FK[a + 1] - FK[a]))); t = min(1, max(0, (cr[i] - CK[b])/(CK[b + 1] - CK[b])))
            for ff, wf in ((a, 1 - s), (a + 1, s)):
                for cc, wc in ((b, 1 - t), (b + 1, t)):
                    if ff == 0: W_[i, -1] += wf*wc
                    else: W_[i, (ff - 1)*len(CK) + cc] += wf*wc
        return [*(f'Fal{f}_{c}' for f, c in idx), 'Cadera'], W_
    m.blandas['Faldon'] = pesos

def faja(m):
    """Faja dorada con hebilla de luna, y lo que cuelga de ella: tintero, pergaminos y un reloj de arena."""
    m.en('Cadera'); an = lambda y, k: ovalo((0, y, .010), X, Z, .452*k, .470*k, .420*k, n=28, p=2.25, fase=.5)
    for j, (y, k) in enumerate(((.655, 1.02), (.700, 1.045), (.742, 1.02))): m.loft([an(y - .030, k*.985), an(y - .020, k*1.03), an(y + .012, k*1.045), an(y + .030, k*.99)], lambda u, kk, c, n, j=j: mz(O1, O2, .25 + .35*((kk + j) % 2)), jit=.05)
    p = V(0, .700, .010 + .470*1.09); disco(m, p, Z, .088, .018, O2, n=16, col_canto=O1); disco(m, p + Z*.016, Z, .072, .010, R3, 'Pelo', n=16)
    A = []
    for i in range(11): a = math.radians(-110 + 220*i/10); A.append((p + Z*.030 + V(math.cos(a), math.sin(a), 0)*.056, p + Z*.030 + V(math.cos(a)*.62 + .30, math.sin(a)*.92, 0)*.052))
    for (a, b), (a2, b2) in zip(A[:-1], A[1:]):
        t = np.array([a, a2, b2, b]); nn = np.cross(t[1] - t[0], t[2] - t[0]); m.cara(t if nn[2] > 0 else t[::-1], Z, E0, 'Luna')
    # tintero de vidrio con tinta que brilla
    c = polar(38)*.560 + Y*.668; m.pieza('Tintero', c, 'Cadera'); m.tubo([c + Y*.02, c - Y*.050], [.008]*2, O3, n=5); q = lambda y, r: ovalo(c - Y*y, X, Z, r, r, n=10, p=2.4, fase=.5)
    m.loft([q(.060, .030), q(.072, .034), q(.090, .034), q(.096, .028)], W3); m.loft([q(.092, .040), q(.104, .044), q(.112, .040)], O1, 'Metal'); m.loft([q(.112, .030), q(.135, .058), q(.155, .070)], mz(T1, W0, .6), 'Metal', tapas=(False, False)); m.loft([q(.155, .070), q(.205, .072), q(.222, .058), q(.226, .020)], V1, 'Magia', tapas=(False, True))
    for g in range(0, 360, 72): a = math.radians(g); d = V(math.sin(a), 0, math.cos(a)); m.tubo([c - Y*.112 + d*.032, c - Y*.150 + d*.074, c - Y*.210 + d*.075], [.006]*3, O2, 'Metal', n=4)
    # pergaminos
    c = polar(-48)*.575 + Y*.672; m.pieza('Pergaminos', c, 'Cadera'); m.tubo([c + Y*.02, c - Y*.040], [.008]*2, O3, n=5)
    for k, (dx, dy, L, r) in enumerate(((0, 0, .150, .034), (.030, -.058, .130, .028), (-.034, -.052, .120, .026))):
        e = uni(V(.55, .15*(k - 1), .85)); o = c + V(dx, -.075 + dy, dx*.2); S, N = marco(e, Y); r_ = lambda t, f: ovalo(o + e*t, S, N, r*f, r*f, n=9, p=2, fase=.5); m.loft([r_(-L, .9), r_(-L*.96, 1), r_(L*.96, 1), r_(L, .9)], lambda u, kk, c_, n: W1 if kk >= 0 else W3); m.loft([r_(-.020, 1.08), r_(.020, 1.08)], F1 if k == 0 else R1); disco(m, o + uni(S*.4 - N*0 + V(-.4, 0, .5))*r*1.12, uni(S*.4 + V(-.4, 0, .5)), .016, .006, F1, 'Pelo', n=7)
    # reloj de arena
    c = polar(-24)*.560 + Y*.668; m.pieza('Reloj', c, 'Cadera'); m.tubo([c + Y*.02, c - Y*.045], [.007]*2, O3, n=5); q = lambda y, r: ovalo(c - Y*y, X, Z, r, r, n=8, p=2, fase=.5)
    for y in (.048, .162): m.loft([q(y - .008, .036), q(y - .004, .042), q(y + .004, .042), q(y + .008, .036)], O1, 'Metal')
    m.loft([q(.056, .034), q(.080, .032), q(.103, .008)], mz(W0, T0, .4), tapas=(False, False)); m.loft([q(.107, .008), q(.130, .032), q(.154, .034)], mz(W0, T0, .4), tapas=(False, False)); m.loft([q(.138, .034), q(.154, .036)], O0, 'Chispa', tapas=(True, False))
    for g in (45, 165, 285): a = math.radians(g); d = V(math.sin(a), 0, math.cos(a))*.036; m.tubo([c - Y*.05 + d, c - Y*.16 + d], [.005]*2, O2, 'Metal', n=4)


# ------------------------------------------------------------------------------ cabeza
HC = V(0, 1.600, .020)
CRANEO = [(1.215, .020, .200, .190, .200), (1.290, .022, .330, .300, .310), (1.400, .022, .440, .372, .390), (1.520, .020, .490, .402, .420), (1.640, .016, .492, .400, .424), (1.750, .008, .455, .370, .398), (1.850, .000, .370, .305, .330), (1.920, -.006, .250, .210, .230), (1.955, -.010, .120, .100, .115)]
CARA = {}                                                                                                          # centro, normal, lado, arriba y radio de cada ojo
def cabeza(m):
    m.pieza('Cabeza', (0, 1.330, .0), 'Cuello'); m.loft([ovalo((0, q[0], q[1]), X, Z, q[2], q[3], q[4], n=20, p=2.2, fase=.5) for q in CRANEO], lambda u, k, c, n: mz(P2, P3, .35 + .4*(n[2] < -.2)), jit=.05)
    az = random.Random(8)
    for l, sg in (('D', 1), ('I', -1)):
        n = uni(V(sg*.36, .02, 1)); c = V(sg*.196, 1.590, .418); s = uni(np.cross(Y, n)); u = np.cross(n, s); CARA[l] = (c, n, s, u)
    def en(l, a, r, z): c, n, s, u = CARA[l]; return c + (s*math.cos(a) + u*math.sin(a))*r + n*z
    # discos de la cara: tres coronas de plumas que salen del ojo; la de afuera, oscura, dibuja el corazón
    for l, sg in (('D', 1), ('I', -1)):
        c, n, s, u = CARA[l]
        for j, (r0, L, K, w, t, z0, z1, a_, b_) in enumerate(((.225, .118, 26, .040, .024, -.085, -.175, P4, P5), (.165, .140, 26, .034, .020, -.030, -.088, P1, P3), (.110, .130, 22, .032, .018, .012, -.030, G0, P1))):
            for i in range(K):
                a = 2*math.pi*(i + .5*(j % 2))/K; ca = math.cos(a)*sg
                if ca < -.80 and j == 0 and abs(math.sin(a)) < .5: continue                                          # al medio, junto al pico, no van las oscuras
                L_ = L*(1 + .10*math.sin(a) - (.30 if ca < -.6 else 0) + .06*az.uniform(-1, 1)); p = en(l, a, r0, z0); q = en(l, a, r0 + L_, z1); m.mechon(p, q - p, np.linalg.norm(q - p), w*(1.05 + .1*ca), t, a_, b_, arriba=n, dobla=-n*.10, quilla=.25, perfil=((0, .72), (.40, 1), (.78, .80), (1, .0)), punta=None if j == 0 else ('Pelo', P3 if j == 2 else P4))
    # la V clara entre los ojos, del pico a la frente
    for k in range(7):
        for sg in (1, -1): y = 1.545 + .045*k; m.mechon(V(sg*.018, y, .470 - .014*k), V(sg*(.22 + .14*k), 1, .02), .150, .030, .024, G0, P0, arriba=V(sg*.3, .1, 1), dobla=V(sg*.30, -.05, -.25), quilla=.2)
    # coronilla y nuca: tejas de plumas con barra oscura
    for j, y in enumerate((1.800, 1.720, 1.630, 1.540, 1.450, 1.360)):
        K = 17
        for i in range(K):
            g = 62 + (360 - 124)*(i + .5*(j % 2))/(K - .5); d = polar(g); r = m.pegar(['Cabeza'], [V(0, y, 0) + d*1.2], [-d])[0]
            if not r: continue
            p, nn = r; m.mechon(p - nn*.02 + Y*.03, uni(-Y + nn*.24), .165, .066, .024, mz(P2, P3, .3*(j % 2)), mz(P3, P4, .5), arriba=nn, dobla=nn*.04, quilla=.2, punta=('Pelo', P1 if (i + j) % 2 else P4), jit_p=.10)
def pico(m):
    dz = .048; m.pieza('Pico', (0, 1.540, .400), 'Cabeza'); q = lambda y, z, w, h, inc: ovalo(V(0, y, z + dz), X, uni(V(0, math.cos(math.radians(inc)), math.sin(math.radians(inc)))), w*1.12, h*1.08, h*.86, n=9, p=2.2, fase=.25)
    m.loft([q(1.560, .380, .062, .066, 4), q(1.556, .440, .058, .060, 14), q(1.535, .492, .047, .050, 40), q(1.495, .520, .034, .036, 68), q(1.448, .526, .020, .022, 86), q(1.405, .512, .004, .005, 98)], lambda u, k, c, n: [H1, H1, H2, U0, U1][min(4, int(u*5))] if n[1] < .75 else H0, 'Metal', jit=.03)
    for sg in (1, -1): m.gema(V(sg*.036, 1.594, .448 + dz), uni(V(sg*.8, .5, .5)), .011, .006, U1, 'Pelo', n=6)
    m.pieza('Mandibula', (0, 1.500, .400), 'Cabeza'); q = lambda y, z, w, h: ovalo(V(0, y, z + dz), X, uni(V(0, 1, -.35)), w, h, h, n=8, p=2.2, fase=.5)
    m.loft([q(1.492, .372, .052, .024), q(1.478, .430, .046, .024), q(1.462, .474, .030, .020), q(1.452, .500, .006, .006)], lambda u, k, c, n: H2 if n[1] < .4 else BOCA, 'Pelo', jit=.03); m.loft([q(1.502, .385, .024, .010), q(1.496, .430, .024, .012), q(1.482, .466, .010, .006)], LENGUA)
def ojo(m, l, sg):
    """Ojo de búho: esfera dorada con la pupila aparte, para que se achique del susto y se agrande hasta el eclipse."""
    c0, n, s, u = CARA[l]; R = .172; c = c0 + n*.030 - n*(R - .055)
    def tapa(ang, r, col, mat, off=(0, 0), n_=16, anillos=(1, .66, .30), jit=.01, tapas=(False, True)):
        q = lambda f: np.array([c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r for x, y in ((math.radians(math.cos(a)*ang*f + off[0]), math.radians(math.sin(a)*ang*f + off[1])) for a in (2*math.pi*(k + .5)/n_ for k in range(n_)))]); m.loft([q(f) for f in anillos], col, mat, tapas, jit, .0)
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(64, R - .004, U1, 'Pelo', n_=20, anillos=(1, .8)); tapa(56, R + .002, O3, 'Pelo', n_=20, anillos=(1, .9))
    m.pieza('Pupila' + l, c, 'Cabeza'); tapa(52, R + .005, lambda uu, k, cc, nn: O1 if k % 2 else O2, 'Iris', n_=22, anillos=(1, .78, .5)); tapa(39, R + .009, lambda uu, k, cc, nn: O0 if k % 2 else O1, 'IrisLuz', n_=22, anillos=(1, .7, .4))
    m.pieza('Nina' + l, c + n*(R + .012), 'Pupila' + l); tapa(25, R + .0135, U2, 'Pelo', n_=20, anillos=(1, .80, .60, .40, .22, .08)); m.pieza('Lustre' + l, c, 'Pupila' + l); tapa(8.4, R + .0215, G0, 'Brillo', (9*1, 13), n_=9, anillos=(1, .5)); tapa(3.8, R + .0215, G0, 'Brillo', (-10, -12), n_=7, anillos=(1, .5))
    # párpado: persiana de plumitas; el borde es oscuro
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .026; filas = []
    for e, k0 in ((56, 1.012), (61, 1.012), (68, 1), (79, 1), (92, .995), (106, .985), (122, .97), (140, .94), (162, .88)):
        f = []
        for x, k1 in ((-74, .72), (-63, .92), (-51, 1), (-38, 1), (-25, 1), (-12, 1), (0, 1), (12, 1), (25, 1), (38, 1), (51, 1), (63, .92), (74, .72)):
            xx, y = math.radians(x), math.radians(e); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .009, lambda uu, v, cc, nor: U1 if uu < .14 else (P1 if uu < .30 else (P2 if int(v*12 + uu*7) % 2 else mz(P2, P3, .5))), jit=.05); EJE_OJO[l] = (c, n, s, u, R)
EJE_OJO = {}
def equis(m, l, sg):
    """Ojos de mareo o de muerto: una espiral no se lee de lejos; una equis, sí."""
    c, n, s, u, R = EJE_OJO[l]; p = c + n*(R + .030); m.pieza('Equis' + l, p, 'Cabeza', .002)
    for a in (45, -45): a = math.radians(a); d = s*math.cos(a) + u*math.sin(a); m.caja(p, np.cross(d, n), n, d, (.022, .010, .105), U2, b=.3)

CEJON = {}
def cejones(m, l, sg):
    """Cejas de sabio: penachos larguísimos que nacen sobre el pico, sostienen el sombrero y se mecen en la punta."""
    K = [V(sg*.066, 1.752, .478), V(sg*.250, 1.822, .455), V(sg*.460, 1.852, .315), V(sg*.660, 1.822, .140)]; fin = V(sg*.860, 1.735, -.020); CEJON[l] = K + [fin]; az = random.Random(21)
    for i in range(4):
        a, b = K[i], (K + [fin])[i + 1]; d = uni(b - a); L = np.linalg.norm(b - a); m.pieza(f'Cejon{l}{i}', a, 'Cabeza' if i == 0 else f'Cejon{l}{i - 1}'); w = (.058, .060, .050, .034)[i]; S, N = marco(d, Y); k2 = 3 if i < 3 else 2
        for j in range(k2):
            for e in (1, -1): f = (j + .5)/k2; o = N*e*w*.42; m.mechon(a + d*L*(f - .5) + o*.6 + S*sg*.0, uni(d + N*e*(.16 + .06*az.random()) - Y*(.10*i)), L*(1.35 - .1*j) + .05, w*.62, .030, G0 if e > 0 else G1, mz(G1, P2, .35) if e < 0 else G0, arriba=S if S[2] > 0 else -S, dobla=-Y*(.06 + .05*i), quilla=.6)
        m.hueso(a - d*.02, b + d*.02, [(0, w*.62, w*.42, w*.42), (.5, w*.60, w*.40, w*.40), (1, w*(.5 if i < 3 else .1), w*(.32 if i < 3 else .08), w*(.32 if i < 3 else .08))], G1, n=6, p=2)
        if i == 0:
            for j in range(3): m.mechon(a - V(sg*.02, .012, -.004) + V(sg*.05*j, .012*j, -.004*j), V(sg*.9, -.10 + .16*j, .10), .16, .034, .030, P4, P4, arriba=Z, dobla=V(0, .1, -.2), quilla=.4)

BARBA = [V(0, 1.425, .470), V(0, 1.285, .545), V(0, 1.120, .598), V(0, .945, .622)]; BARBA_FIN = V(0, .745, .618)
def barba(m):
    """Barba de plumas finas hasta la faja, más oscura en la raíz, con un aro de oro y una estrella colgando."""
    az = random.Random(31); W_ = (.150, .172, .130, .078); K = BARBA + [BARBA_FIN]; pf = ((0, .45), (.25, 1), (.62, .72), (1, 0))
    for i in range(4):
        a, b = K[i], K[i + 1]; d = uni(b - a); L = np.linalg.norm(b - a); m.pieza(f'Barba{i}', a, 'Mandibula' if i == 0 else f'Barba{i - 1}'); w = W_[i]; S, N = marco(d, Z)
        for f, hondo, n in ((.05, 0, (6, 7, 6, 4)[i]), (.30, 1, (5, 6, 5, 3)[i]), (.55, 2, (4, 5, 4, 2)[i])):
            for j in range(n):
                x = (j - (n - 1)/2)/max(1, (n - 1)/2) + .06*az.uniform(-1, 1); k = (j + hondo) % 3; m.mechon(a + d*L*f + S*x*w*.66 + N*(.034*(1 - x*x) + .010*hondo - .012), uni(d - S*x*(.16 if i > 0 else -.05) + N*(.10 - .02*hondo)), L*(1.35 + .35*az.random()), w*(.23 if i < 3 else .30), .030, (G3, G2, G2)[k], (G0, G0, G1)[k], arriba=uni(N + S*x*.7), dobla=-N*.10 - S*x*.10, quilla=.5, perfil=pf, jit_p=.05)
        m.hueso(a - d*.02, b, [(0, w*.62, .030, .040), (.5, w*.66, .034, .040), (1, w*.42 if i < 3 else .01, .024 if i < 3 else .01, .030 if i < 3 else .01)], G3, n=7, p=2)
        if i == 3: aro(m, a + d*.050 + N*.004, d, .066, .015, O1, n=12, n2=5, arriba=N, r2=.054); g = a + d*.050 + N*.080; m.tubo([a + d*.050 + N*.060, g - Y*.03], [.005]*2, O2, 'Metal', n=4); estrella(m, g - Y*.066, .044, .013, O0, 'Metal', 5, .45)
    for l, sg in (('D', 1), ('I', -1)):
        Q = [V(sg*.118, 1.405, .455), V(sg*.205, 1.235, .505), V(sg*.232, 1.045, .540)]
        for i in range(2):
            a, b = Q[i], Q[i + 1]; d = uni(b - a); L = np.linalg.norm(b - a); m.pieza(f'Barba{l}{i}', a, 'Cabeza' if i == 0 else f'Barba{l}0'); S, N = marco(d, Z)
            for j, (x, z) in enumerate(((-1, 0), (0, .012), (1, 0), (-.5, .018), (.5, .018))): m.mechon(a + S*x*.040 + N*z + d*L*(.0 if j < 3 else .32), uni(d + S*x*.14 + N*.06), L*(1.55 - .12*j), .030 - .006*i, .026, (G3, G2)[j % 2], (G0, G1)[j % 2], arriba=N, dobla=-S*x*.14 - N*.06, quilla=.5, perfil=pf)

# ------------------------------------------------------------------------------ sombrero con velas
SC = V(0, 1.850, -.035); INCL = giro(-9, 0, 3)
VELAS = [(38, .150, .036), (112, .105, .032), (180, .165, .036), (-108, .125, .032), (-36, .110, .034)]                # ángulo, alto y grueso
CONO = [V(0, .300, -.010), V(-.030, .500, -.060), V(-.120, .655, -.130)]; CONO_FIN = V(-.330, .640, -.190); MECHA = []
def sombrero(m):
    q = lambda p: SC + INCL @ np.asarray(p, float); ex, ey, ez = INCL @ X, INCL @ Y, INCL @ Z; m.pieza('Sombrero', SC, 'Cabeza')
    ala = lambda a, r: V(math.sin(a)*r, .012 + (r - .37)*(-.10 + .16*math.cos(2*a) + .07*math.sin(3*a + .6)) - .16*max(0, r - .52)**1.2, math.cos(a)*r*1.02)
    K = 30; an = lambda r, dy: np.array([q(ala(2*math.pi*(k + .5)/K, r) + Y*dy) for k in range(K)])
    m.loft([an(.33, .020), an(.44, .022), an(.56, .020), an(.665, .010), an(.680, -.004), an(.665, -.014), an(.56, -.016), an(.44, -.014), an(.33, -.012)], lambda u, k, c, n: (R1 if k % 2 else mz(R1, R2, .5)) if u < .36 else (O1 if u < .62 else (R3 if k % 2 else R4)), tapas=(False, False), jit=.05)
    co = lambda c, d, r, r2=None: (lambda S, N: ovalo(q(c), S, N, r, r if r2 is None else r2, n=16, p=2.1, fase=.5))(*marco(INCL @ uni(d), ez))
    # el cono, en cuatro tramos que se doblan; cada unión lleva su arruga
    tono = lambda a, b: (lambda u, k, c, n: a if k % 2 else b)
    m.loft([co((0, .0, 0), Y, .372), co((0, .050, 0), Y, .368), co((0, .150, 0), Y, .318), co((0, .245, -.004), Y, .278), co((0, .285, -.008), V(0, 1, -.1), .292), co((0, .315, -.012), V(0, 1, -.1), .250)], tono(R1, mz(R1, R2, .5)), jit=.05)
    m.loft([co((0, .012, 0), Y, .384), co((0, .022, 0), Y, .390), co((0, .108, 0), Y, .356), co((0, .118, 0), Y, .344)], tono(O1, O2), 'Metal', jit=.03)
    p = q((0, .066, .392)); d = uni(ez + ey*.35); disco(m, p, d, .070, .016, O0, n=14, col_canto=O2); m.gema(p + d*.012, d, .040, .030, V0, 'Magia', n=8)
    for a, y, r, z_ in ((60, .20, .046, 5), (-52, .19, .036, 4), (150, .21, .050, 5), (-130, .20, .042, 5), (10, .225, .024, 4)): g = polar(a); o = q(g*(.372 - .36*(y - .05)) + Y*y); estrella(m, o + INCL @ uni(g + Y*.35)*.004, r, .009, O0, 'Metal', z_, .42, eje=INCL @ uni(g + Y*.35))
    ant = 'Sombrero'
    for i in range(3):
        a, b = CONO[i], (CONO + [CONO_FIN])[i + 1]; d = uni(b - a); L = np.linalg.norm(b - a); m.pieza(f'Cono{i}', q(a), ant); ant = f'Cono{i}'; r0, r1 = ((.252, .160), (.166, .092), (.098, .026))[i]
        s = [(-.06, r0*.70), (.0, r0), (.14, r0*1.06), (.24, r0*.90), (.55, mz(r0, r1, .55)), (.86, r1*1.02), (1.0, r1*1.10), (1.08, r1*.8)]; m.loft([co(a + d*L*t, uni(mz(uni(b - (CONO[i - 1] if i else V(0, 0, 0))), d, min(1, .4 + t))), r) for t, r in s], tono(R1 if i % 2 else mz(R1, R0, .2), mz(R1, R2, .55)), jit=.05)
        if i == 0: g = uni(V(.35, .1, 1)); o = a + d*L*.55 + g*.196; estrella(m, q(o), .040, .010, O1, 'Metal', 5, .42, eje=INCL @ g); g = uni(V(-.9, .1, .3)); estrella(m, q(a + d*L*.5 + g*.200), .046, .010, O0, 'Metal', 5, .42, eje=INCL @ g)
        if i == 1:                                                                                                    # parche
            g = uni(V(.10, .15, 1)); o = q(a + d*L*.5 + g*.128); S, N = marco(INCL @ g, INCL @ d); m.caja(o, S, N, INCL @ g, (.050, .044, .010), F1, b=.3)
            for x, y in ((-.05, .02), (-.05, -.02), (.05, .02), (.05, -.02), (-.02, .046), (.02, .046), (-.02, -.046), (.02, -.046)): m.caja(o + S*x + N*y + INCL @ g*.008, S if abs(x) > .04 else N, N if abs(x) > .04 else S, INCL @ g, (.012, .004, .004), W1, b=.3)
    f = q(CONO_FIN); aro(m, f, INCL @ X, .024, .007, O1, n=10, n2=5)
    c = f - Y*.024; m.pieza('Colgante', c, ant); m.tubo([c, c - Y*.045], [.005]*2, O2, 'Metal', n=4); g = c - Y*.115; A = []                                    # la luna que cuelga de la punta
    for i in range(13): a = math.radians(-125 + 250*i/12); f_ = math.sin(math.pi*i/12)**.7; A.append((V(math.cos(a), math.sin(a), 0), f_))
    m.loft([np.array([g + o*(.066 + .0*f_) + o*.016*f_, g + o*(.066 - .012*f_) + Z*.016*f_, g + o*(.066 - .034*f_), g + o*(.066 - .012*f_) - Z*.016*f_]) for o, f_ in A], O0, 'Metal', jit=.03); chispita(m, g + X*.012 + Z*.004, Z, .018, 'Chispa'); chispita(m, g + X*.012 - Z*.004, -Z, .018, 'Chispa')
    for i, (a, h, r) in enumerate(VELAS):                                                                             # velas con su cera chorreada
        b = q(ala(math.radians(a), .520) + Y*.014); S, N = marco(ey, ez); az = random.Random(40 + i); k = lambda y, f: ovalo(b + ey*y, S, N, r*f, r*f, n=9, p=2.1, fase=.5); m.en('Sombrero'); m.loft([k(-.012, 1.7), k(.008, 1.5), k(.024, 1.08), k(h*.7, 1.0), k(h - .006, .98), k(h, .82)], lambda u, kk, c, n: mz(W1, W0, u), jit=.03)
        for j in range(4): g = az.uniform(0, 6.28); o = S*math.cos(g) + N*math.sin(g); y0 = h*az.uniform(.55, .95); m.tubo([b + ey*(h - .004) + o*r*.8, b + ey*(h - .012) + o*r*1.06, b + ey*(h - y0*.6) + o*r*1.10, b + ey*(h - y0) + o*r*1.08], [.007, .012, .011, .015], W0, n=5, jit=.02)
        o = uni(INCL @ polar(a)); e = q(ala(math.radians(a), .665)); m.tubo([b + o*r*1.2 + ey*.004, e + o*.010 + ey*.006, e + o*.018 - Y*.050], [.020, .016, .012], W0, n=5, jit=.02); m.tubo([b + ey*(h - .004), b + ey*(h + .026)], [.005, .004], U1, n=4); MECHA.append(b + ey*(h + .020))
    for i, w in enumerate(MECHA):
        for nom, c0, m0, c1, m1 in (('Llama', O1, 'Fuego', O0, 'Chispa'), ('Fria', V1, 'Magia', E0, 'Luna')):
            m.pieza(f'{nom}{i}', w, 'Sombrero', 1.0 if nom == 'Llama' else .002); fl = lambda e, dy, r: m.loft([ovalo(w + Y*(y*e + dy), X, Z, x*r, x*r, n=7, p=2, fase=.5) for y, x in ((-.014, .010), (.004, .030), (.030, .036), (.064, .024), (.100, .009), (.124, .0))], c0 if r == 1 else c1, m0 if r == 1 else m1, jit=0, jit_p=0); fl(1.0, 0, 1)
            for z in (.034,): m.loft([ovalo(w + Y*y + Z*0, X, Z, x, x, n=6, p=2) for y, x in ((.0, .0), (.012, .0385), (.034, .0385), (.056, .0))], c1, m1, jit=0, jit_p=0)


# ------------------------------------------------------------------------------ alas: brazo, mano y plumas. Molde: abiertas de frente
HOMBRO, CODO, MUNECA = V(.415, 1.190, -.040), V(.760, 1.235, -.120), V(1.130, 1.210, -.030)
EJES_MANO, EJES, ALA = {}, {}, {}
CAE, DENTRO = uni(V(0, -1, 0)), Z                                                                                    # en el molde las plumas cuelgan y la noche mira al frente
def noche(i, u, sg=1):
    """El color de la noche en la pluma i, a la altura u: nubes que siguen de una pluma a la otra."""
    a = .5 + .25*math.sin(i*.55 + u*4.2 + .6) + .25*math.sin(i*.31 - u*5.6 + 2.1); b = .5 + .5*math.sin(i*.42 + u*2.6 - 1.2); c = mz(V4, V3, .35 + .65*u); c = mz(c, V2, .75*suave((a - .35)/.4)); c = mz(c, V1, .85*suave((a - .62)/.30)); return mz(c, V0, .75*suave((a - .80)/.2)*suave(b*1.6)) if a > .8 else mz(c, T2, .35*suave((b - .7)/.3))
def hoja_ala(m, nb, npu, padre, c, d, n, L, w, idx, fase=None, corte=.50, seno_=.05, sesgo=.72, estrellas=5, az=None):
    """Una pluma de vuelo: afuera barrada, adentro noche. Se parte en dos para que la punta se doble."""
    s = np.cross(n, d); us = [0, .07, .16, .27, .38, .50, .61, .72, .82, .91, .965, 1.0]; f = lambda u: curva([(0, .20), (.07, .26), (.16, .62), (.30, .93), (.50, 1.0), (.75, .98), (.90, .78), (.965, .46), (1, .06)], u); ctr = lambda u: c + d*L*u + n*seno_*L*u*u
    def sec(u): p = ctr(u); g = f(u); return np.array([p + s*w*g*sesgo, p - n*.012*min(1, g*1.6), p - s*w*g, p + n*.010*min(1, g*1.6)])
    def col(u0, u1):
        def g(u, k, q, nn):
            u = mz(u0, u1, u)
            if k in (2, 3): return noche(idx, float(u))
            if u > .955: return P0
            b = int(u*11 + .001) % 2; return mz(P2, P1, .5*(k == 0)) if b else mz(P4, P3, .35 + .3*(k == 0))
        return g
    i0 = us.index(.50); m.pieza(nb, c, padre); m.loft([sec(u) for u in us[:i0 + 1]], col(0, .5), jit=.05, jit_p=.04); m.tubo([ctr(u) + n*(.012 + .000) for u in (.02, .26, .50)], [.0075, .0065, .0055], O1, 'Metal', n=3, jit=0); m.tubo([ctr(u) - n*.013 for u in (.02, .26, .50)], [.009, .008, .006], P0, n=3, jit=0)
    az = az or random.Random(idx); pts = [(az.uniform(.18, .92), az.uniform(-.62, .50)) for _ in range(estrellas)]
    def pinta(u, x):
        g = f(u); p = ctr(u) - s*w*g*(-x) + n*.0125*(1 - abs(x)); r = az.choice((.007, .009, .013, .018)); chispita(m, p, n, r, 'Chispa' if az.random() < .35 else 'Brillo', az.uniform(0, 1.5))
    for u, x in pts:
        if u < .5: pinta(u, x)
    m.pieza(npu, ctr(.5), nb); m.loft([sec(u) for u in us[i0:]], col(.5, 1), jit=.05, jit_p=.04); m.tubo([ctr(u) + n*.012 for u in (.50, .74, .95)], [.0055, .0045, .002], O1, 'Metal', n=3, jit=0); m.tubo([ctr(u) - n*.013 for u in (.50, .74, .95)], [.006, .005, .002], P0, n=3, jit=0)
    for u, x in pts:
        if u >= .5 and not (fase is not None and .70 < u < .92): pinta(u, x)
    if fase is not None: fase_luna(m, ctr(.81) + n*.014 - s*w*.10, n, -d, w*.66, fase)
def cobertera(m, p, d, n, L, w, a, b, i, estrella_=False, borde=None):
    """Pluma corta de las que tapan el brazo: dos colores por fuera, noche por dentro."""
    s = np.cross(n, d); q = lambda u, g, z: (lambda o: np.array([o + s*w*g, o - n*.018*g, o - s*w*g, o + n*.012*g]))(p + d*L*u + n*z)
    m.loft([q(0, .5, 0), q(.30, 1, 0), q(.68, .96, 0), q(.90, .55, 0), q(1, .04, 0)], lambda u, k, c, nn: noche(i, u*.4) if k in (2, 3) else ((borde if borde is not None else b) if u > .60 else a), jit=.05, jit_p=.06)
    if estrella_: chispita(m, p + d*L*.62 + n*.014, n, .010, 'Chispa' if i % 3 else 'Brillo', i*.7)
def ala(m, sg):
    l = 'D' if sg > 0 else 'I'; H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d_ = V(sg, 0, 0); az = random.Random(60 + sg); m.pieza('Hombro' + l, (sg*.200, 1.200, -.02), 'Torso')
    # hombrera: tres hojas de paño con filo de oro y una luna de broche
    m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=12, fase=.5) for x, y, z, a, b in ((.150, 1.150, -.01, .110, .150), (.260, 1.180, -.015, .150, .172), (.360, 1.185, -.03, .150, .160), (.440, 1.175, -.04, .100, .110), (.475, 1.170, -.05, .030, .040))], tono_pano)
    for j, (x, L, w) in enumerate(((.200, .285, .165), (.240, .275, .150))):
        for g in (-50, 0, 50): a = math.radians(g); o = V(sg*x, 1.265 - .010*j, math.sin(a)*.11 - .02); dd = uni(V(sg, -.38, math.sin(a)*.72)); nn = uni(V(sg*.35, 1, math.sin(a)*.8)); m.mechon(o + nn*(.018 + .012*j), dd, L, w*.62, .030, R1 if j else R2, R2, arriba=nn, dobla=-Y*.42, quilla=.3, punta=('Metal', O1), perfil=((0, .60), (.35, 1), (.74, .80), (1, 0)))
    m.pieza('Brazo' + l, H, 'Hombro' + l); pl = lambda u, k, c, n: mz(P2, P3, .3 + .4*(n[2] < 0)); m.hueso(H - d_*.02, C + d_*.02, [(0, .080, .078, .078), (.3, .092, .088, .088), (.8, .080, .076, .076), (1, .068, .066, .066)], pl, lado=Y, n=9)
    m.pieza('Antebrazo' + l, C, 'Brazo' + l); m.hueso(C - d_*.02, W + d_*.01, [(0, .068, .066, .066), (.25, .078, .072, .072), (.8, .060, .056, .056), (1, .050, .048, .048)], pl, lado=Y, n=9)
    mano(m, l, sg, W); L = ALA.setdefault(l, []); mu = lambda a, b, t: mz(a, b, t)
    # terciarias, secundarias y primarias: (nombre, pieza de la que cuelga, desde qué parte, largo, tipo)
    for i in range(3): t = .18 + .30*i; p = mu(H, C, t); n = f'Ter{l}{i}'; hoja_ala(m, n, n + 'b', 'Brazo' + l, p, uni(CAE + V(-sg*(.10 - .05*i), 0, 0)), DENTRO, .640 + .03*i, .098, i, az=az, seno_=.03); L.append((n, 'T', i, 'Brazo' + l))
    for i in range(8): t = .03 + .128*i; p = mu(C, W, t); n = f'Sec{l}{i}'; hoja_ala(m, n, n + 'b', 'Antebrazo' + l, p, uni(CAE + V(sg*.012*i, 0, 0)), DENTRO, .720 + .016*i, .086, 3 + i, az=az); L.append((n, 'S', i, 'Antebrazo' + l))
    hd = EJES_MANO[l][0]
    for i in range(9):
        a = math.radians(8 + 9.6*i); p = W + hd*(.010 + .0135*i); n = f'Pri{l}{i}'; dd = uni(CAE*math.cos(a) + d_*math.sin(a)); Lp = (.830, .870, .905, .930, .945, .945, .925, .885, .820)[i]
        hoja_ala(m, n, n + 'b', 'Mano' + l, p, dd, DENTRO, Lp, .080 - .002*i, 11 + i, fase=(i + .5)/9 if sg > 0 else 1 - (i + .5)/9, az=az, sesgo=.60); L.append((n, 'P', i, 'Mano' + l))
    # coberteras: tres placas (brazo, antebrazo, mano) que se acomodan al plano del ala
    for nom, pa, a, b, k, LL, i0 in (('b', 'Brazo' + l, H, C, 5, .30, 0), ('a', 'Antebrazo' + l, C, W, 7, .33, 5), ('m', 'Mano' + l, W, W + hd*.135, 3, .33, 12)):
        m.pieza(f'Cob{l}{nom}', a, pa); D = b - a
        for j, (dy, f, kk, z) in enumerate(((-.045, 1.0, k, -.012), (.000, .70, k + 1, -.030), (.066, .44, k + 1, -.050))):                 # por fuera, en tejas
            for i in range(kk):
                t = (i + .5)/kk; an = math.radians((52*t if nom == 'm' else 0) + 4); dd = uni(CAE*math.cos(an) + d_*math.sin(an)); cobertera(m, a + D*t + Y*dy + Z*z, dd, DENTRO, LL*f*(1 + .06*az.uniform(-1, 1)), .056 if nom != 'm' else .046, (P3, P2, P1)[j] if (i + j) % 2 else (P4, P3, P2)[j], (P1, P0, P0)[j], i0 + i, borde=(P1, P0, O1)[j])
        for j, (dy, f, z) in enumerate(((-.040, .84, .062), (.020, .62, .082), (.066, .42, .074))):                                      # por dentro, noche con estrellas
            for i in range(k): t = (i + .5)/k; an = math.radians((52*t if nom == 'm' else 0) + 4); dd = uni(CAE*math.cos(an) + d_*math.sin(an)); cobertera(m, a + D*t + Y*dy + Z*(z if nom != 'm' else z*.75), dd, DENTRO, LL*f, .062, V3, V2, i0 + i + j, estrella_=(i + j) % 2 == 0)
        m.tubo([a - D*.02 + Y*.078 - Z*.004, a + D*.5 + Y*.084 - Z*.004, b + Y*(.070 if nom != 'm' else .050) - Z*.004], [.012, .013, .011 if nom != 'm' else .004], O1, 'Metal', n=5)          # filo de oro
def tono_pano(u, k, c, n): return R1 if k % 2 else mz(R1, R2, .5)
def mano(m, l, sg, W):
    """Mano de pájaro: palma emplumada, tres dedos con garra y un pulgar."""
    d, n = V(sg, 0, 0), Z.copy(); s = np.cross(n, d)*sg; EJES_MANO[l] = (d, n, s); m.pieza('Mano' + l, W, 'Antebrazo' + l); b = lambda t, hs, hn, f=.45, cn=0: biselada(W + d*t + n*cn, s, n, hs, hn, f)
    m.loft([b(-.020, .048, .044), b(.014, .058, .050), b(.056, .072, .052), b(.092, .074, .046), b(.108, .064, .034)], lambda u, k, c, nn: mz(H1, H2, .4) if np.dot(nn, n) > .3 else P3, jit=.05); m.loft([b(-.030, .058, .054), b(-.018, .066, .060), b(.006, .066, .060), b(.016, .056, .050)], O1, 'Metal', jit=.03)
    A = W + d*.100; m.pieza('Dedos' + l, A, 'Mano' + l); cu = math.radians(14)
    def tramo(p, a, L, r0, r1, col, tapas=(True, True)):
        dd = uni(d*math.cos(a) + n*math.sin(a)); nn = uni(np.cross(s, dd)); m.loft([ovalo(p + dd*L*t, s, nn, r0*(1 - t) + r1*t if 0 < t < 1 else (r0 if t == 0 else r1)*.86, (r0*(1 - t) + r1*t)*(.95 if 0 < t < 1 else .82), n=8, p=2.2, fase=.5) for t in (0, .22, .78, 1)], col, 'Pelo', tapas, jit=.04); return p + dd*L
    fin = []
    for q, L, r in ((.050, .062, .0270), (0, .068, .0285), (-.050, .060, .0262)): tramo(A + s*q - d*.014, cu*.4, .038, r*1.18, r*1.14, H2); fin.append((tramo(A + s*q, cu, L, r, r*.95, H1), r))
    B = A + uni(d*math.cos(cu) + n*math.sin(cu))*.063; m.pieza('Puntas' + l, B, 'Dedos' + l)
    for p, r in fin: e = tramo(p - d*.004, cu*2.6, .044, r*.98, r*.84, H1); dd = uni(d*math.cos(cu*3) + n*math.sin(cu*3)); m.mechon(e - dd*.012, dd, .072, r*.72, r*.80, U1, U0, arriba=uni(np.cross(s, dd))*-1, dobla=n*.55, quilla=1.0, mat='Metal', jit_p=.02)
    T = W + s*.056 + d*.024 + n*.014; m.pieza('Pulgar' + l, T, 'Mano' + l); td = uni(s*.62 + d*.62 + n*.42); tn = uni(np.cross(td, np.cross(n, td))); ts = np.cross(td, tn); q = lambda t, r: ovalo(T + td*t, ts, tn, r, r, n=8, p=2.2, fase=.5); m.loft([q(-.014, .026), q(.004, .034), q(.040, .031), q(.078, .027), q(.092, .020)], H1); m.mechon(T + td*.080, td, .070, .019, .021, U1, U0, arriba=-tn, dobla=tn*.5, quilla=1.0, mat='Metal', jit_p=.02)


# ------------------------------------------------------------------------------ patas: largas y flacas bajo la túnica, con medias a rayas
INGLE, TOBILLO = V(.165, .560, .010), V(.205, .110, -.030); _a, _b = .385, .425
def _rodilla(): d = TOBILLO - INGLE; D = np.linalg.norm(d); u = d/D; x = (_a*_a - _b*_b + D*D)/(2*D); h = math.sqrt(_a*_a - x*x); q = V(.10, .05, 1); q = uni(q - u*np.dot(q, u)); return INGLE + u*x + q*h
RODILLA = _rodilla()
def pierna(m, sg):
    l = 'D' if sg > 0 else 'I'; H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R); az = random.Random(80); m.pieza('Muslo' + l, H, 'Cadera'); m.hueso(H - d*.05, R + d*.01, [(0, .070, .070, .070), (.2, .118, .118, .114), (.55, .110, .110, .106), (.85, .078, .080, .076), (1, .056, .058, .054)], lambda u, k, c, n: mz(P1, P2, .3 + .4*u), n=10)
    S, N = marco(d, Z)
    for j, t in enumerate((.10, .32, .54, .76)):
        for i in range(7): g = 2*math.pi*(i + .5*(j % 2))/7; o = S*math.cos(g) + N*math.sin(g); m.mechon(H + d*_a*t + o*(.100 - .030*t), uni(d + o*.22), .130, .046, .022, P1, P2, arriba=o, quilla=.3, punta=('Pelo', P3))
    m.pieza('Canilla' + l, R, 'Muslo' + l); S, N = marco(e, Z); q = lambda t, r: ovalo(R + e*_b*t, S, N, r, r, n=9, p=2.1, fase=.5)
    m.loft([q(-.05, .040), q(.0, .054), q(.10, .052)], P2)
    for i in range(7): t0 = .10 + .115*i; r = .058 - .0022*i; m.loft([q(t0, r*.90), q(t0 + .012, r*1.05), q(t0 + .100, r*1.02), q(t0 + .115, r*.90)], F1 if i % 2 == 0 else W0, jit=.04)          # la media
    m.loft([q(.085, .056), q(.092, .068), q(.125, .068), q(.135, .056)], F2, jit=.03)
    pie_(m, l, sg, K)
def pie_(m, l, sg, K):
    m.pieza('Pie' + l, K, 'Canilla' + l); y = K[1]; m.loft([ovalo(V(K[0], y - .012, K[2] + .0), X, Z, .046, .046, n=9, p=2.1, fase=.5), ovalo(V(K[0], y - .052, K[2] + .012), X, Z, .060, .066, n=9, p=2.1, fase=.5), ovalo(V(K[0], .028, K[2] + .030), X, Z, .066, .082, n=9, p=2.1, fase=.5), ovalo(V(K[0], .008, K[2] + .030), X, Z, .050, .066, n=9, p=2.1, fase=.5)], lambda u, k, c, n: F1 if u < .35 else W0 if u < .6 else H1, jit=.04)
    def dedo(p, d, L, r, garra=.105):
        s, n = marco(d, Y); q = lambda t, z, f: ovalo(p + d*L*t + Y*z, s, n, r*f, r*f*.92, r*f*.80, n=8, p=2.2, fase=.5); m.loft([q(-.05, .004, .8), q(.12, .010, 1.02), q(.40, .010, .90), q(.55, .018, 1.12), q(.80, .008, .92), q(1.0, .002, .74)], lambda u, k, c, nn: H0 if nn[1] > .6 else H1 if nn[1] > -.3 else H2, jit=.04)
        m.mechon(p + d*L*.94 + Y*.010, uni(d + Y*.18), garra, r*.62, r*.80, U1, U0, arriba=Y, dobla=-Y*.52, quilla=.9, mat='Metal', jit_p=.02)
    dedo(V(K[0], .036, K[2] - .010), uni(V(-sg*.10, 0, -1)), .085, .030, .085)
    m.pieza('Garra' + l, V(K[0], .036, K[2] + .075), 'Pie' + l)
    for a, L in ((-30, .135), (2, .165), (33, .140)): dedo(V(K[0], .036, K[2] + .055), polar(sg*a + sg*8), L, .034)


# ------------------------------------------------------------------------------ el bastón: una pluma gigante de escribir
VANO = [.46, .74, 1.00]; VANO_FIN = 1.28; NIB = -1.075; VANO_PUNTA = []
def baston(m):
    d, n, s = EJES_MANO['D']; W = MUNECA; g = W + d*.092 + n*.056; a, b = Y.copy(), Z.copy(); t = np.cross(a, b); EJES['Baston'] = (a, b, t, g); m.pieza('Baston', g, 'ManoD'); P = lambda u, v=0, w=0: g + a*u + b*v + t*w
    an = lambda u, r: ovalo(P(u), t, b, r, r, n=8, p=2.1, fase=.5); m.loft([an(-.800, .026), an(-.30, .031), an(.10, .030), an(.46, .024)], lambda u, k, c, nn: mz(P0, P1, .5*(k % 2)), jit=.03)
    for u in (-.36, -.30, -.10, .12, .34): m.loft([an(u - .014, .030), an(u - .008, .038), an(u + .008, .038), an(u + .014, .030)], O1, 'Metal')
    for i in range(7): u = -.082 + .026*i; m.loft([an(u - .002, .032), an(u + .004, .038), an(u + .018, .038), an(u + .024, .032)], F2 if i % 2 else F1)          # empuñadura de cuero
    # plumín de oro con su raja y una gota de tinta en la punta
    m.loft([an(-.760, .036), an(-.775, .044), an(-.820, .044), an(-.835, .034)], O2, 'Metal'); q = lambda u, w, h, v=0: np.array([P(u, v) + t*w, P(u, v + h), P(u, v) - t*w, P(u, v - h*.55)]); m.loft([q(-.830, .032, .026), q(-.880, .056, .030), q(-.945, .054, .026), q(-1.010, .026, .016), q(NIB, .003, .004)], O0, 'Metal', jit=.03)
    for v in (1, -1): m.tubo([P(-.905, v*.030 if v > 0 else -.018), P(-.985, v*.020 if v > 0 else -.013), P(NIB + .01, v*.006)], [.005, .004, .002], U2, n=4, jit=0)
    m.gema(P(-.900, .028), b, .014, .006, U2, 'Pelo', n=8); m.gema(P(NIB - .004), a, .016, .020, V0, 'Magia', n=6, h2=.030)
    # cuna de luna con la perla flotando
    A = []
    for i in range(15): an_ = math.radians(-212 + 244*i/14); A.append((t*math.cos(an_) + a*math.sin(an_), math.sin(math.pi*i/14)**.6))
    c = P(.300, .0); r = .128; m.loft([np.array([c + o*(r + .024*f), c + o*(r - .004) + b*.024*f, c + o*(r - .036*f), c + o*(r - .004) - b*.024*f]) for o, f in A], O0, 'Metal', jit=.03)
    m.pieza('Perla', c + b*.050, 'Baston'); bola(m, c + b*.050, .066, lambda u, k, cc, nn: E0 if nn[1] > -.2 else E1, 'Luna', n=12, filas=(-.95, -.7, -.3, .15, .55, .9), jit=0); aro(m, c + b*.050, uni(V(.3, 1, .25)), .100, .006, O1, 'Metal', n=18, n2=4)
    # la pluma: tres tramos con barbas; runas que brillan a lo largo del raquis
    ant = 'Baston'; curv = lambda u: P(u, -.16*max(0, (u - .46)/.8)**2); VANO_PUNTA.clear(); VANO_PUNTA.append(curv(VANO_FIN))
    for i, u0 in enumerate(VANO):
        u1 = (VANO + [VANO_FIN])[i + 1]; m.pieza(f'Vano{i}', curv(u0), ant); ant = f'Vano{i}'; m.tubo([curv(mz(u0, u1, f)) for f in (-.05, .5, 1.02)], [.024 - .007*i, .021 - .007*i, .017 - .007*i if i < 2 else .002], P0, n=6)
        for lado in (1, -1):
            K = 6 if i < 2 else 5
            for k in range(K):
                u = mz(u0, u1, (k + .2)/K); z = (u - .46)/(VANO_FIN - .46); w = .285*math.sin(math.pi*min(1, .16 + .80*z))**.75; da = uni(t*lado*(1.0 - .30*z) + a*(.62 + .85*z)); m.mechon(curv(float(u)) + t*lado*.010, da, w*1.18, .036, .016, R3 if k % 2 else R4, (R1 if k % 2 else R2) if (k + i) % 3 else O1, arriba=b, dobla=a*.30 - b*.10, quilla=1.0, perfil=((0, .5), (.35, 1), (.74, .85), (1, 0)), jit_p=.05)
        for k in range(2):
            u = mz(u0, u1, .28 + .46*k); p = curv(float(u))
            for v in (1, -1): chispita(m, p + b*v*(.030 - .006*i), b*v, .015, 'Magia', 0, V0, 2.0)


# ------------------------------------------------------------------------------ libros vivos
LIBROS = {'A': dict(c=V(-1.02, 1.62, -.30), w=.255, h=.350, g=.052), 'B': dict(c=V(-.86, 1.02, .62), w=.225, h=.300, g=.036), 'C': dict(c=V(.78, 1.92, .30), w=.130, h=.172, g=.026)}
def libro(m, k):
    """Molde: abierto de par en par, con las hojas hacia +Z. Cada mitad gira en su lado del lomo; dos hojas sueltas se dan vuelta."""
    q = LIBROS[k]; c, w, h, g = q['c'], q['w'], q['h'], q['g']; n = 'Libro' + k; a, b, ca, cb = {'A': (L1, L2, O1, O2), 'B': (T2, T3, O0, O1), 'C': (F1, F2, W1, O1)}[k]; m.pieza(n, c, NOMBRE); az = random.Random(7)
    m.caja(c - Z*.006, X, Y, Z, (g*1.02, h, .012), b, b=.3)
    for y in (-.62, 0, .62): m.caja(c + Y*h*y - Z*.012, X, Y, Z, (g*1.10, h*.06, .014), ca, 'Metal', b=.3)
    for l, sg in (('D', 1), ('I', -1)):
        p = c + X*sg*g; m.pieza(f'{n}{l}', p, n); m.caja(p + X*sg*w/2 - Z*.006, X, Y, Z, (w/2, h, .011), a, b=.35, jit=.03)
        m.loft([biselada(p + X*sg*(w*.47) + Z*z, X, Y, w*.45*f, h*.93, .10) for z, f in ((.004, 1), (g*.55, 1), (g*.94, .97))], lambda u, kk, cc, nn: W0 if nn[2] > .8 else (W1 if kk % 2 else W2), tapas=(False, True), jit=.03)
        for j in range(5):                                                                                            # renglones, y en el atlas un mapa de estrellas
            if k != 'B': y = h*(.66 - .30*j); m.caja(p + X*sg*w*.46 + Y*y + Z*(g*.94 + .001), X, Y, Z, (w*.33*(1 if j % 2 else .8), .006 if k == 'C' else .009, .002), L3 if k == 'A' else F3, b=.2, jit=.0)
        if k == 'B':
            P_ = [(p + X*sg*w*x + Y*h*y + Z*(g*.94 + .004)) for x, y in ((.18, .55), (.45, .70), (.72, .38), (.52, .02), (.24, -.30), (.62, -.55), (.80, -.20))]
            for u, v in ((0, 1), (1, 2), (2, 3), (3, 4), (3, 6), (6, 5)): m.tubo([P_[u], P_[v]], [.0035]*2, T1, 'Luna', n=3, jit=0)
            for j, z in enumerate(P_): chispita(m, z + Z*.002, Z, .020 if j % 3 == 0 else .013, 'Luna' if j % 2 else 'Chispa')
        for y in (1, -1):                                                                                             # cantoneras
            o = p + X*sg*(w - .030 - .0) + Y*y*(h - .036) - Z*.010; m.caja(o, X, Y, Z, (.040 if k != 'C' else .024, .044 if k != 'C' else .028, .016), ca, 'Metal', b=.5)
        fuera = p + X*sg*w*.50 - Z*.020
        if k == 'A':
            for j in range(6): y = h*(-.78 + .312*j); m.mechon(p + X*sg*(w*.90) + Y*(y + (.15*h if l == 'I' else 0)*.9) + Z*g*.55, V(sg*.22, 0, 1), .080 + .020*(j % 2), .024, .020, W0, G0, arriba=X*sg, dobla=X*-sg*.20, quilla=.8, jit_p=.02)          # colmillos
            if l == 'D':                                                                                              # el ojo de la tapa
                disco(m, fuera, -Z, .098, .014, O1, n=16, col_canto=O2); m.gema(fuera - Z*.012, -Z, .080, .020, G0, 'Ojo', n=14, h2=.004); m.pieza('OjoLibro', fuera - Z*.020, f'{n}D'); m.gema(fuera - Z*.030, -Z, .046, .012, V0, 'Magia', n=12, h2=.004); m.gema(fuera - Z*.040, -Z, .020, .008, U2, 'Pelo', n=6, h2=.004, aplana=2.4)
                m.pieza('ParLibro', fuera - Z*.014, f'{n}D'); R = .090
                for s_ in (1, -1): m.loft([np.array([fuera - Z*.014 + X*math.cos(a_)*R*f + Y*s_*(.018 + math.sin(a_)*R*f*.84) - Z*(.034*(1 - f) + .004) for a_ in (math.pi*i/8 for i in range(9))]) for f in (1, .72, .30)], L1 if s_ > 0 else L2, tapas=(False, True), jit=.03)
            else: estrella(m, fuera, .085, .012, O1, 'Metal', 6, .5, eje=-Z); aro(m, fuera, -Z, .105, .010, O2, n=16, n2=4)
        elif k == 'B': aro(m, fuera, -Z, .084, .008, O1, n=16, n2=4); estrella(m, fuera, .080, .014, O0, 'Metal', 4, .30, eje=-Z); aro(m, fuera, -Z, .050, .006, O2, n=12, n2=4)
        else:                                                                                                         # el librito tiene cara: dos ojitos
            for x in (.034, -.034): m.gema(fuera + X*x + Y*.020, -Z, .020, .008, U2, 'Pelo', n=8, h2=.002, aplana=1.5); m.gema(fuera + X*(x + .006) + Y*.034 - Z*.007, -Z, .007, .004, G0, 'Brillo', n=5, h2=.002)
            m.tubo([fuera + V(-.016, -.030, -.004), fuera + V(0, -.040, -.006), fuera + V(.016, -.030, -.004)], [.004]*3, U2, n=4)
            for x in (.060, -.060): m.gema(fuera + X*x - Y*.012, -Z, .013, .003, F0, 'Pelo', n=6, h2=.002)
    for j in range(2):                                                                                                # hojas sueltas
        o = c + Z*g*.90; m.pieza(f'{n}H{j}', o, n); s_ = [(0, 0), (.30, .030), (.62, .036), (.92, .010)]; A_ = np.array([[o + X*w*x + Y*y*h*.90 + Z*z for y in (-1, 1)] for x, z in s_])
        for u in range(3):
            t = np.array([A_[u, 0], A_[u + 1, 0], A_[u + 1, 1], A_[u, 1]]); nn = uni(np.cross(t[1] - t[0], t[3] - t[0])); m.cara(t, nn, W0, 'Pelo'); m.cara(t[::-1], -nn, W1, 'Pelo')
    if k == 'A': o = c - Y*h*.96 + Z*g*.5; m.pieza('Lengua', o, n); m.loft([biselada(o - Y*y + Z*z, X, Z, x, .007, .3) for y, z, x in ((-.02, 0, .026), (.08, .010, .028), (.17, .030, .024), (.23, .046, .006))], LENGUA, jit=.03)          # el marcador es la lengua
    if k == 'A':                                                  # y la de verdad, que solo asoma cuando muerde
        o = c + Z*g*.35; q = lambda z, y, x, h_: biselada(o + Z*z + X*y, Y, uni(X + Z*-y*.6), x, h_, .45)
        m.pieza('Sinhueso', o, n, .002); m.loft([q(0, 0, .044, .016), q(.09, .012, .056, .020), q(.180, .016, .058, .018)], [F2, LENGUA], jit=.03); m.pieza('Sinhueso2', o + Z*.17, 'Sinhueso'); m.loft([q(.165, .015, .057, .018), q(.29, .004, .056, .016), q(.40, -.026, .044, .013), q(.47, -.064, .012, .006)], [LENGUA, F0], jit=.03)


# ------------------------------------------------------------------------------ efectos: esperan escondidos en el centro
def medialuna(m, c, R, h, col, mat, a0=-128, a1=128, hondo=.62, K=16, eje=Z, arriba=Y, borde=None):
    """Luna creciente con filo: gruesa al medio, en punta a los lados."""
    S, N = marco(eje, arriba); e = uni(eje); secs = []
    for i in range(K + 1): a = math.radians(mz(a0, a1, i/K)); f = math.sin(math.pi*i/K)**.75; o = S*math.cos(a) + N*math.sin(a); secs.append(np.array([c + o*R, c + o*(R - hondo*R*f*.42) + e*h*f, c + o*(R - hondo*R*f), c + o*(R - hondo*R*f*.42) - e*h*f]))
    m.loft(secs, (lambda u, k, cc, nn: borde if borde is not None and k in (0, 3) else col), mat, jit=0, jit_p=0)
def chispazo(m, c, mats=('Brillo', 'Luna'), cols=(G0, E1)):
    """El destello del golpe: púas de luz hacia todos lados."""
    for n, fase, largos, w, col, mt in ((15, 0, (.33, .20, .26), .052, cols[0], mats[0]), (12, 1.1, (.48, .30, .38), .034, cols[1], mats[1])):
        for k in range(n): y = 1 - 2*(k + .5)/n; a = fase + k*2.39996; r = math.sqrt(1 - y*y); d = V(r*math.cos(a), y, r*math.sin(a)); L = largos[k % 3]; m.tubo([c - d*.02, c + d*L*.22, c + d*L], [w*.5, w, 0], col, mt, n=4, jit=0)
def murcielago(m, i, o):
    """Murciélago de tinta: gota negra con ojos de luz y alas en picos."""
    n = f'Murci{i}'; m.pieza(n, o, NOMBRE, .002); bola(m, o, (.050, .046, .078), lambda u, k, c, nn: mz(V2, V4, .5 - .5*nn[1]), n=8, eje=Y, filas=(-.95, -.6, 0, .6, .95)); bola(m, o + V(0, .016, .076), .040, V4, n=8, eje=Z, filas=(-.95, -.5, .2, .7, .97))
    for sg in (1, -1):
        m.mechon(o + V(sg*.020, .042, .070), V(sg*.35, 1, -.1), .060, .016, .012, V4, V2, arriba=Z); m.gema(o + V(sg*.017, .024, .110), Z, .010, .006, V0, 'Magia', n=5)
        a = o + V(sg*.036, .010, .010); m.pieza(n + ('D' if sg > 0 else 'I'), a, n); Q = [a + V(0, 0, .050), a + V(sg*.120, .030, .070), a + V(sg*.270, .0, -.010), a + V(sg*.190, 0, -.040), a + V(sg*.160, 0, -.085), a + V(sg*.095, 0, -.050), a + V(sg*.050, 0, -.085), a + V(0, 0, -.045)]; c = a + V(sg*.10, .010, .0)
        for u in range(len(Q)):
            t = np.array([c, Q[u], Q[(u + 1) % len(Q)]]); nn = uni(np.cross(t[1] - t[0], t[2] - t[0])); m.cara(t, nn, mz(V3, V2, .5*(u % 2)), 'Pelo'); m.cara(t[::-1], -nn, mz(V3, V2, .5*(u % 2)), 'Pelo')
        m.tubo([Q[0], Q[1], Q[2]], [.008, .008, .002], V1, 'Magia', n=4, jit=0)
def humo_magico(m, o, r, i, az):
    """Bocanada de hechizo: muchas bolitas, redonda y con luz propia, para que no parezca una piedra."""
    c = ((V1, V2), (V0, V1), (V2, V3))[i % 3]; g = math.pi*(3 - math.sqrt(5)); bola(m, o, r*.72, lambda u, k, cc, nn: mz(c[1], c[0], .5 + .5*nn[1]), 'Nube', n=8, eje=uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), filas=(-.95, -.55, 0, .55, .95), jit=.03)
    for k in range(7): y = 1 - 2*(k + .5)/7; q = math.sqrt(1 - y*y); d = V(q*math.cos(g*k + i), y*.8 + .1, q*math.sin(g*k + i)); bola(m, o + d*r*.62, r*az.uniform(.36, .54), lambda u, kk, cc, nn: mz(c[1], c[0], .5 + .5*nn[1]), 'Nube', n=7, eje=d, filas=(-.9, -.4, .3, .85), jit=.03)
def _runa():
    """La runa que escribe en el aire: una luna y una estrella, de un solo trazo cada una."""
    a = [V(math.cos(g)*.25 - .05, math.sin(g)*.27, 0) for g in (math.radians(62 + 236*i/6) for i in range(7))]; b = [V(.13 + .125*math.sin(4*math.pi*i/5), .02 + .125*math.cos(4*math.pi*i/5), 0) for i in range(6)]; return [(p, q) for p, q in zip(a[:-1], a[1:])] + [(p, q) for p, q in zip(b[:-1], b[1:])]
RUNA = _runa()
CORONA = uni(V(-.332, .25, .911))                                                                                   # hacia dónde mira la corona: al que está adelante, un poco para arriba
def efectos(m):
    o = V(0, 1.10, 0); az = random.Random(17); esc = lambda n, p=o, pa=NOMBRE: m.pieza(n, p, pa, .002)
    for i in range(3): esc(f'Luna{i}'); medialuna(m, o, .235, .040, E0, 'Luna', borde=G0); esc(f'Halo{i}'); medialuna(m, o - Z*.0, .285, .010, E1, 'Luna', hondo=.20)                                    # lunas que corta y lanza
    for i in range(5): murcielago(m, i, o)
    for i in range(10): esc(f'Gota{i}'); r = az.uniform(.026, .052); m.loft([ovalo(o + Y*y*r, X, Z, x*r, x*r, n=7, p=2, fase=.5) for y, x in ((-1.0, .30), (-.7, .85), (-.1, 1.0), (.7, .55), (1.7, .0))], V1 if i % 2 else V4, 'Magia' if i % 2 else 'Pelo', jit=0)
    esc('Charco'); az2 = random.Random(4); R = [.40*(1 + .22*math.sin(5*a + 1) + .10*az2.uniform(-1, 1)) for a in (2*math.pi*k/22 for k in range(22))]
    for f0, h, col, mt in ((1.0, .010, V4, 'Pelo'), (.80, .018, V3, 'Pelo')): m.loft([np.array([o + V(math.cos(2*math.pi*k/22)*R[k]*f, y, math.sin(2*math.pi*k/22)*R[k]*f) for k in range(22)]) for f, y in ((f0, 0), (f0*.96, h))], col, mt, jit=0)
    for i in range(12): esc(f'Estre{i}'); r = az.uniform(.026, .058); estrella(m, o, r, r*.30, G0 if i % 3 else O0, 'Brillo' if i % 3 else 'Chispa', 4, .28)                                                                      # la noche que se derrama
    for i in range(7): esc(f'Hoja{i}'); q = [o + V(x, .010*math.sin(x*30 + i), z) for x, z in ((-.075, -.10), (.075, -.10), (.078, 0), (.075, .10), (-.075, .10), (-.078, 0))]; t = np.array(q); nn = uni(np.cross(t[1] - t[0], t[3] - t[0])); m.cara(t, nn, W0, 'Pelo'); m.cara(t[::-1], -nn, W1, 'Pelo'); [m.caja(o + V(0, .012, z), X, Y, Z, (.050, .002, .004), L3, b=.2, jit=0) for z in (-.05, -.01, .03)]          # páginas
    for i in range(6): esc(f'Plumon{i}'); c0, c1 = ((P1, P3), (P0, P2), (P2, P4))[i % 3]; m.mechon(o - Z*.075, Z, .150, .030, .012, c0, c1, arriba=Y, dobla=Y*.45, quilla=.5)
    for i in range(3):                                            # la estela de cada luna
        esc(f'Cola{i}')
        for x, L, w, col, mt in ((-.17, .62, .015, E1, 'Luna'), (-.075, .98, .024, E1, 'Luna'), (.0, 1.30, .030, G0, 'Brillo'), (.085, .90, .022, E1, 'Luna'), (.175, .55, .014, V0, 'Magia')): m.tubo([o + X*x - Z*abs(x)*.5, o + X*x*.8 - Z*(L*.25 + abs(x)*.5), o + X*x*.45 - Z*L], [w*.35, w, 0], col, mt, n=4, jit=0)
    for i in range(12): esc(f'Humo{i}'); humo_magico(m, o, .105, i, az)
    for i in range(5): esc(f'Humito{i}'); nube(m, o, .050, (G1, G2), az, n=7)                                                                              # al apagarse cada vela
    for i in range(6): esc(f'Polvo{i}'); nube(m, o, .090, (P1, P3), az)
    esc('Choque'); chispazo(m, o); esc('ChoqueV'); chispazo(m, o, ('Luna', 'Magia'), (E0, V0))
    for i in range(3): esc(f'Destello{i}'); estrella(m, o, .150, .020, G0, 'Brillo', 4, .16)
    esc('Admira'); m.loft([ovalo(o + Y*y, X, Z, r, r, n=8, p=2.3, fase=.5) for y, r in ((-.05, .030), (-.03, .044), (.22, .066), (.25, .050))], rgb('#ff4a3a'), 'Alerta', jit=0); bola(m, o - Y*.130, .046, rgb('#ff4a3a'), 'Alerta', n=8, jit=0)
    for i, (p, q) in enumerate(RUNA): d = q - p; esc(f'Trazo{i}', o + p); m.tubo([o + p - d*.08, o + p + d*.25, o + p + d*.75, o + p + d*1.08], [.004, .020, .020, .004], V0, 'Magia', n=5, jit=0); m.tubo([o + p + d*.05 + Z*.012, o + p + d*.95 + Z*.012], [.007, .007], G0, 'Brillo', n=4, jit=0)          # la runa que escribe
    for i in range(3):                                            # zeta: dos barras y una diagonal
        esc(f'Zeta{i}'); dz = uni(V(.13, .15, 0)); [m.caja(o + V(0, y, 0), X, Y, Z, (.088, .021, .020), E0, 'Luna', b=.3, jit=0) for y in (.082, -.082)]; m.caja(o, dz, np.cross(Z, dz), Z, (.098, .021, .016), E1, 'Luna', b=.3, jit=0)
    esc('Burbuja'); bola(m, o + Y*.10, .10, mz(E0, T0, .4), 'Metal', n=12, filas=(-.96, -.75, -.4, 0, .4, .75, .96)); chispita(m, o + V(.045, .15, .080), uni(V(.45, .5, .8)), .022, 'Brillo')
    for i in range(4): esc(f'Vuelta{i}'); (estrella(m, o, .062, .022, O0, 'Chispa', 5, .45) if i % 2 else medialuna(m, o, .062, .018, E0, 'Luna'))                                                     # mareado: lunas y estrellas alrededor
    # el eclipse: círculo de runas en el piso, sol negro con corona, y la columna
    esc('Circulo'); aro(m, o, Y, 1.42, .020, V0, 'Magia', n=48, n2=4, arriba=Z); aro(m, o, Y, 1.16, .012, E1, 'Luna', n=44, n2=4, arriba=Z)
    for k in range(8):
        a = 2*math.pi*k/8; d = V(math.sin(a), 0, math.cos(a)); f = (k + .001)/8; c = o + d*1.29 + Y*.006; S = V(d[2], 0, -d[0]); cr = f <= .5; kk = math.cos(2*math.pi*f); B = [(c + (S*math.cos(b)*(1 if cr else -1) + d*math.sin(b))*.085, c + (S*kk*math.cos(b)*(1 if cr else -1) + d*math.sin(b))*.085) for b in (-math.pi/2 + math.pi*j/8 for j in range(9))]; aro(m, c, Y, .098, .007, E1, 'Luna', n=16, n2=3, arriba=Z)
        for (p, q), (p2, q2) in zip(B[:-1], B[1:]):
            t = [p, p2, q2, q]; z = [t[0]]; [z.append(r) for r in t[1:] if np.linalg.norm(r - z[-1]) > 1e-5]; z = z[:-1] if len(z) > 1 and np.linalg.norm(z[0] - z[-1]) < 1e-5 else z
            if len(z) < 3: continue
            t = np.array(z); nn = np.cross(t[1] - t[0], t[2] - t[0]); (m.cara(t if nn[1] > 0 else t[::-1], Y, E0, 'Luna') if np.linalg.norm(nn) > 1e-9 else None)
    esc('Circulo2'); P_ = [o + V(math.sin(2*math.pi*k/7), 0, math.cos(2*math.pi*k/7))*1.10 for k in range(7)]                                              # estrella de siete puntas que gira al revés
    for k in range(7): m.tubo([P_[k], P_[(k + 3) % 7]], [.013]*2, V0, 'Magia', n=4, jit=0)
    esc('SolNegro'); bola(m, o, .30, V4, n=18, filas=(-.98, -.88, -.66, -.35, 0, .35, .66, .88, .98), jit=0)
    for r_, col, mt in ((.326, G0, 'Brillo'), (.372, O0, 'Chispa')):                                                    # cáscaras vistas por dentro: desde donde se lo mire, el sol negro tiene un borde de luz
        m.loft([ovalo(o + Y*r_*t, X, Z, r_*math.sqrt(1 - t*t), r_*math.sqrt(1 - t*t), n=22, p=2) for t in (-.995, -.92, -.72, -.40, 0, .40, .72, .92, .995)], col, mt, hueco=True, jit=0, jit_p=0)
    LR = (.42, .13, .24, .10, .33, .16, .46, .12, .20, .30, .11, .38, .15, .26); S, N = marco(CORONA, Y)                 # la corona: rayos finos y desparejos; dos ruedas que giran al revés, siempre por fuera del disco
    for nom, n_, k0 in (('Corona', 16, .92), ('Corona2', 24, .46)):
        esc(nom)
        for k in range(n_): a = 2*math.pi*(k + .3*math.sin(k*2.4))/n_; d = S*math.cos(a) + N*math.sin(a); L = LR[(k*(1 if k0 > .5 else 3)) % 14]*k0*(1.25 if k0 > .5 else 1) + .05; largo = k0 > .5; m.mechon(o + d*.415, d, L, .016 + .024*L, .007, G0 if largo else (V0 if k % 2 else O0), (O0 if k % 2 else G0) if largo else (V0 if k % 2 else O0), arriba=CORONA, dobla=np.cross(CORONA, d)*(.10 if largo else -.16), mat=('Brillo' if L > .3 else 'Chispa') if largo else ('Magia' if k % 2 else 'Chispa'), quilla=1, perfil=((0, .8), (.25, 1), (1, 0)), jit=0, jit_p=0)
    # la columna: llamaradas de noche que suben torciéndose, con estrellas pegadas, y adentro un fuego de luna que gira al revés
    az3 = random.Random(31); esc('Columna')
    for k in range(13):
        a = 2*math.pi*k/13; d = V(math.sin(a), 0, math.cos(a)); tg = V(d[2], 0, -d[0]); L = (3.05, 2.05, 3.60, 2.45, 1.65, 3.30, 2.25)[k % 7]; u_ = uni(Y - d*.085 + tg*.12); do = tg*.16 - d*.05; m.mechon(o + d*.93 - Y*.06, u_, L, .285, .150, (V3, V4)[k % 2], (V1, V2, V2)[k % 3], arriba=d, dobla=do, quilla=.5, perfil=((0, .74), (.16, 1), (.40, .88), (.68, .52), (1, 0)), jit=.02, jit_p=.05)
        p = lambda u, l: o + d*.93 - Y*.06 + (u_*u + do*u*u)*L + d*.150*(1 - u)*.6 + tg*l*.285*(1 - u)**.8
        m.tubo([p(.0, .9), p(.30, 1.02), p(.62, .80), p(.93, .2)], [.012, .024, .016, 0], (V0, E1, V0)[k % 3], ('Magia', 'Luna', 'Magia')[k % 3], n=4, jit=0)
        for j in range(4): u = az3.uniform(.05, .72); chispita(m, p(u, az3.uniform(-.55, .45)) + d*.035, d, az3.uniform(.022, .050)*(1 - .4*u), 'Brillo' if j % 2 else 'Chispa', col=G0 if j % 2 else O0)
    esc('Columna2')
    for k in range(9):
        a = 2*math.pi*k/9; d = V(math.sin(a), 0, math.cos(a)); tg = V(d[2], 0, -d[0]); L = (3.5, 2.4, 3.0, 1.9)[k % 4]; m.mechon(o + d*.60 - Y*.05, uni(Y - d*.05 - tg*.14), L, .150, .070, (V0, E1, V1)[k % 3], (E1, G0, V0)[k % 3], arriba=d, dobla=-tg*.20 - d*.04, quilla=1, mat=('Magia', 'Luna', 'Magia')[k % 3], perfil=((0, .7), (.2, 1), (.6, .6), (1, 0)), jit=0, jit_p=0)
    # la onda: un anillo fino con rombos y otro adentro, no una cinta
    esc('Onda'); K = 56; q = lambda r, y: np.array([o + V(math.sin(2*math.pi*k/K)*r, y, math.cos(2*math.pi*k/K)*r) for k in range(K)])
    m.loft([q(1.0, 0), q(.985, .030), q(.958, 0)], E0, 'Luna', tapas=(False, False), jit=0, jit_p=0); m.loft([q(.915, 0), q(.908, .014), q(.896, 0)], V0, 'Magia', tapas=(False, False), jit=0, jit_p=0)
    for k in range(24): a = 2*math.pi*k/24; d = V(math.sin(a), 0, math.cos(a)); chispita(m, o + d*(1.045 if k % 2 else 1.03) + Y*.012, Y, .034 if k % 2 else .018, 'Brillo' if k % 2 else 'Chispa', giro_=math.pi/2 - a, col=G0 if k % 2 else O0, largo=1.0)
    esc('Escudo'); [aro(m, o, Z, r, g, c, mt, n=28, n2=4) for r, g, c, mt in ((.42, .016, E0, 'Luna'), (.34, .008, O0, 'Chispa'))]; estrella(m, o, .33, .012, E1, 'Luna', 8, .40)                                    # barrera del atlas
def efectos_aire(m):
    """Lo que tira desde el aire: plumas daga, rayo de luna y estrellas que caen sobre marcas en el piso."""
    o = V(0, 1.10, 0); esc = lambda n, p=o, pa=NOMBRE: m.pieza(n, p, pa, .002)
    for i in range(15):                                           # sus propias plumas: vuelan con el cañón por delante (+z), por un lado noche con estrellas y por el otro barradas
        esc(f'Daga{i}'); az = random.Random(700 + i); us = [0, .06, .16, .30, .46, .62, .76, .87, .95, 1.0]; g_ = lambda u: curva([(0, .10), (.10, .55), (.28, .92), (.55, 1.0), (.80, .86), (.92, .58), (1, .05)], u); ct = lambda u: o + Z*(.03 - .52*u) + Y*.045*u*u
        def sec(u): p = ct(u); w = .092*g_(u); return np.array([p + X*w*.80, p + Y*.011*min(1, g_(u)*1.6), p - X*w, p - Y*.011*min(1, g_(u)*1.6)])
        def col(u, k, q, nn):
            u = float(u)
            if u > .90: return G0
            return noche(i*5, u) if k in (0, 1) else (mz(P2, P1, .3) if int(u*8 + .001) % 2 else mz(P4, P3, .5))
        m.loft([sec(u) for u in us], col, jit=.04, jit_p=.03); m.tubo([o + Z*.24, o + Z*.17, o + Z*.03, ct(.5) + Y*.012, ct(.93) + Y*.010], [0, .015, .013, .009, .003], lambda u, k, q, nn: E0 if u < .30 else O0, 'Luna', n=5, jit=0)
        for _ in range(4): u = az.uniform(.22, .84); chispita(m, ct(u) + X*.092*g_(u)*az.uniform(-.55, .45) + Y*.013, Y, az.choice((.009, .013, .018)), 'Brillo' if az.random() < .6 else 'Chispa', az.uniform(0, 1.5))
    for i in range(5): esc(f'Filo{i}'); m.tubo([o, o - Z*.12, o - Z*.45, o - Z*1.0], [0, .022, .015, 0], (V0, E1)[i % 2], ('Magia', 'Luna')[i % 2], n=4, jit=0)                                                                                              # la raya que deja lo que va rápido
    # el rayo: mide 1 de largo hacia +z y se estira hasta donde pega; dos hebras se le enroscan al revés
    esc('Rayo'); q = lambda z, k: ovalo(o + Z*z, X, Y, k, k, n=9, p=2, fase=.5); m.loft([q(0, .020), q(.03, .075), q(.5, .085), q(.985, .105), q(1.0, .06)], E0, 'Brillo', jit=0, jit_p=0)
    esc('Rayo2')
    for h_, (col, mt, r0) in enumerate(((V0, 'Magia', .150), (E1, 'Luna', .135), (V0, 'Magia', .150))): m.tubo([o + Z*(k/30) + (X*math.cos(2*math.pi*(k/30*2.6 + h_/3)) + Y*math.sin(2*math.pi*(k/30*2.6 + h_/3)))*r0*min(1, .25 + k/8) for k in range(31)], [.006 + .020*math.sin(math.pi*min(1, k/30*1.05))**.5 for k in range(31)], col, mt, n=4, jit=0)
    for i in range(8):                                            # lo que deja quemado: una corona chica de luz de luna
        esc(f'Quema{i}')
        for k in range(7): a = 2*math.pi*(k + .3*(i % 3))/7; d = V(math.sin(a), 0, math.cos(a)); L = (.30, .17, .23)[(k + i) % 3]; m.mechon(o + d*.07, uni(Y + d*.42), L, .040, .024, (E1, V0)[k % 2], G0, arriba=d, dobla=d*.25, quilla=1, mat=('Luna', 'Magia')[k % 2], jit=0, jit_p=0)
    for i in range(7):                                            # estrella que cae: punta de dos estrellas cruzadas y una cola larga
        g = i == 6; esc(f'Astro{i}'); r_ = .20
        for eje in (X, Y): estrella(m, o, r_, .050, O0 if eje is X else G0, 'Chispa' if eje is X else 'Brillo', 5, .46, eje=eje)
        for k in range(6): a = 2*math.pi*k/6; d = X*math.cos(a) + Y*math.sin(a); L = (1.15, .70, .92)[k % 3]; m.tubo([o + d*.075 - Z*.05, o + d*.062 - Z*(.05 + L*.35), o + d*.012 - Z*L], [.010, .026, 0], (O0, V0, E1)[k % 3], ('Chispa', 'Magia', 'Luna')[k % 3], n=4, jit=0)
        esc(f'Marca{i}'); aro(m, o, Y, 1.0, .017, V0, 'Magia', n=34, n2=4, arriba=Z); aro(m, o, Y, .80, .009, E1, 'Luna', n=30, n2=4, arriba=Z); P_ = [o + V(math.sin(2*math.pi*k/5), 0, math.cos(2*math.pi*k/5))*.78 for k in range(5)]                                                                       # aviso en el piso: ahí va a caer
        for k in range(5): m.tubo([P_[k], P_[(k + 2) % 5]], [.010]*2, V0, 'Magia', n=4, jit=0)
        for k in range(10): a = 2*math.pi*k/10; d = V(math.sin(a), 0, math.cos(a)); chispita(m, o + d*.90 + Y*.008, Y, .030, 'Brillo' if k % 2 else 'Chispa', giro_=math.pi/2 - a, col=G0 if k % 2 else O0, largo=1.0)
        esc(f'Crater{i}')                                         # y lo que levanta al caer
        for k in range(11):
            a = 2*math.pi*(k + .25*(i % 2))/11; d = V(math.sin(a), 0, math.cos(a)); L = (.95, .55, .75)[(k + i) % 3]; m.mechon(o + d*.16 - Y*.03, uni(Y*(.95 if k % 2 else .55) + d), L, .105, .055, (V1, O1, E1)[k % 3], (V0, G0, G0)[k % 3], arriba=d*-1 + Y, dobla=Y*-.18, quilla=.9, mat=('Magia', 'Chispa', 'Luna')[k % 3], perfil=((0, .55), (.25, 1), (.6, .6), (1, 0)), jit=0, jit_p=0)
def efectos_de(m): return [n for n in m.orden if m.piezas[n]['escala'] < .5 and not n.startswith(('Equis', 'Fria', 'Murci', 'Sinhueso'))] + [n for n in m.orden if n.startswith('Murci')]


# ------------------------------------------------------------------------------ armado
def construir(con_clips=True, escala=ESCALA, solo=None):
    for d in (CARA, EJE_OJO, CEJON, EJES_MANO, EJES, ALA, TUN): d.clear()
    MECHA.clear(); m = Modelo(NOMBRE, semilla=23); m.jit, m.jit_p = .045, .04; materiales(m)
    cuerpo(m); chaleco(m); cabeza(m); pico(m)
    for l, sg in (('D', 1), ('I', -1)): ojo(m, l, sg); equis(m, l, sg); cejones(m, l, sg)
    barba(m); sombrero(m)
    for sg in (1, -1): ala(m, sg); pierna(m, sg)
    faldon(m); faja(m); baston(m)
    for k in LIBROS: libro(m, k)
    efectos(m); efectos_aire(m)
    m.hornear_luz(sin_mats=LUCES, sin_piezas=[n for n in m.orden if m.piezas[n]['escala'] < .5 or n.startswith(('Parpado', 'Murci'))], dist=.42, minimo=.42, suelo=0.0)
    if con_clips:
        from buho_hechicero_clips import animar
        animar(m, sys.modules[__name__], escala, solo)
    m.escala = escala
    for q in m.piezas.values():                                   # se modela cómodo y se agranda al final
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    return m


if __name__ == '__main__':
    ar = [a for a in sys.argv[1:] if not a.startswith('--')]; solo = [a[7:].split(',') for a in sys.argv[1:] if a.startswith('--solo=')]
    salida = ar[0] if ar else os.path.join(RAIZ, 'arte3d/pruebas/buho/Buho_Hechicero.glb')
    m = construir('--quieto' not in sys.argv, solo=solo[0] if solo else None); print(m.escribir(salida, piel=True, sueltas=efectos_de(m)))
