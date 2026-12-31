"""Lo que lleva puesto Ocho, el Tigre Muay Thai: solo lo que se usa para pelear.

Short de satén azul noche con rayos de oro bordados, pretina negra con su nombre, แปด (ocho en tailandés), y la faja a cuadros; soga hasta el codo, clara en una mano y oscura en la otra, con un nudo
por nudillo; un brazalete trenzado, tobilleras de soga, la punta de la cola vendada; y el cordón de los peleadores en la frente (mongkhon), que tapa la raya que falta.

Lo que cuelga se anota solo en CUELGA (de dónde, hacia dónde y con qué soltura): de ahí lo lee el actor.
"""
import math
import numpy as np
from tigre_formas import *
from tigre_cara import LADOS, HC, cara_, CAB
import tigre_cuerpo as B
from tigre_cuerpo import TOR, en_tronco, en_brazo, en_pierna, espejo, HOM, COD, MUN, CAD, ROD, TOB, EM, MBR, MPI
from blando import marco3

CUELGA = {}          # pieza: (de dónde, vector, (vueltas por segundo, freno, tope en grados, aire, peso, radio), nivel de la cadena)
def cuelga(n, p, v, hz=2.8, freno=.22, tope=80, aire=1.6, peso=.9, nivel=0): CUELGA[n] = (np.asarray(p, float), np.asarray(v, float), (hz, freno, tope, aire, peso, .01), nivel)
VE0, VE1, VE2, VE3 = AZ0, AZ1, AZ2, rgb('#10143a')          # el paño a cuadros
def ribete_(m, P, r, col=ORO, mat='Oro', n=8, cierra=False):
    P = [np.asarray(q, float) for q in P]; P = P + [P[0]] if cierra else P; R_ = [r]*len(P)
    if not cierra: R_[0] = R_[-1] = r*.4
    m.tubo(P, R_, col, mat, n=n, jit=.02, tapas=(not cierra, not cierra))
# ------------------------------------------------------------------------------ short
YP0, YP1 = .936, 1.040                                          # la pretina
HEM = {l: V(s*.222, .600, .014) for l, s in LADOS}              # centro del ruedo de cada pierna
_CT = {}
def _tabla_cint():
    """Qué tan lejos queda la piel de la cadera en cada ángulo y altura, sin las hendiduras: por ahí pasa la tela."""
    YS = np.linspace(.76, 1.05, 16); A = np.arange(0, 360, 5.0); t = np.radians(A); D = np.stack([np.sin(t), 0*t, np.cos(t)], -1); R = np.zeros((len(YS), len(A))); M = Masa(*[(q, 0.0) for q in (TOR, MPI['D'], MPI['I'])])
    for i, y in enumerate(YS): R[i] = np.linalg.norm(M.rayo(V(0, y, -.008), D, .75) - V(0, y, -.008), axis=1)
    for _ in range(3): R = np.maximum(R, (np.roll(R, 3, 1) + np.roll(R, -3, 1))/2)
    for _ in range(4): R = (np.roll(R, 1, 1) + 2*R + np.roll(R, -1, 1))/4
    return YS, R
def _cint(a, y, h=0.0):
    """La cintura vestida: sigue la cadera a un dedo de la piel."""
    if not _CT: _CT['t'] = _tabla_cint()
    YS, R = _CT['t']; f = lim_((y - YS[0])/(YS[-1] - YS[0]))*(len(YS) - 1); i = min(int(f), len(YS) - 2); q = (a % 360)/5.0; j = int(q); u, v = f - i, q - j; g = lambda k: R[k, j % 72]*(1 - v) + R[k, (j + 1) % 72]*v; r = g(i)*(1 - u) + g(i + 1)*u + .013; t = math.radians(a); return V(0, y, -.008) + V(math.sin(t), 0, math.cos(t))*(r + h)
NCO, NFI = 48, 13
def _pierna_short(s, j, u, h=0.0, pliegue=1.0):
    """Punto del short: j = vuelta (0 a 1; 0 = adelante al medio, .25 = afuera, .5 = atrás al medio, .5 a 1 = por dentro), u = 0 en la pretina, 1 en el ruedo."""
    y = YP0 + .004 - u*(YP0 - HEM['D'][1]); w = suave(lim_((u - .26)/.42))
    if j <= .5: arr = _cint(math.degrees(TAU*j)*1.0, y, h); arr[0] = max(arr[0], .0)
    else: q = (j - .5)/.5; z0, z1 = _cint(180, y, h)[2], _cint(0, y, h)[2]; arr = V(.004, y, z0 + (z1 - z0)*q)
    ang = TAU*j; r0 = mz(.198, .276, u**1.05); on = pliegue*(.0260*math.sin(ang*7 + .6) + .0125*math.sin(ang*3 + 1.9))*max(0, u - .20)**1.05; c = V(mz(.168, HEM['D'][0], u), y, mz(-.004, HEM['D'][2], u)); aba = c + V(math.sin(ang)*(r0*1.02 + on + h), 0, math.cos(ang)*(r0*1.0 + on + h))
    aba[0] = max(aba[0], .008 + .016*w); p = mz(arr, aba, w); q_ = float(MPI['D'](p)); p = p + (uni(V(p[0] - .18, 0, p[2]))*(.018 + h - q_) if q_ < .018 + h and j < .52 else 0); y2 = p[1] + (.074*max(0.0, 1 - abs(j - .25)/.090) + .006*math.sin(ang*9))*lim_((u - .72)/.28); return V(p[0]*s, y2, p[2])          # el tajo del costado: el ruedo sube afuera
def peso_short(l, s):
    c = HEM[l]
    def q(P):
        P = np.asarray(P, float); u = np.clip((YP0 - P[:, 1])/(YP0 - c[1]), 0, 1); a = np.clip((u - .10)/.45, 0, 1); a = a*a*(3 - 2*a); b = np.clip((u - .52)/.48, 0, 1); b = b*b*(3 - 2*b)*.80; d = P - np.array([c[0], 0, c[2]]); r = np.maximum(1e-6, np.hypot(d[:, 0], d[:, 2])); cx, cz = d[:, 0]*s/r, d[:, 2]/r
        k = np.stack([np.clip(cz, 0, 1)**2, np.clip(cx, 0, 1)**2, np.clip(-cz, 0, 1)**2, np.clip(-cx, 0, 1)**2], 1); k /= k.sum(1, keepdims=True); W = np.concatenate([(1 - a)[:, None], (a*(1 - b))[:, None], (a*b)[:, None]*k], 1); return ['Cadera', 'Muslo' + l] + [f'Ruedo{l}{i}' for i in range(4)], W
    return q
RUEDO = {}
FLOR4 = lambda x, y, r, g0=0.0: [[(x, y)] + [(x + r*q*math.cos(g0 + math.pi/2*k + a), y + r*q*math.sin(g0 + math.pi/2*k + a)) for q, a in ((.55, -.42), (.95, -.24), (1.0, 0), (.95, .24), (.55, .42))] for k in range(4)]
def short(m):
    """Satén azul noche: rayos de oro bordados que suben del ruedo, y al costado una banda negra con el ocho tailandés. Nada que no se use para pelear."""
    for l, s in LADOS:
        for i, j in enumerate((0, .25, .5, .75)): p = _pierna_short(s, j, .86); m.pieza(f'Ruedo{l}{i}', p, 'Muslo' + l); RUEDO[l, i] = p
        m.pieza('Short' + l, B.CA, 'Cadera'); m.blandas['Short' + l] = peso_short(l, s); J_ = [k/NCO for k in range(NCO)]; U_ = np.linspace(0, 1, NFI); P = np.array([[_pierna_short(s, j, u) for j in J_] for u in U_]); ce = lambda c, s=s: V(c[0] - s*.17, 0, c[2])
        franja = lambda v: abs(v - .25) < .050
        malla(m, P, lambda c, n, u, v: (raya(c, n)*1.1 if franja(v) else seda(c, n)), 'Seda', cv=True, ref=ce, jit=.03); malla(m, np.array([[_pierna_short(s, j, u, -.008) for j in J_] for u in U_[2:]]), lambda c, n, u, v: mz(MA4, MA3, .6), 'Seda', cv=True, ref=ce, jit=.04, dentro=True)
        for dj in (-.052, .052): ribete_(m, [_pierna_short(s, .25 + dj, u, .004) for u in np.linspace(.02, 1, 12)], .0062)
        ribete_(m, [_pierna_short(s, j, 1.0, .000) for j in np.arange(0, 1, 1/(NCO*2))], .0098, cierra=True); ribete_(m, [_pierna_short(s, j, .945, .003) for j in np.arange(0, 1, 1/(NCO*2))], .0044, cierra=True)
        g = lambda j0, u0: (lambda x, y, h=0.0, s=s: _pierna_short(s, (j0 + x/1.62) % 1, u0 - y/(YP0 - HEM['D'][1]), .002 + h))
        for q, (j0, k, sg, w) in enumerate(((.125, .215, 1, .0125), (.045, .150, -1, .0100), (.190, .120, -1, .0085), (.950, .115, 1, .0085), (.375, .215, -1, .0125), (.455, .150, 1, .0100), (.310, .120, 1, .0085), (.550, .110, -1, .0080))):          # los rayos, bordados en oro: suben del ruedo
            f = g(j0, .925); [mancha(m, f, C1, oro, 'Tatuaje', .0044) for C1 in raya_tigre([(0, 0), (sg*k*.10, k*.50), (-sg*k*.06, k)], w, sem=900 + q + (s > 0)*20, ramas=2)]
        letrero(m, g(.25, .42), '๘', .092, oro, 'Tatuaje', .0060, y0=-.040, paso=.022)          # al costado, un ocho en cada pierna
    # pretina
    m.pieza('Pretina', B.CA, 'Cadera'); m.blandas['Pretina'] = B.peso_tronco; A_ = [360*k/56 for k in range(56)]; Y_ = (YP0 - .004, YP0 + .003, YP0 + .012, (YP0 + YP1)/2, YP1 - .012, YP1 - .003, YP1 + .002); ho = (.002, .012, .0165, .0175, .0165, .012, .000); pr = lambda a, y, h=0.0: _cint(a, y, h + .0165)
    malla(m, np.array([[_cint(a, y, h) for a in A_] for y, h in zip(Y_, ho)]), lambda c, n, u, v: raya(c, n)*1.15, 'Seda', cv=True, ref=lambda c: V(c[0], 0, c[2]), jit=.03); [ribete_(m, [_cint(a, y, .0150) for a in A_], .0078, cierra=True) for y in (YP0, YP1 - .002)]
    letrero(m, lambda x, y, h=0.0: pr(math.degrees(x/.245), (YP0 + YP1)/2 + y - .004, h), 'แปด', .0560, oro, 'Tatuaje', .0085, y0=-.0280, gordo=.0020, paso=.030)
    letrero(m, lambda x, y, h=0.0: pr(180 + math.degrees(x/.245), (YP0 + YP1)/2 + y - .006, h), 'มวยไทย', .0440, oro, 'Tatuaje', .0080, y0=-.0200, gordo=.0012, paso=.030)

# ------------------------------------------------------------------------------ paño a cuadros, amarrado a la cadera izquierda
def pano_cuadros(m):
    """El pha khao ma: sirve de faja, de toalla y de almohada."""
    m.pieza('Faja', B.CA, 'Cadera'); m.blandas['Faja'] = B.peso_tronco; A_ = [360*k/48 for k in range(48)]; yb = lambda a: .898 - .022*math.sin(math.radians(a + 20)); cua = lambda i, j: (VE2, VE1, VE0, VE2)[(i % 2)*2 + (j % 2)]
    F_ = np.array([[_cint(a, yb(a) + dy + .004*math.sin(math.radians(5*a) + 2*i), h + .004*math.sin(math.radians(7*a) + i)) for a in A_] for i, (dy, h) in enumerate(((-.034, .014), (-.024, .032), (-.006, .040), (.010, .036), (.022, .030), (.032, .014)))]); malla(m, F_, lambda c, n, u, v: mz(cua(int(u*5), int(v*48)), VE3, .30*lim_(.3 - float(n[1]))), 'Tela', cv=True, ref=lambda c: V(c[0], 0, c[2]), jit=.05)
    a0 = -46.0; k = _cint(a0, yb(a0), .046); o = uni(V(k[0], 0, k[2])); la = uni(np.cross(Y, o)); bola(m, k, (.044, .040, .036), lambda u, i, c, n: mz(cua(int(u*6), i), VE3, .25*lim_(.3 - float(n[1]))), 'Tela', n=12, eje=la, jit=.05)
    for q, (dx, gi, L, w) in enumerate(((-.020, .10, .176, .070), (.028, -.16, .148, .062))):          # las dos puntas: tres tramos cada una
        p = k + la*dx - Y*.018 + o*.006; d = uni(-Y + la*gi + o*.16)
        for i in range(3):
            n_ = f'Pano{q}{i}'; m.pieza(n_, p, 'Faja' if i == 0 else f'Pano{q}{i - 1}'); cuelga(n_, p, d*L, (2.6, 2.8, 3.0)[i], (.28, .26, .24)[i], (70, 50, 50)[i], (2.0, 2.4, 2.8)[i], .9, i); W = lambda t, i=i, w=w: w*(.55 + .45*min(1, (i + t)/1.0))*(1 + .10*(i + t)); T = np.linspace(-.04, 1.02, 6); X_ = np.linspace(-1, 1, 9); G = np.array([[p + d*L*t + la*W(t)*x + o*(.017*math.sin(x*3.4 + q)*min(1, i + t) - .006*q) for x in X_] for t in T]); N = np.array([[uni(o - la*.35*math.cos(x*3.4 + q)) for x in X_] for _ in T])
            pano(m, G, N, .0065, lambda c, n, u, v, i=i: mz(cua(int(u*5) + i*5, int(v*8)), VE3, .20*lim_(.2 - float(n[1]))), 'Tela', dorso=lambda c, n, u, v, i=i: mz(cua(int(u*5) + i*5, int(v*8)), VE3, .35), jit=.05)
            if i == 2: [m.mechon(p + d*L*1.0 + la*W(1)*x + o*(.017*math.sin(x*3.4 + q)), d, .040, .0066, .0042, VE0, VE1, arriba=o, mat='Tela', perfil=((0, 1), (1, .3))) for x in np.linspace(-.92, .92, 10)]
            p = p + d*L

# ------------------------------------------------------------------------------ sogas en las manos (kard chuek)
def cuerdas(m, l, s, col, vueltas, t0, nudo, r=.0160):
    """Soga amarrada del antebrazo a los nudillos, con un caracol de soga en cada nudillo. Los nudos son lo que se enciende cuando va a pegar con la mano."""
    H, C, W = (espejo(p, s) for p in (HOM, COD, MUN)); m.act = 'Antebrazo' + l; n = int(vueltas*26); P = []; rn = np.random.default_rng(31 + (s > 0)); on = rn.uniform(-.012, .012, int(vueltas) + 3)
    for i in range(n + 1): u = i/n; q = vueltas*u; k = int(q); t = 1 + t0 + (.985 - t0)*u + mz(on[k], on[k + 1], q - k) + .010*math.sin(TAU*q*1.0 + k); g = 360*q*s; P.append(en_brazo(l, s, t, g, r*.80 + .003*math.sin(g*.05 + 1)))
    soga(m, P, r, col, paso=6.2)
    for t1, t2, g0, vu in ((.05, .88, 40, .62), (.42, .10, 210, .55)): soga(m, [en_brazo(l, s, 1 + t0 + (t1 + (t2 - t1)*u)*(1 - t0), g0 + 360*vu*u*s, r*2.15) for u in np.linspace(0, 1, 22)], r*.92, col, paso=6.2)          # las vueltas que cruzan por encima
    z = B.ZP['mano' + l]; fd, n0, wd, sg, e = z['d'], z['n'], z['w'], z['sg'], EM; Q = lambda a, b, c: W + (fd*a + n0*b + wd*c)*e; m.act = 'Mano' + l; sup_ = lambda g, rx_, ry_: (lambda ca, sa: (math.copysign(abs(sa)**.72, sa)*ry_, math.copysign(abs(ca)**.72, ca)*rx_))(math.cos(g), math.sin(g))
    for a, rx_, ry_, inc in ((-.0085, .0262, .0236, .10), (.0010, .0312, .0262, -.10), (.0105, .0350, .0278, .12), (.0200, .0374, .0286, -.10), (.0295, .0386, .0286, .08), (.0385, .0384, .0276, -.05)): soga(m, [Q(a + inc*.016*math.cos(g), sup_(g, rx_, ry_)[0] + .0006, sup_(g, rx_, ry_)[1]) for g in np.linspace(0, TAU, 29)[:-1]], r*.90, col, paso=6.2, cierra=True)
    for sg_ in (1, -1): soga(m, [Q(-.006 + .048*u, -.0310 - .0040*math.sin(math.pi*u), (.026 - .052*u)*sg_) for u in np.linspace(0, 1, 9)], r*.88, col, paso=6.2)          # la cruz en el dorso
    fl = math.radians(14); q0 = uni(fd*math.cos(fl) + n0*math.sin(fl)); m.act = 'Dedos' + l; NU = []; dz = uni(n0 - q0*np.dot(n0, q0))
    for j in (-1.5, -.5, .5, 1.5):
        a = Q(.047, -.001, j*.0174) + q0*.0135*e; ej = uni(-dz + q0*.10); k = a - dz*.0118*e; NU.append((k, ej))
        for h_, rr, g_ in ((.0000, .0070, .0036), (.0046, .0056, .0034), (.0088, .0032, .0032)): aro(m, k + ej*h_*e, ej, rr*e, g_*e, lambda u, i, c, nn, h_=h_: mz(nudo*.72, nudo, lim_(.35 + .5*float(nn @ ej) + 40*h_)), 'Cuerda', n=14, n2=7, arriba=q0, jit=.06)          # el caracol
        m.gema(k + ej*.0118*e, ej, .0030*e, .0030*e, nudo, 'Cuerda', n=7)
    soga(m, [Q(.047, -.001, 0) + q0*.0025*e + (-dz*math.cos(g)*.0125 + wd*math.sin(g)*.0345)*e*(1 if math.cos(g) > -.2 else .92) for g in np.linspace(0, TAU, 27)[:-1]], r*.72, col, paso=6.0, cierra=True)          # amarra los cuatro dedos
    m.pieza('LuzPuno' + l, m.piezas['Dedos' + l]['pivote'], 'Dedos' + l, .002); B.LUCES.append(('LuzPuno' + l, 'Dedos' + l))
    for k, ej in NU:
        for h_, rr, g_, c_l, mt in ((-.0010, .0104, .0010, OR1, 'Mancha'), (.0034, .0091, .0012, OR1, 'ManchaB'), (.0082, .0062, .0012, OR0, 'ManchaB')): aro(m, k + ej*h_*e, ej, rr*e, g_*e, c_l, mt, n=14, n2=5, arriba=q0)          # la luz sale por entre las vueltas, no las tapa
        m.gema(k + ej*.0128*e, ej, .0022*e, .0026*e, OR0, 'ManchaB', n=7)
    # la punta suelta de la soga
    p = en_brazo(l, s, 1 + t0 + .03, 300, r); d = uni(V(s*.25, -1, -.25)); L = .108
    for i in range(3):
        n_ = f'Hebra{l}{i}'; m.pieza(n_, p, 'Antebrazo' + l if i == 0 else f'Hebra{l}{i - 1}'); cuelga(n_, p, d*L, (2.8, 3.0, 3.2)[i], (.22, .20, .18)[i], (100, 60, 60)[i], 1.2, .9, i); soga(m, [p + d*L*u for u in (-.06, .25, .5, .75, 1.04)], r*.80, col, paso=6.0, tapas=False)
        if i == 2: bola(m, p + d*L*.72, r*1.30, lambda u, k, c, nn: mz(nudo*.7, nudo, lim_(.5 + .6*float(nn[1]))), 'Cuerda', n=9); [m.mechon(p + d*L*.90, uni(d + V(math.cos(a), 0, math.sin(a))*.30), .058, .0066, .0050, col[0], col[-1], arriba=V(math.cos(a), 0, math.sin(a)), mat='Cuerda', perfil=((0, 1), (.6, .9), (1, .3))) for a in (TAU*k/8 for k in range(8))]
        p = p + d*L

# ------------------------------------------------------------------------------ manchas de tinta
# ------------------------------------------------------------------------------ brazaletes, tobilleras y cintillo
def cinta_(m, base, p, d, o, L, ws, tela, nivel_hz=(3.0, 3.2, 3.4), n=3, madre=None, punta=None, aire=3.2, onda=.006):
    """Una cinta que flamea, de n tramos: cada tramo es una pieza que cuelga de la anterior."""
    for i in range(n):
        n_ = f'{base}{i}'; m.pieza(n_, p, madre if i == 0 else f'{base}{i - 1}'); cuelga(n_, p, d*L, nivel_hz[min(i, 2)], (.20, .18, .16)[min(i, 2)], (95, 60, 60)[min(i, 2)], aire + .3*i, .85, i); la = uni(np.cross(d, o)); w, w2 = ws[i], ws[i + 1]; T = np.linspace(-.05, 1.03, 5); G = np.array([[p + d*L*t + la*mz(w, w2, lim_(t))*x + o*onda*math.sin(t*3 + i*2) for x in (-1, 0, 1)] for t in T])
        if i == n - 1 and punta != 'recta': G[-1, 1] = G[-1, 1] - d*L*.30          # cola de golondrina
        pano(m, G, np.tile(o, (5, 3, 1)), .0050, lambda c, nn, u, v, i=i: tela(c, nn, (i + u)/n), 'Seda' if punta != 'trapo' else 'Tela', dorso=lambda c, nn, u, v, i=i: tela(c, nn, (i + u)/n)*.72, jit=.05)
        if i == n - 1 and punta == 'oro': [m.mechon(G[-1, k] - d*.004, d, .034, .0060, .0042, OR2, OR0, arriba=o, mat='Oro', perfil=((0, .8), (.6, 1), (1, .3))) for k in (0, 2)]
        if i == n - 1 and punta == 'trapo': [m.mechon(p + d*L*1.0 + la*w2*x, uni(d + la*x*.15), .034*m.az.uniform(.7, 1.2), .0052, .0038, MO1, MO0, arriba=o, mat='Tela', perfil=((0, 1), (1, .3))) for x in np.linspace(-.9, .9, 6)]
        p = p + d*L
def trenza(m, P, r, cols, vueltas, n=9, mat='Tela'):
    """Tres cordones trenzados de verdad alrededor de un recorrido cerrado."""
    P = np.array(P); N_ = len(P); C = P.mean(0)
    for k in range(3):
        Q = []
        for i in range(N_):
            f = TAU*(vueltas*i/N_ + k/3); o = uni(P[i] - C); t = uni(P[(i + 1) % N_] - P[i - 1]); u = uni(np.cross(t, o)); Q.append(P[i] + u*math.sin(f)*r*1.15 + o*math.sin(2*f)*r*.62)
        soga(m, Q, r, (cols[k], mz(cols[k], NEGRO, .22), cols[k]), paso=5.0, n=n, cierra=True, mat=mat, hondo=.16)
OS0, OS1, OS2 = C_('#8f7a58', '#66543a', '#3d3122')          # soga vieja, oscura de sudor
def brazaletes(m):
    """Prajioud: un cordón trenzado en cada brazo, con las puntas sueltas al viento."""
    for l, s, cs, t0 in (('D', 1, (MA2, BL1, MA2), .535), ('I', -1, (OS1, OS0, MA2), .555)):
        m.act = 'Brazo' + l; trenza(m, [en_brazo(l, s, t0, g, .0190) for g in np.linspace(0, 360, 49)[:-1]], .0150, cs, 7); [ribete_(m, [en_brazo(l, s, t0 + d, g, .0070) for g in np.linspace(0, 360, 31)[:-1]], .0060, cierra=True) for d in (-.105, .105)]
        k = en_brazo(l, s, t0, 14, .034); o = uni(k - en_brazo(l, s, t0, 194, .0)); bola(m, k, (.0250, .0230, .0210), SEDA if s > 0 else (lambda u, i, c, n: mz(OS2, OS0, lim_(.4 + .6*float(n[1])))), 'Tela', n=10, eje=Y)
        for q, (dx, gi) in enumerate(((.016, .22), (-.016, -.12))): cinta_(m, f'Cinta{l}{q}', k + Z*dx + o*.006, uni(-Y + o*.38 + Z*gi), o, (.112, .092)[q], (.0110, .0165, .0185, .0160), (lambda c, n, u: seda(c, n)) if (q == 0) == (s > 0) else (lambda c, n, u: mz(BL3, BL1, lim_(.5 + .7*float(n[1])))), madre='Brazo' + l, punta='trapo')
def tobilleras(m):
    """Tela negra con filo de oro, y encima cuatro vueltas de soga: la canilla que pega va amarrada."""
    for l, s in LADOS:
        m.act = 'Canilla' + l; T = espejo(TOB, s); ta = lambda t, g, h=0.0, l=l, s=s: en_pierna(l, s, t, g, .0135 + h); malla(m, np.array([[ta(t, 360*k/26, h) for k in range(26)] for t, h in ((1.795, -.010), (1.802, .000), (1.84, .004), (1.88, .005), (1.94, .006), (1.950, -.006))]), lambda c, n, u, v: raya(c, n)*1.1, 'Tela', cv=True, ref=lambda c, T=T: V(c[0] - T[0], 0, c[2] - (-.045 + .08*lim_((c[1] - .14)/.35))), jit=.04)
        for t in (1.810, 1.935): ribete_(m, [ta(t, 360*k/30, .005) for k in range(30)], .0068, cierra=True)
        for i, t in enumerate((1.640, 1.690, 1.740, 1.788) if s > 0 else (1.690, 1.740, 1.788)): soga(m, [ta(t + .012*math.sin(TAU*k/30 + i), 360*k/30, .003) for k in range(30)], .0135, (CU0, CU1, CU2) if s > 0 else (OS0, OS1, OS2), paso=5.8, cierra=True)
CM = HC + V(0, .020, -.018); MK = {}
def _aro_mk(g, h=0.0):
    """El recorrido del cintillo: cruza la frente sobre las cejas, torcido, pasa delante de las orejas y baja a la nuca por dentro de la melena."""
    q = (g + 180) % 360 - 180; e = float(np.interp(abs(q), (0, 16, 32, 46, 60, 76, 94, 130, 180), (47, 46, 43, 37, 28, 19, 12, 4, -2))) + 5.0*math.sin(math.radians(q))*math.exp(-(q/70)**2); return cara_(g, e, .018 + h)
def cintillo(m, madre='Cabeza', nombre='Mongkhon'):
    """El cordón de los peleadores: soga gruesa con un hilo azul noche, y al frente un aro de oro con su ocho. Tapa el hueco de la frente. Atrás, un nudo y dos cintas largas."""
    c = CM; m.pieza(nombre, c, madre); G = np.linspace(0, 360, 73)[:-1]; P = [_aro_mk(g) for g in G]; soga(m, P, .0240, (CU0, MA2, CU1), paso=4.6, n=12, hondo=.24, cierra=True, mat='Cuerda')
    for g in (17, -17, 62, -62, 112, -112): p = _aro_mk(g); d = uni(_aro_mk(g + 3) - _aro_mk(g - 3)); [aro(m, p + d*x, d, .0268, .0054, OR2, 'Oro', n=16, n2=7) for x in (-.010, .010)]
    # el nudo y las cintas
    b = _aro_mk(180, .016); bola(m, b, (.040, .034, .032), SEDA, 'Tela', n=11, eje=X, jit=.05); o = uni(V(0, .10, -1)); MK['cintas'] = []
    for q_, (dx, gi, L, tela) in enumerate(((.022, .22, .142, lambda c, n, u: seda(c, n)), (-.022, -.26, .120, lambda c, n, u: mz(BL3, BL1, lim_(.5 + .8*float(n[1])))))):
        cinta_(m, f'Lazo{q_}', b + X*dx - Y*.010, uni(-Y*.9 + X*gi + o*.55), o, L, (.0150, .0220, .0245, .0250, .0200), tela, nivel_hz=(2.6, 2.9, 3.2), n=4, madre=nombre, punta='trapo', aire=4.0)

# ------------------------------------------------------------------------------ guirnalda
GU_ = {}
def _collar(u):
    """Recorrido de la guirnalda: por la nuca, sobre los trapecios, y baja al medio del pecho. u = 0 a 1 (0 = adelante abajo)."""
    a = TAU*u; q = abs(math.sin(a/2)); p = V(.262*math.sin(a), 1.250 + .404*q**1.20, .262*math.cos(a) - .012)
    for _ in range(6): d = float(TOR(p)); p = p + uni(TOR.normal(p) + V(0, .10, 0))*max(0.0, .034 - d)
    return p
def _suave(P, vueltas=14, sep=.032):
    """Alisa un recorrido cerrado sin dejar que se meta en el cuerpo."""
    for _ in range(3):
        for _ in range(vueltas): P = (np.roll(P, 1, 0) + 2*P + np.roll(P, -1, 0))/4
        P = np.array([p + uni(TOR.normal(p) + V(0, .06, 0))*max(0.0, sep - float(TOR(p))) for p in P])
    return P
# ------------------------------------------------------------------------------ los collares de los que perdieron
def _dije(m, que, p, o, la, D=-Y):
    """Lo que cuelga de cada collar. p: de dónde; o: hacia afuera; la: hacia el lado; D: hacia abajo."""
    Y = -D; pl = lambda C, col, mat='Gema', g=.0085: m.loft([np.array([p + la*x + Y*y + o*z for x, y in ([(cx*f, cy*f + (1 - f)*np.mean([q[1] for q in C])) for cx, cy in C])]) for z, f in ((-g, .82), (-g*.6, 1.0), (g*.6, 1.0), (g, .82))], col, mat, jit=.03)
    if que == 'cascabel': c = p + D*.034; bola(m, c, (.0300, .0290, .0300), ORO, 'Oro', n=12, eje=Y, jit=.02); aro(m, c, Y, .0305, .0044, OR0, 'Oro', n=16, n2=6); m.gema(c + D*.018 + o*.022, uni(o + D*.8), .0095, .0030, NEGRO, 'Tinta', n=8); m.tubo([c + D*.027 + o*.012, c + D*.024 + o*.022, c + D*.010 + o*.031], [.0030]*3, NEGRO, 'Tinta', n=5)
    if que == 'hueso': c = p + D*.040; [bola(m, c + la*x + Y*y, (.0145, .0145, .0125), lambda u, k, q, n: marfil(q, n), 'Marfil', n=9) for x in (-.030, .030) for y in (-.0105, .0105)]; m.tubo([c - la*.030, c + la*.030], [.0115, .0115], lambda u, k, q, n: marfil(q, n), 'Marfil', n=9)
    if que == 'pescado': K = [(.044, -.040), (.030, -.026), (.006, -.021), (-.018, -.028), (-.030, -.036), (-.046, -.020), (-.040, -.040), (-.046, -.060), (-.030, -.044), (-.018, -.052), (.006, -.059), (.030, -.054)]; pl(K, liso(TU0, TU1)); m.gema(p + la*.026 + D*.037 + o*.0085, o, .0050, .0022, NEGRO, 'Tinta', n=7)
    if que == 'corazon': K = [(0, -.018), (.012, -.008), (.026, -.010), (.032, -.024), (.024, -.044), (0, -.066), (-.024, -.044), (-.032, -.024), (-.026, -.010), (-.012, -.008)]; pl(K, liso(MA0, MA1))
    if que == 'chapa': c = p + D*.038; m.gema(c, o, .0310, .0050, OR1, 'Oro', n=16, h2=.0050); m.gema(c, -o, .0310, .0050, OR2, 'Oro', n=16, h2=.0050); f = lambda x, y, h=0.0: c + la*x + Y*y + o*(.0052 + h); letrero(m, f, '๘', .030, MO3, 'Tinta', .0012, y0=-.013, gordo=.0008)
COLLARES = ((58, 'chapa', '#54331c', 0), (78, 'cascabel', '#3a4152', 1), (99, 'hueso', '#2a2522', 0))
def collares(m):
    """Tres collares de cuero y fierro: cada uno se lo entregó, de la mano, el que perdió."""
    for i, (a, que, h, fila) in enumerate(COLLARES):
        s = 1 if a > 0 else -1; p = _cint(a, .905, .050 + .010*fila); D = uni(_pierna_short(s, abs(a)/360, .74, .062 + .012*fila) - p); o = V(p[0], 0, p[2]); o = uni(o - D*np.dot(o, D)); la = uni(np.cross(-D, o)); n_ = f'Collar{i}'; m.pieza(n_, p, 'Cadera'); cuelga(n_, p, D*.24, (2.4, 2.1, 2.6, 2.3, 2.5)[i], .20, 50, .5, .10, 0); aro(m, p + D*.004, la, .0190, .0066, OR2, 'Oro', n=14, n2=7)
        c = rgb(h); r = .068 - .003*fila; ce = p + D*(.014 + r) + o*.006; inc = uni(o*.96 + la*(.16 if i % 2 else -.14)); S_ = uni(np.cross(-D, inc)); U_ = np.cross(inc, S_); S0 = []          # apoyado en la falda del short, que se abre
        for k in range(27):
            g = TAU*k/26; e = S_*math.sin(g) + U_*math.cos(g); q = ce + e*r; S0.append(np.array([q + e*x + inc*z for x, z in ((-.0056, -.0180), (.0040, -.0190), (.0068, 0), (.0040, .0190), (-.0056, .0180))]))
        m.loft(S0, lambda u, k, q, n, c=c: mz(c*.55, c, lim_(.55 + .6*float(n[1])))*(1.0 if k != 4 else .6), 'Piel', (False, False), jit=.04)
        for k in range(20): g = TAU*(k + .5)/20; e = S_*math.sin(g) + U_*math.cos(g); t = uni(np.cross(inc, e)); [m.tubo([ce + e*(r + .0074) + inc*z - t*.0056, ce + e*(r + .0074) + inc*z + t*.0056], [.0016, .0016], BL0, 'Tela', n=4, jit=0) for z in (-.0122, .0122)]          # el pespunte
        aro(m, ce - U_*(r + .008), S_, .0125, .0040, OR1, 'Oro', n=12, n2=6); _dije(m, que, ce - U_*(r + .018) + o*.010, o, la, D)

def ropa(m):
    cuelga('Pincel', B.PUNTA_COLA, B.DK*B.L_PIN, 4.6, .32, 30, .6, .10, 0)
    short(m); pano_cuadros(m); cuerdas(m, 'D', 1, (CU0, CU1, CU2), 8.4, .14, CU0); cuerdas(m, 'I', -1, (OS0, OS1, OS2), 7.8, .20, OS0); tobilleras(m); brazaletes(m); collares(m)
