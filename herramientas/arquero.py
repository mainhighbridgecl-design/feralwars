"""El arquero nuevo del equipo de mascotas: tres diseños grandes para elegir, todavía sin animación.

    centauro   el ciervo centauro: cuerpo de ciervo adulto, torso de guerrero, arco largo y una capa hecha de plumas de garza
    jinete     un gran ciervo con una garza arquera montada
    garza      la garza arquera, de pie, que dispara sus propias plumas

El cuerpo es una sola piel (carne.py). Lo que el modelo le cuenta al sombreador está en juego3d/mascotas/arquero/piel_arquero.gdshader.
Ejes: y arriba, +z adelante; R = +x. Uso: python3 herramientas/arquero.py centauro|jinete|garza salida.glb [detalle]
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
LISO = dict(suav=.95, pliegue=70, mezcla=.8)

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
            xc, ac, rc = lee(c[m]); Rm = np.clip(rc, r*.6, r*1.5)
            for j in range(3): x, a, _ = lee(P[T[m, j]]); da = (a - ac + math.pi) % TAU - math.pi; uv[m, j] = np.stack([x + i*.37, (ac + da)*Rm + i*.61], 1)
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
AB = dict(a=.0385, u=.0300, d=.0215)          # la abertura del ojo, en almendra: medio ancho, alto de arriba y de abajo
def ejes_ojo(q): n = OJO_N*(q, 1, 1); ax = V(0, .20, -1); ax = uni(ax - n*np.dot(ax, n)); ay = np.cross(ax, n)*(1 if q < 0 else -1); return n, ax, ay          # hacia afuera, hacia la comisura de atrás, hacia arriba
def parpados(c, o, R, e, ab=AB):
    """Los párpados son de la misma piel que la cabeza: una cáscara sobre el ojo, con una abertura en almendra."""
    for q in (1, -1):
        n, ax, ay = ejes_ojo(q); cc = OJO*(q, 1, 1); r = R_OJO
        def f(P, n=n, ax=ax, ay=ay, cc=cc):
            d = (np.asarray(P) - o) @ R/e - cc; l = np.linalg.norm(d, axis=-1); x, y, z = d @ ax, d @ ay, d @ n; k = 1 - (x/ab['a'])**2; g = np.minimum(ab['u']*k - y, y + ab['d']*k); g = np.where(z > 0, g, -.02); return np.maximum(np.maximum(l - r*1.19, r*.98 - l), np.maximum(g*.80, -z - r*.25))*e
        ce = o + R @ (cc*e); c.mete(f, ce - r*e*1.25, ce + r*e*1.25, .0075*e)
def craneo(c, o, R, e):
    L = en(o, R, e); h = lambda p, r, G=None, k=.035, par=False, resta=False: [c.huevo(L(np.array(p)*(q, 1, 1)), np.array(r)*e, R @ (np.eye(3) if G is None else (G if q > 0 else np.diag([-1., 1, 1]) @ G @ np.diag([-1., 1, 1]))), k*e, resta) for q in ((1, -1) if par else (1,))]
    h((0, .004, -.004), (.094, .104, .118), k=.05); c.tubo([L((0, -.004, .060)), L((0, -.024, .140)), L((0, -.042, .215)), L((0, -.050, .275))], np.array([.074, .0560, .0450, .0410])*e, k=.05*e, aplana=(R @ X, .94), n=14)
    c.tubo([L((0, -.052, -.010)), L((0, -.078, .090)), L((0, -.083, .190)), L((0, -.080, .248))], np.array([.052, .037, .0270, .0215])*e, k=.030*e, aplana=(R @ X, .96), n=12)
    h((.050, -.026, .036), (.045, .054, .064), k=.03, par=True); h((.052, .054, .052), (.036, .018, .046), k=.026, par=True); h((.019, -.060, .272), (.0230, .0225, .0270), k=.016, par=True)
    h(OJO + OJO_N*.012, (.044, .042, .042), k=.010, par=True, resta=True); parpados(c, o, R, e)
    for q in (1, -1): c.tubo([L((q*.0480, -.0540, .135)), L((q*.0410, -.0630, .190)), L((q*.0330, -.0700, .245)), L((q*.0150, -.0730, .292)), L((0, -.0700, .300))], np.array([.0010, .0030, .0036, .0036, .0034])*e, k=.004*e, resta=True, n=18)          # la boca, con una sonrisa apenas
def cara(m, o, R, e, iris=0, ab=AB, borde='PES'):
    """Ojos con línea y pestañas, nariz, orejas."""
    L = en(o, R, e); G = lambda v: R @ np.asarray(v, float)
    for q in (1, -1):
        n, ax, ay = ejes_ojo(q); cc = OJO*(q, 1, 1); s, t = marco(n, Y); r = R_OJO; na = 30; oj = lambda be, rr: np.array([L(cc + rr*(n*math.cos(be) + (s*math.cos(a) + t*math.sin(a))*math.sin(be))) for a in np.arange(na)*TAU/na]); bes = np.linspace(.0, 1.75, 11)[1:]
        uv = lambda P, v, cc=cc: ((np.asarray(P) - o) @ R/e - cc) @ v/(r*math.sin(.98))
        with m.con(suav=.98, grupo=f'ojo{q}', largo=lambda P, s=s, uv=uv: uv(P, s), canta=lambda P, t=t, uv=uv: uv(P, t), vuela=float(iris), par=3): m.manto([oj(.02, r)] + [oj(b, r) for b in bes], (1, 1, 1), mat='Mojado', fuera=lambda p: L(cc), cerrado=True, jit=0)
        for ce, rx_, ry_ in ((uni(n + ax*.26 + ay*.36), .250, .205), (uni(n - ax*.30 - ay*.26), .115, .095)):
            s2, t2 = marco(ce, t)
            with m.con(suav=0, par=7): m.loft([np.array([L(cc + (r*1.012 + .0008*(1 - f))*uni(ce + (s2*math.cos(a)*rx_ + t2*math.sin(a)*ry_)*f)) for a in np.arange(12)*TAU/12]) for f in (1.0, .55, .02)], (1, 1, 1), 'Brillo', (False, False), jit=0, jit_p=0)
        def bor(x, k, rr=1.165): y = k*(1 - (x/ab['a'])**2); return cc + ax*x + ay*y + n*math.sqrt(max(1e-6, (r*rr)**2 - x*x - y*y))
        xs = np.linspace(-1, 1, 23)*ab['a']; U = [bor(x, ab['u']) for x in xs]; D = [bor(x, -ab['d']) for x in xs]; ala = U[-1] + ax*.013 + ay*.0065 - n*.0085
        with m.con(suav=.9, grupo=f'lu{q}', par=7): m.tubo([L(p) for p in U] + [L(ala)], [x*e for x in np.interp(np.linspace(0, 1, 23), [0, .15, .6, 1], [.0012, .0024, .0038, .0034])] + [.0005*e], C[borde], 'Tela', n=8, arriba=G(n), jit=0)
        with m.con(suav=.9, grupo=f'ld{q}', par=7): m.tubo([L(p) for p in D], [x*e for x in np.interp(np.linspace(0, 1, 23), [0, .3, .8, 1], [.0010, .0016, .0021, .0026])], C[borde], 'Tela', n=7, arriba=G(n), jit=0)
        for k in range(9 if not iris else 0):          # pestañas largas, más largas hacia afuera
            x = (-.10 + 1.06*k/8)*ab['a']; f = k/8; p = bor(min(x, ab['a']*.985), ab['u']); d = uni(uni(p - cc)*.75 + ay*(.75 - .15*f) + ax*(.10 + .95*f)); la = (.013 + .017*f**.8)*e; Q = fina([L(p), L(p + d*la/e*.5 + n*.0015), L(p + d*la/e + ay*.0055*(1 + f))], 7)
            with m.con(suav=.8, grupo=f'pe{q}{k}', par=7): m.tubo(Q, [.0016*e, .0016*e, .0015*e, .0013*e, .0010*e, .0006*e, .0001], C[borde], 'Tela', n=5, arriba=G(ax), jit=0)
    # nariz
    c = Carne(); c.huevo((0, -.0375, .3030), (.0330, .0225, .0165), k=0); c.huevo((0, -.0530, .3060), (.0120, .0160, .0110), k=.012)
    for q in (1, -1): c.huevo((q*.0190, -.0400, .3185), (.0088, .0062, .0120), rz(q*.5), k=.006, resta=True)
    P, T, N = c.malla(.0050); m.piel(o + (P*e) @ R.T, T, N @ R.T, lambda p, n: mzc((0, C['NE1']), (1, C['NE0']))(((n @ R)[:, 1]*.5 + .5)), alfa=.9, base=.62, uv2=lambda p, n: np.stack([np.zeros(len(p)), np.full(len(p), 7.0)], 1))
    orejas(m, L, G, e)
def orejas(m, L, G, e, largo=.215):
    for q in (1, -1):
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
def mechones(m, L, c0, c1, w=.014, t=.006, n=9, nl=6, nor=None, alfa='Pelo', punta=.25):
    """Cada mechón es una curva de puntos: ancho en el medio, en punta al final. L: [(puntos, ancho relativo)]"""
    for i, (P, f) in enumerate(L):
        P = fina(P, n); g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); secs = []; N0 = None; SS = []
        for k, p in enumerate(P):
            u = k/(n - 1); d = uni(P[min(k + 1, n - 1)] - P[max(k - 1, 0)]); ar = nor(p) if nor else Y; S, N0 = marco(d, ar); S = -S if SS and S @ SS[-1] < 0 else S; SS.append(S); a_ = w*f*(math.sin(math.pi*min(1, .16 + .84*u))**.7 if u < .995 else .04); b_ = t*f*(1 - .75*u); secs.append(np.array([p + S*a_*math.cos(a) + N0*b_*math.sin(a) for a in np.arange(nl)*TAU/nl]))
        q = np.random.default_rng(i*7 + 1).uniform(.90, 1.10); al = lambda Q, P=P: dlin(Q, P)[1]; la_ = riel(P, SS)
        with m.con(suav=.9, grupo=f'me{id(L)}{i}', pliegue=100, par=lambda Q, al=al: 1 + .89*np.clip(al(Q), 0, 1), largo=lambda Q, al=al, g=g: al(Q)*g[-1], canta=lambda Q, i=i, la_=la_: .13*i + la_(Q), col=lambda Q, N, al=al, q=q: mzc((0, c0*q), (.55, mz(c0, c1, .6)*q), (1, c1*q))(al(Q)), nor=(nor(P[2]), .35) if nor else None): m.loft(secs, c0, alfa, (True, False), jit=0, jit_p=0)
def tupido(m, c, base, d, largo, c0, c1, w=.020, dobla=(0, -.35, 0), jit=.18, semilla=3, sube=0.0, t=.006):
    """Mechoncitos cortos plantados en la piel de c. base: [(punto cercano a la piel)], d: hacia dónde crecen (vector o f(p, n))."""
    g = np.random.default_rng(semilla); P, N = c.apoya(np.asarray(base, float), sube)
    for p, n in zip(P, N):
        v = np.asarray(d(p, n) if callable(d) else d, float); v = uni(v - n*np.dot(v, n)*.75 + g.normal(0, jit, 3)*.5 + n*.22); l = (largo(p) if callable(largo) else largo)*g.uniform(.82, 1.18); k0 = c0(p) if callable(c0) else c0; k1 = c1(p) if callable(c1) else c1
        with m.con(suav=.75, par=lambda Q, p=p, l=l: 1 + .88*np.clip(np.linalg.norm(np.asarray(Q) - p, axis=1)/l, 0, 1), largo=lambda Q, v=v: np.asarray(Q) @ v, canta=lambda Q, s=np.cross(v, n): np.asarray(Q) @ s, nor=(n, .75)): m.mechon(p - n*.004, v, l, w*g.uniform(.85, 1.15), t, k0, k1, arriba=n, dobla=np.asarray(dobla)*.5, mat='Pelo', jit_p=.05)


# ------------------------------------------------------------------ pezuñas partidas, de charol, con pulsera de oro
def pezuna(m, L, q, oro=True):
    a, b = L[-2], L[-1]; d = uni(b - a); f = Z - d*np.dot(Z, d); f = uni(f) if np.linalg.norm(f) > .2 else uni(Y - d*np.dot(Y, d)); s = np.cross(f, d); en_piso = L[-1][1] < .10; al = b[1] + .002 if en_piso else .072; dd = V(0, -1, 0) if en_piso else d; ff = Z if en_piso else f; s = np.cross(ff, dd)
    for k in (1, -1):
        S = [ovalo(b + s*k*.0135 + dd*al*u + ff*z, s, ff, w, h1, h2, n=12, p=2.5) for u, z, w, h1, h2 in ((-.28, -.004, .0135, .020, .020), (.0, .000, .0150, .025, .023), (.35, .006, .0160, .031, .024), (.75, .011, .0168, .037, .025), (.97, .014, .0170, .041, .025), (1.0, .014, .0150, .038, .023))]
        with m.con(suav=.92, grupo=f'pez{id(L)}{k}', pliegue=50, par=7, col=lambda P, N: mzc((0, C['U1']), (.55, C['U0']), (1, C['U0']*1.6))(np.asarray(N)[:, 1]*.5 + .5)): m.loft(S, C['U0'], 'Marfil', (False, True), jit=0)
    if oro:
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
def arco(m, G, w, u, tensa, D=None):
    """Arco largo de palas con curva y contracurva. G: el mango, w: hacia arriba, u: hacia el blanco; D: dónde está la muesca (con la cuerda estirada)."""
    s = np.cross(w, u); K = [(0, 0), (.09, .018), (.22, .012), (.36, -.055), (.47, -.140), (.545, -.205), (.590, -.215), (.625, -.185), (.640, -.150)] if tensa else [(0, 0), (.10, .020), (.26, .010), (.42, -.045), (.55, -.105), (.63, -.140), (.675, -.140), (.705, -.112), (.715, -.080)]; cuer = []
    for q in (1, -1):
        P = fina([G + w*(q*a) + u*b for a, b in K], 40); al = lambda Q, P=P: dlin(Q, P)[1]; r = lambda t: float(np.interp(t, [0, .10, .16, .45, .75, .93, 1], [.0215, .0215, .0245, .0210, .0150, .0120, .0050])); N0 = u; secs = []
        for i, p in enumerate(P): d = uni(P[min(i + 1, 39)] - P[max(i - 1, 0)]); S, N0 = marco(d, N0); t = i/39; secs.append(np.array([p + S*math.cos(a)*r(t)*1.05 + N0*math.sin(a)*r(t)*(1 - .28*sm(.15, .5, t)) for a in np.arange(12)*TAU/12]))
        with m.con(suav=.92, grupo=f'arc{q}', par=4, vuela=al, largo=lambda Q, al=al: al(Q)*1.4, canta=lambda Q: (np.asarray(Q) @ s)*2, col=lambda Q, N, al=al: mzc((0, C['CU2']), (.20, C['CU1']), (.55, C['CU0']), (.85, C['AS2']), (1, C['AS3']))(al(Q))): m.loft(secs, C['CU0'], 'Tela', (False, True), jit=0, jit_p=0)
        for t0, t1, f in ((.135, .200, 1.22), (.900, .945, 1.30)):          # casquillos de oro
            with m.con(suav=.9, grupo=f'cas{q}{t0}', par=11): m.loft([np.array([P[int(39*t)] + (z - P[int(39*t)])*f*g_ for z in secs[int(39*t)]]) for t, g_ in ((t0, .84), (t0 + .002, 1), ((t0 + t1)/2, 1.06), (t1 - .002, 1), (t1, .84))], C['OR1'], 'Marfil', (False, False), jit=0)
        for t0, L, k in ((.40, .085, 1), (.62, .060, -1)):          # un candil chico: la madera del arco viene de un asta
            p = P[int(39*t0)]; d = uni(P[int(39*t0) + 1] - P[int(39*t0) - 1]); T = fina([p, p + u*L*.45 + d*L*.35, p + u*L*.75 + d*L*.95], 10)
            with m.con(suav=.9, grupo=f'can{q}{t0}', par=4, vuela=.9, largo=.4, canta=lambda Q: np.asarray(Q) @ s): m.tubo(T, [r(t0)*float(x) for x in np.linspace(.72, .10, 10)], [C['AS2'], C['AS3']], 'Tela', n=8, jit=0)
        cuer.append(P[36])
        with m.con(suav=.6): m.tubo([P[34], P[34] - w*q*.02 - u*.028, P[34] - w*q*.055 - u*.034], [.004, .0035, .0030], C['CO1'], 'Tela', n=5, jit=0)          # la borla
        for j in range(6): a = j*TAU/6; p0 = P[34] - w*q*.055 - u*.034
        for j in range(6):
            a = j*TAU/6
            with m.con(suav=.5, par=7): m.mechon(p0, V(0, -1, 0) + (s*math.cos(a) + u*math.sin(a))*.20, .055, .0055, .003, C['CO1'], C['CO0'], arriba=s, mat='Tela')
    with m.con(suav=.8, grupo='mango', par=7): m.tubo([G - w*.052, G - w*.050, G, G + w*.050, G + w*.052], [.020, .0265, .0245, .0265, .020], C['VE2'], 'Tela', n=12, arriba=u, jit=0)
    pts = [cuer[0], D, cuer[1]] if D is not None else [cuer[0], cuer[1]]
    for a, b in zip(pts, pts[1:]):
        with m.con(suav=.9, par=5, vuela=lambda Q, a=a, b=b: np.linalg.norm(np.asarray(Q) - a, axis=1)/np.linalg.norm(b - a)): m.tubo([a, b], [.0034, .0034], C['ES'], 'Flor', n=6, jit=0)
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
    B = [V(x*(1 - .3*abs(y - .95)/.1), y, .40) for y in np.linspace(.80, 1.06, 7) for x in np.linspace(-.075, .075, 6)]; tupido(m, c, B, lambda p, n: V(p[0]*1.2, -1, .28), lambda p: .085, C['CR1'], C['CR'], w=.016, sube=-.002)
    # ---------- lo que cuelga de las astas
    for k, (p, l) in enumerate((((.150, .285, -.108), .050), ((.236, .388, -.106), .072), ((.318, .520, -.052), .045))):
        for z in (1, -1): colgante(m, L(np.array(p)*(z, 1, 1)) - Y*.012, l, f'as{k}{z}', (C['VE0'], C['CO1'], C['AZ0'])[k])
    for k, (p, l, cae) in enumerate((((.062, .110, .012), .064, (.5, -.75, .5)), ((.050, .118, -.055), .058, (.75, -.55, -.35)), ((.026, .116, .040), .052, (.10, -.45, .9)))):
        for z in (1, -1): copihue(m, L(np.array(p)*(z, 1, 1)), l, f'{k}{z}', cual=k + (z > 0)*3, cae=HR @ (np.array(cae)*(z, 1, 1)))
    for k in range(7):          # hojas al pie de las astas
        for z in (1, -1): a = -1.2 + k*.55; p = L((z*(.046 + .012*math.cos(a)), .092, -.022 + .034*math.sin(a))); d = HR @ uni(V(z*(.6 + .5*math.cos(a)), .10 + .15*(k % 2), .9*math.sin(a))); hoja(m, p, d, HR @ V(0, 1, .1), .062 + .012*(k % 3), .0165, C['HO2'], C['HO0'], dobla=(0, -.35, 0), oro=False, t=.0025)
    return m


if __name__ == '__main__':
    import time
    t = time.time(); que, sal = sys.argv[1:3]; h = .0125/float(sys.argv[3] if len(sys.argv) > 3 else 1)
    m, q = globals()[que](h); globals()['vestir_' + que](m, q); print('armado', round(time.time() - t, 1)); m.hornear(sin_mats=('Brillo',)); print(m.escribir_suave(sal), round(time.time() - t, 1), 's')
