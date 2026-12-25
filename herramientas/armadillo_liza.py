"""La liza de Don Rodela: el patio de torneos de la Fortaleza del Huargo, al atardecer. Piedra morada, pista de tierra, vallas pintadas, pendones, braseros, el volcán al fondo...
y las gradas llenas de baldes con carita, porque nunca viene nadie a verlo.

Es escenario de los videos: ningún ataque usa nada de esto, salvo la valla del fondo donde rebota la Rodada (en el juego rebota en cualquier pared).
`Liza()` arma los adornos una sola vez; `atardecer(giro)` es la luz. Va más apagado que los personajes a propósito: lo que tiene que brillar es la pelea.
"""
import math, os, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
from estudio import dire, hx, Escena
import piloto_campo as PC
from piloto_campo import _tapa
import armadillo_formas          # agrega las letras que faltaban
from caracol_formas import escribe
TAU, X, Y, Z = 2*math.pi, V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
AIRE = np.array(rgb('#a98aa8'))
def lej(c, k=.20): return np.array(rgb(c) if isinstance(c, str) else c)*(1 - k) + AIRE*k
def _suelo(m, n): m.pieza(n, (0, 0, 0))
CENTRO = (0.0, 1.6); XP, ZA, ZB = 3.35, -5.4, 9.6          # la pista
PM = ('#6a5a84', '#594a72', '#7a6996', '#4d4066')           # piedra de los muros
def losa(m, x0, x1, z0, z1, y, col, r, g=.012): p = r.uniform(-.02, .02, 4); b = .022; m.loft([np.array([V(x0 + g + d, h, z0 + g + d), V(x1 - g - d, h, z0 + g + d), V(x1 - g - d, h, z1 - g - d), V(x0 + g + d, h, z1 - g - d)]) for d, h in ((0, y - .02), (0, y - .004), (b, y))], col, tapas=(False, True), jit=.03)
def terreno(m, n):
    """Patio de losas moradas y, al medio, la pista de tierra rastrillada con huellas. Casi a ras, para que se lean encima las marcas de los ataques."""
    _suelo(m, n); r = np.random.default_rng(17); C = [lej(c, .14) for c in ('#75678e', '#685a80', '#82739a', '#5e5176')]; ju = lej('#3f3454', .12); m.cara(np.array([V(-15, -.022, -13), V(-15, -.022, 17), V(15, -.022, 17), V(15, -.022, -13)]), Y, ju, 'Pelo'); z = -12.6
    while z < 16.4:
        dz = r.uniform(.80, 1.15); x = -14.6 + r.uniform(0, .8)
        while x < 14.4:
            dx = r.uniform(.9, 1.7)
            if not (x + dx > -XP - .1 and x < XP + .1 and z + dz > ZA - .1 and z < ZB + .1): losa(m, x, x + dx, z, z + dz, .006 + r.uniform(-.006, .006), C[int(r.integers(0, 4))]*r.uniform(.93, 1.06), r)
            x += dx
        z += dz
    t0, t1, t2, t3 = lej('#8d6f63', .10), lej('#7e6158', .10), lej('#9b7d6e', .10), lej('#6f544e', .08); nx, nz = 17, 40; ru = lambda a, b: math.sin(a*2.1 + 1.3*math.sin(b*.9))*.5 + math.sin(b*1.7 + a*.6)*.5
    G = [[V(-XP - .16 + (2*XP + .32)*i/nx + (r.uniform(-.10, .10) if 0 < i < nx else r.uniform(-.09, .09)), .010, ZA - .16 + (ZB - ZA + .32)*j/nz + (r.uniform(-.09, .09))) for i in range(nx + 1)] for j in range(nz + 1)]
    for j in range(nz):          # la tierra: triángulos sueltos, cada uno de su tono, con surcos a lo largo
        for i in range(nx):
            a, b, c, d = G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]
            for q in ((a, d, c), (a, c, b)): p = np.array(q); c_ = p.mean(0); h = min(1, max(0, .5 + .45*ru(c_[0], c_[2]) + r.uniform(-.18, .18))); m.cara(p, Y, mz(t0 if (i % 3) else t1, t2, h)*r.uniform(.95, 1.05), 'Pelo')
    for s in (1, -1): [m.loft([np.array([V(s*(XP + .02) + w, y, z0), V(s*(XP + .02) + w + .16, y, z0), V(s*(XP + .02) + w + .16, y, z0 + 1.42), V(s*(XP + .02) + w, y, z0 + 1.42)]) for y, w in ((-.02, 0), (.045, 0), (.055, .01*s))], C[k % 4]*.92, tapas=(False, True), jit=.04) for k, z0 in enumerate(np.arange(ZA, ZB - .5, 1.5))]
    for k in range(70):          # pisadas y piedritas
        x, z_ = r.uniform(-XP*.92, XP*.92), r.uniform(ZA, ZB); w = r.uniform(.05, .11); g = r.uniform(0, TAU); m.loft([ovalo(V(x, .0112 + h, z_), V(math.cos(g), 0, math.sin(g)), V(-math.sin(g), 0, math.cos(g)), w*f, w*.62*f, n=8, p=2.1) for h, f in ((0, 1), (.001, .9))], t3 if k % 3 else t2, tapas=(False, True), jit=.05)
    for k in range(60): x, z_ = r.uniform(-XP, XP), r.uniform(ZA, ZB); w = r.uniform(.014, .040); m.loft([ovalo(V(x, .010 + h, z_), X, Z, w*f, w*f*.8, n=6, p=2.4, fase=float(k)) for h, f in ((0, 1.0), (w*.45, .80), (w*.75, .35))], C[k % 4], jit=.08)
def pasto(m, n):
    """Yuyos secos entre las losas: solo en el borde."""
    _suelo(m, n); r = np.random.default_rng(29); C = [lej(c, .14) for c in ('#8a7a4a', '#73683f', '#a08d58', '#5f6a44')]
    for k in range(46):
        s = 1 if k % 2 else -1; p = V(s*r.uniform(XP + .25, XP + .6), .0, r.uniform(ZA, ZB))
        for j in range(int(r.integers(4, 8))): g = r.uniform(0, TAU); m.mechon(p + V(math.cos(g), 0, math.sin(g))*.03, uni(V(math.cos(g)*.6, 1, math.sin(g)*.6)), r.uniform(.08, .20), .013, .006, C[(k + j) % 4], C[(k + j + 2) % 4], arriba=V(math.cos(g), .2, math.sin(g)), dobla=V(math.cos(g), -.55, math.sin(g))*.5)

MD = ('#7d5b45', '#694a39', '#8f6b52')
def valla(m, n, r):
    """Dos metros de valla: postes con bola y tablas pintadas a franjas, algo despintadas."""
    _suelo(m, n); w0, w1, w2 = (lej(c, .10) for c in MD); a, b = lej('#7c3049', .10), lej('#c9b492', .10)
    for x in (-1, 1): m.caja(V(x, .42, 0), X, Y, Z, (.062, .44, .062), w1, b=.2, jit=.05); m.loft([ovalo(V(x, .86 + h, 0), X, Z, q, q, n=9, p=2) for h, q in ((0, .05), (.02, .085), (.075, .100), (.13, .080), (.155, .02))], lej('#b08a3c', .10), jit=.05)
    for i in range(8): x0 = -.94 + .235*i; h = .27 + r.uniform(-.012, .012); m.caja(V(x0 + .117, .45, .012), X, uni(Y + X*r.uniform(-.02, .02)), Z, (.110, h, .020), mz((a, b)[i % 2], w0, r.uniform(.05, .28)), b=.10, jit=.05)
    for y in (.22, .68): m.caja(V(0, y, -.030), X, Y, Z, (.98, .036, .022), w2, b=.2, jit=.05)
def tope(m, n):
    """La valla del fondo, con fardos de paja: ahí rebota la Rodada."""
    _suelo(m, n); w0, w1, w2 = (lej(c, .08) for c in MD); p0, p1, p2 = lej('#c9a95c', .10), lej('#a98a45', .10), lej('#7c3049', .08); r = np.random.default_rng(3)
    for k in range(5):
        x = -2.6 + 1.3*k
        for j in range(2 if k % 2 else 1): m.caja(V(x + .05*j, .30 + .56*j, .02), X, Y, Z, (.62, .275, .34), (p0, p1)[(k + j) % 2], b=.18, jit=.09); [m.caja(V(x + .05*j + s*.30, .30 + .56*j, .02), X, Y, Z, (.018, .282, .348), p2, b=.1, jit=.03) for s in (1, -1)]
    for k in range(26): x = r.uniform(-3.0, 3.0); g = r.uniform(-1, 1); m.mechon(V(x, .02, -.36 + r.uniform(-.1, .05)), uni(V(g, .25, -1)), r.uniform(.10, .24), .012, .006, p1, p0, arriba=Y)
    for x in (-3.25, 3.25): m.caja(V(x, .75, .02), X, Y, Z, (.09, .77, .09), w1, b=.2, jit=.05)
    m.caja(V(0, 1.30, .22), X, Y, Z, (3.3, .07, .04), w2, b=.2, jit=.05)
def _merlones(m, x0, x1, y, z, C, g=.62):
    k = int(round((x1 - x0)/g)); q = (x1 - x0)/k
    for i in range(k):
        if i % 2 == 0: m.caja(V(x0 + q*(i + .5), y + .30, z), X, Y, Z, (q*.5, .30, .22), C[i % 3], b=.08, jit=.05)
def muro(m, n, r):
    """Cuatro metros de muro con almenas, un pendón viejo y su antorcha."""
    _suelo(m, n); C = [lej(c, .16) for c in PM]; H = 3.6; m.caja(V(0, H/2, .25), X, Y, Z, (2.0, H/2, .22), C[1], b=.05, jit=.03); y = 0.0; k = 0
    while y < H - .05:
        h = min(.46, H - y); x = -2.0 - (.35 if k % 2 else 0)
        while x < 2.0: w = r.uniform(.55, .85); a, b = max(-2.0, x), min(2.0, x + w); (m.caja(V((a + b)/2, y + h/2, .02), X, Y, Z, ((b - a)/2 - .012, h/2 - .012, .045), C[int(r.integers(0, 4))]*r.uniform(.92, 1.06), b=.2, jit=.05) if b - a > .1 else None); x += w
        y += h; k += 1
    m.caja(V(0, H + .05, .16), X, Y, Z, (2.0, .07, .34), C[2], b=.1, jit=.04); _merlones(m, -2.0, 2.0, H + .10, .12, C)
def pendon_muro(m, n, r):
    """Pendón largo colgado del muro."""
    _suelo(m, n); a, b = lej('#7c3049', .12), lej('#b08a3c', .12); P = lambda f, y0, y1, z: np.array([V(x*f*.46, y, z + .03*math.sin(y*3)) for x, y in ((-1, y1), (1, y1), (1, y0), (0, y0 - .30), (-1, y0))])
    m.loft([P(1.0, 1.10, 3.20, -.06), P(1.0, 1.10, 3.20, -.04)], b, tapas=(True, True), jit=.03); m.loft([P(.84, 1.16, 3.14, -.085), P(.84, 1.16, 3.14, -.07)], a, tapas=(True, True), jit=.04); m.tubo([V(-.58, 3.22, -.06), V(.58, 3.22, -.06)], [.030, .030], lej(MD[0], .1), n=6)
    c = lej('#c79a3a', .10); m.loft([np.array([V(x*.9, 2.30 + y*.9, z) for x, y in ((-.22, -.14), (-.28, .16), (-.12, .03), (0, .24), (.12, .03), (.28, .16), (.22, -.14))]) for z in (-.105, -.085)], c, jit=.03)
def torre(m, n, r):
    """Torre redonda con techo en punta y ventana encendida."""
    _suelo(m, n); C = [lej(c, .24) for c in PM]; te, te2 = lej('#5a2b44', .22), lej('#472238', .22); N = 14; q = lambda R_, y: np.array([V(math.sin(a)*R_, y, math.cos(a)*R_) for a in (TAU*k/N for k in range(N))])
    m.loft([q(1.75, 0), q(1.55, .5), q(1.45, 2.0), q(1.42, 3.6), q(1.42, 5.4), q(1.75, 5.9), q(1.75, 6.5)], lambda u, k, c, nn: C[(k + int(u*12)) % 4], jit=.05); [m.caja(V(math.sin(a)*1.62, 6.75, math.cos(a)*1.62), V(math.cos(a), 0, -math.sin(a)), Y, V(math.sin(a), 0, math.cos(a)), (.24, .28, .15), C[k % 3], b=.1, jit=.05) for k, a in enumerate(TAU*(j + .5)/10 for j in range(10))]
    m.loft([q(1.52, 6.4), q(1.30, 7.1), q(.72, 8.5), q(.05, 10.1)], lambda u, k, c, nn: (te, te2)[k % 2], jit=.05); m.tubo([V(0, 10.0, 0), V(0, 11.0, 0)], [.035, .02], lej(MD[0], .2), n=5); m.loft([np.array([V(0, 10.95, .02 + z), V(0, 10.50, .02 + z), V(.9, 10.72, z)]) for z in (-.01, .01)], lej('#b08a3c', .18), jit=.02)
    for a in (0.0, 2.2, 4.1): d = V(math.sin(a), 0, math.cos(a)); s = V(math.cos(a), 0, -math.sin(a)); m.loft([np.array([d*(1.44 + z) + s*x*.17 + Y*(4.3 + y*.34) for x, y in ((-1, -1), (1, -1), (1, .4), (.5, 1), (-.5, 1), (-1, .4))]) for z in (0, .02)], np.ones(3), 'Ventana', jit=0)
def brasero(m, n):
    """Brasero de hierro: el fuego son partículas."""
    _suelo(m, n); h0, h1 = lej('#3c3446', .10), lej('#554a62', .10); [m.tubo([V(math.sin(a)*.26, 0, math.cos(a)*.26), V(math.sin(a)*.07, .55, math.cos(a)*.07), V(math.sin(a)*.17, .98, math.cos(a)*.17)], [.022, .020, .022], h0, n=5) for a in (0, TAU/3, 2*TAU/3)]
    m.loft([ovalo(V(0, y, 0), X, Z, q, q, n=12, p=2) for y, q in ((.90, .10), (.92, .18), (1.06, .27), (1.10, .27), (1.08, .22), (1.02, .08))], lambda u, k, c, nn: (h1, h0)[k % 2], jit=.05); [m.gema(V(math.sin(a)*q, 1.06 + .02*k % .05, math.cos(a)*q), Y, .06, .05, np.ones(3), 'Ventana', n=6) for k, (a, q) in enumerate(((0, .02), (1.3, .13), (2.6, .12), (3.9, .13), (5.2, .12)))]
def gradas(m, n):
    """Las gradas, con toldo a franjas, y el público: baldes y escobas con la cara pintada. Alguien les hizo hasta banderitas."""
    _suelo(m, n); w0, w1, w2 = (lej(c, .14) for c in MD); a, b = lej('#7c3049', .14), lej('#c9b492', .14); r = np.random.default_rng(12); L = 3.1
    for i in range(3): m.caja(V(0, .22 + .42*i, -.55*i), X, Y, Z, (L, .22 + .42*i*.0, .27), (w0, w2, w0)[i], b=.06, jit=.05); m.caja(V(0, (.42*i)/2, -.55*i), X, Y, Z, (L, max(.02, .21*i), .24), w1, b=.05, jit=.04)
    for x in (-L, L):
        for z, h in ((.30, 2.35), (-1.55, 2.95)): m.tubo([V(x, 0, z), V(x, h, z)], [.055, .050], w1, n=7, jit=.05)
    k = 12
    for i in range(k): x0, x1 = -L - .12 + (2*L + .24)*i/k, -L - .12 + (2*L + .24)*(i + 1)/k; m.loft([np.array([V(x0, 2.38 + d, .52), V(x1, 2.38 + d, .52), V(x1, 3.02 + d, -1.72), V(x0, 3.02 + d, -1.72)]) for d in (0, .03)], (a, b)[i % 2], jit=.03); m.loft([np.array([V(x0, 2.39, .52 + d), V(x1, 2.39, .52 + d), V((x0 + x1)/2, 2.14, .54 + d)]) for d in (0, .02)], (a, b)[i % 2], jit=.03)
    ba, pa, ti = lej('#8f8aa0', .12), lej('#b99a5c', .12), lej('#2c1a2a', .05); s_ = [(-2.5, 0), (-1.5, 0), (-.55, 0), (.5, 0), (1.55, 0), (2.5, 0), (-2.1, 1), (-1.0, 1), (.1, 1), (1.1, 1), (2.2, 1), (-1.6, 2), (0, 2), (1.6, 2)]
    for j, (x, f) in enumerate(s_):
        y = .44 + .42*f; z = -.55*f + .02; x += r.uniform(-.08, .08); gi = r.uniform(-.25, .25); S_ = V(math.cos(gi), 0, -math.sin(gi)); N_ = V(math.sin(gi), 0, math.cos(gi))
        if j % 3 != 1:          # balde dado vuelta
            h = r.uniform(.30, .42); q = r.uniform(.135, .165); m.loft([ovalo(V(x, y + e*h, z), S_, N_, q*w, q*w, n=11, p=2) for e, w in ((0, 1.10), (.06, 1.12), (.08, 1.0), (.95, .78), (1.0, .74))], ba if j % 2 else lej('#7a6a58', .12), jit=.05); cy, R_ = y + h*.52, q*.92
        else:          # escoba de cabeza
            m.tubo([V(x, y, z), V(x, y + .42, z)], [.022, .020], w2, n=5); [m.mechon(V(x, y + .40, z) + S_*(g*.05), uni(V(0, 1, 0) + S_*g*.45), .30, .030, .020, pa, lej('#d6bb7c', .1), arriba=N_) for g in np.linspace(-1, 1, 7)]; m.loft([ovalo(V(x, y + .40 + e, z), S_, N_, .085*w, .075*w, n=9, p=2) for e, w in ((-.02, .5), (0, 1), (.09, 1.05), (.12, .6))], lej('#7c3049', .10), jit=.04); cy, R_ = y + .56, .085
        c = V(x, cy, z) + N_*(R_ + .012); [m.gema(c + S_*e*.055 + Y*.035, N_, .019, .006, ti, 'Pelo', n=8) for e in (1, -1)]; m.tubo([c + S_*(.055*e) + Y*(-.045 + .032*e*e*(1 if j % 4 else -1)) for e in np.linspace(-1, 1, 6)], [.0085]*6, ti, n=4, jit=0)
        if j % 4 == 0: t = V(x, y + .10, z) + S_*.20; m.tubo([t, t + Y*.52], [.010, .008], w1, n=4); m.loft([np.array([t + Y*.52 + N_*d, t + Y*.38 + N_*d, t + Y*.45 + S_*.20 + N_*d]) for d in (0, .01)], (a, lej('#3f9e96', .16), b)[(j//4) % 3], jit=.03)
def estafermo(m, n):
    """El muñeco de práctica: gira y devuelve el golpe. Es el único que le aguanta un torneo."""
    _suelo(m, n); w0, w1, w2 = (lej(c, .10) for c in MD); sa, sb = lej('#b89a6c', .10), lej('#9a7d54', .10); [m.caja(V(math.cos(a)*.32, .05, math.sin(a)*.32), V(math.cos(a), 0, math.sin(a)), Y, V(-math.sin(a), 0, math.cos(a)), (.34, .05, .055), w1, b=.2, jit=.05) for a in (0, TAU/4, TAU/2, TAU*.75)]
    m.tubo([V(0, 0, 0), V(0, 1.12, 0)], [.060, .052], w0, n=7, jit=.05); m.caja(V(0, 1.16, 0), uni(X + Z*.2), Y, uni(Z - X*.2), (.78, .045, .045), w2, b=.2, jit=.05); m.loft([ovalo(V(0, y, 0), X, Z, q, q*.8, n=10, p=2.2) for y, q in ((1.02, .10), (1.08, .20), (1.40, .23), (1.58, .16), (1.62, .08))], lambda u, k, c, nn: (sa, sb)[k % 2], jit=.06); m.loft([ovalo(V(0, 1.78 + y, 0), X, Z, q, q, n=10, p=2) for y, q in ((-.17, .06), (-.12, .13), (0, .165), (.12, .12), (.17, .03))], lambda u, k, c, nn: (sa, sb)[(k + 1) % 2], jit=.05)
    ti = lej('#2c1a2a', .05); [m.tubo([V(e*.065 + d*.03, 1.82 + f*d*.03, .165) for d in (-1, 1)], [.011]*2, ti, n=4, jit=0) for e in (1, -1) for f in (1, -1)]; m.tubo([V(x, 1.71 + .012*math.sin(x*60), .160) for x in np.linspace(-.06, .06, 7)], [.009]*7, ti, n=4, jit=0)
    c = V(-.80, 1.02, .16); m.loft([ovalo(c + Z*z, X, Y, .27*q, .27*q, n=14, p=2) for z, q in ((-.02, 1.0), (.02, 1.02), (.05, .70), (.06, .05))], lambda u, k, c_, nn: (lej('#7c3049', .10), lej('#c9b492', .10))[(k//3) % 2], jit=.04); m.tubo([V(.80, 1.12, -.16), V(.80, .70, -.16)], [.012, .012], w1, n=4); m.loft([ovalo(V(.80, .60 + y, -.16), X, Z, q, q, n=9, p=2) for y, q in ((-.17, .05), (-.12, .13), (.02, .15), (.10, .06), (.14, .08))], sb, jit=.07)
def armero(m, n):
    """Armero con tres lanzas de repuesto, quebradas."""
    _suelo(m, n); w0, w1, w2 = (lej(c, .10) for c in MD); [m.tubo([V(x, 0, .12), V(x, 1.15, 0)], [.045, .040], w1, n=6, jit=.05) for x in (-.6, .6)]; [m.tubo([V(-.70, y, z), V(.70, y, z)], [.032, .032], w2, n=6, jit=.05) for y, z in ((.42, .09), (1.0, .03))]
    for k, (x, L) in enumerate(((-.40, 1.9), (-.05, 1.35), (.32, 2.15))): d = uni(V(.03*(k - 1), 1, -.16)); P = V(x, 0, .22); m.loft([ovalo(P + d*(L*u), X, Z, .032, .032, n=8, p=2) for u in np.linspace(0, 1, 12)], lambda u, i, c, nn, k=k: (lej('#7c3049', .10), lej('#c9b492', .10))[int(u*7 + i/8) % 2], jit=.04); [m.mechon(P + d*L + V(.02*g, 0, 0), uni(d + V(g*.3, 0, .1)), .12, .02, .015, lej('#c9b492', .1), lej('#8f6b52', .1), arriba=Z) for g in (-1, 0, 1)]
def fardo(m, n):
    _suelo(m, n); p0, p1, p2 = lej('#c9a95c', .12), lej('#a98a45', .12), lej('#7c3049', .10); m.caja(V(0, .26, 0), X, Y, Z, (.52, .26, .32), p0, b=.18, jit=.09); m.caja(V(.10, .76, .02), uni(X + Z*.2), Y, uni(Z - X*.2), (.50, .24, .31), p1, b=.18, jit=.09); [m.caja(V(x, .26, 0), X, Y, Z, (.018, .265, .325), p2, b=.1) for x in (-.26, .26)]
def _tabla(m, n, L, tabla_, tinta, ancho, alto, inclina=0.0):
    _suelo(m, n); pa, pb = lej(MD[0], .10), lej(MD[1], .10); m.tubo([V(0, 0, -.03), V(.015, .5, -.03), V(0, 1.05, -.03)], [.042, .036, .030], pa, n=6, jit=.05); R_ = rz(math.radians(inclina)); f = lambda x, y, z=0.0: V(0, .88, .02) + R_ @ V(x, y, z); k = len(L); H = .5*alto*k*1.55 + .05
    for i in range(3): m.caja(f(0, H*(1 - (2*i + 1)/3)), R_ @ X, R_ @ Y, Z, (ancho/2 + .03*math.sin(i*2.3), H/3 - .005, .022), mz(tabla_, pb, .18*(i % 2)), b=.12, jit=.05)
    for i, t in enumerate(L): escribe(m, lambda x, y, i=i: f(x, y + H - alto*1.55*(i + .5) - .02, .028), t, alto, alto*.62, alto*.86, alto*.105, tinta, 'Pelo')
TA, TI_ = lej('#cdb185', .06), lej('#2c1622', .04)
def letrero_torneo(m, n): _tabla(m, n, ('TORNEO HOY', '¿Y EL RIVAL?'), TA, lej('#7a2340', .04), 1.40, .125, -3)
def letrero_caballo(m, n): _tabla(m, n, ('SE BUSCA', 'CABALLO'), lej('#ead9b8', .06), TI_, 1.02, .140, 4)
def letrero_hormiga(m, n): _tabla(m, n, ('NO COMER', 'HORMIGAS'), TA, lej('#a5301f', .04), 1.04, .130, -5)
def letrero_liza(m, n): _tabla(m, n, ('LIZA DE', 'DON RODELA'), TA, lej('#0e6a6c', .04), 1.22, .130, 2)
def volcan(m, n):
    """El volcán de la isla, lejísimos."""
    _suelo(m, n); r = np.random.default_rng(6); a, b, c = lej('#5a4468', .46), lej('#6d5478', .50), lej('#4a3858', .42); N = 26; k = [1 + .10*math.sin(3*q) + .07*math.sin(7*q + 1) + r.uniform(-.03, .03) for q in (TAU*i/N for i in range(N))]; q = lambda R_, y: np.array([V(math.sin(TAU*i/N)*R_*k[i], y + (.35*math.sin(i*2.3) if 9 < y else 0), math.cos(TAU*i/N)*R_*k[i]) for i in range(N)])
    m.loft([q(15, -1), q(11.5, 2.0), q(8.0, 5.2), q(5.0, 8.6), q(2.9, 11.6), q(2.2, 11.9), q(1.5, 11.0)], lambda u, i, p, nn: (a, b, c)[(i*7 + int(u*9)) % 3], tapas=(False, True), jit=.05); m.gema(V(0, 11.4, 0), Y, 1.9, .3, np.ones(3), 'Ventana', n=14); [m.mechon(V(math.sin(g)*2.4, 11.4, math.cos(g)*2.4), uni(V(math.sin(g)*.74, -.95, math.cos(g)*.74)), L, .34, .12, np.ones(3), np.ones(3), arriba=V(math.sin(g), .7, math.cos(g)), mat='Ventana', perfil=((0, 1), (.4, .7), (1, .1))) for g, L in ((.4, 4.2), (2.0, 2.6), (3.6, 5.0), (5.1, 3.2))]
def peñon(m, n, r):
    _suelo(m, n); a, b, c = lej('#5e4c70', .34), lej('#6f5b82', .36), lej('#4c3d5e', .32); N = 11; k = [1 + r.uniform(-.22, .22) for _ in range(N)]; q = lambda R_, y, d: np.array([V(math.sin(TAU*i/N)*R_*k[i] + d, y, math.cos(TAU*i/N)*R_*k[i]) for i in range(N)]); m.loft([q(3.4, -.5, 0), q(3.0, 1.6, .1), q(2.2, 3.6, .3), q(1.4, 5.6, .2), q(.5, 7.2, .4)], lambda u, i, p, nn: (a, b, c)[(i*5 + int(u*7)) % 3], jit=.07)

# (qué, x, z, giro en grados, tamaño)
LUGARES = [('valla', s*(XP + .62), z, 90*s, 1.0) for s in (1, -1) for z in np.arange(ZA + .9, ZB, 2.02)]
LUGARES += [('muro', s*10.4, z, 90*s, 1.0) for s in (1, -1) for z in np.arange(-9.0, 15.1, 4.0)] + [('muro', x, -11.2, 180, 1.0) for x in np.arange(-8.0, 8.1, 4.0)] + [('muro', x, 15.4, 0, 1.0) for x in np.arange(-8.0, 8.1, 4.0)]
LUGARES += [('pendon_muro', s*10.36, z, 90*s, 1.0) for s in (1, -1) for z in (-7.0, -3.0, 6.9, 11.0)] + [('pendon_muro', x, -11.16, 180, 1.0) for x in (-6, -2, 2, 6)] + [('pendon_muro', x, 15.36, 0, 1.0) for x in (-6, -2, 2, 6)]
LUGARES += [('torre', s*11.2, z, 30*k, 1.0) for k, (s, z) in enumerate(((1, -11.6), (-1, -11.6), (1, 15.8), (-1, 15.8)))] + [('torre', s*13.0, 2.2, 70*s, 1.05) for s in (1, -1)]
LUGARES += [('gradas', s*6.9, 1.7, -90*s, 1.0) for s in (1, -1)]
LUGARES += [('brasero', s*4.55, z, 0, 1.05) for s in (1, -1) for z in (-2.9, 6.4)] + [('brasero', 2.2, -7.4, 0, 1.05), ('brasero', -2.2, 11.4, 0, 1.05)]
LUGARES += [('estafermo', 4.9, -4.6, -60, 1.0), ('estafermo', -4.9, 8.2, 120, 1.0), ('armero', 5.2, 8.0, -96, 1.0), ('armero', -5.3, -4.4, 84, 1.0), ('fardo', 5.0, 5.2, -70, 1.0), ('fardo', -5.1, -1.9, 100, 1.0), ('fardo', -1.6, -6.9, 14, 1.0), ('fardo', 1.7, 11.0, 170, 1.0)]
LUGARES += [('letrero_caballo', 4.62, -1.45, -80, 1.0), ('letrero_torneo', 4.70, 4.75 - .9, -98, 1.0), ('letrero_hormiga', -4.62, 4.65, 82, 1.0), ('letrero_liza', -4.70, -.75, 98, 1.0), ('letrero_torneo', -.9, -6.6, 6, 1.0), ('letrero_caballo', .9, 10.7, 174, 1.0)]
LUGARES += [('volcan', 46, -12, 0, 1.25), ('volcan', -46, 22, 90, 1.15), ('peñon', 25, 9, 0, 1.2), ('peñon', 27, -4, 80, 1.0), ('peñon', -24, -6, 30, 1.1), ('peñon', -26, 8, 140, 1.2), ('peñon', 8, -26, 10, 1.2), ('peñon', -9, 30, 60, 1.2), ('tope', 0, 6.29, 0, 1.0)]
SOLO_SI = ('tope',)          # esto solo sale cuando una escena lo pide
CON_AZAR = ('valla', 'muro', 'pendon_muro', 'torre', 'peñon'); ANCHOS = dict(valla=1.0, muro=.0, pendon_muro=.0, torre=.0, brasero=.45, gradas=3.2, estafermo=.8, armero=.7, fardo=.6, letrero_torneo=.8, letrero_caballo=.6, letrero_hormiga=.6, letrero_liza=.7, volcan=0.0, tope=3.4); ANCHOS['peñon'] = 0.0
BRASAS = [(x, z) for q, x, z, g, e in LUGARES if q == 'brasero']
def _arma(a):
    q, v, f_ = a; m = Modelo('Liza', 5 + v); m.material('Pelo', (.5, .5, .5), rug=.95); m.material('Tinta', (.5, .5, .5), rug=.8); m.material('Ventana', (.10, .05, .01), emis=(1.0, .46, .10), fuerza=1.3, rug=.6); r = np.random.default_rng(60 + v*7 + len(q)); f = globals()[q]; f(*((m, 'A', r) if q in CON_AZAR else (m, 'A')))
    if q not in ('terreno', 'pasto', 'volcan', 'peñon'): m.hornear_luz(dist=.35, dirs=40, minimo=.45, gama=.85, tinte=(1.0, .95, 1.0), sin_mats=('Ventana',))
    m.escribir(f'{f_}.{os.getpid()}'); os.replace(f'{f_}.{os.getpid()}', f_)
class Liza:
    def __init__(s, carpeta=None):
        carpeta = carpeta or os.path.join(tempfile.gettempdir(), 'armadillo_liza'); os.makedirs(carpeta, exist_ok=True); s.P = []; hechos = {}; sello = int(os.path.getmtime(os.path.abspath(__file__))); faltan = {}; cuenta = {}
        for i, (q, x, z, g, e) in enumerate([('terreno', 0, 0, 0, 1), ('pasto', 0, 0, 0, 1)] + LUGARES):
            cuenta[q] = cuenta.get(q, 0) + 1; v = cuenta[q] % 3 if q in CON_AZAR else 0; f_ = hechos.setdefault((q, v), os.path.join(carpeta, f'{q.replace("ñ", "n")}_{v}_{sello}.glb'))
            if not os.path.exists(f_): faltan[(q, v)] = (q, v, f_)
            h = math.radians(g); R = np.eye(4); R[:3, :3] = np.array([[math.cos(h), 0, math.sin(h)], [0, 1, 0], [-math.sin(h), 0, math.cos(h)]])*e; R[:3, 3] = (x, 0, z); s.P.append((f_, R, q))
        if faltan:
            import multiprocessing as mp
            if mp.current_process().daemon: [_arma(a) for a in faltan.values()]
            else:
                with mp.get_context('fork').Pool(2) as p: p.map(_arma, list(faltan.values()), 1)
        s.esc, s.escenas = {}, {}
    _t = PC.Aerodromo._t
    def tris(s, st, camaras, luz={}, holgura=1.25): return [s._t(st, i, luz) for i, (f, R, q) in enumerate(s.P) if q not in SOLO_SI and (i < 2 or not any(_tapa(R[:3, 3], o, c, ANCHOS.get(q, .8)*np.linalg.norm(R[:3, 0]), holgura) for o, c in camaras))]

def atardecer(cam=0.0, clave=42.0, alto=42.0, k=1.0):
    """El último sol del torneo: tibio de costado, sombras moradas y un cielo que va de durazno a violeta. k baja toda la luz."""
    return dict(clave=(dire(cam + clave, alto), hx('ffe2bd')*2.02*k), relleno=(dire(cam - 50, 20), hx('a9a2dc')*.46*k), contraluz=(dire(cam + 190, 28), hx('ffb27e')*.86*k), amb=(hx('b9a8d6')*.62*k, hx('7a5f62')*.40*k), borde=hx('ffe6cc')*.26*k,
                cielo=(hx('ffc58f')*.86*k, hx('e79a92')*.72*k, hx('9a6fa6')*.58*k, hx('46407c')*.56*k), lejos=hx('c39aa8')*.62*k, sol=(dire(cam + 150, 11), np.array([1.0, .66, .38])*1.0*k), nubes=.60, estrellas=.12,
                piso=dict(piedra=hx('4c3f5e')*.42*k, junta=hx('463a57')*.42*k, oro=hx('4c3f5e'), emblema=0.0, reflejo=.05, niebla=24.0, baldosa=500.0))
if __name__ == '__main__':
    from lamina_personaje import *
    import piloto_video, multiprocessing as mp
    c = Liza(); st = Estudio(960, 540, ss=2, R=2048); CAM = [(-70, 6, 7.5, 0, 1.1, 1.6), (-24, 6, 7.5, 0, 1.4, .5), (-110, 6, 8, 0, 1.2, 1.2), (70, 6, 7.5, 0, 1.1, 1.6), (10, 8, 6, 0, 1.0, 0), (-40, 26, 17, 0, .6, 2)]
    def una(k): g, al, d, *f = CAM[k]; cm = camara(giro=math.radians(g), altura=math.radians(al), distancia=d, foco=f); return Image.fromarray(st.dibujar(c.tris(st, [(cm[0], f)], luz=dict(ganancia=1.1, emision=1.0)), cm, fov=30, amb=atardecer(g), centro=(f[0], .5, f[2]), radio=7.0, vineta=.16))
    with mp.get_context('fork').Pool(2) as p: I = p.map(una, range(len(CAM)))
    o = Image.new('RGB', (1920, 540*3)); [o.paste(q, ((k % 2)*960, (k//2)*540)) for k, q in enumerate(I)]; o.save(sys.argv[1], quality=88)
