"""La cabeza de Nin: un gato grande y viejo en peleas. Cráneo ancho, quijada cuadrada, hocico pesado y canoso, cejas de plata que caen sobre dos ojos ámbar, melena corta de mechones
gruesos y una cresta que le baja de la frente a la nuca.

Los ojos funcionan como en los demás personajes (Ojo, Globo, Pupila, Parpado, Bajo, Ceja y las piezas de estado), pero la pupila se estira por separado a lo ancho y a lo alto:
casi siempre es una raya. Cicatrices: la ceja izquierda partida, dos zarpazos en el puente de la nariz, tres en el pómulo, la oreja mordida y un colmillo quebrado.
"""
import math
import numpy as np
from pantera_formas import *
from blando import marco3

LADOS = (('D', 1), ('I', -1))
HC = V(0, 1.780, .055)                                          # centro de la cabeza (se modela cómoda y después se agranda)
def _p(x, y, z): return HC + V(x, y, z)
CAB = Masa(elip(_p(0, .004, -.036), (.196, .156, .198)),
           *[(elip(_p(s*.116, .056, -.006), (.082, .080, .118)), .050) for _, s in LADOS],                      # sienes: ahí se agarra la mandíbula
           *[(elip(_p(s*.130, -.044, .056), (.086, .066, .094)), .050) for _, s in LADOS],                      # pómulos
           *[(elip(_p(s*.122, -.132, .020), (.092, .080, .114)), .045) for _, s in LADOS],                      # quijada cuadrada
           *[(elip(_p(s*.092, .072, .146), (.102, .034, .062), rz(s*.36)), .030) for _, s in LADOS],            # arcos de las cejas: caen hacia la nariz
           (cono(_p(0, .054, .142), _p(0, -.028, .258), .072, .056), .038),                                     # puente de la nariz, ancho
           *[(elip(_p(s*.063, -.100, .222), (.082, .062, .084)), .016) for _, s in LADOS],                      # bigoteras
           (elip(_p(0, -.046, .280), (.052, .032, .026)), .018), (elip(_p(0, -.192, .186), (.086, .056, .078)), .026))          # punta y mentón
def cara_(az, el, h=0.0): return CAB.desde(HC, az, el, h)
def angulos(c): q = np.asarray(c, float) - HC; r = np.linalg.norm(q); return math.degrees(math.atan2(q[0], q[2])), math.degrees(math.asin(q[1]/r))

# ------------------------------------------------------------------------------ la boca
AB = 38.0                                                       # hasta qué ángulo llega la comisura
_BO = ((0, -21.6), (4, -23.8), (9, -27.8), (14, -30.0), (20, -30.6), (28, -29.6), (AB, -28.6))          # comisuras caídas: no sonríe
def boca_el(a): q = min(abs(a), AB); return float(np.interp(q, [x for x, _ in _BO], [y for _, y in _BO])) + .7*max(-1, min(1, a/AB))*(q/AB)
def simetrico(L): return [-q for q in L[:0:-1]] + list(L)
def _zona_hocico(q):
    """Cuánto es hocico canoso (0 a 1) en un punto medido desde HC."""
    x, y, z = q; e = math.hypot(x/.136, (y + .112)/.090); f = lim_((1.10 - e)*5.0)*lim_((z - .150)/.030); m_ = lim_((1.08 - math.hypot(x/.100, (y + .196)/.070))*5)*lim_((z - .110)/.04); return max(f, m_)
def color_cara(c, n, u=0, v=0):
    q = np.asarray(c, float) - HC; az, el = angulos(c); b = pelo(c, n); r = ruido(np.asarray(c, float), 26.0, 5)*.18
    b = mz(b, NE4, .55*lim_((.036 - abs(q[0]))/.02)*lim_((q[1] - .0)/.03)*lim_((q[2] - .15)/.05))          # el lomo de la nariz, más oscuro
    p = lim_(1.25 - math.hypot((abs(az) - 45)/16, (el + 13)/11))*lim_((q[2] - .02)/.05); b = mz(b, NE1, .55*lim_(p*1.6 + r))          # el pómulo, más claro
    b = mz(b, hocico(c, n), lim_(_zona_hocico(q)*1.15 + (r - .09)*(0 < _zona_hocico(q) < 1)))
    h = lim_(1.28 - math.hypot((abs(az) - 30)/18, (el - 5)/13))*lim_((q[2] - .08)/.05); return mz(b, NE5, .80*h)          # la cuenca del ojo, en sombra
def cicatriz(m, P, r=.0046, col=None):
    """Una marca vieja: cordón de piel clara, hundido en las puntas."""
    n = len(P); m.tubo([cara_(a, e, .0010) for a, e in P], [r*(.25 + .75*math.sin(math.pi*(i + .3)/(n - .4))) for i in range(n)], col if col is not None else liso(CI0, CI1), 'Piel', n=5, jit=.03)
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
    m.tubo([cara_(a, boca_el(a) + .5, .0012) for a in np.linspace(-AB - 2, AB + 2, 27)], [.0015] + [.0062]*25 + [.0015], NE5, 'Piel', n=6, jit=.02); m.tubo([cara_(0, e, .0008) for e in np.linspace(-21, -13.5, 6)], [.0050]*5 + [.0026], NE5, 'Piel', n=5, jit=.02)
    p = cara_(13.4, boca_el(13.4) + 1.4, -.004); n = CAB.normal(cara_(13, -27)); m.mechon(p, uni(-Y + n*.15 + X*.05), .086, .0165, .0140, MF1, MF0, arriba=n, dobla=-n*.16, mat='Marfil', perfil=((0, .9), (.25, 1), (.62, .66), (.88, .26), (1, 0)), jit=.02)
    p = cara_(-13.4, boca_el(13.4) + 1.4, -.004); n = CAB.normal(cara_(-13, -27)); d = uni(-Y + n*.15 - X*.05); sx = uni(np.cross(d, n)); q = lambda t, r, k=0.0: ovalo(p + d*t, sx, np.cross(sx, d), r, r*.86, n=8) + np.array([d*k*(1 if i % 3 == 0 else -.5) for i in range(8)]); m.loft([q(-.004, .0150), q(.014, .0162), q(.032, .0140), q(.043, .0120, .0055)], lambda u, k, c, nn: mz(MF1, MF0, u) if u < .95 else MF1, 'Marfil', (False, True), jit=.03)          # el quebrado
    for i, a in enumerate((-7.2, -3.6, 0, 3.6, 7.2)): p = cara_(a, boca_el(a) - .2, -.012); n = CAB.normal(cara_(a, -24)); la = uni(np.cross(Y, n)); m.caja(p - Y*.006, la, -Y, uni(np.cross(la, -Y)), (.0074, .0078, .0044), MF0, 'Marfil', b=.35, jit=.02)
    for l, s in LADOS:          # pintas de los bigotes y bigotes cortos
        m.act = 'Cabeza'
        for a, e in ((9.5, -16.5), (14.5, -19), (20, -17), (12, -22.4), (18, -23.6), (23.5, -21)): p = cara_(s*a, e); m.gema(p, CAB.normal(p), .0056, .0022, NE5, 'Piel', n=6, h2=.001)
        m.pieza('Bigotes' + l, cara_(s*17, -19), 'Cabeza')
        for a, e, dx, dy, L in ((14, -15.0, .92, .20, .150), (18.5, -17.4, .97, -.02, .175), (17, -21.0, .94, -.24, .160), (21.5, -23.6, .86, -.46, .110)): p = cara_(s*a, e); d = uni(V(s*dx, dy, -.10)); m.tubo([p - d*.004, p + d*L*.30 + Y*.008, p + d*L*.62 + Y*.007, p + d*L - Y*.012], [.0034, .0029, .0021, .0007], CN0, 'Marfil', n=4, jit=0)
    # lo que le dejaron
    cicatriz(m, [(-19, 9.0), (-11, 6.6), (-3, 3.4), (5, .6), (13, -2.6), (19, -6.0)], .0062); cicatriz(m, [(-14, 2.6), (-6, -.4), (2, -3.0), (9, -5.6), (14, -8.6)], .0050)
    for k in range(3): cicatriz(m, [(45 + 7*k + 2.4*i, -5 - 1.5*k - 4.6*i) for i in range(5)], .0052 - .0006*k)
    cicatriz(m, [(-34.5, -12.0), (-35.5, -16.5), (-35.0, -21.0), (-37, -25.5)], .0052)
    nariz(m); mandibula(m); grunido(m); sonrisa(m); ojos(m); orejas(m); melena(m); marcas(m)
def nariz(m):
    c = _p(0, -.036, .307); m.pieza('Nariz', c, 'Cabeza'); K = [(-.052, .014), (-.034, .0265), (-.010, .021), (.010, .021), (.034, .0265), (.052, .014), (.039, -.009), (.015, -.032), (0, -.037), (-.015, -.032), (-.039, -.009)]
    q = lambda k, z: np.array([c + V(x*k, y*k - z*.10, z - .55*abs(x)**1.5*1.6) for x, y in K]); m.loft([q(.98, -.036), q(1.04, -.006), q(.97, .011), q(.66, .019), q(.05, .020)], lambda u, k, cc, n: mz(RS3, RS2, lim_(.45 + .9*float(n[1]))) if n[1] < .35 else mz(RS2, RS1, lim_(float(n[1])*1.3 - .35)), 'Nariz', (False, True), jit=.03)
    for s in (1, -1): m.gema(c + V(s*.0250, -.0070, .0080), uni(V(s*.55, -.30, 1)), .0128, .0024, BO0, 'Nariz', n=7, arriba=X, aplana=.72)
def grunido(m):
    """El labio levantado, un lado por pieza: asoman los dientes y se arruga la nariz. Está escondido y crece desde la comisura, como las otras piezas de estado."""
    alto = lambda a: 11.5*math.sin(math.pi*lim_((a - 6.5)/30.5)**.82)**.85
    for l, s in LADOS:
        m.pieza('Gruno' + l, cara_(s*21, boca_el(21) - .5), 'Cabeza', .002); A_ = np.linspace(7.5, 36.5, 14); q = lambda a, f, h, s=s: cara_(s*a, boca_el(a) - .8 + (alto(a) + .4)*f, h)
        malla(m, np.array([[q(a, f, h) for a in A_] for f, h in ((0, .0026), (.5, .0034), (1.0, .0026))]), lambda c, n, u, v: mz(BO0, RS3, .55*lim_((u - .55)/.3)), 'Piel', ref=HC, jit=.03)
        for a, w, k in ((18.0, .0094, .66), (22.0, .0086, .60), (25.6, .0078, .54), (28.8, .0066, .48)):          # los dientes de atrás del colmillo
            c0, c1 = q(a, .92, .0068), q(a, .92 - k, .0082); n = CAB.normal(q(a, .5, 0)); d = uni(c1 - c0); la = uni(np.cross(d, n)); L = np.linalg.norm(c1 - c0); m.mechon(c0, d, L, w, .0058, MF1, MF0, arriba=n, mat='Marfil', perfil=((0, .92), (.35, 1), (.72, .74), (1, .10)), jit=.02)
        c0 = q(12.9, .95, .0056); n = CAB.normal(q(12.9, .5, 0)); m.mechon(c0, uni(q(13.4, 0, .009) - c0), np.linalg.norm(q(13.4, 0, .009) - c0) + .014, .0172, .0132, MF1, MF0, arriba=n, mat='Marfil', perfil=((0, .75), (.30, 1), (1, .95)), jit=.02)          # la raíz del colmillo
        m.tubo([q(a, 1.0, .0060) for a in A_], [.0024] + [.0086]*12 + [.0024], lambda u, k, c, nn: mz(NE5, NE3, lim_(float(nn[1])*1.1 - .1)), 'Piel', n=7, jit=.03)          # el labio
        m.tubo([q(a, .90, .0050) for a in A_[1:-1]], [.0014] + [.0042]*10 + [.0014], RS3, 'Piel', n=5, jit=.02)          # la encía
        for a0, e0, a1, e1, r in ((5.0, 9.5, 16.5, 14.5, .0060), (6.0, 3.6, 18.0, 6.6, .0056), (8.0, -2.4, 19.0, -2.0, .0048)): m.tubo([cara_(s*mz(a0, a1, t), mz(e0, e1, t) + 1.3*math.sin(math.pi*t), .0014) for t in np.linspace(0, 1, 5)], [r*.25, r, r*1.1, r*.9, r*.2], NE5, 'Pelo', n=5, jit=.02)          # las arrugas
        for a0, e0, a1, e1, r in ((16.0, -8.8, 30.0, -12.0, .0048), (18.0, -4.6, 32.0, -6.8, .0042)): m.tubo([cara_(s*mz(a0, a1, t), mz(e0, e1, t) + 1.3*math.sin(math.pi*t), .0014) for t in np.linspace(0, 1, 5)], [r*.25, r, r*1.1, r*.9, r*.2], CN3, 'Pelo', n=5, jit=.02)
def mandibula(m):
    m.pieza('Mandibula', _p(0, -.076, .008), 'Cabeza'); az = simetrico([0, 3.6, 7.2, 10.8, 14.4, 18.5, 23, 28, 33, AB, 45, 55]); up = lambda a: boca_el(a) - .8 if abs(a) <= AB else boca_el(math.copysign(AB, a)) - 44*suave((abs(a) - AB)/40) + 3
    malla(m, np.array([[cara_(a, up(a) + (-87 - up(a))*f, -.0010 - .0075*lim_((abs(a) - AB)/8)) for a in az] for f in (0, .09, .19, .30, .43, .58, .78, 1.0)]), lambda c, n, u, v: color_cara(c, n), 'Pelo', ref=HC, jit=.035)
    m.tubo([cara_(a, boca_el(a) - 1.7, .0006) for a in np.linspace(-AB + 1, AB - 1, 21)], [.0015] + [.0054]*19 + [.0015], NE4, 'Piel', n=6, jit=.02)
    A_ = np.linspace(-AB + 1, AB - 1, 19); bo = np.array([cara_(a, boca_el(a) - 1.4, -.005) for a in A_]); ce = _p(0, -.112, .040); malla(m, np.array([bo*(1 - f) + (ce - V(0, .016*math.sin(math.pi*f), 0))*f for f in (0, .16, .45, .97)]), lambda c, n, u, v: mz(BO2, BO1, min(1, u*1.5)), 'Piel', ref=lambda c: Y, jit=.03)
    for s in (1, -1): p = cara_(s*9.6, boca_el(9.6) - 1.0, -.013); m.mechon(p, uni(Y + V(s*.10, 0, .10)), .054, .0130, .0110, MF1, MF0, arriba=Z, mat='Marfil', perfil=((0, .9), (.30, 1), (.68, .60), (1, 0)), jit=.02)
    for i, a in enumerate((-5.4, -1.8, 1.8, 5.4)): p = cara_(a, boca_el(a) - .8, -.014); m.caja(p + Y*.004, X, Y, Z, (.0060, .0066, .0042), MF0, 'Marfil', b=.35, jit=.02)
    # la barba: una perilla tupida de tres vueltas, gris en la raíz y plata en la punta. Mechones finos y muchos: dos gruesos y blancos se leían como otro par de colmillos
    for e, an, L0, w, dz, c in ((-66, (-34, -21, -8, 8, 21, 34), .112, .0215, .10, 2), (-57, (-40, -27, -14, 0, 14, 27, 40), .150, .0225, .26, 1), (-48, (-20, -7, 7, 20), .098, .0190, .46, 0)):
        for i, a in enumerate(an): p = cara_(a, e + .10*abs(a), -.012); n = CAB.normal(p); q = abs(a)/40; L = L0*(1 - .52*q**1.4)*m.az.uniform(.92, 1.08); penacho(m, p, uni(V(a*.0065, -1, dz*(1 - q*.4)) + n*.12), L, w*(1 - .15*q), .0125, (NE3, NE2, NE3)[c] if i % 2 else NE4, mz((CN2, CN1, CN2)[c], (CN3, CN2, CN1)[c], (i % 3)/2)*(.95 - .10*q), uni(n + Z*.5), dobla=V(-a*.0060, 0, -.24))
    m.pieza('Lengua', _p(0, -.110, .070), 'Mandibula'); q = lambda z, w, h, y: ovalo(_p(0, y, z), X, Y, w, h, h*.7, n=11, fase=.5, p=2.4); m.loft([q(z, w, h, y) for z, w, h, y in ((.060, .026, .008, -.120), (.100, .042, .012, -.124), (.150, .045, .012, -.130), (.195, .039, .011, -.136), (.224, .023, .008, -.140), (.234, .007, .003, -.141))], lambda u, k, c, n: mz(LE1, LE0, lim_(.2 + abs(c[0])/.018)) if n[1] > .3 else LE1, 'Nariz', jit=.03)

# ------------------------------------------------------------------------------ ojos
RO = .0685; EC = {l: _p(s*.0985, .014, .1415) for l, s in LADOS}
def sonrisa(m):
    """La sonrisa: solo le sale cuando alguien, por fin, le pega bien. La boca se abre hacia los lados hasta media mejilla, con todos los dientes a la vista. Un lado por pieza, escondida."""
    for l, s in LADOS:
        m.pieza('Sonrisa' + l, cara_(s*24, boca_el(24) - .5), 'Cabeza', .002); A_ = np.linspace(4.0, 57.0, 20); u_ = lambda a: (a - 4.0)/53.0; sube_ = lambda a: 21.0*max(0.0, (u_(a) - .30)/.70)**1.55
        ab = lambda a: boca_el(min(a, 30)) - 1.6 + sube_(a) - 1.8*math.sin(math.pi*min(1, u_(a)*1.05)); al = lambda a: 11.8*max(0.0, math.sin(math.pi*min(1.0, (u_(a)*.93 + .07))))**.70; q = lambda a, f, h, s=s: cara_(s*a, ab(a) + al(a)*f, h)
        malla(m, np.array([[q(a, f, h) for a in A_] for f, h in ((0, .0030), (.35, .0044), (.7, .0044), (1.0, .0030))]), lambda c, n, u, v: mz(BO0, BO1, .35*lim_((u - .4)/.4)), 'Piel', ref=HC, jit=.02)
        for a, w, k in ((8.0, .0072, .50), (18.6, .0096, .60), (23.0, .0098, .62), (27.4, .0096, .62), (31.8, .0092, .60), (36.0, .0086, .58), (40.0, .0078, .56), (43.8, .0068, .54), (47.2, .0056, .50)):          # dientes de arriba
            c0, c1 = q(a, .97, .0070), q(a + .4, .97 - k, .0086); n = CAB.normal(q(a, .5, 0)); d = uni(c1 - c0); L = np.linalg.norm(c1 - c0); m.mechon(c0, d, L, w, .0058, MF1, MF0, arriba=n, mat='Marfil', perfil=((0, .92), (.35, 1), (.72, .72), (1, .10)), jit=.02)
        for a, w, k in ((16.0, .0070, .34), (20.8, .0080, .36), (25.2, .0082, .36), (29.6, .0080, .36), (34.0, .0076, .36), (38.0, .0068, .36), (42.0, .0060, .34)):          # y de abajo, metidos entre los otros
            c0, c1 = q(a, .03, .0062), q(a, .03 + k, .0076); n = CAB.normal(q(a, .5, 0)); d = uni(c1 - c0); L = np.linalg.norm(c1 - c0); m.mechon(c0, d, L, w, .0052, MF1, MF0, arriba=n, mat='Marfil', perfil=((0, .92), (.35, 1), (.72, .70), (1, .10)), jit=.02)
        c0 = q(12.9, .98, .0060); n = CAB.normal(q(12.9, .5, 0)); p1 = q(13.4, -.10, .010); m.mechon(c0, uni(p1 - c0), np.linalg.norm(p1 - c0) + .016, .0176, .0136, MF1, MF0, arriba=n, mat='Marfil', perfil=((0, .75), (.30, 1), (1, .95)), jit=.02)
        for f, r in ((1.0, .0084), (0.0, .0072)): m.tubo([q(a, f, .0062) for a in A_], [.0024] + [r]*18 + [.0020], lambda u, k, c, nn: mz(NE5, NE3, lim_(float(nn[1])*1.1 - .1)), 'Piel', n=7, jit=.03)          # los labios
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
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); f = lambda k, h: np.array([Q(17*k*math.cos(g), 21*k*math.sin(g), h) for g in (TAU*(j + .5)/20 for j in range(20))]); m.loft([f(1.0, -.001), f(1.0, .0022), f(.55, .0028), f(.05, .0030)], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-14, 14, 5.4), (12, -13, 2.6)): f = lambda k, h: np.array([Q(x + a*k*math.cos(t), y + a*k*math.sin(t), h) for t in (TAU*(j + .5)/8 for j in range(8))]); m.loft([f(1, .0034), f(1, .0050), f(.5, .0056)], BLANCO, 'Brillo', jit=0, jit_p=0)
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + (.0100 if sg > 0 else .0076); malla(m, capa(c, r, 0, sg*150, 13), lambda p, nn, u, v, sg=sg: NE5 if u < .10 else (mz(NE4, NE3, lim_(u*2.2 - .1)) if u < .46 else pelo(p, nn)), 'Pelo', ref=c, jit=.03); malla(m, capa(c, r - .004, 0, sg*40, 3), NE5, 'Pelo', ref=c, dentro=True)
            bs = np.radians(np.linspace(-90, 90, 21)); m.tubo([c + (r + .0012)*V(math.sin(q), 0, math.cos(q)) for q in bs], [.004] + [(.0112 if sg > 0 else .0078)]*19 + [.004], NEGRO, 'Piel', n=7, jit=.0)
        fr = Q(0, 0); sup = lambda x, y, h=.021*ke, Q=Q: Q(x, y, h)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -13 + 27*math.cos(math.radians(x*2.05))) for x in np.linspace(-41, 41, 11)], [.003] + [.0078]*9 + [.003], NEGRO, 'Pelo', n=5, jit=0)
        m.pieza('Paz' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, 2 - 15*math.cos(math.radians(x*2.05))) for x in np.linspace(-41, 41, 11)], [.003] + [.0088]*9 + [.003], NEGRO, 'Pelo', n=5, jit=0)
        m.pieza('Aprieta' + l, fr, 'Ojo' + l, .002); m.tubo([sup(-s*31, 19, .029*ke), sup(s*23, 0, .033*ke), sup(-s*31, -19, .029*ke)], [.004, .0088, .004], NEGRO, 'Pelo', n=5, jit=0)          # > <
        tapa = lambda: m.loft([np.array([sup(39*math.cos(t), 39*math.sin(t), h*ke) for t in (TAU*(j + .5)/20 for j in range(20))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0)
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); tapa(); [m.tubo([sup(-27*k, -27), sup(0, 0, .025*ke), sup(27*k, 27)], [.007, .008, .007], NEGRO, 'Pelo', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); tapa(); m.tubo([sup((4 + k)*math.cos(k*.52), (4 + k)*math.sin(k*.52), .017*ke) for k in range(32)], [.0044]*31 + [.002], ES3, 'Pelo', n=4, jit=0)
        ceja(m, l, s, c)
def ceja(m, l, s, c):
    """La ceja: una placa pesada de plata que cae hacia la nariz, con mechones hacia afuera. La izquierda está partida por una cicatriz."""
    r = RO + .024; e = lambda b: math.radians(41 + 12*((b + 40)/95) - 3*((b - 12)/42)**2); arco = lambda b, k=0.0: c + (r + k)*V(math.sin(math.radians(s*b)), math.cos(math.radians(b))*math.sin(e(b)), math.cos(math.radians(b))*math.cos(e(b)))
    m.pieza('Ceja' + l, c + r*V(0, math.sin(math.radians(43)), math.cos(math.radians(43))), 'Ojo' + l); an = lambda b: float(np.interp(b, (-58, -46, -20, 14, 40, 66), (.0080, .0200, .0290, .0270, .0200, .0060))); al = lambda b: float(np.interp(b, (-58, -40, 0, 40, 66), (.0070, .0170, .0180, .0140, .0050)))
    for b0, b1 in (((-58, 66),) if s > 0 else ((-58, 9), (23, 66))):
        B_ = np.linspace(b0, b1, max(4, int((b1 - b0)/11) + 1)); S0 = []
        for i, b in enumerate(B_):
            p = arco(b); o = uni(p - c); d = uni(arco(b + 2) - arco(b - 2)); la = uni(np.cross(o, d)); la = la if la[1] > 0 else -la; f = .55 if (i in (0, len(B_) - 1) and abs(b) < 40) else 1.0; w, h = an(b)*f, al(b)*f; S0.append(np.array([p - la*w*1.0 - o*h*.4, p - la*w*.85 + o*h*.55, p - la*w*.10 + o*h, p + la*w*.80 + o*h*.55, p + la*w*1.05 - o*h*.3, p - o*h*.8]))
        m.loft(S0 if s > 0 else S0, lambda u, k, q, nn: mz(CN2, CN0, lim_(.30 + .9*float(nn[1]) + .25*float(nn[2]))) if k in (1, 2, 3) else CN3, 'Pelo', jit=.05)
    for i, (b, L) in enumerate(((-34, .044), (-14, .052), (8, .058), (29, .066), (47, .074), (61, .066))):
        if s < 0 and 6 < b < 26: continue
        o = uni(arco(b) - c); d = uni(V(s*(.55 + .5*lim_((b + 40)/80)), .62 - .30*lim_(b/60), -.30) + o*.10); penacho(m, arco(b, .006) + Y*.006, d, L, .0190, .0100, CN2, CN0 if i % 2 else CN1, o, dobla=V(s*.06, .04, -.10))
    if s < 0: m.tubo([arco(16 + 3*math.sin(k*2.1), .001 + .002*(k == 3)) + V(0, (k - 3)*.0150, -abs(k - 3)*.0026) for k in range(7)], [.002, .0058, .0070, .0072, .0070, .0058, .002], liso(CI0, CI1), 'Piel', n=5, jit=.03)          # el corte

# ------------------------------------------------------------------------------ orejas, melena, cresta y marcas
OB = {l: (cara_(s*52, 42), uni(V(s*.74, 1, -.26))) for l, s in LADOS}; LO = .128
def orejas(m):
    """Redondas y gruesas. A la izquierda le falta un pedazo y lleva dos argollas."""
    for l, s in LADOS:
        b, d = OB[l]; f = uni(V(s*.36, .02, 1) - d*np.dot(V(s*.36, .02, 1), d)); w = np.cross(d, f); W_ = lambda t: float(np.interp(t, (-.14, .04, .22, .45, .66, .82, .93, 1.0), (.056, .069, .078, .078, .067, .049, .029, .009))); c = lambda t: b + d*LO*t - f*.018*math.sin(math.pi*lim_(t)*.9)
        for i, (t0, t1) in enumerate(((-.14, .46), (.42, 1.0))):
            m.pieza(f'Oreja{l}{i}', c(max(0.0, t0)), 'Cabeza' if i == 0 else f'Oreja{l}0'); T = np.linspace(t0, t1, 7); X_ = (-1, -.80, -.45, 0, .45, .80, 1)
            def k(t, x, s=s, c=c, w=w, f=f): mor = (.044*max(0.0, 1 - abs(t - .74)/.15) + .018*max(0.0, 1 - abs(t - .42)/.07))*(s < 0)*(x*s > .3); return c(t) + w*(W_(t) - mor)*x - f*.026*(1 - x*x)*(W_(t)/.08)
            P = np.array([[k(t, x) for x in X_] for t in T]); N = np.array([[uni(f - w*x*-.55 + d*.10) for x in X_] for t in T])
            pano(m, P - N*.010, N, .020, lambda c_, n, u, v: mz(RS2, RS1, lim_(.45 + .6*float(n[1]))) if abs(v - .5) < .40 else NE3, 'Pelo', dorso=lambda c_, n, u, v: pelo(c_, n), borde=NE2, jit=.03)
            orla = lambda Q: m.tubo(Q, [.0145]*len(Q), lambda u, q, cc, n: pelo(cc, n), 'Pelo', n=7, jit=.03)
            if i == 0: [orla([k(t, x_) for t in T]) for x_ in (-1, 1)]
            else: orla([k(t, -1) for t in T[:-1]] + [(k(T[-1], -1) + k(T[-1], 1))/2 + d*.004] + [k(t, 1) for t in T[:-1][::-1]])
            if i == 0:
                for j in range(3):
                    for x_ in (-.74, .74): penacho(m, k(.02 + .07*j, x_) + f*.004, uni(d*.95 - w*x_*.42 + f*.22), .070 - .009*j, .0130, .0072, CN3, CN1, f, dobla=-w*x_*.25)
        if s < 0:
            for t, r in ((.20, .030), (.40, .024)): p = c(t) + w*(W_(t))*(s if np.dot(w, X) > 0 else -s); o = uni(p - c(t)); m.act = f'Oreja{l}0'; aro(m, p + o*r*.62 - d*.006 + f*.010, uni(np.cross(o, d)*.55 + f*.8), r, .0068, ORO, 'Oro', n=20, n2=8, arriba=d)
def melena(m):
    """Tres vueltas de mechones gruesos que enmarcan la cara (la de adentro con las puntas de plata), una cresta de la frente a la nuca y escamas grandes atrás."""
    m.act = 'Cabeza'; az = m.az
    # vuelta: (azimut de la raíz, alturas, largo, medio ancho, grueso, hacia atrás, colores)
    for v, (a0, E_, L, w, g, za, cs) in enumerate(((60, (17, 3, -12, -27, -42, -56), .100, .034, .0170, -.62, ((NE3, CN2), (NE2, CN1), (NE3, NE1))),
                                                   (77, (27, 11, -5, -21, -37, -53, -66), .150, .041, .0200, -.34, ((NE4, NE1), (NE3, NE2), (NE4, NE0), (NE3, NE1))),
                                                   (98, (34, 18, 2, -14, -30, -46, -61), .190, .044, .0215, -.10, ((NE5, NE3), (NE4, NE2), (NE5, NE2))))):
        for l, s in LADOS:
            for i, e in enumerate(E_):
                a = a0 - (13 if v == 0 else 15)*lim_((-e - 22)/40)**1.3 + az.uniform(-1.5, 1.5); p = cara_(s*a, e, -.012); n = CAB.normal(p); q = p - HC; fi = math.atan2(q[1] + .020 + .05*lim_(-e/50), abs(q[0])); fi = fi - .20 - .10*(e < -20)
                d = uni(V(s*math.cos(fi), math.sin(fi), za) + n*.10); k = L*az.uniform(.88, 1.14)*(1.0 + .18*lim_((-e - 10)/40))*(.80 if e > 24 else 1.0); r_, t_ = cs[(i + (s > 0) + v) % len(cs)]
                penacho(m, p, d, k, w*az.uniform(.90, 1.10), g, r_, t_, uni(n + Z*(.9 - .3*v)), dobla=V(s*.02, -.13, -.10))
    for fila in range(7):          # la nuca: escamas grandes hacia abajo
        for i in range(9):
            a = 180 + (i - 4 + .5*(fila % 2))*18.5; e = 58 - 17*fila
            if e < -50 and abs(a - 180) > 64: continue
            p = cara_(a, e, -.010); n = CAB.normal(p); t = uni(np.cross(np.cross(n, V(0, -1, -.35)), n)); penacho(m, p, uni(t + n*.20), .094*az.uniform(.88, 1.15), .0380, .0130, NE4, (NE2, NE1, NE2, NE3)[(i + 2*fila) % 4], n, dobla=-n*.10)
    for i in range(9):          # la cresta
        u = i/8; el = 57 + 118*u; a, e = (0, el) if el <= 90 else (180, 180 - el); p = cara_(a, e, -.016); n = CAB.normal(p); t = uni(np.cross(X, n)); t = t if t[2] < 0 or (el > 110 and t[1] < 0) else -t; k = float(np.interp(u, (0, .15, .45, .8, 1), (.070, .115, .150, .130, .095)))
        for x in ((0,) if i % 2 else (-1, 1)): penacho(m, p + X*x*.017, uni(n*.95 + t*(.62 + .25*u) + X*x*.20), k*az.uniform(.92, 1.08), .0300, .0200, NE4, CN1 if i in (1, 3) else NE1 if i % 3 else CN2, uni(n - t*.4), dobla=t*.20)
def _punto_cara(a0, e0):
    k = math.cos(math.radians(e0)); return lambda x, y, h=0.0: cara_(a0 + math.degrees(x/.215)/max(.35, k), e0 + math.degrees(y/.215), h)
MANCHAS_CARA = [(s*a, e, r, i) for i, (a, e, r) in enumerate(((58, 33, .0120), (66, 22, .0110), (72, 38, .0100))) for s in (1, -1)]
def marcas(m, luz=False):
    """En la frente, su sello tatuado: una luna con una lanza y dos rayas a cada lado. En las sienes, pintas de pantera."""
    for a, e, r, i in MANCHAS_CARA: pinta(m, _punto_cara(a, e), r, luz, sem=i*7 + (a > 0))
    f = _punto_cara(0, 36); D = [(luna(.036, 0, .006), (0, -.0195)), ([(-.0055, -.014), (0, -.038), (.0055, -.014), (.0064, .006), (0, .040), (-.0064, .006)], None)] + [([(s*(.031 + .014*k) - .0036, -.002 + .008*k), (s*(.031 + .014*k), -.018 + .010*k), (s*(.031 + .014*k) + .0036, -.002 + .008*k), (s*(.031 + .014*k), .024 + .003*k)], None) for s in (1, -1) for k in range(2)]
    for P, ce in D: tinta(m, f, P, luz, centro=ce)
