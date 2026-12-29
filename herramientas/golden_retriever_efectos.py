"""Las piezas sueltas de las habilidades del Golden Retriever chamán: arte3d/vivos/perro_golden_retriever/efectos.glb (las usa juego3d/habilidades/recetas_golden.gd).

    python3 herramientas/golden_retriever_efectos.py

Todo sale de él: el tótem es su bastón en grande, el espíritu que aúlla tiene su misma cabeza, el roble que cae es una pata de perro hecha de madera y las runas del círculo son su
huella, una hoja, una gota y el sol. Medidas en bloques; miran hacia +Z. Cada pieza es una malla de caras planas con su color en el vértice (alfa: 1 = mate, .8 = metal, menos de
.55 = brilla).
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from golden_retriever_ropa import *
import golden_retriever_vivo as G, golden_retriever_ropa as RO
from golden_retriever_ropa import mz, bola, aro, uni, V, ovalo, superficie, curva
from maine_coon_efectos import escribir
from prismas import Modelo, marco

SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte3d', 'vivos', 'perro_golden_retriever', 'efectos.glb')
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
M0, M1, M2, M3, M4 = c_('#dfb07a', '#ad7845', '#80532c', '#57361d', '#342012')
H0, H1, H2, H3 = c_('#d6f29a', '#8fce5c', '#4f9a45', '#2c6637')                                                       # hojas
A0, A1, A2, A3 = c_('#f2fcff', '#9adcf5', '#4aa9de', '#2468a8')                                                       # agua
T0, T1, T2 = c_('#9a7450', '#6f4f34', '#46301f')                                                                      # tierra
W = V(1, 1, 1)
def corteza(b=.42): return lambda u, k, c, n: mz(M3, M0, min(1, max(0, b + .30*n[1] + .18*(k % 2) + .18*n[2])))
def follaje(m, c, r, n, az, w=.075, L=.17, cols=None):
    """Una bola de hojas que miran hacia afuera, sobre un corazón oscuro para que no se vea hueca."""
    bola(m, c, (r*.80, r*.74, r*.80), H3, 'Tela', n=9, jit=.08); g = math.pi*(3 - math.sqrt(5))
    for i in range(n):
        y = 1 - 2*(i + .5)/n; q = math.sqrt(1 - y*y); d = V(q*math.cos(g*i), y, q*math.sin(g*i))
        if y < -.75: continue
        e = uni(d*.55 + V(az.uniform(-.5, .5), .35 + .5*y, az.uniform(-.5, .5))); hoja(m, c + d*r*.66, e, d, L*az.uniform(.8, 1.25), w*az.uniform(.8, 1.15), H3, (cols or (H1, H0, H2, H1))[i % 4], dobla=-.35, nervio=False)

def totem_(m):
    """Su bastón en grande: la misma cara tallada, sobre un tronco con sus marcas, plantado con raíces. Primero crece el tronco y al final brotan las hojas."""
    az = random.Random(4); RO.totem(m, V(0, 0, 0), Y, Z, largo=(-.02, .62), k=2.05, brota=1.25); q = m.piezas['Totem']; q['caras'] = [f for f in q['caras'] if np.mean(np.asarray(f[0])[:, 1]) > -.12]; m.act = 'Totem'
    S = [ovalo(V(.02*math.sin(y*6), y, .02*math.cos(y*5)), X, Z, r, r*.94, n=11, p=2.4, fase=.5) for y, r in ((-.10, .215), (.02, .200), (.10, .165), (.22, .148), (.38, .140), (.52, .146), (.60, .160))]; m.loft(S, corteza(), 'Cuero', jit=.07)
    for y, c in ((.150, R1), (.185, K0), (.500, E1), (.535, K0)): m.loft([ovalo(V(0, y + d, 0), X, Z, r, r, n=12, fase=.5) for d, r in ((-.016, .158), (0, .170), (.016, .158))], c, 'Tela', jit=.04)
    f = superficie(lambda x, y: V(x, y, .145), lambda x, y: V(0, y, 0)); RO.huella(m, f, 0, .335, .085, K0, alto=.018, mat='Cuero')
    for i in range(7):                                                                                                  # raíces que lo agarran al suelo
        t = 2*math.pi*i/7 + .2; e = V(math.cos(t), 0, math.sin(t)); s = V(-e[2], 0, e[0])*az.uniform(-.12, .12); m.tubo([e*.10 + V(0, .14, 0), e*.22 + V(0, .06, 0), e*.36 + s + V(0, .035, 0), e*.52 + s*2 + V(0, -.05, 0)], [.075, .058, .036, .012], corteza(.36), 'Cuero', n=7, jit=.07)
    for t, y in ((.7, .03), (2.4, .05), (4.2, .02), (5.4, .06)): RO.hoja(m, V(math.cos(t)*.24, y, math.sin(t)*.24), uni(V(math.cos(t), .9, math.sin(t))), Y, .16, .055, H3, H1, dobla=-.2)

def semillas(m):
    """La semilla dorada, el brote que nace y las hojas y flores sueltas."""
    m.pieza('Semilla', (0, 0, 0)); m.loft([ovalo(V(0, y, 0), X, Z, r, r*.72, n=10, p=2.2, fase=.5) for y, r in ((-.120, .012), (-.095, .052), (-.030, .086), (.045, .078), (.105, .040), (.150, .006))], lambda u, k, c, n: mz(O2, O0, min(1, max(0, .4 + .4*n[1] + .25*n[2] + .1*(k % 2)))), 'Metal', jit=.05)
    for sg in (1, -1): hoja(m, V(sg*.012, .13, 0), V(sg*.8, .8, .2), Z, .13, .042, H2, H0, dobla=-.25)
    m.pieza('Hoja', (0, 0, 0)); hoja(m, V(0, -.5, 0), Y, Z, 1.0, .34, H2, H0, dobla=.16)
    m.pieza('HojaO', (0, 0, 0)); hoja(m, V(0, -.5, 0), Y, Z, 1.0, .34, *c_('#c9722a', '#ffc46b'), dobla=.16)
    m.pieza('Planta', (0, 0, 0)); m.tubo([V(0, -.02, 0), V(.02, .16, .01), V(-.01, .34, 0), V(.01, .46, .02)], [.030, .026, .020, .015], c_('#6fae4c')[0], 'Tela', n=7)
    for y, t, L in ((.10, .2, .25), (.16, 3.3, .24), (.26, 1.7, .22), (.31, 4.8, .20)): e = V(math.cos(t), .75, math.sin(t)); hoja(m, V(0, y, 0), uni(e), Y, L, L*.32, H2, H0, dobla=-.35)
    co = c_('#fff3d6', '#ffd0dc')
    for k in range(7): a = 2*math.pi*k/7; hoja(m, V(.01, .47, .02), uni(V(math.cos(a), .45, math.sin(a))), Y, .19, .075, co[1], co[0], nervio=False, dobla=.12)
    m.gema(V(.01, .50, .02), Y, .055, .045, O1, 'Pelo', n=9)
    for i, c in enumerate(c_('#fff3d6', '#ffd0dc', '#ffe58a')):
        m.pieza(f'Flor{i}', (0, 0, 0))
        for k in range(6): a = 2*math.pi*k/6; hoja(m, V(0, 0, 0), uni(V(math.cos(a), .40, math.sin(a))), Y, .50, .20, mz(c, c_('#d0866a')[0], .25), c, nervio=False, dobla=.12)
        m.gema(V(0, .05, 0), Y, .14, .11, O1, 'Pelo', n=8)
    m.pieza('Patita', (0, 0, 0))                                                                                        # la huella de luz del Toque sanador, parada mirando a +Z
    for x, y, r, a in ((0, -.13, .25, 1.0), (-.29, .10, .105, 1.0), (-.105, .25, .115, 1.0), (.105, .25, .115, 1.0), (.29, .10, .105, 1.0)): m.gema(V(x, y, 0), Z, r, .075, W, 'Brote', n=12, h2=.075, aplana=.84 if r > .2 else 1.2, arriba=Y)

def rio(m):
    """El pez del río (la cola aparte, que se mueve), la ola con su espuma y la gota."""
    m.pieza('Pez', (0, 0, 0)); co = lambda u, k, c, n: mz(A2, A0, min(1, max(0, .16 + .62*max(0, -n[1]) + .34*max(0, n[1])*.5 + .10*(k % 2)))) if n[1] < .35 else mz(A3, A1, min(1, max(0, .35 + .4*n[1])))
    m.loft([ovalo(V(0, y, z), X, Y, a, b, n=12, p=2.2, fase=.5) for z, y, a, b in ((-.42, .02, .035, .060), (-.30, .015, .070, .115), (-.12, 0, .135, .190), (.08, 0, .175, .225), (.26, -.005, .170, .205), (.40, -.012, .125, .150), (.48, -.022, .075, .085), (.505, -.026, .040, .045))], co, 'Piel', jit=.06)
    for i in range(6): z = -.22 + .10*i; u = i/5; hoja(m, V(0, .165 + .05*math.sin(math.pi*u), z), uni(V(0, .75, -.75)), X, .22 - .02*abs(i - 2), .055, A3, A0, nervio=False, pliegue=.1)                                                                                                     # la aleta de arriba
    for sg in (1, -1):
        for k, (L, y) in enumerate(((.30, -.05), (.26, -.10), (.20, -.15))): hoja(m, V(sg*.150, y, .20 - .03*k), uni(V(sg*.85, -.35, -.75)), Y, L, .060, A2, A0, nervio=False, pliegue=.15)
        m.gema(V(sg*.128, .050, .350), uni(V(sg, .15, .55)), .062, .030, c_('#0c1020')[0], 'Pelo', n=10); m.gema(V(sg*.150, .074, .372), uni(V(sg, .3, .6)), .020, .016, W, 'Brillo', n=6)
        m.trazo([(V(sg*.160, .06, .245), V(sg, 0, .2)), (V(sg*.168, -.03, .235), V(sg, 0, .2)), (V(sg*.150, -.11, .250), V(sg, 0, .2))], .012, .008, A3, 'Piel', lambda w: .4 + math.sin(math.pi*w)*.8)                                                                     # la agalla
        m.tubo([V(sg*.055, -.050, .490), V(sg*.105, -.095, .500), V(sg*.150, -.110, .455)], [.012, .009, .003], A0, 'Piel', n=5)                                                         # los bigotes, de abuelo del río
        for i in range(3):
            for j in range(2 + i % 2): m.gema(V(sg*(.150 - .02*i), .03 - .085*j + .04*(i % 2), .10 - .13*i), uni(V(sg, .1, 0)), .048, .010, mz(A1, A0, .5), 'Piel', n=6, h2=.004)                              # escamas
    m.pieza('PezCola', (0, .02, -.40))
    for y, L in ((1.0, .42), (.45, .34), (-.10, .28), (-.62, .34), (-1.1, .42)): hoja(m, V(0, .02, -.40), uni(V(0, y, -1)), X, L, .075, A2, A0, nervio=False, pliegue=.12)
    m.pieza('Ola', (0, 0, 0)); N = 13; pf = [(-.52, .00), (-.42, .20), (-.28, .44), (-.10, .66), (.10, .78), (.26, .75), (.35, .62), (.30, .53), (.20, .56), (.08, .47), (-.03, .30), (-.04, .13), (.10, .00)]      # la ola vista de lado (adelante, alto): se encrespa
    secs = []
    for i in range(N): u = i/(N - 1)*2 - 1; k = .30 + .70*max(0, 1 - u*u)**.55; secs.append(np.array([V(u*.72, y*k, z*(.55 + .45*k) - .16*u*u) for z, y in pf]))
    m.loft(secs, lambda u, k, c, n: mz(A3, A1, min(1, max(0, .12 + c[1]*.75 + .18*(k % 2)))) if k < 8 else mz(A3, A2, min(1, max(0, .3 + c[1]*.6))), 'Piel', jit=.05)
    az = random.Random(8)
    for i in range(17): u = i/16*2 - 1; k = .30 + .70*max(0, 1 - u*u)**.55; r = az.uniform(.045, .082)*(.6 + .4*k); bola(m, V(u*.70, .80*k + az.uniform(-.03, .03), .20*(.55 + .45*k) - .16*u*u + az.uniform(-.05, .12)), (r*1.15, r, r*1.1), A0, 'Brillo' if i % 4 == 0 else 'Piel', n=7, jit=.03)
    for i in range(9): u = i/8*2 - 1; k = .30 + .70*max(0, 1 - u*u)**.55; r = az.uniform(.035, .060); bola(m, V(u*.68, .02, .20 - .16*u*u + az.uniform(-.03, .06)), (r*1.5, r*.7, r), A0, 'Piel', n=6, jit=.03)
    m.pieza('Gota', (0, 0, 0)); m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=8, p=2, fase=.5) for y, r in ((-.42, .02), (-.34, .22), (-.12, .34), (.10, .27), (.32, .12), (.56, .005))], lambda u, k, c, n: mz(A2, A0, min(1, max(0, .35 + .4*n[1] + .15*(k % 2)))), 'Piel', jit=.03)
    m.pieza('GotaV', (0, 0, 0)); m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=8, p=2, fase=.5) for y, r in ((-.42, .02), (-.34, .22), (-.12, .34), (.10, .27), (.32, .12), (.56, .005))], W, 'Brote', jit=.03)
    m.pieza('Nube', (0, 0, 0))                                                                                          # la nube, con forma de cabeza de perro: el hocico, las orejas caídas
    nu = lambda u, k, c, n: mz(c_('#7fb6de')[0], W, min(1, max(0, .42 + .62*n[1])))
    for p, r in (((0, 0, 0), (.62, .46, .54)), ((.40, .10, -.10), (.40, .34, .38)), ((-.40, .10, -.10), (.40, .34, .38)), ((0, .24, -.12), (.44, .34, .40)), ((0, -.06, .48), (.34, .24, .30)), ((.70, -.16, -.02), (.22, .38, .28)), ((-.70, -.16, -.02), (.22, .38, .28)), ((0, .04, -.46), (.46, .32, .32))): bola(m, V(*p), r, nu, 'Tela', n=12, jit=.03)
    m.gema(V(0, .02, .80), Z, .085, .05, c_('#5a92c4')[0], 'Tela', n=9)
    for sg in (1, -1): m.trazo([(V(sg*.10, .10, .60), V(0, .2, 1)), (V(sg*.19, .155, .565), V(0, .2, 1)), (V(sg*.28, .10, .545), V(0, .2, 1))], .022, .016, c_('#3f78ad')[0], 'Tela', lambda w: 1)                                                              # duerme, contenta

def bosque(m):
    """Raíces, espinas, corteza, los arbolitos que pelean y la gran pata de roble."""
    for i, (gi, al) in enumerate(((1.0, .92), (-1.25, .74), (.7, 1.10))):                                               # raíces que se enroscan al salir
        az = random.Random(30 + i); m.pieza(f'Raiz{i}', (0, 0, 0)); P = []
        for u in np.linspace(0, 1, 9): t = gi*u*4.4; r = .20*(1 - .55*u) + .10*math.sin(3*u); P.append(V(math.cos(t)*r - .20, al*(u**.8) - .10, math.sin(t)*r))
        m.tubo(P, [.105*(1 - u)**.75 + .008 for u in np.linspace(0, 1, 9)], corteza(.34), 'Cuero', n=8, jit=.08)
        for u in (.25, .5, .72): k = int(u*8); d = uni(P[k] + V(.20, 0, 0) - V(0, P[k][1], 0)); m.tubo([P[k], P[k] + d*.10 + V(0, .05, 0), P[k] + d*.16 + V(0, .14, 0)], [.034*(1 - u*.5), .020, .004], corteza(.3), 'Cuero', n=5); hoja(m, P[k] + d*.05, uni(d + V(0, .8, 0)), Y, .17, .058, H3, H1, dobla=-.25)
        hoja(m, P[-1], uni(P[-1] - P[-2]), Z, .16, .055, H2, H0)
    for i in range(2):                                                                                                  # zarzas: el tallo en arco y sus espinas
        az = random.Random(50 + i); m.pieza(f'Zarza{i}', (0, 0, 0)); sg = 1 - 2*i; P = [V(sg*(-.40 + .85*u), .74*math.sin(math.pi*min(1, u*1.02))**.8 - .06, .10*math.sin(5*u + i)) for u in np.linspace(0, 1, 9)]; verde = c_('#3f7a3a', '#86b95a')
        m.tubo(P, [.060 - .034*u for u in np.linspace(0, 1, 9)], lambda u, k, c, n: mz(verde[0], verde[1], min(1, max(0, .4 + .5*n[1]))), 'Tela', n=7, jit=.06)
        for k in range(1, 8):
            t = uni(P[k + 1] - P[k - 1]); S, N = marco(t)
            for j in range(3): a = 2.1*j + k*1.1; d = S*math.cos(a) + N*math.sin(a); m.mechon(P[k] + d*.03, uni(d + t*.35), .17, .034, .034, K1, K0, arriba=t, quilla=1, mat='Piel', perfil=((0, 1), (.4, .55), (1, 0)))
            if k % 2: hoja(m, P[k], uni(V(0, .6, 0) + S*sg), Y, .16, .055, H3, H1, dobla=-.2)
    m.pieza('Espina', (0, 0, 0)); m.loft([ovalo(V(.06*u*u, .92*u - .06, 0), X, Z, r, r, n=7, p=2, fase=.5) for u, r in ((0, .110), (.25, .088), (.55, .056), (.82, .024), (1, .002))], lambda u, k, c, n: mz(H3, K0, min(1, max(0, u*1.25 - .15 + .1*(k % 2)))), 'Piel', jit=.05)
    for k in range(5): t = 2*math.pi*k/5; hoja(m, V(math.cos(t)*.07, .02, math.sin(t)*.07), uni(V(math.cos(t), .55, math.sin(t))), Y, .22, .075, H3, H1, dobla=-.3)
    m.pieza('Placa', (0, 0, 0)); P = [(-.17, -.24), (.13, -.27), (.20, -.02), (.15, .22), (-.05, .28), (-.20, .10)]      # un pedazo de corteza, curvo, mirando a +Z
    m.loft([np.array([V(x*k, y*k, z - 1.1*x*x*k) for x, y in P]) for z, k in ((-.045, .96), (0, 1.0), (.045, .86))], corteza(.40), 'Cuero', jit=.07)
    for x in (-.09, 0, .09): m.tubo([V(x, -.19, .044 - 1.1*x*x), V(x*1.15 + .012, -.02, .054 - 1.2*x*x), V(x*.9, .17, .044 - 1.1*x*x)], [.014, .018, .010], M3, 'Cuero', n=5)
    hoja(m, V(.05, .10, .05), V(.7, .6, .4), Z, .15, .050, H3, H1); hoja(m, V(.03, .10, .05), V(-.5, .8, .4), Z, .12, .042, H3, H0)
    m.pieza('Arbol', (0, 0, 0)); az = random.Random(77)                                                                 # el arbolito: tronco con cara, copa de hojas; las ramas van aparte
    m.loft([ovalo(V(.02*math.sin(y*5), y, 0), X, Z, r, r*.92, n=10, p=2.4, fase=.5) for y, r in ((-.08, .250), (.04, .200), (.18, .155), (.42, .142), (.66, .155), (.84, .130), (.98, .090))], corteza(), 'Cuero', jit=.07)
    for i in range(6): t = 2*math.pi*i/6 + .3; e = V(math.cos(t), 0, math.sin(t)); m.tubo([e*.12 + V(0, .10, 0), e*.26 + V(0, .035, 0), e*.42 + V(0, -.05, 0)], [.060, .040, .012], corteza(.34), 'Cuero', n=6)
    for sg in (1, -1):
        m.gema(V(sg*.062, .560, .128), Z, .040, .020, M4, 'Cuero', n=9); m.gema(V(sg*.062, .562, .136), Z, .026, .020, W, 'Gema', n=8); m.tubo([V(sg*.020, .600, .142), V(sg*.070, .630, .136), V(sg*.115, .650, .105)], [.016, .018, .008], M3, 'Cuero', n=5)               # enojado, por ellos
    m.tubo([V(-.075, .430, .118), V(-.030, .455, .140), V(.030, .455, .140), V(.075, .430, .118)], [.010, .014, .014, .010], M4, 'Cuero', n=5); m.gema(V(0, .510, .150), Z, .024, .030, M1, 'Cuero', n=6)
    for c, r in ((V(0, 1.16, 0), .34), (V(.25, 1.00, .06), .23), (V(-.25, 1.02, -.02), .24), (V(.02, 1.02, -.24), .24), (V(-.04, 1.42, .02), .22)): follaje(m, c, r, 30, az)
    for i, (x, y, z) in enumerate(((.20, 1.24, .27), (-.22, 1.16, .24), (.05, 1.45, .20))): bola(m, V(x, y, z), (.050, .050, .050), (R1, R0, R1)[i], 'Piel', n=8, jit=.03)                                              # sus manzanas
    m.pieza('Rama', (0, 0, 0)); m.tubo([V(0, 0, 0), V(.16, .06, .02), V(.32, .02, .06), V(.46, .08, .10)], [.055, .050, .046, .055], corteza(), 'Cuero', n=7, jit=.07); bola(m, V(.52, .09, .11), (.105, .095, .100), corteza(.5), 'Cuero', n=9, jit=.06)      # el brazo, con su puño de nudos
    for d in (V(.5, .5, .6), V(.8, -.1, .5), V(.6, .7, -.2)): m.tubo([V(.52, .09, .11), V(.52, .09, .11) + uni(d)*.14], [.040, .022], corteza(.5), 'Cuero', n=6)
    for p, d in ((V(.18, .08, .02), V(.1, 1, .3)), (V(.30, .04, .05), V(-.2, .9, -.4)), (V(.40, .08, .08), V(.2, .9, .5))): hoja(m, p, uni(d), Z, .18, .060, H3, H1, dobla=-.25)
    pata(m)

def pata(m):
    """La Furia del roble: una pata de perro gigante, de madera, que baja del cielo. Las uñas son de oro y le crecen hojas. El suelo queda en y = 0."""
    m.pieza('Pata', (0, 0, 0)); az = random.Random(12)
    m.loft([ovalo(V(0, y, z), X, Z, a, b, n=14, p=2.5, fase=.5) for y, z, a, b in ((.02, .06, .50, .52), (.16, .08, .60, .62), (.40, .04, .56, .56), (.62, -.06, .44, .42), (.90, -.14, .36, .34), (1.30, -.18, .34, .32), (1.80, -.18, .37, .35), (2.30, -.16, .33, .31), (2.70, -.12, .20, .19))], corteza(.44), 'Cuero', jit=.08)
    for x, z, r in ((-.42, .40, .21), (-.15, .56, .235), (.15, .56, .235), (.42, .40, .21)):                            # los dedos
        d = uni(V(x*.6, 0, 1)); bola(m, V(x, .20, z), (r, r*.92, r*1.15), corteza(.52), 'Cuero', n=11, jit=.07); m.mechon(V(x, .17, z) + d*r*.95, uni(d + V(0, -.45, 0)), .24, .075, .070, O2, O0, arriba=Y, quilla=1, mat='Metal', perfil=((0, 1), (.45, .7), (1, 0)))
    for i in range(9):                                                                                                  # vetas y nudos
        t = 2*math.pi*i/9; r = .355; P = [V(math.cos(t + .10*math.sin(3*y))*r*k, y, math.sin(t + .10*math.sin(3*y))*r*k - .16) for y, k in ((.80, 1.10), (1.15, 1.0), (1.55, 1.04), (1.95, 1.06), (2.30, .95))]; m.tubo(P, [.012, .030, .036, .030, .010], corteza(.30), 'Cuero', n=5)
    for y, t in ((1.05, 1.2), (1.70, 2.2), (1.45, .4)): e = V(math.cos(t), 0, math.sin(t)); m.gema(V(0, y, -.17) + e*.33, e, .085, .040, M3, 'Cuero', n=8); m.gema(V(0, y, -.17) + e*.35, e, .045, .030, M4, 'Cuero', n=7)
    f = superficie(lambda x, y: V(x, y, .20), lambda x, y: V(0, y, -.17)); RO.sol(m, f, 0, 1.28, .20, alto=.026)
    for i in range(15): t = 2*math.pi*i/15 + .2*(i % 2); y = 2.35 + .22*(i % 3); follaje(m, V(math.cos(t)*.34*(1.15 - .12*(i % 3)), y, math.sin(t)*.34 - .14), .17, 12, az, .070, .17)
    for i in range(9): t = 2*math.pi*i/9; y = .72 + .10*(i % 3); hoja(m, V(math.cos(t)*.40, y, math.sin(t)*.38 - .10), uni(V(math.cos(t), .75, math.sin(t))), Y, .26, .085, H3, (H1, H0)[i % 2], dobla=-.3)

def runas(m):
    """Las del Círculo ancestral: piedras con una marca de luz. Y los terrones."""
    for i, que in enumerate(('huella', 'hoja', 'gota', 'sol')):
        az = random.Random(60 + i); m.pieza(f'Runa{i}', (0, 0, 0)); P = [(math.cos(t)*.23*az.uniform(.9, 1.08), .30 + math.sin(t)*.33*az.uniform(.94, 1.06)) for t in (2*math.pi*(k + .5)/9 for k in range(9))]; g0, g1 = c_('#8f9a94', '#4e5a58')
        m.loft([np.array([V(x*k, .30 + (y - .30)*k, z) for x, y in P]) for z, k in ((-.085, .86), (-.055, 1.0), (.050, 1.0), (.085, .84))], lambda u, k, c, n: mz(g1, g0, min(1, max(0, .45 + .4*n[1] + .2*n[2]))), 'Piel', jit=.07); z = .084
        if que == 'huella': [m.gema(V(x, .30 + y, z), Z, r, .018, W, 'Brote', n=9, h2=.004) for x, y, r in ((0, -.055, .082), (-.095, .050, .036), (-.034, .100, .040), (.034, .100, .040), (.095, .050, .036))]
        if que == 'hoja': m.loft([np.array([V(-w, .30 + y, z + .004), V(0, .30 + y, z + .018), V(w, .30 + y, z + .004), V(0, .30 + y, z - .01)]) for y, w in ((-.16, .008), (-.08, .070), (.02, .088), (.11, .045), (.17, .004))], W, 'Brote', jit=0)
        if que == 'gota': m.loft([ovalo(V(0, .30 + y, z), X, Z, r, .016, n=8, fase=.5) for y, r in ((-.13, .02), (-.10, .070), (-.03, .092), (.05, .066), (.16, .004))], W, 'Agua', jit=0)
        if que == 'sol':
            m.gema(V(0, .30, z), Z, .072, .020, W, 'Sol', n=12, h2=.004)
            for k in range(8): t = 2*math.pi*k/8; m.gema(V(math.cos(t)*.130, .30 + math.sin(t)*.130, z), Z, .026, .014, W, 'Sol', n=6, h2=.004)
        for x in (-.16, .15): hoja(m, V(x, .02, .04), uni(V(x*2, .9, .6)), Z, .16, .052, H3, H1, dobla=-.2)
    for i in range(3): az = random.Random(90 + i); m.pieza(f'Terron{i}', (0, 0, 0)); bola(m, V(0, 0, 0), (.5, .40 + .05*i, .45), lambda u, k, c, n: mz(T2, T0, min(1, max(0, .45 + .45*n[1]))), 'Piel', n=7, jit=.12)

def espiritu(m):
    """El Gran espíritu: su misma cabeza, con la boca abierta en un aullido y sin nada puesto. Va con el material de los seres de luz, que lo deja ver a través."""
    from bipedo import eje_giro
    q = G.construir(False, luz_=0); van = [n for n in q.orden if n.startswith(('Cabeza', 'Hocico', 'Nariz', 'Dientes', 'Colmillo', 'Mandibula', 'Lengua', 'OrejaM', 'Ojo', 'Patilla', 'Copete', 'Remolino', 'NucaP', 'Gola', 'Gorja', 'Ceja', 'Cuello', 'Parpado')) and not n.startswith('ParpadoB')]
    boca = {'Mandibula', 'DientesB', 'Lengua0', 'Lengua1', 'Lengua2'}; pm = np.asarray(q.piezas['Mandibula']['pivote'], float); R = eje_giro(X, math.radians(27)); pc = np.asarray(q.piezas['Cabeza']['pivote'], float); m.pieza('Espiritu', (0, 0, 0)); P, N, C, J, I = [], [], [], [], []; EL = G.MC
    for n in van:
        for p, no, c, mt in q.piezas[n]['caras']:
            r = G.ranura_de(mt)
            if r not in ('', 'var_ojos_0', 'sin_casco', 'sin_armadura') or mt.startswith('Brillo'): continue
            p = np.asarray(p, float); no = np.asarray(no, float)
            if n in boca: p = pm + (p - pm) @ R.T; no = R @ no
            if n.startswith('Parpado'):                                                                                  # los ojos cerrados: el párpado baja
                l = n[-1]; ce, n_, la, ar, R0 = EL.EJE_OJO[l]; ce = np.asarray(ce)*q.escala; Q = eje_giro(np.asarray(la, float), math.radians(54)); p = ce + (p - ce) @ Q.T; no = Q @ no
            b = len(P); P += list(p); N += [no]*len(p); C += [(*np.clip(np.asarray(c, float), 0, 1), 1.0)]*len(p); J += [q.orden.index(n)]*len(p); I += [(b, b + a, b + a + 1) for a in range(1, len(p) - 1)]
    P, N, C, J, I = np.array(P, np.float32), np.array(N, np.float32), np.array(C), np.array(J), np.array(I, np.uint32); c8 = np.round(np.clip(C, 0, 1)**(1/2.2)*255).astype(np.uint8); pe = {i: (2.2 if n.startswith(('Nariz', 'Hocico', 'Mandibula', 'Colmillo', 'Parpado')) else 1.5 if n.startswith(('Cabeza', 'Oreja')) else .7) for i, n in enumerate(q.orden)}
    p, no, co, jo, ind = q._aligerar(P, N, c8, J, I, 5200, pe, 46, True, ())
    for t in ind: m.cara(p[t] - pc, no[t[0]], (co[t[0], :3]/255.0)**2.2/.57, 'Pelo')

def _llama(m, viejo, nuevo):
    """Una pieza que hizo la ropa, con el nombre que le toca acá."""
    m.piezas[nuevo] = m.piezas.pop(viejo); m.orden[m.orden.index(viejo)] = nuevo; m.act = nuevo
def playa(m):
    """Lo del Guardián, que es salvavidas: su tabla y su lanza (de luz cuando se multiplican), el flotador con el que saca a la gente del agua, el quitasol y la bandera de los puestos."""
    RO.tabla_rescate(m, V(0, 0, 0), Z, Y, 1.0); _llama(m, 'Escudo', 'Tabla'); RO.lanza(m, V(0, 0, 0), Z, Y); _llama(m, 'Lanza', 'LanzaL')
    n = 32; m.pieza('Flotador', (0, 0, 0)); m.tubo([V(math.sin(2*math.pi*k/n)*.40, 0, math.cos(2*math.pi*k/n)*.40) for k in range(n + 1)], [.118]*(n + 1), lambda u, k, c, nn: mz(R3, R1, .55 + .45*nn[1]) if int(u*8) % 2 else mz(K2, K0, .60 + .40*nn[1]), 'Tela', n=9, tapas=(False, False), jit=.03)
    for k in range(4):
        a0 = 2*math.pi*(k + .5)/4; g = [a0 - .56, a0 - .28, a0, a0 + .28, a0 + .56]; cuerda(m, [V(math.sin(a)*r, .035, math.cos(a)*r) for a, r in zip(g, (.505, .555, .570, .555, .505))], .018, K0, R1)
        for a in (g[0], g[-1]): d = V(math.sin(a), 0, math.cos(a)); aro(m, d*.40, V(d[2], 0, -d[0]), .130, .020, K1, 'Tela', n=14, n2=5)
    N = 24; ring = lambda r, y, on=0.0: np.array([V(math.sin(a)*r*(1 - on*(k % 3 == 0)), y - on*.6*(k % 3 != 0), math.cos(a)*r*(1 - on*(k % 3 == 0))) for k, a in ((k, 2*math.pi*k/N) for k in range(N))])
    co = lambda lz: lambda u, k, c, nn: mz(*((R3, R1) if (k // 3) % 2 else (K2, K0)), min(1, max(0, lz + .40*nn[1])))
    m.pieza('Quitasol', (0, 0, 0)); m.loft([ring(r, y, on) for r, y, on in ((1.50, 1.90, .05), (1.46, 2.02, 0), (1.20, 2.20, 0), (.80, 2.37, 0), (.40, 2.47, 0), (.04, 2.51, 0))], co(.55), 'Tela', (False, True), jit=.03); m.loft([ring(r, y, on) for r, y, on in ((.04, 2.45, 0), (.40, 2.41, 0), (.80, 2.31, 0), (1.20, 2.14, 0), (1.45, 1.97, 0), (1.49, 1.89, .05))], co(.45), 'Tela', (True, False), jit=.03, hueco=True)
    m.tubo([V(0, y, 0) for y in (-.08, .8, 1.6, 2.44)], [.034]*4, lambda u, k, c, nn: mz(M2, M0, .5 + .4*nn[0]), 'Cuero', n=8); bola(m, V(0, 2.57, 0), .058, O1, 'Metal', n=9)
    for k in range(8): a = 2*math.pi*(k*3)/N; m.tubo([V(math.sin(a)*r, y, math.cos(a)*r) for r, y in ((.03, 1.86), (.46, 2.10), (.86, 2.27))], [.010]*3, K2, 'Metal', n=4)
    m.pieza('Asta', (0, 0, 0)); m.tubo([V(0, y, 0) for y in (-.10, .9, 1.8, 2.72)], [.040, .036, .033, .030], lambda u, k, c, nn: mz(M3, M0, .5 + .4*nn[0]), 'Cuero', n=9); bola(m, V(0, 2.79, 0), .070, O1, 'Metal', n=10); m.gema(V(0, 2.90, 0), Y, .040, .080, O0, 'Metal', n=6)
    for y in (2.66, 1.64): m.loft([ovalo(V(0, y + d, 0), X, Z, r, r, n=9, fase=.5) for d, r in ((-.03, .036), (-.02, .050), (.02, .050), (.03, .036))], O1, 'Metal', jit=.03)
    az = random.Random(5); [bola(m, V(math.cos(t)*r, .02, math.sin(t)*r), V(.16, .10, .15)*az.uniform(.8, 1.2), mz(T0, K1, .55), 'Tela', n=7, jit=.10) for t, r in ((.3, .12), (2.2, .14), (4.3, .13))]
    w = .20; H = .98; DEDOS = ((0, -.14, .175), (-.215, .045, .075), (-.080, .150, .085), (.080, .150, .085), (.215, .045, .075))                                       # la tela, en siete tiras: el juego las inclina y ondea entera
    for k in range(7):
        m.pieza(f'Tela{k}', (0, 0, 0)); x0 = -.0; f = lambda v: 1 - .0*v
        for sg in (1, -1):
            for j in range(6):
                y0, y1 = -H*j/6, -H*(j + 1)/6; c = R1 if j < 3 else O1; c = mz(c, (R3 if j < 3 else O3), .12*((j + k) % 2)); P = [V(x0, y0, sg*.012), V(x0, y1, sg*.012), V(x0 + w, y1, sg*.012), V(x0 + w, y0, sg*.012)]; m.cara(P if sg > 0 else P[::-1], V(0, 0, sg), c, 'Tela')
            for cx, cy, r in DEDOS:                                                                                     # la huella blanca al medio, cortada por tira
                X0, X1 = k*w, (k + 1)*w; cx_ = .70 + cx; L_ = [(max(X0, min(X1, cx_ + r*math.cos(2*math.pi*(i + .5)/14))) - X0, -.49 + cy + r*(.86 if r > .1 else 1.15)*math.sin(2*math.pi*(i + .5)/14)) for i in range(14)]
                if max(p[0] for p in L_) - min(p[0] for p in L_) < 1e-4: continue
                Q = [V(x, y, sg*.0165) for x, y in L_]; m.cara(Q if sg > 0 else Q[::-1], V(0, 0, sg), K0, 'Tela')

def caza(m):
    """Lo del Rastreador: la bala gorda, el perdigón, la vaina que salta, el cartucho y la mira."""
    PLO, PL1 = c_('#c9d2da', '#5d6873'); ba = lambda z, r: ovalo(V(0, 0, z), X, Y, r, r, n=10, fase=.5)
    m.pieza('Bala', (0, 0, 0)); m.loft([ba(z, r) for z, r in ((-.20, .070), (-.19, .098), (-.02, .100), (.0, .092))], oro, 'Metal', jit=.03); m.loft([ba(z, r) for z, r in ((-.01, .090), (.08, .086), (.17, .062), (.235, .030), (.255, .002))], lambda u, k, c, n: mz(PL1, PLO, min(1, max(0, .45 + .45*n[1]))), 'Metal', jit=.03)
    m.pieza('Perdigon', (0, 0, 0)); bola(m, V(0, 0, 0), .5, lambda u, k, c, n: mz(PL1, PLO, min(1, max(0, .45 + .45*n[1]))), 'Metal', n=7, jit=.05)
    m.pieza('Vaina', (0, 0, 0)); m.loft([ba(z, r) for z, r in ((-.16, .070), (-.15, .082), (-.13, .082), (-.125, .064), (-.11, .070), (.14, .068), (.15, .058))], oro, 'Metal', jit=.03); m.gema(V(0, 0, .148), Z, .052, .004, M4, 'Cuero', n=8, h2=.002)
    m.pieza('Cartucho', (0, 0, 0)); m.loft([ba(z, r) for z, r in ((-.02, .078), (.16, .078), (.185, .060), (.19, .010))], lambda u, k, c, n: mz(R3, R1, min(1, max(0, .5 + .45*n[1]))), 'Tela', jit=.03); m.loft([ba(z, r) for z, r in ((-.16, .080), (-.15, .096), (-.135, .096), (-.13, .082), (-.02, .082), (-.015, .070))], oro, 'Metal', jit=.03)
    m.pieza('Mira', (0, 0, 0)); m.tubo([V(math.sin(2*math.pi*k/28)*.40, math.cos(2*math.pi*k/28)*.40, 0) for k in range(29)], [.030]*29, W, 'Tela', n=5, tapas=(False, False)); [m.caja(V(math.sin(a), math.cos(a), 0)*.42, V(math.sin(a), math.cos(a), 0), V(math.cos(a), -math.sin(a), 0), Z, (.16, .028, .024), W, 'Tela', b=.2) for a in (0, math.pi/2, math.pi, 1.5*math.pi)]; m.gema(V(0, 0, 0), Z, .045, .03, W, 'Tela', n=8)

TOPES = dict(Tabla=1500, LanzaL=900, Quitasol=1100, Flotador=900, Totem=3400, Arbol=2600, Pata=4200, Ola=1000, Pez=1000, Nube=900, Planta=520, Zarza0=520, Zarza1=520)       # triángulos: los que salen de a varios, más livianos
def aliviar(m):
    """Las piezas de muchas hojas, a su tope. El alfa (mate, metal o brillo) se cuida solo: no se mezcla."""
    from maine_coon_juego import color_final
    for n, tope in TOPES.items():
        P, N, C, I, de = [], [], [], [], []
        for f in m.piezas[n]['caras']:
            p, no, c, mt = f; col, al = color_final(m, c, mt); b = len(P)
            for x in p: P.append(x); N.append(no); C.append((*col, al)); de.append((np.asarray(c, float), mt))
            I += [(b, b + a, b + a + 1) for a in range(1, len(p) - 1)]
        if len(I) <= tope: continue
        P, N, c8, I = np.array(P, np.float32), np.array(N, np.float32), np.round(np.array(C)*255).astype(np.uint8), np.array(I, np.uint32); llave = {}
        for k, q in enumerate(c8): llave.setdefault(tuple(int(z) for z in q), de[k])
        p, no, co, jo, ind = m._aligerar(P, N, c8, np.zeros(len(P), int), I, tope, {0: 1.0}, 40, False, ()); K_ = np.array(list(llave)); V_ = list(llave.values()); m.piezas[n]['caras'] = []; m.act = n
        for t in ind: c, mt = V_[int((np.abs(K_ - co[t[0]].astype(int))*(1, 1, 1, 9)).sum(1).argmin())]; m.cara(p[t], no[t[0]], c, mt)
def construir():
    RO.pal(); m = Modelo('GoldenEfectos', 5); G.materiales_vivos(m); totem_(m); semillas(m); rio(m); bosque(m); runas(m); espiritu(m); playa(m); caza(m); aliviar(m)
    return m
if __name__ == '__main__': escribir(construir(), os.path.abspath(SAL))
