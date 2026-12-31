"""Lo que lleva puesto Nin. Todo es de peleador y nada es adorno: las manos amarradas con soga hasta el codo y nudos en los nudillos, el short de satén rajado de tantas peleas,
el mongkhon con la piedra negra que le da el nombre, un collar de tubos de bronce con un colmillo, y los brazaletes de los rivales que derribó.

En el Muay Thai el mongkhon lo saca el maestro antes de pelear. Él ya no tiene maestro: se lo saca solo. Letras de verdad: มวยไทย (muay thai) y นิล (Nin).
"""
import math
import numpy as np
from pantera_formas import *
from pantera_cara import LADOS, HC, cara_, CAB
import pantera_cuerpo as B
from pantera_cuerpo import TOR, en_tronco, en_brazo, en_pierna, espejo, HOM, COD, MUN, CAD, ROD, TOB, EM, MBR, MPI
from blando import marco3

VE0, VE1, VE2, VE3 = C_('#eddcbb', '#b03029', '#531519', '#1d090b')          # el paño a cuadros: rojo viejo y negro
def ribete_(m, P, r, col=ORO, mat='Oro', n=8, cierra=False):
    P = [np.asarray(q, float) for q in P]; P = P + [P[0]] if cierra else P; R_ = [r]*len(P)
    if not cierra: R_[0] = R_[-1] = r*.4
    m.tubo(P, R_, col, mat, n=n, jit=.02, tapas=(not cierra, not cierra))
PA = {}

# ------------------------------------------------------------------------------ short
YP0, YP1 = .940, 1.022                                          # la pretina
HEM = {l: V(s*.196, .600, .012) for l, s in LADOS}              # centro del ruedo de cada pierna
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
RAJA = ((16, .070), (18, .034), (31, .060), (4, .046), (43, .040), (24, .036))          # (columna, alto): donde se rompió el ruedo
def _pierna_short(s, j, u, h=0.0, pliegue=1.0):
    """Punto del short: j = vuelta (0 a 1; 0 = adelante al medio, .25 = afuera, .5 = atrás al medio, .5 a 1 = por dentro), u = 0 en la pretina, 1 en el ruedo."""
    y = YP0 + .004 - u*(YP0 - HEM['D'][1]); w = suave(lim_((u - .26)/.42))
    if j <= .5: arr = _cint(math.degrees(TAU*j)*1.0, y, h); arr[0] = max(arr[0], .0)
    else: q = (j - .5)/.5; z0, z1 = _cint(180, y, h)[2], _cint(0, y, h)[2]; arr = V(.004, y, z0 + (z1 - z0)*q)
    ang = TAU*j; r0 = mz(.176, .246, u**1.05); on = pliegue*(.0260*math.sin(ang*7 + .6) + .0125*math.sin(ang*3 + 1.9))*max(0, u - .20)**1.05; c = V(mz(.150, HEM['D'][0], u), y, mz(-.004, HEM['D'][2], u)); aba = c + V(math.sin(ang)*(r0*1.02 + on + h), 0, math.cos(ang)*(r0*1.0 + on + h))
    aba[0] = max(aba[0], .008 + .016*w); p = mz(arr, aba, w); q_ = float(MPI['D'](p)); p = p + (uni(V(p[0] - .16, 0, p[2]))*(.018 + h - q_) if q_ < .018 + h and j < .52 else 0); y2 = p[1] + (.066*max(0.0, 1 - abs(j - .25)/.085) + max(q_*max(0.0, 1 - abs((j*NCO - k_*s + NCO/2) % NCO - NCO/2)) for k_, q_ in RAJA))*lim_((u - .72)/.28); return V(p[0]*s, y2, p[2])          # el tajo del costado: el ruedo sube afuera
def peso_short(l, s):
    c = HEM[l]
    def q(P):
        P = np.asarray(P, float); u = np.clip((YP0 - P[:, 1])/(YP0 - c[1]), 0, 1); a = np.clip((u - .10)/.45, 0, 1); a = a*a*(3 - 2*a); b = np.clip((u - .52)/.48, 0, 1); b = b*b*(3 - 2*b)*.80; d = P - np.array([c[0], 0, c[2]]); r = np.maximum(1e-6, np.hypot(d[:, 0], d[:, 2])); cx, cz = d[:, 0]*s/r, d[:, 2]/r
        k = np.stack([np.clip(cz, 0, 1)**2, np.clip(cx, 0, 1)**2, np.clip(-cz, 0, 1)**2, np.clip(-cx, 0, 1)**2], 1); k /= k.sum(1, keepdims=True); W = np.concatenate([(1 - a)[:, None], (a*(1 - b))[:, None], (a*b)[:, None]*k], 1); return ['Cadera', 'Muslo' + l] + [f'Ruedo{l}{i}' for i in range(4)], W
    return q
RUEDO = {}
def short(m):
    """Satén rojo con tajo a los costados, flamas bordadas en oro que suben del ruedo, rajaduras, un parche cosido a mano y la pretina negra con las letras."""
    for l, s in LADOS:
        for i, j in enumerate((0, .25, .5, .75)): p = _pierna_short(s, j, .86); m.pieza(f'Ruedo{l}{i}', p, 'Muslo' + l); RUEDO[l, i] = p
        m.pieza('Short' + l, B.CA, 'Cadera'); m.blandas['Short' + l] = peso_short(l, s); J_ = [k/NCO for k in range(NCO)]; U_ = np.linspace(0, 1, NFI); P = np.array([[_pierna_short(s, j, u) for j in J_] for u in U_]); ce = lambda c, s=s: V(c[0] - s*.15, 0, c[2])
        franja = lambda v: abs(v - .25) < .046
        malla(m, P, lambda c, n, u, v: (violeta(c, n) if franja(v) else saten(c, n)), 'Saten', cv=True, ref=ce, jit=.03); malla(m, np.array([[_pierna_short(s, j, u, -.008) for j in J_] for u in U_[2:]]), lambda c, n, u, v: mz(FU4, FU3, .6), 'Saten', cv=True, ref=ce, jit=.04, dentro=True)
        for dj in (-.047, .047): ribete_(m, [_pierna_short(s, .25 + dj, u, .004) for u in np.linspace(.02, 1, 12)], .0078)
        ribete_(m, [_pierna_short(s, j, 1.0, .000) for j in np.arange(0, 1, 1/(NCO*2))], .0135, cierra=True); ribete_(m, [_pierna_short(s, j, .900, .004) for j in np.linspace(.305, .985, 40)], .0060); ribete_(m, [_pierna_short(s, j, .900, .004) for j in np.linspace(.0, .195, 14)], .0060)
        # flamas bordadas: una grande adelante, dos al lado y otras atrás. Relleno de oro mate y el contorno en cordón
        g = lambda j0, u0: (lambda x, y, h=0.0, s=s: _pierna_short(s, (j0 + x/1.45) % 1, u0 - y/(YP0 - HEM['D'][1]), .002 + h))
        for j0, k, sg in ((.110, .165, 1), (.035, .112, 1), (.158, .088, -1), (.950, .096, 1), (.385, .165, -1), (.460, .112, -1), (.345, .086, 1), (.545, .090, -1)):
            f = g(j0, .875); C1 = [(x*.62, y) for x, y in flama(0, 0, k, sg)]; mancha(m, f, C1, oro, 'Tatuaje', .0040, centro=(0, k*.34)); mancha(m, f, [(x*.62, y + k*.10) for x, y in flama(0, 0, k*.50, sg)], lambda c, n: mz(FU3, FU2, .6), 'Saten', .0060, centro=(0, k*.10 + k*.50*.34)); ribete_(m, [f(x, y, .0055) for x, y in C1], .0042, n=6, cierra=True)
        if s < 0:          # el parche
            f = g(.118, .44); mancha(m, f, [(-.040, -.034), (.035, -.041), (.042, .032), (-.035, .040)], lambda c, n: mz(FU4, FU3, .7), 'Tela', .0060)
            for x, y, w_, h_ in ((-.040, -.016, .0100, .0022), (-.038, .008, .0100, .0022), (-.036, .029, .0100, .0022), (.037, -.024, .0100, .0022), (.040, .000, .0100, .0022), (.041, .020, .0100, .0022), (-.016, .038, .0022, .0100), (.010, .036, .0022, .0100), (.026, -.040, .0022, .0100), (-.005, -.038, .0022, .0100), (-.027, -.036, .0022, .0100)): mancha(m, f, [(x - w_, y - h_), (x + w_, y - h_), (x + w_, y + h_), (x - w_, y + h_)], CU1, 'Tela', .0090)
    # pretina
    m.pieza('Pretina', B.CA, 'Cadera'); m.blandas['Pretina'] = B.peso_tronco; A_ = [360*k/56 for k in range(56)]; Y_ = (YP0 - .004, YP0 + .003, YP0 + .012, (YP0 + YP1)/2, YP1 - .012, YP1 - .003, YP1 + .002); ho = (.002, .012, .0165, .0175, .0165, .012, .000); pr = lambda a, y, h=0.0: _cint(a, y, h + .0165)
    malla(m, np.array([[_cint(a, y, h) for a in A_] for y, h in zip(Y_, ho)]), lambda c, n, u, v: violeta(c, n), 'Saten', cv=True, ref=lambda c: V(c[0], 0, c[2]), jit=.03); [ribete_(m, [_cint(a, y, .0150) for a in A_], .0095, cierra=True) for y in (YP0, YP1)]
    letrero(m, lambda x, y, h=0.0: pr(math.degrees(x/.225), (YP0 + YP1)/2 + y, h), 'มวยไทย', .0470, oro, 'Oro', .0070, y0=-.0235, gordo=.0012, paso=.030)
    letrero(m, lambda x, y, h=0.0: pr(180 + math.degrees(x/.225), (YP0 + YP1)/2 + y, h), 'นิล', .0470, oro, 'Oro', .0070, y0=-.0255, gordo=.0012, paso=.030)

# ------------------------------------------------------------------------------ paño a cuadros, amarrado a la cadera izquierda
def pano_cuadros(m):
    """El pha khao ma: sirve de faja, de toalla y de almohada."""
    m.pieza('Faja', B.CA, 'Cadera'); m.blandas['Faja'] = B.peso_tronco; A_ = [360*k/48 for k in range(48)]; yb = lambda a: .914 - .022*math.sin(math.radians(a + 20)); cua = lambda i, j: (VE2, VE1, VE0, VE2)[(i % 2)*2 + (j % 2)]
    F_ = np.array([[_cint(a, yb(a) + dy + .004*math.sin(math.radians(5*a) + 2*i), h + .004*math.sin(math.radians(7*a) + i)) for a in A_] for i, (dy, h) in enumerate(((-.034, .014), (-.024, .032), (-.006, .040), (.010, .036), (.022, .030), (.032, .014)))]); malla(m, F_, lambda c, n, u, v: mz(cua(int(u*5), int(v*48)), VE3, .30*lim_(.3 - float(n[1]))), 'Tela', cv=True, ref=lambda c: V(c[0], 0, c[2]), jit=.05)
    a0 = -46.0; k = _cint(a0, yb(a0), .046); o = uni(V(k[0], 0, k[2])); la = uni(np.cross(Y, o)); bola(m, k, (.044, .040, .036), lambda u, i, c, n: mz(cua(int(u*6), i), VE3, .25*lim_(.3 - float(n[1]))), 'Tela', n=12, eje=la, jit=.05)
    for q, (dx, gi, L, w) in enumerate(((-.018, .10, .118, .056), (.024, -.16, .100, .050))):          # las dos puntas: tres tramos cada una
        p = k + la*dx - Y*.018 + o*.006; d = uni(-Y + la*gi + o*.16)
        for i in range(3):
            n_ = f'Pano{q}{i}'; m.pieza(n_, p, 'Faja' if i == 0 else f'Pano{q}{i - 1}'); PA[q, i] = (p, d*L); W = lambda t, i=i, w=w: w*(.55 + .45*min(1, (i + t)/1.0))*(1 + .10*(i + t)); T = np.linspace(-.04, 1.02, 6); X_ = np.linspace(-1, 1, 9); G = np.array([[p + d*L*t + la*W(t)*x + o*(.017*math.sin(x*3.4 + q)*min(1, i + t) - .006*q) for x in X_] for t in T]); N = np.array([[uni(o - la*.35*math.cos(x*3.4 + q)) for x in X_] for _ in T])
            pano(m, G, N, .0065, lambda c, n, u, v, i=i: mz(cua(int(u*5) + i*5, int(v*8)), VE3, .20*lim_(.2 - float(n[1]))), 'Tela', dorso=lambda c, n, u, v, i=i: mz(cua(int(u*5) + i*5, int(v*8)), VE3, .35), jit=.05)
            if i == 2: [m.mechon(p + d*L*1.0 + la*W(1)*x + o*(.017*math.sin(x*3.4 + q)), d, .040, .0066, .0042, VE0, VE1, arriba=o, mat='Tela', perfil=((0, 1), (1, .3))) for x in np.linspace(-.92, .92, 10)]
            p = p + d*L

# ------------------------------------------------------------------------------ sogas en las manos (kard chuek)
COLA_C = {}
def cuerdas(m, l, s, col, vueltas, t0, nudo, r=.0172):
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
    p = en_brazo(l, s, 1 + t0 + .03, 300, r); d = uni(V(s*.25, -1, -.25)); L = .092
    for i in range(3):
        n_ = f'Hebra{l}{i}'; m.pieza(n_, p, 'Antebrazo' + l if i == 0 else f'Hebra{l}{i - 1}'); COLA_C[l, i] = (p, d*L); soga(m, [p + d*L*u for u in (-.06, .25, .5, .75, 1.04)], r*.80, col, paso=6.0, tapas=False)
        if i == 2: bola(m, p + d*L*.72, r*1.30, lambda u, k, c, nn: mz(nudo*.7, nudo, lim_(.5 + .6*float(nn[1]))), 'Cuerda', n=9); [m.mechon(p + d*L*.90, uni(d + V(math.cos(a), 0, math.sin(a))*.30), .058, .0066, .0050, col[0], col[-1], arriba=V(math.cos(a), 0, math.sin(a)), mat='Cuerda', perfil=((0, 1), (.6, .9), (1, .3))) for a in (TAU*k/8 for k in range(8))]
        p = p + d*L

# ------------------------------------------------------------------------------ prajioud, tobilleras y mongkhon
CINTA = {}
def prajioud(m, l, s, cols, tela):
    """Brazalete torcido, con dos puntas que flamean."""
    m.act = 'Brazo' + l; t0 = .560
    for dt, r in ((-.044, .0138), (.044, .0138)): soga(m, [en_brazo(l, s, t0 + dt, g, .0095) for g in np.linspace(0, 360, 31)[:-1]], r, cols, paso=5.4, cierra=True, mat='Tela')
    soga(m, [en_brazo(l, s, t0, g, .0190) for g in np.linspace(0, 360, 31)[:-1]], .0125, cols[::-1], paso=5.4, cierra=True, mat='Tela'); k = en_brazo(l, s, t0, 8, .030); o = uni(k - en_brazo(l, s, t0, 188, .0)); bola(m, k, (.0250, .0225, .0215), tela, 'Saten', n=10, eje=Y)
    for q, (dx, gi) in enumerate(((.014, .20), (-.014, -.12))):
        p = k + Z*dx + o*.006; d = uni(-Y + o*.38 + Z*gi); L = (.086, .072)[q]
        for i in range(3):
            n_ = f'Cinta{l}{q}{i}'; m.pieza(n_, p, 'Brazo' + l if i == 0 else f'Cinta{l}{q}{i - 1}'); CINTA[l, q, i] = (p, d*L); la = uni(np.cross(d, o)); w = (.0120, .0180, .0200)[i]; w2 = (.0180, .0200, .0180)[i]; T = np.linspace(-.05, 1.03, 5); G = np.array([[p + d*L*t + la*mz(w, w2, lim_(t))*x + o*.005*math.sin(t*3 + i) for x in (-1, 0, 1)] for t in T])
            if i == 2: G[-1, 1] = G[-1, 1] - d*L*.30          # cola de golondrina
            pano(m, G, np.tile(o, (5, 3, 1)), .0050, lambda c, n, u, v: tela(0, 0, c, n), 'Saten', dorso=lambda c, n, u, v: tela(0, 0, c, n)*.7, jit=.05); p = p + d*L
def tobilleras(m):
    s = 1; l = 'D'; m.act = 'Canilla' + l; soga(m, [en_pierna(l, s, 1.745 + .215*u + .004*math.sin(TAU*4.7*u), 360*4.7*u, .0130) for u in np.linspace(0, 1, 120)], .0145, (CU0, CU1, CU2), paso=6.0)
    s = -1; l = 'I'; m.act = 'Canilla' + l; ta = lambda t, g, h=0.0: en_pierna(l, s, t, g, .0135 + h); malla(m, np.array([[ta(t, 360*k/24, h) for k in range(24)] for t, h in ((1.660, -.010), (1.668, .000), (1.72, .003), (1.78, .001), (1.84, .003), (1.90, .004), (1.955, .006), (1.965, -.006))]), lambda c, n, u, v: saten(c, n)*(1.0 if int(v*24) % 2 else .92), 'Tela', cv=True, ref=lambda c: V(c[0] - espejo(TOB, s)[0], 0, c[2] - (-.045 + .08*lim_((c[1] - .14)/.35))), jit=.04)
    for t in (1.680, 1.945): ribete_(m, [ta(t, 360*k/28, .005) for k in range(28)], .0090, cierra=True)
    g = lambda x, y, h=0.0: ta(1.822 - y/.37, 90 + math.degrees(x/.090), .004 + h); mancha(m, g, luna(.032, 0, .010), oro, 'Oro', .005, centro=(0, -.017))
CM = HC + V(0, .020, -.018); MK = {}
def _aro_mk(g, h=0.0):
    """El aro del mongkhon: apoyado en la frente, sobre las cejas; pasa delante de las orejas y baja hacia la nuca por dentro de la melena."""
    q = (g + 180) % 360 - 180; e = float(np.interp(abs(q), (0, 16, 32, 46, 60, 76, 94, 130, 180), (51, 50, 45, 36, 27, 19, 13, 5, 0))); return cara_(g, e, .016 + h)
def mongkhon(m, madre='Cabeza', nombre='Mongkhon'):
    """La corona de los peleadores: cordón torcido, bandas de oro y una cola tiesa atrás. Se lo saca él mismo y lo cuelga del poste: esa es la señal de que empezó la pelea."""
    c = CM; m.pieza(nombre, c, madre); G = np.linspace(0, 360, 73)[:-1]; P = [_aro_mk(g) for g in G]; soga(m, P, .0240, (FU2, OR1, VI1), paso=5.0, n=12, hondo=.22, cierra=True, mat='Saten')
    for g in (0, 30, -30, 58, -58, 92, -92, 140, -140):
        p = _aro_mk(g); d = uni(_aro_mk(g + 3) - _aro_mk(g - 3)); aro(m, p - d*.014, d, .0275, .0058, OR1, 'Oro', n=16, n2=7); aro(m, p + d*.014, d, .0275, .0058, OR1, 'Oro', n=16, n2=7); S_, N_ = marco(d, Y); m.loft([np.array([p + d*x + (S_*math.cos(a) + N_*math.sin(a))*.0268 for a in (TAU*k/16 for k in range(16))]) for x in (-.014, .014)], VIOLETA, 'Saten', (False, False), jit=.03)
    p = _aro_mk(0, .026); n = uni(p - HC + V(0, -.05, .06)); m.gema(p + n*.004, n, .0290, .0190, rgb('#2a2f55'), 'Gema', n=9, arriba=Y, aplana=1.15, jit=.10); aro(m, p + n*.002, n, .0300, .0072, OR1, 'Oro', n=18, n2=7)          # nin: la piedra negra, con su estrella de oro
    ey = uni(Y - n*np.dot(Y, n)); ex = np.cross(ey, n); f = lambda x, y, h=0.0: p + ex*x + ey*y + n*(.0236 - 11*(x*x + y*y) + h); [tinta(m, f, B._gira(B._lanza(0, .0080, .0052, .0170 if k % 2 == 0 else .0110), 45*k), centro=None, h=.0012) for k in range(8)]
    # la cola de atrás
    b = _aro_mk(180, .010); d = uni(V(0, .66, -1)); L = .160; m.pieza(nombre + 'Cola', b, nombre); MK['cola'] = (b, d*L*1.6)
    soga(m, [b + d*L*u for u in np.linspace(-.12, 1.0, 6)], .0210, (FU2, OR2, VI1), paso=4.6, n=12, mat='Saten'); e = b + d*L; [aro(m, b + d*L*u, d, .0238, .0060, OR1, 'Oro', n=14, n2=6) for u in (.02, .50, .98)]; bola(m, e + d*.012, .0225, ORO, 'Oro', n=10, eje=d)
    for k in range(13): a = TAU*k/13; o = uni(np.cross(d, X)*math.cos(a) + X*math.sin(a)); m.mechon(e + d*.020, uni(d + o*.42), .108, .0082, .0058, FU4, FU2 if k % 2 else OR2, arriba=o, dobla=-Y*.46, mat='Saten', perfil=((0, .8), (.5, 1), (1, .3)))
def cuenta(m, p, d, r, col=CU2, mat='Marfil'): bola(m, p, (r, r*.86, r), col if callable(col) else (lambda u, k, c, n: mz(col*.6, col, lim_(.5 + .6*float(n[1])))), mat, n=8, eje=d, filas=(-.9, -.3, .3, .9), jit=.05)
def colmillo(m, p, d, L, r, arriba=Z):
    """Un colmillo de trofeo con su casquete de oro."""
    d = uni(d); S0 = []
    for u, k in ((0, 1), (.18, 1.02), (.40, .88), (.62, .66), (.82, .38), (.95, .14), (1, .01)): c = p + d*L*u + uni(arriba)*.24*L*u*u; S_, N_ = marco(d + uni(arriba)*.48*u, arriba); S0.append(ovalo(c, S_, N_, r*k, r*k*.90, n=9, p=2))
    m.loft(S0, lambda u, k, c, n: mz(MF1, MF0, .3 + .7*u), 'Marfil', (True, False), jit=.03); m.loft([ovalo(p + d*t, *marco(d, arriba), r*k, r*k, n=12, p=2) for t, k in ((-.6*r, .55), (-.35*r, 1.08), (.55*r, 1.16), (.75*r, .90))], ORO, 'Oro', jit=.03)
def colgantes(m, madre):
    """Junto a la sien: tres hilos con cuentas de hueso y madera, y un colmillo chico."""
    p = _aro_mk(58, .026); n = uni(V(.80, .05, .55)); aro(m, p + n*.004, n, .0165, .0056, OR2, 'Oro', n=12, n2=6)
    for q, (dz, L) in enumerate(((-.016, 5), (.002, 7), (.020, 4))):
        b = p - Y*.014 + V(-.5*dz, 0, dz) + n*.010; m.pieza(f'Ramo{q}', b, madre); MK['ramo', q] = (b, -Y*L*.0205); m.tubo([b, b - Y*.0205*L], [.0024, .0024], NE4, 'Cuerda', n=5)
        for i in range(L): cuenta(m, b - Y*(.010 + .0200*i), Y, .0094, (CU1, VI0, FU2)[(i + q) % 3])
        colmillo(m, b - Y*(.006 + .0205*L), -Y, .044, .0092) if q == 1 else cuenta(m, b - Y*(.012 + .0200*L), Y, .0074, OR2, 'Oro')

# ------------------------------------------------------------------------------ collar de tubos de bronce
GU_ = {}
def _collar(u):
    """Recorrido del collar: por la nuca, sobre los trapecios, y baja al pecho en punta. u = 0 a 1 (0 = adelante abajo)."""
    a = TAU*u; q = abs(math.sin(a/2)); p = V(.215*math.sin(a), 1.318 + .330*q**1.25, .235*math.cos(a) - .012)
    for _ in range(6): d = float(TOR(p)); p = p + uni(TOR.normal(p) + V(0, .10, 0))*max(0.0, .028 - d)
    return p
def _suave(P, vueltas=14, sep=.026):
    """Alisa un recorrido cerrado sin dejar que se meta en el cuerpo."""
    for _ in range(3):
        for _ in range(vueltas): P = (np.roll(P, 1, 0) + 2*P + np.roll(P, -1, 0))/4
        P = np.array([p + uni(TOR.normal(p) + V(0, .06, 0))*max(0.0, sep - float(TOR(p))) for p in P])
    return P
def collar(m):
    """Cordón negro con diez tubos de bronce grabados y, al medio, el colmillo más grande que le ha tocado sacar."""
    [m.pieza(n_, B.PE if h_ == 'Pecho' else B.CU, h_) for n_, h_ in (('GuiPecho', 'Pecho'), ('GuiCuello', 'Cuello'))]; m.blandas['Guirnalda'] = peso_collar; m.pieza('Guirnalda', B.PE, 'Pecho')
    Q_ = _suave(np.array([_collar(u) for u in np.linspace(0, 1, 121)[:-1]])); Q_ = np.concatenate([Q_, Q_[:1]]); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q_, axis=0), axis=1))]); LT = L_[-1]; en = lambda x: np.array([np.interp(x % LT, L_, Q_[:, i]) for i in range(3)]); GU_['punta'] = Q_[0]
    soga(m, [en(LT*k/80) for k in range(80)], .0105, (NE3, VI0, NE3), paso=5.5, n=8, cierra=True)
    for s in (1, -1):
        for k in range(5):
            x = s*(.050 + .070*k); p, d = en(x), uni(en(x + .004) - en(x - .004)); S_, N_ = marco(d, Y); r = .0205 - .0012*k; q = lambda t, f, p=p, S_=S_, N_=N_, d=d, r=r: ovalo(p + d*t, S_, N_, r*f, r*f, n=14, p=2); m.loft([q(-.0285, .80), q(-.0285, 1.12), q(-.0225, 1.12), q(-.0215, .92), q(.0215, .92), q(.0225, 1.12), q(.0285, 1.12), q(.0285, .80)], ORO, 'Oro', jit=.04)
            [aro(m, p + d*t, d, r*.95, .0024, OR3, 'Oro', n=14, n2=5) for t in (-.010, 0, .010)]; cuenta(m, en(x + s*.0355), d, .0135, FU3 if k % 2 else CU3)
def peso_collar(P): q = np.clip((np.asarray(P, float)[:, 1] - 1.52)/.12, 0, 1)*.5; return ['GuiPecho', 'GuiCuello'], np.stack([1 - q, q], 1)
def pendiente(m):
    """El colmillo del centro: cuelga suelto y se balancea."""
    p = GU_['punta'] + V(0, -.006, .014); m.pieza('Borla', p, 'Pecho'); GU_['Borla'] = (p, -Y*.16); aro(m, p - Y*.008, X, .0135, .0056, OR1, 'Oro', n=12, n2=6); colmillo(m, p - Y*.034, uni(V(0, -1, .06)), .132, .0275); [cuenta(m, p + V(s*.030, -.012, 0), X, .0125, FU3) for s in (1, -1)]

# ------------------------------------------------------------------------------ lo que cuelga del cinturón
RIVALES = ('#3f78c4', '#ece2cb', '#e8ae30', '#3f9a58', '#7f4aac', '#e0702a', '#34343f')
def trofeos(m):
    """Los brazaletes de los que perdieron. No los colecciona por maldad: para que nadie diga que no pelearon."""
    p = _cint(70, .905, .046); o = uni(V(p[0], 0, p[2])); la = uni(np.cross(Y, o)); m.pieza('Trofeos', p, 'Cadera'); GU_['Trofeos'] = (p, -Y*.22); aro(m, p - Y*.006, la, .0220, .0075, OR2, 'Oro', n=14, n2=7)
    for i, h in enumerate(RIVALES):
        c = rgb(h); ce = p - Y*(.084 + .023*i) + o*(.022 + .017*(i % 2)) + la*((i*2) % 5 - 2)*.0240; e = uni(o*(.9 - .3*(i % 3)) + la*math.cos(i*2.3) + Y*.35*math.sin(i*1.7)); S_, N_ = marco(e, Y); r = .068 + .007*(i % 3); soga(m, [ce + (S_*math.cos(g) + N_*math.sin(g))*r for g in np.linspace(0, TAU, 25)[:-1]], .0138, (c, mz(c, NE4, .50), mz(c, VN0, .45)), paso=5.2, cierra=True, mat='Tela')
        b = ce - N_*r*np.sign(N_[1] or 1); [m.mechon(b, uni(-Y + la*(.22*k + .12*math.sin(i)) + o*.10), .096 - .008*k, .0140, .0046, mz(c, NE4, .30), c, arriba=o, dobla=-Y*.1, mat='Tela', perfil=((0, .8), (.6, 1), (1, .6))) for k in (-.7, .8)]
def soga_cola(m):
    """La punta de la cola, amarrada con la misma soga que las manos: también pega."""
    for i in (9, 10):
        m.act = f'Cola{i}'
        for q in range(5): t = (i + (q + .5)/5)/B.NK; soga(m, [B.en_cola(t + .003*math.sin(math.radians(g)), g, .0095) for g in np.linspace(0, 360, 19)[:-1]], .0138, (FU2, VI1, FU3), paso=5.6, cierra=True)

def ropa(m):
    short(m); pano_cuadros(m); cuerdas(m, 'D', 1, (CU0, CU1, CU1), 8.6, .16, CU0); cuerdas(m, 'I', -1, (FU2, VI1, FU3), 7.6, .24, FU2); tobilleras(m); soga_cola(m)
    prajioud(m, 'D', 1, (FU2, OR1, VI1), SATEN); prajioud(m, 'I', -1, (VI1, OR1, FU2), lambda u, k, c, n: violeta(c, n)); collar(m); pendiente(m); trofeos(m)
