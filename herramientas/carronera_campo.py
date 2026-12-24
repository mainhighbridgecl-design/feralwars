"""El escenario de la Hiena Carroñera: su campamento de guerra, al caer la tarde. Empalizada de troncos con punta, montones de chatarra que para ella son
tesoros, tótems de hueso, tiendas remendadas, el caldero al fuego y, al fondo, la horda formada: de lejos parece un ejército y de cerca son espantapájaros.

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
AIRE = np.array(rgb('#c0a09a')); CC.LEJOS_ = AIRE; PC.AIRE_ = AIRE
def lej(c, k=.06):
    """El fondo va velado por el polvo y el humo: ella es oscura y llena de detalles, y si el fondo tiene la misma fuerza se la come."""
    k = .30 + .7*k; return np.array(rgb(c) if isinstance(c, str) else c)*(1 - k) + AIRE*k
def piso_c(c): return np.array(rgb(c))
def _suelo(m, n): m.pieza(n, (0, 0, 0))
def escribe(m, p, t, alto, an, pa, r, c, mat='Pint', n=4):
    import carronera_fx, zorrillo; carronera_fx.letras(); zorrillo.escribe(m, p, t, alto, an, pa, r, lej(c, .02), mat, n)
def emb(m, p, k, w, c): from carronera import emblema; emblema(m, p, k, w, lej(c, .02), 'Pint')
class Adorno(Modelo):
    def gema(s, c, nor, r, h, col, mat='Pelo', **k): return super().gema(c, nor, r, h, col, mat, **k)
ANCHO, Z0, Z1 = 5.6, -7.6, 11.2; BLA = np.ones(3)
TRO = ('#7a5a3e', '#6a4c34', '#87664a', '#5d432f'); HUE, ROJ, CAL = '#e6d8b8', '#b3302a', '#f1e6cc'; FIE = ('#7f8488', '#6d7276', '#93979a'); OXI = ('#9a5631', '#84482a', '#b0683a'); CUE = ('#8a5a3a', '#754a30', '#9c6c48'); TEL = ('#a3322b', '#8a2822')

def terreno(m, n):
    """Tierra apisonada y pareja, para que se lean las marcas de los ataques. Con grietas finas y huellas de tres dedos."""
    _suelo(m, n); r = np.random.default_rng(17); C = [piso_c(c) for c in ('#4b4340', '#463e3b', '#504743', '#423a37', '#4d4541')]; dz = .74; k = 0
    for j in range(int((Z1 - Z0)/dz) + 1):
        z = Z0 + j*dz; x = -ANCHO - r.uniform(0, .8)
        while x < ANCHO:
            L = r.uniform(.70, 1.25); a, b = max(x, -ANCHO), min(x + L, ANCHO); x += L; k += 1
            if b - a < .12: continue
            y = .0030; q = lambda u, v: V(a + (b - a)*u + r.uniform(-.05, .05), y, z + dz*v + r.uniform(-.05, .05)); P = np.array([q(0, 0), q(0, 1), q(.5, 1.03), q(1, 1), q(1, 0), q(.5, -.03)]); m.loft([P, P*.6 + P.mean(0)*.4 + V(0, .0004, 0)], C[k % 5]*(.96 + .08*r.random()), tapas=(False, True), jit=.03)
    for k in range(26):          # huellas
        c = V(r.uniform(-3.9, 3.9), .0046, r.uniform(Z0 + .5, Z1 - .5)); g = r.uniform(0, TAU); f = V(math.sin(g), 0, math.cos(g)); l = V(f[2], 0, -f[0]); [m.gema(c + f*a_ + l*b_, Y, w, .0008, C[3]*.86, 'Pelo', n=7) for a_, b_, w in ((-.05, 0, .055), (.05, -.055, .026), (.075, 0, .028), (.05, .055, .026))]
    for k in range(60): c = V(r.uniform(-ANCHO, ANCHO), .008, r.uniform(Z0, Z1)); m.gema(c, uni(V(r.uniform(-.3, .3), 1, r.uniform(-.3, .3))), r.uniform(.018, .042), .016, piso_c(('#6a5f58', '#776b62', '#3f3835')[k % 3]), 'Pelo', n=6)
def orilla(m, n):
    """Afuera: pasto seco, piedras y huesos viejos."""
    _suelo(m, n); r = np.random.default_rng(5); C = [lej(c, .06) for c in ('#9a8350', '#83703f', '#b09a62')]
    for k in range(150):
        s = 1 if k % 2 else -1; x = s*r.uniform(ANCHO + .1, ANCHO + 1.0); z = r.uniform(Z0 - 1, Z1 + 1)
        for q in range(4): m.mechon(V(x + r.uniform(-.05, .05), .0, z + r.uniform(-.05, .05)), uni(V(r.uniform(-.6, .6), 1, r.uniform(-.6, .6))), r.uniform(.08, .24), .018, .005, C[k % 3], C[(k + 1) % 3], arriba=Z)
        if k % 6 == 0: m.gema(V(x, .05, z + .3), uni(V(r.uniform(-.4, .4), 1, r.uniform(-.4, .4))), r.uniform(.07, .16), r.uniform(.05, .10), lej(('#6f655f', '#7d726a')[k % 2], .08), n=7)

def hueso(m, a, b, w, c=HUE, mat='Pelo'):
    a, b = np.asarray(a, float), np.asarray(b, float); u = uni(b - a); l = uni(np.cross(u, Z) if abs(u[2]) < .9 else np.cross(u, X)); m.tubo([a, (a + b)/2, b], [w, w*.72, w], lej(c), mat, n=6); [m.gema(p + l*w*.8*s, u, w*1.05, w*.9, lej(c), mat, n=7) for p in (a, b) for s in (1, -1)]
def cabeza_(m, c, k=1.0, d=Z, cu=True):
    """Un cráneo de res, inventado y simple: frente, hocico, cuernos."""
    d = uni(np.asarray(d, float)); l = uni(np.cross(Y, d)); c = np.asarray(c, float); up = uni(np.cross(d, l)); q = lambda a, b, e: c + (l*a + up*b + d*e)*k; H = lej(HUE); m.loft([np.array([q(math.cos(g)*w, y + math.sin(g)*h, e) for g in (TAU*(i + .5)/9 for i in range(9))]) for e, y, w, h in ((-.10, .02, .06, .05), (-.06, .02, .13, .10), (.02, .01, .14, .10), (.12, -.05, .09, .07), (.24, -.11, .065, .05), (.28, -.12, .04, .03))], H, jit=.05)
    [m.gema(q(s*.085, .02, .085), uni(d + l*s*.7), .036*k, .014*k, lej('#2c2226'), 'Pint', n=8) for s in (1, -1)]; [m.gema(q(s*.025, -.10, .285), d, .014*k, .008*k, lej('#2c2226'), 'Pint', n=6) for s in (1, -1)]
    if cu: [m.mechon(q(s*.11, .07, -.02), uni(l*s + up*.25), .30*k, .042*k, .038*k, lej('#c9b48c'), lej('#6b5a48'), arriba=up, dobla=tuple(up*.16*k), perfil=((0, 1), (.5, .75), (1, .05))) for s in (1, -1)]
def tronco_(m, x, z, H, w, r, cara=0):
    c = lej(TRO[int(r.integers(0, 4))], .05); d = V(r.uniform(-.03, .03), 1, r.uniform(-.03, .03)); m.loft([ovalo(V(x, 0, z) + d*h, X, Z, w*e, w*e, n=9, p=2.2, fase=r.uniform(0, .5)) for h, e in ((-.05, 1.05), (H*.35, 1.0), (H*.7, .97), (H - .30, .94), (H - .28, .90), (H, .06))], lambda u, k, q, nn: lej('#c4a277', .05) if q[1] > H - .27 else c*(.93 + .14*((k*5) % 3)/2), jit=.05)
def empalizada(m, n, r, v=0):
    """Troncos con punta, amarrados. Cada paño cuenta algo de la horda."""
    _suelo(m, n); W_ = 1.72; N = 11
    for i in range(N): x = -W_ + W_*2*(i + .5)/N; tronco_(m, x, r.uniform(-.04, .04), 2.35 + r.uniform(-.22, .28), W_/N*1.04, r)
    for y in (.62, 1.72): m.tubo([V(-W_, y, .20), V(0, y + .03, .22), V(W_, y - .02, .20)], [.055]*3, lej(TRO[1]), n=7); [m.loft([ovalo(V(x, y + e, .10), X, Z, .10, .19, n=9, p=2.6) for e in (-.045, .045)], lej(CUE[2]), jit=.05) for x in (-1.25, -.1, 1.1)]
    zf = .30
    if v == 0:          # el estandarte
        T = [lej(c, .04) for c in TEL]; m.tubo([V(-.80, 2.18, .27), V(.80, 2.20, .27)], [.030]*2, lej(TRO[3]), n=6); G = [[V(x*(1 + .02*j), 2.16 - j*.19 - (.10*abs(math.sin(x*7)) if j == 6 else 0), .29 + .025*math.sin(x*5 + j*.8)) for x in np.linspace(-.66, .66, 9)] for j in range(7)]
        for j in range(6): [m.loft([np.array([G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]]) + Z*h for h in (0, .012)], T[(i + j) % 2], jit=.03) for i in range(8)]
        emb(m, lambda a, b: V(a, 1.60 + b, .335 + .025*math.sin(a*5 + 2)), .92, .022, CAL); [cabeza_(m, (s*.86, 2.24, .30), .55) for s in (1, -1)]
    elif v == 1:          # huellas de pintura y un aviso
        for x, y, g, c in ((-1.05, 1.18, .2, ROJ), (-.45, 1.40, -.2, CAL), (.92, 1.20, .1, ROJ), (1.30, 1.46, -.3, ROJ)):
            q = lambda a, b: V(x + a*math.cos(g) - b*math.sin(g), y + a*math.sin(g) + b*math.cos(g), .165); m.gema(q(0, 0), Z, .11, .05, lej(c, .03), 'Pint', n=9); [m.gema(q(a, b), Z, .045, .05, lej(c, .03), 'Pint', n=7) for a, b in ((-.12, .11), (-.045, .165), (.045, .165), (.12, .11))]
        c = V(.22, 1.24, .27); m.caja(c, uni(V(1, -.06, 0)), uni(V(.06, 1, 0)), Z, (.62, .27, .022), lej('#a88358'), b=.1, jit=.05); [m.gema(c + V(s*.55, .20*e, .03), Z, .022, .014, lej(FIE[1]), n=6) for s in (1, -1) for e in (1, -1)]; escribe(m, lambda a, b: c + V(a, b + .115 - .06*a, .032), 'NO SE BOTA', .115, .066, .098, .0105, '#3a2620'); escribe(m, lambda a, b: c + V(a, b - .10 - .06*a, .032), 'NADA', .15, .092, .135, .014, ROJ)
    elif v == 2:          # escudos hechos de tapas y ruedas
        for x, y, R_, k in ((-1.0, 1.28, .36, 0), (.0, 1.16, .42, 1), (1.04, 1.32, .34, 2)):
            c = V(x, y, .24); P = lambda q, h: np.array([c + V(math.cos(g)*q, math.sin(g)*q, h) for g in (TAU*(i + .5)/16 for i in range(16))])
            m.loft([P(R_, 0), P(R_, .035), P(R_*.86, .055), P(R_*.84, .040), P(R_*.30, .060), P(R_*.02, .062)], lej((FIE[0], OXI[0], TRO[2])[k], .05), jit=.04); m.gema(c + Z*.06, Z, R_*.22, .05, lej(FIE[2]), n=9)
            if k == 1: emb(m, lambda a, b: c + V(a, b, .068), .62, .018, ROJ)
            else: [m.tubo([c + V(math.cos(g), math.sin(g), 0)*R_*.25 + Z*.062, c + V(math.cos(g), math.sin(g), 0)*R_*.82 + Z*.050], [.018]*2, lej(ROJ, .03), 'Pint', n=4) for g in np.linspace(.3*k, .3*k + TAU, 6)[:-1]]
    elif v == 3:          # la cuenta de la horda
        c = V(-.12, 1.22, .27); m.caja(c, uni(V(1, .05, 0)), uni(V(-.05, 1, 0)), Z, (.86, .36, .022), lej('#a88358'), b=.08, jit=.05); escribe(m, lambda a, b: c + V(a, b + .19 + .05*a, .032), 'SOMOS MIL', .13, .082, .118, .0125, ROJ); escribe(m, lambda a, b: c + V(a, b - .03 + .05*a, .032), 'BUENO, TRES', .095, .058, .084, .0088, '#3a2620'); escribe(m, lambda a, b: c + V(a, b - .22 + .05*a, .032), 'PERO DE LOS BUENOS', .072, .044, .062, .0066, '#3a2620'); cabeza_(m, (1.22, 1.62, .28), .8)
    r2 = np.random.default_rng(3 + v); [m.mechon(V(r2.uniform(-W_, W_), 0, .22), uni(V(r2.uniform(-.4, .4), 1, .3)), r2.uniform(.12, .28), .020, .006, lej('#83703f'), lej('#b09a62'), arriba=Z) for _ in range(16)]

def totem(m, n, r):
    """Un tótem de huesos y ollas."""
    _suelo(m, n); m.tubo([V(0, 0, 0), V(.03, 1.0, 0), V(-.02, 2.15, 0)], [.085, .070, .055], lej(TRO[1]), n=8); [m.gema(V(math.cos(g)*.18, .06, math.sin(g)*.18), uni(V(math.cos(g), 1.4, math.sin(g))), .13, .10, lej('#6f655f', .08), n=7) for g in np.linspace(0, TAU, 7)[:-1]]
    cabeza_(m, (-.02, 2.18, .06), 1.25); hueso(m, (-.62, 1.58, .05), (.62, 1.66, .05), .042); hueso(m, (-.40, 1.16, .06), (.42, 1.10, .06), .034); [m.tubo([V(x, 1.6, .06), V(x*1.02, y, .06)], [.007]*2, lej('#d2bd92'), n=4) for x, y in ((-.52, 1.16), (.52, 1.02), (.30, 1.32))]
    def olla(c, k, co): m.loft([ovalo(V(*c) + Y*h*k, X, Z, w*k, w*k, n=12, p=2) for h, w in ((-.13, .05), (-.11, .11), (-.02, .13), (.05, .125), (.05, .10), (-.02, .02))], lej(co), jit=.04)
    olla((-.53, 1.06, .06), 1.0, FIE[1]); olla((.53, .92, .06), 1.15, OXI[0]); hueso(m, (.24, 1.28, .06), (.37, 1.20, .06), .022); m.loft([ovalo(V(0, y, 0), X, Z, .105, .105, n=10, p=2) for y in (.72, .86)], lej(TEL[0]), jit=.05); m.mechon(V(.09, .80, .03), uni(V(.4, -1, .3)), .34, .06, .008, lej(TEL[0]), lej(TEL[1]), arriba=Z)
def chatarra(m, n, r):
    """Su tesoro: lo que otros botaron."""
    _suelo(m, n); F, O_, T = [lej(c) for c in FIE], [lej(c) for c in OXI], [lej(c) for c in TRO]
    for k in range(26): g = r.uniform(0, TAU); q = r.random()**.6; h = (1 - q)*.62; m.gema(V(math.cos(g)*q*.92, h*.8 + .06, math.sin(g)*q*.62), uni(V(r.uniform(-.7, .7), 1, r.uniform(-.7, .7))), r.uniform(.14, .26), r.uniform(.10, .18), (F + O_ + T)[int(r.integers(0, 10))]*r.uniform(.8, 1.05), n=int(r.integers(5, 8)))
    def aro(c, R_, d, col, w=.028, rayos=0): u = uni(np.cross(d, Y) if abs(d[1]) < .9 else X); l = np.cross(d, u); m.tubo([c + (u*math.cos(g) + l*math.sin(g))*R_ for g in np.linspace(0, TAU, 17)], [w]*17, col, n=6, tapas=(False, False)); [m.tubo([c, c + (u*math.cos(g) + l*math.sin(g))*R_], [w*.6]*2, col, n=5) for g in np.linspace(0, TAU, rayos + 1)[:-1]]
    aro(V(-.52, .62, .34), .40, uni(V(-.2, .25, 1)), T[2], .036, 8); aro(V(.72, .30, .46), .27, uni(V(.5, .4, 1)), O_[0], .03, 0)
    c = V(.10, .98, -.02); d = uni(V(.25, 1, .15)); u = uni(np.cross(d, Z)); l = np.cross(d, u); m.loft([np.array([c + d*h + (u*math.cos(g) + l*math.sin(g))*w for g in (TAU*(i + .5)/13 for i in range(13))]) for h, w in ((-.02, .10), (.0, .20), (.18, .25), (.30, .24), (.30, .20), (.06, .02))], F[0], jit=.04)          # una olla
    m.caja(V(.62, .74, -.10), uni(V(1, .5, .1)), uni(V(-.5, 1, .1)), uni(V(0, -.1, 1)), (.30, .46, .03), T[0], b=.05, jit=.04); m.gema(V(.70, .90, -.05), Z, .035, .03, lej('#d8a84a'), n=8)          # una puerta
    for s in (1, -1): m.tubo([V(-.24 + s*.14, .52, .30), V(-.16 + s*.14, 1.22, .12)], [.022]*2, T[1], n=5); m.tubo([V(-.24 + s*.14, .52, .30), V(-.38 + s*.14, .40, .62)], [.020]*2, T[1], n=5)          # una silla sin asiento
    for k in range(3): m.tubo([V(-.335 + .03*k, .72 + .16*k, .25 - .04*k), V(-.055 + .03*k, .72 + .16*k, .25 - .04*k)], [.016]*2, T[2], n=5)
    m.tubo([V(.36, .40, .52), V(.46, .92, .70)], [.018, .016], T[2], n=5); [m.tubo([V(.46 + x, .92, .70), V(.47 + x*1.4, 1.08, .73)], [.010, .008], F[2], n=4) for x in (-.06, -.02, .02, .06)]; m.caja(V(.46, .925, .70), X, Y, Z, (.075, .014, .014), F[2])          # un tenedor
    m.loft([ovalo(V(-.88, y, -.10), X, Z, w, w, n=11, p=2) for y, w in ((.0, .19), (.26, .23), (.30, .24), (.30, .20), (.10, .02))], O_[2], jit=.05); hueso(m, (-.92, .24, -.10), (-1.02, .62, .0), .028); hueso(m, (-.82, .24, -.12), (-.72, .56, -.2), .024)
def tienda(m, n, r):
    """Una tienda de cuero remendada, con dos huesos cruzados arriba."""
    _suelo(m, n); W_, H, D = 1.35, 1.95, 1.25; C = [lej(c, .05) for c in CUE]
    for s in (1, -1):
        G = [[V(s*(W_*(1 - v) + .02) + s*.05*math.sin(v*3.1)*math.sin(u*9), H*v + .03, -D + 2*D*u) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 7)]
        for j in range(6):
            for i in range(8): P = np.array([G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]]); P = P if s < 0 else P[::-1]; nn = uni(V(s*H, W_, 0)); m.loft([P, P + nn*.02], C[(i*2 + j*3) % 3]*(.94 + .1*r.random()), jit=.03)
        for u, v, c in ((.30, .45, TEL[0]), (.68, .28, '#b99a6a')): p = V(s*W_*(1 - v), H*v, -D + 2*D*u) + uni(V(s*H, W_, 0))*.06; nn = uni(V(s*H, W_, 0)); t_ = uni(np.cross(nn, Z)); m.caja(p, Z, t_, nn, (.17, .15, .008), lej(c), b=.1, jit=.06); [m.caja(p + Z*(.17*a) + t_*(.15*b), Z, t_, nn, (.030, .006, .012) if b == 0 else (.006, .030, .012), lej('#e4d2a4')) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    for z in (D + .02, -D - .02): [m.tubo([V(s*(W_ + .06), 0, z), V(-s*.26, H + .34, z)], [.045, .036], lej(TRO[1]), n=6) for s in (1, -1)]
    m.tubo([V(0, H + .05, -D - .1), V(0, H + .05, D + .1)], [.04]*2, lej(TRO[3]), n=6); [m.loft([np.array([V(s*.05, .02, D - .02), V(s*W_*.92, .02, D - .02), V(s*.04, H*.94, D - .02)][::s]) + Z*h for h in (0, .02)], C[1]*.62 if s > 0 else C[2], jit=.03) for s in (1, -1)]; m.loft([np.array([V(-.42, .02, D + .01), V(.42, .02, D + .01), V(0, 1.18, D + .01)]) + Z*h for h in (0, .012)], lej('#241c20'), jit=0); cabeza_(m, (0, H + .16, D + .12), .8)
def fogata(m, n, r):
    """El caldero al fuego: siempre hay sopa."""
    _suelo(m, n); [m.gema(V(math.cos(g)*.46, .06, math.sin(g)*.46), uni(V(math.cos(g), 1.6, math.sin(g))), .12, .10, lej(('#6f655f', '#7d726a')[k % 2], .05), n=7) for k, g in enumerate(np.linspace(0, TAU, 12)[:-1])]; [m.tubo([V(math.cos(g)*.36, .05, math.sin(g)*.36), V(-math.cos(g)*.05, .22, -math.sin(g)*.05)], [.05, .04], lej('#3d2e28'), n=6) for g in (.3, 1.6, 2.7, 4.0, 5.2)]
    for i in range(10): g = TAU*i/10; d = .20 if i % 2 else .08; m.mechon(V(math.cos(g)*d, .10, math.sin(g)*d), uni(V(math.cos(g)*.2, 1, math.sin(g)*.2)), .40 if i % 2 else .52, .11, .05, BLA, BLA, arriba=V(math.cos(g), .1, math.sin(g)), mat=('Luz0', 'Luz1')[i % 2], dobla=(.05*math.sin(i*2), 0, .04*math.cos(i*3)), perfil=((0, .6), (.25, 1), (.6, .6), (1, .02)), jit=0)
    for g in (.6, 2.7, 4.8): m.tubo([V(math.cos(g)*.72, 0, math.sin(g)*.72), V(-math.cos(g)*.05, 1.72, -math.sin(g)*.05)], [.034, .028], lej(TRO[1]), n=6)
    m.tubo([V(0, 1.55, 0), V(0, 1.02, 0)], [.012]*2, lej(FIE[1]), n=5); m.loft([ovalo(V(0, y, 0), X, Z, w, w, n=16, p=2) for y, w in ((.50, .12), (.53, .26), (.66, .345), (.82, .355), (.92, .325), (.96, .35), (.99, .35), (.99, .31), (.93, .30))], lambda u, k, c, nn: lej(FIE[1])*.8 if c[1] < .985 else lej(FIE[2]), jit=.04, tapas=(True, False)); m.gema(V(0, .925, 0), Y, .300, .012, lej('#9ccc34', .0), n=16); [m.gema(V(math.cos(g)*q, .935, math.sin(g)*q), Y, w, .03, lej('#b8e04a', .0), n=8) for g, q, w in ((.5, .14, .05), (2.6, .18, .035), (4.4, .10, .042))]; m.tubo([V(.10, .92, .05), V(.34, 1.30, .16)], [.018, .015], lej(TRO[2]), n=5)
def antorcha(m, n, r):
    _suelo(m, n); m.tubo([V(0, 0, 0), V(.02, 1.62, 0)], [.045, .038], lej(TRO[1]), n=7); m.loft([ovalo(V(.02, y, 0), X, Z, w, w, n=9, p=2) for y, w in ((1.56, .05), (1.66, .13), (1.80, .16), (1.80, .13), (1.70, .02))], lej(FIE[1]), jit=.05)
    for i in range(7): g = TAU*i/7; d = .06 if i % 2 else .02; m.mechon(V(.02 + math.cos(g)*d, 1.74, math.sin(g)*d), uni(V(math.cos(g)*.18, 1, math.sin(g)*.18)), .34 if i % 2 else .50, .10, .05, BLA, BLA, arriba=V(math.cos(g), .1, math.sin(g)), mat=('Luz0', 'Luz1')[i % 2], dobla=(.05*math.sin(i*2), 0, .04*math.cos(i*3)), perfil=((0, .6), (.25, 1), (.6, .6), (1, .02)), jit=0)
    m.loft([ovalo(V(.01, y, 0), X, Z, .065, .065, n=8, p=2) for y in (1.05, 1.16)], lej(TEL[0]), jit=.05); m.mechon(V(.05, 1.10, .04), uni(V(.5, -1, .3)), .30, .05, .008, lej(TEL[0]), lej(TEL[1]), arriba=Z)
def fila(m, n, r, v=0):
    """La horda: espantapájaros en fila, con lanzas y ollas. De lejos parecen muchos y muy fieros."""
    _suelo(m, n); k0 = .30
    for j in range(2):
        for i in range(6):
            x = -2.6 + 1.04*i + (.5 if j else 0) + r.uniform(-.1, .1); z = -1.1*j + r.uniform(-.1, .1); H = 1.55 + r.uniform(-.12, .18); p = V(x, 0, z); T = lej(TRO[int(r.integers(0, 4))], k0); m.tubo([p, p + Y*H], [.045]*2, T, n=5); m.tubo([p + V(-.46, H*.74, 0), p + V(.46, H*.74 + r.uniform(-.06, .06), 0)], [.032]*2, T, n=5)
            c = lej((CUE[0], TEL[1], '#a08a62', '#6d5a4a')[int(r.integers(0, 4))], k0); m.loft([ovalo(p + Y*y, X, Z, w, w*.7, n=8, p=2.4) for y, w in ((H*.36, .30), (H*.55, .25), (H*.76, .20), (H*.80, .08))], c, jit=.07); q = int(r.integers(0, 3)); h = p + Y*(H + .02)
            m.loft([ovalo(h + Y*y, X, Z, w, w, n=9, p=2.4) for y, w in ((-.13, .13), (.10, .155 if q else .12), (.18, .10), (.20, .02))], lej((FIE[1], '#a88a5e', OXI[1])[q], k0), jit=.05); [m.mechon(h + V(s*.11, .10, 0), uni(V(s*.7, 1, 0)), .20, .055, .02, lej(CUE[1], k0), lej(CUE[1], k0), arriba=Z) for s in (1, -1)]
            [m.gema(h + V(s*.058, .02, .13), Z, .024, .012, BLA, 'Luz1', n=6) for s in (1, -1)]
            if (i + j) % 2: a = p + V(.46, .1, .05); m.tubo([a, a + Y*(H + .75)], [.022, .018], T, n=5); m.mechon(a + Y*(H + .70), Y, .30, .055, .02, lej(FIE[2], k0), lej(FIE[2], k0), arriba=Z)
    a = V(.4, 0, -.5); m.tubo([a, a + Y*3.1], [.035, .025], lej(TRO[1], k0), n=5); m.loft([np.array([a + V(-.52, 2.95, .03), a + V(.52, 2.98, .03), a + V(.46, 2.05, .05), a + V(.1, 1.85, .05), a + V(-.40, 2.10, .05)]) + Z*h for h in (0, .02)], lej(TEL[0], k0), jit=.03); emb(m, lambda x, y: a + V(x, 2.52 + y, .075), .62, .020, CAL)
def torre(m, n, r):
    """Una torre de vigía hecha con lo que había."""
    _suelo(m, n); k0 = .22; T = [lej(c, k0) for c in TRO]; P = [(-.8, -.8), (.8, -.8), (.8, .8), (-.8, .8)]; H = 3.2
    for x, z in P: m.tubo([V(x*1.25, 0, z*1.25), V(x, H, z), V(x, H + 1.5, z)], [.09, .075, .06], T[1], n=6)
    for (x, z), (a, b) in zip(P, P[1:] + P[:1]): [m.tubo([V(x*q, y, z*q), V(a*w, y2, b*w)], [.045]*2, T[2], n=5) for y, y2, q, w in ((.5, 2.4, 1.2, 1.06), (2.4, .5, 1.06, 1.2))]; m.tubo([V(x, H + .55, z), V(a, H + .55, b)], [.05]*2, T[0], n=5)
    m.caja(V(0, H, 0), X, Y, Z, (1.1, .07, 1.1), T[2], b=.1, jit=.05); m.loft([ovalo(V(0, y, 0), X, Z, w, w, n=8, p=2.6) for y, w in ((H + 1.45, 1.35), (H + 1.6, 1.25), (H + 2.35, .10))], lej(CUE[0], k0), jit=.07); m.tubo([V(0, H + 2.2, 0), V(0, H + 3.2, 0)], [.03, .02], T[1], n=5); m.mechon(V(0, H + 3.05, 0), X, .8, .20, .012, lej(TEL[0], k0), lej(TEL[1], k0), arriba=Y, dobla=(0, -.12, .15), perfil=((0, 1), (.5, .7), (1, .05)))
def arbol(m, n, r):
    """Un árbol seco."""
    _suelo(m, n); C = lej('#5a4a44', .16)
    def rama(p, d, L, w, k):
        q = p + d*L*.5 + V(*r.uniform(-.08, .08, 3))*L; e = q + uni(d + V(*r.uniform(-.35, .35, 3)))*L*.5; m.tubo([p, q, e], [w, w*.8, w*.6], C, n=6 if k < 2 else 4)
        if k < 3: [rama(e, uni(d*.8 + V(math.cos(g), r.uniform(.2, .7), math.sin(g))*.8), L*r.uniform(.55, .75), w*.55, k + 1) for g in (r.uniform(0, TAU) + np.arange(3 if k < 2 else 2)*2.1)]
    rama(V(0, -.05, 0), uni(V(.08, 1, .05)), 1.9, .17, 0)

_M = [('empalizada', 6.9, -5.6 + 3.42*i, -90, 1.0) for i in range(6)] + [('empalizada', -6.9, -5.6 + 3.42*i, 90, 1.0) for i in range(6)] + [('empalizada', -4.6, -8.2, 0, 1.0), ('empalizada', 4.6, -8.2, 0, 1.0), ('empalizada', 4.6, 14.0, 180, 1.0), ('empalizada', -4.6, 14.0, 180, 1.0)]
LUGARES = _M + [('totem', 4.4, .5, -90, 1.0), ('chatarra', 3.7, 3.0, -95, 1.1), ('tienda', 4.4, 6.0, -100, 1.0), ('fogata', 3.5, -2.3, -90, 1.0), ('antorcha', 3.3, 1.55, 0, 1.0), ('antorcha', 3.3, 8.4, 0, 1.0), ('chatarra', 3.9, -4.7, -70, 1.0), ('totem', 4.2, 9.6, -100, 1.0),
           ('totem', -4.4, 3.6, 90, 1.0), ('chatarra', -3.7, .9, 95, 1.1), ('tienda', -4.4, -2.4, 98, 1.0), ('fogata', -3.6, 5.8, 90, 1.0), ('antorcha', -3.3, 2.5, 0, 1.0), ('antorcha', -3.3, -4.6, 0, 1.0), ('chatarra', -3.9, 8.4, 80, 1.0),
           ('totem', -1.75, -7.0, 0, 1.1), ('totem', 1.75, -7.0, 0, 1.1), ('antorcha', -2.6, -5.9, 0, 1.1), ('antorcha', 2.6, -5.9, 0, 1.1), ('antorcha', -1.7, 12.4, 0, 1.0), ('antorcha', 1.7, 12.4, 0, 1.0),
           ('fila', 0, -10.2, 0, 1.15), ('fila', -1.2, -13.6, 0, 1.2), ('fila', 5.4, -13.0, 0, 1.2), ('fila', -7.2, -12.6, 0, 1.2), ('fila', 0, 16.6, 180, 1.15), ('fila', -5.0, 18.6, 180, 1.2), ('fila', 5.6, 18.8, 180, 1.2),
           ('fila', 9.8, 3.4, -90, 1.5), ('fila', 9.9, -3.6, -90, 1.5), ('fila', -9.8, 5.2, 90, 1.5), ('fila', -9.9, -1.8, 90, 1.5), ('torre', 8.8, -8.6, 20, 1.15), ('torre', -8.9, -8.2, -20, 1.2), ('torre', 9.2, 10.4, 30, 1.2), ('torre', -9.4, 11.6, 10, 1.15),
           ('arbol', 8.4, .2, 0, 1.3), ('arbol', -8.4, 1.8, 40, 1.35), ('arbol', 8.2, 14.0, 90, 1.3), ('arbol', -8.0, -5.0, 10, 1.3), ('arbol', 3.0, -11.8, 60, 1.25), ('arbol', -4.6, -10.6, 0, 1.2), ('arbol', -2.6, 15.8, 0, 1.2)]
ANCHOS = dict(empalizada=1.9, totem=.8, chatarra=1.2, tienda=1.6, fogata=.9, antorcha=.4, fila=3.0, torre=1.4, arbol=1.6)
VARIA = dict(empalizada=4, fila=2, arbol=3)
SIN = ('Pint', 'Luz0', 'Luz1', 'Luz2')
def _arma(a):
    q, v, f_ = a; m = Adorno('Campo', 5 + v); m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Pint', (.60, .60, .60), rug=.7); [m.material(f'Luz{i}', (.05, .05, .05), emis=tuple(rgb(c)), fuerza=1.05) for i, c in enumerate(('#ff7a26', '#ffc648', '#ff4a26'))]; r = np.random.default_rng(40 + v*7 + len(q)); f = globals()[q]
    f(*((m, 'A') if q in ('terreno', 'orilla') else (m, 'A', r, v) if q in ('empalizada', 'fila') else (m, 'A', r)))
    if q not in ('terreno', 'orilla'): m.hornear_luz(sin_mats=SIN, dist=.35, dirs=60, minimo=.45, gama=.85, tinte=(1.0, .95, .93))
    m.escribir(f'{f_}.{os.getpid()}'); os.replace(f'{f_}.{os.getpid()}', f_)
class Escenario:
    def __init__(s, carpeta=None):
        carpeta = carpeta or os.path.join(tempfile.gettempdir(), 'carronera_campo'); os.makedirs(carpeta, exist_ok=True); s.P = []; hechos = {}; sello = int(os.path.getmtime(os.path.abspath(__file__))); faltan = {}; nq = {}
        for i, (q, x, z, g, e) in enumerate([('terreno', 0, 0, 0, 1), ('orilla', 0, 0, 0, 1)] + LUGARES):
            k = nq[q] = nq.get(q, -1) + 1; v = k % VARIA.get(q, 1); f_ = hechos.setdefault((q, v), os.path.join(carpeta, f'{q}_{v}_{sello}.glb'))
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

def ocaso(cam=0.0, clave=46.0, alto=38.0):
    """El sol ya se va: una franja de brasa en el horizonte y el cielo color ciruela, para que se lean el rojo, el amarillo y el verde de los ataques."""
    return dict(clave=(dire(cam + clave, alto), hx('ffdcb4')*2.20), relleno=(dire(cam - 50, 20), hx('a9a6dc')*.52), contraluz=(dire(cam + 190, 30), hx('ffb27c')*1.60), amb=(hx('b3a8c8')*.62, hx('8a6f60')*.42), borde=hx('ffd8a8')*.46,
                cielo=(hx('f2a468')*.86, hx('a5606a')*.72, hx('5b4463')*.72, hx('2f2d4c')*.76), lejos=hx('a57a78')*.72, sol=(dire(cam + 150, 10), np.array([1.0, .60, .30])*.95), nubes=.75, estrellas=.15,
                piso=dict(piedra=hx('5e5047')*.60, junta=hx('594b43')*.60, oro=hx('5e5047'), emblema=0.0, reflejo=.0, niebla=26.0, baldosa=1.1))
if __name__ == '__main__':
    import lamina_personaje as LP; LP.MONT = os.path.join(os.path.dirname(AQUI), 'juego/fuentes/Montserrat.ttf')
    from lamina_personaje import *
    import multiprocessing as mp
    c = Escenario(); st = Estudio(960, 540, ss=1, R=1024); CAM = [(-58, 6, 6.5, 0, .9, 1.2), (-24, 7, 7.5, 0, 1.2, .5), (0, 5, 6, 0, 1.2, 0), (64, 6, 7, 0, 1.0, 1.0), (130, 6, 6, 0, 1.0, 1.0), (-40, 16, 13, 0, 1.2, 2)]
    E_ = [(e, 'Idle_loop', .4) for e in [Escena(os.path.join(os.path.dirname(AQUI), 'arte3d/pruebas/carronera/Hiena_carronera.glb'))]]
    def una(k): g, al, d, *f = CAM[k]; cm = camara(giro=math.radians(g), altura=math.radians(al), distancia=d, foco=f); return Image.fromarray(st.dibujar([st.sobre_piso(st.triangulos(e, e.pose(q, t), **LUZ_JUEGO)) for e, q, t in E_] + c.tris(st, [(cm[0], f)], luz=LUZ_JUEGO), cm, fov=30, amb=ocaso(g), centro=(f[0], .5, f[2]), radio=5.0, vineta=.16))
    with mp.get_context('fork').Pool(4) as p: I = p.map(una, range(len(CAM)), 1)
    o = Image.new('RGB', (1920, 540*3)); [o.paste(q, ((k % 2)*960, (k//2)*540)) for k, q in enumerate(I)]; o.save(sys.argv[1], quality=88)
