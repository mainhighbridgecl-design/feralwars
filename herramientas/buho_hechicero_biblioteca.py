"""La biblioteca de noche del Búho Hechicero (108): escenario para su video y su visor, a su escala.

El último piso de una torre: estantes hasta arriba en redondo, un ventanal con la luna llena, una alfombra con las fases de la luna, pilas de
libros con velas, una esfera armilar, un telescopio, una escalera y un móvil de lunas y estrellas. El frente queda abierto para la cámara.

Uso: python3 herramientas/buho_hechicero_biblioteca.py [salida.glb]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from raton_ladron import bola, aro, disco, tela, cuerda, estrella
from buho_hechicero import X, Y, Z, RAIZ, ESCALA, rgb, polar, chispita, medialuna, fase_luna, G0, O0, O1, O2, O3, E0, E1, W0, W1, W2, V0, V1, V2, V3, V4
import buho_hechicero as BH

MAD = [rgb(c) for c in ('#7a4a34', '#643a29', '#4e2c20', '#3a2019', '#2a1712')]                                       # madera, de clara a oscura
PIE = [rgb(c) for c in ('#4c4a68', '#3b3956', '#2c2a43', '#1f1d33')]                                                  # piedra de noche
TAPAS = [rgb(c) for c in ('#8f2f3b', '#6b2433', '#2f5f73', '#23465c', '#3f6b4c', '#2d4f3e', '#a8742c', '#7d5320', '#5b3f86', '#41306a', '#b3603a', '#c9b387', '#7c7f9a', '#394a86')]
R_SALA, R_ALF = 7.3, 3.45

def giro_y(g): g = math.radians(g); return np.array([[math.cos(g), 0, math.sin(g)], [0, 1, 0], [-math.sin(g), 0, math.cos(g)]])
def tablado(m):
    """Tablones oscuros que se cortan contra la pared redonda."""
    az = random.Random(3); an = .62
    for i in range(-13, 14):
        x = i*an; L = math.sqrt(max(0, (R_SALA + .5)**2 - x*x)); z0 = -L
        while z0 < L - .05:
            l = min(az.uniform(2.6, 4.6), L - z0); l = L - z0 if L - z0 - l < .8 else l; m.caja(V(x, -.075, z0 + l/2), X, Y, Z, (an/2 - .010, .075, l/2 - .010), mz(MAD[1], MAD[3], az.uniform(.1, .9)), b=.16, jit=.03)
            for k in range(2):
                if l > 1.5: m.trazo([(V(x + (k - .5)*.24 + az.uniform(-.015, .015), .001, mz(z0 + .25, z0 + l - .25, t)), Y) for t in np.linspace(0, 1, 6)], .009, .003, MAD[4], 'Pelo')
            z0 += l
def alfombra(m):
    """Alfombra redonda color vino con flecos de oro, un anillo con las fases de la luna y una estrella al medio."""
    n = 72; F0, F1, F2 = rgb('#6d2140'), rgb('#571a36'), rgb('#7f2a49'); q = lambda r, y: ovalo(Y*y, X, Z, r, r, n=n, p=2.0)
    D1, D2 = rgb('#b5813a'), rgb('#94642a')
    for r0, r1, y, a, b in ((R_ALF, 3.16, .022, D2, D1), (3.16, 2.62, .024, F1, F1), (2.62, 2.54, .027, D1, D1), (2.54, .98, .024, F0, F1), (.98, .92, .027, D1, D1), (.92, .02, .025, F1, F1)):
        m.loft([q(r0, y - .010), q(r0 - .012, y), q(r1, y)], lambda u, k, c, nn, a=a, b=b: a if (k//3) % 2 else b, tapas=(False, False), jit=.03)
    m.loft([q(.03, .025), q(.01, .025)], F1, tapas=(False, True))
    for k in range(96): a = 2*math.pi*k/96; d = V(math.sin(a), 0, math.cos(a)); m.mechon(d*(R_ALF - .02) + Y*.014, d, .19 + .03*math.sin(k*2.7), .030, .010, D2, D1, arriba=Y, dobla=V(d[2], 0, -d[0])*.12*math.sin(k*1.9), jit=.05)
    for k in range(16):                                                                                               # fases de la luna, apagadas: que no le ganen al círculo del hechizo
        a = 2*math.pi*k/16; d = V(math.sin(a), 0, math.cos(a)); c = d*2.89 + Y*.026; f = k/16; S = V(d[2], 0, -d[0]); disco(m, c, Y, .165, .006, rgb('#2a1a44'), 'Pelo', n=18, col_canto=O2); cr = f <= .5; kk = math.cos(2*math.pi*f)
        A = [(c + (S*math.cos(b)*(1 if cr else -1) + d*math.sin(b))*.130 + Y*.009, c + (S*kk*math.cos(b)*(1 if cr else -1) + d*math.sin(b))*.130 + Y*.009) for b in (-math.pi/2 + math.pi*j/8 for j in range(9))]
        for (p, r), (p2, r2) in zip(A[:-1], A[1:]):
            z = [p]; [z.append(w) for w in (p2, r2, r) if np.linalg.norm(w - z[-1]) > 1e-5]; z = z[:-1] if len(z) > 1 and np.linalg.norm(z[0] - z[-1]) < 1e-5 else z
            if len(z) > 2: t = np.array(z); nn = np.cross(t[1] - t[0], t[2] - t[0]); np.linalg.norm(nn) > 1e-9 and m.cara(t if nn[1] > 0 else t[::-1], Y, rgb('#d9c79a'), 'Pelo')
    for k in range(16): a = 2*math.pi*(k + .5)/16; d = V(math.sin(a), 0, math.cos(a)); estrella(m, d*2.89 + Y*.026, .055, .006, O1, 'Pelo', 4, .35, eje=Y)
    P = [(polar(360*k/16)*(.84 if k % 4 == 0 else (.56 if k % 2 == 0 else .26))) for k in range(16)]                                                                        # rosa de los vientos
    for k in range(16):
        t = np.array([V(0, .040, 0), P[k] + Y*.028, P[(k + 1) % 16] + Y*.028]); nn = np.cross(t[1] - t[0], t[2] - t[0]); m.cara(t if nn[1] > 0 else t[::-1], Y, rgb('#b98a35') if k % 2 else rgb('#8f6524'), 'Pelo')
    for k in range(40): a = 2*math.pi*k/40; r = 1.34 + .82*((k*7) % 5)/4; d = V(math.sin(a), 0, math.cos(a)); estrella(m, d*r + Y*.026, .030 + .018*(k % 3), .005, rgb('#a9763a'), 'Pelo', 4 if k % 2 else 5, .40, eje=Y)

def libros_fila(m, c, S, D, L, H, az, hueco=0.0):
    """Una hilera de libros parados sobre un estante: c es la esquina de abajo a la izquierda, S a lo ancho, D hacia afuera."""
    x = .03
    while x < L - .06:
        if az.random() < hueco: x += az.uniform(.15, .42); continue
        w = az.uniform(.055, .135); h = H*az.uniform(.58, .93); d = az.uniform(.26, .36); w = min(w, (L - .03 - x))
        if w < .035: break
        col = az.choice(TAPAS)*az.uniform(.58, .86); la = az.uniform(.10, .20) if az.random() < .10 else 0.0; up = uni(Y + S*la); s_ = uni(S - up*np.dot(S, up)); o = c + S*(x + w/2 + la*h*.5) + D*(.34 - d/2*.0 - .02) + up*h/2; m.caja(o - D*d/2 + D*.02, s_, up, D, (w/2 - .003, h/2, d/2), col, b=.30, jit=.04)
        if w > .07:
            for t in ((.30, -.30) if az.random() < .6 else (.36,)): m.caja(o + up*h*t + D*.022, s_, up, D, (w/2 - .001, .010, .006), O2 if az.random() < .7 else W2, 'Metal' if az.random() < .7 else 'Pelo', b=.2, jit=.03)
        x += w + .004 + la*h*.9
def frasco(m, c, r, col, mat='Magia'):
    q = lambda y, k: ovalo(c + Y*y*r, X, Z, k*r, k*r, n=10, p=2.2, fase=.5); m.loft([q(0, .7), q(.15, 1), q(1.1, .95), q(1.5, .45)], col, mat, jit=0); m.loft([q(1.5, .40), q(2.0, .36), q(2.05, .46), q(2.2, .46)], rgb('#9fb7c9'), 'Metal'); m.loft([q(2.2, .30), q(2.5, .34)], MAD[0])
def vela(m, c, r, h, luz=True):
    az = random.Random(int(abs(c[0]*97 + c[2]*31)*10)); q = lambda y, k: ovalo(c + Y*y, X, Z, r*k, r*k, n=9, p=2.3, fase=.5); m.loft([q(0, 1.12), q(.03, 1.0), q(h*.92, .94), q(h, .80)], [W2, W0], jit=.04)
    for k in range(4): a = az.uniform(0, 6.28); d = V(math.sin(a), 0, math.cos(a)); L = h*az.uniform(.25, .6); m.tubo([c + d*r*.86 + Y*h*.97, c + d*r*1.08 + Y*(h - L*.5), c + d*r*1.05 + Y*(h - L)], [r*.20, r*.17, r*.26], W0, n=5, jit=.02)
    m.tubo([c + Y*h, c + Y*(h + r*.5)], [r*.09]*2, MAD[4], n=4)
    if luz:
        for cc, m0, k in ((O1, 'Fuego', 1.0), (O0, 'Chispa', .62)): f = lambda y, w: ovalo(c + Y*(h + r*.30 + y*r*k*1.25) + Z*(r*.0), X, Z, w*r*.52*k, w*r*.52*k, n=7, p=2, fase=.5); m.loft([f(0, .3), f(.35, 1), f(.85, .72), f(1.9, .0)], cc, m0, jit=0)

def estante(m, g, az, alto=5.6, ancho=2.52, cosas=True):
    """Un módulo de la pared de libros, mirando al centro."""
    D = -polar(g); S = np.cross(Y, D); o = polar(g)*(R_SALA + .05); w = ancho/2; pr = .24; a, b, c_ = MAD[1], MAD[2], MAD[3]
    m.caja(o + Y*alto/2 - D*.0, S, Y, D, (w, alto/2, .05), MAD[4], b=.1, jit=.03)                                            # fondo
    for sg in (1, -1): m.caja(o + S*sg*(w - .055) + Y*alto/2 + D*pr, S, Y, D, (.062, alto/2, pr + .06), b, b=.22, jit=.03); m.caja(o + S*sg*(w - .055) + Y*(alto*.5) + D*(pr*2 + .07), S, Y, D, (.032, alto/2 - .25, .022), a, b=.4, jit=.03)
    ys = [.16, 1.12, 2.02, 2.92, 3.80, 4.68, alto - .05]
    for j, y in enumerate(ys):
        m.caja(o + Y*y + D*pr, S, Y, D, (w - .02, .045, pr + .055), a, b=.25, jit=.03); m.caja(o + Y*(y - .055) + D*(pr*2 + .05), S, Y, D, (w - .10, .028, .020), O3 if j in (0, len(ys) - 1) else b, b=.3)
        if j == len(ys) - 1: continue
        H = ys[j + 1] - y - .10; x0 = o - S*(w - .13) + Y*(y + .045) + D*.10; L = 2*w - .26; caso = az.random() if cosas else 1.0
        if caso < .22:                                             # medio estante de libros y una curiosidad
            libros_fila(m, x0, S, D, L*.60, H, az); p = x0 + S*L*.80 + D*.16; q = az.randrange(4)
            if q == 0: frasco(m, p, .15, V0 if j % 2 else rgb('#3fd9c8'), 'Magia' if j % 2 else 'Luna'); frasco(m, p + S*.26 + D*.05, .10, rgb('#ffb13d'), 'Chispa')
            elif q == 1: vela(m, p, .070, .26); vela(m, p + S*.19 + D*.04, .055, .15)
            elif q == 2: bola(m, p + Y*.20, .17, mz(BH.T1, BH.T2, .5), 'Metal', n=12); aro(m, p + Y*.20, uni(V(.4, 1, .1)), .215, .014, O1, n=18, n2=4); m.loft([ovalo(p + Y*y, X, Z, r, r, n=10, p=2) for y, r in ((0, .12), (.03, .12), (.05, .03))], O2, 'Metal')
            else:
                for k in range(3): m.tubo([p - S*.20 + Y*(.055 + .085*(k == 2)) + S*(.05 + .095*(k % 2)) - D*.12, p - S*.20 + Y*(.055 + .085*(k == 2)) + S*(.05 + .095*(k % 2)) + D*.14], [.045]*2, W1, n=8)
        elif caso < .34:                                           # libros acostados
            libros_fila(m, x0, S, D, L*.55, H, az); y0 = 0.0
            for k in range(az.randint(3, 5)): h = az.uniform(.035, .06); m.caja(x0 + S*L*.78 + D*.15 + Y*(y0 + h), uni(S + D*az.uniform(-.2, .2)), Y, np.cross(uni(S + D*0), Y), (az.uniform(.22, .30), h - .003, .16), az.choice(TAPAS)*.95, b=.35, jit=.03); y0 += 2*h
        else: libros_fila(m, x0, S, D, L, H, az, .03)
    m.caja(o + Y*(alto + .10) + D*(pr + .03), S, Y, D, (w + .04, .11, pr + .12), b, b=.35, jit=.03)                               # cornisa
    m.gema(o + Y*(alto + .10) + D*(pr*2 + .17), D, .085, .03, O1, 'Metal', n=8)

def ventanal(m):
    """La ventana redonda con la luna llena: queda justo detrás de él."""
    o = V(0, 3.55, -R_SALA - .10); R = 2.02
    n = 40; an = lambda r, z: ovalo(o + Z*z, X, Y, r, r, n=n, p=2.0)
    for i in range(-5, 6):                                                                                              # muro de piedra alrededor
        for j in range(0, 15):
            y = .22 + j*.42; x = (i + .5*(j % 2))*.62
            if abs(x) > 2.75 or math.hypot(x, y - 3.55) < R + .10 or y > 6.0: continue
            m.caja(V(x, y, -R_SALA - .22), X, Y, Z, (.30, .202, .16), PIE[1 + (i*3 + j*5) % 2], b=.22, jit=.05)
    m.caja(V(0, 3.0, -R_SALA - .42), X, Y, Z, (2.9, 3.2, .04), PIE[3], b=.05)
    m.loft([an(R*.99, -.30), an(.02, -.30)], lambda u, k, c, nn: rgb('#141a52'), 'Pelo', tapas=(False, True), jit=0)
    m.material('Cielo', (0.10, 0.12, 0.30), emis=(0.030, 0.045, 0.20), fuerza=1.0, rug=1.0); m.material('LunaLlena', (0.0, 0.0, 0.0), emis=(0.74, 0.79, 0.68), fuerza=1.0, rug=1.0); m.material('Crater', (0.0, 0.0, 0.0), emis=(0.52, 0.58, 0.54), fuerza=1.0, rug=1.0)
    m.loft([an(R*.985, -.24), an(.02, -.24)], V(1, 1, 1), 'Cielo', tapas=(False, True), jit=0, jit_p=0)
    lu = o + V(-.16, .22, -.18); q = lambda r, z: ovalo(lu + Z*z, X, Y, r, r, n=30, p=2.0); m.loft([q(1.10, 0), q(1.05, .035), q(.02, .05)], V(1, 1, 1), 'LunaLlena', tapas=(False, True), jit=0, jit_p=0)
    for x, y, r in ((-.42, .38, .20), (.30, .52, .12), (.10, -.12, .26), (-.55, -.30, .13), (.55, -.38, .16), (-.12, .74, .10), (.62, .12, .09)): m.loft([ovalo(lu + V(x, y, .058), X, Y, r, r*.92, n=14, p=2), ovalo(lu + V(x, y, .058), X, Y, .004, .004, n=14, p=2)], V(1, 1, 1), 'Crater', tapas=(False, True), jit=0, jit_p=0)
    az = random.Random(8)
    for k in range(46):
        a, r = az.uniform(0, 6.28), R*math.sqrt(az.uniform(.05, .92)); p = o + V(math.cos(a)*r, math.sin(a)*r, -.19)
        if np.linalg.norm(p - lu - Z*(p[2] - lu[2])) > 1.20: chispita(m, p, Z, az.uniform(.012, .034), 'Brillo' if k % 3 else 'Chispa')
    m.loft([an(R + .02, -.30), an(R + .02, .16), an(R + .24, .20), an(R + .30, .10), an(R + .30, -.1)], lambda u, k, c, nn: O2 if .3 < u < .75 and k % 5 == 0 else mz(PIE[0], PIE[1], .5*(k % 2)), tapas=(False, False), jit=.04)
    aro(m, o + Z*.02, Z, R*.80, .026, MAD[2], 'Pelo', n=40, n2=5)
    for k in range(12): a = 2*math.pi*(k + .5)/12; d = V(math.cos(a), math.sin(a), 0); m.tubo([o + d*R*.80 + Z*.02, o + d*(R + .03) + Z*.02], [.022]*2, MAD[2], n=5)
    m.caja(V(0, 3.55 - R - .34, -R_SALA + .14), X, Y, Z, (1.75, .07, .30), PIE[0], b=.3, jit=.03)                                      # repisa con velas y libros
    for x, r, h in ((-1.35, .085, .34), (-1.12, .065, .20), (1.30, .085, .28), (1.08, .06, .42)): vela(m, V(x, 3.55 - R - .27, -R_SALA + .16), r, h)
    y0 = 3.55 - R - .27
    for k, (w, h) in enumerate(((.30, .05), (.27, .045), (.24, .055))): m.caja(V(.42 - .03*k, y0 + h, -R_SALA + .15), uni(V(1, 0, .15*(k - 1))), Y, uni(V(-.15*(k - 1), 0, 1)), (w, h - .003, .19), TAPAS[(k*5 + 2) % 14], b=.35, jit=.03); y0 += 2*h

def pila(m, c, L, az, luz=None):
    """Pila de libros en el piso; luz: una vela arriba (radio, alto)."""
    y = 0.0
    for k in range(L):
        h, w, d = az.uniform(.05, .095), az.uniform(.26, .38), az.uniform(.20, .27); g = az.uniform(-28, 28); S = giro_y(g) @ X; D = giro_y(g) @ Z; o = c + V(az.uniform(-.04, .04), y + h, az.uniform(-.04, .04)); col = az.choice(TAPAS)
        m.caja(o, S, Y, D, (w*.96, h*.74, d*.95), W1, b=.1, jit=.04)
        for sg in (1, -1): m.caja(o + Y*sg*h*.84, S, Y, D, (w, h*.15, d), col, b=.4, jit=.03)
        m.caja(o - S*w*.985, S, Y, D, (.014, h*.97, d), col*.9, b=.5, jit=.03); y += 2*h
    if luz: vela(m, c + Y*y, *luz)
    return y

def esfera(m, c, r=.78):
    """Esfera armilar: anillos de oro con el mundo adentro."""
    o = c + Y*(1.55); m.loft([ovalo(c + Y*y, X, Z, k, k, n=12, p=2.2, fase=.5) for y, k in ((0, .46), (.07, .46), (.12, .34), (.20, .10), (.42, .075), (.50, .12), (.58, .06), (.74, .055))], lambda u, k, cc, nn: MAD[0] if k % 2 else MAD[1], jit=.03)
    for g in (0, 120, 240): d = polar(g + 20); m.tubo([c + Y*.10 + d*.40, c + Y*.03 + d*.62, c + Y*.10 + d*.70], [.055, .050, .06], O2, 'Metal', n=6)
    N = uni(V(.35, 1, .18)); aro(m, o, X, r, .030, O1, 'Metal', n=36, n2=5); aro(m, o, N, r*.94, .055, O2, 'Metal', n=36, n2=4); aro(m, o, uni(V(1, .2, .8)), r*.88, .022, O1, 'Metal', n=34, n2=5); aro(m, o, uni(V(-.7, .5, .8)), r*.80, .018, O0, 'Metal', n=32, n2=4)
    m.tubo([o - N*r*1.12, o + N*r*1.12], [.018]*2, O1, 'Metal', n=6); bola(m, o, .24, lambda u, k, cc, nn: BH.T1 if (k*3 + int(u*9)) % 5 < 3 else rgb('#5d9b62'), 'Pelo', n=14); bola(m, o + uni(V(1, .3, .4))*r*.62, .075, O0, 'Chispa', n=9); bola(m, o + uni(V(-.6, -.1, .9))*r*.70, .055, E0, 'Luna', n=8)
    m.tubo([c + Y*.72, o - Y*r*.98], [.05, .03], O2, 'Metal', n=6)

def telescopio(m, c):
    d = uni(V(-.62, .62, -.60)); o = c + Y*1.62; S, N = marco(d, Y)
    for g in (20, 140, 260): p = polar(g); m.tubo([o - Y*.08, c + p*.62], [.040, .028], MAD[0], n=6); m.gema(c + p*.62 + Y*.02, Y, .05, .02, O2, 'Metal', n=6)
    q = lambda t, r: ovalo(o + d*t, S, N, r, r, n=14, p=2, fase=.5); m.loft([q(-.95, .095), q(-.60, .100), q(-.58, .13), q(-.05, .135), q(-.03, .165), q(.85, .175), q(.88, .21), q(1.02, .21)], lambda u, k, cc, nn: O1 if u > .9 or .15 < u < .35 else (MAD[2] if k % 2 else MAD[1]), 'Metal', tapas=(True, False), jit=.03); m.loft([q(1.0, .19), q(.96, .02)], BH.T1, 'Luna', tapas=(False, True), jit=0)
    aro(m, o - d*.03, d, .165, .020, O1, n=16, n2=4); aro(m, o + d*.86, d, .20, .022, O0, n=16, n2=4); m.tubo([o - d*.95, o - d*1.10], [.055, .075], O2, 'Metal', n=8); bola(m, o - Y*.03, .10, O2, 'Metal', n=9)

def escalera(m, g):
    D = -polar(g); S = np.cross(Y, D); p0 = polar(g)*(R_SALA - 1.45); p1 = polar(g)*(R_SALA - .52) + Y*5.1
    for sg in (1, -1): m.tubo([p0 + S*sg*.30, p1 + S*sg*.26], [.045, .040], MAD[0], n=6, jit=.03)
    for k in range(13): t = (k + .7)/13.4; p = mz(p0, p1, t); m.tubo([p + S*.30, p - S*.30], [.030]*2, MAD[1], n=6, jit=.03)

def movil(m):
    """Lunas y estrellas de oro que cuelgan del techo."""
    az = random.Random(5)
    for k, (g, r, y) in enumerate(((205, 4.6, 4.9), (158, 4.4, 5.25), (232, 5.2, 4.3), (128, 5.3, 4.5), (184, 5.6, 5.9), (250, 4.4, 5.5), (110, 4.2, 5.6), (216, 5.9, 5.6), (146, 5.8, 5.9))):
        p = polar(g)*r + Y*y; m.tubo([p + Y*.16, p + Y*3.2], [.006]*2, O3, n=3, jit=0)
        if k % 3 == 1: medialuna(m, p, .24, .045, O1, 'Metal', eje=uni(V(math.sin(k), 0, 1.2)))
        else: estrella(m, p, .17 + .05*(k % 2), .05, O0 if k % 2 else O1, 'Metal', 5, .45, eje=uni(V(math.sin(k*2), 0, 1.2)))

def abierto(m, c, g, w=.36, col=0):
    """Un libro abierto, tirado en el piso."""
    S, D = giro_y(g) @ X, giro_y(g) @ Z
    for sg in (1, -1):
        m.caja(c + S*sg*w*.52 + Y*.016, S, Y, D, (w*.52, .012, w*.70), TAPAS[col], b=.4, jit=.03); malla = [[(c + S*sg*(.012 + w*.98*u) + D*w*.64*v + Y*(.034 + .055*math.sin(math.pi*min(1, u*1.12))**.8), Y) for v in (-1, 1)] for u in np.linspace(0, 1, 6)]; tela(m, malla if sg < 0 else malla, .010, W0, jit=.03)
        for j in range(4): m.caja(c + S*sg*w*.52 + D*w*(.42 - .26*j) + Y*.094, S, Y, D, (w*.32, .002, .010), rgb('#a58d6a'), b=.2, jit=0)

def construir(escala=ESCALA):
    for d in (BH.CARA, BH.EJE_OJO): d.clear()
    m = Modelo('Biblioteca', semilla=7); m.jit, m.jit_p = .045, .04; BH.materiales(m); m.pieza('Biblioteca', (0, 0, 0)); tablado(m); alfombra(m); az = random.Random(21); ventanal(m)
    for i, g in enumerate((204.0, 226.0, 248.0, 270.0, 292.0, 156.0, 134.0, 112.0, 90.0, 68.0)): estante(m, g, az)
    esfera(m, polar(222)*5.35); telescopio(m, polar(141)*5.25); escalera(m, 256); movil(m)
    for g, r, L, luz in ((198, 4.55, 5, (.085, .24)), (190, 5.0, 3, None), (165, 4.7, 4, (.10, .34)), (240, 4.75, 7, (.075, .20)), (246, 5.35, 3, (.09, .30)), (118, 4.8, 6, (.09, .22)), (110, 5.4, 3, None), (278, 5.1, 4, (.10, .30)), (86, 5.2, 5, (.085, .26)), (70, 4.9, 2, (.09, .22)), (293, 4.9, 3, (.08, .26))): pila(m, polar(g)*r, L, az, luz)
    for g, r, gi, c in ((176, 4.35, 24, 2), (262, 4.35, 70, 8), (100, 4.45, -64, 0)): abierto(m, polar(g)*r + Y*.0, gi, .36, c)
    for g, r, h in ((172, 5.3, .14), (178, 5.45, .30), (232, 5.95, .22), (128, 5.95, .26), (124, 6.1, .12)): vela(m, polar(g)*r, .09, h)
    m.hornear_luz(sin_mats=BH.LUCES + ('Cielo', 'LunaLlena', 'Crater'), dist=1.6, minimo=.34, dirs=64)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    return m

if __name__ == '__main__':
    ar = [a for a in sys.argv[1:] if not a.startswith('--')]; salida = ar[0] if ar else os.path.join(RAIZ, 'arte3d/pruebas/buho/Biblioteca.glb'); print(construir().escribir(salida))
