"""Las formas que se repiten en la ropa y las armas del Beagle: huellas, brújulas, hojas de roble, bellotas, ramas, pétalos de rosa, cartuchos, el cuerno de caza y el sabueso que corre."""
import math, random
import numpy as np
import labrador_ropa as Q, angora2_ropa as A2, negro_ropa as T, esfinge as G
from prismas import *
from placas import linea, placa
from raton_ladron import bola, aro
from escultura import malla, normales, pano, cordel, banda
X, Y, Z, S = G.X, G.Y, G.Z, G.S
W1, t_, ac, met, cordon = T.W1, T.t_, T.ac, T.met, T.cordon
rad = math.radians; recta, lo, grad, tn = A2.recta, A2.lo, A2.grad, A2.tn
_q = lambda *h: tuple(rgb(x) for x in h)
def tt(*n): return tuple(t_(q) for q in n)

# ------------------------------------------------------------------------------ colores
def paleta():
    if not S['ella']: return dict(M=_q('#b9e080', '#62ad45', '#377c3c', '#1f5233', '#0f2b1d'), T=_q('#ffdc8c', '#f2a040', '#b85a22', '#5c2a15'), L=_q('#d8a26a', '#9c653d', '#653c26', '#351f15'), I=_q('#fff6df', '#f0e1be', '#c8ae7e', '#7d6542'), G=_q('#fff0ae', '#f3bd48', '#b97a24', '#65400f'))
    return dict(M=_q('#ffd3c4', '#ff8672', '#e05656', '#a23245', '#58182a'), T=_q('#c8fff2', '#4fdcc4', '#1f9a90', '#0e5457'), L=_q('#e8b698', '#ad745c', '#724640', '#3d2526'), I=_q('#fffdf6', '#fbeedd', '#dcc3a6', '#947663'), G=_q('#ffedc4', '#f8bd6c', '#c07c3e', '#6b3c22'))
OTONO = _q('#2b5a30', '#4c8a38', '#8aa53a', '#e0a83a', '#df7a2a', '#b8452a')                                              # las hojas, del verde al rojo
def oscuro(): return _q('#4a3a2c', '#2e2219', '#1c140f', '#0f0a08') if not S['ella'] else _q('#6a3a40', '#432329', '#2b161b', '#170b0e')
def hoja_cols(i):
    """El color de una hoja, de la raíz a la punta. i: 0 verde … 5 roja."""
    O = OTONO; return ((O[0]*.55, O[0], O[1], O[1]), (O[0]*.7, O[1], O[1], O[2]), (O[0], O[1], O[2], O[3]), (O[1]*.8, O[2], O[3], O[3]), (O[2]*.7, O[3], O[4], O[4]), (O[4]*.6, O[4], O[5], O[5]*1.05))[i]
def petalo_cols(i): M0, M1, M2, M3, M4, I0 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'I0'); m = mz(M1, M0, .45); return ((M3, M2, M1, m), (M3, M2, m, M0), (M4, M3, M2, M1), (M3, mz(M2, M1, .5), m, mz(M0, I0, .25)))[i % 4]
def materiales(m):
    for n, r in (('TelaP', .85), ('TelaS', .74), ('Pluma', .8), ('Flor', .78), ('Madera', .55), ('Hueso', .55), ('Ala', .6)): m.material(n, (.56, .56, .56), rug=r)
    e = S['ella']; V_ = lambda n, b, em, f=1.0: m.material(n, b, emis=em, fuerza=f, rug=.25); v = (1.0, .56, .07) if not e else (.10, .95, .74); w = (.42, 1.0, .16) if not e else (1.0, .34, .30)
    V_('VidV', (.16, .09, .01) if not e else (.01, .14, .12), v); V_('VidW', (.16, .14, .10), (1.0, .88, .52) if not e else (.80, 1.0, .92), 1.05); V_('VidM', (.05, .12, .02) if not e else (.16, .04, .04), w); V_('Gema', (.16, .09, .01) if not e else (.01, .14, .12), v)
    V_('LuzP', (.16, .10, .02) if not e else (.02, .14, .12), tuple(.92*x for x in v), .98); V_('LuzQ', (.18, .15, .08) if not e else (.10, .18, .16), (1.0, .84, .44) if not e else (.66, 1.0, .90), 1.0); V_('LuzO', (.04, .02, .00), tuple(.30*x for x in v), .95); V_('Sombra', (.020, .010, .006), (.050, .026, .010) if not e else (.012, .040, .036))
bronce = met
madera = lambda u, k, c, n: mz(t_('L3'), t_('L1'), ac(.40 + .42*n[1] + .22*n[2] + .10*math.sin(c[0]*90 + c[1]*70)))
def corteza(u, k, c, n): return mz(rgb('#33231a'), rgb('#9a7350'), ac(.36 + .46*n[1] + .22*n[2] + .16*math.sin(k*2.4 + u*20)))

# ------------------------------------------------------------------------------ la huella y la brújula
def huella(m, p, n, u, k, mat='LuzP', h=.006, col=None):
    """Una huella de perro: la almohadilla y los cuatro dedos con su uña. k: el medio ancho."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); c = W1 if col is None else col; o = lambda x, y, a, b, z, g=0.0, N=10, q=2.0: np.array([p + (s*(x + a*math.cos(t)*math.cos(g) - b*math.sin(t)*math.sin(g)) + u*(y + a*math.cos(t)*math.sin(g) + b*math.sin(t)*math.cos(g)))*k + n*z for t in (2*math.pi*(i + .5)/N for i in range(N))])
    P = [(math.cos(t)*(.50 + .06*math.cos(3*t + math.pi/2)), math.sin(t)*.40 - .30 + (.12*math.cos(t)**2 if math.sin(t) < 0 else 0)) for t in (2*math.pi*(i + .5)/14 for i in range(14))]; al = lambda f, z: np.array([p + (s*x*f + u*((y + .28)*f - .28))*k + n*z for x, y in P]); m.loft([al(1.0, -.004), al(1.0, h*.6), al(.72, h)], c, mat, (False, True), jit=0 if col is None else .03, jit_p=0)
    for x, y, a, b, g in ((-.60, .10, .155, .215, .38), (-.215, .44, .165, .235, .10), (.215, .44, .165, .235, -.10), (.60, .10, .155, .215, -.38)): m.loft([o(x, y, a, b, -.004, g), o(x, y, a, b, h*.6, g), o(x, y, a*.62, b*.62, h, g)], c, mat, (False, True), jit=0 if col is None else .03, jit_p=0)
def punta2(m, p, d, n, L, w, alto, ca, cb, b=.30, mat='Flor', dos=True, filo=None):
    """Una punta de la rosa de los vientos: un cometa con el lomo al medio, claro de un lado y oscuro del otro."""
    d = uni(d); n = uni(n - d*np.dot(n, d)); s = np.cross(n, d); T_ = p + d*L; Sa, Sb = p + d*L*b + s*w, p + d*L*b - s*w; K = p + d*L*b
    def ca_(q, no, c): a = m._normal(np.array(q)); l = np.linalg.norm(a); a = a/max(l, 1e-9); q = q if a @ no > 0 else q[::-1]; a = a if a @ no > 0 else -a; j = 1 + m.az.uniform(-.03, .03); m.cara(np.array(q), a, np.clip(np.asarray(c)*j, 0, 1) if mat[:3] not in ('Vid', 'Luz') else W1, mat)
    for sg, no in ((1, n), (-1, -n))[:2 if dos else 1]:
        k = K + no*alto; p2 = p + no*alto*.55
        for e, (S_, c) in enumerate(((Sa, ca), (Sb, cb))): c2 = c if sg > 0 else (cb, ca)[e]; ca_([p2, S_, k], no, np.asarray(c2)*.94); ca_([S_, mz(S_, T_, .5), mz(k, T_, .5), k], no, c2); ca_([mz(S_, T_, .5), T_, mz(k, T_, .5)], no, np.minimum(1, np.asarray(c2)*1.08))
    if filo: cordon(m, [p, Sa, mz(Sa, T_, .5), T_, mz(Sb, T_, .5), Sb, p], filo)
def rosa_vientos(m, c, n, u, R1, R2_, w1, w2, alto, c1, c2, mat='Flor', dos=False, filo=None, gira=0.0):
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n)
    for i in (1, 3, 5, 7, 0, 2, 4, 6): t = rad(45*i + gira); o = u*math.cos(t) + s*math.sin(t); (punta2(m, c + n*(.004 if i % 2 == 0 else 0), o, n, R1, w1, alto*1.25, *c1, mat=mat, dos=dos, filo=filo) if i % 2 == 0 else punta2(m, c, o, n, R2_, w2, alto, *c2, mat=mat, dos=dos, filo=filo))
def brujula(m, c, n, u, r, huella_=True):
    """La brújula que huele: aro de bronce con sus marcas, la rosa de dos tonos y, al medio, una huella encendida en vez de aguja."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); o = lambda k, h, N=22: np.array([c + (s*math.cos(t) + u*math.sin(t))*r*k + n*h*r for t in (2*math.pi*(i + .5)/N for i in range(N))]); I0, I2, M1, M3, T1, T3, L3 = tt('I0', 'I2', 'M1', 'M3', 'T1', 'T3', 'L3')
    m.loft([o(.98, -.30), o(1.06, -.05), o(1.06, .16), o(.94, .28), o(.84, .20)], met, 'Metal', (True, False), jit=.02); m.loft([o(.88, .10), o(.82, .16), o(.05, .17)], lo(oscuro()[2], M3, .5), 'Flor', (False, True), jit=.02)
    rosa_vientos(m, c + n*r*.17, n, u, r*.86, r*.60, r*.155, r*.135, r*.10, (I0, I2), (T1, T3))
    for i in range(8): t = 2*math.pi*i/8; d = s*math.cos(t) + u*math.sin(t); m.gema(c + d*r*1.0 + n*r*.22, n, r*.055, r*.06, W1 if i % 2 == 0 else t_('G0'), 'VidV' if i % 2 == 0 else 'Metal', n=6)
    if huella_: m.loft([o(.34, .24, 14), o(.34, .32, 14), o(.27, .36, 14)], met, 'Metal', (False, True), jit=.02); huella(m, c + n*r*.36, n, u, r*.30, 'LuzQ', r*.05)

# ------------------------------------------------------------------------------ hojas de roble, bellotas y ramas
ROBLE = ((0, .07), (.10, .20), (.18, .55), (.26, .33), (.38, .90), (.47, .50), (.60, 1.0), (.69, .56), (.80, .74), (.88, .42), (.95, .32), (1, .03))
ROSAL = ((0, .10), (.12, .52), (.24, .60), (.27, .78), (.42, .86), (.45, 1.0), (.60, .92), (.63, .98), (.78, .66), (.81, .70), (.93, .28), (1, .02))
def hoja_en(m, f, L, w, cols, mat='Pluma', g=.20, vena=.0042, filo=None, forma=ROBLE):
    """Una hoja sobre una línea: f(t) -> (punto, normal)."""
    se = []; TT = [q[0] for q in forma]; P = [f(t) for t in TT]; D = [uni(f(min(1, t + .03))[0] - f(max(0, t - .03))[0]) for t in TT]
    for (t, k), (p, n), d in zip(forma, P, D): n = uni(n - d*np.dot(n, d)); s = np.cross(n, d); se.append(np.array([p + s*w*k - n*w*.10*k, p + n*w*g*(.35 + .65*k), p - s*w*k - n*w*.10*k, p - n*w*.05]))
    m.loft(se, lambda u, k, c, n: grad(cols, u)*(.84 + .24*ac(.42 + .5*n[1] + .3*abs(n[2]))), mat, jit=.03, jit_p=.05)
    if vena: q = len(se) - 2; m.tubo([se[i][1] + (se[i][1] - P[i][0])*.12 for i in range(q)], [vena*(1 - .7*i/q) for i in range(q)], grad(cols, .95)*1.05, mat, n=4, jit=.02)
    if filo: [cordon(m, [z[e] for z in se], filo) for e in (0, 2)]
def hoja(m, p, d, n, L, w, cols, dobla=0.0, lado=0.0, **k):
    d = uni(d); n = uni(n - d*np.dot(n, d)); s = np.cross(n, d); hoja_en(m, lambda t: (p + d*L*t + n*L*dobla*t*t + s*L*lado*t*t, uni(n - d*2*dobla*t)), L, w, cols, **k)
def bellota(m, p, d, r, luz='VidV', tallo=.0):
    """La bellota que alumbra: su capuchón de escamas y la nuez encendida."""
    d = uni(d); a, b = marco(d)[:2]; o = lambda h, k, N=9: ovalo(p + d*h*r, a, b, r*k, r*k, n=N, p=2, fase=.5); L1, L3 = tt('L1', 'L3')
    if tallo: m.tubo([p - d*tallo, p], [r*.16, r*.22], corteza, 'Madera', n=5, jit=.03)
    m.loft([o(-.05, .30), o(.12, .86), o(.45, 1.14), (o(.72, 1.16)), o(.86, .96)], lambda u, k, c, n: mz(L3, L1, ac(.35 + .4*n[1] + .25*n[2] + .22*((k + int(u*4)) % 2))), 'Madera', jit=.05); m.loft([o(.76, .90), o(1.25, .98), o(1.75, .78), o(2.10, .40), o(2.20, .14), o(2.42, .05)], W1, luz, (False, True), jit=0, jit_p=0)
def rama(m, P, r0, r1, n=7, K=14):
    P = [curva([(i/(len(P) - 1), np.asarray(z, float)) for i, z in enumerate(P)], t) for t in np.linspace(0, 1, K)]; m.tubo(P, [mz(r0, r1, i/(K - 1))*(1 + .12*math.sin(i*2.1)) for i in range(K)], corteza, 'Madera', n=n, jit=.05); return P

# ------------------------------------------------------------------------------ la rosa
def petalo_rosa(m, p, o, u, L, w, a0, a1, cols, rizo=.25, filo=.0042, NU=9, NV=9, g=.009, ref=None):
    """Un pétalo ancho que sube y se abre. o: hacia afuera; u: hacia arriba; a0, a1: grados desde u al nacer y al final (90 = acostado); rizo: cuánto se enrolla la orilla."""
    o, u = uni(o), uni(u); s = np.cross(u, o); q = np.asarray(p, float).copy(); P = []; W_ = lambda t: float(np.interp(t, (0, .18, .45, .72, .90, 1), (.34, .70, .98, 1.0, .88, .66)))
    for i in range(NU):
        t = i/(NU - 1); an = rad(mz(a0, a1, t**.9)); d = u*math.cos(an) + o*math.sin(an); n = o*math.cos(an) - u*math.sin(an)
        if i: q = q + d*L/(NU - 1)
        P.append([q + s*w*W_(t)*z - n*w*(.42*(1 - .5*t))*z*z*-1*(-1) + n*w*rizo*t**3*z*z*1.1 - d*L*.12*max(0, t - .70)*3.3*z*z for z in np.linspace(-1, 1, NV)])
    P = np.array(P); N = normales(P, P.mean((0, 1)) + (u*1.0 - o*1.2)*L); pano(m, P, N, g, lambda c, n, uu, v: grad(cols, uu)*(.88 + .18*ac(.4 + .5*n[1] + .3*n[2]) + .05*math.cos(v*math.pi*8)), 'Flor', dorso=lambda c, n, uu, v: grad(cols, .15 + .85*uu)*(.80 + .22*ac(.4 + .5*n[1])), borde=cols[-1], jit=.02)
    if filo: cordon(m, [P[i, 0] for i in range(2, NU)] + [P[-1, j] for j in range(1, NV - 1)] + [P[i, -1] for i in range(NU - 1, 1, -1)], max(filo, g*.62))
    return P
def rosa(m, c, u, r, cols=None, hojas=3, luz=True, gira=0.0):
    """Una rosa abierta: tres vueltas de pétalos y el corazón encendido."""
    u = uni(u); a, b = marco(u)[:2]; I0, T1, T3 = tt('I0', 'T1', 'T3')
    for i in range(hojas): t = 2*math.pi*i/max(1, hojas) + .5 + gira; o = a*math.cos(t) + b*math.sin(t); hoja(m, c - u*r*.10 + o*r*.4, uni(o - u*.10), u, r*1.15, r*.34, (T3, T3, T1, T1), -.25, forma=ROSAL, vena=.003)
    for j, (n_, h, L, w, a0, a1, i_) in enumerate(((5, -.05, 1.0, .74, 40, 118, 0), (5, .10, .80, .62, 24, 84, 3), (3, .18, .62, .52, 6, 44, 1))):
        for i in range(n_): t = 2*math.pi*(i + .5*(j % 2))/n_ + gira; o = a*math.cos(t) + b*math.sin(t); petalo_rosa(m, c + u*r*h + o*r*.10, o, u, r*L, r*w, a0, a1, cols or petalo_cols(i_), NU=6, NV=6, filo=.0030, g=.005)
    m.loft([ovalo(c + u*r*h, a, b, r*k, r*k, n=9, p=2, fase=.5) for h, k in ((.1, .16), (.40, .26), (.62, .20), (.74, .05))], W1, 'VidW' if luz else 'VidM', jit=0, jit_p=0)

# ------------------------------------------------------------------------------ cartuchos y cuerno
def cartucho(m, p, d, r, L, i=0):
    """Un cartucho gordo: culote de bronce, cuerpo de color y la luz que se le escapa por la boca."""
    d = uni(d); a, b = marco(d)[:2]; o = lambda h, k: ovalo(p + d*L*h, a, b, r*k, r*k, n=9, p=2, fase=.5); c0, c1 = ((t_('T3'), t_('T1')), (t_('M3'), t_('M1')))[i % 2] if not S['ella'] else ((t_('T3'), t_('T1')), (t_('I2'), t_('I0')))[i % 2]
    m.loft([o(-.02, 1.14), o(.06, 1.14), o(.08, 1.0), o(.30, 1.0), o(.32, 1.08), (o(.36, 1.08))], met, 'Metal', (True, False), jit=.02); m.loft([o(.36, .98), o(.84, .98), o(.90, .82)], lo(c0, c1), 'TelaS', (False, False), jit=.02); m.loft([o(.88, .84), o(.97, .62), o(1.03, .20)], W1, 'VidV', (False, True), jit=0, jit_p=0)
def boca_cuerno(m, c, d, r, largo=.9, luz=True, gordo=.30, petalos=0, N=18):
    """La boca acampanada de un cuerno, de un trabuco o de un trombón: c, el centro de la boca; d, hacia dónde mira."""
    d = uni(d); a, b = marco(d)[:2]; on = (lambda t: 1 + .075*math.cos(petalos*t)) if petalos else (lambda t: 1.0); o = lambda h, k, z=1.0: np.array([c + d*h*r + (a*math.cos(t) + b*math.sin(t))*r*k*(on(t) if z else 1) for t in (2*math.pi*(i + .5)/N for i in range(N))]); pf = [(-largo, gordo, 0), (-largo*.62, gordo*1.18, 0), (-largo*.36, gordo*1.55, 0), (-largo*.16, .66, 0), (-largo*.05, .86, 1), (0, 1.0, 1)]
    m.loft([o(*q) for q in pf], met, 'Metal', (False, False), jit=.02); m.loft([o(0, 1.0), o(.035, 1.05), o(.055, .99), o(.03, .93)], met, 'Metal', (False, False), jit=.02); M3 = oscuro()[2]
    m.loft([o(.03, .95), o(-largo*.10, .72), o(-largo*.24, .50, 0)], lo(M3, t_('L2'), .45), 'Madera', (False, False), jit=.02, hueco=True); m.loft([o(-largo*.22, .52, 0), o(-largo*.24, .30, 0), o(-largo*.24, .05, 0)], W1, 'VidV' if luz else 'Sombra', (False, True), jit=0, jit_p=0)
    if luz: m.loft([o(-largo*.20, .26, 0), o(-largo*.16, .20, 0), o(-largo*.16, .04, 0)], W1, 'VidW', (False, True), jit=0, jit_p=0)

# ------------------------------------------------------------------------------ el sabueso que corre: la veleta y la constelación
SABUESO = ((1.12, .690), (1.07, .745), (.965, .760), (.915, .850), (.830, .895), (.735, .860), (.655, .775), (.540, .730), (.360, .705), (.215, .730), (.165, .830), (.140, .960), (.120, 1.070), (.045, 1.085), (.035, .960), (.050, .830), (.080, .715), (.045, .610), (-.020, .520), (-.110, .430), (-.215, .360), (-.225, .280), (-.090, .265), (.050, .325), (.165, .405), (.265, .450), (.410, .445), (.560, .420), (.670, .375), (.790, .310), (.910, .260), (1.005, .275), (1.005, .345), (.890, .385), (.810, .470), (.780, .570), (.840, .630), (.960, .610), (1.095, .630))
PATAS2 = ((.120, .550), (.200, .400), (.120, .300), (.150, .245), (.235, .255), (.310, .380), (.340, .500)), ((.560, .490), (.640, .360), (.705, .245), (.795, .240), (.795, .295), (.735, .370), (.720, .490))
OREJA_S = ((.835, .880), (.745, .875), (.670, .800), (.600, .680), (.590, .570), (.640, .510), (.710, .540), (.775, .650), (.830, .770))
HUESOS_S = ((1.02, .61), (.86, .76), (.74, .74), (.68, .60), (.44, .58), (.16, .64), (.06, .80), (-.02, 1.04)), ((.68, .60), (.72, .42), (.98, .27)), ((.68, .60), (.62, .44), (.80, .20)), ((.16, .64), (.04, .46), (-.22, .30)), ((.16, .64), (.18, .44), (-.02, .20)), ((.74, .74), (.70, .56))
def sabueso(m, c, d, u, k, g=.018, mat='Metal', col=None):
    """La silueta de chapa de un beagle que corre hacia d, con la oreja al viento."""
    d = uni(d); u = uni(u - d*np.dot(u, d)); n = np.cross(d, u); f = lambda h: (lambda a, b: (c + (d*(a - .4) + u*(b - .55))*k + n*h, n)); q = lambda P, h, gr, a, b: placa(m, f(h), list(P), (), du=.5, dv=.5, grosor=gr, col=lambda u_, v, p, nn, d_: mz(a, b, .55) if col is None else col, mat=mat, dentro=mz(a, b, .45) if col is None else col, canto=a if col is None else col, jit=.02)
    G0, G1, G2, G3 = t_('G0'), t_('G1'), t_('G2'), t_('G3'); q(SABUESO, g*.5, g, G1, G0); [q(P, g*.25, g*.5, G3, G2) for P in PATAS2]; q(OREJA_S, g*1.0, g*2.0, G3, G2)
    for e in (1, -1): m.gema(c + (d*(.875 - .4) + u*(.745 - .55))*k + n*e*g*.55, n*e, .020*k, .012*k, W1, 'VidV', n=6)
def constelacion(m, c, d, u, k, curva_=0.0, mats=('LuzQ', 'LuzP')):
    """El sabueso de estrellas. curva_: cuánto se dobla el dibujo para seguir un aro (radianes por unidad)."""
    d = uni(d); u = uni(u - d*np.dot(u, d)); n = np.cross(d, u)
    def P(a, b):
        a, b = a - .4, b - .55
        if curva_: R_ = 1/curva_; t = a*curva_; return c + (d*math.sin(t)*(R_ + b) + u*((R_ + b)*math.cos(t) - R_))*k
        return c + (d*a + u*b)*k
    h = [P(*z) for z in SABUESO]; m.tubo(h + h[:2], [.0105]*(len(h) + 2), W1, mats[1], n=6, jit=0, jit_p=0); h = [P(*z) for z in OREJA_S]; m.tubo(h + h[:2], [.0080]*(len(h) + 2), W1, mats[0], n=5, jit=0, jit_p=0)
    for (a, b), r in (((1.12, .69), .075), ((.83, .89), .050), ((.54, .73), .045), ((.36, .70), .055), ((.12, 1.08), .070), ((-.22, .32), .055), ((1.0, .30), .055), ((.41, .44), .040), ((.61, .56), .045)): estrella(m, P(a, b), n, u, r, mats[0])
    m.gema(P(.92, .775), n, .018, .016, W1, 'VidW', n=6)
def estrella(m, c, n, u, k, mat='LuzP'):
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); P = np.array([c + (u*math.cos(t) + s*math.sin(t))*k*(1.0 if i % 2 == 0 else .30) for i, t in enumerate(2*math.pi*j/8 for j in range(8))])
    for e in (1, -1):
        for i in range(8): q = np.array([P[i], P[(i + 1) % 8], c + n*e*k*.30]); a = m._normal(q); a = a/max(1e-9, np.linalg.norm(a)); m.cara(q if a @ n*e > 0 else q[::-1], a if a @ n*e > 0 else -a, W1, mat)
