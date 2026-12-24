"""El polígono de granadas del campamento del lince, a la hora en que se pone el sol: cráteres, trinchera, tambores de blanco, letreros de aviso,
el tendedero con los calcetines y la caseta del fondo, que nadie quiere usar después del Zorrillo Granadero.

`Poligono()` arma los adornos una sola vez; `tris(st, camaras)` devuelve los que no tapan la pelea. `atardecer(giro)` es la luz.
"""
import math, os, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
from estudio import dire, hx, Escena
import comando_campo as CC, piloto_campo as PC
from piloto_campo import _tapa
TAU, X, Y, Z = CC.TAU, CC.X, CC.Y, CC.Z
AIRE = np.array(rgb('#b59aa8')); CC.LEJOS_ = AIRE; PC.AIRE_ = AIRE
def lej(c, k=.22): return np.array(rgb(c) if isinstance(c, str) else c)*(1 - k) + AIRE*k
def _suelo(m, n): m.pieza(n, (0, 0, 0))
bambu, helecho, sacos, carpa, mata, cajas, neumaticos, arbol = CC.bambu, CC.helecho, CC.sacos, CC.carpa, CC.mata, CC.cajas, CC.neumaticos, PC.arbol

def mancha(m, r, c, R_, y, col, n=16, semi=0):
    """Una mancha plana de borde quebrado."""
    g = np.linspace(0, TAU, n, endpoint=False); k = [R_*(1 + .13*math.sin(a*3 + semi) + .08*math.sin(a*7 + 2*semi)) for a in g]; P = [V(c[0] + math.cos(a)*q, y, c[1] + math.sin(a)*q) for a, q in zip(g, k)]
    m.loft([np.array([V(c[0], y, c[1]) + (p - V(c[0], y, c[1]))*f for p in P]) for f in (1.0, .55, .02)], col, tapas=(False, True), jit=.05)
def terreno(m, n):
    """Tierra removida: cráteres viejos, huellas y parches de barro. Todo casi a ras, para que se vean encima las marcas de los ataques."""
    _suelo(m, n); r = np.random.default_rng(11); b0, b1, b2, b3 = lej('#4d4636', .10), lej('#3d382d', .08), lej('#6f6550', .12), lej('#857a60', .12)
    for x, z, R_ in ((-1.9, 1.4, .62), (1.75, 3.6, .72), (2.1, -.9, .52), (-1.7, 4.6, .55), (-2.3, -1.7, .66), (1.3, 6.2, .60), (.2, -3.2, .58), (-.6, 8.0, .7), (2.8, 1.6, .5)):
        s = x*3 + z; mancha(m, r, (x, z), R_*1.35, .0030, b2, 20, s); mancha(m, r, (x, z), R_*.86, .0045, b0, 18, s + 1); mancha(m, r, (x, z), R_*.50, .0060, b1, 16, s + 2)
        for k in range(15): g = TAU*k/15 + r.uniform(-.15, .15); q = R_*r.uniform(.98, 1.22); w = r.uniform(.045, .11); p = V(x + math.cos(g)*q, 0, z + math.sin(g)*q); m.loft([ovalo(p + Y*h, X, Z, w*f, w*f, n=7, p=2.4, fase=float(k)) for h, f in ((0, 1.0), (w*.45, .80), (w*.75, .35))], (b2, b3, b0)[k % 3], jit=.08)
    for k in range(46):          # huellas y piedritas
        x, z = r.uniform(-2.6, 2.6), r.uniform(-5, 9); mancha(m, r, (x, z), r.uniform(.05, .16), .0022, (b2, b3)[k % 2], 9, k)
def margaritas(m, n):
    """Margaritas que salieron solas entre los cráteres: aquí todo termina con olor a flor."""
    _suelo(m, n); r = np.random.default_rng(21); a, h0, bl, am = lej('#5e8f3c', .08), lej('#3f6b31', .08), lej('#fbf7ee', .02), lej('#f5b92e', .02)
    for k in range(34):
        g = r.uniform(0, TAU); d = r.uniform(2.3, 5.2); p = V(math.cos(g)*d, 0, 1.2 + math.sin(g)*d*1.2); alto = r.uniform(.10, .22); t = p + V(r.uniform(-.04, .04), alto, r.uniform(-.04, .04)); m.tubo([p, (p + t)/2 + V(.01, 0, 0), t], [.008, .007, .006], a, n=4); e = uni(V(r.uniform(-.5, .5), 1, r.uniform(-.5, .5))); u = uni(np.cross(e, X)); w = np.cross(e, u); R_ = r.uniform(.045, .07)
        for j in range(8): q = u*math.cos(TAU*j/8) + w*math.sin(TAU*j/8); m.mechon(t, uni(q + e*.18), R_, R_*.33, .003, bl, bl, arriba=e)
        m.gema(t + e*.004, e, R_*.32, .012, am, 'Pelo', n=7); [m.mechon(p, uni(V(math.cos(c), .9, math.sin(c))), .08, .016, .004, h0, a, arriba=Y) for c in (g, g + 2.2)]
def letrero(m, n, r):
    """PELIGRO: TUFO, con la nube y sus tres olitas."""
    from zorrillo import escribe
    _suelo(m, n); pa, am, ne = lej('#8a6340', .10), lej('#f2b51f', .04), lej('#2b2a30', .02); m.tubo([V(0, 0, 0), V(.02, .5, 0), V(0, 1.02, 0)], [.040, .034, .030], pa, n=6, jit=.05); c = V(0, 1.16, .02); e = uni(V(0, .02, 1))
    for k, (s, z, q) in enumerate(((.40, 0, ne), (.355, .012, am))): m.loft([np.array([c + V(a*s, b*s, z + w) for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0))]) for w in (-.012, .012)], q, jit=.02)
    for i in (-1, 0, 1): m.tubo([c + V(i*.085 + .022*math.sin(u*2.4), .03 + .062*u, .040) for u in np.linspace(-.3, 2.6, 9)], [.013]*9, ne, n=5, jit=0)
    escribe(m, lambda x, y: c + V(x, y - .085, .038), 'TUFO', .085, .060, .092, .0085, ne); m.caja(V(0, .66, .035), X, Y, Z, (.30, .070, .014), lej('#e9dfc6', .05), b=.15, jit=.04); escribe(m, lambda x, y: V(x, .66 + y, .054), 'PELIGRO', .062, .046, .070, .0064, lej('#b8322a', .02))
def tendedero(m, n):
    """Los calcetines de campaña, colgados bien lejos de las carpas."""
    _suelo(m, n); pa, cu = lej('#8a6340', .10), lej('#e8dcc0', .08); A = 1.25; [m.tubo([V(s*A, 0, 0), V(s*A + .02, .7, 0), V(s*A, 1.38, 0)], [.042, .034, .030], pa, n=6, jit=.05) for s in (1, -1)]; [m.tubo([V(s*A, 1.26, -.2), V(s*A, 1.28, .2)], [.022]*2, pa, n=5) for s in (1, -1)]; L = lambda x: V(x, 1.29 - .09*(1 - (x/A)**2), 0); m.tubo([L(x) for x in np.linspace(-A, A, 13)], [.007]*13, cu, n=4)
    C = ('#e8e2d2', '#7fb0d8', '#d8584a', '#e8b83a', '#8a6cc0', '#6fae5a', '#e8e2d2')
    for k, x in enumerate(np.linspace(-.98, .98, 7)):
        p = L(x); c, d = lej(C[k], .04), lej('#fbf7ee', .04); s = 1 if k % 2 else -1; inc = .06*math.sin(k*2.1); a = p - Y*.02; b = p + V(inc, -.25, .02); q = b + V(.12*s, -.085, .03)
        m.loft([ovalo(a, X, Z, .058, .022, n=9), ovalo(a - Y*.07, X, Z, .060, .030, n=9)], d, 'Pelo', jit=.03); m.loft([ovalo(a - Y*.07, X, Z, .056, .028, n=9), ovalo((a + b)/2 - Y*.02, X, Z, .054, .032, n=9), ovalo(b, X, Z, .062, .036, n=9), ovalo((b + q)/2 + Y*.015, uni(V(.3*s, 1, 0)), Z, .056, .036, n=9), ovalo(q, uni(V(.5*s, 1, 0)), Z, .044, .030, n=9), ovalo(q + V(.035*s, -.012, 0), uni(V(.5*s, 1, 0)), Z, .016, .012, n=9)], lambda u_, k_, c_, n_, c=c, d=d: d if k_ in (4, 5) else c, jit=.04); [m.caja(p + X*w + Y*.005, X, Y, Z, (.010, .034, .013), lej('#d9a26a', .06)) for w in (-.03, .03)]
def caseta(m, n):
    """La caseta de tablas, con su lunita recortada y una franja de clausurado."""
    _suelo(m, n); p0, p1, p2, te = lej('#9a7046'), lej('#84603c'), lej('#6b4d30'), lej('#5f7a72'); W_, H_ = .52, 1.75
    for i in range(5): x = -W_ + 2*W_*(i + .5)/5; m.caja(V(x, H_/2, W_), X, Y, Z, (W_/5 - .006, H_/2, .025), (p0, p1)[i % 2], b=.08, jit=.05)
    for s in (1, -1): [m.caja(V(s*W_, H_/2, -W_ + 2*W_*(i + .5)/5), Z, Y, X, (W_/5 - .004, H_/2, .025), (p1, p2)[i % 2], b=.08, jit=.05) for i in range(5)]
    m.caja(V(0, H_ + .10, .02), X, uni(V(0, 1, -.22)), uni(V(0, .22, 1)), (W_ + .13, .030, W_ + .16), te, b=.1); [m.caja(V(0, H_*.84 - q*.56*H_, W_ + .034), X, Y, Z, (W_*.86, .040, .014), p2, b=.1) for q in (0, 1)]
    c = V(0, H_*.68, W_ + .036); m.tubo([c + V(.085*math.cos(a), .085*math.sin(a), 0) for a in np.linspace(.9, TAU - .9, 11)], [.010, .020, .028, .032, .034, .035, .034, .032, .028, .020, .010], lej('#2c2620', .04), n=5, jit=0); m.gema(V(W_*.62, H_*.46, W_ + .05), Z, .028, .03, lej('#e9b63f', .05), 'Pelo', n=7)
    for k in range(9): a = V(-W_ - .06 + .143*k, H_*.30 + .035*k, W_ + .062); m.caja(a, uni(V(1, .245, 0)), uni(V(-.245, 1, 0)), Z, (.074, .045, .006), (lej('#f2b51f', .04), lej('#2b2a30', .04))[k % 2])
def tambor(m, n, r):
    """Blancos: tambores abollados con una diana pintada; uno ya perdió."""
    _suelo(m, n); C = (lej('#a8543a', .12), lej('#4f7a8a', .12), lej('#8a8a55', .12)); bl, ro = lej('#f3ead6', .05), lej('#c8382e', .04)
    for q, (x, z, cae) in enumerate(((0, 0, 0), (.62, .22, 0), (-.62, .30, 1))):
        ax = Y if not cae else uni(V(.35, 0, 1)); o = V(x, 0 if not cae else .23, z); u = X if not cae else uni(np.cross(Y, ax)); w = np.cross(ax, u) if not cae else Y
        m.loft([ovalo(o + ax*h, u, w, k, k, n=13, p=2) for h, k in ((0, .20), (.02, .225), (.17, .205 if q == 1 else .222), (.20, .235), (.22, .222), (.38, .222), (.40, .235), (.42, .214), (.62, .225), (.64, .20))], C[q], jit=.05)
        if not cae: [m.gema(o + V(0, .32, .225 + .004*k), Z, a, .006, c_, 'Pelo', n=13) for k, (a, c_) in enumerate(((.145, bl), (.100, ro), (.055, bl)))]
        for k in range(3): g = .5 + k*.6; m.gema(o + ax*(.12 + .17*k) + (u*math.sin(g) + w*math.cos(g))*.224, uni(u*math.sin(g) + w*math.cos(g)), .030, .004, lej('#2b2623', .05), 'Pelo', n=7)
def municion(m, n, r):
    """Cajones abiertos con las seis granadas, cada una de su color."""
    _suelo(m, n); p0, p1 = lej('#7c7a4a', .10), lej('#686840', .10); C = [lej(c, .04) for c in ('#5a6338', '#7ed63a', '#a86be8', '#f6efdc', '#e0402c', '#6fa3d8')]
    for q, (x, y, z, g) in enumerate(((0, 0, 0, .1), (.72, 0, .12, -.25), (.30, .30, .02, .05))):
        u, w = V(math.cos(g), 0, -math.sin(g)), V(math.sin(g), 0, math.cos(g)); c = V(x, y, z); [m.caja(c + w*s*.20 + Y*(.05 + .10*i), u, Y, w, (.33, .046, .014), (p0, p1)[i % 2], b=.12, jit=.05) for s in (1, -1) for i in range(3)]; [m.caja(c + u*s*.32 + Y*(.05 + .10*i), w, Y, u, (.20, .046, .014), (p1, p0)[i % 2], b=.12, jit=.05) for s in (1, -1) for i in range(3)]; m.caja(c + Y*.20, u, Y, w, (.31, .01, .19), lej('#4a4030', .1))
        if q != 0: [m.gema(c + Y*.235 + u*(-.22 + .148*i) + w*(-.09 + .18*j), Y, .064, .05, C[(i + 2*j + q) % 6], 'Pelo', n=9) for i in range(4) for j in range(2)]
def bandera(m, n):
    """La del batallón: una margarita sobre morado."""
    _suelo(m, n); mo, mo2, bl, am = lej('#6b4a94', .06), lej('#5a3d80', .06), lej('#fbf7ee', .03), lej('#f5b92e', .03); m.tubo([V(0, 0, 0), V(.01, 1.4, 0), V(0, 2.9, 0)], [.036, .030, .024], lej('#8a6340', .1), n=7); m.gema(V(0, 2.95, 0), Y, .055, .07, am, 'Pelo', n=7); on = lambda x: .10*math.sin(x*5.2)*min(1, x*1.4)
    for j in range(10): x0, x1 = .03 + .125*j, .03 + .125*(j + 1); a, b = V(x0, 2.42, on(x0)), V(x1, 2.42, on(x1)); e = uni(b - a); m.caja((a + b)/2 - Y*.05*x0, e, Y, np.cross(e, Y), (np.linalg.norm(b - a)/2 + .006, .37, .008), mo if j % 4 < 2 else mo2, b=.05)
    for s in (1, -1):
        c = V(.62, 2.40, on(.62) + s*.024)
        for k in range(9): g = TAU*k/9; m.mechon(c, uni(V(math.cos(g), math.sin(g), 0)), .235, .062, .008, bl, bl, arriba=Z*s, perfil=((0, .4), (.45, 1), (.85, .75), (1, .15)))
        m.gema(c + Z*s*.012, Z*s, .072, .020, am, 'Pelo', n=10)
def red(m, n, r):
    """Toldo de camuflaje sobre cuatro palos."""
    _suelo(m, n); pa = lej('#8a6340', .14); C = [lej(c, .16) for c in ('#5d6e3c', '#7a7a46', '#4b5a36', '#8c7a4e')]; W_, L_ = 1.15, .85; H_ = lambda x, z: 1.72 - .20*math.cos(x/W_*1.5)*math.cos(z/L_*1.5) + .03*math.sin(x*9 + z*7)
    [m.tubo([V(sx*W_, 0, sz*L_), V(sx*W_*1.01, .9, sz*L_), V(sx*W_, 1.82, sz*L_)], [.040, .034, .030], pa, n=6, jit=.05) for sx in (1, -1) for sz in (1, -1)]
    for i in range(10):
        for j in range(7):
            x, z = -W_ + 2*W_*(i + .5)/10, -L_ + 2*L_*(j + .5)/7; g = r.uniform(0, TAU); p = V(x, H_(x, z), z); m.mechon(p, uni(V(math.cos(g), -.15, math.sin(g))), .26, .085, .012, C[int(r.integers(0, 4))], C[int(r.integers(0, 4))], arriba=Y, perfil=((0, .5), (.4, 1), (.8, .7), (1, .3)))
    for k in range(16): g = TAU*k/16; x, z = W_*max(-1, min(1, 1.35*math.cos(g))), L_*max(-1, min(1, 1.35*math.sin(g))); m.mechon(V(x, H_(x, z), z), uni(V(.2*math.cos(g), -1, .2*math.sin(g))), r.uniform(.18, .34), .070, .010, C[k % 4], C[(k + 1) % 4], arriba=V(math.cos(g), .2, math.sin(g)))
def trinchera(m, n, r):
    """La trinchera del fondo: tablones, sacos encima y un periscopio."""
    _suelo(m, n); p0, p1 = lej('#8a6340'), lej('#6f5034'); K = [lej(c) for c in ('#b8a274', '#a8926a', '#c4b084')]
    for i in range(13): x = -1.95 + .325*i; m.caja(V(x, .24, 0), X, Y, Z, (.150, .24 + .02*(i % 3), .035), (p0, p1)[i % 2], b=.1, jit=.06)
    for f_, (y, k0) in enumerate(((.56, 9), (.72, 8))):
        for k in range(k0): x = (k - (k0 - 1)/2)*.44; c = V(x, y, .02*(k % 2)); m.loft([ovalo(c + X*u, Z, Y, w, h, n=9, p=2.4) for u, w, h in ((-.215, .05, .03), (-.17, .13, .08), (0, .15, .092), (.17, .13, .08), (.215, .05, .03))], K[(k + f_) % 3], jit=.06)
    m.tubo([V(1.1, .6, -.12), V(1.1, 1.28, -.12)], [.05, .05], lej('#5a6338'), n=8); m.caja(V(1.1, 1.30, -.06), X, Y, Z, (.062, .062, .11), lej('#5a6338'), b=.15); m.gema(V(1.1, 1.30, .056), Z, .042, .008, lej('#9fd8e8', .02), 'Pelo', n=9)
def cerca(m, n, r):
    """Estacas con cintas amarillas de aviso."""
    _suelo(m, n); pa = lej('#8a6340', .12); P = [V(-1.5 + 1.0*i, 0, .06*math.sin(i*2)) for i in range(4)]; [m.tubo([p, p + V(.03*math.sin(i), .62, 0)], [.040, .030], pa, n=6, jit=.05) for i, p in enumerate(P)]
    for a, b in zip(P, P[1:]):
        for k in range(8): u, v = k/8, (k + 1)/8; f = lambda q: a*(1 - q) + b*q + Y*(.50 - .10*4*q*(1 - q)); c = (f(u) + f(v))/2; e = uni(f(v) - f(u)); m.caja(c, e, uni(np.cross(Z, e)), Z, (np.linalg.norm(f(v) - f(u))/2 + .002, .030, .004), (lej('#f2b51f', .05), lej('#2b2a30', .05))[k % 2])

# (qué, x, z, giro en grados, tamaño)
LUGARES = [('trinchera', 3.2, 1.2, -84, 1.0), ('letrero', 2.40, -.30, -62, 1.0), ('tendedero', 3.9, 4.6, -100, 1.05), ('caseta', 5.4, 2.6, -84, 1.12), ('tambor', 2.9, 3.35, -76, 1.0), ('municion', 2.9, -2.1, -70, .95), ('bandera', 3.1, -3.9, -78, .92), ('red', 4.6, -2.7, -78, 1.05), ('carpa', 7.0, -.2, -80, 1.25), ('cerca', 2.8, 6.2, -80, 1.0), ('letrero', 2.6, 7.6, -96, .95), ('bambu', 6.2, 5.6, -80, 1.0), ('helecho', 4.6, .1, 0, 1.0), ('helecho', 4.4, 6.9, 0, 1.1), ('arbol', 11.1, 1.8, 0, 1.38), ('arbol', 11.7, -5.5, 40, 1.56), ('arbol', 12.7, 6.5, 80, 1.66), ('arbol', 10.0, 11.2, 10, 1.47), ('arbol', 9.5, -10.2, 20, 1.47), ('arbol', 15.2, -1.0, 60, 1.93),
           ('letrero', -2.5, 3.7, 78, 1.0), ('trinchera', -3.4, 1.0, 86, 1.0), ('tendedero', -3.9, -2.4, 80, 1.05), ('caseta', -5.4, -.4, 84, 1.12), ('municion', -3.0, -1.0, 74, .95), ('tambor', -2.9, 5.4, 100, 1.0), ('red', -4.8, 4.9, 84, 1.05), ('bandera', -3.0, 7.0, 80, .92), ('carpa', -7.0, 3.0, 86, 1.25), ('cerca', -2.8, -4.4, 80, 1.0), ('bambu', -5.8, 7.6, 80, 1.1), ('helecho', -4.4, 2.4, 0, 1.1), ('arbol', -11.9, 0.8, 30, 1.56), ('arbol', -11.1, 8.0, 0, 1.47), ('arbol', -12.7, -7.5, 50, 1.75), ('arbol', -7.4, 13.8, 70, 1.47), ('arbol', -6.9, -13.0, 25, 1.47),
           ('arbol', -3.7, 19.4, 0, 1.75), ('arbol', 1.6, 20.5, 60, 2.02), ('arbol', 5.8, 18.2, 30, 1.66), ('arbol', -2.1, -18.8, 0, 1.93), ('arbol', 3.4, -18.0, 40, 1.75), ('trinchera', .6, -7.2, 0, 1.15), ('letrero', -1.7, -6.4, 10, 1.0), ('caseta', 2.6, -8.6, -12, 1.12), ('carpa', -3.6, -9.4, 20, 1.25), ('tambor', -.9, 11.0, 180, 1.0), ('red', 2.4, 12.4, 180, 1.1),
           *[('mata', s*(2.5 + .6*((k*7) % 3)/2), -7.5 + 1.9*k, 0, 1.0 + .15*(k % 3)) for k in range(10) for s in (1, -1)]]
CON_AZAR = ('bambu', 'helecho', 'sacos', 'neumaticos', 'cajas', 'mata', 'arbol', 'letrero', 'tambor', 'municion', 'red', 'trinchera', 'cerca')
ANCHOS = dict(caseta=1.0, carpa=1.8, arbol=2.0, bambu=1.0, red=1.5, trinchera=2.0, tendedero=1.4, cerca=1.6)
def _arma(a):
    q, v, f_ = a; m = Modelo('Campo', 5 + v); m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Tinta', (.5, .5, .5), rug=.8); r = np.random.default_rng(40 + v*7 + len(q)); f = globals()[q]; f(*((m, 'A', r) if q in CON_AZAR else (m, 'A')))
    if q not in ('terreno', 'margaritas'): m.hornear_luz(dist=.35, dirs=60, minimo=.45, gama=.85, tinte=(1.0, .95, .96))
    m.escribir(f'{f_}.{os.getpid()}'); os.replace(f'{f_}.{os.getpid()}', f_)
class Poligono:
    def __init__(s, carpeta=None):
        carpeta = carpeta or os.path.join(tempfile.gettempdir(), 'zorrillo_campo'); os.makedirs(carpeta, exist_ok=True); s.P = []; hechos = {}; sello = int(os.path.getmtime(os.path.abspath(__file__))); faltan = {}
        for i, (q, x, z, g, e) in enumerate([('terreno', 0, 0, 0, 1), ('margaritas', 0, 0, 0, 1)] + LUGARES):
            v = i % 3 if q in ('bambu', 'helecho', 'mata', 'arbol') else 0; f_ = hechos.setdefault((q, v), os.path.join(carpeta, f'{q}_{v}_{sello}.glb'))
            if not os.path.exists(f_): faltan[(q, v)] = (q, v, f_)
            h = math.radians(g); R = np.eye(4); R[:3, :3] = np.array([[math.cos(h), 0, math.sin(h)], [0, 1, 0], [-math.sin(h), 0, math.cos(h)]])*e; R[:3, 3] = (x, 0, z); s.P.append((f_, R, q))
        if faltan:
            import multiprocessing as mp
            if mp.current_process().daemon: [_arma(a) for a in faltan.values()]
            else:
                with mp.get_context('fork').Pool(4) as p: p.map(_arma, list(faltan.values()), 1)
        s.P0, s.escs, s.escenas = s.P, {}, {}; s.gira(0)
    def gira(s, g):
        """Da vuelta el polígono entero, para que cada escena tenga otro fondo."""
        h = math.radians(g); R = np.eye(4); R[:3, :3] = [[math.cos(h), 0, math.sin(h)], [0, 1, 0], [-math.sin(h), 0, math.cos(h)]]; s.P = [(f, R @ M, q) for f, M, q in s.P0]; s.esc = s.escs.setdefault(g, {}); return s
    _t = PC.Aerodromo._t
    def tris(s, st, camaras, luz={}, holgura=1.25):
        """camaras: lista de (ojo, foco). Quedan afuera los adornos que estarían entre el ojo y la acción en cualquiera de ellas."""
        return [s._t(st, i, luz) for i, (f, R, q) in enumerate(s.P) if i < 2 or not any(_tapa(R[:3, 3], o, c, ANCHOS.get(q, .8), holgura) for o, c in camaras)]

def atardecer(cam=0.0, clave=44.0, alto=40.0):
    """La hora dorada: sol naranjo de costado, sombra malva y cielo de durazno a lila."""
    return dict(clave=(dire(cam + clave, alto), hx('ffdcae')*2.05), relleno=(dire(cam - 50, 20), hx('b7b4ee')*.46), contraluz=(dire(cam + 190, 26), hx('ffb27c')*.86), amb=(hx('c9bfe6')*.64, hx('9a8a72')*.40), borde=hx('ffdcb0')*.26,
                cielo=(hx('ffd9ae')*.98, hx('f3b4a6')*.86, hx('b795cc')*.78, hx('6d6fb8')*.74), lejos=hx('dcb4b4')*.86, sol=(dire(cam + 150, 14), np.array([1.0, .74, .44])*1.0), nubes=.8, estrellas=0.0,
                piso=dict(piedra=hx('84805a')*.56, junta=hx('7a7752')*.56, oro=hx('84805a'), emblema=0.0, reflejo=.0, niebla=24.0, baldosa=1.25))
if __name__ == '__main__':
    from lamina_personaje import *
    import multiprocessing as mp
    c = Poligono(); st = Estudio(960, 540, ss=2, R=2048); CAM = [(-58, 6, 6.5, 0, .9, 1.2), (-24, 7, 7.5, 0, 1.2, .5), (-130, 8, 7, 0, 1.0, 0), (64, 6, 7, 0, 1.0, 1.0), (10, 8, 6, 0, 1.0, 0), (-40, 14, 12, 0, 1.2, 2)]
    def una(k): g, al, d, *f = CAM[k]; cm = camara(giro=math.radians(g), altura=math.radians(al), distancia=d, foco=f); return Image.fromarray(st.dibujar(c.tris(st, [(cm[0], f)], luz=LUZ_JUEGO), cm, fov=30, amb=atardecer(g), centro=(f[0], .5, f[2]), radio=7.0, vineta=.16))
    with mp.get_context('fork').Pool(3) as p: I = p.map(una, range(len(CAM)))
    o = Image.new('RGB', (1920, 540*3)); [o.paste(q, ((k % 2)*960, (k//2)*540)) for k, q in enumerate(I)]; o.save(sys.argv[1], quality=88)
