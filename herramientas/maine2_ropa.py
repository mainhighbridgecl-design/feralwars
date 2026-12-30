"""Lo que se pone el Maine Coon guerrero del estilo nuevo, él y ella, por ranuras: casco, armadura, pantalones, zapatos y arma (el mandoble). Se arma en reposo, sobre la piel.

La raza viene de Maine, la tierra de los bosques de arces, y a él le contaron que viene de los leones. El emblema de los dos junta las dos cosas: un león con melena de hojas de arce.
  Él: acero azul con filo de oro cortado en hojas, el león de oro en el hombro izquierdo, corona de hojas, y de capa una hoja de arce gigante, azul por fuera y roja por dentro, con las nervaduras de oro.
  Ella: lo mismo en acero rosa, con falda de hojas, tiara, y en la capa los tres rasguños cosidos con oro de su primera presa.
Lo de siempre sigue: azul y oro (él), rosa y oro (ella), el león, la huella, el ovillo rojo, el cascabel y el mandoble celeste.
"""
import math, random
from contextlib import contextmanager
import numpy as np
from scipy.spatial import cKDTree
import mau_cuerpo as B, negro_ropa as T, esfinge as G, esfinge_ropa as R, esfinge2_ropa as R2, esfinge_cuerpo as C, esfinge_vivo as EV, angora2_ropa as Q
from prismas import *
from pano import elipsoide, capsula
from placas import linea
from raton_ladron import bola, aro, disco
from escultura import malla, normales, pano, cordel
X, Y, Z, S = G.X, G.Y, G.Z, G.S
W1, t_, ac, met, cordon = T.W1, T.t_, T.ac, T.met, T.cordon
rad = math.radians; sm = C.sm
petalo, pluma, recta, gota, borla, rombo, tn, lo, grad, Sup, tela_en = Q.petalo, Q.pluma, Q.recta, Q.gota, Q.borla, Q.rombo, Q.tn, Q.lo, Q.grad, Q.Sup, Q.tela_en
_q = lambda *h: tuple(rgb(x) for x in h)

# ------------------------------------------------------------------------------ colores
def paleta():
    oro = _q('#fff6c4', '#ffd45c', '#dd952a', '#80501a')
    if not S['ella']: return dict(M=_q('#86b2ff', '#3673e6', '#1f4cb2', '#133073', '#09193c'), T=_q('#ff9a78', '#dd3a2c', '#a01c23', '#560d17'), L=_q('#c08a5a', '#855432', '#573520', '#2f1b11'), I=_q('#ffffff', '#f8eeda', '#dcc8a4', '#9a8260'), G=oro)
    return dict(M=_q('#ffb9d6', '#ee6ea6', '#c23f82', '#7d2659', '#421132'), T=_q('#a8f5e2', '#42ccb4', '#1f8f84', '#125250'), L=_q('#e2ab8c', '#b0704f', '#784634', '#432520'), I=_q('#ffffff', '#fdf0e8', '#e6ccbd', '#a98a7e'), G=oro)
@contextmanager
def tonos():
    with T.con_tonos(**paleta()): yield
OTONO = _q('#6e0f1c', '#b01a20', '#e23c22', '#ff7a26', '#ffc24a')                                                      # la hoja de arce en otoño: de la raíz a la punta
ROSAS = _q('#701746', '#b82f70', '#ec5c94', '#ff98b8', '#ffd9dc')
def hojas_(): return OTONO if not S['ella'] else ROSAS
ACERO = lambda: (t_('M4'), t_('M3'), t_('M2'), t_('M1'), t_('M0'))
FILO = _q('#dcefff', '#b4dcfb', '#70baf2', '#2f7dd0', '#184790')
def materiales(m):
    ella = S['ella']
    for n, r in (('TelaP', .85), ('TelaS', .75), ('Pluma', .7), ('Flor', .75), ('Madera', .5), ('Cuero', .7), ('Lana', .95)): m.material(n, (.56, .56, .56), rug=r)
    m.material('Acero', (.58, .58, .58), met=.28, rug=.34); m.material('Hoja', (.60, .60, .60), met=.35, rug=.22)
    V_ = lambda n, b, e, f=1.0: m.material(n, b, emis=e, fuerza=f, rug=.25)
    V_('VidB', (.02, .06, .18), (.05, .34, 1.0)) if not ella else V_('VidB', (.16, .04, .09), (1.0, .22, .56)); V_('VidA', (.16, .09, .01), (1.0, .56, .07)); V_('VidC', (.16, .03, .02), (1.0, .16, .07)); V_('VidT', (.02, .13, .13), (.06, .80, .74)); V_('Gema', (.16, .09, .01), (1.0, .56, .07))
    V_('Runa', (.04, .12, .18), (.22, .78, 1.0), 1.05) if not ella else V_('Runa', (.18, .08, .13), (1.0, .46, .78), 1.05); V_('LuzP', (.10, .12, .16), (.42, .72, 1.0) if not ella else (1.0, .42, .70), .95); V_('LuzQ', (.16, .13, .06), (1.0, .82, .40), .95)
def ella_(a, b): return b if S['ella'] else a
acero = lambda k=.40, a='M4', b='M1': (lambda *z: mz(t_(a), t_(b), ac(k + .44*_n(z)[1] + .26*_n(z)[2])))
def _n(z): return z[3] if np.ndim(z[3]) else z[1]                                                                      # loft pinta con (u, k, c, n) y pano o malla con (c, n, u, v)

# ------------------------------------------------------------------------------ los dibujos de la casa
_D = ((0, 1.02), (.075, .80), (.205, .805), (.150, .60), (.300, .700), (.430, .750), (.400, .620), (.610, .600), (.500, .470), (.560, .390), (.360, .330), (.410, .165), (.220, .200), (.050, .165))
ARCE = np.array(list(_D) + [(.030, .0), (-.030, .0)] + [(-x, y) for x, y in _D[::-1][:-1]])                             # la hoja de arce entera, de cinco puntas
_E = ((0, 1.0), (.110, .690), (.340, .720), (.255, .470), (.470, .400), (.290, .260), (.330, .070), (.080, .110))
ARCE3 = np.array(list(_E) + [(0, .0)] + [(-x, y) for x, y in _E[::-1][:-1]])                                            # la misma, simple, para las chicas
def arce(m, p, u, n, k, cols=None, mat='Flor', filo=0.0, vena=.0, alto=.075, comba=0.0, cae=0.0, forma=ARCE, dorso=None, ancho=1.0, g=.010, venas=(0, 5, 7, 11), col_v=None, mat_v='Metal'):
    """Una hoja de arce en facetas: cada punta con su quilla. p: el tallo; u: hacia la punta; k: el largo. comba: cuánto se ahueca a los lados; cae: cuánto se dobla la punta."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); cols = cols or hojas_(); ce = np.array((0, .45)); N_ = len(forma); base = tuple(cols)
    def pt(q, z): x, y = q[0]*ancho, q[1]; return p + (s*x + u*(y - .0))*k + n*k*(z - comba*x*x*1.6 - cae*max(0, y - .2)**2)
    r = np.linalg.norm(forma - ce, axis=1); r = r/r.max(); F_ = m.piezas[m.act]['caras']; O_ = [pt(q, 0) for q in forma]; I_ = [pt(ce + (q - ce)*.52, alto*(.62 + .30*rr)) for q, rr in zip(forma, r)]; c = pt(ce, alto*.82); Ab = [pt(q, -g/k*.8) for q in forma]
    def cara(P, co, mt, hacia=1):
        P = np.array(P); no = m._normal(P); l = np.linalg.norm(no)
        if l < 1e-12: return
        no = no/l
        if no @ n*hacia < 0: P, no = P[::-1], -no
        m.cara(P, no, np.clip(co, 0, 1), mt)
    luz = lambda P: (lambda no: .80 + .30*ac(.5 + .55*abs(no[1]) - .2 + .35*(no @ uni(Y*.8 + n*.3 + s*.5))))(uni(m._normal(np.array(P)) if m._normal(np.array(P)) @ n > 0 else -m._normal(np.array(P))))
    for i in range(N_):
        j = (i + 1) % N_; e = (r[i] + r[j])/2; T0, T1 = [c, I_[i], I_[j]], [I_[i], O_[i], O_[j], I_[j]]; cara(T0, grad(base, .10 + .34*e)*luz(T0), mat); cara(T1, grad(base, .42 + .56*max(r[i], r[j])**1.4)*luz(T1), mat); cara([O_[i], Ab[i], Ab[j], O_[j]], base[-1]*.8, mat, 0) if False else None
        cara([pt(ce, -g/k*.8), Ab[j], Ab[i]], dorso if dorso is not None else base[0], mat, -1)
    if filo: cordon(m, O_ + [O_[0]], filo)
    if vena:
        L = [i for i in range(N_) if r[i] > .62 and forma[i][1] > .08] if venas is None else [i for i in venas] + [N_ - i for i in venas if i]
        for i in L:
            if i < N_: a, b_ = pt((0, .04), alto*.35), pt(ce + (forma[i] - ce)*.90, alto*.16); z = pt(ce + (forma[i] - ce)*.45, alto*.66); m.tubo([a, z, b_], [vena, vena*.85, vena*.25], col_v if col_v is not None else met, mat_v, n=4, jit=.02) if forma[i][1] > .9 else m.tubo([pt((0, .22 + .30*min(1, max(0, forma[i][1]))), alto*.78), z, b_], [vena*.85, vena*.75, vena*.22], col_v if col_v is not None else met, mat_v, n=4, jit=.02)
def ficha(m, P, n, h, col, mat='Metal', k=.86): P = np.asarray(P, float); m.loft([P - n*.004, P + n*h, P*k + P.mean(0)*(1 - k) + n*h*1.4], col, mat, (False, True), jit=.02, jit_p=.01)
def huella(m, c, n, u, k, col=None, mat='Metal', h=.008):
    """La huella de siempre, el emblema de su ropa."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); q = lambda x, y: c + (s*x + u*y)*k; col = col if col is not None else met
    ficha(m, [q(x, y) for x, y in ((0, .22), (.30, .06), (.44, -.22), (.30, -.46), (0, -.38), (-.30, -.46), (-.44, -.22), (-.30, .06))], n, h, col, mat)
    for x, y, a, b in ((-.50, .16, .15, .20), (-.18, .50, .15, .21), (.18, .50, .15, .21), (.50, .16, .15, .20)): ficha(m, [q(x + a*math.cos(t), y + b*math.sin(t)) for t in np.arange(8)*2*math.pi/8], n, h, col, mat)
def cascabel(m, c, r):
    bola(m, c, r, met, 'Metal', n=12); aro(m, c, Y, r*1.02, r*.13, t_('G2'), n=16, n2=5); m.tubo([c + V(-r*.55, -r*.42, r*.72), c + V(0, -r*.48, r*.92), c + V(r*.55, -r*.42, r*.72)], [r*.13]*3, t_('U1'), 'Metal', n=5); m.gema(c + V(0, -r*.55, r*.80), uni(V(0, -.4, 1)), r*.18, r*.10, t_('U1'), 'Metal', n=6); aro(m, c + V(0, r*1.10, 0), X, r*.26, r*.10, t_('G1'), n=10)
def leon(m, c, n, u, k, ojos='VidB', melena=2, hojas=True, ruge=False, leona=False):
    """El león de la casa: cara de oro tallada, y la melena de hojas de arce. c: el centro; k: el medio alto de la cara."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); q = lambda x, y, z=0.0: c + (s*x + u*y + n*z)*k; d_ = lambda x, y, z: uni(s*x + u*y + n*z); G0, G1, G2, G3 = (t_(z) for z in ('G0', 'G1', 'G2', 'G3')); ho = hojas_(); T_ = lambda kk, a=.45: (lambda uu, kq, cc, nn: mz(G3, G1, ac(a + .06 + .62*(nn @ u) + .24*(nn @ n))) if kk else mz(G3, G1, ac(a + .48*(nn @ u))))
    if hojas:                                                                                                           # atrás, las hojas de otoño
        n_ = 9
        for i in range(n_): t = 2*math.pi*(i + .5)/n_; arce(m, q(math.sin(t)*.50, math.cos(t)*.50, -.16), d_(math.sin(t), math.cos(t), -.10), n, k*(1.06 if i % 2 else 1.18), ho, forma=ARCE3, filo=.0036 if k > .10 else 0, alto=.10, cae=.10)
    if melena:                                                                                                          # y adelante, los mechones de oro
        for n_, r0, L, w, z, f, a, b in ((14, .52, .66, .165, -.04, 0, G3, G2), (13, .46, .50, .150, .10, .5, G3, G1), (11, .40, .36, .130, .24, 0, G2, G1))[:1 + melena]:
            for i in range(n_):
                t = 2*math.pi*(i + f)/n_
                if math.cos(t) < -.88: continue
                petalo(m, q(math.sin(t)*r0, math.cos(t)*r0*1.04, z), d_(math.sin(t), math.cos(t), .10), n, L*k, w*k, .55*(1 if math.sin(t) > 0 else -1), (a, b), g=.42, mat='Metal', K=6, cae=-.20)
    ov = lambda y, z, a, b, dd=n: ovalo(q(0, y, z), s, uni(np.cross(dd, s)), a*k, b*k, n=16, p=2.2, fase=.5)
    m.loft([ov(.02, -.14, .54, .60), ov(.02, .14, .55, .61), ov(.03, .28, .48, .54), ov(.05, .38, .34, .38), ov(.08, .43, .16, .18)], T_(1), 'Metal', jit=.02)
    for e in (1, -1):
        bola(m, q(e*.46, .50, .04), (.185*k, .185*k, .10*k), T_(1), 'Metal', n=10, eje=u, jit=.02); m.gema(q(e*.46, .49, .13), n, .105*k, .03*k, G3, 'Metal', n=8)                                 # orejas
        bola(m, q(e*.40, -.08, .20), (.17*k, .21*k, .15*k), T_(1, .40), 'Metal', n=9, eje=u, jit=.02)                                                                                         # pómulos
        m.loft([ovalo(q(e*x, y, z), s, u, a*k, b*k, n=8, p=2.2, fase=.5) for x, y, z, a, b in ((.05, .13, .48, .07, .055), (.20, .215, .50, .13, .075), (.36, .30, .40, .12, .075), (.50, .345, .26, .05, .05))], T_(1, .56), 'Metal', jit=.02)      # el ceño
        m.gema(q(e*.245, .085, .425), d_(e*.38, .0, 1), .125*k, .035*k, G3, 'Metal', n=10); m.loft([np.array([q(e*(.245 + x*f), .080 + y*f, .455 + h) for x, y in ((-.115, -.02), (-.05, .055), (.05, .070), (.125, .040), (.07, -.045), (-.03, -.060))]) for f, h in ((1, -.02), (.86, .035), (.30, .055))], W1, ojos, (False, True), jit=0, jit_p=0)
    m.loft([ovalo(q(0, y, z), s, uni(u*.5 + n), a*k, b*k, n=10, p=2.4, fase=.5) for y, z, a, b in ((.36, .34, .07, .06), (.20, .47, .115, .09), (.02, .60, .135, .10), (-.06, .66, .15, .09))], T_(1, .60), 'Metal', jit=.02)                      # el puente de la nariz
    m.loft([np.array([q(x*f, -.105 + y*f, z) for x, y in ((.17, .075), (.20, .02), (.07, -.085), (-.07, -.085), (-.20, .02), (-.17, .075))]) for z, f in ((.60, 1), (.735, .96), (.765, .60))], lambda uu, kk, cc, nn: mz(G3, G2, ac(.3 + .5*(nn @ u))), 'Metal', (False, True), jit=.02)
    for e in (1, -1): bola(m, q(e*.165, -.255, .52), (.205*k, .155*k, .185*k), T_(1, .50), 'Metal', n=10, eje=u, jit=.02); [m.gema(q(e*(.13 + .07*i), -.25 - .035*(i % 2), .70 - .03*i), n, .016*k, .010*k, G3, 'Metal', n=5) for i in range(3)]
    ba = -.46 if not ruge else -.62
    m.loft([ovalo(q(0, y, z), s, u, a*k, b*k, n=10, p=2.3, fase=.5) for y, z, a, b in ((ba + .04, .10, .24, .12), (ba, .38, .22, .13), (ba + .01, .54, .16, .11), (ba + .03, .60, .08, .06))], T_(1, .38), 'Metal', jit=.02)
    m.loft([ovalo(q(0, ba + .125, z), s, u, a*k, .045*k*(1 if not ruge else 2.6), n=10, p=2.3, fase=.5) for z, a in ((.20, .24), (.50, .21), (.56, .12))], rgb('#3a1208'), 'Metal', jit=.02)
    for e in (1, -1): m.mechon(q(e*.12, -.34, .62), d_(e*.04, -1, .06), .15*k if not ruge else .26*k, .034*k, .034*k, t_('I1'), t_('I0'), arriba=n, quilla=1, mat='Flor', perfil=((0, 1), (.5, .72), (1, 0)), jit=0)
def medallon(m, p, n, u, r, hacer, fondo=('M4', 'M2'), rayos=14, mat='Metal'):
    """El broche redondo: aro de oro, fondo de esmalte, y alrededor hojitas de oro como rayos."""
    n = uni(n); a, b = np.cross(uni(u - n*np.dot(u, n)), n), uni(u - n*np.dot(u, n)); o = lambda k, h: ovalo(p + n*h, a, b, r*k, r*k, n=22, p=2, fase=.5)
    for i in range(rayos): t = 2*math.pi*(i + .5)/rayos; d = a*math.cos(t) + b*math.sin(t); petalo(m, p + d*r*.88, d, n, r*(.50 if i % 2 else .34), r*.13, 0, (t_('G2'), t_('G1')), mat='Metal', K=5)
    m.loft([o(1.0, -.03), o(1.05, .012), o(.96, .026), o(.88, .026), o(.84, .014)], met, 'Metal', (True, False), jit=.02); m.loft([o(.86, .010), o(.84, .016), o(.2, .020)], lo(t_(fondo[0]), t_(fondo[1]), .5), 'Flor', (False, True), jit=.02)
    for i in range(12): t = 2*math.pi*(i + .5)/12; m.gema(p + (a*math.cos(t) + b*math.sin(t))*r*.92 + n*.026, n, r*.095, r*.07, t_('I0'), 'Flor', n=6)
    hacer(p + n*.022, n, u)

# ------------------------------------------------------------------------------ PANTALONES: la falda, las escarcelas de hoja, el cinto y lo que cuelga
_af = lambda q: V(q[0], 0, q[2] + .02)
def falda_(): return Sup(EV.FALDA['X0'], _af)
def escarcela(m, f, nombre, xc, an, y0, y1, k0, sale, cols, mat='Acero', r=.0105, venas=True, hoja=0.0):
    """Una placa colgada con forma de hoja: hombros anchos, dos dientes y la punta. Quilla al medio, filo y nervaduras de oro."""
    m.pieza(nombre, (0, 0, 0), G.NOMBRE); NU, NV = 17, 13; P, N = [], []; xs, ys = (0, .10, .30, .46, .56, .64, .78, .84, .92, 1), (.70, .88, 1.0, .96, .74, .80, .58, .44, .30, .02)
    for a in range(NU):
        t = a/(NU - 1); w = an*float(np.interp(t, xs, ys)); fi = []
        for b in range(NV): z = 2*b/(NV - 1) - 1; y = y0 + (y1 - y0)*(t + .020*abs(z)*(t > .4)*0); x = min(16, max(0, xc + z*w)); fi.append(f(y, x, sale(y) + k0 + .030*(1 - abs(z))*(1 - .4*t) + .016*t))
        P.append([q[0] for q in fi]); N.append([q[1] for q in fi])
    P, N = np.array(P), np.array(N); c_ = NV//2; pano(m, P, N, .016, lambda c, n, u, v: grad(cols, .20 + .62*u + .10*(v > .5))*(.74 + .40*ac(.42 + .55*n[1] + .35*n[2])), mat, dorso=lambda c, n, u, v: t_('M4'), borde=t_('G1'), jit=.02)
    bo = [P[a, 0] + N[a, 0]*.008 for a in range(NU)] + [P[a, -1] + N[a, -1]*.008 for a in range(NU - 2, -1, -1)]; cordon(m, bo, r); cordon(m, [P[0, b] + N[0, b]*.008 for b in range(NV)], r*.9)
    if venas:
        en = lambda t, z: (lambda a, b: P[a, b] + N[a, b]*(.017 + .004*(abs(z) > 0)))(int(round(t*(NU - 1))), int(round((z + 1)/2*(NV - 1)))); m.tubo([en(t, 0) for t in np.linspace(.06, .97, 9)], [.0075*(1 - .8*t) + .001 for t in np.linspace(0, 1, 9)], met, 'Metal', n=4, jit=.02)
        for t0, t1, z1 in ((.18, .44, .84), (.46, .66, .80)): [m.tubo([en(t0, 0), en((t0 + t1)/2, e*z1*.5), en(t1, e*z1)], [.0055, .0045, .0012], met, 'Metal', n=4, jit=.02) for e in (1, -1)]
        for e in (1, -1): p = P[2, c_ + e*4] + N[2, c_ + e*4]*.012; m.gema(p, N[2, c_ + e*4], .0165, .012, t_('G0'), 'Metal', n=7)
    if hoja: a_ = int(round(.20*(NU - 1))); p = P[a_ + 2, c_] + N[a_ + 2, c_]*.014; arce(m, p, uni(P[a_, c_] - P[a_ + 4, c_]), N[a_ + 2, c_], hoja, (t_('G3'), t_('G3'), t_('G2'), t_('G2'), t_('G1')), mat='Metal', alto=.10, vena=0)
    return P, N
def pantalones(m, E):
    ella = S['ella']; f = falda_(); M0, M1, M2, M3, M4, T0, T1, T2, T3, I0, I1, I2, I3, G0, G1, G2 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3', 'I0', 'I1', 'I2', 'I3', 'G0', 'G1', 'G2')); n0 = set(m.piezas); sale = lambda y: .012 + .070*(y/8)**1.3
    # la falda de tela, plisada: la que se mueve al correr
    m.pieza('Faldon', (0, 0, 0), G.NOMBRE); np_ = 20 if not ella else 26; xs = np.linspace(0, 16, np_*4 + 1); pl = lambda x: math.cos(x/16*2*math.pi*np_); y1 = 5.9 if not ella else 6.5; c0, c1 = (T3, T1) if not ella else (mz(M1, I2, .45), I0); d0, d1 = (T3, T2) if not ella else (M3, M2); hb = .90; kk = lambda y, x: sale(y) + (.010 + .012*y/8)*pl(x)
    ca = lambda c, n, u, v: mz(c0, c1, ac(.40 + .32*n[1] + .10*abs(n[2]) + .22*pl(v*16))) if u < hb else mz(G2, G1, ac(.5 + .3*n[1] + .2*pl(v*16)))
    tela_en(m, f, xs, lambda i: np.linspace(0, y1, 11), kk, .010, ca, 'TelaP', dorso=lambda c, n, u, v: mz(d0, d1, ac(.42 + .30*pl(v*16)))); cordon(m, [f(y1*hb, x, kk(y1*hb, x) + .012)[0] for x in xs[::2]], .0070)
    A = ACERO(); h2 = (M4, M3, M2, M1, M0) if not ella else (rgb('#fff0ea'), rgb('#ffdce6'), rgb('#ffb3cb'), M1, M2)
    # dos vueltas de escarcelas: las de abajo asoman entre las de arriba
    for i, (xc, an) in enumerate(((.55, 1.30), (3.35, 1.45), (12.65, 1.45), (15.45, 1.30))): escarcela(m, f, f'Escar1_{i}', xc, an, 0, 6.2 if not ella else 6.6, .030, sale, (T3, T3, T2, T1, T0) if not ella else (M4, M3, M2, M1, M0), 'TelaS' if ella else 'TelaS', .0095, venas=True)
    for i, (xc, an) in enumerate(((1.95, 1.50), (4.95, 1.50), (11.05, 1.50), (14.05, 1.50))): escarcela(m, f, f'Escar0_{i}', xc, an, 0, 5.0 if not ella else 5.0, .062, sale, A if not ella else h2, 'Acero' if not ella else 'TelaS', .0115, hoja=.150 if not ella else .120)
    tabardo(m, f, sale)
    for n in [q for q in m.orden if q not in n0]: EV.de_falda(m, n)
    cinto(m, E); colgantes(m, E); bombachos(m, E)
def tabardo(m, f, sale):
    """El paño del medio, con la hoja de arce grande."""
    ella = S['ella']; m.pieza('Tabardo', (0, 0, 0), G.NOMBRE); I0, I2, I3, M1, M2, M3, T1, T2, T3, G0 = (t_(q) for q in ('I0', 'I2', 'I3', 'M1', 'M2', 'M3', 'T1', 'T2', 'T3', 'G0')); an = 1.42 if not ella else 1.20; y1 = 5.7 if not ella else 5.9; xs = np.linspace(8 - an, 8 + an, 13); kk = lambda y, x: sale(y) + .088 + .014*(1 - ((x - 8)/an)**2)
    y_ = lambda x: y1 + 1.25*max(0, 1 - abs((x - 8)/an))**1.1; a, b = (T3, T1) if not ella else (M3, M1)
    P, N = tela_en(m, f, xs, lambda i: np.linspace(0, y_(xs[i]), 17), kk, .014, lambda c, n, u, v: mz(a, b, ac(.44 + .4*n[1] + .2*n[2])) if min(v, 1 - v) < .09 or u > .92 else mz(I2, I0, ac(.50 + .4*n[1] + .2*n[2])), 'TelaP', dorso=lambda c, n, u, v: I3); K_, J = len(P), P.shape[1]
    for j in (0, J - 1): cordon(m, [P[i, j] + N[i, j]*.010 for i in range(K_)], .0120)
    for j in (1, J - 2): cordon(m, [P[i, j] + N[i, j]*.015 for i in range(K_)], .0050)
    cordon(m, [P[-1, j] + N[-1, j]*.010 for j in range(J)], .0130); c_ = J//2; at = lambda i: (P[i, c_] + N[i, c_]*.018, N[i, c_], uni(P[max(0, i - 2), c_] - P[min(K_ - 1, i + 2), c_]))
    p, n, u = at(13); arce(m, p, u, n, .275 if not ella else .235, hojas_(), filo=.0052, vena=.0062, alto=.055)
    for j in range(0, J, 2): p = P[-1, j] + N[-1, j]*.006; m.tubo([p, p - Y*.034, p - Y*.066], [.0085, .0100, .0025], lo(t_('G3'), t_('G1')), 'Metal', n=4, jit=.03)
    p = P[-1, c_] + N[-1, c_]*.010; gota(m, p - Y*.006, -Y, .022, .070, 'VidC' if not ella else 'VidB')
def cinto(m, E):
    """El cinto ancho de cuero con canto de oro, y el broche con la huella."""
    ella = S['ella']; m.pieza('CintoA', V(0, .90, 0), 'Cadera'); L0, L1, L2, L3 = (t_(q) for q in ('L0', 'L1', 'L2', 'L3')); N = 60; an = lambda y, k: [R2.cintura(E, g, y, k)[0] for g in np.linspace(0, 360, N, endpoint=False)]
    P = np.array([an(y, k) for y, k in ((.842, .078), (.850, .104), (.886, .112), (.924, .110), (.954, .100), (.962, .070))]); malla(m, P, lambda c, n, u, v: mz(L3, L1, ac(.40 + .45*n[1] + .25*n[2])), 'Cuero', cv=True, ref=lambda q: V(q[0], 0, q[2]), jit=.04)
    for y, k, r in ((.846, .098, .0125), (.958, .094, .0125)): h = an(y, k); cordon(m, h + h[:1], r)
    for g in range(24, 337, 24):
        p, d = R2.cintura(E, g, .903, .117); rombo(m, p, d, Y, .026) if (g//24) % 2 else m.gema(p, d, .0170, .012, W1, 'VidC' if not ella else 'VidT', n=6)
    p, d = R2.cintura(E, 0, .902, .134 if not ella else .172); medallon(m, p, uni(Z + Y*.06), Y, .112 if not ella else .094, lambda c, n, u: huella(m, c + n*.004 - u*.004, n, u, .115 if not ella else .096), rayos=16)
def ovillo(m, c, r, cols):
    """El ovillo rojo: el juguete que nadie le tiene que ver."""
    bola(m, c, r*.94, lo(cols[0], cols[1], .4), 'Lana', n=11); az = random.Random(5)
    for i in range(9):
        a = uni(V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))); e, f = marco(a)[:2]; o = az.uniform(-.55, .55)*r; q = math.sqrt(max(.10*r*r, r*r*1.02 - o*o)); L = [c + a*o + (e*math.cos(t) + f*math.sin(t))*q for t in np.linspace(0, 2*math.pi, 17)]; m.tubo(L, [r*.115]*17, lo(cols[0], cols[2] if i % 3 == 0 else cols[1], .5), 'Lana', n=5, jit=.03)
def colgantes(m, E):
    """A su izquierda, el ovillo con la hebra suelta y el cascabel; a su derecha, la bolsa. Ella lleva sus plumas de jugar."""
    ella = S['ella']; T0, T1, T2, T3, L1, L2, L3, G1 = (t_(q) for q in ('T0', 'T1', 'T2', 'T3', 'L1', 'L2', 'L3', 'G1')); ro = _q('#8c1420', '#d8322c', '#ff7a58')
    p, d = R2.cintura(E, 48 if not ella else -46, .850, .150 if not ella else .160); m.pieza('Ovillo', p + Y*.02, 'Cadera'); r = .074 if not ella else .062; c = p - Y*(r + .058) + d*.020; m.tubo([p + Y*.02, c + Y*r*.9], [.0065]*2, ro[1], 'Lana', n=5); ovillo(m, c, r, ro); h = [c - Y*r*.8 + d*r*.5 + V(.014*math.sin(i*1.3), -.030*i, .010*math.cos(i*1.1)) for i in range(6)]; m.tubo(h, [.0075]*5 + [.003], lo(ro[0], ro[1]), 'Lana', n=5)
    p, d = R2.cintura(E, 74 if not ella else -70, .850, .142); m.pieza('Sonajero', p + Y*.02, 'Cadera'); c = p - Y*.066 + d*.012; m.tubo([p + Y*.02, c + Y*.040], [.0060]*2, G1, 'Metal', n=5); cascabel(m, c, .036)
    p, d = R2.cintura(E, -80 if not ella else 84, .860, .160); m.pieza('Bolsa', p + Y*.02, 'Cadera'); s = uni(np.cross(Y, d)); c = p - Y*.074 + d*.044; o = lambda y, a, b: ovalo(c + Y*y, s, d, a, b, n=14, p=2.6, fase=.5)
    m.loft([o(.072, .050, .022), o(.060, .066, .036), (o(.010, .078, .046)), o(-.050, .072, .044), o(-.078, .048, .026)], lo(L3, L1, .42), 'Cuero', jit=.05); m.loft([np.array([c + s*x + Y*y + d*(.046 + h) for x, y in ((-.070, .066), (.070, .066), (.066, .000), (.030, -.030), (0, -.038), (-.030, -.030), (-.066, .000))]) for h in (-.006, .008)], lo(L3, L2, .5), 'Cuero', (False, True), jit=.03); arce(m, c - Y*.040 + d*.058, Y, d, .066, (t_('G2'), t_('G2'), t_('G1'), t_('G1'), t_('G0')), mat='Metal', forma=ARCE3, alto=.09)
MED = Q.MED
def bombachos(m, E):
    """Los calzones de tela que van por debajo, metidos en la bota."""
    F = S['F2']; a_, b_ = (t_('M4'), t_('M2')) if not S['ella'] else (t_('I3'), t_('I1')); N = 24
    for l, sg in (('D', 1), ('I', -1)):
        I_, R_, K_ = (E.pos[q + l] for q in ('Muslo', 'Canilla', 'Pie')); g = 'pierna' + l; m.pieza('Bombacho' + l, (0, 0, 0), G.NOMBRE); d1, d2 = uni(R_ - I_), uni(K_ - R_); an = lambda a, b, t, k, pl=0.0: (lambda q: q[0] + q[1]*(k + pl*np.cos(np.arange(N)*2*math.pi*7/N))[:, None])(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g))
        P = np.array([an(I_, R_, t, k, p) for t, k, p in ((.10, .006, 0), (.36, .014, .003), (.62, .020, .006), (.86, .026, .008))] + [an(R_, K_, t, k, p) for t, k, p in ((.02, .026, .006), (.14, .014, .002))]); malla(m, P, lambda c, n, u, v: mz(a_, b_, ac(.42 + .32*n[1] + .24*n[2] + .22*math.cos(v*2*math.pi*7))), 'TelaP', cv=True, ref=lambda q: (lambda a, d: q - (a + d*((q - a) @ d)))(*((I_, d1) if (q - R_) @ uni(d1 + d2) < 0 else (R_, d2))), jit=.03); EV.blanda(m, 'Bombacho' + l, Q.de_pierna(I_, R_, K_, l))

# ------------------------------------------------------------------------------ ZAPATOS: las grebas; los dedos quedan afuera
def zapatos(m, E):
    ella = S['ella']; F = S['F2']; N = 24; M0, M1, M2, M3, M4, T1, T3, L1, L3, I0, I2 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T3', 'L1', 'L3', 'I0', 'I2')); az = random.Random(4)
    for l, sg in (('D', 1), ('I', -1)):
        a, b = E.pos['Canilla' + l], E.pos['Pie' + l]; g = 'pierna' + l; d = uni(b - a); re = lambda q: q - (a + d*((q - a) @ d)); an = lambda t, k, N=N: (lambda q: q[0] + q[1]*k)(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g)); en = lambda t, gr, k: (lambda q: (q[0][0] + q[1][0]*k, q[1][0]))(B.en_hueso(F, a, b, t, gr, g))
        m.pieza('Greba' + l, (0, 0, 0), G.NOMBRE); malla(m, np.array([an(t, k) for t, k in ((.02, .020), (.05, .046), (.24, .050), (.50, .046), (.74, .044), (.93, .046), (1.0, .036))]), lambda c, n, u, v: mz(L3, L1, ac(.42 + .4*n[1] + .25*n[2])), 'Cuero', cv=True, ref=re, jit=.04)
        # la canillera de acero, que sube en punta de hoja hasta la rodilla
        W_ = 74; ts = np.linspace(-.14, .90, 13); fi, Nn = [], []
        for t in ts:
            w = W_*float(np.interp(t, (-.14, -.06, .06, .30, .60, .90), (.06, .42, .70, .92, 1.0, .96))); fila = [en(t, w*z, .062 + .026*(1 - abs(z))) for z in np.linspace(-1, 1, 11)]; fi.append([q[0] for q in fila]); Nn.append([q[1] for q in fila])
        fi, Nn = np.array(fi), np.array(Nn); pano(m, fi, Nn, .016, lambda c, n, u, v: mz(M4, M1, ac(.36 + .30*u + .40*n[1] + .26*n[2])), 'Acero', dorso=lambda *z: M4, borde=t_('G1'), jit=.02); K_ = len(fi)
        cordon(m, [fi[i, 0] + Nn[i, 0]*.008 for i in range(K_)][::-1] + [fi[i, -1] + Nn[i, -1]*.008 for i in range(K_)], .0115); cordon(m, [fi[-1, j] + Nn[-1, j]*.008 for j in range(11)], .0125); m.tubo([fi[i, 5] + Nn[i, 5]*.017 for i in range(1, K_)], [.0060 + .0050*i/K_ for i in range(1, K_)], met, 'Metal', n=5, jit=.02)
        for i0, i1, z in ((6, 4, 4), (9, 7, 4), (11, 9, 4)): [m.tubo([fi[i0, 5] + Nn[i0, 5]*.016, fi[(i0 + i1)//2, 5 + e*(z//2)] + Nn[(i0 + i1)//2, 5 + e*(z//2)]*.021, fi[i1, 5 + e*z] + Nn[i1, 5 + e*z]*.016], [.0075, .0065, .0020], met, 'Metal', n=4, jit=.02) for e in (1, -1)]
        for t, k in ((.42, .060), (.78, .058)): q = an(t, k); m.tubo(list(q) + [q[0]], [.0125]*(N + 1), lo(L3, L1), 'Cuero', n=5, jit=.03)
        # la rodillera: una hoja de arce de oro sobre un disco de acero
        p, n = en(.02, 0, .108); n = uni(n + Y*.10); u = uni(a - b); o = lambda r, h: ovalo(p + n*h, uni(np.cross(u, n)), uni(u - n*np.dot(u, n)), r, r*1.05, n=16, p=2.1, fase=.5); k = 1.0 if not ella else .88; m.loft([o(.088*k, -.050), o(.096*k, -.016), o(.084*k, .012), o(.050*k, .026), o(.012*k, .030)], acero(.42), 'Acero', jit=.02); q = o(.092*k, -.010); cordon(m, list(q) + [q[0]], .0100); arce(m, p - uni(u - n*np.dot(u, n))*.078*k + n*.014, u, n, .160*k, hojas_(), filo=.0042, forma=ARCE3, alto=.16)
        C.de_piel(m, 'Greba' + l)
        # el escarpe: láminas montadas sobre el empeine, y el talón cerrado
        x = S['PLANTA'][0]*sg; pk = S['pata']/1.16; m.pieza('Escarpe' + l, m.piezas['Pie' + l]['pivote'].copy(), 'Pie' + l); q_ = S['pata']/1.36
        ta = np.array([[V(x + math.sin(rad(g))*(.134*q_ + kk), y*q_, -.050*q_ - math.cos(rad(g))*(.120*q_ + kk)) for g in np.linspace(-126, 126, 21)] for y, kk in ((.022, .004), (.034, .014), (.080, .018), (.135, .008), (.205, .000), (.238, .012))]); N_ = normales(ta, V(x, .08, -.04)); pano(m, ta, N_, .012, lambda c, n, u, v: mz(L3, L1, ac(.42 + .4*n[1] + .22*abs(n[2]))), 'Cuero', dorso=lambda *z: L3, borde=t_('G1'), jit=.03); [cordon(m, [ta[i, j_] + N_[i, j_]*.008 for j_ in range(21)], r_) for i, r_ in ((1, .0085), (3, .0065), (5, .0085))]
        for g in (-60, 60): p_ = V(x + math.sin(rad(g))*(.152*q_), .080*q_, -.050*q_ - math.cos(rad(g))*(.138*q_)); m.gema(p_, uni(V(math.sin(rad(g)), 0, -math.cos(rad(g)))), .018, .012, t_('G0'), 'Metal', n=7)
        for j, (z0, z1, y0, y1_, w) in enumerate(((-.070, .030, .192, .176, .094), (-.005, .092, .172, .140, .104), (.060, .150, .140, .100, .114))):
            fi = np.array([[V(x + w*pk*math.sin(t), (y0 + (y1_ - y0)*v)*pk**.5 - .118*(1 - math.cos(t))*pk, z0 + (z1 - z0)*v + (.030 if v > .9 else 0)*math.cos(t)) for t in np.linspace(-1.34, 1.34, 13)] for v in (0, .5, 1)]); N_ = normales(fi, V(x, .02, .04)); pano(m, fi, N_, .014, lambda c, n, u, v: mz(M4, M1, ac(.36 + .44*n[1] + .22*n[2])), 'Acero', dorso=lambda *z: M4, borde=t_('G1'), jit=.02); cordon(m, [fi[-1, j_] + N_[-1, j_]*.007 for j_ in range(13)], .0080)

# ------------------------------------------------------------------------------ ARMADURA
def coraza(m, E):
    """El jubón y encima la coraza de acero: el pecho en dos hojas que se juntan al medio, y tres láminas en la cintura."""
    ella = S['ella']; m.pieza('Jubon', (0, 0, 0), G.NOMBRE); N = 60; ce = V(0, 1.10, 0); ref = lambda q: (q - ce)*V(1, .1, 1); M0, M1, M2, M3, M4, L1, L3, G0, G1 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'L1', 'L3', 'G0', 'G1')); en = lambda y, a, k: R2.anillo_t(E, y, 1, lambda z: k, a, a + 1)[0]; ab = lambda a: abs(((a + 180) % 360) - 180)
    malla(m, np.array([R2.anillo_t(E, y, N, lambda a: .026) for y in np.linspace(.862, 1.440, 14)]), lambda c, n, u, v: mz(M4, M3, ac(.42 + .4*n[1] + .2*n[2] + .2*math.cos(v*2*math.pi*20))), 'TelaP', cv=True, ref=ref, jit=.03)
    for i, y in list(enumerate((1.100, 1.035, .970)))[::-1]:                                                            # las láminas de la cintura
        k = .056 + .004*(2 - i); a, b, c, d = (R2.anillo_t(E, yy, N, lambda q, kk=kk: kk + .012*max(0, math.cos(rad(ab(q))))**6) for yy, kk in ((y + .046, k - .024), (y + .040, k), (y - .040, k + .016), (y - .046, k + .002))); malla(m, np.array([a, b, c, d]), lambda c_, n, u, v: G1 if .62 < u < .80 else mz(M4, M1, ac(.34 + .44*n[1] + .30*n[2])), 'Acero', cv=True, ref=ref, jit=.02)
        q = R2.anillo_t(E, y - .042, N, lambda a: k + .018 + .012*max(0, math.cos(rad(ab(a))))**6); cordon(m, list(q) + [q[0]], .0080)
        for g in range(30, 331, 30): p = en(y + .004, g, k + .012); m.gema(p, uni((p - ce)*V(1, 0, 1)), .0150, .012, G0, 'Metal', n=6)
    # el pecho y la espalda
    for g0, sg in ((0, 1), (180, -1)):
        W = 74; fi = []; ys = np.linspace(1.128, 1.432, 12)
        for y in ys:
            t = (y - ys[0])/(ys[-1] - ys[0]); w = W*float(np.interp(t, (0, .25, .60, 1), (.90, 1.0, 1.0, .66))); fi.append([en(y, g0 + a*w, .062 + .030*math.exp(-(a/.16)**2)*(sg > 0) + .020*math.exp(-((abs(a) - .42)/.26)**2)*math.sin(math.pi*min(1, t*1.15 + .1)) - .010*t) for a in np.linspace(-1, 1, 25)])
        fi = np.array(fi); N_ = normales(fi, ce, cv=False); pano(m, fi, N_, .018, lambda c, n, u, v: mz(M4, M0 if n[1] > .55 else M1, ac(.36 + .46*n[1] + .30*n[2])), 'Acero', dorso=lambda *q: M4, borde=G1, jit=.02); L = list(fi[0]) + list(fi[1:, -1]) + list(fi[-1][::-1]) + list(fi[:-1, 0][::-1]); cordon(m, [p + uni((p - ce)*V(1, .2, 1))*.007 for p in L] + [L[0] + uni((L[0] - ce)*V(1, .2, 1))*.007], .0115)
        if sg > 0:
            for e in (1, -1): cordon(m, [fi[int(round(1 + t*9)), 12 + int(round(e*(1 + 9*math.sin(t*1.45))))] + N_[int(round(1 + t*9)), 12 + int(round(e*(1 + 9*math.sin(t*1.45))))]*.012 for t in np.linspace(0, 1, 9)], .0060)                       # la nervadura de oro que sube del medio al hombro
    C.de_piel(m, 'Jubon')
    p = R2.anillo_t(E, 1.208, 1, lambda z: .128, 0, 1)[0]; m.pieza('JoyaA', p.copy(), 'Torso'); leon(m, p, uni(V(0, .10, 1)), Y, .112 if not ella else .094, melena=2)                             # el león del pecho
def esclavina(m, E):
    """Los hombros: una vuelta de placas de acero y encima una de hojas de otoño, con el cuello de oro."""
    ella = S['ella']; R2.placas_hombro(m, E, ()) if 'en_hombros' not in S else None; en = S['en_hombros']; M0, M1, M2, M3, M4, I0 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'I0')); m.pieza('Esclavina', (0, 0, 0), G.NOMBRE); A = np.arange(0, 360, 7.5); Vs = np.linspace(.02, .96, 9); ce = E.mundo('Torso', V(0, 1.18, 0)); az = random.Random(3)
    malla(m, np.array([[en(a, v)[0] + en(a, v)[1]*.006 for a in A] for v in Vs]), tn(M4, M3, .4), 'TelaS', cv=True, ref=lambda q: q - ce, jit=.03); pf = ((0, .55), (.16, .90), (.42, 1.0), (.58, .84), (.66, .90), (.84, .50), (1, .02))
    for v, n_, L, w, k in ((.74, 22, .240, .066, .012), (.52, 19, .230, .068, .026)):
        for i in range(n_):
            a = 360*(i + .5*(v < .6))/n_; p, n = en(a, v); q, _ = en(a, min(1.16, v + .24)); la = abs(math.sin(rad(a))); x, nn = recta(p + n*k, uni(uni(q - p) + n*(.10 + .08*la)), n, L*(1 + .20*la)*az.uniform(.97, 1.03), 7, -.10); pluma(m, x, nn, w*(1 + .12*la), (M4, M3, M2, M1, M1) if v > .6 else (M4, M3, M2, M1, M0), mat='Acero', filo=.0052, cana=.0046, pf=pf, g=.24)
    n_ = 13
    for i in range(n_): a = 360*(i + .5)/n_; p, n = en(a, .30); q, _ = en(a, .62); la = abs(math.sin(rad(a))); arce(m, p + n*(.040 + .008*(i % 2)), uni(uni(q - p) + n*(.10 + .08*la)), n, (.225 if not ella else .195)*(1 + .10*la), hojas_(), filo=.0044, vena=.0048, alto=.10, comba=.22, cae=.10, ancho=.92)
    EV.blanda(m, 'Esclavina', EV.pesos_pelerina)
    m.pieza('CuelloA', (0, 0, 0), G.NOMBRE); A = np.arange(0, 360, 6.0); g = [(.00, .030), (.02, .062), (.10, .070), (.20, .064), (.22, .034)]; P = np.array([[en(a, v)[0] + en(a, v)[1]*k for a in A] for v, k in g]); malla(m, P, lambda c, n, u, v: met(u, 0, c, n), 'Metal', cv=True, ref=lambda q: q - ce, jit=.02); EV.blanda(m, 'CuelloA', EV.pesos_pelerina)
def hombreras(m, E):
    """Un hombro es el león de oro, con su melena de hojas; el otro, tres hojas de acero. Él lleva el león a la izquierda, porque en el derecho descansa el mandoble; ella a la derecha, porque en el izquierdo le cae la trenza."""
    ella = S['ella']; en = S['en_hombros']; k = 1.0 if not ella else .84; M0, M1, M2, M3, M4, G0, G1 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'G0', 'G1'))
    for l, a0, sg in (('D', 90, 1), ('I', 270, -1)):
        H = S['HOMBRO']*V(sg, 1, 1); Co = S['CODO']*V(sg, 1, 1); n_ = 'HombreraA' + l; m.pieza(n_, H.copy(), 'Hombrera' + l); ex = uni(V(sg, .34, 0)); ey = uni(np.cross(Z, ex)*sg); c = H + ex*.050*k + V(0, .010, 0); cu = lambda y, a, b: ovalo(c + ey*y*k, ex, Z, a*k, b*k, n=20, p=2.2, fase=.5)
        for j, (y0, y1, a, b) in enumerate(((-.250, -.165, .172, .178), (-.180, -.085, .190, .198), (-.100, .0, .206, .216))):                                                                  # las láminas que bajan por el brazo
            gs = np.linspace(-118, 118, 21); q = lambda g, y, a_, b_: c + (ex*math.cos(rad(g))*a_ + Z*math.sin(rad(g))*b_)*k + ey*y*k; pica = lambda g: .030*math.cos(rad(g))**8; fi = np.array([[q(g, y1, a*.96, b*.96) for g in gs], [q(g, (y0 + y1)/2, a*1.02, b*1.02) for g in gs], [q(g, y0 - pica(g), a*1.08, b*1.08) for g in gs]]); N_ = normales(fi, c); pano(m, fi, N_, .016, lambda c_, n, u, v: mz(M4, M1, ac(.20 + .30*u + .44*n[1] + .24*n[2])), 'Acero', dorso=lambda *z: M4, borde=G1, jit=.02); cordon(m, [fi[-1, i] + N_[-1, i]*.007 for i in range(21)], .0095); [m.gema(fi[1, i] + N_[1, i]*.010, N_[1, i], .0140, .011, G0, 'Metal', n=6) for i in (3, 7, 13, 17)]
        m.loft([cu(-.030, .214, .224), cu(.020, .218, .228), cu(.080, .200, .210), cu(.130, .150, .160), cu(.158, .086, .094), cu(.168, .024, .026)], acero(.34), 'Acero', jit=.02); q = cu(-.030, .218, .228); cordon(m, list(q) + [q[0]], .0125)
        if (sg > 0) != ella: nn = uni(V(.52*sg, .16, .84)); leon(m, c + nn*.168*k + ex*.048*k + ey*.010, nn, uni(Y + X*.10*sg), .208*k, melena=2)
        else:                                                                                                          # tres hojas de acero que abrazan el hombro, y el filo por donde se apoya la hoja
            ys_, as_, bs_ = (-.13, -.030, .020, .080, .130, .158, .170), (.236, .216, .220, .202, .154, .092, .030), (.246, .226, .230, .212, .164, .100, .032); NU, NV = 13, 11
            for g0, y0, y1, al_ in ((-66, .160, -.075, .012), (66, .160, -.075, .012), (0, .164, -.110, .026)):
                P, N_ = [], []
                for a_ in range(NU):
                    t = a_/(NU - 1); y = y0 + (y1 - y0)*t; ra, rb = float(np.interp(y, ys_, as_)), float(np.interp(y, ys_, bs_)); w = .118*float(np.interp(t, (0, .12, .36, .52, .60, .80, .92, 1), (.30, .74, 1.0, .84, .92, .56, .26, .02))); fi = []
                    for b_ in range(NV): z = 2*b_/(NV - 1) - 1; g = rad(g0 + math.degrees(min(1.35, w*abs(z)/((ra + rb)/2)))*(1 if z > 0 else -1)); o = ex*math.cos(g)*ra + Z*math.sin(g)*rb; fi.append(c + ey*y*k + o*k + uni(o + ey*max(0, y - .02)*1.6)*(al_ + .020*(1 - abs(z)))*k)
                    P.append(fi)
                P = np.array(P); N_ = normales(P, c); pano(m, P, N_, .012, lambda c_, n, u, v: mz(M4, M0 if u > .7 else M1, ac(.20 + .34*u + .42*n[1] + .24*n[2])), 'Acero', dorso=lambda *z: M4, borde=G1, jit=.02); cordon(m, [P[q, 0] + N_[q, 0]*.007 for q in range(NU)] + [P[q, -1] + N_[q, -1]*.007 for q in range(NU - 2, -1, -1)], .0095); m.tubo([P[q, NV//2] + N_[q, NV//2]*.010 for q in range(NU)], [.0070*(1 - .75*q/(NU - 1)) for q in range(NU)], met, 'Metal', n=5, jit=.02)
                for q0, q1, z1 in ((3, 5, 4), (6, 8, 3)): [m.tubo([P[q0, 5] + N_[q0, 5]*.010, P[(q0 + q1)//2, 5 + e*z1//2] + N_[(q0 + q1)//2, 5 + e*z1//2]*.012, P[q1, 5 + e*z1] + N_[q1, 5 + e*z1]*.010], [.0052, .0045, .0012], met, 'Metal', n=4, jit=.02) for e in (1, -1)]
            m.gema(c + ey*.180*k, ey, .040*k, .026*k, W1, 'VidB', n=8); aro(m, c + ey*.184*k, ey, .041*k, .009, t_('G1'), n=14)
def brazos(m, E):
    """La manga de tela hasta el codo y el brazal de acero con su hoja; en el codo, la punta."""
    ella = S['ella']; F = S['F2']; N = 24; M0, M1, M2, M3, M4, T1, T3, I0, I2, L1, L3, G1 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T3', 'I0', 'I2', 'L1', 'L3', 'G1')); ma = (T3, T1) if not ella else (I2, I0)
    for l, sg in (('D', 1), ('I', -1)):
        H, Co, Mu = (E.pos[q + l] for q in ('Brazo', 'Antebrazo', 'Mano')); g = 'brazo' + l; an = lambda a, b, t, k, pl=0.0, np_=8: (lambda q: q[0] + q[1]*(k + pl*np.cos(np.arange(N)*2*math.pi*np_/N))[:, None])(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g)); rd = lambda a, b: (lambda q: q - (a + (b - a)*((q - a) @ (b - a))/((b - a) @ (b - a))))
        m.pieza('MangaA' + l, (0, 0, 0), G.NOMBRE); malla(m, np.array([an(H, Co, t, k, p) for t, k, p in ((.02, .024, 0), (.24, .034, .003), (.48, .044, .006), (.70, .052, .007), (.86, .044, .004), (.96, .026, 0))]), lambda c, n, u, v: mz(*ma, ac(.40 + .40*n[1] + .2*n[2] + .16*math.cos(v*2*math.pi*8))), 'TelaP', cv=True, ref=rd(H, Co), jit=.03); q = an(H, Co, .84, .052); cordon(m, list(q) + [q[0]], .0105); C.de_piel(m, 'MangaA' + l)
        n_ = 'BrazalA' + l; m.pieza(n_, (0, 0, 0), G.NOMBRE); re = rd(Co, Mu); P = np.array([an(Co, Mu, t, k) for t, k in ((.10, .020), (.13, .056), (.24, .056), (.50, .050), (.74, .046), (.88, .054), (.91, .020))]); malla(m, P, lambda c, n, u, v: mz(M4, M1, ac(.34 + .46*n[1] + .26*n[2])), 'Acero', cv=True, ref=re, jit=.02)
        for t, k, r in ((.14, .060, .0130), (.86, .056, .0130), (.30, .057, .0060), (.72, .050, .0060)): q = an(Co, Mu, t, k); cordon(m, list(q) + [q[0]], r)
        p, n = B.en_hueso(F, Co, Mu, .74, 92, g); arce(m, p[0] + n[0]*.054, uni(Co - Mu), n[0], .165 if not ella else .140, hojas_(), filo=.0042, vena=.0044, alto=.10, comba=.30)
        for gr in (0, 180, 270): p, n = B.en_hueso(F, Co, Mu, .51, gr, g); m.gema(p[0] + n[0]*.052, n[0], .018, .013, W1, 'VidB', n=6)
        C.de_piel(m, n_); d_h, n_h, s_h = G.EJES_MANO[l]; W_ = Mu; q_ = S['mano']/1.36; m.pieza('GuanteA' + l, Mu.copy(), 'Mano' + l)                        # el guantelete: tres láminas en el dorso; la palma queda libre para el arma
        for j, (a0, a1, kk) in enumerate(((.074, .146, 1.10), (.024, .094, 1.04), (-.030, .044, .96))):
            gs = np.linspace(-80, 50, 13); pica = lambda g: .016*max(0, math.cos(rad((g + 15)*2.4)))*(j == 0); fi = np.array([[W_ + d_h*((a0 + (a1 - a0)*t + pica(g)*t)*q_) + s_h*(math.sin(rad(g))*.104*kk*q_) - n_h*((math.cos(rad(g))*.082*kk + .006 + .008*t)*q_) for g in gs] for t in (0, .5, 1)]); N_ = normales(fi, W_ + d_h*.06*q_); pano(m, fi, N_, .012, lambda c, n, u, v: mz(M4, M1, ac(.20 + .30*u + .44*n[1] + .24*n[2])), 'Acero', dorso=lambda *z: M4, borde=G1, jit=.02); cordon(m, [fi[-1, i] + N_[-1, i]*.006 for i in range(13)], .0070)
        arce(m, W_ - n_h*.104*q_ + d_h*.018*q_, d_h, -n_h, .086*q_, hojas_(), filo=.0030, forma=ARCE3, alto=.14)
        m.pieza('Codera' + l, Co.copy(), 'MedioCodo' + l); d = uni(uni(H - Co) + uni(Mu - Co)); d = uni(-d); p, n = B.en_hueso(F, H, Co, 1.0, 180, g); n = uni(n[0] + d*.6); p = p[0] + n*.034; s_, u_ = marco(n, Y)[:2]; o = lambda r, h: ovalo(p + n*h, s_, u_, r, r, n=14, p=2.1, fase=.5); kk = 1.0 if not ella else .84
        m.loft([o(.070*kk, -.030), o(.078*kk, .000), o(.062*kk, .026), o(.030*kk, .044), o(.004, .072)], acero(.42), 'Acero', jit=.02); q = o(.076*kk, .002); cordon(m, list(q) + [q[0]], .0090)
_alas_sup, _col, de_capa = Q._alas_sup, Q._col, Q.de_capa
def capa(m, E):
    """La capa es una hoja de arce gigante partida por el nervio del medio, para que salga la cola. Por fuera el color de cada uno, por dentro el contrario; nervaduras y filo de oro."""
    ella = S['ella']; f = _alas_sup(); M0, M1, M2, M3, M4, T1, T2, T3, I0, G0, G1 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T2', 'T3', 'I0', 'G0', 'G1')); La = 1.0 if not ella else .96; fo = (rgb('#7a141c'), rgb('#c4302a')) if not ella else (T3, T2)
    # el borde de abajo: puntas y senos de la hoja. s: 0 en el espinazo, 1 afuera
    bs, by = (0, .10, .24, .33, .45, .58, .66, .80, .90, 1.0), (9.0, 10.4, 12.9, 11.0, 10.2, 12.2, 10.4, 9.4, 10.6, 8.6); hem = lambda s: float(np.interp(s, bs, by))*La
    for l in 'DI':
        n_ = 'CapaA' + l; m.pieza(n_, (0, 0, 0), G.NOMBRE); ss_ = sorted(set(list(np.linspace(0, 1, 23)) + list(bs))); xs = [_col(l, s) for s in ss_]; NF = 19; on = lambda y, s: .012*math.cos(s*math.pi*6)*(y/13)**1.2
        P, N = tela_en(m, f, xs, lambda i: np.linspace(0, hem(ss_[i]), NF), lambda y, x: .010 + on(y, (6 - x)/6 if l == 'D' else (x - 7)/6), .012, lambda c, n, u, v: grad((M4, M3, M2, M1), .12 + .80*u)*(.78 + .34*ac(.40 + .35*n[1] + .55*abs(n[2]))), 'TelaS', dorso=lambda c, n, u, v: mz(*fo, ac(.35 + .4*u + .3*abs(n[2]))), borde=G1); J = len(xs)
        cordon(m, [P[-1, j] + N[-1, j]*.008 for j in range(J)], .0135); [cordon(m, [P[i, j] + N[i, j]*.008 for i in range(NF)], .0125) for j in (0, J - 1)]
        at = lambda y, s, k=.020: f(min(12.99, max(0, y)), _col(l, min(1, max(0, s))), k + on(y, s))[0]
        for tip, ra, r0 in (((12.5, .24), .0, .0150), ((11.8, .58), .10, .0130), ((10.3, .90), .22, .0115)):                                                                                  # las nervaduras grandes, del broche a cada punta
            y1, s1 = tip; L = [at(1.2 + (y1*La - 1.2)*t, .02 + (s1 - .02)*t**.80 + ra*.0) for t in np.linspace(0, 1, 16)]; m.tubo(L, [r0*(1 - .72*t) for t in np.linspace(0, 1, 16)], met, 'Metal', n=5, jit=.02)
            for t0, e, a in ((.40, 1, .115), (.40, -1, .100), (.62, 1, .100), (.62, -1, .085), (.80, 1, .060), (.80, -1, .055)): b0 = (1.2 + (y1*La - 1.2)*t0, .02 + (s1 - .02)*t0**.80); L2 = [at(b0[0] + 2.3*q*(1 - .2*q), b0[1] + e*a*q**.9) for q in np.linspace(0, 1, 6)]; m.tubo(L2, [r0*.55*(1 - .75*q) for q in np.linspace(0, 1, 6)], met, 'Metal', n=4, jit=.02)
        de_capa(m, n_)
        # las hojas de verdad que se le quedaron prendidas arriba
        n2 = 'CapaH' + l; m.pieza(n2, (0, 0, 0), G.NOMBRE)
        for j, (y, s, k, g) in enumerate(((3.4, .30, .190, 18), (4.6, .56, .170, -26), (3.2, .74, .180, 34), (6.6, .40, .130, -40), (6.0, .82, .140, 12), (8.2, .66, .110, 50)) if not (ella and l == 'I') else ((3.0, .30, .180, 18), (2.9, .72, .190, 34), (4.4, .92, .140, -26))):
            p, n = f(y, _col(l, s), .046 + on(y, s)); up = uni(f(max(0, y - .8), _col(l, s))[0] - f(y + .8, _col(l, s))[0]); sd = np.cross(up, n); arce(m, p, uni(-up*math.cos(rad(g)) + sd*math.sin(rad(g))*(1 if l == 'D' else -1)), n, k*(1 if not ella else .92), hojas_(), filo=.0042, vena=.0044, alto=.075, comba=.10, g=.004)
        if ella and l == 'I':                                                                                          # los tres rasguños cosidos con oro
            for i in range(3):
                y0, s0, La_ = 5.3 - .45*i, .26 + .19*i, 4.3 - .35*abs(i - 1); q = lambda t, h=.030, x=0.0: at(y0 + La_*t, s0 + .11*t + x, h); ts = np.linspace(0, 1, 13); w = lambda t: .034*math.sin(math.pi*(.03 + .94*t))**.65; fi, n_ = [], []
                for t in ts: fi.append([q(t, .030, w(t)*z) for z in (-1, -.35, .35, 1)]); n_.append([f(y0 + La_*t, _col(l, s0 + .11*t))[1]]*4)
                pano(m, np.array(fi), np.array(n_), .004, lambda c, n, u, v: mz(T3, T1, ac(.45 + .5*abs(n[2]))) if .2 < v < .8 else M4, 'TelaS', dorso=lambda *z: M4, borde=M4, jit=.02)
                for t in np.linspace(.10, .90, 6): a, b = q(t - .030, .046, -w(t) - .020), q(t + .030, .046, w(t) + .020); nn = f(y0 + La_*t, _col(l, s0 + .11*t))[1]; m.tubo([a - nn*.016, a, (a + b)/2 + nn*.008, b, b - nn*.016], [.0060]*5, met, 'Metal', n=5, jit=.02)
        de_capa(m, n2)
    c = (f(4.1, 6, .10)[0] + f(4.1, 7, .10)[0])/2; m.pieza('BrocheA', c.copy(), 'Torso'); leon(m, c, uni(V(0, .16, -1)), Y, .150 if not ella else .125, melena=2)                                    # el león que junta las dos mitades
def armadura(m, E): coraza(m, E); brazos(m, E); esclavina(m, E); hombreras(m, E); capa(m, E)

# ------------------------------------------------------------------------------ CASCO: la corona de hojas
def casco(m, E):
    """La corona de hojas: un aro de oro que nace detrás de las mejillas, el laurel de hojas de arce que sube por él y, al frente, tres hojas paradas con el león."""
    T.T.casco_base(); ella = S['ella']; O = S['O_casco']; HC = S['HC']; M0, M1, M2, M3, M4, I0 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'I0')); m.pieza('CoronaA', HC.copy(), 'Cabeza'); or_ = tuple(t_(q) for q in ('G3', 'G3', 'G2', 'G2', 'G1')); k = 1.0 if not ella else .84; h = .026
    fr = linea([(-82, 60), (-66, 59), (-46, 63), (-24, 67), (0, 63), (24, 67), (46, 63), (66, 59), (82, 60)], n=4); al = lambda l: float(np.interp(abs(l), (0, 12, 24, 46, 66, 82), (63, 65, 67, 63, 59, 60))); P = [R.casco(l, a, h) for l, a in fr]; nn = [uni(p - O) for p in P]; K = len(P); up = [uni(uni(R.casco(l, a + 6, h) - p)) for (l, a), p in zip(fr, P)]; wi = [.040*k**.5*float(np.interp(abs(l), (0, 40, 80), (1.25, 1.0, .70))) for l, _ in fr]
    m.loft([np.array([p - u*w - n*.010, p - u*w + n*.016, p + n*.024, p + u*w + n*.016, p + u*w - n*.010]) for p, n, u, w in zip(P, nn, up, wi)], met, 'Metal', jit=.02); [cordon(m, [p + e*u*w + n*.015 for p, n, u, w in zip(P, nn, up, wi)], .0088) for e in (1, -1)]
    # el laurel: hojas de arce acostadas sobre el aro, de la frente hacia las orejas
    for sg in (1, -1):
        for i, (l, L) in enumerate(((19, .168), (29, .160), (39, .150), (49, .140), (59, .128), (69, .112))):
            p = R.casco(sg*l, al(l), h); nl = uni(p - O); q = R.casco(sg*(l + 5), al(l + 5), h); t = uni(q - p); ul = uni(np.cross(nl, t)); ul = ul if ul @ Y > 0 else -ul; arce(m, p + nl*(.020 + .004*(i % 2)) - t*.020, uni(t + ul*(.62 if i % 2 == 0 else -.18)), uni(nl + ul*.10), L*k, hojas_() if i % 2 == 0 else or_, mat='Flor' if i % 2 == 0 else 'Metal', filo=.0040, vena=.0040, alto=.10, comba=.35, ancho=.90)
    # la cresta
    c = R.casco(0, 64, h + .020); n = uni(V(0, .16, 1)); u = uni(Y - n*Y.dot(n)); sd = np.cross(u, n)
    for g, L, z, co in ((62, .200, -.052, or_), (-62, .200, -.052, or_), (33, .275, -.036, hojas_()), (-33, .275, -.036, hojas_()), (0, .375, -.018, hojas_())): d = uni(u*math.cos(rad(g)) - sd*math.sin(rad(g))); arce(m, c + n*z - u*.030 + d*.0, d, uni(n + u*.06), L*k, co, mat='Flor' if co is not or_ else 'Metal', filo=.0062, vena=.0068, alto=.085, cae=-.05, ancho=.92, dorso=t_('G2'))
    leon(m, c + n*.012 + u*.004, n, u, .092*k, melena=1, hojas=False)
    for e in (1, -1): p = R.casco(e*11, al(11), h + .022); m.gema(p, uni(p - O), .019*k, .016, W1, 'VidB', n=8)
    if ella:                                                                                                           # el ramo junto a la oreja y los hilos de cuentas
        p = R.casco(70, 78, .080); n = uni(X + Z*.55)
        for i in range(5): t = 2*math.pi*i/5 + .3; a_, b_ = marco(n)[:2]; d = a_*math.cos(t) + b_*math.sin(t); arce(m, p + d*.012, d, uni(n - d*.30), .125, hojas_(), filo=.0036, forma=ARCE3, alto=.12)
        m.gema(p + n*.020, n, .026, .024, W1, 'VidA', n=8)
        for j in range(2):
            q = p + V(.012*j, -.030, .012 + .030*j); m.tubo([q, q - Y*(.150 - .03*j)], [.0038]*2, met, 'Metal', n=4); [m.gema(q - Y*(.050 + .040*i), n, .013, .013, W1, ('VidB', 'VidA', 'VidT')[i % 3], n=6) for i in range(3 - j)]
# ------------------------------------------------------------------------------ ARMA: el mandoble
def LARGO(): return 1.42 if not S['ella'] else 1.30
MANGO = .400; GUARDA = .110
def ejes():
    """Dónde lo toma la mano derecha (I): puño, hacia dónde sale la hoja (el lado del pulgar), hacia dónde mira el filo y la cara plana."""
    d, n, s = G.EJES_MANO['I']; W = S['MUNECA']*V(-1, 1, 1); a = uni(s); f = uni(d - a*np.dot(d, a)); return W + d*.100 + n*.072, a, f, np.cross(a, f)
def mandoble(m, E=None):
    """Hoja ancha de hielo de lago, con el canal encendido y dos dientes de hoja junto a la guarda. La guarda es el león con dos hojas de arce por alas; en el pomo, una hoja y el cascabel de siempre."""
    ella = S['ella']; G_, a, f, s = ejes(); m.pieza('Mandoble', G_, 'ManoI'); L = LARGO(); P = lambda x, y=0.0, z=0.0: G_ + a*x + f*y + s*z; x0 = GUARDA; T1, T3, L1, L3, G0, G1, G2 = (t_(q) for q in ('T1', 'T3', 'L1', 'L3', 'G0', 'G1', 'G2')); k = 1.0 if not ella else .84; F0, F1, F2, F3, F4 = FILO if not ella else _q('#ffe9f4', '#ffcbe2', '#fc9cc6', '#e0609c', '#96346f')
    m.loft([ovalo(P(x), s, f, .0250*q, .0330*q, n=12, p=2.3, fase=.5) for x, q in ((x0 - MANGO, .92), (x0 - MANGO*.75, 1.04), (x0 - MANGO*.5, .94), (x0 - MANGO*.25, 1.06), (x0, .98))], lo(L3, L1, .42), 'Cuero', jit=.03); ro = (T3, T1) if not ella else (t_('M4'), t_('M1'))
    for e in (0, math.pi): m.tubo([P(x0 - MANGO*t, .0345*math.cos(t*46 + e), .0270*math.sin(t*46 + e)) for t in np.linspace(.02, .98, 90)], [.0075]*90, lo(*ro), 'Lana', n=5, jit=.02)
    for x, r in ((x0 - MANGO*.5, .042), (x0 - MANGO + .006, .046), (x0 - .010, .046)): m.loft([ovalo(P(x + h), s, f, r*.80*q, r*q, n=14, p=2.2, fase=.5) for h, q in ((-.014, .86), (-.007, 1), (.007, 1), (.014, .86))], met, 'Metal', jit=.02)
    b = P(x0 - MANGO - .052); bola(m, b, (.056*k, .056*k, .056*k), met, 'Metal', n=12, eje=a); aro(m, b, a, .057*k, .008, G2, n=18, n2=5); [m.gema(b + s*e*.046*k, s*e, .030*k, .020*k, W1, 'VidB', n=8) for e in (1, -1)]; petalo(m, b - a*.044*k, -a, s, .090*k, .028*k, 0, None, mat='Metal', K=6, g=.8); [petalo(m, b - a*.036*k, uni(-a*.6 + f*e), s, .070*k, .022*k, .8*e, None, mat='Metal', K=6, g=.8) for e in (1, -1)]
    # la guarda: el león y sus dos hojas
    c = P(x0 + .040); m.loft([np.array([P(x0 + x, y*.078*k, z*.040) for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for x in (-.004, .086)], met, 'Metal', jit=.02)
    for e in (1, -1):
        L_ = [(.05, .030), (.150, .012), (.250, .020), (.330, .070), (.350, .130)]; m.tubo([P(x0 + .020 + h, e*y*k) for y, h in L_], [.034*k, .030*k, .027*k, .022*k, .006], met, 'Metal', n=9, jit=.02); bola(m, P(x0 + .152, e*.350*k), .022*k, met, 'Metal', n=8)
        for z in (1, -1): arce(m, P(x0 + .024, e*.070*k, z*.026), uni(f*e + a*.34), s*z, .270*k, hojas_(), filo=.0056, vena=.0060, alto=.085, cae=.05)
    for z in (1, -1): leon(m, P(x0 + .050, 0, z*.044), s*z, a, .086*k, melena=1, hojas=False)
    # la hoja
    xb = x0 + .075; Lb = L; w0 = .098*k; se = []; us = [0, .02, .055, .085, .110, .150, .30, .45, .60, .74, .84, .92, .97, 1.0]; ws = [.62, .70, 1.62, 1.10, .92, 1.0, 1.04, 1.06, 1.06, 1.02, .94, .66, .30, .006]
    for u, w_ in zip(us, ws):
        w = w0*w_; g = .021*(1 - .45*u)*(1 if u < .9 else max(.08, (1 - u)*8)); i = .30*w if u < .86 else .30*w*max(0, (1 - u)/.14); se.append(np.array([P(xb + Lb*u, w), P(xb + Lb*u, w*.72, g*.72), P(xb + Lb*u, i, g), P(xb + Lb*u, 0, g*.45 if u < .86 else g), P(xb + Lb*u, -i, g), P(xb + Lb*u, -w*.72, g*.72), P(xb + Lb*u, -w), P(xb + Lb*u, -w*.72, -g*.72), P(xb + Lb*u, -i, -g), P(xb + Lb*u, 0, -g*.45 if u < .86 else -g), P(xb + Lb*u, i, -g), P(xb + Lb*u, w*.72, -g*.72)]))
    m.loft(se, lambda u, q, c_, n: (F0 if q in (0, 5, 6, 11) else mz(F2, F1, ac(.4 + .4*n[1] + .3*(q in (1, 10)))) if q in (1, 4, 7, 10) else mz(F4, F3, ac(.35 + .3*u + .35*n[1]))), 'Hoja', jit=.012, jit_p=0)
    for z in (1, -1):
        m.tubo([P(xb + Lb*t, 0, z*(.0125 - .004*t)) for t in np.linspace(.10, .80, 9)], [.0080*(1 - .55*q) for q in np.linspace(0, 1, 9)], W1, 'Runa', n=4, jit=0)
        for i, t in enumerate((.19, .28, .37, .46, .55, .64)): r = .020*(1 - .06*i); arce(m, P(xb + Lb*t - r, 0, z*.0165), a, s*z, r*3.0, (W1,)*5, mat='Runa', forma=ARCE3, alto=.03, g=.001)                                                                          # hojitas de luz grabadas en el canal
def cinta(m):
    G_, a, f, s = ejes(); T1, T3 = t_('T1'), t_('T3'); ro = (T3, T1) if not S['ella'] else (t_('M4'), t_('M1')); p = G_ + a*(GUARDA - MANGO - .052 - .085); m.pieza('Cinta', p.copy(), 'Mandoble'); m.tubo([p + a*.02, p - Y*.050], [.0065]*2, lo(*ro), 'Lana', n=5); cascabel(m, p - Y*.090, .040)
    for e in (1, -1): x, zn = recta(p - Y*.020, uni(V(e*.55, -.75, .2)), Z, .210, 8, .10, .24*e); pluma(m, x, zn, .024, (ro[0], ro[1], ro[1], ro[1]), mat='TelaS', cana=0, g=.10, pf=((0, .5), (.3, 1), (.8, 1), (.9, .8), (1, .2)))
def armas(m, E): mandoble(m, E); cinta(m)
