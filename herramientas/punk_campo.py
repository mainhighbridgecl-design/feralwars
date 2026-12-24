"""El escenario de la Hiena Punk: el patio de atrás de la fortaleza, que ella convirtió en su pista. Muros de piedra llenos de sus firmas (siempre con un
perdón chiquito abajo), una rampa hecha con tablas, las señales que se llevó y promete devolver el lunes, un tambor con fuego, su sillón, zapatillas colgando
de un cordel y el estandarte del león, al que le pintó bigotes. Todo inventado: nada de marcas ni símbolos de verdad.

`Escenario()` arma los adornos una sola vez; `tris(st, camaras)` devuelve los que no tapan la pelea. `tarde(giro)` es la luz.
"""
import math, os, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
from estudio import dire, hx, Escena
import comando_campo as CC, piloto_campo as PC
from piloto_campo import _tapa
TAU, X, Y, Z = CC.TAU, CC.X, CC.Y, CC.Z
AIRE = np.array(rgb('#b9cdd6')); CC.LEJOS_ = AIRE; PC.AIRE_ = AIRE
def lej(c, k=.08): return np.array(rgb(c) if isinstance(c, str) else c)*(1 - k) + AIRE*k
def _suelo(m, n): m.pieza(n, (0, 0, 0))
def escribe(m, p, t, alto, an, pa, r, c, mat='Pint', n=4): from punk import escribe as e; e(m, p, t, alto, an, pa, r, lej(c, .02), mat, n)
ANCHO, Z0, Z1 = 4.75, -6.9, 10.6; BLA = np.ones(3)
PIE = ('#8b97a0', '#7d8a94', '#98a3a9', '#74818c', '#a3aaac'); MAG, LIM, CIA, NAR, AMA, TIN, BLN = '#ff2f8f', '#c8f02e', '#38d6ea', '#ff7a2a', '#ffc928', '#2a2433', '#f6f0e6'
GRAF = (MAG, LIM, CIA, NAR, BLN)

def terreno(m, n):
    """Losas grandes casi a ras, para que se vean encima las marcas de los ataques. Con rastros de ruedas y manchas viejas de pintura."""
    _suelo(m, n); r = np.random.default_rng(11); C = [lej(c, .04) for c in ('#59626b', '#525b65', '#626b73', '#4d5660', '#5c6469')]; dz = .86; k = 0
    for j in range(int((Z1 - Z0)/dz) + 1):
        z = Z0 + j*dz; x = -ANCHO - r.uniform(0, .8)
        while x < ANCHO:
            L = r.uniform(.80, 1.35); a, b = max(x, -ANCHO), min(x + L, ANCHO); x += L; k += 1
            if b - a < .15: continue
            c = C[int(r.integers(0, 5))]*(.94 + .12*r.random()); y = .0030; g = .012; P = np.array([V(a + g, y, z + g), V(a + g, y, z + dz - g), V(b - g, y, z + dz - g), V(b - g, y, z + g)]); m.loft([P, P*.6 + P.mean(0)*.4 + V(0, .0004, 0)], c, tapas=(False, True), jit=.03)
            if b - a > .5 and r.random() < .10: q = V(r.uniform(a + .2, b - .2), y + .0008, z + r.uniform(.2, dz - .2)); m.gema(q, Y, r.uniform(.05, .12), .0010, lej(GRAF[k % 5], .45)*.8, 'Pelo', n=9); [m.gema(q + V(r.uniform(-.2, .2), 0, r.uniform(-.2, .2)), Y, r.uniform(.012, .03), .0010, lej(GRAF[k % 5], .45)*.8, 'Pelo', n=6) for _ in range(4)]
    for s in (1, -1): [m.caja(V(s*(ANCHO + .10), .03, z), Z, X, Y, (.52, .10, .05), lej(PIE[int(z*3) % 5], .05)*.9, b=.2, jit=.05) for z in np.arange(Z0 + .5, Z1, 1.07)]
def vereda(m, n):
    """Afuera de las losas: tierra con pasto que se mete por donde puede."""
    _suelo(m, n); r = np.random.default_rng(5); C = [lej(c, .06) for c in ('#5f7f3c', '#74934a', '#4e6d34')]
    for k in range(150):
        s = 1 if k % 2 else -1; x = s*r.uniform(ANCHO + .3, ANCHO + 1.0); z = r.uniform(Z0 - 1, Z1 + 1)
        for q in range(4): m.mechon(V(x + r.uniform(-.05, .05), .0, z + r.uniform(-.05, .05)), uni(V(r.uniform(-.5, .5), 1, r.uniform(-.5, .5))), r.uniform(.07, .20), .022, .005, C[k % 3], C[(k + 1) % 3], arriba=Z)

def _trazo(m, P, w, c, z=0.0): m.tubo([V(x, y, z) for x, y in P], [w]*len(P), lej(c, .02), 'Pint', n=4, arriba=Z, jit=0)
def _gotas(m, r, xs, y, z, c, w=.012): [m.mechon(V(x, y, z), -Y, r.uniform(.10, .34), w, .006, lej(c, .02), lej(c, .02), arriba=Z, mat='Pint', perfil=((0, .8), (.8, .7), (.92, 1.4), (1, .2))) for x in xs]
def _circ(x, y, a, b=None, n=17, g0=0.0, g1=TAU): b = b or a; return [(x + math.cos(g)*a, y + math.sin(g)*b) for g in np.linspace(g0, g1, n)]
def firma_(m, r, v, zf):
    """Lo que pintó en cada paño del muro. Siempre alguna disculpa cerca."""
    T = lambda t, x, y, al, c, g=.0: escribe(m, lambda a, b: V(x + a*math.cos(g) - b*math.sin(g), y + a*math.sin(g) + b*math.cos(g), zf), t, al, al*.66, al*.92, al*.085, c)
    if v == 0:
        T('JA', -.55, 1.62, .95, MAG, .06); T('JA', .75, 1.30, .72, LIM, -.05); _gotas(m, r, (-1.1, -.8, -.45, -.2, .5, .9), 1.10, zf, MAG); T('PERDÓN', .55, .46, .17, BLN)
    elif v == 1:          # su cara: la misma que pinta en el piso
        [_trazo(m, _circ(s*.62, 1.62, .34), .035, LIM, zf) for s in (1, -1)]; [m.gema(V(s*.62, 1.62, zf), Z, .075, .02, lej(LIM, .02), 'Pint', n=10) for s in (1, -1)]; [_trazo(m, [(s*.22, 2.02), (s*1.0, 2.26)], .035, MAG, zf) for s in (1, -1)]; _trazo(m, [(-1.15, 1.10), (-.8, .62), (0, .48), (.8, .62), (1.15, 1.10)], .038, MAG, zf); _trazo(m, [(-1.05, 1.06)] + [(-1.05 + 2.1*(i + 1)/11, 1.02 if i % 2 else .72) for i in range(10)] + [(1.05, 1.06)], .026, BLN, zf); _gotas(m, r, (-.7, -.5, .55, .8), 1.28, zf, LIM)
    elif v == 2:
        T('NO', -.35, 1.45, 1.02, CIA, -.04); _gotas(m, r, (-.95, -.6, -.1, .3), .93, zf, CIA); _trazo(m, [(.70, 1.9), (1.35, 1.9)], .035, NAR, zf); _trazo(m, [(1.15, 2.10), (1.38, 1.90), (1.15, 1.70)], .035, NAR, zf); T('BUENO YA', .82, .55, .15, BLN, .05)
    elif v == 3:
        T('PELUSA', .0, 1.72, .46, LIM, .04); _gotas(m, r, (-1.0, -.4, .3, .9), 1.46, zf, LIM, .009); _trazo(m, _circ(0, .92, .24, .22), .026, MAG, zf); _trazo(m, [(-.02, .98), (.0, .86), (.12, .90)], .022, NAR, zf); [_trazo(m, [(-.16 + .10*i, 1.13), (-.20 + .13*i, 1.32)], .020, MAG, zf) for i in range(4)]; [m.gema(V(s*.09, .98, zf), Z, .025, .015, lej(TIN), 'Pint', n=7) for s in (1, -1)]
    elif v == 4:          # huesos y estrellas
        for x, y, g, c in ((-.8, 1.75, .5, BLN), (.7, 1.2, -.6, BLN)):
            a, b = V(math.cos(g), math.sin(g), 0)*.30, V(-math.sin(g), math.cos(g), 0)*.07; p = V(x, y, zf); m.tubo([p - a, p + a], [.045]*2, lej(c), 'Pint', n=5, arriba=Z, jit=0); [m.gema(p + s*a + q*b, Z, .075, .02, lej(c), 'Pint', n=9) for s in (1, -1) for q in (1, -1)]
        for x, y, R_, c in ((.62, 1.95, .24, MAG), (-.25, 1.18, .20, LIM), (-1.1, .95, .15, CIA), (1.2, 1.75, .13, NAR)): _trazo(m, [(x + math.sin(TAU*i*2/5)*R_, y + math.cos(TAU*i*2/5)*R_) for i in range(6)], .020, c, zf)
        T('LO SIENTO', -.05, .48, .15, BLN)
def muro(m, n, r, v=0, liso=False):
    """Un paño de la muralla: bloques, almenas, enredadera y la firma de turno."""
    _suelo(m, n); W_, H = 1.72, 2.62; pi = [lej(c, .06) for c in PIE]; zf = .245
    m.caja(V(0, H/2, 0), X, Y, Z, (W_, H/2, .20), lej('#59646f', .06), b=.02); hb = H/8
    for j in range(8):
        nn = 5 if j % 2 else 4; w_ = 2*W_/nn; x0 = -W_ - (w_/2 if j % 2 else 0)
        for i in range(nn + j % 2):
            a, b = max(-W_, x0 + w_*i), min(W_, x0 + w_*(i + 1))
            if b - a < .1: continue
            c = V((a + b)/2, hb*(j + .5), 0); d = r.uniform(-.008, .008); m.loft([biselada(c + Z*z, X, Y, (b - a)/2*k - .010, hb/2*k - .010, .2) for z, k in ((.19, 1), (.225 + d, 1), (.240 + d, .95))], pi[int(r.integers(0, 5))]*(.95 + .1*r.random()), tapas=(False, True), jit=.05)
    m.caja(V(0, H + .05, 0), X, Y, Z, (W_ + .02, .06, .30), pi[1], b=.2, jit=.04)
    for i in range(3): x = -1.15 + 1.15*i; m.caja(V(x, H + .36, 0), X, Y, Z, (.34, .26, .24), pi[i], b=.12, jit=.05); m.caja(V(x, H + .64, 0), X, Y, Z, (.38, .04, .28), pi[4], b=.2, jit=.04)
    firma_(m, r, v, zf + .008) if not liso else None; C = [lej(c, .06) for c in ('#4f7a3c', '#6a9448', '#3f6632')]; s = 1 if v % 2 else -1
    for k in range(26): t = r.random(); p = V(s*(W_ - .08 - .42*r.random()*(1 - t)), H - 1.7*t*(.6 + .4*r.random()), zf + .02); m.mechon(p, uni(V(r.uniform(-.7, .7), -1, .35)), r.uniform(.09, .16), .055, .010, C[k % 3], C[(k + 1) % 3], arriba=Z)
def torreon(m, n, r):
    """Las torres de la ciudadela, al fondo, con su techo y su banderín."""
    _suelo(m, n); pi = [lej(c, .26) for c in PIE]; te = [lej(c, .26) for c in ('#c2553f', '#b04a3a', '#cc654a')]; H = 4.4
    for j in range(11): y = H*j/11; m.loft([ovalo(V(0, y + h, 0), X, Z, w, w, n=14, p=2, fase=.22*(j % 2)) for h, w in ((.01, .98), (H/11 - .01, .98))], lambda u, k, c, nn, j=j: pi[(k*3 + j*5) % 5], tapas=(False, False), jit=.05)
    m.loft([ovalo(V(0, h, 0), X, Z, w, w, n=14, p=2) for h, w in ((H, .98), (H + .12, 1.16), (H + .42, 1.16), (H + .42, 1.02))], pi[1], tapas=(False, True), jit=.05); [m.caja(V(math.cos(g)*1.08, H + .56, math.sin(g)*1.08), uni(V(-math.sin(g), 0, math.cos(g))), Y, uni(V(math.cos(g), 0, math.sin(g))), (.17, .16, .08), pi[2], b=.1) for g in np.linspace(0, TAU, 9)[:-1]]
    m.loft([ovalo(V(0, h, 0), X, Z, w, w, n=14, p=2) for h, w in ((H + .42, 1.0), (H + 1.2, .66), (H + 2.3, .04))], lambda u, k, c, nn: te[k % 3], jit=.05); m.tubo([V(0, H + 2.2, 0), V(0, H + 3.0, 0)], [.03, .02], lej('#5c4738', .2), n=5); m.mechon(V(0, H + 2.85, 0), X, .75, .17, .012, lej('#d9443c', .15), lej('#ffb347', .15), arriba=Y, dobla=(0, -.12, .15), perfil=((0, 1), (.5, .7), (1, .05)))
    for g, y in ((.4, 2.9), (2.2, 1.9), (4.0, 3.2), (5.4, 2.2)): p = V(math.cos(g)*.985, y, math.sin(g)*.985); e = uni(V(math.cos(g), 0, math.sin(g))); m.loft([ovalo(p + e*h, np.cross(Y, e), Y, .13, .26, n=9, p=2.4) for h in (-.02, .03)], lej('#2f3a4a', .2), jit=.02)

def rampa(m, n, r):
    """Su rampa: tablas curvas sobre cajones. El letrero dice que no se puede rodar."""
    _suelo(m, n); W_ = 1.25; ta = [lej(c) for c in ('#b98a56', '#a87a4a', '#c79a66')]; os_ = lej('#6b4c35'); N = 9; pt = lambda u: V(0, 1.10*(1 - math.cos(u*1.25))/(1 - math.cos(1.25)), .95 - 1.65*math.sin(u*1.25)/math.sin(1.25))
    for i in range(N): a, b = pt(i/N), pt((i + 1)/N); e = uni(b - a); nn = uni(np.cross(X, e)); nn = nn if nn[1] > 0 else -nn; m.caja((a + b)/2 + nn*.02, X, e, nn, (W_, np.linalg.norm(b - a)/2 - .004, .020), ta[i % 3], b=.1, jit=.05)
    for s in (1, -1): [m.caja(V(s*W_*.93, pt(u)[1]/2, pt(u)[2]), X, Y, Z, (.05, max(.02, pt(u)[1]/2 - .01), .05), os_, b=.1) for u in (.45, .72, .98)]; m.tubo([V(s*W_*.93, .06, .4), V(s*W_*.93, .10, -.70)], [.04]*2, os_, n=5)
    m.caja(V(0, 1.12, -.86), X, Z, Y, (W_ + .03, .16, .028), ta[0], b=.1); m.tubo([V(-W_, 1.14, -.69), V(W_, 1.14, -.69)], [.028]*2, lej('#cdd6dc', .02), n=7); [m.gema(V(-.7 + .5*i, .003 + pt(.18)[1] + .025, pt(.18)[2]), Y, .07, .002, lej(GRAF[i], .1), 'Pint', n=8) for i in range(4)]
    c = V(.0, 1.52, -.90); m.tubo([V(0, 1.1, -.92), V(0, 1.6, -.92)], [.024]*2, os_, n=5); m.caja(c, X, Y, Z, (.40, .20, .014), lej(BLN, .02), b=.1); escribe(m, lambda a, b: c + V(a, b + .07, .018), 'NO SE', .11, .075, .105, .010, '#c8283a'); escribe(m, lambda a, b: c + V(a, b - .08, .018), 'RUEDA', .11, .075, .105, .010, '#c8283a')
def senales(m, n, r):
    """Las señales que se llevó, en un barril, con su nota."""
    _suelo(m, n); ma, me = [lej(c) for c in ('#8a5f3c', '#7a5234')], lej('#8d98a2'); m.loft([ovalo(V(0, h, 0), X, Z, w, w, n=14, p=2) for h, w in ((0, .27), (.12, .32), (.36, .345), (.60, .32), (.72, .28), (.72, .24), (.60, .02))], lambda u, k, c, nn: ma[k % 2], jit=.05); [m.loft([ovalo(V(0, h + d, 0), X, Z, w, w, n=14, p=2) for d in (-.025, .025)], me, tapas=(False, False), jit=.02) for h, w in ((.14, .340), (.58, .336))]
    def palo(x, z, lx, lz, H): a, b = V(x, .3, z), V(x + lx, H, z + lz); m.tubo([a, b], [.022]*2, me, n=6); return b
    b = palo(-.10, .02, -.42, .05, 1.62); P = lambda R_, h: [np.array([b + V(math.cos(g)*R_, math.sin(g)*R_, h) for g in (TAU*(i + .5)/8 for i in range(8))])]; m.loft(P(.27, .02) + P(.27, .04), lej('#d8323a', .02), jit=.02); m.loft(P(.245, .041) + P(.245, .043), lej(BLN, .02), jit=.01); m.loft(P(.222, .044) + P(.222, .046), lej('#d8323a', .02), jit=.02); escribe(m, lambda x, y: b + V(x, y, .050), 'ALTO', .13, .082, .112, .012, BLN)
    c = palo(.10, .0, .38, -.06, 1.98); u, w = uni(V(1, 1, 0)), uni(V(-1, 1, 0)); m.caja(c + Z*.03, u, w, Z, (.24, .24, .012), lej(AMA, .02), b=.12); m.caja(c + Z*.043, u, w, Z, (.215, .215, .002), lej(TIN), b=.12); m.caja(c + Z*.046, u, w, Z, (.200, .200, .002), lej(AMA, .02), b=.12); m.tubo([c + V(-.06, -.12, .052), c + V(-.06, .0, .052), c + V(.05, .04, .052), c + V(.05, .10, .052)], [.017]*4, lej(TIN), 'Pint', n=4, arriba=Z); m.mechon(c + V(.05, .08, .052), Y, .09, .050, .006, lej(TIN), lej(TIN), arriba=Z, mat='Pint', perfil=((0, 1), (1, .05)))
    d = palo(.02, -.08, .02, -.10, 1.38); m.loft([np.array([d + V(x, y, h) for x, y in ((-.24, .16), (.24, .16), (0, -.24))]) for h in (.02, .04)], lej('#d8323a', .02), jit=.02); m.loft([np.array([d + V(x, y, h) for x, y in ((-.165, .115), (.165, .115), (0, -.15))]) for h in (.041, .044)], lej(BLN, .02), jit=.02)
    q = V(0, .36, .352); m.caja(q, X, Y, Z, (.21, .13, .006), lej(BLN, .02), b=.1); escribe(m, lambda a, b_: q + V(a, b_ + .045, .010), 'VUELVEN', .060, .040, .055, .0058, TIN); escribe(m, lambda a, b_: q + V(a, b_ - .045, .010), 'EL LUNES', .055, .036, .049, .0054, MAG)
def tambor(m, n, r):
    """Un tambor de lata con fuego, para las noches frías."""
    _suelo(m, n); C = [lej(c) for c in ('#4f6f86', '#456278', '#5b7c93')]; m.loft([ovalo(V(0, h, 0), X, Z, w, w, n=16, p=2) for h, w in ((0, .30), (.02, .315), (.28, .315), (.30, .33), (.32, .315), (.56, .315), (.58, .33), (.60, .315), (.86, .315), (.88, .325), (.88, .27), (.70, .02))], lambda u, k, c, nn: C[k % 3] if nn[1] < .6 and c[1] < .87 else lej('#231d2a'), jit=.05); [m.gema(V(math.cos(g)*.316, y, math.sin(g)*.316), V(math.cos(g), 0, math.sin(g)), .035, .012, lej('#ffb03a', 0), 'Luz1', n=7) for g, y in ((.6, .20), (1.2, .22), (1.9, .18), (2.5, .22), (4.2, .2), (5.0, .22))]
    for i in range(4): g = 1.0 + 1.6*i; m.tubo([V(math.cos(g)*.10, .70, math.sin(g)*.10), V(math.cos(g)*.24, 1.02, math.sin(g)*.24)], [.035, .030], lej('#5c4030'), n=6)
    for i in range(9): g = TAU*i/9; d = .15 if i % 2 else .05; m.mechon(V(math.cos(g)*d, .80, math.sin(g)*d), uni(V(math.cos(g)*.18, 1, math.sin(g)*.18)), .52 if i % 2 else .74, .12, .05, BLA, BLA, arriba=V(math.cos(g), .1, math.sin(g)), mat=('Luz1', 'Luz3')[i % 2], dobla=(.05*math.sin(i*2), 0, .04*math.cos(i*3)), perfil=((0, .6), (.25, 1), (.6, .6), (1, .02)), jit=0)
    escribe(m, lambda x, y: V(math.sin(x/.33)*.330, .44 + y, math.cos(x/.33)*.330), 'NO', .20, .13, .19, .018, MAG)
def sillon(m, n, r):
    """Su trono: un sillón que alguien iba a botar. Parches, un resorte suelto y un cojín con forma de hueso."""
    _suelo(m, n); t0, t1, pa = lej('#7a3f8c'), lej('#6a3380'), lej('#c9a24a'); W_ = .66
    m.caja(V(0, .24, 0), X, Y, Z, (W_, .14, .36), t1, b=.25, jit=.04); m.caja(V(0, .72, -.30), X, uni(V(0, 1, -.15)), uni(V(0, .15, 1)), (W_, .42, .12), t0, b=.35, jit=.04); [m.caja(V(s*(W_ + .05), .42, .02), X, Y, Z, (.13, .30, .38), t0, b=.4, jit=.04) for s in (1, -1)]; [m.caja(V(s*.31, .44, .05), X, Y, Z, (.295, .085, .33), lej('#8d4fa0'), b=.4, jit=.04) for s in (1, -1)]; [m.caja(V(s*.55, .05, z), X, Y, Z, (.05, .05, .05), lej('#4a3324'), b=.2) for s in (1, -1) for z in (.28, -.28)]
    for x, y, w, h, c in ((-.34, .84, .13, .11, LIM), (.30, .62, .10, .13, NAR)): p = V(x, y, -.165 - (y - .72)*.15); m.caja(p, X, Y, Z, (w, h, .010), lej(c), b=.1); [m.tubo([p + V(-w*.9 + 1.8*w*i/4, s*h*.8, .012), p + V(-w*.9 + 1.8*w*i/4, s*h*1.15, .010)], [.005]*2, lej(TIN), n=4) for i in range(5) for s in (1, -1)]
    q = V(.36, .53, .18); m.tubo([q + V(math.cos(i*.9)*.045, i*.0135, math.sin(i*.9)*.045) for i in range(18)], [.007]*18, lej('#cdd6dc', .02), n=4); c = V(-.34, .60, .0); m.tubo([c - X*.15, c + X*.15], [.055]*2, lej(BLN), n=8); [m.gema(c + V(s*.17, d*.05, 0), Z, .075, .055, lej(BLN), 'Pelo', n=9) for s in (1, -1) for d in (1, -1)]
def cordel(m, n, r):
    """Zapatillas y calcetas colgando de un cordel, entre dos postes con faroles."""
    _suelo(m, n); A = 1.45; pa = lej('#4a5560'); [m.tubo([V(s*A, 0, 0), V(s*A, 2.35, 0)], [.050, .040], pa, n=8, jit=.03) for s in (1, -1)]; [m.loft([ovalo(V(s*A, h, 0), X, Z, w, w, n=8, p=2) for h, w in ((2.33, .06), (2.38, .13), (2.66, .15), (2.68, .17), (2.80, .03))], pa, jit=.03) for s in (1, -1)]; [m.loft([ovalo(V(s*A, h, 0), X, Z, w, w, n=8, p=2) for h, w in ((2.41, .137), (2.62, .155))], BLA, 'Luz3', tapas=(False, False), jit=0) for s in (1, -1)]
    L = lambda x: V(x, 2.18 - .26*(1 - (x/A)**2), 0); m.tubo([L(x) for x in np.linspace(-A, A, 15)], [.009]*15, lej('#e8dcc0'), n=4)
    def zapa(p, c, g): e = V(math.cos(g), 0, math.sin(g)); w = uni(np.cross(Y, e)); m.loft([ovalo(p + e*x + Y*y, w, Y, a, b, n=8, p=2.4) for x, y, a, b in ((-.07, .0, .036, .05), (.0, -.005, .042, .055), (.08, -.02, .044, .036), (.13, -.03, .025, .018))], lej(c), jit=.03); m.caja(p + e*.03 - Y*.055, e, w, Y, (.105, .046, .012), lej(BLN), b=.3); m.loft([ovalo(p + V(0, y, 0) - e*.045, e, w, .042, .036, n=8, p=2.3) for y in (.02, .11)], lej(c)*.92, tapas=(False, True), jit=.03)
    for k, (x, c, d) in enumerate(((-1.0, MAG, .26), (-.86, LIM, .34), (.10, CIA, .30), (.24, NAR, .22), (.95, '#8d4fa0', .30))): zapa(L(x) - Y*d, c, .4 + 1.3*k); m.tubo([L(x), L(x) - Y*(d - .11)], [.005]*2, lej(BLN), n=4)
    for x, c1, c2 in ((-.42, MAG, TIN), (.62, LIM, TIN)):
        for i in range(6): p = L(x) - Y*(.03 + .05*i); m.loft([ovalo(p - Y*h, X, Z, .045, .016, n=8, p=2.4) for h in (0, .05)], lej((c1, c2)[i % 2]), tapas=(i == 0, False), jit=.02)
        p = L(x) - Y*.35; m.loft([ovalo(p + V(e, h, 0), Y, Z, .034, .018, n=8, p=2.4) for e, h in ((-.045, .02), (.03, .0), (.09, -.008))], lej(c1), jit=.02)
def estandarte(m, n, r):
    """El estandarte de la ciudadela. Alguien le pintó bigotes al león."""
    _suelo(m, n); pa = lej('#5c4738'); ro, or_, de = lej('#2f5f9c'), lej('#e8b23a'), lej('#274f86'); m.tubo([V(0, 0, 0), V(0, 2.9, 0)], [.055, .040], pa, n=8, jit=.04); m.tubo([V(-.62, 2.66, .05), V(.62, 2.66, .05)], [.030]*2, pa, n=6); m.gema(V(0, 2.98, 0), Y, .08, .10, or_, 'Pelo', n=8); W_ = .54; on = lambda x: .08 + .03*math.sin(x*6)
    for i in range(10): a, b = -W_ + 2*W_*i/10, -W_ + 2*W_*(i + 1)/10; lo = 1.30 + .22*abs((a + b)/2)/W_; p, q = V(a, 0, on(a)), V(b, 0, on(b)); e = uni(q - p); m.caja((p + q)/2 + Y*(2.62 + lo)/2, e, Y, np.cross(e, Y), (np.linalg.norm(q - p)/2 + .003, (2.62 - lo)/2, .010), ro if 0 < i < 9 else or_, b=.05, jit=.03)
    c = V(0, 2.06, .125); [m.mechon(c + V(math.cos(g)*.17, math.sin(g)*.17, 0), V(math.cos(g), math.sin(g), 0), .16, .075, .012, lej('#c8742a'), lej('#e8963a'), arriba=Z) for g in np.linspace(0, TAU, 15)[:-1]]; m.gema(c + Z*.004, Z, .21, .02, or_, 'Pelo', n=14); [m.gema(c + V(s*.085, .055, .024), Z, .026, .010, lej(TIN), 'Pelo', n=7) for s in (1, -1)]; m.mechon(c + V(0, -.005, .024), -Y, .055, .045, .010, lej(TIN), lej(TIN), arriba=Z, perfil=((0, 1), (1, .1)))
    for s in (1, -1): _P = [c + V(s*x, y, .034) for x, y in ((.01, -.085), (.09, -.070), (.16, -.095), (.215, -.055), (.205, -.005), (.165, -.010))]; m.tubo(_P, [.016, .020, .018, .014, .011, .007], lej(MAG, .02), 'Pint', n=5, arriba=Z, jit=0)
def cajones(m, n, r):
    """Cajones de latas vacías, listos para reciclar, y un charco de cada color."""
    _suelo(m, n); ta, t2 = lej('#b98a56'), lej('#8f673f')
    def cajon(c, w, h, d): [m.caja(c + V(0, h*(.17 + .33*i)*2, s*d), X, Y, Z, (w, h*.145, .014), (ta, t2)[i % 2], b=.15, jit=.04) for i in range(3) for s in (1, -1)]; [m.caja(c + V(s*w, h*(.17 + .33*i)*2, 0), Z, Y, X, (d, h*.145, .014), (t2, ta)[i % 2], b=.15, jit=.04) for i in range(3) for s in (1, -1)]; [m.caja(c + V(sx*w*.96, h, sz*d*.96), X, Y, Z, (.028, h, .028), t2, b=.2) for sx in (1, -1) for sz in (1, -1)]
    def lata(p, c, e=Y): u, w = marco(uni(e), X if abs(e[1]) > .5 else Y); e = uni(e); m.loft([ovalo(p + e*h, u, w, q, q, n=10, p=2) for h, q in ((-.10, .034), (-.095, .040), (.07, .040), (.085, .026), (.09, .026))], lambda uu, k, cc, nn: lej(c, .02) if .1 < uu < .7 else lej('#d5dde2', .02), jit=.02)
    cajon(V(0, 0, 0), .42, .24, .28); cajon(V(-.10, .50, .02), .34, .19, .24)
    for i in range(12): lata(V(-.36 + .105*(i % 6), .93 + .02*(i % 3), -.10 + .20*(i//6)), GRAF[i % 5], V(.12*math.sin(i*2), 1, .12*math.cos(i)))
    for i in range(6): lata(V(.24 + .03*i, .53 + .01*(i % 2), -.18 + .07*i), GRAF[(i + 2) % 5], V(1, .1, .3*math.sin(i)))
    lata(V(.62, .042, .22), MAG, V(1, 0, .5)); lata(V(-.62, .042, .30), CIA, V(.6, 0, -1)); lata(V(-.52, .10, .05), LIM)
    for x, z, c, R_ in ((.80, .30, MAG, .17), (-.78, .45, CIA, .14), (.35, .50, LIM, .11)): P = np.array([V(x + math.cos(g)*R_*(1 + .25*math.sin(g*3 + x*9)), .006, z + math.sin(g)*R_*(1 + .2*math.cos(g*2))) for g in np.linspace(0, TAU, 17)[:-1]]); m.loft([P, P*.8 + P.mean(0)*.2 + V(0, .004, 0)], lej(c, .02), 'Pint', tapas=(False, True), jit=.02)
    c = V(0, .24, .298); m.caja(c, X, Y, Z, (.25, .085, .006), lej(BLN, .02), b=.1); escribe(m, lambda a, b: c + V(a, b, .010), 'RECICLAR', .085, .046, .062, .0075, '#2f8a4a')
def baranda(m, n, r):
    """Un tubo bajo para deslizarse, con dos conos robados."""
    _suelo(m, n); me = lej('#c3ccd4', .02); m.tubo([V(-1.1, .36, 0), V(1.1, .36, 0)], [.030]*2, me, n=8); [m.tubo([V(s*.9, 0, 0), V(s*.9, .36, 0)], [.028]*2, me, n=7) for s in (1, -1)]; [m.caja(V(s*.9, .015, 0), X, Z, Y, (.10, .16, .015), me, b=.2) for s in (1, -1)]
    for x, z in ((-1.35, .15), (1.38, .1)): o = V(x, 0, z); m.caja(o + Y*.02, X, Z, Y, (.17, .17, .02), lej('#e2622a', .02), b=.2); m.loft([ovalo(o + Y*h, X, Z, w, w, n=12, p=2) for h, w in ((.04, .125), (.18, .092), (.18, .092), (.29, .066), (.29, .066), (.46, .025))], lambda u, k, c, nn: lej(BLN, .02) if .18 < c[1] < .29 else lej('#f0702c', .02), jit=.03)
def arbol(m, n, r):
    """Copas redondas que asoman detrás de los muros."""
    _suelo(m, n); t0 = lej('#6a4f3c', .25); C = [lej(c, .25) for c in ('#4f8a4a', '#62a052', '#3f7440')]; m.tubo([V(0, 0, 0), V(.08, 1.2, 0), V(-.03, 2.3, .03)], [.24, .17, .12], t0, n=8, jit=.07)
    for k in range(9): g, h = TAU*k/9, r.uniform(0, 1); q = V(math.cos(g)*.62*(1 - .5*h), 2.45 + .75*h, math.sin(g)*.62*(1 - .5*h)); s = r.uniform(.50, .70); m.loft([ovalo(q + Y*s*y, X, Z, s*w*1.15, s*w*1.15, n=8, p=2.3, fase=float(k)) for y, w in ((-.55, .35), (-.30, .88), (0, 1.0), (.34, .78), (.58, .28))], C[k % 3], jit=.09)

# (qué, x, z, giro en grados, tamaño)
_M = [('muro', 5.95, -5.6 + 3.42*i, -90, 1.0) for i in range(6)] + [('muro', -5.95, -5.6 + 3.42*i, 90, 1.0) for i in range(6)] + [('muro', -3.42 + 3.42*i, -7.55, 0, 1.0) for i in range(3)] + [('muro', 3.42 - 3.42*i, 13.4, 180, 1.0) for i in range(3)]
LUGARES = _M + [('rampa', 4.0, 1.6, -90, 1.0), ('senales', 2.85, 3.5, -100, 1.0), ('tambor', 2.8, -1.1, -90, 1.0), ('sillon', 3.5, 5.6, -100, 1.05), ('cordel', 3.7, -3.2, -82, 1.0), ('estandarte', 4.7, 3.9, -90, 1.0), ('cajones', 2.95, 7.6, -96, 1.0), ('baranda', 3.0, .25, 90, 1.0), ('estandarte', 4.7, -1.2, -90, 1.0),
           ('rampa', -4.0, 4.4, 90, 1.0), ('senales', -2.85, .4, 95, 1.0), ('tambor', -2.8, 2.6, 90, 1.0), ('sillon', -3.5, -1.4, 98, 1.05), ('cordel', -3.7, 7.6, 84, 1.0), ('estandarte', -4.7, 1.9, 90, 1.0), ('cajones', -2.95, -3.3, 92, 1.0), ('baranda', -3.0, 6.1, 90, 1.0), ('estandarte', -4.7, -3.0, 90, 1.0),
           ('estandarte', -1.9, -6.7, 0, 1.0), ('estandarte', 1.9, -6.7, 0, 1.0), ('tambor', -2.7, -5.4, 0, 1.0), ('sillon', .2, -6.2, 0, 1.1), ('cajones', 2.7, -5.6, -10, 1.0), ('senales', 1.7, 11.6, 180, 1.0), ('tambor', -1.6, 11.4, 180, 1.0), ('estandarte', 0, 12.4, 180, 1.0),
           ('torreon', 9.4, -9.0, 0, 1.2), ('torreon', -9.4, -8.6, 40, 1.25), ('torreon', 10.2, 7.0, 20, 1.3), ('torreon', -10.4, 9.0, 60, 1.2), ('torreon', 3.2, -13.5, 0, 1.35), ('torreon', -4.2, 19.0, 0, 1.35), ('torreon', 9.0, 17.5, 10, 1.25), ('torreon', -11.2, .8, 30, 1.15), ('torreon', 11.2, -1.4, 30, 1.1),
           ('arbol', 8.2, 2.6, 0, 1.2), ('arbol', 8.0, 11.2, 30, 1.3), ('arbol', -8.2, 4.8, 0, 1.25), ('arbol', -8.0, -4.2, 60, 1.3), ('arbol', -2.4, -11.0, 0, 1.2), ('arbol', 6.6, -10.6, 40, 1.2), ('arbol', 1.6, 17.0, 0, 1.3), ('arbol', -7.6, 14.6, 20, 1.3), ('arbol', 8.4, -4.8, 10, 1.2)]
ANCHOS = dict(muro=1.9, torreon=1.4, rampa=1.4, cordel=1.7, sillon=.9, senales=.7, tambor=.5, estandarte=.8, cajones=.8, baranda=1.3, arbol=1.6)
VARIA = dict(muro=5, arbol=3)
def _arma(a):
    q, v, f_ = a; m = Modelo('Campo', 5 + v); m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Pint', (.60, .60, .60), rug=.7); [m.material(f'Luz{i}', (.05, .05, .05), emis=tuple(rgb(c)), fuerza=1.05) for i, c in enumerate(('#ff5fb8', '#ff8a2a', '#4fe0c4', '#ffd55a'))]; r = np.random.default_rng(40 + v*7 + len(q)); f = globals()[q]
    f(*((m, 'A') if q in ('terreno', 'vereda') else (m, 'A', r, v) if q == 'muro' else (m, 'A', r)))
    if q not in ('terreno', 'vereda'): m.hornear_luz(sin_mats=('Pint', 'Luz0', 'Luz1', 'Luz2', 'Luz3'), dist=.35, dirs=60, minimo=.45, gama=.85, tinte=(.95, .96, 1.0))
    m.escribir(f'{f_}.{os.getpid()}'); os.replace(f'{f_}.{os.getpid()}', f_)
class Escenario:
    def __init__(s, carpeta=None):
        carpeta = carpeta or os.path.join(tempfile.gettempdir(), 'punk_campo'); os.makedirs(carpeta, exist_ok=True); s.P = []; hechos = {}; sello = int(os.path.getmtime(os.path.abspath(__file__))); faltan = {}; nq = {}
        for i, (q, x, z, g, e) in enumerate([('terreno', 0, 0, 0, 1), ('vereda', 0, 0, 0, 1)] + LUGARES):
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

def tarde(cam=0.0, clave=44.0, alto=46.0):
    """Tarde clara de fortaleza: sol dorado de costado, cielo turquesa y sombras azules. El magenta y el lima se ven de lejos."""
    return dict(clave=(dire(cam + clave, alto), hx('ffeccc')*1.98), relleno=(dire(cam - 50, 20), hx('a9cdf2')*.44), contraluz=(dire(cam + 190, 30), hx('ffd9a8')*.80), amb=(hx('bcd6ee')*.62, hx('8f959a')*.38), borde=hx('ffe6d0')*.24,
                cielo=(hx('f6e6c4')*.92, hx('b9dcdc')*.86, hx('6fb4cf')*.80, hx('3d80b4')*.78), lejos=hx('cfdcdc')*.90, sol=(dire(cam + 140, 22), np.array([1.0, .86, .62])*.75), nubes=.8, estrellas=0.0,
                piso=dict(piedra=hx('6f7f5c')*.62, junta=hx('6f7f5c')*.60, oro=hx('6f7f5c'), emblema=0.0, reflejo=.0, niebla=30.0, baldosa=1.1))
if __name__ == '__main__':
    import lamina_personaje as LP; LP.MONT = os.path.join(os.path.dirname(AQUI), 'juego/fuentes/Montserrat.ttf')
    from lamina_personaje import *
    import multiprocessing as mp
    c = Escenario(); st = Estudio(960, 540, ss=1, R=1024); CAM = [(-58, 6, 6.5, 0, .9, 1.2), (-24, 7, 7.5, 0, 1.2, .5), (0, 5, 6, 0, 1.2, 0), (64, 6, 7, 0, 1.0, 1.0), (130, 6, 6, 0, 1.0, 1.0), (-40, 16, 13, 0, 1.2, 2)]
    E_ = [(e, 'Idle_loop', .4) for e in [Escena(os.path.join(os.path.dirname(AQUI), 'arte3d/pruebas/punk/Hiena_punk.glb'))]]
    def una(k): g, al, d, *f = CAM[k]; cm = camara(giro=math.radians(g), altura=math.radians(al), distancia=d, foco=f); return Image.fromarray(st.dibujar([st.sobre_piso(st.triangulos(e, e.pose(q, t), **LUZ_JUEGO)) for e, q, t in E_] + c.tris(st, [(cm[0], f)], luz=LUZ_JUEGO), cm, fov=30, amb=tarde(g), centro=(f[0], .5, f[2]), radio=5.0, vineta=.16))
    with mp.get_context('fork').Pool(4) as p: I = p.map(una, range(len(CAM)), 1)
    o = Image.new('RGB', (1920, 540*3)); [o.paste(q, ((k % 2)*960, (k//2)*540)) for k, q in enumerate(I)]; o.save(sys.argv[1], quality=88)
