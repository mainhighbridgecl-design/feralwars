"""Lo que se pone el Mau egipcio, él y ella, por ranuras: casco, armadura, pantalones, zapatos y arma. Todo se arma en reposo, apoyado en la piel de verdad.

Él, halconero: jubón verde con el peto de lino y sus cordones, manto de plumas de halcón, media capa con el halcón del sol, faldellín de plumas, botas y arco de alas.
Ella, escarabajo: collar ancho de cuentas, corpiño con el escarabajo alado, medio velo turquesa, falda abierta, botines y arco de media luna.
Los dos conservan lo de siempre: verde y turquesa, cuero café, hebilla y ribetes de oro, y las flechas de pluma roja en el carcaj.
"""
import math, random
import numpy as np
from scipy.spatial import cKDTree
import mau_cuerpo as B
import esfinge as G, esfinge2 as E2, esfinge_ropa as R, esfinge2_ropa as R2, esfinge_cuerpo as C, esfinge_vivo as EV
import gallo_espartano as GE
from prismas import *
from placas import superficie, linea, placa, ribete, region
from raton_ladron import bola, aro, disco, tela, cuerda
from escultura import malla, normales, pano, cordel, banda
from pano import Pano, capsula, elipsoide
X, Y, Z, S = G.X, G.Y, G.Z, G.S
gau = GE.gau; W1 = V(1, 1, 1); sm = C.sm
def t_(n): return getattr(G, n)
def ac(x): return min(1.0, max(0.0, x))
def tn(a, b, k=.45): return lambda u, q, c, n: mz(a, b, ac(k + .45*n[1] + .18*n[2]))                                     # para loft y tubo
def tm(a, b, k=.45): return lambda c, n, u, v: mz(a, b, ac(k + .45*n[1] + .18*n[2]))                                     # para malla y pano
def tp(a, b, filo=None, k=.45): return lambda u, v, p, n, d: filo if filo is not None and d < .007 else mz(a, b, ac(k + .45*n[1] + .18*n[2]))          # para placa
ROJO = [rgb(q) for q in ('#ff8a5e', '#e4492f', '#a62a24', '#5f1716')]
def materiales(m):
    ella = S['ella']; m.material('Cuero', (.56, .56, .56), rug=.75); m.material('Pluma', (.58, .58, .58), rug=.8); m.material('Madera', (.56, .56, .56), rug=.6); m.material('Hilo', (.60, .60, .60), rug=.9)
    m.material('Gema', (.03, .12, .06), emis=(.06, .80, .26) if not ella else (.03, .70, .74), fuerza=.95, rug=.2)
    m.material('Brasa', (.12, .06, .02), emis=(1.0, .42, .06), fuerza=1.1, rug=.5)
    L = ('#c98a56', '#8f5836', '#5c3524', '#321b16') if not ella else ('#d59a66', '#9c603c', '#653a28', '#371e18'); [setattr(G, f'L{i}', rgb(h)) for i, h in enumerate(L)]
def met(u, k, c, n): return mz(t_('G2'), t_('G1'), ac(.50 + .55*n[1] + .15*n[2]))
def cuero(a=2, b=0, k=.40): return tn(t_(f'L{a}'), t_(f'L{b}'), k)

# ------------------------------------------------------------------------------ plumas y placas
def pluma(m, p, d, n, L, w, c0, c1, barra, curva_=.0, punta=None, nb=3, grosor=.010, mat='Pluma', raquis=True):
    """Pluma de halcón: barrada, con la punta clara. barra: el color de las franjas."""
    pu = barra if punta is None else punta
    def col(u, x, lado): b = u < .82 and (u*(nb + .5)) % 1 > .62; k = .30 + .5*u + .22*abs(x); return mz(barra, c0, .12) if b else pu if u > .84 else mz(c0, c1, ac(k))
    n0 = len(m.piezas[m.act]['caras']); us = np.linspace(0, 1, 2*nb + 5); GE.pluma(m, np.asarray(p, float), d, n, L, w, col, curva_, grosor, us=tuple(us), raquis=t_('I1') if raquis else None)
    for c in m.piezas[m.act]['caras'][n0:]: c[3] = mat
def placas(m, *a, **k): return R.petalo(m, *a, **k)
def gota(m, p, d, n, L, w, c1, c0, canto=.0095, g=.012):
    """Una cuenta en forma de gota con su filo de oro: 34 triángulos."""
    d = uni(d); n = uni(n - d*np.dot(n, d)); s = np.cross(n, d); F_ = ((-.42, 0), (-.92, .30), (-.90, .58), (-.48, .84), (0, 1), (.48, .84), (.90, .58), (.92, .30), (.42, 0)); q = lambda kw, kl, h: np.array([p + s*w*x*kw + d*L*(.5 + (y - .5)*kl) + n*h for x, y in F_])
    m.loft([q(1, 1, -g*.3), q(1, 1, g*.4)], met, 'Metal', (False, True), jit=.02); a = 1 - canto/w; b = 1 - 2*canto/L; m.loft([q(a, b, g*.4), q(a*.62, b*.70, g)], lambda u, k, c, nn: mz(c1, c0, ac(.35 + .4*nn[1] + .3*((c - p) @ d)/L)), 'Metal', (False, True), jit=.03)
def _punto(f, u, v): p, n = f(u, v); return p, n
def cordon(m, P, r, a='G1', b='G2', mat='Metal'): m.tubo([np.asarray(p) for p in P], [r]*len(P), lambda u, k, c, n: mz(t_(b), t_(a), ac(.5 + .5*n[1] + .2*n[2])), mat, n=6, jit=.02)
def escarabajo(m, c, n, u, k, alas=0.0, mat='Gema'):
    """El escarabajo: caparazón que brilla partido en dos, cabeza de oro y patitas; con alas, si se le piden."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); q = lambda x, y, z=0.0: c + (s*x + u*y + n*z)*k
    m.loft([np.array([q(math.cos(t)*a, math.sin(t)*b - .08, z) for t in (2*math.pi*(i + .5)/14 for i in range(14))]) for a, b, z in ((.62, .80, -.06), (.62, .80, .10), (.52, .68, .28), (.30, .42, .40), (.05, .08, .44))], met, 'Metal', (False, True), jit=.02)
    for sg in (1, -1): m.loft([np.array([q(sg*(.045 + a*x), y*b - .16, z) for x, y in ((0, -1), (.55, -.86), (.95, -.40), (1, .12), (.86, .62), (0, .74))]) for a, b, z in ((.50, .62, .20), (.48, .60, .36), (.36, .48, .48), (.12, .20, .53))], W1, mat, (False, True), jit=0, jit_p=0)
    m.loft([np.array([q(math.cos(t)*a, .66 + math.sin(t)*b, z) for t in (2*math.pi*(i + .5)/9 for i in range(9))]) for a, b, z in ((.32, .20, .0), (.34, .22, .22), (.22, .14, .36), (.03, .03, .40))], met, 'Metal', (False, True), jit=.02)
    for sg in (1, -1):
        for y0, y1, x1 in ((.40, .86, .92), (.02, .10, 1.06), (-.36, -.72, .98)): m.tubo([q(sg*.50, y0, .10), q(sg*x1*.86, (y0 + y1)/2 + .06, .16), q(sg*x1, y1, .02)], [.055*k, .050*k, .030*k], met, 'Metal', n=5, jit=.02)
        if alas:
            for j, (g, L, w) in enumerate(((22, 1.0, .20), (2, .94, .20), (-18, .82, .19), (-38, .64, .17))): a = math.radians(g); d = uni(s*sg*math.cos(a) + u*math.sin(a) - n*.10); placas(m, q(sg*.42, .10 - .12*j, .04 - .02*j), d, n, L*alas*k, w*alas*k*.62, .010*k/.08*.5, .004, .0, ((t_('T3'), t_('T1')), (t_('M3'), t_('M1')), (ROJO[2], ROJO[0]), (t_('T3'), t_('T1')))[j], forma=R2.PLACA, g=.010, nervio=False, canto=.007, mat='Metal')
def halcon(m, c, n, u, k, g=.010):
    """El halcón del sol: alas abiertas en tres filas, cabeza de lado y disco. Va en relieve sobre la capa y el casco."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); q = lambda x, y, z=0.0: c + (s*x + u*y + n*z)*k; G0, G1, G2 = (t_(z) for z in ('G0', 'G1', 'G2'))
    def hoja(P, col, mat, z0=.0, h=.10): A = np.array([q(x, y, z0) for x, y in P]); m.loft([A, A + n*h*k], col, mat, (False, True), jit=.02, jit_p=.02)
    for sg in (1, -1):
        for i in range(7): a = math.radians(38 - 17*i); L = (1.0, 1.04, 1.0, .90, .76, .60, .46)[i]; b = V(.13*sg, .10 - .045*i, 0); d = V(sg*math.cos(a), math.sin(a), 0); p = V(-d[1], d[0], 0); w = .072; o = b + d*.12; hoja([(o + p*w*.5)[:2], (b + d*L*.80 + p*w)[:2], (b + d*L)[:2], (b + d*L*.86 - p*w)[:2], (o - p*w*.7)[:2]], G1 if i % 2 else G0, 'Metal', 0, .08)
        for i in range(4): a = math.radians(30 - 22*i); L = (.52, .52, .46, .38)[i]; b = V(.10*sg, .10 - .05*i, 0); d = V(sg*math.cos(a), math.sin(a), 0); p = V(-d[1], d[0], 0); w = .070; hoja([(b + p*w*.6)[:2], (b + d*L*.8 + p*w)[:2], (b + d*L)[:2], (b + d*L*.8 - p*w)[:2], (b - p*w*.6)[:2]], G2, 'Metal', .07, .07)
    hoja([(-.13, .16), (0, .24), (.13, .16), (.16, -.10), (.09, -.36), (-.09, -.36), (-.16, -.10)], G0, 'Metal', .10, .10)
    for i in (-1, 0, 1): hoja([(i*.09 - .05, -.34), (i*.09 + .05, -.34), (i*.20 + .07, -.74), (i*.20, -.82), (i*.20 - .07, -.74)], G1 if i else G0, 'Metal', .02, .09)
    m.loft([np.array([q(math.cos(t)*r, .33 + math.sin(t)*r, z) for t in (2*math.pi*(i + .5)/12 for i in range(12))]) for r, z in ((.13, .05), (.13, .16), (.08, .22))], G0, 'Metal', (False, True), jit=.02); hoja([(.09, .40), (.27, .32), (.20, .25), (.08, .28)], G2, 'Metal', .08, .08); m.gema(q(.03, .36, .21), n, .030*k, .02*k, t_('U1'), 'Metal', n=6)
    m.loft([np.array([q(math.cos(t)*r, .62 + math.sin(t)*r, z) for t in (2*math.pi*(i + .5)/16 for i in range(16))]) for r, z in ((.17, .02), (.17, .10), (.12, .14))], G1, 'Metal', (False, True), jit=.02); m.gema(q(0, .62, .13), n, .105*k, .05*k, W1, 'Gema', n=10)

# ------------------------------------------------------------------------------ ARMADURA
def torso(m, E):
    """Jubón (él) o corpiño (ella): cuerpo entallado con el peto claro adelante, atado con cordones de oro como siempre."""
    ella = S['ella']; m.pieza('Jubon', (0, 0, 0), G.NOMBRE); N = 72; ys = np.linspace(.870, 1.400 if not ella else 1.372, 18); W = 20 if not ella else 17; M0, M1, M2, M3, M4, I0, I1, I2 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'I0', 'I1', 'I2'))
    ab = lambda a: abs(((a + 180) % 360) - 180); off = lambda a, y: .034 - .012*math.exp(-(ab(a)/W)**4) + (.004*max(0, math.cos(math.radians(a*9)))**2 if ab(a) > 40 else 0)
    P = np.array([R2.anillo_t(E, y, N, lambda a, y=y: off(a, y)) for y in ys]); ce = V(0, 1.1, 0)
    def col(c, n, u, v):
        a = ab(360*v); y = ys[0] + (ys[-1] - ys[0])*u
        if a < W: return mz(I2, I0, ac(.45 + .4*n[1] + .3*n[2]))
        if 62 < a < 104 and not ella: return mz(t_('L2'), t_('L1'), ac(.40 + .4*n[1] + .2*n[2]))
        return mz(M3, M1, ac(.38 + .42*n[1] + .20*n[2]))
    malla(m, P, col, 'Tela', cv=True, ref=lambda q: (q - ce)*V(1, .1, 1), jit=.035); en = lambda a, y, k=0.0: R2.anillo_t(E, y, 1, lambda q: off(a, y) + k, a, a + 1)[0]
    for sg in (1, -1):
        cordon(m, [en(sg*W, y, .006) for y in ys[1:]], .0125)
        if not ella: [cordon(m, [en(sg*a, y, .004) for y in ys], .0070, 'L0', 'L2', 'Cuero') for a in (62, 104)]
    yl = np.linspace(.985, 1.300, 5)
    for i, y in enumerate(yl):                                                                                          # los cordones cruzados del peto
        for sg in (1, -1):
            p = en(sg*(W + 4), y, .010); n = uni((p - ce)*V(1, 0, 1)); aro(m, p, n, .017, .0060, t_('G0'), n=10, n2=5)
            if i < 4: m.tubo([en(sg*(W + 3)*(1 - 2*t), y + (yl[1] - yl[0])*t, .016 + .006*math.sin(math.pi*t) + (.004 if sg > 0 else 0)) for t in np.linspace(0, 1, 7)], [.0062]*7, mz(t_('G2'), t_('G1'), .6), 'Hilo', n=5, jit=.02)
    b = en(0, .955, .020); [m.tubo([b, b + V(sg*.045, -.03, .02), b + V(sg*.05, -.10, .02)], [.0065, .0065, .005], t_('G1'), 'Hilo', n=5) for sg in (1, -1)]
    C.de_piel(m, 'Jubon')
def manga(m, E, l, sg):
    """La manga corta, con tres vueltas, y lo que lleva cada antebrazo: en el del arco, el brazal largo; en el otro, vendas y el dedil."""
    ella = S['ella']; F = S['F2']; g = 'brazo' + l; H, Co, W = (E.pos[q + l] for q in ('Brazo', 'Antebrazo', 'Mano')); M1, M3, I0, I2, L0, L2 = (t_(q) for q in ('M1', 'M3', 'I0', 'I2', 'L0', 'L2')); m.pieza('Manga' + l, (0, 0, 0), G.NOMBRE); N = 20
    def an(a, b, t, k): P, n = B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g); return P + n*k
    P = np.array([an(H, Co, t, k) for t, k in ((.02, .030), (.12, .032), (.22, .034), (.32, .038), (.40, .046), (.44, .040))]); malla(m, P, tm(M3, M1, .40), 'Tela', cv=True, ref=lambda q: q - (H + (Co - H)*np.clip((q - H) @ (Co - H)/((Co - H) @ (Co - H)), 0, 1)), jit=.04); q = P[-2]; cordon(m, list(q) + [q[0]], .0105)
    m.pieza('Brazal' + l, (0, 0, 0), G.NOMBRE)
    if sg > 0:                                                                                                          # el brazal: placas de cuero montadas, tres correas y el escarabajo o la pluma
        ts = (.20, .26, .42, .60, .78, .90, .94); ks = (.030, .040, .044, .042, .038, .038, .026); P = np.array([an(Co, W, t, k) for t, k in zip(ts, ks)]); re = lambda q: q - (Co + (W - Co)*np.clip((q - Co) @ (W - Co)/((W - Co) @ (W - Co)), 0, 1)); malla(m, P, lambda c, n, u, v: mz(L2, L0, ac(.36 + .42*n[1] + .2*n[2])), 'Cuero', cv=True, ref=re, jit=.04)
        for i in (1, 5): cordon(m, list(P[i]) + [P[i][0]], .0115)
        for t in (.42, .60, .76): q = an(Co, W, t, .050); m.tubo(list(q) + [q[0]], [.0105]*(N + 1), tn(t_('L3'), t_('L1')), 'Cuero', n=5, jit=.03)
        d = uni(W - Co); p, n = B.en_hueso(F, Co, W, .54, 96, g); p, n = p[0] + n[0]*.052, n[0]
        if ella: escarabajo(m, p, n, -d, .066)
        else:
            for j, (t, L, w) in enumerate(((.30, .26, .040), (.36, .24, .036), (.36, .24, .036))): q, nn = B.en_hueso(F, Co, W, t, 96 + (0, 34, -34)[j], g); placas(m, q[0] + nn[0]*.050, d, nn[0], L, w, .010, .010, 0, (t_('M3'), t_('M0')), forma=R2.PLACA, g=.012, nervio=True, canto=.009, mat='Metal')
    else:
        for i in range(8):
            t = .50 + .056*i; q0, q1 = an(Co, W, t - .030, .018), an(Co, W, t + .034, .021); q = [mz(q0, q1, z) for z in (0, .2, .8, 1)]; ad = an(Co, W, t, .004); malla(m, np.array([mz(ad, q[0], .6), q[0]*.5 + q[1]*.5, q[2], mz(ad, q[3], .7)]), tm(I2, I0, .45) if i % 3 else tm(t_('L2'), t_('L0'), .4), 'Tela' if i % 3 else 'Cuero', cv=True, ref=lambda z, t=t: z - (Co + (W - Co)*t), jit=.05)
        q = an(Co, W, .935, .030); cordon(m, list(q) + [q[0]], .0110)
    [C.de_piel(m, n + l) for n in ('Manga', 'Brazal')]
def manto_plumas(m, E):
    """Tres vueltas de plumas de halcón, barradas, montadas como tejas."""
    R2.placas_hombro(m, E, ()); en = S['en_hombros']; az = random.Random(4); M0, M1, M2, M3, M4, I0, I1, G0, G1 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'I0', 'I1', 'G0', 'G1')); L0, L1, L2, L3 = (t_(q) for q in ('L0', 'L1', 'L2', 'L3'))
    for c in m.piezas['Pelerina']['caras']: c[3] = 'Tela'
    for fi, (v, n_, L, w, lev, cor) in enumerate(((.74, 22, .245, .046, .10, 0), (.50, 19, .225, .047, .17, .5), (.26, 15, .200, .047, .24, 0))):
        for i in range(n_):
            a = 360*(i + cor)/n_; p, n = en(a, v); q, _ = en(a, min(1.17, v + .22)); d = uni(q - p); lado = abs(math.sin(math.radians(a))); k = (1 + .20*lado)*az.uniform(.94, 1.06); c = ((L3, L1, I1, G1), (M4, M1, I0, G0), (M3, M0, M4, I0))[fi] if i % 4 or fi == 0 else (L3, L1, I1, G0); pluma(m, p + n*(.012 + .005*fi), uni(d + n*lev), n, L*k, w*(1 + .12*lado), c[0], c[1], c[2], curva_=-.10, punta=c[3], nb=3)
    EV.blanda(m, 'Pelerina', EV.pesos_pelerina)
def collar_cuentas(m, E):
    """El collar ancho de las reinas: cinco vueltas de cuentas y gotas, sobre una base turquesa."""
    R2.placas_hombro(m, E, (), base=.028); en = S['en_hombros']; T0, T1, T3, M1, M3, G0, G1, I0, I2 = (t_(q) for q in ('T0', 'T1', 'T3', 'M1', 'M3', 'G0', 'G1', 'I0', 'I2')); C2, C0 = rgb('#d8492f'), rgb('#ff9a72')
    for fi, (v, n_, L, w, cols, mt) in enumerate(((.80, 30, .135, .038, ((T3, T1),), 0), (.62, 28, .105, .034, ((I2, I0), (C2, C0)), .5), (.45, 24, .100, .034, ((M3, M1),), 0), (.29, 20, .085, .031, ((C2, C0), (I2, I0)), .5))):
        for i in range(n_): a = 360*(i + mt)/n_; p, n = en(a, v); q, _ = en(a, min(1.17, v + .2)); d = uni(q - p + n*.05); gota(m, p + n*(.012 + .004*fi), d, n, L*(1 + .1*abs(math.sin(math.radians(a)))), w, *cols[i % len(cols)])
    for v, r in ((.86, .012), (.17, .015), (.10, .012)): P = [en(a, v)[0] + en(a, v)[1]*.016 for a in np.arange(0, 361, 7.5)]; cordon(m, P, r)
    for i in range(22): p, n = en(360*i/22, .175); m.gema(p + n*.034, n, .0155, .012, W1 if i % 2 else G0, 'Gema' if i % 2 else 'Metal', n=6)
    EV.blanda(m, 'Pelerina', EV.pesos_pelerina)
def hombros(m, E):
    """En el hombro del arco, un ala de oro plegada (él) o un escarabajo alado (ella). El otro queda libre para sacar la flecha."""
    ella = S['ella']; en = S['en_hombros']; m.pieza('AstroD', (0, 0, 0), 'HombreraD'); p, n = en(90, .62); u = uni(en(90, .30)[0] - p)
    if ella: escarabajo(m, p + n*.052, uni(n + X*.5), uni(u + Y*.6), .085, alas=2.3)
    else:
        for j, (g, L, w) in enumerate(((-62, .30, .052), (-34, .36, .056), (-8, .39, .058), (18, .36, .056), (44, .30, .050))): q, nn = en(90 + g*.55, .34 + .03*abs(j - 2)); r, _ = en(90 + g*.75, 1.0); d = uni(r - q + nn*.10); placas(m, q + nn*(.050 + .006*(2 - abs(j - 2))), d, nn, L, w, .020, .014, .010, (t_('G2'), t_('G0')) if j % 2 == 0 else (t_('M3'), t_('M0')), forma=R2.PLACA, g=.018, canto=.011, nervio=True, mat='Metal')
        q, nn = en(90, .30); disco(m, q + nn*.074, nn, .062, .020, t_('G1'), 'Metal', n=16); aro(m, q + nn*.092, nn, .050, .009, t_('G0'), n=16); m.gema(q + nn*.092, nn, .034, .024, W1, 'Gema', n=8)
    EV.cuelga_de(m, 'AstroD', 'HombreraD'); m.pieza('AstroI', (0, 0, 0), 'HombreraI'); p, n = en(270, .42); aro(m, p + n*.045, n, .026, .009, t_('G1'), n=12); EV.cuelga_de(m, 'AstroI', 'HombreraI')
def bufanda(m, E):
    """Un pañuelo de lino enrollado al cuello, con su broche."""
    en = S['en_hombros']; K = 44; ella = S['ella']; a, b = rgb('#8f2a22'), rgb('#e2543a'); m.pieza('Bufanda', (0, 0, 0), G.NOMBRE)
    for i, (r, h, cae) in enumerate(((.050, .040, .050), (.046, .095, .020))[:2 if not ella else 0]):
        Q = np.array([en(360*j/K, 0)[0] + V(math.sin(2*math.pi*j/K), 0, math.cos(2*math.pi*j/K))*(.016 + .026*max(0, math.cos(2*math.pi*j/K))) + Y*(h - cae*max(0, math.cos(2*math.pi*j/K))**2) for j in range(K)]); Q = R2.aparta(Q[None], r*.8, 4)[0]; se = []; ola = lambda j: 1 + .12*math.sin(j*2*math.pi*5/K + i*2) + .07*math.sin(j*2*math.pi*11/K + i)
        for j in range(K + 1): p = Q[j % K]; d = uni(Q[(j + 1) % K] - Q[(j - 1) % K]); o = uni(V(p[0], 0, p[2])); se.append(ovalo(p, o, Y, r*.9*ola(j), r*ola(j + 3), n=10, p=2.1, fase=.5 + .15*math.sin(j*.7)))
        m.loft(se, tn(a, b, .42), 'Tela', (False, False), jit=.035)
        if i == 0: p = Q[0] + V(0, -.02, r + .008); n = uni(V(0, .1, 1)); disco(m, p, n, .048, .016, t_('G1'), 'Metal', n=16); m.gema(p + n*.014, n, .030, .020, W1, 'Gema', n=8)
    EV.blanda(m, 'Bufanda', lambda P: C.cuatro(*R.pesos_caida(P)))

# ------------------------------------------------------------------------------ la media capa: cuelga del hombro izquierdo y deja libre el carcaj
FC, CC = 12, 10; FHC, CHC = (0, 3, 6, 9, 11), (0, 2, 4, 6, 9); CAPA = {}
def largo_capa(): return .90 if not S['ella'] else .91
def nueva_capa(): return Pano(CAPA['plano'], gravedad=14.0, aire=3.0, doblez=.14, roce=.18, freno=1.2, piso=.105)
def capa(m, E, choques):
    ella = S['ella']; en = S['en_hombros']; L = largo_capa(); A = np.linspace(100, 196, CC); w = .80; ag = np.array([en(a, .82)[0] + en(a, .82)[1]*(.014 + .010*math.cos(i*2.1)) for i, a in enumerate(A)]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ag, axis=0), axis=1))]); o = np.array([V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) for a in A]); ab = 1.62
    pl = np.array([[(d[c]*(1 + (ab - 1)*(f/(FC - 1))**.8), -L*f/(FC - 1), 0) for c in range(CC)] for f in range(FC)])[..., :2]; X0 = np.array([[ag[c] - Y*L*.97*f/(FC - 1) + o[c]*(.03 + .26*(f/(FC - 1))**.9) for c in range(CC)] for f in range(FC)]); CAPA.update(plano=pl, agarre=ag); p = nueva_capa(); p.poner(X0)
    for i in range(360): p.paso(ag, choques, 1/60, V(0, 0, 0))
    Q = p.malla().copy(); CAPA['X0'] = Q.copy(); CAPA['plano'] = Q[:1] + (Q - Q[:1])*1.06; c_ = CAPA['campo'] = EV.Campo('Manto', Q, FHC, CHC, 'Torso'); c_.huesos(m, p.marcos(FHC, CHC)); CAPA['agarre_w'] = EV.pesos_pelerina(ag)[1]
    F, K = 24, 28; fino = np.array([[EV.catmull(Q, y*(FC - 1)/(F - 1), x*(CC - 1)/(K - 1)) for x in range(K)] for y in range(F)]); f, N = R.superficie_de(fino, V(.1, 1.0, .1)); m.pieza('Capa', (0, 0, 0), G.NOMBRE); M0, M1, M2, M3, M4, T1, T3, G1 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T3', 'G1')); az = random.Random(7)
    ho = lambda c, n: ac(.42 + .40*n[1] + .50*abs(n[0])); do = tm(t_('L3'), t_('L1'), .3) if not ella else tm(rgb('#7a2a20'), rgb('#d8573a'), .3)
    pano(m, fino, N, .016, lambda c, n, u, v: mz(M4, M2, ho(c, n)) if u > .80 else mz(M3, M1, ho(c, n)), 'Tela', dorso=do, borde=G1, jit=.035)
    for L_ in ([(0, u) for u in np.linspace(0, 1, 22)], [(1, u) for u in np.linspace(0, 1, 22)]): m.tubo([f(v, u, .004)[0] for v, u in L_], [.0125]*len(L_), met, 'Metal', n=6, jit=.02)
    m.tubo([f(v, .80, .006)[0] for v in np.linspace(.01, .99, 22)], [.0075]*22, met, 'Metal', n=5, jit=.02)
    n_ = 12 if not ella else 14                                                                                         # el ruedo: él, de plumas; ella, de borlas de cuentas
    for i in range(n_):
        v = (i + .5)/n_; p, n = f(v, .985); d = uni(f(v, 1)[0] - f(v, .90)[0])
        if not ella:
            for z in (0, 1): q, nn = f(min(.99, v + z*.5/n_), .94 if z else .985); pluma(m, q + nn*(.008 if z else -.004), uni(d + nn*.05), nn, (.150 if z else .185)*az.uniform(.85, 1.12), .036, *(((M4, M1, t_('I1')) if z else (t_('L3'), t_('L0'), t_('I1')))), punta=G1, nb=2, raquis=False, grosor=.007)
        else: placas(m, p + n*.004, d, n, .115 + .03*(i % 2), .030, .008, .006, 0, ((T3, T1), (ROJO[2], ROJO[0]))[i % 2], forma=R.LOTO, g=.011, nervio=False, canto=.007, mat='Metal')
    c, n = f(.50, .40, .010); u = uni(f(.50, .20)[0] - f(.50, .60)[0]); n0 = len(m.piezas['Capa']['caras']); (halcon(m, c, n, u, .235) if not ella else escarabajo(m, c, n, u, .112, alas=2.5))
    if ella: q = c + uni(u)*.155; m.gema(q + n*.004, n, .040, .020, ROJO[1], 'Metal', n=12); aro(m, q + n*.006, n, .044, .009, t_('G0'), n=16)
    s = uni(np.cross(u, n)); u_ = np.cross(n, s); an = float(np.linalg.norm(f(.75, .40)[0] - f(.25, .40)[0]))*2; al_ = float(np.linalg.norm(f(.5, .60)[0] - f(.5, .20)[0]))/.40; sg_ = 1 if (f(.75, .40)[0] - f(.25, .40)[0]) @ s > 0 else -1
    for q in m.piezas['Capa']['caras'][n0:]:                                                                            # el dibujo se dobla con la tela: cada punto va a su sitio sobre ella
        o = []
        for p in q[0]: e = p - c; pp, nn = f(min(.985, max(.015, .50 + sg_*(e @ s)/an)), min(.985, max(.015, .40 - (e @ u_)/al_)), .010); o.append(pp + nn*max(.003, e @ n))
        q[0] = np.array(o); w = m._normal(q[0]); lw = np.linalg.norm(w); w = w/lw if lw > 1e-12 else q[1]; q[1] = w if w @ q[1] > -.2 else -w
    hp = EV.pesos_pelerina
    def g(P): B1, W_ = c_.pesos(P); B2, W2 = hp(P); return B1 + B2[1:], np.concatenate([W_[:, :1]*W2[:, :1], W_[:, 1:], W_[:, :1]*W2[:, 1:]], 1)
    EV.blanda(m, 'Capa', lambda P: C.cuatro(*g(P)))

# ------------------------------------------------------------------------------ PANTALONES: cinto, faldellín y lo que cuelga
FALDA = EV.FALDA
def faldellin(m, E):
    """Él: lino plisado corto y encima plumas de cuero. Ella: falda abierta a los lados con el paño del medio."""
    ella = S['ella']; M0, M1, M2, M3, M4, I0, I1, I2, I3, G1, G2 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'I0', 'I1', 'I2', 'I3', 'G1', 'G2')); n0 = set(m.piezas); L = .330 if not ella else .470
    R.falda(m, E, 'Lino', 200, 520, L, 9, 65, 1.16, lambda c, n, u, v: (I0, I2)[int(v*64) % 2] if u < .80 else mz(M3, M1, ac(.5 + .5*n[1])) if u < .93 else mz(G2, G1, ac(.5 + .5*n[1])), lambda c, n, u, v: I3, I1, V(0, 0, 0), k=.034, sale=.36, gordo=.012, plisa=.013, forma=(lambda v: 1.0) if not ella else (lambda v: .70 + .30*abs(math.cos(math.pi*(v*2 - .5)))**.8))
    if not ella:
        for fi, (y, L_, w, n_, cor) in enumerate(((.880, .330, .056, 15, .5), (.905, .250, .054, 15, 0))):
            m.pieza(f'Faldon{fi}', (0, 0, 0))
            for i in range(n_):
                g = 360*(i + cor)/n_; a_ = abs(((g + 180) % 360) - 180)
                if a_ < 15 or 150 < a_: continue
                p, n = R2.cintura(E, g, y, .070 + .022*fi); d = uni(-Y + n*(.36 + .10*fi)); c = (t_('L3'), t_('L1')) if (i + fi) % 2 else (M3, M0); placas(m, p, d, n, L_, w, .018, .014, .016, c, forma=R.HOJA, g=.015, canto=.010, nervio=True, mat='Cuero' if (i + fi) % 2 else 'Metal')
    f, Q = R.falda(m, E, 'Pano', -15, 15, .520 if not ella else .640, 14, 9, 1.20, tm(M3, M1, .42) if ella else tm(M3, M1, .42), lambda c, n, u, v: M4, G1, V(0, 0, 0), k=.076, sale=.42, gordo=.08, forma=lambda v: 1.0 - .22*abs(2*v - 1), grosor=.016)
    for z in (0, 1): R.ribete_en(m, f, [(z, u) for u in np.linspace(0, 1, 14)], .0115)
    R.ribete_en(m, f, [(v, 1) for v in np.linspace(0, 1, 9)], .0125); R.ribete_en(m, f, [(v, .80) for v in np.linspace(.03, .97, 7)], .0065); c, n = f(.5, .46, .008); u = uni(f(.5, .3)[0] - f(.5, .6)[0]); (halcon(m, c, n, u, .070) if not ella else escarabajo(m, c, n, u, .040, alas=1.7))
    if ella:
        for i, (a, b) in enumerate(((36, 100), (260, 324))):
            f, Q = R.falda(m, E, f'Lado{i}', a, b, .600, 13, 11, 1.34, tm(M3, M1, .40), lambda c, n, u, v: mz(rgb('#7a2a20'), rgb('#d8573a'), .5), G1, V(0, 0, 0), k=.050, ondas=2, hondo=.016, sale=.44, gordo=.05, forma=lambda v, i=i: 1.0 - .45*(v if i == 0 else 1 - v)**1.4 if False else 1.0 - .30*abs(2*v - 1)**1.6, grosor=.015)
            for z in (0, 1): R.ribete_en(m, f, [(z, u) for u in np.linspace(0, 1, 13)], .0105)
            R.ribete_en(m, f, [(v, 1) for v in np.linspace(0, 1, 11)], .0115); [m.gema(f(v, .86, .008)[0], f(v, .86)[1], .015, .010, W1 if j % 2 else t_('G0'), 'Gema' if j % 2 else 'Metal', n=6) for j, v in enumerate(np.linspace(.12, .88, 7))]
    for n in [q for q in m.orden if q not in n0]: EV.de_falda(m, n)
def cinto(m, E):
    ella = S['ella']; m.pieza('Cinto', (0, 0, 0), 'Cadera'); K = 60; ci = lambda g, y, k: R2.cintura(E, g, y, k)[0]
    P = np.array([[ci(360*j/K, y, k) for j in range(K)] for y, k in ((.858, .058), (.868, .092), (.905, .098), (.942, .092), (.952, .056))]); malla(m, P, lambda c, n, u, v: mz(t_('L3'), t_('L1'), ac(.36 + .4*n[1] + .25*n[2])), 'Cuero', cv=True, ref=lambda q: (q - V(0, .905, 0))*V(1, .4, 1), jit=.04)
    for y in (.868, .942): cordon(m, [ci(360*j/K, y, .097) for j in range(K + 1)], .0085)
    for g in range(30, 331, 20 if not ella else 15):
        p, n = R2.cintura(E, g, .905, .104)
        if ella: m.gema(p, n, .017, .012, W1 if (g // 15) % 2 else t_('G0'), 'Gema' if (g // 15) % 2 else 'Metal', n=6)
        else: m.gema(p, n, .013, .010, t_('G1'), 'Metal', n=6)
    p, n = R2.cintura(E, 0, .905, .112); disco(m, p, n, .092, .024, t_('G2'), 'Metal', n=20); aro(m, p + n*.016, n, .084, .012, t_('G0'), n=24, n2=6); escarabajo(m, p + n*.022, n, Y, .062); EV.cuelga_de(m, 'Cinto', 'Cadera')
def colgantes(m, E):
    """Lo que usa para cazar: la bolsa de semillas de trampa, la soga de enredadera y, en ella, el frasco del Nilo."""
    ella = S['ella']; Lh = t_('M2'); ho0, ho1 = rgb('#bfe86a'), rgb('#4f9a3c')
    p, n = R2.cintura(E, 62, .880, .118); m.pieza('Bolsa', p + Y*.02, 'Cadera'); s = uni(np.cross(Y, n)); c = p - Y*.085 + n*.012
    m.loft([ovalo(c + Y*h, s, n, a, b, n=14, p=2.6, fase=.5) for h, a, b in ((-.085, .040, .024), (-.070, .074, .044), (-.010, .084, .052), (.045, .074, .044), (.060, .050, .030))], cuero(), 'Cuero', jit=.04); f = superficie(lambda x, y: c + s*x + Y*y + n*(.058 - 2.0*x*x - 1.2*(y - .02)**2), c - n); placa(m, f, [(-.078, .062), (.078, .062), (.070, .000), (0, -.045), (-.070, .000)], du=.04, dv=.03, grosor=.012, col=tp(t_('L2'), t_('L0'), t_('G1')), mat='Cuero', jit=.03); m.gema(c + n*.074 - Y*.018, n, .016, .012, t_('G0'), 'Metal', n=8)
    for a, L in ((-.03, .10), (.02, .13), (.05, .09)): m.mechon(c + s*a + Y*.052, uni(Y + s*a*4 + n*.3), L, .020, .007, ho1, ho0, arriba=n, mat='Pluma', dobla=n*.2)          # los brotes que asoman
    m.tubo([p + Y*.03 - s*.04, c + Y*.06 - s*.05], [.010, .010], t_('L1'), 'Cuero', n=5); m.tubo([p + Y*.03 + s*.04, c + Y*.06 + s*.05], [.010, .010], t_('L1'), 'Cuero', n=5)
    p, n = R2.cintura(E, 296, .880, .116); m.pieza('Soga', p + Y*.02, 'Cadera'); s = uni(np.cross(Y, n)); c = p - Y*.100 + n*.010
    for j in range(3): cordel(m, [c + (s*math.cos(t)*(.070 + .010*j) + Y*math.sin(t)*(.092 + .008*j)) + n*(.014*j + .008*math.sin(3*t + j)) for t in np.linspace(0, 2*math.pi, 22)[:-1]], .0135, [rgb('#5d8a3a'), rgb('#86b04c'), rgb('#3f6a2c')], 'Hilo', n=5, cierra=True)
    for t in (.6, 2.2, 3.9, 5.2): q = c + s*math.cos(t)*.085 + Y*math.sin(t)*.105 + n*.036; m.mechon(q, uni(s*math.cos(t) + Y*math.sin(t) + n*.6), .062, .020, .006, ho1, ho0, arriba=n, mat='Pluma')
    m.tubo([p + Y*.03, c + Y*.10 + n*.02, c + Y*.07 + n*.045], [.012]*3, t_('L1'), 'Cuero', n=5)
    if ella:
        p, n = R2.cintura(E, 88, .880, .116); m.pieza('Frasco', p + Y*.02, 'Cadera'); c = p - Y*.085; s = uni(np.cross(Y, n)); m.loft([ovalo(c + Y*h, s, n, r, r, n=10, p=2.1, fase=.5) for h, r in ((-.052, .018), (-.040, .036), (-.005, .040), (.022, .026), (.032, .014))], W1, 'Gema', jit=0); m.loft([ovalo(c + Y*h, s, n, r, r, n=10, p=2.1, fase=.5) for h, r in ((.026, .020), (.032, .024), (.046, .024), (.052, .014))], met, 'Metal', jit=.02); m.tubo([p + Y*.03, c + Y*.05], [.006, .006], t_('G1'), 'Metal', n=5)

# ------------------------------------------------------------------------------ ZAPATOS
def bota(m, E, l, sg):
    """Caña de cuero con vuelta arriba, correas, y los dedos afuera con sus garras."""
    ella = S['ella']; F = S['F2']; A, K_ = E.pos['Canilla' + l], E.pos['Pie' + l]; g = 'pierna' + l; N = 20; m.pieza('Bota' + l, (0, 0, 0), G.NOMBRE); t0 = .36 if not ella else .52; L0, L1, L2, L3 = (t_(q) for q in ('L0', 'L1', 'L2', 'L3'))
    an = lambda t, k: (lambda P, n: P + n*k)(*B.en_hueso(F, A, K_, np.full(N, t), 360*np.arange(N)/N, g)); ts = np.linspace(t0, .98, 8); P = np.array([an(t, .030 + .004*math.sin(t*20)) for t in ts]); re = lambda q: q - (A + (K_ - A)*np.clip((q - A) @ (K_ - A)/((K_ - A) @ (K_ - A)), 0, 1)); malla(m, P, lambda c, n, u, v: mz(L2, L0, ac(.36 + .42*n[1] + .22*n[2])), 'Cuero', cv=True, ref=re, jit=.045)
    V_ = np.array([an(t0 + .02, .034), an(t0 - .03, .048), an(t0 - .015, .062), an(t0 + .08, .062), an(t0 + .10, .040)]); malla(m, V_, tm(t_('M3'), t_('M1'), .42) if not ella else tm(t_('I2'), t_('I0'), .5), 'Tela', cv=True, ref=re, jit=.04); q = an(t0 + .085, .066); cordon(m, list(q) + [q[0]], .0105)
    for t in ((.56, .72, .88) if not ella else (.70, .86)): q = an(t, .040); m.tubo(list(q) + [q[0]], [.0135]*(N + 1), tn(L3, L1), 'Cuero', n=5, jit=.03); p, n = B.en_hueso(F, A, K_, t, 62, g); aro(m, p[0] + n[0]*.052, n[0], .021, .0065, t_('G0'), n=10, n2=5)
    p, n = B.en_hueso(F, A, K_, t0 + .05, 0, g); (pluma(m, p[0] + n[0]*.070, uni(K_ - A), n[0], .20, .036, t_('M4'), t_('M0'), t_('I1'), punta=t_('G0'), nb=2) if not ella else escarabajo(m, p[0] + n[0]*.070, n[0], uni(A - K_), .042))
    C.de_piel(m, 'Bota' + l); m.pieza('Zapato' + l, m.piezas['Pie' + l]['pivote'].copy(), 'Pie' + l); k = S['pata']; x = K_[0]; c0 = V(x, 0, .03); q = lambda z, y, a, b, c: c0 + (ovalo(V(x + sg*.004, y, z), X, Y, a, b, c, n=16, p=2.5, fase=.5) - c0)*k
    m.loft([q(-.122, .056, .044, .040, .036), q(-.100, .072, .072, .068, .050), q(-.030, .086, .088, .086, .066), q(.040, .074, .102, .070, .060), q(.092, .058, .104, .050, .046), q(.100, .056, .092, .036, .036)], lambda u, i, c, n: L3 if n[1] < -.6 else mz(L2, L0, ac(.38 + .42*n[1] + .15*n[2])), 'Cuero', jit=.04)
    q = [c0 + (V(x + sg*.004 + math.cos(t)*.107, .060 + math.sin(t)*.060, .090) - c0)*k for t in np.linspace(math.radians(-20), math.radians(200), 14)]; cordon(m, q, .0110)
def zapatos(m, E): [bota(m, E, l, sg) for l, sg in (('D', 1), ('I', -1))]

# ------------------------------------------------------------------------------ CASCO
def casco_base():
    La, Fi = np.arange(-88, 89, 4.0), np.arange(-60, 261, 5.0); O = S['HC'] + V(0, -.010, 0); D = np.array([R.casco_d(l, f) for l in La for f in Fi]); P = S['masa'].rayo(O[None], D, .62); S['r_casco'] = R.Red(La, Fi, np.linalg.norm(P - O, axis=1).reshape(len(La), len(Fi))); S['O_casco'] = O
def gorro(m, E):
    """El gorro de cuero de siempre, hecho halcón: el pico de oro baja por la frente, un ojo a cada lado y plumas que caen por la nuca."""
    casco_base(); O = S['O_casco']; m.pieza('Gorro', S['HC'].copy(), 'Cabeza'); hu = [R._hueco_oreja(s, .03).buffer(3.0) for s in (1, -1)]; esc = (.0050, .0050); f = superficie(lambda l, a: R.casco(l, a, .034), O); M0, M1, M2, M3, M4, G0, G1, G2, U1 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'G0', 'G1', 'G2', 'U1'))
    Bo = linea([(-80, 60), (-60, 74), (-34, 80), (-14, 72), (0, 58, 1), (14, 72), (34, 80), (60, 74), (80, 60), (84, 110), (74, 158), (44, 186), (0, 192), (-44, 186), (-74, 158), (-84, 110)], cerrada=True, n=4); placa(m, f, Bo, hu, du=4.0, dv=4.6, grosor=.018, col=lambda u, v, p, n, d: G1 if d < .010 else mz(M4, M2, ac(.36 + .42*n[1] + .16*abs(n[2]))) if abs(u) < 12 else mz(M3, M1, ac(.36 + .42*n[1] + .16*abs(n[2]))), mat='Cuero', esc=esc, jit=.035)
    for ho in hu: b = list(ho.exterior.coords)[:-1]; ce = np.mean(b, axis=0); b = linea([tuple(q) for q in b[::max(1, len(b)//14)]], cerrada=True, n=2); cordon(m, [R.casco(x, y, .052) for x, y in b] + [R.casco(*b[0], .052)], .0120)
    for sg in (1, -1): cordon(m, [R.casco(sg*l, a, .056) for l, a in linea([(12, 76), (12, 100), (13, 130), (12, 160), (10, 188)], n=5)], .0085)
    # el pico: un gancho macizo entre las cejas
    ca = [(0, 86, .010), (.20, 76, .046), (.42, 65, .088), (.66, 54, .112), (.86, 46, .104), (1, 41.5, .070)]; cs = [curva([(t, R.casco(0, a, k)) for t, a, k in ca], t) for t in np.linspace(0, 1, 13)]; rr = lambda t: float(np.interp(t, (0, .2, .45, .70, .88, 1), (.056, .092, .084, .054, .026, .003))); se = []
    for i, c in enumerate(cs): d = uni(cs[min(12, i + 1)] - cs[max(0, i - 1)]); n = np.cross(X, d); n = uni(n if n @ (c - O) > 0 else -n); t = i/12; se.append(ovalo(c, X, n, rr(t), rr(t)*.72, rr(t)*.6, n=12, p=1.8, fase=.5))
    m.loft(se, lambda u, k, c, n: mz(G2, G0, ac(.42 + .5*n[1] + .35*n[2])) if u < .74 else mz(U1, t_('L2'), ac(.3 + .5*n[1])), 'Metal', jit=.02)
    for i in range(9):                                                                                                  # la corona de plumas cortas que se echa hacia atrás
        l = (i - 4)*9.0; p = R.casco(l, 80 - .10*abs(l), .040); q = R.casco(l*1.35, 100, .150); pluma(m, p, uni(q - p), uni(p - O), .250 - .014*abs(i - 4), .038, *((t_('I2'), t_('I0'), t_('L2')) if i % 2 else (t_('L3'), t_('L0'), t_('I1'))), punta=G1 if i % 2 else t_('I0'), nb=2)
    for sg in (1, -1):                                                                                                  # los ojos del halcón y la raya que les baja
        c = R.casco(sg*20, 67, .050); n = uni(uni(c - O) + Z*.30); m.loft([c0_ for c0_ in ([c + (X*math.cos(t)*r + uni(np.cross(n, X))*math.sin(t)*r) + n*h for t in (2*math.pi*(i + .5)/14 for i in range(14))] for r, h in ((.056, -.03), (.056, .012), (.044, .022)))], G1, 'Metal', (False, True), jit=.02); m.gema(c + n*.018, n, .040, .022, W1, 'Gema', n=10); m.gema(c + n*.036, n, .018, .010, U1, 'Metal', n=8)
        P = [R.casco(sg*l, a, .056) for l, a in linea([(33, 82), (46, 80), (60, 82), (72, 90)], n=4)]; m.tubo(P, [.020*(1 - .75*i/(len(P) - 1)) for i in range(len(P))], mz(U1, t_('L3'), .3), 'Metal', n=6, aplana=.6)
        for j, (l, a, L) in enumerate(((56, 90, .20), (64, 104, .23), (70, 120, .22))): p = R.casco(sg*l, a, .050); n = uni(p - O); q = R.casco(sg*l, a + 22, .05); pluma(m, p, uni(q - p + n*.030 + X*sg*.02), n, L, .036, (M4, t_('L3'), M3)[j], (M1, t_('L0'), M0)[j], t_('I1'), punta=G0, nb=2)
    crestas(m, ((0, 176, .56, .060), (22, 172, .50, .056), (-22, 172, .50, .056), (42, 164, .40, .050), (-42, 164, .40, .050)))
def crestas(m, L, cols=None):
    """Las plumas largas de la nuca: cada una cuelga de su propia cadena de huesos."""
    O = S['O_casco']; M0, M1, M3, M4, G0, I1, L0, L3 = (t_(q) for q in ('M0', 'M1', 'M3', 'M4', 'G0', 'I1', 'L0', 'L3'))
    for i, (l, a, La, w) in enumerate(L):
        p = R.casco(l, a, .040); n = uni(p - O); d0 = uni(R.casco(l, a + 12, .04) - p + n*.02); d1 = uni(V(math.sin(math.radians(l))*.40, -1, -.32)); K = 13; x = p.copy(); P = [x.copy()]
        for j in range(K): x = x + uni(mz(d0, d1, suave((j + .5)/K*2.2)))*La/K; P.append(x.copy())
        cl = [(j/K, q) for j, q in enumerate(P)]; wf = EV.cadena(m, f'Cresta{i}_', P, 'Cabeza', 4); m.pieza(f'PlumaC{i}', (0, 0, 0), G.NOMBRE); c = ((M4, M1), (L3, L0), (L3, L0), (M3, M0), (M3, M0))[i] if cols is None else cols[i]; GE_ = lambda u: curva(cl, u); ba = I1; nb = 4
        def col(u, x_, lado, c=c): return mz(ba, c[0], .12) if u < .82 and (u*(nb + .5)) % 1 > .62 else G0 if u > .86 else mz(c[0], c[1], ac(.3 + .5*u + .2*abs(x_)))
        n0 = len(m.piezas[m.act]['caras']); GE.pluma(m, p, d1, uni(n*.6 + V(0, .1, -1)), La, w, col, 0, .011, us=tuple(np.linspace(0, 1, 14)), raquis=I1, tr=GE_)
        for q in m.piezas[m.act]['caras'][n0:]: q[3] = 'Pluma'
        ar = cKDTree(np.array(P)); EV.blanda(m, f'PlumaC{i}', lambda X_, wf=wf, ar=ar: wf(ar.query(X_)[1]/K))
def diadema(m, E):
    """La diadema del escarabajo alado: las alas suben junto a las orejas, y por detrás cae un pañuelo corto de tres hojas."""
    casco_base(); O = S['O_casco']; m.pieza('Gorro', S['HC'].copy(), 'Cabeza'); G0, G1, G2, M0, M1, M3, M4, T1, T3 = (t_(q) for q in ('G0', 'G1', 'G2', 'M0', 'M1', 'M3', 'M4', 'T1', 'T3')); hu = [R._hueco_oreja(s, .03).buffer(3.0) for s in (1, -1)]
    f = superficie(lambda l, a: R.casco(l, a, .028), O); Bo = linea([(-84, 92), (-66, 76), (-40, 74), (-18, 68), (0, 60), (18, 68), (40, 74), (66, 76), (84, 92), (80, 128), (58, 160), (24, 182), (0, 186), (-24, 182), (-58, 160), (-80, 128)], cerrada=True, n=4); placa(m, f, Bo, hu, du=4.4, dv=5.0, grosor=.015, col=lambda u, v, p, n, d: G1 if d < .010 else mz(M3, M1, ac(.36 + .42*n[1] + .16*abs(n[2]) + .16*math.cos(math.radians(u*9)))), mat='Tela', esc=(.005, .005), jit=.035)
    L = linea([(-82, 92), (-66, 77), (-40, 75), (-18, 69), (0, 61), (18, 69), (40, 75), (66, 77), (82, 92)], n=5); P = [R.casco(l, a, .050) for l, a in L]; m.tubo(P, [.021]*len(P), met, 'Metal', n=8, jit=.02); P = [R.casco(l, a + 6.5, .048) for l, a in L]; m.tubo(P, [.0095]*len(P), met, 'Metal', n=6, jit=.02)
    for l in (-62, -46, 46, 62): p = R.casco(l, float(np.interp(l, [q[0] for q in L], [q[1] for q in L])), .070); m.gema(p, uni(p - O), .019, .014, W1, 'Gema', n=8)
    c = R.casco(0, 70, .062); n = uni(V(0, .32, 1)); up = uni(Y - n*Y.dot(n)); escarabajo(m, c, n, up, .078)
    for sg in (1, -1):
        for j, (g, La, w, k) in enumerate(((58, .200, .036, 0), (40, .235, .038, 1), (22, .245, .038, 0), (6, .215, .034, 2))): a = math.radians(g); d = uni(X*sg*math.cos(a) + up*math.sin(a) - n*(.42*math.cos(a))); placas(m, c + X*sg*.036 + up*(.012 - .012*j) + n*(.004 - .005*j), d, n, La, w, .012, .010, 0, ((T3, T1), (ROJO[2], ROJO[0]), (M3, M0))[k], forma=R2.PLACA, g=.013, nervio=True, canto=.008, mat='Metal')
    m.gema(c + up*.105 + n*.008, n, .036, .022, ROJO[1], 'Metal', n=12); aro(m, c + up*.105 + n*.010, n, .040, .009, G0, n=16)
    for i, (l, La, w) in enumerate(((0, .46, .100), (30, .42, .088), (-30, .42, .088))):                                  # el pañuelo
        p = R.casco(l, 172, .036); n = uni(p - O); d0 = uni(R.casco(l, 184, .036) - p + n*.02); d1 = uni(V(math.sin(math.radians(l))*.30, -1, -.26)); K = 12; x = p.copy(); P = [x.copy()]
        for j in range(K): x = x + uni(mz(d0, d1, suave((j + .5)/K*2.4)))*La/K; P.append(x.copy())
        wf = EV.cadena(m, f'Cresta{i}_', P, 'Cabeza', 4); m.pieza(f'PlumaC{i}', (0, 0, 0), G.NOMBRE); nn = uni(n*V(1, .2, 1)); s = uni(np.cross(Y, nn)); W_ = [float(np.interp(j/K, (0, .3, .8, 1), (.62, .92, 1.0, .72)))*w for j in range(K + 1)]; co = 7; Q = np.array([[P[j] + s*W_[j]*z*1.0 - nn*(.030*z*z - .010*math.cos(z*7)) - Y*(.030*(1 - z*z)*(j == K)) for z in np.linspace(-1, 1, co)] for j in range(K + 1)]); N = normales(Q, O); pano(m, Q, N, .012, lambda c, n_, u, v: mz(G2, G1, .7) if .80 < u < .87 else mz(M4, M1, ac(.40 + .4*n_[1] + .25*math.cos(v*12))), 'Tela', dorso=lambda c, n_, u, v: ROJO[2], borde=G1, jit=.03)
        for z in np.linspace(-.8, .8, 5): q = Q[-1, int(round((z + 1)/2*(co - 1)))]; bola(m, q - Y*.018, .015, G0 if abs(z) > .5 else T1, 'Metal', n=7)
        ar = cKDTree(np.array(P)); EV.blanda(m, f'PlumaC{i}', lambda X_, wf=wf, ar=ar: wf(ar.query(X_)[1]/K))

# ------------------------------------------------------------------------------ ARMA: el arco, la cuerda, las flechas y el carcaj
TENSION = .205                                                  # de la empuñadura a la cuerda en reposo
def ejes_arco():
    """Dónde lo toma la mano izquierda: G_, hacia dónde va la pala de arriba (a), hacia dónde sale la flecha (f) y el costado (s)."""
    d, n, s = G.EJES_MANO['D']; W = S['MUNECA']; a = uni(s); t = math.radians(24); f = uni(d*math.cos(t) - n*math.sin(t)); f = uni(f - a*np.dot(a, f)); return W + d*.092 + n*.066, a, f, np.cross(a, f)
PALA = [(0, (.0, .000)), (.12, (.115, .022)), (.32, (.290, .030)), (.52, (.455, -.028)), (.70, (.600, -.112)), (.84, (.705, -.182)), (.93, (.785, -.196)), (1.0, (.850, -.150))]
MUESCA = (.735, -.205)
ALTO_N, PASA = .115, (.150, .010, .050)                         # a qué altura de la cuerda va la flecha y por dónde pasa: al costado de la pala, sobre la mano
def arco(m, E):
    """El arco: empuñadura de cuero, dos palas que se doblan de verdad y la cuerda en dos mitades. Él: las palas son alas de halcón. Ella: dos medias lunas con cuernos de gacela."""
    ella = S['ella']; G_, a, f, s = ejes_arco(); W0, W1_, W2, W3, G0, G1, G2, M0, M1, M3, M4, I0, I1, I2 = (t_(q) for q in ('W0', 'W1', 'W2', 'W3', 'G0', 'G1', 'G2', 'M0', 'M1', 'M3', 'M4', 'I0', 'I1', 'I2')); m.pieza('Arco', G_, 'ManoD'); P = lambda x, y, z=0.0: G_ + a*x + f*y + s*z; az = random.Random(2)
    if ella: W0, W1_, W2, W3 = I0, I1, I2, t_('I3')
    m.loft([ovalo(P(x, .000), s, f, r, r*1.15, n=12, p=2.3, fase=.5) for x, r in ((-.115, .026), (-.100, .034), (-.050, .030), (0, .032), (.050, .030), (.100, .034), (.115, .026))], tn(t_('L3'), t_('L1')), 'Cuero', jit=.04)
    for i in range(7): x = -.078 + .026*i; cordon(m, [P(x + .010*math.sin(t), math.cos(t)*.038, math.sin(t)*.034) for t in np.linspace(0, 2*math.pi, 13)], .0060, 'L0', 'L2', 'Hilo')
    for x in (-.118, .118): m.loft([ovalo(P(x + h, .010), s, f, r, r*1.2, n=12, p=2.2, fase=.5) for h, r in ((-.022, .030), (-.014, .042), (.014, .042), (.022, .030))], met, 'Metal', jit=.02)
    p = P(0, .052); (halcon(m, P(.0, .044), f, a, .050) if False else m.gema(p, f, .026, .020, W1, 'Gema', n=8))
    for z, l in ((1, 'A'), (-1, 'B')):
        cu = lambda t: curva([(q, V(*x, 0)) for q, x in PALA], t); pu = lambda t, h=0.0, w=0.0: (lambda c: P(z*c[0], c[1], w) + f*0*h)(cu(t)); m.pieza('Pala' + l + '0', P(z*.115, .020), 'Arco'); m.pieza('Pala' + l + '1', pu(.52), 'Pala' + l + '0'); K = 26; T = np.linspace(.10, 1.0, K)
        for pz, t0, t1 in (('0', .10, .54), ('1', .50, 1.0)):
            m.en('Pala' + l + pz); tt = np.linspace(t0, t1, 13); se = []
            for t in tt: c = pu(t); d = uni(pu(min(1, t + .01)) - pu(max(0, t - .01))); n = uni(np.cross(d, s)); n = n if n @ f > 0 else -n; w = float(np.interp(t, (.1, .3, .6, .85, 1), (.034, .040, .034, .024, .008))); se.append(ovalo(c, s, n, w, w*.62, n=10, p=2.4, fase=.5))
            m.loft(se, lambda u, k, c, n, t0=t0, t1=t1: mz(W3, W1_, ac(.35 + .4*n[1] + .3*abs(n[0]))) if n @ f < .3 else mz(W2, W0, ac(.4 + .5*n[1])), 'Madera', jit=.04)
            for t in ((.24, .40) if pz == '0' else (.56, .72, .90)): c = pu(t); d = uni(pu(min(1, t + .01)) - pu(t - .01)); n = uni(np.cross(d, s)); w = float(np.interp(t, (.1, .3, .6, .85, 1), (.034, .040, .034, .024, .012))); m.loft([ovalo(c + d*h, s, n, w*k, w*k*.72, n=10, p=2.3, fase=.5) for h, k in ((-.014, 1.0), (-.009, 1.28), (.009, 1.28), (.014, 1.0))], met, 'Metal', jit=.02)
        m.en('Pala' + l + '1'); c = pu(1.0); d = uni(pu(1) - pu(.95)); m.gema(c + d*.016, d, .020, .034, W1 if ella else G0, 'Gema' if ella else 'Metal', n=6); q = P(z*MUESCA[0], MUESCA[1]); aro(m, pu(.90), uni(pu(.92) - pu(.88)), .028, .008, G0, n=12, n2=5)
        if not ella:                                                                                                    # las plumas de las palas, por delante y apuntando a la punta
            for pz, L in (('0', ((.20, .150, 34), (.30, .165, 28), (.40, .170, 24))), ('1', ((.54, .165, 22), (.64, .150, 20), (.74, .130, 18)))):
                m.en('Pala' + l + pz)
                for i, (t, La, g) in enumerate(L):
                    c = pu(t); d = uni(pu(t + .02) - pu(t - .02)); n = uni(np.cross(d, s)); n = n if n @ f > 0 else -n
                    for w in (1, -1): r = math.radians(g); pluma(m, c + n*.018 + s*w*.018, uni(d*math.cos(r) + n*math.sin(r)*.9 + s*w*.22), uni(s*w + n*.4), La, .026, *((M4, M1, I1) if i % 2 == 0 else (t_('G3'), G1, G0)), punta=G0 if i % 2 == 0 else M1, nb=2, raquis=False, grosor=.007, mat='Pluma' if i % 2 == 0 else 'Metal')
        else:
            for pz, L in (('0', ((.18, .95), (.34, 1.0), (.48, .9))), ('1', ((.60, .8), (.74, .7)))):                      # la media luna de oro calada y las gemas
                m.en('Pala' + l + pz)
                for t, k in L: c = pu(t); d = uni(pu(t + .02) - pu(t - .02)); n = uni(np.cross(d, s)); n = n if n @ f > 0 else -n; placas(m, c + n*.014 - d*.02, uni(d + n*.55), uni(n - d*.55), .150*k, .034*k, .008, .008, 0, ((M3, M0), (ROJO[2], ROJO[0]))[int(t*50) % 2], forma=R2.PLACA, g=.012, nervio=False, canto=.008, mat='Metal'); m.gema(c + n*.030, n, .015, .012, W1, 'Gema', n=6)
        m.pieza('Cuerda' + l, q, 'Pala' + l + '1'); y = P(ALTO_N, -TENSION); y0 = q; D = y - y0; Lc = float(np.linalg.norm(D)); m.tubo([y0 + D*t for t in np.linspace(0, 1, 6)], [.0062]*6, mz(I1, I0, .5), 'Hilo', n=5, jit=0)
    n0 = P(ALTO_N, -TENSION); flecha(m, 'Flecha', n0, uni(P(*PASA) - n0), s, 'Arco', 1.0)
    m.en('Arco'); m.loft([ovalo(P(PASA[0] - .030 + h, .012, z), s, f, a_, b_, n=8, p=2.4, fase=.5) for h, z, a_, b_ in ((-.010, .028, .012, .016), (0, .040, .026, .020), (.010, .044, .030, .022))], met, 'Metal', jit=.02)                # el apoyo de la flecha
LF = .80
def flecha(m, nombre, p, d, s, padre, escala=1.0, plumas=True):
    """Una flecha con la cola en p: palo claro, punta de acero verde y tres plumas rojas."""
    m.pieza(nombre, p, padre, escala); s = uni(s - d*np.dot(s, d)); u = np.cross(d, s); m.tubo([p + d*LF*t for t in (0, .5, .93)], [.0105, .0105, .0100], tn(t_('W2'), t_('W0'), .5), 'Madera', n=6, jit=.03); q = p + d*LF*.90
    m.loft([np.array([q + d*h + s*w*x + u*w2*y for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))]) for h, w, w2 in ((0, .012, .012), (.012, .034, .012), (.050, .026, .011), (.115, .001, .001))], lambda u_, k, c, n: mz(rgb('#7f96a0'), rgb('#e6f4f2'), ac(.4 + .5*n[1] + .2*n[2])), 'Metal', jit=.03); m.loft([ovalo(q + d*h, s, u, r, r, n=8, p=2, fase=.5) for h, r in ((-.030, .012), (-.024, .017), (.006, .017), (.012, .012))], met, 'Metal', jit=.02)
    for i in range(3 if plumas else 0):
        t = 2*math.pi*i/3 + .5; e = s*math.cos(t) + u*math.sin(t); la = np.cross(d, e); A = [(.02, .010), (.035, .048), (.125, .046), (.175, .010)]; ab = [p + d*x + e*y for x, y in A]; k = .004
        for sg in (1, -1): q_ = np.array(ab)[::sg] + la*k*sg; m.cara(q_, m._normal(q_)/np.linalg.norm(m._normal(q_)), mz(ROJO[2], ROJO[1] if i else ROJO[0], .75), 'Pluma')
    m.loft([ovalo(p + d*h, s, u, r, r, n=6, p=2, fase=.5) for h, r in ((-.012, .008), (-.004, .013), (.016, .013), (.020, .010))], ROJO[1], 'Metal', jit=.02)
def carcaj(m, E):
    """El carcaj cruza la espalda por la derecha; las plumas rojas asoman sobre el hombro con que tensa. La correa pasa por el pecho."""
    ella = S['ella']; F = S['F2']; G0, G1, G2, M0, M1, M3, L0, L1, L2, L3 = (t_(q) for q in ('G0', 'G1', 'G2', 'M0', 'M1', 'M3', 'L0', 'L1', 'L2', 'L3')); at = -Z; A = V(-.255, 1.440, -.395); Bj = V(-.085, .900, -.380); d = uni(Bj - A); n = uni(at - d*np.dot(at, d)); s = np.cross(d, n); La = float(np.linalg.norm(Bj - A)); m.pieza('Carcaj', V(-.17, 1.24, -.20), 'Torso'); r = lambda t: float(np.interp(t, (0, .08, .5, .9, 1), (.098, .092, .084, .070, .050)))
    m.loft([ovalo(A + d*La*t, s, n, r(t), r(t)*.86, n=16, p=2.3, fase=.5) for t in (0, .08, .25, .5, .75, .92, 1.0, 1.03)], lambda u, k, c, nn: mz(L3, L0, ac(.34 + .42*nn[1] + .25*abs(nn[0]))), 'Cuero', (False, True), jit=.045); m.loft([ovalo(A + d*La*t, s, n, r(t)*.90, r(t)*.76, n=16, p=2.3, fase=.5) for t in (0, .10)], t_('U1'), 'Cuero', (False, True), jit=0, hueco=True)
    for t, g in ((.01, .016), (.17, .010), (.62, .010), (.93, .014)): cordon(m, [A + d*La*t + (s*math.cos(q)*r(t) + n*math.sin(q)*r(t)*.86)*1.04 for q in np.linspace(0, 2*math.pi, 21)], g)
    c = A + d*La*.40 + n*r(.4)*.90; (halcon(m, c, n, -d, .078) if not ella else escarabajo(m, c, n, -d, .046, alas=1.6))
    for i, (w, z) in enumerate(((-1, .30), (1, .30))): p = A + d*La*.60 + s*w*.040 + n*r(.6)*.80; (pluma(m, p, uni(d + s*w*.25), n, .25, .034, t_('M4'), M1, t_('I1'), punta=G0, nb=2) if not ella else placas(m, p, uni(d + s*w*.25), n, .21, .034, .010, .008, 0, (t_('T3'), t_('T1')), forma=R2.PLACA, g=.012, nervio=True, canto=.008, mat='Metal'))
    az = random.Random(5)
    for i, (x, y) in enumerate(((0, 0), (.050, .020), (-.050, .016), (.026, -.040), (-.028, -.040), (.004, .046))): p = A + s*x + n*y - d*(.215 + az.uniform(-.045, .045)); dd = uni(d + s*az.uniform(-.05, .05) + n*az.uniform(-.05, .05)); pz = 'Carcaj'; n0 = len(m.piezas); flecha(m, f'_f{i}', p, dd, s, 'Torso'); q = m.piezas.pop(f'_f{i}'); m.orden.remove(f'_f{i}'); m.piezas['Carcaj']['caras'] += [c for c in q['caras'] if (c[0].mean(0) - A) @ d < .04]; m.en('Carcaj')
    # la correa: del hombro derecho a la cadera izquierda, por encima de todo
    m.pieza('Correa', (0, 0, 0), G.NOMBRE); en = S['en_hombros']; P, N = [], []
    for y, g, k in ((1.405, 238, .125), (1.440, 262, .115), (1.440, 288, .110), (1.395, 316, .112), (1.310, 338, .104), (1.205, 4, .088), (1.100, 32, .080), (1.010, 60, .080), (.965, 92, .082), (.960, 124, .088), (.965, 152, .100)): P.append((y, g if g > 200 else g + 360, k))
    Q = linea([(y, g) for y, g, _ in P], n=5); ks = np.interp(np.linspace(0, len(P) - 1, len(Q)), range(len(P)), [q[2] for q in P])
    pts = [R2.anillo_t(E, y, 1, lambda z, k=k: k, g, g + 1)[0] for (y, g), k in zip(Q, ks)]; nn = [uni(p - V(0, p[1] - .02, 0)) for p in pts]; banda(m, pts, nn, .032, .010, lambda u, k, c, n_: mz(L3, L1, ac(.36 + .4*n_[1] + .3*n_[2])), 'Cuero', jit=.04)
    for i in range(3, len(pts) - 3, 5): m.gema(pts[i] + nn[i]*.013, nn[i], .012, .008, G1, 'Metal', n=6)
    i = len(pts)*5//11; aro(m, pts[i] + nn[i]*.016, nn[i], .040, .011, G0, n=14); EV.blanda(m, 'Correa', EV.pesos_pelerina if False else (lambda X_: C.cuatro(*C.pesos_cuerpo(X_))))
