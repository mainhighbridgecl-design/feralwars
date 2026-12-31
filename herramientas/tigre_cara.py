"""La cabeza de Ocho: un tigre adulto y serio. Hocico pesado y blanco, colmillos de sable que le llegan al mentón (uno partido y soldado con oro), nariz ancha de cuero, cejas negras gruesas y bajas
sobre dos ojos amarillos, patillas y barba en mechones, y la boca siempre cerrada. Sin pestañas ni delineado: no es tierno ni femenino.

En la frente le falta una raya. El contorno está hecho y vacío: es el lugar de la tuya. Se llena de oro una sola vez, cuando pierde (la pieza Falta).
Los ojos funcionan como en los demás personajes (Ojo, Globo, Pupila, Parpado, Bajo, Ceja y las piezas de estado).
"""
import math
import numpy as np
from tigre_formas import *
from blando import marco3

LADOS = (('D', 1), ('I', -1))
HC = V(0, 1.826, .090)                                          # centro de la cabeza (se modela cómoda y después se agranda)
def _p(x, y, z): return HC + V(x, y, z)
CAB = Masa(elip(_p(0, .006, -.036), (.222, .168, .204)), (elip(_p(0, .096, .030), (.146, .086, .130)), .060),
           *[(elip(_p(s*.124, .052, -.006), (.084, .080, .120)), .050) for _, s in LADOS],                      # sienes
           *[(elip(_p(s*.156, -.050, .060), (.094, .074, .100)), .050) for _, s in LADOS],                      # pómulos: es más ancho que alto
           *[(elip(_p(s*.146, -.142, .022), (.106, .088, .120)), .045) for _, s in LADOS],                      # quijada
           *[(elip(_p(s*.097, .070, .151), (.114, .039, .069), rz(s*.45)), .026) for _, s in LADOS],            # arcos de las cejas
           (cono(_p(0, .048, .142), _p(0, -.030, .262), .070, .057), .036),                                     # puente de la nariz, ancho y recto
           *[(elip(_p(s*.071, -.108, .228), (.095, .071, .092)), .015) for _, s in LADOS],                      # bigoteras: dos panes
           (elip(_p(0, -.046, .290), (.058, .034, .027)), .018), (elip(_p(0, -.206, .186), (.106, .066, .088)), .026))          # punta y mentón
def cara_(az, el, h=0.0): return CAB.desde(HC, az, el, h)
def angulos(c): q = np.asarray(c, float) - HC; r = np.linalg.norm(q); return math.degrees(math.atan2(q[0], q[2])), math.degrees(math.asin(q[1]/r))

# ------------------------------------------------------------------------------ la boca
AB = 40.0                                                       # hasta qué ángulo llega la comisura
_BO = ((0, -22.6), (4, -25.2), (9, -29.4), (14, -31.8), (20, -32.4), (28, -31.8), (AB, -31.2))          # comisuras caídas: no le hace gracia nada
def boca_el(a): q = min(abs(a), AB); return float(np.interp(q, [x for x, _ in _BO], [y for _, y in _BO])) + .5*max(-1, min(1, a/AB))*(q/AB)
def simetrico(L): return [-q for q in L[:0:-1]] + list(L)
def _zona_hocico(q):
    """Cuánto es hocico blanco (0 a 1) en un punto medido desde HC."""
    x, y, z = q; e = math.hypot(x/.166, (y + .118)/.092); f = lim_((1.10 - e)*5.0)*lim_((z - .140)/.030); m_ = lim_((1.08 - math.hypot(x/.120, (y + .204)/.074))*5)*lim_((z - .100)/.04); return max(f, m_)
def color_cara(c, n, u=0, v=0):
    q = np.asarray(c, float) - HC; az, el = angulos(c); aa = abs(az); b = pelo(c, n); r = ruido(np.asarray(c, float), 24.0, 5)*.22
    b = mz(b, NA1, .45*lim_((.050 - abs(q[0]))/.02)*lim_((q[1] + .02)/.03)*lim_((q[2] - .15)/.05))          # el lomo de la nariz, más claro
    k = lim_(1.22 - math.hypot((aa - 32)/15, (el + 14.5)/5.6))*lim_((q[2] - .04)/.05); k = max(k, lim_(1.20 - math.hypot((aa - 72)/15, (el + 34)/17)))          # media luna blanca bajo el ojo, y blanco donde nacen las patillas
    k = max(k, lim_(_zona_hocico(q)*1.15)); b = mz(b, crema(c, n), lim_(k*2.2 - .55 + (r - .11)*2.2*(0 < k < 1)))
    h = lim_(1.24 - math.hypot((aa - 31)/19, (el - 5)/12))*lim_((q[2] - .08)/.05); return mz(b, NA4, .62*h)          # la cuenca del ojo, en sombra
def cabeza(m):
    m.pieza('Cabeza', _p(0, -.140, -.065), m.nombre); L_ = [0, 3.6, 7.2, 10.8, 14.4, 18.5, 23, 28, 33, AB, 43, 48, 54, 60, 67, 75, 84, 94, 105, 117, 130, 144, 158, 170]; az = simetrico(L_) + [180]
    lo = lambda a: boca_el(a) if abs(a) <= AB else boca_el(math.copysign(AB, a)) - 44*suave((abs(a) - AB)/40); fr = (0, .035, .075, .12, .165, .21, .255, .30, .345, .39, .44, .49, .545, .61, .68, .76, .85, .94, 1.0); rn = np.random.default_rng(8); na, nf = len(az), len(fr)
    P = np.zeros((nf, na, 3))
    for i, f in enumerate(fr):
        for j, a in enumerate(az):
            q = 1.0 if 2 < i < nf - 2 and abs(a) > 2 and a != 180 else 0.0; da = (az[min(na - 1, j + 1)] - az[max(0, j - 1)])*.5; a2 = a + q*da*rn.uniform(-.26, .26); f2 = f + q*.045*rn.uniform(-.26, .26); P[i, j] = cara_(a2, lo(a2) + (89.4 - lo(a2))*f2)
    malla(m, P, color_cara, 'Pelo', cv=True, ref=HC, jit=.035)
    # paladar, labio de arriba y colmillos
    A_ = np.linspace(-AB, AB, 23); bo = np.array([cara_(a, boca_el(a), -.004) for a in A_]); ce = _p(0, -.066, .040); malla(m, np.array([bo*(1 - f) + (ce + V(0, .020*math.sin(math.pi*f), 0))*f for f in (0, .16, .45, .97)]), lambda c, n, u, v: mz(BO1, BO0, min(1, u*1.9)), 'Piel', ref=lambda c: -Y, jit=.03)
    B_ = np.linspace(-AB - 2, AB + 2, 13); malla(m, np.array([[cara_(a, boca_el(a) + 6 + (-72 - boca_el(a) - 6)*f, -.018 - .034*math.cos(math.radians(a*2.2))*math.sin(math.pi*f)) for a in B_] for f in (0, .2, .45, .7, 1.0)]), lambda c, n, u, v: mz(BO0, mz(BO0, BO1, .5), lim_(1 - u*2)), 'Piel', ref=HC, jit=.02)          # el fondo
    m.tubo([cara_(a, boca_el(a) + .5, .0012) for a in np.linspace(-AB - 2, AB + 2, 27)], [.0015] + [.0068]*25 + [.0015], NG3, 'Piel', n=6, jit=.02); m.tubo([cara_(0, e, .0008) for e in np.linspace(-23, -14.5, 6)], [.0054]*5 + [.0028], NG3, 'Piel', n=5, jit=.02)
    for l, s in LADOS: sable(m, s)
    for i, a in enumerate((-7.2, -3.6, 0, 3.6, 7.2)): p = cara_(a, boca_el(a) - .2, -.012); n = CAB.normal(cara_(a, -24)); la = uni(np.cross(Y, n)); m.caja(p - Y*.006, la, -Y, uni(np.cross(la, -Y)), (.0074, .0078, .0044), MF0, 'Marfil', b=.35, jit=.02)
    for l, s in LADOS:          # pintas de los bigotes y bigotes cortos
        m.act = 'Cabeza'
        for a, e in ((10.5, -18.0), (16, -20.0), (22, -18.4), (13, -24.4), (19.5, -25.6), (25.5, -22.8), (8, -27.2)): p = cara_(s*a, e); m.gema(p, CAB.normal(p), .0058, .0022, NG2, 'Piel', n=6, h2=.001)
        f = _punto_cara(s*15, -20)          # las líneas negras del hocico: por ahí salen los bigotes
        for P, w in (([(-.022, .016), (.018, .020), (.058, .012)], .0050), ([(-.030, -.006), (.016, .000), (.066, -.004)], .0056), ([(-.026, -.028), (.014, -.022), (.060, -.022)], .0050)): [mancha(m, f, C1, raya, 'Raya', .0030) for C1 in trazo([(s*x, y) for x, y in P], [w*.2, w, w*.1])]
        m.pieza('Bigotes' + l, cara_(s*17, -19), 'Cabeza')
        for a, e, dx, dy, L in ((15, -16.0, .92, .24, .200), (20, -18.6, .97, .02, .245), (19, -22.6, .95, -.20, .235), (24, -25.4, .88, -.42, .165)): p = cara_(s*a, e); d = uni(V(s*dx, dy, -.10)); m.tubo([p - d*.004, p + d*L*.30 + Y*.008, p + d*L*.62 + Y*.007, p + d*L - Y*.012], [.0040, .0034, .0025, .0008], BL0, 'Marfil', n=4, jit=0)
    nariz(m); mandibula(m); grunido(m); sonrisa(m); ojos(m); orejas(m); melena(m); m.act = 'Cabeza'; marcas(m)
def sable(m, s, L=.134):
    """Un colmillo de sable: nace bajo la bigotera y pasa el mentón. El izquierdo se le partió contra una rodilla y está soldado con oro."""
    p = cara_(s*16.0, boca_el(s*16.0) + 2.6, -.006); n = CAB.normal(cara_(s*16, -29)); d = uni(-Y + n*.34 + X*s*.10); sx = uni(np.cross(d, n)); nn = np.cross(sx, d); do = -n*.30 + V(-s*.05, 0, 0)
    c = lambda u: p + (d*u + do*u*u)*L; R_ = lambda u: float(np.interp(u, (0, .10, .30, .55, .78, .92, 1.0), (.0222, .0252, .0236, .0182, .0112, .0054, .0008)))
    m.loft([ovalo(c(u), sx, nn, R_(u)*.92, R_(u)*1.12, n=9, fase=.5) for u in (0, .10, .22, .36, .50, .64, .78, .90, 1.0)], lambda u, k, q, nq: mz(mz(MF0, BL0, .5), MF1, .8*lim_(1 - u*3.0))*(.86 + .16*lim_(.5 + float(nq[1]) + .6*float(nq[2]))), 'Marfil', (True, False), jit=.02)
    if s < 0:          # la grieta: oro que sube en zigzag y se abre en dos
        g = lambda u, a, h=.0016: c(u) + (sx*math.cos(math.radians(a))*.92 + nn*math.sin(math.radians(a))*1.12)*(R_(u) + h)
        for Q, r in (([(.52, 178), (.47, 150), (.53, 124), (.45, 98), (.50, 74), (.43, 46), (.47, 14)], .0030), ([(.45, 98), (.36, 104), (.31, 90), (.22, 98)], .0024), ([(.50, 74), (.58, 66), (.63, 78)], .0020)): m.tubo([g(u, a) for u, a in Q], [r*.5] + [r]*(len(Q) - 2) + [r*.4], ORO, 'Oro', n=6, jit=.02)
def nariz(m):
    c = _p(0, -.036, .322); m.pieza('Nariz', c, 'Cabeza'); K = [(-.073, .012), (-.054, .029), (-.018, .026), (.018, .026), (.054, .029), (.073, .012), (.056, -.018), (.022, -.041), (0, -.048), (-.022, -.041), (-.056, -.018)]
    q = lambda k, z: np.array([c + V(x*k, y*k - z*.10, z - .46*abs(x)**1.5*1.6) for x, y in K]); m.loft([q(.98, -.036), q(1.04, -.006), q(.97, .011), q(.66, .019), q(.05, .020)], lambda u, k, cc, n: mz(mz(NZ3, NZ2, lim_(.62 + .9*float(n[1]))), NZ1, lim_(float(n[1])*1.1 + .55*float(n[2]) - .05)), 'Nariz', (False, True), jit=.03)
    for s in (1, -1): m.gema(c + V(s*.0400, -.0100, .0085), uni(V(s*.52, -.32, 1)), .0190, .0024, BO0, 'Nariz', n=8, arriba=X, aplana=.70)
def grunido(m):
    """El labio levantado, un lado por pieza: asoman los dientes y se arruga la nariz. Está escondido y crece desde la comisura, como las otras piezas de estado."""
    alto = lambda a: 11.5*math.sin(math.pi*lim_((a - 6.5)/30.5)**.82)**.85
    for l, s in LADOS:
        m.pieza('Gruno' + l, cara_(s*21, boca_el(21) - .5), 'Cabeza', .002); A_ = np.linspace(7.5, 36.5, 14); q = lambda a, f, h, s=s: cara_(s*a, boca_el(a) - .8 + (alto(a) + .4)*f, h)
        malla(m, np.array([[q(a, f, h) for a in A_] for f, h in ((0, .0026), (.5, .0034), (1.0, .0026))]), lambda c, n, u, v: mz(BO0, RS3, .55*lim_((u - .55)/.3)), 'Piel', ref=HC, jit=.03)
        for a, w, k in ((21.2, .0098, .66), (25.4, .0090, .60), (29.2, .0080, .54), (32.6, .0068, .48)):          # los dientes de atrás del colmillo
            c0, c1 = q(a, .92, .0068), q(a, .92 - k, .0082); n = CAB.normal(q(a, .5, 0)); d = uni(c1 - c0); la = uni(np.cross(d, n)); L = np.linalg.norm(c1 - c0); m.mechon(c0, d, L, w, .0058, MF1, MF0, arriba=n, mat='Marfil', perfil=((0, .92), (.35, 1), (.72, .74), (1, .10)), jit=.02)
        c0 = q(15.4, .95, .0056); n = CAB.normal(q(15.4, .5, 0)); m.mechon(c0, uni(q(16.0, 0, .009) - c0), np.linalg.norm(q(16.0, 0, .009) - c0) + .018, .0226, .0170, MF1, MF0, arriba=n, mat='Marfil', perfil=((0, .75), (.30, 1), (1, .95)), jit=.02)          # la raíz del colmillo
        m.tubo([q(a, 1.0, .0060) for a in A_], [.0024] + [.0086]*12 + [.0024], lambda u, k, c, nn: mz(NG3, NG1, lim_(float(nn[1])*1.1 - .1)), 'Piel', n=7, jit=.03)          # el labio
        m.tubo([q(a, .90, .0050) for a in A_[1:-1]], [.0014] + [.0042]*10 + [.0014], RS3, 'Piel', n=5, jit=.02)          # la encía
        for a0, e0, a1, e1, r in ((5.0, 9.5, 16.5, 14.5, .0060), (6.0, 3.6, 18.0, 6.6, .0056), (8.0, -2.4, 19.0, -2.0, .0048)): m.tubo([cara_(s*mz(a0, a1, t), mz(e0, e1, t) + 1.3*math.sin(math.pi*t), .0014) for t in np.linspace(0, 1, 5)], [r*.25, r, r*1.1, r*.9, r*.2], NE5, 'Pelo', n=5, jit=.02)          # las arrugas
        for a0, e0, a1, e1, r in ((16.0, -8.8, 30.0, -12.0, .0048), (18.0, -4.6, 32.0, -6.8, .0042)): m.tubo([cara_(s*mz(a0, a1, t), mz(e0, e1, t) + 1.3*math.sin(math.pi*t), .0014) for t in np.linspace(0, 1, 5)], [r*.25, r, r*1.1, r*.9, r*.2], CN3, 'Pelo', n=5, jit=.02)
def mandibula(m):
    m.pieza('Mandibula', _p(0, -.076, .008), 'Cabeza'); az = simetrico([0, 3.6, 7.2, 10.8, 14.4, 18.5, 23, 28, 33, AB, 45, 55]); up = lambda a: boca_el(a) - .8 if abs(a) <= AB else boca_el(math.copysign(AB, a)) - 44*suave((abs(a) - AB)/40) + 3
    malla(m, np.array([[cara_(a, up(a) + (-87 - up(a))*f, -.0010 - .0075*lim_((abs(a) - AB)/8)) for a in az] for f in (0, .09, .19, .30, .43, .58, .78, 1.0)]), lambda c, n, u, v: color_cara(c, n), 'Pelo', ref=HC, jit=.035)
    m.tubo([cara_(a, boca_el(a) - 1.7, .0006) for a in np.linspace(-AB + 1, AB - 1, 21)], [.0015] + [.0058]*19 + [.0015], NG2, 'Piel', n=6, jit=.02)
    A_ = np.linspace(-AB + 1, AB - 1, 19); bo = np.array([cara_(a, boca_el(a) - 1.4, -.005) for a in A_]); ce = _p(0, -.112, .040); malla(m, np.array([bo*(1 - f) + (ce - V(0, .016*math.sin(math.pi*f), 0))*f for f in (0, .16, .45, .97)]), lambda c, n, u, v: mz(BO2, BO1, min(1, u*1.5)), 'Piel', ref=lambda c: Y, jit=.03)
    for s in (1, -1): p = cara_(s*9.6, boca_el(9.6) - 1.0, -.013); m.mechon(p, uni(Y + V(s*.10, 0, .10)), .054, .0130, .0110, MF1, MF0, arriba=Z, mat='Marfil', perfil=((0, .9), (.30, 1), (.68, .60), (1, 0)), jit=.02)
    for i, a in enumerate((-5.4, -1.8, 1.8, 5.4)): p = cara_(a, boca_el(a) - .8, -.014); m.caja(p + Y*.004, X, Y, Z, (.0060, .0066, .0042), MF0, 'Marfil', b=.35, jit=.02)
    # la barba: blanca, tupida, de cuatro vueltas; le llega al pecho
    for e, L0, w, dz, an in ((-74, .100, .034, .02, (-66, -46, 46, 66)), (-66, .134, .036, .10, (-58, -40, -22, -7, 7, 22, 40, 58)), (-55, .112, .034, .26, (-48, -30, -13, 0, 13, 30, 48))):
        for i, a in enumerate(an):
            p = cara_(a, e + .10*abs(a), -.014); n = CAB.normal(p); q = abs(a)/62; L = L0*(1 - .22*q)*m.az.uniform(.93, 1.07); os_ = lim_(1.35 - abs(a)/26)          # al medio, tostada: así los sables se leen encima
            penacho(m, p, uni(V(-p[0]*2.2*(1 - q) + a*.0085*q, -1, dz*(1 - q*.4)) + n*.10), L, w*(1 - .10*q), .0165, mz(BL2, mz(BL3, NA3, .30), .85*os_), mz(BL0 if i % 2 else BL1, mz(BL2, NA1, .22), .80*os_), uni(n + Z*.5), dobla=V(-p[0]*.9, 0, -.20))
    m.pieza('Lengua', _p(0, -.110, .070), 'Mandibula'); q = lambda z, w, h, y: ovalo(_p(0, y, z), X, Y, w, h, h*.7, n=11, fase=.5, p=2.4); m.loft([q(z, w, h, y) for z, w, h, y in ((.060, .026, .008, -.120), (.100, .042, .012, -.124), (.150, .045, .012, -.130), (.195, .039, .011, -.136), (.224, .023, .008, -.140), (.234, .007, .003, -.141))], lambda u, k, c, n: mz(LE1, LE0, lim_(.2 + abs(c[0])/.018)) if n[1] > .3 else LE1, 'Nariz', jit=.03)

# ------------------------------------------------------------------------------ ojos
RO = .0640; EC = {l: _p(s*.1030, .012, .1500) for l, s in LADOS}
def sonrisa(m):
    """La sonrisa: solo le sale cuando alguien, por fin, le pega bien. La boca se abre hacia los lados hasta media mejilla, con todos los dientes a la vista. Un lado por pieza, escondida."""
    for l, s in LADOS:
        m.pieza('Sonrisa' + l, cara_(s*24, boca_el(24) - .5), 'Cabeza', .002); A_ = np.linspace(4.0, 57.0, 20); u_ = lambda a: (a - 4.0)/53.0; sube_ = lambda a: 15.0*max(0.0, (u_(a) - .30)/.70)**1.55
        ab = lambda a: boca_el(min(a, 30)) - 1.6 + sube_(a) - 1.8*math.sin(math.pi*min(1, u_(a)*1.05)); al = lambda a: 11.8*max(0.0, math.sin(math.pi*min(1.0, (u_(a)*.93 + .07))))**.70; q = lambda a, f, h, s=s: cara_(s*a, ab(a) + al(a)*f, h)
        malla(m, np.array([[q(a, f, h) for a in A_] for f, h in ((0, .0030), (.35, .0044), (.7, .0044), (1.0, .0030))]), lambda c, n, u, v: mz(BO0, BO1, .35*lim_((u - .4)/.4)), 'Piel', ref=HC, jit=.02)
        for a, w, k in ((8.0, .0072, .50), (21.0, .0092, .60), (24.6, .0092, .62), (28.4, .0094, .62), (32.3, .0092, .60), (36.0, .0086, .58), (40.0, .0078, .56), (43.8, .0068, .54), (47.2, .0056, .50)):          # dientes de arriba
            c0, c1 = q(a, .97, .0070), q(a + .4, .97 - k, .0086); n = CAB.normal(q(a, .5, 0)); d = uni(c1 - c0); L = np.linalg.norm(c1 - c0); m.mechon(c0, d, L, w, .0058, MF1, MF0, arriba=n, mat='Marfil', perfil=((0, .92), (.35, 1), (.72, .72), (1, .10)), jit=.02)
        for a, w, k in ((20.0, .0070, .34), (23.0, .0076, .36), (26.6, .0082, .36), (30.4, .0080, .36), (34.0, .0076, .36), (38.0, .0068, .36), (42.0, .0060, .34)):          # y de abajo, metidos entre los otros
            c0, c1 = q(a, .03, .0062), q(a, .03 + k, .0076); n = CAB.normal(q(a, .5, 0)); d = uni(c1 - c0); L = np.linalg.norm(c1 - c0); m.mechon(c0, d, L, w, .0052, MF1, MF0, arriba=n, mat='Marfil', perfil=((0, .92), (.35, 1), (.72, .70), (1, .10)), jit=.02)
        c0 = q(15.4, .98, .0060); n = CAB.normal(q(15.4, .5, 0)); p1 = q(16.0, -.10, .010); m.mechon(c0, uni(p1 - c0), np.linalg.norm(p1 - c0) + .018, .0230, .0174, MF1, MF0, arriba=n, mat='Marfil', perfil=((0, .75), (.30, 1), (1, .95)), jit=.02)
        for f, r in ((1.0, .0084), (0.0, .0072)): m.tubo([q(a, f, .0062) for a in A_], [.0024] + [r]*18 + [.0020], lambda u, k, c, nn: mz(NG3, NG1, lim_(float(nn[1])*1.1 - .1)), 'Piel', n=7, jit=.03)          # los labios
        m.tubo([q(a, .90, .0052) for a in A_[1:-1]], [.0014] + [.0042]*16 + [.0014], RS3, 'Piel', n=5, jit=.02)          # la encía
        for da, de, r in ((3.2, 1.0, .0064), (8.4, 2.0, .0050)): P = [cara_(s*(57 + da + 3.4*math.sin(math.pi*t)), ab(57) - 11 + 22*t + de, .0016) for t in np.linspace(0, 1, 7)]; m.tubo(P, [r*.2, r*.8, r, r*1.1, r, r*.8, r*.2], NE5, 'Pelo', n=5, jit=.02)          # el pliegue de la mejilla
        for a0, e0, a1, e1, r in ((22.0, 3.0, 44.0, 8.0, .0056), (26.0, -2.0, 50.0, 3.0, .0050)): m.tubo([cara_(s*mz(a0, a1, t), mz(e0, e1, t) - 2.4*math.sin(math.pi*t), .0014) for t in np.linspace(0, 1, 6)], [r*.25, r*.9, r, r*1.1, r*.9, r*.2], CN3, 'Pelo', n=5, jit=.02)          # y la mejilla que sube
def ojos(m):
    capa = lambda c, r, f0, f1, nf, l0=-86, l1=86, nl=17: np.array([[c + r*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for b in np.radians(np.linspace(l0, l1, nl))] for a in np.radians(np.linspace(f0, f1, nf))])
    anillos = lambda c, r, an, n=36: np.array([[c + r*V(math.sin(math.radians(a))*math.cos(g), math.sin(math.radians(a))*math.sin(g), math.cos(math.radians(a))) for g in (TAU*(k + .5)/n for k in range(n))] for a in an]); ke = RO/.080
    for l, s in LADOS:
        c = EC[l]; m.pieza('Ojo' + l, c, 'Cabeza'); m.pieza('Globo' + l, c, 'Ojo' + l); P = anillos(c, RO, (.4, 9, 16, 23, 30, 36, 40, 44, 54, 66, 80, 96, 112)); cols = (ES0, ES0, ES1, ES1, ES2, ES3, ES4)
        def iris(q, i): return lambda p, nn, u, v: mz(mz(q, ES0, .45*lim_((c[1] - p[1])/.032)), ES3, .34*(int(v*36) % 2 == 0)*(i in (2, 3, 4))*lim_(1 + (p[1] - c[1])/.04)) if i < 6 else q
        for i in range(12): malla(m, P[i:i + 2], iris(cols[i], i) if i < 7 else (lambda p, nn, u, v: mz(ESCL, ESCL2, lim_((p[1] - c[1])/.040))), ('IrisB' if i < 3 else 'Iris') if i < 7 else 'Ojo', cv=True, ref=c, jit=.03 if i < 6 else .01)
        Q = lambda x, y, h=0.0, c=c: c + (RO + h)*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y)))
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); f = lambda k, h: np.array([Q(15.4*k*math.cos(g), 16.4*k*math.sin(g), h) for g in (TAU*(j + .5)/20 for j in range(20))]); m.loft([f(1.0, -.001), f(1.0, .0022), f(.55, .0028), f(.05, .0030)], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-14, 14, 5.4), (12, -13, 2.6)): f = lambda k, h: np.array([Q(x + a*k*math.cos(t), y + a*k*math.sin(t), h) for t in (TAU*(j + .5)/8 for j in range(8))]); m.loft([f(1, .0034), f(1, .0050), f(.5, .0056)], BLANCO, 'Brillo', jit=0, jit_p=0)
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + (.0100 if sg > 0 else .0076); malla(m, capa(c, r, 0, sg*150, 13), lambda p, nn, u, v, sg=sg: NA4 if u < .08 else (mz(NA4, NA3, lim_(u*2.6 - .1)) if u < .40 else pelo(p, nn)) if sg > 0 else NA4 if u < .08 else mz(mz(BL3, BL2, .6), crema(p, nn), lim_(u*3.2)), 'Pelo', ref=c, jit=.03); malla(m, capa(c, r - .004, 0, sg*40, 3), NA4, 'Pelo', ref=c, dentro=True)
            bs = np.radians(np.linspace(-80, 80, 19)); m.tubo([c + (r + .0006)*V(math.sin(q), 0, math.cos(q)) for q in bs], [.0015, .0035] + [(.0100 if sg > 0 else .0036)]*15 + [.0035, .0015], NG2 if sg > 0 else NA4, 'Piel', n=7, jit=.0)
        fr = Q(0, 0); sup = lambda x, y, h=.021*ke, Q=Q: Q(x, y, h)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -13 + 27*math.cos(math.radians(x*2.05))) for x in np.linspace(-41, 41, 11)], [.003] + [.0078]*9 + [.003], NEGRO, 'Pelo', n=5, jit=0)
        m.pieza('Paz' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, 2 - 15*math.cos(math.radians(x*2.05))) for x in np.linspace(-41, 41, 11)], [.003] + [.0088]*9 + [.003], NEGRO, 'Pelo', n=5, jit=0)
        m.pieza('Aprieta' + l, fr, 'Ojo' + l, .002); m.tubo([sup(-s*31, 19, .029*ke), sup(s*23, 0, .033*ke), sup(-s*31, -19, .029*ke)], [.004, .0088, .004], NEGRO, 'Pelo', n=5, jit=0)          # > <
        tapa = lambda: m.loft([np.array([sup(39*math.cos(t), 39*math.sin(t), h*ke) for t in (TAU*(j + .5)/20 for j in range(20))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0)
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); tapa(); [m.tubo([sup(-27*k, -27), sup(0, 0, .025*ke), sup(27*k, 27)], [.007, .008, .007], NEGRO, 'Pelo', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); tapa(); m.tubo([sup((4 + k)*math.cos(k*.52), (4 + k)*math.sin(k*.52), .017*ke) for k in range(32)], [.0044]*31 + [.002], ES3, 'Pelo', n=4, jit=0)
        ceja(m, l, s, c)
def ceja(m, l, s, c):
    """La ceja: una teja blanca y pesada que cae hacia la nariz, con tres vueltas de mechones hacia afuera."""
    r = RO + .024; e = lambda b: math.radians(37.5 + 21*((b + 40)/95) - 3*((b - 12)/42)**2); arco = lambda b, k=0.0: c + (r + k)*V(math.sin(math.radians(s*b)), math.cos(math.radians(b))*math.sin(e(b)), math.cos(math.radians(b))*math.cos(e(b)))
    m.pieza('Ceja' + l, c + r*V(0, math.sin(math.radians(43)), math.cos(math.radians(43))), 'Ojo' + l); an = lambda b: float(np.interp(b, (-60, -46, -20, 14, 40, 68), (.0092, .0225, .0300, .0275, .0210, .0060))); al = lambda b: float(np.interp(b, (-60, -40, 0, 40, 68), (.0080, .0200, .0215, .0165, .0055))); B_ = np.linspace(-60, 68, 13); S0 = []
    for b in B_: p = arco(b); o = uni(p - c); d = uni(arco(b + 2) - arco(b - 2)); la = uni(np.cross(o, d)); la = la if la[1] > 0 else -la; w, h = an(b), al(b); S0.append(np.array([p - la*w*1.0 - o*h*.4, p - la*w*.85 + o*h*.55, p - la*w*.10 + o*h, p + la*w*.80 + o*h*.55, p + la*w*1.05 - o*h*.3, p - o*h*.8]))
    m.loft(S0, lambda u, k, q, nn: raya(q, nn) if k in (0, 1, 5) or .56 < u < .66 else mz(BL3, BL0, lim_(.24 + .9*float(nn[1]) + .25*float(nn[2]))), 'Pelo', jit=.05)
    for i, b in enumerate((-30, -10, 10, 28, 45, 60)):          # una sola fila de mechones, peinados hacia atrás por la lluvia
        o = uni(arco(b) - c); d = uni(V(s*(.80 + .45*lim_((b + 40)/80)), .42 - .30*lim_(b/60), -.34) + o*.06); L = .050*(.84 + .70*lim_((b + 30)/90))*m.az.uniform(.92, 1.08); penacho(m, arco(b, .004) + Y*.008, d, L, .0180, .0100, *((BL2, BL0) if i not in (3, 5) else (NG3, NG1)), o, dobla=V(s*.05, -.02, -.12))

# ------------------------------------------------------------------------------ orejas, patillas, melena y rayas
OB = {l: (cara_(s*57, 43), uni(V(s*.86, 1, -.34))) for l, s in LADOS}; LO = .106
def orejas(m):
    """Redondas y gruesas: naranjas por el borde, blancas y peludas adentro; por atrás negras con la mancha blanca de los tigres."""
    for l, s in LADOS:
        b, d = OB[l]; f = uni(V(s*.34, .02, 1) - d*np.dot(V(s*.34, .02, 1), d)); w = np.cross(d, f); W_ = lambda t: float(np.interp(t, (-.14, .04, .22, .45, .66, .82, .93, 1.0), (.052, .066, .076, .077, .067, .049, .029, .009))); c = lambda t: b + d*LO*t - f*.018*math.sin(math.pi*lim_(t)*.9)
        for i, (t0, t1) in enumerate(((-.14, .46), (.42, 1.0))):
            m.pieza(f'Oreja{l}{i}', c(max(0.0, t0)), 'Cabeza' if i == 0 else f'Oreja{l}0'); T = np.linspace(t0, t1, 7); X_ = (-1, -.80, -.45, 0, .45, .80, 1)
            k = lambda t, x, c=c, w=w, f=f, s=s: c(t) + w*(W_(t) - (.040*max(0.0, 1 - abs(t - .70)/.15) + .014*max(0.0, 1 - abs(t - .40)/.07))*(s > 0)*(x*s > .3))*x - f*.024*(1 - x*x)*(W_(t)/.08)          # a la derecha le falta un pedazo
            P = np.array([[k(t, x) for x in X_] for t in T]); N = np.array([[uni(f - w*x*-.55 + d*.10) for x in X_] for t in T])
            def atras(c_, n, u, v, t0=t0, t1=t1): t = t0 + (t1 - t0)*u; e = math.hypot((v - .5)/.24, (t - .50)/.20); return crema(c_, n)*.92 if e < 1 else raya(c_, n)
            pano(m, P - N*.010, N, .020, lambda c_, n, u, v: mz(NG3, BL3, .55*lim_(.45 + .6*float(n[1]))) if abs(v - .5) < .40 else NA3, 'Pelo', dorso=atras, borde=NA3, jit=.03)
            orla = lambda Q: m.tubo(Q, [.0150]*len(Q), PELO, 'Pelo', n=7, jit=.03)
            for t, x_ in (((.10, -1), (.30, -1), (.10, 1), (.30, 1)) if i == 0 else ((.52, -1), (.74, -1), (.90, -.8), (.98, 0), (.90, .8), (.74, 1), (.52, 1))): o = uni(w*x_*(.9 if t < .8 else .55) + d*(.45 if t < .8 else 1.0)); penacho(m, k(t, x_) - o*.006, o, m.az.uniform(.018, .026), .0190, .0100, NG3, NG1 if t > .4 else NA2, f, dobla=-f*.20)
            if i == 0: [orla([k(t, x_) for t in T]) for x_ in (-1, 1)]
            else: orla([k(t, -1) for t in T[:-1]] + [(k(T[-1], -1) + k(T[-1], 1))/2 + d*.004] + [k(t, 1) for t in T[:-1][::-1]])
            if i == 0:
                for j in range(4):          # el pelo blanco de adentro
                    for x_ in (-.74, -.30, .30, .74): penacho(m, k(-.06 + .09*j, x_) + f*.004, uni(d*.95 - w*x_*.42 + f*.24), (.072 - .010*j)*(1 if abs(x_) > .5 else .74), .0130, .0070, BL3, BL2 if (j + (x_ > 0)) % 2 else BL1, f, dobla=-w*x_*.22)
def melena(m):
    """Las patillas blancas le enmarcan la cara; detrás, dos vueltas de mechones naranjos y negros, y escamas grandes en la nuca."""
    m.act = 'Cabeza'; az = m.az; N_ = (NG3, NG1); O_ = (NA4, NA1); D_ = (NA3, NA0); T_ = (NA4, NA2); B_ = (BL3, BL0); C_a = (BL3, BL1)
    # vuelta: (azimut de la raíz, alturas, largo, medio ancho, grueso, hacia atrás, colores de arriba abajo)
    for v, (a0, E_, L, w, g, za, cs) in enumerate(((69, (8, -4, -16, -28, -40, -53), .122, .0285, .0170, -.60, (O_, B_, N_, C_a, N_, C_a)),
                                                   (83, (30, 17, 4, -9, -22, -35, -48, -62), .172, .0335, .0200, -.40, (N_, D_, N_, O_, C_a, N_, B_, N_)),
                                                   (99, (42, 29, 15, 1, -13, -27, -41, -55, -67), .212, .0375, .0215, -.18, (O_, N_, T_, N_, O_, N_, T_, O_, N_)))):
        for l, s in LADOS:
            for i, e in enumerate(E_):
                a = a0 - (13 if v == 0 else 15)*lim_((-e - 22)/40)**1.3 + az.uniform(-1.5, 1.5); p = cara_(s*a, e, -.012); n = CAB.normal(p); q = p - HC; fi = math.atan2(q[1] + .010 + .05*lim_(-e/50), abs(q[0])); fi = fi - .34 - .12*(e < -20)
                d = uni(V(s*math.cos(fi), math.sin(fi), za) + n*.10); k = L*az.uniform(.92, 1.10)*float(np.interp(e, (-60, -30, -10, 8, 24, 38), (1.12, 1.18, 1.05, .70, .46, .36))); r_, t_ = cs[i]
                penacho(m, p, d, k, w*az.uniform(.92, 1.08), g, r_, t_, uni(n + Z*(.9 - .3*v)), dobla=V(s*.02, -.15, -.08))
                if v == 0 and i in (1, 3, 5): p2 = cara_(s*(a - 6), e - 6, -.010); penacho(m, p2, uni(d + V(-s*.06, -.10, .10)), k*.66, w*.60, g*.8, BL3, BL0, uni(n + Z), dobla=V(s*.02, -.15, -.05))
    for fila in range(7):          # la nuca: escamas grandes hacia abajo, con las rayas que siguen de lado a lado
        for i in range(9):
            a = 180 + (i - 4 + .5*(fila % 2))*18.5; e = 58 - 17*fila
            if e < -50 and abs(a - 180) > 64: continue
            p = cara_(a, e, -.010); n = CAB.normal(p); t = uni(np.cross(np.cross(n, V(0, -1, -.35)), n)); r_, t_ = N_ if (2*fila + abs(2*i - 8 + (fila % 2))) % 8 < 2 else (O_, T_, D_)[(i + 2*fila) % 3]; penacho(m, p, uni(t + n*.20), .100*az.uniform(.88, 1.15), .0420, .0140, r_, t_, n, dobla=-n*.10)
    for i in range(7):          # el copete: corto y grueso, entre las orejas
        u = i/6; el = 66 + 92*u; a, e = (0, el) if el <= 90 else (180, 180 - el); p = cara_(a, e, -.016); n = CAB.normal(p); t = uni(np.cross(X, n)); t = t if t[2] < 0 or (el > 110 and t[1] < 0) else -t; k = float(np.interp(u, (0, .2, .5, .8, 1), (.070, .092, .100, .096, .082)))
        for x in ((0,) if i % 2 else (-1, 1)): r_, t_ = (D_, N_, O_)[i % 3]; penacho(m, p + X*x*.022, uni(n*.72 + t*(.80 + .25*u) + X*x*.26), k*az.uniform(.92, 1.08), .0340, .0200, r_, t_, uni(n - t*.4), dobla=t*.20)
def _punto_cara(a0, e0):
    k = math.cos(math.radians(e0)); return lambda x, y, h=0.0: cara_(a0 + math.degrees(x/.225)/max(.35, k), e0 + math.degrees(y/.225), h)
HUECO = [(0, .066), (.0140, .026), (.0190, -.012), (.0130, -.052), (0, -.100), (-.0130, -.052), (-.0190, -.012), (-.0140, .026)]          # la raya que falta: una pupila parada, vacía. Es la misma forma del rayo que hay en el ojo de la tormenta
def rayas_cara():
    """[(f, pedazos)] de las rayas de la cara, en metros sobre la piel."""
    R = []
    for l, s in LADOS:
        e = lambda P: [(s*x, y) for x, y in P]; f = _punto_cara(0, 34)
        R += [(f, trazo(e(P), [w*.75, w, w*.9, w*.06])) for P, w in (([(.038, .040), (.066, .056), (.098, .082), (.124, .112)], .0135), ([(.040, -.006), (.068, .006), (.100, .028), (.136, .050)], .0140), ([(.036, -.050), (.054, -.044), (.078, -.030), (.098, -.012)], .0110))]          # tres barras por lado: le falta la que las une
        f = _punto_cara(s*62, 24); R += [(f, raya_tigre(e(P), w, sem=640 + i + (s > 0))) for i, (P, w) in enumerate((([(.056, .050), (.004, .034), (-.050, .048)], .0155), ([(.062, .004), (.012, -.012), (-.042, .002)], .0155)))]
        f = _punto_cara(s*59, -14)          # mejillas: entran desde la patilla hacia la nariz
        R += [(f, raya_tigre(e(P), w, sem=660 + i + (s > 0))) for i, (P, w) in enumerate((([(.062, .062), (.000, .040), (-.066, .050)], .0170), ([(.068, .008), (.004, -.014), (-.060, -.006)], .0175), ([(.058, -.052), (.004, -.072), (-.046, -.060)], .0155)))]
    return R
def marcas(m, luz=False):
    for f, D in rayas_cara():
        for P in D:
            if luz: tinta(m, f, P, True)
            else: mancha(m, f, P, raya, 'Raya', .0042)
    f = _punto_cara(0, 33); n = len(HUECO)          # el contorno de la que falta
    if not luz: m.act = 'Cabeza'; m.tubo([f(x, y, .0022) for x, y in HUECO] + [f(*HUECO[0], .0022)], [.0052]*(n + 1), NG3, 'Raya', n=6, jit=.02)
    else: m.pieza('Falta', f(0, 0, 0), 'Cabeza', .002); tinta(m, f, HUECO, True, centro=(0, -.015)); m.act = 'LuzCara'          # llena de oro: solo se ve cuando él mismo se la pinta, al morir
