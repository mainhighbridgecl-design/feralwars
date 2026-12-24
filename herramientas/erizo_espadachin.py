"""Erizo Espadachín (107), rehecho desde cero al nivel del Ratón Ladrón (105).

La historia va en lo que lleva puesto: se crió en un costurero y de ahí salió armado caballero. La espada es una aguja de coser (con su
hebra roja en el ojo), el casco un dedal con una pluma, el escudo un botón de abrigo mordido por un gato, la banda del pecho una cinta de
medir y en la cadera lleva un alfiletero de tomate. Sus propias púas le rompen la capa, así que la remienda con la espada.

Se modela en la pose de reposo, en medidas cómodas (~2 de alto) y al final se achica (ESCALA). Ejes: y arriba, +z adelante; "D" es +x
(la mano de la espada: es zurdo, lo más temido en un duelo). Los efectos son piezas escondidas que cuelgan de la raíz.

Animaciones: erizo_espadachin_clips.py (qué hace) y bipedo.py (esqueleto, inercia y tela). Sonidos: erizo_espadachin_sonidos.py.
Paquete de Godot: erizo_espadachin_paquete.py. Revisar: revisar_movimiento.py.

Uso: python3 herramientas/erizo_espadachin.py [salida.glb] [--quieto] [--solo=Idle_loop,Estocada]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from raton_ladron import bola, escalar, aro, disco, cuerda, tela, costura, parche_en, nube, estrella
from pano import Pano, elipsoide, capsula

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
NOMBRE = 'Erizo_Espadachin'
ESCALA = 0.40                                                  # 2 de alto hasta el dedal -> 0,80 m; 0,95 con la pluma

C0, C1, C2, C3 = (rgb(c) for c in ('#fff1d8', '#f7deb8', '#e4bd8b', '#c08f60'))                                      # pelo crema
B0, B1, B2, B3, B4 = (rgb(c) for c in ('#cf9f6e', '#a9784b', '#7f5536', '#583825', '#38241b'))                      # pelo tostado
Q0, Q1, Q2, Q3 = (rgb(c) for c in ('#fff0cd', '#d3a06b', '#734a32', '#33211c'))                                     # púas: punta, banda, medio, raíz
K0, K1, K2, K3, K4 = (rgb(c) for c in ('#f0545c', '#c8293f', '#941b35', '#621229', '#3c0c1d'))                      # carmesí
O0, O1, O2, O3 = (rgb(c) for c in ('#ffe08a', '#f8b838', '#cf811f', '#844a14'))                                     # oro
J0, J1, J2 = (rgb(c) for c in ('#ffe65e', '#f8c92e', '#c9921c'))                                                    # cinta de medir
L0, L1, L2, L3 = (rgb(c) for c in ('#b9743f', '#8c5130', '#603723', '#3b2116'))                                     # cuero
M0, M1, M2, M3 = (rgb(c) for c in ('#f3f6fa', '#c3ccd9', '#8791a8', '#525c75'))                                     # acero
I0, I1, I2, I3 = (rgb(c) for c in ('#fff8e8', '#f1e4c6', '#d0bb93', '#957f5d'))                                     # hueso (botón)
W0, W1, W2 = (rgb(c) for c in ('#fffdf7', '#e2e2ee', '#aeb1ca'))                                                    # encaje
T0, T1, T2, T3 = (rgb(c) for c in ('#c4fff2', '#46dcc8', '#179b9b', '#0d5f6d'))                                     # pluma
H0, H1 = rgb('#ff4a45'), rgb('#c81f2e')                                                                             # hebra
N0, N1 = rgb('#3a3040'), rgb('#17121b')                                                                             # nariz, pupila
BOCA, LENGUA, ROSA = rgb('#5a1a2e'), rgb('#e77f8d'), rgb('#f3a58f')


def materiales(m):
    m.material('Pelo', (0.56, 0.56, 0.56), rug=0.85)                       # pelo, tela, cuero: todo lo mate
    m.material('Metal', (0.62, 0.62, 0.62), met=0.35, rug=0.32)            # acero, oro, dedal
    m.material('Ojo', (0.30, 0.30, 0.30), emis=(0.62, 0.60, 0.56), fuerza=1.0, rug=0.4)
    m.material('Iris', (0.01, 0.08, 0.05), emis=(0.03, 0.62, 0.40), fuerza=1.0, rug=0.4)
    m.material('IrisLuz', (0.05, 0.10, 0.06), emis=(0.36, 1.0, 0.62), fuerza=1.0, rug=0.4)
    m.material('Brillo', (0.10, 0.10, 0.10), emis=(1.0, 1.0, 1.0), fuerza=1.2, rug=0.4)
    m.material('Tajo', (0.12, 0.01, 0.01), emis=(1.0, 0.006, 0.010), fuerza=1.05, rug=0.6)          # la hebra de luz que deja la aguja: es roja, como su hilo
    m.material('Alerta', (0.10, 0.02, 0.01), emis=(1.0, 0.035, 0.03), fuerza=1.05, rug=0.6); m.material('Chispa', (0.10, 0.06, 0.01), emis=(1.0, 0.46, 0.05), fuerza=1.25, rug=0.6)


# ------------------------------------------------------------------------------ cuerpo: un huevo orgulloso
#         y     z     lado  adelante atrás
TRONCO = [(.560, .000, .285, .290, .270), (.640, .010, .352, .372, .318), (.735, .018, .380, .408, .336), (.830, .020, .372, .396, .328), (.920, .016, .338, .352, .300), (1.005, .014, .288, .292, .262), (1.080, .018, .228, .226, .216), (1.145, .026, .164, .160, .164)]
CADERA = [(.415, -.012, .130, .125, .135), (.455, -.010, .232, .224, .220), (.530, -.004, .312, .312, .288), (.610, .004, .345, .356, .312), (.680, .010, .346, .362, .310), (.720, .012, .322, .338, .290)]

def anillo_y(q, k=1.0, n=16, p=2.3): return ovalo((0, q[0], q[1]), X, Z, q[2]*k, q[3]*k, q[4]*k, n=n, p=p, fase=.5)
def polar(g): g = math.radians(g); return V(math.sin(g), 0, math.cos(g))                                             # 0 = adelante, 90 = +x
def en_tronco(m, g, y, pz=('Pecho',), c=V(0, 0, .015)):
    """Punto y normal del cuerpo mirando desde afuera: g = ángulo alrededor (0 adelante), y = altura."""
    o = polar(g); return m.pegar(list(pz), [V(c[0], y, c[2]) + o*1.4], [-o])[0]

FRENTE = [(.66, 47), (.74, 42), (.84, 33), (.94, 22), (1.03, 12), (1.12, 6)]                                         # hasta dónde se abre la casaca
def cuerpo(m):
    m.pieza(NOMBRE, (0, 0, 0)); m.pieza('Cadera', (0, .585, 0), NOMBRE)
    m.loft([anillo_y(q) for q in CADERA], lambda u, k, c, n: K3 if n[1] < -.4 else mz(K2, K3, .3 + .4*(k % 2)))
    m.pieza('Torso', (0, .700, 0), 'Cadera'); m.pieza('Pecho', (0, .860, .02), 'Torso')                              # el pecho respira solo, sin mover los brazos
    m.loft([anillo_y(q) for q in TRONCO], lambda u, k, c, n: mz(C1, C0, min(1, max(0, (c[1] - .62)/.4))) if n[2] > .1 else B3)
    # pelo de la panza y el pecho
    for y, xs, L, w in ((.722, (.045, .135, .225), .100, .050), (.775, (0, .090, .180, .262), .110, .051), (.830, (.045, .135, .220), .115, .051), (.885, (0, .090, .172), .115, .050), (.940, (.045, .125), .115, .048), (.995, (0, .075), .115, .046)):
        for x in xs:
            for sg in ((1, -1) if x else (1,)):
                p, n = m.pegar(['Pecho'], [(sg*x, y, 1.2)], [(0, 0, -1)])[0]; b_ = V(sg*x*1.1, -1, 0); d = uni(b_ - n*np.dot(b_, n)); m.mechon(p - d*.050 - n*.016, d + n*.16, L*1.15, w, .020, mz(C2, C1, min(1, (y - .70)/.25)), C0, arriba=n, dobla=-n*.16, quilla=.3, jit_p=.05)
    casaca(m)


def casaca(m):
    """Casaca corta de terciopelo, abierta sobre la panza, con vivo de oro y tres alamares."""
    m.en('Pecho'); ys = [.655, .72, .80, .88, .955, 1.015, 1.060]
    for sg in (1, -1):
        filas = []
        for i, y in enumerate(ys):
            a0 = curva(FRENTE, y); f = []
            for t in (0, .10, .24, .40, .58, .78, 1.0):
                g = a0 + (150 - a0)*t; p, n = en_tronco(m, sg*g, y); f.append((p + polar(sg*g)*(.006 + .012*(i == 0)), uni(n*.5 + polar(sg*g)*.5)))
            filas.append(f)
        tela(m, filas, .024, lambda u, v, c, n: mz(K2, K3, .25 + .5*(1 - u)) if n[1] > -.6 else K4, jit=.05)
        # vivo de oro por el borde y la cintura
        bd = [en_tronco(m, sg*(curva(FRENTE, y) + .6), y) for y in np.linspace(.650, 1.05, 13)]; m.tubo([p + n*.019 for p, n in bd], [.0115]*13, lambda u, k, c, n: O0 if int(u*24) % 2 else O1, 'Metal', n=5, jit=.03)
        cu = [en_tronco(m, sg*g, .652) for g in np.linspace(46, 118, 12)]; m.tubo([p + n*.022 for p, n in cu], [.0115]*12, lambda u, k, c, n: O0 if int(u*22) % 2 else O1, 'Metal', n=5, jit=.03)
        for y, g in ((.735, 74), (.735, 92), (.800, 66), (.800, 84), (.865, 57), (.865, 76), (.935, 50), (.935, 68)):          # florcitas bordadas
            p, n = en_tronco(m, sg*g, y); s_, u_ = marco(n, Y)
            for e in (s_, -s_, u_, -u_): m.mechon(p + n*.028 + e*.004, e, .021, .0085, .004, O1, O0, arriba=n, mat='Metal', perfil=((0, .5), (.55, 1), (1, 0)), quilla=.3, jit=.02)
        for y in (.790, .905):                                                                                # botones de cada lado
            p, n = en_tronco(m, sg*(curva(FRENTE, y) + 7.5), y); p = p + n*.030; bola(m, p, .0215, O0, 'Metal', n=8, eje=n, filas=(-.4, .1, .6, .95), jit=.03)
            for e in (1, -1):                                                                                       # lazada del alamar
                s, u = marco(n, Y); q = [p + s*e*sg*(-.0) + n*.002]; r = .040
                for a in (20, 70, 120, 170): a = math.radians(a); q.append(p + s*sg*(.030 + r*(1 - math.cos(a))*.75) + u*e*r*math.sin(a)*.62 + n*.002)
                m.tubo(q, [.0065]*5, O1, 'Metal', n=4, jit=.03)
    for y in (.790, .905):                                                                                          # cordones que cruzan la panza
        a0 = curva(FRENTE, y) + 7.0; P = []
        for t in np.linspace(-1, 1, 9): p, n = en_tronco(m, a0*t, y - .030*(1 - t*t)); P.append(p + n*(.014 + .004*(1 - t*t)))
        for dy in (.007, -.007): m.tubo([p + Y*dy for p in P], [.0078]*9, lambda u, k, c, n: O0 if int(u*16 + (dy > 0)) % 2 else O1, 'Metal', n=4, jit=.03)


def gola(m):
    """Cuello de encaje: trece puntas redondas con ojalitos."""
    m.pieza('Gola', (0, 1.100, .030), 'Torso'); K = 13; nA = K*4; malla = []
    for t in (0, .30, .62, .84, 1.0):
        f = []
        for i in range(nA + 1):
            a = 2*math.pi*i/nA; fe = (i % 4)/4; on = abs(math.sin(math.pi*i/4)); fr = max(0, math.cos(a)); r1 = (.372 + .052*fr)*(1 - .095*(1 - on)); r = .165 + (r1 - .165)*t; o = V(math.sin(a), 0, math.cos(a))
            y = 1.172 - (.030 + .100*t**1.5) - .050*fr*t + .010*math.sin(math.pi*i/2)*t; f.append((V(0, y, .030) + V(o[0]*r, 0, o[2]*r*.93), uni(o*(.30 + .5*t) + Y)))
        malla.append(f)
    tela(m, malla, .014, lambda u, v, c, n: W2 if n[1] < -.1 else (W0 if u > .8 else mz(W0, W1, .5 + .4*(int(v*nA) % 2))), jit=.02)
    for k in range(K):                                                                                              # ojalitos y nudos del encaje
        a = 2*math.pi*(k + .5)/K; o = V(math.sin(a), 0, math.cos(a)); fr = max(0, math.cos(a))
        for t, r in ((.80, .0135), (.55, .0095)):
            rr = .165 + (.372 + .052*fr - .165)*t; p = V(0, 1.172 - (.030 + .100*t**1.5) - .050*fr*t + .0165, .030) + V(o[0]*rr, 0, o[2]*rr*.93); m.gema(p, uni(o*(.30 + .5*t) + Y), r, .003, mz(W2, K3, .35), 'Pelo', n=6, h2=.002, jit=0)


def cinturon(m):
    """Cuero con un imperdible de hebilla."""
    m.en('Cadera'); n = 26; malla = []
    for y, k in ((.622, 1.040), (.640, 1.066), (.682, 1.070), (.702, 1.044)):
        q = ovalo((0, y, .008), X, Z, .347*k, .362*k, .312*k, n=n, p=2.3); malla.append([(p, uni(V(p[0], 0, p[2]))) for p in list(q) + [q[0]]])
    tela(m, malla, .020, lambda u, v, c, nn: L1 if abs(u - .5) < .3 else L0)
    c, nr = V(0, .660, .008 + .362*1.07 + .026), Z; al = lambda x, y, z=0: c + V(x, y, z - x*x*.95)
    # imperdible: alambre, resorte y capuchón
    m.tubo([al(-.105, -.020), al(-.05, -.021), al(.05, -.021), al(.112, -.018)], [.0092]*4, M0, 'Metal', n=6); m.tubo([al(-.105, .030, .004), al(-.05, .040, .010), al(.05, .040, .010), al(.112, .020)], [.0092]*4, M1, 'Metal', n=6)
    aro(m, al(.128, .0), Z, .021, .0095, M0, n=9, n2=5); aro(m, al(.128, .0, -.014), Z, .021, .0095, M1, n=9, n2=5)
    m.loft([biselada(al(x, .006 + .004*(x > -.10)), Y, uni(V(.2, 0, 1)), h, .017, .5) for x, h in ((-.150, .020), (-.140, .036), (-.092, .038), (-.082, .030))], [O0, O1], 'Metal')
    for g in (-62, 62, 100, -100, 135, -135, 165, -165):
        o = polar(g); p = m.pegar(['Cadera'], [V(0, .661, 0) + o], [-o])[0][0]; m.gema(p, o, .016, .012, O1, 'Metal', n=6, h2=.004)


# ------------------------------------------------------------------------------ cabeza
HC = V(0, 1.430, .095)
def h_(x, y, z): return HC + V(x, y, z)
#         z      y     lado  arriba abajo
CRANEO = [(-.335, .010, .100, .100, .100), (-.290, .010, .205, .190, .185), (-.190, .012, .305, .272, .255), (-.050, .008, .358, .312, .288), (.085, -.002, .354, .302, .278), (.195, -.026, .306, .256, .245), (.290, -.054, .240, .196, .196),
          (.375, -.070, .180, .146, .150), (.460, -.071, .132, .110, .112), (.540, -.058, .096, .082, .080), (.605, -.042, .064, .056, .052)]

def color_cabeza(u, k, c, n):
    q = c - HC
    if n[1] < -.40: return C1
    if q[2] > .23:                                               # hocico: lomo tostado que se afina hacia la nariz
        az = abs(math.degrees(math.atan2(n[0], n[1] + 1e-9))); return mz(B0, C2, min(1, (q[2] - .23)/.45)) if az < 50 - 55*(q[2] - .23) else mz(C1, C0, min(1, (q[2] - .23)/.2))
    lado = abs(q[0]); return mz(C3, B0, min(1, max(0, .15 + 2.2*(q[1] - .02)))) if q[1] > -.02 and q[2] > .0 else (mz(C2, C1, .5) if q[1] < .02 and q[2] > -.1 else B2)

def cabeza(m):
    m.pieza('Cuello', (0, 1.110, .030), 'Torso')
    m.loft([ovalo((0, y, z), X, Z, r, r*.95, n=10, fase=.5) for y, z, r in ((1.06, .025, .165), (1.14, .035, .158), (1.22, .055, .165), (1.27, .065, .150))], B2)
    m.pieza('Cabeza', (0, 1.205, .060), 'Cuello')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=16, p=2.2, fase=.5) for z, y, a, b, c in CRANEO], color_cabeza)
    # cachetes llenos con mechones que se peinan hacia atrás
    for sg in (1, -1):
        m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, n=10, p=2.2, fase=.5) for z, x, y, a, b in ((-.03, .238, -.110, .060, .072), (.05, .246, -.126, .120, .122), (.16, .222, -.142, .146, .130), (.27, .168, -.150, .128, .104), (.355, .114, -.144, .090, .074), (.420, .078, -.136, .042, .038))],
               lambda u, k, c, n: mz(C1, C0, .3 + .7*u) if n[1] > -.4 else C2)
        for (x, y, z), d, L, w in (((.335, -.030, -.03), (1, .16, -.55), .20, .062), ((.345, -.100, .02), (1, -.10, -.46), .25, .070), ((.330, -.175, .04), (1, -.42, -.36), .25, .068), ((.280, -.235, .06), (.75, -.85, -.25), .21, .060), ((.312, -.135, .11), (1, -.24, -.22), .18, .056)):
            m.mechon(h_(sg*(x - .055), y, z), (sg*d[0], d[1], d[2]), L, w, w*.55, C1, C0, arriba=(sg*.3, .5, .8), dobla=(0, -.12, -.10), quilla=.5)
        # almohadillas del bigote
        m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, n=10, p=2.2, fase=.5) for z, x, y, a, b in ((.345, .058, -.092, .052, .048), (.395, .066, -.104, .080, .070), (.460, .060, -.106, .076, .066), (.520, .046, -.098, .058, .050), (.560, .036, -.088, .032, .028))], lambda u, k, c, n: C0 if n[1] > -.4 else C1, jit=.03)
        q = m.pegar(['Cabeza'], [h_(sg*.62, -.085, .60)], [V(-sg*.62, .0, -.48)])[0]; p, n = q; d = uni(V(sg*.2, .15, -1) - n*np.dot(V(sg*.2, .15, -1), n)); t = np.cross(n, d)                         # rubor
        m.loft([np.array([p + (d*math.cos(g)*.058 + t*math.sin(g)*.040)*f + n*z for g in (2*math.pi*(k + .5)/10 for k in range(10))]) for f, z in ((1.0, -.012), (1.0, .003), (.62, .008))], [mz(ROSA, C0, .30), ROSA], jit=.02)
    # comisura: media sonrisa de superioridad hacia +x
    for sg, sube in ((1, .055), (-1, .008)):
        cl = [(i/4, V(sg*x, y, z)) for i, (x, y, z) in enumerate(((.090, -.176, .410), (.135, -.178, .345), (.180, -.170 + sube*.3, .280), (.220, -.148 + sube*.8, .215), (.245, -.118 + sube*1.25, .160)))]; o = uni(V(sg*.92, -.18, .50))
        m.trazo(m.pegar(['Cabeza'], [HC + curva(cl, u) + o*.4 for u in np.linspace(0, 1, 14)], [-o]*14), .0090, .0070, B3, 'Pelo', lambda u: .35 + .75*math.sin(math.pi*min(1, u*1.05))**.7)
    m.en('Cabeza'); m.loft([ovalo(h_(0, -.150, z), X, Y, a, b, n=8, fase=.5) for z, a, b in ((.37, .090, .030), (.46, .080, .034), (.545, .050, .026))], BOCA)
    for sg in (1, -1):
        for a, e, L in ((60, 24, .16), (69, 14, .18), (75, 3, .19), (79, -8, .19), (83, -18, .18)):
            p, n = en_cara(m, sg*a, e); c = uni(V(sg*.35, .10 + e*.012, -1) - n*np.dot(V(sg*.35, .10 + e*.012, -1), n)); m.mechon(p - n*.022 - c*.03, c + n*.34, L, .050, .030, C3, C2 if e > 5 else C1, arriba=n, dobla=-n*.10, quilla=.4)
    m.en('Cabeza'); mandibula(m); nariz(m); bigote(m)

def mandibula(m):
    m.pieza('Mandibula', h_(0, -.140, .090), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=10, p=2.3, fase=.5) for z, y, a, b, c in ((.03, -.193, .125, .030, .040), (.13, -.200, .152, .034, .058), (.26, -.200, .126, .030, .056), (.37, -.197, .090, .026, .046), (.455, -.190, .058, .022, .034), (.500, -.182, .026, .014, .018))], lambda u, k, c, n: BOCA if n[1] > .7 else mz(C2, C0, u))
    m.loft([ovalo(h_(0, y, z), X, Y, a, .012, n=8, fase=.5) for z, y, a in ((.18, -.172, .050), (.32, -.168, .050), (.42, -.165, .036), (.47, -.164, .016))], LENGUA)
    for x, L, w in ((0, .215, .040), (.034, .150, .034), (-.034, .150, .034)):                                      # perilla en punta
        m.mechon(h_(x, -.212, .425 - abs(x)*1.2), (x*2.6, -1, .42), L, w, .030, B4, B3, arriba=(0, .2, 1), dobla=(0, .10, .45), quilla=.6, perfil=((0, .55), (.30, 1.0), (.66, .62), (1, 0)))

def nariz(m):
    c = h_(0, -.018, .628); m.pieza('Nariz', h_(0, -.030, .570), 'Cabeza')
    m.loft([ovalo(c + V(0, y, z), X, Y, a, b, d, n=10, p=2.3, fase=.5) for z, y, a, b, d in ((-.058, -.010, .044, .040, .036), (-.024, .0, .072, .060, .052), (.018, .006, .070, .058, .048), (.048, .012, .044, .038, .030))], lambda u, k, cc, n: N0 if n[1] > .30 else N1)
    m.gema(c + V(-.030, .046, .030), uni(V(-.45, .70, .56)), .018, .008, W0, 'Brillo', n=6); m.gema(c + V(.030, .044, .032), uni(V(.45, .70, .56)), .008, .006, W0, 'Brillo', n=5)

def bigote(m):
    """Mostacho de mosquetero: nace bajo la nariz, baja y termina en rulo hacia arriba."""
    for sg in (1, -1):
        m.pieza('Bigote' + ('D' if sg > 0 else 'I'), h_(sg*.030, -.085, .545), 'Cabeza')
        for i, (dy, k, w) in enumerate(((.010, 1.0, .046), (-.016, .80, .040), (.024, .62, .032))):
            P = [(.012, -.084 + dy, .552), (.090, -.112 + dy*1.1, .548), (.175, -.118 + dy*1.2, .500), (.255, -.080 + dy, .440), (.300, -.016 + dy*.6, .405), (.300, .048 + dy*.3, .398), (.262, .072, .402)]
            cl = [(j/(len(P) - 1), h_(sg*p[0], p[1], p[2])) for j, p in enumerate(P)]; T_ = np.linspace(0, k, 9); secs = []; Nn = V(0, .3, 1)
            for t in T_:
                p = curva(cl, t); d = uni(curva(cl, min(1, t + .02)) - curva(cl, max(0, t - .02))); S, Nn = marco(d, V(0, .15, 1)); f = max(0, 1 - (t/k)**2.4)*(.62 + .38*min(1, t/.18)); secs.append(np.array([p + S*w*f, p + Nn*w*.62*f, p - S*w*f, p - Nn*w*.40*f]))
            m.loft(secs, [B3, B3, B4, B4] if i != 1 else [B2, B3, B3, B4], 'Pelo', (True, False), jit=.07)


def oreja(m, sg):
    """Orejita redonda que asoma entre las púas; la de -x tiene un punto de hilo rojo."""
    l = 'D' if sg > 0 else 'I'; d0 = dir_cara(sg*75, 35); base = m.pegar(['Cabeza'], [HC + TC + d0*1.4], [-d0])[0][0] - d0*.03; m.pieza('Oreja' + l, base, 'Cabeza')
    U = uni(V(sg*.80, .85, -.05)); N = V(sg*.35, -.05, 1); N = uni(N - U*np.dot(N, U)); W = np.cross(U, N)*sg; C = base + U*.088; r = .088; nA = 12
    pt = lambda a, f, z: C + (U*math.cos(a)*1.02 + W*math.sin(a)*.92)*r*f + N*z; an = [2*math.pi*(k + .5)/nA for k in range(nA)]
    m.loft([np.array([pt(a, f, z) for a in an]) for f, z in ((.55, -.052), (.90, -.036), (1.0, -.006), (.94, .016), (.80, .010))], lambda u, k, c, n: B1 if u < .45 else C2, tapas=(True, False), jit=.05)
    m.loft([np.array([pt(a, f, z) for a in an]) for f, z in ((.80, .010), (.55, -.012), (.22, -.022))], [mz(ROSA, C2, .15), mz(ROSA, B2, .35)], tapas=(False, True), hueco=True, jit=.04)
    for x, dd in ((-.03, -.3), (.03, .35)): m.mechon(base + U*.015 + W*x + N*.030, U + W*dd + N*.25, .115, .026, .016, C2, C0, arriba=N, quilla=.4)
    if sg < 0:
        p = pt(math.radians(60), .93, .018); s, u = marco(N, U)
        for e in (1, -1): m.tubo([p - (s + u*e)*.018, p + N*.008, p + (s + u*e)*.018], [.0055]*3, H0, n=4, jit=0)


# ------------------------------------------------------------------------------ ojos
TC = V(0, .030, .040)                                             # centro desde donde se proyecta la cara
def dir_cara(az, el): a, e = math.radians(az), math.radians(el); return V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e))
def en_cara(m, az, el):
    d = dir_cara(az, el); return m.pegar(['Cabeza'], [HC + TC + d*1.4], [-d])[0]

EJE_OJO = {}
def ojo(m, sg):
    """El ojo es una esfera que asoma: la pupila gira adentro y el párpado baja como una persiana."""
    l = 'D' if sg > 0 else 'I'; p, nn = en_cara(m, sg*31, 13); n = uni(V(sg*.36, .10, 1)); R = .210; c = p + n*.014 - n*(R - .036); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R)
    def tapa(ang, r, col, mat, off=(0, 0), ex=1.0, ey=1.0, n_=12, anillos=(1, .66, .30), jit=.01, corte=None):
        def q(f):
            out = []
            for k in range(n_):
                a = 2*math.pi*(k + .5)/n_; x, y = math.cos(a)*ex*ang*f + off[0], math.sin(a)*ey*ang*f + off[1]
                if corte: x, y = corte(x, y)
                x, y = math.radians(x), math.radians(y); out.append(c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r)
            return np.array(out)
        m.loft([q(f) for f in anillos], col, mat, (False, True), jit, .0)
    m.pieza('Ojo' + l, c, 'Cabeza')
    # antifaz tostado alrededor del ojo, para que el blanco resalte
    tapa(38, R - .002, B1, 'Pelo', (sg*1, 0), ex=1.0, ey=1.14, n_=18, anillos=(1, .84), jit=.05)
    tapa(34.0, R + .006, N1, 'Pelo', ex=.94, ey=1.18, n_=18, anillos=(1, .9)); tapa(31.5, R + .010, W0, 'Ojo', ex=.92, ey=1.18, n_=18)
    m.pieza('Pupila' + l, c, 'Cabeza'); off = (-sg*4.0, -.5)
    tapa(24.0, R + .014, T3, 'Pelo', off, ex=.88, ey=1.12, n_=16, anillos=(1, .8)); tapa(22.0, R + .0165, T1, 'Iris', off, ex=.88, ey=1.12, n_=16, anillos=(1, .72)); tapa(17.0, R + .019, T0, 'IrisLuz', (off[0], off[1] - 6.5), ex=.92, ey=.86, n_=14, anillos=(1, .72))
    tapa(13.6, R + .0225, N1, 'Pelo', off, ex=.88, ey=1.20, n_=14, anillos=(1, .6)); tapa(6.4, R + .0265, W0, 'Brillo', (off[0] + 7.0, off[1] + 10.5), n_=8, anillos=(1, .5)); tapa(3.0, R + .0265, W0, 'Brillo', (off[0] - 6.5, off[1] - 10.0), n_=6, anillos=(1, .5))
    # párpado: visera que gira sobre el eje de los costados; abajo, el borde de pestañas
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .029; filas = []
    for e, k0 in ((32, 1.014), (36.5, 1.014), (43, 1), (54, 1), (67, .990), (81, .970), (98, .940), (111, .84), (127, .56)):
        f = []
        for x, k1 in ((-52, .74), (-44, .93), (-36, 1), (-27, 1), (-18, 1), (-9, 1), (0, 1), (9, 1), (18, 1), (27, 1), (36, 1), (44, .93), (52, .74)):
            xx = math.radians(x); y = math.radians(e - (x*sg*.08 if e < 40 else x*sg*.04 if e == 43 else 0) + 3*(abs(x)/41)*(e < 40)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .008, lambda uu, v, cc, nor: N1 if uu < .13 else (B0 if uu < .30 else B1), jit=.05)

def equis(m, sg):
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; p = c + n*(R + .040); m.pieza('Equis' + l, p, 'Cabeza', .002)
    for a in (1, -1): d = uni(s + u*a); m.caja(p, np.cross(d, n), n, d, (.020, .012, .100), N1, b=.5, jit=0)
    m.pieza('Feliz' + l, p, 'Cabeza', .002); q = []               # ojo cerrado de contento: ^
    for x, y in ((-23, -9), (-17, 0), (-9, 7), (0, 10), (9, 7), (17, 0), (23, -9)): a, b = math.radians(x), math.radians(y); q.append(c + (s*math.sin(a) + (n*math.cos(b) + u*math.sin(b))*math.cos(a))*(R + .040))
    m.tubo(q, [.008, .0145, .0175, .0185, .0175, .0145, .008], N1, n=6, jit=0)

def ceja(m, sg):
    """Cejas pobladas que montan sobre el párpado abierto: son las que hacen los gestos."""
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; rr = R + .046
    def en(x, y): x, y = math.radians(x*sg), math.radians(y); return s*math.sin(x) + (n*math.cos(y) + u*math.sin(y))*math.cos(x)
    P = [en(x, y) for x, y in ((-33, 47), (-20, 57), (-4, 63), (13, 64), (29, 58), (42, 48))]; m.pieza('Ceja' + l, c + en(0, 58)*rr, 'Cabeza')
    for d0, d1, w, L in zip(P[:-1], P[1:], (.036, .046, .046, .038, .028), (2.3, 2.0, 1.9, 1.8, 1.7)):
        d = uni(d1 - d0); up = uni(np.cross(d, d0))*sg
        for k, e in ((-.35, .0), (.40, .10)): m.mechon(c + d0*(rr - .012) + up*w*k - d*.012, d + d0*.10 + up*e, np.linalg.norm(d1 - d0)*rr*L, w*.72, .040, B4, B4 if k < 0 else B3, arriba=d0, dobla=-d0*.18, quilla=.3, perfil=((0, .7), (.35, 1), (.75, .7), (1, 0)))

def cicatriz(m):
    """Un tajo viejo en el cachete, cosido con hilo rojo."""
    m.en('Cabeza'); P = [en_cara(m, a, e) for a, e in ((-49, -2), (-52, -9), (-54, -16), (-55, -23))]; m.trazo(P, .0085, .0050, ROSA, 'Pelo')
    for i, (a, e) in enumerate(((-50.5, -5.5), (-53, -12.5), (-54.5, -19.5))):
        p, n = en_cara(m, a, e); s = uni(np.cross(n, V(.1, 1, 0))); m.tubo([p - s*.026 + n*.002, p + n*.010, p + s*.026 + n*.002], [.0052]*3, H0, n=4, jit=0)


# ------------------------------------------------------------------------------ púas
GRUPOS = {}                                                       # nombre -> (pivote, eje para erizarse, madre)
def pua(m, p0, d, L, w, arriba, dobla=(0, 0, 0), claro=1.0):
    """Púa facetada: raíz oscura, banda tostada y punta crema."""
    d, g = uni(d), np.asarray(dobla, float); secs = []
    for u, f in ((0, .72), (.22, 1.0), (.50, .86), (.74, .54), (1, 0)):
        c = p0 + (d*u + g*u*u)*L; S, N = marco(d + 2*g*u, arriba); secs.append(np.array([c + S*w*f, c + N*w*.92*f, c - S*w*f, c - N*w*.60*f]))
    cs = (Q3, mz(Q2, Q3, .15), mz(Q1, Q2, .25), mz(Q0, Q1, .10*(2 - claro))); m.loft(secs, lambda u, k, c, n: cs[min(3, int(u*4))]*(1.0 if k in (0, 1) else .80), 'Pelo', (False, False), jit=.05, jit_p=.10)

LINEA = [(0, 41), (12, 45), (24, 52), (38, 52), (50, 45), (62, 31), (73, 12), (84, -8), (98, -24), (116, -32), (145, -37), (180, -38)]             # dónde empiezan, según el lado
def puas_cabeza(m):
    """Peinadas hacia atrás; las de adelante, cortas y paradas, hacen de flequillo."""
    az = random.Random(4); g = math.pi*(3 - math.sqrt(5)); NT = 215; L_ = []
    for i in range(NT):
        y = 1 - 2*(i + .5)/NT; r = math.sqrt(1 - y*y); d = V(r*math.sin(g*i), y, r*math.cos(g*i)); a, e = math.degrees(math.atan2(d[0], d[2])), math.degrees(math.asin(d[1])); li = curva(LINEA, abs(a))
        if e < li + 1.0: continue
        if np.dot(d, uni(EJE_D)) > math.cos(math.radians(33)): continue                                             # debajo del dedal
        if min(np.dot(d, dir_cara(sg*75, 36)) for sg in (1, -1)) > 2: continue
        if max(np.dot(d, dir_cara(sg*75, 36)) for sg in (1, -1)) > math.cos(math.radians(9)): continue             # la oreja
        L_.append((d, a, e, li))
    for k in range(11):                                                                                             # flequillo parejo sobre la línea del pelo
        a = -62 + 124*k/10; e = curva(LINEA, abs(a)) + 2.0; L_.append((dir_cara(a, e), a, e, e - 2))
    grupo = lambda a, e: 'PuasF' if abs(a) < 63 and e > 30 else (('PuasN' if e > 5 else 'PuasB') if abs(a) > 128 else ('PuasD' if a > 0 else 'PuasI')); G = {}
    for q in L_: G.setdefault(grupo(q[1], q[2]), []).append(q)
    for n, L in G.items():
        hits = m.pegar(['Cabeza'], [HC + TC + q[0]*1.4 for q in L], [-q[0] for q in L]); cen = np.mean([h[0] for h in hits], 0); nm = uni(np.mean([h[1] for h in hits], 0)); m.pieza(n, cen - nm*.05, 'Cabeza'); dm = np.zeros(3)
        for (d0, a, e, li), (p, nn) in zip(L, hits):
            nn = uni(nn*.5 + d0*.5); cerca = min(1, max(0, (e - li)/30)); q = p - HC; atras = max(0, -nn[2]); c = V(q[0]*.9, .55*max(0, nn[2]) + .30 - 1.05*atras, -1.0); c = uni(c - nn*np.dot(c, nn))
            lado = max(0, 1 - abs(abs(a) - 88)/46); A = mz(mz(.80, .56, cerca), .86, .85*lado); d = uni(nn*A + c*math.sqrt(1 - A*A)); L1_ = mz(mz(.205, .345, cerca), .375, lado)*az.uniform(.90, 1.10); w = mz(mz(.041, .050, cerca), .050, lado); dm += d
            pua(m, p - nn*.035, d, L1_ + .035, w, nn, c*.10 - nn*.04, 1.0)
        GRUPOS[n] = (m.piezas[n]['pivote'], uni(np.cross(dm, nm)), 'Cabeza')

def puas_lomo(m):
    """Ocho filas por la espalda, como tejas, en cuatro franjas de tres grupos para que se puedan erizar."""
    az = random.Random(9)
    for fr in range(4):
        G = {}
        for sub in range(2):
            i = fr*2 + sub; y = 1.065 - .083*i; a0 = curva([(0, 100), (2, 84), (5, 84), (7, 96)], i); n = int(round((360 - 2*a0)/19.5)) + (i % 2);
            for k in range(n):
                a = a0 + (360 - 2*a0)*(k + .5*(0 if i % 2 else 0))/(n - 1); s = 'C' if 142 < a < 218 else ('D' if a < 180 else 'I'); G.setdefault(s, []).append((a, y, i))
        for s, L in G.items():
            hits = [en_tronco(m, a, y, ('Pecho', 'Cadera')) for a, y, i in L]; cen = np.mean([h[0] for h in hits], 0); nm = uni(np.mean([uni(h[1]*.4 + polar(a)*.6) for h, (a, _, _) in zip(hits, L)], 0)); nom = f'Lomo{fr}{s}'; m.pieza(nom, cen - nm*.05, 'Torso'); dm = np.zeros(3)
            for (a, y, i), (p, nn) in zip(L, hits):
                nn = uni(nn*.4 + polar(a)*.6); c = V(0, -1, 0); c = uni(c - nn*np.dot(c, nn)); u = i/7; lado = abs(180 - a)/95
                A = mz(.62, .80, u); d = uni(nn*A + c*math.sqrt(1 - A*A)*(1 - .15*u)); Lp = curva([(0, .34), (.3, .41), (.6, .35), (1, .22)], u)*(1 - .22*lado**2)*az.uniform(.92, 1.08); dm += d
                pua(m, p - nn*.040, d, Lp + .04, .052 - .004*u, nn, c*.06 + nn*.10, 1.0)
            GRUPOS[nom] = (m.piezas[nom]['pivote'], uni(np.cross(dm, nm)), 'Torso')
    # colita de púas
    m.en('Lomo3C')


# ------------------------------------------------------------------------------ dedal y pluma
BD = h_(.034, .262, -.044); EJE_D = V(.27, 1, -.19)
def dedal(m):
    """El casco: un dedal de acero con sus hoyitos, banda grabada y vivo de oro; correa de hilo rojo."""
    e = uni(EJE_D); S, N = marco(e, Z); S = -S if S[0] < 0 else S; N = np.cross(e, S); N = N if N[2] > 0 else -N; m.pieza('Dedal', BD, 'Cabeza'); n = 24
    q = lambda y, r, k0=0: np.array([BD + e*y + (S*math.cos(a) + N*math.sin(a))*r for a in (2*math.pi*(k + .5)/n for k in range(n))])
    m.loft([q(-.030, .206), q(-.034, .240), q(-.018, .254), q(.004, .248), q(.012, .232)], lambda u, k, c, nn: O0 if u > .3 else O1, 'Metal', tapas=(False, False), jit=.03)                # reborde de oro
    m.loft([q(.008, .234), q(.080, .226)], lambda u, k, c, nn: M1 if k % 2 else M0, 'Metal', tapas=(False, False), jit=.02)
    m.loft([q(.078, .234), q(.086, .238), q(.094, .234)], O1, 'Metal', tapas=(True, True), jit=.03)
    m.loft([q(.092, .224), q(.170, .208), q(.240, .192), q(.290, .172), q(.325, .138), q(.347, .092), q(.357, .040)], lambda u, k, c, nn: mz(M0, M1, .45 + .45*(k % 2)), 'Metal', tapas=(False, True), jit=.03)
    for i in range(6):                                                                                              # hoyitos: cuencos poco hondos, con el fondo apenas más oscuro
        y = .116 + .031*i; r = curva([(.092, .224), (.170, .208), (.240, .192), (.290, .172)], y); nk = 15
        for k in range(nk): a = 2*math.pi*(k + .5*(i % 2))/nk; o = S*math.cos(a) + N*math.sin(a); p = BD + e*y + o*(r - .003); nr = uni(o + e*(.10, .10, .08, .12, .22, .42)[i]); m.gema(p, nr, .0178, .0032, mz(M2, M3, .25), 'Metal', n=6, h2=.002, jit=0); m.gema(p + nr*.0012 - e*.0030, nr, .0128, .0034, M1, 'Metal', n=6, h2=.001, jit=0)
    for r, nk, y in ((.112, 9, .3385), (.056, 5, .3535)):
        for k in range(nk): a = 2*math.pi*k/nk; o = S*math.cos(a) + N*math.sin(a); m.gema(BD + e*y + o*r, uni(e + o*(.60 if r > .1 else .25)), .0145, .003, M2, 'Metal', n=6, h2=.002, jit=0)
    for k in range(12): a = 2*math.pi*(k + .5)/12; o = S*math.cos(a) + N*math.sin(a); m.gema(BD + e*.044 + o*.2315, o, .017, .006, O1 if k % 2 else K1, 'Metal', n=4 if k % 2 else 6, h2=.002)          # grabado de la banda
    return e, S, N

PLUMA = []
def pluma(m, ejes):
    """Pluma de avestruz teñida: sale del costado, sube y cae en rulo hacia atrás."""
    e, S, N = ejes; a = math.radians(200); o = S*math.cos(a) + N*math.sin(a); b = BD + e*.060 + o*.236
    # broche: botoncito de oro con piedra
    m.en('Dedal'); disco(m, b + o*.008, o, .046, .011, O1, n=12, col_canto=O0); m.gema(b + o*.016, o, .024, .018, K1, 'Metal', n=6, h2=.004)
    P = [b + o*.012 - e*.02] + [b + e*y + V(x, 0, z) for y, x, z in ((.13, -.045, -.020), (.30, -.075, -.075), (.46, -.120, -.155), (.565, -.215, -.255), (.585, -.350, -.350), (.510, -.460, -.440), (.390, -.505, -.505), (.285, -.480, -.520))]          # sube, se abre hacia el costado y termina en rulo hacia atrás
    PLUMA[:] = P; cl = [(i/(len(P) - 1), p) for i, p in enumerate(P)]; pt = lambda t: curva(cl, t); tg = lambda t: uni(pt(min(1, t + .02)) - pt(max(0, t - .02))); K = 6; pa = 'Dedal'
    for i in range(K): m.pieza(f'Pluma{i}', pt(i/K), pa); pa = f'Pluma{i}'
    for i in range(K):
        m.en(f'Pluma{i}'); ts = np.linspace(i/K - .01, (i + 1)/K + .01, 4); m.tubo([pt(max(0, t)) for t in ts], [.0125*(1 - .75*min(1, t)) for t in ts], W0, n=5, jit=.02)
    nb = 30
    for j in range(nb):
        t = .10 + .90*(j + .5)/nb; i = min(K - 1, int(t*K)); m.en(f'Pluma{i}'); p, d = pt(t), tg(t); lado = uni(np.cross(d, uni(o + Y*.15))); up = uni(np.cross(lado, d)); up = up if np.dot(up, o) > 0 else -up; anch = curva([(0, .10), (.25, .175), (.60, .185), (.85, .150), (1, .09)], t)
        for sg in (1, -1):
            m.mechon(p - lado*sg*.004, lado*sg*.86 + d*.62 + up*.10*(1 if j % 2 else -1), anch*(1.08 if j % 2 else .95), .034, .013, T2 if t < .6 else T1, T1 if t < .35 else T0, arriba=up, dobla=d*.12 - up*.10 - lado*sg*.10 - Y*.30, quilla=.6, perfil=((0, .45), (.35, 1.0), (.75, .80), (1, 0)), jit=.05, jit_p=.08)
    m.en(f'Pluma{K - 1}')
    for s_ in (-.5, 0, .5): m.mechon(pt(.985), tg(1.0) + uni(np.cross(tg(1.0), o))*s_, .110, .034, .013, T1, T0, arriba=o, dobla=-Y*.3, quilla=.6)


# ------------------------------------------------------------------------------ brazos
HOMBRO, CODO, MUNECA = V(.292, 1.000, .012), V(.492, .822, -.045), V(.522, .690, .150)
EJES_MANO = {}; EJES = {}

def gajos(m, a, b, radios, n, c0, c1, abulta=.10, alto=1.0, mat='Pelo'):
    """Manga o calzón abullonado: gajos inflados de dos colores a lo largo de a->b. radios = [(t, radio)]."""
    d = uni(b - a); S, N = marco(d, Z); L = np.linalg.norm(b - a); secs = []; nk = n*3
    for t, r in radios:
        s = []
        for k in range(nk): g = 2*math.pi*(k + .5)/nk; f = 1 + abulta*(abs(math.sin(math.pi*(k + .5)/3))*2 - 1)*min(1, r/.10); s.append(a + d*L*t + (S*math.cos(g) + N*alto*math.sin(g))*r*f)
        secs.append(np.array(s))
    m.loft(secs, lambda u, k, c, nn: (c0 if (k//3) % 2 == 0 else c1)*(1.0 if k % 3 == 1 else .90), mat, jit=.04)

def brazo(m, sg):
    l = 'D' if sg > 0 else 'I'; H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); m.pieza('Hombro' + l, (sg*.130, 1.005, .012), 'Torso')
    m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=10, fase=.5) for x, y, z, a, b in ((.110, .985, .012, .085, .110), (.190, 1.000, .012, .112, .124), (.265, 1.000, .012, .108, .112), (.320, .985, .010, .072, .074), (.345, .972, .008, .030, .032))], K3)
    m.pieza('Brazo' + l, H, 'Hombro' + l); d = uni(C - H); gajos(m, H - d*.055, H + d*.195, [(0, .040), (.08, .098), (.32, .136), (.62, .134), (.88, .098), (1, .064)], 9, K1, O1, .09)
    q = lambda t, r: ovalo(H + d*t, *marco(d, Z), r, r, n=12, p=2.2, fase=.5); m.loft([q(.186, .070), q(.192, .084), q(.214, .084), q(.220, .070)], K3, jit=.03)
    m.hueso(H + d*.17, C + d*.012, [(0, .058, .060, .060), (.4, .062, .066, .064), (1, .050, .054, .052)], lambda u, k, c, n: mz(B1, B2, .25 + .5*max(0, -n[1])), n=10, jit=.05)
    m.pieza('Antebrazo' + l, C, 'Brazo' + l); e = uni(W - C); L_ = np.linalg.norm(W - C); S, N = marco(e, Y)
    m.hueso(C - e*.028, W + e*.010, [(0, .048, .052, .052), (.14, .070, .074, .072), (.45, .072, .076, .074), (.80, .056, .058, .056), (1, .046, .048, .046)], lambda u, k, c, n: mz(B1, B2, .2 + .4*max(0, -n[1])), n=10, jit=.05)
    for a, L in ((0, .15), (.9, .13), (-.9, .13)):
        o = uni(-e*.2 + V(sg*math.sin(a)*.9, -.45, -math.cos(a)*.9)); o = uni(o - e*np.dot(o, e)); m.mechon(C + o*.045 + e*.035, -e*.70 + o*.62, L, .040, .026, B2, C2, arriba=o, dobla=-Y*.25, quilla=.4)
    # guantelete de campana: cuero con vuelta carmesí y ribete
    q = lambda t, r: ovalo(C + e*L_*t, S, N, r, r, n=14, p=2.2, fase=.5)
    m.loft([q(1.02, .058), q(.90, .064), q(.72, .082), q(.50, .110), q(.36, .128)], lambda u, k, c, n: L1 if k % 2 == 0 else mz(L1, L2, .4), tapas=(True, False)); m.loft([q(.38, .128), q(.345, .138), q(.315, .134), q(.325, .122)], lambda u, k, c, n: O0 if k % 2 else O1, 'Metal', tapas=(False, False), jit=.03)
    m.loft([q(.325, .122), q(.50, .092), q(.62, .070)], K2, tapas=(False, True), hueco=True)
    for k in range(7): g = 2*math.pi*(k + .5)/7; o = S*math.cos(g) + N*math.sin(g); m.mechon(C + e*L_*.40 + o*.124, e - o*.10, .070, .018, .006, K1, K0, arriba=o, perfil=((0, .3), (.45, 1), (1, 0)), quilla=.5)          # adorno en llamas
    mano(m, sg, W, e)

def mano(m, sg, W, d):
    """Mano grande enguantada: palma, tres dedos en dos tramos y pulgar. d: hacia los dedos; n: hacia la palma; s: lado del pulgar."""
    l = 'D' if sg > 0 else 'I'; n = uni(-X*sg - d*np.dot(-X*sg, d)); s = np.cross(n, d)*sg; EJES_MANO[l] = (d, n, s)
    m.pieza('Mano' + l, W, 'Antebrazo' + l); b = lambda t, hs, hn, f=.45, cn=0: biselada(W + d*t + n*cn, s, n, hs, hn, f)
    m.loft([b(-.018, .042, .038), b(.012, .052, .043), b(.050, .066, .045), b(.082, .069, .040), b(.098, .060, .030)], lambda u, k, c, nn: (L0 if np.dot(nn, n) < .3 else L1), jit=.05)
    m.loft([b(-.022, .050, .046), b(-.012, .058, .052), b(.006, .059, .052), b(.014, .050, .044)], O1, 'Metal', jit=.03)
    for q in (-.022, 0, .022): m.trazo([(W + d*t + s*q*(1 + t*4) - n*.046, -n) for t in (.020, .050, .082)], .0045, .004, L2, 'Pelo')                                       # costuras del guante
    A = W + d*.090; m.pieza('Dedos' + l, A, 'Mano' + l); cu = math.radians(14)
    def tramo(p, a, L, r0, r1, col, tapas=(True, True)):
        dd = uni(d*math.cos(a) + n*math.sin(a)); nn = uni(np.cross(s, dd)); m.loft([ovalo(p + dd*L*t, s, nn, r0*(1 - t) + r1*t if 0 < t < 1 else (r0 if t == 0 else r1)*.86, (r0*(1 - t) + r1*t)*(.95 if 0 < t < 1 else .82), n=8, p=2.2, fase=.5) for t in (0, .22, .78, 1)], col, 'Pelo', tapas, jit=.04); return p + dd*L
    fin = []
    for q, L, r in ((.044, .052, .0250), (0, .057, .0262), (-.044, .050, .0244)):
        tramo(A + s*q - d*.012, cu*.4, .034, r*1.20, r*1.16, L1); fin.append((tramo(A + s*q, cu, L, r, r*.95, L0), r))
    B = A + uni(d*math.cos(cu) + n*math.sin(cu))*.053; m.pieza('Puntas' + l, B, 'Dedos' + l)
    for p, r in fin: e = tramo(p - d*.004, cu*2.6, .046, r*.98, r*.80, L0)
    T = W + s*.050 + d*.022 + n*.012; m.pieza('Pulgar' + l, T, 'Mano' + l); td = uni(s*.62 + d*.62 + n*.42); tn = uni(np.cross(td, np.cross(n, td))); ts = np.cross(td, tn)
    q = lambda t, r: ovalo(T + td*t, ts, tn, r, r, n=8, p=2.2, fase=.5); m.loft([q(-.014, .024), q(.004, .031), q(.034, .029), q(.040, .024)], L1); m.loft([q(.030, .024), q(.045, .0255), q(.078, .024), q(.094, .014)], L0)


# ------------------------------------------------------------------------------ la aguja
def aguja(m):
    """Espada ropera hecha con una aguja de coser: cazoleta de botón dorado, guardamano de imperdible y una hebra roja en el ojo."""
    d, n, s = EJES_MANO['D']; W = MUNECA; g = W + d*.082 + n*.050; a = uni(s*.80 + d*.60); b = uni(d - a*np.dot(d, a)); t = np.cross(a, b); EJES['Aguja'] = (a, b, t, g); m.pieza('Aguja', g, 'ManoD'); P = lambda u, v=0, w=0: g + a*u + b*v + t*w
    for i in range(8):                                                                                              # puño forrado en hilo
        u = -.080 + .0195*i; q = lambda uu, r: ovalo(P(uu), b, t, r*1.10, r, n=8, p=2.2, fase=.5); m.loft([q(u - .003, .019), q(u + .004, .0245), q(u + .015, .0240), q(u + .0215, .019)], K1 if i % 2 == 0 else K3, jit=.04)
    q = lambda u, r, k=16: np.array([P(u) + (b*math.cos(f) + t*math.sin(f))*r for f in (2*math.pi*(j + .5)/k for j in range(k))])
    m.loft([q(.078, .030), q(.070, .118), q(.080, .132), q(.098, .130), q(.106, .118)], lambda u, k, c, nn: O2 if u < .3 else O0, 'Metal', tapas=(True, False), jit=.03)               # cazoleta: un botón de uniforme
    m.loft([q(.104, .119), q(.113, .108), q(.128, .080), q(.138, .052), q(.146, .030)], lambda u, k, c, nn: mz(O1, O2, .12 + .22*(k % 2)), 'Metal', tapas=(False, True), jit=.03)
    for k in range(14): f = 2*math.pi*k/14; o = b*math.cos(f) + t*math.sin(f); m.gema(P(.114) + o*.108, uni(a + o*.4), .0115, .009, O0, 'Metal', n=6, h2=.003, jit=.02)
    for k in range(6): f = 2*math.pi*(k + .5)/6; o = b*math.cos(f) + t*math.sin(f); m.mechon(P(.143) + o*.030, o - a*.40, .062, .020, .011, O0, O0, arriba=a, mat='Metal', perfil=((0, .45), (.50, 1), (1, 0)), quilla=.4)          # flor de seis pétalos
    # imperdible: gavilán y guardamano
    w0 = [P(.058, -.185), P(.052, -.09), P(.050, .05), P(.055, .175)]; m.tubo(w0, [.0125]*4, M1, 'Metal', n=6)
    for dz in (-.010, .010): aro(m, P(.050, .198, dz), t, .026, .0110, M0, n=10, n2=5)
    m.tubo([P(.030, .200), P(-.020, .176), P(-.075, .120), P(-.108, .055), P(-.112, .012)], [.0118]*5, M0, 'Metal', n=6)
    m.loft([biselada(P(.056 + .004*(v > -.2), v), a, t, h, .021, .5) for v, h in ((-.225, .018), (-.214, .034), (-.165, .036), (-.152, .026))], [O0, O1], 'Metal')
    # hoja
    H = [(.120, .030), (.40, .0305), (.75, .0290), (.98, .0235), (1.14, .0130), (1.23, 0)]; m.tubo([P(u) for u, r in H], [r for u, r in H], lambda u, k, c, nn: mz((M0, M1, M2, M2, M1, M0)[k % 6], M2, .55*max(0, 1 - u*2.2)), 'Metal', n=6, arriba=b, jit=.02, jit_p=.01)
    m.loft([q(.146, .038), q(.153, .043), q(.172, .042), q(.180, .034)], O0, 'Metal', jit=.02)
    for sg in (1, -1): m.tubo([P(.20, 0, sg*.0255), P(.30, 0, sg*.0268), P(.62, 0, sg*.0262), P(.78, 0, sg*.0240)], [0, .0075, .0060, 0], M3, 'Metal', n=4, arriba=t, aplana=.5, jit=0)          # canaleta
    # cabeza de la aguja con el ojo
    m.tubo([P(-.078), P(-.100), P(-.128)], [.022, .026, .028], M1, 'Metal', n=6, arriba=b); aro(m, P(-.205), t, .036, .0165, M0, n=14, n2=6, r2=.082, arriba=a); m.gema(P(-.300), a, .021, .012, M1, 'Metal', n=6)
    # hebra: pasa por el ojo y cuelga en dos cabos
    p = P(-.262); m.pieza('Hebra0', p, 'Aguja'); pa = 'Hebra0'; dr = uni(-Y - a*.25); aro(m, p + a*.004, b, .026, .0095, H0, 'Pelo', n=10, n2=5); bola(m, p - a*.030 + dr*.018, .022, H1, n=7, filas=(-.9, -.2, .5, .95))
    x = p - a*.030 + dr*.02
    for i, L in enumerate((.115, .115, .110)):
        if i: m.pieza(f'Hebra{i}', x, pa); pa = f'Hebra{i}'
        y = x + dr*L
        for e in (1, -1): m.tubo([x + b*e*.012*(i + .3), mz(x, y, .5) + b*e*.012*(i + 1) + t*.010*e, y + b*e*.014*(i + 1.3)], [.0105, .0105, .0100], H0 if e > 0 else H1, n=5, jit=.04)
        x = y
    for e in (1, -1):                                                                                               # puntas deshilachadas
        for f in (-.5, 0, .5): m.mechon(x + b*e*.056*.8, dr + b*(e*.18 + f*.5) + t*f*.3, .085, .012, .008, H1, H0, arriba=t, perfil=((0, .8), (.5, 1), (1, 0)))


# ------------------------------------------------------------------------------ el escudo
def escudo(m):
    """Botón de abrigo de cuatro agujeros: la cruz del escudo es el hilo rojo con que estaba cosido. Un gato le sacó un mordisco."""
    C, W = CODO*V(-1, 1, 1), MUNECA*V(-1, 1, 1); e = uni(W - C); n = V(-.60, .35, .72); n = uni(n - e*np.dot(n, e)); c = mz(C, W, .52) + n*.135; EJES['Escudo'] = (n, e, c); m.pieza('Escudo', mz(C, W, .52), 'AntebrazoI'); s = np.cross(e, n); K = 28; R = .262
    muerde = lambda f: 1 - .20*max(0, 1 - abs(((f - 2.15 + math.pi) % (2*math.pi)) - math.pi)/.23)**.7 - .13*max(0, 1 - abs(((f - 2.62 + math.pi) % (2*math.pi)) - math.pi)/.15)**.7
    q = lambda z, r, dz=0: np.array([c + n*z + (s*math.cos(f) + e*math.sin(f))*r*(muerde(f) if r > .17 else 1) for f in (2*math.pi*(k + .5)/K for k in range(K))]); col = lambda a, b_: (lambda u, k, cc, nn: a if k % 2 else b_)
    m.loft([q(-.030, .150), q(-.026, R*.93), q(-.006, R), q(.022, R*1.0), q(.040, R*.955), q(.044, R*.885), q(.034, R*.820), q(.016, R*.760)], lambda u, k, cc, nn: I3 if u < .14 else (I2 if u < .28 else (I0 if u < .75 else I2)), tapas=(True, False), jit=.03)
    m.loft([q(.016, R*.762), q(.010, R*.62), q(.016, R*.40), q(.022, R*.20)], lambda u, k, cc, nn: mz(I1, I0, .5*(k % 2)), tapas=(False, True), hueco=True, jit=.03)
    aro(m, c + n*.034, n, R*.800, .0085, O1, 'Metal', n=28, n2=5, arriba=e)
    d1, d2 = uni(s + e), uni(s - e); ag = .066
    for o in (d1, -d1, d2, -d2):
        p = c + n*.018 + o*ag; aro(m, p + n*.003, n, .029, .0085, I2, 'Pelo', n=10, n2=5, arriba=e); m.gema(p + n*.002, n, .024, .003, N1, 'Pelo', n=8, h2=.002)
    for o in (d1, d2):                                                                                              # la cruz: tres vueltas de hilo
        t_ = np.cross(n, o)
        for w in (-.013, 0, .013): m.tubo([c - o*(ag + .004) + t_*w + n*.012, c - o*ag*.55 + t_*w*1.15 + n*.048, c + t_*w*1.2 + n*(.058 if o is d2 else .050), c + o*ag*.55 + t_*w*1.15 + n*.048, c + o*(ag + .004) + t_*w + n*.012], [.0098]*5, H0 if w else H1, n=5, jit=.04)
    for a0, a1, r0, r1 in ((5.0, 5.35, .20, .13), (5.12, 5.44, .215, .15), (3.4, 3.62, .19, .12)):                      # rayones
        pp = [c + n*.024 + (s*math.cos(mz(a0, a1, t)) + e*math.sin(mz(a0, a1, t)))*mz(r0, r1, t) for t in np.linspace(0, 1, 5)]; m.trazo([(p, n) for p in pp], .0060, .0030, I3, 'Pelo')
    for z, u in ((-.034, -.085), (-.034, .085)):                                                                    # correas por atrás
        k = c + e*u + n*z; m.tubo([k + s*.105, k + s*.085 - n*.060, k - n*.130, k - s*.085 - n*.060, k - s*.105], [.020]*5, L1, n=4, aplana=.35, arriba=n)


# ------------------------------------------------------------------------------ la capa
NF, NCC = 12, 13; HF, HC_ = (2, 5, 8, 11), (0, 3, 6, 9, 12); CAPA = {}
def agarre_capa():
    """De dónde cuelga: del hombro del escudo a la nuca, por debajo del encaje, con frunces."""
    P = [(-.318, 1.078, -.060), (-.345, 1.070, -.130), (-.270, 1.072, -.215), (-.150, 1.074, -.268), (-.020, 1.070, -.288), (.090, 1.062, -.272)]; cl = [(i/(len(P) - 1), V(*p)) for i, p in enumerate(P)]; q = []
    for c in range(NCC): p = curva(cl, c/(NCC - 1)); o = uni(V(p[0], 0, p[2])); q.append(p + o*.022*math.cos(math.pi*c/2) + Y*.006*math.cos(math.pi*c/2))
    return np.array(q)
def molde_capa():
    a, r0, L = .60, .98, .86; return [[(math.sin((c/(NCC - 1) - .5)*a)*(r0 + L*f/(NF - 1)), -math.cos((c/(NCC - 1) - .5)*a)*(r0 + L*f/(NF - 1))) for c in range(NCC)] for f in range(NF)]
def choques_capa(P, W, pos, agarrada=0.0):
    """Con qué choca: el lomo con sus púas, el brazo y las piernas. P: puntos de giro en reposo; W, pos: los de ahora."""
    at = lambda n, p: pos[n] + W[n] @ (np.asarray(p, float) - P[n]); D = [elipsoide(at('Torso', (0, .830, -.020)), W['Torso'], (.400, .400, .405)), elipsoide(at('Cadera', (0, .580, -.02)), W['Cadera'], (.370, .260, .385))]
    D.append(capsula(pos['BrazoI'], pos['AntebrazoI'], .135, .095)); D.append(capsula(pos['AntebrazoI'], pos['ManoI'], .095, mz(.110, .030, agarrada)))
    for l in 'DI': D.append(capsula(pos['Muslo' + l], pos['Canilla' + l], .190, .190)); D.append(capsula(pos['Canilla' + l], pos['Pie' + l], .190, .115))
    return D
def capa(m):
    """Capa corta de un hombro, con forro dorado, ribete, borde en picos de tijera y los remiendos que él mismo le cose."""
    P = {n: q['pivote'] for n, q in m.piezas.items()}; ag = agarre_capa(); p = Pano(molde_capa()); X0 = np.array([[ag[c] + V(ag[c][0]*.9, 0, ag[c][2]*.9)*f/(NF - 1)*.9 - Y*.070*f for c in range(NCC)] for f in range(NF)]); p.poner(X0); ch = choques_capa(P, {n: np.eye(3) for n in P}, P)
    for i in range(int(2.6*240)): p.paso(ag, ch, 1/240)
    G = p.malla(); CAPA.update(malla=G, marcos=p.marcos(HF, HC_)); m.pieza('Capa', ag[NCC//2], 'Torso')
    for f in HF:
        for c in HC_: m.pieza(f'Capa{f}_{c}', G[f, c], 'Torso')
    N = np.zeros_like(G)
    for f in range(NF):
        for c in range(NCC): du = G[f, min(NCC - 1, c + 1)] - G[f, max(0, c - 1)]; dv = G[max(0, f - 1), c] - G[min(NF - 1, f + 1), c]; N[f, c] = uni(np.cross(dv, du))
    CAPA['normales'] = N; m.en('Capa'); u_ = lambda u: K0 if u < .06 else K1
    malla = [[(G[f, c], N[f, c]) for c in range(NCC)] for f in range(NF)]
    def col(u, v, c, n):
        f, k = u*(NF - 1), v*(NCC - 1); afuera = np.dot(n, N[min(NF - 1, int(f)), min(NCC - 1, int(k))]) > 0
        if not afuera: return mz(O1, O2, .30 + .25*(int(k) % 2))
        return O1 if .845 < u < .925 else (mz(K1, K2, .10 + .35*(int(k + .5) % 2)) if u < .845 else K2)
    tela(m, malla, .014, col, jit=.05)
    for c in range(NCC - 1):                                                                                        # picos de tijera
        a, b, n = G[-1, c], G[-1, c + 1], uni(N[-1, c] + N[-1, c + 1]); d = uni(np.mean([G[-1, c] - G[-2, c], G[-1, c + 1] - G[-2, c + 1]], 0)); q = (a + b)/2 + d*.048; A = np.array([a + n*.014, q + n*.010, b + n*.014]); B = np.array([a, q, b])
        for t, nn, cc in ((A, n, K2), (B, -n, O2)):
            w = np.cross(t[1] - t[0], t[2] - t[0]); m.cara(t if np.dot(w, nn) > 0 else t[::-1], nn, cc*(1 + m.az.uniform(-.05, .05)), 'Pelo')
    # remiendos: dos parches y un tajo cerrado con hilo rojo
    def en(f, c):
        f, c = min(NF - 1.001, max(0, f)), min(NCC - 1.001, max(0, c)); i, j = int(f), int(c); a, b = f - i, c - j; g = lambda A: (A[i, j]*(1 - b) + A[i, j + 1]*b)*(1 - a) + (A[i + 1, j]*(1 - b) + A[i + 1, j + 1]*b)*a; return g(G), uni(g(N))
    for f0, f1, c0, c1, tono, hilo in ((7.05, 8.75, 7.3, 9.3, T2, W0), (2.7, 4.1, 3.5, 5.0, J1, H1)):
        k = 5; q = [[en(mz(f0, f1, i/(k - 1)) + .06*(j % 2), mz(c0, c1, j/(k - 1)) + .08*(i % 2)) for j in range(k)] for i in range(k)]; tela(m, [[(p + n*.015, n) for p, n in fi] for fi in q], .010, lambda u, v, c, n, t=tono: t*(1.0 if (int(u*4) + int(v*4)) % 2 else .86), jit=.03); pt = []
        for i in range(k):
            for (p, n), (z, _), d in ((q[0][i], q[1][i], 1), (q[-1][i], q[-2][i], 1), (q[i][0], q[i][1], 0), (q[i][-1], q[i][-2], 0)): pt.append((mz(p, z, .22) + n*.026, n, z - p))
        costura(m, pt, .020, .0062, hilo)
    for i in range(6):                                                                                              # el tajo, como una espiga de puntadas
        (p, n), (q, _) = en(5.0 + .42*i, 10.1 + .10*i), en(5.42 + .42*i, 10.2 + .10*i); d = uni(q - p); s_ = uni(np.cross(n, d)); m.tubo([p + n*.0155, q + n*.0155], [.006, .006], K4, n=4, jit=0); c = (p + q)/2 + n*.018; m.tubo([c - s_*.032 - d*.012, c + n*.006, c + s_*.032 + d*.012], [.0062]*3, H0, n=4, jit=0)
    fino = 8; uu = np.linspace(0, NF - 1, (NF - 1)*fino + 1); vv = np.linspace(0, NCC - 1, (NCC - 1)*fino + 1); fi, ci = np.minimum(uu.astype(int), NF - 2), np.minimum(vv.astype(int), NCC - 2); fu, fv = (uu - fi)[:, None, None], (vv - ci)[None, :, None]
    FI = (G[fi][:, ci]*(1 - fv) + G[fi][:, ci + 1]*fv)*(1 - fu) + (G[fi + 1][:, ci]*(1 - fv) + G[fi + 1][:, ci + 1]*fv)*fu; UV = np.stack(np.meshgrid(uu, vv, indexing='ij'), -1).reshape(-1, 2); FI = FI.reshape(-1, 3); huesos = ['Torso'] + [f'Capa{f}_{c}' for f in HF for c in HC_]
    def pesos(Q):
        k = np.concatenate([np.argmin(((q[:, None] - FI[None])**2).sum(-1), 1) for q in np.array_split(Q, max(1, len(Q)//400))]); f, c = UV[k].T; w = np.zeros((len(Q), len(huesos))); s_ = lambda t: t*t*(3 - 2*t)
        ff = np.array([0, *HF], float); cc = np.array(HC_, float); a = np.clip(np.searchsorted(ff, f, 'right') - 1, 0, len(ff) - 2); b = np.clip(np.searchsorted(cc, c, 'right') - 1, 0, len(cc) - 2); ta, tb = s_((f - ff[a])/(ff[a + 1] - ff[a])), s_((c - cc[b])/(cc[b + 1] - cc[b])); i = np.arange(len(Q))
        for da, wa in ((0, 1 - ta), (1, ta)):
            for db, wb in ((0, 1 - tb), (1, tb)): fila = a + da; j = np.where(fila == 0, 0, 1 + (fila - 1)*len(HC_) + b + db); np.add.at(w, (i, j), wa*wb)
        return huesos, w
    m.blandas['Capa'] = pesos


# ------------------------------------------------------------------------------ piernas
INGLE, RODILLA, TOBILLO = V(.172, .545, .000), V(.222, .355, .080), V(.216, .140, -.022)

def pierna(m, sg):
    l = 'D' if sg > 0 else 'I'; H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R); m.pieza('Muslo' + l, H, 'Cadera')
    gajos(m, H - d*.060, R - d*.010, [(0, .060), (.10, .130), (.34, .172), (.62, .172), (.86, .130), (.97, .092), (1.0, .080)], 10, K1, O1, .085)
    q = lambda t, r: ovalo(R + d*t, *marco(d, Z), r, r, n=12, p=2.2, fase=.5); m.loft([q(-.036, .080), q(-.028, .098), q(-.004, .098), q(.006, .082)], K3, jit=.03)
    m.hueso(R - d*.06, R + d*.020, [(0, .070, .076, .074), (.6, .074, .078, .076), (1, .060, .066, .062)], B2, n=10)
    m.pieza('Canilla' + l, R, 'Muslo' + l); S, N = marco(e, Z); L = np.linalg.norm(K - R); q = lambda t, r, f=1.04, dz=0: ovalo(R + e*L*t + N*dz, S, N, r, r*f, n=14, p=2.2, fase=.5)
    m.hueso(R - e*.030, R + e*.10, [(0, .066, .070, .068), (.4, .076, .080, .078), (1, .070, .074, .072)], B2, n=10)
    # bota de campana con vuelta
    m.loft([q(.02, .140), q(.36, .112), q(.62, .088), q(.86, .079), q(1.06, .074)], lambda u, k, c, n: mz(L1, L2, .15 + .27*(k % 2) + .2*u), tapas=(False, True), jit=.05)
    m.loft([q(.02, .138), q(-.045, .150), q(-.030, .160), q(.20, .168), q(.46, .176), q(.49, .168), q(.44, .118)], lambda u, k, c, n: C2 if u < .34 else (O1 if .60 < u < .80 and False else (L0 if k % 2 else mz(L0, L1, .5))), tapas=(False, False), jit=.05)
    m.loft([q(-.045, .150), q(.10, .126), q(.26, .080)], L3, tapas=(False, True), hueco=True)
    for k in range(14): g = 2*math.pi*(k + .5)/14; o = S*math.cos(g) + N*math.sin(g); m.caja(R + e*L*.41 + o*.1755, np.cross(e, o), o, e, (.004, .004, .013), C1, b=.4, jit=.02)          # pespunte de la vuelta
    pie(m, sg, K)

def pie(m, sg, K):
    """Bota de cuero con taco, puntera levantada, hebilla y espuela de estrella."""
    l = 'D' if sg > 0 else 'I'; x, z = K[0], K[2]; m.pieza('Pie' + l, K, 'Canilla' + l); g = lambda zz, y, a, b, c, dx=0: ovalo((x + dx, y, zz), X, Y, a, b, c, n=12, p=2.5, fase=.5)
    m.loft([g(z - .098, .085, .036, .034, .034), g(z - .080, .092, .064, .066, .052), g(z - .020, .104, .078, .080, .064), g(z + .050, .086, .084, .068, .052), g(z + .112, .070, .088, .050, .040), g(z + .140, .064, .080, .040, .034)], lambda u, k, c, n: mz(L1, L2, .3*(k % 2)) if n[1] > -.4 else L3, jit=.05)
    m.loft([biselada((x, y, z - .046), X, Z, a, b, .5) for y, a, b in ((.052, .062, .050), (.014, .056, .046), (.0, .054, .044))], L3, jit=.04)                                   # taco
    m.loft([g(z - .094, .046, .050, .010, .010), g(z - .060, .046, .070, .011, .011), g(z + .02, .040, .078, .012, .012), g(z + .08, .024, .086, .013, .013), g(z + .142, .017, .086, .013, .015)], L3, jit=.03)                                 # suela
    aro(m, (x, .094, z + .030), uni(V(0, .52, 1)), .088, .011, L2, 'Pelo', n=14, n2=4, r2=.080); c = V(x + sg*.030, .168, z + .058); u_ = uni(V(sg*.35, 1, .52)); s_ = uni(np.cross(u_, Z)); f_ = np.cross(s_, u_)
    for d_, h in ((s_*.030, (.007, .034, .008)), (-s_*.030, (.007, .034, .008)), (f_*.027, (.037, .007, .008)), (-f_*.027, (.037, .007, .008))): m.caja(c + d_, s_, f_, u_, h, O0, 'Metal', b=.4)          # hebilla
    p = V(x, .112, z - .098); m.tubo([p + Z*.030, p - Z*.035, p - Z*.062 + Y*.008], [.012, .010, .008], O1, 'Metal', n=5); estrella(m, p - Z*.082 + Y*.010, .038, .010, O0, 'Metal', 6, .45, X)                                                     # espuela
    c = V(x, .052, z + .130); m.pieza('Garra' + l, c, 'Pie' + l)
    m.loft([g(z + .108, .064, .080, .040, .036), g(z + .135, .066, .092, .054, .042), g(z + .185, .070, .092, .056, .040), g(z + .232, .078, .074, .046, .036), g(z + .262, .088, .046, .030, .026), g(z + .276, .094, .020, .014, .012)], lambda u, k, cc, n: mz(L0, L1, .25 + .5*(k % 2)) if n[1] > -.4 else L3, jit=.05)
    m.loft([g(z + .115, .017, .084, .013, .015), g(z + .185, .020, .088, .013, .013), g(z + .238, .034, .068, .013, .013), g(z + .272, .058, .034, .012, .012)], L3, jit=.03)
    for a in np.linspace(-62, 62, 7): a = math.radians(a); p, n_ = V(x + math.sin(a)*.082, .0, z + .176 + math.cos(a)*.030), None; q = m.pegar(['Garra' + l], [V(p[0], .4, p[2])], [(0, -1, 0)])[0]; q and m.gema(q[0], q[1], .0085, .004, O1, 'Metal', n=5, h2=.002)


# ------------------------------------------------------------------------------ cinta de medir, alfiletero y carrete
SIETE = {0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'gfabcd'}
def cifra(m, k, c, s, u, n, h, col):
    """Número de palitos, para la cinta."""
    w = h*.55; S = dict(a=((-w/2, h/2), (w/2, h/2)), b=((w/2, h/2), (w/2, 0)), c=((w/2, 0), (w/2, -h/2)), d=((-w/2, -h/2), (w/2, -h/2)), e=((-w/2, 0), (-w/2, -h/2)), f=((-w/2, h/2), (-w/2, 0)), g=((-w/2, 0), (w/2, 0)))
    for q in SIETE[k]: (x0, y0), (x1, y1) = S[q]; a, b = c + s*x0 + u*y0, c + s*x1 + u*y1; d = uni(b - a); m.caja((a + b)/2, np.cross(d, n), n, d, (h*.085, h*.05, np.linalg.norm(b - a)/2 + h*.07), col, b=.3, jit=0, jit_p=0)

def cinta(m):
    """La banda del pecho: una cinta de medir, con sus rayas y sus números."""
    m.en('Pecho'); P = [(.175, 1.075, -.170), (.225, 1.120, -.060), (.228, 1.115, .050), (.195, 1.060, .175), (.120, .970, .275), (.010, .880, .355), (-.110, .800, .385), (-.225, .735, .345), (-.320, .690, .230), (-.365, .665, .060), (-.350, .655, -.120)]; cl = [(i/(len(P) - 1), V(*p)) for i, p in enumerate(P)]; q = []; NQ = 31
    for u in np.linspace(0, 1, NQ):
        p = curva(cl, u); ej = V(0, min(p[1] - .02, 1.03), .02); o = uni(p - ej); h = m.pegar(['Pecho'], [ej + o*1.2], [-o])[0]; q.append((h[0], uni(h[1]*.5 + o*.5)))
    f = [[], [], [], []]; dr = lambda i: uni(q[min(i + 1, NQ - 1)][0] - q[max(i - 1, 0)][0]); la = lambda i: uni(np.cross(q[i][1], dr(i)))
    for i, (p, n) in enumerate(q):
        for k, w in enumerate((-.050, -.036, .036, .050)): f[k].append((p + la(i)*w + n*.030, n))
    tela(m, f, .016, lambda u, v, c, n: J1 if abs(u - .5) > .3 else J0, jit=.02); num = 8
    for i in range(1, NQ - 1):                                                                                      # rayas: larga y número cada tres
        p, n = q[i]; d, s = dr(i), la(i); larga = i % 3 == 0; h = .024 if larga else .013; m.caja(p + s*(.047 - h) + n*.0475, d, n, s, (.0042, .0030, h), N1, b=.3, jit=0)
        if larga: cifra(m, num % 10, p - s*.022 - d*.018 + n*.0475, uni(np.cross(n, s)), uni(-s), n, .036, N1); num -= 1
    # puntera de metal, que cuelga suelta por la cadera
    p, n = q[-1]
    return q

def alfiletero(m):
    """Un tomate de tela con alfileres de colores."""
    o = polar(-40); c = m.pegar(['Cadera'], [V(0, .590, 0) + o*1.2], [-o])[0][0] + o*.075; m.pieza('Alfiletero', c + Y*.070 - o*.020, 'Cadera'); n = 16; r = .098
    s, _ = marco(Y, o); q = lambda y, k: np.array([c + Y*y*r*.80 + (X*math.sin(a) + Z*math.cos(a))*r*k*(1 - .10*(abs(math.cos(a*4)) < .5)) for a in (2*math.pi*(j + .5)/n for j in range(n))])
    m.loft([q(-.95, .45), q(-.72, .78), q(-.25, 1.0), q(.25, .98), q(.70, .76), q(.88, .40), q(.80, .10)], lambda u, k, cc, nn: K0 if nn[1] > .2 else mz(K1, K0, .3), jit=.05)
    for k in range(6): a = 2*math.pi*k/6 + .2; oo = X*math.sin(a) + Z*math.cos(a); m.mechon(c + Y*r*.72, oo + Y*.10, .088, .020, .007, rgb('#2f8f4e'), rgb('#7fd06a'), arriba=Y, dobla=-Y*.55, perfil=((0, .6), (.4, 1), (1, 0)))
    for k, (x, z, y, L, col) in enumerate(((.045, .055, .60, .125, T1), (-.050, .040, .62, .110, O0), (.010, -.050, .70, .130, W0), (-.030, .075, .35, .105, K2), (.080, .005, .35, .110, T0))):
        d = uni(V(x*1.3, y*.16, z*1.3) + o*.03); p = c + V(x, 0, z)*.9 + Y*y*r*.6; m.tubo([p - d*.02, p + d*L*.8], [.0042]*2, M0, 'Metal', n=4); bola(m, p + d*(L*.8 + .012), .0185, col, 'Metal', n=7, filas=(-.9, -.2, .5, .95), jit=.02)
    m.tubo([c + Y*.06, c + Y*.095 - o*.030, m.piezas['Alfiletero']['pivote'] + Y*.02 - o*.04], [.010]*3, L1, n=5)

def carrete(m):
    """Carrete de hilo rojo colgado del cinturón, del lado de la espada."""
    o = polar(76); p0 = m.pegar(['Cadera'], [V(0, .640, 0) + o*1.2], [-o])[0][0] + o*.035; m.pieza('Carrete', p0, 'Cadera'); c = p0 + o*.045 - Y*.140; e = uni(V(o[2], .12, -o[0])); m.tubo([p0 + Y*.02, p0 + o*.030 - Y*.02, c + Y*.03], [.0085]*3, L2, n=5)
    q = lambda t, r: ovalo(c + e*t, *marco(e, Y), r, r, n=12, p=2.0, fase=.5)
    for sg in (1, -1): m.loft([q(sg*.046, .052), q(sg*.052, .066), q(sg*.064, .066), q(sg*.070, .054)], rgb('#d8a566'), jit=.04); m.gema(c + e*sg*.0705, e*sg, .016, .002, L3, 'Pelo', n=7)
    for i in range(6): t = -.0375 + .015*i; m.loft([q(t - .0085, .046), q(t, .0545), q(t + .0085, .046)], H0 if i % 2 else H1, jit=.03)


# ------------------------------------------------------------------------------ hecho una bola, y efectos
def copiar(m, de, a, R, x, k=1.0):
    """Copia las caras de una pieza dentro de otra: giro R y lugar x para el pivote de la original."""
    p0 = m.piezas[de]['pivote']
    for p, n, c, mt in list(m.piezas[de]['caras']): m.piezas[a]['caras'].append([x + (p - p0)*k @ R.T, R @ n, c.copy(), mt])

R_BOLA = .43
def bola_puas(m):
    """La rueda: él adentro, púas para afuera, la aguja de eje, el botón y la cazoleta de tapas."""
    c = V(0, .8, 0); m.pieza('Bola', c, NOMBRE, .002); az = random.Random(21); bola(m, c, R_BOLA*.80, Q3, n=12, eje=X); g = math.pi*(3 - math.sqrt(5)); NT = 120
    for i in range(NT):
        x = 1 - 2*(i + .5)/NT; r = math.sqrt(1 - x*x); d = V(x, r*math.sin(g*i), r*math.cos(g*i))
        if x < -.80 or x > .93: continue
        t = uni(np.cross(X, d)); pua(m, c + d*R_BOLA*.70, uni(d*.86 + t*.50 + X*.18*(x > .6)), az.uniform(.36, .43)*(1 - .30*abs(x)), .055, uni(np.cross(t, X)), t*.10, 1.0)
    for a, x in ((.4, .10), (1.5, -.16), (2.7, .22), (3.9, -.05), (5.1, .14)):                                      # puntas de la capa y barbas de la pluma, que se escapan entre las púas
        o = V(0, math.cos(a), math.sin(a)); t = V(0, -math.sin(a), math.cos(a)); m.mechon(c + X*x + o*R_BOLA*.92, o*.75 + t*.75, .34, .085, .010, K1, K0, arriba=o, dobla=t*.35, perfil=((0, .8), (.45, 1), (1, 0)), quilla=1)
        m.mechon(c + X*(x - .10) + o*R_BOLA*.95, o*.80 + t*.60, .33, .036, .012, T1, T0, arriba=o, dobla=t*.45, quilla=.6)
    gi = lleva_
    n, e, _ = EJES['Escudo']; R = gi(n, -X); m.en('Bola'); copiar(m, 'Escudo', 'Bola', R, c - X*(R_BOLA*.92) + R @ (m.piezas['Escudo']['pivote'] - EJES['Escudo'][2])*1.0, 1.0)
    a = EJES['Aguja'][0]; copiar(m, 'Aguja', 'Bola', gi(a, X), c + X*(R_BOLA*.55), .82)

def lleva_(a, b):
    a, b = uni(a), uni(b); v = np.cross(a, b); co = float(np.dot(a, b))
    if co < -.9999: return eje_giro(marco(a)[0], math.pi)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K/(1 + co)

FX0, FX1, FZ = .56, 1.17, 1.50                                    # la E que borda en el aire, a su costado: trazos y puntadas
E_FIRMA = [(V(FX0, 1.66, FZ), V(FX0, .84, FZ), 4), (V(FX0 + .03, 1.69, FZ), V(FX1, 1.73, FZ), 3), (V(FX0 + .03, 1.27, FZ), V(FX1 - .13, 1.30, FZ), 2), (V(FX0 + .03, .83, FZ), V(FX1 + .03, .79, FZ), 3)]
def puntadas():
    """[(trazo, dónde del trazo, desde, hasta)] de cada puntada, en el orden en que las da."""
    return [(i, (k + .5)/n, mz(a, b, (k + .10)/n), mz(a, b, (k + .90)/n)) for i, (a, b, n) in enumerate(E_FIRMA) for k in range(n)]
def chispazo(m, c):
    """El destello del golpe: púas de luz hacia todos lados (una estrella plana, vista de costado, desaparece)."""
    for n, fase, largos, w, col, mt in ((15, 0, (.33, .20, .26), .052, W0, 'Brillo'), (12, 1.1, (.48, .30, .38), .034, rgb('#ffd34a'), 'Chispa')):
        for k in range(n):
            y = 1 - 2*(k + .5)/n; a = fase + k*2.39996; r = math.sqrt(1 - y*y); d = V(r*math.cos(a), y, r*math.sin(a)); L = largos[k % 3]; m.tubo([c - d*.02, c + d*L*.22, c + d*L], [w*.5, w, 0], col, mt, n=4, jit=0)

def efectos(m):
    """Piezas sueltas: cuelgan de la raíz, escondidas (escala 0,002) hasta que un clip las usa. Las que vuelan apuntan hacia +z."""
    az = random.Random(5); o = V(0, .8, 0); esc = lambda n, c=o: m.pieza(n, c, NOMBRE, .002)
    for i in range(6): esc(f'Polvo{i}'); nube(m, o, .15, (rgb('#e2d3b4'), rgb('#b3a07b')), az, 7)
    for i in range(5): esc(f'Destello{i}'); estrella(m, o, .12, .016, W0, 'Brillo', 4, .16)
    for i in range(3): esc(f'Estrella{i}'); estrella(m, o, .085, .030, rgb('#ffd34a'), 'Chispa')
    esc('Choque'); chispazo(m, o)
    esc('Exclama'); m.loft([biselada(o + Y*y, X, Z, a, a*.62, .4) for y, a in ((-.055, .034), (-.040, .046), (.230, .070), (.262, .056))], K0, 'Alerta', jit=0); m.loft([biselada(o + Y*y, X, Z, a, a*.72, .4) for y, a in ((-.175, .030), (-.160, .046), (-.110, .046), (-.095, .030))], K0, 'Alerta', jit=0)
    for i, col in enumerate((T1, O0, K0)):                                                                          # alfileres
        esc(f'Alfiler{i}'); m.tubo([o + Z*.34, o + Z*.22, o - Z*.20], [0, .013, .013], M0, 'Metal', n=5); bola(m, o - Z*.235, .052, col, 'Metal', n=8, eje=Z, filas=(-.9, -.3, .4, .95), jit=.03); m.tubo([o - Z*.30, o - Z*.62, o - Z*1.05], [.018, .012, 0], W0, 'Brillo', n=4, jit=0)
    for i in range(12): esc(f'Pua{i}'); pua(m, o - Z*.15, Z, .36, .042, Y, (0, 0, 0))
    esc('Onda')
    for k in range(18):
        a0, a1 = 2*math.pi*k/18, 2*math.pi*(k + .72)/18
        for r0, r1, h, mt in ((.86, 1.0, .030, 'Tajo'), (.95, 1.02, .040, 'Brillo')):
            q = lambda a, f: np.array([o + V(math.sin(a)*r1, 0, math.cos(a)*r1), o + V(math.sin(a)*mz(r0, r1, .5), h*f, math.cos(a)*mz(r0, r1, .5)), o + V(math.sin(a)*r0, 0, math.cos(a)*r0), o + V(math.sin(a)*mz(r0, r1, .5), -h*f, math.cos(a)*mz(r0, r1, .5))]); am = (a0 + a1)/2; m.loft([mz(q(a0, .2), q(a0, .2).mean(0), .5), q(mz(a0, a1, .3), 1), q(mz(a0, a1, .7), 1), mz(q(a1, .2), q(a1, .2).mean(0), .5)], W0, mt, jit=0)
    esc('Punza')                                                                                                    # rayas de la estocada
    for x, y, L, w in ((0, .05, 1.25, .020), (.055, -.03, .95, .016), (-.055, -.03, .85, .016), (.02, .085, .60, .012)): m.tubo([o + V(x, y, -L*.5), o + V(x*.8, y*.8, -L*.05), o + V(x*.3, y*.3, L*.5)], [0, w, 0], W0, 'Tajo' if w > .015 else 'Brillo', n=4, jit=0)
    for i, (_, _, a, b) in enumerate(puntadas()):                                                                   # la firma: puntadas de hilo de luz
        c = (a + b)/2; m.pieza(f'Firma{i}', c, NOMBRE, .002); d = uni(b - a); L = float(np.linalg.norm(b - a)); lat = uni(np.cross(Z, d))
        for w, h, mt in ((.058, .036, 'Tajo'), (.018, .043, 'Brillo')): m.loft([np.array([c + d*L*u + (lat*math.cos(q)*w + Z*math.sin(q)*h)*k for q in (2*math.pi*(j + .5)/8 for j in range(8))]) for u, k in ((-.5, .30), (-.44, .80), (-.30, 1), (.30, 1), (.44, .80), (.5, .30))], W0, mt, jit=0)
    esc('Gota'); m.loft([ovalo(o + Y*y, X, Z, a, a, n=8) for y, a in ((-.070, .020), (-.050, .046), (-.010, .054), (.040, .034), (.090, .010))], rgb('#8fd8ff'), 'Pelo', jit=.03); m.gema(o + V(.018, -.02, .046), Z, .014, .006, W0, 'Brillo', n=5)
    for i in range(4): esc(f'Barba{i}'); m.mechon(o - X*.09, X, .19, .034, .012, T2, T0, arriba=Y, dobla=(0, .30, .15), quilla=.6, perfil=((0, .35), (.4, 1), (.75, .8), (1, 0)))
    bola_puas(m)


def efectos_de(m): return [n for n in m.orden if m.piezas[n]['escala'] < .5 and not n.startswith(('Equis', 'Feliz', 'Bola'))]

def construir(con_clips=True, escala=ESCALA, solo=None):
    m = Modelo(NOMBRE, semilla=17); m.jit, m.jit_p = .045, .04; materiales(m)
    cuerpo(m); cinturon(m); cabeza(m);
    for sg in (1, -1): ojo(m, sg); ceja(m, sg); equis(m, sg)
    cicatriz(m)
    for sg in (1, -1): oreja(m, sg)
    ej = dedal(m); pluma(m, ej); puas_cabeza(m); puas_lomo(m); gola(m)
    for sg in (1, -1): brazo(m, sg); pierna(m, sg)
    aguja(m); escudo(m); cinta(m); alfiletero(m); carrete(m); capa(m); efectos(m)
    escalar(m, ['ManoD', 'DedosD', 'PuntasD', 'PulgarD', 'Aguja', 'Hebra0', 'Hebra1', 'Hebra2'], MUNECA, 1.14); escalar(m, ['ManoI', 'DedosI', 'PuntasI', 'PulgarI'], MUNECA*V(-1, 1, 1), 1.14)
    m.hornear_luz(sin_mats=('Ojo', 'Iris', 'IrisLuz', 'Brillo', 'Tajo', 'Alerta', 'Chispa'), sin_piezas=[n for n in m.orden if m.piezas[n]['escala'] < .5 or n.startswith('Parpado')], dist=.42, minimo=.42)
    if con_clips:
        from erizo_espadachin_clips import animar
        animar(m, sys.modules[__name__], escala, solo)
    m.escala = escala
    for q in m.piezas.values():                                   # se modela cómodo y se achica al final
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    return m


if __name__ == '__main__':
    ar = [a for a in sys.argv[1:] if not a.startswith('--')]; solo = [a[7:].split(',') for a in sys.argv[1:] if a.startswith('--solo=')]
    salida = ar[0] if ar else os.path.join(RAIZ, 'arte3d/pruebas/erizo/Erizo_Espadachin.glb')
    m = construir('--quieto' not in sys.argv, solo=solo[0] if solo else None); print(m.escribir(salida, piel=True, sueltas=efectos_de(m)))
