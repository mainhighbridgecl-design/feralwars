"""El puesto de avanzada del campamento del lince, a primera hora y con neblina: muro de troncos, barrera, erizos de acero, torre de vigía y el rincón
de tejer. Aquí todo lo que se queda quieto más de un día termina con bufanda: los postes, los árboles y hasta los erizos.

`Puesto()` arma los adornos una sola vez; `tris(st, camaras)` devuelve los que no tapan la pelea. `amanecer(giro)` es la luz.
"""
import math, os, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
from estudio import dire, hx, Escena
import comando_campo as CC, piloto_campo as PC, zorrillo_campo as ZC
from piloto_campo import _tapa
TAU, X, Y, Z = CC.TAU, CC.X, CC.Y, CC.Z
AIRE = np.array(rgb('#aeb9c9')); CC.LEJOS_ = AIRE; PC.AIRE_ = AIRE; ZC.AIRE = AIRE
def lej(c, k=.20): return np.array(rgb(c) if isinstance(c, str) else c)*(1 - k) + AIRE*k
def _suelo(m, n): m.pieza(n, (0, 0, 0))
bambu, helecho, sacos, carpa, mata, cajas, neumaticos, mancha = CC.bambu, CC.helecho, CC.sacos, CC.carpa, CC.mata, CC.cajas, CC.neumaticos, ZC.mancha
LANAS = [('#e0554a', '#fbeedd'), ('#f2b83a', '#c2572f'), ('#4fa8b8', '#fbeedd'), ('#7d5aa8', '#f2b83a'), ('#5f9a58', '#fbeedd'), ('#e58aa6', '#7d5aa8')]

def bufanda_de(m, c, r, alto, k, cae=True, n=11, semi=0):
    """Tejido con franjas envuelto en algo redondo de radio r (número o función de la altura); una punta cuelga con flecos."""
    a, b = (lej(q, .05) for q in LANAS[k % len(LANAS)]); R_ = r if callable(r) else (lambda y: r); F = max(4, int(alto/.040)); h = alto/F
    for j in range(F):
        y = (j + .5)*h; q = R_(y); m.loft([ovalo(c + Y*(y + d), X, Z, q + w, q + w, n=n, p=2.0, fase=.3*(j % 2)) for d, w in ((-h*.52, .004), (-h*.25, .026), (h*.25, .026), (h*.52, .004))], a if (j//2) % 2 == 0 else b, 'Pelo', tapas=(False, False), jit=.05)
    if cae:
        g = .5 + semi; e = V(math.sin(g), 0, math.cos(g)); u = uni(np.cross(Y, e)); q = R_(alto*.5) + .034; m.gema(c + Y*alto*.55 + e*q, e, .055, .040, a, 'Pelo', n=8)
        for s_, L in ((-.6, .30), (.5, .22)):
            for j in range(6): y = alto*.5 - L*(j + .5)/6; m.caja(c + Y*y + e*(q + .004*j) + u*(s_*.055 + .010*math.sin(j)), u, Y, e, (.042, L/12 + .003, .012), a if (j//2) % 2 == 0 else b, b=.15, jit=.04)
            [m.tubo([c + Y*(alto*.5 - L) + e*(q + .02) + u*(s_*.055 + w), c + Y*(alto*.5 - L - .055) + e*(q + .025) + u*(s_*.055 + w*1.3)], [.007, .005], b, n=4) for w in (-.03, -.01, .01, .03)]
def pompon(m, c, r, col):
    g = math.pi*(3 - math.sqrt(5)); [m.gema(c + r*.55*V(math.sqrt(max(0, 1 - y*y))*math.cos(g*i), y, math.sqrt(max(0, 1 - y*y))*math.sin(g*i)), V(math.sqrt(max(0, 1 - y*y))*math.cos(g*i), y, math.sqrt(max(0, 1 - y*y))*math.sin(g*i)), r*.42, r*.5, col, 'Pelo', n=6) for i, y in ((i, 1 - 2*(i + .5)/24) for i in range(24))]
def ovillo(m, c, r, col, r_):
    m.loft([ovalo(c + Y*r*math.sin(a), X, Z, r*math.cos(a), r*math.cos(a), n=12, p=2) for a in np.linspace(-1.5, 1.5, 8)], col, jit=.04)
    for k in range(5): e = uni(r_.normal(size=3)); u = uni(np.cross(e, X)); w = np.cross(e, u); m.tubo([c + (u*math.cos(a) + w*math.sin(a))*r*1.02 + e*r*.10*math.sin(3*a) for a in np.linspace(0, TAU, 15)], [r*.07]*15, np.asarray(col)*(.86 if k % 2 else 1.06), n=4, jit=.03)

def terreno(m, n):
    """Tierra pisada con pasto con rocío, charcos chicos y las huellas partidas en dos de quien ya sabes. Todo casi a ras."""
    _suelo(m, n); r = np.random.default_rng(17); b0, b1, b2, a0, a1 = lej('#66593f', .12), lej('#54493a', .10), lej('#7d6f52', .14), lej('#9fc4d6', .10), lej('#c9e2ea', .06)
    for x, z, R_ in ((-1.7, 1.9, .85), (1.9, 3.3, .95), (2.2, -1.3, .72), (-2.2, 4.9, .80), (-2.5, -1.6, .85), (1.2, 6.4, .8), (.1, -3.4, .8), (-.5, 8.2, .9), (2.9, 1.1, .6)): s = x*3 + z; mancha(m, r, (x, z), R_, .0025, b0, 20, s); mancha(m, r, (x + .06, z - .05), R_*.62, .0040, b2, 18, s + 1)
    for x, z, R_ in ((2.35, 2.6, .30), (-2.25, .3, .26), (1.7, -2.6, .28), (-1.9, 6.6, .32)): mancha(m, r, (x, z), R_*1.25, .0050, b1, 16, x); mancha(m, r, (x, z), R_, .0065, a0, 16, x + 1); mancha(m, r, (x + .04, z + .05), R_*.45, .0075, a1, 12, x + 2)
    for k in range(26):          # sus huellas: dos medias lunas hondas
        z = -5.6 + .60*k; x = 2.05 + .45*math.sin(z*.5) + .16*(-1)**k
        for s in (1, -1): m.loft([np.array([V(x + s*.040 + a*.034*f, .0062, z + b*.075*f) for a, b in ((0, 1.1), (.8, .5), (1, -.2), (.7, -.9), (-.5, -1), (-.8, -.2), (-.6, .6))]) for f in (1.0, .4, .02)], b1, tapas=(False, True), jit=.04)
    v0, v1, v2 = lej('#4f7a4a', .12), lej('#76a35c', .14), lej('#d5e8dc', .10)
    for k in range(70):
        g = r.uniform(0, TAU); d = r.uniform(1.9, 5.4); p = V(math.cos(g)*d, 0, 1.2 + math.sin(g)*d*1.25)
        for j in range(5): c = r.uniform(0, TAU); L = r.uniform(.07, .17); m.mechon(p + V(math.cos(c), 0, math.sin(c))*.03, uni(V(math.cos(c)*.55, 1, math.sin(c)*.55)), L, .012, .004, v0, (v1, v2)[j == 0], arriba=V(math.sin(c), .2, math.cos(c)))
def florcitas(m, n):
    """Dientes de león: aquí nadie corta el pasto, porque Bolita se esconde ahí."""
    _suelo(m, n); r = np.random.default_rng(23); a, am, bl = lej('#5e8f3c', .08), lej('#f6c22f', .02), lej('#fbf7ee', .02)
    for k in range(30):
        g = r.uniform(0, TAU); d = r.uniform(2.2, 5.2); p = V(math.cos(g)*d, 0, 1.2 + math.sin(g)*d*1.2); alto = r.uniform(.10, .20); t = p + V(r.uniform(-.03, .03), alto, r.uniform(-.03, .03)); m.tubo([p, (p + t)/2 + V(.008, 0, 0), t], [.007, .006, .005], a, n=4)
        if k % 3: m.gema(t, Y, .036, .026, am, 'Pelo', n=9); [m.mechon(t, uni(V(math.cos(c), .5, math.sin(c))), .046, .014, .003, am, am, arriba=Y) for c in np.linspace(0, TAU, 9, endpoint=False)]
        else: [m.tubo([t, t + .055*uni(V(math.cos(c)*q, h, math.sin(c)*q))], [.0022, .006], bl, n=4) for h, q in ((.95, .3), (.45, .9), (-.15, 1)) for c in np.linspace(0, TAU, 8, endpoint=False)]
def muro(m, n, r):
    """Troncos en punta, una aspillera y sacos al pie."""
    _suelo(m, n); C = [lej(c) for c in ('#8a6546', '#7a573b', '#97714e')]; cl = lej('#d9b586', .14)
    for i in range(13):
        x = -1.92 + .32*i; h = 1.66 + .10*math.sin(i*2.3) - (.62 if i in (6, 7) else 0); m.loft([ovalo(V(x, y, .02*math.sin(i*3)), X, Z, w, w, n=9, p=2.2) for y, w in ((0, .165), (h*.5, .155), (h - .22, .150), (h - .04, .06), (h, .015))], lambda u, k, c, q, i=i, h=h: cl if c[1] > h - .16 else C[i % 3], jit=.06)
    for y in (.45, 1.18): m.caja(V(0, y, .19), X, Y, Z, (2.05, .058, .045), C[1], b=.1, jit=.06); [m.gema(V(-1.8 + .72*k, y, .24), Z, .024, .014, lej('#c6ccd2', .06), 'Pelo', n=6) for k in range(6)]
    K = [lej(c) for c in ('#c4ae80', '#b39b72', '#cdb98e')]
    for f_, (y, k0) in enumerate(((.10, 8), (.27, 7))):
        for k in range(k0): x = (k - (k0 - 1)/2)*.46; c = V(x, y, .44 + .03*(k % 2)); m.loft([ovalo(c + X*u, Z, Y, w, h, n=9, p=2.4) for u, w, h in ((-.225, .05, .03), (-.18, .14, .085), (0, .16, .098), (.18, .14, .085), (.225, .05, .03))], K[(k + f_) % 3], jit=.06)
def barrera(m, n):
    """La barrera del paso: palo con franjas, contrapeso y el letrero de ALTO. El contrapeso ya tiene gorro."""
    from bisonte import escribe
    _suelo(m, n); am, ne, ac = lej('#f6b81f', .03), lej('#26262e', .02), lej('#7e93a2', .10); m.caja(V(0, .50, 0), X, Y, Z, (.12, .50, .10), ac, b=.12, jit=.03); m.caja(V(0, 1.03, 0), X, Y, Z, (.15, .05, .13), lej('#5d717f', .08), b=.2)
    e = uni(V(1, .10, 0)); o = V(0, .92, .14); u = uni(np.cross(Z, e))
    for i in range(14): m.caja(o + e*(-.62 + .22*(i + .5)), e, u, Z, (.110, .055, .045), am if i % 2 else ne, b=.10, jit=.02)
    c = o - e*.80; m.caja(c, e, u, Z, (.20, .19, .13), lej('#5d717f', .06), b=.15, jit=.03); bufanda_de(m, c + Y*.10, .20, .16, 0, cae=False); pompon(m, c + Y*.34, .085, lej('#fbeedd', .03))
    q = o + e*1.30 - Y*.02 + Z*.06; O = lambda k, z: np.array([q + V(k*math.cos(a), k*math.sin(a), z) for a in np.linspace(math.pi/8, TAU + math.pi/8, 8, endpoint=False)]); m.loft([O(.33, -.012), O(.33, .012)], lej('#fff4e4', .02), jit=0); m.loft([O(.295, .010), O(.295, .022)], lej('#d8382e', .01), jit=0); escribe(m, lambda a, b: q + V(a, b - .055, .034), 'ALTO', .12, .085, .125, .0125, lej('#fffaf0', .0), 'Pelo')
def erizo(m, n, r):
    """Erizo de acero: tres vigas cruzadas. Pincha menos con lana."""
    _suelo(m, n); C = [lej(c, .10) for c in ('#6c7f8e', '#5a6b79', '#7d92a1')]; o = V(0, .46, 0)
    for k, d in enumerate((uni(V(.86, .82, .30)), uni(V(-.80, .82, .42)), uni(V(.06, .80, -.92)))):
        u = uni(np.cross(d, Y)); w = np.cross(d, u); [m.caja(o + u*s*.052, d, w, u, (.60, .060, .012), C[k], b=.1, jit=.05) for s in (1, -1)]; m.caja(o, d, u, w, (.60, .050, .012), C[(k + 1) % 3], b=.1, jit=.05); [m.gema(o + d*q + u*.068, u, .016, .010, lej('#dbe3ea', .05), 'Pelo', n=6) for q in (-.45, -.25, .25, .45)]
    k = int(r.integers(0, 5)); a, b = (lej(q, .04) for q in LANAS[k]); d = uni(V(.86, .82, .30)); u = uni(np.cross(d, Y)); w = np.cross(d, u)
    for j in range(7): m.loft([ovalo(o + d*(.26 + .038*j + q), u, w, .085 + z, .085 + z, n=9, p=2.2) for q, z in ((-.019, 0), (-.008, .016), (.008, .016), (.019, 0))], a if (j//2) % 2 == 0 else b, tapas=(False, False), jit=.05)
    pompon(m, o + d*.66, .062, b)
def torre(m, n):
    """La torre de vigía, con techo de lona y una cinta tejida en cada pata."""
    _suelo(m, n); pa, pb, te, te2 = lej('#8a6546'), lej('#76543a'), lej('#5f7f8c'), lej('#4e6b78'); W_, H_ = .78, 2.35; esq = [(a, b) for a in (1, -1) for b in (1, -1)]
    for i, (a, b) in enumerate(esq): m.tubo([V(a*W_*1.18, 0, b*W_*1.18), V(a*W_, H_, b*W_), V(a*W_*.96, H_ + 1.25, b*W_*.96)], [.085, .070, .055], pa, n=7, jit=.05); bufanda_de(m, V(a*W_*1.10, .55, b*W_*1.10), .078, .28, i, cae=False)
    for s in (1, -1):
        for A, B_ in ((V(s*W_*1.12, .5, -W_*1.1), V(s*W_, H_ - .25, W_)), (V(-W_*1.1, .5, s*W_*1.12), V(W_, H_ - .25, s*W_))): m.tubo([A, B_], [.038, .038], pb, n=5, jit=.05)
    for k in range(8): m.caja(V(-W_ + 2*W_*(k + .5)/8, H_, 0), Z, Y, X, (W_ + .16, .030, W_/8 - .006), (pa, pb)[k % 2], b=.1, jit=.06)
    for s in (1, -1):
        for y in (.32, .58): m.caja(V(0, H_ + y, s*(W_ + .05)), X, Y, Z, (W_ + .08, .045, .022), pb, b=.1); m.caja(V(s*(W_ + .05), H_ + y, 0), Z, Y, X, (W_ + .08, .045, .022), pa, b=.1)
        for k in range(6): m.loft([np.array([V(-W_ - .28 + (2*W_ + .56)*(k + q)/6, H_ + 1.22 + d, s*(W_ + .30)) for q, d in ((0, 0), (.5, .03), (1, 0), (1, -.03), (.5, 0), (0, -.03))]), np.array([V(-W_ - .28 + (2*W_ + .56)*(k + q)/6, H_ + 1.72 + d, 0) for q, d in ((0, 0), (.5, .03), (1, 0), (1, -.03), (.5, 0), (0, -.03))])], (te, te2)[k % 2], jit=.03)
    [m.tubo([V(.20*s, 0, W_*1.32), V(.20*s, H_, W_ + .08)], [.032, .028], pa, n=5) for s in (1, -1)]; [m.tubo([V(-.20, .3*k, W_*1.32 - .0785*k*1.3), V(.20, .3*k, W_*1.32 - .0785*k*1.3)], [.022, .022], pb, n=5) for k in range(1, 8)]
def poste(m, n, r):
    """Tres postes con cordel; cada uno con su bufanda y su gorrito."""
    _suelo(m, n); pa = lej('#8a6546', .10); k0 = int(r.integers(0, 4)); P = [V(-1.15 + 1.15*i, 0, .07*math.sin(i*2.4)) for i in range(3)]
    for i, p in enumerate(P):
        h = .86 + .08*math.sin(i*4); m.tubo([p, p + V(.02, h*.5, 0), p + Y*h], [.075, .068, .060], pa, n=7, jit=.06); bufanda_de(m, p + Y*(.40 + .06*(i % 2)), .070, .17, k0 + i, semi=.5*i); q = p + Y*h; a, b = (lej(c, .04) for c in LANAS[(k0 + i + 2) % 6])
        [m.loft([ovalo(q + Y*(y0 + d), X, Z, w0 + w, w0 + w, n=10, p=2) for d, w in ((-.022, 0), (-.008, .012), (.012, .010), (.024, -.004))], a if j % 2 else b, tapas=(False, j == 4), jit=.05) for j, (y0, w0) in enumerate(((-.05, .072), (-.01, .070), (.03, .060), (.065, .042), (.095, .020)))]; pompon(m, q + Y*.135, .045, b)
    for a, b in zip(P, P[1:]): m.tubo([a*(1 - u) + b*u + Y*(.66 - .16*4*u*(1 - u)) for u in np.linspace(0, 1, 9)], [.012]*9, lej('#e8dcc0', .08), n=4)
def letrero(m, n, r):
    """CUIDADO: BOLITA."""
    from bisonte import escribe
    _suelo(m, n); pa, ta, ne = lej('#8a6546', .10), lej('#f4e3bf', .04), lej('#3a2a22', .02); [m.tubo([V(s*.34, 0, -.03), V(s*.34, .62, -.03), V(s*.335, 1.18, -.03)], [.042, .036, .032], pa, n=6, jit=.05) for s in (1, -1)]
    [m.caja(V(0, .94 + .20*k, .012), X, Y, Z, (.52 - .02*(k % 2), .094, .020), (ta, lej('#ead6ac', .05))[k % 2], b=.12, jit=.03) for k in (-1, 0, 1)]; escribe(m, lambda a, b: V(a, 1.06 + b, .040), 'CUIDADO', .115, .072, .108, .0105, lej('#c8382e', .02), 'Pelo'); escribe(m, lambda a, b: V(a - .13, .835 + b, .040), 'BOLITA', .100, .062, .094, .0092, ne, 'Pelo')
    c = V(.335, .865, .038); m.gema(c, Z, .088, .016, lej('#cf9a63', .02), 'Pelo', n=12); [m.tubo([c + V(.080*math.cos(a), .080*math.sin(a)*q, .014) for a in np.linspace(.3, math.pi - .3, 7)], [.006]*7, lej('#7c4d30', .02), n=4) for q in (.35, .75, 1.0)]; m.gema(c + V(-.090, -.040, .01), Z, .032, .014, lej('#f0b89a', .02), 'Pelo', n=8); [m.gema(c + V(-.100 + .02*q, -.030, .026), Z, .006, .004, ne, 'Pelo', n=6) for q in (0, 1)]
def rincon(m, n, r):
    """El rincón de tejer: banca de tronco, canasto con ovillos y una bufanda larguísima a medio terminar."""
    _suelo(m, n); pa, cl, mi = lej('#8a6546', .10), lej('#dcb98a', .10), [lej(c, .08) for c in ('#c99a5c', '#b48549')]
    m.tubo([V(-.75, .26, 0), V(0, .27, 0), V(.75, .26, 0)], [.20, .21, .20], lambda u, k, c, q: cl if abs(c[0]) > .74 else pa, n=11, jit=.05); [m.caja(V(s*.48, .06, 0), X, Y, Z, (.10, .06, .22), pa, b=.15, jit=.05) for s in (1, -1)]
    c = V(1.15, 0, .15)
    for j in range(5): m.loft([ovalo(c + Y*(.055*j + d), X, Z, .20 + .018*j + w, .20 + .018*j + w, n=13, p=2, fase=.24*(j % 2)) for d, w in ((0, 0), (.015, .018), (.040, .018), (.055, 0))], mi[j % 2], tapas=(j == 0, False), jit=.07)
    for k, (x, y, z, q) in enumerate(((-.09, .30, .05, .115), (.10, .31, .04, .110), (0, .33, -.10, .105), (.02, .44, .0, .095))): ovillo(m, c + V(x, y, z), q, lej(LANAS[(k*2 + 1) % 6][0], .03), r)
    for s in (1, -1): m.tubo([c + V(.06*s, .42, .02), c + V(.20*s, .74, .06)], [.011, .009], lej('#e9c78f', .05), n=5); m.gema(c + V(.20*s, .75, .06), V(.3*s, 1, 0), .022, .022, lej('#d8382e', .03), 'Pelo', n=7)
    A = [V(.25, .49, .02), V(.22, .47, .22), V(.18, .22, .32), V(.10, .03, .50), V(-.25, .02, .70), V(-.62, .02, .62), V(-.90, .02, .85), V(-1.25, .02, .80)]; P = [A[int(i)]*(1 - i % 1) + A[min(len(A) - 1, int(i) + 1)]*(i % 1) for i in np.linspace(0, len(A) - 1.001, 40)]
    for i, (a, b) in enumerate(zip(P, P[1:])): e = uni(b - a); u = uni(np.cross(e, Y) if abs(e[1]) < .9 else X); m.caja((a + b)/2, e, u, np.cross(e, u), (np.linalg.norm(b - a)/2 + .004, .085, .012), lej(LANAS[(i//4) % 6][(i//2) % 2], .04), b=.12, jit=.05)
def fogata(m, n, r):
    """Fueguito apagado con la tetera del mate."""
    _suelo(m, n); pi = [lej(c, .10) for c in ('#8d97a3', '#77818e', '#a3adb8')]; ce, ac = lej('#4a443f', .10), lej('#7e93a2', .06); mancha(m, r, (0, 0), .30, .006, ce, 14, 1)
    for k in range(9): g = TAU*k/9; w = .075 + .015*math.sin(k*3); p = V(.34*math.cos(g), 0, .34*math.sin(g)); m.loft([ovalo(p + Y*h, X, Z, w*f, w*f*.85, n=7, p=2.4, fase=float(k)) for h, f in ((0, 1), (.06, 1.02), (.10, .7), (.115, .3))], pi[k % 3], jit=.08)
    [m.tubo([V(.24*math.cos(g), .02, .24*math.sin(g)), V(-.05*math.cos(g), .16, -.05*math.sin(g))], [.036, .030], lej('#5b4030', .10), n=6, jit=.08) for g in (0, 1.3, 2.5, 3.8, 5.1)]; [m.tubo([V(.44*math.cos(g), 0, .44*math.sin(g)), V(0, .92, 0), V(-.05*math.cos(g), 1.02, -.05*math.sin(g))], [.022, .018, .016], lej('#8a6546', .10), n=5) for g in (.4, 2.5, 4.6)]
    m.tubo([V(0, .90, 0), V(0, .58, 0)], [.006, .006], ac, n=4); m.loft([ovalo(V(0, .28 + h, 0), X, Z, w, w, n=12, p=2) for h, w in ((0, .11), (.03, .135), (.11, .130), (.17, .085), (.185, .03))], ac, jit=.04); m.tubo([V(.12, .36, 0), V(.19, .40, 0), V(.22, .46, 0)], [.026, .020, .015], ac, n=6); m.tubo([V(-.09, .43, 0), V(-.07, .56, 0), V(.07, .56, 0), V(.09, .43, 0)], [.010]*4, ac, n=5)
def bandera(m, n):
    """La del puesto, tejida a cuadros, con un escudo y las dos medias lunas de su pezuña."""
    _suelo(m, n); m.tubo([V(0, 0, 0), V(.01, 1.4, 0), V(0, 2.9, 0)], [.036, .030, .024], lej('#8a6546', .1), n=7); pompon(m, V(0, 2.97, 0), .085, lej('#e0554a', .03)); on = lambda x: .10*math.sin(x*5.2)*min(1, x*1.4); C = [lej(c, .05) for c in ('#e0554a', '#4fa8b8', '#f2b83a', '#5f9a58')]
    for j in range(8):
        for i in range(5): x0, x1 = .03 + .155*j, .03 + .155*(j + 1); y = 2.70 - .150*i; a, b = V(x0, y, on(x0)), V(x1, y, on(x1)); e = uni(b - a); m.caja((a + b)/2 - Y*.05*x0, e, Y, np.cross(e, Y), (np.linalg.norm(b - a)/2 - .003, .072, .010), C[(j + 2*i) % 4], b=.10, jit=.03); [m.caja((a + b)/2 - Y*(.05*x0 + .036*q), e, Y, np.cross(e, Y), (np.linalg.norm(b - a)/2 - .004, .008, .014), C[(j + 2*i) % 4]*.86, b=.2) for q in (-1, 0, 1)]
    for s in (1, -1):
        c = V(.65, 2.37, on(.65) + s*.030); K = lambda k, z: np.array([c + V(k*a, k*b, s*z) for a, b in ((-.20, .24), (.20, .24), (.22, -.04), (.12, -.22), (0, -.30), (-.12, -.22), (-.22, -.04))][::s]); m.loft([K(1.12, 0), K(1.12, .012)], lej('#fbf3e2', .02), jit=0); m.loft([K(.95, .010), K(.95, .020)], lej('#5d7384', .03), jit=0)
        for q in (1, -1): m.loft([np.array([c + V(q*.070 + a*.060*f, .02 + b*.135*f, s*(.022 + .010*(1 - f))) for a, b in ((0, 1.1), (.8, .5), (1, -.2), (.7, -.9), (-.5, -1), (-.8, -.2), (-.6, .6))][::s]) for f in (1.0, .5, .02)], lej('#fbf3e2', .02), tapas=(False, True), jit=0)
def arbol(m, n, r): PC.arbol(m, n, r); k = int(r.integers(0, 6)); bufanda_de(m, V(0, .52, 0), lambda y: .235 - .06*y, .46, k, semi=float(k))

# (qué, x, z, giro en grados, tamaño)
LUGARES = [('muro', 3.5, 1.3, -84, 1.0), ('letrero', 2.45, -.45, -62, 1.0), ('barrera', 3.2, 5.6, -96, 1.0), ('torre', 6.0, 3.4, -84, 1.05), ('erizo', 2.75, 3.65, -40, .95), ('rincon', 3.3, -2.5, -72, 1.0), ('bandera', 3.0, -4.3, -78, .95), ('poste', 4.4, -1.0, -80, 1.0), ('carpa', 7.0, -1.2, -80, 1.25), ('erizo', 2.7, 7.6, 20, 1.0), ('fogata', 4.4, -3.9, 0, 1.0), ('bambu', 6.4, 7.0, -80, 1.0), ('helecho', 4.8, .4, 0, 1.0), ('helecho', 4.5, 7.2, 0, 1.1), ('arbol', 9.6, 1.4, 0, 1.30), ('arbol', 11.0, -5.5, 40, 1.50), ('arbol', 12.0, 7.0, 80, 1.60), ('arbol', 9.8, 11.4, 10, 1.40), ('arbol', 9.2, -10.2, 20, 1.40), ('arbol', 15.0, -1.0, 60, 1.85),
           ('barrera', -3.0, 3.9, 80, 1.0), ('muro', -3.7, .6, 86, 1.0), ('rincon', -3.2, -2.3, 76, 1.0), ('torre', -6.1, -1.0, 84, 1.05), ('erizo', -2.8, -.9, 30, .95), ('letrero', -2.6, 5.9, 100, 1.0), ('poste', -4.6, 3.6, 84, 1.0), ('bandera', -3.1, 7.4, 80, .95), ('carpa', -7.0, 4.0, 86, 1.25), ('erizo', -2.9, -4.5, 60, 1.0), ('fogata', -4.5, -3.7, 0, 1.0), ('bambu', -5.8, 8.2, 80, 1.1), ('helecho', -4.6, 2.2, 0, 1.1), ('arbol', -10.4, 1.2, 30, 1.50), ('arbol', -10.4, 8.4, 0, 1.40), ('arbol', -12.0, -7.5, 50, 1.70), ('arbol', -7.4, 13.8, 70, 1.40), ('arbol', -6.9, -13.0, 25, 1.40),
           ('arbol', -3.7, 18.0, 0, 1.70), ('arbol', 1.6, 19.5, 60, 1.95), ('arbol', 5.8, 17.4, 30, 1.60), ('arbol', -2.1, -17.6, 0, 1.85), ('arbol', 3.4, -17.0, 40, 1.70), ('muro', .6, -7.4, 0, 1.15), ('letrero', -1.8, -6.4, 10, 1.0), ('torre', 3.0, -9.2, -12, 1.1), ('carpa', -3.6, -9.6, 20, 1.25), ('erizo', -.9, 11.0, 180, 1.1), ('barrera', 2.6, 12.0, 180, 1.1),
           *[('mata', s*(2.6 + .6*((k*7) % 3)/2), -7.5 + 1.9*k, 0, 1.0 + .15*(k % 3)) for k in range(10) for s in (1, -1)]]
CON_AZAR = ('bambu', 'helecho', 'mata', 'arbol', 'letrero', 'muro', 'erizo', 'poste', 'rincon', 'fogata')
ANCHOS = dict(torre=1.4, carpa=1.8, arbol=2.0, bambu=1.0, muro=2.0, barrera=2.0, poste=1.4, rincon=1.3)
VARIAN = ('bambu', 'helecho', 'mata', 'arbol', 'erizo', 'poste')
def _arma(a):
    q, v, f_ = a; m = Modelo('Campo', 5 + v); m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Tinta', (.5, .5, .5), rug=.8); r = np.random.default_rng(40 + v*7 + len(q)); f = globals()[q]; f(*((m, 'A', r) if q in CON_AZAR else (m, 'A')))
    if q not in ('terreno', 'florcitas'): m.hornear_luz(dist=.35, dirs=60, minimo=.45, gama=.85, tinte=(.97, .96, 1.0))
    m.escribir(f'{f_}.{os.getpid()}'); os.replace(f'{f_}.{os.getpid()}', f_)
class Puesto(ZC.Poligono):
    def __init__(s, carpeta=None):
        carpeta = carpeta or os.path.join(tempfile.gettempdir(), 'bisonte_campo'); os.makedirs(carpeta, exist_ok=True); s.P = []; hechos = {}; sello = int(os.path.getmtime(os.path.abspath(__file__))); faltan = {}
        for i, (q, x, z, g, e) in enumerate([('terreno', 0, 0, 0, 1), ('florcitas', 0, 0, 0, 1)] + LUGARES):
            v = i % 3 if q in VARIAN else 0; f_ = hechos.setdefault((q, v), os.path.join(carpeta, f'{q}_{v}_{sello}.glb'))
            if not os.path.exists(f_): faltan[(q, v)] = (q, v, f_)
            h = math.radians(g); R = np.eye(4); R[:3, :3] = np.array([[math.cos(h), 0, math.sin(h)], [0, 1, 0], [-math.sin(h), 0, math.cos(h)]])*e; R[:3, 3] = (x, 0, z); s.P.append((f_, R, q))
        if faltan:
            import multiprocessing as mp
            if mp.current_process().daemon: [_arma(a) for a in faltan.values()]
            else:
                with mp.get_context('fork').Pool(4) as p: p.map(_arma, list(faltan.values()), 1)
        s.P0, s.escs, s.escenas = s.P, {}, {}; s.gira(0)
    def tris(s, st, camaras, luz={}, holgura=1.25): return [s._t(st, i, luz) for i, (f, R, q) in enumerate(s.P) if i < 2 or not any(_tapa(R[:3, 3], o, c, ANCHOS.get(q, .8), holgura) for o, c in camaras)]

def amanecer(cam=0.0, clave=46.0, alto=34.0):
    """Primera hora: sol limón bajo y de costado, sombra celeste y neblina clara al fondo."""
    return dict(clave=(dire(cam + clave, alto), hx('fff0cc')*2.02), relleno=(dire(cam - 50, 20), hx('a9c4ee')*.52), contraluz=(dire(cam + 190, 26), hx('ffd9a0')*.80), amb=(hx('bcd2ee')*.68, hx('8d9a86')*.42), borde=hx('fff0d0')*.26,
                cielo=(hx('fdeccb')*.98, hx('d8dfe6')*.92, hx('9fc0dc')*.86, hx('5f8fc0')*.80), lejos=hx('cfd9e2')*.92, sol=(dire(cam + 150, 12), np.array([1.0, .90, .66])*1.0), nubes=.7, estrellas=0.0,
                piso=dict(piedra=hx('6f8c62')*.58, junta=hx('66825a')*.58, oro=hx('6f8c62'), emblema=0.0, reflejo=.0, niebla=20.0, baldosa=1.25))
if __name__ == '__main__':
    from lamina_personaje import *
    import multiprocessing as mp
    c = Puesto(); st = Estudio(960, 540, ss=2, R=2048); CAM = [(-58, 6, 6.5, 0, .9, 1.2), (-24, 7, 7.5, 0, 1.2, .5), (-130, 8, 7, 0, 1.0, 0), (64, 6, 7, 0, 1.0, 1.0), (10, 8, 6, 0, 1.0, 0), (-40, 14, 12, 0, 1.2, 2)]
    def una(k): g, al, d, *f = CAM[k]; cm = camara(giro=math.radians(g), altura=math.radians(al), distancia=d, foco=f); return Image.fromarray(st.dibujar(c.tris(st, [(cm[0], f)], luz=LUZ_JUEGO), cm, fov=30, amb=amanecer(g), centro=(f[0], .5, f[2]), radio=7.0, vineta=.16))
    with mp.get_context('fork').Pool(3) as p: I = p.map(una, range(len(CAM)))
    o = Image.new('RGB', (1920, 540*3)); [o.paste(q, ((k % 2)*960, (k//2)*540)) for k, q in enumerate(I)]; o.save(sys.argv[1], quality=88)
