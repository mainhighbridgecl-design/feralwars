"""Lo que se pone el Labrador brujo, él y ella, por ranuras: casco, armadura, pantalones, zapatos y arma (el báculo). Se arma en reposo, sobre la piel de verdad.

El emblema de los dos es la luna atrapada en huesos: un perro brujo que entierra huesos y desentierra la luna. De ahí sale todo: los cuernos en medialuna, las costillas que la encierran y las velas de fuego verde.
  Él: capucha morada con la calavera de un lobo antiguo por visera y cuernos que forman la luna; manto a picos, costillas sobre el pecho y, en la espalda, un espinazo de hueso que baja hasta la cola y enjaula una luna verde.
  Ella: capucha ciruela con una medialuna y antenas de polilla; corsé de costillas, falda de picos magenta y, en vez de capa, las alas de una polilla luna con ojos que brillan.
Lo de siempre sigue: morado y negro (él), magenta (ella), las orejas caídas por fuera de la capucha, el colgante de luna y el báculo con la calavera de hueso.
"""
import math, random
from contextlib import contextmanager
import numpy as np
import mau_cuerpo as B, negro_ropa as T, esfinge as G, esfinge_ropa as R, esfinge2_ropa as R2, esfinge_cuerpo as C, esfinge_vivo as EV, angora2_ropa as A2
from prismas import *
from placas import linea, placa, superficie
from raton_ladron import bola, aro, disco
from escultura import malla, normales, pano, cordel
X, Y, Z, S = G.X, G.Y, G.Z, G.S
W1, t_, ac, met, cordon = T.W1, T.t_, T.ac, T.met, T.cordon
rad = math.radians; Sup, tela_en, recta, tn, lo, grad, ss_, falda_, petalo, rombo, de_capa, _alas_sup, _col, de_pierna, MED = A2.Sup, A2.tela_en, A2.recta, A2.tn, A2.lo, A2.grad, A2.ss_, A2.falda_, A2.petalo, A2.rombo, A2.de_capa, A2._alas_sup, A2._col, A2.de_pierna, A2.MED
_q = lambda *h: tuple(rgb(x) for x in h)
def tt(*n): return tuple(t_(q) for q in n)

# ------------------------------------------------------------------------------ colores
def paleta():
    if not S['ella']: return dict(M=_q('#cfa0ff', '#9a48dc', '#6b2ba8', '#43196e', '#210b3c'), T=_q('#c8ff9e', '#58e06a', '#1f8a4c', '#0d3f30'), L=_q('#8d6a58', '#5a3d3c', '#38242e', '#1d1220'), I=_q('#fffbee', '#f0e3c4', '#c4ab80', '#7b6242'), G=_q('#ffedb0', '#e6b04a', '#a86c28', '#573316'))
    return dict(M=_q('#ffb2ee', '#ea56c2', '#a82c92', '#671a62', '#350c36'), T=_q('#e2ffe0', '#9cf2bc', '#3fbf92', '#176255'), L=_q('#b77f88', '#7c4a5c', '#4d2a40', '#291427'), I=_q('#fffdf4', '#f8ebd6', '#d6bb9f', '#8e6c60'), G=_q('#ffe9c0', '#f0b46a', '#b87440', '#643526'))
@contextmanager
def tonos():
    with T.con_tonos(**paleta()): yield
NEGRO = _q('#4a3a6a', '#2a1f44', '#181129', '#0c0817')
def negro(): return NEGRO if not S['ella'] else _q('#6a3a62', '#401f42', '#28122c', '#150817')
def materiales(m):
    for n, r in (('TelaP', .85), ('TelaS', .72), ('Pluma', .8), ('Flor', .8), ('Madera', .6), ('Hueso', .55), ('Ala', .6)): m.material(n, (.56, .56, .56), rug=r)
    V_ = lambda n, b, e, f=1.0: m.material(n, b, emis=e, fuerza=f, rug=.25); v = (.16, 1.0, .20) if not S['ella'] else (.26, 1.0, .56)
    V_('VidV', (.02, .16, .05), v); V_('VidW', (.12, .18, .10), (.80, 1.0, .62), 1.05); V_('VidM', (.08, .03, .18), (.50, .20, 1.0) if not S['ella'] else (1.0, .22, .78)); V_('Gema', (.02, .16, .05), v)
    V_('LuzP', (.05, .14, .07), tuple(.78*x for x in v), .95); V_('LuzQ', (.10, .16, .08), (.72, 1.0, .58), .95); V_('LuzO', (.01, .06, .03), tuple(.30*x for x in v), .95); w_ = (.10, .92, .22) if not S['ella'] else (1.0, .22, .74); V_('LoboO', (.01, .02, .02), tuple(.17*x for x in w_), .95); V_('LoboP', (.03, .05, .04), tuple(.80*x for x in w_), .95); V_('Sombra', (.012, .006, .022), (.030, .012, .060) if not S['ella'] else (.055, .010, .050))
hu_ = lambda u, q, c, n: mz(t_('I3'), mz(t_('I2'), t_('I0'), ac(.30 + .62*n[1] + .22*n[2])), ac(.62 + .75*n[1] + .25*abs(n[2])))                        # el hueso: claro arriba, tostado abajo

# ------------------------------------------------------------------------------ las formas que se repiten: huesos, lunas, velas y picos de tela
def hueso(m, P, r, mat='Hueso', n=8, nudo=0.0, col=None, **k):
    """Un hueso por una línea de puntos. nudo: cuánto se abulta en las puntas."""
    K = len(P); rr = [r*(1 + nudo*(max(0, 1 - i/1.6) + max(0, 1 - (K - 1 - i)/1.6))) if np.isscalar(r) else r[i] for i in range(K)]; m.tubo([np.asarray(p, float) for p in P], rr, col or hu_, mat, n=n, jit=.03, **k)
def canilla(m, a, b, r):
    """El hueso de siempre, el de los perros: caña y dos perillas en cada punta."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); s, u = marco(d)[:2]; hueso(m, [mz(a, b, t) for t in (0, .12, .5, .88, 1)], [r*1.15, r*.86, r*.74, r*.86, r*1.15], n=7)
    for p, e in ((a, -1), (b, 1)):
        for g in (1, -1): bola(m, p + d*e*r*.35 + s*g*r*.78, r*1.02, hu_, 'Hueso', n=7)
def colmillo(m, p, d, L, r, dobla=None, gorro=False, col=None):
    """Un diente curvo; con gorro lleva su casquillo de oro viejo."""
    d = uni(d); dobla = V(0, 0, 0) if dobla is None else np.asarray(dobla, float); P = [p + d*L*t + dobla*L*t*t for t in np.linspace(0, 1, 7)]; m.tubo(P, [r*q for q in (.92, 1.0, .92, .76, .54, .30, .03)], col or (lambda u, k, c, n: mz(hu_(u, k, c, n), t_('I0'), .55*u)), 'Hueso', n=7, jit=.02)
    if gorro: a, b = marco(d)[:2]; m.loft([ovalo(p + d*h*r, a, b, r*k, r*k, n=9, p=2, fase=.5) for h, k in ((-.9, .5), (-.6, 1.12), (.5, 1.24), (.9, 1.02))], met, 'Metal', jit=.02)
def medialuna(m, c, n, u, R_, w, g, gira=0.0, abre=52, mat='Hueso', col=None, K=22):
    """Una medialuna con las puntas hacia u. R_: el radio; w: lo gordo de la panza; g: el grosor."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); u, s = u*math.cos(gira) + s*math.sin(gira), s*math.cos(gira) - u*math.sin(gira); se = []
    for i in range(K + 1):
        t = rad(abre + (360 - 2*abre)*i/K); o = u*math.cos(t) + s*math.sin(t); f = max(.03, math.sin(math.pi*i/K)**.85); r0 = R_ - w*f*.5 + w*.5*(1 - f)*.2; c_ = c + o*r0; se.append(np.array([c_ + o*w*.5*f, c_ + n*g*f, c_ - o*w*.5*f, c_ - n*g*f]))
    m.loft(se, col or (hu_ if mat in ('Hueso',) else met if mat == 'Metal' else W1), mat, jit=.02, jit_p=0)
def luna(m, c, n, u, r, mat='VidV'):
    """La luna que brilla, con sus cráteres."""
    n = uni(n); a, b = marco(n, u)[:2]; bola(m, c, r, W1, mat, n=14, filas=(-.97, -.84, -.58, -.22, .18, .56, .84, .97), jit=0, jit_p=0)
    for x, y, k in ((.34, .30, .24), (-.38, .06, .18), (.05, -.42, .20), (-.16, .52, .12), (.55, -.20, .12)): d = uni(n + a*x + b*y); e, f = marco(d)[:2]; m.loft([ovalo(c + d*r*h, e, f, r*k*q, r*k*q, n=9, p=2, fase=.5) for h, q in ((.93, 1.0), (1.0, .92), (1.0, .60), (.975, .52))], W1, 'VidW' if mat != 'VidW' else 'VidV', jit=0, jit_p=0)
def llama(m, p, u, h, mat=('LuzP', 'LuzQ')):
    """Una lengua de fuego: el color por fuera y el corazón claro."""
    u = uni(u); a, b = marco(u)[:2]
    for k, mt, L in ((1.0, mat[0], 1.0), (.56, mat[1], .62)): m.loft([ovalo(p + u*h*L*t + a*h*.10*math.sin(t*4.2)*t, a, b, h*.27*k*r, h*.27*k*r, n=7, p=2, fase=.5) for t, r in ((0, .35), (.14, .88), (.30, 1.0), (.50, .76), (.72, .42), (.90, .16), (1, .02))], W1, mt, jit=0, jit_p=0)
def vela(m, p, u, h, r, giro_=0.0):
    """Una vela derretida, con sus chorreaduras y su llama verde."""
    u = uni(u); a, b = marco(u, Z)[:2]; I0, I2 = (rgb('#fff6df'), rgb('#d9b98a')); co = lo(I2, I0, .5); az = random.Random(int(h*1e4) + int(giro_*10)); m.loft([ovalo(p + u*z, a, b, r*k, r*k, n=9, p=2, fase=.5) for z, k in ((-.02, 1.25), (.0, 1.22), (h*.16, 1.02), (h*.86, .92), (h, .98), (h*1.02, .66), (h*.95, .30))], co, 'Hueso', jit=.03)
    for i in range(6): t = giro_ + 2*math.pi*i/6; o = a*math.cos(t) + b*math.sin(t); L = h*az.uniform(.30, .92); m.tubo([p + u*(h*.99) + o*r*.80, p + u*(h - L*.35) + o*r*1.02, p + u*(h - L*.8) + o*r*1.06, p + u*(h - L) + o*r*1.08], [r*.20, r*.24, r*.30, r*.16], co, 'Hueso', n=5, jit=.02)
    m.tubo([p + u*h*.95, p + u*(h + r*.55)], [r*.12]*2, rgb('#2a1a20'), 'TelaS', n=4); llama(m, p + u*(h + r*.35), u, r*3.0)
def pico(m, L_, N_, w, cols, filo=None, g=.12, pf=((0, .80), (.30, .98), (.55, 1.0), (.74, .74), (.90, .34), (1, .02)), cana=0, mat='TelaS'): A2.pluma(m, L_, N_, w, cols, mat, g=g, cana=cana, pf=pf, filo=filo)
def cinta_hueso(m, P, r, paso=.05, col=None): cordel(m, P, r, list(col or (t_('L1'), t_('L3'))), 'TelaS', n=6, paso=1.5)
def craneo(m, c, f, u, k, luz='VidV', dientes=True, col=None, ojo=1.0):
    """La calavera de perro, de frente a f y con la coronilla hacia u. k: el largo. Las cuencas llevan el fuego adentro."""
    f = uni(f); u = uni(u - f*np.dot(u, f)); s = np.cross(u, f); c = np.asarray(c, float); q = lambda x, y, z: c + (s*x + u*y + f*z)*k; h2 = col or (lambda t, j, ce, n: mz(t_('I3'), mz(t_('I2'), t_('I0'), ac(.34 + .56*(n @ u) + .30*(n @ f))), ac(.70 + .85*(n @ u) + .35*(n @ f))))
    SE = ((-.52, .08, .08, .06), (-.47, .185, .150, .05), (-.34, .262, .215, .055), (-.16, .272, .222, .060), (-.02, .232, .196, .045), (.08, .176, .160, .015), (.19, .146, .128, -.015), (.32, .122, .104, -.040), (.43, .110, .086, -.050), (.50, .080, .058, -.055)); pol = lambda z, w, h, y, n=16: np.array([q(math.copysign(abs(math.cos(t))**.86, math.cos(t))*w, y + math.copysign(abs(math.sin(t))**.92, math.sin(t))*h*(1 if math.sin(t) > 0 else .80), z) for t in (2*math.pi*(i + .5)/n for i in range(n))])
    m.loft([pol(*z) for z in SE], h2, 'Hueso', jit=.025)
    hueso(m, [q(0, .27, -.42), q(0, .295, -.28), q(0, .265, -.10), q(0, .180, .06)], [.020*k, .034*k, .026*k, .010*k], n=6)                    # la cresta
    hueso(m, [q(0, .150, .10), q(0, .098, .24), q(0, .052, .40)], [.012*k, .024*k, .016*k], n=6)                                                 # el lomo de la nariz
    for e in (1, -1):
        d = uni(s*e*.60 + u*.10 + f*.80); a, b = marco(d, u)[:2]; o = q(e*.150, .060, .078); an = lambda z, r: ovalo(o + d*z*k, a, b, .098*k*r*ojo, .088*k*r*ojo, n=12, p=2.2, fase=.5)
        m.loft([an(-.05, 1.05), an(.020, 1.10), an(.026, .90)], h2, 'Hueso', (True, False), jit=.02); m.loft([an(.010, .98), an(.030, .90), an(.024, .40)], W1, 'Sombra', (False, True), jit=0, jit_p=0)
        if luz: m.gema(o + d*.024*k - u*.006*k, d, .050*k*ojo, .030*k, W1, luz, n=8); m.gema(o + d*.046*k - u*.006*k, d, .024*k*ojo, .018*k, W1, 'VidW', n=6)
        hueso(m, [q(e*.050, .150, .115), q(e*.120, .185, .080), q(e*.205, .165, .020), q(e*.262, .075, -.030), q(e*.272, -.020, -.030)], [.014*k, .030*k, .036*k, .028*k, .016*k], n=7)          # la ceja de hueso
        hueso(m, [q(e*.235, -.050, -.300), q(e*.312, -.075, -.170), q(e*.318, -.085, -.030), q(e*.250, -.085, .080), q(e*.130, -.075, .170)], [.022*k, .032*k, .034*k, .032*k, .020*k], n=7)       # el pómulo
        m.loft([ovalo(q(e*.036, -.022, z), s, u, .030*k*r, .036*k*r, n=8, p=2, fase=.5) for z, r in ((.478, 1.0), (.512, .92), (.514, .4))], W1, 'Sombra', jit=0, jit_p=0)
        if dientes:
            colmillo(m, q(e*.088, -.098, .418), uni(-u + f*.12 + s*e*.05), .175*k, .030*k, f*.12 - s*e*.04); colmillo(m, q(e*.026, -.098, .492), uni(-u + f*.1), .070*k, .017*k); colmillo(m, q(e*.062, -.098, .470), uni(-u + f*.1), .085*k, .019*k)
            for i in range(5): z = .335 - .072*i; colmillo(m, q(e*(.104 + .016*i), -.098 - .004*i, z), -u, (.066 + .012*(i % 2) + .010*(i == 3))*k, .024*k)
    for P in (((.05, .285, -.20), (.10, .262, -.14), (.085, .250, -.06), (.135, .222, -.02)), ((-.12, .240, -.30), (-.07, .272, -.26), (-.10, .255, -.18))): m.trazo([(q(x, y + .004, z), uni(q(x, y, z) - q(0, 0, z))) for x, y, z in P], .010*k, .004*k, t_('I3'), 'Hueso')
    return q
RUNAS = (((0, 1), (0, -1)), ((0, .9), (.55, .35), (0, -.1)), ((-.5, -.6), (0, .1), (.5, -.6))), (((-.45, 1), (-.45, -1)), ((-.45, .2), (.5, 1)), ((-.45, .2), (.5, -.9))), (((0, 1), (0, -1)), ((-.55, .45), (0, 1), (.55, .45)), ((-.4, -.3), (.4, -.3))), (((-.5, 1), (.5, 0), (-.5, -1)), ((.5, 1), (.5, -1))), (((0, -1), (0, 1)), ((-.55, .2), (.55, -.2)), ((-.55, -.35), (.55, -.75)))
def runa(m, p, n, u, k, i, mat='LuzP'):
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n)
    for t in RUNAS[i % 5]: m.tubo([p + (s*x*.62 + u*y)*k + n*.004 for x, y in t], [k*.105]*len(t), W1, mat, n=4, jit=0, jit_p=0)
def frasco(m, p, k, mat='VidV'):
    """Un frasquito de pócima, colgado del cuello."""
    m.tubo([p + Y*.012, p - Y*.030*k], [.0045]*2, met, 'Metal', n=4); c = p - Y*.105*k; o = lambda h, r: ovalo(c + Y*h*k, X, Z, r*k, r*k, n=10, p=2, fase=.5); m.loft([o(.082, .016), o(.078, .021), o(.058, .019)], lo(t_('L2'), t_('L0')), 'Madera', jit=.02); m.loft([o(.060, .024), o(.050, .026), o(.044, .018)], met, 'Metal', jit=.02); m.loft([o(.046, .016), o(.024, .040), (o(-.004, .050)), o(-.034, .040), o(-.048, .016)], W1, mat, jit=0, jit_p=0)
    for i in range(4): t = 2*math.pi*(i + .5)/4; d = X*math.cos(t) + Z*math.sin(t); hueso(m, [c + Y*.046*k + d*.018*k, c + Y*.016*k + d*.050*k, c - Y*.022*k + d*.052*k, c - Y*.052*k + d*.014*k], [.006*k, .008*k, .008*k, .005*k], n=5)

# ------------------------------------------------------------------------------ PANTALONES: la falda de picos, el paño del medio, el cinturón y lo que cuelga
def pantalones(m, E):
    ella = S['ella']; f = falda_(); n0 = set(m.piezas); sale = lambda y: .010 + (.088 if not ella else .118)*(y/8)**1.30; M0, M1, M2, M3, M4, T0, T1, T2, T3, I0, I1, I2 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3', 'I0', 'I1', 'I2'); N0, N1, N2, N3 = negro()
    # la túnica de abajo: negra, plisada, con el ruedo roto en picos y runas que brillan
    m.pieza('TunicaA', (0, 0, 0), G.NOMBRE); np_ = 20 if not ella else 28; NX = np_*4 + 1; xs = np.linspace(0, 16, NX); pl = lambda x: math.cos(x/16*2*math.pi*np_); dq = lambda x, n: abs(((x/16*n) % 1)*2 - 1); y1 = lambda x: 8.62 - (.95*dq(x, 14 if not ella else 18)**1.1 + .25*math.sin(x*2.1)**2)*(1 if not ella else .62); k0 = lambda y, x: sale(y) + (.008 + .010*y/8)*pl(x)
    tela_en(m, f, xs, lambda i: np.linspace(0, y1(xs[i]), 15), k0, .010, lambda c, n, u, v: mz(N3, N0, ac(.40 + .32*n[1] + .10*abs(n[2]) + .22*pl(v*16))) if u < .93 else mz(T3, T2, .5), 'TelaP', dorso=lambda c, n, u, v: mz(N3, T3, u)); cordon(m, [f(y1(x)*.93, x, k0(y1(x)*.93, x) + .010)[0] for x in xs[::1]], .0060)
    nr = 14 if not ella else 18
    for i in range(nr):
        x = 16*(i + .5 + .0)/nr
        if abs(x - 8) > 1.4: y = 7.0 if not ella else 7.35; p, n = f(y, x, k0(y, x) + .014); runa(m, p, n, uni(f(y - .8, x)[0] - p), .036, i)
    # los picos: tres vueltas de paños rotos, cada uno con su ribete y un huesito en la punta
    capas = (((0, 7.75), ((.9, 1.15), (3.0, 1.15), (5.0, 1.10), (11.0, 1.10), (13.0, 1.15), (15.1, 1.15)), .026, (M4, M4, M3, M2, N3), .0), ((0, 6.45), ((-.1, 1.20), (1.95, 1.25), (4.05, 1.25), (6.05, 1.05), (9.95, 1.05), (11.95, 1.25), (14.05, 1.25), (16.1, 1.20)), .048, (M3, M2, M1, M1, M3), 1.0), ((0, 3.55), ((.85, 1.05), (2.75, 1.05), (4.65, 1.05), (6.45, .85), (9.55, .85), (11.35, 1.05), (13.25, 1.05), (15.15, 1.05)), .068, (N2, N1, N1, N2, M3), 1.0)) if not ella else (((0, 7.90), ((.8, 1.20), (2.8, 1.20), (4.8, 1.20), (11.2, 1.20), (13.2, 1.20), (15.2, 1.20)), .028, (M4, M3, M3, M2, M1), 0), ((0, 6.70), ((-.1, 1.30), (1.9, 1.30), (3.9, 1.30), (5.9, 1.15), (10.1, 1.15), (12.1, 1.30), (14.1, 1.30), (16.1, 1.30)), .052, (M3, M2, M1, rgb('#ff8fdc'), rgb('#ffd0f2')), 1.0), ((0, 3.70), ((.9, 1.15), (2.9, 1.15), (4.8, 1.10), (6.5, .85), (9.5, .85), (11.2, 1.10), (13.1, 1.15), (15.1, 1.15)), .078, (T3, T2, T1, T0, T0), 1.0))
    for c_, ((y0, yt), L, ka, co, charm) in enumerate(capas):
        for i, (xc, an) in enumerate(L):
            n_ = f'Picos{c_}_{i}'; m.pieza(n_, (0, 0, 0), G.NOMBRE); NU, NV = 15, 9; P, N = [], []; yt_ = yt + (.40*((i*7 + c_*3) % 3 - 1)*(1 if not ella else .5))
            for a in range(NU):
                t = a/(NU - 1); an_ = an*float(np.interp(t, *(((0, .40, .62, .80, .92, 1), (.70, .98, 1.0, .66, .30, .02)) if not ella else ((0, .3, .58, .80, .93, 1), (.62, .95, 1.0, .78, .40, .02))))); de = .42*math.sin(i*2.3 + c_)*t**2*(1 if not ella else .35); fi = []
                for b in range(NV): z = 2*b/(NV - 1) - 1; y = y0 + (yt_ - y0)*t; x = min(16, max(0, xc + de + z*an_)); fi.append(f(y, x, sale(y)*1.28 + ka + .030*t**2 + .016*(1 - z*z) - .008*z*(1 if xc < 8 else -1)))
                P.append([q[0] for q in fi]); N.append([q[1] for q in fi])
            P, N = np.array(P), np.array(N); pano(m, P, N, .013, lambda c, n, u, v: grad(co, u*1.02)*(.84 + .22*ac(.4 + .5*n[1] + .3*n[2]) + .07*math.cos(v*math.pi*6)), 'TelaS', dorso=lambda c, n, u, v: mz(T3, T2, u) if not ella else mz(M4, M3, u), borde=I2 if c_ else M3, jit=.03)
            if c_:
                bo = [P[a, 0] + N[a, 0]*.007 for a in range(NU)] + [P[a, -1] + N[a, -1]*.007 for a in range(NU - 2, -1, -1)]; cordon(m, bo, .0085 if c_ == 2 else .0095)
                b2 = [P[a, 1] + N[a, 1]*.012 for a in range(2, NU - 3)] + [P[a, -2] + N[a, -2]*.012 for a in range(NU - 4, 1, -1)]; m.tubo(b2, [.0038]*len(b2), W1, 'LuzP', n=4, jit=0) if c_ == 1 else None
            if charm:
                e = P[-1, NV//2]; 
                if c_ == 1: colmillo(m, e + Y*.012, -Y, .070, .0135, gorro=True)
                elif i % 2 == 0: bola(m, e - Y*.012, .0145, met, 'Metal', n=8)
            if c_ == 1:                                                                                                    # la luna bordada en cada pico
                a = int(NU*.60); p, n = P[a, NV//2] + N[a, NV//2]*.016, N[a, NV//2]; up = uni(P[a - 3, NV//2] - P[a + 1, NV//2]); medialuna(m, p, n, up, .034, .024, .007, mat='Hueso', K=12); m.gema(p + up*.006, n, .012, .008, W1, 'VidV', n=6)
    estola(m, f, sale)
    for n in [q for q in m.orden if q not in n0]: EV.de_falda(m, n)
    cinturon(m, E); colgantes(m, E); perneras(m, E)
def estola(m, f, sale):
    """El paño del medio: negro con ribete de hueso y, de arriba abajo, la luna que crece hasta quedar atrapada."""
    ella = S['ella']; m.pieza('EstolaA', (0, 0, 0), G.NOMBRE); M1, M2, M3, T1, T3, I0, I2 = tt('M1', 'M2', 'M3', 'T1', 'T3', 'I0', 'I2'); N0, N1, N2, N3 = negro(); an = 1.10 if not ella else .95; y1 = 6.36 if not ella else 6.03; xs = np.linspace(8 - an, 8 + an, 11); kk = lambda y, x: sale(y)*1.32 + .100 + .012*(1 - ((x - 8)/an)**2); y_ = lambda x: y1 + 1.15*(1 - abs((x - 8)/an))
    P, N = tela_en(m, f, xs, lambda i: np.linspace(0, y_(xs[i]), 18), kk, .014, lambda c, n, u, v: mz(M3, M1, ac(.42 + .4*n[1] + .2*n[2])) if min(v, 1 - v) < .14 else mz(N3, N1, ac(.42 + .4*n[1] + .2*n[2])), 'TelaP', dorso=lambda c, n, u, v: T3); K_, J = len(P), P.shape[1]
    for j in (0, J - 1): cordon(m, [P[i, j] + N[i, j]*.010 for i in range(K_)], .0115)
    for j in (1, J - 2): m.tubo([P[i, j] + N[i, j]*.016 for i in range(K_)], [.0044]*K_, W1, 'LuzP', n=4, jit=0)
    cordon(m, [P[-1, j] + N[-1, j]*.010 for j in range(J)], .0125); c_ = J//2; at = lambda i, k=.018: (P[i, c_] + N[i, c_]*k, N[i, c_], uni(P[max(0, i - 2), c_] - P[min(K_ - 1, i + 2), c_]))
    p, n, u = at(4, .036); medialuna(m, p + u*.022, n, u, .036, .018, .010, gira=1.2, abre=58, K=20)
    p, n, u = at(7, .036); medialuna(m, p - u*.012, n, u, .046, .036, .012, gira=1.2, abre=44, K=20)
    p, n, u = at(11, .030); k = 1.0 if not ella else .88; luna(m, p, n, u, .052*k); s = np.cross(u, n)                       # la luna llena, entre costillas
    for e in (1, -1):
        for j, (h, w) in enumerate(((.060, .080), (.022, .098), (-.018, .098), (-.056, .080))): hueso(m, [p + u*(h + .018)*k + s*e*.006*k + n*.052*k, p + u*(h + .010)*k + s*e*w*.62*k + n*.046*k, p + u*(h - .012)*k + s*e*w*k + n*.014*k, p + u*(h - .030)*k + s*e*w*.92*k - n*.008*k], [.0085*k, .0105*k, .0095*k, .006*k], n=6)
    hueso(m, [p + u*z*k + n*.056*k for z in (.105, .05, 0, -.05, -.095)], [.008*k, .012*k, .010*k, .012*k, .006*k], n=6)
    for i in (13, 14, 15): p, n, u = at(i); runa(m, p, n, u, .024, i)
    e = P[-1, c_] + N[-1, c_]*.004; canilla(m, e - Y*.020, e - Y*.105, .0135)
def cinturon(m, E):
    """Cinturón de cuero con vértebras alrededor y, de hebilla, la medialuna que muerde una piedra verde."""
    ella = S['ella']; m.pieza('FajaA', V(0, .90, 0), 'Cadera'); L0, L1, L2, L3, M1, M3, T1, T3 = tt('L0', 'L1', 'L2', 'L3', 'M1', 'M3', 'T1', 'T3'); N = 60; an = lambda y, k: [R2.cintura(E, g, y, k)[0] for g in np.linspace(0, 360, N, endpoint=False)]
    ys = [(.830, .070), (.838, .098), (.872, .108), (.916, .106), (.950, .096), (.960, .066)]; P = np.array([an(y, k) for y, k in ys]); malla(m, P, lambda c, n, u, v: mz(L3, L1, ac(.42 + .45*n[1] + .2*n[2])) if .25 < u < .75 else mz(M3, M1, ac(.42 + .45*n[1] + .2*n[2])), 'TelaS', cv=True, ref=lambda q: V(q[0], 0, q[2]), jit=.03)
    for y, k, r in ((.836, .092, .0115), (.956, .086, .0115)): h = an(y, k); cordon(m, h + h[:1], r)
    for g in range(28, 340, 22 if not ella else 26):                                                                      # las vértebras cosidas
        p, d = R2.cintura(E, g, .894, .112); s = uni(np.cross(Y, d)); m.loft([ovalo(p + d*z, s, Y, .030*k, .028*k, n=8, p=2.3, fase=.5) for z, k in ((-.006, 1.0), (.014, 1.0), (.024, .72))], hu_, 'Hueso', jit=.03); hueso(m, [p + Y*.046 + d*.004, p + d*.024, p - Y*.046 + d*.004], [.006, .013, .006], n=6); m.gema(p + d*.030, d, .009, .007, W1, 'VidV' if g % 44 < 22 else 'VidM', n=6)
    p, d = R2.cintura(E, 0, .895, .122); n = uni(Z + Y*.05); r = .105 if not ella else .088
    o = lambda k, h: ovalo(p + n*h, X, Y, r*k, r*k, n=20, p=2, fase=.5); m.loft([o(.96, -.03), o(1.0, .010), o(.90, .024), o(.80, .014)], met, 'Metal', (True, False), jit=.02); m.loft([o(.84, .006), o(.80, .014), o(.2, .018)], lo(L3, M3, .5), 'Flor', (False, True), jit=.02)
    medialuna(m, p + n*.034, n, Y, r*.98, r*.58, .026, abre=44); luna(m, p + n*.030 + Y*r*.16, n, Y, r*.40)
    for i in range(8): t = rad(-160 + 320*i/7 + 270 - 0); t = rad(130 + 280*i/7); d_ = X*math.cos(t + math.pi/2) + Y*math.sin(t + math.pi/2); colmillo(m, p + d_*r*.98 + n*.006, d_, r*.34, r*.10)
def colgantes(m, E):
    """Lo que un brujo lleva encima: dos frascos, un manojo de huesos y la bolsita del polvo de luna."""
    ella = S['ella']; s0 = -1 if not ella else 1; L1, L2, L3, M1, M3 = tt('L1', 'L2', 'L3', 'M1', 'M3')
    for n_, g, k, mt, h in (('Frasco0', 34, 1.0, 'VidV', 0), ('Frasco1', 52, .84, 'VidM', .035)): p, d = R2.cintura(E, s0*g, .850, .176 if g == 34 else .196); m.en(n_); m.piezas[n_].update(pivote=p.copy(), padre='Cadera'); m.tubo([p - d*.075 + Y*.050, p - d*.022 + Y*.046, p + Y*.012, p - Y*(h + .01)], [.0070]*4, met, 'Metal', n=5); frasco(m, p - Y*h, k, mt)
    p, d = R2.cintura(E, s0*72, .850, .165); m.en('Frasco2'); m.piezas['Frasco2'].update(pivote=p.copy(), padre='Cadera'); h = [p - Y*.030*i for i in range(5)]; cordel(m, h, .0090, [L1, L3], 'TelaS', n=5, paso=1.4); [colmillo(m, h[-1] + s*a*.016 + d*.004, uni(-Y + s*a*.32), .085, .0130) for s in (uni(np.cross(Y, d)),) for a in (1, 0, -1)]; bola(m, h[-1], .020, lo(M3, M1), 'TelaS', n=8)
    q, d = R2.cintura(E, -s0*46, .856, .172); s = uni(np.cross(Y, d)); m.pieza('SartaA', q.copy(), 'Cadera')                                          # el manojo de huesos
    m.tubo([q + Y*.01, q - Y*.045], [.0060]*2, met, 'Metal', n=5); aro(m, q - Y*.062, d, .022, .0055, t_('G0'), n=12, n2=5)
    for a, L, r in ((-.42, .150, .0125), (0.0, .185, .0145), (.40, .140, .0120)): e = uni(-Y + s*a); canilla(m, q - Y*.078 + s*a*.05 + d*.010*(a == 0), q - Y*.078 + s*a*.05 + d*.010*(a == 0) + e*L, r)
    cordel(m, [q - Y*.095 + (s*math.cos(t) + d*math.sin(t))*V(.040, 0, .040) for t in np.linspace(0, 2*math.pi, 12)], .0085, [M1, M3], 'TelaS', n=5, paso=1.4)
def perneras(m, E):
    """Los pantalones que van por debajo, metidos en la bota."""
    F = S['F2']; N0, N1, N2, N3 = negro(); N = 24
    for l, sg in (('D', 1), ('I', -1)):
        I_, R_, K_ = (E.pos[q + l] for q in ('Muslo', 'Canilla', 'Pie')); g = 'pierna' + l; m.pieza('Bombacho' + l, (0, 0, 0), G.NOMBRE); d1, d2 = uni(R_ - I_), uni(K_ - R_)
        an = lambda a, b, t, k, pl=0.0: (lambda q: q[0] + q[1]*(k + pl*np.cos(np.arange(N)*2*math.pi*8/N))[:, None])(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g))
        P = np.array([an(I_, R_, t, k, p) for t, k, p in ((.22, -.050, 0), (.48, -.040, .001), (.76, -.030, .003), (.96, -.026, .004))] + [an(R_, K_, t, k, p) for t, k, p in ((.14, -.022, .005), (.30, -.010, .006), (.44, .004, .005), (.54, .008, .002), (.64, .002, 0))])
        malla(m, P, lambda c, n, u, v: mz(N3, N0, ac(.42 + .30*n[1] + .22*n[2] + .20*math.cos(v*2*math.pi*8))), 'TelaP', cv=True, ref=lambda q: (lambda a, d: q - (a + d*((q - a) @ d)))(*((I_, d1) if (q - R_) @ uni(d1 + d2) < 0 else (R_, d2))), jit=.03); EV.blanda(m, 'Bombacho' + l, de_pierna(I_, R_, K_, l))

# ------------------------------------------------------------------------------ ZAPATOS
def zapatos(m, E):
    """Botas de cuero con garras de hueso en la punta, y la canillera hecha con el hueso de un lobo."""
    ella = S['ella']; F = S['F2']; N = 24; k = 1.0 if not ella else .95; L0, L1, L2, L3, M0, M1, M2, M3, I0, I2 = tt('L0', 'L1', 'L2', 'L3', 'M0', 'M1', 'M2', 'M3', 'I0', 'I2')
    for l, sg in (('D', 1), ('I', -1)):
        x = S['PLANTA'][0]*sg; g = 'pierna' + l; n_ = 'BabuchaP' + l; m.pieza(n_, m.piezas['Pie' + l]['pivote'].copy(), 'Pie' + l)
        se = [(-.165, .040, .040, .070), (-.150, .085, .080, .078), (-.110, .122, .120, .098), (-.040, .134, .150, .110), (.050, .138, .132, .098), (.140, .142, .102, .078), (.225, .134, .082, .068), (.290, .108, .066, .062), (.325, .070, .046, .060), (.340, .030, .024, .058)]
        P = [np.array([V(x + math.cos(t)*w*k, max(.004, y + math.sin(t)*h*(1 if math.sin(t) > 0 else .62)), z) for t in (2*math.pi*(i + .5)/18 for i in range(18))]) for z, w, h, y in se]
        a_, b_ = (L3, L1) if not ella else (M4_(), M2); m.loft(P, lambda u, q, c, n: mz(L3, L2, .75) if n[1] < -.55 else mz(a_, b_, ac(.40 + .46*n[1] + .22*n[2])), 'TelaS', jit=.03)
        for px, pz, r1, r2 in ((0, .035, .074, .062), (-.070, .150, .026, .032), (-.026, .190, .026, .034), (.026, .190, .026, .034), (.070, .150, .026, .032)): m.loft([ovalo(V(x + px*k, y_, pz), X, Z, r1*k*q, r2*k*q, n=12, p=2.2, fase=.5) for y_, q in ((.010, 1.0), (.0015, 1.0), (.0005, .82))], mz(M2, M1, .45), 'TelaS', jit=0, jit_p=0)          # la huella en la suela: se le ve cuando se sienta
        for i, dx in enumerate((-.082, -.028, .028, .082)): p = V(x + dx*k, .074 - .10*abs(dx), .312 - 1.6*dx*dx*2.2); colmillo(m, p, uni(V(dx*1.2, .10, 1)), .098, .0225, V(0, -.42, 0), gorro=True)          # las garras
        for z0, w, h, y in ((.050, .142, .136, .098), (.150, .145, .104, .078)): m.tubo([V(x + math.cos(t)*w*k, y + math.sin(t)*h, z0 + .02*math.sin(t)) for t in np.linspace(-.12*math.pi, 1.12*math.pi, 15)], [.0145]*15, lo(M3, M1), 'TelaS', n=6, jit=.02); p = V(x, y + h + .012, z0 + .02); m.loft([ovalo(p + Y*z, X, Z, .026*q, .022*q, n=8, p=2.2, fase=.5) for z, q in ((-.012, 1), (.008, 1), (.014, .7))], met, 'Metal', jit=.02)
        cordon(m, [V(x + e*w*k*1.02, .030, z) for e, L in ((1, se[1:-1]), (-1, se[1:-1][::-1])) for z, w, _, _ in L] + [V(x + se[1][1]*k*1.02, .030, se[1][0])], .0105)
        zg = float(m.piezas['Garra' + l]['pivote'][2]); m.piezas[n_]['padre'] = G.NOMBRE; m.blandas[n_] = lambda Q_, l=l, zg=zg: (['Pie' + l, 'Garra' + l], (lambda w: np.stack([1 - w, w], 1))(np.clip((np.asarray(Q_)[:, 2] - zg + .055)/.11, 0, 1)**2*(3 - 2*np.clip((np.asarray(Q_)[:, 2] - zg + .055)/.11, 0, 1))))
        a, b = E.pos['Canilla' + l], E.pos['Pie' + l]; q_ = lambda t, o: (lambda z: z[0] + z[1]*o)(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g)); n2 = 'TobilleraA' + l; m.pieza(n2, (0, 0, 0), G.NOMBRE); re = lambda q: q - (a + (b - a)*((q - a) @ (b - a))/((b - a) @ (b - a))); P = np.array([q_(.40, .014), q_(.42, .046), q_(.52, .044), (q_(.68, .042)), q_(.84, .046), q_(.97, .054), q_(.99, .030)])
        malla(m, P, lambda c, n, u, v: mz(a_, b_, ac(.42 + .44*n[1] + .24*n[2] + .10*math.cos(u*24))), 'TelaS', cv=True, ref=re, jit=.03); h = list(q_(.42, .050)); cordon(m, h + h[:1], .0115)
        d0 = uni(b - a); fr = lambda t, o, an_: (lambda z: z[0][0] + z[1][0]*o)(B.en_hueso(F, a, b, np.array([t]), np.array([an_]), g)); ang = [i for i in range(0, 360, 10)]; a0 = max(ang, key=lambda q: float((fr(.6, .1, q) - (a + (b - a)*.6)) @ Z))                     # el lado de adelante de la canilla
        for da, t0, t1, r in ((0, .34, .94, .026), (-32, .42, .90, .019), (32, .42, .90, .019)): hueso(m, [fr(t, .060 + .010*math.sin(math.pi*(t - t0)/(t1 - t0)), a0 + da) for t in np.linspace(t0, t1, 6)], r, nudo=.45, n=7)
        for t in (.52, .80): h = [fr(t, .078, a0 + da) for da in np.linspace(-62, 62, 11)]; cordel(m, h, .0095, [M1, M3], 'TelaS', n=5, paso=1.4)
        p = fr(.36, .094, a0); n = uni(re(p) + Z*.02); medialuna(m, p, n, -d0, .048, .036, .013, K=14); m.gema(p + n*.006 - d0*.004, n, .019, .015, W1, 'VidV', n=7); C.de_piel(m, n2)
def M4_(): return t_('M4')

# ------------------------------------------------------------------------------ ARMADURA
def torso(m, E):
    """La túnica ceñida con el costillar por fuera: seis pares de costillas que nacen de un esternón y, colgado al medio, su colgante de luna."""
    ella = S['ella']; m.pieza('TunicaT', (0, 0, 0), G.NOMBRE); N = 72; ys = np.linspace(.862, 1.440, 19); M0, M1, M2, M3, M4, T1, T3 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T3'); N0, N1, N2, N3 = negro(); ce = V(0, 1.15, 0); A = np.arange(N)*360/N
    pt = lambda y, a, k: R2.anillo_t(E, y, 1, lambda z: k, a, a + 1)[0]; P = np.array([R2.anillo_t(E, y, N, lambda a: .040 + .006*math.cos(rad(a*9))) for y in ys]); fr = lambda v: abs(((v*360 + 180) % 360) - 180)
    malla(m, P, lambda c, n, u, v: mz(N3, N1, ac(.40 + .40*n[1] + .25*n[2])) if fr(v) < 34 - 12*u else mz(M3, M1, ac(.38 + .40*n[1] + .22*n[2] + .10*math.cos(v*2*math.pi*9))), 'TelaP', cv=True, ref=lambda q: (q - ce)*V(1, .1, 1), jit=.03)
    for sg in (1, -1): cordon(m, [pt(y, sg*(34 - 12*(y - .862)/.578), .052) for y in np.linspace(.93, 1.42, 16)], .0110)
    for a in range(60, 310, 25):                                                                                          # lunitas bordadas a los lados y atrás
        for j, y in enumerate((1.03, 1.16)): p = pt(y, a + 12*j, .052); n = uni(p*V(1, 0, 1)); medialuna(m, p, n, Y, .022, .015, .005, gira=.6, K=10, mat='Metal')
    for sg in (1, -1):                                                                                                    # el costillar
        for i, (y, la, L) in enumerate(((1.240, 74, .055), (1.180, 80, .062), (1.120, 80, .066), (1.060, 70, .060), (1.004, 52, .048))):
            C_ = [pt(y - L*math.sin(math.pi*.62*t)*1.0 + .012*(1 - t), sg*(5 + (la - 5)*t), .072 + .020*math.sin(math.pi*min(1, t*1.1))) for t in np.linspace(0, 1, 10)]; r = .0175 - .0016*i; hueso(m, C_, [r*q for q in (.80, .92, 1, 1.05, 1.05, 1.02, .96, .86, .70, .34)], n=7) if not ella else hueso(m, C_, [r*.86*q for q in (.80, .92, 1, 1.05, 1.05, 1.02, .96, .86, .70, .34)], n=7)
    for i, y in enumerate((1.225, 1.168, 1.110, 1.052, .996)): p = pt(y, 0, .078); m.loft([ovalo(p + Z*z, X, Y, w, .026, n=8, p=2.6, fase=.5) for z, w in ((-.02, .030), (.004, .034), (.016, .026))], hu_, 'Hueso', jit=.03)
    C.de_piel(m, 'TunicaT')
def manto_picos(m, E):
    """Los hombros: tres vueltas de picos rotos, el cuello alto de tela gruesa y la cadena de la luna."""
    ella = S['ella']; en = S['en_hombros']; M0, M1, M2, M3, M4, T0, T1, T2, T3, I0, I2 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3', 'I0', 'I2'); N0, N1, N2, N3 = negro(); m.pieza('PecheraA', (0, 0, 0), G.NOMBRE); A = np.arange(0, 360, 7.5); Vs = np.linspace(.02, .92, 9); ce = E.mundo('Torso', V(0, 1.18, 0)); az = random.Random(3)
    malla(m, np.array([[en(a, v)[0] + en(a, v)[1]*.006 for a in A] for v in Vs]), tn(N3, N1, .4), 'TelaS', cv=True, ref=lambda q: q - ce, jit=.03)
    filas = ((.60, 17, .285, .066, (M4, M3, M2, M1), .012), (.36, 15, .245, .064, (M3, M2, M1, M0), .028), (.14, 13, .200, .060, (N2, N1, N0, N1), .046)) if not ella else ((.56, 16, .225, .062, (M3, M2, M1, M0), .012), (.30, 14, .190, .060, (T3, T2, T1, T0), .028), (.10, 12, .150, .054, (N2, N1, N0, N1), .044))
    for j, (v, n_, L, w, co, k) in enumerate(filas):
        for i in range(n_):
            a = 360*(i + .5*(j % 2))/n_; fr = min(a % 360, 360 - a % 360); p, n = en(a, v); q, _ = en(a, min(1.16, v + .24)); la = abs(math.sin(rad(a))); L2 = L*(1 + .16*la)*(1 if fr > 40 else .80)*(1.14 if i % 2 == 0 else .88)*az.uniform(.96, 1.04); x, nn = recta(p + n*k, uni(uni(q - p) + n*(.08 + .05*la)), n, L2, 7, -.10); pico(m, x, nn, w*(1 + .12*la), co, filo=.0050 if j != 2 else .0042); 
            if j == 1 and i % 2 == 0: colmillo(m, x[-1] - (x[-1] - x[-2])*.2, uni(x[-1] - x[-2]), .052, .0105, gorro=True)
    EV.blanda(m, 'PecheraA', EV.pesos_pelerina)
    m.pieza('CuelloA', (0, 0, 0), G.NOMBRE); K = 44                                                                       # el embozo: dos vueltas gordas de tela
    for i, (v, r, h, cae, (a, b)) in enumerate(((.10, .046, .040, .085, (M4, M2)), (.0, .044, .096, .125, (M3, M1)))):
        Q = []
        for j in range(K): t = 360*j/K; p, n = en(t, max(0, v)); f = max(0, math.cos(rad(t))); Q.append(p + E.W['Torso'] @ (Y*(h - cae*f**2) + V(math.sin(rad(t)), 0, math.cos(rad(t)))*(.010 + .030*f)))
        Q = R2.aparta(np.array(Q)[None], r*.70, 4)[0]; ola = lambda j: 1 + .13*math.sin(j*2*math.pi*5/K + i*2) + .07*math.sin(j*2*math.pi*11/K + i); se = []
        for j in range(K + 1): p = Q[j % K]; d = uni(Q[(j + 1) % K] - Q[(j - 1) % K]); o = uni(np.cross(d, E.W['Torso'] @ Y)); o = o if o @ (p - E.mundo('Torso', V(0, p[1], 0))) > 0 else -o; nn = np.cross(d, o); se.append(ovalo(p, o, nn if nn[1] > 0 else -nn, r*.92*ola(j), r*ola(j + 3), n=10, p=2.1, fase=.5 + .15*math.sin(j*.7)))
        m.loft(se, lambda u, k, c, n, a=a, b=b: mz(a, b, ac(.36 + .45*n[1] + .18*n[2])), 'TelaS', (False, False), jit=.035)
    EV.blanda(m, 'CuelloA', EV.pesos_pelerina)
    # el colgante de luna, con su cadena
    p = R2.anillo_t(E, 1.150, 1, lambda z: .128, 0, 1)[0]; n = uni(V(0, .10, 1)); m.pieza('JoyaA', p.copy(), 'Torso'); k = 1.0 if not ella else .88; medialuna(m, p, n, Y, .092*k, .050*k, .022*k, abre=40); luna(m, p + Y*.014*k + n*.006, n, Y, .050*k)
    [m.gema(p + (X*math.cos(t) + Y*math.sin(t))*.094*k + n*.010, n, .0080, .010, W1, 'VidM', n=6) for t in (rad(-90 + 34*i) for i in (-2, -1, 1, 2))]; colmillo(m, p - Y*.090*k, -Y, .078*k, .0150*k, gorro=True)
    for e in (1, -1):
        q, _ = en(e*30, .10); a0, a1 = p + X*e*.062*k + Y*.070*k, q + V(0, .0, .075); h = [mz(a0, a1, t) - Y*.030*math.sin(math.pi*t) + Z*.016*math.sin(math.pi*t) for t in np.linspace(0, 1, 11)]
        for i in range(10): d = uni(h[i + 1] - h[i]); o = uni(np.cross(d, Z)); c = (h[i] + h[i + 1])/2; aro(m, c, o if i % 2 else Z, .0125, .0042, t_('G1'), n=8, n2=4)
def hombros(m, E):
    """Él: a su izquierda, un cráneo de lobo con velas de fuego verde; a su derecha, tres costillas que se levantan como garras. Ella: una medialuna de hueso en cada hombro, con su lucecita colgando."""
    ella = S['ella']; en = S['en_hombros']; M1, M2, M3, M4, L1, L3 = tt('M1', 'M2', 'M3', 'M4', 'L1', 'L3')
    for l, a0, sg in (('D', 90, 1), ('I', 270, -1)):
        p, n = en(a0, .46 if not ella else .42); n_ = 'TulipanH' + l; m.pieza(n_, p.copy(), 'Hombrera' + l); n = uni(V(sg*.72, .70, 0)); s = Z; al = uni(np.cross(n, s)); al = al if al[1] > 0 else -al; o = lambda r, h, f=.92: ovalo(p + n*h, Z, al, r, r*f, n=16, p=2.2, fase=.5)
        if not ella:
            for j, (r, h) in enumerate(((.128, .014), (.104, .040))): m.loft([o(r, h - .014), o(r*1.03, h), o(r*.90, h + .020), o(r*.5, h + .028)], lo(L3, L1) if j == 0 else lo(M4, M2), 'TelaS', (False, True), jit=.03); q = [ovalo(p + n*(h + .002), Z, al, r*1.03, r*1.03*.92, n=26, p=2.2)]; cordon(m, list(q[0]) + [q[0][0]], .0100)
            if sg > 0:
                c = p + n*.120 + X*.030; f = uni(V(.46, .02, .88)); craneo(m, c, f, uni(V(.26, 1, .0)), .370)
                for dx, dz, h, r, g in ((.004, -.040, .120, .0340, 1), (-.052, .020, .080, .0290, 2.2), (.062, -.070, .070, .0280, .4)): vela(m, c + V(dx, .084 + .010*(dx < 0) - .022*(dx > .04), dz - .030), uni(V(dx*.6, 1, 0)), h, r, g)
                for dz, dx, h, r in ((-.200, .010, .085, .028),): vela(m, p + n*.050 + V(dx, 0, dz), uni(V(.12, 1, -.10)), h, r, 3)
            else:
                for i, (z, L, a) in enumerate(((.085, .250, .30), (0, .330, 0), (-.090, .270, -.30))): b = p + n*.040 + Z*z; d = uni(V(-.95, .30, a*.9)); P = [b + d*L*1.12*t + (V(.16, .80, 0))*L*t*t*.95 for t in np.linspace(0, 1, 9)]; hueso(m, P, [.034, .036, .034, .031, .027, .022, .016, .010, .003], n=8, col=lambda u, k, c, nn: mz(hu_(u, k, c, nn), t_('M4'), ac((u - .55)*1.7))); cordel(m, [b + d*L*.10 + (Z*math.cos(t) + np.cross(d, Z)*math.sin(t))*.039 for t in np.linspace(0, 2*math.pi, 10)], .0095, [M1, M3], 'TelaS', n=5, paso=1.4)
                for z in (.045, -.045): m.gema(p + n*.074 + Z*z, n, .018, .016, W1, 'VidV', n=7)
        else:
            m.loft([o(.110, .004), o(.114, .018), o(.098, .036), o(.05, .042)], lo(M4, M2), 'TelaS', (False, True), jit=.03); q = ovalo(p + n*.020, Z, al, .114, .105, n=24, p=2.2); cordon(m, list(q) + [q[0]], .0095)
            nf = uni(V(sg*.80, .25, .55)); c = p + n*.135 + V(sg*.02, .010, 0); medialuna(m, c, nf, uni(V(-sg*.18, 1, 0)), .128, .066, .026, abre=46); m.gema(c + V(0, .020, 0), nf, .034, .034, W1, 'VidV', n=8); m.tubo([c + V(0, .118, 0) - V(sg*.018, 0, 0), c + V(0, .055, 0)], [.0035]*2, met, 'Metal', n=4)
            for i in range(3): colmillo(m, p + n*.030 + Z*(.050*(i - 1)), uni(V(sg*.9, -.30 + .1*(i == 1), .5*(i - 1))), .085, .0165, V(0, -.35, 0), gorro=True)
def mangas(m, E):
    """Mangas anchas de brujo, rotas en picos y con el forro verde; debajo, la venda y el brazal de huesos."""
    ella = S['ella']; F = S['F2']; N = 30; M0, M1, M2, M3, M4, T0, T1, T2, T3 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3'); L1, L2, L3 = tt('L1', 'L2', 'L3'); N0, N1, N2, N3 = negro()
    for l, sg in (('D', 1), ('I', -1)):
        H, Co, Mu = (E.pos[q + l] for q in ('Brazo', 'Antebrazo', 'Mano')); g = 'brazo' + l
        def an(a, b, t, k, pl=0.0, np_=6): t = np.broadcast_to(np.asarray(t, float), (N,)); P, n = B.en_hueso(F, a, b, t, 360*np.arange(N)/N, g); return P + n*(k + pl*np.cos(np.arange(N)*2*math.pi*np_/N))[:, None]
        rd = lambda a, b: (lambda q: q - (a + (b - a)*((q - a) @ (b - a))/((b - a) @ (b - a)))); re = rd(H, Co); dq = np.abs(((np.arange(N)/N*6) % 1)*2 - 1)
        def en_(t, k, p_, jag=0.0):
            t = np.full(N, t) - jag*dq
            if t.max() <= .9: return an(H, Co, t, k, p_)
            a, b = an(H, Co, np.minimum(t, .9), k, p_), an(Co, Mu, np.maximum(0, t - .98), k, p_); w = np.clip((t - .9)/.16, 0, 1)[:, None]; return a*(1 - w) + b*w
        ts = ((-.14, .040, 0, 0), (.10, .050, .002, 0), (.36, .058, .004, 0), (.62, .068, .006, 0), (.88, .084, .009, 0), (1.08, .104, .012, 0), (1.24, .126, .014, .06), (1.46, .150, .016, .26)) if not ella else ((-.14, .036, 0, 0), (.06, .072, .008, 0), (.26, .090, .010, 0), (.46, .080, .010, 0), (.62, .046, .004, 0), (.86, .060, .008, 0), (1.08, .096, .013, 0), (1.26, .134, .016, .06), (1.44, .165, .018, .24))
        P = np.array([en_(*z) for z in ts]); m.pieza('MangaA' + l, (0, 0, 0), G.NOMBRE); K = len(ts)
        malla(m, P, lambda c, n, u, v: mz(M3, M1, ac(.42 + .40*n[1] + .2*n[2] + .12*math.cos(v*2*math.pi*6))) if u < .80 else mz(M4, M2, ac(.40 + .4*n[1] + .2*n[2])), 'TelaS', cv=True, ref=re, jit=.03); I_ = np.array([en_(t, k - .012, p_, j) for t, k, p_, j in ts[2 if not ella else 4:]]); malla(m, I_, tn(T3, T2, .4), 'TelaS', cv=True, ref=re, dentro=True, jit=.03)
        cordon(m, list(P[-1]) + [P[-1][0]], .0110); h = (P[-2]*.75 + P[-1]*.25) + 0; h = h + np.array([uni(re(q))*.006 for q in h]); m.tubo(list(h) + [h[0]], [.0050]*(N + 1), W1, 'LuzP', n=4, jit=0)
        if ella: q = P[4] + np.array([uni(re(z))*.010 for z in P[4]]); cordel(m, list(q) + [q[0]], .0150, [T1, T3], 'TelaS', n=6, paso=1.5)
        for i in range(0, N, 5):
            j = int(np.argmin(dq[i:i + 5])) + i; e = P[-1][j]; colmillo(m, e, uni(Mu - Co + re(e)*.2), .048, .0100, gorro=True)
        C.de_piel(m, 'MangaA' + l)
        # la venda y el brazal de huesos
        n_ = 'BrazalA' + l; m.pieza(n_, (0, 0, 0), G.NOMBRE); re2 = rd(Co, Mu); P = np.array([an(Co, Mu, t, k) for t, k in ((.44, .010), (.46, .030), (.60, .026), (.78, .026), (.93, .032), (.95, .012))]); malla(m, P, lambda c, n, u, v: mz(L3, L1, ac(.42 + .4*n[1] + .2*n[2] + .16*math.cos(u*30 + v*6.28*2))), 'TelaS', cv=True, ref=re2, jit=.03); [cordel(m, list(q) + [q[0]], .0110, [M1, M3], 'TelaS', n=6, paso=1.5) for q in (an(Co, Mu, .56, .040), an(Co, Mu, .86, .044))]
        A_, B_ = an(Co, Mu, .48, .046), an(Co, Mu, .94, .052)
        for i in range(0, N, 5): hueso(m, [mz(A_[i], B_[i], t) + uni(re2(mz(A_[i], B_[i], t)))*.006*math.sin(math.pi*t) for t in (0, .2, .5, .8, 1)], .0140, nudo=.40, n=6)
        C.de_piel(m, n_)
def capa(m, E):
    """Lo que más se le mira. Él: capa hecha tiras con un costillar de hueso y la luna enjaulada arriba. Ella: las alas de una polilla luna."""
    (alas_polilla if S['ella'] else capa_rota)(m, E)
def capa_rota(m, E):
    f = _alas_sup(); M0, M1, M2, M3, M4, T1, T2, T3 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T2', 'T3'); N0, N1, N2, N3 = negro(); dq = lambda s, n, a=0: abs(((s*n + a) % 1)*2 - 1)
    for l in 'DI':
        # tres telas: la larga y negra, la morada, y la corta de arriba
        for c_, (yb, n, k, jag, co, luz) in enumerate(((lambda s: 9.0 + 2.6*s, 5, -.004, 1.9, (M4, N1, N2, N3), 0), (lambda s: 7.0 + 2.5*s, 4, .022, 1.7, (M3, M2, M1, M2), 1), (lambda s: 3.6 + 1.4*s, 3, .046, 1.3, (N1, N1, M4, M3), 0))):
            n_ = f'Capa{c_}{l}'; m.pieza(n_, (0, 0, 0), G.NOMBRE); ss = np.linspace(0, 1, n*6 + 1); xs = [_col(l, s) for s in ss]; y1 = lambda i: yb(ss[i]) - jag*dq(ss[i], n, .0)**1.25; kk = lambda y, x: k + (.004 + .010*min(1, y/6))*math.cos((x if x < 6.5 else 13 - x)*4.2) + .010*(y/8)
            P, Nn = tela_en(m, f, xs, lambda i: np.linspace(0, y1(i), 16), kk, .010, lambda c, n, u, v: grad(co, u)*(.84 + .24*ac(.4 + .5*n[1] + .3*abs(n[2])) + .05*math.cos(v*40)), 'TelaS', dorso=lambda c, n, u, v: mz(T3, T2, u*.8), borde=M4); e = [P[-1, j] + Nn[-1, j]*.006 for j in range(len(xs))]; cordon(m, e, .0090)
            if luz:
                e2 = [P[-3, j] + Nn[-3, j]*.012 for j in range(len(xs))]; m.tubo(e2, [.0050]*len(e2), W1, 'LuzP', n=4, jit=0)
                for i in range(4): j = 3 + 6*i; p, nn = P[-4, j - 3 + 3], Nn[-4, j]; runa(m, p + nn*.012, nn, uni(P[-6, j] - P[-2, j]), .040, i)
            if c_ == 2: [colmillo(m, P[-1, j], uni(P[-1, j] - P[-3, j]), .060, .0125, gorro=True) for j in range(0, len(xs), 6) if 0 < j]
            de_capa(m, n_)
        # las costillas: nacen del espinazo y abrazan la capa
        n_ = 'CostillasA' + l; m.pieza(n_, (0, 0, 0), G.NOMBRE)
        for i, (y0, s1, L, r) in enumerate(((.55, .92, 1.5, .0270), (1.75, .96, 1.9, .0265), (3.00, .90, 2.0, .0245), (4.20, .74, 1.8, .0215))):
            P = [f(y0 + L*(t**1.7) - .55*math.sin(math.pi*t)*(1 - t), _col(l, .02 + (s1 - .02)*t), .074 + .040*math.sin(math.pi*min(1, t*1.15)))[0] for t in np.linspace(0, 1, 13)]; hueso(m, P, [r*q for q in (1.15, 1.0, .92, .94, .98, 1.0, 1.0, .98, .92, .82, .66, .44, .10)], n=8)
        de_capa(m, n_)
    # el espinazo, del cuello hasta donde nace la cola
    n_ = 'EspinazoA'; m.pieza(n_, (0, 0, 0), G.NOMBRE); me = lambda y, k=0.0: (f(y, 6, k)[0] + f(y, 7, k)[0])/2; ys = [1.30, 1.90, 2.50, 3.10, 3.70, 4.30, 4.85, 5.35]
    for i, y in enumerate(ys): p = me(y, .070); d = uni(me(y + .25) - me(max(0, y - .25))); vertebra(m, p, -d, uni(V(0, .12, -1)), .092*(1 - .045*i))
    de_capa(m, n_)
    jaula(m, me(.10, .150) + V(0, .055, 0), uni(V(0, .20, -1)), .155)
def vertebra(m, c, u, n, k):
    u = uni(u); n = uni(n - u*np.dot(n, u)); s = np.cross(u, n); m.loft([ovalo(c + u*k*h, s, n, k*w, k*w*.80, n=9, p=2.3, fase=.5) for h, w in ((-.36, .50), (-.28, .56), (0, .40), (.28, .56), (.36, .50))], hu_, 'Hueso', jit=.03)
    m.mechon(c + n*k*.25, uni(n - u*.45), k*.92, k*.20, k*.13, t_('I0'), t_('I2'), arriba=u, mat='Hueso', quilla=.5, perfil=((0, 1), (.6, .8), (1, .1)), jit=.02, jit_p=0)
    for e in (1, -1): m.mechon(c + s*e*k*.30, uni(s*e + n*.25 - u*.25), k*.80, k*.22, k*.12, t_('I0'), t_('I2'), arriba=n, mat='Hueso', quilla=.5, perfil=((0, 1), (.5, .72), (1, .1)), jit=.02, jit_p=0)
def jaula(m, p, n, r):
    """La luna enjaulada: el broche que junta la capa."""
    n = uni(n); u = uni(Y - n*Y.dot(n)); s = np.cross(u, n); m.pieza('BrocheA', p.copy(), 'Torso'); luna(m, p, n, u, r*.66); medialuna(m, p - n*r*.10, n, u, r*1.40, r*.52, r*.20, abre=36)
    for e in (1, -1):
        for x in (.36, .92): hueso(m, [p + (s*e*x*w + u*h)*r + n*z*r for h, w, z in ((-1.06, .55, .05), (-.86, .86, .46), (-.40, 1.0, .80 - .32*(x > .5)), (.10, 1.0, .82 - .32*(x > .5)), (.56, .86, .60 - .16*(x > .5)), (.90, .40, .25))], [q*r for q in (.075, .090, .085, .080, .068, .020)], n=7)
    hueso(m, [p + (u*h)*r + n*z*r for h, z in ((-1.12, .05), (-.88, .50), (-.40, .88), (.10, .90), (.58, .66), (.98, .20))], [q*r for q in (.080, .095, .090, .085, .070, .020)], n=7); vertebra(m, p - u*r*1.18 + n*.02, u, n, r*.66)

# las alas de polilla luna: verde menta con ribete ciruela y un ojo que brilla en cada una
def _menta(): return _q('#e6ffd6', '#a9f2b2', '#66dca0', '#2fae8a', '#187065')
def membrana(m, P, N, ojo_=None, borde=(.10, .84), g=.008, k_=1.0):
    """Un ala en grilla (u: de la raíz a la punta, v: a lo ancho): nervaduras, orilla ciruela y polvo claro."""
    ME = _menta(); M1, M2, M3 = tt('M1', 'M2', 'M3')
    def col(c, n, u, v):
        z = .5 + .34*math.cos(v*math.pi*8) - .55*u + .25*ac(.4 + .5*n[1]); b = max(ac((u - borde[1])*9), ac((abs(2*v - 1) - 1 + borde[0]*2)*7)); return mz(mz(ME[2], ME[0], ac(.55 + .35*z)), mz(M2, M1, ac(.3 + .7*(n[1]*.5 + .5))), b)
    pano(m, P, N, g, col, 'Ala', dorso=col, borde=M3, jit=.02)
def ojo_ala(m, p, n, u, r):
    """El ojo del ala: anillos claros y oscuros con la luna verde adentro."""
    n = uni(n); a, b = marco(n, u)[:2]; M0, M1, M3, M4 = tt('M0', 'M1', 'M3', 'M4'); o = lambda k, h: ovalo(p + n*h, a, b, r*k, r*k*.88, n=16, p=2, fase=.5)
    for k0, h, c in ((1.22, .006, M3), (1.02, .011, M0), (.82, .016, M4)): m.loft([o(k0, h - .008), o(k0, h), o(.05, h + .002)], c, 'Flor', (False, True), jit=.02, jit_p=0)
    m.gema(p + n*.018, n, r*.56, r*.30, W1, 'VidV', n=10); medialuna(m, p + n*(.020 + r*.26), n, u, r*.40, r*.22, .004, gira=.5, mat='VidW', K=10)
def alas_polilla(m, E):
    f = _alas_sup(); M0, M1, M2, M3, M4 = tt('M0', 'M1', 'M2', 'M3', 'M4'); ME = _menta(); G0 = t_('G0')
    for l, sg in (('D', 1), ('I', -1)):
        # el ala de abajo cuelga como capa y termina en la cola larga de las polillas luna
        n_ = 'Capa0' + l; m.pieza(n_, (0, 0, 0), G.NOMBRE); NU, NV = 22, 17; y1 = lambda s: float(np.interp(s, (0, .10, .24, .38, .50, .62, .76, .90, 1), (6.4, 7.6, 8.7, 10.0, 12.6, 10.4, 8.8, 7.8, 6.2))); ss = np.linspace(0, 1, NV); P, N = [], []
        for a in range(NU):
            t = a/(NU - 1); fi = []
            for s in ss: c0 = .50 + .10*max(0, t - .7)/.3; ap = float(np.interp(t, (0, .55, .80, .92, 1), (1, 1, .80, .55, .40))); s2 = c0 + (s - .5)*ap; y = y1(s)*t; fi.append(f(y, _col(l, min(1, max(0, s2))), .010 + .012*math.cos(s*math.pi*8)*min(1, t*2) + .012*t))
            P.append([q[0] for q in fi]); N.append([q[1] for q in fi])
        P, N = np.array(P), np.array(N); membrana(m, P, N, borde=(.07, .86)); bo = [P[a, 0] + N[a, 0]*.006 for a in range(NU)] + [P[-1, b] for b in range(NV)] + [P[a, -1] + N[a, -1]*.006 for a in range(NU - 1, -1, -1)]; cordon(m, bo, .0095)
        for b in (4, 8, 12): cordon(m, [P[a, b] + N[a, b]*.008 for a in range(1, NU - 2)], .0042)
        q = int(NU*.52); ojo_ala(m, P[q, 8] + N[q, 8]*.006, N[q, 8], Y, .088); [m.gema(P[int(NU*.74), b] + N[int(NU*.74), b]*.012, N[int(NU*.74), b], .017, .010, W1, 'VidV', n=7) for b in (3, 6, 10, 13)]
        colmillo(m, P[-1, NV//2], uni(P[-1, NV//2] - P[-3, NV//2]), .060, .0135, gorro=True); de_capa(m, n_)
        # encima, la pañoleta corta de picos ciruela
        n_ = 'Capa1' + l; m.pieza(n_, (0, 0, 0), G.NOMBRE)
        for j, (y0, L, k, co) in enumerate(((.6, 2.5, .036, (M4, M3, M2, M1)), (.1, 1.7, .056, (M3, M2, M1, M0)))):
            for i in range(5): s = (i + .5)/5; x, nn = zip(*[f(y0 + L*(1.12 if i % 2 else .92)*t, _col(l, s), k + .008*(i % 2)) for t in np.linspace(0, 1, 8)]); pico(m, list(x), list(nn), .074, co, filo=.0050)
        de_capa(m, n_)
    en = S['en_hombros']; m.pieza('PelusaA', (0, 0, 0), G.NOMBRE); az = random.Random(21)                                        # el cuello de pelusa, como el de las polillas
    for j, (v, L, k) in enumerate(((.34, .190, .030), (.18, .175, .048), (.04, .150, .066))):
        nn_ = 15 - j
        for i in range(nn_): a = 78 + 204*(i + .5*(j % 2) + .25)/nn_; p, n = en(a, v); q, _ = en(a, v + .3); x, zn = recta(p + n*k, uni(uni(q - p) + n*.50 + X*az.uniform(-.12, .12)), n, L*az.uniform(.88, 1.12), 6, -.35); pico(m, x, zn, .042, (ME[1], ME[0], rgb('#fbfff2'), ME[0]) if (i + j) % 3 else (ME[2], ME[1], ME[0], ME[0]), g=.34, pf=((0, .6), (.3, 1), (.65, .8), (.9, .3), (1, .02)))
    EV.blanda(m, 'PelusaA', EV.pesos_pelerina)
    p = (f(.75, 6, .10)[0] + f(.75, 7, .10)[0])/2; jaula(m, p + V(0, .150, -.050), uni(V(0, .22, -1)), .118)
def crestas(m, E):
    """Ella: las alas de arriba, que se abren detrás de los hombros."""
    if not S['ella']: return
    for l, sg in (('D', 1), ('I', -1)):
        c = V(sg*.150, 1.330, -.340); n_ = 'AlitaA' + l; m.pieza(n_, c.copy(), 'Torso'); no = uni(V(sg*.16, .04, -1)); NU, NV = 14, 25; P, N = [], []; R_ = lambda v: .90*curva([(z, np.array([w])) for z, w in ((0, .60), (.10, .84), (.20, 1.0), (.27, 1.0), (.38, .84), (.52, .72), (.68, .70), (.82, .66), (.93, .54), (1, .36))], v)[0]
        for a in range(NU):
            t = a/(NU - 1); fi = []
            for b in range(NV): v = b/(NV - 1); g = rad(16 + 104*v); r = R_(v)*(t**.9)*(1 + .022*math.cos(v*math.pi*12)*t); d = V(sg*math.sin(g), math.cos(g), 0); fi.append(c + d*(r + .03) + no*(.020 - .13*r - .22*r*r*(.4 + .6*v) + .010*math.cos(v*math.pi*8)*t))
            P.append(fi); N.append([no]*NV)
        P = np.array(P); N = normales(P, c - no*8); membrana(m, P, N, borde=(.06, .86)); cordon(m, [P[a, 0] for a in range(NU)], .0190); bo = [P[-1, b] for b in range(NV)] + [P[a, -1] for a in range(NU - 1, 0, -1)]; cordon(m, bo, .0095)
        for b in (4, 8, 12, 16, 20): cordon(m, [P[a, b] + N[a, b]*.007 for a in range(1, NU)], .0045)
        a, b = 9, 9; [ojo_ala(m, P[a, b] + N[a, b]*e*.009, N[a, b]*e, Y, .082) for e in (1, -1)]
        for b in (3, 6, 10, 14, 18, 22): m.gema(P[-2, b] + N[-2, b]*.010, N[-2, b], .013, .008, W1, 'VidV', n=6)
def armadura(m, E): torso(m, E); mangas(m, E); manto_picos(m, E); hombros(m, E); capa(m, E); crestas(m, E)

# ------------------------------------------------------------------------------ CASCO
def _casco(l, a): return S['O_casco'] + R.casco_d(l, a)
def _a_casco(p): d = p - S['O_casco']; r = np.linalg.norm(d); return math.degrees(math.asin(d[0]/r)), math.degrees(math.atan2(d[1], d[2])) % 360, r
def capucha(m, E):
    """La capucha: domo de tela con pliegues, la orla gruesa que enmarca la cara y los dos tajos por donde salen las orejas, que caen por fuera."""
    from shapely.geometry import MultiPoint
    T.T.casco_base(); ella = S['ella']; O = S['O_casco']; HC = S['HC']; m.pieza('Gorro', HC.copy(), 'Cabeza'); M0, M1, M2, M3, M4, T1, T2, T3, I0, I2 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T2', 'T3', 'I0', 'I2'); N0, N1, N2, N3 = negro(); Hu, Te, Pr = [], [], []
    for l in 'DI':
        pt, gr, an = S['oreja_' + l]; Q = [_a_casco(pt(t, x, k)[0])[:2] for t in np.linspace(-.08, .10, 6) for x in np.linspace(-1.05, 1.05, 7) for k in (-gr(t)*.7, gr(t) + .012)]; Hu.append(MultiPoint(Q).convex_hull.buffer(2.0))
        for t in np.linspace(.0, 1.0, 26):
            for x in np.linspace(-1.05, 1.05, 11): q = _a_casco(pt(t, x, -gr(t)*.7)[0]); Te.append(q[:2]); Pr.append(q[2])
    from scipy.spatial import cKDTree
    ar = cKDTree(np.array(Te)); Pr = np.array(Pr); plie = lambda l, a: math.cos(math.atan2(l, a - 128)*9)*suave((math.hypot(l, a - 128) - 16)/34)*suave((a - 84)/26)
    def alto(l, a, k):
        """Cuánto se separa la tela de la cabeza; debajo de la oreja que cuelga se aplasta para no asomar."""
        r = R.S['r_casco'](l, a) + k; d, i = ar.query([(l, a)], k=6); return float(r if d[0][0] > 9 else mz(min(r, Pr[i[0]].min() - .016), r, suave((d[0][0] - 3)/6)))
    f = superficie(lambda l, a: O + R.casco_d(l, a)*alto(l, a, .040 + .022*suave((a - 95)/60) + .013*plie(l, a)), O); Bo = [(-88, 6), (-83, -14), (-70, 22), (-52, 52), (-28, 66), (0, 60, 1), (28, 66), (52, 52), (70, 22), (83, -14), (88, 6), (88, 150), (78, 196), (50, 222), (0, 232), (-50, 222), (-78, 196), (-88, 150)] if not ella else [(-88, 12), (-83, -4), (-70, 30), (-50, 60), (-26, 72), (0, 74), (26, 72), (50, 60), (70, 30), (83, -4), (88, 12), (88, 150), (78, 192), (50, 216), (0, 226), (-50, 216), (-78, 192), (-88, 150)]
    placa(m, f, linea(Bo, cerrada=True, n=4), Hu, du=3.8, dv=4.6, grosor=.016, col=lambda u, v, p, n, d: mz(M4, M1, ac(.32 + .40*n[1] + .14*abs(n[2]) + .24*plie(u, v))), mat='TelaS', esc=(.005, .005), jit=.03)
    en = lambda l, a, k: O + R.casco_d(l, a)*alto(l, a, k); q = linea([z[:2] for z in Bo[1:10]], n=5); K = len(q); P = [en(l, a, .056) for l, a in q]; m.tubo(P, [.034*(.55 + .45*math.sin(math.pi*min(1, max(0, (i + 1)/(K + 1))))**.4) for i in range(K)], lambda u, k, c, n: mz(N3, N0, ac(.36 + .5*n[1] + .25*n[2])), 'TelaS', n=9, jit=.03)
    m.tubo([en(l, a - 4.8, .048) for l, a in q], [.0150]*K, tn4(T3, T1), 'TelaS', n=7, jit=.02); m.tubo([en(l, a + 7.0, .064) for l, a in q], [.0095]*K, met, 'Metal', n=6, jit=.02)
    for ho in Hu: b = list(ho.exterior.coords)[:-1]; b = linea([tuple(z) for z in b[::max(1, len(b)//14)]], cerrada=True, n=2); h = [O + R.casco_d(x, y)*(R.S['r_casco'](x, y) + .052) for x, y in b]; cordel(m, h + [h[0]], .0135, [M1, M3], 'TelaS', n=6, paso=1.5)
    # la costura del medio, de hueso
    for a in (112, 124) if ella else (): p, n = f(0, a); hueso(m, [p + X*x + n*(.016 - 4*x*x) for x in (-.040, -.015, .015, .040)], .0105, nudo=.35, n=6)
    # la capucha sigue por la nuca
    return en, f
def tn4(a, b, k=.45): return lambda u, q, c, n: mz(a, b, ac(k + .42*n[1] + .22*n[2]))
def cola_capucha(m, E):
    """La tela que cae por detrás del cuello y junta la capucha con el embozo."""
    HC = S['HC']; w = lambda p: E.lleva(R.pesos_caida, p[None])[0]; M1, M2, M3, M4 = tt('M1', 'M2', 'M3', 'M4'); m.pieza('Nuca', (0, 0, 0), G.NOMBRE); A = np.linspace(76, 284, 60); fi = []; cl = ((-.030, .352, .372, -.040), (-.110, .348, .372, -.045), (-.200, .318, .350, -.032), (-.280, .286, .316, -.018), (-.350, .270, .300, -.008)); k = 1.0 if not S['ella'] else .94
    for y in np.linspace(-.030, -.350, 11): x = [float(np.interp(-y, [-q[0] for q in cl], [q[i] for q in cl])) for i in (1, 2, 3)]; b = suave((-.03 - y)/.12); ho = lambda a: 1 + .030*math.cos(rad(a*11 + 180))*b; fi.append([w(HC + V(math.sin(rad(a))*x[0]*ho(a)*k, y, x[2] + math.cos(rad(a))*x[1]*ho(a)*k)) for a in A])
    P = R2.aparta(np.array(fi), .020, 4); N = normales(P, w(HC + V(0, -.15, 0))); pano(m, P, N, .014, lambda c, n, u, v: mz(M4, M1, ac(.38 + .34*n[1] + .22*math.cos(rad((76 + 208*v)*11 + 180)))), 'TelaS', dorso=lambda c, n, u, v: M4, borde=M3, jit=.03); cordon(m, list(P[0] + N[0]*.012), .0120); cordon(m, list(P[1] + N[1]*.016), .0050); [runa(m, P[4, j] + N[4, j]*.018, N[4, j], uni(P[2, j] - P[6, j]), .036, i) for i, j in enumerate(range(9, 52, 7))]; EV.blanda(m, 'Nuca', lambda P: C.cuatro(*R.pesos_caida(P)))
def bordado(m, en, f):
    """La capucha por atrás, que es lo que más se ve jugando: la medialuna grande bordada con luz, su ronda de runas y las lunitas a los lados."""
    ella = S['ella']; O = S['O_casco']; at = lambda l, a, k=.006: (lambda z: (z[0] + z[1]*k, z[1], uni(f(l, a - 4)[0] - f(l, a + 4)[0])))(f(l, a))
    if ella:
        p, n, u = at(0, 172); medialuna(m, p + n*.006, n, u, .150, .066, .014, abre=48, mat='Hueso', K=30); luna(m, p + n*.010 + u*.030, n, u, .052)
        for i in range(9): t = rad(180 + 200*(i - 4)/8 + 0); p2, n2, u2 = at(26*math.sin(t)*1.0, 172 - 28*math.cos(t)); m.gema(p2 + n2*.006, n2, .012 if i % 2 else .018, .010, W1, 'VidV' if i % 2 == 0 else 'VidM', n=6)
    else:
        for i, l in enumerate((-58, -40, 40, 58)): p, n, u = at(l, 150); runa(m, p, n, u, .044, i)
    for e in (1, -1):
        p, n, u = at(e*(50 if ella else 47), 168 if ella else 128); medialuna(m, p + n*.004, n, u, .056, .028, .009, gira=-e*.5, mat='Metal', K=18); m.gema(p + n*.010 + u*.006, n, .015, .011, W1, 'VidV', n=7)
        for a in (112, 206) if ella else (196,): p, n, u = at(e*44, a); m.gema(p, n, .013, .009, W1, 'VidM', n=6)
def crin(m, en):
    """Él: la crin del lobo antiguo, de tiras negras y moradas, que cae de la calavera por el lomo de la capucha."""
    N0, N1, N2, N3 = negro(); M1, M2, M3, M4 = tt('M1', 'M2', 'M3', 'M4'); O = S['O_casco']; az = random.Random(12)
    for j, (z, r0, L0) in enumerate(((-.30, .205, .250), (-.40, .165, .230), (-.47, .100, .215), (-.51, .040, .230))):                          # detrás del cráneo
        k = .60; c, s_, u_, f_ = S['craneo_c']
        for i in range(max(5, 12 - 3*j)): t = rad(-70 + 320*(i + .5)/max(5, 12 - 3*j)); o = s_*math.cos(t) + u_*math.sin(t); p = c + f_*z*k + u_*.05*k + o*r0*k*1.12; x, zn = recta(p, uni(V(0, -.62 + .12*j, -.80) + o*(.62 - .12*j)), uni(o - f_*.5), (L0 + .03)*az.uniform(.9, 1.1), 7, -.34 if o @ Y > 0 else -.02); pico(m, x, zn, .044, (N3, N1, M3, M2) if (i + j) % 3 else (N3, M4, M2, M1), g=.26, pf=((0, .55), (.25, .95), (.5, 1), (.75, .62), (.92, .22), (1, .02)))
    c, s_, u_, f_ = S['craneo_c']
    for i, x_ in enumerate((-.085, -.045, 0, .045, .085, -.06, 0, .06)): h = 0 if i < 5 else .045; p = c - f_*.535*.60 + s_*x_ + Y*(.030 + h); x, zn = recta(p, uni(V(x_*1.6, -.80, -.42 - h*4)), uni(V(x_*2, .3, -1)), .300 + .03*(i % 2), 7, -.10); pico(m, x, zn, .046, (N3, N1, M3, M2) if i % 3 else (N3, M4, M2, M1), g=.26, pf=((0, .55), (.25, .95), (.5, 1), (.75, .62), (.92, .22), (1, .02)))
    for j, a in enumerate(np.arange(104, 212, 11.5)):
        n_ = 4 if j % 2 else 5
        for i in range(n_):
            l = (i - (n_ - 1)/2)*9.0; p = en(l, a, .050); nn = uni(p - O); d0 = uni(en(l, a + 5, .050) - en(l, a - 5, .050)); L = .235*(1 - .035*j)*az.uniform(.9, 1.1); x, zn = recta(p - nn*.010, uni(d0 + nn*(.62 - .035*j) + X*l*.022), nn, L, 7, -.30 - .02*j); pico(m, x, zn, .040, (N3, N1, M3, M2) if (i + j) % 3 else (N3, M4, M2, M1), g=.26, pf=((0, .55), (.25, .95), (.5, 1), (.75, .62), (.92, .22), (1, .02)), cana=.0030 if (i + j) % 3 == 0 else 0)
def casco(m, E):
    en, f = capucha(m, E); cola_capucha(m, E); bordado(m, en, f); ella = S['ella']; O = S['O_casco']; HC = S['HC']; M1, M2, M3, M4, I0, I2, T1, T3 = tt('M1', 'M2', 'M3', 'M4', 'I0', 'I2', 'T1', 'T3'); m.pieza('DiademaA', HC.copy(), 'Cabeza')
    if not ella:
        k = .60; fr = uni(V(0, -.50, .87)); up = uni(V(0, .87, .50)); p0 = en(0, 80, .040); c = p0 + up*.078 - fr*.085; q = craneo(m, c, fr, up, k); S['craneo_c'] = (c, np.cross(up, fr), up, fr)
        for e in (1, -1):                                                                                                 # los cuernos, que cierran la medialuna
            L = [c + up*.030 + X*e*.118 - fr*.120] + [HC + V(e*x, y, z) for x, y, z in ((.215, .405, -.050), (.318, .500, -.060), (.355, .635, -.060), (.310, .765, -.050), (.205, .850, -.035), (.085, .870, -.020))]; P = linea([tuple(z) for z in L], n=5) if False else [curva([(i/(len(L) - 1), z) for i, z in enumerate(L)], t) for t in np.linspace(0, 1, 27)]; K = len(P) - 1
            m.tubo(P, [float(np.interp(i/K, (0, .12, .35, .65, .88, 1), (.056, .060, .054, .040, .022, .003)))*(1 + .07*math.sin(i*2.5)) for i in range(K + 1)], lambda u, k_, ce, n: mz(hu_(u, k_, ce, n), mz(M4, M2, ac(.4 + .5*n[1])), ac((u - .50)*1.8)), 'Hueso', n=9, jit=.03)
            for i in (9, 14): d = uni(P[i + 1] - P[i - 1]); a, b = marco(d)[:2]; r = float(np.interp(i/K, (0, .12, .35, .65), (.056, .060, .054, .040))); m.loft([ovalo(P[i] + d*z, a, b, r*g, r*g, n=11, p=2, fase=.5) for z, g in ((-.012, 1.0), (-.007, 1.20), (.007, 1.20), (.012, 1.0))], met, 'Metal', (False, False), jit=.02)
        c2 = HC + V(0, .715, -.055); m.pieza('LunaC', c2.copy(), 'DiademaA'); luna(m, c2, Z, Y, .088)
        m.en('DiademaA')
        crin(m, en)
        for l in (24, 42): [colmillo(m, en(e*l, float(np.interp(l, (0, 28, 52, 70), (60, 66, 52, 22))) - 6, .084), uni(-Y + X*e*.12 + Z*.16), .078, .0165, gorro=True) for e in (1, -1)]                    # colmillos cosidos a la orla
    else:
        p = en(0, 80, .070); n = uni(V(0, .30, 1)); up = uni(Y - n*Y.dot(n)); c = p + up*.120; medialuna(m, c, n, up, .172, .088, .030, abre=42); luna(m, c + up*.030 + n*.004, n, up, .070)
        for t, mt in ((-90, 'VidM'), (-52, 'VidV'), (-128, 'VidV')): o = X*math.cos(rad(t)) + up*math.sin(rad(t)); m.gema(c + o*.150 + n*.022, n, .017, .013, W1, mt, n=7)
        for i, l in enumerate((22, 36, 49)):
            for e in (1, -1): p = en(e*l, float(np.interp(l, (0, 26, 50, 70), (74, 72, 60, 30))) - 7, .088); nn = uni(p - O); medialuna(m, p + nn*.006, nn, uni(Y + X*e*.3), .034 - .005*i, .021 - .003*i, .010, K=12, mat='Metal' if i % 2 else 'Hueso'); m.tubo([p - Y*.030, p - Y*(.055 + .008*(i % 2))], [.0030]*2, met, 'Metal', n=4); m.gema(p - Y*(.072 + .008*(i % 2)), -Y, .0095, .016, W1, 'VidV' if i % 2 == 0 else 'VidM', n=6)
        for e in (1, -1):                                                                                                 # las antenas de polilla
            b = en(e*20, 96, .050); P = [b + V(e*x, y, z) for x, y, z in ((0, 0, 0), (.030, .120, .015), (.085, .235, .050), (.165, .325, .095), (.255, .375, .130), (.330, .365, .150))]; P = [curva([(i/5, z) for i, z in enumerate(P)], t) for t in np.linspace(0, 1, 19)]; n_ = 'Antena' + ('D' if e > 0 else 'I'); m.pieza(n_, b.copy(), 'DiademaA'); cordon(m, P, .0085)
            for i in range(3, 18):
                d = uni(P[i + 1] - P[i - 1]); s = uni(np.cross(d, Z)); L = .115*math.sin(math.pi*(i - 1)/19)**.8
                for g in (1, -1): x, zn = recta(P[i], uni(s*g + d*.55), Z, L, 5, 0, 0); pico(m, x, zn, .0125, (M3, M2, M1), pf=((0, .6), (.4, 1), (1, .1)), g=.4)
            bola(m, P[-1], .016, W1, 'VidV', n=8)
        for e in (-1,):                                                                                                   # el moño, sobre la oreja izquierda de ella
            p = en(e*50, 88, .088); nn = uni(p - O)
            for d, L in ((uni(V(-.75, .55, .25)), .150), (uni(V(.55, .75, .30)), .140), (uni(V(-.65, -.60, .35)), .150), (uni(V(-.10, -1, .40)), .165)): x, zn = recta(p, uni(d - nn*np.dot(d, nn)*.7), nn, L, 7, .10, .1); pico(m, x, zn, .044, (M3, M2, M1, t_('M0')), filo=.0040, pf=((0, .22), (.35, .8), (.75, 1), (1, .72)))
            m.gema(p + nn*.020, nn, .026, .022, W1, 'VidV', n=8)

# ------------------------------------------------------------------------------ ARMA: el báculo
def baston(m, E):
    """Él: dos raíces retorcidas que suben y aprietan una calavera de perro con el fuego adentro, entre cuernos que forman la luna. Ella: vara delgada con una gran medialuna de hueso, y la calaverita sentada en ella."""
    ella = S['ella']; G_, a, f, n = EV._ejes_arma(); q = lambda h, x=0.0, z=0.0: G_ + a*h + f*x + n*z; M0, M1, M2, M3, M4, T1, T3, L0, L1, L2, L3, I0, I2 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T3', 'L0', 'L1', 'L2', 'L3', 'I0', 'I2'); m.en('Baston'); fr = uni(f*.55 - n*.84); fr = Z - a*np.dot(Z, a); fr = uni(fr); la = np.cross(a, fr); PI_ = .295
    aro_ = lambda h, r, g_: m.loft([ovalo(q(h + z), f, n, r*k, r*k, n=14, p=2, fase=.5) for z, k in ((-g_, .84), (-g_*.5, 1), (g_*.5, 1), (g_, .84))], met, 'Metal', jit=.02); q2 = lambda h, x, z=0.0: G_ + a*h + la*x + fr*z; mad = lo(L3, L1, .42) if not ella else lo(M4, M3, .5)
    if not ella:
        top = .62
        for e in (1, -1): hs = np.linspace(-1.02 + PI_, top, 40); m.tubo([q(h) + (f*math.cos(h*9 + (0 if e > 0 else math.pi)) + n*math.sin(h*9 + (0 if e > 0 else math.pi)))*(.0150 + .008*max(0, h - .35)/.27) for h in hs], [.0215 + .0030*math.sin(i*1.7 + e) for i in range(40)], mad, 'Madera', n=8, jit=.05)
        for h, t in ((-.36, 1.0), (.30, 2.4), (.44, .2), (-.52, 3.6)): o = f*math.cos(t) + n*math.sin(t); m.mechon(q(h) + o*.024, uni(o + a*.8), .085, .016, .012, L2, L1, arriba=a, mat='Madera', dobla=a*.4, quilla=.6, perfil=((0, 1), (.6, .6), (1, .1)), jit=.03, jit_p=0)
        # las raíces que aprietan la calavera por abajo y por los lados
        c = q2(.845, 0, .020); k = .50
        for t0, L in ((.0, 1), (math.pi, 1), (math.pi*.5, .8), (math.pi*1.5, .7)): o = la*math.cos(t0) + fr*math.sin(t0); P = [q(top - .10) + o*.022, q(top) + o*.050, q(top + .09) + o*.125, q(top + .20*L) + o*.158, q(top + .30*L) + o*.140]; m.tubo([curva([(i/4, z) for i, z in enumerate(P)], t) for t in np.linspace(0, 1, 13)], [float(np.interp(t, (0, .4, 1), (.026, .022, .004))) for t in np.linspace(0, 1, 13)], mad, 'Madera', n=7, jit=.04)
        craneo(m, c, fr, a, k); S['foco_h'] = float((c - G_) @ a)
        for e in (1, -1):                                                                                                 # los cuernos del báculo
            L = [c + la*e*.095 + a*.045 - fr*.060] + [c + la*e*x + a*y - fr*z for x, y, z in ((.190, .085, .070), (.262, .185, .072), (.272, .305, .066), (.215, .405, .056), (.110, .455, .046))]; P = [curva([(i/5, z) for i, z in enumerate(L)], t) for t in np.linspace(0, 1, 23)]; K = 22; m.tubo(P, [float(np.interp(i/K, (0, .15, .5, .85, 1), (.040, .043, .034, .016, .003)))*(1 + .07*math.sin(i*2.5)) for i in range(K + 1)], lambda u, k_, ce, nn: mz(hu_(u, k_, ce, nn), mz(M4, M2, ac(.4 + .5*nn[1])), ac((u - .45)*1.8)), 'Hueso', n=8, jit=.03)
            for i in (8, 12): d = uni(P[i + 1] - P[i - 1]); u_, v_ = marco(d)[:2]; r = float(np.interp(i/K, (0, .15, .5), (.040, .043, .034))); m.loft([ovalo(P[i] + d*z, u_, v_, r*g, r*g, n=10, p=2, fase=.5) for z, g in ((-.010, 1.0), (-.006, 1.2), (.006, 1.2), (.010, 1.0))], met, 'Metal', (False, False), jit=.02)
        m.en('Cubo') if 'Cubo' in m.piezas else m.pieza('Cubo', c.copy(), 'Baston'); c2 = c + a*.300 - fr*.050; m.piezas['Cubo'].update(pivote=c2.copy(), padre='Baston'); luna(m, c2, fr, a, .068)
        for n_, e, h in (('FarolB', -1, .115), ('Papeles', 1, .115)):
            if n_ in m.piezas:
                p = c + la*e*.262 + a*.185 - fr*.072 - a*.040 if e < 0 else q(.50) + la*.050; m.en(n_); m.piezas[n_].update(pivote=p.copy(), padre='Baston'); m.tubo([p, p - a*.055], [.0050]*2, met, 'Metal', n=4)
                if e < 0: frasco(m, p - a*.050, .92, 'VidM')
                else: [colmillo(m, p - a*.060 + la*g*.016, uni(-a + la*g*.30), .078, .0130) for g in (1, 0, -1)]; bola(m, p - a*.056, .018, lo(M3, M1), 'TelaS', n=8)
        m.en('Baston'); cordel(m, [q(h) for h in np.linspace(-.17, .19, 16)], .0385, [M1, M3], 'TelaS', n=8, paso=2.2); [aro_(h, .046, .013) for h in (-.19, .21)]
        for h in (-.42, .46): cordel(m, [q(h) + (f*math.cos(t) + n*math.sin(t))*.040 + a*.010*t/6.28 for t in np.linspace(0, 4*math.pi, 22)], .0085, [I2, L0], 'TelaS', n=5, paso=1.4)
        colmillo(m, q(-.99 + PI_), -a, .150, .034, gorro=True)
    else:
        top = .66; hs = np.linspace(-1.02 + PI_, top, 26); m.tubo([q(h) for h in hs], [.0225 + .0025*math.sin(i*1.9) for i in range(26)], mad, 'Madera', n=9, jit=.04); cordon(m, [q(h) + (f*math.cos(h*15) + n*math.sin(h*15))*.0255 for h in np.linspace(-.98 + PI_, top, 110)], .0055); cordel(m, [q(h) for h in np.linspace(-.15, .17, 14)], .0330, [T1, T3], 'TelaS', n=8, paso=2.2); [aro_(h, .041, .012) for h in (-.17, .19)]
        for h in (-.42, .42): o_ = [ovalo(q(h + z), f, n, .034*w, .034*w, n=10, p=2.2, fase=.5) for z, w in ((-.050, .8), (-.036, 1.1), (0, .85), (.036, 1.1), (.050, .8))]; m.loft(o_, hu_, 'Hueso', jit=.03); [m.gema(q(h) + (f*math.cos(t) + n*math.sin(t))*.030, f*math.cos(t) + n*math.sin(t), .012, .010, W1, 'VidV', n=6) for t in (0, 2.1, 4.2)]
        aro_(top, .046, .016); c = q2(top + .235, 0); medialuna(m, c, fr, a, .235, .100, .036, abre=34, K=30); m.en('Cubo'); c2 = c + a*.012 + fr*.004; m.piezas['Cubo'].update(pivote=c2.copy(), padre='Baston'); craneo(m, c2 - a*.022, fr, a, .330); luna(m, c2 + a*.172, fr, a, .042); S['foco_h'] = float((c2 - G_) @ a); m.en('Baston')
        for t in (-90, -58, -122, -26, -154): o = la*math.cos(rad(t)) + a*math.sin(rad(t)); m.gema(c + o*.196 + fr*.028, fr, .015, .012, W1, 'VidV' if t in (-90, -26, -154) else 'VidM', n=7)
        for e in (1, -1):                                                                                                 # las alitas de polilla que nacen del aro
            for (d, L, w) in (((.80, .62), .190, .052), ((1.0, -.02), .150, .044)): x, zn = recta(q2(top + .012, e*.030), uni(la*e*d[0] + a*d[1]), fr, L, 8, .06, 0); pico(m, x, zn, w, _menta()[1:4] + (M2,), filo=.0045, cana=.0040, pf=((0, .25), (.35, .8), (.68, 1), (.88, .7), (1, .2)), mat='Ala'); m.gema(x[5] + zn[5]*.012, zn[5], .013, .008, W1, 'VidV', n=7)
        for i in range(4):
            n_ = f'Campana{i}'
            if n_ not in m.piezas: continue
            p = c + la*(-.225 + .15*i) + a*(-.075 if i in (0, 3) else -.255) + fr*(.0 if i in (0, 3) else .030); m.en(n_); m.piezas[n_].update(pivote=p.copy(), padre='Baston'); L = .070 if i in (0, 3) else .055; m.tubo([p, p - a*L], [.0035]*2, met, 'Metal', n=4)
            if i in (0, 3): m.gema(p - a*(L + .022), -a, .015, .028, W1, 'VidV', n=6)
            else: colmillo(m, p - a*L, -a, .060, .0115, gorro=True)
        m.en('Baston'); m.loft([ovalo(q(h + PI_), f, n, r, r, n=9, p=2, fase=.5) for h, r in ((-1.18, .003), (-1.10, .020), (-1.04, .032), (-.99, .032), (-.97, .026))], hu_, 'Hueso', jit=.02); aro_(-.975 + PI_, .034, .010)
        for j, (h, t0) in enumerate(((top - .035, 1.0), (top - .035, 4.0))):                                               # las cintas
            o = f*math.cos(t0) + n*math.sin(t0); P = [q(h) + o*(.028 + .070*math.sin(t*3.0)) - a*.26*t + la*.03*math.sin(t*5 + j) for t in np.linspace(0, 1, 11)]; pico(m, P, [uni(np.cross(a, o))]*11, .024, (M3, M2, M1, M0), filo=None, pf=((0, .6), (.5, 1), (.92, 1), (1, .1)))

# ------------------------------------------------------------------------------ RAREZAS
def epico(m, E, viste):
    """Cristales de alma que brotan de los hombros y de la frente, y giran alrededor de la calavera del báculo."""
    ella = S['ella']; cr = lambda p, d, L, w, mt: EV.cristal(m, p, d, L, w, mt)
    def hombros_():
        en = S['en_hombros']
        for l, a0, sg in (('D', 90, 1), ('I', 270, -1)):
            m.en('TulipanH' + l)
            for i in range(5): p, n = en(a0 + (i - 2)*20, .98); cr(p + n*.014, uni(n + V(sg*.40, .10 + .22*(i % 2), 0)), .130 + .050*(i % 2), .025, 'VidM' if i % 2 else 'VidV')
    def frente():
        m.en('DiademaA')
        for sg in (1, -1):
            for i, l in enumerate((34, 50, 64)): p = _casco(sg*l, 0)*0 + S['O_casco'] + R.casco_d(sg*l, 92 + 6*i)*(R.S['r_casco'](sg*l, 92 + 6*i) + .040); n = uni(p - S['O_casco']); cr(p, uni(n*.8 + Y*.8), .150 - .022*i, .022 - .003*i, 'VidM' if i % 2 == 0 else 'VidV')
    def punta():
        G_, a, f, n = EV._ejes_arma(); c = G_ + a*(S['foco_h'] + (.300 if not ella else .0)); m.pieza('OrbitaA', c.copy(), 'Baston')
        for i in range(6): t = 2*math.pi*i/6 + .4; o = f*math.cos(t) + n*math.sin(t); cr(c + o*(.215 if not ella else .275) - a*.05, a, .105, .018, 'VidM' if i % 2 else 'VidV')
    viste(m, 'armadura_epico', hombros_); viste(m, 'casco_epico', frente); viste(m, 'arma_epico', punta)
def lobo_luz(m, c, f, u, k, pe=1.0):
    """Un lobo de la manada fantasma: la cabeza oscura por dentro, con los bordes, los dientes y los ojos encendidos, y el cuello que se deshace en llamas."""
    f = uni(f); u = uni(u - f*np.dot(u, f)); s = np.cross(u, f); q = lambda x, y, z: c + (s*x + u*y + f*z)*k; o = lambda z, w, h, y, n=10: np.array([q(math.cos(t)*w, y + math.sin(t)*h, z) for t in (2*math.pi*(i + .5)/n for i in range(n))])
    m.loft([o(-.50, .20, .25, -.14), o(-.34, .28, .31, -.05), o(-.12, .27, .26, .03), o(.04, .205, .19, .05), o(.13, .125, .120, .02), o(.34, .100, .085, -.01), o(.48, .080, .066, -.015), o(.54, .04, .033, -.01)], W1, 'LoboO', jit=0, jit_p=0)
    m.loft([o(.00, .14, .05, -.22), o(.12, .095, .045, -.255), o(.28, .070, .035, -.265), (o(.38, .040, .022, -.250))], W1, 'LoboO', jit=0, jit_p=0)
    filo = lambda L, r, mt='LoboP': m.tubo([curva([(i/(len(L) - 1), q(*z)) for i, z in enumerate(L)], t) for t in np.linspace(0, 1, 4*len(L))], [r*k*max(.25, math.sin(math.pi*(i + .6)/(4*len(L)))**.6) for i in range(4*len(L))], W1, mt, n=5, jit=0, jit_p=0)
    filo([(0, .250, -.42), (0, .310, -.20), (0, .265, .02), (0, .150, .12), (0, .085, .32), (0, .050, .50)], .020)                                  # el lomo de la cara
    for e in (1, -1):
        filo([(e*.10, .235, -.02), (e*.205, .200, .03), (e*.250, .095, .02), (e*.215, -.02, .06)], .024); filo([(e*.120, -.085, .10), (e*.105, -.070, .26), (e*.082, -.060, .42), (e*.030, -.050, .53)], .017); filo([(e*.265, -.10, -.18), (e*.180, -.175, .00), (e*.100, -.220, .14), (e*.066, -.232, .28), (e*.020, -.230, .39)], .015)
        d = uni(s*e*.62 + f*.66 + u*.30); m.gema(q(e*.142, .090, .125), d, .060*k, .030*k, W1, 'LuzQ', n=7); m.gema(q(e*.146, .092, .135), d, .030*k, .034*k, W1, 'VidW', n=6)
        x, zn = recta(q(e*.155, .200, -.10), uni(u + s*e*.32 - f*.22), uni(f + s*e*.35), .36*k, 6, 0); pico(m, x, zn, .100*k, (W1, W1), g=.3, pf=((0, .9), (.3, 1), (.7, .52), (1, .02)), mat='LoboO', filo=None); [m.tubo([x[i] + (np.cross(zn[i], uni(x[-1] - x[0])))*g_*.100*k*w for i, w in enumerate((.9, .97, .80, .52, .28, .02))], [.013*k]*6, W1, 'LoboP', n=4, jit=0) for g_ in (1, -1)]
        for z, L in ((.45, .115), (.36, .060), (.28, .055), (.20, .05)): m.gema(q(e*(.070 + .10*(.45 - z)), -.080 - L*.4, z), -u, .017*k, L*.62*k, W1, 'LuzQ', n=5)
        for z, L in ((.34, .085), (.25, .045)): m.gema(q(e*.054, -.215 + L*.3, z), u, .014*k, L*.6*k, W1, 'LuzQ', n=5)
        for j, (x_, y, z, L, a) in enumerate(((.25, .06, -.24, .46, .20), (.25, -.10, -.26, .56, -.10), (.20, -.24, -.28, .60, -.40), (.17, .20, -.32, .44, .50), (.27, -.02, -.10, .30, .05))): m.mechon(q(e*x_, y, z), uni(-f*.9 + s*e*.42 + u*a), L*k*pe, .105*k, .050*k, W1, W1, arriba=u, dobla=u*.35, mat=('LoboP', 'LoboO')[j % 2], quilla=.5, perfil=((0, .7), (.3, 1), (.7, .5), (1, 0)), jit=0, jit_p=0)
    for j, (y, z, L, a) in enumerate(((.27, -.24, .46, .62), (-.34, -.36, .66, -.42), (.06, -.46, .66, .10), (-.14, -.48, .74, -.15))): m.mechon(q(0, y, z), uni(-f + u*a), L*k*pe, .140*k, .07*k, W1, W1, arriba=u, dobla=u*.30, mat='LoboO' if j % 2 else 'LoboP', quilla=.5, perfil=((0, .7), (.3, 1), (.7, .5), (1, 0)), jit=0, jit_p=0)
    m.gema(q(0, .030, .540), f, .038*k, .03*k, W1, 'LoboP', n=6)
def legendario(m, E, viste):
    """El eclipse: la luna se come al sol detrás de la cabeza, con su corona de fuego verde; y dos lobos de la manada fantasma salen de la espalda."""
    ella = S['ella']; k0 = 1.0 if not ella else .92
    def eclipse():
        c = S['HC'] + V(0, .200, -.400); m.piezas['Aureola'].update(pivote=c.copy(), padre='Cabeza') if 'Aureola' in m.piezas else m.pieza('Aureola', c.copy(), 'Cabeza'); m.en('Aureola'); q = lambda r, t, z=0.0: c + (X*math.sin(t) + Y*math.cos(t))*r*k0 + Z*z
        for r, g, mt in ((.560, .0200, 'LuzQ'), (.600, .0110, 'LuzP')): h = [q(r, 2*math.pi*i/60) for i in range(60)]; m.tubo(h + h[:2], [g]*62, W1, mt, n=6, jit=0, jit_p=0)
        medialuna(m, c - Y*.0, Z, uni(X*.55 + Y), .555*k0, .115, .030, abre=30, K=44)
        for i in range(24):
            t = 2*math.pi*(i + .5)/24; o = uni(q(1, t) - c); L = (.300, .150, .215, .130)[i % 4]*k0; w = (.052, .034, .042, .030)[i % 4]
            for z in (1,): x, zn = recta(q(.605, t), o, Z, L, 7, 0, .22*(1 if i % 2 else -1)); pico(m, x, zn, w, (W1, W1), pf=((0, .9), (.3, 1), (.6, .55), (1, .02)), g=.35, mat='LuzP' if i % 2 else 'LuzQ')
        for i in range(6): t = 2*math.pi*i/6; runa(m, q(.500, t, .034), Z, uni(q(1, t) - c), .040, i, 'LuzQ')
    def manada():
        for l, sg in (('D', 1), ('I', -1)): c = V(sg*(.690 if not ella else .700), 1.800 if not ella else 1.850, -.270 if not ella else -.120); n_ = 'AlaLuz' + l; m.pieza(n_, V(sg*.20, 1.32, -.36), 'Torso'); lobo_luz(m, c, uni(V(sg*.50, .10, .86)), Y, .56*k0)
    def tobillos():
        for l, sg in (('D', 1), ('I', -1)):
            b = S['TOBILLO']*V(sg, 1, 1) + V(sg*.115, .020, -.060); m.en('BabuchaP' + l)
            for i in range(5): t = rad(-70 + 52*i); d = V(sg*math.cos(t), 0, -math.sin(t) - .2); llama(m, b*V(1, 1, 1) + d*V(.05, 0, .06), uni(Y + d*.55), .17 + .04*(i % 2))
    def arma():
        G_, a, f, n = EV._ejes_arma(); c = m.piezas['OrbitaA']['pivote']; m.en('OrbitaA'); r = .270 if not ella else .330; h = [c + (f*math.cos(t) + n*math.sin(t))*r + a*.040*math.sin(2*t) for t in np.linspace(0, 2*math.pi, 40, endpoint=False)]; m.tubo(h + h[:2], [.0070]*42, W1, 'LuzQ', n=5, jit=0)
        for i in range(8): t = 2*math.pi*i/8; o = f*math.cos(t) + n*math.sin(t); llama(m, c + o*r + a*.040*math.sin(2*t), uni(a + o*.45), .120 if i % 2 else .085)
    viste(m, 'casco_legendario', eclipse); viste(m, 'armadura_legendario', manada); viste(m, 'zapatos_legendario', tobillos); viste(m, 'arma_legendario', arma)
