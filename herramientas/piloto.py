"""Halcón Piloto (campamento del Lince Comando), hecho desde cero: el as de la Fuerza Aérea del pelotón.

Quién es: el más rápido del campamento, y lo sabe. En el aire es perfecto; en el piso camina como pato. Se peina antes de cada misión, posa para fotos
que nadie saca y no soporta perder una pluma. Lleva paracaídas «por si acaso» y no piensa explicarlo. Debajo de la chaqueta guarda un avioncito de papel:
de pichón le daba miedo saltar del nido, y tiró ese avión para ver si el aire de verdad sostenía. Ahora, cuando nadie mira, le enseña a volar al Cabo Cascarón.
Su copiloto es Hélice, una libélula que cree que es helicóptero.

Lo que lleva: casco de jet con visera que baja (en combate los ojos son luces en el vidrio) y una marca por cada plato vencido, mascarilla de oxígeno con
manguera, chaqueta de cuero con cuello de chiporro, charreteras, alas de latón, arnés con broche redondo, paracaídas, bufanda blanca, tabla de vuelo en la pierna
con el dibujo que le hizo el Cabo, y la zarpa del campamento pintada en las alas, como en los aviones.

Se modela parado, en bloques (mide 1,30 hasta el casco), con las alas abiertas a los lados y la parte de arriba hacia atrás: así, al acostarse para volar, quedan
como alas. Piezas rígidas con su punto de giro. Ejes: y arriba, +z adelante; «D» es +x. Lo que empieza con Fx son efectos escondidos (escala 0,002).

    piloto.py          el modelo                             aereo.py            motor de vuelo (alas por tramos, plumas en abanico, garras)
    piloto_cuerpo.py   guardia, caras y lo que cuelga        piloto_fx.py        efectos y señales
    piloto_clips.py    esperas, paseos y emociones           piloto_ataques.py   la pelea, con el recluta de trapo del lince de rival
    piloto_campo.py    la pista del campamento               piloto_lamina.py, piloto_video.py, piloto_sonido.py

Uso: python3 herramientas/piloto.py [salida.glb] [Clip,Clip...|-]     («-» = sin animaciones; por defecto arte3d/pruebas/piloto/Halcon_piloto.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from escultura import *
from comando import Masa, simetrico, corazon_
from raton_ladron import bola, aro, disco, costura
from aereo import ABIERTA, NPRI, NSEC, NTER, NCOL, abanico_pri, abanico_sec, abanico_ter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SALIDA = os.path.join(RAIZ, 'arte3d/pruebas/piloto/Halcon_piloto.glb')
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
_malla = malla
def malla(m, P, col, mat='Pluma', **k): _malla(m, P, col, mat, **k)

A0, A1, A2, A3, A4, A5 = (rgb(c) for c in ('#b9cde6', '#7f9cc4', '#50709f', '#35507c', '#1f3052', '#121b31'))      # pizarra
C0, C1, C2, C3 = (rgb(c) for c in ('#fffaf0', '#f8ead0', '#e6cda4', '#b8966a'))                                    # crema del pecho
G0, G1, G2 = (rgb(c) for c in ('#e4e6ea', '#aab2c0', '#59617a'))                                                   # bajo las alas
Q0, Q1, Q2, Q3 = (rgb(c) for c in ('#ffe873', '#ffc927', '#e0940f', '#96600c'))                                    # patas, cera y párpado
K0, K1 = rgb('#343a48'), rgb('#15181f')                                                                            # garras, delineado
L0, L1, L2, L3 = (rgb(c) for c in ('#b9783f', '#8a5128', '#5f3518', '#3a1f0e'))                                    # cuero de la chaqueta
H0, H1, H2 = (rgb(c) for c in ('#fff3da', '#ecd6ae', '#c5a573'))                                                   # chiporro
W0, W1, W2 = (rgb(c) for c in ('#ffffff', '#e9eef6', '#b9c4d6'))                                                   # casco y bufanda
N0, N1, N2 = (rgb(c) for c in ('#ffb03a', '#ff7a14', '#c24c06'))                                                   # naranja de señal
M0, M1, M2 = (rgb(c) for c in ('#3f5f9c', '#274174', '#15254a'))                                                   # azul marino
V0, V1, V2, V3 = (rgb(c) for c in ('#a3ae6a', '#77854a', '#53602f', '#333d1d'))                                    # correas y paracaídas, verde oliva
S0, S1, S2, S3 = (rgb(c) for c in ('#f4f7fa', '#bac4cf', '#7c8896', '#3c4552'))                                    # acero
O0, O1, O2 = (rgb(c) for c in ('#ffe89a', '#f3bb3a', '#b57a1c'))                                                   # latón
B1, B2, B3 = (rgb(c) for c in ('#4a4f5c', '#2c303a', '#181a21'))                                                   # goma
R0, R1, R2 = (rgb(c) for c in ('#ff5a4e', '#e01f2d', '#8f0e1d'))                                                   # rojo del campamento
T0, T1, T2 = (rgb(c) for c in ('#a6fff0', '#22cdbd', '#0d7d85'))                                                   # Hélice, turquesa
BOCA, BOCA2, LEN, LEN2, NEGRO, BLANCO, ESCL, ESCL2 = (rgb(c) for c in ('#4a0d1c', '#a5303f', '#ff8a96', '#d9566c', '#0f0d14', '#ffffff', '#fffdf6', '#e4e0d6'))
IR = tuple(rgb(c) for c in ('#ffe07a', '#ffb01f', '#e2740c', '#6b2a08'))                                           # iris ámbar

def materiales(m):
    m.material('Pluma', (.5, .5, .5), rug=.85); m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Tela', (.5, .5, .5), rug=.95); m.material('Cuero', (.5, .5, .5), rug=.6); m.material('Goma', (.5, .5, .5), rug=.5)
    m.material('Pintura', (.52, .52, .53), rug=.3); m.material('Vidrio', (.34, .36, .42), met=.42, rug=.12); m.material('Tinta', (.10, .10, .10), rug=.35); m.material('Metal', (.60, .60, .62), met=.40, rug=.30); m.material('Oro', (.60, .58, .54), met=.36, rug=.34)
    m.material('Ojo', (.42, .42, .42), emis=(.26, .25, .23), fuerza=1.0, rug=.3); m.material('Iris', (.36, .30, .10), emis=(.30, .16, .01), fuerza=1.0, rug=.3); m.material('Brillo', (.05, .05, .05), emis=(1.0, 1.0, 1.0), fuerza=1.15, rug=.4); m.material('Humo', (.44, .44, .44), emis=(.20, .20, .20), rug=1.0)
    E = lambda n, c, f=1.0: m.material(n, tuple(.05*x + .008 for x in c), emis=c, fuerza=f, rug=.7)
    E('FxRojo', (1.0, .060, .040), 1.1); E('FxNaranja', (1.0, .36, .05), 1.1); E('FxSol', (1.0, .76, .18), 1.1); E('FxVerde', (.34, 1.0, .10), 1.0); E('FxAgua', (.20, .66, 1.0), 1.0); E('FxRosa', (1.0, .22, .42), 1.05); E('FxCielo', (.62, .86, 1.0), 1.0); E('Hud', (1.0, .58, .08), 1.15)

def lim_(x): return min(1.0, max(0.0, x))
def esp(p, s): return V(p[0]*s, p[1], p[2])
def arriba_(n): return .5 + .5*float(n[1])

# ------------------------------------------------------------------------------ plumas
PRIM = ((0, .30), (.08, .62), (.22, .86), (.42, .98), (.60, 1.0), (.76, .90), (.88, .66), (.96, .34), (1, .06)); REDO = ((0, .45), (.12, .82), (.34, 1.0), (.62, 1.0), (.82, .84), (.94, .52), (1, .14)); CORTA = ((0, .62), (.30, 1.0), (.66, .92), (.90, .52), (1, .10))
def pluma(m, p, f, n, lead, L, w, col, perfil=REDO, t=.0045, asim=1.0, comba=0.0, cae=0.0, u0=0.0, u1=1.0, mat='Pluma', jit=.03):
    """Una pluma: nace en p, apunta a f; n = lomo; lead = lado del filo. col(u, lomo, filo) -> color. comba dobla la punta hacia n; cae baja la punta."""
    f, n, lead = uni(f), uni(n), uni(lead); q = [x for x in perfil if u0 < x[0] < u1]; an = lambda u: float(np.interp(u, [x[0] for x in perfil], [x[1] for x in perfil])); us = [u0] + [x[0] for x in q] + [u1]; secs = []
    for u in us: c = p + f*L*u + n*(comba*u*u - cae*u)*L; k = an(u); secs.append(np.array([c + lead*w*asim*k - n*t*.3, c + n*t*(.35 + .65*k), c - lead*w*k - n*t*.3, c - n*t*.45]))
    nu = len(us) - 1; m.loft(secs, lambda u, k, c, nn: col(us[min(nu - 1, int(u*nu))]*.5 + us[min(nu, int(u*nu) + 1)]*.5, k in (0, 1), k in (0, 3)), mat, (True, True), jit=jit, jit_p=.03)
def barrada(c0, c1, claro, barra, n=6, punta=None, borde=.0):
    """Pluma de ala: por arriba pizarra con barras apenas marcadas; por abajo clara con barras oscuras."""
    def f(u, lomo, filo):
        b = int(u*n*2) % 2 == 1
        if punta is not None and u > .93: return punta
        if lomo: q = mz(c0, c1, lim_(u*1.15)); return mz(q, A5, .30) if b and not filo else (mz(q, A0, .16) if filo else q)
        return mz(barra, claro, .15) if b and not filo else (claro if u < .82 else mz(claro, barra, .6))
    return f

# ------------------------------------------------------------------------------ tronco
TOR = Masa(elip((0, .690, .026), (.150, .150, .138)), (elip((0, .590, .010), (.142, .120, .128)), .08), (elip((0, .500, -.012), (.120, .088, .108)), .07), (elip((.104, .778, -.012), (.072, .066, .078)), .06), (elip((-.104, .778, -.012), (.072, .066, .078)), .06), (elip((0, .850, .004), (.088, .080, .088)), .06))
def tor(y, az, s=0.0): return TOR.rayo(V(0, y, 0), rumbo(az, 0), .5, s)
VUELTA = [360*k/32 for k in range(32)]
def pecho_color(c, n, u=0, v=0):
    """Crema con barras oscuras al frente (cada vez más juntas hacia abajo), pizarra atrás."""
    az = abs(math.degrees(math.atan2(c[0], c[2] + .02))); atras = lim_((az - 96)/14)
    b = mz(C1, C0, arriba_(n)) if c[1] > .60 else mz(C2, C1, arriba_(n)); y = c[1] + .010*math.cos(c[0]*46) ; r = (y*30) % 1.0; ba = lim_((.80 - c[1])/.12); b = mz(b, G2, .85*ba) if r < .34 and az > 5 + 8*math.sin(y*90)**2 else b
    return mz(b, mz(A4, A2, arriba_(n)), atras)

def tronco(m):
    m.pieza('Cadera', (0, .505, -.005), 'Halcon'); ys = (.424, .448, .478, .512, .548, .585, .62); P = np.array([[V(0, .412, -.012)]*32] + [np.array([tor(y, a) for a in VUELTA]) for y in ys]); malla(m, P, pecho_color, cv=True, ref=(0, .52, 0))
    # plumitas de la panza y la rabadilla, en capas
    for k_, y in enumerate((.590, .562, .534, .506, .478, .452)):
        for i in range(15):
            a = (i + .5*(k_ % 2))*24.0; p = tor(y, a, .001); n = TOR.normal(p); at = abs(((a + 180) % 360) - 180); fr = at < 100; bar = (k_ + i) % 2 == 0; c0 = (C1 if fr else A3); c1 = (C0 if fr else A2)
            pluma(m, p + n*.002, uni(-Y*1.0 + n*.16), n, np.cross(n, -Y), .058, .030, (lambda u, lomo, filo, c0=c0, c1=c1, fr=fr, bar=bar: (G2 if .42 < u < .62 and fr else mz(c0, c1, u))), CORTA, t=.005, cae=.04)
    m.pieza('Pecho', (0, .610, 0), 'Cadera'); m.pieza('Torax', (0, .705, .010), 'Pecho')
    P = np.array([np.array([tor(y, a) for a in VUELTA]) for y in (.560, .600, .640, .680, .720, .760, .800, .840, .880)]); malla(m, P, pecho_color, cv=True, ref=(0, .72, 0))
    for k_, y in enumerate((.860, .826, .790, .754, .718, .682, .646, .610, .574)):          # pechera de plumas que asoma por la chaqueta abierta
        n_ = 5 if k_ % 2 else 6
        for i in range(n_):
            a = (i - (n_ - 1)/2)*11.5; p = tor(y, a, .002); n = TOR.normal(p); ba = lim_((.862 - y)/.08); pluma(m, p, uni(-Y + n*.18), n, np.cross(n, -Y), .054, .024, lambda u, lomo, filo, ba=ba: mz(mz(C2, C1, u), G2, .95*ba*(.40 < u < .66)), CORTA, t=.006, cae=.05)
    chaqueta(m); cola(m)

# ------------------------------------------------------------------------------ chaqueta, arnés y paracaídas
ABRE = lambda f: float(np.interp(f, (0, .15, .5, .8, 1), (10, 15, 23, 30, 40)))
def cuero(c, n, u=0, v=0):
    f = arriba_(n); b = mz(L2, L1, lim_(f*1.5)); r = ruido(c, 17, 4); b = mz(b, L0, .45*lim_((f - .55)*2.2)); return mz(b, L0, .30) if r > .74 else (mz(b, L3, .30) if r < .24 else b)
def lana(c, n, u=0, v=0): f = arriba_(n); b = mz(H2, H1, lim_(f*1.7)) if f < .6 else mz(H1, H0, (f - .6)*2.2); return mz(b, H2, .22) if ruido(c, 60, 3) > .66 else b
def chiporro(m, pts, r, sem=0, mat='Pelo'):
    """Rollo de lana: motas apretadas a lo largo de una línea."""
    P = [np.asarray(p, float) for p in pts]; L = [0.0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + float(np.linalg.norm(b - a)))
    cl = list(zip(L, P)); k = max(2, int(L[-1]/(r*.95))); az = random.Random(sem)
    for i in range(k + 1):
        c = curva(cl, L[-1]*i/k); q = r*az.uniform(.92, 1.12); bola(m, c + V(az.uniform(-.1, .1), az.uniform(-.1, .1), az.uniform(-.1, .1))*r, (q, q*.95, q), lambda u, k_, p, n: lana(p, n), mat, n=8, filas=(-.95, -.62, 0, .62, .95), eje=uni(V(az.uniform(-1, 1), 1.5, az.uniform(-1, 1))))

S_J = V(.146, .792, -.030)
def chaqueta(m):
    m.en('Torax'); ys = [.548, .572, .605, .645, .690, .735, .780, .820, .848]; n_ = len(ys); P = []
    for i, y in enumerate(ys): ab = ABRE(i/(n_ - 1)); A = [ab + (360 - 2*ab)*j/39 for j in range(40)]; P.append([tor(y, a, .016 + .0045*math.sin(math.radians(a*6) + i*1.3)*(i < 7) + (.004 if i < 2 else 0)) for a in A])
    P = np.array(P); N = normales(P, (0, .70, 0)); pano(m, P, N, .010, cuero, 'Cuero', dorso=H1, borde=L3)
    # pretina de punto, cierres y costuras
    for h in range(4): m.tubo([tor(.548 - .009*h, 12 + 336*j/36, .021 - .003*h) for j in range(37)], [.0078]*37, lambda u, k, c, n: V2 if int(u*72) % 2 else V3, 'Tela', n=5)
    for j, s in ((0, 1), (-1, -1)):
        for i in range(n_*3 - 2): f = i/(n_*3 - 3)*(n_ - 1); a = int(min(n_ - 2, f)); q = mz(P[a][j], P[a + 1][j], f - a) + N[a][j]*.010; m.caja(q, X, Y, Z, (.0062, .0038, .0040), O1 if i % 2 else O2, 'Oro', b=.3)
    for a in (74, -74, 128, -128): m.tubo([tor(y, a, .0285) for y in (.56, .60, .65, .70, .745)], [.0026]*5, L3, 'Cuero', n=4)
    for s in (1, -1):          # bolsillos cortados en diagonal, con cierre
        a0 = s*42; q = [tor(y, a, .029) for y, a in ((.640, a0 - s*9), (.612, a0), (.584, a0 + s*9))]; m.tubo(q, [.0062]*3, L3, 'Cuero', n=5); m.tubo([p + uni(p - V(0, p[1], 0))*.004 for p in q], [.0026]*3, O1, 'Oro', n=4); p = q[0]; m.mechon(p + uni(p - V(0, p[1], 0))*.006, V(0, -1, .1), .022, .0045, .003, O1, O0, arriba=Z, mat='Oro')
    # solapas y cuello de chiporro
    C_ = [P[i][0] + N[i][0]*.012 for i in range(4, n_)] ; D_ = [P[i][-1] + N[i][-1]*.012 for i in range(4, n_)]
    for s, L_ in ((1, C_), (-1, D_)): chiporro(m, [p + V(s*.010, 0, .004) for p in L_], .0225, 3 + s)
    cu = [V(math.sin(math.radians(a))*.128, .868 + .020*(1 - math.cos(math.radians(a)))*.5 - .018*lim_(math.cos(math.radians(a))), math.cos(math.radians(a))*.122 - .004) for a in np.linspace(38, 322, 25)]; chiporro(m, cu, .034, 11); chiporro(m, [p*np.array([1.10, 1, 1.10]) - Y*.026 for p in cu[2:-2]], .027, 12)
    for s in (1, -1):          # sisas de lana y charreteras
        c = esp(S_J, s); chiporro(m, [c + V(s*.006 + s*.018*math.sin(g), .072*math.cos(g), .066*math.sin(g)*(1.0)) for g in np.linspace(-.2, TAU - .5, 18)], .0165, 20 + s)
        T = rz(math.radians(-s*16)); q = V(s*.112, .846, -.006); m.caja(q, T @ X, T @ Y, Z, (.046, .0075, .027), M1, 'Tela', b=.4); [m.caja(q + T @ V(s*(.004 + .014*k), .0085, 0), T @ X, T @ Y, Z, (.0040, .0022, .0275), O1, 'Oro', b=.3) for k in range(3)]; m.gema(q + T @ V(-s*.034, .009, 0), T @ Y, .0085, .0045, O0, 'Oro', n=7)
    # alas de latón (con una garra al medio) y el parche redondo del campamento
    p = tor(.742, 43, .030); n = uni(TOR.normal(p)); t = uni(np.cross(Y, n)); u_ = np.cross(n, t); m.gema(p + n*.004, n, .0115, .007, R1, 'Pintura', n=8); aro(m, p + n*.004, n, .0125, .0032, O1, 'Oro', n=10, n2=4, arriba=u_)
    for s in (1, -1): [m.mechon(p + n*.002 + t*s*.010 + u_*(.006 - .006*k), uni(t*s + u_*(.34 - .30*k)), .040 - .008*k, .0052, .0030, O0 if k == 0 else O1, O1, arriba=n, mat='Oro') for k in range(3)]
    p = tor(.742, -43, .030); n = uni(TOR.normal(p)); zarpa_(m, p, n, .031)
    m.o2 = tor(.690, -36, .040); n = uni(TOR.normal(m.o2)); aro(m, m.o2, n, .0165, .0050, B1, 'Goma', n=10, n2=5); m.gema(m.o2, n, .013, .006, B3, 'Goma', n=8)          # conector de la manguera
    # el dibujo de la espalda: el Cabo Cascarón montado en un avión de papel
    E = lambda x, y, h: TOR.rayo(V(-x, .765 + y, 0), -Z, .5, .0275 + h); ci = lambda r, h, r2=None: np.array([E(r*math.cos(a), (r2 or r)*math.sin(a), h) for a in (TAU*(k + .5)/22 for k in range(22))]); m.loft([ci(.071, -.004, .060), ci(.071, .003, .060), ci(.064, .0040, .054), ci(.002, .0046)], [N1, A1, A1], 'Tela', (False, True), jit=.05)
    pol = lambda L, h, col: m.loft([np.array([E(x, y, h0) for x, y in L]) for h0 in (h - .003, h)], col, 'Tela', (False, True), jit=.02); pol([(-.050, -.010), (.050, .002), (-.034, -.034)], .0085, W0); pol([(-.034, -.034), (.050, .002), (-.020, -.022)], .0105, W2); ov = lambda x0, y0, a, b, h, col: pol([(x0 + a*math.cos(g), y0 + b*math.sin(g)) for g in (TAU*(k + .5)/12 for k in range(12))], h, col); ov(-.004, .006, .019, .018, .0120, Q1); ov(-.002, .021, .0165, .0115, .0140, W0); ov(.006, .008, .0032, .0040, .0140, NEGRO); pol([(.013, .008), (.023, .004), (.013, .001)], .0140, N1)
    arnes(m)

def zarpa_(m, p, n, r, fondo=(R2, R1), mat='Pintura'):
    """La insignia del campamento: tres garras blancas sobre rojo, con borde de latón (la misma del lince)."""
    n = uni(n); t = uni(np.cross(Y, n)) if abs(n[1]) < .9 else X; u = np.cross(n, t); ci = lambda k, h: np.array([p + n*h + (t*math.cos(a) + u*math.sin(a))*r*k for a in (TAU*(j + .5)/18 for j in range(18))]); m.loft([ci(1, -.006), ci(1, .003), ci(.86, .0045)], O1, 'Oro', (False, False), jit=.03); m.loft([ci(.86, .0035), ci(.4, .0046), ci(.02, .0050)], list(fondo), mat, (False, True), jit=.04)
    for x in (-.30, 0, .30): m.tubo([p + n*.0045 + (t*(x + .16) + u*.58)*r, p + n*.0085 + t*x*r, p + n*.0045 + (t*(x - .18) - u*.58)*r], [.0006, r*.095, .0006], W0, 'Tela', n=5, jit=0)

def cinta(m, P, w, g, col, mat='Tela', borde=None):
    """Correa: tira plana pegada al cuerpo. P = [(punto, normal)]."""
    banda(m, [p for p, _ in P], [n for _, n in P], w, g, col, mat)
def arnes(m):
    m.en('Torax'); s_ = .031; q = lambda y, a, h=s_: (lambda p: (p, uni(TOR.normal(p))))(tor(y, a, h)); w = lambda u, k, c, n: V1 if arriba_(n) > .42 else V2
    broche = q(.628, 0, .034)[0]
    for s in (1, -1):
        cinta(m, [q(.805, s*60), q(.770, s*50), q(.730, s*38), q(.690, s*25), q(.655, s*12), q(.634, s*3)], .0125, .0036, w); cinta(m, [q(.634, s*3), q(.630, s*20), q(.632, s*45), q(.636, s*80), q(.640, s*115), q(.645, s*150)], .0125, .0036, w)
        p, n = q(.722, s*35.5, .036); t = uni(np.cross(Y, n)); m.caja(p, t, np.cross(n, t), n, (.019, .010, .0035), S1, 'Metal', b=.35); m.caja(p + n*.003, t, np.cross(n, t), n, (.012, .0045, .002), S3, 'Tinta', b=.2)          # hebilla
    n = Z; disco(m, broche + n*.006, n, .030, .009, S1, 'Metal', n=16); disco(m, broche + n*.014, n, .023, .005, N1, 'Pintura', n=16); [m.caja(broche + n*.020, eje_giro(n, a) @ X, eje_giro(n, a) @ Y, n, (.017, .0040, .003), W0, 'Pintura', b=.3) for a in (.6, .6 + math.pi/2)]          # broche de apertura rápida
    # paracaídas: mochila baja, con la argolla roja a mano
    c = V(0, .640, -.178); m.pieza('Mochila', c + V(0, .05, .03), 'Torax'); m.caja(c, X, Y, Z, (.098, .066, .040), V1, 'Tela', b=.45, jit=.05); m.caja(c + V(0, -.006, -.034), X, Y, Z, (.074, .046, .012), V2, 'Tela', b=.5); [m.caja(c + V(x, 0, -.004), X, Y, Z, (.0095, .070, .0445), V3, 'Tela', b=.3) for x in (-.050, .050)]; [m.caja(c + V(x, .018, -.0495), X, Y, Z, (.012, .009, .003), S1, 'Metal', b=.3) for x in (-.050, .050)]
    G = [(-.032, -.010), (.032, -.010), (0, .020)]; m.tubo([c + V(x*.8, y*.8 - .004, -.050) for x, y in ((-.030, 0), (0, .018), (.030, 0), (0, -.012), (-.030, 0))], [.0022]*5, W0, 'Tela', n=4)          # un paracaídas bordado
    p = c + V(.106, .028, .012); m.pieza('Argolla', p, 'Mochila'); aro(m, p + V(.012, -.022, 0), uni(V(.5, 0, -1)), .020, .0052, R1, 'Pintura', n=14, n2=6); m.tubo([p + V(-.012, 0, 0), p + V(.008, -.004, 0)], [.004, .004], S1, 'Metal', n=5)

def cola(m):
    """Nueve timoneras que se abren en abanico, con barras y la punta clara."""
    b = V(0, .462, -.088); m.pieza('Cola', b, 'Cadera'); bola(m, b + V(0, -.012, .004), (.050, .046, .038), lambda u, k, c, n: mz(A4, A2, arriba_(n)) if n[2] < .2 else C2, 'Pluma', n=10)
    orden = sorted(range(NCOL), key=lambda i: abs(i - (NCOL - 1)/2)); alt = {i: k for k, i in enumerate(orden)}
    for i in range(NCOL):
        g = (i - (NCOL - 1)/2)/((NCOL - 1)/2); p = b + V(g*.026, -.022, -.004 - .0026*(NCOL - alt[i])); m.pieza(f'Rec{i}', p, 'Cola'); L = .405 - .040*abs(g)**1.6; pluma(m, p, -Y, -Z, X*(1 if g > 0 else -1) if g else X, L, .034, barrada(A3, A2, G0, G2, 5, C0), REDO, t=.0042, asim=.8 if g else 1.0, comba=.02)
        pluma(m, p - Z*.006 + Y*.012, -Y, -Z, X, .150, .028, lambda u, lomo, filo: mz(A4, A2, u), CORTA, t=.004, cae=.03); pluma(m, p + Z*.008 + Y*.010, -Y, Z, X, .130, .026, lambda u, lomo, filo: G2 if .45 < u < .65 else C1, CORTA, t=.004, cae=.03)

# ------------------------------------------------------------------------------ alas
LH, LF, LM = .185, .245, .165
def u2(a, s=1): a = math.radians(a); return V(s*math.cos(a), math.sin(a), 0)
E_J = S_J + u2(ABIERTA['h'])*LH; W_J = E_J + u2(ABIERTA['f'])*LF; T_J = W_J + u2(ABIERTA['m'])*LM
LPRI = (.330, .345, .368, .400, .440, .485, .530, .572, .600, .575); LSEC = (.285, .292, .298, .302, .305, .308, .312, .320)
def alas(m):
    m.brazo, m.mano, m.pluma, m.patagio = {}, {}, {}, {}; no = -Z
    for s, l in ((1, 'D'), (-1, 'I')):
        S, E, W, T = (esp(q, s) for q in (S_J, E_J, W_J, T_J)); m.brazo[l] = dict(S=S, E=E, W=W); dh, df, dm = uni(E - S), uni(W - E), uni(T - W)
        def hueso_(a, b, d, secs, lado):          # lomo pizarra, vientre crema con barras; aplanado
            f = np.cross(no, d)*s; f = f if f[1] > 0 else -f; m.loft([np.array([a + (b - a)*t + f*math.cos(g)*w + no*math.sin(g)*h*(1 if math.sin(g) > 0 else .9) for g in (TAU*(k + .5)/12 for k in range(12))]) for t, w, h in secs], lambda u, k, c, n: (mz(A4, A3, .5 + .5*float(n[1])) if n[2] < .15 else (G2 if int(u*9) % 2 and ruido(c, 40, 2) > .3 else C1)), 'Pluma')
        # el pliegue de adelante, del hombro a la muñeca
        v = W - S; m.patagio[l] = dict(L=float(np.linalg.norm(v)), B=base_(v, no)); m.pieza('Patagio' + l, S, 'Pecho'); vv = uni(v); pe = np.cross(no, vv)*s; pe = pe if pe[1] > 0 else -pe; D_ = m.patagio[l]['L']
        for j in range(7): u = .06 + .13*j; p = S + v*u + pe*.018; [pluma(m, p + no*sg*(.016 - .004*q) - pe*.030*q, uni(-pe + dm*.18), no*sg, dm, .078, .030, (lambda u_, lomo, filo, q=q: mz(A4, A3 if q else A2, u_)) if sg > 0 else (lambda u_, lomo, filo: G2 if .4 < u_ < .62 else C1), CORTA, t=.006, cae=.10) for q in range(2) for sg in (1, -1)]
        m.tubo([S + v*u + pe*(.022 + .010*math.sin(math.pi*u)) for u in np.linspace(-.02, 1.0, 9)], [.014, .017, .018, .018, .018, .017, .016, .015, .013], lambda u, k, c, n: A3 if n[2] < .2 else C1, 'Pluma', n=6)
        m.pieza('Brazo' + l, S, 'Pecho'); hueso_(S, E, dh, ((-.20, .030, .028), (-.06, .058, .048), (.25, .060, .050), (.65, .050, .042), (1.0, .042, .034), (1.10, .024, .020)), s)
        m.pieza('Antebrazo' + l, E, 'Brazo' + l); hueso_(E, W, df, ((-.08, .028, .026), (.05, .042, .038), (.4, .040, .038), (.8, .034, .032), (1.0, .030, .028), (1.05, .018, .016)), s)
        m.pieza('Mano' + l, W, 'Antebrazo' + l); hueso_(W, T, dm, ((-.10, .020, .016), (.02, .032, .025), (.4, .027, .020), (.8, .020, .014), (1.0, .013, .010), (1.06, .004, .004)), s)
        # brazalete naranja y la insignia del campamento sobre el ala, como en los aviones
        aro(m, W + dm*.020, dm, .034, .0070, N1, 'Tela', n=14, n2=6, arriba=Y, r2=.028); [aro(m, W + dm*(.020 + q), dm, .033, .0036, W0, 'Tela', n=14, n2=5, arriba=Y, r2=.027) for q in (-.011, .011)]
        # álula: el pulgar
        q = W + dm*.030 + pe*.020; m.pieza('Alula' + l, q, 'Mano' + l); [pluma(m, q + no*(.010 - .005*k), uni(dm*1.0 + V(0, .05 - .13*k, 0)), no, pe, .115 - .018*k, .017, barrada(A4, A3, G1, G2, 3), REDO, t=.004) for k in range(2)]
        o = m.pluma[l] = dict(pri=[], sec=[], ter=[], ejp=[], ejs=[])
        def cobertoras(p, f, lead, k, w, L_=1.0):          # filas que tapan la raíz de cada pluma, por arriba y por abajo
            for a, L, h, c0, c1 in ((-.034, .076, .0330, A4, A3), (-.012, .092, .0290, A4, A2), (.014, .110, .0230, A3, A2), (.045, .140, .0160, A3, A1)): pluma(m, p + f*a + no*(h + .0009*k), f, no, lead, L*L_, w, lambda u, lomo, filo, c0=c0, c1=c1: mz(c0, c1, lim_(u*1.2)) if u < .86 else mz(c1, A0, .55), CORTA, t=.0048, cae=.09)
            for a, L, h in ((-.026, .084, .0280), (.006, .100, .0220), (.040, .120, .0140)): pluma(m, p + f*a - no*(h + .0009*k), f, -no, lead, L*L_, w, lambda u, lomo, filo: (G2 if .42 < u < .60 else mz(C1, C0, u)), CORTA, t=.0045, cae=.08)
        for i in range(NPRI):
            a = abanico_pri(i, 1.0); f = u2(a, s); u = i/(NPRI - 1); p = W + (T - W)*(.06 + .92*u**.92); lead = V(-s*math.sin(math.radians(a)), math.cos(math.radians(a)), 0); lead = V(s*-math.sin(math.radians(a)), math.cos(math.radians(a)), 0); L, w = LPRI[i], .0385 - .006*u; q = p + no*(.0035 - .0024*i); m.pieza(f'Pri{l}{i}', p, 'Mano' + l); o['pri'].append(a); ej = np.cross(f, no); o['ejp'].append(ej)
            ct = barrada(A4, A5, G0, G2, 7, None); pluma(m, q, f, no, lead, L, w, ct, PRIM, t=.0046, asim=.62, comba=.03, u1=.62); cobertoras(p, f, lead, i, .0285 - .006*u, 1.0 - .22*u)
            k_ = q + f*L*.60 + no*(.03*.36)*L; m.pieza(f'Pun{l}{i}', k_, f'Pri{l}{i}'); pluma(m, q, f, no, lead, L, w*1.0, ct, PRIM, t=.0040, asim=.62, comba=.03, u0=.585)
        for i in range(NSEC):
            a = abanico_sec(i, 1.0); f = u2(a, s); u = i/(NSEC - 1); p = E + (W - E)*(.06 + .88*u); lead = V(s*-math.sin(math.radians(a)), math.cos(math.radians(a)), 0); m.pieza(f'Sec{l}{i}', p, 'Antebrazo' + l); o['sec'].append(a); o['ejs'].append(np.cross(f, no)); pluma(m, p + no*(.0045 + .0016*(NSEC - i)), f, no, lead, LSEC[i], .0400, barrada(A4, A3, G0, G2, 6, C1), REDO, t=.0045, asim=.80, comba=.03); cobertoras(p, f, lead, i, .0300)
        for i in range(NTER):
            a = abanico_ter(i, 1.0); f = u2(a, s); u = i/max(1, NTER - 1); p = S + (E - S)*(.34 + .56*u); lead = V(s*-math.sin(math.radians(a)), math.cos(math.radians(a)), 0); m.pieza(f'Ter{l}{i}', p, 'Brazo' + l); o['ter'].append(a); pluma(m, p + no*(.012 + .0018*(NTER - i)), f, no, lead, .250 + .015*i, .0430, barrada(A3, A2, G0, G2, 5, C1), REDO, t=.005, comba=.03); cobertoras(p, f, lead, i, .036)
        m.en('Antebrazo' + l); zarpa_(m, E + df*LF*.46 - V(0, .038, 0) + no*.0455, no, .040)
        m.mano[l] = dict(f=dm, p=Z.copy(), t=pe, c=T + dm*.10 + Z*.012, s=s, dedos=())
def base_(f, p): f = uni(f); p = np.asarray(p, float); p = uni(p - f*np.dot(f, p)); return np.column_stack([f, p, np.cross(f, p)])

# ------------------------------------------------------------------------------ patas
H_J, K_J, A_J, F_J = V(.072, .458, .004), V(.098, .372, .088), V(.096, .196, -.040), V(.100, .034, .016)
def patas(m):
    m.pata = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        H, K, A, T = (esp(q, s) for q in (H_J, K_J, A_J, F_J)); d = uni(K - H); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f
        an = lambda P, Q, L, o_, f_, n=12: [np.array([P + (Q - P)*t + (o_*math.cos(g) + f_*math.sin(g))*r for g in (TAU*(j + .5)/n for j in range(n))]) for t, r in L]; barr = lambda c, n: (G2 if (c[1]*34 + .3*math.cos(c[0]*60)) % 1.0 < .36 else mz(C2, C0, arriba_(n)))
        m.pieza('Muslo' + l, H, 'Cadera'); cre = lambda u, k, c, n: mz(C2, C1, arriba_(n)); m.loft(an(H, K, ((-.38, .036), (-.06, .074), (.45, .086), (.95, .076), (1.3, .042)), o, f), cre, 'Pluma')
        def faldita(P0, P1, d_, o_, f_, filas, n, L, w, lb=0.0):          # filas de plumas cortas, con su barra oscura cerca de la punta
            for k_, (t, rr) in enumerate(filas):
                for i in range(n): g = TAU*(i + .5*(k_ % 2))/n; e = o_*math.cos(g) + f_*math.sin(g); pluma(m, P0 + (P1 - P0)*t + e*rr, uni(d_ + e*.22), e, np.cross(e, d_), L, w, lambda u, lomo, filo: mz(G1, G2, .75) if .62 < u < .80 and k_ % 2 == 0 else mz(C2, C1, u), CORTA, t=.0052, cae=.05)
        faldita(H, K, d, o, f, ((-.10, .071), (.22, .083), (.54, .085), (.84, .078)), 11, .066, .027)
        d2 = uni(A - K); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; m.pieza('Pierna' + l, K, 'Muslo' + l); m.loft(an(K, A, ((-.22, .034), (-.10, .064), (.12, .076), (.40, .070), (.68, .050), (.90, .028), (1.02, .020)), o2, f2), cre, 'Pluma')
        faldita(K, A, d2, o2, f2, ((-.02, .070), (.15, .075), (.32, .071), (.49, .062), (.65, .050), (.79, .037)), 10, .062, .025)          # el pantalón de plumas
        for el, n_ in ((66, 6), (40, 9), (14, 11)):          # la rodilla
            for i in range(n_): g = TAU*(i + .5*(el == 40))/n_; e = o2*math.cos(g) + f2*math.sin(g); ce, se = math.cos(math.radians(el)), math.sin(math.radians(el)); no_ = e*ce - d2*se; pluma(m, K + no_*.079, uni(d2*ce + e*se + no_*.12), no_, np.cross(no_, d2*ce + e*se), .062, .026, lambda u, lomo, filo: mz(G1, G2, .75) if .62 < u < .80 and el == 40 else mz(C2, C1, u), CORTA, t=.0052, cae=.10)
        # caña escamada
        d3 = uni(T - A); o3 = uni(X*s - d3*np.dot(X*s, d3)); f3 = np.cross(d3, o3); f3 = f3 if f3[2] > 0 else -f3; m.pieza('Cana' + l, A, 'Pierna' + l); L = [(-.10, .014), (.0, .023)]
        for k_ in range(7): L += [(.06 + .125*k_, .0205 - .0007*k_), (.150 + .125*k_, .0225 - .0007*k_)]
        m.loft(an(A, T, L + [(1.0, .022)], o3, f3, 9), lambda u, k, c, n: mz(Q2, Q1, arriba_(n)) if n[2] > -.2 else Q2, 'Goma', jit=.05)
        for t in ((.40,) if s > 0 else (.30, .52)): aro(m, mz(A, T, t), d3, .0250, .0052, O1 if s > 0 else N1, 'Oro' if s > 0 else 'Tela', n=12, n2=5, arriba=f3)          # el anillo del número uno
        # pie: tres dedos adelante y uno atrás, con almohadillas y garras
        m.pieza('Pie' + l, T, 'Cana' + l); bola(m, T + V(0, -.004, .004), (.030, .024, .032), lambda u, k, c, n: Q1 if n[1] > -.3 else Q2, 'Goma', n=9); dd = []
        for j, (g, L0_, L1_) in enumerate(((-34, .050, .044), (0, .060, .052), (34, .050, .044), (180, .036, .032))):
            a = math.radians(g*s if j != 3 else 180 - 8*s); f_ = V(math.sin(a), 0, math.cos(a)); la = V(math.cos(a), 0, -math.sin(a)); b0 = T + f_*.018 + V(0, -.004, 0); b1 = b0 + f_*L0_ + V(0, -.003, 0); b2 = b1 + f_*L1_ + V(0, -.004, 0); a_, b_ = f'Dedo{l}{j}a', f'Dedo{l}{j}b'; ej = np.cross(Y, f_); m.pieza(a_, b0, 'Pie' + l)
            esca = lambda u, k, c, n: (mz(Q1, Q0, .5*(int(u*5) % 2)) if n[1] > .2 else Q1) if n[1] > -.35 else Q2
            m.loft([ovalo(mz(b0, b1, t) + V(0, y, 0), la, Y, r, r*.86, r*.95, n=9) for t, r, y in ((-.18, .010, 0), (0, .0185, 0), (.30, .0165, .002), (.60, .0190, -.001), (.86, .0165, .001), (1.05, .0130, 0))], esca, 'Goma', jit=.04); m.gema(mz(b0, b1, .62) + V(0, -.014, 0), -Y, .0135, .006, Q3, 'Goma', n=7)
            m.pieza(b_, b1, a_); m.loft([ovalo(mz(b1, b2, t) + V(0, y, 0), la, Y, r, r*.86, r*.95, n=9) for t, r, y in ((-.10, .012, 0), (.05, .0165, .001), (.45, .0150, .002), (.80, .0165, -.001), (1.0, .0120, 0))], esca, 'Goma', jit=.04); m.gema(mz(b1, b2, .72) + V(0, -.012, 0), -Y, .0115, .005, Q3, 'Goma', n=7)
            G = [b2 + V(0, .002, 0) - f_*.004, b2 + f_*.016 + V(0, .008, 0), b2 + f_*.034 + V(0, .003, 0), b2 + f_*.047 + V(0, -.012, 0), b2 + f_*.051 + V(0, -.024, 0)]; m.tubo(G, [.0130, .0125, .0096, .0056, .0006], lambda u, k, c, n: K0 if n[1] > .2 else K1, 'Metal', n=7, arriba=Y, jit=.03); dd.append((a_, b_, ej, j == 3))
        m.pata[l] = dict(H=H, K=K, A=A, T=T, dedos=dd)
    # tabla de vuelo en la pierna derecha, con el dibujo del Cabo
    K, A = K_J, A_J; d2 = uni(A - K); c = mz(K, A, .22); n = uni(V(.38, .10, 1) - d2*np.dot(V(.38, .10, 1), d2)); u_ = -d2; t = uni(np.cross(u_, n)); m.en('PiernaD'); p = c + n*.084; E = lambda x, y, h: p + t*x + u_*y + n*h; m.caja(p, t, u_, n, (.043, .054, .0045), S3, 'Metal', b=.3); m.caja(E(0, -.004, .006), t, u_, n, (.037, .045, .0020), W0, 'Tela', b=.15); m.caja(E(0, .047, .009), t, u_, n, (.018, .0065, .0050), S1, 'Metal', b=.35)
    for y in (.026, -.032): m.tubo([c + (t*math.cos(g) + n*math.sin(g))*.084 + u_*y for g in np.linspace(-.35, math.pi + .35, 13)[::-1]] + [c + (t*math.cos(g) + n*math.sin(g))*.082 + u_*y for g in np.linspace(-.35, -math.pi + .35, 9)], [.0058]*22, V2, 'Tela', n=5)
    li = lambda L, r, col: m.tubo([E(x, y, .0092) for x, y in L], [r]*len(L), col, 'Tinta' if col is NEGRO else 'Tela', n=4, jit=0); ov = lambda x0, y0, a, b, col, h=.0095: m.loft([np.array([E(x0 + a*k*math.cos(g), y0 + b*k*math.sin(g), h_) for g in (TAU*(j + .5)/10 for j in range(10))]) for k, h_ in ((1, .007), (1, h), (.1, h + .0008))], col, 'Tela', (False, True), jit=0)
    ov(-.016, .008, .0105, .0105, rgb('#f0a24a')); ov(-.017, .019, .0125, .0050, R1, .0105); ov(.014, .010, .0095, .0100, A1); ov(.014, .018, .0105, .0062, N1, .0105); ov(0, -.012, .0070, .0075, Q1); ov(0, -.004, .0070, .0038, W2, .0105); [li([(x, y), (x, y - .003)], .0013, NEGRO) for x, y in ((-.020, .009), (-.012, .009), (.010, .010), (.018, .010), (-.003, -.012), (.003, -.012))]; H = corazon_(); m.loft([np.array([E(.022 + x*.00042, -.022 + y*.00042, h) for x, y in H]) for h in (.008, .0100)], R0, 'Tela', jit=0); li([(-.028, -.026), (-.018, -.030), (-.006, -.026), (.006, -.031)], .0012, M0)
    # dos bengalas en la izquierda
    K, A = esp(K_J, -1), esp(A_J, -1); d2 = uni(A - K); c = mz(K, A, .20); n = uni(V(-.9, .05, .55) - d2*np.dot(V(-.9, .05, .55), d2)); t = uni(np.cross(-d2, n)); m.en('PiernaI'); m.tubo([c + (t*math.cos(g) + n*math.sin(g))*.0835 for g in np.linspace(0, TAU, 19)], [.0085]*19, V2, 'Tela', n=5, tapas=(False, False)); m.caja(c + n*.085, t, -d2, n, (.034, .016, .005), V1, 'Tela', b=.4)
    for x in (-.018, 0, .018): q = c + n*.097 + t*x; m.tubo([q - d2*.040, q + d2*.036], [.0082, .0082], [R1, N1], 'Pintura', n=8); m.tubo([q - d2*.040, q - d2*.052], [.0090, .0080], S1, 'Metal', n=8)

# ------------------------------------------------------------------------------ cabeza
HC = V(0, 1.060, 0); TOE = 17.0; RO = .070; EC = {'D': V(.082, 1.078, .104), 'I': V(-.082, 1.078, .104)}; CUE = V(0, .905, -.004)
CAB = Masa(elip((0, 1.068, -.004), (.168, .160, .166)), (elip((0, 1.010, .050), (.128, .092, .108)), .10), (elip((.084, 1.012, .062), (.078, .070, .080)), .06), (elip((-.084, 1.012, .062), (.078, .070, .080)), .06), (elip((0, 1.030, .130), (.060, .050, .060)), .05))
def cara_(az, el, s=0.0): return CAB.desde(HC, az, el, s)
def color_cara(c, n, u=0, v=0):
    """Capucha oscura, bigotera que baja del ojo (la marca del peregrino), cachete y garganta crema."""
    q = c - HC; az = abs(math.degrees(math.atan2(q[0], q[2]))); el = math.degrees(math.asin(max(-1, min(1, q[1]/float(np.linalg.norm(q)))))); osc = mz(A5, A3, arriba_(n)*.9); cla = mz(C1, C0, arriba_(n))
    b = cla; h = lim_((el - (12 if az < 60 else -4 + .16*max(0, 100 - az)))/6); b = mz(b, osc, h)
    m0 = 49 + .22*(-el - 10); w = 9.5 + 4*math.sin(math.radians(max(0, min(180, (-el + 14)*2.6)))); big = lim_((w - abs(az - m0))/3)*(el > -52); b = mz(b, osc, big)
    if az > 118: b = mz(b, osc, lim_((az - 118)/10)*lim_((el + 44)/8))
    return b

def cabeza(m):
    m.pieza('Cuello', (0, .835, 0), 'Pecho'); G = np.array([[V(0, y, z) + V(math.sin(a)*w, 0, math.cos(a)*w*.96) for a in (TAU*j/20 for j in range(20))] for y, z, w in ((.800, .0, .094), (.850, .002, .090), (.900, .004, .094), (.960, .006, .104), (1.0, .006, .100))]); malla(m, G, lambda c, n, u, v: mz(C1, C0, u) if n[2] > -.25 else mz(A4, A3, u), cv=True, ref=(0, .9, 0))
    for y in (.95, .915, .88):
        for i in range(16): a = (i + .5*(y == .915))*22.5; o = rumbo(a, 0); p = V(0, y, .004) + o*.090; fr = abs(((a + 180) % 360) - 180) < 105; pluma(m, p, uni(-Y + o*.35), uni(o + Y*.1), np.cross(o, -Y), .056, .021, (lambda u, lomo, filo: mz(C1, C0, u)) if fr else (lambda u, lomo, filo: mz(A4, A2, u)), CORTA, t=.005, cae=.05)
    m.pieza('Cabeza', CUE, 'Cuello'); az = simetrico([0, 5, 10, 16, 23, 31, 39, 45, 51, 57, 63, 71, 82, 95, 110, 126, 142, 160]) + [180]; el = (-86, -70, -58, -48, -39, -31, -23, -15, -7, 1, 10, 20, 31, 43, 56, 70, 88)
    P = np.array([[cara_(a, e) for a in az] for e in el]); malla(m, P, color_cara, cv=True, ref=HC, jit=.03)
    # plumitas de la nuca y los cachetes, peinadas hacia atrás
    for e, d_ in ((-46, 0), (-34, 8), (-22, 0), (-10, 8)):
        for a in np.arange(76 + d_, 181, 17): [(lambda p, n: pluma(m, p + n*.001, uni(V(s*.10, -.55, -1) - n*.1), n, np.cross(n, V(0, -.5, -1)), .062, .022, lambda u, lomo, filo, c0=color_cara(p, n): mz(c0, mz(c0, BLANCO, .18), u), CORTA, t=.005, cae=.04))(p, CAB.normal(p)) for s in (1, -1) for p in [cara_(s*a, e, .001)]]
    pico(m); ojos(m); copete(m); casco(m); mascarilla(m); bufanda(m)

def pico(m):
    """Pico corto y ganchudo de halcón: cera amarilla con narinas redondas, diente al costado y la punta negra."""
    m.en('Cabeza'); PI = [(.128, 1.046, .056, .034, .026), (.160, 1.047, .053, .034, .022), (.186, 1.044, .047, .031, .017), (.212, 1.037, .040, .028, .013), (.236, 1.026, .032, .025, .010), (.257, 1.010, .0235, .022, .008), (.271, .990, .0150, .018, .006), (.276, .968, .0080, .013, .004), (.2735, .948, .0012, .003, .001)]
    def col(u, k, c, n): return (mz(Q2, Q0, lim_(arriba_(n)*1.25)) if c[2] < .184 else (mz(A2, A0, arriba_(n)*.8) if c[2] < .222 and c[1] > 1.0 else mz(K1, K0, arriba_(n))))
    secs = []
    for i, (z, y, w, a, b) in enumerate(PI): j = min(i + 1, len(PI) - 1); k = max(i - 1, 0); d = uni(V(0, PI[j][1] - PI[k][1], PI[j][0] - PI[k][0])); up = uni(Y - d*d[1]) if abs(d[1]) < .95 else uni(Z*1.0 - d*d[2]); up = np.cross(d, X); up = up if up[1] > 0 or up[2] > 0 else -up; secs.append(ovalo(V(0, y, z), X, up, w, a, b, n=12, p=2.2))
    m.loft(secs, col, 'Goma', jit=.02, jit_p=.01)
    for s in (1, -1): m.gema(V(s*.034, 1.062, .176), uni(V(s*.75, .45, .4)), .0072, .003, Q3, 'Goma', n=8); m.gema(V(s*.034, 1.0625, .1785), uni(V(s*.75, .45, .4)), .0040, .0022, K1, 'Tinta', n=6); m.gema(V(s*.0245, 1.004, .247), uni(V(s*.8, -.6, .2)), .0068, .0060, K0, 'Goma', n=5); [pluma(m, V(s*(.026 + .012*k), 1.066 - .013*k, .148 - .008*k), uni(V(s*.35, .10 - .1*k, 1)), uni(V(s*.5, 1, 0)), X*s, .034, .009, lambda u, lomo, filo: C0, CORTA, t=.003) for k in range(3)]
    malla(m, np.array([[V(x*w, y, z) for x in np.linspace(-1, 1, 7)] for z, y, w in ((.100, 1.024, .050), (.150, 1.022, .046), (.200, 1.020, .036), (.245, 1.004, .020), (.262, .986, .008))]), lambda c, n, u, v: mz(BOCA2, BOCA, .4), 'Goma', ref=lambda c: -Y)
    m.pieza('Mandibula', (0, 1.020, .096), 'Cabeza'); q = lambda z, y, w, a, b: ovalo(V(0, y, z), X, Y, w, a, b, n=12, p=2.3); m.loft([q(.110, 1.006, .046, .010, .026), q(.150, 1.005, .044, .010, .024), q(.190, 1.004, .037, .009, .019), q(.222, 1.001, .027, .008, .014), q(.244, .995, .014, .006, .008), q(.252, .992, .003, .002, .002)], lambda u, k, c, n: BOCA2 if n[1] > .55 else (mz(Q2, Q1, arriba_(n)) if c[2] < .178 else mz(A3, A1, arriba_(n)*.7)), 'Goma', jit=.02)
    malla(m, np.array([[cara_(a, e, -.004) for a in np.linspace(-26, 26, 7)] for e in (-24, -32, -42)]), lambda c, n, u, v: C0, ref=HC); [pluma(m, V(x, .994, .135 - abs(x)*.5), uni(V(x*4, -1, .30)), uni(V(0, .3, 1)), X, .040, .014, lambda u, lomo, filo: C0, CORTA, t=.004) for x in (-.022, 0, .022)]
    m.pieza('Lengua', (0, 1.014, .112), 'Mandibula'); q = lambda z, a, h, y: ovalo((0, y, z), X, Y, a, h, h*.7, n=9, fase=.5, p=2.4); m.loft([q(.108, .018, .006, 1.012), q(.150, .024, .008, 1.013), q(.196, .021, .007, 1.012), q(.222, .010, .004, 1.009)], lambda u, k, c, n: LEN if n[1] > .3 else LEN2, 'Goma')
    for s, l in ((1, 'D'), (-1, 'I')):
        p = V(s*.0535, 1.021, .134); m.pieza('Comisura' + l, p, 'Cabeza'); m.tubo([p + V(-s*.012, 0, .024), p + V(-s*.002, 0, .008), p + V(s*.008, .001, -.012), p + V(s*.014, .004, -.026)], [.0050, .0086, .0080, .0018], [Q0, Q2], 'Goma', n=6, jit=.02)
        c = cara_(s*62, -26, -.030); n = CAB.normal(cara_(s*62, -26)); m.pieza('Cachete' + l, c, 'Cabeza'); bola(m, c, (.042, .040, .042), lambda u, k, q_, n_: mz(C1, C0, arriba_(n_)), 'Pluma', n=10); [pluma(m, c + uni(n + V(0, e*.7, a*.8*-1))*.034, uni(V(s*.35, -.35 + .5*e, -1)), uni(n + V(0, e*.5, 0)), Y, .060, .019, lambda u, lomo, filo: mz(C1, C0, u), CORTA, t=.004) for a, e in ((.4, .5), (.2, 0), (.4, -.6), (.9, -.2))]

def ojos(m):
    """Ojos grandes de ave de presa: iris ámbar, pupila redonda, anillo amarillo, y una ceja de hueso y plumas que hace casi toda la cara."""
    def capa(c, r, f0, f1, nf, l0=-84, l1=84, nl=13): return np.array([[c + r*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for b in np.radians(np.linspace(l0, l1, nl))] for a in np.radians(np.linspace(f0, f1, nf))])
    def anillos(c, r, an, n=22): return np.array([[c + r*V(math.sin(math.radians(a))*math.cos(g), math.sin(math.radians(a))*math.sin(g), math.cos(math.radians(a))) for g in (TAU*(k + .5)/n for k in range(n))] for a in an])
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l]; I0, I1, I2, I3_ = IR; m.pieza('Ojo' + l, c, 'Cabeza'); aro(m, c + V(s*.016, 0, .038), uni(V(s*.42, 0, 1)), RO*.965, .0088, lambda u, k, p, n: mz(Q2, Q0, arriba_(n)), 'Goma', n=22, n2=6); m.pieza('Globo' + l, c, 'Ojo' + l)
        P = anillos(c, RO, (.4, 12, 24, 33, 39, 43.5, 58, 76, 100, 140, 179)); cols = (I0, I0, I1, I2, I3_)
        for i in range(10): malla(m, P[i:i + 2], (lambda q: (lambda p, n, u, v: mz(q, I2, .35*(int(v*22) % 3 == 0)) if q is not I3_ else I3_))(cols[i]) if i < 5 else (ESCL if i < 7 else ESCL2), 'Iris' if i < 5 else 'Ojo', cv=True, ref=c, jit=.05 if i < 4 else .01)
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); r = RO + .0030; f = lambda k: np.array([c + r*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y))) for x, y in ((19*k*math.cos(g), 19.5*k*math.sin(g)) for g in (TAU*(j + .5)/16 for j in range(16)))]); m.loft([f(1.0) - Z*.004, f(1.0), f(.55) + Z*.0010, f(.05) + Z*.0013], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-15, 19, 8.0), (15, -14, 3.8), (-3, 28, 2.8)): d = V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y))); q, w = marco(d); rr = RO*math.sin(math.radians(a)); g = lambda k, h: np.array([c + d*(RO*math.cos(math.radians(a)) + h) + (q*math.cos(t) + w*math.sin(t))*rr*k for t in (TAU*(j + .5)/8 for j in range(8))]); m.loft([g(1, .0035), g(1, .0060), g(.5, .0070)], BLANCO, 'Brillo', jit=0, jit_p=0)
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + .0085; malla(m, capa(c, r, 0, sg*150, 9), lambda p, n, u, v, sg=sg: K1 if u < .05 else (Q1 if u < .16 else (mz(A4, A3, u) if sg > 0 else mz(C1, A3, lim_(abs(v - .5)*1.6)))), 'Pluma', ref=c); malla(m, capa(c, r - .004, 0, sg*40, 3), K1, 'Pluma', ref=c, dentro=True)
            bs = np.radians(np.linspace(-86, 86, 15)); m.tubo([c + (r + .0008)*V(math.sin(b), 0, math.cos(b)) for b in bs], [.003] + [.0062 if sg > 0 else .0044]*13 + [.003], K1, 'Pluma', n=5, jit=.02)
        m.pieza('Ceja' + l, c, 'Ojo' + l); r = RO + .022; T_ = [(-50, 40, .006), (-38, 47, .0170), (-18, 53, .0215), (4, 54, .0215), (26, 49, .018), (46, 40, .010), (56, 35, .003)]; secs = []
        for x, a, w in T_: x = x*s; b, e = math.radians(x), math.radians(a); o = V(math.sin(b), math.cos(b)*math.sin(e), math.cos(b)*math.cos(e)); up = uni(V(0, math.cos(e), -math.sin(e))); secs.append(np.array([c + o*(r - .014) + up*w, c + o*(r + .012) + up*w*.45, c + o*(r + .010) - up*w*.55, c + o*(r - .014) - up*w]))
        m.loft(secs, lambda u, k, q, n: A3 if n[1] > .5 else A5, 'Pluma', jit=.05)
        for x, a, L in ((34, 47, .052), (46, 42, .058), (54, 36, .046)): b, e = math.radians(x*s), math.radians(a); o = V(math.sin(b), math.cos(b)*math.sin(e), math.cos(b)*math.cos(e)); pluma(m, c + o*(r - .004), uni(V(s*.95, .30, -.42)), uni(o + Y*.4), Y, L, .0125, lambda u, lomo, filo: mz(A5, A3, u), CORTA, t=.0055)
        # caras dibujadas
        sup = lambda x, y, h=.022: c + (RO + h)*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y))); fr = sup(0, 0, 0)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -10 + 24*math.cos(math.radians(x*2.05))) for x in np.linspace(-40, 40, 9)], [.003] + [.0088]*7 + [.003], K1, 'Pluma', n=5, jit=0)
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); [m.tubo([sup(-27*k, -27), sup(0, 0, .025), sup(27*k, 27)], [.007, .009, .007], K1, 'Pluma', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); m.loft([np.array([sup(38*math.cos(t), 38*math.sin(t), h) for t in (TAU*(j + .5)/18 for j in range(18))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0); m.tubo([sup((4 + 30*k/30)*math.cos(k*.52), (4 + 30*k/30)*math.sin(k*.52), .017) for k in range(31)], [.0050]*30 + [.002], M1, 'Pluma', n=4, jit=0)
        m.pieza('Corazon' + l, fr, 'Ojo' + l, .002); H = corazon_(); m.loft([np.array([sup(x*2.2*k, (y + 1.5)*2.2*k, h) for x, y in H]) for k, h in ((1, .006), (1, .017), (.72, .023), (.05, .025))], [R2, R1, R0], 'FxRosa', (False, True), jit=.02)
        m.pieza('Llama' + l, fr, 'Ojo' + l, .002)
        for k, mat, h in ((1.0, 'FxRojo', .013), (.66, 'FxNaranja', .018), (.36, 'FxSol', .023)): m.loft([np.array([sup(x*k, (y - 6)*k + (1 - k)*-10, h + e) for x, y in ((-24, -22), (0, -30), (24, -22), (30, -4), (20, 10), (24, 30), (10, 18), (2, 46), (-8, 18), (-22, 32), (-20, 10), (-30, -4))]) for e in (-.004, .001)], BLANCO, mat, (False, True), jit=0)
        m.pieza('Agua' + l, c, 'Ojo' + l, .002); m.tubo([c + (RO + .012)*V(math.sin(b), -.30 - .20*math.cos(b*1.1), math.cos(b)*.92) for b in np.radians(np.linspace(-38, 38, 9))], [.003, .008, .011, .013, .014, .013, .011, .008, .003], BLANCO, 'FxAgua', n=6, jit=0, aplana=.8)

def copete(m):
    """El peinado que el casco le aplasta: solo se ve cuando se lo saca."""
    for i, (a, e, L, w, ox, oy, oz) in enumerate(((0, 74, .120, .026, 0, 1, -.35), (28, 68, .105, .024, .35, 1, -.45), (-28, 68, .105, .024, -.35, 1, -.45), (180, 80, .125, .026, 0, .9, -.9), (150, 62, .100, .024, .4, .5, -1), (-150, 62, .100, .024, -.4, .5, -1))):
        p = cara_(a, e, -.004); m.pieza(f'Copete{i}', p, 'Cabeza', .002); pluma(m, p, uni(V(ox, oy, oz)), uni(V(ox*.2, .2, 1)), X, L, w, lambda u, lomo, filo: mz(A4, A2, u) if u < .8 else A1, CORTA, t=.008, comba=-.25); pluma(m, p, uni(V(ox + .2, oy*.8, oz)), uni(V(ox*.2, .2, 1)), X, L*.75, w*.8, lambda u, lomo, filo: mz(A5, A3, u), CORTA, t=.007, comba=-.2)

CC = V(0, 1.080, -.002); RV = V(.224, .240, .240)
CAS = Masa(elip((0, 1.082, -.006), (.200, .192, .204)), (elip((0, 1.040, -.050), (.186, .150, .160)), .08))
def casco(m):
    """Casco de jet: cáscara blanca con franja naranja y filos azules, orejeras, y la visera que gira sobre las sienes."""
    m.pieza('Casco', V(0, 1.10, 0), 'Cabeza'); lo = lambda a: float(np.interp(abs(a), (0, 40, 57, 68, 78, 96, 130, 180), (31, 30, 24, -2, -26, -34, -34, -32))); az = simetrico([0, 6, 12, 18, 26, 35, 44, 52, 59, 65, 71, 77, 84, 92, 101, 112, 124, 137, 150, 165]) + [180]; f_ = lambda a, e, s=0.0: CAS.desde(CC, a, e, s)
    P = np.array([[f_(a, lo(a) + (89 - lo(a))*f) for a in az] for f in (0, .07, .15, .24, .33, .43, .53, .64, .76, .88, 1.0)]); N = CAS.normal(P)
    def col(c, n, u, v):
        x = c[0]; q = c - CC; e = math.degrees(math.asin(max(-1, min(1, q[1]/float(np.linalg.norm(q)))))); b = mz(W2, W0, lim_(.25 + arriba_(n)))
        if q[1] > .02 or q[2] < -.05:
            if abs(x) < .034: return mz(N1, N0, lim_(arriba_(n) - .2))
            if abs(x) < .046: return M1
        if e < 4 and abs(x) > .12 and q[2] < .02: return M1 if ruido(c, 30, 2) < .72 else M0          # panel azul de los costados
        if e < 9 and abs(x) > .12 and q[2] < .02: return N1
        return mz(b, W2, .35) if ruido(c, 46, 9) > .80 else b          # rayones
    pano(m, P, N, .010, col, 'Pintura', cv=True, dorso=B2, borde=B1); m.tubo([p + n*.005 for p, n in zip(P[0], N[0])] + [P[0][0] + N[0][0]*.005], [.0088]*(len(az) + 1), lambda u, k, c, n: B1 if n[1] > 0 else B2, 'Goma', n=6, tapas=(False, False))
    for s in (1, -1):          # orejeras con el eje de la visera y el enganche de la mascarilla
        o = V(s, 0, 0); c = f_(s*92, -9, .004); disco(m, c + o*.006, uni(V(s, .06, .05)), .052, .013, B1, 'Goma', n=18); aro(m, c + o*.016, uni(V(s, .06, .05)), .042, .0050, N1, 'Pintura', n=18, n2=5); disco(m, c + o*.019, uni(V(s, .06, .05)), .030, .005, B2, 'Goma', n=14); [m.caja(c + o*.0245 + V(0, y, 0), V(0, 0, 1), Y, o, (.017 - abs(y)*.5, .0026, .0014), S2, 'Metal', b=.2) for y in (-.012, 0, .012)]
        p = f_(s*78, -14, .010); m.caja(p, uni(V(s*.25, 0, 1)), Y, o, (.013, .008, .006), S1, 'Metal', b=.3)
    c = f_(92, -9) + V(.020, .040, -.010); m.tubo([c, c + V(.012, .10, -.030), c + V(.016, .17, -.055)], [.0052, .0034, .0024], B2, 'Goma', n=6); m.gema(c + V(.016, .175, -.057), Y, .0085, .010, R1, 'Pintura', n=8)          # antenita
    # un hueso pintado por cada recluta vencido (izquierda) y el número uno (derecha)
    for i in range(6):
        a, e = -(104 + 13*(i % 3)), 27 - 14*(i//3); p = f_(a, e, .011); n = CAS.normal(p); t = uni(np.cross(Y, n)); u_ = np.cross(n, t); h_ = uni(t + u_*.35); v_ = np.cross(n, h_); m.tubo([p - h_*.012, p + h_*.012], [.0046, .0046], M1, 'Pintura', n=6, jit=0); [m.gema(p + h_*.0135*q + v_*.0050*k - n*.002, n, .0066, .0062, M1, 'Pintura', n=8) for q in (1, -1) for k in (1, -1)]
        if i < 5: [m.tubo([p + (t*k + u_)*.016 + n*.004, p + n*.006, p - (t*k + u_)*.016 + n*.004], [.0024]*3, R1, 'Tela', n=4, jit=0) for k in (1, -1)]
    p = f_(116, 20, .010); n = CAS.normal(p); t = uni(np.cross(Y, n)); u_ = np.cross(n, t); E = lambda x, y: p + t*x + u_*y + n*.003; [m.tubo([E(x, y) for x, y in L], [.0062]*len(L), M1, 'Pintura', n=5, jit=0) for L in ([(-.034, .026), (-.012, .026), (-.012, -.026), (-.034, -.026), (-.034, .026)], [(.008, .014), (.024, .028), (.024, -.026)])]
    # visera de vidrio azul, con filo naranja
    m.pieza('Visera', CC, 'Casco'); rv = lambda a, e, s=0.0: CC + (RV + s)*V(math.sin(math.radians(a))*math.cos(math.radians(e)), math.sin(math.radians(e)), math.cos(math.radians(a))*math.cos(math.radians(e))); A = np.linspace(-72, 72, 21); ba = lambda a: -19 + 13.5*max(0.0, math.cos(math.radians(min(90, abs(a)*5.0))))**.8 + 9*max(0, abs(a) - 48)/24; al = lambda a: 31 - 14*max(0, abs(a) - 40)/32
    P = np.array([[rv(a, ba(a) + (al(a) - ba(a))*f) for a in A] for f in np.linspace(0, 1, 8)]); N = normales(P, CC); g0, g1, g2 = rgb('#7fa6e8'), rgb('#2b4a92'), rgb('#0d1836'); pano(m, P, N, .0055, lambda c, n, u, v: mz(mz(g2, g1, u), g0, .75 if abs((v - .5) + .35*(u - .5) + .16) < .035 or abs((v - .5) + .35*(u - .5) + .07) < .012 else 0), 'Vidrio', dorso=g2, borde=B2, jit=.015)
    bo = [P[0][j] + N[0][j]*.003 for j in range(21)] + [P[i][-1] + N[i][-1]*.003 for i in range(1, 8)] + [P[-1][j] + N[-1][j]*.003 for j in range(19, -1, -1)] + [P[i][0] + N[i][0]*.003 for i in range(6, -1, -1)]; m.tubo(bo, [.0062]*len(bo), lambda u, k, c, n: N1 if n[1] > -.2 else N2, 'Pintura', n=5, tapas=(False, False))
    for s in (1, -1): m.tubo([rv(s*70, 10, .002), CC + V(s*.226, .012, .030), CC + V(s*.226, 0, 0)], [.011, .012, .012], B1, 'Goma', n=6, aplana=.6); disco(m, CC + V(s*.232, 0, 0), X*s, .017, .008, N1, 'Pintura', n=12)
    # luces en el vidrio: los ojos de combate y la mira
    for s, l in ((1, 'D'), (-1, 'I')):
        c = rv(s*22, 6, .010); m.pieza('Hud' + l, c, 'Visera', .002); q = lambda L, h, mat, c0=c, s=s: m.loft([np.array([rv(s*(22 + x), 6 + y, h_) for x, y in L]) for h_ in (h - .004, h)], BLANCO, mat, (False, True), jit=0); q([(-13, -5.5), (0, -8.5), (11, -5), (15, 3), (13, 8.5), (0, 2.6), (-12, -1.5)], .011, 'Hud'); q([(-7, -3.6), (0, -5.8), (6, -3.4), (4, .8), (-3, -1.2)], .0135, 'Brillo')
        m.pieza('HudFeliz' + l, c, 'Visera', .002); m.tubo([rv(s*22 + x, 1 + 8*math.cos(math.radians(x*6.4)), .011) for x in np.linspace(-13, 13, 9)], [.002] + [.0062]*7 + [.002], BLANCO, 'Hud', n=5, jit=0)
        m.pieza('HudX' + l, c, 'Visera', .002); [m.tubo([rv(s*22 - 9*k, -3, .011), rv(s*22, 6, .012), rv(s*22 + 9*k, 15, .011)], [.0058]*3, BLANCO, 'FxRojo', n=5, jit=0) for k in (1, -1)]
    c = rv(0, 12, .010); m.pieza('HudMira', c, 'Visera', .002); n = Z; aro(m, c, uni(c - CC), .024, .0030, BLANCO, 'FxRojo', n=20, n2=4); [m.tubo([c + V(math.cos(a), math.sin(a), 0)*.012, c + V(math.cos(a), math.sin(a), 0)*.033], [.0028, .0028], BLANCO, 'FxRojo', n=4, jit=0) for a in (0, TAU/4, TAU/2, TAU*.75)]

MASC = V(0, .992, .165)
def mascarilla(m):
    """Mascarilla de oxígeno: se modela puesta sobre el pico; la mayor parte del tiempo cuelga de un lado del casco."""
    m.pieza('Mascarilla', MASC, 'Halcon'); y0 = 1.000; q = lambda z, w, a, b, y=y0: ovalo(V(0, y, z), X, Y, w, a, b, n=16, p=2.5); gris = lambda u, k, c, n: mz(B3, B1, lim_(arriba_(n)*1.2)); m.loft([q(.128, .078, .052, .062), q(.140, .080, .054, .064), q(.172, .070, .052, .062, .998), q(.225, .054, .046, .058, .994), q(.275, .040, .036, .050, .988), q(.300, .030, .026, .038, .984)], gris, 'Goma', (False, True), jit=.03); m.loft([q(.130, .074, .048, .058), q(.200, .058, .042, .052), q(.285, .028, .024, .034, .985)], B3, 'Goma', (False, True), hueco=True, jit=.02)
    m.tubo([q(.134, .080, .054, .064)[k % 16] for k in range(17)], [.0072]*17, B1, 'Goma', n=5, tapas=(False, False)); m.loft([ovalo(V(0, 1.030, .182), X, Z, .030, .034, .030, n=10), ovalo(V(0, 1.051, .184), X, Z, .024, .030, .026, n=10)], [N1, N0], 'Pintura', jit=.03)          # placa naranja del puente
    for s in (1, -1): disco(m, V(s*.052, .990, .222), uni(V(s*1, -.05, .30)), .021, .009, S1, 'Metal', n=12); disco(m, V(s*.061, .989, .225), uni(V(s*1, -.05, .30)), .012, .004, B2, 'Goma', n=10); m.tubo([V(s*.072, 1.010, .150), V(s*.112, 1.024, .128), V(s*.150, 1.040, .098)], [.0085, .0080, .0070], V2, 'Tela', n=5, aplana=.45); m.caja(V(s*.152, 1.041, .096), uni(V(s*.7, .1, -.6)), Y, uni(V(s*.6, 0, .7)), (.012, .009, .004), S1, 'Metal', b=.3)
    m.boca_o2 = V(0, .938, .240); m.tubo([V(0, .955, .235), V(0, .930, .243)], [.022, .019], B1, 'Goma', n=10); aro(m, V(0, .932, .243), Y, .020, .0045, S1, 'Metal', n=12, n2=4)
    for i in range(8):          # la manguera: tramos de largo 1 que se estiran entre la mascarilla y el arnés
        m.pieza(f'Mang{i}', (0, 0, 0), 'Halcon'); m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=9, p=2) for z, r in ((-.06, .0130), (.05, .0165), (.20, .0165), (.28, .0125), (.38, .0165), (.53, .0165), (.61, .0125), (.72, .0165), (.87, .0165), (1.0, .0130), (1.06, .0125))], lambda u, k, c, n: B1 if n[1] > 0 else B2, 'Goma', jit=.03)

def bufanda(m):
    """Bufanda blanca de aviador: una vuelta al cuello y dos colas largas con franjas celestes, que en vuelo flamean."""
    m.pieza('Bufanda', V(0, .895, 0), 'Cuello'); az = random.Random(4); tl = lambda c, n, u=0, v=0: mz(W2, W0, lim_(arriba_(n)*1.35))
    for h, r, g in ((.902, .114, .026), (.925, .108, .023), (.880, .118, .022)): m.tubo([V(math.sin(a)*(r + .006*math.sin(a*5 + h*90)), h + .008*math.sin(a*3 + h*60) - .012*math.cos(a), math.cos(a)*(r - .004) + .004) for a in np.linspace(0, TAU, 25)], [g*(1 + .12*math.sin(k*1.9)) for k in range(25)], lambda u, k, c, n: tl(c, n), 'Tela', n=8, tapas=(False, False), aplana=.86, jit=.04)
    k_ = V(-.078, .884, -.098); bola(m, k_, (.030, .027, .026), lambda u, k, c, n: tl(c, n), 'Tela', n=9)
    for t, (dx, L_, w0) in enumerate(((-.020, .098, .040), (.022, .082, .036))):
        p = k_ + V(dx, -.012, -.010 - .006*t); pa = 'Bufanda'; d = uni(V(-.10 + dx*2, -1, -.30))
        for i in range(5):
            q = p + d*L_; n = f'Cola{"AB"[t]}{i}'; m.pieza(n, p, pa); pa = n; w = w0*(1 + .10*i); lat = uni(np.cross(d, Z)); no = np.cross(lat, d); G = np.array([[p + (q - p)*(v*1.10 - .05) + lat*x*w*(1 + .06*math.sin(v*3 + i)) + no*.007*math.sin(x*2.6 + i*1.1) for x in np.linspace(-1, 1, 5)] for v in np.linspace(0, 1, 4)]); fr = lambda c, n_, u, v, i=i: (rgb('#6fb7ee') if i == 4 and (.18 < u < .42 or .60 < u < .84) else tl(c, n_)); pano(m, G, np.broadcast_to(no, G.shape), .0055, fr, borde=W2)
            if i == 4: [m.mechon(q + lat*x*w - d*.004, d, .030, .0050, .003, W1, W0, arriba=no, mat='Tela') for x in np.linspace(-.9, .9, 7)]
            p = q

# ------------------------------------------------------------------------------ sus cosas y su gente
def libelula(m):
    """Hélice, la copiloto: ojos enormes, casquito y cuatro alas. Se modela mirando a +z, con las patas en y = 0."""
    m.pieza('Heli', (0, 0, 0), 'Halcon'); tu = lambda u, k, c, n: mz(T2, T0, lim_(arriba_(n)*1.1)) if int(u*10) % 3 else mz(T2, T1, .6); m.pieza('HelCuerpo', (0, .026, 0), 'Heli'); bola(m, (0, .028, 0), (.019, .019, .024), tu, 'Goma', n=10)
    for s in (1, -1): [m.tubo([V(s*.010, .016, z), V(s*.020, .008, z + .004), V(s*.022, .0005, z + .008)], [.0024, .0020, .0014], T2, 'Goma', n=4) for z in (-.010, .002, .013)]
    p = V(0, .030, -.020); pa = 'HelCuerpo'
    for i in range(3): m.pieza(f'HelCola{i}', p, pa); pa = f'HelCola{i}'; q = p + V(0, .003 + .003*i, -.036); m.loft([ovalo(mz(p, q, t), X, Y, r, r, n=8) for t, r in ((-.08, .0070), (.15, .0098 - .001*i), (.80, .0092 - .001*i), (1.0, .0068))], lambda u, k, c, n, i=i: N1 if i == 2 and u > .5 else (T0 if u < .3 else mz(T2, T1, arriba_(n))), 'Goma'); p = q
    m.pieza('HelCabeza', (0, .036, .022), 'HelCuerpo'); c = V(0, .042, .034); bola(m, c, (.018, .016, .015), tu, 'Goma', n=10)
    for s, l in ((1, 'D'), (-1, 'I')):
        e = c + V(s*.0165, .005, .006); bola(m, e, (.0165, .0185, .0165), lambda u, k, q, n: mz(rgb('#c2242c'), rgb('#ff7a5a'), arriba_(n)), 'Goma', n=12, filas=(-.97, -.80, -.45, 0, .45, .80, .97)); d = uni(V(s*.35, .05, 1)); m.pieza('HelOjo' + l, e + d*.0150, 'HelCabeza'); m.gema(e + d*.0155, d, .0075, .0035, NEGRO, 'Tinta', n=9); m.gema(e + d*.0195 + V(-.002, .003, 0), d, .0028, .0014, BLANCO, 'Brillo', n=6)
        m.pieza('HelFeliz' + l, e + d*.016, 'HelCabeza', .002); S_ = np.cross(Y, d); m.tubo([e + d*.0185 + S_*x*.0085 + Y*(.0055*math.cos(x*1.4) - .002) for x in (-1, -.5, 0, .5, 1)], [.0010, .0021, .0023, .0021, .0010], NEGRO, 'Tinta', n=4)
        for j, (z, L_, w, yaw) in enumerate(((.010, .092, .0145, 12), (-.010, .084, .0165, -14))):
            b = V(s*.010, .043, z); m.pieza(f'HelAla{l}{j}', b, 'HelCuerpo'); f = uni(V(s*math.cos(math.radians(yaw)), .10, math.sin(math.radians(yaw)))); la = uni(np.cross(Y, f)); secs = [np.array([b + f*L_*u + la*w*k, b + f*L_*u + Y*.0016, b + f*L_*u - la*w*k, b + f*L_*u - Y*.0010]) for u, k in ((0, .15), (.15, .6), (.5, .95), (.8, 1.0), (.95, .7), (1, .15))]; m.loft(secs, lambda u, k, q, n: rgb('#fff4d6') if u > .92 else (rgb('#9fe9ff') if (int(u*12) + k) % 3 else rgb('#d9f8ff')), 'Goma', jit=.05)
    m.tubo([c + V(math.sin(a)*.0195, .013 + .002*math.cos(a), math.cos(a)*.0155 - .002) for a in np.linspace(-1.2, 1.2, 9)], [.0035]*9, N1, 'Tela', n=5); m.loft([ovalo(c + V(0, y, -.004), X, Z, r, r, n=12) for y, r in ((.006, .0195), (.013, .0180), (.020, .0110), (.0225, .002))], lambda u, k, q, n: W0 if k % 4 else N1, 'Pintura')          # casquito
    m.tubo([c + V(-.006, -.0095, .0135), c + V(0, -.0115, .0145), c + V(.006, -.0095, .0135)], [.0008, .0016, .0008], NEGRO, 'Tinta', n=4)

def utileria(m):
    # el avioncito de papel, gastado, con su nombre dibujado en el ala
    m.pieza('Avion', (0, 0, 0), 'Halcon', .002); pa_ = lambda L, col, h=.0020: pano(m, np.array([[np.asarray(a, float), np.asarray(b, float)] for a, b in L]), np.broadcast_to(Y, (len(L), 2, 3)), h, col, dorso=mz(col, W2, .4), borde=W2)
    for s in (1, -1): pa_([((s*.004, .010, .105), (s*.0045, .010, .104)), ((s*.004, .010, .030), (s*.030, .014, .020)), ((s*.004, .010, -.070), (s*.066, .020, -.075))], W0); pano(m, np.array([[V(s*.004, .010, z), V(s*.0008, .010 - h, z)] for z, h in ((.105, .002), (.030, .020), (-.070, .034))]), np.broadcast_to(X*s, (3, 2, 3)), .0014, W1, borde=W2); m.tubo([V(s*.010, .0145, .060), V(s*.040, .0195, -.040)], [.0010, .0010], W2, 'Tela', n=4)
    H = corazon_(); m.loft([np.array([V(.034 + x*.00062, .0165 + h, -.050 + y*.00062) for x, y in H]) for h in (0, .0032)], R0, 'Tela', jit=0); [m.tubo([V(-.044, .0215, -.050 + z), V(-.026, .0190, -.050 + z*.6)], [.0014]*2, M0, 'Tinta', n=4) for z in (-.008, .008)]
    # lentes de aviador
    m.pieza('Lentes', (0, 0, 0), 'Halcon', .002); G = [(-.082, .034), (-.050, .048), (0, .050), (.044, .044), (.060, .022), (.050, -.018), (.022, -.050), (-.018, -.058), (-.056, -.044), (-.080, -.006)]
    for s in (1, -1):
        L_ = [V(s*(.086 - x), y, .010 - abs(.086 - x)*.16 - .10*(.086 - x)**2) for x, y in G]; ce = sum(L_)/len(L_); m.loft([np.array(L_) - Z*.003, np.array(L_) + Z*.002, ce + (np.array(L_) - ce)*.55 + Z*.0050, ce + (np.array(L_) - ce)*.04 + Z*.0058], lambda u, k, c, n: mz(rgb('#0a1020'), rgb('#4d6ea8'), lim_((c[1] + .02)*11)), 'Vidrio', (True, True), jit=.02); m.tubo(L_ + [L_[0]], [.0044]*(len(G) + 1), O1, 'Oro', n=5, tapas=(False, False)); m.tubo([V(s*.166, .024, -.010), V(s*.178, .024, -.060), V(s*.184, .018, -.150)], [.0040, .0036, .0034], O2, 'Oro', n=5)
    m.tubo([V(-.028, .028, .010), V(0, .034, .012), V(.028, .028, .010)], [.0040]*3, O1, 'Oro', n=5); m.tubo([V(-.040, .046, .008), V(0, .050, .010), V(.040, .046, .008)], [.0032]*3, O1, 'Oro', n=5)
    # el plan de ataque: mapa con flechas y una X
    m.pieza('Mapa', (0, 0, 0), 'Halcon', .002); f = lambda x, z: V(x*.24, .006 + .006*abs(math.sin(x*4.7)) + .004*math.sin(z*5), z*.17); G = np.array([[f(x, z) for x in np.linspace(-1, 1, 13)] for z in np.linspace(-1, 1, 9)]); pano(m, G, np.broadcast_to(Y, G.shape), .003, lambda c, n, u, v: rgb('#8fc7a0') if ruido(c, 11, 2) > .55 else (rgb('#7fc0ea') if ruido(c, 11, 2) < .28 else C1), borde=C3, dorso=C2)
    li = lambda L, r, col: m.tubo([f(x, z) + Y*.006 for x, z in L], [r]*len(L), col, 'Tinta' if col is NEGRO else 'Tela', n=4, jit=0); [li([(.55 - .16*k, .45 - .30*k), (.55 + .16*k, .45 + .30*k)], .0052, R1) for k in (1,)]; li([(.71, .15), (.39, .75)], .0052, R1); [li([(-.78 + .22*i, -.62 + .20*i + .10*math.sin(i)), (-.66 + .22*i, -.52 + .20*i + .10*math.sin(i + .5))], .0040, M0) for i in range(5)]; li([(.26, .10), (.40, .38), (.12, .42)], .0040, M0)
    # el paracaídas: gajos naranjos y blancos con la zarpa, y sus cuerdas
    m.pieza('Paracaidas', (0, 0, 0), 'Halcon', .002); ng = 16; Rp = .92; q = lambda i, e, h=0.0: (lambda a, r: V(math.sin(a)*r, 1.28 + math.sin(math.radians(e))*.56 - .035*(1 - abs(math.cos(a*ng/4)))*(e < 6) + h, math.cos(a)*r))(TAU*i/(ng*2), (Rp + h)*math.cos(math.radians(e))*(1 + .022*math.cos(TAU*i/2)))
    G = np.array([[q(i, e) for i in range(ng*2)] for e in (0, 12, 25, 39, 54, 70, 86)]); pano(m, G, normales(G, (0, 1.2, 0), cv=True), .012, lambda c, n, u, v: (N1 if int(v*ng) % 2 == 0 else W0) if u < .80 else N2, cv=True, dorso=lambda c, n, u, v: mz(N2, N1, .4) if int(v*ng) % 2 == 0 else W2, borde=W2); [m.tubo([q(i*2, 0), V(math.sin(TAU*i/ng)*.10, .10, math.cos(TAU*i/ng)*.05)], [.0040, .0036], W1, 'Tela', n=4, jit=0) for i in range(ng)]; m.tubo([V(-.12, .10, 0), V(0, .13, 0), V(.12, .10, 0)], [.010]*3, V2, 'Tela', n=5)
    # peine
    m.pieza('Peine', (0, 0, 0), 'Halcon', .002); m.caja((0, .012, 0), X, Y, Z, (.052, .010, .005), R1, 'Pintura', b=.4); [m.caja((x, -.010, 0), X, Y, Z, (.0022, .016, .003), R0, 'Pintura', b=.2) for x in np.linspace(-.046, .046, 12)]

def cabo(m):
    """El Cabo Cascarón es del pelotón del lince: se usa tal cual, con su función."""
    import comando; orig = m.pieza; m.pieza = lambda n, p, pa=None, e=1.0: orig(n, p, 'Halcon' if pa == 'Lince' else pa, e); m.nido = dict(p=V(0, 0, 0), u=Y, n=Z, t=X); comando.pollito(m); del m.pieza

SIN_LUZ = ('Ojo', 'Iris', 'Brillo', 'FxRojo', 'FxNaranja', 'FxSol', 'FxVerde', 'FxAgua', 'FxRosa', 'FxCielo', 'Hud', 'Tinta')
FANTASMAS = [n + l for l in 'DI' for n in ('Risa', 'Equis', 'Mareo', 'Corazon', 'Llama', 'Agua', 'PolFeliz', 'HelFeliz', 'Hud', 'HudFeliz', 'HudX')] + ['HudMira']
SUELTAS = ('Avion', 'Lentes', 'Mapa', 'Paracaidas', 'Peine')
def hornear_luz(m):
    fx = [n for n in m.orden if n.startswith('Fx') or n in FANTASMAS]; po = [n for n in m.orden if n.startswith('Pol') and n not in fx]; he = [n for n in m.orden if n.startswith('Hel') and n not in fx]; ex = set(fx) | set(po) | set(he) | set(SUELTAS); ca = ['Casco', 'Visera']; mv = ca + ['Mascarilla'] + [n for n in m.orden if n.startswith(('Mang', 'Copete'))]
    cu = [n for n in m.orden if n not in ex and n not in mv]; k = dict(sin_mats=SIN_LUZ, dist=.22, minimo=.46, gama=.9, tinte=(.94, .95, 1.0)); luz_contacto(m, cu, cu, **k); luz_contacto(m, ['Casco'], cu + ['Casco'], **k); luz_contacto(m, ['Mascarilla'], ['Mascarilla'], sin_mats=SIN_LUZ, dist=.10, minimo=.55); luz_contacto(m, po, po, sin_mats=SIN_LUZ, dist=.05, minimo=.6); luz_contacto(m, he, he, sin_mats=SIN_LUZ, dist=.05, minimo=.6); luz_contacto(m, ['Paracaidas'], ['Paracaidas'], sin_mats=SIN_LUZ, dist=.6, minimo=.55)

def construir(con_clips=False, solo=None):
    m = Modelo('Halcon_piloto', 31); materiales(m); m.pieza('Halcon', (0, 0, 0)); tronco(m); cabeza(m); alas(m); patas(m); libelula(m); utileria(m); cabo(m)
    try: import piloto_fx; piloto_fx.piezas(m)
    except ImportError: pass
    import piloto_cuerpo; piloto_cuerpo.montar(m)
    if con_clips: hornear_luz(m); import piloto_clips; m.rival = piloto_clips.animar(m, solo)
    return m

if __name__ == '__main__':
    a = sys.argv[1:]; f = a[0] if a else SALIDA; cl = a[1] if len(a) > 1 else ''
    if cl == '-': m = construir(); hornear_luz(m); print(m.escribir(f))
    else:
        from shinobi import aliviar
        m = construir(True, set(cl.split(',')) if cl else None); print(m.escribir(f), aliviar(f))
        if m.rival is not None and any(m.rival.clips): r = os.path.join(os.path.dirname(f), 'Recluta_del_halcon.glb'); print(m.rival.escribir(r), aliviar(r))          # el recluta sale al lado, con los mismos clips
    print(len(m.orden), 'piezas', len([n for n in m.orden if not n.startswith('Fx')]), 'del cuerpo')
