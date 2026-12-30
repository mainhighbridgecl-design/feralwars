"""Lo que se pone el Angora clérigo, él y ella, por ranuras: casco, armadura, pantalones, zapatos y arma (el bastón). Se arma en reposo, sobre la piel de verdad.

La raza viene de Ankara, y de esa tierra sale todo: los tulipanes, los azulejos, las cuentas de vidrio con forma de ojo y las lámparas de mosaico de colores.
Y es el que cura con luz: por eso lleva alas de plumas en vez de capa. El emblema de los dos junta las dos cosas: un tulipán hecho de tres plumas.
  Él: caftán azul abierto sobre túnica de marfil, alas blancas plegadas que terminan en azul, diadema de oro con el tulipán. Su bastón es un cayado del que cuelga una lámpara de mosaico encendida.
  Ella: la falda es un tulipán dado vuelta, de pétalos rosados con filo de oro; mangas de pétalos, tiara con flequillo de monedas. Su bastón termina en un tulipán de vidrio con la luz adentro.
Lo de siempre sigue: blanco, azul y oro (él), rosado y magenta (ella), y el bastón.
"""
import math, random
from contextlib import contextmanager
import numpy as np
from scipy.spatial import cKDTree
import mau_cuerpo as B, negro_ropa as T, esfinge as G, esfinge_ropa as R, esfinge2_ropa as R2, esfinge_cuerpo as C, esfinge_vivo as EV
from prismas import *
from placas import linea
from raton_ladron import bola, aro, disco
from escultura import malla, normales, pano, cordel
X, Y, Z, S = G.X, G.Y, G.Z, G.S
W1, t_, ac, met, cordon = T.W1, T.t_, T.ac, T.met, T.cordon
rad = math.radians; sm = C.sm

# ------------------------------------------------------------------------------ colores
_q = lambda *h: tuple(rgb(x) for x in h)
def paleta():
    oro = _q('#fff6c4', '#ffd45c', '#dd952a', '#80501a')
    if not S['ella']: return dict(M=_q('#6fa8ff', '#2b66dc', '#1b469f', '#122d6a', '#0a1a40'), T=_q('#97f4ea', '#2fc0c0', '#15808d', '#0c4a56'), L=_q('#b8835a', '#7f5231', '#54341f', '#2f1c12'), I=_q('#ffffff', '#f7ecd4', '#d8c39d', '#978060'), G=oro)
    return dict(M=_q('#ffb3d3', '#f7629f', '#cc3b84', '#87265d', '#4b1438'), T=_q('#a8f5e2', '#42ccb4', '#1f8f84', '#125250'), L=_q('#e8b7a0', '#b87862', '#7f4c40', '#472923'), I=_q('#ffffff', '#fdeee6', '#e3c6bb', '#a5827c'), G=oro)
@contextmanager
def tonos():
    with T.con_tonos(**paleta()): yield
CORAL = _q('#ffb08c', '#f4573f', '#c22f34', '#701722'); NOCHE = _q('#3a6be0', '#1a3f9a', '#10245c')
def plumas_():                                                                                                            # de la raíz a la punta
    return _q('#ffffff', '#ffffff', '#cfe2fb', '#6aa2ee', '#2456c4') if not S['ella'] else _q('#ffffff', '#fffafc', '#ffd6e4', '#fb8fba', '#d3478d')
def materiales(m):
    for n, r in (('TelaP', .85), ('TelaS', .75), ('Pluma', .7), ('Flor', .8), ('Madera', .5)): m.material(n, (.56, .56, .56), rug=r)
    V_ = lambda n, b, e, f=1.0: m.material(n, b, emis=e, fuerza=f, rug=.25)
    V_('VidA', (.16, .09, .01), (1.0, .58, .08)); V_('VidC', (.16, .03, .02), (1.0, .17, .09)); V_('VidT', (.02, .13, .13), (.06, .80, .74)); V_('VidB', (.02, .06, .18), (.05, .28, 1.0)); V_('VidR', (.16, .04, .09), (1.0, .26, .54)); V_('VidW', (.16, .15, .12), (1.0, .93, .74), 1.05); V_('LamA', (.20, .10, .01), (1.0, .50, .05), .62); V_('LamC', (.20, .03, .02), (1.0, .10, .05), .62); V_('LamT', (.02, .16, .16), (.03, .72, .66), .62); V_('LamB', (.02, .07, .24), (.03, .20, 1.0), .66); V_('Gema', (.16, .09, .01), (1.0, .58, .08)); V_('LuzP', (.10, .12, .16), (.42, .72, 1.0) if not S['ella'] else (1.0, .42, .70), .95); V_('LuzQ', (.16, .13, .06), (1.0, .82, .40), .95)
def grad(L, u): x = min(len(L) - 1.001, max(0, u)*(len(L) - 1)); i = int(x); return mz(L[i], L[i + 1], x - i)
def tn(a, b, k=.42): return lambda c, n, u, v: mz(a, b, ac(k + .42*n[1] + .22*n[2]))                                       # para mallas y paños
def lo(a, b, k=.42): return lambda u, q, c, n: mz(a, b, ac(k + .46*n[1] + .22*n[2]))                                       # para lofts
def ella_(a, b): return b if S['ella'] else a

# ------------------------------------------------------------------------------ las formas que se repiten
def petalo(m, p, d, n, L, w, rizo=0.0, cols=None, g=.36, mat='Flor', K=9, cae=0.0, filo=None, pf=((0, .50), (.12, .82), (.34, 1.0), (.60, .78), (.82, .38), (1, .012))):
    """Pétalo de tulipán otomano: almendrado y con la punta fina, que se riza hacia un lado. cae: cuánto se dobla sobre n."""
    d = uni(d); n = uni(n - d*np.dot(n, d)); s = np.cross(n, d); a, b = cols or (t_('G2'), t_('G0')); lat = lambda t: rizo*L*(.30*max(0, t - .30)**1.5 - .05*math.sin(math.pi*t)); P = [p + d*L*t + s*lat(t) + n*L*cae*t*t for t in np.linspace(0, 1, K)]; se = []; xs, ys = zip(*pf)
    for i, q in enumerate(P): dd = uni(P[min(K - 1, i + 1)] - P[max(0, i - 1)]); ss = uni(np.cross(n, dd)); nn = np.cross(dd, ss); f = float(np.interp(i/(K - 1), xs, ys)); se.append(np.array([q + ss*w*f, q + nn*w*g*f, q - ss*w*f, q - nn*w*g*.45*f]))
    m.loft(se, (lambda u, k, c, nn: mz(a, b, ac(.38 + .42*nn[1] + .25*(nn @ n)))) if mat[:3] != 'Vid' else W1, mat, jit=.02, jit_p=0)
    if filo: [cordon(m, [q + (se[i][e] - q)*1.0 for i, q in enumerate(P)], filo) for e in (0, 2)]
    return P[-1]
def tulipan(m, c, n, u, k, cols=None, vidrio='VidC', tallo=0.0, hojas=True):
    """El emblema: un tulipán que son tres plumas. c: donde nace la flor; k: su alto."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); a, b = cols or (t_('G2'), t_('G0')); mt = 'Metal' if cols is None else 'Flor'
    for e in (1, -1): petalo(m, c + s*e*k*.10 + n*k*.010, uni(u + s*e*.40), n, k*.98, k*.20, -1.15*e, (a, b), mat=mt)
    petalo(m, c + n*k*.045, u, n, k*.98, k*.235, 0, (a, b), mat=mt)
    petalo(m, c + n*k*.115 + u*k*.12, u, n, k*.56, k*.105, 0, None, mat=vidrio) if vidrio else None
    m.loft([ovalo(c + u*k*h, s, n, k*r, k*r*.55, n=10, p=2.1, fase=.5) for h, r in ((-.13, .05), (-.09, .15), (.00, .245), (.08, .20))], met if cols is None else lo(t_('T3'), t_('T1')), 'Metal' if cols is None else 'Flor', jit=.02)
    if tallo:
        m.tubo([c - u*k*.10, c - u*k*(.10 + tallo*.5) + s*k*.03, c - u*k*(.10 + tallo)], [k*.035]*3, met if cols is None else t_('T1'), 'Metal' if cols is None else 'Flor', n=5, jit=.02)
        if hojas: [petalo(m, c - u*k*(.06 + tallo), uni(u*.72 + s*e*.9), n, k*(.62 + tallo*.4), k*.105, -.9*e, (t_('G2'), t_('G0')) if cols is None else (t_('T3'), t_('T1')), mat=mt, K=7) for e in (1, -1)]
def tulipluma(m, c, n, u, k, cols):
    """El tulipán de tres plumas de verdad, con su filo de oro: la del medio adelante y las otras dos abiertas y rizadas hacia afuera."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n)
    for e in (1, -1): x, zn = recta(c + s*e*k*.075, uni(u + s*e*.62 - n*.10), n, k*.86, 9, -.10, -.34*e if np.cross(n, u) @ s > 0 else .34*e); pluma(m, x, zn, k*.150, cols[1], filo=.0055, cana=.0050, g=.24, pf=((0, .5), (.18, .88), (.42, 1.0), (.68, .74), (.88, .32), (1, .02)))
    x, zn = recta(c + n*k*.050, uni(u - n*.10), n, k, 9, -.08); pluma(m, x, zn, k*.185, cols[0], filo=.0060, cana=.0060, g=.26, pf=((0, .5), (.18, .88), (.42, 1.0), (.68, .74), (.88, .32), (1, .02)))
def nazar(m, c, n, r, arriba=Y, mat='Flor', cols=None):
    """La cuenta de vidrio con forma de ojo: azul, blanco, y el centro del color de uno de los suyos."""
    n = uni(n); a, b = marco(n, arriba)[:2]; o = lambda k, h: ovalo(c + n*h*r, a, b, r*k, r*k, n=14, p=2, fase=.5); ce = cols or (rgb('#6fd0ff'), rgb('#2f8fe8'))
    m.loft([o(1.18, -.10), o(1.24, .16), o(1.04, .30)], met, 'Metal', (True, True), jit=.02)
    for k0, k1, h0, h1, A, B_ in ((1.02, .96, .24, .40, NOCHE[1], NOCHE[0]), (.70, .64, .38, .50, rgb('#d8e4ee'), rgb('#ffffff')), (.48, .42, .48, .60, ce[1], ce[0]), (.24, .16, .58, .68, rgb('#0c1026'), rgb('#1c2348'))): m.loft([o(k0, h0), o(k0, (h0 + h1)/2), o(k1, h1)], lo(A, B_, .5), mat, (False, True), jit=.02, jit_p=0)
def rombo(m, p, n, u, k, cols=None, mat='Metal', h=.007):
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); a, b = cols or (t_('G2'), t_('G0')); m.loft([np.array([p + u*k*f + n*z, p + s*k*.62*f + n*z, p - u*k*f + n*z, p - s*k*.62*f + n*z]) for f, z in ((1, 0), (.95, h*.7), (.35, h*1.5))], lo(a, b, .5) if mat[:3] != 'Vid' else W1, mat, (False, True), jit=.02, jit_p=0)
def gota(m, p, d, r, L, mat='VidA'): m.gema(p + uni(d)*L*.5, uni(d), r, L*.5, W1, mat, n=6)
def borla(m, p, L, cols, r=.026, d=-Y): d = uni(d); a, b = marco(d)[:2]; m.loft([ovalo(p + d*h, a, b, r*k, r*k, n=9, p=2, fase=.5) for h, k in ((0, .45), (.010, .95), (.030, .95), (.040, .60))], met, 'Metal', jit=.02); [m.tubo([p + d*.034 + o*r*.45, p + d*(.034 + L*.5) + o*r*1.0, p + d*(.034 + L) + o*r*.75], [r*.36, r*.36, r*.10], lo(*cols), 'TelaS', n=4, jit=.05) for o in (a*math.cos(t) + b*math.sin(t) for t in np.arange(7)*2*math.pi/7)]

class Sup:
    """Una tela en grilla leída en cualquier punto: f(fila, columna, cuánto afuera) -> punto y normal."""
    def __init__(s, Q, ref, lados=None): s.Q = np.asarray(Q, float); s.ref = ref; s.lados = lados; s.F, s.C = s.Q.shape[:2]
    def p(s, y, x):
        lo_, hi = (0, s.C - 1) if s.lados is None else next(l for l in s.lados if l[0] - .5 <= x <= l[1] + .5); x = min(hi, max(lo_, x)); q = EV.catmull(s.Q, y, x, lo_, hi)
        if y > s.F - 1: a = EV.catmull(s.Q, s.F - 1.01, x, lo_, hi); q = a + (a - EV.catmull(s.Q, s.F - 2.0, x, lo_, hi))*(y - s.F + 1)
        return q
    def __call__(s, y, x, k=0.0):
        e = .25; q = s.p(y, x); a = s.p(min(s.F - 1, y + e), x) - s.p(max(0, y - e), x); b = s.p(y, x + e) - s.p(y, x - e); n = np.cross(a, b); n = n/max(1e-9, np.linalg.norm(n)); r = s.ref(q); n = n if n @ r > 0 else -n; return q + n*k, n
def tela_en(m, f, xs, ys, k, g, col, mat, dorso=None, borde=None):
    """Un paño sobre la superficie f. xs: columnas; ys(i): las filas de esa columna; k(y, x): cuánto afuera."""
    P, N = [], []
    for j in range(len(ys(0))):
        z = [f(ys(i)[j], x, k(ys(i)[j], x)) for i, x in enumerate(xs)]; P.append([q[0] for q in z]); N.append([q[1] for q in z])
    P, N = np.array(P), np.array(N); pano(m, P, N, g, col, mat, dorso=dorso, borde=borde, jit=.03); return P, N
def pluma(m, L_, N_, w, cols=None, mat='Pluma', g=.16, cana=.0042, pf=((0, .40), (.10, .74), (.30, .96), (.60, 1.0), (.82, .80), (.94, .46), (1, .06)), filo=None):
    """Una pluma por una línea de puntos con sus normales: dos barbas en techo de dos aguas y la caña de oro."""
    K = len(L_); xs, ys = zip(*pf); se = []; cols = cols or plumas_(); T_ = np.linspace(0, 1, K)
    for i, t in enumerate(T_): d = uni(L_[min(K - 1, i + 1)] - L_[max(0, i - 1)]); n = uni(N_[i] - d*np.dot(N_[i], d)); s = np.cross(n, d); f = float(np.interp(t, xs, ys))*w; se.append(np.array([L_[i] + s*f, L_[i] + n*w*g*(1 if f > w*.2 else .3), L_[i] - s*f, L_[i] - n*w*.05]))
    m.loft(se, lambda u, k, c, n: grad(cols, u)*(.86 + .20*ac(.45 + .5*n[1] + .3*abs(n[2]))), mat, jit=.02, jit_p=.03)
    if cana: q = int(K*.80); m.tubo([se[i][1] + (se[i][1] - L_[i])*.10 for i in range(q + 1)], [cana*(1 - .75*i/q) for i in range(q + 1)], met, 'Metal', n=4, jit=.02)
    if filo: [cordon(m, [se[i][e] for i in range(K)], filo) for e in (0, 2)]
def recta(p, d, n, L, K=7, dobla=0.0, lado=0.0): d = uni(d); n = uni(n - d*np.dot(n, d)); s = np.cross(n, d); return [p + d*L*t + n*L*dobla*t*t + s*L*lado*t*t for t in np.linspace(0, 1, K)], [uni(n - d*2*dobla*t) for t in np.linspace(0, 1, K)]

# ------------------------------------------------------------------------------ PANTALONES: la falda, la faja y lo que cuelga
_af = lambda q: V(q[0], 0, q[2] + .02)
def falda_(): return Sup(EV.FALDA['X0'], _af)
def cenefa(m, f, y, xs, k, alto, cols):
    """La guarda de azulejo: tulipanes y rombos, uno y uno."""
    for i, x in enumerate(xs):
        p, n = f(y(x) - .10, x, k(y(x), x)); up = uni(f(y(x) - .6, x)[0] - f(y(x) + .1, x)[0])
        if i % 2 == 0: tulipan(m, p - up*alto*.30, n, up, alto*.86, cols, None, .25, False)
        else: rombo(m, p + up*alto*.10, n, up, alto*.30, (t_('T2'), t_('T0')), 'Flor'); rombo(m, p + up*alto*.10 + n*.008, n, up, alto*.14)
def pantalones(m, E):
    ella = S['ella']; f = falda_(); M0, M1, M2, M3, M4, T0, T1, T2, T3, I0, I1, I2, I3, G0, G1, G2 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3', 'I0', 'I1', 'I2', 'I3', 'G0', 'G1', 'G2')); n0 = set(m.piezas); sale = lambda y: .010 + (.092 if not ella else .105)*(y/8)**1.35
    # la túnica de abajo, plisada, de marfil
    m.pieza('TunicaA', (0, 0, 0), G.NOMBRE); np_ = 22 if not ella else 30; NX = np_*4 + 1; xs = np.linspace(0, 16, NX); pl = lambda x: math.cos(x/16*2*math.pi*np_); y1 = 8.55 if not ella else 8.50; hb = .900
    k0 = lambda y, x: sale(y) + (.010 + .010*y/8)*pl(x)
    def ca(c, n, u, v): z = ac(.44 + .30*n[1] + .10*abs(n[2]) + .20*pl(v*16)); return mz(mz(I2, I1, .45), I0, z) if u < hb else mz(T3, T1, z) if u < .955 else mz(G2, G0, z)
    tela_en(m, f, xs, lambda i: np.linspace(0, y1, 14), k0, .010, ca, 'TelaP', dorso=lambda c, n, u, v: mz(*((T3, T1) if not ella else (M3, M1)), ac(.42 + .22*n[1] + .30*pl(v*16))))          # el forro se le ve al correr
    cordon(m, [f(y1*hb, x, k0(y1*hb, x) + .012)[0] for x in xs[::2]], .0075)
    if not ella:
        # el caftán: dos hojas abiertas adelante, con guarda de azulejos y forro turquesa
        for l, (a, b) in enumerate(((0.0, 6.35), (9.65, 16.0))):
            n_ = f'Caftan{l}'; m.pieza(n_, (0, 0, 0), G.NOMBRE); xs = np.linspace(a, b, 27); fr = lambda x: abs(x - 8); y1_ = lambda x: 7.55 - 1.45*ss_((3.4 - fr(x))/2.0) - .22*(1 - abs(math.cos(math.pi*(x - a)/(b - a)*5))); kk = lambda y, x: sale(y)*1.25 + .030 + .012*(y/8)*math.cos(x*2.6)
            col = lambda c, n, u, v: mz(M3, M1, ac(.40 + .36*n[1] + .22*n[2] + .14*math.cos(v*(b - a)*2.6))) if u < .74 else mz(I2, I0, ac(.52 + .4*n[1] + .2*n[2]))
            P, N = tela_en(m, f, xs, lambda i: np.linspace(0, y1_(xs[i]), 15), kk, .014, col, 'TelaS', dorso=lambda c, n, u, v: mz(T3, T2, .5)); K_ = len(P)
            en = lambda u: np.array([mz(P[int(u*(K_ - 1.001))][j], P[int(u*(K_ - 1.001)) + 1][j], u*(K_ - 1) % 1) + N[int(u*(K_ - 1.001))][j]*.016 for j in range(P.shape[1])])
            for u, r in ((.735, .0085), (.755, .0045), (.985, .0125)): cordon(m, list(en(u)), r)
            for j in (0, P.shape[1] - 1): cordon(m, [P[i, j] + N[i, j]*.010 for i in range(K_)], .0120)
            for i in range(9):
                j = 1.6 + i*(P.shape[1] - 4.2)/8; j0 = int(j); q = lambda u: (lambda A: mz(A[j0], A[j0 + 1], j - j0))(en(u)); p, n = q(.945), N[int(.9*(K_ - 1))][j0]; up = uni(q(.80) - q(.96)); h = float(np.linalg.norm(q(.77) - q(.97)))
                if i % 2 == 0: tulipan(m, p + up*h*.18, n, up, h*.78, (CORAL[2], CORAL[1]), None, .22, True)
                else: rombo(m, p + up*h*.42, n, up, h*.34, (T3, T1), 'Flor'); rombo(m, p + up*h*.42 + n*.006, n, up, h*.17)
            for i in range(4):                                                                                            # tulipanes de oro bordados en el azul
                for j in range(3 + i % 2): x = a + (b - a)*(j + .5 + .0*(i % 2))/(3 + i % 2); y = 1.55 + 1.05*i; (lambda z: tulipan(m, z[0], z[1], uni(f(y - .6, x)[0] - z[0]), .050, None, None, .5, True) if y < y1_(x)*.70 else None)(f(y, x, kk(y, x) + .016))
        plumas_falda(m, f, sale)
    else: falda_tulipan(m, f, sale)
    estola(m, f, sale)
    for n in [q for q in m.orden if q not in n0]: EV.de_falda(m, n)
    faja(m, E); colgantes(m, E); bombachos(m, E)
def ss_(x): x = min(1, max(0, x)); return x*x*(3 - 2*x)
def plumas_falda(m, f, sale):
    """Una vuelta corta de plumas sobre las caderas, como un ala que lo abraza."""
    m.pieza('PlumasF', (0, 0, 0), G.NOMBRE); M0, M1, M2, M3, T0, T1, T2, I0 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'T0', 'T1', 'T2', 'I0'))
    for j, (y0, L, w, co) in enumerate(((.9, 1.75, .056, (T2, T1, T0, rgb('#e8fffb'))), (.25, 1.55, .054, (rgb('#b9d3f6'), I0, I0, rgb('#a9cdf8'))))):
        for a, b in ((.25, 6.0), (10.0, 15.75)):
            n_ = 10 - j
            for i in range(n_): x = a + (b - a)*(i + .5)/n_; e = np.linspace(0, 1, 6); z = [f(y0 + L*t, x + (x - 8)*.030*t, sale(y0 + L*t)*1.3 + .052 + .012*j + .006*(i % 2) + .010*t) for t in e]; pluma(m, [q[0] for q in z], [q[1] for q in z], w, co, filo=.0038, cana=.0034)
def falda_tulipan(m, f, sale):
    """La falda de ella: un tulipán dado vuelta. Tres vueltas de pétalos grandes con el filo de oro, montados."""
    M0, M1, M2, M3, M4, T1, T3, I0, I2, G0 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T3', 'I0', 'I2', 'G0'))
    capas = ((0.0, 7.95, ((1.5, 1.60), (4.55, 1.60), (11.45, 1.60), (14.5, 1.60)), .024, (M4, M3, M2, M1)), (0.0, 7.05, ((-.1, 1.55), (3.05, 1.65), (6.0, 1.50), (10.0, 1.50), (12.95, 1.65), (16.1, 1.55)), .044, (M2, M1, rgb('#ff8fba'), rgb('#ffc6da'), rgb('#ffe3ec'))), (0.0, 4.10, ((1.5, 1.40), (4.5, 1.40), (11.5, 1.40), (14.5, 1.40)), .062, (rgb('#ffffff'), rgb('#fff0f4'), rgb('#ffb3d0'), M1, M2)))
    for c_, (y0, y1, L, ka, co) in enumerate(capas):
        for i, (xc, an) in enumerate(L):
            n_ = f'Petalo{c_}_{i}'; m.pieza(n_, (0, 0, 0), G.NOMBRE); NU, NV = 15, 13; P, N = [], []
            for a in range(NU):
                t = a/(NU - 1); an_ = an*float(np.interp(t, (0, .25, .55, .80, .93, 1), (.62, .92, 1.0, .80, .46, .02))); fi = []
                for b in range(NV): z = 2*b/(NV - 1) - 1; y = y0 + (y1 - y0)*t; x = min(16, max(0, xc + z*an_)); fi.append(f(y, x, sale(y)*1.30 + ka + .050*t**3 + .016*(1 - z*z)*(1 - .6*t) + .014*abs(z)**3*t - .006*z*(1 if xc < 8 else -1)))
                P.append([q[0] for q in fi]); N.append([q[1] for q in fi])
            P, N = np.array(P), np.array(N); nerv = lambda v: .10*math.exp(-((v - .5)/.05)**2) - .07*abs(math.cos(v*math.pi*4)); pano(m, P, N, .013, lambda c, n, u, v: grad(co, u*1.02 + .05)*(.86 + .18*ac(.4 + .5*n[1] + .3*n[2]) + nerv(v)), 'TelaS', dorso=lambda c, n, u, v: mz(M4, M2, u), borde=G0, jit=.02)
            bo = [P[a, 0] + N[a, 0]*.007 for a in range(NU)] + [P[a, -1] + N[a, -1]*.007 for a in range(NU - 2, -1, -1)]; cordon(m, bo, .0110)
            for a in range(2, NU - 5, 3): p = P[a, NV//2] + N[a, NV//2]*.014; rombo(m, p, N[a, NV//2], uni(P[a - 1, NV//2] - P[a + 1, NV//2]), .016 - .0006*a)
            q = P[int(NU*.66), NV//2] + N[int(NU*.66), NV//2]*.014; up = uni(P[2, NV//2] - P[-3, NV//2]); tulipan(m, q - up*.02, N[int(NU*.66), NV//2], -up if False else up, .092 if c_ < 2 else .066, None, None, .45, True)
def estola(m, f, sale):
    """El paño del medio: marfil, con el tulipán grande, la cuenta de ojo y el fleco."""
    ella = S['ella']; m.pieza('EstolaA', (0, 0, 0), G.NOMBRE); I0, I2, I3, M1, M2, M3, T1, T2, T3, G0, G1 = (t_(q) for q in ('I0', 'I2', 'I3', 'M1', 'M2', 'M3', 'T1', 'T2', 'T3', 'G0', 'G1')); an = 1.02 if not ella else .92; y1 = 7.05 if not ella else 6.6; xs = np.linspace(8 - an, 8 + an, 11); kk = lambda y, x: sale(y)*1.35 + .080 + .012*(1 - ((x - 8)/an)**2)
    y_ = lambda x: y1 + .42*(1 - abs((x - 8)/an)); a, b = (T3, T1) if not ella else (M3, M1)
    P, N = tela_en(m, f, xs, lambda i: np.linspace(0, y_(xs[i]), 17), kk, .014, lambda c, n, u, v: mz(a, b, ac(.44 + .4*n[1] + .2*n[2])) if min(v, 1 - v) < .10 or u > .93 else mz(I2, I0, ac(.50 + .4*n[1] + .2*n[2])), 'TelaP', dorso=lambda c, n, u, v: I3); K_, J = len(P), P.shape[1]
    for j in (0, J - 1): cordon(m, [P[i, j] + N[i, j]*.010 for i in range(K_)], .0115)
    for j in (1, J - 2): cordon(m, [P[i, j] + N[i, j]*.016 for i in range(K_)], .0048)
    cordon(m, [P[-1, j] + N[-1, j]*.010 for j in range(J)], .0125); c_ = J//2; at = lambda i: (P[i, c_] + N[i, c_]*.017, N[i, c_], uni(P[max(0, i - 2), c_] - P[min(K_ - 1, i + 2), c_]))
    p, n, u = at(10); tulipan(m, p, n, u, .215 if not ella else .180, (CORAL[2], CORAL[1]) if not ella else (M2, M1), 'VidA', .55, True)
    p, n, u = at(3); nazar(m, p, n, .034, u, cols=None if not ella else (rgb('#ffd257'), rgb('#f0952a')))
    p, n, u = at(14); [rombo(m, p + np.cross(u, n)*e*.055, n, u, .022, (T3, T1), 'Flor') for e in (1, 0, -1)]
    for j in range(J): p = P[-1, j] + N[-1, j]*.006; m.tubo([p, p - Y*.040, p - Y*.078], [.0085, .0100, .0025], lo(t_('G2'), G0), 'Metal', n=4, jit=.03); 
def faja(m, E):
    """La faja cruzada con su broche redondo: el tulipán en el medio de un sol de rayitos."""
    ella = S['ella']; m.pieza('FajaA', V(0, .90, 0), 'Cadera'); T0, T1, T2, T3, M1, M3, G0, G1, G2 = (t_(q) for q in ('T0', 'T1', 'T2', 'T3', 'M1', 'M3', 'G0', 'G1', 'G2')); N = 60; an = lambda y, k: [R2.cintura(E, g, y, k)[0] for g in np.linspace(0, 360, N, endpoint=False)]; a, b = (T3, T1) if not ella else (T3, T1)
    ys = [(.838, .070), (.846, .094), (.880, .104), (.914, .102), (.946, .094), (.956, .066)]; P = np.array([an(y, k) for y, k in ys]); P[:, :, 1] += .010*np.sin(np.arange(N)*2*math.pi*3/N)[None]*np.array([0, 1, 1, 1, 1, 0])[:, None]; malla(m, P, lambda c, n, u, v: mz(a, b, ac(.42 + .45*n[1] + .2*n[2] + .18*math.cos(u*22 + v*2*math.pi*3))) if not .40 < u < .60 else mz(CORAL[2], CORAL[1], ac(.45 + .5*n[1] + .2*n[2])), 'TelaS', cv=True, ref=lambda q: V(q[0], 0, q[2]), jit=.03)
    for y, k, r in ((.842, .086, .0115), (.952, .084, .0115)): h = an(y, k); cordon(m, h + h[:1], r)
    p, d = R2.cintura(E, 0, .897, .118); n = uni(Z*1.0 + Y*.05); r = .098 if not ella else .084; o = lambda k, h: ovalo(p + n*h, X, Y, r*k, r*k, n=20, p=2, fase=.5)
    for i in range(16): t = 2*math.pi*i/16; d_ = X*math.cos(t) + Y*math.sin(t); petalo(m, p + d_*r*.86, d_, n, r*(.52 if i % 2 else .36), r*.13, 0, None, mat='Metal', K=5)
    m.loft([o(1.0, -.03), o(1.04, .012), o(.96, .026), o(.88, .026), o(.84, .016)], met, 'Metal', (True, False), jit=.02); m.loft([o(.86, .010), o(.84, .018), o(.2, .022)], lo(M3, M1, .5), 'Flor', (False, True), jit=.02)
    for i in range(12): t = 2*math.pi*(i + .5)/12; m.gema(p + (X*math.cos(t) + Y*math.sin(t))*r*.92 + n*.028, n, .0095, .007, t_('I0'), 'Flor', n=6)
    tulipan(m, p - Y*r*.34 + n*.024, n, Y, r*1.12, None, 'VidC', .16, True)
def colgantes(m, E):
    """A su izquierda, la sarta de cuentas de ojo; a su derecha, el frasquito de óleo que brilla y la punta de la faja con borlas."""
    ella = S['ella']; s = 1 if not ella else -1; T1, T3, M1, M3 = (t_(q) for q in ('T1', 'T3', 'M1', 'M3')); s0 = -1 if not ella else 1
    p, d = R2.cintura(E, s0*36, .862, .118); m.en('Frasco0'); m.piezas['Frasco0'].update(pivote=p.copy(), padre='Cadera')                                   # el óleo
    m.tubo([p + Y*.01, p - Y*.050], [.0055]*2, met, 'Metal', n=5); c = p - Y*.130; m.loft([ovalo(c + Y*h, X, Z, r, r, n=12, p=2, fase=.5) for h, r in ((.082, .020), (.078, .026), (.060, .026), (.052, .018), (.046, .020))], met, 'Metal', jit=.02); m.loft([ovalo(c + Y*h, X, Z, r, r, n=10, p=2, fase=.5) for h, r in ((.046, .016), (.026, .040), (-.004, .050), (-.034, .036), (-.050, .012))], W1, 'VidA', jit=0, jit_p=0)
    for i in range(5): t = 2*math.pi*i/5; o = X*math.cos(t) + Z*math.sin(t); petalo(m, c - Y*.058 + o*.012, uni(Y + o*.72), o, .078, .015, 0, None, mat='Metal', K=6, cae=-.35)
    p, d = R2.cintura(E, s0*58, .862, .112); m.en('Frasco1'); m.piezas['Frasco1'].update(pivote=p.copy(), padre='Cadera'); h = [p - Y*.036*i + d*.004*math.sin(i) for i in range(9)]; cordel(m, h, .0115, [CORAL[1], CORAL[2]], 'TelaS', n=6, paso=1.4); borla(m, h[-1], .095, (CORAL[2], CORAL[1]), .026)
    m.en('Frasco2'); p, d = R2.cintura(E, s0*70, .862, .108); m.piezas['Frasco2'].update(pivote=p.copy(), padre='Cadera'); h = [p - Y*.036*i for i in range(6)]; cordel(m, h, .0115, [T1, T3], 'TelaS', n=6, paso=1.4); borla(m, h[-1], .085, (T3, T1), .024)
    q, d = R2.cintura(E, -s0*52, .866, .122); n_ = 'SartaA'; m.pieza(n_, q.copy(), 'Cadera')
    for i, r in enumerate((.026, .034, .046)): y = (.040, .112, .208)[i]; m.tubo([q - Y*(y - r*1.6 - .006), q - Y*(y - r)], [.0040]*2, met, 'Metal', n=4); nazar(m, q - Y*y + d*.004, d, r, Y, cols=(rgb('#ffd257'), rgb('#f0952a')) if i % 2 else None)
    gota(m, q - Y*.262, -Y, .012, .046, 'VidA')
MED = next(a for a, b, pa in C.MEDIOS if b == 'Canilla')
def de_pierna(I_, R_, K_, l):
    """Cada pernera sigue solo a su pierna."""
    d1, d2 = uni(R_ - I_), uni(K_ - R_); sm = lambda x: np.clip(x, 0, 1)**2*(3 - 2*np.clip(x, 0, 1))
    def f(P): P = np.asarray(P, float); h = sm(((P - I_) @ d1 + .10)/.22); k = sm(((P - R_) @ uni(d1 + d2) + .085)/.170); W = np.zeros((len(P), 4)); W[:, 0] = 1 - h; W[:, 1] = h*np.clip(1 - 2*k, 0, 1); W[:, 3] = h*np.clip(2*k - 1, 0, 1); W[:, 2] = h - W[:, 1] - W[:, 3]; return ['Cadera', 'Muslo' + l, MED + l, 'Canilla' + l], W
    return f
def bombachos(m, E):
    """Los pantalones finos que van por debajo, metidos en la babucha: de pie no se ven, pero al saltar o al levantar la rodilla sí."""
    F = S['F2']; M1, M3, I0, I2 = (t_(q) for q in ('M1', 'M3', 'I0', 'I2')); N = 24
    for l, sg in (('D', 1), ('I', -1)):
        I_, R_, K_ = (E.pos[q + l] for q in ('Muslo', 'Canilla', 'Pie')); g = 'pierna' + l; m.pieza('Bombacho' + l, (0, 0, 0), G.NOMBRE); d1, d2 = uni(R_ - I_), uni(K_ - R_)
        an = lambda a, b, t, k, pl=0.0: (lambda q: q[0] + q[1]*(k + pl*np.cos(np.arange(N)*2*math.pi*8/N))[:, None])(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g))
        P = np.array([an(I_, R_, t, k, p) for t, k, p in ((.22, -.056, 0), (.48, -.050, .001), (.76, -.042, .003), (.96, -.040, .004))] + [an(R_, K_, t, k, p) for t, k, p in ((.14, -.034, .005), (.30, -.016, .006), (.44, .004, .005), (.54, .008, .002), (.64, .002, 0))])
        malla(m, P, lambda c, n, u, v: mz(M3, M1, ac(.46 + .30*n[1] + .22*n[2] + .24*math.cos(v*2*math.pi*8))), 'TelaP', cv=True, ref=lambda q: (lambda a, d: q - (a + d*((q - a) @ d)))(*((I_, d1) if (q - R_) @ uni(d1 + d2) < 0 else (R_, d2))), jit=.03)
        for i in range(0, N, 3): q = an(R_, K_, .44, .010, .005)[i]; o = R_ + d2*((q - R_) @ d2); rombo(m, q, uni(q - o), -d2, .022, None if (i//3) % 2 else (I2, I0), 'Metal' if (i//3) % 2 else 'Flor')          # una hilera de azulejos bordados sobre la babucha
        EV.blanda(m, 'Bombacho' + l, de_pierna(I_, R_, K_, l))

# ------------------------------------------------------------------------------ ZAPATOS
def zapatos(m, E):
    """Babuchas de punta rizada con su cascabel, y la tobillera de azulejo."""
    ella = S['ella']; M0, M1, M2, M3, M4, T1, T3, I0, I2, L2, L3 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T3', 'I0', 'I2', 'L2', 'L3')); F = S['F2']; N = 24; k = 1.0 if not ella else .95; a_, b_ = (M3, M1)
    for l, sg in (('D', 1), ('I', -1)):
        x = S['PLANTA'][0]*sg; g = 'pierna' + l; n_ = 'BabuchaP' + l; m.pieza(n_, m.piezas['Pie' + l]['pivote'].copy(), 'Pie' + l); e = X*sg
        # (z, medio ancho, alto, cuánto sube el centro)
        se = [(-.165, .040, .040, .070), (-.150, .085, .080, .078), (-.110, .122, .120, .098), (-.040, .134, .150, .110), (.050, .136, .130, .098), (.140, .136, .098, .076), (.220, .122, .074, .064), (.285, .088, .056, .064), (.330, .050, .042, .080), (.352, .030, .030, .118)]
        P = [np.array([V(x + math.cos(t)*w*k, max(.004, y + math.sin(t)*h*(1 if math.sin(t) > 0 else .62)), z) for t in (2*math.pi*(i + .5)/18 for i in range(18))]) for z, w, h, y in se]
        m.loft(P, lambda u, q, c, n: mz(L3, L2, .5) if n[1] < -.55 else mz(a_, b_, ac(.40 + .46*n[1] + .22*n[2])), 'TelaS', jit=.03)
        m.tubo([V(x, .100, .344), V(x, .158, .362), V(x, .205, .340), V(x, .218, .298), V(x, .196, .270)], [.032, .026, .020, .014, .006], met, 'Metal', n=8, jit=.02); bola(m, V(x, .186, .262), .0240, met, 'Metal', n=9)
        cordon(m, [V(x + sg*0 + math.cos(t)*w*k*1.02, .030, z) for z, w, t in [(z, w, 0) for z, w, _, _ in se[1:-1]] + [(z, w, math.pi) for z, w, _, _ in se[1:-1][::-1]]] + [V(x + se[1][1]*k*1.02, .030, se[1][0])], .0110)
        c = V(x, .182, .135); n = uni(V(0, .80, .60)); tulipan(m, c, n, uni(V(0, .5, -1)), .088, None, 'VidT' if not ella else 'VidA', .12, True)
        zg = float(m.piezas['Garra' + l]['pivote'][2])                                                                  # la suela se dobla con los dedos: tiesa, la punta se hundía en el piso al levantar el talón
        m.piezas[n_]['padre'] = G.NOMBRE; m.blandas[n_] = lambda Q_, l=l, zg=zg: (['Pie' + l, 'Garra' + l], (lambda w: np.stack([1 - w, w], 1))(np.clip((np.asarray(Q_)[:, 2] - zg + .055)/.11, 0, 1)**2*(3 - 2*np.clip((np.asarray(Q_)[:, 2] - zg + .055)/.11, 0, 1))))
        # la tobillera
        a, b = E.pos['Canilla' + l], E.pos['Pie' + l]; q_ = lambda t, o: (lambda z: z[0] + z[1]*o)(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g)); n2 = 'TobilleraA' + l; m.pieza(n2, (0, 0, 0), G.NOMBRE); re = lambda q: q - (a + (b - a)*((q - a) @ (b - a))/((b - a) @ (b - a)))
        P = np.array([q_(.52, .020), q_(.54, .044), q_(.66, .046), q_(.80, .050), q_(.96, .056), q_(.98, .030)]); malla(m, P, lambda c, n, u, v: met(u, 0, c, n) if u < .3 or u > .7 else mz(T3, T1, ac(.45 + .4*n[1] + .2*n[2])), 'Metal', cv=True, ref=re, jit=.02)
        for t, o in ((.54, .046), (.96, .058)): h = list(q_(t, o)); cordon(m, h + h[:1], .0110)
        R_ = q_(.755, .052)
        for i in range(0, N, 3): p = R_[i]; n = uni(re(p)); (rombo(m, p, n, uni(a - b), .030, (CORAL[2], CORAL[1]), 'Flor') if (i//3) % 2 else tulipan(m, p - uni(a - b)*.020, n, uni(a - b), .052, (I2, I0), None))
        C.de_piel(m, n2)

# ------------------------------------------------------------------------------ ARMADURA
def torso(m, E):
    """La túnica ceñida: marfil adelante, el color de cada uno a los lados, y los alamares de oro que la cierran."""
    ella = S['ella']; m.pieza('TunicaT', (0, 0, 0), G.NOMBRE); N = 72; ys = np.linspace(.862, 1.440, 19); M0, M1, M2, M3, I0, I2 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'I0', 'I2')); ab = 27 if not ella else 24
    an = lambda a: min(a % 360, 360 - a % 360); pl = lambda a, y: .0055*math.cos(rad(a*15)) if an(a) < ab else .0045*math.cos(rad(a*10))*float(np.interp(y, (.86, 1.0, 1.25), (1, .8, .2))); ce = V(0, 1.12, 0); of = lambda y: .038 + .006*(y < 1.0)
    P = np.array([R2.anillo_t(E, y, N, lambda a, y=y: of(y) + pl(a, y) + (.008 if ab < an(a) else 0)) for y in ys])
    malla(m, P, lambda c, n, u, v: mz(I2, I0, ac(.50 + .36*n[1] + .2*n[2] + .18*math.cos(v*2*math.pi*15))) if an(v*360) < ab else mz(M3, M1, ac(.42 + .40*n[1] + .22*n[2] + .10*math.cos(v*2*math.pi*10))), 'TelaP', cv=True, ref=lambda q: (q - ce)*V(1, .1, 1), jit=.03)
    pt = lambda y, a, k: R2.anillo_t(E, y, 1, lambda z: k, a, a + 1)[0]
    for sg in (1, -1): cordon(m, [pt(y, sg*ab, .054) for y in np.linspace(.93, 1.42, 16)], .0125); cordon(m, [pt(y, sg*(ab + 7), .052) for y in np.linspace(.93, 1.42, 16)], .0055)
    for i, y in enumerate((1.000, 1.075, 1.150)):                                                                        # los alamares
        L = [pt(y - .012*math.cos(rad(a/ab*90)), a, .060) for a in np.linspace(-ab, ab, 11)]; cordon(m, L, .0085); [bola(m, pt(y, sg*ab, .066), .0165, met, 'Metal', n=8) for sg in (1, -1)]; p = pt(y - .012, 0, .070); m.gema(p, Z, .017, .013, W1, ('VidT', 'VidA', 'VidT')[i] if not ella else ('VidA', 'VidR', 'VidA')[i], n=6)
    for a in range(48, 320, 30):                                                                                          # tulipancitos bordados
        for j, y in enumerate((1.03, 1.17)): a2 = a + 15*(j % 2); p = pt(y, a2, .052); tulipan(m, p, uni(p*V(1, 0, 1)), Y, .046, None, None, .4, True)
    C.de_piel(m, 'TunicaT')
def pechera(m, E):
    """Los hombros: vueltas de plumas (él) o de pétalos (ella), el cuello de oro y, en el pecho, el tulipán de tres plumas con la luz adentro."""
    ella = S['ella']; en = S['en_hombros']; M0, M1, M2, M3, M4, T0, T1, T2, T3, I0, I2 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3', 'I0', 'I2')); m.pieza('PecheraA', (0, 0, 0), G.NOMBRE); A = np.arange(0, 360, 7.5); Vs = np.linspace(.02, .92, 9); ce = E.mundo('Torso', V(0, 1.18, 0)); az = random.Random(3)
    malla(m, np.array([[en(a, v)[0] + en(a, v)[1]*.006 for a in A] for v in Vs]), tn(M4, M2, .4), 'TelaS', cv=True, ref=lambda q: q - ce, jit=.03)
    filas = ((.66, 24, .230, .050, (M3, M2, M1, M0), .010), (.42, 20, .205, .049, (rgb('#dfeaf8'), I0, rgb('#cfe2fb'), rgb('#5c97ee')), .024), (.20, 16, .175, .047, (T3, T2, T1, T0), .038)) if not ella else ((.60, 17, .205, .060, (M3, M2, M1, M0), .010), (.34, 14, .185, .058, (rgb('#ffd6e4'), I0, rgb('#ffd3e2'), rgb('#ff86b4')), .026))
    pf = ((0, .45), (.14, .80), (.40, 1.0), (.66, .96), (.85, .66), (.95, .32), (1, .04)) if not ella else ((0, .55), (.20, .92), (.45, 1.0), (.70, .72), (.88, .32), (1, .02))
    for v, n_, L, w, co, k in filas:
        for i in range(n_):
            a = 360*(i + .5)/n_; fr = min(a, 360 - a); 
            p, n = en(a, v); q, _ = en(a, min(1.16, v + .24)); la = abs(math.sin(rad(a))); L2 = L*(1 + .22*la)*(1 if fr > 40 else .86)*az.uniform(.97, 1.03); x, nn = recta(p + n*k, uni(uni(q - p) + n*(.10 + .06*la)), n, L2, 7, -.10); pluma(m, x, nn, w*(1 + .12*la), co, filo=.0045, cana=.0042, pf=pf, g=.20)
    EV.blanda(m, 'PecheraA', EV.pesos_pelerina)
    m.pieza('CuelloA', (0, 0, 0), G.NOMBRE); A = np.arange(0, 360, 6.0); g = [(.00, .030), (.02, .056), (.09, .062), (.17, .058), (.19, .034)]                                                          # el cuello de oro con cuentas
    P = np.array([[en(a, v)[0] + en(a, v)[1]*k for a in A] for v, k in g]); malla(m, P, lambda c, n, u, v: met(u, 0, c, n) if not .3 < u < .7 else mz(NOCHE[2], NOCHE[0], ac(.45 + .4*n[1])) if not ella else mz(T3, T1, ac(.45 + .4*n[1])), 'Metal', cv=True, ref=lambda q: q - ce, jit=.02)
    for i in range(16): a = 360*(i + .5)/16; p, n = en(a, .10); m.gema(p + n*.064, n, .015, .010, W1, 'VidA' if i % 2 else 'VidT', n=6)
    EV.blanda(m, 'CuelloA', EV.pesos_pelerina)
    p = R2.anillo_t(E, 1.195, 1, lambda z: .118, 0, 1)[0]; n = uni(V(0, .16, 1)); m.pieza('JoyaA', p.copy(), 'Torso'); k = .155 if not ella else .132                                             # la joya
    o = lambda r, h: ovalo(p + Y*k*.32 + n*h, X, uni(np.cross(n, X))*-1, k*r, k*r, n=20, p=2, fase=.5)
    m.loft([o(.60, -.03), o(.64, .000), o(.60, .010), o(.52, .010)], met, 'Metal', (True, False), jit=.02); m.loft([o(.54, .000), o(.52, .006), o(.1, .010)], lo(NOCHE[2], NOCHE[1]) if not ella else lo(M4, M2), 'Flor', (False, True), jit=.02)
    for i in range(14): t = 2*math.pi*(i + .5)/14; d = X*math.cos(t) + Y*math.sin(t); petalo(m, p + Y*k*.32 + d*k*.58, d, n, k*(.40 if i % 2 else .26), k*.09, 0, None, mat='Metal', K=5)
    tulipan(m, p + n*.014, n, Y, k*.98, None, 'VidC' if not ella else 'VidA', .10, True)
def hombreras(m, E):
    """Él: un tulipán de oro que se abre en cada hombro, sobre una cuenta de ojo del color del ojo de ese lado."""
    ella = S['ella']; en = S['en_hombros']; M0, M1, M2, M3, I0, I2 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'I0', 'I2')); AM = (rgb('#ffd257'), rgb('#f0952a'))
    for l, a0, sg in (('D', 90, 1), ('I', 270, -1)):
        p, n = en(a0, .50 if not ella else .44); n_ = 'TulipanH' + l; m.pieza(n_, p.copy(), 'Hombrera' + l); k = 1.0 if not ella else .78; ar = uni(V(sg*.35, 1, 0)); n = uni(V(sg, .55, 0)); s_ = Z
        o = lambda r, h: ovalo(p + n*h, Z, uni(np.cross(n, Z)), r*k, r*k*.92, n=16, p=2.1, fase=.5)
        m.loft([o(.118, .020), o(.126, .048), o(.112, .070), (o(.090, .076))], met, 'Metal', (False, True), jit=.02); nazar(m, p + n*.076, n, .070*k, ar, cols=AM if sg > 0 else None)
        for z, L, w, ri in ((0, .300, .070, 0), (.075, .270, .060, .9), (-.075, .270, .060, -.9), (.135, .200, .046, 1.3), (-.135, .200, .046, -1.3)):
            nf = uni(V(sg*.74, -.24, .63)); la = uni(np.cross(Y, nf)); al = uni(np.cross(nf, la)); d = uni(al + la*z*3.4); q = p + n*.030 + la*z*k + ar*(.085 - abs(z)*.35)*k; L_, N_ = recta(q, d, nf, L*k, 8, .14, -.10*np.sign(z)); pluma(m, L_, N_, w*k, (M3, M2, M1, M0, I0), filo=.0060, cana=.0055, g=.26)
def mangas(m, E):
    """Él: manga corta y ancha de caftán, con forro turquesa. Ella: manga de tulipán, dos pétalos que se cruzan. En los dos, brazal de azulejo."""
    ella = S['ella']; F = S['F2']; N = 26; M0, M1, M2, M3, M4, T0, T1, T2, T3, I0, I2, G0 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3', 'I0', 'I2', 'G0'))
    for l, sg in (('D', 1), ('I', -1)):
        H, Co, Mu = (E.pos[q + l] for q in ('Brazo', 'Antebrazo', 'Mano')); g = 'brazo' + l
        def an(a, b, t, k, pl=0.0, np_=6): P, n = B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g); return P + n*(k + pl*np.cos(np.arange(N)*2*math.pi*np_/N))[:, None]
        rd = lambda a, b: (lambda q: q - (a + (b - a)*((q - a) @ (b - a))/((b - a) @ (b - a)))); re = rd(H, Co)
        if not ella:
            ts = ((-.14, .040, 0), (.10, .052, .002), (.36, .064, .004), (.62, .078, .007), (.88, .092, .010), (1.12, .112, .013), (1.34, .134, .015)); en_ = lambda t, k, p_: an(H, Co, t, k, p_) if t <= .9 else an(Co, Mu, t - .98, k, p_); P = np.array([en_(*z) for z in ts]); m.pieza('MangaA' + l, (0, 0, 0), G.NOMBRE)
            malla(m, P, lambda c, n, u, v: mz(M3, M1, ac(.42 + .40*n[1] + .2*n[2] + .12*math.cos(v*2*math.pi*6))) if u < .82 else mz(I2, I0, ac(.5 + .4*n[1] + .2*n[2])), 'TelaS', cv=True, ref=re, jit=.03); I_ = np.array([en_(t, k - .012, p_) for t, k, p_ in ts[2:]]); malla(m, I_, tn(T3, T1, .4), 'TelaS', cv=True, ref=re, dentro=True, jit=.03)
            for q, r in ((P[-1], .0120), (P[5], .0085)): cordon(m, list(q) + [q[0]], r)
            R_ = (P[5] + P[6])/2
            for i in range(0, N, 3): p = R_[i]; n = uni(re(p)); (rombo(m, p + n*.003, n, uni(H - Co), .026, (T3, T1), 'Flor') if (i//3) % 2 else tulipan(m, p + n*.004 + uni(Co - H)*.018, n, uni(H - Co), .044, (CORAL[2], CORAL[1]), None))
            C.de_piel(m, 'MangaA' + l)
        else:
            for j, (a0, k0) in enumerate(((180 + 75, .052), (75, .068))):
                nm = f'MangaA{l}{j}'; m.pieza(nm, (0, 0, 0), G.NOMBRE); NU, NV = 13, 13; P, Nn = [], []; co = ((M3, M2, M1, M0), (rgb('#ffe3ec'), rgb('#ffc3da'), rgb('#ff86b4'), M1, M2))[j]
                for a in range(NU):
                    t = a/(NU - 1); an_ = 118*float(np.interp(t, (0, .3, .55, .8, .94, 1), (.95, 1.0, .92, .60, .26, .02))); gr = a0 + np.linspace(-1, 1, NV)*an_; tt = -.16 + .94*t; p, n = B.en_hueso(F, H, Co, np.full(NV, tt), gr, g); kk = k0 + .036*math.sin(math.pi*min(1, t*1.02))**.8; P.append(p + n*kk); Nn.append(n)
                P, Nn = np.array(P), np.array(Nn); pano(m, P, Nn, .012, lambda c, n, u, v: grad(co, u)*(.86 + .18*ac(.4 + .5*n[1] + .3*n[2]) + .08*math.exp(-((v - .5)/.05)**2)), 'TelaS', dorso=lambda c, n, u, v: mz(M4, M2, u), borde=G0, jit=.02); bo = [P[a, 0] + Nn[a, 0]*.006 for a in range(NU)] + [P[a, -1] + Nn[a, -1]*.006 for a in range(NU - 2, -1, -1)]; cordon(m, bo, .0095); C.de_piel(m, nm)
        # el brazal
        n_ = 'BrazalA' + l; m.pieza(n_, (0, 0, 0), G.NOMBRE); re2 = rd(Co, Mu); ts = ((.40, .016), (.42, .046), (.50, .044), (.66, .038), (.82, .040), (.90, .046), (.92, .018)) if not ella else ((.56, .014), (.58, .040), (.66, .036), (.76, .034), (.86, .036), (.92, .042), (.94, .016)); P = np.array([an(Co, Mu, t, k) for t, k in ts])
        malla(m, P, lambda c, n, u, v: met(u, 0, c, n) if u < .34 or u > .68 else mz(T3, T1, ac(.45 + .4*n[1] + .2*n[2])), 'Metal', cv=True, ref=re2, jit=.02); [cordon(m, list(P[i]) + [P[i][0]], .0110) for i in (1, 5)]; R_ = P[3]
        for i in range(0, N, 3): p = R_[i]; n = uni(re2(p)); (rombo(m, p + n*.002, n, uni(Co - Mu), .030, (CORAL[2], CORAL[1]) if not ella else (M3, M1), 'Flor') if (i//3) % 2 else tulipan(m, p + n*.003 + uni(Mu - Co)*.020, n, uni(Co - Mu), .050, (I2, I0), None))
        C.de_piel(m, n_)
def _alas_sup(): return Sup(EV.CAPA['X0'], lambda q: q - V(0, q[1], .40), ((0, 6), (7, 13)))
def _col(l, s): return 6 - 6*s if l == 'D' else 7 + 6*s                                                                   # s: 0 en el espinazo, 1 en el borde de afuera
def de_capa(m, n):
    c = EV.CAPA['campo']; hp = EV.pesos_pelerina
    def f(P): B1, W_ = c.pesos(P); B2, W2 = hp(P); return C.cuatro(B1 + B2[1:], np.concatenate([W_[:, :1]*W2[:, :1], W_[:, 1:], W_[:, :1]*W2[:, 1:]], 1))
    EV.blanda(m, n, f)
def alas(m, E):
    """Lo que más se le mira: dos alas plegadas en vez de capa, con el tajo para la cola. Las plumas largas llegan más abajo en las puntas de afuera."""
    ella = S['ella']; f = _alas_sup(); M0, M1, M2, M3, M4, T1, T2, T3, I0, I2, G0 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T2', 'T3', 'I0', 'I2', 'G0')); az = random.Random(8); La = 1.0 if not ella else .90
    q_ = lambda *h: tuple(rgb(z) for z in h); filas = ((5.3, 1.3, 3.1, 3.3, 9, .064, .004, q_('#ffffff', '#f4f8ff', '#b9d4fa', '#3f7fe0', '#17409c') if not ella else q_('#ffffff', '#fff4f8', '#ffc3da', '#f0629f', '#a82a70')), (3.3, .5, 3.1, 1.5, 8, .064, .020, q_('#dfe9f7', '#ffffff', '#f2f7ff', '#9fc4f6', '#4d8ae6') if not ella else q_('#f6dfe7', '#ffffff', '#fff2f6', '#ffaccb', '#f0629f')), (1.7, .2, 2.6, .7, 7, .062, .036, q_('#d5e2f4', '#ffffff', '#ffffff', '#c3dafa', '#7fb0f2') if not ella else q_('#f3d5e0', '#ffffff', '#ffffff', '#ffcbde', '#fb8fba')), (.25, .1, 2.2, .3, 7, .056, .052, q_('#ffd45c', '#fff0c0', '#ffffff', '#ffffff', '#b9d4fa') if not ella else q_('#ffd45c', '#fff0c0', '#ffffff', '#ffffff', '#ffc3da')))
    for l in 'DI':
        n_ = 'AlaM' + l; m.pieza(n_, (0, 0, 0), G.NOMBRE); xs = [_col(l, s) for s in np.linspace(.0, 1, 13)]; yb = lambda i: (7.4 + 3.2*(i/12))*La; tela_en(m, f, xs, lambda i: np.linspace(0, yb(i), 14), lambda y, x: -.006, .008, tn(M4, M2, .4), 'TelaS', dorso=lambda c, n, u, v: mz(T3, T1, ac(.35 + .3*u + .3*abs(n[2])))); de_capa(m, n_)
        for j, (y0, dy, L0, dL, n, w, k, co) in enumerate(filas):
            n_ = f'AlaP{j}{l}'; m.pieza(n_, (0, 0, 0), G.NOMBRE)
            for i in range(n):
                s = .045 + .925*(i + (.0 if j % 2 == 0 else .15))/(n - 1 + .3); a = y0 + dy*s; b = a + (L0 + dL*s**1.1)*La*az.uniform(.97, 1.03); e = np.linspace(0, 1, 8); z = [f(a*La + (b - a*La)*t, _col(l, min(1.0, max(0, s + (.06*(s - .25))*t))), k + .008*(i % 2) + .010*t) for t in e]; pluma(m, [q[0] for q in z], [q[1] for q in z], w*(.92 + .22*s)*(1 if not ella else .95), co, cana=.0045)
            de_capa(m, n_)
        # el hueso del ala: una banda de oro con cuentas por arriba
        n_ = 'AlaH' + l; m.pieza(n_, (0, 0, 0), G.NOMBRE); h = [f(.35 + .25*math.sin(math.pi*s), _col(l, s), .074)[0] for s in np.linspace(.02, 1, 15)]; cordon(m, h, .0190); h2 = [f(1.05 + .25*math.sin(math.pi*s), _col(l, s), .080)[0] for s in np.linspace(.02, .98, 15)]; cordon(m, h2, .0085)
        for i in range(6): p, n = f(.72 + .25*math.sin(math.pi*(i + .5)/6), _col(l, (i + .5)/6), .078); m.gema(p, n, .020, .013, W1, ('VidT', 'VidA')[i % 2] if not ella else ('VidR', 'VidA')[i % 2], n=6)
        de_capa(m, n_)
    p = (f(.55, 6, .10)[0] + f(.55, 7, .10)[0])/2; n = uni(V(0, .30, -1)); m.pieza('BrocheA', p.copy(), 'Torso'); k = .120                                             # el broche que las junta
    o = lambda r, h: ovalo(p + n*h, X, uni(np.cross(n, X)), k*r, k*r, n=20, p=2, fase=.5); m.loft([o(1.0, -.02), o(1.05, .016), o(.94, .028), o(.84, .020)], met, 'Metal', (True, False), jit=.02); m.loft([o(.86, .012), o(.82, .020), o(.1, .024)], lo(NOCHE[2], NOCHE[1]) if not ella else lo(M4, M2), 'Flor', (False, True), jit=.02)
    for i in range(16): t = 2*math.pi*(i + .5)/16; d = X*math.cos(t) + uni(np.cross(n, X))*math.sin(t); petalo(m, p + d*k*.95, d, n, k*(.46 if i % 2 else .30), k*.11, 0, None, mat='Metal', K=5)
    tulipan(m, p - Y*k*.36 + n*.026, n, Y, k*1.12, None, 'VidC' if not ella else 'VidA', .14, True)
def crestas(m, E):
    """Las muñecas de las alas: se levantan detrás de los hombros. En las animaciones se abren."""
    ella = S['ella']; c0 = plumas_(); k = 1.0 if not ella else .88; G0 = t_('G0')
    for l, sg in (('D', 1), ('I', -1)):
        c = V(sg*.225*k, 1.360, -.335); n_ = 'AlitaA' + l; m.pieza(n_, c.copy(), 'Torso'); no = uni(V(sg*.10, .05, -1))
        for j, (n, L, w, a0, a1, co, h) in enumerate(((8, .560, .062, 6, 116, c0, .000), (7, .370, .058, 12, 110, (c0[0], c0[0], c0[0], c0[2], c0[3]), .026), (6, .215, .050, 18, 104, (G0, rgb('#ffe9a8'), c0[0], c0[0], c0[2]), .048))):
            for i in range(n): u = i/(n - 1); g = rad(a0 + (a1 - a0)*u); d = V(sg*math.sin(g), math.cos(g), -.10 - .10*u); La = L*k*(.80 + .32*math.sin(math.pi*(u*.8 + .12))); x, nn = recta(c + no*(h + .006*(i % 2)) + V(sg*math.sin(g), math.cos(g), 0)*.030, d, no, La, 8, -.10, .14*sg); pluma(m, x, nn, w*k, co, cana=.0045)
        for i in range(4): g = rad(a0 + 12 + 26*i); petalo(m, c + no*.066, V(sg*math.sin(g), math.cos(g), -.05), no, .130 - .012*i, .024, .4*sg, None, mat='Metal', K=7)          # hojitas de oro donde nacen: nada redondo, que parecían ojos
def armadura(m, E): torso(m, E); mangas(m, E); pechera(m, E); hombreras(m, E); alas(m, E); crestas(m, E)

# ------------------------------------------------------------------------------ CASCO
def casco(m, E):
    """Él: diadema de oro con el tulipán de tres plumas en la frente y dos alitas que salen por detrás de las orejas. Ella: tiara de tulipanes con flequillo de monedas, y las flores junto a la oreja."""
    T.T.casco_base(); ella = S['ella']; O = S['O_casco']; HC = S['HC']; M0, M1, M2, M3, T0, T1, T2, T3, I0, I2 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'T0', 'T1', 'T2', 'T3', 'I0', 'I2')); m.pieza('DiademaA', HC.copy(), 'Cabeza'); c0 = plumas_()
    fr = linea([(-80, 62), (-66, 60), (-46, 65), (-24, 71), (0, 69), (24, 71), (46, 65), (66, 60), (80, 62)], n=4); P = [R.casco(l, a, .040) for l, a in fr]; nn = [uni(p - O) for p in P]; K = len(P); up = [uni(uni(R.casco(l, a + 6, .040) - p)) for (l, a), p in zip(fr, P)]
    wi = [.040*float(np.interp(abs(l), (0, 40, 80), (1.1, 1.0, .75))) for l, _ in fr]; m.loft([np.array([p - u*w, p - u*w + n*.018, p + n*.026, p + u*w + n*.018, p + u*w]) for p, n, u, w in zip(P, nn, up, wi)], met, 'Metal', jit=.02); [cordon(m, [p + e*u*w + n*.016 for p, n, u, w in zip(P, nn, up, wi)], .0085) for e in (1, -1)]
    for i in range(2, K - 2, 3):
        if abs(fr[i][0]) > 9: rombo(m, P[i] + nn[i]*.024, nn[i], up[i], .027, (NOCHE[2], NOCHE[0]) if not ella else (T3, T1), 'Flor'); m.gema(P[i] + nn[i]*.032, nn[i], .0085, .006, W1, 'VidA', n=5)
    c = R.casco(0, 71, .066); n = uni(V(0, .26, 1)); u = uni(Y - n*Y.dot(n))
    if not ella:
        o = lambda r, h: ovalo(c + n*h, X, u, r, r, n=18, p=2, fase=.5); m.loft([o(.062, -.03), o(.066, .004), o(.056, .014), o(.050, .010)], met, 'Metal', (True, True), jit=.02); nazar(m, c + n*.010, n, .040, u, cols=(rgb('#ffd257'), rgb('#f0952a')))
        tulipluma(m, c + u*.050, n, u, .300, ((M3, M2, M1, M0, I0), (T3, T2, T1, T0, I0)))
        m.gema(c + u*.100 + n*.036, n, .022, .014, W1, 'VidC', n=6)
        for sg in (1, -1):
            for l, k in ((22, 1.0), (40, .78), (57, .60)): p = R.casco(sg*l, float(np.interp(l, (0, 24, 46, 66), (69, 71, 65, 60))), .046); nl = uni(p - O); ul = uni(uni(R.casco(sg*l, 78, .046) - p)); tulipan(m, p + ul*.034, nl, ul, .105*k, None, 'VidT', 0)
    else:
        o = lambda r, h: ovalo(c + n*h, X, u, r, r, n=18, p=2, fase=.5); m.loft([o(.050, -.03), o(.054, .004), o(.044, .014), o(.038, .010)], met, 'Metal', (True, True), jit=.02); m.gema(c + n*.012, n, .034, .022, W1, 'VidA', n=8); tulipluma(m, c + u*.040, n, u, .245, ((M3, M2, M1, M0, I0), (rgb('#ffb3d0'), rgb('#ffe3ec'), I0, rgb('#ffb3d0'), M1)))
        for sg in (1, -1):                                                                                                # la corona de pétalos, cada vez más chicos
            for i, (l, k) in enumerate(((19, .175), (31, .150), (43, .125), (54, .100))): p = R.casco(sg*l, float(np.interp(l, (0, 24, 46, 66), (69, 71, 65, 60))), .048); nl = uni(p - O); ul = uni(uni(R.casco(sg*l, 80, .048) - p)); x, zn = recta(p + ul*.030, uni(ul + X*sg*.22), nl, k, 7, -.12, 0); pluma(m, x, zn, k*.24, (M3, M2, M1, M0, I0) if i % 2 else (rgb('#ffb3d0'), rgb('#ffe3ec'), I0, rgb('#ffb3d0'), M1), filo=.0048, cana=.0042, g=.24, pf=((0, .5), (.18, .88), (.42, 1.0), (.68, .74), (.88, .32), (1, .02)))
        for i in range(2, K - 2, 1):                                                                                      # el flequillo de monedas
            p = P[i] - up[i]*(wi[i] + .010) + nn[i]*.020; L = .020 + .010*math.cos(fr[i][0]*math.pi/60)**2; m.tubo([p + up[i]*.010, p - up[i]*L*.6], [.0030]*2, met, 'Metal', n=4); q = p - up[i]*(L*.6 + .013); a_, b_ = marco(nn[i], Y)[:2]; m.loft([ovalo(q + nn[i]*h, a_, b_, .0145, .0145, n=9, p=2, fase=.5) for h in (-.003, .003)], met, 'Metal', jit=.02)
        p = R.casco(72, 84, .078); n = uni(X + Z*.55)                                                                     # las flores junto a la oreja
        for i in range(6): t = 2*math.pi*i/6; a_, b_ = marco(n)[:2]; d = a_*math.cos(t) + b_*math.sin(t); petalo(m, p + n*.004, uni(d + n*.45), uni(n - d*.4), .096, .036, 0, (M2, rgb('#ffb3d3')), cae=.25)
        m.gema(p + n*.020, n, .022, .026, W1, 'VidA', n=7)
        for j in range(3): q = p + V(.010 + .006*j, -.085 - .062*j, .010); nazar(m, q, n, .0215 - .003*j, Y, cols=(rgb('#ffd257'), rgb('#f0952a')) if j % 2 else None)
    for sg in (1, -1):                                                                                                    # las alitas
        p = R.casco(sg*82, 66, .050); nl = uni(X*sg + Z*.12); k = 1.0 if not ella else .80
        for i, (g, L) in enumerate(((58, .230), (34, .290), (10, .285), (-14, .220))): d = uni(V(sg*(.50 - .06*i), math.sin(rad(g)), -math.cos(rad(g)))); x, zn = recta(p + d*.024 + nl*(.012 + .005*i), d, nl, L*k, 8, .10, 0); pluma(m, x, zn, .040*k, (M3, M2, M1, M0, I0), filo=.0045, cana=.0045)
        nazar(m, p + nl*.034, nl, .036*k, Y, cols=(rgb('#ffd257'), rgb('#f0952a')) if sg > 0 else None)

# ------------------------------------------------------------------------------ ARMA: el bastón
def lampara(m, c, e, r):
    """La lámpara de mosaico: vidrios de colores entre hilos de oro, con la luz adentro. c: el centro; e: hacia arriba."""
    a, b = marco(e, Z)[:2]; MT = ('LamT', 'LamA', 'LamB', 'LamC', 'LamA'); J, I = 12, 8; q = lambda i, j: c + e*r*1.05*math.cos(math.pi*(i + .55)/(I + .1)) + (a*math.cos(2*math.pi*j/J) + b*math.sin(2*math.pi*j/J))*r*math.sin(math.pi*(i + .55)/(I + .1)); gr = np.array([[q(i, j + .5*(i % 2)) for j in range(J)] for i in range(I)])
    for i in range(I - 1):
        for j in range(J):
            j2 = (j + 1) % J; A, B_, C_, D = (gr[i, j], gr[i, j2], gr[i + 1, j], gr[i + 1, j2]); T_ = ((A, B_, C_), (B_, D, C_)) if i % 2 == 0 else ((A, B_, D), (A, D, C_))
            for w, t in enumerate(T_): p = np.array(t); n = uni(np.cross(p[1] - p[0], p[2] - p[0])); n, p = (n, p) if n @ (p.mean(0) - c) > 0 else (-n, p[::-1]); ce = p.mean(0); z = i + (w if i % 2 == 0 else 1 - w); mt = MT[(z*2 + (j % 3 == 0)*1 + (z % 2)*(j % 2)) % 5]; m.cara(ce + (p - ce)*.86, n, W1, mt); m.cara(c + (p - c)*.985, n, t_('G2'), 'Metal')
    for h, k in ((0, 1.02),): m.loft([ovalo(c + e*r*(h + z), a, b, r*k*f, r*k*f, n=20, p=2, fase=.5) for z, f in ((-.05, .99), (-.03, 1.03), (.03, 1.03), (.05, .99))], met, 'Metal', (False, False), jit=.02)
    m.loft([ovalo(c + e*r*h, a, b, r*k, r*k, n=14, p=2, fase=.5) for h, k in ((.78, .66), (.86, .74), (.96, .60), (1.10, .30), (1.24, .26), (1.34, .12), (1.46, .06))], met, 'Metal', jit=.02); m.loft([ovalo(c - e*r*h, a, b, r*k, r*k, n=12, p=2, fase=.5) for h, k in ((.84, .56), (.94, .58), (1.06, .34), (1.18, .14), (1.32, .16), (1.42, .04))], met, 'Metal', jit=.02)
    for i in range(6): t = 2*math.pi*i/6; o = a*math.cos(t) + b*math.sin(t); m.tubo([c - e*r*.90 + o*r*.54, c - e*r*1.10 + o*r*.60], [.003]*2, met, 'Metal', n=4); m.gema(c - e*r*1.20 + o*r*.60, e, .010, .018, W1, MT[i % 4], n=5)
def baston(m, E):
    ella = S['ella']; G_, a, f, n = EV._ejes_arma(); q = lambda h, x=0.0, z=0.0: G_ + a*h + f*x + n*z; M0, M1, M2, M3, T0, T1, T2, T3, I0, I2, L0, L1, L2 = (t_(z) for z in ('M0', 'M1', 'M2', 'M3', 'T0', 'T1', 'T2', 'T3', 'I0', 'I2', 'L0', 'L1', 'L2')); m.en('Baston'); fu = uni(-n*.86 + f*.50)
    aro_ = lambda h, r, g_: m.loft([ovalo(q(h + z), f, n, r*k, r*k, n=14, p=2, fase=.5) for z, k in ((-g_, .84), (-g_*.5, 1), (g_*.5, 1), (g_, .84))], met, 'Metal', jit=.02); top = .660 if not ella else .640
    PI_ = .295; hs = np.linspace(-1.04 + PI_, top, 24); m.tubo([q(h) for h in hs], [.0245 + .0035*math.sin(i*1.9) for i in range(24)], lo(L2, L1, .45) if not ella else lo(I2, I0, .5), 'Madera', n=9, jit=.05); cordon(m, [q(h) + (f*math.cos(h*17) + n*math.sin(h*17))*.0275 for h in np.linspace(-.98 + PI_, top, 110)], .0055)                       # la madera, con su hilo de oro
    m.loft([ovalo(q(h + PI_), f, n, r, r, n=10, p=2, fase=.5) for h, r in ((-1.18, .004), (-1.10, .024), (-1.05, .036), (-1.00, .036), (-.97, .028))], met, 'Metal', jit=.02); cordel(m, [q(h) for h in np.linspace(-.15, .17, 14)], .0340, [CORAL[1], CORAL[2]] if not ella else [M1, M2], 'TelaS', n=8, paso=2.2); [aro_(h, .042, .014) for h in (-.17, .19)]
    for h in (-.44, .40):                                                                                                 # los canutos de azulejo
        m.loft([ovalo(q(h + z), f, n, .037, .037, n=12, p=2, fase=.5) for z in (-.055, .055)], lo(T3, T1, .5), 'Flor', jit=.02); [aro_(h + z, .043, .010) for z in (-.058, .058)]
        for i in range(5): t = 2*math.pi*i/5; o = f*math.cos(t) + n*math.sin(t); rombo(m, q(h) + o*.036, o, a, .034, (I2, I0), 'Flor'); rombo(m, q(h) + o*.041, o, a, .017, (CORAL[2], CORAL[1]), 'Flor')
    if not ella:
        aro_(top, .056, .020)
        for i in range(7): t = 2*math.pi*i/7; o = f*math.cos(t) + n*math.sin(t); x, zn = recta(q(top - .015) + o*.036, uni(a + o*.42), o, .185 if i % 2 else .150, 7, -.30); pluma(m, x, zn, .034, (I2, I0, I0, rgb('#8fb8f4'), M1), filo=.0035, cana=.0035)
        L = [(top, 0), (.80, -.020), (.93, -.030), (1.06, -.005), (1.160, .070), (1.200, .180), (1.175, .295), (1.090, .370), (.990, .372), (.935, .310), (.965, .250), (1.020, .262)]; P = linea(L, n=5); P = [G_ + a*h + fu*x for h, x in P]; K = len(P); m.tubo(P, [float(np.interp(i/(K - 1), (0, .25, .6, .85, 1), (.034, .036, .032, .024, .010))) for i in range(K)], met, 'Metal', n=10, arriba=np.cross(a, fu), jit=.02)          # el cayado, que se riza como la cola
        s_ = uni(np.cross(a, fu))
        for i in range(8, K - 14, 5): d = uni(P[i + 1] - P[i - 1]); o = uni(np.cross(s_, d)); o = o if o @ (P[i] - (G_ + a*1.05 + fu*.18)) > 0 else -o; petalo(m, P[i] + o*.026, uni(o + d*.55), s_, .078, .024, .5, (T3, T1) if (i//5) % 2 else None, g=.7, mat='Flor' if (i//5) % 2 else 'Metal')
        for i in range(6, K - 8, 4): d = uni(P[i + 1] - P[i - 1]); [m.gema(P[i] + e*s_*.030, e*s_, .012, .009, W1, ('VidT', 'VidA', 'VidB')[(i//4) % 3], n=6) for e in (1, -1)]
        bola(m, P[-1], .026, met, 'Metal', n=9)
        c = G_ + a*1.168 + fu*.185; m.en('FarolB'); m.piezas['FarolB'].update(pivote=c.copy(), padre='Baston'); r = .138; l_ = c - a*.345; m.tubo([c - a*.010, l_ + a*r*1.42], [.0065]*2, met, 'Metal', n=5); aro(m, c - a*.035, s_, .020, .0055, t_('G0'), n=12, n2=5); lampara(m, l_, a, r); borla(m, l_ - a*r*1.40, .100, (CORAL[2], CORAL[1]), .026, -a); S['foco_h'] = float((l_ - G_) @ a)
    else:
        aro_(top, .052, .018); c = q(.780); m.en('Baston')
        for i in range(2):                                                                                                # las hojas largas
            e = (1, -1)[i]; o = uni(n*e + f*.25); x, zn = recta(q(top - .010) + o*.030, uni(a*.9 + o*.75), uni(o - a*.4), .330, 9, -.55); pluma(m, x, zn, .046, (T3, T2, T1, T0), filo=.0055, cana=.0060, pf=((0, .4), (.2, .85), (.45, 1), (.7, .72), (.9, .28), (1, .02)), mat='Flor')
        m.loft([ovalo(q(h), f, n, r, r, n=14, p=2, fase=.5) for h, r in ((.655, .034), (.690, .070), (.720, .092), (.735, .086))], lo(T3, T1), 'Flor', jit=.02); m.en('Cubo'); m.piezas['Cubo'].update(pivote=c.copy(), padre='Baston')
        for j, (n_, L, w, ab, mt, g0) in enumerate(((6, .330, .078, .30, 'VidR', 0), (3, .270, .062, .10, 'VidW', .5))):                                              # el tulipán de vidrio
            for i in range(n_): t = 2*math.pi*(i + g0)/n_; o = f*math.cos(t) + n*math.sin(t); x = []; zn = []; e_ = np.linspace(0, 1, 10)
            for i in range(n_):
                t = 2*math.pi*(i + g0)/n_; o = f*math.cos(t) + n*math.sin(t); e_ = np.linspace(0, 1, 11); x = [q(.700) + a*L*z + o*(.050 + ab*.30*math.sin(math.pi*min(1, z*1.05))**.9 + (.075*max(0, z - .72)/.28 if j == 0 else -.03*z)) for z in e_]; zn = [uni(o - a*.2*(z - .5)) for z in e_]; pluma(m, x, zn, w, None, mt, filo=.0070 if j == 0 else None, cana=0, g=.22, pf=((0, .55), (.2, .92), (.45, 1.0), (.68, .78), (.86, .38), (1, .02)))
        m.gema(q(.850), a, .052, .110, W1, 'VidA', n=8)
        for i in range(4):                                                                                                # las sartas que cuelgan
            t = 2*math.pi*(i + .5)/4; o = f*math.cos(t) + n*math.sin(t); p = q(.690) + o*.088; n_ = f'Campana{i}'
            if n_ not in m.piezas: continue
            m.en(n_); m.piezas[n_].update(pivote=p.copy(), padre='Baston')
            for z, r in ((.060, .017), (.105, .022)): m.tubo([p - a*(z - .045 if z > .07 else 0), p - a*(z - r)], [.0032]*2, met, 'Metal', n=4); nazar(m, p - a*z, o, r, a, cols=(rgb('#ffd257'), rgb('#f0952a')) if (i + (z > .07)) % 2 else None)
            gota(m, p - a*.132, -a, .010, .040, 'VidA')
        S['foco_h'] = float((c - G_) @ a)
# ------------------------------------------------------------------------------ RAREZAS
def epico(m, E, viste):
    """Vidrios que brillan: en los hombros, en la diadema y flotando alrededor de la luz del bastón."""
    ella = S['ella']; cr = lambda p, d, L, w, mt: EV.cristal(m, p, d, L, w, mt); V1, V2 = ('VidT', 'VidB') if not ella else ('VidR', 'VidA')
    def hombros():
        en = S['en_hombros']
        for l, a0, sg in (('D', 90, 1), ('I', 270, -1)):
            m.en('TulipanH' + l)
            for i in range(5): p, n = en(a0 + (i - 2)*19, 1.02); cr(p + n*.014, uni(n + V(sg*.35, .20 + .25*(i % 2), 0)), .125 + .050*(i % 2), .024, V1 if i % 2 else V2)
    def corona():
        m.en('DiademaA')
        for sg in (1, -1):
            for i, l in enumerate((26, 44, 62)): p = R.casco(sg*l, float(np.interp(l, (0, 24, 46, 66), (69, 71, 65, 60))) + 9, .052); n = uni(p - S['O_casco']); cr(p, uni(n*.55 + Y), .150 - .024*i, .021 - .003*i, V1 if i % 2 else V2)
    def punta():
        G_, a, f, n = EV._ejes_arma(); c = G_ + a*S['foco_h'] if ella else m.piezas['FarolB']['pivote'] - a*.345; m.pieza('OrbitaA', c.copy(), 'Baston' if ella else 'FarolB')
        for i in range(6): t = 2*math.pi*i/6 + .4; o = f*math.cos(t) + n*math.sin(t); cr(c + o*(.235 if not ella else .205) - a*.055, a, .100, .018, V1 if i % 2 else V2)
    viste(m, 'armadura_epico', hombros); viste(m, 'casco_epico', corona); viste(m, 'arma_epico', punta)
def legendario(m, E, viste):
    """La rosa de vitral que gira detrás de la cabeza, las alas de luz que se abren sobre las otras, y plumas de luz en los tobillos."""
    ella = S['ella']; MT = ('VidT', 'VidB', 'VidA', 'VidC') if not ella else ('VidR', 'VidA', 'VidT', 'VidW'); pf = ((0, .30), (.25, .78), (.55, 1.0), (.80, .70), (.93, .34), (1, .02))
    def vitral():
        c = S['HC'] + V(0, .120, -.330); m.piezas['Aureola'].update(pivote=c.copy(), padre='Cabeza'); m.en('Aureola'); n = 16; q = lambda r, t, z=0.0: c + (X*math.sin(t) + Y*math.cos(t))*r + Z*z
        for r, g in ((.435, .0150), (.590, .0100)): h = [q(r, 2*math.pi*i/48) for i in range(48)]; cordon(m, h + h[:1], g)
        for i in range(n):
            t = 2*math.pi*i/n; o = uni(q(1, t) - c); L = .300 if i % 2 == 0 else .215
            for z in (1, -1): x, zn = recta(q(.440, t) + Z*z*.006, o, Z*z, L, 7, 0); pluma(m, x, zn, .086 if i % 2 == 0 else .072, None, MT[(i//2) % 4 if i % 2 == 0 else (i//2 + 2) % 4], filo=.0055 if z > 0 else None, cana=0, g=.10, pf=pf)
            m.gema(q(.435, t + math.pi/n), Z, .020, .016, W1, 'VidW', n=6)
            if i % 2 == 0: m.gema(q(.775, t), o, .013, .030, W1, 'VidW', n=5)
    def luz():
        c0 = {}
        for l, sg in (('D', 1), ('I', -1)):
            c = V(sg*.190, 1.360, -.400); n_ = 'AlaLuz' + l; m.pieza(n_, c.copy(), 'Torso'); no = uni(V(sg*.12, .05, -1)); k = 1.0 if not ella else .90
            for n, L, w, a0, a1, h, mt in ((9, .98, .074, 20, 108, 0, 'LuzP'), (7, .56, .062, 26, 100, .030, 'LuzQ')):              # dos vueltas: las largas atrás y las doradas, cortas, adelante
                for i in range(n): u = i/(n - 1); g = rad(a0 + (a1 - a0)*u); d = V(sg*math.sin(g), math.cos(g), -.16); La = L*(1.0 - .36*u**1.4)*k; x, zn = recta(c + d*.12 + no*(h + .004*(i % 2)), uni(d), no, La, 10, -.12, .26*sg); pluma(m, x, zn, w*k, None, mt, cana=0, g=.18, pf=((0, .22), (.20, .55), (.55, 1.0), (.80, .88), (.93, .46), (1, .02)))
    def tobillos():
        for l, sg in (('D', 1), ('I', -1)):
            b = S['TOBILLO']*V(sg, 1, 1) + V(sg*.125, .060, -.030); m.en('BabuchaP' + l)
            for i in range(4): d = uni(V(sg*(.62 - .12*i), .20 + .26*i, -.72 + .04*i)); x, zn = recta(b + V(0, .014*i, 0), d, V(sg, .1, .2), .190 + .034*i, 7, .10); pluma(m, x, zn, .028, None, 'LuzP' if i % 2 else 'LuzQ', cana=0, g=.2)
    def arma():
        G_, a, f, n = EV._ejes_arma(); c = m.piezas['OrbitaA']['pivote']; m.en('OrbitaA'); r = .285 if not ella else .250; h = [c + (f*math.cos(t) + n*math.sin(t))*r + a*.030*math.sin(3*t) for t in np.linspace(0, 2*math.pi, 40, endpoint=False)]; m.tubo(h + h[:2], [.0065]*42, W1, 'LuzQ', n=5, jit=0)
        for i in range(6): t = 2*math.pi*i/6; o = f*math.cos(t) + n*math.sin(t); x, zn = recta(c + o*r, uni(a + o*.35), o, .130, 6, .15); pluma(m, x, zn, .020, None, 'LuzP' if i % 2 else 'LuzQ', cana=0)
    viste(m, 'casco_legendario', vitral); viste(m, 'armadura_legendario', luz); viste(m, 'zapatos_legendario', tobillos); viste(m, 'arma_legendario', arma)
