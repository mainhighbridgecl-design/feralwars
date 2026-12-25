"""El arquero nuevo del equipo de mascotas: tres diseños grandes para elegir, todavía sin animación.

    centauro   el ciervo centauro: cuerpo de ciervo adulto, torso de guerrero, arco largo y una capa hecha de plumas de garza
    jinete     un gran ciervo dorado con un nido en el lomo; arriba va «montada», la misma garza sin polluelo en el carcaj
    garza      la garza arquera, de pie en una pata, que dispara sus propias plumas

El cuerpo es una sola piel (carne.py). Lo que el modelo le cuenta al sombreador está en juego3d/mascotas/arquero/piel_arquero.gdshader.
Ejes: y arriba, +z adelante; R = +x. Uso: python3 herramientas/arquero.py centauro|jinete|montada|garza salida.glb [detalle]
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from carne import Carne, Esculpido, s_normal

TAU = 2*math.pi; X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
C = {k: rgb(v) for k, v in dict(
    LO='#7a3a1c', MA='#b8622d', FL='#dc9450', OS='#3a2019', CR='#fbeacb', CR1='#d9b98a',                 # pelaje: lomo, medio, flanco, patas oscuras, crema
    PE0='#fff0cf', PE1='#e8b96a', PE2='#a8602c',                                                            # la melena, de la punta a la raíz
    AS0='#4a2e20', AS1='#8a5f3c', AS2='#c9a06a', AS3='#f4e6c4',                                             # astas
    U0='#4a3a38', U1='#1c1417', NE0='#5a4650', NE1='#1c1319', PES='#24130f', RO0='#f2b8aa', RO1='#c27266', BO='#5a2a26',
    VE0='#48b98a', VE1='#1f7d5e', VE2='#0f4a3b', VE3='#0a2f29', HO0='#a9dc5c', HO1='#4fa045', HO2='#226338',  # verdes de la ropa y de las hojas
    OR0='#ffe08a', OR1='#f0b43c', OR2='#a86a1c', CU0='#a8683a', CU1='#6e3d20', CU2='#3d2014',                 # oro y cuero
    CO0='#ff7a66', CO1='#e02c42', CO2='#8a0f30', AZ0='#cfe6f4', AZ1='#8fb4d2', AZ2='#4a6f96',                 # copihue, azules de garza
    G0='#ffffff', G1='#e6eef6', G2='#aebfd2', G3='#5d7391', G4='#2b3850', PI0='#ffc94e', PI1='#f08a26', ES='#ffd65a').items()}
LISO = dict(suav=.95, pliegue=70, mezcla=.8); NEG = rgb('#1a2233')

def mzc(*K):
    """Degradado de varios colores: K = [(dónde, color)...]; devuelve f(t arreglo) -> colores."""
    t = np.array([k[0] for k in K]); Q = np.array([k[1] for k in K]); return lambda x: np.stack([np.interp(x, t, Q[:, j]) for j in range(3)], 1)
def sm(a, b, x): u = np.clip((np.asarray(x, float) - a)/(b - a), 0, 1); return u*u*(3 - 2*u)
def fina(P, n=40):
    P = [np.array(p, float) for p in P]; k = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a)**.5 for a, b in zip(P, P[1:])])]); return np.array([curva(list(zip(k, P)), t) for t in np.linspace(0, k[-1], n)])
def dlin(P, L):
    """Distancia a una línea de puntos, y por dónde de su largo (0 a 1)."""
    P, L = np.asarray(P, float), np.asarray(L, float); g = np.linalg.norm(np.diff(L, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(g)])/g.sum(); d = np.full(len(P), 9.0); u = np.zeros(len(P))
    for i in range(len(L) - 1):
        a, b = L[i], L[i + 1]; t = np.clip(((P - a) @ (b - a))/max(1e-12, (b - a) @ (b - a)), 0, 1); q = np.linalg.norm(P - a - t[:, None]*(b - a), axis=1); m = q < d; d[m] = q[m]; u[m] = (s[i] + (s[i + 1] - s[i])*t)[m]
    return d, u
def riel(P, S):
    """Para una línea P con su lado S: f(Q) -> cuánto se aparta cada punto hacia ese lado."""
    P, S = np.asarray(P, float), np.asarray(S, float); u = np.linspace(0, 1, len(P)); g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); g = g/g[-1]
    def f(Q): Q = np.asarray(Q, float); t = dlin(Q, P)[1]; I = lambda A: np.stack([np.interp(t, g, A[:, j]) for j in range(3)], 1); return ((Q - I(P))*I(S)).sum(1)
    return f
def en(o, R, e=1.0): return lambda p: np.asarray(o, float) + np.asarray(p, float)*e @ np.asarray(R).T


# ------------------------------------------------------------------ por dónde corre el pelo: cada pedazo de piel sigue la línea de su parte
class Peinado:
    def __init__(s, partes):
        """partes: [(línea de puntos, radio, hacia dónde es «arriba» en esa línea)]"""
        s.p = []
        for L, r, ar in partes:
            L = np.asarray(L, float); g = np.linalg.norm(np.diff(L, axis=0), axis=1); S = np.concatenate([[0], np.cumsum(g)]); t = [uni(L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)]) for i in range(len(L))]; F = [marco(x, ar) for x in t]; s.p.append((L, float(r), S, np.array([f[1] for f in F]), np.array([f[0] for f in F])))
    def __call__(s, P, T):
        c = P[T].mean(1); D = np.array([dlin(c, q[0])[0]/q[1] for q in s.p]); k = D.argmin(0); uv = np.zeros((len(T), 3, 2))
        for i, (L, r, S, A, B) in enumerate(s.p):
            m = np.flatnonzero(k == i)
            if not len(m): continue
            def lee(Q):
                d, u = dlin(Q, L); x = u*S[-1]; I = lambda M: np.stack([np.interp(x, S, M[:, j]) for j in range(3)], 1); v = Q - I(L); return x, np.arctan2((v*I(B)).sum(1), (v*I(A)).sum(1)), np.linalg.norm(v, axis=1)
            xc, ac, rc = lee(c[m]); rc = np.clip(rc, r*.6, r*1.5); bx = np.linspace(0, S[-1], 19); q = np.clip(np.searchsorted(bx, xc) - 1, 0, 17); med = np.array([np.median(rc[q == k]) if (q == k).any() else np.nan for k in range(18)]); ok = ~np.isnan(med); med = np.interp(np.arange(18), np.flatnonzero(ok), med[ok])          # el grosor de esa parte a lo largo: parejo para todos, así los triángulos vecinos comparten el dibujo
            for j in range(3): x, a, _ = lee(P[T[m, j]]); da = (a - ac + math.pi) % TAU - math.pi; uv[m, j] = np.stack([x + i*.37, (ac + da)*np.interp(x, (bx[:-1] + bx[1:])/2, med) + i*.61], 1)
        return uv


# ------------------------------------------------------------------ el cuerpo de ciervo adulto: pecho hondo, cintura recogida, patas largas y finas
def cuerpo(c, patas):
    c.huevo((0, .955, .075), (.168, .212, .250), k=.0); c.huevo((0, .945, -.190), (.150, .168, .290), k=.10); c.huevo((0, .990, -.455), (.160, .176, .200), k=.10); c.huevo((0, 1.060, .060), (.085, .090, .200), k=.09)          # tórax, vientre, grupa, cruz
    c.huevo((0, .900, .250), (.110, .150, .110), k=.08)          # la quilla del pecho
    c.par((.092, .885, .135), (.082, .200, .118), rx(-.18), k=.07); c.par((.094, .905, -.430), (.092, .212, .160), rx(.30), k=.07)          # hombros y ancas
    for q, L, R in patas: c.tubo(L, R, k=.055, n=34)
RAD_D = [.082, .066, .052, .047, .029, .0275, .036, .030, .026]; RAD_T = [.100, .092, .062, .049, .032, .0295, .038, .031, .027]
def patas_parado(alza=True):
    """Cada pata: (lado, puntos, radios). Con alza, la mano izquierda va en el aire, como quien marca el paso."""
    D = [(.108, .830, .125), (.130, .735, .115), (.133, .590, .160), (.129, .440, .188), (.127, .340, .182), (.126, .220, .176), (.125, .135, .172), (.125, .092, .196), (.125, .070, .208)]
    A = [(.108, .830, .125), (.132, .745, .170), (.136, .690, .300), (.132, .650, .425), (.130, .560, .418), (.129, .460, .388), (.128, .385, .362), (.128, .342, .352), (.128, .322, .345)]
    T = [(.100, .900, -.420), (.140, .790, -.345), (.146, .640, -.440), (.138, .490, -.565), (.134, .380, -.560), (.131, .240, -.535), (.130, .140, -.512), (.130, .094, -.486), (.130, .070, -.474)]
    T2 = [np.array(p) + (0, 0, .13*max(0, 1 - max(0, p[1] - .07)/.75)) for p in T]
    f = lambda L, q: np.array(L, float)*(q, 1, 1)
    return [(1, f(D, 1), RAD_D), (-1, f(A if alza else D, -1), RAD_D), (1, f(T, 1), RAD_T), (-1, f(T2, -1), RAD_T)]


# ------------------------------------------------------------------ la cabeza de ciervo, en su propio espacio: el cráneo en el origen, el hocico hacia +z
OJO = V(.0660, .0200, .0600); OJO_N = uni((.82, .04, .57)); R_OJO = .0400
OJ_C = dict(c=OJO, n=OJO_N, r=R_OJO, a=.0385, u=.0300, d=.0215, alza=.20)          # el del ciervo; la abertura en almendra: medio ancho, alto de arriba y de abajo
def ejes_ojo(q, oj=OJ_C): n = oj['n']*(q, 1, 1); ax = V(0, oj['alza'], -1); ax = uni(ax - n*np.dot(ax, n)); ay = np.cross(ax, n)*(1 if q < 0 else -1); return n, ax, ay          # hacia afuera, hacia la comisura de atrás, hacia arriba
def parpados(c, o, R, e, ab=OJ_C):
    """Los párpados son de la misma piel que la cabeza: una cáscara sobre el ojo, con una abertura en almendra."""
    for q in (1, -1):
        n, ax, ay = ejes_ojo(q, ab); cc = ab['c']*(q, 1, 1); r = ab['r']
        def f(P, n=n, ax=ax, ay=ay, cc=cc):
            d = (np.asarray(P) - o) @ R/e - cc; l = np.linalg.norm(d, axis=-1); x, y, z = d @ ax, d @ ay, d @ n; k = 1 - (x/ab['a'])**2; g = np.minimum(ab['u']*k - y, y + ab['d']*k); g = np.where(z > 0, g, -.02); return np.maximum(np.maximum(l - r*1.19, r*ab.get('dentro', .98) - l), np.maximum(g*.80, -z - r*.25))*e
        ce = o + R @ (cc*e); c.mete(f, ce - r*e*1.25, ce + r*e*1.25, .19*r*e)
def craneo(c, o, R, e):
    L = en(o, R, e); h = lambda p, r, G=None, k=.035, par=False, resta=False: [c.huevo(L(np.array(p)*(q, 1, 1)), np.array(r)*e, R @ (np.eye(3) if G is None else (G if q > 0 else np.diag([-1., 1, 1]) @ G @ np.diag([-1., 1, 1]))), k*e, resta) for q in ((1, -1) if par else (1,))]
    h((0, .004, -.004), (.094, .104, .118), k=.05); c.tubo([L((0, -.004, .060)), L((0, -.024, .140)), L((0, -.042, .215)), L((0, -.050, .275))], np.array([.074, .0560, .0450, .0410])*e, k=.05*e, aplana=(R @ X, .94), n=14)
    c.tubo([L((0, -.052, -.010)), L((0, -.078, .090)), L((0, -.083, .190)), L((0, -.080, .248))], np.array([.052, .037, .0270, .0215])*e, k=.030*e, aplana=(R @ X, .96), n=12)
    h((.050, -.026, .036), (.045, .054, .064), k=.03, par=True); h((.052, .054, .052), (.036, .018, .046), k=.026, par=True); h((.019, -.060, .272), (.0230, .0225, .0270), k=.016, par=True)
    h(OJO + OJO_N*.012, (.044, .042, .042), k=.010, par=True, resta=True); parpados(c, o, R, e)
    for q in (1, -1): c.tubo([L((q*.0480, -.0540, .135)), L((q*.0410, -.0630, .190)), L((q*.0330, -.0700, .245)), L((q*.0150, -.0730, .292)), L((0, -.0700, .300))], np.array([.0010, .0030, .0036, .0036, .0034])*e, k=.004*e, resta=True, n=18)          # la boca, con una sonrisa apenas
def ojos(m, o, R, e, iris=0, ab=OJ_C, borde='PES', pest=9, larga=1.0):
    """Ojos con línea y pestañas."""
    L = en(o, R, e); G = lambda v: R @ np.asarray(v, float); z_ = ab['r']/.040; e_ = e*z_
    for q in (1, -1):
        n, ax, ay = ejes_ojo(q, ab); cc = ab['c']*(q, 1, 1); s, t = marco(n, Y); r = ab['r']; na = 30; oj = lambda be, rr: np.array([L(cc + rr*(n*math.cos(be) + (s*math.cos(a) + t*math.sin(a))*math.sin(be))) for a in np.arange(na)*TAU/na]); bes = np.linspace(.0, 1.75, 11)[1:]
        uv = lambda P, v, cc=cc: ((np.asarray(P) - o) @ R/e - cc) @ v/(r*math.sin(.98))
        with m.con(suav=.98, grupo=f'ojo{q}', largo=lambda P, s=s, uv=uv: uv(P, s), canta=lambda P, t=t, uv=uv: uv(P, t), vuela=float(iris), par=3): m.manto([oj(.02, r)] + [oj(b, r) for b in bes], (1, 1, 1), mat='Mojado', fuera=lambda p: L(cc), cerrado=True, jit=0)
        for ce, rx_, ry_ in ((uni(n + ax*.26 + ay*.36), .250, .205), (uni(n - ax*.30 - ay*.26), .115, .095)):
            s2, t2 = marco(ce, t)
            with m.con(suav=0, par=7): m.loft([np.array([L(cc + (r*1.012 + .0008*(1 - f))*uni(ce + (s2*math.cos(a)*rx_ + t2*math.sin(a)*ry_)*f)) for a in np.arange(12)*TAU/12]) for f in (1.0, .55, .02)], (1, 1, 1), 'Brillo', (False, False), jit=0, jit_p=0)
        def bor(x, k, rr=1.165): y = k*(1 - (x/ab['a'])**2); return cc + ax*x + ay*y + n*math.sqrt(max(1e-6, (r*rr)**2 - x*x - y*y))
        xs = np.linspace(-1, 1, 23)*ab['a']; U = [bor(x, ab['u']) for x in xs]; D = [bor(x, -ab['d']) for x in xs]; ala = U[-1] + (ax*.013 + ay*.0065 - n*.0085)*z_
        with m.con(suav=.9, grupo=f'lu{q}', par=7): m.tubo([L(p) for p in U] + [L(ala)], [x*e_ for x in np.interp(np.linspace(0, 1, 23), [0, .15, .6, 1], [.0012, .0024, .0038, .0034])] + [.0005*e_], C[borde], 'Tela', n=8, arriba=G(n), jit=0)
        with m.con(suav=.9, grupo=f'ld{q}', par=7): m.tubo([L(p) for p in D], [x*e_ for x in np.interp(np.linspace(0, 1, 23), [0, .3, .8, 1], [.0010, .0016, .0021, .0026])], C[borde], 'Tela', n=7, arriba=G(n), jit=0)
        for k in range(pest):          # pestañas largas, más largas hacia afuera
            x = (-.10 + 1.06*k/(pest - 1))*ab['a']; f = k/(pest - 1); p = bor(min(x, ab['a']*.985), ab['u']); d = uni(uni(p - cc)*.75 + ay*(.75 - .15*f) + ax*(.10 + .95*f)); la = (.013 + .017*f**.8)*e_*larga; Q = fina([L(p), L(p + d*la/e*.5 + n*.0015), L(p + d*la/e + ay*.0055*(1 + f)*z_)], 7)
            with m.con(suav=.8, grupo=f'pe{q}{k}', par=7): m.tubo(Q, [.0016*e_, .0016*e_, .0015*e_, .0013*e_, .0010*e_, .0006*e_, .0001], C[borde], 'Tela', n=5, arriba=G(ax), jit=0)
def cara(m, o, R, e):
    """Ojos, nariz y orejas del ciervo."""
    ojos(m, o, R, e, larga=.82); L = en(o, R, e); G = lambda v: R @ np.asarray(v, float)
    # nariz
    c = Carne(); c.huevo((0, -.0375, .3030), (.0330, .0225, .0165), k=0); c.huevo((0, -.0530, .3060), (.0120, .0160, .0110), k=.012)
    for q in (1, -1): c.huevo((q*.0190, -.0400, .3185), (.0088, .0062, .0120), rz(q*.5), k=.006, resta=True)
    P, T, N = c.malla(.0050); m.piel(o + (P*e) @ R.T, T, N @ R.T, lambda p, n: mzc((0, C['NE1']), (1, C['NE0']))(((n @ R)[:, 1]*.5 + .5)), alfa=.9, base=.62, uv2=lambda p, n: np.stack([np.zeros(len(p)), np.full(len(p), 7.0)], 1))
    orejas(m, L, G, e)
def orejas(m, L, G, e, largo=.215, lados=(1, -1)):
    for q in lados:
        b = V(q*.074, .072, -.034); d = uni((q*.90, .34, -.26)); ab = uni((q*.16, -.34, .92)); la = uni(np.cross(d, ab)); F, D = [], []
        for u in np.linspace(0, 1, 13):
            w = .054*max(.0, math.sin(math.pi*min(1, .14 + .86*u**.80)))**.75*(1 - .25*u); p = b + d*largo*u + V(0, .040, -.012)*u*u; fi, di = [], []
            for v in np.linspace(-1, 1, 11): cu = ab*(-.62*w*(1 - v*v)*(1 - .35*u)) + la*w*v*(1.0 - .10*abs(v)); fi.append(L(p + cu + ab*.0)); di.append(L(p + cu*.90 + ab*.0045))
            F.append(fi); D.append(di)
        F, D = np.array(F), np.array(D)
        with m.con(suav=.95, grupo=f'or{q}', par=1.02, largo=lambda P, q=q: np.linalg.norm(np.asarray(P) - L(b), axis=1), canta=lambda P: np.asarray(P) @ G(la), col=lambda P, N: mzc((0, C['MA']*.85), (.75, C['MA']*.75), (1, C['OS']))(np.linalg.norm(np.asarray(P) - L(b), axis=1)/(largo*e))): m.manto(F, C['MA'], mat='Pelo', fuera=lambda p: p + G(ab), jit=0)
        with m.con(suav=.9, grupo=f'ori{q}', par=7, col=lambda P, N: mzc((0, C['RO1']), (.6, C['RO0']), (1, C['RO0']))(np.linalg.norm(np.asarray(P) - L(b), axis=1)/(largo*e))): m.manto(D, C['RO0'], mat='Tela', fuera=lambda p: p - G(ab), jit=0)
        g = np.random.default_rng(5)
        for k in range(34):          # pelitos claros de adentro, en abanico desde los dos bordes
            v = -1 if k % 2 else 1; u = .06 + .62*(k/34)**.9; wu = .054*math.sin(math.pi*min(1, .14 + .86*u**.80))**.75*(1 - .25*u); p = b + d*largo*u + V(0, .040, -.012)*u*u + la*wu*v*.80 - ab*wu*.18; di = uni(d*(.95 + .3*g.uniform()) - la*v*(.55 - .25*u) + ab*.10); l = (.050 - .020*u)*g.uniform(.8, 1.2); Q = fina([L(p), L(p + di*l*.5 + ab*.004), L(p + di*l + ab*.003 + d*.006)], 6)
            with m.con(suav=.8, grupo=f'pi{q}{k}', par=7, col=lambda P, N, p=L(p), l=l: mzc((0, C['CR1']), (1, C['G0']*.98))(np.linalg.norm(np.asarray(P) - p, axis=1)/(l*e))): m.tubo(Q, [.0026*e, .0032*e, .0030*e, .0022*e, .0012*e, .0002], C['CR'], 'Tela', n=4, arriba=G(ab), aplana=.5, jit=0)
        B = np.array([L(b + d*largo*.30 + V(0, .040, -.012)*.09 + ab*(-.62*.047*(1 - v*v)*.9) + la*.047*v*(1 - .1*abs(v)) - ab*.002) for v in np.linspace(-1, 1, 11)])          # una argolla de oro
        if q > 0:
            with m.con(suav=.9, grupo='argo', par=11): m.tubo(B, [.0055*e]*len(B), C['OR1'], 'Marfil', n=7, arriba=G(d), jit=0)


# ------------------------------------------------------------------ la corona: astas anchas, con candiles que se abren
def astas(m, o, R, e, viga, cand, r0=.0270, oro=(.10, .52)):
    L = en(o, R, e)
    for q in (1, -1):
        s_ = np.array((q, 1, 1.0)); V_ = fina([np.array(p)*s_ for p in viga], 46); rad = lambda u: r0*e*float(np.interp(u, [0, .03, .08, .3, .6, .85, 1], [1.45, 1.25, .98, .88, .72, .50, .12])); g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(V_, axis=0), axis=1))]); as_ = lambda u: np.array([np.interp(u*g[-1], g, V_[:, j]) for j in range(3)])
        cu = mzc((0, C['AS0']), (.25, C['AS1']), (.65, C['AS2']), (1, C['AS3']))
        def rama(P, ra, u0, u1, nl):
            P = np.array([L(p) for p in P]); nn = len(P); secs = []; N0 = R @ Z; G_ = np.random.default_rng(int(u0*97) + 5)
            for i, p in enumerate(P):
                d = uni(P[min(i + 1, nn - 1)] - P[max(i - 1, 0)]); S, N0 = marco(d, N0); r = ra(i/(nn - 1)); secs.append(np.array([p + (S*math.cos(a) + N0*math.sin(a))*r*(1 + .10*math.sin(a*3 + i*.5)*(1 - i/nn)) for a in np.arange(nl)*TAU/nl]))
            t = lambda Q: u0 + (u1 - u0)*dlin(Q, P)[1]
            with m.con(suav=.92, grupo=f'as{q}{u0:.2f}', pliegue=75, largo=lambda Q: dlin(Q, P)[1]*2.0, canta=lambda Q: np.arctan2((np.asarray(Q) - L((0, .3, 0))) @ (R @ X), (np.asarray(Q) - L((0, .3, 0))) @ (R @ Z))*.1, vuela=t, par=4, col=lambda Q, N_: cu(t(Q))): m.loft(secs, C['AS2'], 'Tela', (False, True), jit=0, jit_p=0)
        rama(V_, rad, 0, 1, 11)
        with m.con(suav=.9, grupo=f'ros{q}', par=4, vuela=0, col=lambda Q, N_: np.repeat(C['AS0'][None]*1.25, len(Q), 0)):          # la roseta de la base
            for k in range(9): a = k*TAU/9; d0 = uni(V_[2] - V_[0]); S, N = marco(d0, Z); m.gema(L(V_[1] + (S*math.cos(a) + N*math.sin(a))*r0*1.25), R @ uni(S*math.cos(a) + N*math.sin(a)), .0085*e, .0085*e, C['AS1'], 'Tela', n=6)
        for u, P, r, up in cand: b = as_(u); Q = fina([b + np.array(p)*s_ for p in P], 18); rama(Q, lambda t, r=r: r*e*float(np.interp(t, [0, .15, .6, 1], [1.05, .92, .62, .08])), u*.75, up, 9)
        for u in oro:          # anillos de oro
            d = uni(as_(u + .01) - as_(u - .01)); S, N = marco(d, Z); p = as_(u); rr = rad(u)/e*1.10
            with m.con(suav=.9, grupo=f'an{q}{u}', par=11): m.loft([np.array([L(p + d*h + (S*math.cos(a) + N*math.sin(a))*rr*f) for a in np.arange(14)*TAU/14]) for h, f in ((-.011, .96), (-.010, 1.10), (0, 1.17), (.010, 1.10), (.011, .96))], C['OR1'], 'Marfil', (False, False), jit=0)


# ------------------------------------------------------------------ mechones de pelo largo
def mechones(m, L, c0, c1, w=.014, t=.006, n=9, nl=6, nor=None, alfa='Pelo', punta=.25, pesos=None):
    """Cada mechón es una curva de puntos: ancho en el medio, en punta al final. L: [(puntos, ancho relativo)]; pesos(i, línea) -> de qué huesos es el mechón i."""
    for i, (P, f) in enumerate(L):
        P = fina(P, n); g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); secs = []; N0 = None; SS = []
        for k, p in enumerate(P):
            u = k/(n - 1); d = uni(P[min(k + 1, n - 1)] - P[max(k - 1, 0)]); ar = nor(p) if nor else Y; S, N0 = marco(d, ar); S = -S if SS and S @ SS[-1] < 0 else S; SS.append(S); a_ = w*f*(math.sin(math.pi*min(1, .16 + .84*u))**.7 if u < .995 else .04); b_ = t*f*(1 - .75*u); secs.append(np.array([p + S*a_*math.cos(a) + N0*b_*math.sin(a) for a in np.arange(nl)*TAU/nl]))
        q = np.random.default_rng(i*7 + 1).uniform(.90, 1.10); al = lambda Q, P=P: dlin(Q, P)[1]; la_ = riel(P, SS)
        with m.con(suav=.9, grupo=f'me{id(L)}{i}', pliegue=100, **(dict(peso=pesos(i, P)) if pesos else {}), par=lambda Q, al=al: 1 + .89*np.clip(al(Q), 0, 1), largo=lambda Q, al=al, g=g: al(Q)*g[-1], canta=lambda Q, i=i, la_=la_: .13*i + la_(Q), col=lambda Q, N, al=al, q=q: mzc((0, c0*q), (.55, mz(c0, c1, .6)*q), (1, c1*q))(al(Q)), nor=(nor(P[2]), .35) if nor else None): m.loft(secs, c0, alfa, (True, False), jit=0, jit_p=0)
def tupido(m, c, base, d, largo, c0, c1, w=.020, dobla=(0, -.35, 0), jit=.18, semilla=3, sube=0.0, t=.006):
    """Mechoncitos cortos plantados en la piel de c. base: [(punto cercano a la piel)], d: hacia dónde crecen (vector o f(p, n))."""
    g = np.random.default_rng(semilla); P, N = c.apoya(np.asarray(base, float), sube)
    for p, n in zip(P, N):
        v = np.asarray(d(p, n) if callable(d) else d, float); v = uni(v - n*np.dot(v, n)*.75 + g.normal(0, jit, 3)*.5 + n*.22); l = (largo(p) if callable(largo) else largo)*g.uniform(.82, 1.18); k0 = c0(p) if callable(c0) else c0; k1 = c1(p) if callable(c1) else c1
        with m.con(suav=.75, par=lambda Q, p=p, l=l: 1 + .88*np.clip(np.linalg.norm(np.asarray(Q) - p, axis=1)/l, 0, 1), largo=lambda Q, v=v: np.asarray(Q) @ v, canta=lambda Q, s=np.cross(v, n): np.asarray(Q) @ s, nor=(n, .75)): m.mechon(p - n*.004, v, l, w*g.uniform(.85, 1.15), t, k0, k1, arriba=n, dobla=np.asarray(dobla)*.5, mat='Pelo', jit_p=.05)


def peinar(c, Q, holgura):
    """Empuja hacia afuera los puntos que quedaron metidos en la piel (holgura: cuánto se despega cada uno)."""
    Q = np.array(Q, float); h = np.asarray(holgura, float)*np.ones(len(Q))
    for _ in range(4): d = c(Q); q = d < h; Q[q] += c.normal(Q[q])*(h[q] - d[q])[:, None] if q.any() else 0
    return Q
def barba(m, c, base, d, largo, c0, c1, w=.012, t=.006, semilla=3, suelta=.030, pesos=None):
    """Pelo largo del pecho: cada mechón nace en la piel, cae siguiéndola y se despega en la punta."""
    g = np.random.default_rng(semilla); P, N = c.apoya(np.asarray(base, float), -.003); M = []
    for p, n in zip(P, N):
        v = np.asarray(d(p, n) if callable(d) else d, float); v = uni(v - n*np.dot(v, n)*.8 + g.normal(0, .10, 3)); l = (largo(p) if callable(largo) else largo)*g.uniform(.80, 1.20); Q = [p, p + v*l*.35 + n*.010, p + v*l*.70 + n*.016 + g.normal(0, .004, 3), p + v*l + n*suelta*g.uniform(.3, 1)]; M.append((np.concatenate([[p], peinar(c, Q[1:], [.006, .010, .012])]), g.uniform(.85, 1.2)))
    mechones(m, M, c0, c1, w=w, t=t, n=8, nl=5, nor=lambda p: Z, pesos=pesos)


# ------------------------------------------------------------------ pezuñas partidas, de charol, con pulsera de oro
def pezuna(m, L, q, oro=True, huesos=None):
    if huesos: m.en(huesos[1])
    a, b = L[-2], L[-1]; d = uni(b - a); f = Z - d*np.dot(Z, d); f = uni(f) if np.linalg.norm(f) > .2 else uni(Y - d*np.dot(Y, d)); s = np.cross(f, d); en_piso = L[-1][1] < .10; al = b[1] + .002 if en_piso else .072; dd = V(0, -1, 0) if en_piso else d; ff = Z if en_piso else f; s = np.cross(ff, dd)
    for k in (1, -1):
        S = [ovalo(b + s*k*.0135 + dd*al*u + ff*z, s, ff, w, h1, h2, n=12, p=2.5) for u, z, w, h1, h2 in ((-.28, -.004, .0135, .020, .020), (.0, .000, .0150, .025, .023), (.35, .006, .0160, .031, .024), (.75, .011, .0168, .037, .025), (.97, .014, .0170, .041, .025), (1.0, .014, .0150, .038, .023))]
        with m.con(suav=.92, grupo=f'pez{id(L)}{k}', pliegue=50, par=7, col=lambda P, N: mzc((0, C['U1']), (.55, C['U0']), (1, C['U0']*1.6))(np.asarray(N)[:, 1]*.5 + .5)): m.loft(S, C['U0'], 'Marfil', (False, True), jit=0)
    if oro:
        if huesos: m.en(huesos[0])
        p, dc = mz(L[-5], L[-4], .15), uni(L[-4] - L[-5]); S_, N_ = marco(dc, Z)
        with m.con(suav=.9, grupo=f'pul{id(L)}', par=11): m.loft([np.array([p + dc*h + (S_*math.cos(x) + N_*math.sin(x))*r for x in np.arange(18)*TAU/18]) for h, r in ((-.020, .0300), (-.019, .0350), (-.013, .0372), (0, .0345), (.013, .0372), (.019, .0350), (.020, .0300))], C['OR1'], 'Marfil', (False, False), jit=0)
        with m.con(suav=.3, par=11): m.gema(p + N_*.0365, N_, .0105, .0060, C['CO1'], 'Marfil', n=7)


# ------------------------------------------------------------------ el color del ciervo
def pinta_ciervo(TR, patas, cabeza=None, torso=None):
    """Devuelve (color, distancia a lo crema). TR: línea del tronco."""
    LP = [np.asarray(L) for _, L, _ in patas]; g = np.random.default_rng(11); pin = []
    def color(P, N):
        P = np.asarray(P, float); y = P[:, 1]; dt, ut = dlin(P, TR); ce = np.stack([np.interp(ut, np.linspace(0, 1, 40), np.array([curva(list(zip(np.linspace(0, 1, len(TR)), TR)), t) for t in np.linspace(0, 1, 40)])[:, j]) for j in range(3)], 1); al = (y - ce[:, 1])/.19; c = mzc((-1, C['FL']), (-.2, C['FL']*.96), (.30, C['MA']), (.85, C['LO']), (1.2, C['LO']*.85))(al)
        dp = np.array([dlin(P, L)[0] for L in LP]); up = np.array([dlin(P, L)[1] for L in LP]); k = dp.argmin(0); u = up[k, np.arange(len(P))]; w = sm(.40, .66, u)*(dp.min(0) < .11); c = c*(1 - w[:, None]) + C['OS']*w[:, None]
        if torso is not None: t = torso(P, N); c = c*(1 - t[1][:, None]) + t[0]*t[1][:, None]
        if cabeza is not None: t = cabeza(P, N); c = c*(1 - t[1][:, None]) + t[0]*t[1][:, None]
        return c
    return color, LP


# ------------------------------------------------------------------ plumas, hojas y arco
def pluma(m, p, d, n, L, w, c0, c1, cp=None, dobla=(0, 0, 0), gr='p', t=.0022, nb=9, pt=.80):
    """Una pluma de garza: raquis, dos hojas apenas en techo, punta redonda. n: hacia dónde mira la cara de arriba."""
    d, n = uni(d), np.asarray(n, float); g = np.asarray(dobla, float); G1, G2, us = [], [], np.linspace(0, 1, nb); cp = c1 if cp is None else cp
    for u in us:
        q = p + (d*u + g*u*u)*L; S, N = marco(d + 2*g*u, n); f = w*(math.sin(math.pi*min(1, .10 + .90*u**.85))**.55 if u < .999 else .0); G1.append([q - S*f - N*f*.28, q - S*f*.5 - N*f*.05, q + N*t, q + S*f*.5 - N*f*.05, q + S*f - N*f*.28]); G2.append([q - S*f - N*f*.28, q - S*f*.5 - N*(f*.05 + t), q - N*t, q + S*f*.5 - N*(f*.05 + t), q + S*f - N*f*.28])
    al = lambda Q: np.clip(((np.asarray(Q) - p) @ d)/L, 0, 1); S, _ = marco(d, n); co = lambda Q, N: mzc((0, c0), (pt*.68, c1), (pt, c1), (pt + .13, cp), (1.01, cp))(al(Q))
    k = dict(suav=.85, pliegue=80, par=lambda Q: 8 + .89*al(Q), vuela=0.0, largo=lambda Q: al(Q)*L, canta=lambda Q: (np.asarray(Q) - p) @ S, col=co)
    with m.con(grupo=gr + 'a', **k): m.manto(G1, c1, mat='Pluma', fuera=lambda x: x - n, jit=0)
    with m.con(grupo=gr + 'b', **k): m.manto(G2, c1, mat='Pluma', fuera=lambda x: x + n, jit=0)
def hoja(m, p, d, n, L, w, c0, c1, dobla=(0, 0, 0), oro=True, t=.0035):
    """Una hoja que es también una placa: gruesa, con el nervio de oro."""
    d, n = uni(d), np.asarray(n, float); g = np.asarray(dobla, float); us = np.linspace(0, 1, 9); A, B, Q = [], [], []
    for u in us:
        q = p + (d*u + g*u*u)*L; S, N = marco(d + 2*g*u, n); f = w*float(np.interp(u, [0, .12, .35, .55, .78, .92, 1], [.42, .78, 1.0, .96, .62, .28, .0])); A.append([q - S*f - N*f*.22, q - S*f*.5 + N*(t - f*.03), q + N*t*.8, q + S*f*.5 + N*(t - f*.03), q + S*f - N*f*.22]); B.append([q - S*f - N*f*.22, q - N*t, q + S*f - N*f*.22]); Q.append((q + N*t*.7, N))
    al = lambda P: np.clip(((np.asarray(P) - p) @ d)/L, 0, 1); co = lambda P, N: mzc((0, c0), (1, c1))(al(P))
    with m.con(suav=.55, grupo=f'ho{p[0]:.4f}{p[1]:.4f}{p[2]:.4f}', pliegue=60, par=7, col=co): m.manto(A, c0, mat='Tela', fuera=lambda x: x - n, jit=.02)
    with m.con(suav=.4, par=7, col=lambda P, N: co(P, N)*.7): m.manto(B, c0, mat='Tela', fuera=lambda x: x + n, jit=0)
    if oro:
        with m.con(suav=.8, par=11): m.tubo([q for q, _ in Q[:-1]], [.0030, .0030, .0028, .0026, .0022, .0018, .0014, .0008], C['OR1'], 'Marfil', n=5, arriba=n, jit=0)
def flecha(m, a, b, largo_pl=.17):
    """De la muesca a la punta. Las tres plumas son de garza."""
    d = uni(b - a); S, N = marco(d, Y)
    with m.con(suav=.9, grupo='fle', par=4, vuela=.5, largo=.1, canta=.1): m.tubo([a, b], [.0068, .0062], C['AS3'], 'Tela', n=8, jit=0)
    with m.con(suav=.25, par=11): m.gema(b + d*.030, d, .0200, .055, C['OR0'], 'Marfil', n=4, h2=.026, aplana=.42)
    with m.con(suav=.9, par=7): m.tubo([b - d*.030, b + d*.002], [.0092, .0088], C['CO1'], 'Tela', n=8, jit=0)
    for k in range(3): e = S*math.cos(k*TAU/3 + .5) + N*math.sin(k*TAU/3 + .5); lado = np.cross(d, e); pluma(m, a + d*(.030 + largo_pl) + e*.012, -d + e*.10, lado, largo_pl, .026, C['G1'], C['G0'], C['CO1'], gr=f'fl{k}{a[2]:.3f}')
def arco(m, G, w, u, tensa, D=None, largos=(1, 1), tonos=None, puño='VE2', candil=True, gr=''):
    """Arco largo de palas con curva y contracurva. largos: cuánto se estira la pala de arriba y la de abajo. G: el mango, w: hacia arriba, u: hacia el blanco; D: dónde está la muesca (con la cuerda estirada)."""
    palas = {}; s = np.cross(w, u); K = [(0, 0), (.09, .018), (.22, .012), (.36, -.055), (.47, -.140), (.545, -.205), (.590, -.215), (.625, -.185), (.640, -.150)] if tensa else [(0, 0), (.10, .020), (.26, .010), (.42, -.045), (.55, -.105), (.63, -.140), (.675, -.140), (.705, -.112), (.715, -.080)]; cuer = []; to = tonos or (C['CU2'], C['CU1'], C['CU0'], C['AS2'], C['AS3'])
    for q in (1, -1):
        z_ = largos[0] if q > 0 else largos[1]; P = fina([G + w*(q*a*z_) + u*b*(.5 + .5*z_) for a, b in K], 40); al = lambda Q, P=P: dlin(Q, P)[1]; r = lambda t: float(np.interp(t, [0, .10, .16, .45, .75, .93, 1], [.0215, .0215, .0245, .0210, .0150, .0120, .0050])); N0 = u; secs = []
        for i, p in enumerate(P): d = uni(P[min(i + 1, 39)] - P[max(i - 1, 0)]); S, N0 = marco(d, N0); t = i/39; secs.append(np.array([p + S*math.cos(a)*r(t)*1.05 + N0*math.sin(a)*r(t)*(1 - .28*sm(.15, .5, t)) for a in np.arange(12)*TAU/12]))
        with m.con(suav=.92, grupo=f'arc{gr}{q}', par=4, vuela=al, largo=lambda Q, al=al: al(Q)*1.4, canta=lambda Q: (np.asarray(Q) @ s)*2, col=lambda Q, N, al=al: mzc((0, to[0]), (.20, to[1]), (.55, to[2]), (.85, to[3]), (1, to[4]))(al(Q))): m.loft(secs, C['CU0'], 'Tela', (False, True), jit=0, jit_p=0)
        for t0, t1, f in ((.135, .200, 1.22), (.900, .945, 1.30)):          # casquillos de oro
            with m.con(suav=.9, grupo=f'cas{gr}{q}{t0}', par=11): m.loft([np.array([P[int(39*t)] + (z - P[int(39*t)])*f*g_ for z in secs[int(39*t)]]) for t, g_ in ((t0, .84), (t0 + .002, 1), ((t0 + t1)/2, 1.06), (t1 - .002, 1), (t1, .84))], C['OR1'], 'Marfil', (False, False), jit=0)
        for t0, L, k in (((.40, .085, 1), (.62, .060, -1)) if candil else ()):          # un candil chico: la madera del arco viene de un asta
            p = P[int(39*t0)]; d = uni(P[int(39*t0) + 1] - P[int(39*t0) - 1]); T = fina([p, p + u*L*.45 + d*L*.35, p + u*L*.75 + d*L*.95], 10)
            with m.con(suav=.9, grupo=f'can{gr}{q}{t0}', par=4, vuela=.9, largo=.4, canta=lambda Q: np.asarray(Q) @ s): m.tubo(T, [r(t0)*float(x) for x in np.linspace(.72, .10, 10)], [C['AS2'], C['AS3']], 'Tela', n=8, jit=0)
        cuer.append(P[36]); palas[q] = P
        with m.con(suav=.6): m.tubo([P[34], P[34] - w*q*.02 - u*.028, P[34] - w*q*.055 - u*.034], [.004, .0035, .0030], C['CO1'], 'Tela', n=5, jit=0)          # la borla
        for j in range(6): a = j*TAU/6; p0 = P[34] - w*q*.055 - u*.034
        for j in range(6):
            a = j*TAU/6
            with m.con(suav=.5, par=7): m.mechon(p0, V(0, -1, 0) + (s*math.cos(a) + u*math.sin(a))*.20, .055, .0055, .003, C['CO1'], C['CO0'], arriba=s, mat='Tela')
    with m.con(suav=.8, grupo='mango' + gr, par=7): m.tubo([G - w*.052, G - w*.050, G, G + w*.050, G + w*.052], [.020, .0265, .0245, .0265, .020], C[puño], 'Tela', n=12, arriba=u, jit=0)
    pts = [cuer[0], D, cuer[1]] if D is not None else [cuer[0], cuer[1]]
    for a, b in zip(pts, pts[1:]):
        with m.con(suav=.9, par=5, vuela=lambda Q, a=a, b=b: np.linalg.norm(np.asarray(Q) - a, axis=1)/np.linalg.norm(b - a)): m.tubo([a, b], [.0034, .0034], C['ES'], 'Flor', n=6, jit=0)
    return palas
def malla_doble(c, h, cajas):
    """La piel entera en grueso y, dentro de cada caja (abajo, arriba, detalle), en fino. Es la misma superficie, así que la costura no se ve."""
    P, T, N = c.malla(h); out = []
    for lo, hi, hf in cajas:
        lo, hi = np.asarray(lo, float), np.asarray(hi, float); d = ((P > lo + 1.3*h) & (P < hi - 1.3*h)).all(1); T = T[~d[T].all(1)]; p, t, n = c.malla(hf, caja=(lo, hi)); q = (p > lo + 1e-4).all(1) & (p < hi - 1e-4).all(1); t = t[q[t].all(1)]; out.append((p, t, n))
    for p, t, n in out: T = np.concatenate([T, t + len(P)]); P = np.concatenate([P, p]); N = np.concatenate([N, n])
    u = np.unique(T); ix = np.full(len(P), -1); ix[u] = np.arange(len(u)); return P[u], ix[T], N[u]
def placa(m, c, p0, d, La, w, sube, c0, c1, oro=True, alza=.012, t=.0055, nu=9, gr='', perfil=((0, .50), (.10, .80), (.32, 1.0), (.55, .94), (.78, .62), (.92, .28), (1, .0)), nervio=True, mat='Tela', borde=.0026):
    """Una placa con forma de hoja que se acuesta sobre el cuerpo c y sigue su curva: canto grueso, filete de oro y nervio."""
    q, n = (x[0] for x in c.apoya(np.asarray(p0, float)[None], sube)); d = np.asarray(d, float); C_, us = [], np.linspace(0, 1, nu)
    for i, u in enumerate(us):
        tg = uni(d - n*np.dot(d, n)); C_.append((q.copy(), n.copy(), tg)); q, n = (x[0] for x in c.apoya((q + tg*La/(nu - 1))[None], sube)); d = tg*.6 + np.asarray(d)*.4
    vs = np.array([-1, -.72, -.36, 0, .36, .72, 1]); W = [w*float(np.interp(u, *zip(*perfil))) for u in us]; B = np.array([[p + np.cross(tg, n_)*x*v for v in vs] for (p, n_, tg), x in zip(C_, W)]); A_, An = c.apoya(B.reshape(-1, 3), sube); A_ = A_.reshape(B.shape); An = An.reshape(B.shape); lif = (alza*us**1.8)[:, None, None]; co = (t*(1 - .75*vs**2))[None, :, None]; F = A_ + An*(lif + co); D = A_ + An*(lif - .0015)
    k_ = f'{gr}{p0[0]:.4f}{p0[1]:.4f}{p0[2]:.4f}'; al = lambda P: np.clip(((np.asarray(P) - C_[0][0]) @ uni(C_[-1][0] - C_[0][0]))/La, 0, 1); nn = C_[nu//2][1]
    with m.con(suav=.75, grupo='pl' + k_, pliegue=60, par=11 if mat == 'Marfil' else 7, col=lambda P, N: mzc((0, c0), (.6, mz(c0, c1, .75)), (1, c1))(al(P))): m.manto(F, c0, mat=mat, fuera=lambda x: x - nn, jit=0)
    with m.con(suav=.3, par=7, col=lambda P, N: np.repeat((c0*.55)[None], len(P), 0)): m.manto([[a, b] for a, b in zip(F[:, 0], D[:, 0])], c0, mat=mat, fuera=lambda x: C_[nu//2][0] - nn*.02, jit=0); m.manto([[a, b] for a, b in zip(F[:, -1], D[:, -1])], c0, mat=mat, fuera=lambda x: C_[nu//2][0] - nn*.02, jit=0); m.manto(D[:, ::3], c0, mat=mat, fuera=lambda x: x + nn, jit=0)
    if oro:
        O = list(F[:, 0] + An[:, 0]*.0005) + list(F[::-1, -1][1:] + An[::-1, -1][1:]*.0005)
        with m.con(suav=.85, grupo='or' + k_, par=11): m.tubo(O, [borde]*len(O), C['OR1'], 'Marfil', n=5, arriba=nn, jit=0)
    if nervio:
        with m.con(suav=.85, grupo='ne' + k_, par=11): m.tubo(F[:-1, 3], list(np.linspace(borde*1.1, borde*.4, nu - 1)), C['OR1'], 'Marfil', n=5, arriba=nn, jit=0)
    return F
def trenza(m, P, r, c0, c1, gr, vueltas=9, cuentas=()):
    """Trenza de tres cabos. cuentas: dónde (0 a 1) lleva una cuenta de oro."""
    P = fina(P, 60); g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])/np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); N0 = Z; mar = []
    for i, p in enumerate(P): d = uni(P[min(i + 1, 59)] - P[max(i - 1, 0)]); S, N0 = marco(d, N0); mar.append((p, S, N0, d))
    for k in range(3):
        Q = []
        for (p, S, N, d), u in zip(mar, g): a = TAU*(u*vueltas + k/3); f = 1 - .35*u; Q.append(p + S*math.sin(a)*r*.95*f + N*math.sin(2*a)*r*.42*f)
        with m.con(suav=.92, grupo=f'tr{gr}{k}', par=1.02, largo=lambda X_, Q=np.array(Q): dlin(X_, Q)[1]*.8, canta=lambda X_, k=k, rl=riel(Q, [x[1] for x in mar]): rl(X_) + k*.2, col=lambda X_, N, Q=np.array(Q): mzc((0, c0), (1, c1))(dlin(X_, Q)[1])): m.tubo(Q, [r*.62*(1 - .35*u) for u in g], c0, 'Pelo', n=7, jit=0)
    for u in cuentas:
        i = int(u*59); p, S, N, d = mar[i]; f = r*(1 - .35*u)*1.55
        with m.con(suav=.9, grupo=f'cu{gr}{u}', par=11): m.loft([np.array([p + d*h*r + (S*math.cos(a) + N*math.sin(a))*f*k_ for a in np.arange(12)*TAU/12]) for h, k_ in ((-1.0, .80), (-.95, .98), (-.45, 1.08), (0, 1.0), (.45, 1.08), (.95, .98), (1.0, .80))], C['OR1'], 'Marfil', (True, True), jit=0)
    p, S, N, d = mar[-1]; mechones(m, [([p - d*r*.5, p + d*r*1.5 + (S*math.cos(a) + N*math.sin(a))*r*.5, p + d*r*4 + (S*math.cos(a) + N*math.sin(a))*r*.35], 1) for a in np.arange(5)*TAU/5], c1, c1, w=r*.55, t=r*.35, nor=lambda q: Z)
def copihue(m, p, L, gr, cual=0, cae=(0, -1, 0)):
    """La campana del copihue, colgando de p."""
    ej = -uni(np.asarray(cae, float)); S, N = marco(ej, Z); fa = cual*.37; o = p - ej*.012; R = lambda t: L*float(np.interp(t, [0, .08, .25, .50, .75, .90, 1.0], [.11, .23, .31, .315, .325, .39, .50])); pic = lambda a: abs(math.cos(3*(a + fa)))
    def pt(t, a, dn): pp = pic(a); y = -L*t*(1 + .17*(pp - .5)*float(sm(.55, 1.0, t))); r = (R(t) - dn)*(1 + .10*(pp - .5)*(1 + 1.4*t)); return o + S*math.cos(a)*r + N*math.sin(a)*r + ej*y
    h = lambda P: np.clip(((o - np.asarray(P)) @ ej)/L, 0, 1); ang = lambda P: np.arctan2((np.asarray(P) - o) @ N, (np.asarray(P) - o) @ S); pet = lambda P: np.abs(np.cos(3*(ang(P) + fa))); ts = np.linspace(0, 1, 11)
    with m.con(suav=.9, grupo='bot' + gr, par=7): m.tubo([p + ej*.010, o], [.0036, .0030], C['HO2'], 'Tela', n=5, jit=0); m.loft([np.array([o - ej*y + (S*math.cos(a) + N*math.sin(a))*r for a in np.arange(8)*TAU/8]) for y, r in ((-.002, .030*L), (.004, .10*L), (.012, .13*L), (.020, .08*L))], C['HO1'], 'Tela', (True, True), jit=0)
    with m.con(suav=.95, grupo='pe' + gr, pliegue=80, par=6, vuela=h, largo=pet, canta=0.0, col=lambda P, N: mzc((0, C['CO2']), (.4, C['CO1']), (1, C['CO0']))(h(P)*.8 + .2*pet(P)**4*h(P))): m.manto([[pt(t, a, 0) for a in np.arange(24)*TAU/24] for t in ts], C['CO1'], mat='Flor', fuera=lambda c: o + ej*np.dot(c - o, ej), cerrado=True, jit=0)
    with m.con(suav=.95, grupo='pi' + gr, pliegue=80, par=6, vuela=h, largo=pet, canta=1.0, col=lambda P, N: mzc((0, C['CO2']), (1, C['CO1']))(h(P))): m.manto([[pt(t, a, .0022*(1 - .8*t)) for a in np.arange(24)*TAU/24] for t in ts], C['CO2'], mat='Flor', fuera=lambda c: c + (c - o - ej*np.dot(c - o, ej)), cerrado=True, jit=0)
    for j in range(3):
        a = TAU*j/3 + fa; e_ = o + (S*math.cos(a) + N*math.sin(a))*.12*L - ej*L*.95
        with m.con(suav=.9, grupo=f'es{gr}{j}', par=6, vuela=1.0): m.tubo([o - ej*L*.25, e_], [.0018, .0018], C['ES'], 'Flor', n=4, jit=0); m.gema(e_, -ej, .0052, .0068, C['ES'], 'Flor', n=6, jit=0)
def joya(m, p, n, r, col, gr, up=Y, lados=8, oro=.35):
    """Una piedra tallada en su engaste de oro."""
    n = uni(n); S, N = marco(n, up); ani = lambda z, k: np.array([p + n*z*r + (S*math.cos(a) + N*math.sin(a))*r*k for a in np.arange(20)*TAU/20])
    with m.con(suav=.75, grupo='jo' + gr, par=11): m.loft([ani(-.20, 1.10), ani(.05, 1 + oro), ani(.30, 1 + oro*.95), ani(.42, 1 + oro*.55), ani(.36, 1.02), ani(.20, .96)], C['OR1'], 'Marfil', (False, True), jit=0)
    with m.con(suav=.15, par=11): m.gema(p + n*r*.28, n, r*.98, r*.62, col, 'Marfil', n=lados, arriba=up)
def colgante(m, p, L, gr, col=None, cae=(0, -1, 0)):
    """Cadenita de oro con una gota de cristal en la punta."""
    d = uni(np.asarray(cae, float)); col = C['VE0'] if col is None else col; n = max(2, int(L/.013))
    for i in range(n):
        q = p + d*L*(i + .5)/n; a = X if i % 2 else Z
        with m.con(suav=.8, par=11): m.tubo([q + d*.0072*math.cos(x) + a*.0040*math.sin(x) for x in np.linspace(0, TAU, 9)], [.0015]*9, C['OR1'], 'Marfil', n=4, tapas=(False, False), jit=0)
    q = p + d*(L + .004)
    with m.con(suav=.85, grupo='cg' + gr, par=11): S, N = marco(d, Z); m.loft([np.array([q + d*z + (S*math.cos(a) + N*math.sin(a))*r for a in np.arange(9)*TAU/9]) for z, r in ((-.003, .002), (.002, .0065), (.008, .0088), (.010, .0080))], C['OR1'], 'Marfil', (True, True), jit=0)
    with m.con(suav=.2, par=11): m.gema(q + d*.016, d, .0092, .024, col, 'Marfil', n=6, h2=.009)
def capa(m, col0, filas, gr='ca', pts=None):
    """Capa de plumas. filas: [(borde de arriba (lista de (punto, hacia afuera, hacia abajo)), largo, ancho, colores (base, medio, punta))], de la de más abajo a la de más arriba."""
    for f, (B, La, wi, (a, b, c_)) in enumerate(filas):
        g = np.random.default_rng(f + 3)
        for i, (p, n, d) in enumerate(B): k = g.uniform(.92, 1.08); la = La(i/(len(B) - 1)) if callable(La) else La; pluma(m, np.asarray(p) + n*.004*(i % 2), uni(np.asarray(d) + g.normal(0, .03, 3)), n, la*k, wi, a, b, c_, dobla=np.asarray(n)*.10, gr=f'{gr}{f}_{i}', pt=(pts or {}).get(f, .80))


def brazo(c, S, E, W, e=1.0, k=.05): c.tubo([S, mz(S, E, .45), E, mz(E, W, .30), mz(E, W, .80), W], np.array([.064, .050, .0410, .0430, .0300, .0270])*e, k=k, n=22)
def mano(m, H, w, u, s, e, tipo, col):
    """tipo 'puño': cerrada en el mango · 'gancho': tres dedos en la cuerda. w: hacia arriba, u: hacia el blanco, s: hacia el lado del pulgar."""
    c = Carne(); p = lambda a, b, q: H + (s*a + w*b + u*q)*e; r = .0108*e
    if tipo == 'puño':
        c.huevo(p(0, 0, -.036), np.array((.026, .040, .021))*e, np.stack([s, w, u], 1), k=0)
        for j, b in enumerate((.031, .0105, -.0100, -.0300)): c.tubo([p(-.024, b, -.026), p(-.034, b, .002), p(-.016, b, .030), p(.014, b, .030), p(.026, b, .012)], [r*1.05, r*1.05, r, r*.95, r*.85], k=.006, n=16)
        c.tubo([p(.018, .030, -.036), p(.034, .036, -.006), p(.022, .040, .026), p(-.002, .040, .036)], [r*1.25, r*1.15, r*1.05, r*.9], k=.010, n=12)
    else:
        c.huevo(p(0, -.004, -.062), np.array((.024, .036, .030))*e, np.stack([s, w, u], 1), k=0)
        for j, b in enumerate((.026, -.004, -.026)): c.tubo([p(-.006, b, -.046), p(-.022, b*.95, -.020), p(-.014, b*.85, .008), p(.008, b*.80, .008), p(.014, b*.80, -.012)], [r*1.05, r*1.05, r, r*.95, r*.85], k=.006, n=16)
        c.tubo([p(-.004, -.034, -.056), p(-.016, -.046, -.034), p(-.004, -.048, -.020)], [r, r*.9, r*.8], k=.006, n=8); c.tubo([p(.020, .014, -.060), p(.028, .026, -.034), p(.022, .034, -.014)], [r*1.2, r*1.1, r*.9], k=.010, n=10)
    P, T, N = c.malla(.0055*e); m.piel(P, T, N, lambda q, n: mzc((0, col*.55), (1, col*1.25))(n[:, 1]*.5 + .5), alfa=.7, base=.60, uv2=lambda q, n: np.stack([np.zeros(len(q)), np.full(len(q), 7.0)], 1)); return c


def materiales(m):
    t = (.56,)*3
    m.material('Piel', t); m.material('Pelo', t); m.material('Mojado', (.62,)*3, alfa=.9); m.material('Marfil', t, alfa=.8); m.material('Tela', t, alfa=.7); m.material('Flor', (.62,)*3, alfa=.6); m.material('Pluma', (.60,)*3); m.material('Brillo', emis=(1, 1, 1), fuerza=1.15)
TRONCO = np.array([(0, 1.020, -.660), (0, 1.010, -.450), (0, .965, -.170), (0, .975, .100), (0, 1.000, .260)])
def pintas_de(c, zs=(-.60, .02), n=70, semilla=4):
    """Las pintas claras del lomo: (centros, radios), en filas a los dos lados."""
    g = np.random.default_rng(semilla); O, D, R = [], [], []
    for q in (1, -1):
        for f, a in enumerate((16, 38, 61, 84)):
            for z in np.arange(zs[0], zs[1], .078): O.append(V(0, .98, z + .039*(f % 2) + g.uniform(-.012, .012))); b = math.radians(a + g.uniform(-5, 5)); D.append(V(q*math.sin(b), math.cos(b), 0)); R.append(g.uniform(.0130, .0215)*(1 - .10*f))
    P, _ = c.toca(np.array(O), np.array(D)); return P, np.array(R)


def centauro(h=.0125):
    m = Esculpido('Centauro', 5); m.jit = m.jit_p = .0; materiales(m); m.pieza('Raiz', (0, 0, 0)); c = Carne(); PA = patas_parado(True); cuerpo(c, PA); solo = c.copia()
    # el torso, girado: el hombro del arco adelante, el pecho hacia un lado
    th = math.radians(46); RT = ry(th); CH = V(0, 1.470, .200); T_ = Carne(); en_t = lambda a, b, d: CH + RT @ V(a, b, d)
    def tor(k_):
        k_.tubo([(0, 1.000, .165), (0, 1.140, .205), (0, 1.300, .205)], [.150, .116, .102], k=.10, n=14); k_.huevo(CH, (.150, .160, .102), RT @ rx(-.06), k=.08); [k_.huevo(en_t(q*.066, .030, .062), (.072, .058, .046), RT, k=.04) for q in (1, -1)]; [k_.huevo(en_t(q*.110, .060, -.055), (.062, .080, .040), RT, k=.05) for q in (1, -1)]
    tor(c); T_.L = list(solo.L); tor(T_)
    HO, HR = V(.004, 1.880, .268), ry(math.radians(3)) @ rx(math.radians(1.5)) @ rz(math.radians(-4)); e = 1.13
    c.tubo([(0, 1.560, .195), (0, 1.690, .205), (0, 1.810, .236)], [.080, .070, .074], k=.07, n=14); [c.tubo([en_t(q*.150, .095, -.005), en_t(q*.050, .170, 0)], [.050, .056], k=.05) for q in (1, -1)]
    S1, S2 = en_t(.176, .076, 0), en_t(-.176, .076, 0); G = V(.050, 1.640, .880); u = uni((.030, .030, 1)); D = G - u*.800; w = uni(np.cross(u, np.cross(uni((-.20, 1, 0)), u))); s = np.cross(w, u)
    E1, W1 = V(.262, 1.672, -.140), D - u*.085; E2, W2 = mz(S2, G, .52) + V(-.030, -.028, 0), G - u*.070 + V(-.006, 0, 0)
    CN = c.copia(); craneo(CN, HO, HR, e); SB = T_.copia(); [SB.tubo([S, mz(S, E, .45), E], [.064, .050, .041], k=.05, n=14) for S, E in ((S1, E1), (S2, E2))]
    brazo(c, S1, E1, W1); brazo(c, S2, E2, W2); craneo(c, HO, HR, e)
    P, T, N = malla_doble(c, h, [(HO + V(-.17, -.17, -.17), HO + V(.17, .16, .42), h*.46)])
    # el color y lo crema
    PI, PR = pintas_de(solo); LA = [np.array([S1, E1, W1]), np.array([S2, E2, W2])]; oj = [en(HO, HR, e)(OJO*(q, 1, 1)) for q in (1, -1)]
    def loc(P): return (np.asarray(P) - HO) @ HR/e
    def cara_col(P, N):
        q = loc(P); d = np.linalg.norm(q - (0, -.01, .06), axis=1); w_ = 1 - sm(.16, .24, d); w_ = np.maximum(w_, ((q[:, 2] > .10) & (np.abs(q[:, 0]) < .09) & (np.abs(q[:, 1]) < .13)).astype(float)); osc = np.exp(-(q[:, 0]/.032)**2)*sm(.02, .14, q[:, 2])*(1 - sm(.27, .30, q[:, 2])*.4)*(q[:, 1] > -.04)*.75 + .9*sm(.262, .285, q[:, 2]) + .55*np.exp(-((np.abs(q[:, 0]) - .050)/.030)**2 - ((q[:, 1] - .062)/.024)**2 - ((q[:, 2] - .055)/.05)**2); osc = np.clip(osc, 0, .92)[:, None]
        return (C['MA']*1.05)*(1 - osc) + C['OS']*osc, w_
    def torso_col(P, N):
        P = np.asarray(P); t = sm(1.06, 1.20, P[:, 1]); da = np.array([dlin(P, L)[0] for L in LA]); ua = np.array([dlin(P, L)[1] for L in LA]); k_ = da.argmin(0); ub = ua[k_, np.arange(len(P))]; b = np.where(da.min(0) < .085, sm(.30, .95, ub), 0)[:, None]; return (C['MA']*.98)*(1 - b) + C['OS']*b, t
    color, LP = pinta_ciervo(TRONCO, PA, cara_col, torso_col)
    def crema(P, N):
        P = np.asarray(P, float); y, z, x = P[:, 1], P[:, 2], np.abs(P[:, 0]); q = loc(P); f = np.full(len(P), -.5); da = np.min([dlin(P, L)[0] for L in LA], 0)
        f = np.maximum(f, np.minimum(.845 + .035*np.sin(z*7) - y, np.minimum(.42 - np.abs(z + .10), .10 - x)))          # la panza
        f = np.maximum(f, np.minimum(-.50 - z, .115*(1 - np.sqrt((x/.118)**2 + ((y - .925)/.150)**2))))          # el escudo de atrás
        f = np.maximum(f, np.minimum(np.minimum(z - .235 - .4*x, 1.10 - y), .115 - x))          # el pecho del ciervo
        n = RT[:, 2]; v = (P - CH) @ n; lat = np.abs((P - CH) @ RT[:, 0]); f = np.maximum(f, np.minimum(np.minimum(v - .045, .112 - lat), np.minimum(y - 1.16, np.minimum(1.66 - y, da - .058))))          # el pecho del torso
        gar = np.minimum(np.minimum(np.minimum(z - .235 + (1.80 - y)*.05, .36 - z), .062 - x), np.minimum(y - 1.60, 1.80 - y)); f = np.maximum(f, gar)          # la garganta
        me = np.minimum(np.minimum(-.058 - q[:, 1] + .10*sm(.10, .28, q[:, 2])*.55, .36 - q[:, 2]), np.minimum(q[:, 2] + .01, .16 - np.abs(q[:, 0]))); ant = .058 - np.min([np.linalg.norm(P - o - HR @ (OJO_N*(k, 1, 1))*.004*e, axis=1) for o, k in zip(oj, (1, -1))], 0)/e; ho = np.minimum(.030 - np.abs(q[:, 1] + .034), np.minimum(q[:, 2] - .225, .262 - q[:, 2]))
        f = np.maximum(f, np.maximum(np.where(np.abs(q[:, 1]) < .2, me, -.5), np.maximum(ant, ho)))
        dp = np.linalg.norm(P[:, None] - PI[None], axis=2) - PR[None]; f = np.maximum(f, -dp.min(1)); return np.clip(f, -.9, .9)
    PE = Peinado([(TRONCO[::-1], .20, Y), ([(0, 1.02, .30), (0, 1.25, .21), (0, 1.45, .20), (0, 1.66, .20), (0, 1.80, .235)][::-1], .125, Z), (LA[0], .045, Y), (LA[1], .045, Y), ([HO + HR @ V(0, -.045, .30)*e, HO + HR @ V(0, -.02, .12)*e, HO + HR @ V(0, .01, -.03)*e, HO + HR @ V(0, 0, -.13)*e], .080, Y)] + [(L, r, Z) for (_, L, _), r in zip(PA, (.052, .052, .062, .062))])
    m.en('Raiz'); m.piel(P, T, N, color, uv=PE(P, T), uv2=lambda P, N: np.stack([np.ones(len(P)), crema(P, N)], 1))
    cara(m, HO, HR, e)
    astas(m, HO, HR, e, [(.040, .088, -.022), (.078, .175, -.066), (.158, .300, -.120), (.262, .420, -.118), (.330, .540, -.050), (.338, .650, .030), (.318, .720, .075)],
          [(.075, [(0, 0, 0), (.012, .030, .070), (.022, .095, .125), (.012, .160, .148)], .0205, .95), (.235, [(0, 0, 0), (.040, .020, .060), (.075, .072, .105), (.080, .130, .122)], .0180, .95), (.47, [(0, 0, 0), (.055, .022, .020), (.110, .070, .030), (.135, .135, .018)], .0190, 1), (.68, [(0, 0, 0), (.060, .045, -.030), (.095, .105, -.050), (.098, .165, -.052)], .0165, 1), (.80, [(0, 0, 0), (-.045, .050, -.035), (-.062, .115, -.062), (-.050, .170, -.075)], .0140, 1)])
    return m, dict(c=c, solo=solo, T_=T_, PA=PA, CH=CH, RT=RT, HO=HO, HR=HR, e=e, S=(S1, S2), E=(E1, E2), W=(W1, W2), G=G, D=D, u=u, w=w, s=s, LA=LA, en_t=en_t, CN=CN, SB=SB)


def picaflor(m, o, R, e, gr='pic'):
    """Un picaflor en el aire: lomo esmeralda, garganta de rubí, alas en abanico."""
    L = en(o, R, e); c = Carne(); c.huevo(L((0, 0, 0)), np.array((.0165, .0165, .0180))*e, R, 0); c.tubo([L((0, -.004, -.008)), L((0, -.016, -.030)), L((0, -.032, -.052)), L((0, -.048, -.070))], np.array([.013, .0185, .0150, .0070])*e, .010*e, n=10); P, T, N = c.malla(.0036*e)
    def col(P, N): q = (np.asarray(P) - o) @ R/e; v = q[:, 2]*.55 - q[:, 1]*.75 + .012; g_ = sm(-.004, .006, .030 - np.linalg.norm(q - (0, -.016, .012), axis=1)); k = sm(.018, .026, v)[:, None]; c_ = mzc((-.09, C['VE1']), (0, C['VE0']), (.02, C['HO0']))(q[:, 1])*(1 - k) + C['G0']*k; return c_*(1 - g_[:, None]) + C['CO1']*g_[:, None]
    m.piel(P, T, N, col, uv2=lambda P, N: np.stack([np.full(len(P), .5), np.full(len(P), 11.0)], 1), alfa=.8, base=.58)
    with m.con(suav=.9, grupo=gr + 'b', par=7): m.tubo([L((0, -.001, .014)), L((0, -.002, .034)), L((0, -.005, .058))], [.0028*e, .0019*e, .0006*e], NEG, 'Marfil', n=6, jit=0)
    for z in (1, -1):
        with m.con(suav=.9, grupo=f'{gr}o{z}', par=7): m.gema(L((z*.0125, .0035, .0085)), R @ uni((z, .1, .4)), .0044*e, .0040*e, NEG*.4, 'Mojado', n=10)
        with m.con(suav=0, par=7): m.gema(L((z*.0155, .0055, .0110)), R @ uni((z, .3, .5)), .0013*e, .0010*e, (1, 1, 1), 'Brillo', n=6)
        for k in range(8): a = math.radians(-34 + 15*k); la = (.034 + .040*math.sin(math.pi*(.18 + .58*k/7)))*e; pluma(m, L((z*.013, -.008, -.026)), R @ uni(V(z*math.cos(a), .50 + .25*math.sin(a), -math.sin(a)*.9 - .1)), R @ V(0, .7, .7), la, .0085*e, C['VE1'], C['AZ1'], C['G3'], gr=f'{gr}{z}{k}', nb=7, pt=.6)
    for k in range(5): a = (k - 2)*.30; pluma(m, L((a*.006, -.046, -.068)), R @ uni(V(a*.6, -.72, -.70)), R @ V(0, .7, -.7), .040*e, .0065*e, C['VE1'], C['VE0'], C['CO1'], gr=f'{gr}t{k}', nb=6, pt=.7)
def vestir_centauro(m, q):
    c, solo, T_, PA, CH, RT, HO, HR, e, G, D, u, w, s, en_t, CN, SB = (q[k] for k in ('c', 'solo', 'T_', 'PA', 'CH', 'RT', 'HO', 'HR', 'e', 'G', 'D', 'u', 'w', 's', 'en_t', 'CN', 'SB')); S1, S2 = q['S']; L = en(HO, HR, e); tela = lambda a, b, y0, y1: (lambda P, N: mzc((0, a), (1, b))((P[:, 1] - y0)/(y1 - y0))); t7 = lambda P, N: np.stack([np.full(len(P), .5), np.full(len(P), 7.0)], 1); t10 = lambda P, N: np.stack([np.full(len(P), .5), np.full(len(P), 10.0)], 1); trama = lambda P, N: np.stack([P[:, 2] + P[:, 0]*.6, P[:, 1] + P[:, 0]*.4], 1)
    for _, l, _ in PA: pezuna(m, l, 1)
    arco(m, G, w, u, True, D); flecha(m, D + u*.004, G + u*.115); mano(m, G, w, u, -s, .94, 'puño', C['OS']*1.7); mano(m, D, w, u, -s, .94, 'gancho', C['OS']*1.7)
    # ---------- coraza: cuero verde y, encima, hojas de acero verde con filete de oro
    def reg(P): l = (P - CH) @ RT; a = P[:, 1] - 1.236; esc = .118 - np.maximum(0, .078 - np.abs(l[:, 0]))*1.15*(l[:, 2] > -.02) - l[:, 1]; return np.minimum(np.minimum(a, esc), np.min([np.linalg.norm(P - S - RT @ V(k*.022, -.006, 0), axis=1) - .082 for S, k in ((S1, 1), (S2, -1))], 0))
    caja = (V(-.30, 1.18, -.02), V(.30, 1.70, .46)); O = m.prenda(T_, .013, reg, h=.0085, caja=caja, col=tela(C['VE2'], C['VE1'], 1.24, 1.60), alfa=.7, uv2=t7, base=.56)
    with m.con(suav=.9, par=11): m.ribete(O, .0068, C['OR1'], 'Marfil', n=7, cada=3, jit=0)
    ang = lambda a: RT @ V(math.sin(a), 0, math.cos(a))
    for f, (y, n, La, wi) in enumerate(((1.325, 15, .105, .034), (1.375, 14, .108, .036), (1.428, 13, .108, .038), (1.480, 11, .102, .038))):          # las escamas de hoja, de abajo hacia arriba
        for i in range(n):
            a = TAU*(i + .5*(f % 2))/n; r = ang(a); fr = math.cos(a)
            if f == 3 and (abs(abs(a - math.pi) - math.pi/2) < .42 or abs(fr) < .25): continue
            if f == 2 and abs(fr) < .16: continue
            p, nn = T_.toca(V(CH[0], y, CH[2]), r, .4, .016); k = .5 + .5*math.sin(i*2.1 + f); placa(m, T_, p, V(0, -1, 0), La, wi, .0155 + .0035*f, mz(C['VE2'], C['VE1'], .25 + .4*k), mz(C['VE1'], C['VE0'], .35 + .5*k), alza=.008, borde=.0020, gr=f'e{f}{i}')
    # el pectoral: dos alas de oro que nacen de una esmeralda
    pc, nc = T_.toca(en_t(0, .020, 0), RT @ Z, .4, .030); joya(m, pc, nc, .024, C['VE0']*1.15, 'pecho'); up_ = uni(Y - nc*nc[1]); la_ = np.cross(up_, nc)
    for k in (1, -1):
        for j, (an, La, wi) in enumerate(((68, .125, .023), (44, .115, .021), (20, .098, .019), (-4, .078, .017), (-30, .058, .015))): a = math.radians(an); d = la_*k*math.cos(a) + up_*math.sin(a); placa(m, T_, pc + d*.024 - nc*.02, d, La, wi, .026 - .001*j, C['OR1'], C['OR0'], oro=False, alza=.006, gr=f'al{k}{j}', nervio=False, mat='Marfil')
    for k in (-1, 0, 1): placa(m, T_, pc - up_*.026 + la_*k*.012 - nc*.02, uni(-up_ + la_*k*.38), .075 - .018*abs(k), .015, .026, C['OR1'], C['OR0'], oro=False, alza=.004, gr=f'co{k}', nervio=False, mat='Marfil')
    # ---------- cinturón, hebilla y faldón
    O = m.prenda(T_, .021, lambda P: .019 - np.abs(P[:, 1] - 1.232), h=.0085, caja=caja, col=lambda P, N: np.repeat(C['CU1'][None], len(P), 0), alfa=.7, uv2=t7)
    with m.con(suav=.9, par=11): m.ribete(O, .0050, C['OR1'], 'Marfil', n=6, cada=3, jit=0)
    for f, (y, n, La, wi, ab) in enumerate(((1.150, 18, .175, .036, .010), (1.186, 18, .155, .035, .020), (1.220, 16, .125, .033, .032))):
        for i in range(n):
            a = TAU*(i + .5*(f % 2))/n; r = V(math.sin(a), 0, math.cos(a)); p, nn = T_.toca(V(0, y, .200), r, .4, ab); d = r*.62 + V(0, -.72 - .10*math.cos(a), 0); g = .5 + .5*math.cos(a*3 + f); hoja(m, p, uni(d + nn*.12), uni(nn + r*.3), La*(1 + .10*math.cos(a)), wi, mz(C['VE1'], C['HO2'], g), mz(C['VE0'], C['HO1'], .3 + .5*g), dobla=V(0, -.22, 0) + r*.05)
    p, nn = T_.toca(V(0, 1.232, .205), RT @ ry(-.35) @ Z, .4, .024); joya(m, p, nn, .026, C['CO1'], 'heb')
    for k in (-1, 1): colgante(m, p + np.cross(Y, nn)*k*.030 - Y*.012, .040, f'hb{k}', C['CO1'], cae=V(0, -1, 0) + nn*.35)
    # ---------- hombreras: hojas grandes que siguen la curva del hombro
    for S, k, E in ((S1, 1, q['E'][0]), (S2, -1, q['E'][1])):
        ax = uni(E - S); ar = uni(Y - ax*ax[1]); ce = np.cross(ax, ar)
        for j, (atras, La, wi, su) in enumerate(((.012, .150, .046, .012), (-.022, .135, .044, .022), (-.050, .110, .040, .032))):
            for h_ in ((-1, 1, 0) if j < 2 else (0,)):
                r = uni(ar*math.cos(h_*.80) + ce*math.sin(h_*.80)); p, nn = SB.toca(S + ax*atras, r, .3, su); placa(m, SB, p, ax*.95 + ce*h_*.10, La*(1 - .14*abs(h_)), wi, su + (.004 if h_ == 0 else 0), C['VE2'], mz(C['VE1'], C['VE0'], .75), alza=.020, t=.007, borde=.0036, gr=f'ho{k}{j}{h_}')
        pj, nj = SB.toca(S - ax*.052, ar, .3, .046); joya(m, pj, nj, .017, C['CO1'], f'hom{k}')
    # ---------- brazales
    for i, (E, W) in enumerate(zip(q['E'], q['W'])):
        B = Carne(); brazo(B, E - (W - E)*.4, E, W); d = uni(W - E); l = np.linalg.norm(W - E); O = m.prenda(B, .0085, lambda P: np.minimum((P - E) @ d - l*.30, l*.88 - (P - E) @ d), h=.0085, col=lambda P, N: np.repeat(C['CU0'][None], len(P), 0), alfa=.7, uv2=t7)
        with m.con(suav=.9, par=11): m.ribete(O, .0056, C['OR1'], 'Marfil', n=6, cada=2, jit=0)
        for h_ in range(5): a = TAU*h_/5 + .3; S_, N_ = marco(d, Y); r = S_*math.cos(a) + N_*math.sin(a); p, nn = B.toca(E + d*l*.82, r, .12, .011); placa(m, B, p, -d, l*.50, .017, .011, C['VE2'], C['VE1'], alza=.004, borde=.0019, gr=f'br{i}{h_}')
    # ---------- la manta del lomo
    def man(P): z = P[:, 2]; return np.minimum(np.minimum(z + .395, -.055 - z), P[:, 1] - .845 - .030*np.cos((z + .225)*TAU/.34))
    su_m = lambda P: .012 + .016*sm(1.02, .84, P[:, 1]); O = m.prenda(solo, su_m, man, h=.0095, col=tela(C['VE3'], C['VE1'], .82, 1.10), alfa=.7, uv=trama, uv2=t10)
    with m.con(suav=.9, par=11): m.ribete(O, .0082, C['OR1'], 'Marfil', n=7, cada=2, jit=0)
    for o_, n_ in O:
        for i in range(0, len(o_) - 1, max(1, len(o_)//54)):
            if o_[i][1] < .93:
                with m.con(suav=.5, par=7): m.mechon(o_[i], V(0, -1, 0) + n_[i]*.12, .040, .0055, .0035, C['OR1'], C['OR0'], arriba=n_[i], mat='Tela')
    for k in (1, -1):          # el bordado: un asta que brota, en hilo de oro
        for Q in ([(0, .865), (0, .92), (0, .985), (0, 1.04)], [(0, .90), (.045, .915), (.080, .955), (.092, 1.005)], [(0, .90), (-.045, .915), (-.080, .955), (-.092, 1.005)], [(.052, .922), (.050, .955), (.040, .985)], [(-.052, .922), (-.050, .955), (-.040, .985)], [(.078, .952), (.108, .962), (.125, .985)], [(-.078, .952), (-.108, .962), (-.125, .985)]):
            Z_ = fina([(z, y, 0) for z, y in Q], 12); O_ = np.array([V(0, y, -.225 + z) for z, y in Z_[:, :2]]); P1, N1 = solo.toca(O_, np.repeat(V(k, 0, 0)[None], 12, 0), .5, .0); P1 = P1 + N1*(su_m(P1) + .002)[:, None]
            with m.con(suav=.6, par=11): m.trazo(list(zip(P1, N1)), .0105, .0060, C['OR0'], 'Marfil', perfil=lambda t: 1 - .70*t)
    # ---------- el carcaj, con las flechas de pluma de garza
    a, b = V(-.226, .885, -.250), V(-.292, 1.215, -.420); d = uni(b - a); S_, N_ = marco(d, X); r = .048; ani = lambda t, f: np.array([mz(a, b, t) + (S_*math.cos(x) + N_*math.sin(x)*.86)*r*f for x in np.arange(20)*TAU/20])
    with m.con(suav=.92, grupo='car', pliegue=60, par=7, col=lambda P, N: mzc((0, C['CU2']), (.5, C['CU1']), (1, C['CU0']))((np.asarray(P) - a) @ d/np.linalg.norm(b - a))): m.loft([ani(-.06, .30), ani(-.05, .62), ani(-.01, .84), ani(.10, .92), ani(.55, .98), ani(.98, 1.04), ani(1.0, 1.06), ani(1.0, .94), ani(.90, .90)], C['CU1'], 'Tela', (True, True), jit=0)
    for t_, g in ((.05, 1.02), (.50, 1.05), (.97, 1.13)):
        with m.con(suav=.9, grupo=f'arc{t_}', par=11): m.loft([ani(t_ - .040, g*.96), ani(t_ - .038, g*1.02), ani(t_, g*1.06), ani(t_ + .038, g*1.02), ani(t_ + .040, g*.96)], C['OR1'], 'Marfil', (False, False), jit=0)
    g = np.random.default_rng(2)
    for i in range(9):
        an = i*2.4; rr = r*.68*math.sqrt((i + .4)/9); p = b + (S_*math.cos(an) + N_*math.sin(an)*.86)*rr - d*.04; dd = uni(d + (S_*math.cos(an) + N_*math.sin(an))*.10 + g.normal(0, .02, 3)); al = .150 + .05*g.uniform()
        with m.con(suav=.8, par=4, vuela=.6): m.tubo([p, p + dd*al], [.0055, .0055], C['AS3'], 'Tela', n=6, jit=0)
        for k in range(3): x = TAU*k/3 + i; ee = uni(np.cross(dd, S_*math.cos(x) + N_*math.sin(x))); pluma(m, p + dd*(al - .100) + ee*.006, dd + ee*.12, np.cross(dd, ee), .105, .021, C['G1'], C['G0'], (C['CO1'], C['AZ1'], C['PI1'])[i % 3], gr=f'cq{i}{k}')
    # ---------- la capa de plumas de garza: nace en los hombros y vuela hacia atrás sobre el lomo
    esp = lambda v: np.array([curva([(0, x0), (.25, x1), (.55, x2), (.8, x3), (1, x4)], v) for x0, x1, x2, x3, x4 in ((1.590, 1.480, 1.330, 1.235, 1.225), (.105, .010, -.150, -.330, -.480))]); an_ = lambda v: float(np.interp(v, [0, .3, .7, 1], [.135, .165, .215, .250]))
    def sup(x, v): y, z = esp(v); W = an_(v); f = x*x; return V(x*W + .012*v, y - f*(.030 + .055*v) + .012*v*math.sin(x*7), z + f*(.075 - .02*v))
    def fila(v, n, ext=1.0):
        B = []
        for i in range(n): x = (-1 + 2*(i + .5)/n)*ext; p = sup(x, v); dv = uni(sup(x*1.03, min(1.2, v + .03)) - p); dx = uni(sup(x + .03, v) - sup(x - .03, v)); nn = np.cross(dv, dx); nn = nn if nn @ V(0, .7, -.7) > 0 else -nn; B.append((p + nn*(.004 + .010*(1 - v)), uni(nn), dv))
        return B
    az = (C['G1'], C['G2'], C['G4']); me = (C['G0'], C['G1'], C['G2']); bl = (C['G0'], C['G0'], C['G0'])
    capa(m, None, [(fila(.70, 13), lambda t: .30 + .06*math.sin(math.pi*t), .036, az), (fila(.55, 13), .22, .036, az), (fila(.42, 12), .20, .036, me), (fila(.28, 12), .17, .034, me), (fila(.15, 11), .15, .032, bl), (fila(.04, 11), .125, .029, bl)], pts={0: .50, 1: .66})
    # ---------- cuello: gorguera de plumitas y torques de oro
    ej0, ej1 = V(0, 1.590, .197), V(0, 1.690, .205); dn = uni(ej1 - ej0)
    for f, (h_, La, n) in enumerate(((.012, .095, 20), (.034, .075, 18), (.052, .055, 16))):
        for i in range(n): a = TAU*(i + .5*f)/n; S_, N_ = marco(dn, Z); r = S_*math.cos(a) + N_*math.sin(a); p, nn = CN.toca(mz(ej0, ej1, h_/.1), r, .3, .006); pluma(m, p, uni(-dn*.80 + r*.62), uni(r + dn*.3), La, .019, C['G0'], C['G0'], C['G1'] if f else C['AZ1'], dobla=-dn*.25, gr=f'go{f}{i}')
    S_, N_ = marco(dn, Z); A = [S_*math.cos(a) + N_*math.sin(a) for a in np.linspace(0, TAU, 33)[:-1]]; P1, _ = CN.toca(np.repeat((ej0 + dn*.066)[None], 32, 0), np.array(A), .3, .008); P1 = np.concatenate([P1, P1[:1]])
    with m.con(suav=.9, grupo='torq', par=11): m.tubo(P1, [.0088]*33, C['OR1'], 'Marfil', n=9, arriba=dn, tapas=(False, False), jit=0)
    p, nn = CN.toca(ej0 + dn*.050, uni(HR @ Z*1.0 + RT @ Z*.3), .3, .012); joya(m, p, nn, .0175, C['CO1'], 'cue')
    # ---------- la melena: nace entre las astas, corre por la nuca y cae hacia los dos lados, con el viento de frente
    g = np.random.default_rng(12); M = []; cresta = [(0, L((0, .098, .022))), (.18, L((0, .099, -.045))), (.40, L((0, .062, -.105))), (.62, V(0, 1.800, .135)), (.82, V(0, 1.715, .118)), (1, V(0, 1.640, .105))]
    for capa_, (n, ab_, la0, wi) in enumerate(((30, .062, .34, 1.35), (30, .040, .31, 1.20), (26, .018, .27, 1.05))):
        for k in range(n):
            f = (k + .5*(capa_ % 2))/(n - .5); la_ = (1 if k % 2 else -1); cp = np.array(curva(cresta, min(1, f))); an = ab_*la_*g.uniform(.75, 1.1); p, nn = CN.toca(cp - V(0, .045, -.055) + X*an*.8, uni(V(an*9, .75 - .55*f, -.62)), .3, -.003); la = la0*(.80 + .35*math.sin(math.pi*min(1, .25 + .75*f)))*g.uniform(.90, 1.12); ond = g.uniform(-.5, .5)
            sale = uni(nn*.75 + V(la_*.10, .20 - .25*f, -.75)); M.append(([p, p + sale*la*.26, p + sale*la*.40 + V(la_*(.012 + ab_*.2), -.030, -.30*la), p + sale*la*.42 + V(la_*(.020 + ab_*.4) + .010*ond, -.050 - .10*la, -.62*la), p + sale*la*.40 + V(la_*(.022 + ab_*.5), -.060 - .32*la - .02*ond, -.84*la)], wi*g.uniform(.88, 1.12)))
    mechones(m, M, mz(C['PE2'], C['PE1'], .65), C['PE0'], w=.0205, t=.0095, n=11, nor=lambda p: uni(V(p[0]*4, .55, -.7)))
    # la diadema: un hilo de oro y una esmeralda en la frente
    DI = [L((x, .092 + .012*(1 - (x/.066)**2) - .010*(1 - abs(x)/.066)*0, .034 + .034*(1 - (x/.066)**2))) for x in np.linspace(-.066, .066, 17)]; P1, N1 = CN.apoya(np.array(DI), .004)
    with m.con(suav=.9, grupo='dia', par=11): m.tubo(P1, [.0036]*17, C['OR1'], 'Marfil', n=6, arriba=HR @ Y, jit=0)
    p, nn = CN.apoya(np.array([L((0, .098, .072))]), .006); joya(m, p[0], nn[0], .0135, C['VE0'], 'fre')
    for k in (1, -1): p1, n1 = CN.apoya(np.array([L((k*.030, .098, .064))]), .005); joya(m, p1[0], n1[0], .0075, C['CO1'], f'fr{k}')
    for k in (1, -1):
        p0 = L((k*.086, -.020, -.040)); pf = en_t(k*.085, .055, .125); trenza(m, [p0, p0 + V(k*.024, -.075, .012), mz(p0, pf, .55) + V(k*.030, .015, .035), pf, pf + V(0, -.105, .022)], .0135, C['PE1'], C['PE0'], f'{k}', cuentas=(.36, .66, .985))
    # ---------- la cola, corta y alzada, blanca por debajo
    b0 = V(0, 1.085, -.628); M = []; g = np.random.default_rng(8)
    for k in range(30): a = g.uniform(-1, 1); al = k/29; la = .19 + .05*g.uniform(); d0 = uni(V(a*.50, .50 - .75*al, -.80)); M.append(([b0 + V(a*.020, .010 - .030*al, .012), b0 + d0*la*.40 + V(0, .022, 0), b0 + d0*la*.75 + V(a*.02, .008, 0), b0 + d0*la + V(a*.03, -.035, .0)], g.uniform(.85, 1.2)))
    mechones(m, M[:13], C['LO'], C['PE1'], w=.022, t=.010, nor=lambda p: uni(V(p[0]*2, .8, -.5))); mechones(m, M[13:], C['CR1'], C['G0'], w=.022, t=.010, nor=lambda p: uni(V(p[0]*2, -.3, -.9)))
    # ---------- canilleras de hoja en las cuatro patas
    for i, (_, l, _) in enumerate(PA):
        B = Carne(); B.tubo(l, _r := (RAD_D if i < 2 else RAD_T), k=.0, n=34); de = i < 2; a_, b_ = (l[3], l[5]) if de else (l[3], l[6]); d = uni(b_ - a_); fr = uni(Z*(1 if de else -1)*(1 if de else -1) - d*d[2]) if abs(d[2]) < .8 else uni(Y - d*d[1]); p, nn = B.toca(mz(a_, b_, .02 if de else .10), fr, .12, .004); placa(m, B, p, d, .200 if de else .250, .026, .0045, C['VE2'], C['VE0'], alza=.004, borde=.0030, gr=f'can{i}', t=.007)
    # ---------- pelo del pecho del ciervo y de los menudillos
    B = [V(x*(1 - .3*abs(y - .95)/.1), y, .40) for y in np.linspace(.80, 1.06, 7) for x in np.linspace(-.075, .075, 6)]; g = np.random.default_rng(7); barba(m, c, [np.array(b) + V(g.uniform(-.008, .008), g.uniform(-.015, .015), 0) for b in B for _ in range(2)], lambda p, n: V(p[0]*1.4, -1, .10), .105, mz(C['CR1'], C['CR'], .55), C['CR'], w=.0115)
    # ---------- un picaflor que viene por los copihues
    zp = uni(V(-.60, -.16, .78)); xp = uni(np.cross(Y, zp)); picaflor(m, HO + V(.300, .285, -.150), np.stack([xp, np.cross(zp, xp), zp], 1), 1.25)
    # ---------- lo que cuelga de las astas
    for k, (p, l) in enumerate((((.150, .285, -.108), .050), ((.236, .388, -.106), .072), ((.318, .520, -.052), .045))):
        for z in (1, -1): colgante(m, L(np.array(p)*(z, 1, 1)) - Y*.012, l, f'as{k}{z}', (C['VE0'], C['CO1'], C['AZ0'])[k])
    for k, (p, l, cae) in enumerate((((.062, .110, .012), .064, (.5, -.75, .5)), ((.050, .118, -.055), .058, (.75, -.55, -.35)), ((.026, .116, .040), .052, (.10, -.45, .9)))):
        for z in (1, -1): copihue(m, L(np.array(p)*(z, 1, 1)), l, f'{k}{z}', cual=k + (z > 0)*3, cae=HR @ (np.array(cae)*(z, 1, 1)))
    for k in range(7):          # hojas al pie de las astas
        for z in (1, -1): a = -1.2 + k*.55; p = L((z*(.046 + .012*math.cos(a)), .092, -.022 + .034*math.sin(a))); d = HR @ uni(V(z*(.6 + .5*math.cos(a)), .10 + .15*(k % 2), .9*math.sin(a))); hoja(m, p, d, HR @ V(0, 1, .1), .062 + .012*(k % 3), .0165, C['HO2'], C['HO0'], dobla=(0, -.35, 0), oro=False, t=.0025)
    return m


# ====================================================================================================== la garza arquera
OJ_G = dict(c=V(.0275, .0110, .0350), n=uni((.86, .10, .46)), r=.0270, a=.0268, u=.0200, d=.0160, alza=.24, dentro=1.045)
OJ_P = dict(c=V(.0235, .0080, .0290), n=uni((.66, .10, .74)), r=.0150, a=.0148, u=.0128, d=.0118, alza=.10)          # el del polluelo
def craneo_g(c, o, R, e):
    L = en(o, R, e); h = lambda p, r, G=None, k=.02: c.huevo(L(p), np.array(r)*e, R @ (np.eye(3) if G is None else G), k*e)
    h((0, 0, 0), (.0440, .0450, .0700), k=.03); h((0, -.012, -.040), (.036, .040, .046), k=.03); c.tubo([L((0, .004, .030)), L((0, -.002, .070)), L((0, -.006, .098))], np.array([.038, .0275, .0200])*e, k=.030*e, n=8)
    for q in (1, -1): c.tubo([L((q*.016, .020, .078)), L((q*.0310, .0360, .052)), L((q*.0400, .0370, .014)), L((q*.032, .0290, -.024))], np.array([.004, .0090, .0085, .003])*e, k=.012*e, n=12); c.huevo(L(OJ_G['c']*(q, 1, 1) + OJ_G['n']*(q, 1, 1)*.007), np.array((.0295, .0285, .0285))*e, R, .006*e, True)
    parpados(c, o, R, e, OJ_G)
def pico(m, o, R, e, largo=.275, abre=.0, huesos=None):
    """Pico de daga: dos mandíbulas, lomo oscuro, punta gris."""
    L = en(o, R, e); us = np.linspace(0, 1, 15); z0 = .062
    for nom, sg in (('arr', 1), ('aba', -1)):
        if huesos: m.en(huesos[0 if sg > 0 else 1])
        S = []
        for u in us:
            w = .0205*(1 - u)**.80*(1 - .25*u*(1 - u)) + .0006; al = (.0165 if sg > 0 else .0105)*(1 - u)**.72 + .0004; c0 = V(0, -.0065 - .010*u*u + (0 if sg > 0 else -abre*u - .0004), z0 + largo*u*(1 if sg > 0 else .97)); S.append(np.array([L(c0 + V(w*math.cos(a), sg*al*abs(math.sin(a))**.80, 0)) for a in np.linspace(0, math.pi, 11)] + [L(c0 + V(x, -sg*.0006, 0)) for x in (-w*.5, 0, w*.5)]))
        def co(P, N, sg=sg): q = (np.asarray(P) - o) @ R/e; u = (q[:, 2] - z0)/largo; k = mzc((0, C['PI0']), (.35, C['PI0']*.98), (.75, C['PI1']), (1, C['G3']))(u); lo = np.exp(-(q[:, 0]/.0055)**2)*(sg > 0)*(1 - .3*u); return k*(1 - .72*lo[:, None]) + NEG*(.72*lo[:, None])
        with m.con(suav=.9, grupo='pic' + nom + f'{o[0]:.3f}', pliegue=60, par=7, col=co): m.loft(S, C['PI0'], 'Marfil', (True, True), jit=0)
    if huesos: m.en(huesos[0])
    for q in (1, -1):
        with m.con(suav=.4, par=7): m.mechon(L((q*.0125, .0035, z0 + .032)), R @ V(q*.10, .02, 1), .030*e, .0026*e, .0012*e, NEG, NEG, arriba=R @ V(q, .4, 0), mat='Tela', jit_p=0)
def penacho(m, P, w, c0, c1, gr, t=.0022, nb=22, perfil=((0, .35), (.12, .8), (.5, 1), (.85, .75), (1, .02)), nor=Y):
    """Una pluma larguísima que ondea: cinta con lomo, por una curva."""
    P = fina(P, nb); G1, G2, SS = [], [], []; N0 = np.asarray(nor, float); g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); g /= g[-1]
    for i, p in enumerate(P): d = uni(P[min(i + 1, nb - 1)] - P[max(i - 1, 0)]); S, N0 = marco(d, N0); f = w*float(np.interp(g[i], *zip(*perfil))); SS.append(S); G1.append([p - S*f - N0*f*.35, p - S*f*.5, p + N0*t, p + S*f*.5, p + S*f - N0*f*.35]); G2.append([p - S*f - N0*f*.35, p - S*f*.5 - N0*t, p - N0*t, p + S*f*.5 - N0*t, p + S*f - N0*f*.35])
    al = lambda Q, P=P: dlin(Q, P)[1]; rl = riel(P, SS); Lg = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); k = dict(suav=.9, pliegue=80, par=lambda Q: 8 + .89*al(Q), vuela=0.0, largo=lambda Q: al(Q)*Lg, canta=rl, col=lambda Q, N: mzc((0, c0), (.7, mz(c0, c1, .6)), (1, c1))(al(Q)))
    for nom, G, sg in (('a', G1, 1), ('b', G2, -1)):
        for i in range(nb - 1): pass
        n_ = [marco(uni(P[min(i + 1, nb - 1)] - P[max(i - 1, 0)]), nor)[1] for i in range(nb)]
        with m.con(grupo=gr + nom, **k): m.manto(G, c0, mat='Pluma', fuera=lambda x, sg=sg: x - n_[int(np.argmin(np.linalg.norm(P - x, axis=1)))]*sg, jit=0)
def cinta(m, P, w, col0, col1, gr, nor=X, oro=True, t=.0030, nb=26, punta=True, ancho=None):
    """Cinta de tela que ondea por una curva, con filete de oro a los dos lados."""
    P = fina(P, nb); G1, G2, SS, NN = [], [], [], []; N0 = np.asarray(nor, float); g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); Lg = g[-1]; g = g/Lg
    for i, p in enumerate(P):
        d = uni(P[min(i + 1, nb - 1)] - P[max(i - 1, 0)]); S, N0 = marco(d, N0); f = w*(float(np.interp(g[i], *zip(*ancho))) if ancho else 1); SS.append(S); NN.append(N0); pp = p - d*(f*.55 if punta and i == nb - 1 else 0); f2 = lambda x: p + S*f*x + d*(f*.75*(1 - abs(x)) if punta and i == nb - 1 else 0)
        G1.append([f2(x) + N0*t*(1 - .6*x*x) for x in (-1, -.5, 0, .5, 1)]); G2.append([f2(x) - N0*t*(1 - .6*x*x) for x in (-1, -.5, 0, .5, 1)])
    al = lambda Q, P=P: dlin(Q, P)[1]; rl = riel(P, SS)
    for nom, G, sg in (('a', G1, 1), ('b', G2, -1)):
        with m.con(suav=.9, grupo=gr + nom, pliegue=70, par=10, vuela=.5, largo=lambda Q: al(Q)*Lg, canta=rl, col=lambda Q, N, sg=sg: mzc((0, col0), (1, col1))(al(Q))*(1 if sg > 0 else .80)): m.manto(G, col0, mat='Tela', fuera=lambda x, sg=sg: x - NN[int(np.argmin(np.linalg.norm(P - x, axis=1)))]*sg, jit=0)
    if oro:
        G = (np.array(G1) + np.array(G2))/2; O = list(G[:, 0]) + list(G[-1, 1:4]) + list(G[::-1, 4])
        with m.con(suav=.85, grupo=gr + 'o', par=11): m.tubo(O, [.0030]*len(O), C['OR1'], 'Marfil', n=5, arriba=nor, jit=0)
def plumaje(m, c, filas, gr, sube=.001, alza=.08, nb=6, salvo=None, peso=None):
    """Plumitas en hileras, como tejas. filas: [(orígenes, direcciones de salida, hacia dónde caen, largo, ancho, (base, medio, punta))]"""
    for f, (O, D, cae, La, wi, co) in enumerate(filas):
        P, N = c.toca(np.asarray(O, float), np.asarray(D, float), .45, sube); g = np.random.default_rng(f + 40)
        for i, (p, n) in enumerate(zip(P, N)):
            if salvo is not None and salvo(p[None])[0] < .030: continue
            v = np.asarray(cae(p, n) if callable(cae) else cae, float); v = uni(v - n*np.dot(v, n) + g.normal(0, .05, 3)); a, b, c_ = co(p, n) if callable(co) else co; l = La*g.uniform(.92, 1.08)
            with m.con(**(dict(peso=peso(p)) if peso else {})): pluma(m, p - v*l*.12, uni(v + n*alza), n, l, wi, a, b, c_, dobla=-n*alza*.55, gr=f'{gr}{f}_{i}', nb=nb)
def ala(m, L_, capas, gr, n0, peso=None):
    """Las plumas de un brazo-ala, colgadas de la línea L_ (hombro, codo, muñeca). capas: [(cuántas, de t0 a t1, largo(t), ancho, dirección(t), corre, (base, medio, punta), pt[, cuánto sube])]; n0: hacia dónde mira la cara de afuera."""
    P = fina(L_, 40)
    for f, K_ in enumerate(capas):
        (n, t0, t1, La, wi, di, corre, (a, b, c_), pt), alto = K_[:9], (K_[9] if len(K_) > 9 else 0)
        g = np.random.default_rng(f + 70)
        for i in range(n):
            t = t0 + (t1 - t0)*(i + .5)/n; j = t*39; k = min(int(j), 38); p = mz(P[k], P[k + 1], j - k); d = uni(np.asarray(di(t), float) + g.normal(0, .025, 3)); eje = uni(P[min(k + 2, 39)] - P[max(k - 1, 0)]); nn = np.cross(eje, d); nn = nn if nn @ np.asarray(n0) > 0 else -nn
            with m.con(**(dict(peso=peso(t)) if peso else {})): pluma(m, p + nn*(corre + .0022*(i % 2)) + V(0, alto, 0), d, uni(nn), La(t)*g.uniform(.95, 1.05), wi, a, b, c_, dobla=nn*-.06 + V(0, -.05, 0), gr=f'{gr}{f}_{i}', pt=pt, nb=10)
def pata_g(m, L_, gr, r=.0150, anillos=((.56, 'CO1'),)):
    """Zanca de garza: caña con escamas en anillos y nudillos oscuros. L_: rodilla de plumas, talón, pie."""
    P = np.asarray(L_, float); Q = np.concatenate([[mz(P[i], P[i + 1], t) for t in np.linspace(0, 1, 26, endpoint=i == len(P) - 2)] for i in range(len(P) - 1)]); s = np.linspace(0, len(P) - 1, len(Q)); nudo = np.exp(-((s - 1)/.055)**2); R_ = r*(1.0 - .10*s) + r*.62*nudo + r*.045*np.sin(np.arange(len(Q))*2.4)
    with m.con(suav=.8, grupo='za' + gr, pliegue=50, par=7, col=lambda X_, N: mzc((0, C['PI0']*.92), (1, C['PI1']))(np.abs(np.sin(dlin(X_, P)[1]*58))*.55 + .1)*(1 - .55*np.exp(-(np.linalg.norm(np.asarray(X_) - P[1], axis=1)/.030)**2))[:, None]): m.tubo(Q, R_, C['PI1'], 'Marfil', n=10, arriba=X, jit=0)
    for t, col in anillos:
        p = mz(P[1], P[2], t); d = uni(P[2] - P[1]); S, N = marco(d, Z); rr = r*1.05
        with m.con(suav=.9, grupo=f'an{gr}{t}', par=11): m.loft([np.array([p + d*h + (S*math.cos(a) + N*math.sin(a))*rr*k for a in np.arange(16)*TAU/16]) for h, k in ((-.016, 1.0), (-.015, 1.25), (-.009, 1.38), (0, 1.22), (.009, 1.38), (.015, 1.25), (.016, 1.0))], C['OR1'], 'Marfil', (False, False), jit=0)
        for k in range(3): a = k*TAU/3 + .4; q = p + (S*math.cos(a) + N*math.sin(a))*rr*1.3 + d*.010; joya(m, q, S*math.cos(a) + N*math.sin(a), .0055, C[col], f'{gr}{t}{k}')
def dedos_g(m, p, fr, gr, piso=True, largo=.150, cae=0.0):
    """Tres dedos adelante y uno atrás, con uñas."""
    fr = uni(np.asarray(fr, float)); s = uni(np.cross(Y, fr)) if abs(fr[1]) < .9 else X; up = np.cross(fr, s)
    for k, (an, l) in enumerate(((-32, .86), (0, 1.0), (32, .86), (180, .58))):
        a = math.radians(an); d = fr*math.cos(a) + s*math.sin(a); la = largo*l
        Q = [p, p + d*la*.18 + up*.004, p + d*la*.45 + up*(.002 - .3*cae*la), p + d*la*.75 + up*(-.003 - .75*cae*la), p + d*la - up*(.006 + 1.15*cae*la)]; Q = fina(Q, 18); Q[:, 1] = np.maximum(Q[:, 1], .0085) if piso else Q[:, 1]
        with m.con(suav=.8, grupo=f'de{gr}{k}', pliegue=50, par=7, col=lambda X_, N: np.repeat(mz(C['PI0'], C['PI1'], .5)[None], len(X_), 0)): m.tubo(Q, [.0125*(1 - .45*i/17)*(1 + .10*math.sin(i*2.1)) for i in range(18)], C['PI1'], 'Marfil', n=8, arriba=up, jit=0)
        with m.con(suav=.5, par=7): m.mechon(Q[-1], uni(Q[-1] - Q[-3]) - up*.12, .030, .0060, .0060, NEG, NEG*1.4, arriba=up, mat='Marfil', jit_p=0)
def pollo(m, o, R, e, gr='po'):
    """El polluelo: pura pelusa, ojos enormes, pico corto."""
    c = Carne(); L = en(o, R, e); c.huevo(L((0, -.070, -.004)), np.array((.050, .054, .050))*e, R, 0); c.huevo(L((0, 0, 0)), np.array((.0420, .0390, .0400))*e, R, .02*e)
    for q in (1, -1): c.huevo(L(OJ_P['c']*(q, 1, 1) + OJ_P['n']*(q, 1, 1)*.004), np.array((.0165, .0160, .0160))*e, R, .004*e, True)
    parpados(c, o, R, e, OJ_P); P, T, N = c.malla(.0042*e); m.piel(P, T, N, lambda p, n: mzc((-1, C['G1']), (.3, C['G0']), (1, C['G0']))(n[:, 1])*1.0, uv=lambda p, n: np.stack([p[:, 1]*3, p[:, 0]*3 + p[:, 2]*2], 1), uv2=lambda p, n: np.stack([np.full(len(p), .5), np.full(len(p), 8.4)], 1), horneada=True, base=.60)
    ojos(m, o, R, e, 1, OJ_P, 'NE1', pest=0); g = np.random.default_rng(9)
    B = [uni(g.normal(0, 1, 3)) for _ in range(420)]; B = [L(b*np.array((.046, .044, .044)) + (V(0, 0, 0) if i % 2 else V(0, -.070, -.004))) for i, b in enumerate(B) if not (i % 2 and b[2] > .25 and b[1] < .75)]
    pa, na = c.apoya(np.array(B), 0)
    for p, n in zip(pa, na):
        v = uni(n*.75 + g.normal(0, .30, 3) + V(0, -.45, 0)); l = e*g.uniform(.014, .024)
        with m.con(suav=.8, par=8.6): m.mechon(p - n*.002, v, l, .0036*e, .0022*e, C['G1'], C['G0'], arriba=n, mat='Pluma', jit_p=0)
    for k in range(5): a = (k - 2)*.30; p = L((a*.02, .037, -.004)); penacho(m, [p, p + R @ V(a*.03, .026, -.004)*e, p + R @ V(a*.07, .046, -.018 - .01*k % 2)*e], .0042*e, C['G2'], C['G3'], f'{gr}c{k}', nb=8, nor=R @ Z)
    for sg, al in ((1, .0090), (-1, .0055)):
        S = [np.array([L(V(0, -.0055, .034 + .030*u) + V(.0115*(1 - u)**.8*math.cos(a), sg*al*(1 - u)**.7*abs(math.sin(a)), 0)) for a in np.linspace(0, math.pi, 9)] + [L((0, -.0055 - sg*.0003, .034 + .030*u))]) for u in np.linspace(0, .98, 7)]
        with m.con(suav=.9, grupo=f'{gr}p{sg}', pliegue=60, par=7): m.loft(S, C['PI1'], 'Marfil', (True, True), jit=0)
    return c


def garza(h=.0110):
    m = Esculpido('Garza', 5); m.jit = m.jit_p = .0; materiales(m); m.pieza('Raiz', (0, 0, 0)); RT = ry(math.radians(60)); f, s_ = RT @ Z, RT @ X; H0, B = V(0, .985, 0), V(.004, 1.270, .006)
    c = Carne(); c.huevo(mz(H0, B, .50), (.104, .190, .094), RT @ rx(.08), 0); c.huevo(H0 - f*.015 - Y*.02, (.100, .100, .102), RT, .06); c.huevo(B + f*.012, (.112, .090, .092), RT, .06); c.tubo([H0 - f*.05 - Y*.02, H0 - f*.16 - Y*.075], [.075, .034], .05); T_ = c.copia()
    CUE = [B + V(.006, .040, .0), V(.030, 1.375, .050), V(.036, 1.465, .092), V(.030, 1.555, .082), V(.018, 1.640, .024), V(.010, 1.725, -.012), V(.006, 1.800, .005), V(.004, 1.838, .045)]; c.tubo(CUE, [.086, .066, .052, .045, .041, .039, .040, .038], .05, n=40)
    HO, HR = V(.004, 1.858, .072), ry(math.radians(4)) @ rx(math.radians(-9)) @ rz(math.radians(-3)); e = 1.42; CN = c.copia(); craneo_g(CN, HO, HR, e)
    S1, S2 = B + s_*.108 + Y*.012, B - s_*.108 + Y*.012; u = uni((.0, .26, 1)); G = V(.135, 1.440, .640); D = G - u*.640; w = uni(np.cross(u, np.cross(uni((-.10, 1, 0)), u))); s = np.cross(w, u); W1, W2 = D - u*.080 + V(.004, 0, 0), G - u*.066 - V(.004, 0, 0); E1, E2 = V(.185, 1.372, -.290), mz(S2, G, .50) + V(-.012, -.030, 0)
    SB = T_.copia(); [SB.tubo([S, mz(S, E, .45), E], np.array([.060, .046, .036]), .045, n=14) for S, E in ((S1, E1), (S2, E2))]
    for S, E, W in ((S1, E1, W1), (S2, E2, W2)): c.tubo([S, mz(S, E, .45), E, mz(E, W, .30), mz(E, W, .80), W], [.058, .044, .034, .036, .025, .022], .045, n=22)
    craneo_g(c, HO, HR, e)
    MU = [[H0 + V(-.012, -.040, -.022), V(-.004, .860, -.030), V(.0, .735, -.034)], [H0 + V(.030, -.030, .030), V(.062, .905, .125), V(.070, .890, .195)]]; ZA = [[V(.0, .760, -.034), V(.0, .478, -.044), V(.0, .030, .000)], [V(.068, .893, .175), V(.074, .885, .352), V(.066, .545, .268)]]
    for M_ in MU: c.tubo(M_, [.074, .054, .026], .05, n=14)
    P, T, N = malla_doble(c, h, [(HO + V(-.12, -.11, -.15), HO + V(.12, .12, .19), h*.38)]); loc = lambda P: (np.asarray(P) - HO) @ HR/e
    def color(P, N):
        P = np.asarray(P, float); y = P[:, 1]; col = np.repeat(C['G0'][None], len(P), 0)*1.0; q = loc(P); q_ = q*(1, 1, 1); q_[:, 0] = np.abs(q_[:, 0]); at = (np.linalg.norm(q, axis=1) < .16)
        lomo = sm(-.2, .6, -((P - B) @ f)/.09)*(y > .85)*(y < 1.36)*(1 - sm(1.30, 1.38, y)); col = col*(1 - lomo[:, None]) + C['AZ1']*lomo[:, None]
        d, _ = dlin(q_, np.array([(.020, .026, .082), (.034, .040, .052), (.042, .040, .010), (.036, .024, -.034), (.012, .004, -.078)])); k = (1 - sm(.0110, .0140, d))*at; col = col*(1 - k[:, None]) + NEG*k[:, None]
        d, _ = dlin(q_, np.array([(.044, .008, .012), (.043, .010, -.008), (.038, .014, -.026)])); k = (1 - sm(.0040, .0065, d))*at; col = col*(1 - k[:, None]) + C['CO1']*k[:, None]
        k = sm(.050, .070, q[:, 2])*at*.9; col = col*(1 - k[:, None]) + C['PI0']*k[:, None]; return col
    PE = Peinado([(np.array(CUE)[::-1], .05, X), ([H0 - Y*.05, H0, B], .11, X), ([S1, E1, W1], .04, Y), ([S2, E2, W2], .04, Y)] + [(M_, .05, X) for M_ in MU]); m.en('Raiz')
    m.piel(P, T, N, color, uv=PE(P, T), uv2=lambda P, N: np.stack([np.ones(len(P)), np.full(len(P), -.8)], 1), base=.66); ojos(m, HO, HR, e, 1, OJ_G, 'NE1', pest=5, larga=1.0); pico(m, HO, HR, e)
    return m, dict(c=c, T_=T_, CN=CN, SB=SB, RT=RT, f=f, s_=s_, H0=H0, B=B, CUE=CUE, HO=HO, HR=HR, e=e, S=(S1, S2), E=(E1, E2), W=(W1, W2), G=G, D=D, u=u, w=w, s=s, MU=MU, ZA=ZA)
def montada(h=.0110): return garza(h)          # la misma, para ir parada en el nido del ciervo: sin polluelo en el carcaj, que está en el nido
def vestir_montada(m, q): return vestir_garza(m, {**q, 'solita': True})


def vestir_garza(m, q):
    c, T_, CN, SB, RT, f, s_, H0, B, CUE, HO, HR, e, G, D, u, w, s, MU, ZA = (q[k] for k in ('c', 'T_', 'CN', 'SB', 'RT', 'f', 's_', 'H0', 'B', 'CUE', 'HO', 'HR', 'e', 'G', 'D', 'u', 'w', 's', 'MU', 'ZA')); (S1, S2), (E1, E2), (W1, W2) = q['S'], q['E'], q['W']; L = en(HO, HR, e); t7 = lambda P, N: np.stack([np.full(len(P), .5), np.full(len(P), 7.0)], 1); t10 = lambda P, N: np.stack([np.full(len(P), .5), np.full(len(P), 10.0)], 1); trama = lambda P, N: np.stack([P[:, 2] + P[:, 0]*.6, P[:, 1] + P[:, 0]*.4], 1)
    LAC = (rgb('#1b1418'), rgb('#3a1a1e'), C['CO2'], rgb('#3a1a1e'), rgb('#1b1418'))
    PAL = arco(m, G, w, u, True, D, largos=(1.18, .86), tonos=LAC, puño='CO2', candil=False); flecha(m, D + u*.004, G + u*.150, .21); GU = C['CO2']*1.0; mano(m, G, w, u, -s, .78, 'puño', GU); mano(m, D, w, u, -s, .78, 'gancho', GU)
    for q_, i in ((1, 17), (-1, 17)):          # plumas atadas al arco
        p, d = PAL[q_][i], uni(PAL[q_][i + 1] - PAL[q_][i - 1]); S_, N_ = marco(d, u)
        with m.con(suav=.9, grupo=f'at{q_}', par=11): m.loft([np.array([p + d*h + (S_*math.cos(a) + N_*math.sin(a))*r for a in np.arange(14)*TAU/14]) for h, r in ((-.020, .017), (-.019, .0225), (0, .0245), (.019, .0225), (.020, .017))], C['OR1'], 'Marfil', (False, False), jit=0)
        for k in range(4): pluma(m, p + V(.020, -.008, 0) + Z*.006*(k - 1.5), uni(V(.10, -1, (k - 1.5)*.20 - .10)), X, .150 - .018*abs(k - 1.5), .015, C['G0'], C['G1'], C['CO1'], gr=f'ap{q_}{k}', pt=.66)
    # ---------- las alas: remeras largas azul pizarra, coberteras en dos filas y plumitas blancas arriba
    AZ = (C['AZ0'], C['AZ1'], C['G4']); MD = (C['G1'], C['AZ1'], C['AZ2']); BL = (C['G0'], C['G0'], C['G1'])
    ala(m, [S2, E2, W2], [(13, .06, 1.0, lambda t: .27 + .19*t, .0310, lambda t: V(-.10, -.92, -.22 - .20*t), -.004, AZ, .55), (12, .08, .98, lambda t: .17 + .08*t, .0290, lambda t: V(-.08, -.94, -.18 - .18*t), .010, MD, .70), (13, .08, .96, lambda t: .105 + .03*t, .0240, lambda t: V(-.06, -.95, -.14 - .15*t), .021, BL, .8), (12, .08, .96, lambda t: .15 + .05*t, .0280, lambda t: V(-.10, -.92, -.18 - .18*t), -.016, BL, .8), (15, .16, .84, lambda t: .080, .0200, lambda t: V(.0, -.95, -.20), .034, BL, .8, .022)], 'ai', V(1, 0, .2))
    ala(m, [S1 - Z*.0, mz(S1, E1, .5), E1, mz(E1, W1, .55)], [(15, .02, .97, lambda t: .33 + .19*math.sin(math.pi*min(1, .10 + .75*t)), .0340, lambda t: V(-.30 - .08*t, -.98 + .62*t, -.30 - .72*t), -.006, AZ, .55), (14, .02, .95, lambda t: .21 + .09*math.sin(math.pi*min(1, .1 + .75*t)), .0310, lambda t: V(-.28 - .08*t, -.98 + .60*t, -.30 - .72*t), .010, MD, .70), (14, .03, .95, lambda t: .135 + .03*t, .0260, lambda t: V(-.24 - .08*t, -.98 + .56*t, -.30 - .70*t), .022, BL, .8), (13, .03, .95, lambda t: .20, .0300, lambda t: V(-.30 - .08*t, -.98 + .60*t, -.30 - .72*t), -.018, BL, .8), (13, .20, .95, lambda t: .085, .0215, lambda t: V(-.10, -.98 + .50*t, -.30 - .60*t), .036, BL, .8, .018)], 'ad', V(1, .2, .1))
    # ---------- cola
    for k in range(9): a = (k - 4)/4; pluma(m, H0 - f*.120 - Y*(.062 + .004*abs(a)) + s_*a*.030, uni(-f*.62 - Y*.70 + s_*a*.42), uni(Y*.6 - f*.7), .27 - .05*abs(a), .030, *AZ, gr=f'co{k}', pt=.55)
    # ---------- muslos y espalda de plumitas
    for j, M_ in enumerate(MU):
        M_ = np.array(M_); MC = Carne(); MC.tubo(M_, [.074, .054, .026], 0, n=14); d0, d1 = uni(M_[1] - M_[0]), uni(M_[2] - M_[1]); fin = np.array(ZA[j][0]) + uni(np.array(ZA[j][1]) - np.array(ZA[j][0]))*.075; ls = np.array([mz(M_[0], M_[1], t*2) if t < .5 else mz(M_[1], M_[2], t*2 - 1) for t in (.94, .80, .66, .52, .38, .24, .10)])
        for i, (o_, n) in enumerate(zip(ls, (8, 9, 10, 11, 12, 12, 12))):
            d = d1 if i < 4 else d0; S_, N_ = marco(d, X); A = (np.arange(n) + .5*(i % 2))*TAU/n; P_, Nn = MC.toca(np.repeat(o_[None], n, 0), np.array([S_*math.cos(a) + N_*math.sin(a) for a in A]), .16, .001)
            for k, (p, nn) in enumerate(zip(P_, Nn)):
                if T_(p[None])[0] < -.006: continue
                v = uni(d - nn*np.dot(d, nn)); l = .088 + .006*i; me = fin + (p - fin - d*np.dot(p - fin, d))*.30; v = uni(v*.6 + uni(me - p)*.4) if i < 3 else v; pluma(m, p - v*l*.10, v, nn, l, .0125 + .0016*i, *(BL if i else (C['G0'], C['G1'], C['AZ1'])), gr=f'mu{j}{i}_{k}', nb=7)
    ang = lambda a: RT @ V(math.sin(a), 0, math.cos(a)); plumaje(m, T_, [([V(0, y, 0) - f*.0]*9, [ang(math.pi + (k - 4 + .5*(i % 2))*.30) for k in range(9)], -Y - f*.2, .110, .026, (C['G1'], C['AZ1'], C['AZ2'])) for i, y in enumerate((.93, .985))], 'es'); plumaje(m, T_, [([V(0, y, 0)]*n, [ang(-1.75 + 3.5*(k + .5*(i % 2))/n) for k in range(n)], -Y + f*.1, .085, .022, BL) for i, (y, n) in enumerate(((.905, 9), (.945, 11), (.985, 12), (1.020, 13)))], 'ca', salvo=Carne().tubo(MU[1], [.074, .054, .026], 0, n=14))
    # ---------- casaca granate cruzada, con filete de oro
    CAJ = (V(-.26, .84, -.26), V(.26, 1.46, .26))
    def reg(P): l = (P - B) @ RT; y = P[:, 1]; esc = 1.395 - y - np.maximum(0, .085 - np.abs(l[:, 0] + .10*(1.395 - y)))*2.6*(l[:, 2] > 0); return np.minimum(np.minimum(y - 1.062, esc), np.min([np.linalg.norm(P - S - s_*k*.020, axis=1) - .068 for S, k in ((S1, 1), (S2, -1))], 0))
    O = m.prenda(CN_ if (CN_ := T_.copia().tubo(CUE[:3], [.086, .066, .052], .05, n=12)) else T_, .011, reg, h=.0080, caja=CAJ, col=lambda P, N: mzc((0, C['CO2']), (1, C['CO1']*.92))((P[:, 1] - 1.05)/.34), alfa=.7, uv=trama, uv2=t10)
    with m.con(suav=.9, par=11): m.ribete(O, .0062, C['OR1'], 'Marfil', n=7, cada=3, jit=0)
    # faja ancha, broche y faldones que ondean
    O = m.prenda(T_, .020, lambda P: .034 - np.abs(P[:, 1] - 1.066), h=.0080, caja=CAJ, col=lambda P, N: np.repeat(rgb('#22305c')[None], len(P), 0), alfa=.7, uv=trama, uv2=t10)
    with m.con(suav=.9, par=11): m.ribete(O, .0050, C['OR1'], 'Marfil', n=6, cada=3, jit=0)
    p, nn = T_.toca(V(0, 1.066, 0), f, .4, .026); joya(m, p, nn, .021, C['AZ0'], 'fa', lados=8)
    for k in (-1, 1): colgante(m, p + np.cross(Y, nn)*k*.026 - Y*.016, .034, f'fb{k}', C['CO1'], cae=V(0, -1, 0) + nn*.3)
    for i, (a, La, wi, cu) in enumerate(((-.42, .20, .040, .05), (.34, .30, .047, .14), (1.02, .36, .050, .20), (1.75, .40, .052, .26), (2.50, .43, .052, .32), (-2.95, .42, .050, .32), (-2.25, .38, .050, .28))):          # adelante queda abierto, para la rodilla que se alza
        r = ang(a); p, nn = T_.toca(V(0, 1.034, 0), r, .4, .014); at = V(0, 0, -1)*cu; ab = r*(.075 + .03*(i % 2)); cinta(m, [p + Y*.012, p - Y*La*.26 + ab*.70, p - Y*La*.58 + ab*1.25 + at*.32, p - Y*La*.84 + ab*1.25 + at*.80, p - Y*La*1.0 + ab*1.05 + at*1.30], wi, C['CO1']*.95 if i else rgb('#2b3c74'), C['CO2'] if i else rgb('#22305c'), f'fal{i}', nor=nn, ancho=((0, .72), (.35, 1.0), (.8, 1.18), (1, 1.10)))
    p0 = H0 - f*.105 + Y*.085          # el moño de atrás, con dos cintas largas al viento
    for k in (1, -1): cinta(m, [p0, p0 + s_*k*.055 + Y*.040 - f*.030, p0 + s_*k*.110 + Y*.012 - f*.045, p0 + s_*k*.060 - Y*.022 - f*.030, p0], .022, rgb('#2b3c74'), rgb('#22305c'), f'mo{k}', nor=Y, punta=False); cinta(m, [p0, p0 - f*.06 - Y*.05 + s_*k*.02, p0 + V(-.10, -.10 - .03*k, -.20), p0 + V(-.12 + .03*k, -.05 - .05*k, -.36), p0 + V(-.16 + .04*k, -.13 - .06*k, -.52)], .024, rgb('#2b3c74'), rgb('#22305c'), f'mc{k}', nor=V(1, .35, 0), nb=34)
    # ---------- hombreras de oro y granate
    for S, k, E in ((S1, 1, E1), (S2, -1, E2)):
        ax = uni(E - S); ar = uni(Y - ax*ax[1]); ce = np.cross(ax, ar)
        for j, (atras, La, wi, su) in enumerate(((.010, .115, .037, .012), (-.022, .102, .035, .021), (-.046, .084, .031, .030))):
            for h_ in ((-1, 1, 0) if j < 2 else (0,)): r = uni(ar*math.cos(h_*.80) + ce*math.sin(h_*.80)); p, nn = SB.toca(S + ax*atras, r, .3, su); placa(m, SB, p, ax*.95 + ce*h_*.10, La*(1 - .14*abs(h_)), wi, su + (.004 if h_ == 0 else 0), C['CO2'], C['CO1'], alza=.016, t=.006, borde=.0030, gr=f'hg{k}{j}{h_}')
        pj, nj = SB.toca(S - ax*.046, ar, .3, .042); joya(m, pj, nj, .0135, C['AZ0'], f'hg{k}')
    # brazales de oro en las muñecas
    for i, (E, W) in enumerate(((E1, W1), (E2, W2))):
        d = uni(W - E); S_, N_ = marco(d, Y); l = np.linalg.norm(W - E)
        with m.con(suav=.9, grupo=f'bz{i}', par=11): m.loft([np.array([E + d*l*t + (S_*math.cos(a) + N_*math.sin(a))*r for a in np.arange(18)*TAU/18]) for t, r in ((.72, .026), (.725, .033), (.76, .034), (.80, .0315), (.92, .0300), (.96, .0325), (.985, .0310), (.99, .024))], C['OR1'], 'Marfil', (False, False), jit=0)
    # ---------- pecho: egretas largas que caen sobre la casaca, y torques
    g = np.random.default_rng(4)
    for k in range(26): a = (k - 12.5)/12.5; r = uni(f*math.cos(a*1.5) + s_*math.sin(a*1.5)); p, nn = c.toca(mz(np.array(CUE[1]), np.array(CUE[2]), .1 + .6*g.uniform()), r, .3, .001); la = (.21 - .07*abs(a))*g.uniform(.85, 1.15); penacho(m, [p, p + r*.028 - Y*la*.30, p + r*(.052 - .02*abs(a)) - Y*la*.68, p + r*(.040 - .02*abs(a)) - Y*la], .0085, C['G0'], C['G0'] if k % 3 else C['AZ1'], f'eg{k}', nb=12, nor=r)
    P1, _ = CN.toca(np.repeat(np.array(CUE[1])[None] + V(.002, .018, .010), 32, 0), np.array([X*math.cos(a) + uni(Z*.86 - Y*.5)*math.sin(a) for a in np.linspace(0, TAU, 33)[:-1]]), .3, .006); P1 = np.concatenate([P1, P1[:1]])
    with m.con(suav=.9, grupo='tor', par=11): m.tubo(P1, [.0078]*33, C['OR1'], 'Marfil', n=9, arriba=Y, tapas=(False, False), jit=0)
    p, nn = CN.toca(np.array(CUE[1]) + V(.002, .010, .010), uni(f + Z*.5), .3, .012); joya(m, p, nn, .0140, C['CO1'], 'tg')
    for k in range(12):          # las lágrimas negras de la garganta
        t = .20 + .055*(k//2); z_ = 1 if k % 2 else -1; j = t*(len(CUE) - 1); i = int(j); cp = mz(np.array(CUE[i]), np.array(CUE[min(i + 1, len(CUE) - 1)]), j - i); r = uni(Z + X*.55 + X*z_*.42); p, nn = c.toca(cp, r, .2, .001); pluma(m, p, uni(-Y + nn*.10), nn, .036, .0065, NEG*1.6, NEG, NEG, gr=f'la{k}', nb=5)
    # ---------- la cresta: plumas negras larguísimas, con punta granate y cuentas de oro
    for k, (x, la, al, cu) in enumerate(((-.013, .50, .10, 1), (.013, .56, .07, 1), (0, .42, .15, 0), (-.022, .34, .02, 0), (.022, .37, .00, 0), (-.006, .30, .19, 0), (.008, .27, .21, 0))):
        p = L((x, .018 + .10*al*.2, -.062)); v = HR @ uni(V(x*6, .10 + al, -1)); Q = [p + v*(-.02), p + v*la*.30 + V(0, .030, 0), p + v*la*.62 + V(x*1.2, .012 - .02*al, 0), p + v*la*.92 + V(x*2.4, -.050 - .05*(1 - al), 0)]; penacho(m, Q, .0092 if k < 3 else .0080, NEG, C['CO1'] if cu else C['AZ2'], f'cr{k}', nb=22)
        if cu:
            i = 14; Qf = fina(Q, 22); d = uni(Qf[i + 1] - Qf[i - 1]); S_, N_ = marco(d, Y)
            with m.con(suav=.9, grupo=f'cc{k}', par=11): m.loft([np.array([Qf[i] + d*h + (S_*math.cos(a) + N_*math.sin(a))*r for a in np.arange(12)*TAU/12]) for h, r in ((-.012, .006), (-.011, .0095), (0, .0115), (.011, .0095), (.012, .006))], C['OR1'], 'Marfil', (True, True), jit=0)
    p = L((0, .022, -.058))          # el broche de la cresta: tres copihues chicos y oro
    joya(m, L((0, .044, -.040)), HR @ uni(V(0, 1, -.35)), .0125, C['CO1'], 'crb')
    # ---------- zancas
    for k, Z_ in enumerate(ZA): pata_g(m, Z_, f'{k}', anillos=((.42, 'CO1'), (.62, 'AZ0')) if k == 0 else ((.40, 'CO1'),))
    dedos_g(m, ZA[0][2] - Y*.015, V(.55, 0, .84), 'a'); dedos_g(m, ZA[1][2] + V(0, -.004, 0), uni(V(.05, -.86, .42)), 'b', piso=False, largo=.125, cae=.22)
    # ---------- el carcaj con sus propias plumas, y el polluelo que se asoma
    a, b = H0 + s_*.150 + f*.055 + V(0, -.190, .055), H0 + s_*.205 + f*.030 + V(0, .055, -.060); d = uni(b - a); S_, N_ = marco(d, X); r = .056; ani = lambda t, f_: np.array([mz(a, b, t) + (S_*math.cos(x) + N_*math.sin(x))*r*f_ for x in np.arange(22)*TAU/22]); lb = np.linalg.norm(b - a)
    with m.con(suav=.92, grupo='car', pliegue=60, par=7, col=lambda P, N: mzc((0, rgb('#151a33')), (1, rgb('#2b3c74')))((np.asarray(P) - a) @ d/lb)): m.loft([ani(-.07, .25), ani(-.055, .60), ani(-.01, .82), ani(.10, .92), ani(.55, .98), ani(.98, 1.05), ani(1.0, 1.06), ani(1.0, .94), ani(.86, .90)], C['CU1'], 'Tela', (True, True), jit=0)
    for t_, g_ in ((.06, 1.02), (.94, 1.12)):
        with m.con(suav=.9, grupo=f'arg{t_}', par=11): m.loft([ani(t_ - .050, g_*.96), ani(t_ - .048, g_*1.02), ani(t_, g_*1.06), ani(t_ + .048, g_*1.02), ani(t_ + .050, g_*.96)], C['OR1'], 'Marfil', (False, False), jit=0)
    for k in range(4):          # dos cintas de oro cruzadas
        z_ = 1 if k % 2 else -1; Q = [mz(a, b, .12 + .76*t) + (S_*math.cos(z_*t*TAU*.75 + k*1.57) + N_*math.sin(z_*t*TAU*.75 + k*1.57))*r*(.93 + .06*t) for t in np.linspace(0, 1, 20)]
        with m.con(suav=.85, grupo=f'cz{k}', par=11): m.tubo(Q, [.0038]*20, C['OR1'], 'Marfil', n=5, jit=0)
    with m.con(suav=.8, grupo='corr', par=7): m.tubo(fina([mz(a, b, .85), mz(b, H0 + Y*.075, .5) + s_*.02 + f*.02, H0 + Y*.080 + s_*.115 + f*.02], 10), [.0065]*10, C['CU1'], 'Tela', n=6, aplana=.5, jit=0)
    g = np.random.default_rng(6); atr = uni(-f*.4 + s_*.2 - Z*.5); atr = uni(atr - d*np.dot(atr, d))
    for i in range(8): an = (i - 3.5)*.42; dd = uni(d*1.0 + atr*.30 + np.cross(d, atr)*math.sin(an)*.50 + g.normal(0, .02, 3)); p = b + atr*r*.55*math.cos(an) + np.cross(d, atr)*r*.70*math.sin(an) - d*.03; pluma(m, p, dd, -atr, .19 + .03*g.uniform(), .020, C['G0'], C['AZ1'] if i % 2 else C['G1'], C['G4'] if i % 2 else C['CO1'], gr=f'cg{i}', pt=.62)
    if q.get('solita'): return m
    mira = V(.80, .10, .55); zp = uni(mira - d*.0); xp = uni(np.cross(Y, zp)); RP = np.stack([xp, np.cross(zp, xp), zp], 1); pollo(m, b + d*.052 - atr*r*.20, RP @ rz(.16), .86)
    return m


# ====================================================================================================== el gran ciervo, con un nido en el lomo
MARFIL = dict(LO='#c98d48', MA='#e9bf80', FL='#f6dcb0', OS='#8a4f22', PE0='#fffaf0', PE1='#f8e3b8', PE2='#d9a85c', AS0='#7a4a1c', AS1='#c08a38', AS2='#ecc673', AS3='#fff3cd')
def jinete(h=.0125):
    C.update({k: rgb(v) for k, v in MARFIL.items()}); m = Esculpido('Ciervo', 5); m.jit = m.jit_p = .0; materiales(m); m.pieza('Raiz', (0, 0, 0)); c = Carne(); PA = patas_parado(True); cuerpo(c, PA); solo = c.copia()
    CUE = [V(0, 1.00, .10), V(0, 1.10, .27), V(0, 1.24, .390), V(.004, 1.41, .462), V(.008, 1.56, .502), V(.010, 1.660, .530)]; c.tubo(CUE, [.150, .152, .124, .100, .088, .086], k=.10, n=30); c.tubo([(0, .92, .29), (0, 1.10, .42), (0, 1.34, .510)], [.085, .072, .052], k=.07, n=12); cuello = c.copia()
    HO, HR = V(.012, 1.716, .580), ry(math.radians(9)) @ rx(math.radians(7)) @ rz(math.radians(-3)); e = 1.24; craneo(c, HO, HR, e); P, T, N = malla_doble(c, h, [(HO + V(-.18, -.19, -.17), HO + V(.20, .17, .45), h*.48)])
    PI, PR = pintas_de(solo); oj = [en(HO, HR, e)(OJO*(q, 1, 1)) for q in (1, -1)]
    def loc(P): return (np.asarray(P) - HO) @ HR/e
    def cara_col(P, N):
        q = loc(P); d = np.linalg.norm(q - (0, -.01, .06), axis=1); w_ = 1 - sm(.16, .24, d); w_ = np.maximum(w_, ((q[:, 2] > .10) & (np.abs(q[:, 0]) < .09) & (np.abs(q[:, 1]) < .13)).astype(float)); osc = np.exp(-(q[:, 0]/.030)**2)*sm(.02, .14, q[:, 2])*(1 - sm(.27, .30, q[:, 2])*.4)*(q[:, 1] > -.04)*.62 + .85*sm(.262, .285, q[:, 2]) + .55*np.exp(-((np.abs(q[:, 0]) - .050)/.030)**2 - ((q[:, 1] - .062)/.024)**2 - ((q[:, 2] - .055)/.05)**2); osc = np.clip(osc, 0, .85)[:, None]; return C['MA']*1.03*(1 - osc) + C['OS']*osc, w_
    LC = np.array(CUE)
    def cuello_col(P, N): P = np.asarray(P); d, u = dlin(P, LC); return np.repeat((C['MA']*1.02)[None], len(P), 0), sm(.30, .55, u)*(d < .24)
    color, LP = pinta_ciervo(TRONCO, PA, cara_col, cuello_col)
    def crema(P, N):
        P = np.asarray(P, float); y, z, x = P[:, 1], P[:, 2], np.abs(P[:, 0]); q = loc(P); f = np.maximum(np.minimum(.845 + .035*np.sin(z*7) - y, np.minimum(.42 - np.abs(z + .10), .10 - x)), np.minimum(-.50 - z, .115*(1 - np.sqrt((x/.118)**2 + ((y - .925)/.150)**2))))
        d, u = dlin(P, LC); dv = P - np.stack([np.interp(u, np.linspace(0, 1, len(LC)), LC[:, j]) for j in range(3)], 1); f = np.maximum(f, np.minimum(np.minimum(dv[:, 2]*.85 - dv[:, 1]*.45 - .045, .085 - x), np.minimum(y - .88, 1.70 - y)))
        me = np.minimum(np.minimum(-.058 - q[:, 1] + .10*sm(.10, .28, q[:, 2])*.55, .36 - q[:, 2]), np.minimum(q[:, 2] + .01, .16 - np.abs(q[:, 0]))); ant = .058 - np.min([np.linalg.norm(P - o - HR @ (OJO_N*(k, 1, 1))*.004*e, axis=1) for o, k in zip(oj, (1, -1))], 0)/e; ho = np.minimum(.030 - np.abs(q[:, 1] + .034), np.minimum(q[:, 2] - .225, .262 - q[:, 2])); f = np.maximum(f, np.maximum(np.where(np.abs(q[:, 1]) < .2, me, -.5), np.maximum(ant, ho))); dp = np.linalg.norm(P[:, None] - PI[None], axis=2) - PR[None]; return np.clip(np.maximum(f, -dp.min(1)), -.9, .9)
    PE = Peinado([(TRONCO[::-1], .20, Y), (LC[::-1], .125, Z), ([HO + HR @ V(0, -.045, .30)*e, HO + HR @ V(0, -.02, .12)*e, HO + HR @ V(0, .01, -.03)*e, HO + HR @ V(0, 0, -.13)*e], .080, Y)] + [(L, r, Z) for (_, L, _), r in zip(PA, (.052, .052, .062, .062))])
    BLA = rgb('#fffaf0'); pinta = lambda P, N: (lambda c_, k: c_*(1 - k) + BLA*k)(color(P, N), sm(-.006, .006, crema(P, N))[:, None])          # en este, lo claro es blanco de verdad
    m.en('Raiz'); m.piel(P, T, N, pinta, uv=PE(P, T), uv2=lambda P, N: np.stack([np.ones(len(P)), np.full(len(P), -.8)], 1), base=.62); cara(m, HO, HR, e)
    astas(m, HO, HR, e, [(.040, .088, -.022), (.080, .180, -.070), (.170, .310, -.125), (.285, .440, -.122), (.360, .570, -.050), (.372, .690, .036), (.350, .770, .086)],
          [(.075, [(0, 0, 0), (.012, .030, .070), (.022, .095, .130), (.012, .170, .155)], .0215, .95), (.235, [(0, 0, 0), (.040, .020, .060), (.075, .072, .110), (.080, .140, .128)], .0190, .95), (.47, [(0, 0, 0), (.055, .022, .020), (.115, .070, .030), (.142, .145, .018)], .0200, 1), (.62, [(0, 0, 0), (-.020, .050, .050), (-.024, .115, .085), (-.010, .170, .090)], .0155, 1), (.70, [(0, 0, 0), (.060, .045, -.030), (.100, .110, -.050), (.104, .175, -.052)], .0170, 1), (.82, [(0, 0, 0), (-.045, .050, -.035), (-.062, .115, -.062), (-.050, .170, -.075)], .0145, 1)], r0=.0285)
    return m, dict(c=c, solo=solo, cuello=cuello, PA=PA, HO=HO, HR=HR, e=e, CUE=CUE)


def nido(m, o, R0, alto, gr='ni'):
    """El nido: ramitas trenzadas en rueda, plumón adentro, hojas y copihues en el borde."""
    g = np.random.default_rng(21)
    for k in range(150):
        f = g.uniform(); a = g.uniform(0, TAU); la = g.uniform(.9, 1.9); r = R0*(.80 + .30*f + g.uniform(-.05, .05)); y = alto*(f*1.05 + g.uniform(-.10, .12)); inc = g.uniform(-.16, .16); Q = [o + V(math.cos(a + la*t)*r*(1 + .04*math.sin(t*5 + k)), y + inc*(t - .5)*alto*2.0 + .004*math.sin(t*9 + k), math.sin(a + la*t)*r*1.12*(1 + .04*math.cos(t*4 + k))) for t in np.linspace(0, 1, 9)]
        if g.uniform() < .30: Q[-1] = Q[-1] + uni(Q[-1] - o)*.030 + V(0, .012, 0)
        r_ = g.uniform(.0050, .0095); co = mz(C['CU2'], C['CU0'], g.uniform(.1, 1))*g.uniform(.85, 1.15)
        with m.con(suav=.8, grupo=f'{gr}{k}', par=4, vuela=.5, largo=lambda P, Q=np.array(Q): dlin(P, Q)[1]*.6, canta=k*.13): m.tubo(Q, [r_*.6] + [r_]*7 + [r_*.35], co, 'Tela', n=5, jit=0)
    c = Carne(); c.huevo(o + V(0, alto*.42, 0), (R0*.92, alto*.42, R0*1.02), None, 0); [c.huevo(o + V(math.cos(a)*R0*.62, alto*.62, math.sin(a)*R0*.70), (.052, .026, .052), None, .03) for a in np.arange(9)*TAU/9]; P, T, N = c.malla(.0085); m.piel(P, T, N, lambda P, N: mzc((-1, C['G2']), (.2, C['G1']), (1, C['G0']))(N[:, 1]), uv=lambda P, N: np.stack([np.hypot(P[:, 0] - o[0], P[:, 2] - o[2])*1.0, np.arctan2(P[:, 0] - o[0], P[:, 2] - o[2])*.11], 1), uv2=lambda P, N: np.stack([np.ones(len(P)), np.full(len(P), -.8)], 1), base=.66)
    for k in range(64): a = TAU*k/64 + g.uniform(-.08, .08); r = R0*g.uniform(.80, .98); p = o + V(math.cos(a)*r, alto*g.uniform(.66, .84), math.sin(a)*r*1.10); v = uni(V(math.cos(a), .10 + .35*g.uniform(), math.sin(a)) + g.normal(0, .30, 3)); pluma(m, p, v, V(-math.cos(a)*.3, 1, -math.sin(a)*.3), g.uniform(.048, .070), .0105, C['G1'], C['G0'], gr=f'{gr}p{k}', nb=7, dobla=(0, -.30, 0))
    for k in range(20): a = TAU*k/20 + g.uniform(-.1, .1); r = R0*1.08; p = o + V(math.cos(a)*r, alto*g.uniform(.75, 1.05), math.sin(a)*r*1.12); v = uni(V(math.cos(a + .9*(1 if k % 2 else -1)), g.uniform(-.25, .35), math.sin(a + .9*(1 if k % 2 else -1)))); hoja(m, p, v, uni(V(math.cos(a), .55, math.sin(a))), g.uniform(.070, .100), .0205, C['HO2'], (C['HO0'], C['HO1'])[k % 2], dobla=(0, -.30, 0), oro=False, t=.0025)
    for k, a in enumerate((.55, 1.15, 2.1, 3.6, 4.9, 5.8)): copihue(m, o + V(math.cos(a)*R0*1.12, alto*.92, math.sin(a)*R0*1.25), .068 if k % 2 else .058, f'{gr}c{k}', cual=k, cae=V(math.cos(a)*.75, -.62, math.sin(a)*.75))


def vestir_jinete(m, q):
    c, solo, cuello, PA, HO, HR, e, CUE = (q[k] for k in ('c', 'solo', 'cuello', 'PA', 'HO', 'HR', 'e', 'CUE')); L = en(HO, HR, e); tela = lambda a, b, y0, y1: (lambda P, N: mzc((0, a), (1, b))((P[:, 1] - y0)/(y1 - y0))); t7 = lambda P, N: np.stack([np.full(len(P), .5), np.full(len(P), 7.0)], 1); t10 = lambda P, N: np.stack([np.full(len(P), .5), np.full(len(P), 10.0)], 1); trama = lambda P, N: np.stack([P[:, 2] + P[:, 0]*.6, P[:, 1] + P[:, 0]*.4], 1)
    for _, l, _ in PA: pezuna(m, l, 1)
    # ---------- gualdrapa: larga, con picos y bordado
    def man(P): z = P[:, 2]; return np.minimum(np.minimum(z + .470, .055 - z), P[:, 1] - .790 - .038*np.cos((z + .2075)*TAU/.2625))
    su_m = lambda P: .012 + .018*sm(1.02, .82, P[:, 1]); O = m.prenda(solo, su_m, man, h=.0095, col=tela(C['VE3'], C['VE1'], .78, 1.10), alfa=.7, uv=trama, uv2=t10)
    with m.con(suav=.9, par=11): m.ribete(O, .0088, C['OR1'], 'Marfil', n=7, cada=2, jit=0)
    O2 = m.prenda(solo, lambda P: su_m(P) + .004, lambda P: man(P) - .022, h=.0095, col=lambda P, N: np.repeat(C['CO2'][None], len(P), 0), alfa=.7, uv=trama, uv2=t10) if False else None
    for o_, n_ in O:
        for i in range(0, len(o_) - 1, max(1, len(o_)//76)):
            if o_[i][1] < .885:
                with m.con(suav=.5, par=7): m.mechon(o_[i], V(0, -1, 0) + n_[i]*.12, .046, .0058, .0035, C['OR1'], C['OR0'], arriba=n_[i], mat='Tela')
    for k in (1, -1):
        for zc in (-.340, -.075):
            for Q in ([(0, .845), (0, .91), (0, .985), (0, 1.045)], [(0, .885), (.040, .905), (.070, .950), (.080, 1.000)], [(0, .885), (-.040, .905), (-.070, .950), (-.080, 1.000)], [(.046, .915), (.044, .950), (.034, .985)], [(-.046, .915), (-.044, .950), (-.034, .985)]):
                Z_ = fina([(z, y, 0) for z, y in Q], 12); O_ = np.array([V(0, y, zc + z) for z, y in Z_[:, :2]]); P1, N1 = solo.toca(O_, np.repeat(V(k, 0, 0)[None], 12, 0), .5, .0); P1 = P1 + N1*(su_m(P1) + .002)[:, None]
                with m.con(suav=.6, par=11): m.trazo(list(zip(P1, N1)), .0105, .0060, C['OR0'], 'Marfil', perfil=lambda t: 1 - .70*t)
            p, n = (x[0] for x in solo.toca(np.array([V(0, .872, zc)]), np.array([V(k, 0, 0)]), .5, .030)); joya(m, p, n, .0165, C['CO1'], f'gu{k}{zc}')
    # la cincha que sujeta el nido
    O = m.prenda(solo, lambda P: su_m(P) + .010, lambda P: .024 - np.abs(P[:, 2] + .2075), h=.0085, col=lambda P, N: np.repeat(C['CU1'][None], len(P), 0), alfa=.7, uv2=t7)
    with m.con(suav=.9, par=11): m.ribete(O, .0046, C['OR1'], 'Marfil', n=6, cada=3, jit=0)
    # ---------- pechera de hojas, con el medallón
    ej = lambda t: mz(np.array(CUE[1]), np.array(CUE[2]), t)
    for f, (y, n, La, wi, ab) in enumerate(((1.020, 11, .130, .043, .74), (1.085, 11, .130, .043, .88), (1.150, 10, .125, .042, .98), (1.212, 9, .110, .040, 1.02))):
        for i in range(n):
            a = (-1 + 2*(i + .5*(1 if f % 2 else 1))/n)*1.45; cx = V(0, y, .20 + .55*(y - 1.0)); r = V(math.sin(a), -.05, math.cos(a)); p, nn = cuello.toca(cx, r, .5, .012); k = .5 + .5*math.sin(i*2.1 + f); placa(m, cuello, p, V(-r[0]*.25, -1, .05), La*(1 - .10*abs(a)), wi, .013 + .005*f, mz(C['VE2'], C['VE1'], .25 + .4*k), mz(C['VE1'], C['VE0'], .35 + .5*k), alza=.010, borde=.0028, gr=f'pe{f}{i}')
    dn = uni(np.array(CUE[2]) - np.array(CUE[1])); S_, N_ = marco(dn, Z); aa = np.linspace(-1.62, 1.62, 40); P1, Nn = cuello.toca(np.repeat(V(0, 1.236, .20 + .55*.236)[None], 40, 0), np.array([V(math.sin(a), .02 + .10*abs(a)/1.6, math.cos(a)) for a in aa]), .5, .024)
    with m.con(suav=.9, grupo='col', par=11): m.tubo(P1, [.0115]*40, C['OR1'], 'Marfil', n=9, arriba=Y, jit=0)
    for k in range(3, 37, 3): joya(m, P1[k] + Nn[k]*.008, Nn[k], .0070, (C['CO1'], C['AZ0'])[(k//3) % 2], f'cl{k}')
    pc, nc = cuello.toca(ej(.70), uni(N_*(1 if N_[2] > 0 else -1)), .4, .032); joya(m, pc, nc, .030, C['VE0']*1.15, 'med'); up_ = uni(Y - nc*nc[1]); la_ = np.cross(up_, nc)
    for k in (1, -1):
        for j, (an, La, wi) in enumerate(((66, .120, .022), (40, .110, .021), (14, .095, .019), (-12, .075, .017))): a = math.radians(an); d = la_*k*math.cos(a) + up_*math.sin(a); placa(m, cuello, pc + d*.030 - nc*.02, d, La, wi, .030 - .001*j, C['OR1'], C['OR0'], oro=False, alza=.006, gr=f'am{k}{j}', nervio=False, mat='Marfil')
    for k in (-2, -1, 0, 1, 2): colgante(m, pc - up_*(.030 - .004*abs(k)) + la_*k*.020 + nc*.004, .050 - .008*abs(k), f'pm{k}', (C['CO1'], C['AZ0'], C['CO1'])[abs(k)], cae=V(0, -1, 0) + nc*.18)
    # ---------- canilleras
    for i, (_, l, _) in enumerate(PA): B = Carne(); B.tubo(l, RAD_D if i < 2 else RAD_T, k=.0, n=34); de = i < 2; a_, b_ = (l[3], l[5]) if de else (l[3], l[6]); d = uni(b_ - a_); fr = uni(Z - d*d[2]) if abs(d[2]) < .8 else uni(Y - d*d[1]); p, nn = B.toca(mz(a_, b_, .02 if de else .10), fr, .12, .004); placa(m, B, p, d, .200 if de else .250, .027, .0045, C['VE2'], C['VE0'], alza=.004, borde=.0030, gr=f'can{i}', t=.007)
    # ---------- melena: de la frente a la cruz, a los dos lados, y la barba del pecho
    g = np.random.default_rng(12); M = []; cresta = [(0, L((0, .098, .022))), (.12, L((0, .099, -.045))), (.26, L((0, .060, -.108))), (.45, np.array(CUE[4]) + V(0, .055, -.075)), (.65, np.array(CUE[3]) + V(0, .055, -.085)), (.85, np.array(CUE[2]) + V(0, .075, -.095)), (1, np.array(CUE[1]) + V(0, .115, -.10))]
    for capa_, (n, ab_, la0, wi) in enumerate(((52, .052, .33, 1.25), (52, .034, .35, 1.20), (50, .014, .36, 1.10))):
        for k in range(n):
            f = (k + .5*(capa_ % 2))/(n - .5); la_2 = (1 if k % 2 else -1); cp = np.array(curva(cresta, min(1, f))); an = ab_*la_2*g.uniform(.80, 1.1); p, nn = c.toca(cp - V(0, .05, -.055) + X*an*.8, uni(V(an*9, .75 - .25*f, -.62)), .35, -.004); la = la0*(.72 + .42*math.sin(math.pi*min(1, .22 + .70*f)))*g.uniform(.88, 1.12); ond = g.uniform(-1, 1); at = .42 + .10*ond; hol = .010 + .013*capa_
            ts = np.array([.14, .32, .52, .74, 1.0]); Q = [p + X*la_2*(.075 + .020*capa_)*math.sin(math.pi/2*min(1, t*2.0)) + V(0, .030*capa_*.5*math.sin(math.pi*min(1, t*1.6)) - la*.92*t**1.25, -la*at*t - .050*t*t) + V(la_2*.008*math.sin(t*7 + k), .006*math.sin(t*9 + 2*k), 0) for t in ts]; M.append((np.concatenate([[p], peinar(c, Q, hol*np.array([.7, 1, 1.1, 1.2, 1.3]))]), wi*g.uniform(.88, 1.12)))
    mechones(m, M, mz(C['PE2'], C['PE1'], .65), C['PE0'], w=.0230, t=.0100, n=11, nor=lambda p: uni(V(np.sign(p[0])*min(1, abs(p[0])*9), .45, -.25)))
    g = np.random.default_rng(31); B = [np.array(curva([(0, np.array(CUE[4]) + V(0, -.03, .06)), (.5, np.array(CUE[3]) + V(0, -.03, .08)), (1, np.array(CUE[2]) + V(0, .03, .12))], t + g.uniform(-.03, .03))) + X*(x + g.uniform(-.010, .010)) for t in np.linspace(.03, .97, 13) for x in np.linspace(-.080, .080, 10)]; barba(m, c, B, lambda p, n: V(p[0]*1.6, -1, .05), .150, C['CR'], C['G0'], w=.0130, t=.007, suelta=.045)
    DI = [L((x, .092 + .012*(1 - (x/.066)**2), .034 + .034*(1 - (x/.066)**2))) for x in np.linspace(-.066, .066, 17)]; P1, N1 = c.apoya(np.array(DI), .004)
    with m.con(suav=.9, grupo='dia', par=11): m.tubo(P1, [.0036]*17, C['OR1'], 'Marfil', n=6, arriba=HR @ Y, jit=0)
    p, nn = c.apoya(np.array([L((0, .098, .072))]), .006); joya(m, p[0], nn[0], .0145, C['VE0'], 'fre')
    for k in (1, -1): p1, n1 = c.apoya(np.array([L((k*.030, .098, .064))]), .005); joya(m, p1[0], n1[0], .0080, C['CO1'], f'fr{k}')
    for k in (1, -1): p0 = L((k*.088, -.020, -.045)); pf = np.array(CUE[3]) + V(k*.120, .02, .035); trenza(m, [p0, p0 + V(k*.028, -.080, .012), mz(p0, pf, .60) + V(k*.034, .0, .020), pf, pf + V(k*.010, -.140, .010)], .0150, C['PE1'], C['PE0'], f'{k}', cuentas=(.36, .66, .985))
    # ---------- cola
    b0 = V(0, 1.085, -.628); M = []; g = np.random.default_rng(8)
    for k in range(34): a = g.uniform(-1, 1); al = k/33; la = .21 + .06*g.uniform(); d0 = uni(V(a*.50, .50 - .75*al, -.80)); M.append(([b0 + V(a*.020, .010 - .030*al, .012), b0 + d0*la*.40 + V(0, .022, 0), b0 + d0*la*.75 + V(a*.02, .008, 0), b0 + d0*la + V(a*.03, -.035, .0)], g.uniform(.85, 1.2)))
    mechones(m, M[:15], C['PE2'], C['PE0'], w=.022, t=.010, nor=lambda p: uni(V(p[0]*2, .8, -.5))); mechones(m, M[15:], C['CR1'], C['G0'], w=.022, t=.010, nor=lambda p: uni(V(p[0]*2, -.3, -.9)))
    # ---------- lo que cuelga de las astas, flores y hojas
    for k, (p, l) in enumerate((((.160, .292, -.112), .055), ((.255, .404, -.110), .080), ((.350, .548, -.050), .050))):
        for z in (1, -1): colgante(m, L(np.array(p)*(z, 1, 1)) - Y*.012, l, f'as{k}{z}', (C['VE0'], C['CO1'], C['AZ0'])[k])
    for k, (p, l, cae) in enumerate((((.062, .110, .012), .066, (.5, -.75, .5)), ((.050, .118, -.055), .060, (.75, -.55, -.35)), ((.026, .116, .040), .054, (.10, -.45, .9)))):
        for z in (1, -1): copihue(m, L(np.array(p)*(z, 1, 1)), l, f'{k}{z}', cual=k + (z > 0)*3, cae=HR @ (np.array(cae)*(z, 1, 1)))
    for k in range(7):
        for z in (1, -1): a = -1.2 + k*.55; p = L((z*(.046 + .012*math.cos(a)), .092, -.022 + .034*math.sin(a))); d = HR @ uni(V(z*(.6 + .5*math.cos(a)), .10 + .15*(k % 2), .9*math.sin(a))); hoja(m, p, d, HR @ V(0, 1, .1), .066 + .012*(k % 3), .0175, C['HO2'], C['HO0'], dobla=(0, -.35, 0), oro=False, t=.0025)
    # ---------- el nido, con dos polluelos
    lomo = float(solo.toca(np.array([V(0, 1.0, -.2075)]), np.array([Y]), .5, 0)[0][0][1]); NI = V(0, lomo + .010, -.2075); nido(m, NI, .165, .085)
    for k, (dx, dz, dy, gx, gy, ta) in enumerate(((.075, .098, .150, .60, .10, .98), (.108, -.052, .122, .92, -.02, .80))): zp = uni(V(gx, gy, 1 - gx)); xp = uni(np.cross(Y, zp)); pollo(m, NI + V(dx, dy, dz), np.stack([xp, np.cross(zp, xp), zp], 1) @ rz(.14*(1 if k else -1)), ta, gr=f'pn{k}')
    q['nido'] = NI + V(0, .085*.45, 0); print('nido', np.round(q['nido'], 3)); return m


if __name__ == '__main__':
    import time
    t = time.time(); que, sal = sys.argv[1:3]; h = (.0125 if que != 'garza' and que != 'montada' else .0110)/float(sys.argv[3] if len(sys.argv) > 3 else 1)
    m, q = globals()[que](h); globals()['vestir_' + que](m, q); print('armado', round(time.time() - t, 1)); m.hornear(sin_mats=('Brillo',)); print(m.escribir_suave(sal), round(time.time() - t, 1), 's')
