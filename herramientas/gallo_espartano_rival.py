"""El Zorro de Paja: el muñeco con el que practica el Gallo Espartano (y con el que se filma su video).

Un espantapájaros con cara de zorro cosida a mano, espada de palo, tapa de olla y un blanco pintado en la panza, lleno de remiendos de otras
tardes. Piezas: Poste (clavado), Torso, Cabeza, Orejas, BrazoD/I y Cola; el video las mueve con resortes.

  python3 herramientas/gallo_espartano_rival.py [salida.glb]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from placas import superficie, linea, franja, region, placa, ribete
from raton_ladron import bola, aro, disco, cuerda, costura

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
AR = [rgb(c) for c in ('#d9b98a', '#c19c6a', '#a07c4e', '#75562f')]                                                   # arpillera
PJ = [rgb(c) for c in ('#ffe39a', '#f2c45c', '#d69a37', '#a56f24')]                                                   # paja
NA = [rgb(c) for c in ('#f58a35', '#e06a1f', '#b94c14', '#7e3110')]                                                   # pintura de zorro
MA = [rgb(c) for c in ('#b98557', '#96643c', '#6f4729', '#4a2d1b')]
BL, NE, RO, AZ = rgb('#f6ecd9'), rgb('#231a1c'), [rgb(c) for c in ('#d8373a', '#a82430')], [rgb(c) for c in ('#4f7f9e', '#38607c', '#274659')]
AC = [rgb(c) for c in ('#cfd6db', '#98a4ad', '#66727c')]

def paja(m, p, d, n, L, az, abre=.5, w=.016, col=PJ):
    """Un manojo que se escapa."""
    d = uni(d); s, u = marco(d, Y if abs(d[1]) < .9 else Z)
    for _ in range(n): a, r = az.uniform(0, 2*math.pi), az.uniform(.1, 1)*abre; e = uni(d + (s*math.cos(a) + u*math.sin(a))*r); c = az.randrange(3); m.mechon(np.asarray(p, float) + (s*math.cos(a) + u*math.sin(a))*r*.05, e, L*az.uniform(.6, 1.15), w*az.uniform(.8, 1.3), w*.6, col[min(3, c + 1)], col[c], arriba=u, dobla=-Y*.35*az.random(), quilla=.4)
def saco(m, T, col, n=22, jit=.05, p=2.15): m.loft([ovalo(V(cx, y, cz), X, Z, a, b, n=n, p=p, fase=.5) for y, cx, cz, a, b in T], col, jit=jit)

def armar(m):
    m.material('Pelo', (0.60, 0.60, 0.60), rug=0.92); m.material('Metal', (0.62, 0.62, 0.62), met=.45, rug=.35); az = random.Random(8)
    # ---- el poste y el montón de tierra
    m.pieza('Poste', (0, 0, 0)); m.loft([ovalo(V(.01*math.sin(y*4), y, 0), X, Z, .062, .058, n=8, p=2.4, fase=.5) for y in (-.05, .5, 1.0, 1.5, 1.98)], lambda u, k, c, n: MA[1 + (k % 2)], 'Pelo', jit=.06)
    m.loft([ovalo(V(0, y, 0), X, Z, r, r*.92, n=14, fase=.5) for y, r in ((-.02, .56), (.05, .46), (.12, .28), (.16, .09))], lambda u, k, c, n: rgb('#9a6c44') if k % 2 else rgb('#8a5f3b'), 'Pelo', jit=.08)
    for i in range(9): a = 2*math.pi*i/9 + az.uniform(-.2, .2); bola(m, V(math.cos(a)*.40, .05, math.sin(a)*.37), (az.uniform(.07, .12), az.uniform(.05, .09), az.uniform(.07, .11)), rgb(('#a8a096', '#8f877d', '#bdb4a8')[i % 3]), 'Pelo', n=7, giro_=i, jit=.06)
    paja(m, V(0, .10, 0), Y, 26, .30, az, 1.5)
    # ---- la panza
    m.pieza('Torso', (0, .92, 0), 'Poste'); f_ = [(.80, 0, .01, .13, .12), (.86, 0, .02, .30, .26), (1.00, .01, .04, .41, .36), (1.18, .01, .055, .43, .385), (1.36, 0, .035, .39, .33), (1.54, -.01, .01, .35, .27), (1.68, 0, 0, .31, .215), (1.78, 0, 0, .19, .16), (1.86, 0, 0, .105, .10)]
    te = lambda u, k, c, n: AR[(int(c[1]*16) + k//2) % 3] if az.random() < .85 else AR[0]; saco(m, f_, te)
    def pz(x, y):
        ys = [q[0] for q in f_]; a, b, cz, cx = (float(np.interp(y, ys, [q[i] for q in f_])) for i in (3, 4, 2, 1)); s = min(.995, abs((x - cx)/a)); return V(x, y, cz + b*(1 - s**2.15)**(1/2.15))
    fr = superficie(pz, V(0, 1.2, 0)); K = 36; ci = lambda r, c=(0, 1.16): [(c[0] + r*math.cos(2*math.pi*k/K), c[1] + r*math.sin(2*math.pi*k/K)) for k in range(K)]
    for r, c, al in ((.275, RO[0], .006), (.205, BL, .009), (.140, RO[0], .012), (.072, BL, .015)): placa(m, fr, ci(r), du=.07, dv=.07, grosor=.004, alza=al, col=c, mat='Pelo', cara_interior=False, jit=.05)
    for a, b in (((-.20, 1.32), (-.02, 1.06)), ((-.12, 1.36), (.06, 1.10)), ((.10, 1.02), (.22, 1.20))): ribete(m, fr, linea([a, ((a[0] + b[0])/2 + .02, (a[1] + b[1])/2 + .01), b], n=4), .008, NE, 'Pelo', n=4, alza=.018, aplana=.5, r2=.002)                                   # tajos de otras tardes
    for x, y, g, c in ((.25, 1.46, .2, AZ[0]), (-.27, 1.40, -.3, RO[1]), (.20, .96, .1, AR[3])):                       # remiendos con puntadas
        q = [(x + math.cos(g + a)*.085, y + math.sin(g + a)*.085) for a in (math.pi/4 + math.pi/2*i for i in range(4))]; placa(m, fr, q, du=.05, dv=.05, grosor=.007, alza=.007, col=c, mat='Pelo', cara_interior=False, jit=.05)
        for i in range(4):
            for t in (.2, .5, .8): u, v = mz(q[i][0], q[(i + 1) % 4][0], t), mz(q[i][1], q[(i + 1) % 4][1], t); p, n = fr(u, v); w, _ = fr(mz(u, x, .22), mz(v, y, .22)); costura(m, [(p + n*.016, n, w - p)], .024, .0050, BL)
    for g in np.linspace(0, 2*math.pi, 15)[:-1]: a = V(math.sin(g), 0, math.cos(g)); paja(m, V(0, .84, 0) + a*V(.22, 1, .19), uni(-Y + a*.7), 5, .24, az, .5)
    cuerda(m, [V(math.sin(g)*.375, .965 + .012*math.sin(3*g), .025 + math.cos(g)*.335) for g in np.linspace(0, 2*math.pi, 25)], .024, PJ[2], PJ[3]); m.tubo([V(.05, .96, .365), V(.09, .86, .39), V(.08, .74, .37)], [.018, .015, .010], PJ[2], n=5); m.tubo([V(.02, .96, .365), V(-.03, .88, .40), V(-.02, .78, .39)], [.018, .015, .010], PJ[2], n=5)
    for e in (1, -1):                                                                                                 # chaleco viejo
        q = [(e*.07, 1.70), (e*.27, 1.74), (e*.385, 1.50), (e*.40, 1.06), (e*.30, 1.00), (e*.27, 1.12), (e*.30, 1.34), (e*.20, 1.52)]; placa(m, fr, q, du=.06, dv=.06, grosor=.014, alza=.016, col=lambda u, v, p, n, d: AZ[1] if (int(u*22) + int(v*22)) % 2 else AZ[2], mat='Pelo', jit=.04)
    paja(m, V(0, 1.84, 0), Y, 18, .20, az, 1.4)
    # ---- los brazos: un palo cruzado con mangas
    for l, sg in (('D', 1), ('I', -1)):
        S = V(sg*.27, 1.62, 0); d = uni(V(sg, .06 if sg > 0 else -.08, .10)); m.pieza('Brazo' + l, S, 'Torso'); s, u = marco(d, Y); o = lambda t, a, b: np.array([S + d*t + (s*math.cos(q)*a + u*math.sin(q)*b) for q in (2*math.pi*(k + .5)/9 for k in range(9))])
        m.loft([o(t, .034, .034) for t in (-.10, .3, .82)], lambda a, k, c, n: MA[k % 3], 'Pelo', jit=.05); m.loft([o(-.05, .135, .150), o(.08, .150, .155), o(.24, .130, .135), o(.40, .125, .140), o(.50, .165, .175)], lambda a, k, c, n: AZ[(k + int(a*7)) % 2 + 1] if a < .8 else AZ[0], 'Pelo', (True, True), jit=.05); paja(m, S + d*.50, d, 30, .26, az, .8)
        cuerda(m, [S + d*.44 + (s*math.cos(q) + u*math.sin(q))*.142 for q in np.linspace(0, 2*math.pi, 13)], .016, PJ[2], PJ[3])
        if sg > 0:                                                                                                     # la espada de palo
            G = S + d*.78; a = uni(V(-.12, 1, .42)); w, h = marco(a, Z); q = lambda t, x, y: np.array([G + a*t + w*x*i + h*y*j for i, j in ((1, 0), (.6, 1), (-.6, 1), (-1, 0), (-.6, -1), (.6, -1))]); m.loft([q(-.16, .024, .022), q(.06, .024, .022)], MA[3], 'Pelo', jit=.05); m.loft([q(.06, .050, .016), q(.60, .046, .015), q(.74, .030, .012), q(.80, .004, .004)], lambda t, k, c, n: MA[0] if k % 2 else MA[1], 'Pelo', jit=.05); m.caja(G + a*.06, w, h, a, (.115, .026, .022), MA[2], 'Pelo', b=.25); m.caja(G + a*.44 + w*.036, w, h, a, (.024, .020, .045), NE, 'Pelo', b=.3)                    # con un mordisco
        else:                                                                                                          # y una tapa de olla
            G = S + d*.74 + Z*.07; n = uni(V(-.18, .06, 1)); disco(m, G, n, .245, .020, AC[0], 'Metal', n=26, bisel=.10, col_canto=AC[2]); aro(m, G + n*.018, n, .200, .010, AC[1], 'Metal', n=26, n2=5); aro(m, G + n*.018, n, .110, .008, AC[1], 'Metal', n=20, n2=5); bola(m, G + n*.052, .038, MA[3], 'Pelo', n=9); bola(m, G + n*.03 + V(.10, .09, 0), (.045, .040, .012), AC[2], 'Metal', n=7)
    # ---- la cabeza de zorro
    C = V(0, 2.12, .02); m.pieza('Cabeza', (0, 1.86, 0), 'Torso'); pi = lambda u, k, c, n: BL if (c[2] > .04 and abs(c[0]) > .055 and c[1] < 2.09) or c[1] < 1.99 else NA[(int(c[1]*19) + k) % 3]
    m.loft([ovalo(V(0, y, z), X, Z, a, b, n=20, p=2.2, fase=.5) for y, z, a, b in ((1.86, 0, .11, .10), (1.92, .015, .21, .19), (2.01, .025, .285, .245), (2.12, .02, .300, .255), (2.24, .0, .265, .235), (2.34, -.01, .180, .170), (2.40, -.01, .070, .070))], pi, 'Pelo', jit=.05)
    d = uni(V(0, -.13, 1)); u = uni(np.cross(d, X)); q = lambda t, a, b, s=0: ovalo(V(0, 2.065, .19) + d*t + u*s, X, u, a, b, n=14, p=2.2, fase=.5); m.loft([q(0, .165, .130), q(.08, .135, .108), q(.17, .098, .080), q(.25, .064, .054), q(.295, .040, .036)], lambda t, k, c, n: NA[1] if n[1] > .25 else BL, 'Pelo', jit=.04); bola(m, V(0, 2.055, .19) + d*.31, (.050, .042, .044), NE, 'Pelo', n=10)
    for a, b in ((.10, .27), (.10, -.27)): L_ = [V(0, 2.065, .19) + d*(.235 - .19*t) + X*(b*t**.8*.62 + (.052 if b > 0 else -.052)*(1 - t)) - Y*(.050 + .012*math.sin(t*3)) for t in np.linspace(0, 1, 6)]; m.tubo(L_, [.0085]*6, NE, n=5)          # la sonrisa cosida
    for e in (1, -1):
        for t in (.25, .5, .75): p = V(0, 2.065, .19) + d*(.235 - .19*t) + X*e*(.27*t**.8*.62 + .052*(1 - t)) - Y*.05; m.tubo([p + Y*.026 + V(e*.004, 0, .012), p - Y*.026 + V(e*.004, 0, .010)], [.006, .006], NE, n=4)
        m.mechon(V(e*.085, 2.012, .33), uni(V(0, -1, .15)), .055, .016, .014, BL, BL, arriba=Z)                         # colmillos
        for k in range(3): p = V(e*.075, 2.055 + .012*(k - 1), .36); m.tubo([p, p + V(e*.17, .02*(k - 1) + .01, .02)], [.0045, .002], NE, n=3)
    p = V(.115, 2.165, .245); n = uni(V(.30, .12, 1)); disco(m, p, n, .062, .013, rgb('#ffd24a'), 'Pelo', n=16, col_canto=NE); disco(m, p + n*.014, n, .026, .006, NE, 'Pelo', n=10)                                                              # un ojo de botón
    for a in (.8, -.8): p = V(-.115, 2.165, .262); w = V(math.cos(a), math.sin(a), -.08)*.062; m.tubo([p - w + Z*.012, p + w + Z*.012], [.011, .011], NE, n=5)                                                                                # y el otro, una equis
    for e in (1, -1): m.tubo([V(e*.045, 2.225, .275), V(e*.12, 2.262, .262), V(e*.19, 2.285, .215)], [.012, .018, .008], NA[3], n=5)                                             # cejas de malo
    for l, e in (('D', 1), ('I', -1)):
        B = V(e*.155, 2.31, -.01); m.pieza('Oreja' + l, B, 'Cabeza'); dd = uni(V(e*.42, 1, -.05)); w = uni(np.cross(dd, Z)); n = np.cross(w, dd); n = n if n[2] > 0 else -n; m.loft([np.array([B + dd*t + w*a, B + dd*t + n*b, B + dd*t - w*a, B + dd*t - n*b*1.2]) for t, a, b in ((-.05, .105, .05), (.05, .100, .042), (.17, .062, .026), (.27, .010, .008))], lambda t, k, c, nn: NA[1] if t < .72 else NE, 'Pelo', jit=.05); m.loft([np.array([B + dd*t + w*a + n*(b + .006), B + dd*t + n*(b + .010), B + dd*t - w*a + n*(b + .006)]) for t, a, b in ((.02, .058, .036), (.10, .045, .030), (.18, .012, .018))], BL, 'Pelo', jit=.05); paja(m, B, dd, 6, .16, az, 1.0)
    paja(m, V(0, 2.38, -.02), uni(V(0, 1, -.25)), 20, .24, az, 1.1)
    # ---- la cola
    A = V(0, 1.02, -.30); m.pieza('Cola', A, 'Torso'); P_ = [A + V(.02*math.sin(t*5), .34*t - .62*t*t, -.80*t) for t in np.linspace(0, 1, 8)]; m.tubo(P_, [.055, .085, .110, .125, .125, .105, .070, .012], lambda u_, *k: NA[1] if u_ < .70 else BL, 'Pelo', n=9)
    for i in range(46): t = az.uniform(.05, .97); g = az.uniform(0, 2*math.pi); p = np.array([np.interp(t*7, range(8), [q_[k] for q_ in P_]) for k in range(3)]); r = float(np.interp(t*7, range(8), (.055, .085, .110, .125, .125, .105, .070, .012))); o_ = X*math.cos(g) + uni(V(0, 1, .3))*math.sin(g); c = (NA[2], NA[0]) if t < .68 else (BL, BL); m.mechon(p + o_*r*.8, uni(-Z*.9 + o_*.55 + Y*(.2 - .8*t)), .17, .034, .020, *c, arriba=o_, quilla=.4)

if __name__ == '__main__':
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(RAIZ, 'arte3d/pruebas/gallo/Zorro_de_Paja.glb')); m = Modelo('Zorro_de_Paja', 9); armar(m); m.hornear_luz(dirs=70, dist=.7, minimo=.45); print(m.escribir(sal))
