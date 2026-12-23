"""El bosque nevado del Lobo Feroz, para la lámina y el video: un claro con luna llena, pinos cargados de nieve, el camino de Caperucita, el letrero que él
mismo corrigió y las tres casas de los chanchitos (cada una en su propio .glb, con sus pedazos sueltos, para que las pueda soplar).

Medidas del mundo (metros). El lobo se para en el origen mirando a +Z.

  python3 herramientas/lobo_feroz_bosque.py [carpeta de salida]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from placas import superficie, linea, franja, region, placa, ribete
from raton_ladron import bola, aro, disco, cuerda
from gallo_espartano_granja import texto, ruido

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
NI = [rgb(c) for c in ('#ffffff', '#eaf1fa', '#cfdcee', '#a9bcd8')]                                                   # nieve
VE = [rgb(c) for c in ('#4f8a6a', '#336b55', '#214d44', '#143434')]                                                   # pinos
MA = [rgb(c) for c in ('#b98557', '#96643c', '#6f4729', '#4a2d1b')]
PA = [rgb(c) for c in ('#ffe59a', '#f0c050', '#cd9730', '#8a5f1e')]
LA = [rgb(c) for c in ('#e08a62', '#c4633f', '#a04a30', '#7a3425')]
TE = [rgb(c) for c in ('#7f9bb4', '#567390', '#3a526d', '#24364b')]
PI = [rgb(c) for c in ('#8f9bb0', '#6d7a92', '#4f5c75')]
BL, NE, RO = rgb('#f4ead8'), rgb('#1a1c28'), rgb('#d8202c')
BRILLAN = ('Luna', 'Ventana', 'Estrella')
def materiales(m):
    m.material('Mate', (0.60, 0.60, 0.60), rug=0.95); m.material('Metal', (0.62, 0.62, 0.62), met=0.42, rug=0.30); m.material('Luna', (0.05, 0.05, 0.05), emis=(1.0, 0.90, 0.66), fuerza=1.35, rug=1.0); m.material('Mancha', (0.05, 0.05, 0.05), emis=(0.80, 0.68, 0.46), fuerza=1.2, rug=1.0); m.material('Estrella', (0.05, 0.05, 0.05), emis=(0.75, 0.86, 1.0), fuerza=1.5, rug=1.0); m.material('Ventana', (0.12, 0.08, 0.02), emis=(1.0, 0.50, 0.12), fuerza=1.5, rug=0.6)

def camino(x, z):
    """1 = el camino pisado que viene del bosque y pasa por el claro."""
    if abs(z) > 60: return 0.0
    return 1 - suave((abs(x - 1.5*math.sin(z*.16) - .4) - .85)/.7)
def alto(x, z):
    r = math.hypot(x, z); h = .030*ruido(x, z, 1.3)*suave((r - 1.2)/2) + .42*suave((r - 7)/9)*(.55 + .6*ruido(x, z, .33)) - .09*camino(x, z)*suave((r - 2)/3); return h + 2.4*suave((r - 24)/40)*(.6 + .5*ruido(x, z, .1))
def suelo(m):
    m.pieza('Suelo', (0, 0, 0)); R = [0, .5]; az = random.Random(3)
    while R[-1] < 130: R.append(R[-1] + max(.50, R[-1]*.066))
    K = 96; P = [[V(0, alto(0, 0), 0)]*K] + [[(lambda x, z: V(x, alto(x, z), z))(*(q*math.cos(2*math.pi*(k + .5*(i % 2))/K), q*math.sin(2*math.pi*(k + .5*(i % 2))/K))) for k in range(K)] for i, q in enumerate(R[1:], 1)]
    for i in range(len(R) - 1):
        for k in range(K):
            a, b, c, d = P[i][k], P[i][(k + 1) % K], P[i + 1][k], P[i + 1][(k + 1) % K]
            for t in ((a, b, d), (a, d, c)) if i % 2 else ((a, b, c), (b, d, c)):
                t = np.array(t); n = np.cross(t[1] - t[0], t[2] - t[0]); l = np.linalg.norm(n)
                if l < 1e-9: continue
                n = n/l
                if n[1] < 0: t, n = t[::-1], -n
                o = t.mean(0); w = .5 + .5*ruido(o[0], o[2], .8); q = camino(o[0], o[2])*suave((math.hypot(o[0], o[2]) - 1)/2 + .4); c = mz(mz(NI[0], NI[1], w), rgb('#b7bccb'), .55*q); m.cara(t, n, np.clip(c*(1 + az.uniform(-.03, .03)), 0, 1), 'Mate')
    m.pieza('Detalle', (0, 0, 0))
    for i in range(46):                                                                                                # piedras del camino, medio tapadas
        z = az.uniform(-16, 15); x = 1.5*math.sin(z*.16) + .4 + az.uniform(-.8, .8)
        if math.hypot(x, z) < 1.7: continue
        s = az.uniform(.10, .24); m.gema(V(x, alto(x, z) - s*.10, z), V(az.uniform(-.12, .12), 1, az.uniform(-.12, .12)), s, s*.34, PI[az.randrange(2)], 'Mate', n=7, h2=s*.3)
    for i in range(60):                                                                                                # montoncitos de nieve
        a, r = az.uniform(0, 6.283), 3.2 + 14*az.random()**.8; x, z = r*math.cos(a), r*math.sin(a); s = az.uniform(.14, .55)
        if camino(x, z) > .4: continue
        bola(m, V(x, alto(x, z) - s*.12, z), (s*1.3, s*.42, s), NI[0], 'Mate', n=9, giro_=az.random(), jit=.03)
    for i in range(70):                                                                                                # ramitas y pasto seco que asoman
        a, r = az.uniform(0, 6.283), 4.5 + 11*az.random(); x, z = r*math.cos(a), r*math.sin(a)
        if camino(x, z) > .3: continue
        for k in range(3): d = V(az.uniform(-.5, .5), 1, az.uniform(-.5, .5)); m.mechon(V(x, alto(x, z) - .02, z), d, az.uniform(.16, .40), .014, .008, MA[2], MA[1], arriba=Z, mat='Mate', dobla=V(d[0], -.2, d[2])*.4, quilla=.4)
    pata = lambda o, g, s: [m.gema(o + V(math.sin(g + b)*r*s, .004, math.cos(g + b)*r*s), Y, q*s, .006, rgb('#8fa3c4'), 'Mate', n=7, h2=.002) for b, r, q in ((0, 0, .105), (-.52, .175, .050), (-.18, .205, .052), (.18, .205, .052), (.52, .175, .050))]
    for i in range(11): z = -13 + 1.05*i; x = 1.5*math.sin(z*.16)*suave(-z/6) - .0 + .20*(-1)**i; pata(V(x, alto(x, z), z), math.atan2(1.5*.16*math.cos(z*.16)*suave(-z/6), 1), 1.0)                        # las huellas por donde llegó

def pino(m, o, h, az, K=6, n=9, nieve=.8):
    """Pino de faldas: ramas que se abren en punta, cada una con su carga de nieve."""
    o = np.asarray(o, float); m.tubo([o - Y*.2, o + Y*h*.30], [h*.030, h*.025], MA[3], 'Mate', n=6, jit=.08); r0 = h*.235; g0 = az.uniform(0, 6)
    for j in range(K):
        f = j/K; y = h*(.115 + .80*f**.94); r = r0*(1 - f)**.90*(1 + az.uniform(-.08, .08)) + h*.018; hh = h*(1.62/K)*(1 - .25*f); N = max(5, int(round(n*(1 - .45*f)))); g = g0 + j*2.4; c = mz(VE[1], VE[2], az.random()*.8); C = o + Y*y
        ang = [2*math.pi*k/(2*N) + g for k in range(2*N)]; R_ = [r*(az.uniform(.88, 1.12) if k % 2 == 0 else az.uniform(.50, .62)) for k in range(2*N)]; ba = [-r*az.uniform(.16, .30) if k % 2 == 0 else -r*.02 for k in range(2*N)]
        an = lambda fr, dy, b: np.array([C + V(math.cos(a)*q*fr, dy + e*b, math.sin(a)*q*fr) for a, q, e in zip(ang, R_, ba)])
        m.loft([an(.42, hh*.06, 0), an(1.0, 0, 1), an(.52, hh*.42, .3), an(.12, hh, 0)], lambda u, k, cc, nn, c=c: VE[3] if u < .34 else mz(c, VE[0], .40*(k % 4 in (0, 3))), 'Mate', (True, True), jit=.07)
        m.loft([an(az.uniform(.70, .82), hh*.20 + r*.030, .62), an(.42, hh*.52 + r*.034, .2), an(.12, hh*1.02 + r*.03, 0)], lambda u, k, cc, nn: mz(NI[2], NI[0], .5 + .5*nn[1]), 'Mate', (False, True), jit=.03) if az.random() < nieve else None
        for k in range(0, 2*N, 2):                                                                                     # terrones de nieve en las puntas
            if az.random() < nieve*.62: a, q = ang[k], R_[k]*az.uniform(.62, .86); bola(m, C + V(math.cos(a)*q, hh*.10 + ba[k]*.55 + r*.030, math.sin(a)*q), (r*.105, r*.050, r*.120), NI[0], 'Mate', n=6, filas=(-.8, 0, .8), jit=.03)
SECTORES = 14                                                                                                  # los pinos van en mallas por sector: la cámara ve un octavo del bosque y lo demás ni se dibuja
def sector(m, x, z): k = 'Pinos%02d' % (int(SECTORES*((math.atan2(x, z)/(2*math.pi)) % 1.0)) % SECTORES); m.pieza(k, (0, 0, 0)) if k not in m.piezas else m.en(k)
def pinos(m):
    az = random.Random(14); L = [(-9.4, -8.0, 9.0), (-12.4, -3.4, 10.4), (-13.2, 3.0, 8.6), (10.2, -10.4, 9.6), (13.2, -4.6, 11.0), (12.8, 2.6, 8.6), (-5.4, -14.5, 11.2), (6.9, -16.8, 10.4), (14.6, 7.6, 7.8), (-14.6, 8.0, 9.0)]; n = 0
    for x, z, h in L: sector(m, x, z); pino(m, (x, alto(x, z), z), h, az, 11, 11)
    P = [(x, z) for x, z, _ in L] + [(-7.4, -7.6), (7.2, -6.4), (2.0, -13.5), (-1.5, -17), (-3.2, -22), (-2.4, -27), (0, -24)]
    while n < 84:
        a, r = az.uniform(0, 6.283), 15 + 34*az.random()**1.2; x, z = r*math.cos(a), r*math.sin(a)
        if camino(x, z) > .02 and abs(z) < 40 or any(math.hypot(x - p, z - q) < 2.9 for p, q in P) or (z > 9 and abs(x) < z*.75): continue
        n += 1; P.append((x, z)); sector(m, x, z); pino(m, (x, alto(x, z), z), az.uniform(6.5, 12.5), az, 8, 7)
def cerros(m):
    az = random.Random(5); m.pieza('Cerros', (0, 0, 0))
    for i in range(30):
        a = 2*math.pi*(i + az.uniform(-.3, .3))/30; r = az.uniform(92, 122); h = az.uniform(16, 44)*(.72 if abs(math.cos(a) + 1) < 0 else 1); w = h*az.uniform(.75, 1.15); c = V(r*math.cos(a), -3, r*math.sin(a)); K = 9; ja = [az.uniform(.75, 1.25) for _ in range(K)]; q = lambda y, f, j=1.0: np.array([c + V(math.cos(2*math.pi*k/K)*w*f*(1 + (ja[k] - 1)*j), y, math.sin(2*math.pi*k/K)*w*f*(1 + (ja[(k + 2) % K] - 1)*j)) for k in range(K)]); li = .42
        m.loft([q(0, 1.0), q(h*.38, .66), q(h*.66, .37), q(h*.88, .14), q(h, .012)], lambda u, k, cc, nn: mz(NI[1], NI[2], .6*(k % 2)) if (cc[1] + 3)/h > li + .16*math.sin(k*2.3 + i) else mz(PI[1], PI[2], .6*(k % 2)), 'Mate', jit=.06)
def cielo(m):
    az = random.Random(9); c = V(-21, 31, -84); m.pieza('Luna', c); n = uni(-c + V(0, 2, 0)); disco(m, c, n, 10.5, .25, V(1, 1, 1), 'Luna', n=40)
    s, u = marco(n)
    for x, y, r in ((-4.2, 3.6, 2.0), (3.6, 3.8, 1.35), (1.4, -4.8, 2.3), (-4.9, -3.0, 1.25), (5.8, -.8, 1.5), (-.6, 7.2, 1.0), (.6, .6, .85), (-7.4, 1.2, .9)): disco(m, c + s*x + u*y + n*.3, n, r, .08, V(1, 1, 1), 'Mancha', n=14)
    m.pieza('Estrellas', (0, 0, 0))
    for i in range(190):
        a, e = az.uniform(0, 6.283), math.asin(az.uniform(.16, .97)); d = V(math.cos(a)*math.cos(e), math.sin(e), math.sin(a)*math.cos(e)); q = d*190
        if np.dot(uni(c), d) > .985: continue
        k = az.uniform(.16, .42)*(1.9 if az.random() < .10 else 1); m.gema(q, -d, k, k*.5, V(1, 1, 1), 'Estrella', n=4)

def letrero(m):
    """«CUIDADO CON EL LOBO», corregido por el interesado."""
    x, z = -4.9, 1.0; c = V(x, 1.62 + alto(x, z), z); g = .44; R = ry(g) @ rz(.045); ex, ey, ez = R @ X, R @ Y, R @ Z; m.pieza('Letrero', c); az = random.Random(4)
    for s in (-.62, .62): m.caja(c + ex*s - ey*.62 - ez*.06, ex, ey, ez, (.065, 1.12, .055), MA[2], 'Mate', b=.3, jit=.07); bola(m, c + ex*s + ey*.52 - ez*.06, (.10, .055, .09), NI[0], 'Mate', n=8)
    for i in range(3): m.caja(c + ey*(.30 - .30*i) + ex*az.uniform(-.05, .05), ex, ey, ez, (.98 + az.uniform(-.04, .04), .140, .034), lambda u, k, q, n: MA[0] if n @ ez > .5 else MA[1], 'Mate', b=.3, jit=.05)
    f = lambda dx, dy, dz=.035, ro=0.0: (lambda a, b: (c + ex*(a*math.cos(ro) - b*math.sin(ro) + dx) + ey*(a*math.sin(ro) + b*math.cos(ro) + dy) + ez*dz, ez)); texto(m, 'CUIDADO CON', f(0, .235), .135, NE); texto(m, 'EL LOBO', f(-.28, -.070), .175, NE); placa(m, f(.215, -.02), [(-.02, -.10), (.02, -.10), (.075, -.17), (.035, -.17), (0, -.125), (-.035, -.17), (-.075, -.17)], du=9, dv=9, grosor=.004, alza=.006, col=RO, mat='Mate', cara_interior=False)
    texto(m, 'FEROZ', f(.50, -.265, .038, .10), .185, RO)
    for i in range(4): q = f(-.60 + .07*i, -.20); m.tubo([q(.03, .14)[0] + ez*.004, q(0, 0)[0] + ez*.006, q(-.02, -.12)[0] + ez*.004], [.004, .013, .003], MA[3], 'Mate', n=4)                                     # el zarpazo de la firma
    for i in range(7): bola(m, c + ey*.455 + ex*(-.86 + .287*i), (.17, .055 + .015*(i % 2), .085), NI[0], 'Mate', n=8, jit=.03)
    m.pieza('FarolP', c)                                                                                               # el farol
    p = c + ex*1.15; m.tubo([V(p[0], alto(p[0], p[2]) - .2, p[2]), p + Y*1.15], [.075, .060], MA[2], 'Mate', n=6, jit=.07); m.tubo([p + Y*1.05, p + Y*1.25 + ex*.18, p + Y*1.22 + ex*.46], [.030, .028, .022], NE, 'Metal', n=5); q = p + Y*.86 + ex*.46; m.tubo([q + Y*.36, q + Y*.20], [.008, .008], NE, 'Metal', n=4); FAROL[:] = list(q)
    for a in range(4): b = math.pi/4 + math.pi/2*a; m.caja(q + V(math.cos(b)*.105, 0, math.sin(b)*.105), X, Y, Z, (.012, .15, .012), NE, 'Metal', b=.3)
    for y, r in ((-.155, .15), (.155, .16)): m.caja(q + Y*y, X, Y, Z, (r*.82, .018, r*.82), NE, 'Metal', b=.3)
    m.loft([ovalo(q + Y*y, X, Z, r, r, n=4, p=2, fase=.5) for y, r in ((.170, .19), (.25, .03))], NE, 'Metal'); bola(m, q, (.070, .10, .070), V(1, 1, 1), 'Ventana', n=8); bola(m, q + Y*.235, (.13, .035, .13), NI[0], 'Mate', n=8)
FAROL = [0, 0, 0]
def adornos(m):
    """Un tocón con marcas de hacha, leña apilada y un chanchito de nieve."""
    az = random.Random(6); m.pieza('Lena', (0, 0, 0)); x, z = 4.7, 2.0; o = V(x, alto(x, z), z); m.loft([ovalo(o + Y*y, X, Z, r, r, n=11, p=2.2) for y, r in ((-.1, .62), (.12, .50), (.50, .46), (.52, .43))], lambda u, k, c, n: MA[0] if n[1] > .7 else mz(MA[2], MA[3], .6*(k % 2)), 'Mate', jit=.08); [aro(m, o + Y*.522, Y, r, .008, MA[1], 'Mate', n=14, n2=4) for r in (.12, .23, .34)]; bola(m, o + V(-.18, .53, -.12), (.24, .07, .20), NI[0], 'Mate', n=9)
    for j, n in enumerate((4, 3, 2)):
        for i in range(n): c = V(6.4 + .36*i + .18*j, .17 + alto(6.6, 3.0) + .31*j, 3.0); d = uni(V(.12, 0, 1)); m.loft([ovalo(c + d*t, *marco(d), .17, .17, n=8, p=2.2) for t in (-.62, .62)], lambda u, k, cc, nn: MA[0] if abs(nn @ d) > .7 else mz(MA[2], MA[3], .6*(k % 2)), 'Mate', jit=.08)
    for i in range(3): bola(m, V(6.95 + .30*(i - 1), 1.02 + alto(6.6, 3.0) - .22*abs(i - 1), 3.0), (.22, .07, .5), NI[0], 'Mate', n=8)
    x, z = 7.4, -1.2; m.pieza('Chanchito', (x, alto(x, z), z)); o = V(x, alto(x, z), z); R = ry(-.75); T = lambda a, b, c: o + R @ V(a, b, c); bola(m, T(0, .52, 0), (.62, .56, .60), NI[0], 'Mate', n=12); bola(m, T(0, 1.28, .06), (.42, .40, .40), NI[0], 'Mate', n=12); m.loft([ovalo(T(0, 1.22, .40 + t), R @ X, Y, a, b, n=10, p=2.3) for t, a, b in ((0, .17, .14), (.12, .16, .13), (.13, .13, .10))], NI[1], 'Mate')
    for s in (1, -1): m.gema(T(s*.055, 1.22, .535), R @ Z, .030, .012, NE, 'Mate', n=6); m.gema(T(s*.16, 1.42, .375), R @ Z, .045, .025, NE, 'Mate', n=7); m.mechon(T(s*.24, 1.60, .02), uni(R @ V(s*.5, 1, .15)), .26, .13, .05, NI[0], NI[1], arriba=R @ Z, mat='Mate', quilla=.6); d = uni(R @ V(s, .35, .25)); m.tubo([T(s*.50, .72, .05), T(s*.50, .72, .05) + d*.40, T(s*.50, .72, .05) + d*.62], [.030, .022, .010], MA[3], 'Mate', n=5)
    aro(m, T(0, .98, .03), Y, .34, .065, RO, 'Mate', n=16, n2=6); m.mechon(T(.18, .94, .30), uni(R @ V(.25, -1, .35)), .46, .085, .030, RO, rgb('#8f1020'), arriba=R @ Z, mat='Mate', quilla=.6, perfil=((0, .7), (.6, 1), (1, .85)))

def bosque(m): materiales(m); suelo(m); pinos(m); cerros(m); cielo(m); letrero(m); adornos(m)
if __name__ == '__main__':
    d = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(RAIZ, 'arte3d/pruebas/lobo')); m = Modelo('Bosque', 6); bosque(m); m.hornear_luz(sin_piezas=('Cerros', 'Luna', 'Estrellas'), sin_mats=BRILLAN + ('Mancha',), dirs=40, dist=1.6, minimo=.50, suelo=-1e9); print(m.escribir(os.path.join(d, 'Bosque.glb')), 'farol', np.round(FAROL, 2).tolist())
