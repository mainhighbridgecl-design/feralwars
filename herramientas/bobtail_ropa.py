"""Lo que se pone el Bobtail samurái, él y ella, por ranuras: casco, armadura, pantalones, zapatos y arma. Se arma en reposo, apoyado en la piel de verdad.

El emblema de los dos es una flor de cerezo de cinco pétalos con la huella de un gato al medio.
Él, el sol naciente: kabuto negro de costillas con cuernos de oro y melena blanca, coraza de láminas rojas con remaches de oro, hombreras grandes, casaca azul noche abierta para el rabo.
Ella, el cerezal: casco morado con cuernos finos, rama de cerezo y cintas, coraza morada, un lazo enorme a la espalda, casaca que se deshoja y falda de tablas.
Lo de siempre sigue: laca roja (él) y morada (ella), casco negro con cuernos de oro, mangas azul noche, vaina negra con contera de oro y la katana.
"""
import math, random
import numpy as np
from scipy.spatial import cKDTree
import bobtail_cuerpo as BC, negro_ropa as T, mau_cuerpo as B, mau_ropa as TM
import esfinge as G, esfinge2 as E2, esfinge_ropa as R, esfinge2_ropa as R2, esfinge_cuerpo as C, esfinge_vivo as EV
from prismas import *
from placas import superficie, linea, placa
from raton_ladron import bola, aro, disco
from escultura import malla, normales, pano, cordel, banda
from pano import Pano
X, Y, Z, S = G.X, G.Y, G.Z, G.S
W1, t_, ac, tn, tm, met, cordon, placas, cuero = T.W1, T.t_, T.ac, T.tn, T.tm, T.met, T.cordon, T.placas, T.cuero
rad = math.radians; sm = C.sm
def _normal_de(z): return z[3] if np.ndim(z[3]) else z[1]                                                              # loft pinta con (u, k, c, n) y pano con (c, n, u, v)
def tn(a, b, k=.45): return lambda *z: mz(a, b, ac(k + .45*_normal_de(z)[1] + .18*_normal_de(z)[2]))
def met(*z): n = _normal_de(z); return mz(t_('G2'), t_('G0'), ac(.50 + .42*n[1] + .22*n[2]))
AC = [rgb(h) for h in ('#ffffff', '#dde6f0', '#a3b0c4', '#66738c')]; NEG = [rgb(h) for h in ('#7b7688', '#3c3846', '#211e29', '#110f16')]; PAJ = [rgb(h) for h in ('#f6dfa0', '#d3ac5c', '#8e6a30')]; SOL = [rgb(h) for h in ('#ff7a52', '#e2322b', '#9c1a20')]
acero = lambda u, k, c, n: mz(AC[2], AC[0], ac(.38 + .48*n[1] + .22*n[2]))
negro = lambda u, k, c, n: mz(NEG[3], NEG[0], ac(.20 + .48*n[1] + .25*n[2]))
laca = lambda k=.40, a='M3', b='M0': (lambda c, n, u, v: mz(t_(a), t_(b), ac(k - .06 + .42*n[1] + .24*n[2])))
def materiales(m):
    ella = S['ella']; TM.materiales(m)
    for i, h in enumerate(('#b98a62', '#7d5236', '#4c2f22', '#291812')): [setattr(M_, f'L{i}', rgb(h)) for M_ in (G, R, R2)]
    for n, r in (('Laca', .35), ('Tela', .85), ('Paja', .9), ('Melena', .8)): m.material(n, (.57, .57, .57), rug=r)
    m.material('Metal', (.58, .58, .58), met=.25, rug=.38) if 'Metal' not in m.mats else None
    m.material('Gema', (.16, .02, .02), emis=(1.0, .16, .06) if not ella else (1.0, .22, .58), fuerza=1.0, rug=.2); m.material('Acero', (.62, .62, .64), met=1.0, rug=.22)
    m.material('LunaLuz', (.16, .10, .03), emis=(1.0, .62, .16) if not ella else (1.0, .52, .76), fuerza=1.05, rug=.3); m.material('Sombra', (.16, .05, .02), emis=(1.0, .26, .08) if not ella else (.86, .30, 1.0), fuerza=1.0, rug=.5); m.material('Ojito', (.14, .10, .02), emis=(1.0, .74, .16), fuerza=1.1, rug=.3); m.material('Petalo', (.55, .42, .48), emis=(.34, .13, .21), fuerza=1.0, rug=.7)

# ------------------------------------------------------------------------------ dibujos
def ficha(m, P, n, h, col, mat='Metal', k=.86): P = np.asarray(P, float); m.loft([P - n*.004, P + n*h, P*k + P.mean(0)*(1 - k) + n*h*1.4], col, mat, (False, True), jit=.02, jit_p=.01)
def huella(m, c, n, u, k, col, mat='Metal', h=.006):
    s = np.cross(u, n); q = lambda x, y: c + (s*x + u*y)*k
    ficha(m, [q(x, y) for x, y in ((0, .22), (.30, .06), (.44, -.22), (.30, -.46), (0, -.38), (-.30, -.46), (-.44, -.22), (-.30, .06))], n, h, col, mat)
    for x, y, a, b in ((-.50, .16, .15, .20), (-.18, .50, .15, .21), (.18, .50, .15, .21), (.50, .16, .15, .20)): ficha(m, [q(x + a*math.cos(t), y + b*math.sin(t)) for t in np.arange(7)*2*math.pi/7], n, h, col, mat)
PETA = ((.16, 0), (.42, .30), (.74, .36), (.98, .20), (.86, 0), (.98, -.20), (.74, -.36), (.42, -.30))
def flor(m, c, n, u, k, cols=None, centro=None, mat='Metal', h=.008, pata=True):
    """La flor de cerezo: cinco pétalos con su muesca y la huella al medio. cols: (borde, pétalo)."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); a_, b_ = cols or (t_('G2'), t_('G0'))
    for i in range(5):
        t = 2*math.pi*i/5; d = u*math.cos(t) + s*math.sin(t); p = np.cross(n, d); q = np.array([c + (d*x + p*y)*k for x, y in PETA]); ce = c + d*k*.6
        m.loft([q - n*.004, q + n*h, q*.80 + ce*.20 + n*h*1.5], lambda uu, kk, cc, nn: mz(a_, b_, ac(.5 + .4*nn[1] + .2*nn[2])) if uu < .55 else b_, mat, (False, True), jit=.02, jit_p=.01)
    col = centro if centro is not None else t_('M2'); q = np.array([c + (u*math.cos(t) + s*math.sin(t))*k*.40 for t in np.arange(10)*2*math.pi/10]); ficha(m, q, n, h*2.0, col, mat, .92)
    if pata: huella(m, c + n*h*2.7 - u*k*.02, n, u, k*.27, t_('G0'), 'Metal', .004)
    else: m.gema(c + n*h*2.6, n, k*.13, k*.08, t_('G0'), 'Metal', n=5)
def estampa(m, f, c, hacer, dv=.16, du=.14):
    """Dibuja algo plano en el punto c = (v, u) de la tela f y después lo dobla con ella."""
    p, n = f(*c, .010); ab = uni(f(c[0], min(.98, c[1] + .12))[0] - f(c[0], max(.02, c[1] - .12))[0]); u = -ab if ab[1] < 0 else ab; n0 = len(m.piezas[m.act]['caras']); hacer(p, n, u); s = uni(np.cross(u, n)); u2 = np.cross(n, s)
    a, b = f(min(.99, c[0] + dv), c[1])[0], f(max(.01, c[0] - dv), c[1])[0]; an = float(np.linalg.norm(a - b))/(min(.99, c[0] + dv) - max(.01, c[0] - dv)); sg = 1 if (a - b) @ s > 0 else -1; a, b = f(c[0], min(.99, c[1] + du))[0], f(c[0], max(.01, c[1] - du))[0]; al = float(np.linalg.norm(a - b))/(min(.99, c[1] + du) - max(.01, c[1] - du))
    for q in m.piezas[m.act]['caras'][n0:]:
        o = []
        for x in q[0]: e = x - p; pp, nn = f(min(.99, max(.01, c[0] + sg*(e @ s)/an)), min(.99, max(.01, c[1] - (e @ u2)/al)), .010); o.append(pp + nn*max(.002, e @ n))
        q[0] = np.array(o); w = m._normal(q[0]); lw = np.linalg.norm(w); w = w/lw if lw > 1e-12 else q[1]; q[1] = w if w @ q[1] > -.2 else -w

# ------------------------------------------------------------------------------ ARMADURA
def lamina(m, P0, P1, col, mat='Laca', ref=None, g=.020, cv=True, canto=None, jit=.03):
    """Una lámina de laca: de la línea P0 (arriba) a la P1 (abajo), con su canto grueso."""
    P0, P1 = np.asarray(P0), np.asarray(P1); ce = (P0.mean(0) + P1.mean(0))/2 if ref is None else ref; N = normales(np.array([P0, mz(P0, P1, .5), P1]), ce, cv=cv); pano(m, np.array([P0, mz(P0, P1, .5) + N[1]*.006, P1]), N, g, col, mat, cv=cv, dorso=lambda c, n, u, v: t_('M4'), borde=canto if canto is not None else t_('G1'), jit=jit)
def coraza(m, E):
    """Cinco vueltas de láminas que se montan, con sus remaches de oro de siempre; arriba, la placa del pecho con la flor."""
    ella = S['ella']; m.pieza('Jubon', (0, 0, 0), G.NOMBRE); N = 48; ys = (1.205, 1.125, 1.045, .965, .885); alto = .098; ab = lambda a: abs(((a + 180) % 360) - 180); ce = V(0, 1.05, 0); ref = lambda q: (q - ce)*V(1, .1, 1)
    en = lambda y, a, k: R2.anillo_t(E, y, 1, lambda z: k, a, a + 1)[0]
    P = np.array([R2.anillo_t(E, y, N, lambda a: .020) for y in np.linspace(.862, 1.415 if not ella else 1.400, 12)]); malla(m, P, tm(t_('T3'), t_('T1'), .36), 'Tela', cv=True, ref=ref, jit=.03)                                                       # el acolchado azul de abajo
    for i, y in list(enumerate(ys))[::-1]:                                                                              # las de arriba van por encima
        k = .046 + .0035*(4 - i); a, b, c, d = (R2.anillo_t(E, yy, N, lambda q, kk=kk: kk) for yy, kk in ((y + alto*.52, k - .020), (y + alto*.46, k - .002), (y - alto*.46, k + .016), (y - alto*.54, k + .004)))
        osc = ('M4', 'M1') if not ella else (('M4', 'M1') if i % 2 else ('M3', 'M0')); malla(m, np.array([a, b, c, d, R2.anillo_t(E, y - alto*.50, N, lambda q: .018)]), lambda c_, n, u, v, osc=osc: t_('G1') if .70 < u < .80 else mz(t_(osc[0]), t_(osc[1]), ac(.40 + .40*n[1] + .30*n[2] + (.06 if int(v*N) % 2 else -.04))), 'Laca', cv=True, ref=ref, jit=.02)
        q = R2.anillo_t(E, y - alto*.50, N, lambda a: k + .012); cordon(m, list(q) + [q[0]], .0075)
        for j in range(16):
            g = 360*(j + .5*(i % 2))/16
            if ab(g) < 10 and i < 1: continue
            p = en(y + .004, g, k + .010); n = uni((p - ce)*V(1, 0, 1)); m.gema(p, n, .0165, .013, t_('G0') if not ella else (t_('G0') if j % 2 else t_('T1')), 'Metal', n=5)
    # la placa del pecho y la de la espalda
    for g0, sg in ((0, 1), (180, -1)):
        W = 58 if sg > 0 else 62; fi = []
        for y, w, k in ((1.262, W, .050), (1.300, W, .062), (1.345, W*.92, .064), (1.390, W*.72, .062), (1.412, W*.60, .046)): fi.append([en(y, g0 + a, k) for a in np.linspace(-w, w, 15)])
        fi = np.array(fi); N_ = normales(fi, ce, cv=False); pano(m, fi, N_, .020, lambda c, n, u, v: mz(t_('M4'), t_('M1'), ac(.40 + .42*n[1] + .28*abs(n[2]))), 'Laca', dorso=lambda *q: t_('M4'), borde=t_('G1'), jit=.02); L = list(fi[0]) + list(fi[1:, -1]) + list(fi[-1][::-1]) + list(fi[:-1, 0][::-1]); cordon(m, [p + uni((p - ce)*V(1, .2, 1))*.006 for p in L], .0095)
        for s_ in (1, -1): p = en(1.352, g0 + s_*W*.72, .076); m.gema(p, uni((p - ce)*V(1, 0, 1)), .024, .016, t_('G0'), 'Metal', n=8)
    p = en(1.318, 0, .078); flor(m, p, uni(V(0, .12, 1)), Y, .078 if not ella else .068); C.de_piel(m, 'Jubon')
def manga(m, E, l, sg):
    """La manga azul acolchada y, en el antebrazo, el kote: tiras de laca negra sobre tela, con aros de oro y la chapa que cubre el dorso."""
    ella = S['ella']; F = S['F2']; g = 'brazo' + l; H, Co, W = (E.pos[q + l] for q in ('Brazo', 'Antebrazo', 'Mano')); N = 18; ref = lambda A, B_: (lambda q: q - (A + (B_ - A)*np.clip((q - A) @ (B_ - A)/((B_ - A) @ (B_ - A)), 0, 1)))
    an = lambda a, b, t, k: (lambda q: q[0] + q[1]*k)(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g)); m.pieza('Manga' + l, (0, 0, 0), G.NOMBRE); c0, c1 = (t_('T3'), t_('T1')) if not ella else (t_('T2'), t_('T0'))
    P = np.array([an(H, Co, t, k) for t, k in ((.00, .030), (.16, .040), (.30, .036), (.46, .046), (.60, .042), (.74, .050), (.90, .046), (1.0, .040), (1.05, .020))]); malla(m, P, lambda c, n, u, v: mz(c0, c1, ac(.40 + .42*n[1] + .22*n[2] + (.08 if int(v*N + u*7) % 2 else -.04))), 'Tela', cv=True, ref=ref(H, Co), jit=.03); q = an(H, Co, .86, .046); cordon(m, list(q) + [q[0]], .0100)
    m.pieza('Brazal' + l, (0, 0, 0), G.NOMBRE); P = np.array([an(Co, W, t, k) for t, k in ((-.04, .020), (.04, .036), (.22, .034), (.55, .032), (.92, .026), (.95, .012))]); malla(m, P, tm(c0, c1, .36), 'Tela', cv=True, ref=ref(Co, W), jit=.03)
    for j, gr in enumerate(range(-30, 231, 52)):                                                                         # las tiras
        fi = [];
        for t in (.26, .34, .56, .78, .86): fi.append([(lambda q: q[0][0] + q[1][0]*(.044 - .004*t))(B.en_hueso(F, Co, W, t, gr + a, g)) for a in (-17, 0, 17)])
        fi = np.array(fi); N_ = normales(fi, (Co + W)/2); pano(m, fi, N_, .014, lambda c, n, u, v: mz(NEG[3], NEG[0], ac(.24 + .46*n[1] + .26*n[2])) if not ella else mz(t_('M4'), t_('M1'), ac(.36 + .46*n[1] + .26*n[2])), 'Laca', dorso=lambda *q: NEG[3], borde=t_('G1'), jit=.02)
    for t, k in ((.24, .046), (.90, .036)): q = an(Co, W, t, k); cordon(m, list(q) + [q[0]], .0120)
    p, n = B.en_hueso(F, Co, W, .56, 100, g); flor(m, p[0] + n[0]*.056, n[0], uni(Co - W), .044, h=.006, pata=False); [C.de_piel(m, n + l) for n in ('Manga', 'Brazal')]
def sode(m, E):
    """Las hombreras: cinco láminas rectas (él) o cuatro en pétalo (ella) que cuelgan del hombro, atadas con cordones cruzados."""
    ella = S['ella']; K = 5 if not ella else 4
    for l, sg in (('D', 1), ('I', -1)):
        H, Co = S['HOMBRO']*V(sg, 1, 1), S['CODO']*V(sg, 1, 1); d = uni(uni(Co - H) + V(sg*-.10, 0, 0)); n0 = uni(np.cross(d, Z)*(-sg if np.cross(d, Z)[0]*sg < 0 else sg)); n0 = n0 if n0[0]*sg > 0 else -n0; an = .176 if not ella else .148; La = .074 if not ella else .068; base = H + n0*(.142 if not ella else .124) - d*.055; m.pieza('AstroD' if sg > 0 else 'AstroI', base.copy(), 'Hombrera' + l); pz = m.act
        def q(z, y, k=0.0): return base + d*y + Z*z + n0*(k + .020 - 1.55*z*z) - Z*.010
        for i in range(K)[::-1]:
            y0, y1 = i*La + .030, (i + 1)*La + .056; w = an*(1 + .030*i) if not ella else an*(1.0 - .02*i); zs = np.linspace(-w, w, 11); a = [q(z, y0, .016*0 + .004*(K - i)) for z in zs]; caida = (lambda z: 0.0) if not ella else (lambda z: .030*(1 - (z/w)**2)); b = [q(z, y1 + caida(z), .024 + .006*(K - i)*0 + .010*i) for z in zs]
            lamina(m, a, b, lambda c, n, u, v, i=i: t_('G1') if u > .86 else mz(t_('M4'), t_(('M1', 'M0')[i % 2] if ella else 'M1'), ac(.42 + .38*n[1] + .30*abs(n[0]))), ref=base - n0*.4, cv=False, g=.016)
            for z in np.linspace(-w*.74, w*.74, 5): p = q(z, mz(y0, y1, .52), .030 + .010*i*.6); m.gema(p, n0, .0145, .012, t_('G0'), 'Metal', n=5)
        zs = np.linspace(-an*1.02, an*1.02, 11); a = [q(z, -.020, .002) for z in zs]; b = [q(z, .056, .034) for z in zs]; lamina(m, a, b, lambda c, n, u, v: mz(NEG[3], NEG[0], ac(.28 + .42*n[1] + .25*abs(n[0]))) if not ella else mz(t_('T2'), t_('T0'), ac(.5 + .4*n[1])), ref=base - n0*.4, cv=False, g=.020); flor(m, q(0, .020, .052), uni(n0 + d*-.20), -d, .046, h=.006, pata=False)
        for z in (-an*.62, an*.62):                                                                                       # los cordones que las cuelgan
            m.tubo([q(z, -.020, .020), q(z*.7, -.070, .0), H + V(-sg*.075, .080, z*.55)], [.0105]*3, tn(t_('T3') if not ella else t_('I2'), t_('T0') if not ella else t_('I0')), 'Tela', n=6)
        EV.cuelga_de(m, pz, 'Hombrera' + l)
def gola(m, E):
    """El cuello: una gorguera de dos láminas y, encima, el cordón torcido con el cascabel de la suerte."""
    ella = S['ella']; R2.placas_hombro(m, E, ()); A, Vs, P = S['hombros']; m.piezas['Pelerina']['caras'] = []; en = S['en_hombros']; m.en('Pelerina'); aa = np.arange(0, 360, 9.0); ref = E.mundo('Torso', V(0, 1.18, 0))
    for v0, v1, k0, k1 in ((.20, .50, .020, .042), (.04, .30, .030, .052)): a = [en(q, v0)[0] + en(q, v0)[1]*k0 for q in aa]; b = [en(q, v1)[0] + en(q, v1)[1]*k1 for q in aa]; lamina(m, a, b, lambda c, n, u, v: mz(t_('M4'), t_('M1'), ac(.42 + .40*n[1] + .22*n[2] + (.05 if int(v*40) % 2 else -.04))), ref=ref, g=.014); [m.gema(mz(a[i], b[i], .60) + en(aa[i], .3)[1]*.012, en(aa[i], .3)[1], .013, .011, t_('G0'), 'Metal', n=5) for i in range(0, 40, 3)]
    EV.blanda(m, 'Pelerina', EV.pesos_pelerina); K = 40; r = .050 if not ella else .040; c0, c1 = (t_('I2'), t_('I0')) if not ella else (t_('T2'), t_('T0')); m.pieza('Bufanda', (0, 0, 0), G.NOMBRE)
    Q = np.array([en(360*j/K, 0)[0] + V(math.sin(2*math.pi*j/K), 0, math.cos(2*math.pi*j/K))*(.020 + .030*max(0, math.cos(2*math.pi*j/K))) + Y*(.052 - .060*max(0, math.cos(2*math.pi*j/K))**2) for j in range(K)]); Q = R2.aparta(Q[None], r*.8, 4)[0]; ola = lambda j: 1 + .12*math.sin(j*2*math.pi*5/K) + .07*math.sin(j*2*math.pi*11/K)
    KR = 72; Qf = np.array([(lambda i, t: Q[i % K]*(1 - t) + Q[(i + 1) % K]*t)(int(j*K/KR), j*K/KR - int(j*K/KR)) for j in range(KR)]); r *= .94; VU = 9; hebra = lambda a, j: math.cos(2*(a - math.pi*VU*j/KR)); n_ = 14                    # un cordón torcido de dos hebras, como el que llevan los gatos de la suerte
    cm = ((t_('I2'), t_('I0')), (t_('M3'), t_('M0'))) if not ella else ((t_('I2'), t_('I0')), (t_('T2'), t_('T0'))); an_ = [2*math.pi*(i + .5)/n_ for i in range(n_)]
    def col(u, k, c, n): a = an_[k % n_] + math.pi/n_; h_ = math.cos(a - math.pi*VU*u); x = cm[0] if h_ > 0 else cm[1]; return mz(x[0], x[1], ac(.50 + .38*n[1] + .22*n[2]))
    m.loft([np.array([Qf[j % KR] + (uni(V(Qf[j % KR][0], 0, Qf[j % KR][2]))*math.cos(a)*.92 + Y*math.sin(a))*r*(1 + .15*hebra(a, j)) for a in an_]) for j in range(KR + 1)], col, 'Tela', (False, False), jit=.02)
    p = Q[0] + V(0, -.040, r + .022); cascabel(m, p, .047 if not ella else .042); EV.blanda(m, 'Bufanda', lambda P: C.cuatro(*R.pesos_caida(P)))
def cascabel(m, c, r):
    bola(m, c, r, met, 'Metal', n=12); aro(m, c, Y, r*1.02, r*.13, t_('G2'), n=16, n2=5); m.tubo([c + V(-r*.55, -r*.42, r*.72), c + V(0, -r*.48, r*.92), c + V(r*.55, -r*.42, r*.72)], [r*.13]*3, t_('U1'), 'Metal', n=5); m.gema(c + V(0, -r*.55, r*.80), uni(V(0, -.4, 1)), r*.18, r*.10, t_('U1'), 'Metal', n=6); aro(m, c + V(0, r*1.10, 0), X, r*.26, r*.10, t_('G1'), n=10)

# ------------------------------------------------------------------------------ la casaca: abierta al medio para que salga el rabo
FC, CC = 12, 11; FHC, CHC = (0, 3, 6, 9, 11), (0, 2, 5, 8, 10); CAPA = {}
def largo_capa(v): a = abs(2*v - 1); return (.385 + .540*float(suave(min(1, max(0, (a - .10)/.52)))))*(1.0 if not S['ella'] else .97)
def nueva_capa(): return Pano(CAPA['plano'], gravedad=14.0, aire=3.0, doblez=.14, roce=.18, freno=1.2, piso=.105)
def capa(m, E, choques):
    ella = S['ella']; en = S['en_hombros']; A = np.linspace(108, 252, CC); ag = np.array([en(a, .66)[0] + en(a, .66)[1]*(.040 + .008*math.cos(i*2.1)) for i, a in enumerate(A)]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ag, axis=0), axis=1))]); o = np.array([V(math.sin(rad(a)), 0, math.cos(rad(a))) for a in A]); ab = 1.30; me = d[-1]/2; La = [largo_capa(c/(CC - 1)) for c in range(CC)]
    pl = np.array([[(me + (d[c] - me)*(1 + (ab - 1)*(f/(FC - 1))**.8), -La[c]*f/(FC - 1)) for c in range(CC)] for f in range(FC)]); X0 = np.array([[ag[c] - Y*La[c]*.97*f/(FC - 1) + o[c]*(.03 + .26*(f/(FC - 1))**.9) for c in range(CC)] for f in range(FC)]); CAPA.update(plano=pl, agarre=ag); p = nueva_capa(); p.poner(X0)
    for i in range(360): p.paso(ag, choques, 1/60, V(0, 0, 0))
    Q = p.malla().copy(); CAPA['X0'] = Q.copy(); CAPA['plano'] = Q[:1] + (Q - Q[:1])*1.05; c_ = CAPA['campo'] = EV.Campo('Manto', Q, FHC, CHC, 'Torso'); c_.huesos(m, p.marcos(FHC, CHC)); CAPA['agarre_w'] = EV.pesos_pelerina(ag)[1]
    F, K = 26, 41; lee = lambda y, x: EV.catmull(Q, min(1, y)*(FC - 1), x*(CC - 1)); fino = np.array([[lee(y/(F - 1), x/(K - 1)) for x in range(K)] for y in range(F)]); f, N = R.superficie_de(fino, V(.0, 1.0, .1)); m.pieza('Capa', (0, 0, 0), G.NOMBRE); T0, T1, T2, T3, M0, M1, M2, M3, M4 = (t_(q) for q in ('T0', 'T1', 'T2', 'T3', 'M0', 'M1', 'M2', 'M3', 'M4'))
    pli = lambda v: math.cos(v*math.pi*10); ho = lambda c, n, v: ac(.36 + .34*n[1] + .30*abs(n[0]) + .16*pli(v)); L_ = lambda v: largo_capa(v)/largo_capa(0)
    if not ella:
        def col(c, n, u, v):
            y = u*L_(v)
            if u > .90: return mz(SOL[2], SOL[0], ho(c, n, v))
            return mz(T3, T1, ho(c, n, v))
        do = tm(SOL[2], SOL[1], .3)
    else:
        def col(c, n, u, v): y = u*L_(v); k = ho(c, n, v); return mz(mz(M4, M2, k), mz(T2, T0, k), ac((y - .22)*1.75)) if u < .92 else mz(t_('I2'), t_('I0'), k)
        do = tm(T3, T1, .35)
    pano(m, fino, N, .016, col, 'Tela', dorso=do, borde=t_('G1'), jit=.03)
    ln = lambda L, r=.0075: m.tubo([f(v, u, .004)[0] for v, u in L], [r]*len(L), met, 'Metal', n=5, jit=.02); [ln([(z, u) for u in np.linspace(0, .99, 22)], .0110) for z in (.004, .996)]; ln([(v, .992) for v in np.linspace(0, 1, 44)], .0110); ln([(v, .905 if not ella else .92) for v in np.linspace(.01, .99, 44)], .0060)
    if not ella:                                                                                                         # el sol naciente, con la flor en medio
        def sol(c, n, u): s = np.cross(u, n); q = np.array([c + (u*math.cos(t) + s*math.sin(t))*rs for t in np.arange(26)*2*math.pi/26]); m.loft([q - n*.004, q + n*.010, q*.93 + c*.07 + n*.015], lambda uu, k, cc, nn: mz(SOL[1], SOL[0], .35), 'Laca', (False, True), jit=.01); aro(m, c + n*.012, n, rs, .0095, t_('G0'), n=28, n2=5); flor(m, c + n*.016, n, u, .120, (t_('G2'), t_('G0')), t_('M2'))
        an_ = float(np.linalg.norm(f(.62, .3)[0] - f(.38, .3)[0]))/.24; al_ = largo_capa(0); cy = .185; rs = .158
        for i in range(16):                                                                                             # los rayos son paños cosidos, con orilla de oro
            t = 2*math.pi*(i + .5)/16; pts = []
            for r in np.linspace(rs + .012, .95, 22):
                v, y = .5 + math.sin(t)*r/an_, cy - math.cos(t)*r; hw = r*math.tan(math.pi/32)*.92; e = (math.cos(t)*hw/an_, math.sin(t)*hw); L2 = [(v - e[0], y - e[1]), (v, y), (v + e[0], y + e[1])]
                if any(not .03 < q[0] < .97 or q[1] < .015 or q[1] > (largo_capa(min(1, max(0, q[0]))))*.89 for q in L2): break
                pts.append([f(q[0], min(.99, q[1]/largo_capa(q[0])), .010)[0] for q in L2])
            if len(pts) > 1: Pq = np.array(pts); Nq = normales(Pq, V(0, 1.0, .1), cv=False); pano(m, Pq, Nq, .008, lambda c, n, u, v: mz(SOL[2], SOL[0], ac(.42 + .34*n[1] + .30*abs(n[0]))), 'Tela', dorso=lambda *z: SOL[2], borde=t_('G1'), jit=.02)
        estampa(m, f, (.5, cy/largo_capa(.5)), sol, .15, .20); [estampa(m, f, (v, u), lambda c, n, u_, k=k: flor(m, c, n, u_, k, pata=False, h=.005), .06, .07) for v, u, k in ((.12, .78, .062), (.88, .78, .062))]
    else:                                                                                                                # la rama de cerezo que sube por cada ala, y los pétalos que caen
        for sg in (1, -1):
            v0 = lambda v: .5 + sg*(v - .5); ra = linea([(.985, .90), (.93, .66), (.86, .50), (.90, .30), (.82, .14)], n=6); m.tubo([f(v0(v), u, .008)[0] for v, u in ra], [.0150*(1 - .55*i/len(ra)) for i in range(len(ra))], tn(t_('L2'), t_('L0')), 'Cuero', n=6)
            for (a, b), (c, d_) in (((.90, .58), (.76, .55)), ((.875, .42), (.98, .36)), ((.88, .26), (.72, .30))): m.tubo([f(v0(mz(a, c, t)), mz(b, d_, t), .008)[0] for t in (0, .5, 1)], [.010, .008, .005], tn(t_('L2'), t_('L0')), 'Cuero', n=5)
            for v, u, k in ((.76, .55, .058), (.93, .66, .050), (.965, .36, .046), (.74, .30, .052), (.83, .14, .050), (.89, .47, .042), (.90, .84, .044)): estampa(m, f, (v0(v), u), lambda c, n, u_, k=k: flor(m, c, n, u_, k, (T1, t_('I0')), T2, 'Tela', .006, False), .06, .06)
            for v, u in ((.70, .72), (.78, .80), (.72, .46), (.84, .70), (.80, .92)): estampa(m, f, (v0(v), u), lambda c, n, u_: ficha(m, [c + (u_*y + np.cross(u_, n)*x)*.024 for x, y in ((0, -1), (.6, -.2), (.45, .8), (0, .5), (-.45, .8), (-.6, -.2))], n, .005, t_('I0'), 'Tela'), .05, .05)
    hp = EV.pesos_pelerina
    def g(P): B1, W_ = c_.pesos(P); B2, W2 = hp(P); return B1 + B2[1:], np.concatenate([W_[:, :1]*W2[:, :1], W_[:, 1:], W_[:, :1]*W2[:, 1:]], 1)
    EV.blanda(m, 'Capa', lambda P: C.cuatro(*g(P)))
def lazo(m, E):
    """Ella: el lazo grande de la espalda. Él: el nudo agemaki rojo, con sus borlas."""
    ella = S['ella']; c = (R2.anillo_t(E, 1.318 if ella else 1.392, 1, lambda z: .150, 180, 181)[0]); m.pieza('Lazo', c.copy(), 'Torso'); a, b = (t_('T2'), t_('T0')) if ella else (SOL[2], SOL[0])
    if ella:
        for sg in (1, -1):
            for g, L, w, z0 in ((20, .335, .120, 0), (-24, .270, .092, .020)):
                d = uni(V(sg*math.cos(rad(g)), math.sin(rad(g)), -.10)); s = uni(np.cross(d, -Z)); q = lambda t, y, h: c + d*L*t + s*y + V(0, 0, -.018 - h + z0)
                m.loft([np.array([q(t, wy*w*.5*math.cos(x), th*math.sin(x)) for x in (2*math.pi*(i + .5)/14 for i in range(14))]) for t, wy, th in ((0, .55, .030), (.18, 1.05, .046), (.50, 1.75, .056), (.80, 1.95, .050), (.95, 1.70, .036), (1.0, 1.25, .012))], lambda u, k, cc, n: mz(a, b, ac(.44 + .42*n[1] + .22*abs(n[2]) + .16*math.cos(k*1.8))), 'Tela', jit=.025); m.tubo([q(.99, w*.62*y, .004) for y in np.linspace(-1, 1, 7)], [.0085]*7, met, 'Metal', n=5)
        bola(m, c - Z*.030, (.062, .070, .055), tn(a, b), 'Tela', n=10); flor(m, c - Z*.084, -Z, Y, .062, (t_('G2'), t_('G0')), t_('M2'))
    else:
        for sg in (1, -1): m.tubo([c + V(sg*x, y, -.012 - .010*math.sin(i)) for i, (x, y) in enumerate(((.0, 0), (.050, .045), (.105, .052), (.128, .010), (.098, -.030), (.045, -.022), (0, 0)))], [.0175]*7, tn(a, b), 'Tela', n=7); borla(m, c + V(sg*.030, -.060, -.020), .115, (a, b), .022); m.tubo([c, c + V(sg*.030, -.050, -.020)], [.0130]*2, tn(a, b), 'Tela', n=6)
        m.tubo([c + V(0, .0, -.012), c + V(-.035, .070, -.012), c + V(0, .108, -.012), c + V(.035, .070, -.012), c], [.0165]*5, tn(a, b), 'Tela', n=7); bola(m, c - Z*.018, .036, tn(a, b), 'Tela', n=8)
    EV.cuelga_de(m, 'Lazo', 'Torso')
def borla(m, p, L, cols, r=.024, n_=9):
    bola(m, p, r, t_('G1'), 'Metal', n=8)
    for j in range(n_): t = 2*math.pi*j/n_; e = X*math.cos(t) + Z*math.sin(t); m.tubo([p - Y*r*.6 + e*r*.4, p - Y*(r + L*.5) + e*r*.95, p - Y*(r + L) + e*r*.80], [r*.42, r*.44, r*.20], tn(*cols), 'Tela', n=5, jit=.04)
def armadura(m, E, choques): coraza(m, E); [manga(m, E, l, sg) for l, sg in (('D', 1), ('I', -1))]; [m.pieza('Hombrera' + l, V(sg*.185, 1.345, -.005), 'Torso') for l, sg in (('D', 1), ('I', -1))]; gola(m, E); sode(m, E); capa(m, E, choques); lazo(m, E)

# ------------------------------------------------------------------------------ PANTALONES
FALDA = EV.FALDA
def faldas(m, E):
    """La falda de tablas y, encima, los kusazuri: seis paños de láminas que se abren al correr. Atrás queda libre el rabo."""
    ella = S['ella']; n0 = set(m.piezas); L = .455 if not ella else .560; T0, T1, T2, T3, M1, M2, M3, M4, G1, I0, I2 = (t_(q) for q in ('T0', 'T1', 'T2', 'T3', 'M1', 'M2', 'M3', 'M4', 'G1', 'I0', 'I2')); nt = 36
    tab = lambda v: abs(((v*nt) % 1) - .5)*2
    R.falda(m, E, 'Lino', 200, 520, L, 10, 73, 1.24 if not ella else 1.34, lambda c, n, u, v: mz(G1, t_('G0'), .4) if .86 < u < .90 else (mz(T3, T1, ac(.26 + .42*tab(v) + .30*n[1])) if not ella else mz(mz(M4, M2, ac(.3 + .5*tab(v))), mz(T2, T0, ac(.3 + .5*tab(v))), ac((u - .25)*1.3))), lambda c, n, u, v: T3 if not ella else M4, G1, V(0, 0, 0), k=.034, sale=.36, gordo=.014, plisa=.016 if not ella else .010)
    for i, (a, b) in enumerate(((-19, 19), (27, 63), (71, 107), (115, 152), (208, 245), (253, 289), (297, 333))):
        La = (.300 if not ella else .250) + (.030 if i == 0 else 0); K = 4 if not ella else 3; co = lambda c, n, u, v, K=K: G1 if (u*K) % 1 > .86 else mz(M4, M1 if not ella or int(u*K) % 2 else t_('M0'), ac(.40 + .34*n[1] + .20*n[2] - .30*((u*K) % 1) + .18))
        f, Q = R.falda(m, E, f'Kusa{i}', a, b, La, 11, 9, 1.16, co, lambda c, n, u, v: M4, G1, V(0, 0, 0), k=.082, sale=.44, gordo=.090, forma=(lambda v: 1.0) if not ella else (lambda v: 1.0 - .24*abs(2*v - 1)**2), grosor=.020)
        for c in m.piezas[f'Kusa{i}']['caras']: c[3] = 'Laca'
        for z in (0, 1): R.ribete_en(m, f, [(z, u) for u in np.linspace(0, 1, 10)], .0085)
        for j in range(1, K + 1): R.ribete_en(m, f, [(v, min(.995, j/K)) for v in np.linspace(0, 1, 7)], .0085)
        for j in range(K):
            for v in ((.2, .5, .8) if not ella else (.28, .72)): p, n = f(v, (j + .46)/K, .006); m.gema(p, n, .0130, .011, t_('G0'), 'Metal', n=5)
    if ella: pass
    for n in [q for q in m.orden if q not in n0]: EV.de_falda(m, n)
def cinto(m, E):
    """Él: la soga blanca trenzada de los templos, con sus papeles en zigzag. Ella: la faja ancha con cordón de oro y broche de flor."""
    ella = S['ella']; m.pieza('Cinto', (0, 0, 0), 'Cadera'); K = 60; ci = lambda g, y, k: R2.cintura(E, g, y, k)[0]; c0, c1 = (t_('T3'), t_('T1')) if not ella else (t_('T2'), t_('T0'))
    P = np.array([[ci(360*j/K, y, k) for j in range(K)] for y, k in ((.856, .060), (.862, .094), (.905, .102), (.950, .094), (.956, .058))]); malla(m, P, lambda c, n, u, v: mz(c0, c1, ac(.40 + .4*n[1] + .25*n[2])), 'Tela', cv=True, ref=lambda q: (q - V(0, .905, 0))*V(1, .4, 1), jit=.03)
    if not ella:
        for fa in (0, math.pi): cordel(m, [ci(360*j/K, .905 + .022*math.sin(j*2*math.pi*9/K + fa), .118 + .018*math.cos(j*2*math.pi*9/K + fa)) for j in range(K)], .0265, [t_('I0'), t_('I1'), mz(t_('I1'), t_('I2'), .5)], 'Tela', n=7, cierra=True)
        for g in (62, -62, 128, -128):                                                                                    # los shide
            p, n = R2.cintura(E, g, .880, .142); s = uni(np.cross(Y, n)); z = [(-.022, 0), (.022, 0), (.022, -.050), (.050, -.050), (.050, -.105), (.078, -.105), (.078, -.160), (.034, -.160), (.034, -.110), (.006, -.110), (.006, -.055), (-.022, -.055)]
            for a, b in (((0, 1, 2, 11), 0), ((2, 3, 4, 9, 10, 11), 1), ((4, 5, 6, 7, 8, 9), 0)): q = np.array([p + s*z[i][0]*(1 if g > 0 else -1) + Y*z[i][1] + n*(.010*b + .02*abs(z[i][1])) for i in a]); q = q if m._normal(q) @ n > 0 else q[::-1]; m.loft([q - n*.004, q + n*.004], t_('I0') if b else t_('I1'), 'Tela', jit=.01)
    else:
        for y in (.884, .926): cordon(m, [ci(360*j/K, y, .104) for j in range(K + 1)], .0090)
        [m.gema(*(lambda q: (q[0], q[1]))(R2.cintura(E, g, .905, .106)), .0145, .012, W1, 'Gema', n=6) for g in range(40, 321, 28)]
    p, n = R2.cintura(E, 0, .905, .150 if not ella else .118); disco(m, p, n, .080, .020, t_('G2'), 'Metal', n=20); aro(m, p + n*.012, n, .076, .011, t_('G0'), n=24, n2=6); flor(m, p + n*.016, n, Y, .064); EV.cuelga_de(m, 'Cinto', 'Cadera')
def koban(m, c, n, u, k):
    """La moneda de la suerte: un óvalo de oro con su sello."""
    s = np.cross(u, n); q = np.array([c + (s*math.cos(t)*.62 + u*math.sin(t))*k for t in np.arange(16)*2*math.pi/16]); m.loft([q*.94 + c*.06 - n*.011, q - n*.007, q + n*.007, q*.94 + c*.06 + n*.011], met, 'Metal', jit=.02)
    for e in (1, -1): [m.tubo([c + (s*x*.42 + u*y)*k + n*e*.012 for x in (-1, 0, 1)], [.0042]*3, t_('G2'), 'Metal', n=4) for y in (.62, .48, -.48, -.62)]; huella(m, c + n*e*.010, n*e, u, k*.34, t_('G2'), 'Metal', .004)
def colgantes(m, E):
    """El amuleto del templo, la moneda de la suerte y los dos cascabeles; y al lado izquierdo, la vaina."""
    ella = S['ella']
    p, n = R2.cintura(E, 312, .880, .122); m.pieza('Bolsa', p + Y*.02, 'Cadera'); s = uni(np.cross(Y, n)); c = p - Y*.112 + n*.030; a, b = (t_('T3'), t_('T1')) if ella else (SOL[2], SOL[0]); q = lambda k, h: np.array([c + (s*x + Y*y)*k + n*h for x, y in ((-.050, -.066), (.050, -.066), (.054, .040), (.034, .066), (-.034, .066), (-.054, .040))]); m.loft([q(.90, -.020), q(1, -.013), q(1, .013), q(.90, .020)], tn(a, b, .5), 'Tela', jit=.02); flor(m, c + n*.021 - Y*.008, n, Y, .036, pata=False, h=.004); m.tubo([p + Y*.03, c + Y*.060], [.0075]*2, t_('I0'), 'Tela', n=5); [m.tubo([c + Y*.060, c + s*e*.040 + Y*.082 + n*.01, c + s*e*.012 + Y*.050 + n*.022], [.006]*3, t_('I0'), 'Tela', n=5) for e in (1, -1)]
    p, n = R2.cintura(E, 336, .880, .126); m.pieza('Soga', p + Y*.02, 'Cadera'); s = uni(np.cross(Y, n))
    for j, (x, y, r) in enumerate(((-.026, -.078, .036), (.030, -.118, .032))): c = p + s*x + Y*y + n*.026; cascabel(m, c, r); m.tubo([c + Y*r*1.1, p + Y*.03 + s*x*.4], [.0070]*2, SOL[1] if not ella else t_('T0'), 'Tela', n=5)
    p, n = R2.cintura(E, 27, .880, .126); m.pieza('Frasco', p + Y*.02, 'Cadera'); c = p - Y*.118 + n*.026; koban(m, c, n, Y, .078); m.tubo([p + Y*.03, c + Y*.072], [.0075]*2, SOL[1] if not ella else t_('T0'), 'Tela', n=5); bola(m, c + Y*.088, .015, SOL[1] if not ella else t_('T0'), 'Tela', n=7)
def LARGO(): return 1.02 if not S['ella'] else .95                                                                      # de la guarda a la punta
MANGO = .300                                                                                                            # lo que mide la empuñadura
CURVA = .085                                                                                                            # cuánto se curva la hoja
def curva_hoja(u): return CURVA*u*u
def vaina_ejes(E):
    """La vaina, en la cadera izquierda: la boca (G_), hacia dónde va la hoja guardada (a) y hacia dónde mira el filo (f): para arriba, como se lleva una katana."""
    p, n = R2.cintura(E, 46, .940, .135); a = uni(V(.44, -.36, -.82)); f = uni(V(0, 1, 0) - a*a[1]); return p + n*.034 + V(.0, .030, .055), a, f
def vaina(m, E):
    ella = S['ella']; G_, a, f = vaina_ejes(E); s = np.cross(a, f); L = LARGO() + .050; m.pieza('Vaina', G_.copy(), 'Cadera'); P = lambda u, x=0.0, y=0.0: G_ + a*L*u - f*curva_hoja(u) + s*x + f*y; c0, c1 = (NEG[3], NEG[0]) if not ella else (t_('M4'), t_('M0')); w = lambda u: float(np.interp(u, (0, .03, .5, .93, 1), (.040, .044, .042, .038, .026)))
    m.loft([ovalo(P(u), s, f, w(u)*.60, w(u), n=12, p=2.3, fase=.5) for u in np.linspace(0, 1, 15)], tn(c0, c1, .30), 'Laca', jit=.015)
    for u0, u1 in ((-.004, .035), (.930, 1.012)): m.loft([ovalo(P(u), s, f, w(min(1, max(0, u)))*.60*k, w(min(1, max(0, u)))*k, n=12, p=2.3, fase=.5) for u, k in ((u0, 1.0), (u0 + .004, 1.18), (u1 - .004, 1.16), (u1, .96))], met, 'Metal', jit=.02)
    for u in (.10, .13, .16, .19): m.loft([ovalo(P(u + h), s, f, .030, .049, n=10, p=2.2, fase=.5) for h in (-.011, .011)], tn(*((SOL[2], SOL[0]) if not ella else (t_('T2'), t_('T0')))), 'Tela', (False, False), jit=.03)
    m.tubo([P(.145, .030, .03), P(.20, .070, -.03), P(.27, .076, -.085), P(.34, .064, -.12)], [.0100]*4, tn(*((SOL[2], SOL[0]) if not ella else (t_('T2'), t_('T0')))), 'Tela', n=6); borla(m, P(.345, .064, -.135), .085, (SOL[2], SOL[0]) if not ella else (t_('T2'), t_('T0')), .017, 7)
    for u, k in ((.42, .030), (.58, .036), (.74, .028)): [flor(m, P(u, e*w(u)*.60, 0), s*e, -a, k, (t_('G1'), t_('G0')) if not ella else (t_('T1'), t_('I0')), t_('G1') if not ella else t_('T2'), h=.003, pata=False) for e in (1, -1)]
def con_vaina(m, E, f):
    """La falda se cuelga sabiendo que ahí va la vaina: los paños pasan por debajo."""
    v0 = R.choques; va = E.vaina; R.choques = lambda E, *a, x=0.0, **k: v0(E, *a, x=x, **k) + [EV.capsula(*va, (.072 if not S['ella'] else .092) + .55*x, (.058 if not S['ella'] else .080) + .55*x)]
    try: f(m, E)
    finally: R.choques = v0
def pantalones(m, E): R2._cin.clear(); EV.campo_falda(m, E); con_vaina(m, E, faldas); cinto(m, E); colgantes(m, E)

# ------------------------------------------------------------------------------ ZAPATOS
def zapatos(m, E):
    """Polainas de tela con tiras de laca y una rodillera con flor; sandalias de paja, y los dedos afuera con sus garras."""
    ella = S['ella']; F = S['F2']; N = 18; c0, c1 = (t_('T3'), t_('T1')) if not ella else (t_('T2'), t_('T0'))
    for l, sg in (('D', 1), ('I', -1)):
        a, b = E.pos['Canilla' + l], E.pos['Pie' + l]; g = 'pierna' + l; an = lambda t, k: (lambda q: q[0] + q[1]*k)(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g)); re = lambda q: q - (a + (b - a)*np.clip((q - a) @ (b - a)/((b - a) @ (b - a)), 0, 1)); m.pieza('Bota' + l, (0, 0, 0), G.NOMBRE)
        malla(m, np.array([an(t, k) for t, k in ((-.04, .018), (.04, .034), (.26, .034), (.50, .034), (.86, .028), (.90, .012))]), tm(c0, c1, .38), 'Tela', cv=True, ref=re, jit=.03)
        for gr in (-64, -32, 0, 32, 64):
            fi = np.array([[(lambda q: q[0][0] + q[1][0]*(.046 + .010*(abs(gr) < 20)))(B.en_hueso(F, a, b, t, gr + x, g)) for x in (-14, 0, 14)] for t in (.26 - .05*(abs(gr) < 20), .40, .62, .82)]); pano(m, fi, normales(fi, (a + b)/2), .014, lambda c, n, u, v: mz(t_('M4'), t_('M1'), ac(.42 + .42*n[1] + .28*n[2])), 'Laca', dorso=lambda *q: t_('M4'), borde=t_('G1'), jit=.02)
        for t, k in ((.32, .054), (.76, .046)): q = an(t, k); m.tubo(list(q) + [q[0]], [.0100]*(N + 1), tn(t_('L3'), t_('L1')) if not ella else tn(t_('I2'), t_('I0')), 'Cuero', n=5, jit=.03)
        p, n = B.en_hueso(F, a, b, .13, 0, g); p, n = p[0] + n[0]*.044, n[0]; u = uni(a - b); s = np.cross(u, n); q = lambda r, h: np.array([p + (u*math.cos(t) + s*math.sin(t))*r - n*(r*r*2.4) + n*h for t in np.arange(12)*2*math.pi/12]); m.loft([q(.074, -.010), q(.078, .006), q(.060, .022), q(.020, .030)], tn(NEG[3], NEG[0], .3) if not ella else tn(t_('M4'), t_('M0')), 'Laca', (False, True), jit=.02); cordon(m, list(q(.076, .004)) + [q(.076, .004)[0]], .0080); flor(m, p + n*.026, n, u, .044, h=.005, pata=False)
        C.de_piel(m, 'Bota' + l); x = S['TOBILLO'][0]*sg; k = (1.0 if not ella else .90)*1.10; m.pieza('Zapato' + l, S['TOBILLO']*V(sg, 1, 1), 'Pie' + l)
        su = [(-.142, .052), (-.120, .080), (-.045, .094), (.055, .112), (.120, .132), (.152, .124)]; pl = np.array([(x + sg*.004 + w*k, z) for z, w in su] + [(x + sg*.004 - w*k, z) for z, w in su[::-1]]); q = lambda y, e: np.array([V(u, y, w) for u, w in (pl - pl.mean(0))*e + pl.mean(0)])
        m.loft([q(-.018, .95), q(-.011, 1), q(.004, 1.0), q(.009, .97)], lambda u, i, c, n: mz(PAJ[2], PAJ[0], ac(.42 + .5*n[1] + .16*(i % 2))), 'Paja', jit=.06); m.loft([q(.008, .97), q(.011, 1.02), q(.019, 1.02), q(.023, .96)], lambda u, i, c, n: mz(PAJ[2], PAJ[1], ac(.4 + .5*n[1])), 'Paja', jit=.05)
        ani = lambda z, y, a_, b_, c, e: ovalo(V(x + sg*.004, y, z), X, uni(V(0, 1, -.35)), a_*k + e, b_*k + e, c*k, n=16, p=2.4, fase=.5); r0, r1 = (SOL[2], SOL[0]) if not ella else (t_('T2'), t_('T0'))
        for z, a_, b_ in ((-.014, .082, .074), (.040, .096, .066)): m.loft([ani(z + h, .072, a_, b_, .060, e) for h, e in ((-.022, .004), (-.017, .018), (.017, .018), (.022, .004))], lambda u, i, c, n: mz(r0, r1, ac(.36 + .6*n[1])), 'Tela', jit=.03)
        p = V(x + sg*.004, .078 + .072*k, .030); n = uni(V(0, 1, .36)); bola(m, p, .024, tn(r0, r1), 'Tela', n=8)

# ------------------------------------------------------------------------------ CASCO
def casco(m, E):
    """El kabuto: cúpula de costillas con remaches, visera, cubrenuca de láminas con sus vueltas y los cuernos de oro. Las orejas salen por aros de oro y la cara queda libre."""
    TM.casco_base(); ella = S['ella']; O = S['O_casco']; HC = S['HC']; f_ = np.array(S['cabeza']); m.pieza('Gorro', HC.copy(), 'Cabeza'); hu = [R._hueco_oreja(s, .03).buffer(3.0) for s in (1, -1)]; co = (0, 112); G0, G1, G2, M0, M1, M2, M3, M4, T0, T1, T2, T3 = (t_(q) for q in ('G0', 'G1', 'G2', 'M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3'))
    cos = lambda l, a: abs(math.cos(math.atan2(l, (a - co[1])*.9)*7))**5*float(suave((math.hypot(l, a - co[1]) - 10)/20)); f = superficie(lambda l, a: R.casco(l, a, .046 + .014*cos(l, a)), O); c0, c1 = (NEG[3], NEG[0]) if not ella else (M4, M0)
    Bo = linea([(-84, 74), (-66, 70), (-40, 72), (0, 70), (40, 72), (66, 70), (84, 74), (86, 120), (76, 162), (48, 186), (0, 192), (-48, 186), (-76, 162), (-86, 120)], cerrada=True, n=4); placa(m, f, Bo, hu, du=3.4, dv=4.2, grosor=.020, col=lambda u, v, p, n, d: mz(c0, c1, ac(.22 + .40*n[1] + .22*abs(n[2]) + .22*cos(u, v))), mat='Laca', esc=(.005, .005), jit=.02)
    for ho in hu: b = list(ho.exterior.coords)[:-1]; b = linea([tuple(z) for z in b[::max(1, len(b)//14)]], cerrada=True, n=2); m.tubo([R.casco(x, y, .062) for x, y in b] + [R.casco(*b[0], .062)], [.0165]*(len(b) + 1), met, 'Metal', n=7, jit=.02)
    for i in range(14):                                                                                                  # remaches en fila sobre las costillas
        t = math.pi*i/7
        for r in (26, 40, 54):
            l, a = r*math.sin(t), co[1] + r*math.cos(t)/.9
            if any(h.buffer(3).contains(__import__('shapely').geometry.Point(l, a)) for h in hu) or not 74 < a < 184 or abs(l) > 78: continue
            p, n = f(l, a); m.gema(p + n*.002, n, .0110, .011, G1, 'Metal', n=5)
    p, n = f(*co); m.loft([np.array([p + (X*math.cos(t) + uni(np.cross(n, X))*math.sin(t))*r + n*h for t in np.arange(16)*2*math.pi/16]) for h, r in ((-.006, .074), (.012, .074), (.018, .056), (.034, .050), (.040, .030))], met, 'Metal', (False, True), jit=.02); flor(m, p + n*.018, n, -Z, .066, h=.006, pata=False)
    # la frente: banda de oro y visera
    L = linea([(-83, 74), (-66, 70), (-40, 72), (0, 70), (40, 72), (66, 70), (83, 74)], n=6); m.tubo([R.casco(l, a, .060) for l, a in L], [.0165]*len(L), met, 'Metal', n=7, jit=.02); vis = np.linspace(-58, 58, 17); sale = lambda l: (.118 if not ella else .070)*math.cos(rad(l*1.35))**.7; A0 = [R.casco(l, 71, .050) for l in vis]; A1 = [R.casco(l, 66 - 2*math.cos(rad(l)), .052 + sale(l)) for l in vis]; N_ = [uni(np.cross(A1[min(16, i + 1)] - A1[max(0, i - 1)], A1[i] - A0[i] + 1e-6)) for i in range(17)]; N_ = np.array([n if n[1] > 0 else -n for n in N_])
    pano(m, np.array([A0, mz(np.array(A0), np.array(A1), .5) + N_*.008, A1]), np.array([N_]*3), .016, lambda c, n, u, v: mz(c0, c1, ac(.30 + .5*n[1])), 'Laca', dorso=lambda *q: SOL[2] if not ella else M3, borde=G1, jit=.02); m.tubo(A1, [.0095]*17, met, 'Metal', n=6)
    # el cubrenuca
    r_ = lambda g: V(math.sin(rad(g))*.345*f_[0], 0, math.cos(rad(g))*(.330 if abs(g) < 90 else .345)*f_[2]); gs = np.linspace(82, 278, 27); at = lambda g: float(np.clip(-math.cos(rad(g)), 0, 1)); K = 3 if not ella else 2; Pn = lambda g, y, k: HC + V(0, y - .020*at(g), -.020) + r_(g)*(1 + k)
    for i in range(K)[::-1]:
        a = [Pn(g, .030 - .070*i, .04 + .075*i) for g in gs]; b = [Pn(g, -.062 - .070*i, .115 + .085*i) for g in gs]; lamina(m, a, b, lambda c, n, u, v: G1 if u > .86 else mz(M4, M1, ac(.42 + .36*n[1] + .26*abs(n[2]))), ref=HC, cv=False, g=.016); [m.gema(mz(a[j], b[j], .52) + uni((a[j] - HC)*V(1, 0, 1))*.018, uni((a[j] - HC)*V(1, .2, 1)), .0135, .012, G0, 'Metal', n=5) for j in range(2, 26, 3)]
    for sg in (1, -1):                                                                                                   # las vueltas, con la flor
        g = sg*80; c = Pn(g, -.006, .10); u = uni(V(sg*.10, 1, 0)); n = uni(V(sg*.62, .05, .78)); s = np.cross(u, n); w, h = (.080, .068) if not ella else (.060, .056); c = c + n*.022 + V(sg*.030, 0, .015); fi = np.array([[c + s*x*w + u*y*h - n*(.030*x*x) for x in np.linspace(-1, 1, 6)] for y in (-1, 0, 1)]); pano(m, fi, normales(fi, c - n), .016, lambda cc, nn, uu, vv: mz(M3, M0, ac(.45 + .3*nn[1])), 'Laca', dorso=lambda *q: M4, borde=G1, jit=.02); L = list(fi[0]) + list(fi[1:, -1]) + list(fi[-1][::-1][1:]) + [fi[1, 0], fi[0, 0]]; cordon(m, [q + n*.008 for q in L], .0085); flor(m, c + n*.014, n, u, .046 if not ella else .038, h=.005, pata=False)
    # los cuernos y el sol de la frente
    c = R.casco(0, 78, .078); n = uni(V(0, .30, 1)); up = uni(Y - n*Y.dot(n)); q = lambda x, y, z=0.0: c + X*x + up*y + n*z; esc = 1.0 if not ella else .80
    for sg in (1, -1):
        cu = [(0, (.045, -.010)), (.25, (.120, .030)), (.50, (.205, .130)), (.75, (.245, .285)), (1, (.330 if not ella else .285, .455))]; cu = [(t, V(sg*x*esc, y*esc*(1.05 if not ella else 1.2), 0)) for t, (x, y) in cu]; w_ = lambda t: float(np.interp(t, (0, .25, .6, .88, 1), (.030, .036, .050, .036, .003)))*(1.0 if not ella else .62); se = []
        for t in np.linspace(0, 1, 15): p = curva(cu, t); d = uni(curva(cu, min(1, t + .02)) - curva(cu, max(0, t - .02))); s = V(d[1], -d[0], 0); w = w_(t); o = lambda x, z: q(*(p + s*x*w)[:2], .012 + z - .05*t*t); se.append(np.array([o(-1, 0), o(0, .013), o(1, 0), o(0, -.010)]))
        m.loft(se, lambda u, k, c_, n_: mz(G2, G0, ac(.52 + .35*n_[1] + .25*n_[2] + .2*(k == 0))), 'Metal', jit=.02)
    if not ella:
        for i in range(12): t = 2*math.pi*i/12; d = X*math.sin(t) + up*math.cos(t); m.mechon(q(0, .015, .020) + d*.050, d, .058 if i % 2 else .040, .016, .008, G2, G0, arriba=n, mat='Metal', perfil=((0, 1), (.4, .7), (1, 0)), jit=0, jit_p=0)
        disco(m, q(0, .015, .012), n, .062, .026, G1, 'Metal', n=20); m.loft([np.array([q(math.cos(t)*r, .015 + math.sin(t)*r, h) for t in np.arange(18)*2*math.pi/18]) for r, h in ((.052, .034), (.048, .044), (.026, .052), (.004, .054))], W1, 'Gema', (False, True), jit=0, jit_p=0)
        melena(m, E)
    else:
        flor(m, q(0, .010, .018), n, up, .066, (T1, t_('I0')), T2, 'Petalo'); rama(m, E); cintas(m, E)
def melena(m, E):
    """La melena blanca que sale por detrás de los cuernos y cae hasta la espalda, en tres cadenas."""
    O = S['O_casco']; az = random.Random(8); cad = []
    for i, (l, La) in enumerate(((0, .60), (24, .52), (-24, .52))):
        p = R.casco(l, 140, .066); n = uni(p - O); d0 = uni((R.casco(l, 156, .080) - p)*V(.35, 1, 1) + n*.10); d1 = uni(V(math.sin(rad(l))*.10, -1, -.34)); K = 10; x = p.copy(); P = [x.copy()]
        for j in range(K): x = x + uni(mz(d0, d1, suave((j + .5)/K*2.4)))*La/K; P.append(x.copy())
        cad.append((np.array(P), EV.cadena(m, f'Cresta{i}_', P, 'Cabeza', 4), n)); m.pieza(f'PlumaC{i}', (0, 0, 0), G.NOMBRE)
        for fi_ in range(6):
            for h in range(-2, 3):
                u0 = .0 + .135*fi_; j = u0*K; a = min(K - 1, int(j)); b = P[a] + (P[a + 1] - P[a])*(j - a); d = uni(P[min(K, a + 2)] - P[a]); s = uni(np.cross(d, uni(n*V(1, .3, 1)))); no = uni(np.cross(s, d)); no = no if no @ (b - HCm()) > 0 else -no; k = h + (.5 if fi_ % 2 else 0); G.E.guedeja(m, b + s*k*.040 + no*(.004*fi_), uni(d*.8 + no*.42 + s*k*.05), uni(d + no*.04 + s*k*.05), no, (.235 + .02*fi_)*az.uniform(.88, 1.12), .034, .017, BC.BL[3], BC.BL[0] if (h + fi_) % 3 else BC.BL[1], mat='Melena', ese=.16, perfil=((0, .6), (.35, 1), (.72, .66), (1, 0)))
        ar = cKDTree(np.array(P)); wf = cad[-1][1]; EV.blanda(m, f'PlumaC{i}', lambda X_, wf=wf, ar=ar, K=K: wf(ar.query(X_)[1]/K))
    m.en('Gorro'); q = [R.casco(l, 132 + .004*l*l, .064) for l in np.linspace(-40, 40, 13)]; m.tubo(q, [.0200]*13, tn(SOL[2], SOL[0]), 'Tela', n=7); [m.gema(q[i] + uni(q[i] - O)*.018, uni(q[i] - O), .014, .010, t_('G0'), 'Metal', n=6) for i in range(1, 12, 2)]
def HCm(): return S['O_casco'] + V(0, -.05, .06)
def rama(m, E):
    """Un ramo de cerezo al costado izquierdo, con dos hilos de flores que cuelgan."""
    O = S['O_casco']; T1, T2, I0 = t_('T1'), t_('T2'), t_('I0'); m.tubo([R.casco(l, a, k) for l, a, k in ((58, 78, .070), (44, 92, .088), (34, 104, .120), (30, 118, .170))], [.015, .014, .011, .006], tn(t_('L2'), t_('L0')), 'Cuero', n=6); m.tubo([R.casco(44, 92, .088), R.casco(54, 98, .150)], [.011, .005], tn(t_('L2'), t_('L0')), 'Cuero', n=5)
    for l, a, k, r in ((56, 76, .092, .062), (42, 80, .096, .054), (62, 62, .086, .046), (36, 96, .120, .048), (30, 119, .180, .038), (54, 98, .160, .036)): p = R.casco(l, a, k); flor(m, p, uni(uni(p - O) + Z*.4), Y, r, (T1, I0), T2, 'Petalo', .008, False)
    for l, n_ in ((64, 4), (72, 3)):
        p = R.casco(l, 56, .090); m.tubo([p, p - Y*(.050*n_)], [.0045]*2, t_('G1'), 'Metal', n=4); [flor(m, p - Y*(.050*(i + 1)), uni(V(.6, 0, 1)), Y, .024 - .002*i, (T1, I0), T2, 'Petalo', .005, False) for i in range(n_)]
def cintas(m, E):
    """Las cintas largas que nacen de un moño en la nuca."""
    O = S['O_casco']; T0, T1, T2, T3 = (t_(q) for q in ('T0', 'T1', 'T2', 'T3')); b = R.casco(0, 158, .075); nb = uni(b - O); m.en('Gorro')
    for sg in (1, -1):
        for g, L, w in ((28, .190, .058), (-22, .150, .044)): d = uni(X*sg*math.cos(rad(g)) + Y*math.sin(rad(g)) + nb*.35); s = uni(np.cross(d, nb)); m.loft([np.array([b + d*L*t + s*w*wy*math.cos(x) + nb*(.024 + th*math.sin(x)) for x in (2*math.pi*(i + .5)/10 for i in range(10))]) for t, wy, th in ((0, .4, .014), (.3, .9, .026), (.7, 1.15, .028), (1, .7, .008))], lambda u, k, c, n: mz(T2, T0, ac(.45 + .42*n[1] + .16*math.cos(k*1.8))), 'Tela', jit=.03)
    bola(m, b + nb*.030, .034, tn(T2, T0), 'Tela', n=8)
    for i, (l, La, w) in enumerate(((0, .52, .050), (20, .64, .046), (-20, .64, .046))):
        p = R.casco(l*.5, 162, .070); nn_ = uni(p - O); d0 = uni(nn_*.6 - Y*.3); d1 = uni(V(math.sin(rad(l))*.60, -1, -.36)); K = 12; x = p.copy(); P = [x.copy()]
        for j in range(K): x = x + uni(mz(d0, d1, suave((j + .5)/K*2.6)))*La/K; P.append(x.copy())
        wf = EV.cadena(m, f'Cresta{i}_', P, 'Cabeza', 4); m.pieza(f'PlumaC{i}', (0, 0, 0), G.NOMBRE); nn = uni(nn_*V(1, .2, 1)); s = uni(np.cross(Y, nn)); W_ = [float(np.interp(j/K, (0, .3, .8, 1), (.55, .85, 1.0, 1.1)))*w for j in range(K + 1)]; co = 7
        Q = np.array([[P[j] + s*W_[j]*z - nn*(.018*z*z - .009*math.cos(z*7)) - Y*(.050*(1 - abs(z))*(j == K)*-1) for z in np.linspace(-1, 1, co)] for j in range(K + 1)]); c = ((T2, T0), (t_('M3'), t_('M0')), (t_('M3'), t_('M0')))[i]; pano(m, Q, normales(Q, O), .012, lambda c_, n_, u, v, c=c: mz(t_('G2'), t_('G0'), .7) if .82 < u < .89 else mz(c[0], c[1], ac(.42 + .4*n_[1] + .25*math.cos(v*12))), 'Tela', dorso=lambda c_, n_, u, v, c=c: c[0], borde=t_('G1'), jit=.03); ar = cKDTree(np.array(P)); EV.blanda(m, f'PlumaC{i}', lambda X_, wf=wf, ar=ar, K=K: wf(ar.query(X_)[1]/K))

# ------------------------------------------------------------------------------ ARMA: la katana
def ejes_katana():
    """Dónde la toma la mano derecha (I): puño (G_), hacia dónde sale la hoja (a, el lado del pulgar), hacia dónde mira el filo (f, los nudillos) y la cara plana (s)."""
    d, n, s = G.EJES_MANO['I']; W = S['MUNECA']*V(-1, 1, 1); a = uni(s); f = uni(d - a*np.dot(d, a)); return W + d*.092 + n*.066, a, f, np.cross(a, f)
GUARDA = .085                                                                                                           # de la mano a la guarda
def katana(m, nombre='Mandoble', padre='ManoI', escala=1.0):
    """Hoja curva de un solo filo con la ola del temple, guarda calada en flor, empuñadura trenzada en rombos y el cascabel del pomo."""
    ella = S['ella']; G_, a, f, s = ejes_katana(); m.pieza(nombre, G_, padre, escala); L = LARGO(); P = lambda x, y=0.0, z=0.0: G_ + a*x + f*y + s*z; x0 = GUARDA - .012; c0, c1 = (t_('T3'), t_('T1')) if not ella else (t_('M4'), t_('M1')); K = 20
    m.loft([ovalo(P(x), s, f, .0215*k, .0310*k, n=12, p=2.3, fase=.5) for x, k in ((x0 - MANGO, 1.0), (x0 - MANGO*.7, .94), (x0 - MANGO*.4, .92), (x0, 1.0))], tn(t_('I2'), t_('I0'), .5), 'Cuero', jit=.03)      # piel de raya
    for sg in (1, -1): cordon_ = [P(x0 - MANGO*t, math.cos(math.pi*7*t)*.034, sg*math.sin(math.pi*7*t)*.0265) for t in np.linspace(0, 1, 64)]; m.tubo(cordon_, [.0088]*64, tn(c0, c1), 'Tela', n=5, jit=.03)                                                                     # la trenza: deja los rombos a la vista
    m.loft([ovalo(P(x0 - MANGO - h), s, f, r*.72, r, n=12, p=2.2, fase=.5) for h, r in ((-.014, .034), (.006, .038), (.026, .036), (.034, .020))], met, 'Metal', jit=.02); m.loft([ovalo(P(x0 + h), s, f, r*.74, r, n=12, p=2.2, fase=.5) for h, r in ((-.022, .036), (-.008, .040), (.0, .034))], met, 'Metal', jit=.02)
    q = np.array([P(x0, .078*(1 + .13*math.cos(5*t))*math.cos(t), .070*(1 + .13*math.cos(5*t))*math.sin(t)) for t in np.arange(30)*2*math.pi/30]); ce = P(x0); m.loft([q*.95 + ce*.05 + a*.000, q + a*.004, q + a*.014, q*.95 + ce*.05 + a*.018], met if not ella else tn(t_('G2'), t_('G0')), 'Metal', jit=.02); [flor(m, P(x0 + (.018 if e > 0 else 0)), a*e, f, .056, (NEG[2], NEG[1]) if not ella else (t_('T1'), t_('I0')), t_('G2'), h=.003, pata=False) for e in (1, -1)]
    m.loft([ovalo(P(x), s, f, .0135, .0330, n=8, p=2.6, fase=.5) for x in (x0 + .018, x0 + .062)], met, 'Metal', jit=.02); se = []; xb = x0 + .050; Lb = L - .050
    for i in range(K + 1): u = i/K; w = float(np.interp(u, (0, .5, .90, .955, 1), (.0310, .0280, .0245, .0190, .0010))); y = -curva_hoja(u) + float(np.interp(u, (0, .90, 1), (0, 0, -.018))); g = .0095*(1 - .45*u)*(1 if u < .99 else .1); o = .005*math.sin(u*46); se.append(np.array([P(xb + Lb*u, y + w), P(xb + Lb*u, y + w*(.30) + o, g*.80), P(xb + Lb*u, y - w*.45, g), P(xb + Lb*u, y - w), P(xb + Lb*u, y - w*.45, -g), P(xb + Lb*u, y + w*(.30) + o, -g*.80)]))
    m.loft(se, lambda u, k, c, n: AC[0] if k in (0, 5) else mz(AC[3], AC[1], ac(.42 + .34*n[1] + .22*n[2] + .16*u)) if k in (1, 4) else mz(AC[3], AC[2], ac(.40 + .4*n[1])), 'Metal', jit=.012, jit_p=0)
    for e in (1, -1): m.tubo([P(xb + Lb*t, -curva_hoja(t) - .010, e*.0105) for t in np.linspace(.03, .62, 9)], [.0040*(1 - .5*t) for t in np.linspace(0, 1, 9)], W1, 'Gema', n=4, jit=0)                                                                      # la canal que brilla
    p = P(x0 - MANGO - .030); m.tubo([p, p - a*.030 + f*.012, p - a*.055 + f*.004], [.0060]*3, SOL[1] if not ella else t_('T1'), 'Tela', n=5); return P
def colgante(m):
    """La borla con cascabel del pomo: cuelga sola."""
    G_, a, f, s = ejes_katana(); p = G_ + a*(GUARDA - .012 - MANGO - .085) + f*.004; m.pieza('Cinta', p.copy(), 'Mandoble'); cascabel(m, p - Y*.030, .026)
def armas(m, E): katana(m); colgante(m)
