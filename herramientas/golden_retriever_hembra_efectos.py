"""Las piezas sueltas de las habilidades de la Golden Retriever hembra: arte3d/vivos/perro_golden_retriever_hembra/efectos.glb (las usan juego3d/habilidades/recetas_golden_hembra.gd y
recetas_golden_hembra_clases.gd).

    python3 herramientas/golden_retriever_hembra_efectos.py [salida.glb]

Ninguna es de él. Todo sale de su jardín: los huesos que entierra, lo que crece de ellos, el salmón que sube el río, la regadera, los abejorros, y de Guardiana y Rastreadora, lo que
lleva puesto (el girasol, el tutor, las semillas). La cachorra del Gran espíritu está hecha de pétalos y tiene sus mismas orejas. Medidas en bloques; miran hacia +Z. Cada pieza es
una malla de caras planas con su color en el vértice (alfa: 1 = mate, .8 = metal, menos de .55 = brilla).
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import golden_retriever_hembra_vivo as VI, golden_retriever_hembra_ropa as RO, golden_retriever_hembra as H
from golden_retriever_hembra import *
from golden_retriever_hembra_ropa import hoja, petalo, flor, margarita, rosa, copihue, hueso, ramita, sube
from maine_coon_efectos import escribir
from prismas import Modelo, marco

SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte3d', 'vivos', 'perro_golden_retriever_hembra', 'efectos.glb')
W = V(1, 1, 1)
R0, R1, R2, R3, R4 = c_('#ffe6ec', '#ffb0c8', '#f4709c', '#cc3f74', '#7c1f4a')                                         # rosado
S0, S1, S2, S3 = c_('#fff2ae', '#ffcf3e', '#f29c18', '#b2620c')                                                       # sol
B0, B1 = c_('#fffaf0', '#f3dfc0')                                                                                    # blanco crema
V0, V1, V2, V3, V4 = c_('#dcf08c', '#a0d05a', '#5f9e47', '#367040', '#1f472c')                                        # verdes
A0, A1, A2, A3 = c_('#eefcff', '#9fe6ee', '#46b4c8', '#1f7690')                                                       # agua (más verde que la de él)
T0, T1, T2, T3 = c_('#b07d4e', '#8a5c36', '#61401f', '#3e2816')                                                       # tierra
K0, K1, K2 = c_('#fffaf0', '#f6e6c6', '#d3b78a')                                                                      # hueso
lino = lambda u, k, c, n: mz(K2, K0, sube(n, .52, .42, .16))
tierra = lambda u, k, c, n: mz(T3, T0, min(1, max(0, .36 + .5*n[1] + .16*n[2])))
tallo = lambda u, k, c, n: mz(V4, V1, sube(n, .46, .40, .20))
FL = lambda w: ((0, .22), (.20, .62), (.48, .98), (.70, 1.0), (.88, .72), (1, .22))
def pieza(m, n): m.pieza(n, (0, 0, 0))
def rama_(m, P, r0, r1, n=7, col=None, K=None, jit=.06):
    P = [np.asarray(p, float) for p in P]; cl = [(i/(len(P) - 1), p) for i, p in enumerate(P)]; K = K or len(P)*3; m.tubo([curva(cl, i/K) for i in range(K + 1)], [mz(r0, r1, i/K) for i in range(K + 1)], col or tallo, 'Tela', n=n, jit=jit); return lambda t: curva(cl, t)
def monton(m, r=.24, h=.12, az=None, c=V(0, 0, 0)):
    az = az or random.Random(3); K_ = [1 + az.uniform(-.10, .10) for _ in range(14)]; an = lambda k, y: np.array([c + V(math.cos(t)*k*K_[i], y, math.sin(t)*k*K_[i]) for i, t in enumerate(2*math.pi*j/14 for j in range(14))]); m.loft([an(r, -.03), an(r*.86, h*.36), an(r*.55, h*.80), an(r*.20, h), an(.004, h*1.02)], tierra, 'Pelo', jit=.09)

# ============================================================================== lo suelto
def suelto(m):
    """Pétalos, hojas, florcitas y terrones: miden un bloque de largo y el juego las achica."""
    for n, a, b, w, f in (('Petalo', R3, R1, .40, None), ('PetaloC', B1, B0, .30, None), ('PetaloS', S2, S1, .34, None)): pieza(m, n); petalo(m, V(0, -.5, 0), Y, Z, 1.0, w, a, b, dobla=-.24)
    pieza(m, 'Hoja'); hoja(m, V(0, -.5, 0), Y, Z, 1.0, .30, V3, V0, dobla=.18)
    pieza(m, 'Florcita0'); flor(m, V(0, 0, 0), Y, .50, 5, R2, R0, abre=.26)
    pieza(m, 'Florcita1'); margarita(m, V(0, 0, 0), Y, .50, 12)
    pieza(m, 'Florcita2'); flor(m, V(0, 0, 0), Y, .50, 11, S2, S0, cen=T2, abre=.18, k_cen=.40, w=.32)
    for i in range(3): az = random.Random(190 + i); pieza(m, f'Terron{i}'); bola(m, V(0, 0, 0), (.48, .38 + .05*i, .43), tierra, 'Pelo', n=7, jit=.14)
    pieza(m, 'Monton'); monton(m, .30, .15)
    pieza(m, 'Hueso'); hueso(m, V(0, 0, 0), X, Y, .56, .062)
    pieza(m, 'Gota'); m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=8, p=2, fase=.5) for y, r in ((-.40, .03), (-.33, .23), (-.12, .35), (.12, .26), (.36, .10), (.60, .004))], lambda u, k, c, n: mz(A2, A0, min(1, max(0, .36 + .42*n[1] + .14*(k % 2)))), 'Piel', jit=.03)
    pieza(m, 'GotaV'); m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=8, p=2, fase=.5) for y, r in ((-.40, .03), (-.33, .23), (-.12, .35), (.12, .26), (.36, .10), (.60, .004))], W, 'Polen', jit=.03)      # de miel: la que cura
    # la que nace de cada hueso: el montoncito, el tallo y una flor distinta cada vez. Medio bloque largo
    def mata(n, h, f, gi=0.0):
        pieza(m, n); monton(m, .20, .09, random.Random(len(n) + h*10)); q = rama_(m, [V(0, .03, 0), V(.03, h*.35, .015), V(-.02, h*.70, -.005), V(0, h, .02)], .026, .015)
        for i, (t, sg) in enumerate(((.26, 1), (.42, -1), (.60, 1))): a = gi + i*2.2; hoja(m, q(t), uni(V(math.cos(a), .75, math.sin(a))), Y, .24 - .03*i, .070, V3, (V1, V0)[i % 2], dobla=-.30)
        f(q(1.0))
    mata('Mata0', .62, lambda p: flor(m, p, uni(V(0, .55, 1)), .205, 6, R2, R0, capas=2, abre=.20))
    mata('Mata1', .54, lambda p: margarita(m, p, uni(V(0, .62, 1)), .185, 13), 1.0)
    mata('Mata2', .74, lambda p: flor(m, p - V(0, .02, 0), uni(V(0, .42, 1)), .215, 14, S2, S0, cen=T2, capas=2, abre=.14, k_cen=.44, w=.30), 2.0)
    def colgante(p): [copihue(m, p + V(x, y, z), uni(V(x*1.2, -1, .3)), .20, .058, giro_=x*9) or m.tubo([p + V(0, .02, 0), p + V(x*.6, .05, z*.6), p + V(x, y, z)], [.010]*3, V2, 'Tela', n=5) for x, y, z in ((.11, -.02, .05), (-.11, -.05, .06), (0, .0, .13))]
    mata('Mata3', .72, colgante, 3.1)

# ============================================================================== Chamán
def cayado(m):
    """El Tótem: su cayado en grande, que brota torcido de un hueso enterrado. Arriba cuelga el copihue que hace de campana (aparte, porque se mece)."""
    pieza(m, 'Cayado'); P = [V(.02, -.12, 0), V(-.05, .30, .03), V(.06, .75, -.03), V(-.03, 1.20, .02), V(.01, 1.62, 0), V(.10, 1.98, 0), V(.34, 2.20, 0), V(.62, 2.14, 0), V(.74, 1.90, 0), V(.66, 1.72, 0)]
    mad = lambda u, k, c, n: mz(RO.M4, RO.M0, min(1, max(0, .46 + .30*n[1] + .20*n[2] + .16*((k + int(u*30)) % 2)))); q = rama_(m, P, .150, .062, n=10, col=mad, K=26, jit=.07); bola(m, P[-1], (.085, .085, .080), mad, 'Cuero', n=9, jit=.06)
    hueso(m, V(0, .06, .10), uni(V(1, .10, .1)), Y, .74, .090); monton(m, .46, .15, random.Random(8), V(0, -.03, 0))
    for i in range(6): a = 2*math.pi*i/6 + .4; e = V(math.cos(a), 0, math.sin(a)); rama_(m, [e*.08 + V(0, .16, 0), e*.26 + V(0, .10, 0), e*.46 + V(0, .03, 0), e*.62 + V(0, -.05, 0)], .062, .010, n=6, col=mad, K=6)
    an = lambda t: 2*math.pi*(t*3.6); vu = lambda t: q(.06 + .74*t) + V(math.cos(an(t)), 0, math.sin(an(t)))*(.155 - .055*t); T = np.linspace(0, 1, 46); m.tubo([vu(t) for t in T], [mz(.026, .015, t) for t in T], tallo, 'Tela', n=6, jit=.05)
    for i, t in enumerate(np.linspace(.06, .97, 13)): p = vu(t); o = uni(p - q(.06 + .74*t)); hoja(m, p, uni(o + Y*.5), uni(o*.4 + Y), .23, .085, V3, (V0, V1)[i % 2], dobla=-.25)
    for i, t in enumerate((.18, .38, .60, .80)): p = vu(t); o = uni((p - q(.06 + .74*t))*V(1, 0, 1)); e = p + o*.07 - Y*.02; m.tubo([p, e], [.012]*2, V3, 'Tela', n=5); copihue(m, e, uni(-Y + o*.3), .24, .070, giro_=t*9)
    f = superficie(lambda x, y: q((y + .12)/2.4) + V(x, 0, .135), lambda x, y: V(0, y, 0)); RO.huella(m, f, 0, 1.02, .10, K0, alto=.020, mat='Cuero')
    pieza(m, 'Campana'); m.tubo([V(0, .02, 0), V(0, -.10, 0)], [.022, .018], V3, 'Tela', n=6); copihue(m, V(0, -.08, 0), -Y, .62, .205, giro_=.5, vuelo=1.2); bola(m, V(0, -.70, 0), (.062, .075, .062), W, 'Polen', n=9, jit=.02)      # el copihue, colgado de su punta
    for i in range(4): a = 2*math.pi*i/4 + .4; hoja(m, V(0, -.06, 0), uni(V(math.cos(a), -.35, math.sin(a))), uni(V(math.cos(a), 1.4, math.sin(a))), .26, .095, V3, V1, dobla=.2)

def abeja(m):
    """El abejorro, con las alas aparte: es el que lleva el polen del Toque sanador, y entre cuatro cargan la regadera."""
    VI.abeja_viva(m, 'Abeja', None, V(0, 0, 0), Z, Y, 2.0)

def salmon(m):
    """El que sube el río contra la corriente: plateado, con el lomo oscuro, los costados rosados y la mandíbula en gancho."""
    pieza(m, 'Salmon'); L0, L1, P0, P1 = c_('#2f6a72', '#5fa3a0', '#ff8f7a', '#ffd2bd'); pl = c_('#f4fbf6')[0]
    def co(u, k, c, n): h = n[1]; return mz(L1, L0, min(1, max(0, (h - .30)*1.7))) if h > .30 else mz(P0, P1, min(1, max(0, .25 + (.30 - h)*.8 + .12*(k % 2)))) if h > -.35 else mz(P1, pl, min(1, max(0, .3 - h)))
    m.loft([ovalo(V(0, y, z), X, Y, a, b, n=14, p=2.1, fase=.5) for z, y, a, b in ((-.56, .010, .026, .052), (-.44, .008, .046, .078), (-.28, .0, .086, .140), (-.06, -.004, .122, .196), (.14, 0, .130, .206), (.32, .004, .114, .178), (.44, .004, .090, .136), (.54, -.004, .058, .088), (.62, -.006, .030, .044), (.655, -.022, .010, .016))], co, 'Piel', jit=.05)
    m.tubo([V(0, -.078, .43), V(0, -.082, .53), V(0, -.062, .615), V(0, -.030, .655)], [.040, .034, .024, .007], mz(P0, L0, .25), 'Piel', n=7)                                                           # el gancho
    for sg in (1, -1):
        m.gema(V(sg*.066, .046, .478), uni(V(sg, .22, .45)), .036, .016, S0, 'Pelo', n=10); m.gema(V(sg*.074, .047, .484), uni(V(sg, .22, .45)), .021, .014, T3*.4, 'Pelo', n=9); m.gema(V(sg*.084, .060, .490), uni(V(sg, .4, .5)), .008, .008, W, 'Brillo', n=6)
        m.trazo([(V(sg*.108, .09, .345), V(sg, 0, .2)), (V(sg*.118, -.01, .325), V(sg, 0, .2)), (V(sg*.096, -.11, .350), V(sg, 0, .2))], .011, .008, L0, 'Piel', lambda w: .4 + math.sin(math.pi*w)*.8)
        for k in range(3): hoja(m, V(sg*.100, -.095 - .012*k, .25 - .03*k), uni(V(sg*.75, -.55, -.75 - .1*k)), Y, .22 - .03*k, .050, P0, P1, nervio=False, pliegue=.15)
        for i in range(12): z = .27 - .058*i; y = .085 + .040*math.sin(i*2.3); m.gema(V(sg*(.104 - .10*max(0, -z)**1.2 - .03*(i % 3)*.5), y, z), uni(V(sg, .75, 0)), .016, .006, T3*.5, 'Piel', n=6, h2=.002)      # sus pecas
        hoja(m, V(sg*.045, -.130, -.16), uni(V(sg*.4, -.8, -.7)), X, .15, .045, P0, P1, nervio=False, pliegue=.12)
    for i in range(5): u = i/4; hoja(m, V(0, .180 - .010*i, .10 - .065*i), uni(V(0, .72 - .10*i, -.8)), X, .19 - .02*i, .045, L0, L1, nervio=False, pliegue=.1)
    hoja(m, V(0, .085, -.36), uni(V(0, .5, -.9)), X, .10, .030, L0, P0, nervio=False); hoja(m, V(0, -.110, -.32), uni(V(0, -.7, -.7)), X, .16, .050, P0, P1, nervio=False, pliegue=.12)
    pieza(m, 'SalmonCola')
    for y, L in ((1.05, .34), (.52, .29), (0, .22), (-.52, .29), (-1.05, .34)): hoja(m, V(0, 0, 0), uni(V(0, y, -1)), X, L, .062, L0, P0 if abs(y) > .4 else P1, nervio=False, pliegue=.12)

def agua(m):
    """La ola que se enrosca con los pétalos que trae el río, y la regadera."""
    pieza(m, 'Ola'); N = 15; pf = [(-.60, .00), (-.50, .16), (-.36, .38), (-.18, .62), (.04, .80), (.26, .84), (.42, .74), (.46, .58), (.38, .48), (.29, .52), (.30, .62), (.22, .67), (.08, .60), (-.02, .42), (-.04, .20), (.06, .00)]; secs = []; ks = lambda u: .24 + .76*max(0, 1 - abs(u)**2.6)
    for i in range(N): u = i/(N - 1)*2 - 1; k = ks(u); secs.append(np.array([V(u*.74, y*k*(1 + .05*math.sin(i*1.9)), z*(.5 + .5*k) - .20*u*u) for z, y in pf]))
    m.loft(secs, lambda u, k, c, n: mz(A3, A1, min(1, max(0, .10 + c[1]*.72 + .16*(k % 2)))) if k < 9 else mz(A3, A2, min(1, max(0, .15 + c[1]*.7))), 'Piel', jit=.05); az = random.Random(18)
    for i in range(20): u = i/19*2 - 1; k = ks(u); r = az.uniform(.040, .075)*(.6 + .4*k); bola(m, V(u*.72, .84*k + az.uniform(-.05, .02), .33*(.5 + .5*k) - .20*u*u + az.uniform(-.10, .10)), (r*1.2, r*.9, r*1.1), A0, 'Brillo' if i % 5 == 0 else 'Piel', n=7, jit=.04)
    for i in range(16): u = az.uniform(-.85, .85); k = ks(u); j = az.randint(1, 4); z, y = pf[j]; p = V(u*.74, y*k + .02, z*(.5 + .5*k) - .20*u*u - .01); petalo(m, p, uni(V(az.uniform(-.6, .6), .7, .5)), uni(V(0, .6, -.8)), .15, .058, *((R3, R1), (R2, R0), (B1, B0))[i % 3], dobla=-.2)
    # la regadera: de lata rosada, con la flor de bronce por donde sale el agua. Cuelga del asa.
    pieza(m, 'Regadera'); ros = lambda u, k, c, n: mz(R4, R1, sube(n, .56, .38, .2)); br = lambda u, k, c, n: mz(RO.O3, RO.O0, sube(n, .5, .42, .15)); ov = lambda y, r, c=V(0, 0, 0): ovalo(c + V(0, y, 0), X, Z, r, r, n=16, p=2.1, fase=.5)
    m.loft([ov(y, r) for y, r in ((-.42, .30), (-.40, .36), (-.30, .37), (.16, .315), (.24, .33), (.28, .31))], ros, 'Metal', (True, False), jit=.03); m.loft([ov(.28, .31), ov(.18, .28), ov(.17, .01)], A2, 'Piel', (False, True), hueco=True, jit=.02)
    for y in (-.30, .15): m.loft([ov(y + d, r + (.0 if y < 0 else -.055)) for d, r in ((-.026, .366), (-.018, .388), (.018, .388), (.026, .366))], br, 'Metal', jit=.03)
    m.tubo([V(0, -.24, .30), V(0, -.06, .56), V(0, .18, .78), V(0, .26, .88)], [.105, .082, .066, .066], ros, 'Metal', n=10); d = uni(V(0, .35, 1)); e = V(0, .27, .88); S, N_ = marco(d, Y)
    m.loft([ovalo(e + d*y, S, N_, r, r, n=14, fase=.5) for y, r in ((-.02, .07), (.10, .19), (.15, .20), (.18, .175), (.195, .01))], br, 'Metal', jit=.03); [m.gema(e + d*.186 + (S*math.cos(a) + N_*math.sin(a))*r, d, .013, .006, T3*.5, 'Pelo', n=5) for r, k in ((.06, 6), (.12, 11)) for a in np.linspace(0, 2*math.pi, k + 1)[:-1]]
    for i in range(9): a = 2*math.pi*i/9; hoja(m, e + d*.12 + (S*math.cos(a) + N_*math.sin(a))*.185, uni(S*math.cos(a) + N_*math.sin(a) + d*.5), d, .13, .052, RO.O2, RO.O0, nervio=False)
    m.tubo([V(0, .24, -.27), V(0, .50, -.40), V(0, .42, -.66), V(0, .02, -.60), V(0, -.20, -.36)], [.036]*5, br, 'Metal', n=8); m.tubo([V(0, .26, .28), V(0, .52, .24), V(0, .62, 0), V(0, .52, -.24), V(0, .26, -.28)], [.032]*5, br, 'Metal', n=8)
    for sg in (1, -1): flor(m, V(sg*.350, -.08, 0), V(sg, .1, 0), .20, 6, R0, B0, capas=1); [hoja(m, V(sg*.340, -.08, 0), uni(V(sg*.1, y, z)), V(sg, 0, 0), .24, .075, V3, V1, dobla=.1) for y, z in ((-.5, 1), (-.4, -1))]

def flores_grandes(m):
    """La que brota de la semilla (del hueso) y hace de sombrilla; la gigante que revienta del hueso más grande del mundo; y el hueso."""
    pieza(m, 'Paraflor'); q = rama_(m, [V(0, -.05, -.42), V(.03, .55, -.50), V(-.02, 1.25, -.48), V(0, 1.90, -.30), V(0, 2.12, -.02)], .062, .040, n=8)      # nace detrás del amigo y se inclina sobre él
    for i, t in enumerate((.12, .26, .40, .55)): a = -1.57 + (i % 2*2 - 1)*(1.2 + .2*i); hoja(m, q(t), uni(V(math.cos(a), .55, math.sin(a))), Y, .52 - .06*i, .165, V3, (V1, V0)[i % 2], dobla=-.32)
    c = V(0, 2.12, .02)
    for capa, (k, r, ab, w, a_, b_) in enumerate(((9, .86, -.24, .34, R3, R1), (9, .70, .02, .30, R2, R0), (6, .42, .42, .22, R1, B0))): [petalo(m, c + V(math.cos(t), 0, math.sin(t))*.05, uni(V(math.cos(t), ab, math.sin(t))), Y, r, w, a_, b_, dobla=.22 - .10*capa) for t in (2*math.pi*(i + .5*capa)/k for i in range(k))]
    m.gema(c + Y*.03, Y, .17, .13, S1, 'Pelo', n=10); m.gema(c - Y*.02, -Y, .16, .10, W, 'Polen', n=10); [m.gema(c - Y*.05 + V(math.cos(t), 0, math.sin(t))*.10, -Y, .030, .040, S0, 'Pelo', n=6) for t in np.linspace(0, 2*math.pi, 8)[:-1]]
    pieza(m, 'Florona'); c = V(0, .10, 0)
    for i in range(8): t = 2*math.pi*i/8 + .2; hoja(m, V(0, 0, 0), uni(V(math.cos(t), .20, math.sin(t))), Y, 1.55, .42, V3, (V1, V2)[i % 2], dobla=-.10)
    for capa, (k, r, ab, w, a_, b_) in enumerate(((10, 1.40, .24, .50, R4, R2), (10, 1.22, .50, .46, R3, R1), (8, .95, .90, .40, R2, R0), (6, .62, 1.7, .34, R1, B0))): [petalo(m, c + V(math.cos(t), 0, math.sin(t))*.14 + Y*.05*capa, uni(V(math.cos(t), ab, math.sin(t))), Y if ab < 1 else uni(V(-math.cos(t)*.6, 1, -math.sin(t)*.6)), r, w, a_, b_, dobla=-.18) for t in (2*math.pi*(i + .5*(capa % 2))/k for i in range(k))]
    m.gema(c + Y*.20, Y, .28, .30, S1, 'Pelo', n=11); [m.gema(c + Y*.44 + V(math.cos(t), 0, math.sin(t))*.17, Y, .040, .16, W, 'Polen', n=6) for t in np.linspace(0, 2*math.pi, 10)[:-1]]
    pieza(m, 'Huesote'); a = 1.55; r = .30                                                                               # parado, con el centro a 1,55 del suelo; la receta lo acuesta
    m.loft([ovalo(V(.02*math.sin(y*4), y, 0), X, Z, r*k, r*k*.90, n=13, p=2.3, fase=.5) for y, k in ((a - 1.10, 1.30), (a - .86, 1.02), (a - .45, .86), (a, .80), (a + .45, .86), (a + .86, 1.02), (a + 1.10, 1.30))], lino, 'Piel', jit=.05)
    for sy in (1, -1): [bola(m, V(sg*.30, a + sy*1.26, 0), (.36, .37, .33), lino, 'Piel', n=12, jit=.05) for sg in (1, -1)]
    for P in ([V(.10, a + .55, .235), V(.16, a + .36, .220), V(.08, a + .24, .232), V(.13, a + .10, .218)], [V(-.12, a - .30, .225), V(-.05, a - .42, .238), V(-.10, a - .58, .240)], [V(.05, a + .40, -.235), V(-.05, a + .20, -.225), V(.02, a, -.222)]): m.tubo(P, [.006, .016, .013, .004][:len(P)], K2*.62, 'Piel', n=4)      # las grietas
    an = lambda t: 2*math.pi*(t*2.3) + .8; vu = lambda t: V(math.cos(an(t))*.300, a - .80 + 1.55*t, math.sin(an(t))*.280); m.tubo([vu(t) for t in np.linspace(0, 1, 44)], [mz(.036, .018, i/43) for i in range(44)], tallo, 'Tela', n=6, jit=.05)
    for i, t in enumerate(np.linspace(.05, .97, 14)): p = vu(t); o = uni(p*V(1, 0, 1)); hoja(m, p, uni(o + Y*(.6 - .3*(i % 3))), uni(o*.5 + Y), .27, .095, V3, (V0, V1)[i % 2], dobla=-.25)
    for i, t in enumerate((.20, .48, .74, .92)): p = vu(t); o = uni(p*V(1, 0, 1)); flor(m, p + o*.05, o, .15, 6, *((R3, R1), (B1, B0))[i % 2])
    for k in range(9): t = 2*math.pi*k/9; bola(m, V(math.cos(t)*.30, a - 1.44 + .05*(k % 2), math.sin(t)*.24), (.15, .10, .14), tierra, 'Pelo', n=7, jit=.12)                                                                  # todavía con tierra pegada

def enredadera(m):
    """La que agarra: tres tallos que suben enroscados alrededor de alguien (radio .5, alto 1.2) con su copihue. Y la hoja de nalca del abrigo."""
    for i, (vu_, al, a0) in enumerate(((1.35, 1.25, 0), (-1.2, 1.05, 2.1), (1.6, .90, 4.2))):
        pieza(m, f'Vina{i}'); P = lambda t, vu_=vu_, al=al, a0=a0: V(math.cos(a0 + 2*math.pi*vu_*t), 0, math.sin(a0 + 2*math.pi*vu_*t))*(.60 - .16*math.sin(math.pi*min(1, t*1.15))) + Y*(al*t**.85 - .06); T = np.linspace(0, 1, 34); m.tubo([P(t) for t in T], [.060*(1 - t)**.7 + .012 for t in T], tallo, 'Tela', n=7, jit=.06)
        for j, t in enumerate(np.linspace(.10, .95, 9)): p = P(t); o = uni(p*V(1, 0, 1)); hoja(m, p, uni(o + Y*.35 + V(-o[2], 0, o[0])*(.5 if j % 2 else -.5)), uni(o*.4 + Y), .20, .072, V3, (V0, V1)[j % 2], dobla=-.25)
        for t in (.34, .70): p = P(t); o = uni(p*V(1, 0, 1)); copihue(m, p + o*.03, uni(o*.8 - Y), .19, .058, pecas=False, giro_=t*7)
        m.tubo([P(1.0) + uni(P(1.0)*V(1, 0, 1))*x + Y*y for x, y in ((0, 0), (.05, .06), (.02, .12), (-.03, .09))], [.012, .010, .008, .005], V1, 'Tela', n=5)
    pieza(m, 'Nalca'); lob = lambda t: max(math.exp(-((t - a)/13.5)**2)*r for a, r in RO.LOBULOS); ang = lambda u, v: math.degrees(math.atan2(u, v + 1e-6))      # con sus lóbulos, sus dientes y sus nervios rosados, como la de su capa
    f = superficie(lambda u, v: V(.54*u, .40 + .74*v, -.25*u*u - .10*max(0, .35 - v)**2 + .13*max(0, v - .45)**2 + .075*(lob(ang(u, v)) - .55)*min(1, math.hypot(u, v)*1.5)), lambda u, v: V(u*.2, .5, -3)); B = []
    for t in np.arange(-150, 150.1, 5.0): r = (.80 + .20*(lob(t) - .42)/.58)*float(np.interp(abs(t), (0, 90, 125, 150), (1.0, 1.0, .84, .50)))*(1 + (.045 if int(round((t + 150)/5)) % 2 else -.035)); B.append((r*math.sin(math.radians(t)), r*math.cos(math.radians(t))))
    B.append((0, -.10)); lejos = lambda u, v: min(abs(((ang(u, v) - a + 180) % 360) - 180) for a, _ in RO.LOBULOS)
    RO.chapa(m, f, B, du=.13, dv=.13, grosor=.018, col=lambda u, v, c, n, dd: mz(mz(V3, V1, min(1, max(0, .10 + .34*n[1] + .20*n[2] + .008*lejos(u, v) + .30*math.hypot(u, v)))), V0, max(0, 1 - dd/.07)*.60), dentro=V2, mat='Tela', esc=(.54, .74), jit=.05)
    for a, r in RO.LOBULOS:
        e = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); ribete(m, f, [(e[0]*q, e[1]*q) for q in np.linspace(.02, r*.90, 7)], .021 if a == 0 else .016, RO.NV1, 'Tela', n=5, alza=.003, r2=.005)
        for sg in (1, -1): b = math.radians(a + sg*40); o = V(e[0]*.52*r, e[1]*.52*r, 0); ribete(m, f, [(o[0] + math.sin(b)*z*r, o[1] + math.cos(b)*z*r) for z in np.linspace(0, .20, 3)], .010, RO.NV0, 'Tela', n=4, alza=.007, r2=.003)
    p = f(0, 0)[0]; m.tubo([p*t + V(0, -.02, -.05*math.sin(math.pi*t)) for t in np.linspace(0, 1, 6)], [.036, .034, .031, .028, .025, .020], RO.NV1, 'Tela', n=6)

def cactos(m):
    """Las Espinas del bosque: quiscos, que son los que pinchan acá. Uno alto con brazos, otro redondo, y los dos de sombrero, una flor."""
    esp = lambda p, d, L: m.mechon(p, d, L, .016, .014, K1, K0, arriba=Y if abs(d[1]) < .9 else X, quilla=1, mat='Piel', perfil=((0, 1), (.4, .55), (1, 0)))
    def cuerpo_(c, secs, ncos, eje=Y, lat=X, prof=Z):
        for y0 in (0,): m.loft([np.array([c + eje*y + (lat*math.cos(t) + prof*math.sin(t))*r*(1 + (.10 if i % 2 else -.10)) for i, t in enumerate(2*math.pi*j/(2*ncos) for j in range(2*ncos))]) for y, r in secs], lambda u, k, cc, n: mz(V3, V1, min(1, max(0, .20 + .30*n[1] + .55*(k % 2 == 0)*.6 + .2*n[2]))), 'Piel', jit=.04)
        for i in range(ncos):
            t = 2*math.pi*(2*i + 1)/(2*ncos); o = lat*math.cos(t) + prof*math.sin(t)
            for a, b in zip(secs[:-1], secs[1:]):
                for s in (.25, .75): y, r = mz(a[0], b[0], s), mz(a[1], b[1], s)*1.10
                if r > .05: [esp(c + eje*y + o*r, uni(o + eje*q + np.cross(eje, o)*w), .105) for q, w in ((.5, .3), (-.2, -.4))]
    pieza(m, 'Cacto0'); cuerpo_(V(0, 0, 0), ((-.06, .150), (.10, .170), (.36, .175), (.62, .165), (.80, .125), (.90, .050), (.92, .004)), 8); flor(m, V(0, .90, 0), Y, .20, 9, R2, R0, capas=2, abre=.55)
    for sg, y, h in ((1, .34, .34), (-1, .48, .26)): m.tubo([V(sg*.12, y, 0), V(sg*.27, y + .01, 0), V(sg*.31, y + .10, 0)], [.070, .078, .080], lambda u, k, c, n: mz(V3, V1, sube(n)), 'Piel', n=8, jit=.05); cuerpo_(V(sg*.31, y + .06, 0), ((0, .080), (h*.5, .088), (h*.85, .066), (h, .004)), 6); m.gema(V(sg*.31, y + .06 + h, 0), Y, .045, .040, R1, 'Pelo', n=6)
    pieza(m, 'Cacto1'); cuerpo_(V(0, 0, 0), ((-.05, .16), (.08, .245), (.24, .270), (.38, .225), (.47, .120), (.49, .010)), 9); flor(m, V(.02, .475, .02), uni(V(.1, 1, .2)), .185, 9, S2, S0, cen=R3, capas=2, abre=.45)
    for i, (x, z, k) in enumerate(((.26, .10, .55), (-.24, .14, .45))): cuerpo_(V(x, 0, z), ((-.04, .16*k), (.08*k, .245*k), (.24*k, .270*k), (.38*k, .225*k), (.49*k, .010)), 6); flor(m, V(x, .475*k, z), Y, .10, 6, R2, R0, abre=.5)

def perritos(m):
    """El Bosque vivo: «perritos», que así se llama la flor. Estos ladran y muerden. La mata, y la cabeza en dos partes: el hocico de arriba y la quijada."""
    pieza(m, 'Perrito'); q = rama_(m, [V(0, -.05, 0), V(.06, .24, -.02), V(-.04, .54, -.05), V(0, .82, 0)], .056, .040, n=8); monton(m, .26, .11, random.Random(5))
    for i, (t, a) in enumerate(((.12, .4), (.20, 2.6), (.30, 4.6), (.44, 1.3), (.56, 3.6))): hoja(m, q(t), uni(V(math.cos(a), .60, math.sin(a))), Y, .42 - .045*i, .115, V3, (V1, V0)[i % 2], dobla=-.32)
    for i, (t, a) in enumerate(((.68, .6), (.74, 2.7), (.80, 4.8))): p = q(t); o = V(math.cos(a), .3, math.sin(a)); bola(m, p + uni(o)*.065, (.044, .055, .044), (R2, R1, R2)[i], 'Tela', n=7, jit=.04)      # botones: los que vienen
    ro = lambda a=.5: lambda u, k, c, n: mz(R3, R0, min(1, max(0, a + .42*n[1] + .18*n[2])))
    pieza(m, 'PerritoC'); m.loft([ovalo(V(0, y, z), X, Y, a, b, n=12, p=2.3, fase=.5) for z, y, a, b in ((-.17, .02, .05, .05), (-.12, .04, .15, .14), (.0, .07, .185, .165), (.12, .06, .165, .125), (.24, .045, .130, .085), (.34, .045, .105, .065), (.375, .045, .06, .035))], ro(.52), 'Tela', jit=.05)
    for sg in (1, -1):
        for k, (L, w, a_, b_) in enumerate(((.30, .105, R3, R1), (.23, .080, R2, R0))): petalo(m, V(sg*(.115 + .01*k), .165 - .01*k, -.03 + .02*k), uni(V(sg*.85, -.55 + .1*k, -.05)), uni(V(sg*.5, .8, .3)), L, w, a_, b_, dobla=-.30)                                # las orejas
        m.gema(V(sg*.092, .150, .115), uni(V(sg*.5, .55, .8)), .036, .022, T3*.35, 'Pelo', n=9); m.gema(V(sg*.086, .166, .134), uni(V(sg*.3, .6, .8)), .012, .010, W, 'Brillo', n=6); m.tubo([V(sg*.045, .185, .125), V(sg*.100, .200, .108), V(sg*.150, .178, .070)], [.014, .017, .007], R4, 'Tela', n=5)      # enojado
        for z in (.33, .25): m.mechon(V(sg*(.070 + (.33 - z)*.35), .0, z), -Y, .058, .018, .016, K1, K0, arriba=Z, quilla=1, mat='Piel', perfil=((0, 1), (.5, .6), (1, 0)))
    m.gema(V(0, .085, .372), uni(V(0, .4, 1)), .042, .030, R4, 'Pelo', n=9); [petalo(m, V(0, .19 - .02*k, -.08 + .03*k), uni(V(x, 1, -.35)), Z, .19, .075, R3, R1, dobla=-.2) for k, x in enumerate((0, .7, -.7))]; [hoja(m, V(0, .03, -.14), uni(V(math.cos(a), math.sin(a), .35)), -Z, .20, .060, V3, V1, dobla=.2) for a in np.linspace(0, 2*math.pi, 7)[:-1]]
    pieza(m, 'PerritoM'); m.loft([ovalo(V(0, y, z), X, Y, a, b, n=11, p=2.3, fase=.5) for z, y, a, b in ((-.06, -.03, .08, .035), (.02, -.045, .140, .055), (.14, -.045, .125, .048), (.25, -.035, .095, .038), (.32, -.028, .06, .024), (.34, -.025, .02, .010))], lambda u, k, c, n: mz(R4, S1, .75) if n[1] > .5 else mz(R3, R1, sube(n, .5, .4, .2)), 'Tela', jit=.05)
    for sg in (1, -1): [m.mechon(V(sg*(.062 + (.29 - z)*.30), -.008, z), Y, .046, .015, .014, K1, K0, arriba=Z, quilla=1, mat='Piel', perfil=((0, 1), (.5, .6), (1, 0))) for z in (.29, .21)]
    petalo(m, V(0, .010, .05), uni(V(0, .12, 1)), Y, .26, .058, H.LENGUA2, H.LENGUA, dobla=-.15)

def cachorra(m):
    """El Gran espíritu: una cachorra enorme hecha de pétalos, sentada, con los ojos cerrados de contenta. Cuerpo, cabeza y cola aparte: se sacude entera y le llueve primavera a todos."""
    az = random.Random(31); g = math.pi*(3 - math.sqrt(5))
    TON = ((R3, R1), (R2, R0), (R2, B0), (S2, S0), (R1, B0))
    def pelo(c, r, n, L, w, abajo=V(0, -1, -.35), claro=lambda d: False, corta=lambda d: True):
        c = np.asarray(c, float); r = np.asarray(r, float); bola(m, c, r*.94, lambda u, k, cc, nn: mz(R3, R1, sube(nn, .5, .3, .2)), 'Tela', n=13, jit=.04)
        for i in sorted(range(n), key=lambda i: 1 - 2*(i + .5)/n):                                                      # de abajo hacia arriba: el de más arriba tapa
            y = 1 - 2*(i + .5)/n; q = math.sqrt(1 - y*y); d = V(q*math.cos(g*i), y, q*math.sin(g*i))
            if not corta(d): continue
            nn = uni(d/r); e = np.asarray(abajo, float); e = e - nn*np.dot(e, nn); e = uni(e if np.linalg.norm(e) > .15 else V(d[0], -.2, d[2]) + V(.01, 0, 0)); a_, b_ = (B1, B0) if claro(d) else TON[az.choice((0, 0, 1, 1, 2, 3 if az.random() < .5 else 1, 4))]
            petalo(m, c + d*r*.95 - e*L*.25, uni(e + nn*.30), nn, L*az.uniform(.85, 1.15), w*az.uniform(.9, 1.1), a_, b_, dobla=-.16)
    pecho = lambda d: d[2] > .35 and abs(d[0]) < .55
    pieza(m, 'Cachorra'); pelo((0, .46, -.10), (.40, .42, .40), 66, .26, .115, claro=pecho); pelo((0, .78, .02), (.30, .36, .28), 50, .24, .105, claro=pecho)
    for sg in (1, -1):
        pelo((sg*.30, .27, .02), (.20, .27, .30), 30, .22, .095, corta=lambda d, sg=sg: d[0]*sg > -.4)                      # el anca
        bola(m, V(sg*.34, .075, .30), (.125, .085, .19), lambda u, k, c, n: mz(B1, B0, sube(n)), 'Tela', n=10, jit=.05); [m.gema(V(sg*.34 + x, .075, .485), Z, .034, .022, R2, 'Tela', n=7) for x in (-.055, 0, .055)]
        m.loft([ovalo(V(sg*x, y, z), X, Z, r, r, n=9, fase=.5) for y, x, z, r in ((.74, .185, .16, .120), (.50, .180, .24, .105), (.24, .172, .28, .090), (.10, .170, .29, .098), (.02, .170, .31, .105))], lambda u, k, c, n: mz(R2, B0, min(1, max(0, .95 - c[1]*1.0 + .25*n[1]))), 'Tela', jit=.05); bola(m, V(sg*.170, .070, .35), (.115, .080, .145), lambda u, k, c, n: mz(B1, B0, sube(n)), 'Tela', n=10, jit=.05)
        [petalo(m, V(sg*(.18 + .06*math.cos(a)), y, .24 + .07*math.sin(a)), uni(V(math.cos(a)*.3, -1, math.sin(a)*.3)), uni(V(math.cos(a), .2, math.sin(a))), .19, .080, R3, (R1, R0)[i % 2], dobla=-.12) for i, (y, a) in enumerate((y, a) for y in (.44, .58, .72) for a in (.2, 1.4, 2.7))]
    for i in range(13): a = 2*math.pi*i/13; e = V(math.sin(a), 0, math.cos(a)); flor(m, V(0, 1.02, .05) + e*V(.225, 0, .215) - Y*.05*math.cos(a), uni(e + Y*.35), .080, 5, *((R3, R1), (B1, B0), (S2, S0))[i % 3])                                     # su collar
    pieza(m, 'CachorraCab')                                                                                             # desde el cuello
    cara = lambda d: d[2] > .30 and abs(d[0]) < .34; pelo((0, .30, .03), (.37, .33, .34), 78, .22, .100, abajo=V(0, -.5, -1), claro=cara, corta=lambda d: not (d[2] > .62 and d[1] < .30))
    m.loft([ovalo(V(0, y, z), X, Y, a, b, n=12, p=2.3, fase=.5) for z, y, a, b in ((.18, .22, .23, .19), (.32, .205, .195, .150), (.45, .200, .150, .115), (.53, .205, .105, .080), (.56, .210, .05, .04))], lambda u, k, c, n: mz(B1, B0, sube(n, .5, .4, .2)), 'Tela', jit=.05); m.gema(V(0, .285, .545), uni(V(0, .5, 1)), .062, .042, R4, 'Pelo', n=10)
    m.loft([ovalo(V(0, y, z), X, Y, a, b, n=10, p=2.3, fase=.5) for z, y, a, b in ((.20, .07, .15, .05), (.34, .045, .13, .048), (.46, .045, .09, .036), (.50, .050, .03, .014))], lambda u, k, c, n: mz(B1, B0, sube(n)), 'Tela', jit=.05); petalo(m, V(0, .085, .32), uni(V(0, -.30, 1)), Y, .25, .080, H.LENGUA2, H.LENGUA, dobla=-.5)
    for sg in (1, -1):
        P = [V(sg*(.150 + .105*math.cos(t)), .395 + .070*math.sin(t), .345 - .05*abs(math.cos(t) + .2)) for t in np.linspace(math.pi*.97, .03*math.pi, 7)]; m.tubo(P, [.010, .019, .023, .024, .023, .019, .010], R4*.6, 'Pelo', n=6)      # los ojos: dos arcos contentos
        [m.tubo([P[k], P[k] + V(sg*(.02 + .02*k), .055, .03)], [.012, .003], R4*.6, 'Pelo', n=4) for k in ((5, 6) if sg > 0 else (5, 6))]; m.gema(V(sg*.250, .270, .285), uni(V(sg*.7, 0, .7)), .056, .012, R2, 'Tela', n=9)
        for k in range(16): u = k/15; f_ = k % 3 - 1; petalo(m, V(sg*(.27 + .11*math.sin(u*2.2)), .50 - .42*u, .02 + .075*f_), uni(V(sg*(.65 - .75*u), -1, .08*f_)), uni(V(sg, .35, .1)), .25, .112, *((R4, R2), (R3, R1), (R3, R1))[k % 3], dobla=-.10)      # las orejas caídas, más oscuras
    for i in range(9): a = -1.25 + 2.5*i/8; flor(m, V(math.sin(a)*.30, .62 - .10*a*a*.5, .02 + .10*math.cos(a)), uni(V(math.sin(a)*.8, 1, .55)), .105 if i != 4 else .15, 6, *((S2, S0), (R3, R1), (B1, B0))[i % 3], capas=2)                           # la corona
    pieza(m, 'CachorraCola')
    for k in range(40): u = k/39; a = k*2.4; p = V(0, .62*u**1.1, -.20*math.sin(u*2.4)); petalo(m, p, uni(V(math.cos(a)*.55, 1 - .3*u, math.sin(a)*.55)), uni(V(math.cos(a), -.2, math.sin(a))), .27*(1.05 - .35*u), .115, *TON[(0, 1, 1, 2)[k % 4]], dobla=.12)

# ============================================================================== Guardiana
def guardiana(m):
    """Sus girasoles, su tutor, la cadena de margaritas, el palo de mayo y el macetero donde planta al que se porta mal."""
    RO.girasol(m, V(0, 0, 0), Z, Y, 1.0); _llama(m, 'Escudo', 'Girasol'); RO.tutor(m, V(0, 0, 0), Z, Y); _llama(m, 'Lanza', 'Tutor')
    pieza(m, 'GirasolP'); q = rama_(m, [V(0, -.08, 0), V(.05, .26, -.02), V(-.04, .56, -.03), V(0, .86, -.05), V(0, .98, .01)], .060, .042, n=8); monton(m, .28, .12, random.Random(6))      # el que crece en el suelo; su cara, a un bloque de alto
    for i, (t, a) in enumerate(((.16, .3), (.30, 2.9), (.46, .1), (.60, 3.3))): hoja(m, q(t), uni(V(math.cos(a), .45, math.sin(a) + .2)), Y, .44 - .04*i, .155, V3, (V1, V0)[i % 2], dobla=-.32)
    def cabeza_(c, N, k, U=Y):
        N = uni(N); U = uni(np.asarray(U, float) - N*np.dot(U, N)); S = np.cross(U, N); P_ = lambda a: S*math.cos(a) + U*math.sin(a)
        for i in range(9): a = 2*math.pi*i/9; hoja(m, c + P_(a)*.17*k - N*.03*k, uni(P_(a) - N*.25), N, .20*k, .075*k, V3, V1, dobla=.05, nervio=False)
        for capa, (n_, L, ab, a_, b_) in enumerate(((15, .235, .05, S3, S1), (15, .20, .30, S2, S0))): [petalo(m, c + P_(a)*.185*k + N*.012*capa*k, uni(P_(a) + N*ab), N, L*k, .066*k, a_, b_, dobla=-.10) for a in (2*math.pi*(i + .5*capa)/n_ for i in range(n_))]
        o = lambda r, z: np.array([c + P_(a)*r*k + N*z*k for a in np.linspace(0, 2*math.pi, 21)[:-1]]); m.loft([o(.19, -.04), o(.215, .0), o(.20, .04), o(.12, .062), o(.01, .068)], lambda u, kk, cc, n: mz(T3, T1, sube(n, .4, .3, .3)), 'Pelo', (True, True), jit=.05)
        for i in range(60): r = .0225*math.sqrt(i + .5); a = i*2.39996; m.gema(c + P_(a)*r*k + N*float(np.interp(r, (0, .12, .20), (.066, .060, .040)))*k, N, .013*k, .014*k, (T3*.7, T1, S3)[i % 3], 'Pelo', n=5, jit=.05)
    cabeza_(V(0, 1.02, .05), V(0, .12, 1), 1.18)
    pieza(m, 'Sombra')                                                                                                  # el fortín: un girasol tan alto que hace de quitasol
    q = rama_(m, [V(0, -.10, 0), V(.06, .70, .03), V(-.05, 1.40, -.02), V(0, 2.05, 0)], .085, .060, n=9); monton(m, .46, .18, random.Random(9))
    for i, (t, a) in enumerate(((.14, .5), (.24, 2.6), (.36, 4.5), (.50, 1.5), (.62, 3.7))): hoja(m, q(t), uni(V(math.cos(a), .42, math.sin(a))), Y, .74 - .07*i, .24, V3, (V1, V0)[i % 2], dobla=-.32)
    c = V(0, 2.12, 0); ov = lambda r, y: np.array([c + V(math.cos(a)*r, y, math.sin(a)*r) for a in np.linspace(0, 2*math.pi, 25)[:-1]])
    for capa, (n_, L, w, ab, a_, b_) in enumerate(((18, 1.02, .185, -.32, S3, S1), (18, .88, .175, -.10, S2, S0))): [petalo(m, c + V(math.cos(a), 0, math.sin(a))*.42 + Y*.02*capa, uni(V(math.cos(a), ab, math.sin(a))), Y, L, w, a_, b_, dobla=.10) for a in (2*math.pi*(i + .5*capa)/n_ for i in range(n_))]
    m.loft([ov(.10, -.10), ov(.40, -.07), ov(.50, .0), ov(.47, .07), ov(.28, .13), ov(.02, .15)], lambda u, k, cc, n: mz(V3, V1, .4) if n[1] < -.2 else mz(T3, T1, sube(n, .35, .3, .2)), 'Pelo', (True, True), jit=.05); [m.gema(c + V(math.cos(i*2.39996), 0, math.sin(i*2.39996))*.052*math.sqrt(i + .5) + Y*float(np.interp(.052*math.sqrt(i + .5), (0, .28, .47), (.150, .130, .075))), Y, .028, .030, (T3*.7, T1, S3)[i % 3], 'Pelo', n=5) for i in range(78)]
    pieza(m, 'Guirnalda'); T = np.linspace(0, 2*math.pi, 33); m.tubo([V(math.sin(a)*.40, .02*math.sin(a*8), math.cos(a)*.40) for a in T], [.030]*33, tallo, 'Tela', n=6, tapas=(False, False), jit=.05)
    for i in range(12): a = 2*math.pi*i/12; o = V(math.sin(a), 0, math.cos(a)); margarita(m, o*.42 + Y*.02*(i % 2), uni(o + Y*.45), .125, 11) if i % 3 else flor(m, o*.42, uni(o + Y*.4), .135, 6, R2, R0, capas=2); hoja(m, o*.40, uni(V(o[2], -.3, -o[0]) + o*.5), uni(o + Y), .16, .052, V3, V1, dobla=-.2)
    pieza(m, 'Mayo'); m.tubo([V(0, y, 0) for y in np.linspace(-.12, 2.72, 13)], [mz(.052, .038, i/12) for i in range(13)], lambda u, k, c, n: mz(*((R3, R1) if (int(u*12) + k // 2) % 2 else (B1, B0)), sube(n, .55, .3, .3)), 'Tela', n=10, jit=.03); monton(m, .34, .14, random.Random(12))      # palo de dulce, y arriba un girasol
    cabeza_(V(0, 2.92, .05), V(0, .10, 1), 1.10); cabeza_(V(0, 2.92, -.07), V(0, .10, -1), 1.10); [hoja(m, V(0, 2.62, 0), uni(V(math.cos(a), -.1, math.sin(a))), Y, .30, .095, V3, V1, dobla=-.3) for a in np.linspace(0, 2*math.pi, 7)[:-1]]; [flor(m, V(math.cos(a), 0, math.sin(a))*.26 + Y*2.50, uni(V(math.cos(a), .3, math.sin(a))), .095, 5, *((R3, R1), (B1, B0))[i % 2]) for i, a in enumerate(np.linspace(0, 2*math.pi, 11)[:-1])]
    for n, a_, b_ in (('CintaR', R3, R1), ('CintaS', S2, S0), ('CintaV', V2, V0)): pieza(m, n); m.caja(V(.5, 0, 0), X, Y, Z, (.52, .075, .008), mz(a_, b_, .72), 'Tela', b=.1, jit=.03)      # un tramo de cinta, de un bloque de largo
    pieza(m, 'Maceta'); g_ = lambda u, k, c, n: mz(RO.Q3, RO.Q1, sube(n, .5, .4, .2)); o = lambda r, y: ovalo(V(0, y, 0), X, Z, r, r, n=20, p=2.05, fase=.5)      # radio .60 arriba, .80 de alto
    m.loft([o(r, y) for r, y in ((.40, .0), (.44, .03), (.545, .56), (.555, .57))], g_, 'Metal', (True, False), jit=.03); m.loft([o(r, y) for r, y in ((.555, .56), (.625, .57), (.635, .77), (.60, .80), (.555, .79))], g_, 'Metal', jit=.03); m.loft([o(.555, .79), o(.53, .70), o(.01, .72)], tierra, 'Pelo', (False, True), hueco=True, jit=.08); f = superficie(lambda x, y: V(math.sin(x/.5)*.5, y, math.cos(x/.5)*(.44 + .105*(y - .03)/.53)), lambda x, y: V(0, y, 0)); RO.huella(m, f, 0, .29, .16, K0, alto=.020, mat='Tela')
    for i in range(22): a = 2*math.pi*i/22; m.gema(V(math.sin(a)*.632, .67, math.cos(a)*.632), V(math.sin(a), 0, math.cos(a)), .034, .014, RO.E1, 'Metal', n=6)

def _llama(m, viejo, nuevo): m.piezas[nuevo] = m.piezas.pop(viejo); m.orden[m.orden.index(viejo)] = nuevo; m.act = nuevo

# ============================================================================== Rastreadora
def rastreadora(m):
    """Lo que dispara: pipas de girasol, ajíes y dientes de león; y lo que salta: el sobre de semillas vacío y la cáscara."""
    ba = lambda z, a, b: ovalo(V(0, 0, z), X, Y, a, b, n=10, fase=.5); ray = lambda u, k, c, n: K0 if (k + 1) % 5 in (0, 1) and abs(n[2]) < .8 else mz(T3*.55, T2, sube(n, .4, .4, .1))
    pieza(m, 'Pipa'); m.loft([ba(z, a, b) for z, a, b in ((-.24, .030, .022), (-.18, .082, .050), (-.06, .108, .064), (.08, .088, .054), (.18, .046, .032), (.26, .004, .004))], ray, 'Piel', jit=.03)
    pieza(m, 'Sobre'); m.caja(V(0, 0, 0), X, Y, Z, (.125, .165, .016), B1, 'Tela', b=.15, jit=.02); m.caja(V(0, .125, 0), X, Y, Z, (.127, .034, .018), R2, 'Tela', b=.15, jit=.02); m.caja(V(0, -.130, 0), X, Y, Z, (.127, .024, .018), V2, 'Tela', b=.15, jit=.02)      # con su dibujo: la flor que iba a salir
    for sg in (1, -1): flor(m, V(0, -.005, sg*.020), V(0, 0, sg), .078, 9, S2, S0, cen=T2, abre=.05, k_cen=.40, w=.32)
    [petalo(m, V(x, .160, 0), uni(V(x*2, 1, .3*(i % 2*2 - 1))), Z, .06, .030, K2, B0) for i, x in enumerate((-.09, -.03, .03, .09))]
    pieza(m, 'Cascara'); m.loft([np.array([V(x*w, .035*(1 - x*x)*h - .01, z) for x in np.linspace(-1, 1, 6)] + [V(x*w*.8, .035*(1 - x*x)*h - .022, z) for x in np.linspace(1, -1, 6)]) for z, w, h in ((-.15, .012, .2), (-.09, .056, .9), (.0, .068, 1.1), (.09, .046, .8), (.15, .004, .1))], lambda u, k, c, n: (K0 if k in (1, 3) else T3) if n[1] > 0 else K2, 'Piel', jit=.03)
    pieza(m, 'Aji'); m.tubo([V(0, 0, -.20), V(0, .012, -.08), V(0, .004, .06), V(0, -.030, .18), V(0, -.085, .27)], [.052, .068, .058, .036, .005], lambda u, k, c, n: mz(c_('#8e1010')[0], c_('#ff4a26')[0], sube(n, .5, .5, .1)), 'Piel', n=9, jit=.04); m.loft([ba(z, r, r) for z, r in ((-.25, .020), (-.225, .056), (-.185, .062), (-.170, .040))], tallo, 'Tela', jit=.04); m.tubo([V(0, 0, -.24), V(.012, .03, -.30), V(.034, .05, -.34)], [.016, .013, .012], V2, 'Tela', n=6)
    pieza(m, 'Vilano'); m.tubo([V(0, -.44, 0), V(0, 0, 0)], [.010, .008], B1, 'Tela', n=4); m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=6, fase=.5) for y, r in ((-.60, .004), (-.54, .030), (-.46, .022), (-.42, .006))], T2, 'Pelo', jit=.03)
    for i in range(14): a = 2*math.pi*i/14; o = V(math.cos(a), .42 + .18*(i % 2), math.sin(a)); m.mechon(V(0, 0, 0), uni(o), .30, .030, .006, B0, W, arriba=Y, quilla=.6, mat='Tela', perfil=((0, .25), (.55, .5), (.85, 1), (1, .3)))
    pieza(m, 'Panadero'); g = math.pi*(3 - math.sqrt(5)); bola(m, V(0, 0, 0), .10, T1, 'Pelo', n=8)                              # el diente de león entero: en Chile, un panadero
    for i in range(70): y = 1 - 2*(i + .5)/70; q = math.sqrt(1 - y*y); d = V(q*math.cos(g*i), y, q*math.sin(g*i)); m.tubo([d*.09, d*.34], [.007, .005], B1, 'Tela', n=3); s, n_ = marco(d, Y if abs(d[1]) < .9 else X); [m.mechon(d*.34, uni(d*.55 + s*math.cos(a) + n_*math.sin(a)), .115, .024, .005, B0, W, arriba=d, quilla=.6, mat='Tela', perfil=((0, .3), (.8, 1), (1, .3))) for a in (0, 1.57, 3.14, 4.71)]
    pieza(m, 'Mira'); T = np.linspace(0, 2*math.pi, 31); m.tubo([V(math.sin(a)*.40, math.cos(a)*.40, 0) for a in T], [.026]*31, V2, 'Tela', n=5, tapas=(False, False))                          # la mira: una corona de flores con cuatro marcas
    for i in range(12): a = 2*math.pi*i/12; o = V(math.sin(a), math.cos(a), 0); [margarita(m, o*.40 + V(0, 0, sg*.02), V(0, 0, sg), .085 if i % 3 else .120, 9) if i % 3 else flor(m, o*.40 + V(0, 0, sg*.02), V(0, 0, sg), .125, 6, R3, R1) for sg in (1, -1)]
    for a in (0, math.pi/2, math.pi, 1.5*math.pi): o = V(math.sin(a), math.cos(a), 0); m.caja(o*.24, o, V(o[1], -o[0], 0), Z, (.095, .020, .016), c_('#ff3a4a')[0], 'Amor', b=.2)
    m.gema(V(0, 0, .0), Z, .038, .020, W, 'Amor', n=8, h2=.02)

TOPES = dict(Cayado=4200, Campana=900, Salmon=1300, Ola=1300, Regadera=2300, Paraflor=1700, Florona=2200, Huesote=2300, Vina0=700, Vina1=700, Vina2=600, Nalca=1350, Cacto0=1100, Cacto1=900, Perrito=900, PerritoC=1000, PerritoM=420, Cachorra=5200, CachorraCab=4400, CachorraCola=1000, Girasol=1900, Tutor=1300, GirasolP=1500, Sombra=2700, Guirnalda=1500, Mayo=2600, Maceta=1300,
             Mata0=420, Mata1=460, Mata2=480, Mata3=560, Panadero=1300, Mira=1500, Vilano=120, Abeja=1100, Florcita0=110, Florcita1=150, Florcita2=150)      # triángulos: los que salen de a varios, más livianos
def aliviar(m):
    """Cada pieza, a su tope. El alfa (mate, metal o brillo) se cuida solo: no se mezcla."""
    from maine_coon_juego import color_final
    for n, tope in TOPES.items():
        P, N, C, I, de = [], [], [], [], []
        for p, no, c, mt in m.piezas[n]['caras']:
            col, al = color_final(m, c, mt); b = len(P)
            for x in p: P.append(x); N.append(no); C.append((*col, al)); de.append((np.asarray(c, float), mt))
            I += [(b, b + a, b + a + 1) for a in range(1, len(p) - 1)]
        if len(I) <= tope: continue
        P, N, c8, I = np.array(P, np.float32), np.array(N, np.float32), np.round(np.array(C)*255).astype(np.uint8), np.array(I, np.uint32); llave = {}
        for k, q in enumerate(c8): llave.setdefault(tuple(int(z) for z in q), de[k])
        p, no, co, jo, ind = m._aligerar(P, N, c8, np.zeros(len(P), int), I, tope, {0: 1.0}, 40, False, ()); K_ = np.array(list(llave)); V_ = list(llave.values()); m.piezas[n]['caras'] = []; m.act = n
        for t in ind: c, mt = V_[int((np.abs(K_ - co[t[0]].astype(int))*(1, 1, 1, 9)).sum(1).argmin())]; m.cara(p[t], no[t[0]], c, mt)
def sin_luz(m):
    """El pétalo, el rocío y las alas no brillan solos en el juego: por luces, quedaban casi negros (igual que en golden_retriever_hembra_juego.py)."""
    for n, k in (('Petalo', 1.12), ('Rocio', 1.3), ('Ala', 1.3)): q = m.mats[n]; q['emis'] = None; q['base'] = tuple(min(1, x*k) for x in q['base'])
def construir(alivia=True):
    RO.pal(); m = Modelo('GoldenHembraEfectos', 5); VI.materiales_vivos(m); sin_luz(m); suelto(m); cayado(m); abeja(m); salmon(m); agua(m); flores_grandes(m); enredadera(m); cactos(m); perritos(m); cachorra(m); RO.pal(clase='guardian'); guardiana(m); RO.pal(clase='rastreador'); rastreadora(m)
    if alivia: aliviar(m)
    return m
if __name__ == '__main__':
    m = construir(); sal = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(SAL); escribir(m, sal); print(sal, {n: sum(len(f[0]) - 2 for f in m.piezas[n]['caras']) for n in m.orden})
