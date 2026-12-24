"""El Leñador de Paja: el muñeco con el que practica el Lobo Feroz (y con el que se filma su video).

Todo cuento tiene un leñador, y este lobo se hizo uno para practicar: saco relleno, camisa a cuadros, barba de paja, gorro con orejeras, un hacha de
palo y un blanco pintado en la panza, con zarpazos de otras tardes y un mordisco en el gorro. Piezas: Poste (clavado), Torso, Cabeza, OrejaD/I (las
orejeras), BrazoD/I y Cola (la punta de la bufanda); el video las mueve con resortes. Escondidas: NieveC, NieveT, NieveD/I (la nieve que le queda encima
después del soplido), Surco (de 1 m hacia +Z: por donde lo arrastró el viento), Monton (donde queda clavado de cabeza) y Puf0-7.

  python3 herramientas/lobo_feroz_rival.py [salida.glb]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from placas import superficie, linea, region, placa, ribete
from raton_ladron import bola, aro, disco, cuerda, costura
from gallo_espartano_rival import paja, saco, AR, PJ, MA, BL, NE, AC

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
RO = [rgb(c) for c in ('#d63a3a', '#a8222c', '#5c1420', '#2a0f18')]                                                   # camisa de leñador
VE = [rgb(c) for c in ('#4f8a6a', '#336b55', '#214d44')]                                                               # bufanda
CU = [rgb(c) for c in ('#9a6a44', '#74492c', '#4d2e1c')]                                                               # cuero
LA = [rgb(c) for c in ('#fff3dc', '#e9d6b4', '#c9ad84')]                                                               # corderito
AZ = [rgb(c) for c in ('#4d6f94', '#36547a', '#223a5a')]
def cuadro(a, b): i, j = int(math.floor(a)) % 2, int(math.floor(b)) % 2; return RO[0] if i + j == 0 else RO[2] if i + j == 2 else RO[1]

def armar(m):
    m.material('Pelo', (0.60, 0.60, 0.60), rug=0.92); m.material('Metal', (0.62, 0.62, 0.62), met=.45, rug=.35); az = random.Random(8)
    # ---- el poste, clavado en un tocón con nieve
    m.pieza('Poste', (0, 0, 0)); m.loft([ovalo(V(.01*math.sin(y*4), y, 0), X, Z, .062, .058, n=8, p=2.4, fase=.5) for y in (.10, .5, 1.0, 1.5, 1.98)], lambda u, k, c, n: MA[1 + (k % 2)], 'Pelo', jit=.06)
    m.loft([ovalo(V(0, y, 0), X, Z, r, r*.95, n=13, p=2.2, fase=.5) for y, r in ((-.06, .56), (.06, .43), (.30, .37), (.34, .34))], lambda u, k, c, n: MA[0] if n[1] > .7 else mz(MA[2], MA[3], .7*(k % 2)), 'Pelo', jit=.08); [aro(m, V(0, .343, 0), Y, r, .008, MA[1], 'Pelo', n=16, n2=4) for r in (.12, .21, .29)]
    disco(m, V(0, -.062, 0), -Y, .505, .010, mz(MA[0], MA[1], .25), 'Pelo', n=26, col_canto=MA[3]); [aro(m, V(.03*k, -.074, .02*k), -Y, r, .011, MA[1] if k % 2 else MA[2], 'Pelo', n=24, n2=4) for k, r in enumerate((.09, .19, .29, .385, .465))]          # por abajo, que se le ve cuando vuela
    for a, L_ in ((.6, .34), (2.4, .22), (3.9, .30), (5.3, .18)): u_ = V(math.cos(a), 0, math.sin(a)); m.tubo([V(0, -.077, 0) + u_*(.49 - L_*t) + V(-u_[2], 0, u_[0])*.02*math.sin(7*t) for t in (0, .35, .7, 1)], [.017, .012, .008, .001], NE, 'Pelo', n=4)
    for a, r, k in ((1.2, .40, .10), (3.1, .33, .13), (4.6, .42, .09), (.1, .24, .07)): bola(m, V(math.cos(a)*r, -.085, math.sin(a)*r), (k, .035, k*.8), rgb('#eef3fb'), 'Pelo', n=8, jit=.03)
    for a, r in ((.4, .30), (2.3, .27), (4.1, .31)): bola(m, V(math.cos(a)*r, .355, math.sin(a)*r), (.15, .055, .12), BL*1.03, 'Pelo', n=9, jit=.03)
    for i in range(7): a = 2*math.pi*i/7 + .3; bola(m, V(math.cos(a)*.52, .02, math.sin(a)*.50), (az.uniform(.13, .20), .085, az.uniform(.11, .17)), rgb('#eef3fb'), 'Pelo', n=8, giro_=i, jit=.04)
    # ---- la panza: camisa a cuadros sobre arpillera
    m.pieza('Torso', (0, .92, 0), 'Poste'); f_ = [(.80, 0, .01, .13, .12), (.86, 0, .02, .32, .28), (1.00, .01, .05, .44, .39), (1.18, .01, .07, .465, .42), (1.36, 0, .045, .43, .36), (1.54, -.01, .01, .39, .29), (1.68, 0, 0, .345, .225), (1.78, 0, 0, .21, .17), (1.86, 0, 0, .115, .11)]
    ys = [q[0] for q in f_]; g_ = lambda y: [float(np.interp(y, ys, [q[i] for q in f_])) for i in (1, 2, 3, 4)]
    saco(m, [(y, *g_(y)) for y in np.linspace(.80, 1.86, 13)], lambda u, k, c, n: cuadro(k/2.0, c[1]*11.5) if c[1] > .98 else AR[(int(c[1]*16) + k//2) % 3], n=24)
    def pz(x, y): cx, cz, a, b = g_(y); s = min(.995, abs((x - cx)/a)); return V(x, y, cz + b*(1 - s**2.15)**(1/2.15))
    fr = superficie(pz, V(0, 1.2, 0)); K = 36; ci = lambda r, c=(0, 1.20): [(c[0] + r*math.cos(2*math.pi*k/K), c[1] + r*math.sin(2*math.pi*k/K)) for k in range(K)]
    for r, c, al in ((.285, BL, .008), (.215, RO[0], .011), (.145, BL, .014), (.075, RO[0], .017)): placa(m, fr, ci(r), du=.07, dv=.07, grosor=.004, alza=al, col=c, mat='Pelo', cara_interior=False, jit=.05)
    for i in range(3): x = -.16 + .085*i; ribete(m, fr, linea([(x + .20, 1.40 - .02*i), (x + .10, 1.22 - .01*i), (x - .02, 1.05 - .02*i)], n=6), .013, NE, 'Pelo', n=4, alza=.020, aplana=.5, r2=.002); paja(m, fr(x + .09, 1.19)[0] + Z*.02, Z, 3, .10, az, .9, .010)          # el zarpazo de ayer
    for e in (1, -1):                                                                                                  # tirantes
        q = [(e*(.215 + .010*math.sin(6*y)) + w, y) for w, L in ((-.034, np.linspace(.95, 1.72, 8)), (.034, np.linspace(1.72, .95, 8))) for y in L]; placa(m, fr, q, du=.06, dv=.07, grosor=.012, alza=.020, col=lambda u, v, p, n, d: CU[0] if d > .012 else CU[1], mat='Pelo', jit=.04); p, n = fr(e*.215, 1.02); disco(m, p + n*.036, n, .030, .010, AC[0], 'Metal', n=10)
    cuerda(m, [V(math.sin(g)*.425, .965, .035 + math.cos(g)*.375) for g in np.linspace(0, 2*math.pi, 27)], .026, CU[1], CU[2]); m.caja(V(0, .965, .425), X, Y, Z, (.066, .050, .016), AC[0], 'Metal', b=.3); m.caja(V(0, .965, .436), X, Y, Z, (.040, .028, .012), CU[2], 'Pelo', b=.3)
    for g in np.linspace(0, 2*math.pi, 15)[:-1]: a = V(math.sin(g), 0, math.cos(g)); paja(m, V(0, .84, 0) + a*V(.24, 1, .21), uni(-Y + a*.7), 5, .24, az, .5)
    for x, y, g, c in ((-.29, 1.50, .2, AZ[0]), (.31, 1.12, -.2, AR[1])):                                              # remiendos
        q = [(x + math.cos(g + a)*.080, y + math.sin(g + a)*.080) for a in (math.pi/4 + math.pi/2*i for i in range(4))]; placa(m, fr, q, du=.05, dv=.05, grosor=.007, alza=.009, col=c, mat='Pelo', cara_interior=False, jit=.05)
        for i in range(4):
            for t in (.2, .5, .8): u, v = mz(q[i][0], q[(i + 1) % 4][0], t), mz(q[i][1], q[(i + 1) % 4][1], t); p, n = fr(u, v); w, _ = fr(mz(u, x, .22), mz(v, y, .22)); costura(m, [(p + n*.018, n, w - p)], .024, .0050, BL)
    # ---- los brazos: un palo cruzado con las mangas de la camisa
    for l, sg in (('D', 1), ('I', -1)):
        S = V(sg*.30, 1.62, 0); d = uni(V(sg, .10 if sg > 0 else -.10, .12)); m.pieza('Brazo' + l, S, 'Torso'); s, u = marco(d, Y); o = lambda t, a, b, n=10: np.array([S + d*t + (s*math.cos(q)*a + u*math.sin(q)*b) for q in (2*math.pi*(k + .5)/n for k in range(n))])
        m.loft([o(t, .034, .034) for t in (-.10, .3, .80)], lambda a, k, c, n: MA[k % 3], 'Pelo', jit=.05); m.loft([o(t, a, b) for t, a, b in ((-.05, .150, .165), (.05, .165, .172), (.15, .155, .160), (.25, .142, .148), (.35, .134, .144), (.43, .140, .152), (.50, .172, .182))], lambda a, k, c, n, sg=sg: cuadro(k/1.7, a*7), 'Pelo', (True, True), jit=.05); m.loft([o(.45, .160, .170), o(.52, .182, .192), o(.56, .165, .175)], lambda a, k, c, n: LA[k % 2], 'Pelo', (True, True), jit=.05); paja(m, S + d*.55, d, 24, .20, az, .8)
        G = S + d*.74; m.loft([ovalo(G + d*t, s, u, a, b, n=9, p=2.3) for t, a, b in ((-.11, .070, .075), (-.02, .094, .100), (.08, .096, .100), (.15, .060, .066))], lambda a, k, c, n: CU[k % 2], 'Pelo', jit=.05); m.mechon(G - d*.02 + u*.05, uni(u + d*.35), .13, .048, .040, CU[0], CU[1], arriba=s, quilla=.5, perfil=((0, .8), (.5, 1), (1, .5)))                 # mitones de cuero
        if sg > 0:                                                                                                     # el hacha de palo
            a = uni(V(-.10, 1, .38)); w, h = marco(a, Z); q = lambda t, x, y: np.array([G + a*t + w*x*i + h*y*j for i, j in ((1, 0), (.6, 1), (-.6, 1), (-1, 0), (-.6, -1), (.6, -1))]); m.loft([q(-.34, .026, .024), q(.10, .022, .022), q(.62, .024, .024)], lambda t, k, c, n: MA[1] if k % 2 else MA[2], 'Pelo', jit=.05); b = G + a*.50; m.loft([np.array([b + w*x*0 - s*0 + a*y*hh + Z*0 + (w*zz) + h*x for y, zz in ((-1, -1), (-1, 1), (1, 1), (1, -1))]) for x, hh, zz_ in ((-.10, .060, .040), (.04, .062, .044), (.17, .10, .026), (.27, .155, .006)) for zz in ()] or [np.array([b + h*x + a*yy*hh + w*zz*g for yy, zz in ((-1, -1), (-1, 1), (1, 1), (1, -1))]) for x, hh, g in ((-.10, .058, .040), (.04, .062, .044), (.17, .10, .026), (.27, .155, .007))], lambda t, k, c, n: MA[0] if k % 2 else mz(MA[0], BL, .25), 'Pelo', jit=.05); costura(m, [(b + h*.20 + w*.026 + a*(.05*i), w, h) for i in (-1, 0, 1)], .05, .006, MA[3])
        else:                                                                                                          # y una rodaja de tronco de escudo
            C = G + d*.02 + Z*.10; n = uni(V(-.18, .06, 1)); disco(m, C, n, .265, .050, MA[0], 'Pelo', n=22, bisel=.10, col_canto=MA[3]); [aro(m, C + n*.052, n, r, .008, MA[1], 'Pelo', n=22, n2=4) for r in (.075, .145, .215)]; a1, b1 = marco(n); m.tubo([C + n*.056 + a1*.02, C + n*.056 + a1*.14 + b1*.05, C + n*.056 + a1*.24 + b1*.07], [.006, .012, .016], MA[3], n=4)
            for i in range(3): m.tubo([C + n*.060 - a1*(.12 - .05*i) + b1*.15, C + n*.060 - a1*(.15 - .05*i) + b1*.01, C + n*.060 - a1*(.19 - .05*i) - b1*.12], [.003, .012, .003], NE, n=4)
    # ---- la cabeza
    te = lambda u, k, c, n: AR[(int(c[1]*21) + k//2) % 3]; m.pieza('Cabeza', (0, 1.86, 0), 'Torso'); hd = ((1.86, 0, .12, .11), (1.92, .015, .22, .20), (2.01, .025, .285, .250), (2.12, .02, .300, .262), (2.24, .0, .280, .250), (2.34, -.01, .215, .20), (2.42, -.01, .10, .10)); m.loft([ovalo(V(0, y, z), X, Z, a, b, n=20, p=2.2, fase=.5) for y, z, a, b in hd], te, 'Pelo', jit=.05)
    sup = lambda x, y: (lambda z0, a, b: V(x, y, z0 + b*math.sqrt(max(.02, 1 - (x/a)**2))))(*(float(np.interp(y, [q[0] for q in hd], [q[i] for q in hd])) for i in (1, 2, 3)))
    for j, (y, n_, L, w_) in enumerate(((2.005, 13, .34, .040), (2.045, 11, .28, .038), (2.080, 9, .20, .034))):         # la barba de paja
        for i in range(n_): x = mz(-.235, .235, i/(n_ - 1)); p = sup(x, y + .05*(abs(x)/.235)**2); m.mechon(p - Z*.02, uni(V(x*1.3, -1, .42 - .35*abs(x))), L*az.uniform(.82, 1.12)*(1 - .28*abs(x)/.235), w_, .016, PJ[2 if (i + j) % 3 else 3], PJ[0 if (i + j) % 2 else 1], arriba=Z, dobla=V(0, -.1, -.22), quilla=.5)
    for e in (1, -1): [m.mechon(V(e*(.012 + .035*k), 2.092 - .006*k, .285 - .012*k), uni(V(e*1, -.35 + .10*k, .10)), .19 - .03*k, .030, .016, PJ[1], PJ[0], arriba=Z, dobla=V(0, .25, 0), quilla=.6) for k in range(3)]                                   # bigotazo
    m.mechon(V(0, 2.135, .262), uni(V(0, -.10, 1)), .150, .050, .046, RO[0], RO[1], arriba=Y, quilla=.9, perfil=((0, .8), (.45, 1), (.85, .75), (1, .2)))                                                                                              # nariz colorada
    p = V(.112, 2.195, .235); n = uni(V(.32, .10, 1)); disco(m, p, n, .058, .013, rgb('#cfe4f2'), 'Pelo', n=16, col_canto=NE); disco(m, p + n*.014, n, .024, .006, NE, 'Pelo', n=10)                                                              # un ojo de botón
    for a in (.8, -.8): p = V(-.112, 2.195, .250); w = V(math.cos(a), math.sin(a), -.08)*.058; m.tubo([p - w + Z*.012, p + w + Z*.012], [.011, .011], NE, n=5)                                                                                # y el otro, una equis
    for e in (1, -1): m.mechon(V(e*.045, 2.262, .248), uni(V(e*1, .28 if e > 0 else -.06, .05)), .165, .030, .020, PJ[2], PJ[1], arriba=Y, quilla=.5)                                                                                            # cejas
    # gorro con orejeras de corderito
    m.loft([ovalo(V(0, y, z), X, Z, a, b, n=20, p=2.2, fase=.5) for y, z, a, b in ((2.285, -.015, .305, .280), (2.36, -.02, .315, .290), (2.46, -.03, .275, .255), (2.545, -.035, .165, .155), (2.575, -.035, .04, .04))], lambda u, k, c, n: cuadro(k/2.0, c[1]*13), 'Pelo', jit=.05)
    for i in range(22): a = 2*math.pi*i/22; bola(m, V(math.sin(a)*.312, 2.300 + .010*math.sin(5*a), -.015 + math.cos(a)*.288), (.060, .058, .050), LA[i % 2], 'Pelo', n=7, giro_=i, jit=.05)
    placa(m, superficie(lambda x, y: V(x, y, .300 - .35*x*x), V(0, 2.3, 0)), [(-.15, 2.31), (.15, 2.31), (.135, 2.44), (-.135, 2.44)], du=.05, dv=.05, grosor=.030, alza=.004, col=lambda u, v, p, n, d: LA[0] if (int(u*40) + int(v*40)) % 2 else LA[1], mat='Pelo', jit=.05)          # la visera doblada
    bola(m, V(0, 2.60, -.035), .058, LA[0], 'Pelo', n=9, jit=.06); bola(m, V(-.09, 2.545, .06), (.12, .045, .10), rgb('#f3f7fd'), 'Pelo', n=9, jit=.03)
    for k in range(5): a = .55 + .16*k; m.mechon(V(math.sin(a)*.235, 2.49, -.03 + math.cos(a)*.215), uni(V(math.sin(a), .5, math.cos(a))), .035, .018, .012, NE, NE, arriba=Y)                                                                      # el mordisco
    for l, e in (('D', 1), ('I', -1)):
        B = V(e*.300, 2.315, -.01); m.pieza('Oreja' + l, B, 'Cabeza'); q = [np.array([B + V(e*(.012 + .030*t), -.27*t, .0) + V(e*x, 0, 0) + Z*w*z for x, z in ((.030, 1), (.030, -1), (-.012, -1), (-.012, 1))]) for t, w in ((0, .100), (.35, .118), (.75, .100), (1, .050))]; m.loft(q, lambda t, k, c, nn, e=e: cuadro(c[2]*14, c[1]*13) if nn[0]*e > .3 else LA[0], 'Pelo', jit=.05); [bola(m, B + V(e*.028 + e*.030*t, -.27*t, s_*w), (.026, .034, .026), LA[int(t*9) % 2], 'Pelo', n=6, jit=.05) for t, w in ((.10, .108), (.38, .120), (.66, .108), (.92, .066)) for s_ in (1, -1)]; m.tubo([B + V(e*.04, -.27, 0), B + V(e*.055, -.38, .01), B + V(e*.045, -.46, .02)], [.007, .007, .010], CU[1], n=4)
    # ---- la bufanda
    m.en('Torso'); L = [V(math.sin(g)*.205, 1.835 + .02*math.sin(2*g + .4), .02 + math.cos(g)*.195) for g in np.linspace(0, 2*math.pi, 21)]; m.tubo(L, [.062]*21, lambda u, k, c, n: VE[0] if int(u*22) % 4 == 0 else VE[1 + k % 2], 'Pelo', n=8, jit=.06)
    A = V(-.13, 1.80, .19); m.pieza('Cola', A, 'Torso'); w = uni(V(1, .1, .15)); m.loft([np.array([A + V(-.03*t, -.42*t, .10*math.sin(2.2*t)) + w*x + Z*z for x, z in ((.075, .020), (-.075, .020), (-.075, -.020), (.075, -.020))]) for t in np.linspace(0, 1, 7)], lambda u, k, c, n: VE[0] if int(u*9) % 3 == 0 else VE[1], 'Pelo', jit=.05); e_ = A + V(-.03, -.42, .10*math.sin(2.2)); [m.mechon(e_ + w*(x*.03), uni(V(.1*x, -1, .1)), .09, .012, .010, VE[1], VE[0], arriba=Z, quilla=.5) for x in (-2, -1, 0, 1, 2)]

def nevado(m):
    """Lo que le deja el soplido: la nieve encima, el surco por donde lo arrastró, el montón donde cae y la nieve que salta."""
    az = random.Random(21); N0, N1 = rgb('#ffffff'), rgb('#cfe0f4'); ni = lambda c, r, ap=.55, n=9, g=0: bola(m, V(*c), (r, r*ap, r*az.uniform(.85, 1.1)), N0 if az.random() < .6 else N1, 'Pelo', n=n, giro_=g, jit=.03); X_ = lambda n, p, pa: m.pieza(n, p, pa, .002)
    X_('NieveC', (0, 2.42, 0), 'Cabeza'); ni((0, 2.555, -.02), .21, .42, 11); ni((.16, 2.47, .06), .13, .5); ni((-.17, 2.48, -.02), .14, .5); ni((0, 2.30, .325), .085, .55); ni((0, 2.165, .355), .060, .7)
    for i in range(7): x = -.18 + .06*i; ni((x, 1.93 + .05*abs(i - 3)/3, .30 - .05*abs(i - 3)/3), .055, .8, 7, i)
    X_('NieveT', (0, 1.70, 0), 'Torso'); [ni((sg*.27, 1.70, .02), .16, .5) for sg in (1, -1)]; [ni((math.sin(a)*.40, y, .05 + math.cos(a)*.36), r, .7, 8, a) for a, y, r in ((.5, 1.20, .10), (-.6, 1.30, .11), (0, 1.03, .10), (.2, 1.42, .09), (-.25, 1.12, .08))]
    for l, sg in (('D', 1), ('I', -1)): X_('Nieve' + l, (sg*.55, 1.65, .05), 'Brazo' + l); [ni((sg*x, 1.62 + (.10 if sg > 0 else -.10)*(x - .3) + .155, .12*(x - .3)), .10, .55, 8, x*9) for x in (.42, .58, .74)]
    X_('Surco', (0, 0, 0), 'Poste'); cz = lambda z: math.sin(math.pi*z)**.6*(.060*math.sin(5.2*z + .6) + .030*math.sin(14*z)); W_ = lambda z, sg: (.37 + .055*math.sin(8*z + 1.7*sg) + .035*math.sin(21*z + 2*sg) + .05*z)*math.sqrt(max(.003, 1 - (1 - min(1, z/.12))**2))*math.sqrt(max(.003, 1 - (1 - min(1, (1 - z)/.09))**2)); zs = np.concatenate([np.linspace(0, .12, 7), np.linspace(.17, .91, 14), np.linspace(.925, 1, 6)])      # redondo donde empieza y donde despega, serpentea y se ensancha
    S0, S1, S2 = rgb('#b9cbea'), rgb('#d2def4'), rgb('#e3ebf9'); m.loft([np.array([V(cz(z) + x*W_(z, -1 if x < 0 else 1), h_, z) for x, h_ in ((-1, .022), (-.72, .012), (-.25, .009), (.30, .009), (.75, .012), (1, .022))]) for z in zs], lambda u, k, c, n: mz(S0 if k in (0, 4) else S1, S2, .5 + .5*math.sin(31*u + 2*k)), 'Pelo', (False, False), jit=.025)
    for sg in (1, -1):
        for i in range(17): z = min(1, max(.004, (i + .5)/17 + az.uniform(-.025, .025))); r_ = az.uniform(.050, .095) if i % 3 else az.uniform(.11, .165); bola(m, V(cz(z) + sg*(W_(z, sg) + r_*az.uniform(.35, .85)), .012, z), (r_, r_*az.uniform(.50, .72), r_*.44), N0 if i % 3 == 0 else mz(N1, N0, az.uniform(.3, .9)), 'Pelo', n=8, giro_=i*1.3, jit=.04)
        for i in range(7): z = az.uniform(.06, .97); r_ = az.uniform(.025, .050); bola(m, V(cz(z) + sg*(W_(z, sg) + az.uniform(.20, .42)), .008, z), (r_, r_*.7, r_*.40), N0, 'Pelo', n=6, giro_=i, jit=.04)          # y miguitas de nieve
    X_('Monton', (0, 0, 0), 'Poste'); m.loft([ovalo(V(0, y, 0), X, Z, r, r*.94, n=15, p=2.1, fase=.5) for y, r in ((-.05, .98), (.05, .90), (.20, .70), (.33, .50), (.36, .40))], lambda u, k, c, n: mz(N1, N0, .5 + .5*n[1]), 'Pelo', jit=.04)
    for i in range(13): a = 2*math.pi*i/13; r = az.uniform(.55, 1.0); ni((math.cos(a)*r, .30*(1 - r) + .06, math.sin(a)*r), az.uniform(.12, .24), .7, 8, i)
    for i in range(8): X_(f'Puf{i}', (0, 0, 0), 'Poste'); bola(m, V(0, 0, 0), (.16, .15, .16), N0, 'Pelo', n=9, jit=.03); [bola(m, V(math.cos(a)*.13, math.sin(a*1.7)*.09, math.sin(a)*.13), (.10,)*3, N0 if j % 2 else N1, 'Pelo', n=7, giro_=j, jit=.04) for j, a in enumerate(np.linspace(0, 5.2, 6) + i)]

D0_, G9 = 3.35, 9.8
def viaje(K):
    """Lo que le hace el soplido, segundo a segundo: lo arrastra, lo arrastra más, lo manda a volar, queda clavado de cabeza y se cae cuando le llega el lobito
    de Merienda. Filas de 1/30 s: [segundo, metros delante del lobo, alto del pie, vuelta en grados]. Y los instantes: (despega, cae, lo toca)."""
    (a0, _), (b0, _), (c0, _) = K.SOPLOS; g = K.G_SOP; T1, T2 = g + .02, g + 1.10; sal = lambda u: 1 - (1 - min(1, max(0, u)))**2.6; h = 1.20; L = []
    des = D0_ + .85 + 1.25 + 1.10; v = (.95 - h + .5*G9*(T2 - T1)**2)/(T2 - T1); d_ca = des + 2.65
    for i in range(int(12*30)):
        t = i/30
        if t < T1: L.append([t, D0_ + .85*sal((t - a0 - .10)/.75) + 1.25*sal((t - b0 - .10)/.85) + 1.10*min(1, max(0, (t - c0 - .10)/(g - c0 - .10)))**1.7, 0, 0])
        elif t < T2: u = t - T1; th = math.radians(540*u/(T2 - T1)); y = h + v*u - .5*G9*u*u; d = des + (d_ca - des)*u/(T2 - T1); L.append([t, d - h*math.sin(th), y - h*math.cos(th), math.degrees(th)])
        else:
            u, w = t - T2, t - K.LOBITO - .04; th = 540 + 20*math.exp(-3.8*u)*math.sin(11*u); q = min(1, max(0, w/.66)); th += 79*q**2.3 - (5*math.exp(-5*(w - .66))*abs(math.sin(9*(w - .66))) if w > .66 else 0); r = math.radians(th); s_ = max(0, -math.sin(r)); L.append([t, d_ca - 2.15*math.sin(r), -2.15*math.cos(r) + .20*s_, th])
    return [[round(q, 4) for q in f] for f in L], (T1, T2, K.LOBITO + .70)

if __name__ == '__main__':
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(RAIZ, 'arte3d/pruebas/lobo/Lenador_de_Paja.glb')); m = Modelo('Lenador_de_Paja', 9); armar(m); nevado(m); m.hornear_luz(dirs=70, dist=.7, minimo=.45, sin_piezas=[n for n in m.orden if m.piezas[n]['escala'] < .5]); print(m.escribir(sal))
