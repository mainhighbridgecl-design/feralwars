"""Jabalí Rockero (Pantano Pulga), hecho desde cero: la mitad de la banda más ruidosa y con menos público del mundo.

Quién es: el guitarrista y cantante de «BARRO PESADO». Toca tan fuerte que el pantano entero se muda cada vez que enchufa; él jura que la gente sale
corriendo de la emoción. Antes de cada concierto le tiemblan las rodillas, y de noche, cuando nadie mira, toca canciones de cuna. Guarda en la chaqueta
la única carta que le ha mandado un fan. Su cresta es su ánimo: se para cuando está arriba y se le cae para el lado cuando está triste.
La otra mitad de la banda es Fusa, una pulga que vive en su cresta y toca la batería. No habla: cuenta. Golpea las baquetas antes de cada ataque y
todo pega en el tiempo que sigue.

Lo que lleva: a «Tronadora», su guitarra-hacha (las hojas tienen forma de colmillo), un amplificador en la espalda unido por un cable rizado,
chaqueta de cuero sin mangas con púas y parches, argolla en la jeta, un colmillo con funda de oro y otro roto, delineador que se le corre cuando
llora, muñequera con púas, pañuelo rojo, jeans rotos con cadena y bototos con punta de pezuña.

Se modela parado, en bloques (mide 1,46 hasta la frente y 1,72 con la cresta). Piezas rígidas con su punto de giro. Ejes: y arriba, +z adelante; «D» es +x.
Lo que empieza con Fx son efectos que esperan escondidos (escala 0,002).

    rockero.py          el modelo                          rockero_tabla.py    los ataques: daño, estado y cómo se esquivan
    rockero_cuerpo.py   guardia, caras y compañera         rockero_fx.py       ondas de sonido, marcas y señales
    rockero_clips.py    esperas, paseos y emociones        rockero_ataques.py  la pelea (él y el recluta, a la vez)
    rockero_campo.py    el escenario del pantano           rockero_video.py, rockero_sonido.py, rockero_lamina.py

Uso: python3 herramientas/rockero.py [salida.glb] [Clip,Clip...|-]     («-» = sin animaciones; por defecto arte3d/pruebas/rockero/Jabali_rockero.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from escultura import *
from raton_ladron import bola, aro, disco, costura
from zorrillo import Masa, malla, esp, simetrico, lim_, corazon_
import zorrillo as _Z

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SALIDA = os.path.join(RAIZ, 'arte3d/pruebas/rockero/Jabali_rockero.glb')
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

P0, P1, P2, P3, P4 = (rgb(c) for c in ('#e2b98c', '#b87f50', '#8a5433', '#5f3825', '#3f261d'))          # pelaje castaño
G0, G1, G2 = (rgb(c) for c in ('#e9dccb', '#c0ab97', '#8f7a6a'))                                        # canas de la barba y las patillas
J0, J1, J2 = (rgb(c) for c in ('#f0ab98', '#d58373', '#9c5349'))                                        # jeta
Q0, Q1, Q2, Q3 = (rgb(c) for c in ('#6b5f73', '#463d4e', '#2f2936', '#1e1a24'))                          # cerdas de la cresta (con forma: nunca negro puro)
C0, C1, C2, C3, C4 = (rgb(c) for c in ('#69647a', '#423e4e', '#2e2b36', '#201e26', '#151319'))          # cuero negro
R0, R1, R2, R3 = (rgb(c) for c in ('#ff6a4e', '#f22a2a', '#b3121f', '#620a14'))                          # rojo
S0, S1, S2, S3, S4 = (rgb(c) for c in ('#f4f7fa', '#c3ccd6', '#8a95a2', '#535c69', '#2d333d'))          # acero
O0, O1, O2 = (rgb(c) for c in ('#ffe79a', '#f5b93a', '#b9751c'))                                        # latón y oro
A0, A1, A2, A3, A4 = (rgb(c) for c in ('#a9c3dc', '#7397ba', '#4f7196', '#37506f', '#25374f'))          # jeans
L0, L1, L2 = (rgb(c) for c in ('#c98a55', '#8d5936', '#57331f'))                                        # cuero café
H0, H1, H2 = (rgb(c) for c in ('#fff8ea', '#e9dcc0', '#bda98a'))                                        # papel, hueso
M0, M1, M2 = (rgb(c) for c in ('#e0a765', '#a8683a', '#5c3520'))                                        # madera
B0, B1, B2 = (rgb(c) for c in ('#5a5360', '#37323c', '#1d1a21'))                                        # goma
U0, U1, U2 = (rgb(c) for c in ('#e98a5e', '#b8502f', '#71291a'))                                        # Fusa
BOCA, BOCA2, LEN, LEN2, NEGRO, BLANCO, ESCL, ESCL2 = (rgb(c) for c in ('#5a0f1e', '#b0384a', '#ff8794', '#d9556a', '#120d13', '#ffffff', '#fffef4', '#e8e0d2'))
IR = tuple(rgb(c) for c in ('#c8fff0', '#4fe3c4', '#17a08c', '#0a453f'))                                # iris turquesa: lo único frío que tiene

def materiales(m):
    m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Tela', (.5, .5, .5), rug=.95); m.material('Cuero', (.5, .5, .5), rug=.45); m.material('Goma', (.5, .5, .5), rug=.5); m.material('Tinta', (.10, .10, .10), rug=.35)
    m.material('Metal', (.60, .60, .62), met=.42, rug=.28); m.material('Oro', (.60, .58, .54), met=.36, rug=.34); m.material('Laca', (.54, .54, .54), met=.10, rug=.22); m.material('Ojo', (.42, .42, .42), emis=(.26, .25, .23), fuerza=1.0, rug=.3); m.material('Iris', (.16, .36, .34), emis=(.05, .30, .26), fuerza=1.0, rug=.3)
    m.material('Brillo', (.05, .05, .05), emis=(1.0, 1.0, 1.0), fuerza=1.15, rug=.4); m.material('Humo', (.44, .44, .44), emis=(.20, .19, .17), rug=1.0)
    E = lambda n, c, f=1.0: m.material(n, tuple(.05*x + .008 for x in c), emis=c, fuerza=f, rug=.7)
    E('FxRojo', (1.0, .060, .040), 1.1); E('FxNaranja', (1.0, .36, .05), 1.1); E('FxSol', (1.0, .76, .18), 1.1); E('FxVerde', (.34, 1.0, .10), 1.0); E('FxAgua', (.20, .66, 1.0), 1.0); E('FxRosa', (1.0, .22, .42), 1.05); E('FxLila', (.62, .26, 1.0), 1.05); E('FxHueso', (.96, .90, .76), 1.0); E('FxAzul', (.26, .46, .86), 1.05)

# ------------------------------------------------------------------------------ colores que dependen del lugar
def pelo(c, n, claro=0.0, sem=0):
    """Castaño con lomo oscuro, panza clara y hebras más claras: cerda de jabalí."""
    f = .5 + .5*float(n[1]); r = ruido(c*np.array([1.0, .45, 1.0]), 26, 3 + sem); b = mz(P3, P2, lim_(.25 + f*1.1)); b = mz(b, P1, lim_((r - .52)*2.2)); b = mz(b, P4, lim_((.36 - r)*2.4)); return mz(b, P0, claro)
def cerda(c, n, sem=0): f = .5 + .5*float(n[1]); r = ruido(c, 24, sem); return mz(mz(Q3, Q2, lim_(f*1.6)), Q1, lim_((f - .4)*1.1 + .4*(r - .5)))
def cuero(c, n, u=0, v=0):
    """Cuero negro gastado: más claro en los cantos y en los pliegues."""
    f = .5 + .5*float(n[1]); r = ruido(c, 13, 5); b = mz(C3, C2, lim_(f*1.7)); b = mz(b, C1, lim_((f - .45)*1.5)); return mz(b, C0, .30) if r > .74 else (mz(b, C4, .45) if r < .24 else b)
def jean(c, n, u=0, v=0):
    f = .5 + .5*float(n[1]); r = ruido(c, 12, 8); b = mz(A3, A2, lim_(f*1.7)); return mz(b, A1, lim_((r - .48)*2.4)) if r > .48 else mz(b, A4, lim_((.30 - r)*2.5))

def letras():
    T = _Z.letras(); T['O'] = [[(.50, 1.0), (.14, .84), (.02, .50), (.14, .16), (.50, 0), (.86, .16), (.98, .50), (.86, .84), (.50, 1.0)]]; T['W'] = [[(.02, 1.0), (.22, 0), (.50, .62), (.78, 0), (.98, 1.0)]]; T['Ñ'] = T['N'] + [[(.22, 1.18), (.40, 1.30), (.60, 1.18), (.78, 1.30)]]; return T
def escribe(m, punto, texto, alto, ancho, paso, r, col, mat='Tinta', n=4): letras(); _Z.escribe(m, punto, texto, alto, ancho, paso, r, col, mat, n)

# ------------------------------------------------------------------------------ cabeza
CUE = V(0, 1.085, .020); HC = V(0, 1.250, .080); TOE = 11.0; RO = .069; EC = {'D': V(.097, 1.312, .176), 'I': V(-.097, 1.312, .176)}
CAB = Masa(elip((0, 1.290, .020), (.205, .172, .190)), (elip((.118, 1.185, .085), (.105, .098, .125)), .07), (elip((-.118, 1.185, .085), (.105, .098, .125)), .07), (cono((0, 1.215, .150), (0, 1.182, .415), .118, .082), .075), (cono((0, 1.140, .140), (0, 1.122, .350), .088, .058), .05), (elip((.088, 1.372, .110), (.078, .040, .062)), .05), (elip((-.088, 1.372, .110), (.078, .040, .062)), .05))
def cara_(az, el, sube_=0.0): return CAB.desde(HC, az, el, sube_)
AB_ = 64.0
def boca_y(a): return 1.128 + .034*(min(abs(a), AB_)/AB_)**1.7
def boca_p(a, sube_=0.0, dy=0.0): return CAB.rayo(V(0, boca_y(a) + dy, HC[2]), rumbo(a, 0), .9, sube_)
def boca_el(a, dy=0.0): d = boca_p(a, 0, dy) - HC; return math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
AZ_ = simetrico([0, 3, 6, 9, 11.5, 13.5, 15.5, 18, 21, 25, 30, 36, 43, 51, 58, 64, 74, 86, 100, 116, 132, 148, 164]) + [180]

def color_cara(c, n, u=0, v=0):
    q = c - HC; ax = abs(q[0]); b = pelo(c, n)
    if q[2] > .10: k = lim_((q[2] - .16)/.14)*lim_((.14 - ax)/.04); b = mz(b, mz(J1, P0, .35 + .25*(ruido(c, 30, 4) > .5)), .85*k)          # la trompa se va pelando hacia la jeta
    for l in 'DI':
        d = np.linalg.norm((c - EC[l])[:2]*np.array([1.0, 1.05])); b = mz(b, P4, .85*lim_((.092 - d)/.014))
        if q[2] > .02 and q[1] < -.02 and ax > .10: b = mz(b, G1, .40*lim_((ax - .10)/.06)*lim_((-.02 - q[1])/.06))                      # cachetes canosos
    if q[2] < .02 and q[1] > .02: b = mz(b, P4, .55*lim_((.10 - ax)/.05))
    return b

def cabeza(m):
    m.pieza('Cuello', (0, 1.000, -.010), 'Pecho'); G = np.array([[V(0, y, z) + V(math.sin(a)*w, 0, math.cos(a)*w*.92) for a in (TAU*j/20 for j in range(20))] for y, z, w in ((.945, -.045, .178), (1.00, -.030, .176), (1.06, -.005, .166), (1.13, .015, .160), (1.18, .030, .150))]); malla(m, G, lambda c, n, u, v: pelo(c, n), 'Pelo', cv=True, ref=(0, 1.05, 0))
    m.pieza('Cabeza', tuple(CUE), 'Cuello'); az = AZ_; bo = {a: boca_el(a) for a in az if abs(a) <= AB_}
    lo = lambda a: bo[a] if abs(a) <= AB_ else bo[AB_] - (bo[AB_] + 74)*suave((abs(a) - AB_)/24); fr = (0, .035, .08, .14, .21, .29, .38, .48, .59, .71, .84, 1.0)
    P = np.array([[cara_(a, lo(a) + (88 - lo(a))*f) for a in az] for f in fr]); malla(m, P, color_cara, cv=True, ref=HC, jit=.035)
    # paladar, labio de arriba y dientes
    as_ = np.linspace(-62, 62, 27); bp = np.array([boca_p(a, -.003) for a in as_]); ce = V(0, 1.150, .060); malla(m, np.array([bp*(1 - f) + (ce + V(0, .022*math.sin(math.pi*f), 0))*f for f in (0, .14, .45, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.8)), ref=lambda c: -Y, jit=.03)
    m.tubo([boca_p(a, .0005) for a in np.linspace(-61, 61, 31)], [.002] + [.0050]*29 + [.002], P4, 'Pelo', n=5, jit=.02)
    for a, L, r in ((5, .020, .0085), (-5, .020, .0085), (12, .018, .0080), (-12, .018, .0080), (24, .016, .0085), (-24, .016, .0085)): p = boca_p(a, -.010, .006); m.mechon(p, (0, -1, .05), L, r, r*.8, H1, H0, arriba=Z, perfil=((0, 1), (.5, .92), (.85, .7), (1, .45)), quilla=1, mat='Pelo')
    trompa(m); mandibula(m); ojos(m); orejas(m); pelambre(m); cresta(m)

JE = V(0, 1.192, .497)
def trompa(m):
    """La jeta: un disco rosado con dos hoyos, que se mueve sola, y la argolla."""
    c = JE; e = uni(V(0, .10, 1)); t, u = X, uni(np.cross(e, X)); m.pieza('Nariz', c - Z*.050, 'Cabeza'); E = lambda x, y, z=0.0: c + t*x + u*y + e*z; an = lambda w, h, z, y0=0.0: np.array([E(math.cos(a)*w*(1 - .10*max(0, math.sin(a))), math.sin(a)*h + y0, z) for a in (TAU*(j + .5)/20 for j in range(20))])
    m.loft([an(.072, .062, -.060), an(.082, .070, -.022), an(.087, .074, -.006), an(.086, .073, .008), an(.076, .064, .015), an(.060, .049, .011)], lambda q, k, p, n: J2 if q < .22 else (J0 if n[1] > .15 or q > .72 else J1), 'Goma', (False, False), jit=.03); m.loft([an(.061, .050, .011), an(.040, .032, .014), an(.002, .002, .015)], [J1, J0], 'Goma', (False, False), jit=.03)
    for s in (1, -1): f = lambda k, z: np.array([E(s*.031 + math.cos(a)*.0165*k, -.002 + math.sin(a)*.0240*k, z) for a in (TAU*(j + .5)/12 for j in range(12))]); m.loft([f(1.25, .010), f(1.18, .019), f(.98, .0165), f(.86, .006)], [J0, J2], 'Goma', (False, False), jit=.02); m.loft([f(.95, .0165), f(.4, .0150), f(.02, .0148)], rgb('#3a1218'), 'Tinta', (False, True), jit=0)
    for s in (1, -1): m.tubo([E(s*.060, .040, .010), E(s*.040, .058, -.010), E(s*.016, .064, -.030)], [.0014, .0030, .0010], J2, 'Goma', n=4)          # arrugas
    m.gema(E(-.030, .043, .014), uni(e + u*.6), .0085, .003, BLANCO, 'Brillo', n=6)
    p = E(0, -.040, .010); m.pieza('Argolla', p, 'Nariz'); aro(m, p - u*.026 + e*.004, uni(e + V(0, -.1, 0)), .030, .0068, S1, 'Metal', n=18, n2=6, arriba=u); m.gema(p - u*.056 + e*.005, -u, .0098, .010, O1, 'Oro', n=8)
    m.en('Cabeza')
    for s in (1, -1):                                                              # pelos sensores a los lados de la trompa
        for z, y, L in ((.36, 1.215, .060), (.33, 1.180, .075), (.29, 1.215, .070)): q = CAB.rayo(V(0, y, z), X*s, .4); m.tubo([q, q + V(s*L*.6, .006, .012), q + V(s*L, -.012, .004)], [.0022, .0016, .0004], P4, 'Pelo', n=4, jit=0)

COL = [(0, 0, 0), (.034, .030, .026), (.066, .078, .030), (.080, .134, .014), (.076, .186, -.010)]
def mandibula(m):
    m.pieza('Mandibula', (0, 1.165, .050), 'Cabeza'); az = simetrico([0, 3, 6, 9, 12, 15, 18.5, 23, 29, 37, 47, 56, 63]); fr = (0, .07, .18, .36, .62, 1.0); bo = {a: boca_el(a, -.0035) for a in az}
    malla(m, np.array([[cara_(a, bo[a] + (-79 - bo[a])*f, -.002) for a in az] for f in fr]), lambda c, n, u, v: mz(pelo(c, n), G1, .35 + .2*(ruido(c, 28, 2) > .5)) if u < .5 else pelo(c, n), 'Pelo', ref=HC, jit=.035)
    m.tubo([boca_p(a, .000, -.004) for a in np.linspace(-61, 61, 29)], [.002] + [.0052]*27 + [.002], P4, 'Pelo', n=5, jit=.02)
    bp = np.array([boca_p(a, -.004, -.004) for a in np.linspace(-60, 60, 25)]); ce = V(0, 1.130, .055); malla(m, np.array([bp*(1 - f) + (ce - V(0, .030*math.sin(math.pi*f), 0))*f for f in (0, .14, .5, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.6)), ref=lambda c: Y, jit=.03)
    for a in (4.2, -4.2, 11, -11): m.mechon(boca_p(a, -.012, -.010), (0, 1, .10), .020, .0085, .007, H1, H0, arriba=Z, perfil=((0, 1), (.5, .92), (.85, .7), (1, .4)), quilla=1, mat='Pelo')
    m.pieza('Lengua', (0, 1.122, .130), 'Mandibula'); q = lambda z, a, h, y: ovalo((0, y, z), X, Y, a, h, h*.7, n=10, fase=.5, p=2.4); m.loft([q(.110, .036, .011, 1.116), q(.200, .046, .014, 1.112), q(.300, .046, .014, 1.106), q(.372, .036, .011, 1.102), q(.398, .018, .007, 1.100)], lambda u, k, c, n: LEN if n[1] > .3 else LEN2, 'Goma')
    # los colmillos: uno con funda de oro y el otro roto, con una púa de guitarra amarrada
    for s, l in ((1, 'D'), (-1, 'I')):
        b = boca_p(s*17.5, -.004, -.006); m.pieza('Colmillo' + l, b, 'Mandibula'); C = [b + V(s*x, y, z) for x, y, z in COL]; C = C if s > 0 else C[:4]; R_ = [.0285, .0275, .0235, .0165, .0030] if s > 0 else [.0285, .0275, .0235, .0185]
        aro(m, b + V(s*.006, .004, .002), uni(C[1] - C[0]), .0290, .0085, J2, 'Goma', n=12, n2=5, arriba=Z)
        if s > 0: k = [mz(C[2], C[3], .45)]; m.tubo(C[:3] + k, R_[:3] + [.0205], [H2, H1, H0], 'Pelo', n=10, jit=.03, arriba=Z); m.tubo([mz(C[2], C[3], .30), mz(C[2], C[3], .5), C[3], mz(C[3], C[4], .6), C[4]], [.0245, .0232, .0186, .0110, .0020], lambda u, k_, c, n: O0 if n[2] > .5 else O1, 'Oro', n=10, jit=.03, arriba=Z); aro(m, mz(C[2], C[3], .32), uni(C[3] - C[2]), .0238, .0050, O2, 'Oro', n=12, n2=5, arriba=Z)
        else:
            m.tubo(C, R_, [H2, H1, H0], 'Pelo', n=10, jit=.03, arriba=Z, tapas=(True, False)); d = uni(C[3] - C[2]); S_, N_ = marco(d, Z); m.loft([np.array([C[3] + (S_*math.cos(a) + N_*math.sin(a))*.0185*f + d*(.010*(j % 2) - .002 + (.004 if f < .5 else 0)) for j, a in enumerate(TAU*(j + .5)/10 for j in range(10))]) for f in (1.0, .45, .05)], [H1, H2], 'Pelo', (False, True), jit=.08)          # quebrado
            q = mz(C[1], C[2], .7); aro(m, q, uni(C[2] - C[1]), .0262, .0038, R2, 'Tela', n=12, n2=5, arriba=Z); p = q + V(-.024, -.016, .018); m.pieza('PuaColgada', q + V(-.018, -.004, .014), 'ColmilloI'); m.tubo([q + V(-.018, .002, .014), p], [.0020]*2, R2, 'Tela', n=4); pua(m, p - Y*.017, -Y, uni(V(-.45, 0, 1)), .80, R1)
    # barba canosa trenzada, con una cuenta
    m.en('Mandibula'); [m.mechon(cara_(a, -50 + e, -.008), uni(V(math.sin(math.radians(a))*.7, -1, .35)), L, .026, .014, G2 if k % 3 else P2, G0 if k % 2 else G1, arriba=Z, dobla=(0, 0, -.25), mat='Pelo') for k, (a, e, L) in enumerate(((22, 4, .070), (-22, 4, .070), (36, 0, .075), (-36, 0, .075), (12, -4, .070), (-12, -4, .070), (50, 2, .080), (-50, 2, .080)))]
    p = cara_(0, -40, -.012); pa = 'Mandibula'
    for i in range(3):
        m.pieza(f'Barba{i}', p, pa); pa = f'Barba{i}'; q = p + V(0, -.040, .010 - .004*i); w = .023 - .004*i
        [m.mechon(mz(p, q, .1) + X*s*w*.45, uni(q - p + X*s*-.018), .052, w*.85, w*.8, G2, G0 if s > 0 else G1, arriba=Z, mat='Pelo') for s in (1, -1)]; p = q
    aro(m, p + Y*.012, Y, .0135, .0065, O1, 'Oro', n=10, n2=5); m.mechon(p + Y*.006, (0, -1, .1), .042, .015, .012, G1, G0, arriba=Z, mat='Pelo')
    for s, l in ((1, 'D'), (-1, 'I')):
        p = boca_p(s*62, .002); m.pieza('Comisura' + l, p, 'Cabeza'); n = CAB.normal(p); d = uni(V(s*.35, 0, -1) - n*np.dot(V(s*.35, 0, -1), n)); m.tubo([p - d*.014, p + d*.010, p + d*.024 + Y*.004, p + d*.034 + Y*.010], [.0040, .0056, .0046, .0008], P4, 'Pelo', n=5, jit=.02)
        c = V(s*.150, 1.182, .110); m.pieza('Cachete' + l, c, 'Cabeza'); bola(m, c, (.056, .052, .062), lambda u, k, q, n: color_cara(q, n), 'Pelo', n=11)

def pua(m, c, abajo, n, k=1.0, col=R1, mat='Goma'):
    """Una púa de guitarra: triángulo redondo."""
    c = np.asarray(c, float); d, n = uni(abajo), uni(n); t = np.cross(d, n); F = [(0, .022), (.007, .017), (.014, .004), (.017, -.008), (.012, -.016), (0, -.018), (-.012, -.016), (-.017, -.008), (-.014, .004), (-.007, .017)]
    f = lambda q, h: np.array([c + t*x*q*k + d*y*q*k + n*h*k for x, y in F]); m.loft([f(.92, -.0030), f(1, -.0012), f(1, .0012), f(.92, .0030)], col, mat, jit=.03)

def ojos(m):
    """Ojos redondos con el delineador corrido, párpados y unas cejas de cepillo: se le nota todo."""
    m.ojo = {}
    def capa(c, r, f0, f1, nf, l0=-84, l1=84, nl=13): return np.array([[c + r*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for b in np.radians(np.linspace(l0, l1, nl))] for a in np.radians(np.linspace(f0, f1, nf))])
    def anillos(c, r, an, n=22): return np.array([[c + r*V(math.sin(math.radians(a))*math.cos(g), math.sin(math.radians(a))*math.sin(g), math.cos(math.radians(a))) for g in (TAU*(k + .5)/n for k in range(n))] for a in an])
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l]; m.ojo[l] = dict(c=c, s=s); I0, I1, I2, I3 = IR; m.pieza('Ojo' + l, c, 'Cabeza'); m.pieza('Globo' + l, c, 'Ojo' + l); P = anillos(c, RO, (.4, 11, 20, 27, 32.5, 36.5, 54, 74, 100, 140, 179)); cols = (I0, I0, I1, I2, I3)
        for i in range(10): malla(m, P[i:i + 2], (lambda q, i=i: (lambda p, n, u, v: mz(mz(q, I0, .55*lim_((c[1] - p[1])/.03)), I2, .40*(int(v*22) % 2 == 0)*(i in (2, 3))) if q is not I3 else I3))(cols[i]) if i < 5 else (ESCL if i < 7 else ESCL2), 'Iris' if i < 5 else 'Ojo', cv=True, ref=c, jit=.04 if i < 4 else .01)
        S = lambda x, y, h=0.0: c + (RO + h)*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y)))
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); f = lambda k, h: np.array([S(15*k*math.cos(g), 16*k*math.sin(g), h) for g in (TAU*(j + .5)/16 for j in range(16))]); m.loft([f(1.0, -.001), f(1.0, .0030), f(.55, .0040), f(.05, .0043)], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-14, 16, 7.6), (12, -13, 3.8), (-1, 25, 2.4)): f = lambda k, h: np.array([S(x + a*k*math.cos(t), y + a*k*math.sin(t), h) for t in (TAU*(j + .5)/9 for j in range(9))]); m.loft([f(1, .0050), f(1, .0072), f(.5, .0082)], BLANCO, 'Brillo', jit=0, jit_p=0)
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):          # párpados pintados de negro humo, con el borde grueso del delineador
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + .0085; malla(m, capa(c, r, 0, sg*150, 9), lambda p, n, u, v, sg=sg: Q3 if u < .16 else (mz(Q2, P3, lim_((u - .16)*3.2)) if sg > 0 else mz(Q2, P2, lim_((u - .10)*5))), 'Pelo', ref=c); malla(m, capa(c, r - .004, 0, sg*40, 3), Q3, 'Pelo', ref=c, dentro=True)
            bs = np.radians(np.linspace(-88, 88, 15)); m.tubo([c + (r + .0010)*V(math.sin(b), 0, math.cos(b)) for b in bs], [.003] + [.0078 if sg > 0 else .0064]*13 + [.003], Q3, 'Tinta', n=5, jit=.02)
        m.en('Parpado' + l); b = math.radians(s*78); q = c + (RO + .010)*V(math.sin(b), 0, math.cos(b)); m.mechon(q - V(s*.012, 0, -.006), uni(V(s*1.0, .42, .10)), .046, .0085, .0045, Q3, Q3, arriba=Y, dobla=(0, .25, 0), mat='Tinta')          # la punta del delineador
        # cejas de cepillo: cerdas cortas y parejas
        m.pieza('Ceja' + l, c, 'Ojo' + l); r = RO + .020; secs = []
        for x, a, w in ((-50, 40, .008), (-34, 48, .0190), (-12, 53, .0235), (12, 53, .0230), (34, 47, .0175), (54, 38, .004)): b, e = math.radians(x*s), math.radians(a); o = V(math.sin(b), math.cos(b)*math.sin(e), math.cos(b)*math.cos(e)); up = uni(V(0, math.cos(e), -math.sin(e))); secs.append(np.array([c + o*(r - .012) + up*w, c + o*(r + .010) + up*w*.35, c + o*(r + .007) - up*w*.6, c + o*(r - .012) - up*w]))
        m.loft(secs, lambda u, k, q, n: P3 if n[1] > -.1 else P4, 'Pelo', jit=.05)
        for x, a, L in ((-44, 47, .040), (-30, 53, .046), (-15, 56, .046), (1, 57, .048), (17, 55, .052), (32, 50, .056)): b, e = math.radians(x*s), math.radians(a - 5); o = V(math.sin(b), math.cos(b)*math.sin(e), math.cos(b)*math.cos(e)); m.mechon(c + o*(r - .002), uni(V(s*1.0, .42, .10) + o*.25), L, .0165, .011, P4, P3 if int(x) % 2 else P4, arriba=o, dobla=(0, -.35, 0), mat='Pelo', jit=.07)
        # caras dibujadas
        fr = S(0, 0); sup = lambda x, y, h=.022: S(x, y, h)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -10 + 24*math.cos(math.radians(x*2.05))) for x in np.linspace(-42, 42, 9)], [.003] + [.0092]*7 + [.003], Q3, 'Tinta', n=5, jit=0)
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); [m.tubo([sup(-29*k, -29), sup(0, 0, .025), sup(29*k, 29)], [.007, .0095, .007], H0, 'Pelo', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); m.loft([np.array([sup(40*math.cos(t), 40*math.sin(t), h) for t in (TAU*(j + .5)/18 for j in range(18))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0); m.tubo([sup((4 + k)*math.cos(k*.52), (4 + k)*math.sin(k*.52), .017) for k in range(33)], [.0050]*32 + [.002], IR[2], 'Pelo', n=4, jit=0)
        m.pieza('Corazon' + l, fr, 'Ojo' + l, .002); H = corazon_(); m.loft([np.array([sup(x*2.3*k, (y + 1.5)*2.3*k, h) for x, y in H]) for k, h in ((1, .006), (1, .017), (.72, .023), (.05, .025))], [R2, R1, R0], 'FxRosa', (False, True), jit=.02)
        m.pieza('Llama' + l, fr, 'Ojo' + l, .002)
        for k, mat, h in ((1.0, 'FxRojo', .013), (.66, 'FxNaranja', .018), (.36, 'FxSol', .023)): m.loft([np.array([sup(x*k, (y - 6)*k + (1 - k)*-10, h + e) for x, y in ((-24, -22), (0, -30), (24, -22), (30, -4), (20, 10), (24, 30), (10, 18), (2, 46), (-8, 18), (-22, 32), (-20, 10), (-30, -4))]) for e in (-.004, .001)], BLANCO, mat, (False, True), jit=0)
        m.pieza('Agua' + l, c, 'Ojo' + l, .002); m.tubo([c + (RO + .012)*V(math.sin(b), -.30 - .20*math.cos(b*1.1), math.cos(b)*.92) for b in np.radians(np.linspace(-46, 46, 9))], [.003, .010, .014, .016, .017, .016, .014, .010, .003], BLANCO, 'FxAgua', n=6, jit=0, aplana=.8)
        # el delineador corrido: aparece cuando llora
        m.pieza('Corrido' + l, cara_(s*36, 4, .002), 'Cabeza', .002)
        for a0, e0, e1, w in ((30, 4, -27, .0085), (40, 6, -36, .0105), (50, 5, -22, .0070)): m.tubo([cara_(s*(a0 + 1.5*math.sin(e*.3)), e, .0035) for e in np.linspace(e0, e1, 9)], [w*.7, w, w*.8, w*.65, w*.62, w*.6, w*.7, w*.95, w*.3], Q3, 'Tinta', n=6, jit=0, aplana=.45)

def orejas(m):
    """Orejas en punta, con dos argollas y un mordisco."""
    m.oreja = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        b = V(s*.158, 1.392, -.010); up = uni(V(s*.92, .62, -.12)); fr = uni(V(s*.25, .05, 1)); fr = uni(fr - up*np.dot(fr, up)); la = np.cross(up, fr); m.pieza('Oreja' + l, b, 'Cabeza'); m.oreja[l] = dict(up=up, la=la, fr=fr); H_ = .200
        an = lambda f: float(np.interp(f, (-.15, 0, .18, .38, .60, .80, .93, 1.0), (.030, .042, .055, .058, .046, .027, .011, .002))); gs = np.radians(np.linspace(-108, 108, 13)); G = np.array([[b + up*(H_*f - .012) + la*math.sin(g)*an(f) - fr*(math.cos(g)*an(f)*.62 - .020*f*f) for g in gs] for f in (-.15, 0, .18, .38, .60, .80, .93, 1.0)])
        if s < 0: G[4, -3:] = G[4, -3:]*.35 + G[4, 5]*.65                                   # el mordisco
        N = normales(G, b + up*H_*.4 + fr*.03); N = N*np.sign((N*(G - (b + up*H_*.4))).sum(-1, keepdims=True) + 1e-9); pano(m, G, N, .0095, lambda c, n, u, v: mz(pelo(c, n), P4, .55*lim_((u - .55)/.3)), 'Pelo', dorso=lambda c, n, u, v: mz(J1, J2, lim_(u*1.1)), borde=P4)
        [m.mechon(b + up*.012 + la*s*x + fr*.004, uni(up + fr*.30 - la*s*x*5), L, .013, .007, P1, P0, arriba=fr, mat='Pelo') for x, L in ((-.026, .080), (0, .100), (.026, .080))]
        if s > 0: [aro(m, b + up*H_*f + la*an(f)*1.02 - fr*.012, uni(up + fr*.2), .0155, .0036, O1 if f > .4 else S1, 'Oro' if f > .4 else 'Metal', n=12, n2=5, arriba=la) for f in (.34, .52)]

def pelambre(m):
    """Patillas canosas, ceño peludo y la crin que baja por el morrillo."""
    for s, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Patilla' + l, V(s*.185, 1.215, .010), 'Cabeza')
        for k, (a, e, L, w, ox, oy) in enumerate(((84, 6, .095, .036, 1.0, -.55), (72, -10, .115, .038, .95, -.85), (94, -10, .125, .038, .9, -.95), (112, -2, .110, .036, .8, -.8), (64, -26, .100, .034, .70, -1.1), (84, -28, .135, .038, .7, -1.2), (106, -26, .130, .038, .6, -1.2), (126, -18, .115, .036, .5, -1.1), (72, -44, .105, .032, .45, -1.3), (96, -46, .115, .034, .4, -1.3))): q = cara_(s*a, e, -.014); m.mechon(q, uni(V(s*ox, oy, .10)), L, w, .018, G2 if k % 3 == 0 else P3, G1 if k % 3 == 0 else (P1 if k % 2 else G2), arriba=CAB.normal(q), dobla=(-s*.16, -.24, 0), mat='Pelo', jit=.06)
        m.en('Cabeza')
        for a, e, L in ((138, 24, .10), (150, 2, .12), (164, 22, .11), (140, -24, .12), (160, -26, .13), (118, 36, .08)): q = cara_(s*a, e, -.012); n = CAB.normal(q); m.mechon(q, uni(n*.6 + V(s*.20, -1, -.25)), L, .042, .017, P4, P2, arriba=n, mat='Pelo')
    m.en('Pecho'); r = np.random.default_rng(6)          # crin del morrillo, por encima del cuello de la chaqueta
    for i, (y, z, w) in enumerate(((1.150, -.125, .10), (1.105, -.170, .13), (1.055, -.205, .14))):
        for x in np.linspace(-w, w, 7): m.mechon(V(x, y - abs(x)*.25, z + abs(x)*.30), uni(V(x*2.4, .30 - .35*i, -1)), .120 + r.uniform(-.015, .02), .036, .017, Q2 if abs(x) < .07 else P4, Q1 if abs(x) < .07 else P2, arriba=Y, dobla=(0, -.45, 0), mat='Pelo')

CRES = [(97, .245, -.02), (112, .285, -.26), (128, .295, -.52), (146, .265, -.84), (164, .215, -1.15)]          # elevación (pasa por arriba hacia la nuca), largo, inclinación
def cresta(m):
    """Cinco mechones de cerda teñida: su medidor de ánimo."""
    r = np.random.default_rng(3); m.cresta = []
    for i, (e, L, inc) in enumerate(CRES):
        b = cara_(0, e, -.024) if e <= 90 else cara_(180, 180 - e, -.024); d = uni(V(0, 1, inc)); m.pieza(f'Cresta{i}', b, 'Cabeza'); m.cresta.append((b, d)); at = np.cross(X, d); at = at if at[2] < 0 else -at
        for f, xs in ((-.030, (-.85, 0, .85)), (.004, (-1, -.35, .35, 1)), (.036, (-.75, .05, .8))):
            for x in xs:
                q = b + X*x*.030 + at*f; k = L*(1.02 - .20*abs(x) + r.uniform(-.09, .07)); dd = uni(d + X*x*.24 + at*(f*1.6)); cu = at*.20
                m.mechon(q, dd, k, .040, .023, Q3, Q2 if x < 0 else Q1, arriba=at, dobla=cu, perfil=((0, .60), (.28, 1.0), (.62, .95), (.66, .90)), mat='Pelo', jit=.05)
                p = q + (dd*.60 + cu*.36)*k; m.mechon(p, uni(dd + cu*1.2), k*.46, .0385, .0215, R3, R1 if x > -.5 else R2, arriba=at, dobla=cu*.7, perfil=((0, .93), (.30, .86), (.68, .52), (1, 0)), mat='Pelo', jit=.06)

# ------------------------------------------------------------------------------ tronco: un barril con chaqueta
TOR = Masa(elip((0, .665, .035), (.283, .205, .262)), (elip((0, .540, -.012), (.240, .135, .205)), .08), (elip((0, .905, -.005), (.278, .185, .212)), .10), (elip((.205, .990, -.025), (.118, .090, .108)), .06), (elip((-.205, .990, -.025), (.118, .090, .108)), .06), (elip((0, 1.030, -.095), (.170, .115, .125)), .07), (elip((.105, .520, -.085), (.125, .115, .115)), .05), (elip((-.105, .520, -.085), (.125, .115, .115)), .05))
def tor(y, az, sube_=0.0): return TOR.rayo(V(0, y, 0), rumbo(az, 0), .6, sube_)
def tope(az, el, sube_=0.0): return TOR.desde(V(0, .880, -.01), az, el, sube_, .7)
VUELTA = [360*k/32 for k in range(32)]
def tronco(m):
    m.pieza('Cadera', (0, .530, -.005), 'Jabali'); P = np.array([[V(0, .395, 0)]*32] + [[tor(y, a, .012 + .004*math.sin(math.radians(a*7))) for a in VUELTA] for y in (.415, .440, .475, .515, .560)]); P[1] = V(0, .415, 0) + (P[1] - V(0, .415, 0))*.80; P[2] = V(0, .440, 0) + (P[2] - V(0, .440, 0))*.96; malla(m, P, jean, 'Tela', cv=True, ref=(0, .5, 0))
    m.tubo([tor(y, 0, .016) for y in (.555, .510, .470, .430)], [.0055]*4, A4, 'Tela', n=5); costura(m, [(tor(y, a, .013), rumbo(a, 0), Y) for a in (5.5, -5.5) for y in (.545, .520, .495, .470)], .009, .0030, O2, 'Tela')
    for s in (1, -1):                                                              # bolsillos de atrás, uno con una baqueta de repuesto
        c = tor(.500, 180 - s*32, .020); n = rumbo(180 - s*32, 0); t = uni(np.cross(Y, n)); m.caja(c, t, Y, n, (.052, .048, .009), A2, 'Tela', b=.35); costura(m, [(c + t*.052*x + Y*.048*y + n*.008, n, d) for x, y, d in ((-.8, 0, Y), (.8, 0, Y), (0, -.8, t), (-.45, -.8, t), (.45, -.8, t))], .010, .0030, O2, 'Tela')
    q = tor(.525, 212, .036); m.tubo([q - Y*.04, q + V(.01, .13, -.01)], [.0085, .0070], M0, 'Tela', n=6); m.gema(q + V(.0105, .137, -.0105), Y, .0105, .012, R1, 'Tela', n=7)
    cinturon(m); cola(m)
    m.pieza('Cintura', (0, .640, 0), 'Cadera'); L_ = np.array([[tor(y, a, .001) for a in VUELTA] for y in (.560, .600, .640, .680, .720, .755)]); malla(m, L_, lambda c, n, u, v: pelo(c, n, .55*lim_((.20 - abs(c[0]))/.10)*(c[2] > 0)), 'Pelo', cv=True, ref=(0, .66, 0))          # la guata al aire
    p = tor(.655, 0, .001); m.gema(p, Z, .0150, .005, P4, 'Tinta', n=9, aplana=1.5); [m.mechon(p + V(x*.020, y*.016 + .010, -.006), uni(V(x*.8, -.9 + .3*y, .9)), .046, .015, .009, P1, P0, arriba=Z, dobla=(0, -.4, 0), mat='Pelo') for x, y in ((0, 1.6), (1.2, 1.0), (-1.2, 1.0), (1.9, -.6), (-1.9, -.6), (.8, 2.8), (-.8, 2.8))]
    m.pieza('Pecho', (0, .745, 0), 'Cintura'); m.pieza('Torax', (0, .880, .010), 'Pecho'); chaqueta(m)

def cinturon(m):
    A = [360*j/36 for j in range(36)]; m.en('Cadera'); P = np.array([[tor(.568 + h, a, .015) for a in A] for h in (-.026, -.022, .022, .026)]); pano(m, P, normales(P, (0, .568, 0), cv=True), .0090, lambda c, n, u, v: C2 if abs(u - .5) < .34 else C4, 'Cuero', cv=True, dorso=C4)
    for k in range(26):
        a = 14 + 332*k/25; q = tor(.568 + .010*(1 if k % 2 else -1), a, .024); m.gema(q, rumbo(a, 0), .0080, .0105, S1, 'Metal', n=4)
    p = tor(.568, 0, .030); m.loft([np.array([p + X*x*k + Y*y*k + Z*z for x, y in ((0, -.050), (.022, -.036), (.044, -.006), (.050, .022), (.030, .038), (0, .042), (-.030, .038), (-.050, .022), (-.044, -.006), (-.022, -.036))]) for k, z in ((.94, -.008), (1, -.003), (1, .006), (.90, .012))], [O2, O1], 'Oro', jit=.03)          # hebilla: una púa enorme
    [m.mechon(p + V(s*.008, -.020, .013), uni(V(s*.75, .55, .15)), .044, .0095, .006, H1, H0, arriba=Z, dobla=(-s*.35, .55, 0), mat='Pelo') for s in (1, -1)]; m.gema(p + V(0, .012, .013), Z, .0095, .004, R1, 'Laca', n=8)
    p0, p1 = tor(.552, 40, .028), tor(.520, 100, .030); m.pieza('Cadena', p0, 'Cadera'); n_ = 11
    for k in range(n_): u = k/(n_ - 1); c = mz(p0, p1, u) - Y*.115*math.sin(math.pi*u) + rumbo(70, 0)*.030*math.sin(math.pi*u); d = uni((p1 - p0)/n_ - Y*.115*math.pi*math.cos(math.pi*u)/n_); aro(m, c, uni(np.cross(d, rumbo(70, 0) if k % 2 else Y)), .0115, .0034, S1, 'Metal', n=8, n2=4, arriba=d)

def cola(m):
    p = V(0, .560, -.205); pa = 'Cadera'; m.en('Cadera'); aro(m, p - Z*.006, Z, .030, .010, A4, 'Tela', n=12, n2=5)
    for i in range(4): m.pieza(f'Cola{i}', p, pa); pa = f'Cola{i}'; q = p + V(0, (.022, -.010, -.040, -.050)[i], (-.055, -.055, -.040, -.022)[i]); m.tubo([p + (p - q)*.12, mz(p, q, .5), q], [.0205 - .0030*i, .0190 - .003*i, .0170 - .003*i], [P2, P3], 'Pelo', n=8); p = q
    [m.mechon(p + V(.007*math.cos(g), .012, .007*math.sin(g)), uni(V(.35*math.cos(g), -1, .35*math.sin(g) - .15)), .100, .022, .014, Q3, R1 if k % 2 else R2, arriba=V(math.cos(g), 0, math.sin(g)), mat='Pelo') for k, g in enumerate(np.linspace(0, TAU, 7)[:-1])]; aro(m, p + Y*.016, uni(V(0, 1, .3)), .0165, .0065, S1, 'Metal', n=10, n2=5)

def tacha(m, p, n, r=.0125, h=.030, col=S1): m.gema(p, n, r*1.35, .004, S3, 'Metal', n=8); n = uni(n); S_, U_ = marco(n); an = lambda k, z: np.array([p + n*z + (S_*math.cos(a) + U_*math.sin(a))*r*k for a in (TAU*(j + .5)/7 for j in range(7))]); m.loft([an(1, .002), an(.62, h*.5), an(.04, h)], [S2, S0], 'Metal', (False, True), jit=.03)
def chaqueta(m):
    """Chaqueta de cuero sin mangas: abierta, con el cuello parado, tachas, parches y las mangas arrancadas."""
    AB = lambda f: float(np.interp(f, (0, .35, .75, 1), (30, 24, 26, 46))); F_ = [('y', y) for y in (.690, .735, .785, .835, .880)] + [('e', q) for q in (13, 25, 37, 49, 60)]; P = []
    for i, (k, q) in enumerate(F_): b = AB(i/(len(F_) - 1)); Q_ = [b + (360 - 2*b)*j/36 for j in range(37)]; P.append([tor(q, a, .013 + .004*math.sin(math.radians(a*5) + i)*(i < 5) + (.010 if i == 0 else 0)) if k == 'y' else tope(a, q, .013) for a in Q_])
    P = np.array(P); N = normales(P, (0, .82, 0)); pano(m, P, N, .012, cuero, 'Cuero', dorso=R2, borde=C3); m.chaqueta = P
    for j in (0, -1):                                                              # cierre de metal en los dos bordes
        q = [p + n*.010 for p, n in zip(P[:, j], N[:, j])]; m.tubo(q, [.0060]*len(q), C4, 'Cuero', n=5); t = uni(P[0, 1 if j == 0 else -2] - P[0, j]); cl = [q[0]] + [mz(q[i], q[i + 1], u) for i in range(6) for u in (.25, .5, .75, 1)]; [m.caja(c - t*.004, uni(V(0, 1, 0)), t, uni(np.cross(Y, t)), (.0032, .0075, .0045), S1, 'Metal', b=.2, jit=.02) for c in cl[::1]]
    m.tubo([p + n*.011 for p, n in zip(P[0], N[0])], [.0085]*37, C4, 'Cuero', n=5)                                                   # pretina
    # pecho peludo
    AZ = np.linspace(-52, 52, 17); malla(m, np.array([[tor(q, a, .001) for a in AZ] for q in (.700, .745, .800)] + [[tope(a, q, .001) for a in AZ] for q in (0, 14, 28, 42, 56)]), lambda c, n, u, v: pelo(c, n, .45), 'Pelo', ref=(0, .82, 0))
    for a, e, L, w in ((0, -14, .090, .034), (12, -10, .085, .030), (-12, -10, .085, .030), (0, 4, .100, .036), (13, 8, .095, .032), (-13, 8, .095, .032), (0, 22, .105, .038), (15, 26, .095, .034), (-15, 26, .095, .034), (6, 40, .095, .032), (-7, 40, .095, .032)): p = tope(a, e, -.008); m.mechon(p, uni(V(a*.03, -.95, .50)), L, w, .017, P1, P0, arriba=Z, dobla=(0, -.20, -.10), mat='Pelo')
    # cuello parado y solapas con tachas
    for s in (1, -1):
        G = np.array([[tope(s*a, e, .026 + .020*f) + V(s*.020*f, .016*f if a > 60 else -.026*f, (.006 if a < 60 else -.012)*f) for a, e in ((26 - 6*f, 10 + 4*f), (32, 28), (42, 42), (62, 52), (96, 55), (136, 54), (180, 52))] for f in (0, .5, 1)]); n = normales(G, (0, .82, 0)); pano(m, G, n, .011, cuero, 'Cuero', dorso=C3, borde=C1); m.tubo([p + q*.007 for p, q in zip(G[-1], n[-1])], [.0050]*7, C1, 'Cuero', n=5)
        for a, e in ((29, 19), (37, 33)): q = tope(s*a, e, .046); tacha(m, q, uni(q - V(0, .82, 0)), .0085, .013)
        for a, e in ((76, 26), (92, 28), (108, 27), (84, 38), (102, 39)): q = tope(s*a, e, .025); tacha(m, q, uni(q - V(0, .84, 0) + Y*.05))          # hombros con púas
        # sisa deshilachada donde arrancó la manga
        for k in range(12): g = TAU*k/12; c = V(s*.300, 1.000, -.015); o = Y*math.cos(g) + Z*math.sin(g); q = c + o*.098 - X*s*.010; m.mechon(q - o*.010, uni(X*s*.75 + o*.55 + V(0, 0, .3*math.sin(k*2.1))), .046, .024, .006, C2, C1, arriba=o, mat='Cuero', perfil=((0, 1), (.5, .8), (.9, .45), (1, .15)))
        aro(m, V(s*.298, 1.000, -.015), X, .098, .0125, C4, 'Cuero', n=20, n2=5)
        for j in range(3): g = .95 + .28*j; q = V(s*.296, 1.0, -.015) + (Y*math.cos(g) + Z*math.sin(g))*.112; m.caja(q, X, Y, Z, (.016, .0035, .0035), R0, 'Tela', b=.2)
    parches(m); correas(m); collar(m)

def _placa(c, n): n = uni(n); t = uni(np.cross(Y, n)); u = np.cross(n, t); return lambda x, y, h=0.0: np.asarray(c, float) + t*x + u*y + n*h
def parches(m):
    """Lo que lleva en la chaqueta: el logo de la banda, la caracola de su único fan y tres chapitas."""
    m.en('Pecho')
    q = tope(-42, -9, .027); E = _placa(q, rumbo(-40, 0)); ci = lambda r, h, y0=0.0: np.array([E(math.cos(a)*r, math.sin(a)*r + y0, h) for a in (TAU*(k + .5)/18 for k in range(18))])          # parche redondo: colmillos cruzados sobre rojo
    m.loft([ci(.056, -.012), ci(.056, .003), ci(.050, .0055)], H1, 'Tela', (False, False), jit=.03); m.loft([ci(.050, .0050), ci(.002, .0062)], [R2, R1], 'Tela', (False, True), jit=.04)
    for s in (1, -1): m.mechon(E(s*.026, -.022, .007), uni(E(-s*.35, 1, 0) - E(0, 0, 0)), .066, .0105, .005, H1, H0, arriba=E(0, 0, 1) - E(0, 0, 0), dobla=(E(-s*.55, 0, 0) - E(0, 0, 0)), mat='Tela')
    q = tope(42, -12, .027); E = _placa(q, rumbo(40, 0))          # la caracola, bordada torcida
    m.loft([np.array([E(x*k, y*k, h) for x, y in ((-.050, -.036), (.050, -.036), (.050, .036), (-.050, .036))]) for k, h in ((1, -.012), (1, .003), (.90, .005))], rgb('#8fb8a0'), 'Tela', (False, True), jit=.03); m.tubo([E(.008 + .022*(1 - k/20)*math.cos(k*.62), .004 + .022*(1 - k/20)*math.sin(k*.62), .008) for k in range(19)], [.0044]*18 + [.0015], M2, 'Tela', n=4, jit=0); m.tubo([E(-.038, -.020, .007), E(-.010, -.021, .007), E(.026, -.020, .007), E(.040, -.010, .007), E(.042, .010, .007)], [.002, .0055, .0060, .0055, .0040], P0, 'Tela', n=5, jit=0); [m.tubo([E(.041, .010, .007), E(.036 + .012*k, .026, .007)], [.0022, .0020], P0, 'Tela', n=4, jit=0) for k in (0, 1)]
    costura(m, [(E(x, y, .004), E(0, 0, 1) - E(0, 0, 0), E(1, 0, 0) - E(0, 0, 0)) for y in (-.0325, .0325) for x in (-.034, -.012, .012, .034)], .008, .0026, H0, 'Tela')
    for a, e, c, k in ((46, 12, O1, 0), (54, 20, rgb('#4fe3c4'), 1), (-50, 14, H0, 2)):
        q = tope(a, e, .026); n = uni(q - V(0, .86, 0)); disco(m, q, n, .0175, .005, c, 'Laca', n=14); E = _placa(q, n)
        if k == 0: m.gema(E(-.004, -.004, .006), n, .0050, .003, C4, 'Tinta', n=6); m.tubo([E(0, -.004, .006), E(0, .009, .006), E(.006, .006, .006)], [.0016]*3, C4, 'Tinta', n=4)
        elif k == 1: [m.gema(E(s*.0055, .003, .005), n, .0024, .002, C4, 'Tinta', n=5) for s in (1, -1)]; m.tubo([E(x, -.002 - .004*(1 - (x/.007)**2), .006) for x in (-.007, -.003, .003, .007)], [.0012]*4, C4, 'Tinta', n=4)
        else: escribe(m, lambda x, y: E(x, y, .0062), 'NO', .012, .0085, .0110, .0014, R2)

def correas(m):
    """Las correas del amplificador, por los hombros."""
    m.en('Pecho')
    for s in (1, -1): q = [tope(s*a, e, .034) for a, e in ((62, -20), (58, 0), (58, 22), (66, 42), (100, 56), (148, 52), (160, 34))]; banda(m, q, [uni(p - V(0, .84, 0)) for p in q], .0230, .0050, L1, 'Cuero'); p = q[1]; n = uni(p - V(0, .84, 0)); m.caja(p + n*.006, uni(np.cross(Y, n)), Y, n, (.029, .020, .004), O1, 'Oro', b=.3); m.caja(p + n*.009, uni(np.cross(Y, n)), Y, n, (.018, .011, .003), L2, 'Cuero', b=.3)

def collar(m):
    """Un cordón con púas de guitarra: una por cada concierto (van cuatro)."""
    pt = lambda a: tope(a, 34 - 26*math.cos(math.radians(a))**2, .024 if abs(a) < 30 else .030); An = np.linspace(-66, 66, 17); m.en('Pecho'); m.tubo([pt(a) for a in An], [.0042]*17, L2, 'Cuero', n=5)
    for k, (a, c) in enumerate(((-15, O1), (-5, R1), (5, rgb('#4fe3c4')), (15, H0))): p = pt(a) + Z*.004; m.pieza(f'Pua{k}', p, 'Pecho'); aro(m, p - Y*.006, Z, .0060, .0018, S1, 'Metal', n=8, n2=4); pua(m, p - Y*.032 + Z*.004, -Y, uni(V(a*.01, .1, 1)), 1.05, c, 'Laca')

# ------------------------------------------------------------------------------ brazos y manos
S_J, E_J, W_J = V(.300, 1.000, -.015), V(.415, .785, -.045), V(.478, .570, .052)
def brazos(m):
    m.brazo, m.mano = {}, {}
    for s, l in ((1, 'D'), (-1, 'I')):
        Ho, E0, W0 = esp(S_J, s), esp(E_J, s), esp(W_J, s); d = uni(E0 - Ho); d2 = uni(W0 - E0); m.brazo[l] = dict(S=Ho, E=E0, W=W0); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; eje = lambda A, D: (lambda c: c - A - D*float((c - A) @ D)); an = lambda A, B, t, w, h, a, b, n=16: np.array([mz(A, B, t) + a*math.cos(g)*w + b*math.sin(g)*h for g in (TAU*j/n for j in range(n))])
        m.pieza('Brazo' + l, Ho, 'Pecho'); sec = [(-.36, .040, .040), (-.24, .074, .072), (-.04, .096, .094), (.18, .100, .098), (.40, .092, .092), (.62, .080, .082), (.84, .070, .070), (1.03, .058, .058)]; malla(m, np.array([an(Ho, E0, t, w, h, o, f) for t, w, h in sec]), lambda c, n, u, v: pelo(c, n), 'Pelo', cv=True, ref=eje(Ho, d)); m.loft([ovalo(mz(Ho, E0, t), o, f, .056, .056, n=14) for t in (1.03, 1.045)], P3, 'Pelo')
        r_ = lambda t: float(np.interp(t, [q[0] for q in sec], [q[1] for q in sec]))
        for k in range(20): g = TAU*(k + .5*(k // 10))/10; t = .30 + .30*(k // 10); q = o*math.cos(g) + f*math.sin(g); m.mechon(mz(Ho, E0, t) + q*r_(t)*.90, uni(d + q*.42), .098, .036, .015, P3 if k % 3 else P2, P2 if k % 2 else P1, arriba=q, mat='Pelo')
        if s < 0: tatuaje(m, Ho, E0, o, f)
        m.pieza('Antebrazo' + l, E0, 'Brazo' + l); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; sec2 = [(-.18, .042, .042), (0, .062, .062), (.20, .076, .074), (.42, .075, .071), (.66, .062, .059), (.88, .052, .050), (1.04, .046, .045)]; r2 = lambda t: float(np.interp(t, [q[0] for q in sec2], [q[1] for q in sec2]))
        malla(m, np.array([an(E0, W0, t, w, h, o2, f2, 15) for t, w, h in sec2]), lambda c, n, u, v: pelo(c, n), 'Pelo', cv=True, ref=eje(E0, d2)); m.loft([ovalo(mz(E0, W0, t), o2, f2, .040, .040, n=12) for t in (-.185, -.18)], P3, 'Pelo')
        for k in range(10): g = TAU*(k + .5)/10; q = o2*math.cos(g) + f2*math.sin(g); t = .12 + .14*(k % 3); m.mechon(mz(E0, W0, t) + q*r2(t)*.90, uni(d2 + q*.40), .088, .032, .013, P3, P1 if k % 2 else P2, arriba=q, mat='Pelo')
        [m.mechon(E0 - f2*.044 + o2*x, uni(-d2*.2 - f2*.8 + d2*.9), .080, .030, .013, P4, P2, arriba=-f2, mat='Pelo') for x in (-.024, .022)]
        if s < 0:                                                                  # muñequera ancha con tres vueltas de púas
            m.tubo([mz(E0, W0, t) for t in (.60, .64, .92, .96)], [.066, .071, .062, .057], lambda u, k, c, n: C2 if n @ f2 > -.2 else C3, 'Cuero', n=16, arriba=f2); [aro(m, mz(E0, W0, t), d2, r2(t) + .010, .0045, C4, 'Cuero', n=16, n2=4, arriba=f2) for t in (.62, .94)]
            for j, t in enumerate((.70, .84)):
                for k in range(8): g = TAU*(k + .5*j)/8; q = o2*math.cos(g) + f2*math.sin(g); tacha(m, mz(E0, W0, t) + q*(.0695 - .010*j), q, .0100, .030)
        else:                                                                      # pañuelo rojo amarrado y pulseras
            m.tubo([mz(E0, W0, t) for t in (.62, .66, .78, .82)], [.062, .069, .066, .058], lambda u, k, c, n: R1 if ruido(c, 40, 2) < .62 else H0, 'Tela', n=14, arriba=f2, jit=.06); q = o2*.72 + f2*.70; p = mz(E0, W0, .72) + q*.068; m.gema(p, q, .016, .012, R2, 'Tela', n=8); m.pieza('Panuelo', p, 'AntebrazoD'); [m.mechon(p, uni(d2*1.0 + q*.5 + np.cross(d2, q)*x), .095, .022, .005, R1, R0, arriba=q, dobla=(0, -.3, 0), mat='Tela', perfil=((0, .4), (.5, .95), (.95, 1.0), (1, .5))) for x in (.30, -.35)]
            m.en('AntebrazoD'); [aro(m, mz(E0, W0, t), d2, .0530, g_, c, mt, n=16, n2=5, arriba=f2) for t, g_, c, mt in ((.90, .0055, S1, 'Metal'), (.955, .0055, C2, 'Cuero'), (1.0, .0050, O1, 'Oro'))]
        mano(m, l, s, W0, d2)

def tatuaje(m, Ho, E0, o, f):
    """Se afeitó un pedazo de brazo para tatuarse un corazón que dice FUSA."""
    d = uni(E0 - Ho); c0 = mz(Ho, E0, .34); g0 = .62; B = lambda x, y, h: c0 - d*y + (o*math.cos(x/.098 + g0) + f*math.sin(x/.098 + g0))*(.098 + h)*(1 - .10*max(0, -y/.06)); el = lambda k, h: np.array([B(math.cos(a)*.056*k, math.sin(a)*.056*k, h) for a in (TAU*(j + .5)/18 for j in range(18))])
    m.loft([el(1, -.004), el(1, .0075), el(.93, .0105), el(.02, .0115)], [J2, P0, P0], 'Pelo', (False, True), jit=.02); H = corazon_(); m.loft([np.array([B(-x*.00235*k, (y + 1.5)*.00235*k + .004, h) for x, y in H]) for k, h in ((1, .008), (1, .0135), (.86, .0145), (.02, .0150))], [R3, R1, R1], 'Tela', (False, True), jit=.03)
    m.tubo([B(x, -.006 + .004*math.cos(x*60), .0165) for x in np.linspace(-.050, .050, 9)], [.0115]*9, H0, 'Tela', n=5, aplana=.35, jit=0, arriba=o*.5 + f); escribe(m, lambda x, y: B(x, -.006 + y + .003, .0210), 'FUSA', .0135, .0120, .0190, .0017, Q3)

def mano(m, l, s, W0, f0):
    """Mano grande de cuatro dedos con pezuñas por uñas (pintadas de negro)."""
    p0 = uni(-X*s - f0*np.dot(-X*s, f0)); t0 = np.cross(f0, p0); t0 = t0 if t0[2] > 0 else -t0; at = lambda f, t, p=0.0: W0 + f0*f + t0*t + p0*p; m.pieza('Mano' + l, W0, 'Antebrazo' + l)
    m.loft([biselada(at(f, t), t0, -p0, w, h, .55) for f, t, w, h in ((-.022, 0, .042, .039), (.010, .001, .050, .040), (.046, .001, .060, .039), (.076, 0, .061, .034), (.094, 0, .050, .023))], lambda u, k, c, n: mz(J1, P1, .4) if float(n @ p0) > .4 else pelo(c, n), 'Pelo', jit=.05)
    [m.mechon(at(.004 + .018*(k % 2), x, -.034), uni(f0 - p0*.35), .060, .022, .010, P3, P1, arriba=-p0, mat='Pelo') for k, x in enumerate((-.030, -.010, .012, .032))]
    m.gema(at(.044, 0, .0375), p0, .022, .005, J2, 'Goma', n=8); D = []
    for i, (b, dr, La, Lb, r) in enumerate(((at(.018, .050, .008), uni(f0*.62 + t0*.78 + p0*.14), .042, .034, .0215), (at(.086, .040, 0), uni(f0 + t0*.15), .041, .034, .0218), (at(.093, 0, 0), uni(f0), .044, .037, .0225), (at(.085, -.040, 0), uni(f0 - t0*.17), .038, .032, .0208))):
        a, c = f'Dedo{l}{i}a', f'Dedo{l}{i}b'; lado = uni(np.cross(dr, p0)); m.pieza(a, b, 'Mano' + l); e = b + dr*La; g = e + dr*Lb; ne = lambda u, k, q, n: mz(J1, P1, .4) if float(n @ p0) > .55 else pelo(q, n, .10)
        m.loft([ovalo(b - dr*.014, lado, p0, r*.92, r*.92, n=9), ovalo(b + dr*La*.45, lado, p0, r, r, n=9), ovalo(e - dr*.002, lado, p0, r*.95, r*.95, n=9), ovalo(e + dr*.008, lado, p0, r*.66, r*.66, n=9)], ne, 'Pelo')
        if i == 2: aro(m, b + dr*La*.5, dr, r*1.02, .0055, S1 if s > 0 else O1, 'Metal' if s > 0 else 'Oro', n=12, n2=5, arriba=-p0); m.gema(b + dr*La*.5 - p0*r*1.15, -p0, .0110, .006, R1 if s > 0 else C3, 'Laca', n=8)
        m.pieza(c, e, a); m.loft([ovalo(e - dr*.009, lado, p0, r*.64, r*.64, n=9), ovalo(e + dr*.004, lado, p0, r*.96, r*.96, n=9), ovalo(e + dr*Lb*.45, lado, p0, r*.98, r*.96, n=9)], ne, 'Pelo', jit=.03); m.loft([ovalo(e + dr*Lb*.36, lado, p0, r*1.10, r*1.06, n=9), ovalo(e + dr*Lb*.75, lado, p0, r*1.08, r*1.02, n=9), ovalo(g, lado, p0, r*.86, r*.76, n=9), ovalo(g + dr*.012, lado, p0, r*.40, r*.34, n=9)], lambda u, k, q, n: mz(Q2, Q1, lim_(.3 + .6*float(n[1]))), 'Goma', jit=.03)
        ej = uni(np.cross(dr, p0)); ej = uni(np.cross(dr, uni(p0*.75 - t0*.55 + f0*.15))) if i == 0 else ej; D.append((a, c, ej, i, float(np.sign(np.dot(np.cross(ej, dr), p0)))))
    m.mano[l] = dict(f=f0, p=p0, t=t0, c=at(.062, 0, .031), dedos=D, s=s)

# ------------------------------------------------------------------------------ piernas: jeans rotos y bototos
H_J, K_J, A_J = V(.132, .505, -.004), V(.176, .310, .046), V(.180, .108, -.016); GPIE = 14.0
def piernas(m):
    m.pata = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        H, K, A = esp(H_J, s), esp(K_J, s), esp(A_J, s); m.pata[l] = dict(H=H, K=K, A=A); d = uni(K - H); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; eje = lambda A_, D: (lambda c: c - A_ - D*float((c - A_) @ D)); ar = lambda g, t: 1 + .035*math.sin(g*5 + t*9 + s) + .02*math.sin(g*9 - t*13)
        an = lambda A_, B_, t, w, a, b, o_, f_, n=18: np.array([mz(A_, B_, t) + (o_*math.cos(g)*w + f_*math.sin(g)*(a if math.sin(g) > 0 else b))*ar(g, t) for g in (TAU*j/n for j in range(n))])
        m.pieza('Muslo' + l, H, 'Cadera'); sec = [(-.30, .060, .062, .064), (-.12, .106, .110, .114), (.08, .124, .126, .130), (.32, .122, .124, .122), (.58, .108, .112, .106), (.84, .094, .098, .092), (1.06, .080, .082, .080)]; malla(m, np.array([an(H, K, t, w, a, b, o, f) for t, w, a, b in sec]), jean, 'Tela', cv=True, ref=eje(H, d), jit=.05); m.loft([ovalo(mz(H, K, t), o, f, .078, .080, n=14) for t in (1.055, 1.065)], A3, 'Tela')
        costura(m, [(mz(H, K, t) + o*(float(np.interp(t, [q[0] for q in sec], [q[1] for q in sec])) + .001), o, d) for t in np.linspace(.0, .95, 9)], .010, .0032, O2, 'Tela')
        # rotura en el muslo (derecha) y parche de púa (izquierda)
        if s > 0: rotura(m, lambda x, y: mz(H, K, .50) - d*y + (f*math.cos(x/.110) + o*math.sin(x/.110))*.1155, .046, .030)
        else: q = mz(H, K, .46) + uni(f*.8 + o*.6)*.118; n_ = uni(f*.8 + o*.6); m.caja(q, uni(np.cross(d, n_)), -d, n_, (.040, .040, .005), R2, 'Tela', b=.2); pua(m, q + n_*.006, d, n_, 1.25, H0, 'Tela'); costura(m, [(q + uni(np.cross(d, n_))*.035*x - d*.035*y + n_*.004, n_, e_) for x, y, e_ in ((-1, -.5, d), (-1, .5, d), (1, -.5, d), (1, .5, d), (-.5, 1, np.cross(d, n_)), (.5, 1, np.cross(d, n_)), (-.5, -1, np.cross(d, n_)), (.5, -1, np.cross(d, n_)))], .010, .0030, O1, 'Tela')
        m.pieza('Pierna' + l, K, 'Muslo' + l); d2 = uni(A - K); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; sec = [(-.20, .056, .056, .056), (-.05, .080, .080, .080), (.12, .087, .085, .089), (.32, .085, .080, .090), (.50, .080, .077, .084), (.62, .070, .068, .072)]; malla(m, np.array([an(K, A, t, w, a, b, o2, f2) for t, w, a, b in sec]), jean, 'Tela', cv=True, ref=eje(K, d2), jit=.05); m.loft([ovalo(mz(K, A, t), o2, f2, .056, .056, n=14) for t in (-.205, -.20)], A3, 'Tela')
        rotura(m, lambda x, y: K + f2*.004 - d2*y + (f2*math.cos(x/.080) + o2*math.sin(x/.080))*.0835, .056, .038)          # la rodilla al aire
        bototo(m, l, s, K, A, o2, f2)

def rotura(m, S, a, b):
    """Un hoyo en el jean: pelo adentro, hilachas blancas cruzadas y el borde deshilachado."""
    n = lambda x, y: uni(np.cross(S(x + .002, y) - S(x - .002, y), S(x, y + .002) - S(x, y - .002))); sg = 1 if n(0, 0) @ (S(0, 0) - S(0, 0)*V(.0, 1, .0)) >= 0 else 1
    N = n(0, 0); N = N if N[2] > 0 else -N; q = lambda x, y, h: S(x, y) + N*h; bo = lambda k, h: np.array([q(math.cos(g)*a*k*(1 + .10*math.sin(g*5)), math.sin(g)*b*k*(1 + .12*math.sin(g*7 + 1)), h) for g in (TAU*(j + .5)/16 for j in range(16))])
    m.loft([bo(1.0, .001), bo(.96, .0045), bo(.02, .0060)], lambda u, k, c, n_: pelo(c, n_, .15), 'Pelo', (False, True), jit=.05); [m.mechon(q(x*a, y*b + .010, .002), uni(V(x*.4, -1, 0) + N*.45), .034, .015, .007, P2, P1, arriba=N, mat='Pelo') for x, y in ((0, .4), (.5, .1), (-.5, .1), (.2, -.3), (-.3, -.4))]
    for y in (-.62, -.22, .20, .60): w = math.sqrt(1 - y*y)*a; m.tubo([q(x*w, y*b + .003*math.sin(x*4 + y*9), .012 + .003*math.sin(x*7 + y)) for x in (-1.05, -.4, .3, 1.05)], [.0026]*4, H0, 'Tela', n=4, jit=0)
    for j in range(14): g = TAU*j/14; c = q(math.cos(g)*a, math.sin(g)*b, .0045); o = uni(c - S(0, 0)); m.mechon(c - o*.004, uni(o*.8 + N*.6), .017, .0065, .0025, A0, H0, arriba=N, mat='Tela')

def bototo(m, l, s, K, A, o2, f2):
    """Bototo negro de caña alta, con punta de pezuña partida en dos, de acero."""
    a = math.radians(s*GPIE); F, La = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); at = lambda f, w, y: V(A[0], 0, A[2]) + F*f + La*w*s + Y*y; m.pata[l].update(F=F, La=La); cu = lambda u, k, c, n: cuero(c, n)
    pl = [(.44, .083, .080, .087), (.48, .088, .085, .092), (.66, .080, .080, .085), (.86, .074, .078, .080), (1.04, .078, .090, .080), (1.12, .078, .094, .078)]; m.loft([ovalo(mz(K, A, t), o2, f2, w, a_, b, n=16) for t, w, a_, b in pl], cu, 'Cuero', jit=.05); aro(m, mz(K, A, .47), uni(A - K), .0855, .0085, C1, 'Cuero', n=18, n2=5, arriba=f2)
    for k in range(3):                                                             # cordones rojos y ojales
        t = .56 + .15*k; c = mz(K, A, t); r_ = float(np.interp(t, [q[0] for q in pl], [q[2] for q in pl])) + .004; E = lambda g, h=0.0: c + (f2*math.cos(g) + o2*math.sin(g))*(r_ + h); m.tubo([E(-.42), E(0, .006), E(.42)], [.0052]*3, R1, 'Tela', n=5); [m.gema(E(g, .002), uni(E(g, .1) - E(g)), .0070, .004, S1, 'Metal', n=7) for g in (-.46, .46)]
    c = mz(K, A, .52); q = c + f2*.092; [m.tubo([q, q + o2*x*.026 + Y*.010 + f2*.012, q + o2*x*.032 - Y*.014 + f2*.014, q], [.0046]*4, R1, 'Tela', n=4) for x in (1, -1)]; [m.tubo([q, q + o2*x*.016 - Y*.036 + f2*.010], [.0046, .0036], R1, 'Tela', n=4) for x in (1, -1)]          # el lazo
    b = mz(K, A, .84); m.tubo([b + (o2*math.cos(g) + f2*math.sin(g))*(.081 + .004*math.sin(g)) for g in np.linspace(0, TAU, 17)], [.0105]*17, C4, 'Cuero', n=5, tapas=(False, False), aplana=.7); q = b + uni(o2 + f2*.35)*.092; n_ = uni(o2 + f2*.35); m.caja(q, uni(np.cross(Y, n_)), Y, n_, (.019, .017, .005), S1, 'Metal', b=.3); m.caja(q + n_*.004, uni(np.cross(Y, n_)), Y, n_, (.011, .009, .003), C4, 'Cuero', b=.2)
    m.pieza('Pie' + l, A, 'Pierna' + l); m.loft([ovalo(at(f, 0, y), La, Y, w, h1, h2, n=14, p=2.6) for f, y, w, h1, h2 in ((-.086, .062, .030, .032, .030), (-.074, .070, .057, .054, .044), (-.028, .078, .069, .066, .048), (.024, .074, .073, .062, .044), (.070, .066, .076, .046, .038), (.110, .060, .076, .034, .034))], cu, 'Cuero', jit=.04)
    an = lambda f: float(np.interp(f, (-.100, -.078, -.02, .04, .10, .15, .196, .222), (.016, .058, .068, .068, .080, .083, .068, .024)))
    def su(y, k, f0, f1): t = np.linspace(0, 1, 8); R_ = [(f0 + (f1 - f0)*q, an(f0 + (f1 - f0)*q)) for q in t]; return np.array([at(f, w*k, y) for f, w in R_ + [(f, -w) for f, w in R_[::-1]]])
    m.loft([su(.004, .94, -.100, .104), su(.010, 1.0, -.100, .106), su(.034, 1.03, -.100, .106), su(.040, .98, -.098, .104)], lambda u, k, c, n: B2 if n[1] < -.5 or u > .25 else B1, 'Goma', jit=.05); [m.caja(at(f, w, .006), La, Y, F, (.024, .006, .009), B1, 'Goma', b=.2) for f in (-.072, -.044, -.016) for w in (.028, -.028)]
    for i, f in enumerate((.034, .064)): y = .134 - .022*i; m.tubo([at(f, .040, y - .024), at(f + .005, 0, y), at(f, -.040, y - .024)], [.0048]*3, R1, 'Tela', n=4)
    b = at(.102, 0, .040); m.pieza('Punta' + l, b, 'Pie' + l); m.loft([ovalo(at(f, 0, y), La, Y, w, h1, h2, n=14, p=2.6) for f, y, w, h1, h2 in ((.094, .058, .074, .032, .032), (.114, .058, .079, .035, .033), (.134, .057, .078, .035, .031))], cu, 'Cuero', jit=.05)
    for x in (1, -1): m.loft([ovalo(at(f, x*w0, y), La, Y, w, h1, h2, n=12, p=2.5) for f, y, w0, w, h1, h2 in ((.120, .056, .040, .0395, .040, .030), (.150, .055, .041, .0400, .041, .029), (.184, .050, .038, .0350, .034, .025), (.212, .043, .030, .0220, .022, .018), (.224, .038, .024, .0080, .009, .008))], lambda u, k, c, n: mz(S3, S0, lim_(.35 + .65*float(n[1]))), 'Metal', jit=.04)          # la pezuña de acero
    m.loft([su(.004, .94, .102, .212), su(.010, 1.0, .100, .222), su(.030, 1.03, .100, .222), su(.036, .98, .102, .214)], lambda u, k, c, n: B2 if n[1] < -.5 or u > .25 else B1, 'Goma', jit=.05); [m.caja(at(f, w, .006), La, Y, F, (.028, .006, .009), B1, 'Goma', b=.2) for f in (.122, .150, .178) for w in (.033, -.033)]

# ------------------------------------------------------------------------------ Tronadora, la guitarra-hacha
def _cv(P, u): return curva([(k/(len(P) - 1), np.asarray(p, float)) for k, p in enumerate(P)], u)
HOJA_A = ([(.070, -.375), (.205, -.330), (.318, -.205), (.362, -.030), (.352, .135), (.305, .270), (.225, .365)], [(.066, -.365), (.108, -.235), (.140, -.110), (.158, .010), (.178, .110), (.206, .215), (.223, .358)])          # filo y lomo de la hoja grande, de abajo a la punta
HOJA_B = ([(-.060, -.330), (-.170, -.270), (-.250, -.145), (-.272, .000), (-.252, .125), (-.198, .228)], [(-.058, -.320), (-.092, -.200), (-.118, -.080), (-.134, .020), (-.152, .115), (-.196, .222)])
def hoja(m, H, t, n=22, col=None):
    """Una hoja con forma de colmillo: gruesa en el lomo, con bisel y filo."""
    secs = []
    for u in np.linspace(0, 1, n): f, l = _cv(H[0], u), _cv(H[1], u); q = lambda w, z: V(*(l + (f - l)*w), z); e = t*(.25 + .75*math.sin(math.pi*min(1, max(0, u)))**.5); secs.append(np.array([q(0, e), q(.62, e), q(1, 0), q(.62, -e), q(0, -e)]))
    m.loft(secs, lambda u, k, c, nn: (mz(S2, S1, ruido(c, 26, 3)) if k in (0, 3) else (S0 if k in (1, 2) else S3)), 'Metal', jit=.05)
def placa(m, F, z0, z1, col, mat, canto=None, bisel=.93):
    """Pieza plana de contorno estrellado respecto del centro."""
    P = [np.asarray(p, float) for p in F]; c = sum(P)/len(P); an = lambda k, z: np.array([V(*(c + (p - c)*k), z) for p in P]); m.loft([an(.985, z0), an(1.0, z0 + (z1 - z0)*.25), an(1.0, z0 + (z1 - z0)*.72), an(bisel, z1)], canto if canto is not None else col, mat, (False, False), jit=.03); f = an(bisel, z1); d = an(.985, z0); sg = 1 if z1 > z0 else -1
    for i in range(len(P)):
        for Q_, z, s_ in ((f, z1, sg), (d, z0, -sg)):
            a, b, o = Q_[i], Q_[(i + 1) % len(P)], V(*c, z)
            for k0, k1 in ((0, .5), (.5, 1)):
                q = [mz(o, a, k1), mz(o, b, k1)] + ([mz(o, b, k0), mz(o, a, k0)] if k0 else [o]); q = np.array(q); nn = uni(np.cross(q[1] - q[0], q[2] - q[0])); q, nn = (q, nn) if nn[2]*s_ > 0 else (q[::-1], -nn); cc = col(q.mean(0), nn, (k0 + k1)/2, 0) if callable(col) else col; m.cara(q, nn, np.clip(cc*(1 + m.az.uniform(-.03, .03)), 0, 1), mat)
CAJA = [(0, .235), (.060, .215), (.128, .170), (.168, .085), (.160, -.030), (.142, -.140), (.105, -.250), (.040, -.312), (-.030, -.305), (-.088, -.235), (-.118, -.120), (-.134, -.010), (-.146, .080), (-.118, .160), (-.055, .210)]
CUERDAS = (-.0195, -.0065, .0065, .0195)
def guitarra(m):
    """Origen = el centro de la caja; el mástil va hacia +y, las cuerdas miran a +z y la hoja grande sale hacia +x."""
    m.pieza('Arma', V(0, 0, 0), 'Jabali', .002); P = lambda x, y, z: V(x, y, z); hoja(m, HOJA_A, .0135); hoja(m, HOJA_B, .0125, 18)
    rojo = lambda c, n, u, v: mz(mz(R0, R1, lim_(u*2.2)), R3, lim_((u - .55)*2.0)); placa(m, CAJA, -.024, .026, rojo, 'Laca', canto=C3)
    for H, s in ((HOJA_A, 1), (HOJA_B, -1)):                                       # remaches que amarran las hojas a la caja
        for u in (.24, .44, .62): l = _cv(H[1], u); [m.gema(P(l[0] - s*.016, l[1], z), Z*np.sign(z), .0105, .006, O1, 'Oro', n=7) for z in (.0275, -.0255)]
    # el nombre, pintado en la hoja grande, y las rayas de cada concierto por detrás
    def en_hoja(z): 
        def f(x, y): u = .515 + x/.72; l, k = _cv(HOJA_A[1], u), _cv(HOJA_A[0], u); d = uni(np.append(_cv(HOJA_A[1], u + .02) - _cv(HOJA_A[1], u - .02), 0)); c = V(*(l + (k - l)*.36), z); return c + V(-d[1], d[0], 0)*y
        return f
    escribe(m, en_hoja(.0145), 'TRONADORA', .042, .031, .0415, .0044, R2); [m.tubo([P(.250 + .016*k, -.055, -.0145), P(.254 + .016*k, .005, -.0150)], [.0026]*2, S4, 'Tinta', n=4, jit=0) for k in range(4)]
    # golpeador, pastillas, puente, perillas
    placa(m, [(.030, .165), (.098, .120), (.120, .030), (.112, -.075), (.082, -.165), (.040, -.120), (.030, .020)], .024, .0300, C3, 'Laca', bisel=.95)
    for y in (.085, -.035): m.caja(P(0, y, .030), X, Y, Z, (.040, .0165, .0075), C4, 'Goma', b=.3); [m.gema(P(x, y, .0372), Z, .0050, .003, S1, 'Metal', n=6) for x in CUERDAS]
    m.caja(P(0, -.150, .030), X, Y, Z, (.046, .017, .0085), S2, 'Metal', b=.3); m.caja(P(0, -.205, .030), X, Y, Z, (.038, .010, .010), S1, 'Metal', b=.4); [m.caja(P(x, -.150, .0385), X, Y, Z, (.0050, .013, .0040), S0, 'Metal', b=.2) for x in CUERDAS]; m.tubo([P(.036, -.160, .036), P(.060, -.140, .056), P(.075, -.070, .060), P(.066, -.020, .056)], [.0042, .0042, .0040, .0040], S1, 'Metal', n=6); m.gema(P(.066, -.016, .056), Y, .0080, .011, H0, 'Goma', n=8)
    for x, y, c in ((.094, -.055, O1), (.090, -.110, O1), (.073, -.160, R1)): m.tubo([P(x, y, .029), P(x, y, .042), P(x, y, .046)], [.0145, .0135, .0100], c, 'Oro' if c is O1 else 'Laca', n=10); m.caja(P(x, y + .008, .0462), X, Y, Z, (.0016, .0050, .0010), H0, 'Tela', b=.1)
    m.tubo([P(-.055, -.262, .010), P(-.070, -.292, .010)], [.0125, .0125], S1, 'Metal', n=9)          # el enchufe del cable
    # mástil, trastes y la cabeza con forma de pezuña
    m.loft([ovalo(P(0, y, .010), X, -Z, w, d, .006, n=12, p=2.3) for y, w, d in ((.150, .034, .022), (.235, .0325, .024), (.420, .0300, .022), (.595, .0280, .021), (.640, .0290, .020))], lambda u, k, c, n: M1 if ruido(c*np.array([3, .5, 3]), 26, 2) > .45 else M0, 'Laca', jit=.04); m.loft([biselada(P(0, y, .0195), X, Z, w, .0060, .3) for y, w in ((.105, .0345), (.420, .0305), (.632, .0285))], [M2, L2], 'Laca')
    for k in range(13): y = .632 - .632*.86*(1 - 2**(-(k + 1)/9.0)); m.caja(P(0, y, .0262), X, Y, Z, (.0310, .0016, .0016), S0, 'Metal', b=.2, jit=.01)
    for y in (.560, .478, .405, .340, .285): [m.mechon(P(0, y - .014, .0258), uni(V(s*.35, 1, 0)), .030, .0052, .0014, H0, H0, arriba=Z, dobla=(-s*.4, .2, 0), mat='Brillo' if False else 'Tela') for s in (1, -1)]          # marcas: colmillitos
    placa(m, [(0, .632), (.034, .640), (.052, .690), (.064, .760), (.050, .812), (.022, .800), (0, .772), (-.022, .800), (-.050, .812), (-.064, .760), (-.052, .690), (-.034, .640)], -.004, .022, C3, 'Laca', canto=C4); m.caja(P(0, .637, .0265), X, Y, Z, (.030, .005, .0045), H0, 'Goma', b=.3); pua(m, P(0, .735, .0245), -Y, Z, 1.15, R1, 'Laca')
    for s, y in ((1, .685), (1, .745), (-1, .685), (-1, .745)): m.tubo([P(s*.045, y, .008), P(s*.082, y, .008)], [.0052, .0052], S2, 'Metal', n=6); m.caja(P(s*.094, y, .008), X, Y, Z, (.012, .0145, .0055), S1, 'Metal', b=.5); m.tubo([P(s*.036, y, .020), P(s*.036, y, .032)], [.0085, .0060], S0, 'Metal', n=8)
    for i, x in enumerate(CUERDAS): m.tubo([P(x, -.158, .0430), P(x, .637, .0318), P((1 if x > 0 else -1)*.034, (.745, .685, .685, .745)[i], .028)], [.0019 - .0002*i]*3, S0 if i % 2 else O0, 'Metal', n=4, jit=0)
    m.arma = dict(jack=V(-.072, -.300, .010), pala=V(0, .78, .01), filo=V(.352, -.03, 0), punta=V(.225, .365, 0), abajo=V(.07, -.375, 0), rasgueo=V(0, .020, .045), traste=V(0, .440, .012))

# ------------------------------------------------------------------------------ el amplificador
AW, AH, AD = .232, .212, .088
def ampli(m):
    """Origen = el centro de la caja; los parlantes miran a +z. En la espalda va dado vuelta: el que le habla de atrás se despeina."""
    o = V(0, 0, 0); m.pieza('Ampli', o, 'Jabali', .002); P = lambda x, y, z: V(x, y, z); tol = lambda u, k, c, n: C2 if ruido(c, 70, 3) > .42 else C3
    m.loft([biselada(P(0, 0, z), X, Y, w, h, .16) for z, w, h in ((-AD, AW*.96, AH*.96), (-AD*.82, AW, AH), (AD*.80, AW, AH), (AD, AW*.975, AH*.975))], tol, 'Cuero', jit=.05); m.caja(P(0, -.040, AD - .002), X, Y, Z, (AW*.90, AH*.70, .006), rgb('#4a4350'), 'Tela', b=.1); [m.caja(P(x, -.040, AD + .0045), X, Y, Z, (.0014, AH*.68, .0010), rgb('#5f576a'), 'Tela', b=.1, jit=.02) for x in np.linspace(-AW*.84, AW*.84, 25)]
    f = [P(x*AW*.91, -.040 + y*AH*.71, AD + .004) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; [m.tubo([a, b], [.0062]*2, R2, 'Goma', n=5) for a, b in zip(f, f[1:])]
    for sx in (1, -1):
        for sy in (1, -1): [m.caja(P(sx*(AW - .018), sy*(AH - .018), sz*(AD - .016)), X, Y, Z, (.024, .024, .022), O1 if sz > 0 else O2, 'Oro', b=.35) for sz in (1, -1)]
        m.tubo([P(sx*(AW - .05), -AH, 0), P(sx*(AW - .05), -AH - .020, 0)], [.024, .020], B2, 'Goma', n=8)
    m.tubo([P(-.085, AH, 0), P(-.075, AH + .036, 0), P(.075, AH + .036, 0), P(.085, AH, 0)], [.0110, .0125, .0125, .0110], L1, 'Cuero', n=7); [m.gema(P(s*.085, AH + .004, 0), Y, .016, .010, O1, 'Oro', n=8) for s in (1, -1)]
    # tablero: la chapa con el nombre de la banda, la perilla y la luz
    y0 = .158; m.caja(P(0, y0, AD + .001), X, Y, Z, (AW*.93, .038, .005), S3, 'Metal', b=.15); m.caja(P(-.052, y0, AD + .006), X, Y, Z, (.148, .0285, .004), C4, 'Laca', b=.2); escribe(m, lambda x, y: P(-.052 + x, y0 + y, AD + .0115), 'BARRO PESADO', .034, .0185, .0232, .0030, O1, 'Oro')
    c = P(.155, y0, AD + .006)
    for k in range(8): a = math.radians(215 - 250*k/7); u = V(math.cos(a), math.sin(a), 0); m.caja(c + u*.0285, u, uni(np.cross(Z, u)), Z, (.0045, .0020, .0014), (rgb('#8be36a'), rgb('#8be36a'), O1, O1, rgb('#ff9a3c'), rgb('#ff9a3c'), R1, R1)[k], 'Tinta' if False else 'Tela', b=.1)
    m.gema(P(.205, y0 + .016, AD + .007), Z, .0085, .007, BLANCO, 'FxRojo', n=8); m.gema(P(.205, y0 - .014, AD + .006), Z, .0095, .004, S1, 'Metal', n=8); escribe(m, lambda x, y: P(.186 + x, y0 - .031 + y, AD + .0072), 'VECINOS', .0085, .0056, .0073, .0010, H0)
    # costados: la lista de la gira, tachada, y la cinta con que lo arreglaron
    q = lambda x, y, h=0.0: P(AW + .003 + h, y, -x); m.loft([np.array([q(x*k, y*k + .010, h) for x, y in ((-.062, -.120), (.062, -.120), (.062, .120), (.040, .126), (-.062, .118))]) for k, h in ((1, 0), (1, .003), (.98, .005))], H0, 'Tela', (False, True), jit=.02); escribe(m, lambda x, y: q(x, .100 + y, .0065), 'GIRA', .026, .017, .024, .0026, R2)
    for k in range(5):
        y = .066 - .036*k; m.tubo([q(-.046 + .092*u, y + .0035*math.sin(u*23 + k*2), .0065) for u in np.linspace(0, .92 - .12*(k % 3), 12)], [.0022]*12, S4, 'Tinta', n=4, jit=0)
        if k < 4: m.tubo([q(.052, y - .010, .0085), q(-.052, y + .012, .0085)], [.0030]*2, R1, 'Tinta', n=4, jit=0)
    q = lambda x, y, h=0.0: P(-AW - .003 - h, y, x); [m.loft([np.array([q(x*math.cos(g) - y*math.sin(g) + .01, x*math.sin(g) + y*math.cos(g) - .02, h) for x, y in ((-.078, -.018), (.078, -.018), (.082, .018), (-.080, .016))]) for h in (0, .003)], S1, 'Tela', (False, True), jit=.04) for g in (.7, -.6)]
    for i, s in enumerate((-1, 1)):                                                # los dos conos, que saltan con la música
        c = P(s*.108, -.040, AD + .004); aro(m, c + Z*.004, Z, .0925, .0095, S3, 'Metal', n=26, n2=5); [m.gema(c + V(math.cos(a), math.sin(a), 0)*.0925 + Z*.012, Z, .0060, .003, S1, 'Metal', n=6) for a in (TAU*(j + .5)/6 for j in range(6))]
        m.pieza(f'Cono{i}', c, 'Ampli'); an = lambda r, z: np.array([c + V(math.cos(a)*r, math.sin(a)*r, z) for a in (TAU*(j + .5)/22 for j in range(22))]); m.loft([an(.086, .002), an(.080, .0125), an(.072, .006), an(.034, -.010), an(.032, -.010)], [C1, C1, C3, C4], 'Goma', (False, False), jit=.03); m.gema(c - Z*.011, Z, .035, .022, S2 if i else R1, 'Laca', n=14)
    p = P(.155, y0, AD + .006); m.pieza('Perilla', p, 'Ampli'); m.tubo([p, p + Z*.014, p + Z*.018], [.0200, .0185, .0140], C4, 'Goma', n=12); m.caja(p + V(0, .010, .0185), X, Y, Z, (.0022, .0085, .0014), R0, 'Laca', b=.1)          # apunta arriba; gira con z
    N_ = 10; m.ncable = N_
    for k in range(N_):                                                            # el cable rizado: tramos de largo 1 que extra() estira entre el amplificador y la guitarra
        m.pieza(f'Cable{k}', o, 'Jabali', .002); v = 3; m.tubo([V(.0150*math.cos(TAU*v*u), .0150*math.sin(TAU*v*u), u*1.02 - .01) for u in np.linspace(0, 1, 8*v + 1)], [.0052]*(8*v + 1), C1 if k % 2 else C2, 'Goma', n=4, jit=.02)

# ------------------------------------------------------------------------------ Fusa, la pulga baterista
def fusa(m):
    """Se modela parada, con los pies en y = 0. Mide un puño y lleva la misma cresta que él."""
    m.pieza('Fusa', V(0, 0, 0), 'Jabali'); cu = lambda u, k, c, n: U0 if n[2] > .55 else (U1 if int(c[1]*150) % 2 else mz(U1, U2, .35))
    for s in (1, -1):                                                              # patas de saltar, con zapatillas
        m.tubo([V(s*.020, .030, -.004), V(s*.050, .046, .010), V(s*.044, .018, -.016), V(s*.040, .006, .002)], [.0110, .0085, .0060, .0050], U1, 'Goma', n=6); m.loft([ovalo(V(s*.041, .008, z), X, Y, w, h, .007, n=9, p=2.6) for z, w, h in ((-.012, .007, .007), (-.004, .0105, .010), (.012, .0115, .008), (.024, .007, .005))], lambda u, k, c, n: R1 if n[1] > -.4 else H0, 'Goma')
    m.pieza('FuCuerpo', V(0, .032, 0), 'Fusa'); m.loft([ovalo(V(0, y, z), X, Z, w, f, b, n=14, p=2.2) for y, z, w, f, b in ((.018, -.012, .010, .008, .014), (.026, -.008, .024, .020, .030), (.042, -.004, .031, .027, .036), (.058, .000, .029, .025, .031), (.072, .004, .021, .018, .021))], cu, 'Goma', jit=.05); [aro(m, V(0, y, z), Y, w, .0022, U2, 'Goma', n=16, n2=4, r2=d) for y, z, w, d in ((.034, -.007, .0290, .0300), (.050, -.002, .0310, .0310), (.064, .002, .0265, .0250))]
    m.pieza('FuCabeza', V(0, .074, .004), 'FuCuerpo'); c = V(0, .094, .010); bola(m, c, (.0325, .0285, .0300), lambda u, k, q, n: U0 if n[1] > -.2 else P0, 'Goma', n=14, filas=(-.95, -.72, -.3, .2, .65, .93)); m.tubo([c + V(0, -.015, .026), c + V(0, -.024, .036)], [.0050, .0022], U2, 'Goma', n=6)
    [m.mechon(c + V(0, .024 - abs(z)*.25, z), uni(V(0, 1, z*22)), .040, .0085, .0100, R2, R0, arriba=Z, mat='Goma') for z in (.012, 0, -.012, -.022)]
    for s, l in ((1, 'D'), (-1, 'I')):
        e = c + V(s*.0150, .0060, .0235); d = uni(V(s*.35, .10, 1)); m.pieza('FuOjo' + l, e, 'FuCabeza'); m.gema(e, d, .0135, .0055, ESCL, 'Ojo', n=12); m.gema(e + d*.0050 - X*s*.0015, d, .0072, .0022, NEGRO, 'Tinta', n=10); m.gema(e + d*.0072 + V(-.0022, .0026, 0), d, .0024, .0012, BLANCO, 'Brillo', n=6)
        m.pieza('FuFeliz' + l, e, 'FuCabeza', .002); S_ = np.cross(Y, d); m.gema(e, d, .0135, .0055, U0, 'Goma', n=12); m.tubo([e + d*.0066 + S_*x*.0092 + Y*(.0056*math.cos(x*1.4) - .002) for x in (-1, -.5, 0, .5, 1)], [.0012, .0022, .0024, .0022, .0012], NEGRO, 'Tinta', n=4)
        m.pieza('FuCeja' + l, e + Y*.012, 'FuCabeza'); m.tubo([e + V(-s*.010, .0135, .004), e + V(s*.010, .0165, .003)], [.0028, .0024], U2, 'Tinta', n=5)
        a0 = c + V(s*.014, .020, .012); m.pieza('FuAnt' + l, a0, 'FuCabeza'); m.tubo([a0, a0 + V(s*.014, .016, .010), a0 + V(s*.030, .024, .014)], [.0022, .0018, .0014], U2, 'Goma', n=4); m.gema(a0 + V(s*.031, .025, .014), Y, .0046, .0046, U0, 'Goma', n=7)
        p = V(s*.026, .062, .010); m.pieza('FuBrazo' + l, p, 'FuCuerpo'); q = p + V(s*.016, -.012, .010); w = q + V(-s*.006, .000, .020); m.tubo([p, q, w], [.0056, .0046, .0050], U1, 'Goma', n=6); m.gema(w, Z, .0072, .006, U0, 'Goma', n=7); m.tubo([w + V(s*.006, -.004, -.014), w + V(-s*.008, .010, .052)], [.0030, .0026], M0, 'Tela', n=5); m.gema(w + V(-s*.0085, .0105, .054), uni(V(-s*.15, .2, 1)), .0058, .0075, R1, 'Goma', n=7)          # las baquetas son fósforos
    m.tubo([c + V(x, -.0110 - .004*(1 - (x/.009)**2), .0275 - abs(x)*.25) for x in (-.009, -.0045, 0, .0045, .009)], [.0010, .0018, .0019, .0018, .0010], NEGRO, 'Tinta', n=4)
FK = 1.32          # cuánto se agranda
def bateria(m):
    """Su batería vive en la frente: una tapa de botella, un dedal y una moneda de platillo."""
    b = cara_(0, 60, .000); m.pieza('Bateria', b, 'Cabeza'); m.bat = b; c = b + V(0, .032, .020); ci = lambda r, z, w=0.0: np.array([c + V(math.cos(a)*r*(1 + w*(j % 2)), math.sin(a)*r*(1 + w*(j % 2)), z) for j, a in enumerate(TAU*(j + .5)/24 for j in range(24))])
    m.loft([ci(.040, -.020, .07), ci(.040, .010, .07), ci(.036, .018), ci(.033, .020)], lambda u, k, p, n: R1 if k % 2 else R2, 'Metal', (True, False)); m.loft([ci(.033, .019), ci(.002, .021)], [H1, H0], 'Tela', (False, True)); escribe(m, lambda x, y: c + V(x, y, .0235), 'F', .032, .024, .03, .0034, R2)
    d = b + V(-.056, .030, -.004); aa = lambda r, y: np.array([d + V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/16 for j in range(16))]); m.loft([aa(.019, -.030), aa(.023, .004), aa(.0245, .008), aa(.0225, .010)], [S2, S0], 'Metal', (True, False)); m.loft([aa(.0225, .009), aa(.002, .010)], H0, 'Tela', (False, True)); [m.gema(d + V(math.cos(a)*.0215, -.004 - .010*(j % 2), math.sin(a)*.0215), V(math.cos(a), 0, math.sin(a)), .0028, .001, S3, 'Metal', n=5) for j, a in enumerate(TAU*(j + .5)/12 for j in range(12))]
    e = b + V(.060, .060, -.006); m.tubo([e + V(0, -.075, 0), e + V(0, .006, 0)], [.0034, .0028], S2, 'Metal', n=5); m.pieza('Platillo', e, 'Bateria'); platillo(m, e, .036)
def platillo(m, c, r): aa = lambda k, y: np.array([c + V(math.cos(a)*r*k, y*r, math.sin(a)*r*k) for a in (TAU*(j + .5)/20 for j in range(20))]); m.loft([aa(1, -.10), aa(.97, -.06), aa(.62, .02), aa(.30, .06), aa(.24, .16), aa(.02, .20)], [O2, O1, O0, O1], 'Oro', (True, True), jit=.05)

# ------------------------------------------------------------------------------ cosas que saca en las esperas
def utileria(m):
    R_ = 'Jabali'; o = V(0, 0, 0); guitarra(m); ampli(m); fusa(m); from raton_ladron import escalar; escalar(m, [n for n in m.orden if n.startswith('Fu') and n != 'Fusa'] + ['Fusa'], o, FK)
    # el micrófono: un hongo del pantano en una rama
    m.pieza('Micro', o, R_, .002); m.tubo([V(0, .03, 0), V(.006, .40, 0), V(-.004, .75, 0), V(0, 1.045, 0)], [.0165, .0140, .0130, .0125], [M2, M1], 'Tela', n=7); [m.tubo([V(0, .10, 0), V(math.cos(a)*.10, .05, math.sin(a)*.10), V(math.cos(a)*.20, .008, math.sin(a)*.20)], [.014, .012, .008], M2, 'Tela', n=6) for a in (.5, 2.6, 4.7)]; aro(m, V(0, .78, 0), Y, .017, .006, S1, 'Metal', n=10, n2=5); d = uni(V(0, .55, -1)); c = V(0, 1.045, 0); m.tubo([c - d*.02, c + d*.075], [.0190, .0260], H1, 'Tela', n=9); q = c + d*.080; S_, U_ = marco(d); an = lambda r, z: np.array([q + d*z + (S_*math.cos(a) + U_*math.sin(a))*r for a in (TAU*(j + .5)/16 for j in range(16))]); m.loft([an(.024, -.012), an(.082, -.020), an(.090, -.004), an(.080, .020), an(.050, .040), an(.004, .048)], lambda u, k, p, n: H2 if u < .2 else R1, 'Tela', (True, True)); [m.gema(q + uni(d*z + (S_*math.cos(a) + U_*math.sin(a))*r)*V(1, 1, 1)*(.078 if r > .5 else .046), uni(d*z*1.4 + (S_*math.cos(a) + U_*math.sin(a))*r), .0165, .006, H0, 'Tela', n=8) for a, r, z in ((.3, .8, .5), (1.6, .75, .55), (2.9, .85, .45), (4.2, .7, .6), (5.3, .85, .4), (.9, .25, 1))]
    # la carta del fan
    m.pieza('Carta', o, R_, .002); G = np.array([[V(x*.085, y*.110, .010*math.cos(x*1.5) - .014*abs(y)) for x in np.linspace(-1, 1, 5)] for y in np.linspace(-1, 1, 7)]); pano(m, G, np.broadcast_to(Z, G.shape), .003, H0, dorso=H1, borde=H2); [m.tubo([V(-.060 + .115*u, .070 - .026*k + .0030*math.sin(u*25 + k), .0120 - .014*abs(.070 - .026*k)/.110 + .004) for u in np.linspace(0, 1 - .16*(k % 2), 13)], [.0020]*13, A3, 'Tinta', n=4, jit=0) for k in range(4)]
    H = corazon_(); m.loft([np.array([V(.040 + x*.0014*k, -.062 + y*.0014*k, h) for x, y in H]) for k, h in ((1, .003), (1, .0075), (.05, .0090))], [R1, R0], 'Tela', (False, True), jit=.02); m.tubo([V(-.034 + .015*(1 - k/16)*math.cos(k*.62), -.056 + .015*(1 - k/16)*math.sin(k*.62), .0080) for k in range(15)], [.0026]*14 + [.001], M1, 'Tinta', n=4, jit=0); m.tubo([V(-.060, -.076, .0070), V(-.030, -.076, .0072), V(-.010, -.072, .0072), V(-.008, -.058, .0072)], [.0030]*4, M0, 'Tinta', n=4, jit=0)
    m.pieza('Sobre', o, R_, .002); m.caja(o, X, Y, Z, (.078, .052, .004), H1, 'Tela', b=.1); m.tubo([V(-.074, .048, .005), V(0, -.006, .006), V(.074, .048, .005)], [.0022]*3, H2, 'Tela', n=4); m.loft([np.array([V(x*.0011*k, -.004 + y*.0011*k, h) for x, y in H]) for k, h in ((1, .003), (1, .0080), (.05, .0095))], [R2, R1], 'Laca', (False, True), jit=.02)
    # peine, espejo y el tarro de «GEL» (es barro)
    m.pieza('Peine', o, R_, .002); m.caja(V(0, 0, 0), X, Y, Z, (.075, .012, .006), R1, 'Goma', b=.3); [m.caja(V(x, -.026, 0), X, Y, Z, (.0022, .018, .0035), R2, 'Goma', b=.2) for x in np.linspace(-.066, .044, 17)]
    m.pieza('Espejo', o, R_, .002); m.tubo([V(0, -.10, 0), V(0, -.02, 0)], [.0125, .0110], R2, 'Laca', n=8); aro(m, V(0, .062, 0), Z, .070, .0110, R1, 'Laca', n=22, n2=5); m.loft([np.array([V(math.cos(a)*.066*k, .062 + math.sin(a)*.066*k, z) for a in (TAU*(j + .5)/20 for j in range(20))]) for k, z in ((1, -.005), (1, .004), (.02, .005))], [S2, rgb('#cfe8f2')], 'Metal', (True, True), jit=.02); m.tubo([V(-.030, .070, .0075), V(.004, .104, .0075)], [.0030]*2, BLANCO, 'Brillo', n=4, jit=0)
    m.gema(V(0, .062, -.0055), -Z, .067, .003, R2, 'Laca', n=20)
    m.pieza('Gel', o, R_, .002); aa = lambda r, y: np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/18 for j in range(18))]); m.loft([aa(.050, 0), aa(.054, .008), aa(.054, .080), aa(.058, .084), aa(.055, .090)], [S2, S1], 'Metal', (True, False)); m.loft([aa(.0555, .016), aa(.0560, .018), aa(.0560, .070), aa(.0555, .072)], O1, 'Tela', (False, False)); m.loft([aa(.054, .086), aa(.040, .098), aa(.004, .104)], [M2, M1], 'Goma', (False, True), jit=.08); escribe(m, lambda x, y: V(math.sin(x/.056)*.0575, .044 + y, math.cos(x/.056)*.0575), 'GEL', .032, .022, .030, .0034, R2)
    # la foto para autógrafos y el plumón
    m.pieza('Foto', o, R_, .002); m.caja(o, X, Y, Z, (.080, .100, .0030), H0, 'Tela', b=.08); m.caja(V(0, .014, .0026), X, Y, Z, (.070, .074, .0016), R2, 'Tela', b=.05); E = lambda x, y, z=0.0: V(x, .014 + y, .0052 + z); m.gema(E(0, -.044), Z, .046, .003, C2, 'Tela', n=10, aplana=.8); m.gema(E(0, .000, .002), Z, .034, .003, P2, 'Tela', n=11); m.gema(E(0, -.012, .005), Z, .016, .003, J0, 'Tela', n=9, aplana=.8); [m.gema(E(s*.0055, -.012, .008), Z, .0032, .001, J2, 'Tinta', n=5) for s in (1, -1)]; [m.gema(E(s*.013, .010, .005), Z, .0072, .002, ESCL, 'Tela', n=8) for s in (1, -1)]; [m.gema(E(s*.012, .010, .007), Z, .0034, .001, NEGRO, 'Tinta', n=6) for s in (1, -1)]; [m.mechon(E(x*.006, .026, .002), uni(V(x*.25, 1, 0)), .034, .006, .002, Q2, R1, arriba=Z, mat='Tela') for x in (-1.5, -.5, .5, 1.5)]; [m.mechon(E(s*.018, -.018, .006), uni(V(s*.5, 1, 0)), .024, .004, .002, H0, H0, arriba=Z, mat='Tela') for s in (1, -1)]
    m.tubo([V(-.055 + .110*u, -.074 + .012*math.sin(u*19)*(1 - .5*u), .0062) for u in np.linspace(0, 1, 26)], [.0022]*26, Q3, 'Tinta', n=4, jit=0); m.pieza('Plumon', o, R_, .002); m.tubo([V(0, 0, -.06), V(0, 0, .040)], [.0105, .0105], C3, 'Goma', n=8); m.tubo([V(0, 0, .040), V(0, 0, .056), V(0, 0, .066)], [.0070, .0060, .0020], R1, 'Goma', n=7)
    # el telón
    m.pieza('Telon', o, R_, .002); [m.tubo([V(s*.86, 0, 0), V(s*.86, 1.98, 0)], [.030, .026], M1, 'Tela', n=7) for s in (1, -1)]; m.tubo([V(-.94, 1.95, 0), V(.94, 1.95, 0)], [.022, .022], M0, 'Tela', n=7); [m.gema(V(s*.96, 1.95, 0), X*s, .035, .04, O1, 'Oro', n=8) for s in (1, -1)]
    def cor(x0, x1, col, n_): G = np.array([[V(x0 + (x1 - x0)*u, y, .055*math.sin(u*n_*TAU) + .02*math.sin(u*n_*TAU*.5 + y*2)) for u in np.linspace(0, 1, n_*8 + 1)] for y in (.03, .5, 1.0, 1.5, 1.92)]); pano(m, G, np.broadcast_to(Z, G.shape), .008, lambda c, n, u, v: mz(R3, R1, lim_(.45 + .8*float(n[2])*(.5 + .5*math.sin(v*n_*TAU)))), 'Tela', dorso=R3, borde=O1); m.tubo([p + Z*.008 for p in G[0]], [.012]*len(G[0]), O1, 'Tela', n=5)
    cor(-.84, .10, R1, 6); [m.tubo([V(x, 1.86 - .16*math.sin(math.pi*u), .10) for u, x in ((u, -.84 + .42*k + .42*u) for u in np.linspace(0, 1, 7))], [.030, .050, .062, .066, .062, .050, .030], R2, 'Tela', n=6, aplana=.6) for k in range(4)]
    # antifaz para dormir, con ojos dibujados
    m.pieza('AntifazO', V(0, 0, 0), R_, .002); c0 = V(0, 1.310, .10); f = lambda a, y, h=0.0: CAB.rayo(V(0, 1.315 + y, HC[2]), rumbo(a, 0), .9, .088 + h - .030*(abs(a) > 60)); G = np.array([[f(a, y*(1 - .35*(abs(a) > 62)) - .02*math.cos(math.radians(a*3))*(y < 0)*-1*0, 0) for a in np.linspace(-80, 80, 17)] for y in (-.052, -.02, .02, .055)]); pano(m, G, normales(G, HC), .010, R2, 'Tela', dorso=R3, borde=O1)
    for s in (1, -1): d = f(s*31, .0, .016); n_ = uni(d - (HC + V(0, .06, 0))); m.gema(d, n_, .034, .004, ESCL, 'Tela', n=14); m.gema(d + n_*.004 + V(-s*.008, -.004, 0), n_, .014, .003, NEGRO, 'Tinta', n=10); S_ = uni(np.cross(Y, n_)); [m.tubo([d + n_*.004 + S_*x*.034 + Y*.022, d + n_*.006 + S_*x*.044 + Y*.040], [.0030, .0012], NEGRO, 'Tinta', n=4) for x in (-.8, 0, .8)]
    caracol(m); m.pieza('Rosa', o, R_, .002); m.tubo([V(0, -.10, 0), V(.004, 0, 0)], [.0045, .0040], rgb('#4f8f3a'), 'Tela', n=5); m.mechon(V(0, -.05, 0), V(1, .6, 0), .035, .012, .003, rgb('#4f8f3a'), rgb('#7fbf4f'), arriba=Z, mat='Tela'); [m.mechon(V(0, .000, 0), uni(V(math.cos(a)*r, 1, math.sin(a)*r)), .040, .018, .006, R2, R0, arriba=V(math.cos(a), 0, math.sin(a)), dobla=(math.cos(a)*r*.4, 0, math.sin(a)*r*.4), mat='Tela', perfil=((0, .5), (.5, 1), (.9, .8), (1, .4))) for r, n_ in ((.25, 3), (.7, 5)) for a in (TAU*k/n_ + r for k in range(n_))]

def caracol(m):
    """Su único fan: llega a todos los conciertos, aunque siempre cuando ya terminaron."""
    m.pieza('Caracol', V(0, 0, 0), 'Jabali', .002); b0, b1 = rgb('#ffd9a0'), rgb('#e0a25a'); m.tubo([V(0, .012, -.150), V(0, .022, -.06), V(0, .026, .04), V(0, .040, .100)], [.006, .034, .036, .030], lambda u, k, c, n: b0 if n[1] > -.3 else b1, 'Goma', n=10); c = V(0, .100, -.030); bola(m, c, (.052, .082, .086), lambda u, k, q, n: rgb('#9a5fb0') if ruido(q, 26, 2) > .5 else rgb('#7a4590'), 'Laca', n=16, eje=X, filas=(-.97, -.8, -.4, .05, .45, .8, .97))
    for s in (1, -1): m.tubo([c + V(s*(.050 + .006*(1 - abs(1 - k/12))), .066*(1 - k/26)*math.sin(k*.62 + .6), .066*(1 - k/26)*math.cos(k*.62 + .6)) for k in range(24)], [.0100*(1 - k/40) for k in range(24)], rgb('#f0b84a'), 'Laca', n=5)
    m.pieza('CarCabeza', V(0, .040, .095), 'Caracol'); h = V(0, .085, .118); m.tubo([V(0, .036, .090), V(0, .070, .114), h], [.030, .026, .022], b0, 'Goma', n=10); bola(m, h, (.036, .030, .032), lambda u, k, q, n: b0 if n[1] > -.4 else b1, 'Goma', n=13)
    for s in (1, -1): p = h + V(s*.016, .022, .004); q = p + V(s*.014, .050, .008); m.tubo([p, mz(p, q, .5) + V(s*.003, 0, 0), q], [.0062, .0054, .0052], b0, 'Goma', n=6); bola(m, q, (.0165, .0165, .0165), ESCL, 'Ojo', n=11); m.gema(q + V(-s*.002, 0, .0150), Z, .0085, .003, NEGRO, 'Tinta', n=9); m.gema(q + V(-.003, .005, .0170), Z, .003, .0015, BLANCO, 'Brillo', n=5); m.gema(h + V(s*.024, -.008, .026), uni(V(s*.7, 0, 1)), .008, .002, J0, 'Goma', n=7)
    m.tubo([h + V(x, -.007 - .009*(1 - (x/.014)**2), .0325 - abs(x)*.25) for x in (-.014, -.007, 0, .007, .014)], [.0014, .0026, .0030, .0026, .0014], BOCA, 'Tinta', n=4); [m.mechon(h + V(0, .026, z), uni(V(0, 1, z*30)), .034, .007, .008, Q2, R1, arriba=Z, mat='Goma') for z in (.008, -.002, -.012)]          # también se hizo la cresta
    p = V(.050, .030, .070); m.pieza('CarCartel', p, 'Caracol'); m.tubo([p, p + V(.010, .270, 0)], [.0070, .0060], M1, 'Tela', n=5); c = p + V(.010, .300, .004); m.loft([np.array([c + V(x, y, z) for x, y in ((-.105, -.050), (.100, -.056), (.108, .048), (-.100, .054))]) for z in (-.005, .005)], H0, 'Tela', jit=.03); escribe(m, lambda x, y: c + V(x, y, .0085), 'OTRA!', .056, .034, .042, .0052, R1)

SIN_LUZ = ('Ojo', 'Iris', 'Brillo', 'FxRojo', 'FxNaranja', 'FxSol', 'FxVerde', 'FxAgua', 'FxRosa', 'FxLila', 'FxHueso', 'FxAzul', 'Tinta')
FANTASMAS = [n + l for l in 'DI' for n in ('Risa', 'Equis', 'Mareo', 'Corazon', 'Llama', 'Agua', 'Corrido', 'FuFeliz')]
COSAS_ = ('Arma', 'Ampli', 'Cono0', 'Cono1', 'Perilla', 'Micro', 'Carta', 'Sobre', 'Peine', 'Espejo', 'Gel', 'Foto', 'Plumon', 'Telon', 'AntifazO', 'Rosa')
def hornear_luz(m):
    fx = [n for n in m.orden if n.startswith('Fx') or n in FANTASMAS]; fu = [n for n in m.orden if n.startswith('Fu') and n not in fx]; ca = [n for n in m.orden if n.startswith('Car') and n != 'Carta']; cab = [n for n in m.orden if n.startswith('Cable')]; ex = set(fx) | set(fu) | set(ca) | set(cab) | set(COSAS_)
    cu = [n for n in m.orden if n not in ex]; k = dict(sin_mats=SIN_LUZ, dist=.20, minimo=.46, gama=.9, tinte=(1.0, .93, .95)); luz_contacto(m, cu, cu, **k)
    for g, d, mi in ((fu, .05, .6), (ca, .08, .6), (['Arma'], .08, .55), (['Ampli', 'Cono0', 'Cono1', 'Perilla'], .08, .5), (['Micro'], .08, .6), (['Telon'], .2, .5)): luz_contacto(m, g, g, sin_mats=SIN_LUZ, dist=d, minimo=mi)

def construir(con_clips=False, solo=None):
    m = Modelo('Jabali_rockero', 47); materiales(m); m.pieza('Jabali', (0, 0, 0)); tronco(m); cabeza(m); bateria(m); brazos(m); piernas(m); utileria(m)
    try: import rockero_fx
    except ImportError: rockero_fx = None
    if rockero_fx: rockero_fx.piezas(m)
    import rockero_cuerpo; rockero_cuerpo.montar(m)
    if con_clips: hornear_luz(m); import rockero_clips; m.rival = rockero_clips.animar(m, solo)
    return m

if __name__ == '__main__':
    a = sys.argv[1:]; f = a[0] if a else SALIDA; cl = a[1] if len(a) > 1 else ''; os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True)
    if cl == '-': m = construir(); hornear_luz(m); print(m.escribir(f))
    else:
        from shinobi import aliviar
        m = construir(True, set(cl.split(',')) if cl else None); print(m.escribir(f), aliviar(f))
        if m.rival is not None and any(m.rival.clips): r = os.path.join(os.path.dirname(f), 'Recluta_del_rockero.glb'); print(m.rival.escribir(r), aliviar(r))          # el recluta sale al lado, con los mismos clips
    print(len(m.orden), 'piezas', len([n for n in m.orden if not n.startswith('Fx')]), 'del cuerpo')
