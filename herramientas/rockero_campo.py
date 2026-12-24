"""El escenario del Jabalí Rockero: una balsa de tablones en medio del pantano, con torres de parlantes, setas que hacen de focos, frascos con
luciérnagas, el telón de BARRO PESADO y muchas butacas de hongo... todas libres. La taquilla avisa que quedan todas las entradas.

`Escenario()` arma los adornos una sola vez; `tris(st, camaras)` devuelve los que no tapan la pelea. `ocaso(giro)` es la luz.
"""
import math, os, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
from estudio import dire, hx, Escena
import comando_campo as CC, piloto_campo as PC
from piloto_campo import _tapa
TAU, X, Y, Z = CC.TAU, CC.X, CC.Y, CC.Z
AIRE = np.array(rgb('#7d6f9a')); CC.LEJOS_ = AIRE; PC.AIRE_ = AIRE
def lej(c, k=.14): return np.array(rgb(c) if isinstance(c, str) else c)*(1 - k) + AIRE*k
def _suelo(m, n): m.pieza(n, (0, 0, 0))
def escribe(*a, **k): from rockero import escribe as e; e(*a, **k)
mata = CC.mata; LUCES = ('#ff5fb8', '#ffb347', '#4fe0c4', '#b7f05a'); ANCHO, Z0, Z1 = 4.75, -6.9, 10.6
BLA = np.ones(3); MU = ('#5f7d3a', '#78964a', '#465f2e')

def terreno(m, n):
    """La tarima: tablones casi a ras, para que se vean encima las marcas de los ataques. Con su cruz de cinta donde él se tiene que parar."""
    _suelo(m, n); r = np.random.default_rng(7); C = [lej(c, .08) for c in ('#5f5147', '#54483f', '#695a4d', '#4b4039', '#5a4d45')]; cl = lej('#2f2826', .1); pz = .305; k = 0
    for i in range(int(round(2*ANCHO/pz))):
        x = -ANCHO + pz*(i + .5); z = Z0 + r.uniform(-1.1, 0)
        while z < Z1:
            L = r.uniform(1.0, 1.7); a, b = max(z, Z0), min(z + L, Z1); z += L + .012; k += 1
            if b - a < .1: continue
            c = C[int(r.integers(0, 5))]*(.92 + .16*r.random()); w = pz/2 - .010; y = .0030; P = np.array([V(x - w, y, a), V(x - w, y, b), V(x + w, y, b), V(x + w, y, a)]); m.loft([P, P*.5 + P.mean(0)*.5 + V(0, .0004, 0)], c, tapas=(False, True), jit=.03)
            for zz in (a + .06, b - .06): [m.gema(V(x + s*w*.62, y + .0006, zz), Y, .012, .0012, cl, 'Pelo', n=5) for s in (1, -1)]
            if r.random() < .30: q = V(x + r.uniform(-.06, .06), y + .0008, r.uniform(a + .1, b - .1)); m.gema(q, Y, r.uniform(.025, .045), .0010, c*.72, 'Pelo', n=7)
    ci = lej('#e9e2cf', .05); [m.caja(V(0, .0052, 0), uni(V(s, 0, 1)), uni(V(1, 0, -s)), Y, (.17, .028, .0012), ci, b=.1, jit=.02) for s in (1, -1)]          # la cruz de cinta
    for s in (1, -1): [m.caja(V(s*(ANCHO + .06), .01, z), Z, X, Y, (.72, .075, .055), lej('#4a3c34'), b=.2, jit=.05) for z in np.arange(Z0 + .7, Z1, 1.46)]
    for z in (Z0 - .06, Z1 + .06): [m.caja(V(x, .01, z), X, Z, Y, (.72, .075, .055), lej('#4a3c34'), b=.2, jit=.05) for x in np.arange(-ANCHO + .7, ANCHO, 1.46)]
def nenufares(m, n):
    """Afuera de la tarima, agua quieta con nenúfares."""
    _suelo(m, n); r = np.random.default_rng(5); C = [lej(c, .16) for c in ('#5c8a44', '#6f9c4e', '#4a7440')]; ro, bl = lej('#f08ab8', .06), lej('#ffd9ea', .04)
    for k in range(64):
        g = r.uniform(0, TAU); d = r.uniform(6.2, 15.0); x, z = math.sin(g)*d, 1.5 + math.cos(g)*d*1.15
        if abs(x) < ANCHO + .5 and Z0 - .6 < z < Z1 + .6: x = math.copysign(ANCHO + .55 + r.uniform(0, 2.4), x)
        R_ = r.uniform(.18, .42); h = r.uniform(0, TAU); an = np.linspace(.22, TAU - .22, 13) + h; P = np.array([V(x, .012, z)] + [V(x + math.cos(a)*R_, .010 + .010*(i % 2), z + math.sin(a)*R_) for i, a in enumerate(an)]); m.loft([P, P*.02 + P[0]*.98 + V(0, .004, 0)], C[k % 3], tapas=(False, True), jit=.05)
        if k % 5 == 0: [m.mechon(V(x, .02, z), uni(V(math.cos(a), .8 + .7*q, math.sin(a))), .15 - .03*q, .055, .010, ro, bl, arriba=Y) for q in (0, 1) for a in np.linspace(0, TAU, 7)[:-1] + q*.5]
def musgo(m, r, c, R_, k=7):
    for i in range(k): g = TAU*i/k + r.uniform(-.3, .3); m.mechon(c + V(math.cos(g)*R_, 0, math.sin(g)*R_), uni(V(math.cos(g)*.35, -1, math.sin(g)*.35)), r.uniform(.10, .26), .055, .012, lej(MU[i % 3]), lej(MU[(i + 1) % 3]), arriba=V(math.cos(g), .2, math.sin(g)))
def cono_(m, c, e, R_, on=None):
    """Un parlante: aro, membrana y tapita."""
    a, b, g, u = lej('#2c2831', .06), lej('#6e6577', .08), lej('#a79bb0', .06), uni(np.cross(Y, e)); w = np.cross(e, u); m.loft([ovalo(c + e*z, u, w, R_*f, R_*f, n=14, p=2) for z, f in ((0, 1.0), (.035, 1.0), (.040, .86))], g, tapas=(False, False), jit=.03); m.loft([ovalo(c + e*z, u, w, R_*f, R_*f, n=14, p=2) for z, f in ((.040, .86), (.026, .72), (-.03, .34), (-.034, .02))], [b, b, a, a], tapas=(False, True), jit=.04); m.gema(c - e*.02, e, R_*.30, .05, on if on is not None else a, 'Pelo', n=9)
def torre(m, n, r):
    """Torre de parlantes hechos con cajones viejos; arriba ya le creció musgo."""
    _suelo(m, n); p0, p1, ne = lej('#4a3d44'), lej('#594a50'), lej('#33292f'); W_ = .56
    for q, (y, h, dx) in enumerate(((.02, .62, 0), (.66, .62, .04), (1.30, .56, -.05), (1.88, .44, .03))):
        c = V(dx, y + h/2, 0); m.caja(c, X, Y, Z, (W_, h/2, .34), (p0, p1)[q % 2], b=.05, jit=.04); [m.caja(c + V(sx*W_*.97, sy*h*.47, .345), X, Y, Z, (.055, .055, .016), lej('#b08d4a', .08), b=.2) for sx in (1, -1) for sy in (1, -1)]; m.caja(c + V(0, 0, .338), X, Y, Z, (W_*.93, h*.43, .006), ne, b=.05)
        if q < 2: [cono_(m, c + V(s*.265, 0, .345), Z, .225) for s in (1, -1)]
        elif q == 2: cono_(m, c + V(0, 0, .345), Z, .235); [cono_(m, c + V(s*.385, .06, .345), Z, .085) for s in (1, -1)]
        else: escribe(m, lambda x, y_: c + V(x, y_, .352), 'BARRO', .20, .125, .185, .017, lej('#d9443c', .04))
    for i in range(9): g = r.uniform(-.5, .5); m.gema(V(g, 2.11, r.uniform(-.28, .30)), Y, r.uniform(.07, .15), .05, lej(MU[i % 3]), 'Pelo', n=8)
    for i in range(7): m.mechon(V(-.5 + .165*i, 2.10, .34), uni(V(r.uniform(-.2, .2), -1, .12)), r.uniform(.06, .10) if .1 < i < 5.9 else .32, .06, .012, lej(MU[i % 3]), lej(MU[(i + 1) % 3]), arriba=Z)
    m.tubo([V(.56, .3, -.1), V(.78, .06, .05), V(.98, .02, .3), V(1.25, .02, .34)], [.018]*4, lej('#241f28', .06), n=5)
def foco(m, n, r, v=0):
    """Una seta alta que hace de foco: el sombrero mira a la tarima y brilla por abajo."""
    _suelo(m, n); t0, t1 = lej('#cdbfa6', .10), lej('#a8957c', .10); so = lej(('#8c3c74', '#a8602c', '#2f7d74', '#5e8436')[v], .06); P = [V(0, 0, 0), V(-.10, .8, -.04), V(-.08, 1.6, -.02), V(.05, 2.25, .10), V(.16, 2.58, .36)]; m.tubo(P, [.13, .085, .070, .062, .055], [t1, t0, t0, t0, t0], n=9, jit=.05); e = uni(V(.12, .62, -.78)); c = P[-1]; u = uni(np.cross(Y, e)); w = np.cross(e, u)
    m.loft([ovalo(c + e*h, u, w, k, k, n=15, p=2) for h, k in ((-.10, .50), (-.02, .53), (.14, .45), (.28, .27), (.34, .03))], so, tapas=(False, False), jit=.04); m.loft([ovalo(c + e*h, u, w, k, k, n=15, p=2) for h, k in ((-.10, .50), (-.055, .40), (-.03, .20), (-.02, .03))], BLA, f'Luz{v}', tapas=(False, True), jit=0)
    for k in range(8): g = TAU*k/8 + .3; q = .36 if k % 2 else .20; h = .16 if k % 2 else .29; m.gema(c + e*h + (u*math.cos(g) + w*math.sin(g))*q, uni(e + (u*math.cos(g) + w*math.sin(g))*q*2), .052, .022, lej('#fff2d8', .04), 'Pelo', n=8)
    m.loft([ovalo(P[3] - Y*(.10*f), X, Z, .062 + .10*f, .062 + .10*f, n=11, p=2) for f in (0, .4, 1)], t0, tapas=(False, False), jit=.05); musgo(m, r, V(0, .30, 0), .10)
def butacas(m, n, r):
    """Tres butacas de hongo en primera fila. Las tres dicen LIBRE."""
    _suelo(m, n)
    for q, x in enumerate((-.78, 0, .78)):
        o = V(x, 0, .06*(q % 2)); m.tubo([o, o + Y*.18, o + Y*.34], [.15, .10, .12], lej('#e6d9bf', .08), n=10, jit=.04); m.loft([ovalo(o + Y*h, X, Z, k, k, n=14, p=2) for h, k in ((.31, .20), (.33, .335), (.40, .345), (.48, .24), (.52, .03))], lej(('#c23a3a', '#b8324a', '#c8483a')[q], .08), tapas=(True, True), jit=.04)
        for k in range(7): g = TAU*k/7 + q; m.gema(o + V(math.cos(g)*.255, .455, math.sin(g)*.255), uni(V(math.cos(g)*.5, 1, math.sin(g)*.5)), .042, .012, lej('#fff2e0', .05), 'Pelo', n=7)
        c = o + V(0, .20, .30); m.caja(c, X, Y, Z, (.175, .072, .012), lej('#e9dfc6', .05), b=.12, jit=.03); escribe(m, lambda a, b: c + V(a, b, .014), 'LIBRE', .062, .046, .060, .0062, lej('#4a2f2a', .02))
def taquilla(m, n, r):
    """La taquilla: ENTRADAS, QUEDAN TODAS."""
    _suelo(m, n); p0, p1, p2 = lej('#8a5f42'), lej('#754f38'), lej('#5c3f2f'); W_ = .62
    for i in range(4): m.caja(V(-W_ + 2*W_*(i + .5)/4, .44, .36), X, Y, Z, (W_/4 - .006, .44, .025), (p0, p1)[i % 2], b=.08, jit=.05)
    m.caja(V(0, .90, .40), X, Z, Y, (W_ + .08, .13, .028), p2, b=.15); [m.caja(V(s*W_, 1.0, y), X, Y, Z, (.035, 1.0, .035), p2, b=.2) for s in (1, -1) for y in (.36, -.36)]; m.caja(V(0, .8, -.36), X, Y, Z, (W_, .8, .02), lej('#3a2c34'), b=.05)
    for i in range(8): x = -W_ - .14 + (2*W_ + .28)*(i + .5)/8; m.caja(V(x, 1.93 + .02, .30), X, uni(V(0, 1, -.5)), uni(V(0, .5, 1)), ((W_ + .14)/8 - .002, .022, .34), lej(('#c8382e', '#f1e6cc')[i % 2], .06), b=.1); m.mechon(V(x, 1.83, .62), -Y, .15, .075, .010, lej(('#c8382e', '#f1e6cc')[i % 2], .06), arriba=Z, perfil=((0, 1), (.5, 1), (1, .3)))
    c = V(0, 2.30, .34); m.caja(c, X, Y, Z, (.72, .17, .03), lej('#2f2740'), b=.12); escribe(m, lambda a, b: c + V(a, b, .036), 'ENTRADAS', .20, .12, .162, .016, lej('#ffd05a', .02)); d = V(0, .52, .395); m.caja(d, X, Y, uni(V(0, -.05, 1)), (.50, .24, .012), lej('#efe5cb', .05), b=.08); escribe(m, lambda a, b: d + V(a, b + .10, .017), 'QUEDAN', .13, .088, .122, .012, lej('#3a2732', .02)); escribe(m, lambda a, b: d + V(a, b - .10, .017), 'TODAS', .15, .100, .142, .014, lej('#c8382e', .02))
    for i in range(5): m.gema(V(-.4 + .2*i, 2.09, .08 + .1*(i % 2)), Y, .10, .05, lej(MU[i % 3]), 'Pelo', n=7)
def guirnalda(m, n, r):
    """Dos palos y un cordel con frascos de luciérnagas."""
    _suelo(m, n); A = 1.45; pa = lej('#6b4f3c'); [m.tubo([V(s*A, 0, 0), V(s*A + .03*s, 1.1, 0), V(s*A, 2.15, 0)], [.050, .040, .034], pa, n=7, jit=.06) for s in (1, -1)]; L = lambda x: V(x, 2.08 - .30*(1 - (x/A)**2), 0); m.tubo([L(x) for x in np.linspace(-A, A, 15)], [.009]*15, lej('#cbb890'), n=4); musgo(m, r, V(-A, 2.1, 0), .03, 5); musgo(m, r, V(A, 2.1, 0), .03, 5)
    for k, x in enumerate(np.linspace(-1.12, 1.12, 5)):
        c = L(x) - Y*.20; m.tubo([L(x), c + Y*.09], [.006]*2, lej('#cbb890'), n=4); m.loft([ovalo(c + Y*h, X, Z, w, w, n=10, p=2) for h, w in ((.085, .050), (.105, .050), (.105, .01))], lej('#b08d4a'), tapas=(False, True), jit=.02); m.loft([ovalo(c + Y*h, X, Z, w, w, n=10, p=2) for h, w in ((-.10, .055), (-.085, .078), (.04, .080), (.085, .046))], np.array([.8, .9, .95]), 'Vidrio', tapas=(True, False), jit=0)
        for i in range(4): m.gema(c + V(r.uniform(-.045, .045), r.uniform(-.065, .045), r.uniform(-.045, .045)), Y, .016, .018, BLA, 'Bicho', n=6)
def juncos(m, n, r):
    _suelo(m, n); a, b, t = lej('#4f7a3c'), lej('#87a552'), lej('#7a4a2e')
    for k in range(15): g = r.uniform(0, TAU); d = r.uniform(0, .42); p = V(math.cos(g)*d, 0, math.sin(g)*d); m.mechon(p, uni(V(r.uniform(-.22, .22), 1, r.uniform(-.22, .22))), r.uniform(.7, 1.5), .045, .010, a, b, arriba=Z, dobla=(r.uniform(-.2, .2), -.10, r.uniform(-.1, .1)))
    for k in range(6): g = r.uniform(0, TAU); d = r.uniform(.05, .40); p = V(math.cos(g)*d, 0, math.sin(g)*d); q = p + V(r.uniform(-.12, .12), r.uniform(1.15, 1.75), r.uniform(-.1, .1)); m.tubo([p, (p + q)/2, q], [.013, .011, .009], a, n=5); e = uni(q - p); m.tubo([q - e*.02, q + e*.03, q + e*.20, q + e*.24], [.012, .038, .036, .008], t, n=8, jit=.04); m.tubo([q + e*.24, q + e*.34], [.007, .003], b, n=4)
def setas(m, n, r):
    """Un montón de setas chicas que se encienden al anochecer."""
    _suelo(m, n); m.tubo([V(-.55, .10, 0), V(0, .13, .04), V(.60, .09, -.03)], [.13, .15, .11], lej('#5a4638'), n=9, jit=.06)
    for k in range(9): x = -.52 + .13*k; h = r.uniform(.14, .36); p = V(x, .20, r.uniform(-.08, .12)); q = p + V(r.uniform(-.05, .05), h, .04); s = r.uniform(.075, .15); m.tubo([p, q], [.020, .016], lej('#e6d9bf'), n=6); m.loft([ovalo(q + Y*a*s, X, Z, s*b, s*b, n=11, p=2) for a, b in ((-.12, 1.0), (.12, .96), (.50, .62), (.72, .05))], BLA, f'Luz{(2, 0, 3, 1)[k % 4]}', tapas=(True, True), jit=0)
    for i in range(8): m.gema(V(-.55 + .15*i, .21, r.uniform(-.06, .06)), Y, .07, .035, lej(MU[i % 3]), 'Pelo', n=7)
def baules(m, n, r):
    """El equipaje de la gira: un baúl enorme para él y uno diminuto para Fusa."""
    _suelo(m, n); ne, me = lej('#2f2a36', .08), lej('#b9b3bf', .08)
    def baul(c, w, h, d, tx, al, pa):
        m.caja(c + Y*h, X, Y, Z, (w, h, d), ne, b=.06, jit=.03); [m.caja(c + V(sx*w, h + sy*h, sz*d), X, Y, Z, (w*.13, w*.13, w*.13), me, b=.4) for sx in (1, -1) for sy in (1, -1) for sz in (1, -1)]; m.caja(c + V(0, h*1.42, d + .004), X, Y, Z, (w*1.0, h*.035, .006), me, b=.1); [m.caja(c + V(s*w*.5, h*1.42, d + .012), X, Y, Z, (w*.07, h*.13, .010), me, b=.2) for s in (1, -1)]; escribe(m, lambda a, b: c + V(a, h*.72 + b, d + .010), tx, al, al*.62, pa, al*.085, lej('#f2e8d0', .03))
    baul(V(0, 0, 0), .62, .34, .34, 'BARRO PESADO', .13, .098); baul(V(.18, .69, .12), .115, .075, .07, 'FUSA', .055, .046); m.caja(V(-.30, .86, 0), X, Y, uni(V(0, .25, 1)), (.20, .16, .010), lej('#efe5cb', .05), b=.1); escribe(m, lambda a, b: V(-.30 + a, .89 + b, .035), 'NO', .085, .06, .085, .009, lej('#c8382e', .02)); escribe(m, lambda a, b: V(-.30 + a, .78 + b, .062), 'LLORAR', .055, .040, .053, .006, lej('#3a2732', .02))
def cortina(m, n, r): telon(m, n, r, False)          # la de los costados va lisa: que no compita con las palabras de los golpes
def telon(m, n, r, letras=True):
    """El telón del fondo, colgado entre dos troncos."""
    _suelo(m, n); A = 2.35; pa = lej('#5c4738'); [m.tubo([V(s*A, 0, 0), V(s*A*1.02, 1.4, .05), V(s*A*.99, 3.35, 0)], [.17, .12, .09], pa, n=9, jit=.07) for s in (1, -1)]; m.tubo([V(-A - .2, 3.10, 0), V(0, 3.16, 0), V(A + .2, 3.10, 0)], [.05]*3, pa, n=7); on = lambda x: .05*math.sin(x*5.1); ro, r2, cr = lej('#8a2436' if letras else '#5e2a44', .08), lej('#701c30' if letras else '#4e2340', .08), lej('#f4e8cf', .03)
    for i in range(22): a, b = -2.12 + 4.24*i/22, -2.12 + 4.24*(i + 1)/22; p, q = V(a, 2.16, on(a)), V(b, 2.16, on(b)); e = uni(q - p); m.caja((p + q)/2, e, Y, np.cross(e, Y), (np.linalg.norm(q - p)/2 + .004, .90 + .05*(i % 2), .012), ro if i % 4 < 2 else r2, b=.05, jit=.03)
    if letras: escribe(m, lambda x, y: V(x, 2.50 + y, on(x) + .045), 'BARRO', .62, .42, .62, .050, cr); escribe(m, lambda x, y: V(x, 1.74 + y, on(x) + .045), 'PESADO', .56, .38, .55, .046, cr)
    for s in (1, -1): letras and m.tubo([V(s*1.62, 2.30, .06), V(s*1.92, 2.42, .10), V(s*1.98, 2.78, .10), V(s*1.84, 2.98, .08)], [.075, .070, .045, .004], cr, n=8, jit=.03); musgo(m, r, V(s*A, 3.3, 0), .08, 8)
def mangle(m, n, r):
    """Árbol de pantano: raíces en zancos y musgo que cuelga."""
    _suelo(m, n); t0, t1 = lej('#5a4a44', .30), lej('#463a3a', .30); C = [lej(c, .34) for c in ('#3f6a4a', '#4d7a50', '#355a48')]; m.tubo([V(0, .55, 0), V(.06, 1.2, 0), V(-.03, 2.1, .03)], [.20, .15, .11], t0, n=8, jit=.07)
    for k in range(7): g = TAU*k/7 + r.uniform(-.2, .2); d = r.uniform(.50, .80); e = V(math.cos(g), 0, math.sin(g)); m.tubo([V(0, .75, 0) + e*.08, V(0, .52, 0) + e*d*.55, e*d], [.085, .060, .040], t1, n=6, jit=.05)
    for k in range(10): g, h = r.uniform(0, TAU), r.uniform(0, 1); q = V(math.cos(g)*.62*(1 - .5*h), 2.05 + .62*h, math.sin(g)*.62*(1 - .5*h)); s = r.uniform(.46, .68); m.loft([ovalo(q + Y*s*y, X, Z, s*w*1.15, s*w*1.15, n=8, p=2.3, fase=float(k)) for y, w in ((-.55, .35), (-.30, .88), (0, 1.0), (.34, .78), (.58, .28))], C[k % 3], jit=.09)
    for k in range(15): g = r.uniform(0, TAU); d = r.uniform(.35, .85); m.mechon(V(math.cos(g)*d, 1.80 + r.uniform(-.1, .15), math.sin(g)*d), uni(V(0, -1, 0)), r.uniform(.45, 1.0), .060, .012, C[k % 3], lej('#8aa06a', .30), arriba=V(math.cos(g), 0, math.sin(g)), dobla=(.05*math.sin(k), 0, 0))

# (qué, x, z, giro en grados, tamaño)
LUGARES = [('torre', 3.35, .7, -84, 1.0), ('foco', 2.75, 2.75, -96, 1.0), ('taquilla', 3.6, 4.5, -96, 1.0), ('guirnalda', 3.0, -1.7, -78, 1.0), ('baules', 2.75, -3.6, -66, 1.0), ('butacas', 2.9, 6.4, -100, 1.0), ('cortina', 5.6, 1.8, -88, 1.05), ('foco', 3.7, -4.9, -60, 1.1), ('juncos', 5.3, 5.8, 0, 1.0), ('juncos', 5.2, -2.6, 0, 1.15), ('setas', 2.7, 8.1, -90, 1.0), ('setas', 4.2, -.6, -70, 1.2), ('mangle', 10.4, 1.6, 0, 1.75), ('mangle', 11.2, -5.2, 40, 1.95), ('mangle', 11.6, 6.9, 80, 2.0), ('mangle', 9.4, 11.6, 10, 1.8), ('mangle', 9.0, -10.4, 20, 1.8), ('mangle', 14.6, -1.2, 60, 2.4),
           ('torre', -3.35, 2.6, 82, 1.0), ('foco', -2.75, .6, 88, 1.0), ('butacas', -2.9, 4.9, 92, 1.0), ('guirnalda', -3.0, 7.0, 84, 1.0), ('taquilla', -3.6, -1.2, 80, 1.0), ('baules', -2.75, -3.0, 70, 1.0), ('cortina', -5.6, 2.0, 88, 1.05), ('foco', -3.7, 8.6, 96, 1.1), ('juncos', -5.3, -2.8, 0, 1.0), ('juncos', -5.2, 6.4, 0, 1.15), ('setas', -2.75, -4.5, 60, 1.0), ('setas', -4.2, 4.2, 70, 1.2), ('mangle', -11.0, .9, 30, 1.95), ('mangle', -10.4, 8.4, 0, 1.8), ('mangle', -11.6, -7.0, 50, 2.1), ('mangle', -7.0, 14.2, 70, 1.8), ('mangle', -6.6, -12.6, 25, 1.8),
           ('mangle', -3.4, 19.0, 0, 2.2), ('mangle', 1.8, 20.2, 60, 2.4), ('mangle', 6.0, 17.6, 30, 2.0), ('mangle', -2.0, -18.2, 0, 2.3), ('mangle', 3.6, -17.4, 40, 2.1), ('telon', 0.0, -5.6, 0, 1.15), ('torre', -2.75, -5.0, 14, 1.0), ('torre', 2.75, -5.2, -14, 1.0), ('butacas', 1.2, 9.6, 180, 1.0), ('butacas', -1.6, 9.4, 176, 1.0), ('foco', .1, 10.2, 180, 1.1), ('juncos', 2.8, 11.4, 0, 1.2), ('juncos', -3.2, 11.6, 0, 1.2), ('juncos', 3.4, -7.8, 0, 1.2), ('juncos', -3.6, -7.9, 0, 1.1)]
ANCHOS = dict(telon=2.7, cortina=2.7, mangle=2.0, torre=1.0, taquilla=1.0, guirnalda=1.7, butacas=1.2, foco=.8, juncos=.8, baules=.8, setas=.6)
VARIA = dict(juncos=3, mangle=3, foco=4)
def _arma(a):
    q, v, f_ = a; m = Modelo('Campo', 5 + v); m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Tinta', (.5, .5, .5), rug=.8); [m.material(f'Luz{i}', (.05, .05, .05), emis=tuple(rgb(c)), fuerza=1.05) for i, c in enumerate(LUCES)]; m.material('Vidrio', (.45, .55, .60), rug=.2, alfa=.30); m.material('Bicho', (.06, .06, .02), emis=tuple(rgb('#ffe96a')), fuerza=1.2); r = np.random.default_rng(40 + v*7 + len(q)); f = globals()[q]
    f(*((m, 'A') if q in ('terreno', 'nenufares') else (m, 'A', r, v) if q == 'foco' else (m, 'A', r)))
    if q not in ('terreno', 'nenufares'): m.hornear_luz(sin_mats=('Vidrio', 'Bicho', 'Luz0', 'Luz1', 'Luz2', 'Luz3'), dist=.35, dirs=60, minimo=.45, gama=.85, tinte=(.96, .95, 1.0))
    m.escribir(f'{f_}.{os.getpid()}'); os.replace(f'{f_}.{os.getpid()}', f_)
class Escenario:
    def __init__(s, carpeta=None):
        carpeta = carpeta or os.path.join(tempfile.gettempdir(), 'rockero_campo'); os.makedirs(carpeta, exist_ok=True); s.P = []; hechos = {}; sello = int(os.path.getmtime(os.path.abspath(__file__))); faltan = {}
        for i, (q, x, z, g, e) in enumerate([('terreno', 0, 0, 0, 1), ('nenufares', 0, 0, 0, 1)] + LUGARES):
            v = i % VARIA.get(q, 1); f_ = hechos.setdefault((q, v), os.path.join(carpeta, f'{q}_{v}_{sello}.glb'))
            if not os.path.exists(f_): faltan[(q, v)] = (q, v, f_)
            h = math.radians(g); R = np.eye(4); R[:3, :3] = np.array([[math.cos(h), 0, math.sin(h)], [0, 1, 0], [-math.sin(h), 0, math.cos(h)]])*e; R[:3, 3] = (x, 0, z); s.P.append((f_, R, q))
        if faltan:
            import multiprocessing as mp
            if mp.current_process().daemon: [_arma(a) for a in faltan.values()]
            else:
                with mp.get_context('fork').Pool(4) as p: p.map(_arma, list(faltan.values()), 1)
        s.P0, s.escs, s.escenas = s.P, {}, {}; s.gira(0)
    def gira(s, g):
        """Da vuelta el escenario entero, para que cada escena tenga otro fondo."""
        h = math.radians(g); R = np.eye(4); R[:3, :3] = [[math.cos(h), 0, math.sin(h)], [0, 1, 0], [-math.sin(h), 0, math.cos(h)]]; s.P = [(f, R @ M, q) for f, M, q in s.P0]; s.esc = s.escs.setdefault(g, {}); return s
    _t = PC.Aerodromo._t
    def tris(s, st, camaras, luz={}, holgura=1.25):
        """camaras: lista de (ojo, foco). Quedan afuera los adornos que estarían entre el ojo y la acción en cualquiera de ellas."""
        return [s._t(st, i, luz) for i, (f, R, q) in enumerate(s.P) if i < 2 or not any(_tapa(R[:3, 3], o, c, ANCHOS.get(q, .8), holgura) for o, c in camaras)]

def ocaso(cam=0.0, clave=44.0, alto=42.0):
    """El pantano al caer la noche: foco tibio de frente, relleno lila y contraluz magenta de concierto."""
    return dict(clave=(dire(cam + clave, alto), hx('ffe6c4')*2.0), relleno=(dire(cam - 50, 20), hx('a9b4f2')*.50), contraluz=(dire(cam + 195, 28), hx('ff7fc8')*.95), amb=(hx('b9b2e2')*.62, hx('6f7a6a')*.40), borde=hx('ffb4dc')*.26,
                cielo=(hx('e8a98c')*.80, hx('b884a4')*.72, hx('6f62a4')*.66, hx('3a3f7c')*.62), lejos=hx('8b7aa4')*.80, sol=(dire(cam + 150, 9), np.array([1.0, .62, .46])*.8), nubes=.55, estrellas=.35,
                piso=dict(piedra=hx('3d5a5c')*.42, junta=hx('3d5a5c')*.42, oro=hx('3d5a5c'), emblema=0.0, reflejo=.30, niebla=22.0, baldosa=50.0))
if __name__ == '__main__':
    import lamina_personaje as LP; LP.MONT = os.path.join(os.path.dirname(AQUI), 'juego/fuentes/Montserrat.ttf')
    from lamina_personaje import *
    import multiprocessing as mp
    c = Escenario(); st = Estudio(960, 540, ss=2, R=2048); CAM = [(-58, 6, 6.5, 0, .9, 1.2), (-24, 7, 7.5, 0, 1.2, .5), (0, 5, 6, 0, 1.2, 0), (64, 6, 7, 0, 1.0, 1.0), (-104, 6, 6, 0, 1.0, 2.6), (-40, 16, 13, 0, 1.2, 2)]
    E_ = [(e, 'Idle_loop', .4) for e in [Escena(os.path.join(os.path.dirname(AQUI), 'arte3d/pruebas/rockero/Jabali_rockero.glb'))]]
    def una(k): g, al, d, *f = CAM[k]; cm = camara(giro=math.radians(g), altura=math.radians(al), distancia=d, foco=f); return Image.fromarray(st.dibujar([st.sobre_piso(st.triangulos(e, e.pose(q, t), **LUZ_JUEGO)) for e, q, t in E_] + c.tris(st, [(cm[0], f)], luz=LUZ_JUEGO), cm, fov=30, amb=ocaso(g), centro=(f[0], .5, f[2]), radio=5.0, vineta=.16))
    with mp.get_context('fork').Pool(4) as p: I = p.map(una, range(len(CAM)), 1)
    o = Image.new('RGB', (1920, 540*3)); [o.paste(q, ((k % 2)*960, (k//2)*540)) for k, q in enumerate(I)]; o.save(sys.argv[1], quality=88)
