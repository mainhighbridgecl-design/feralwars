"""La ropa del segundo diseño: más capas, placas con grosor y silueta de mago. Mismas cinco ranuras: Capucha (casco), Túnica (armadura), Falda arcana (pantalones),
Sandalias (zapatos) y Bastón (arma).

Lo que va en la cabeza y los pies se arma en reposo; lo demás, con la postura ya puesta y apartándose de la piel de verdad (aparta), así nada se atraviesa.
"""
import math, random
import numpy as np
import esfinge as G, esfinge2 as G2_, esfinge_ropa as R
from prismas import *
from placas import superficie, linea, franja, region, placa, ribete, bisel
from raton_ladron import bola, aro, disco, tela
from gallo_espartano import tabla, gau
from escultura import pano, cordel, banda, malla, normales
from pano import elipsoide, capsula
X, Y, Z, S = G.X, G.Y, G.Z, G.S
acota, oro, dorado, petalo, ojo_en, dibujo, ribete_en, superficie_de = R.acota, R.oro, R.dorado, R.petalo, R.ojo_en, R.dibujo, R.ribete_en, R.superficie_de
AZUL, BLANCO, HOJA, LOTO = R.AZUL, R.BLANCO, R.HOJA, R.LOTO; falda, cubo = R.falda, R.cubo
def colores():
    R.colores()
    for k in dir(G):
        if len(k) == 2 and k[0] in 'KMGUTLWIQ' and k[1].isdigit(): globals()[k] = getattr(G, k)
colores()
met = lambda u, k, c, n: mz(G2, G1, acota(.50 + .55*n[1] + .15*n[2]))
def tono(a, b, k=.45): return lambda *q: mz(a, b, acota(k + .45*q[-1][1] + .22*q[-1][2])) if len(q) == 4 else mz(a, b, acota(k + .45*q[3][1] + .22*q[3][2]))
def de(a, b, k=.45): return lambda c, n, u, v: mz(a, b, acota(k + .45*n[1] + .22*n[2]))

# ------------------------------------------------------------------------------ apartarse del cuerpo
def aparta(P, d, veces=5, solo=None):
    """Corre hacia afuera los puntos que quedan a menos de d de la piel."""
    F = S['F2']; P = np.asarray(P, float); fo = P.shape; Q = P.reshape(-1, 3).copy(); D = np.broadcast_to(np.asarray(d, float), fo[:-1]).reshape(-1)
    for _ in range(veces):
        e = F.base(Q, solo=solo); z = e < D
        if not z.any(): break
        Q[z] += F.grad(Q[z], 3e-3, lambda q: F.base(q, solo=solo))*(D[z] - e[z])[:, None]
    return Q.reshape(fo)
def alisa(P, n, cv=False, fijo=()):
    """Suaviza una tela sin mover sus bordes de arriba."""
    P = P.copy()
    for _ in range(n):
        Q = P.copy(); Q[1:-1] = (P[:-2] + 2*P[1:-1] + P[2:])/4; W = (np.roll(Q, 1, 1) + 2*Q + np.roll(Q, -1, 1))/4
        if not cv: W[:, 0], W[:, -1] = Q[:, 0], Q[:, -1]
        W[0] = P[0]; P = W
    return P
def en_torso(E, P, hueso='Torso'): P = np.asarray(P, float); return E.pos[hueso] + (P - E.P[hueso]) @ E.W[hueso].T
TR = ('tronco', 'cuello')
def anillo_t(E, y, N, off, a0=0.0, a1=360.0, hueso='Torso'):
    """Un anillo de tela alrededor del tronco, a off(grados) de la piel."""
    A = np.linspace(a0, a1, N, endpoint=a1 - a0 < 359); O = np.repeat(E.mundo(hueso, V(0, y, 0))[None], N, 0); D = np.array([E.W[hueso] @ V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) for a in A]); return S['F2'].rayo(O, D, .42, lambda P: S['F2'].base(P, solo=TR)) + D*np.array([off(a) for a in A])[:, None]

# ------------------------------------------------------------------------------ la pelerina de placas
def hombros(E, a, v, sube=0.0):
    """Superficie que cae del cuello sobre los hombros: a = grados alrededor, v = 0 en el cuello y 1 en el borde de afuera."""
    ella = S['ella']; k = 1.0 if not ella else .88; s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); A, B = (mz(.165, .530, v**.85)*k, (mz(.150, .315, v) if c > 0 else mz(.175, .345, v))*k); r = ((abs(s)/A)**2.3 + (abs(c)/B)**2.3)**(-1/2.3); y = 1.490 - (.300*v**1.35 + .075*v*abs(c)**1.5)*(1.0 if not ella else .95); p = V(s*r, y, -.010 + c*r); o = uni(V(s*.7, .75, c*.7)); return en_torso(E, p + o*sube)
def placas_hombro(m, E, filas, nombre='Pelerina', base=.026):
    """Filas de placas en punta, montadas como tejas: las de abajo primero. filas: (v, cuántas, largo, ancho, levanta, colores, corrida)."""
    m.pieza(nombre, (0, 0, 0)); A = np.arange(0, 360, 6.0); Vs = np.linspace(0, 1.18, 14); P = np.array([[hombros(E, a, v) for a in A] for v in Vs]); P = aparta(P, base, 6); P = alisa(P, 2, True); P = aparta(P, base*.8, 3); S['hombros'] = (A, Vs, P); N = normales(P, E.mundo('Torso', V(0, 1.18, 0)), cv=True)
    def en(a, v): x = (a % 360)/6.0; i = int(x) % 60; f = x - int(x); y = min(len(Vs) - 1.001, max(0, v/Vs[-1]*(len(Vs) - 1))); j = int(y); g = y - j; q = lambda T: (T[j, i]*(1 - f) + T[j, (i + 1) % 60]*f)*(1 - g) + (T[j + 1, i]*(1 - f) + T[j + 1, (i + 1) % 60]*f)*g; return q(P), uni(q(N))
    S['en_hombros'] = en
    malla(m, P[:, :], lambda c, n, u, v: mz(M3, M2, acota(.4 + .5*n[1])), 'Tela', cv=True, ref=lambda q: q - E.mundo('Torso', V(0, 1.18, 0)), jit=.03)
    for fi, (v, n_, L, W, lev, cols, cor, extra) in enumerate(filas):
        for i in range(n_):
            a = 360*(i + cor)/n_; p, n = en(a, v); q, n2 = en(a, min(1.17, v + .22)); d = uni(q - p); lado = abs(math.sin(math.radians(a))); k = 1.0 + .16*lado; f = petalo(m, p + n*(.010 + .004*fi), uni(d + n*lev), n, L*k, W*(1 + .10*lado), .022, .012, -.030, cols(i) if callable(cols) else cols, forma=PLACA, g=.017, canto=.0115, nervio=False, mat='Metal', dentro=M4)
            if extra: extra(m, f, i, a)
PLACA = linea([(-.62, 0, 1), (-.96, .22), (-1.0, .50), (-.62, .80), (0, 1.0, 1), (.62, .80), (1.0, .50), (.96, .22), (.62, 0, 1)], cerrada=False, n=4)
def nervio_oro(m, f, i, a): ribete(m, f, [(0, t) for t in np.linspace(.12, .84, 6)], .0080, G1, 'Metal', n=6, r2=.0035, alza=.007)
def perla(m, f, i, a):
    if i % 2 == 0: p, n = f(0, .56); m.gema(p + n*.004, n, .019, .012, V(1, 1, 1), 'Gema', n=6)
    else: p, n = f(0, .56); m.gema(p + n*.004, n, .017, .010, G0, 'Metal', n=6)

# ------------------------------------------------------------------------------ CAPUCHA de él: picuda, con la punta quebrada que cae hacia atrás
def tubo_oro(m, P, r, n=8, mat='Metal', col=None): m.tubo([np.asarray(p) for p in P], r if hasattr(r, '__len__') else [r]*len(P), col or met, mat, n=n, jit=.02)
def capucha(m):
    """Capucha honda de mago: casco de tela, orla gruesa alrededor de la cara, aros de oro donde salen las orejas y un cucurucho que se quiebra y cae, con un farolito en la punta."""
    HC = S['HC']; m.pieza('Capucha', HC, 'Cabeza'); hu = [R._hueco_oreja(s, .03) for s in (1, -1)]; esc = (.0050, .0050); plie = lambda l, a: (lambda q, g: math.cos(g*11)*suave((q - 16)/34)*suave((a - 84)/26))(math.hypot(l, a - 124), math.atan2(l, a - 124)); f = superficie(lambda l, a: R.casco(l, a, .034 + .020*suave((a - 95)/60) + .0150*plie(l, a)), S['O_casco'])
    B = linea([(-88, 40), (-84, 20), (-72, 40), (-50, 60), (-26, 68), (0, 60, 1), (26, 68), (50, 60), (72, 40), (84, 20), (88, 40), (88, 150), (78, 196), (50, 224), (0, 234), (-50, 224), (-78, 196), (-88, 150)], cerrada=True, n=4)
    placa(m, f, B, hu, du=3.6, dv=4.4, grosor=.018, col=lambda u, v, p, n, d: mz(M3, M1, acota(.36 + .40*n[1] + .14*abs(n[2]) + .26*plie(u, v))), mat='Tela', esc=esc, jit=.03)
    for l, a, k in ((56, 150, .024), (-56, 150, .024)): p, n = f(l, a); estrella(m, p + n*.004, n, Y, k)
    # la orla que enmarca la cara, con cordón de oro por dentro
    L = [(-84, 12), (-83, 24), (-72, 41), (-50, 60), (-26, 68), (0, 59), (26, 68), (50, 60), (72, 41), (83, 24), (84, 12)]; q = linea(L, n=5); P = [R.casco(l, a, .052) for l, a in q]; K = len(P); m.tubo(P, [.034*(.55 + .45*math.sin(math.pi*min(1, max(0, (i + 1)/(K + 1))))**.4) for i in range(K)], lambda u, k, c, n: mz(M2, M0, acota(.40 + .5*n[1] + .25*n[2])), 'Tela', n=9, jit=.03); P2 = [R.casco(l, a - 4.5, .046) for l, a in q]; tubo_oro(m, P2, .0125); P3 = [R.casco(l, a + 7, .062) for l, a in q]; tubo_oro(m, P3, .0085)
    for i, (l, a) in enumerate(((-66, 55), (-48, 68), (-30, 76), (30, 76), (48, 68), (66, 55))): p = R.casco(l, a + 6, .056); n = uni(p - S['O_casco']); m.gema(p, n, .017, .012, V(1, 1, 1) if i % 2 else G0, 'Gema' if i % 2 else 'Metal', n=6)
    # los aros por donde salen las orejas
    for sg, l in ((1, 'D'), (-1, 'I')):
        ho = hu[0 if sg > 0 else 1]; b = [(x, y) for x, y in list(ho.exterior.coords)[::1]]; ce = np.mean(b[:-1], axis=0); b = linea([tuple(ce + (np.array(q) - ce)*1.02) for q in b[:-1]], cerrada=True, n=2); P = [R.casco(x, y, .050) for x, y in b]; m.loft([ovalo(p, uni(p - S['O_casco']), uni(np.cross(uni(p - S['O_casco']), uni(P[(i + 1) % len(P)] - P[i - 1]))), .020, .017, n=7, p=2.2, fase=.5) for i, p in enumerate(P + [P[0]])], met, 'Metal', (False, False), jit=.02)
    # el cucurucho
    d0 = R.casco_d(0, 124); C = [(0, V(0, .185, -.135)), (.16, V(0, .335, -.235)), (.34, V(.012, .480, -.340)), (.50, V(.040, .575, -.455)), (.64, V(.085, .590, -.585)), (.76, V(.130, .520, -.690)), (.88, V(.160, .390, -.745)), (1, V(.172, .250, -.750))]; rr = lambda s: float(np.interp(s, (0, .10, .22, .40, .55, .70, .85, 1), (.300, .262, .216, .158, .118, .082, .050, .018))); K = 46; cs = [curva(C, i/K) for i in range(K + 1)]; N = X; se = []; az = random.Random(9)
    for i in range(K + 1):
        s = i/K; d = uni(cs[min(K, i + 1)] - cs[max(0, i - 1)]); d = uni(mz(d0, d, suave(s*4))); A, N = marco(d, N); ola = math.sin(s*2*math.pi*8.5); arr = 1 + .085*ola*suave(s*5)*(1 - .5*s) + .03*math.sin(s*31); r = rr(s)*arr; c = HC + cs[i] + (A*.012*math.sin(s*23) + N*.010*math.sin(s*17 + 1))*suave(s*4); se.append((np.array([c + (A*math.cos(t) + N*math.sin(t))*r*(1 + .045*math.sin(3*t + s*9)) - d*.030*ola*suave(s*5)*max(0, math.cos(t*1 + 2))*rr(s)/.2 for t in (2*math.pi*(j + .5)/20 for j in range(20))]), ola))
    m.loft([q for q, _ in se], lambda u, k, c, n: mz(M3, M1, acota(.34 + .42*n[1] + .16*n[2] + .16*se[min(K, int(u*K))][1])), 'Tela', jit=.03)
    for s0, r in ((.055, .024), (.095, .015)): i = int(s0*K); q = se[i][0]; ce = q.mean(0); cordel(m, [ce + (p - ce)*1.045 for p in q], r, [G1, G2] if r < .02 else [T1, T2, G1], 'Metal' if r < .02 else 'Tela', n=6, cierra=True)
    # estrellas bordadas y el farolito
    for s0, t0, k in ((.20, 1.9, .034), (.27, .7, .026), (.30, 2.9, .022), (.40, 1.5, .024), (.24, 4.4, .028), (.46, 2.6, .018)): i = int(s0*K); q = se[i][0]; j = int(t0/(2*math.pi)*20); p = q[j]; n = uni(p - q.mean(0)); u = uni(se[i + 2][0].mean(0) - q.mean(0)); estrella(m, p + n*.007, n, u, k)
    p = HC + cs[-1]; d = uni(cs[-1] - cs[-4]); m.loft([ovalo(p - d*h, *marco(d)[:2], r, r, n=10, p=2.1, fase=.5) for h, r in ((.085, .052), (.070, .060), (.045, .050), (.010, .034), (-.012, .012))], met, 'Metal', jit=.02); farol(m, p + d*.012, .120)
    # el tercer ojo, con sus alas de oro
    c = R.casco(0, 61, .060); n = uni(V(0, .34, 1)); up = uni(Y - n*Y.dot(n)); h = superficie(lambda x, y: c + X*x + up*y + n*(.030 - 1.5*x*x - .8*y*y), c - n)
    for sg in (1, -1):
        for i, (a, L, w) in enumerate(((18, .235, .040), (40, .205, .036), (64, .165, .032))): r = math.radians(a); d = uni(X*sg*math.cos(r) + up*math.sin(r) - n*.34*math.cos(r)); petalo(m, c + d*.030 + n*(.012 - .004*i), d, n, L, w, .012, .008, .020, (G2, G0) if i != 1 else (T3, T1), forma=PLACA, g=.013, nervio=False, canto=.007, mat='Metal')
    ojo_en(m, h, (0, 0), .084, (1, 1), 0, .03, .03); d = uni(up - n*.1); petalo(m, c + d*.060 + n*.010, d, n, .125, .030, .010, .006, -.020, (AZUL[2], AZUL[0]), forma=LOTO, g=.012, nervio=False, canto=.006, mat='Metal')
ESTRELLA = np.array([(math.cos(math.pi*i/4 + math.pi/2)*(1 if i % 2 == 0 else .36), math.sin(math.pi*i/4 + math.pi/2)*(1 if i % 2 == 0 else .36)) for i in range(8)])
def estrella(m, p, n, u, k, mat='Escrito', col=None):
    u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); q = [p + (s*x + u*y)*k for x, y in ESTRELLA]; c = p + n*k*.16
    for i in range(8): t = np.array([q[i], q[(i + 1) % 8], c]); a = uni(np.cross(t[1] - t[0], t[2] - t[0])); t, a = (t, a) if a @ n > 0 else (t[::-1], -a); m.cara(t, a, V(1, 1, 1) if col is None else col, mat)
def farol(m, p, L):
    """Farolito que cuelga de una cadena: jaula de oro con una luz turquesa."""
    for i in range(3): m.tubo([p - Y*(.012 + .024*i), p - Y*(.034 + .024*i)], [.0060, .0060], G2 if i % 2 else G1, 'Metal', n=5)
    c = p - Y*L; m.loft([ovalo(c + Y*h, X, Z, r, r, n=6, p=2, fase=.5) for h, r in ((.052, .008), (.040, .034), (.032, .038), (.028, .030))], met, 'Metal', jit=.02); m.loft([ovalo(c - Y*h, X, Z, r, r, n=6, p=2, fase=.5) for h, r in ((.028, .030), (.034, .038), (.044, .030), (.058, .006))], met, 'Metal', jit=.02); m.gema(c, Y, .024, .034, V(1, 1, 1), 'Gema', n=6)
    for j in range(3): t = 2*math.pi*(j + .5)/3; e = X*math.cos(t) + Z*math.sin(t); m.tubo([c + Y*.032 + e*.031, c + e*.040, c - Y*.032 + e*.031], [.0055]*3, G1, 'Metal', n=5)
def cogotera(m, E):
    """La capucha sigue por la nuca y se junta con el embozo: tres vueltas gordas de tela alrededor del cuello, con un broche."""
    HC = S['HC']; w = lambda p: E.lleva(R.pesos_caida, p[None])[0]; m.pieza('Cogotera', (0, 0, 0)); A = np.linspace(66, 294, 77); fi = []
    cl = ((.040, .366, .368, -.030), (-.060, .392, .392, -.040), (-.150, .384, .392, -.045), (-.235, .346, .366, -.032), (-.310, .300, .324, -.018), (-.385, .286, .310, -.008))
    for y in np.linspace(.040, -.385, 15): x = [float(np.interp(-y, [-q[0] for q in cl], [q[i] for q in cl])) for i in (1, 2, 3)]; b = suave((.04 - y)/.12); u = (.040 - y)/.425; ho = lambda a: 1 + (.030*math.cos(math.radians(a*11 + 180)) + .012*math.cos(math.radians(a*17 + 50*u)))*b; fi.append([w(HC + V(math.sin(math.radians(a))*x[0]*ho(a), y, x[2] + math.cos(math.radians(a))*x[1]*ho(a))) for a in A])
    P = np.array(fi); ce = w(HC + V(0, -.15, .0)); P = aparta(P, .020, 4); N = normales(P, ce); hh = lambda v: math.cos(math.radians((66 + 228*v)*11 + 180)); pano(m, P, N, .016, lambda c, n, u, v: mz(G2, G1, acota(.5 + .5*n[1])) if .60 < u < .66 else mz(AZUL[3], AZUL[1], acota(.4 + .3*n[1] + .3*hh(v))) if u > .66 else mz(M3, M1, acota(.40 + .34*n[1] + .26*hh(v))), 'Tela', dorso=lambda c, n, u, v: M4, borde=G1, jit=.03)
    for i, j, k in ((5, 38, .054), (4, 30, .030), (4, 46, .030), (6, 24, .026), (6, 52, .026), (3, 20, .022), (3, 56, .022), (7, 34, .020), (7, 42, .020)): estrella(m, P[i, j] + N[i, j]*.020, N[i, j], E.W['Torso'] @ Y, k)
    for j in (0, len(A) - 1): m.tubo(list(P[:, j] + N[:, j]*.008), list(np.interp(np.linspace(0, 1, 15), (0, .25, .6, 1), (.030, .034, .032, .026))), lambda u, k, c, n: mz(M2, M0, acota(.40 + .5*n[1] + .25*n[2])), 'Tela', n=8, jit=.03); tubo_oro(m, list(P[:, j] + N[:, j]*.034), .009)
    en = S['en_hombros']; K = 44
    for i, (v, r, h, cae, (a, b)) in enumerate(((.17, .058, .030, .060, (M3, M1)), (.055, .060, .070, .040, (M2, M0)), (-.01, .052, .118, .012, (M3, M1)))):
        Q = [];
        for j in range(K):
            t = 360*j/K; p, n = en(t, max(0, v)); f = max(0, math.cos(math.radians(t))); q = p + E.W['Torso'] @ (Y*(h - cae*f**2) + V(math.sin(math.radians(t)), 0, math.cos(math.radians(t)))*(.012 + .030*f)); Q.append(q)
        Q = aparta(np.array(Q)[None], r*.80, 4)[0]; m.pieza('Embozo%d' % i, (0, 0, 0)); ola = lambda j: 1 + .13*math.sin(j*2*math.pi*5/K + i*2) + .07*math.sin(j*2*math.pi*11/K + i)
        se = []
        for j in range(K + 1): p = Q[j % K]; d = uni(Q[(j + 1) % K] - Q[(j - 1) % K]); o = uni(np.cross(d, E.W['Torso'] @ Y)); o = o if o @ (p - E.mundo('Torso', V(0, p[1], 0))) > 0 else -o; se.append(ovalo(p, o, np.cross(d, o)*(1 if np.cross(d, o)[1] > 0 else -1), r*.92*ola(j), r*ola(j + 3), n=10, p=2.1, fase=.5 + .15*math.sin(j*.7)))
        m.loft(se, lambda u, k, c, n, a=a, b=b: mz(a, b, acota(.36 + .45*n[1] + .18*n[2])), 'Tela', (False, False), jit=.035)
        S['broche'] = Q[0] if i == 1 else S.get('broche')
    p = S['broche'] + E.W['Torso'] @ V(0, -.030, .062); n = E.W['Torso'] @ uni(V(0, .10, 1)); u = E.W['Torso'] @ Y; s = np.cross(u, n); m.pieza('Broche', (0, 0, 0)); disco(m, p, n, .070, .016, G1, 'Metal', n=18); aro(m, p + n*.014, n, .062, .009, G2, n=20, n2=6)
    for i, mt in enumerate(('Fuego', 'HieloLuz', 'Rayo')): t = math.radians(90 + 120*i); m.gema(p + (s*math.cos(t) + u*math.sin(t))*.031 + n*.016, n, .0245, .018, V(1, 1, 1), mt, n=6)
    for sg in (1, -1):
        for a, L in ((8, .115), (-16, .095)): r = math.radians(a); d = uni(s*sg*math.cos(r) + u*math.sin(r) - n*.25); petalo(m, p + d*.058, d, n, L, .030, .010, .006, 0, (G2, G0), forma=PLACA, g=.012, nervio=False, canto=.006, mat='Metal')

# ------------------------------------------------------------------------------ TÚNICA de él
def tunica(m, E):
    """El cuerpo de la túnica: tela cruzada con pliegues gordos, faja de cuero en cruz y la franja de los tres signos, ahora de placas con marco."""
    m.pieza('Tunica', (0, 0, 0)); N = 72; ys = np.linspace(.860, 1.420, 17); pl = lambda a, y: .026 + .0100*max(0, math.cos(math.radians(a)*11 + y*9))**1.5*suave((abs(((a + 180) % 360) - 180) - 16)/10)
    P = np.array([anillo_t(E, y, N, lambda a, y=y: pl(a, y)) for y in ys]); ce = lambda q: q - E.mundo('Torso', V(0, 1.1, 0)); malla(m, P, lambda c, n, u, v: mz(M3, M1, acota(.36 + .42*n[1] + .22*n[2] + 13*(pl(360*v, ys[0] + (ys[-1] - ys[0])*u) - .030))), 'Tela', cv=True, ref=lambda q: ce(q)*V(1, .1, 1), jit=.03)
    # la franja: cuatro placas con marco de oro
    Fr = np.array([anillo_t(E, y, 13, lambda a: .040, -24, 24) for y in np.linspace(.90, 1.300, 13)]); f, Nn = superficie_de(Fr, E.mundo('Torso', V(0, 1.1, 0))); lado = 1.0; f2 = lambda v, u: f(v, u, .0); an = float(np.linalg.norm(Fr[6, -1] - Fr[6, 0])); esc = (an, .40)
    B = [(.06, 0), (.94, 0), (1.0, 1), (0, 1)]; placa(m, f2, B, du=.16, dv=.08, grosor=.014, col=dorado, mat='Metal', esc=esc); inv = float(np.sign((Fr[6, -1] - Fr[6, 0]) @ E.giro('Torso', X)))
    for u0, dib, mt in ((.835, R.LLAMA, 'Fuego'), (.505, None, 'HieloLuz'), (.175, R.RAYO, 'Rayo')):
        q = [(.12, u0 - .140), (.88, u0 - .140), (.90, u0 + .140), (.10, u0 + .140)]; placa(m, f2, q, du=.16, dv=.08, grosor=.010, col=lambda u, v, p, n, d: G0 if d < .006 else mz(G3, G2, acota(.4 + .5*n[1])), mat='Metal', esc=esc, alza=.010); placa(m, f2, R.encoge(np.array(q), esc, .014), du=.16, dv=.08, grosor=0, col=lambda u, v, p, n, d: mz(M4, M3, acota(.4 + .5*n[1])), mat='Metal', esc=esc, alza=.021, canto=False, cara_interior=False)
        for pz in ([dib] if dib is not None else R.COPO): dibujo(m, f2, pz, (.5, u0), .046, esc, lambda *z: V(1, 1, 1), mt, .012, .020, .16, .08, inv)
    # dos correas en bandolera, con hebillas
    for sg, w, c0, c1 in ((1, .034, L2, L0), (-1, .026, L3, L1)):
        L = linea([(1.36, sg*62), (1.25, sg*46), (1.12, sg*22), (1.00, -sg*8), (.90, -sg*36)], n=6); P = np.array([anillo_t(E, y, 1, lambda q, a=a: .058 + .010*(sg > 0), a, a + 1)[0] for y, a in L]); O = np.array([E.mundo('Torso', V(0, y, 0)) for y, _ in L]); n_ = [uni((p - o)) for p, o in zip(P, O)]; banda(m, list(P), n_, w, .010, lambda u, k, c, n, c0=c0, c1=c1: mz(c0, c1, acota(.35 + .4*n[1] + .3*n[2])), 'Piel', jit=.04)
        for i in range(3, len(P) - 3, 4): m.gema(P[i] + n_[i]*.012, n_[i], .010, .007, G1, 'Metal', n=6)

def mangas(m, E, sg):
    """Manga doble: la de adentro, ceñida y con vendas; la de afuera, campana ancha con puño de placas y la noche por dentro."""
    l = 'D' if sg > 0 else 'I'; H, C, W = (E.pos[q + l] for q in ('Brazo', 'Antebrazo', 'Mano')); d2 = uni(W - C); cl = [(0, H), (.5, C), (1, W - d2*.02)]; ej = lambda t: sum(w*curva(cl, min(1, max(0, t + d))) for w, d in ((.25, -.07), (.5, 0), (.25, .07))); arriba = max(0.0, d2[1]); w0 = np.asarray(E.d.get('viento', V(0, 0, 0)), float); NN = 26
    # la de adentro
    m.pieza('Venda' + l, (0, 0, 0)); K = 15
    for i in range(K):
        t = .50 + .47*i/K; c = ej(t); d = uni(ej(t + .02) - ej(t - .02)); A, N = marco(uni(d + V(.0, .16*(1 if i % 2 else -1), .10)), Z); r = float(np.interp(t, (.5, .62, .8, 1), (.098, .100, .084, .072)))*(1.0 if not S['ella'] else .86); m.loft([ovalo(c + d*h, A, N, r*e, r*e, n=16, p=2.1, fase=.5) for h, e in ((-.026, .97), (-.017, 1.06), (.012, 1.07), (.022, .98))], (lambda u, k, c, n: mz(I3, I1, acota(.35 + .5*n[1] + .15*n[2]))) if i % 3 else (lambda u, k, c, n: mz(I2, I0, acota(.35 + .5*n[1] + .15*n[2]))), 'Tela', jit=.04)
    c = ej(.965); d = uni(ej(1) - ej(.93)); A, N = marco(d, Z); m.loft([ovalo(c + d*h, A, N, r, r, n=16, p=2.1, fase=.5) for h, r in ((-.034, .078), (-.028, .092), (.018, .088), (.024, .074))], met, 'Metal', jit=.02); [m.gema(c + (A*math.cos(t) + N*math.sin(t))*.090, A*math.cos(t) + N*math.sin(t), .016, .011, V(1, 1, 1), ('Fuego', 'HieloLuz', 'Rayo')[i % 3], n=6) for i, t in enumerate(np.linspace(0, 2*math.pi, 7)[:-1])]
    # la campana
    R_ = 24; t0, fin = .16, .83 - .16*arriba; P = []; Nv = V(0, -1, .1); boca = .225 if not S['ella'] else .200
    for i in range(R_ + 1):
        x = i/R_; t = t0 + (fin - t0)*x; c = ej(t); d = uni(ej(t + .03) - ej(t - .03)); A, Nv = marco(d, Nv); b = suave((x - .22)/.78); r = float(np.interp(t, (0, .3, .5, .7, 1), (.150, .132, .118, .112, .10)))*(1.0 if not S['ella'] else .88) + .020 + (boca - .11)*b**1.25; f = []
        for j in range(NN):
            a = 2*math.pi*j/NN; e = A*math.cos(a) + Nv*math.sin(a); ab = max(0.0, -e[1]); pli = 1 + (.05 + .11*b)*math.cos(a*6 + .6)*b**.7; p = c + e*r*pli - Y*.330*b**1.7*ab**1.25*(1 - .72*arriba) + d*(-.060*b*(1 - ab)*(1 - arriba)) + w0*.12*b*b*ab; p[1] = max(p[1], .10); f.append(p)
        P.append(f)
    P = np.array(P); P = aparta(P, .024, 3, ('tronco',)); cs = np.array([ej(t0 + (fin - t0)*i/R_) for i in range(R_ + 1)]); N_ = np.array([normales(P, cs[i], cv=True)[i] for i in range(R_ + 1)]); m.pieza('Manga' + l, (0, 0, 0))
    a, b = (M3, M1) if not S['ella'] else (M2, M0); pano(m, P, N_, .018, lambda c, n, u, v: mz(G2, G1, acota(.45 + .5*n[1] + .2*n[2])) if .80 < u < .84 else (mz(AZUL[3], AZUL[1], acota(.35 + .45*n[1] + .2*n[2])) if not S['ella'] else mz(CIR[2], CIR[0], acota(.35 + .45*n[1] + .2*n[2]))) if .84 <= u else mz(a, b, acota(.34 + .44*n[1] + .22*n[2] + .10*math.cos(v*12*math.pi + .6))), 'Tela', cv=True, dorso=lambda c, n, u, v: mz(AZUL[3], AZUL[2], .2 + .6*u) if not S['ella'] else mz(CIR[3], CIR[2], .2 + .6*u), borde=G1, jit=.03)
    B = P[-1] + N_[-1]*.010; tubo_oro(m, [B[j % NN] for j in range(NN + 1)], .0165)
    n_ = 13                                                                                                             # las placas del puño, que rompen el borde
    for i in range(n_):
        x = i/n_*NN; j = int(x); g = x - j; p = B[j % NN]*(1 - g) + B[(j + 1) % NN]*g; o = uni(N_[-1][j % NN]); d = uni(uni(P[-1][j % NN] - P[-3][j % NN]) + o*.25 - Y*.35); petalo(m, p - d*.012 + o*.004, d, o, .105 + .035*(i % 2) + (.03 if S['ella'] else 0), .034 if not S['ella'] else .044, .008, .006, 0, ((M2, M0) if i % 2 else (T3, T1)) if not S['ella'] else ((ROS[1], ROS[3]) if i % 2 else (CIR[1], ROS[1])), forma=PLACA if not S['ella'] else LOTO, g=.013, canto=.008, nervio=False, mat='Metal', dentro=M2 if not S['ella'] else ROS[0])
    az = random.Random(5 + sg)
    for _ in range(34): i, j = az.randint(int(R_*.45), R_ - 2), az.randrange(NN); p, n = P[i][j], N_[i][j]; estrella(m, p - n*.004, -n, d2, az.choice((.012, .016, .022)))
    q = min(range(NN), key=lambda j: B[j][1]); p = B[q] - Y*.080; tubo_oro(m, [B[q], p], .006); borla(m, p, .13, (M1, M0) if not S['ella'] else (G2, G0))
def borla(m, p, L, cols, r=.026):
    bola(m, p, r, G1, 'Metal', n=10)
    for j in range(10): t = 2*math.pi*j/10; e = X*math.cos(t) + Z*math.sin(t); m.mechon(p - Y*r*.6 + e*r*.45, uni(-Y + e*.16), L, r*.50, r*.36, cols[0], cols[1], arriba=e, quilla=.8, perfil=((0, .6), (.4, 1), (.85, 1), (1, .5)), mat='Tela')

# ------------------------------------------------------------------------------ lo que cuelga del cinto
_cin = {}
def cintura(E, g, y=.905, k=.040):
    """Punto del cinto a g grados, sobre la piel de verdad."""
    q = (id(E), y)
    if q not in _cin:
        A = np.arange(0, 360, 5.0); W = E.W['Cadera']; O = E.mundo('Cadera', V(0, y, 0)); D = np.array([W @ V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) for a in A]); P = S['F2'].rayo(O[None], D, .42, lambda p: S['F2'].base(p, solo=('tronco',))); r = np.linalg.norm(P - O, axis=1); r = (np.roll(r, 1) + 2*r + np.roll(r, -1))/4; _cin[q] = (O, W, r)
    O, W, r = _cin[q]; x = (g % 360)/5.0; i = int(x) % 72; f = x - int(x); D = W @ V(math.sin(math.radians(g)), 0, math.cos(math.radians(g))); return O + D*(r[i]*(1 - f) + r[(i + 1) % 72]*f + k), D
def choques(E, manto=False, x=0.0):
    b = lambda pz, q, r: elipsoide(E.mundo(pz, q), E.W[pz], r); el = not S['ella']; h = .245 if el else .228; L = [b('Cadera', V(0, .800, -.020), (h + x, .16, .222 + x)), b('Torso', V(0, 1.05, .006), (.245 if el else .21, .25, .225))]; ml, cl = (.158, .102) if el else (.142, .092)
    for l in 'DI': L += [capsula(E.pos['Muslo' + l], E.pos['Canilla' + l], ml + x, cl + .012 + x), capsula(E.pos['Canilla' + l], E.pos['Pie' + l], cl + .020 + x, cl + x), capsula(E.pos['Pie' + l] - V(0, .06, 0), E.pos['Garra' + l], .100, .100)]
    me = lambda n: (E.pos[n + 'D'] + E.pos[n + 'I'])/2; L += [capsula(me('Muslo'), me('Canilla') + E.W['Cadera'][:, 2]*.02, .150 + x, .120 + x), capsula(me('Canilla') + E.W['Cadera'][:, 2]*.02, me('Pie') + V(0, .06, 0), .120 + x, .100 + x)]
    if manto:
        L += [b('Torso', V(0, 1.250, -.010), (.330, .20, .290))]
        for l in 'DI': L += [capsula(E.pos['Brazo' + l], E.pos['Antebrazo' + l], .150, .150)]
    if getattr(E, 'cola', None) is not None: L += [capsula(E.cola[i], E.cola[i + 1], .110, .095) for i in range(min(4, len(E.cola) - 1))]
    return L
def cuelga(E, *a, **k):
    Q = R_cuelga(E, *a, **k); return aparta(Q, .024, 3, ('tronco', 'piernaD', 'piernaI'))
R_cuelga = R.cuelga; R.cintura, R.choques, R.cuelga = cintura, choques, cuelga
FASES = (-.85, -.45, 0, .45, .85)
def luna(m, f2, c, k, esc, fase, du, dv, lado, col=None, mat='Escrito', alza=.001):
    """Una fase de la luna: 0 es llena; hacia los lados, menguante o creciente."""
    A = np.linspace(-math.pi/2, math.pi/2, 13); s = 1 if fase >= 0 else -1; q = abs(fase)
    if q < .05: P = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2*math.pi, 25)[:-1]]
    else: b = (2*q - 1)*.98; P = [(s*math.cos(a), math.sin(a)) for a in A] + [(s*b*math.cos(a), math.sin(a)) for a in A[::-1][1:-1]]
    dibujo(m, f2, P, c, k, esc, col or (lambda *z: V(1, 1, 1)), mat, .004, alza, du, dv, lado)
def greca(m, f2, v0, v1, u, n_, k, esc, du, dv, lado):
    for i in range(n_): dibujo(m, f2, [(-1, -.8), (1, -.8), (0, 1)], (v0 + (v1 - v0)*(i + .5)/n_, u), k, esc, dorado, 'Metal', .005, .001, du, dv, lado)
def lado_de(E, Q, hueso='Cadera'): return 1.0 if np.dot(Q[3, -1] - Q[3, 0], E.giro(hueso, X)) > 0 else -1.0
def faldas(m, E):
    """Tres capas: enagua de lino plisada con cenefa, paños largos de noche con las fases de la luna y, encima, un faldón corto de placas montadas."""
    if S['ella']: return faldas_ella(m, E)
    vi = np.asarray(E.d.get('viento', V(0, 0, 0)))*V(.5, .3, .35)
    falda(m, E, 'Enagua', 200, 520, .665, 12, 65, 1.16, lambda c, n, u, v: (I0, I2)[int(v*64) % 2] if u < .80 else mz(M3, M1, acota(.5 + .5*n[1])) if u < .86 else mz(G2, G1, acota(.5 + .5*n[1])) if u < .89 else (I0, I2)[int(v*64) % 2], lambda c, n, u, v: I3, I1, vi*.6, k=.028, sale=.42, gordo=.012, plisa=.015)
    for i, (a, b, L, go, k, c0, c1, al) in enumerate(((98, 152, .690, .055, .046, AZUL[3], AZUL[1], 0), (208, 262, .690, .055, .046, AZUL[3], AZUL[1], 0), (20, 104, .640, .075, .058, M3, M1, 1), (256, 340, .640, .075, .058, M3, M1, 1))):
        f, Q = falda(m, E, 'Pano%d' % i, a, b, L, 17, 13, 1.38, lambda c, n, u, v, c0=c0, c1=c1: mz(c0, c1, acota(.38 + .42*n[1] + .28*n[2])), lambda c, n, u, v: M4 if i > 1 else M3, G1, vi, k=k, ondas=3, hondo=.018, sale=.50, gordo=go, forma=lambda v: 1.0 - .26*abs(2*v - 1)**1.3, grosor=.018)
        for z in (0, 1): ribete_en(m, f, [(z, u) for u in np.linspace(0, 1, 16)], .0125)
        ribete_en(m, f, [(v, 1) for v in np.linspace(0, 1, 13)], .0135); ribete_en(m, f, [(v, .845) for v in np.linspace(.03, .97, 11)], .0060); an = float(np.linalg.norm(Q[11, -1] - Q[11, 0])); esc = (an, -L); la = lado_de(E, Q); f2 = lambda v, u: f(v, u, .001); du, dv = 1/12, 1/16
        greca(m, f2, .08, .92, .895, 7, .024, esc, du, dv, la)
        if al: luna(m, f2, (.5, .62), .050, esc, .70*(1 if i == 2 else -1), du, dv, la); [dibujo(m, f2, ESTRELLA, (x, y), q, esc, lambda *z: V(1, 1, 1), 'Escrito', .004, .001, du, dv, la) for x, y, q in ((.30, .52, .020), (.72, .48, .024), (.68, .72, .018), (.32, .74, .022), (.5, .40, .016))]
        else: [dibujo(m, f2, ESTRELLA, (x, y), q, esc, lambda *z: V(1, 1, 1), 'Escrito', .004, .001, du, dv, la) for x, y, q in ((.30, .45, .022), (.68, .38, .018), (.52, .58, .028), (.28, .70, .018), (.74, .66, .024))]
        p = f(.5, 1.0)[0]; borla(m, p - Y*.030, .085, (M1, M0) if al else (T3, T1), .019)
    for fi, (y, L, W, n_, cor, cols) in enumerate(((.880, .185, .070, 16, .5, (AZUL[3], AZUL[0])), (.905, .135, .066, 16, 0, (M3, M0)))):                                     # el faldón de placas
        m.pieza('Faldon%d' % fi, (0, 0, 0))
        for i in range(n_):
            g = 360*(i + cor)/n_; a_ = abs(((g + 180) % 360) - 180)
            if a_ < 14 or a_ > 128: continue
            p, n = cintura(E, g, y, .088 + .026*fi); d = uni(-Y + n*(.42 + .10*fi)); petalo(m, p, d, n, L, W, .020, .014, .020, cols if i % 2 or fi else (T3, T1), forma=PLACA, g=.017, canto=.0115, nervio=False, mat='Metal', dentro=M4); q = p + d*L*.52 + n*.032; m.gema(q, n, .015, .010, G0 if i % 2 else V(1, 1, 1), 'Metal' if i % 2 else 'Gema', n=6)
    f, Q = falda(m, E, 'Estola', -17, 17, .735, 18, 9, 1.22, lambda c, n, u, v: mz(I2, I0, acota(.45 + .35*n[1] + .30*n[2])), lambda c, n, u, v: M3, G1, vi*.8, k=.082, sale=.46, gordo=.100, forma=lambda v: 1.0 - .17*abs(2*v - 1), grosor=.018)
    for z in (0, 1): ribete_en(m, f, [(z, u) for u in np.linspace(0, 1, 16)], .0125)
    ribete_en(m, f, [(v, 1) for v in np.linspace(0, 1, 9)], .0135); an = float(np.linalg.norm(Q[9, -1] - Q[9, 0])); esc = (an, -.735); la = lado_de(E, Q); f2 = lambda v, u: f(v, u, .001); du, dv = 1/8, 1/17
    for v0 in (.13, .87): ribete_en(m, f, [(v0, u) for u in np.linspace(.20, .90, 14)], .0050)
    ojo_en(m, f2, (.5, .475), .066, esc, .001, du, dv, la)
    for u, P, c in ((.30, LLAMA_, (O_1, O_2)), (.655, R.RAYO, (AM1, AM2))): dibujo(m, f2, np.asarray(P)[:, :2]*1.28 if P is LLAMA_ else np.asarray(P)*1.28, (.5, u), .036, esc, dorado, 'Metal', .004, .001, du, dv, la); dibujo(m, f2, P, (.5, u), .036, esc, lambda uu, v, p, n, d, c=c: mz(c[0], c[1], acota(.5 + .5*n[1])), 'Metal', .004, .006, du, dv, la)
    greca(m, f2, .10, .90, .845, 5, .024, esc, du, dv, la); ribete_en(m, f, [(v, .795) for v in np.linspace(.10, .90, 7)], .0060); borla(m, f(.5, 1.0)[0] - Y*.032, .105, (G2, G0), .022)
LLAMA_ = R.LLAMA; O_1, O_2, AM1, AM2 = rgb('#d6451c'), rgb('#ff9a3c'), rgb('#d79a12'), rgb('#ffe06a')
def cinto(m, E):
    """Faja de tela torcida y cinto de cuero con placas; la hebilla es el ojo dentro de una luna."""
    ella = S['ella']; m.pieza('Cinto', (0, 0, 0)); A = np.linspace(0, 360, 49)[:-1]; W = E.W['Cadera']; up = W @ Y; so = .070 if not ella else .062
    for y, r, c0, c1, fa in ((.944, .030, T3, T1, 0), (.872, .030, T3, T1, 2)) if not ella else ((.940, .024, G2, G0, 0), (.880, .024, G2, G0, 2)):
        P = [cintura(E, a, y, so - .012)[0] for a in A]; cordel(m, P, r, [c0, c1] if not ella else [G2, G1], 'Tela' if not ella else 'Metal', n=7, cierra=True)
    se = []
    for h, k in ((-.042, .004), (-.034, .020), (.034, .020), (.042, .004)): se.append(np.array([cintura(E, a, .908 + h, so + k)[0] for a in A]))
    m.loft(se, lambda u, k, c, n: mz(L3, L1, acota(.40 + .4*n[1] + .25*n[2])) if .25 < u < .75 else met(u, k, c, n), 'Piel', (False, False), jit=.04)
    for i in range(24):
        a = 7.5 + 15*i
        if 22 < a < 338: p, n = cintura(E, a, .908, so + .021); s = uni(np.cross(up, n)); m.caja(p, s, up, n, (.020, .026, .007), G1 if i % 2 else G2, 'Metal', b=.35, jit=.03) if i % 3 else m.gema(p, n, .024, .015, V(1, 1, 1), 'Gema', n=6)
    p, n = cintura(E, 0, .908, so + .040); s = uni(np.cross(up, n)); R_ = .098 if not ella else .080; disco(m, p, n, R_, .024, G2, 'Metal', n=26)
    ts = np.linspace(.42, 2*math.pi - .42, 27); L = [p + n*.020 + (s*math.sin(t) + up*math.cos(t))*R_*1.03 for t in ts]; w = [.007 + .024*max(0, math.sin(math.pi*i/26))**.8 for i in range(27)]; m.loft([ovalo(q, uni(q - p - n*.020), n, w[i], w[i]*.75, n=8, p=2.2, fase=.5) for i, q in enumerate(L)], met, 'Metal', jit=.02); f = superficie(lambda x, y: p + s*x + up*y + n*.014, p - n); ojo_en(m, f, (0, -.004), .060 if not ella else .048, (1, 1), .012, .03, .03)
    for sg in (1, -1):
        for a, L_ in ((12, .100), (-14, .085)) if not ella else (): r = math.radians(a); d = uni(s*sg*math.cos(r) + up*math.sin(r) - n*.42); petalo(m, p + d*.092 - n*.004, d, n, L_, .030, .010, .006, 0, (G2, G0), forma=PLACA, g=.012, nervio=False, canto=.006, mat='Metal')
def colgantes(m, E):
    """Lo que un mago lleva a mano: el grimorio con cadena, el estuche de pergaminos y tres frascos con sus magias."""
    m.pieza('Frascos', (0, 0, 0)); s0 = -1 if not S['ella'] else 1                                                             # del lado contrario al grimorio
    for i, (g, mt, L, k) in enumerate(((36, 'Fuego', .175, 1.15), (52, 'Hielo', .215, 1.35), (68, 'Rayo', .180, 1.15))):
        p, n = cintura(E, s0*g, .885, .155); n = uni(n*V(1, 0, 1)); q = p + n*(.075 + .012*i) - Y*L*.55; s = uni(np.cross(Y, n)); r = .031*k; m.tubo([p - n*.06 + Y*.03, p + n*.01 + Y*.01, q + Y*.004], [.007]*3, L1, 'Piel', n=5)
        m.loft([ovalo(q - Y*h*k, s, n, r*w, r*w, n=10, p=2.1, fase=.5) for h, w in ((.000, .42), (.022, .42), (.030, .55), (.052, .98), (.082, 1.0), (.104, .80), (.112, .40))], V(1, 1, 1), 'Cristal' + mt, jit=.02); m.loft([ovalo(q - Y*h*k, s, n, r*w, r*w, n=8, p=2.1, fase=.5) for h, w in ((-.022, .36), (-.018, .46), (.004, .46), (.008, .36))], L1, 'Piel', jit=.04); m.loft([ovalo(q - Y*h*k, s, n, r*w, r*w, n=10, p=2.1, fase=.5) for h, w in ((.004, .52), (.008, .62), (.018, .62), (.022, .52))], met, 'Metal', jit=.02)
        for j in range(4): t = 2*math.pi*(j + .5)/4; e = s*math.cos(t) + n*math.sin(t); m.tubo([q - Y*h*k + e*r*w for h, w in ((.018, .56), (.052, 1.06), (.086, 1.08), (.112, .60))], [.0050]*4, G1, 'Metal', n=5)
        m.gema(q - Y*.118*k, -Y, .010, .014, G1, 'Metal', n=5)
    if S['ella']: return
    m.pieza('Grimorio', (0, 0, 0)); p, n = cintura(E, 62, .885, .170); n = uni(n*V(1, 0, 1)); s = uni(np.cross(Y, n)); u_ = uni(Y + s*.16); s = np.cross(u_, n); w, h, g = .105, .135, .040; c = p + n*.085 - Y*.150
    m.caja(c, s, u_, n, (w*.93, h*.94, g*.82), lambda u, k, cc, nn: mz(I3, I0, .5 + .35*math.sin(cc[1]*620)), 'Tela', b=.10, jit=.05)
    for e in (1, -1): m.caja(c + n*e*g, s, u_, n, (w, h, .010), lambda u, k, cc, nn, e=e: mz(rgb('#3a1230'), rgb('#8c2f5a'), acota(.35 + .4*nn[1] + .3*(e > 0))), 'Piel', b=.30, jit=.04)
    m.loft([ovalo(c - s*w + u_*t, n, s, g + .012, .026, n=10, p=2.4, fase=.5) for t in np.linspace(-h, h, 7)], lambda u, k, cc, nn: rgb('#5c1c40'), 'Piel', jit=.04)
    for t in (-.72, -.25, .25, .72): m.loft([ovalo(c - s*w + u_*(h*t + e), n, s, (g + .017)*q, .031*q, n=10, p=2.4, fase=.5) for e, q in ((-.012, .94), (-.008, 1), (.008, 1), (.012, .94))], met, 'Metal', jit=.02)
    for a in (1, -1):
        for b in (1, -1): petalo(m, c + n*(g + .010) + s*a*(w - .002) + u_*b*(h - .002), uni(-s*a - u_*b*1.1), n, .075, .046, .004, .002, 0, (G2, G0), forma=PLACA, g=.010, nervio=False, canto=.006, mat='Metal')
    f = superficie(lambda x, y: c + s*x + u_*y + n*(g + .012), c); disco(m, c + n*(g + .010), n, .058, .010, G2, 'Metal', n=20); ojo_en(m, f, (0, 0), .043, (1, 1), .010, .05, .05); m.caja(c + s*(w - .004), u_, n, s, (.020, g + .016, .012), met, 'Metal', b=.3)
    for t in (.40, -.40): q0 = p + s*t*.20 - n*.05 + Y*.03; q1 = c + s*t*.18 + u_*h; [aro(m, mz(q0, q1, (i + .5)/5) + n*.02*math.sin(math.pi*(i + .5)/5), uni(s if i % 2 else n), .016, .0048, G1, n=10, n2=5, arriba=Y) for i in range(5)]
    for i, (a, cl) in enumerate(((.10, T1), (.45, M0), (-.25, O_2))): m.mechon(c + s*(w*.55*(i - 1)*.8) - u_*h*.95, uni(-Y + n*.10 + s*a*.3), .070 + .02*i, .011, .004, cl, cl, arriba=n, quilla=.2, perfil=((0, 1), (.8, 1), (1, .2)), mat='Tela', jit=.02)
    m.pieza('Estuche', (0, 0, 0)); p, n = cintura(E, 98, .900, .165); n = uni(n*V(1, 0, 1)); s = uni(np.cross(Y, n)); d = uni(-s*.30 + Y*.95 + n*.10); c = p + n*.055 - Y*.120; a, b = marco(d, Y)
    m.loft([ovalo(c + d*t, a, b, r, r, n=12, p=2.1, fase=.5) for t, r in ((-.165, .030), (-.160, .046), (-.125, .046), (-.120, .040), (.110, .040), (.115, .046), (.150, .046), (.156, .034))], lambda u, k, cc, nn: met(u, k, cc, nn) if u < .40 or u > .60 else mz(L3, L1, acota(.45 + .5*nn[1])), 'Piel', jit=.04)
    for i, (x, y, L) in enumerate(((.010, .008, .090), (-.014, .006, .065), (.000, -.014, .110))): q = c + d*.150 + a*x + b*y; m.tubo([q, q + d*L], [.0165]*2, lambda u, k, cc, nn: mz(I3, I0, acota(.5 + .5*nn[1])), 'Tela', n=8, jit=.03); aro(m, q + d*L*.45, d, .0175, .004, T1 if i % 2 else O_1, n=10, n2=5)

# ------------------------------------------------------------------------------ la capa, el sol y la luna de los hombros
def capa(m, E, largo=1.200):
    """La capa que se ve jugando: cinco puntas con borla, orla ancha con las fases de la luna, el ojo grande con sus rayos y la noche por dentro."""
    F, C = 26, 36; U_ = np.linspace(0, 1, C); w = .98; ab = 1.95; vi = np.asarray(E.d.get('viento', V(0, 0, 0)), float); en = S['en_hombros']; W = E.W['Torso']; bk = -W[:, 2]
    fo = lambda u: .845 + .155*abs(math.cos(math.pi*u*4))**1.1 if not S['ella'] else .80 + .20*(1 - abs(4*abs(u - .5) - 1)**1.5)
    pl = [[((u - .5)*w*(1 + (ab - 1)*(f/(F - 1))**.85), -largo*fo(u)*f/(F - 1)) for u in U_] for f in range(F)]; ag = []
    for u in U_: a = 104 + 152*u; p, n = en(a, .80); ag.append(p + n*(.012 + .014*math.cos(u*2*math.pi*9)))
    ag = np.array(ag); o = lambda u: W @ V(math.sin(math.radians(104 + 152*u)), 0, math.cos(math.radians(104 + 152*u))); X0 = np.array([[ag[c] - Y*largo*fo(U_[c])*.97*f/(F - 1) + o(U_[c])*(.02 + .30*(f/(F - 1))**.9) for c in range(C)] for f in range(F)]); X0[..., 1] = np.maximum(X0[..., 1], .24)
    if len(getattr(E, 'cola', ())) > 4:                                                                                 # la mitad hacia donde va la cola nace por dentro de ella
        la0 = 1 if (E.cola[3] - E.cola[0]) @ W[:, 0] > 0 else -1
        for f in range(10, F):
            for c in range(C):
                if (U_[c] < .5) == (la0 > 0): x = suave((f - 9)/6)*(1 - suave((abs(U_[c] - .5) - .25)/.2)); X0[f, c] -= bk*.20*x*(f/(F - 1)); X0[f, c] += W[:, 0]*la0*.03*x
    Q = cuelga(E, pl, ag, X0, choques(E, True, .100), vi, 3.0, corte=(C//2, 10), aire=3.0, doblez=.10, piso=.215)
    for _ in range(7):                                                                                                  # se plancha un poco: sin arrugas de punta
        P = Q.copy(); P[1:-1, 1:-1] = (Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:] + 2*Q[1:-1, 1:-1])/6; P[10:, C//2 - 1], P[10:, C//2] = Q[10:, C//2 - 1], Q[10:, C//2]; Q = P
    f, N = superficie_de(Q, E.mundo('Torso', V(0, 1.1, .1))); m.pieza('Capa', (0, 0, 0)); a_, b_ = (M4, M2) if not S['ella'] else (M3, M1); q_ = 10
    ho = lambda c, n: acota(.40 + .40*n[1] + .55*abs(n[0])); col = lambda c, n, u, v: mz(a_, b_, ho(c, n)); az_ = AZUL if not S['ella'] else [ROS[0], CIR[0], CIR[2], CIR[3]]; do = lambda c, n, u, v: mz(az_[3], az_[2], .35 + .3*u)
    for c0, c1 in ((0, C//2), (C//2, C)): pano(m, Q[q_:, c0:c1], N[q_:, c0:c1], .020, lambda c, n, u, v: mz(az_[3], az_[1], ho(c, n)) if u > .78 else col(c, n, u, v), 'Tela', dorso=do, borde=G1, jit=.03)
    pano(m, Q[:q_ + 1], N[:q_ + 1], .020, col, 'Tela', dorso=do, borde=G1, jit=.03); la = -lado_de(E, Q, 'Torso'); la = -la; an = w*1.35; esc = (an, -largo); f2 = lambda v, u: f(v, u, .006); md = (C//2 - .5)/(C - 1); h = .5/(C - 1); du, dv = 1/(C - 1), 1/(F - 1); u0 = q_/(F - 1); uo = u0 + (1 - u0)*.78
    for L in ([(0, u) for u in np.linspace(0, 1, 26)], [(1, u) for u in np.linspace(0, 1, 26)], [(v, 1) for v in np.linspace(0, md - h, 18)], [(v, 1) for v in np.linspace(md + h, 1, 18)], [(md - h, u) for u in np.linspace(.415, 1, 16)], [(md + h, u) for u in np.linspace(.415, 1, 16)]): m.tubo([f(v, u, .006)[0] for v, u in L], [.0165]*len(L), met, 'Metal', n=6, jit=.02)
    for v0, v1 in ((.02, md - h - .008), (md + h + .008, .98)): ribete_en(m, f2_(f), [(v, uo) for v in np.linspace(v0, v1, 16)], .0085); ribete_en(m, f2_(f), [(v, uo - .022) for v in np.linspace(v0, v1, 16)], .0050)
    k0 = np.linspace(.075, .925, 10); fases = (-.92, -.72, -.5, -.28, 0, 0, .28, .5, .72, .92)
    for i, v in enumerate(k0): luna(m, f2, (v, uo + .075), .034, (w*ab, -largo), fases[i], du, dv, la)
    for v in (k0[:-1] + k0[1:])/2:
        if abs(v - md) > .03: dibujo(m, f2, ESTRELLA, (v, uo + .062), .016, (w*ab, -largo), dorado, 'Metal', .004, .001, du, dv, la)
    c_ = (md, .262); r1 = .140                                                                                             # el ojo y su sol
    for i in range(20):
        t = 2*math.pi*(i + .5)/20; d = np.array((math.sin(t), math.cos(t)))
        if d[1] < -.40: continue                                                                                        # hacia abajo está el tajo de la cola
        s_ = np.array((d[1], -d[0])); a, b, w_ = r1*1.22, r1*(1.92 if i % 2 else 1.55), .016 if i % 2 else .011; el = lambda r: d*r*np.array((1.18, .86)); T_ = [el(a) - s_*w_, el(a) + s_*w_, el(b)]; dibujo(m, f2, [(x, y) for x, y in T_], c_, 1.0, esc, dorado, 'Metal', .005, .001, du, dv, la)
    P = [(md + la*math.sin(t)*r1*1.36/an, c_[1] - math.cos(t)*r1*.99/largo) for t in np.linspace(0, 2*math.pi, 41)]; m.tubo([f(v, u, .010)[0] for v, u in P], [.0095]*41, met, 'Metal', n=5, jit=.02); ojo_en(m, f2, c_, r1, esc, .004, du, dv, la)
    for v, u, k in ((.12, .22, .026), (.20, .42, .034), (.09, .52, .022), (.27, .60, .026), (.36, .56, .020), (.88, .22, .026), (.80, .42, .034), (.91, .52, .022), (.73, .60, .026), (.64, .56, .020), (.17, .62, .020), (.83, .62, .020), (.31, .20, .018), (.69, .20, .018)): dibujo(m, f2, ESTRELLA, (v, u), k, esc, lambda *z: V(1, 1, 1), 'Escrito', .004, .001, du, dv, la)
    for v in (0, .25, .75, 1.0): p = f(v, 1.0, .006)[0]; m.gema(p - Y*.018, Y, .016, .020, V(1, 1, 1), 'Gema', n=6); borla(m, p - Y*.052, .10, (G2, G0), .018)
    return f
def f2_(f): return lambda v, u, k=0.0: f(v, u, k + .006)
def cuerno_luna(m, c, s, u, n, R_, w, a0, a1, K=26, col=None, gr=.62):
    """Una luna gorda de metal: s, u es su plano y n el frente."""
    ts = np.linspace(a0, a1, K); P = [c + (s*math.cos(t) + u*math.sin(t))*R_ for t in ts]; ws = [max(.004, w*max(0, math.sin(math.pi*i/(K - 1)))**.85) for i in range(K)]; m.loft([ovalo(p, uni(p - c), n, ws[i], ws[i]*gr, n=10, p=2.3, fase=.5) for i, p in enumerate(P)], col or met, 'Metal', jit=.02); return P, ws
def astros(m, E):
    """En un hombro la luna, en el otro el sol: las dos horas del mago. Cada uno sobre su cazoleta de placas."""
    W = E.W['Torso']; el = not S['ella']
    for sg in (1, -1):
        m.pieza('Astro' + ('D' if sg > 0 else 'I'), (0, 0, 0)); p, n = S['en_hombros'](90 if sg > 0 else 270, .60); o = W @ uni(V(sg, 0, 0)); up = W @ Y; fr = W @ Z; b = p + up*.050
        for i, (r, hh, cols) in enumerate(((.150, .000, (AZUL[3], AZUL[0])), (.112, .040, (M3, M0)))):                             # la cazoleta: dos vueltas de placas
            for j in range(9): t = 2*math.pi*(j + .5*i)/9; d = uni(o*math.cos(t) + fr*math.sin(t) - up*(.42 - .10*i)); petalo(m, b + up*hh + d*.020, d, uni(up + d*.4), r, .055 - .010*i, .022, .012, -.020, cols, forma=PLACA, g=.015, canto=.010, nervio=False, mat='Metal', dentro=M4)
        c = b + up*.052; m.loft([ovalo(c + up*h, o, fr, r, r, n=16, p=2.1, fase=.5) for h, r in ((-.030, .066), (-.012, .078), (.010, .074), (.030, .050), (.046, .030))], met, 'Metal', jit=.02)
        if sg > 0:
            q = c + up*.225 + o*.055; s = uni(fr*.30 + o); f = uni(np.cross(s, up)); f = f if f @ fr > 0 else -f; a = math.radians(-90 + 18); P, ws = cuerno_luna(m, q, s, up, f, .195, .078, a - 2.25, a + 2.25); cuerno_luna(m, q + f*.042, s, up, f, .195, .026, a - 1.95, a + 1.95, col=lambda *z: mz(G1, G0, .7)); cuerno_luna(m, q - f*.042, s, up, f, .195, .026, a - 1.95, a + 1.95, col=lambda *z: mz(G1, G0, .7))
            for i in (8, 13, 18): [m.gema(P[i] + f*e*.052, f*e, .017, .010, V(1, 1, 1), 'Gema', n=6) for e in (1, -1)]
            m.gema(q + up*.020, up, .042, .074, V(1, 1, 1), 'HieloLuz', n=6); [m.gema(q + up*.020 + s*x + up*y, up, .009, .016, V(1, 1, 1), 'Gema', n=5) for x, y in ((.084, .05), (-.080, .070), (.012, .140))]
        else:
            q = c + up*.185 + o*.045; s = uni(fr*.30*1 - o); f = uni(np.cross(s, up)); f = f if f @ fr > 0 else -f
            for i in range(14): t = 2*math.pi*i/14; d = s*math.cos(t) + up*math.sin(t); L = .145 if i % 2 == 0 else .095; m.mechon(q + d*.080, d, L, .038 if i % 2 == 0 else .030, .016, G2, G0, arriba=f, dobla=np.cross(f, d)*(.35 if i % 2 == 0 else 0), quilla=1, mat='Metal', perfil=((0, .75), (.30, 1), (.70, .55), (1, 0)), jit=.02, jit_p=0)
            disco(m, q, f, .102, .042, G2, 'Metal', n=22); [aro(m, q + f*e*.026, f, .088, .010, G0, n=24, n2=6) for e in (1, -1)]; [m.gema(q + f*e*.020, f*e, .068, .044, V(1, 1, 1), 'Sol', n=8) for e in (1, -1)]

# ------------------------------------------------------------------------------ SANDALIAS de mago con canilleras
def sandalia(m, sg):
    """La suela y las tiras, en reposo: van con el pie."""
    l = 'D' if sg > 0 else 'I'; ella = S['ella']; x = S['TOBILLO'][0]*sg; k = (1.0 if not ella else .90)*1.10; m.pieza('Sandalia' + l, S['TOBILLO']*V(sg, 1, 1), 'Pie' + l)
    su = [(-.140, .050), (-.120, .076), (-.045, .090), (.055, .108), (.120, .128), (.150, .120)]; pl = np.array([(x + sg*.004 + w*k, z) for z, w in su] + [(x + sg*.004 - w*k, z) for z, w in su[::-1]]); q = lambda y, e: np.array([V(a, y, b) for a, b in (pl - pl.mean(0))*e + pl.mean(0)]); m.loft([q(-.016, .95), q(-.010, 1), q(.008, 1.0), q(.013, .97)], lambda u, i, c, n: mz(L3, L1, acota(.5 + .5*n[1])), 'Piel', jit=.03); m.loft([q(.012, .97), q(.014, 1.0), q(.021, 1.0), q(.025, .96)], met, 'Metal', jit=.03)
    ani = lambda z, y, a, b, c, e: ovalo(V(x + sg*.004, y, z), X, uni(V(0, 1, -.35)), a*k + e, b*k + e, c*k, n=16, p=2.4, fase=.5)
    for z, a, b, cl in ((-.014, .080, .072, 0), (.038, .094, .064, 1)):
        c0, c1 = ((L3, L1) if not cl else (T3, T1)) if not ella else ((M3, M1) if not cl else (G2, G0)); m.loft([ani(z + h, .072, a, b, .060, e) for h, e in ((-.024, .004), (-.019, .018), (.019, .018), (.024, .004))], lambda u, i, c, n, c0=c0, c1=c1: mz(c0, c1, acota(.35 + .6*n[1])), 'Piel', jit=.03)
    p = V(x + sg*.004, .078 + .070*k, .030); n = uni(V(0, 1, .36)); disco(m, p, n, .040, .012, G1, 'Metal', n=16); m.gema(p + n*.008, n, .030, .020, V(1, 1, 1), 'Gema', n=6)
def canillera(m, E, sg):
    """Vendas en la canilla, tres placas montadas por delante y una rodillera con luna."""
    l = 'D' if sg > 0 else 'I'; ella = S['ella']; a, b = E.pos['Canilla' + l], E.pos['Pie' + l]; d = uni(b - a); W = E.W['Canilla' + l]; fr = uni(W @ Z - d*np.dot(W @ Z, d)); s = uni(np.cross(d, fr)); F = S['F2']; base = lambda P: F.base(P, solo=('pierna' + l,)); L_ = np.linalg.norm(b - a); m.pieza('Canillera' + l, (0, 0, 0))
    def ani(t, k, inc=0.0, n=18):
        A = 2*np.pi*(np.arange(n) + .5)/n; D = np.array([s*math.cos(x) + fr*math.sin(x) for x in A]); O = np.repeat((a + d*L_*t)[None], n, 0) + d*inc*np.cos(A)[:, None]; P = F.rayo(O, D, .30, base); r = np.linalg.norm(P - O, axis=1); r = (np.roll(r, 1) + r + np.roll(r, -1))/3; return O + D*(r + k)[:, None]
    ts = np.linspace(.36, .88, 8)
    for i, t in enumerate(ts if not ella else ()): m.loft([ani(t + h, k, .020*(1 if i % 2 else -1)) for h, k in ((-.050, .006), (-.036, .018), (.030, .018), (.044, .008))], lambda u, k, c, n, i=i: mz(I3, I1 if i % 2 else I0, acota(.40 + .45*n[1] + .2*n[2])), 'Tela', jit=.04)
    for t, k in ((.965, .020), (.24 if not ella else .30, .020)): m.loft([ani(t + h, e) for h, e in ((-.052, .004), (-.040, k + .006), (.040, k + .006), (.052, .004))], met, 'Metal', jit=.02); m.loft([ani(t + h, e) for h, e in ((-.022, k + .004), (-.016, k + .014), (.016, k + .014), (.022, k + .004))], lambda u, i, c, n: mz(T3, T1, acota(.45 + .5*n[1] + .2*n[2])) if not ella else mz(rgb('#c2407f'), rgb('#ff9fc6'), acota(.45 + .5*n[1])), 'Metal', jit=.02)
    pf = lambda t, k: F.rayo((a + d*L_*t)[None], fr[None], .30, base)[0] + fr*k
    if not ella:
        for i, (t, L, w, c) in enumerate(((.64, .170, .064, (AZUL[3], AZUL[0])), (.46, .175, .072, (M3, M0)), (.28, .185, .080, (M2, M0)))): petalo(m, pf(t, .030 + .010*i), uni(d + fr*.10), fr, L, w, .014, .036, .004, c, forma=PLACA, g=.017, canto=.012, nervio=True, mat='Metal', dentro=M4)
    if ella: return
    p = pf(.27, .052 if not ella else .040); n = uni(fr - d*.18); u = uni(-d - n*np.dot(-d, n)); r = .062 if not ella else .046; disco(m, p, n, r, .022, G2, 'Metal', n=20); cuerno_luna(m, p + n*.016, s, u, n, r*.98, .019, -math.pi/2 - 2.2, -math.pi/2 + 2.2, 20); m.gema(p + n*.012 + u*.008, n, .026, .020, V(1, 1, 1), 'Gema', n=6)
    for e in (1, -1): dd = uni(s*e + u*.35 - n*.45); petalo(m, p + dd*.050 - n*.004, dd, n, .075, .026, .008, .005, 0, (G2, G0), forma=PLACA, g=.012, nervio=False, canto=.006, mat='Metal')

# ------------------------------------------------------------------------------ BASTÓN de él
def baston(m, G_, a, frente, abajo=1.05, arriba=1.02):
    """Un árbol entero: raíces arriba que agarran una esfera de aros, y adentro flota el cubo de fuego. Con grimpolas, runas y un farol."""
    a = uni(a); f = uni(np.asarray(frente, float) - a*np.dot(frente, a)); s = np.cross(a, f); m.pieza('Baston', (0, 0, 0)); q = lambda h, x=0.0, z=0.0: G_ + a*h + s*x + f*z; az = random.Random(4)
    ser = lambda h: V(.014*math.sin(h*6.0 + .5)*min(1, abs(h)*4), .012*math.sin(h*4.7 + 2.0)*min(1, abs(h)*4), 0); r = lambda h: float(np.interp(h, (-abajo, -abajo*.6, -.16, .16, .45, arriba*.62), (.028, .036, .034, .034, .044, .062))); ma = lambda u, k, c, n: mz(mz(W3, W1, acota(.42 + .5*n[1] + .25*n[2])), W0, .30*(k % 4 == 0)*(n[1] > -.2))
    alto = arriba + .06 - .235 - .055 - .06; H = np.linspace(-abajo + .08, alto, 50); m.loft([ovalo(q(h, *ser(h)[:2]), s*math.cos(h*5) + f*math.sin(h*5), f*math.cos(h*5) - s*math.sin(h*5), r(h)*(1 + .06*math.sin(h*31)), r(h)*.84*(1 + .05*math.sin(h*23)), n=9, p=2.0, fase=.5) for h in H], ma, 'Piel', jit=.06)
    for g0, w0, h0, h1 in ((0, 7.5, .19, alto), (2.1, 7.5, .19, alto), (4.2, 7.5, .22, alto), (0, -6, -abajo + .12, -.19), (3.1, -6, -abajo + .12, -.19)):                     # las ramas que se enroscan
        K = 30; P = [q(h, *(ser(h)[:2] + np.array([math.cos(h*w0 + g0), math.sin(h*w0 + g0)])*(r(h) + .006))) for h in np.linspace(h0, h1, K)]; m.tubo(P, [.0175*(.40 + .60*math.sin(math.pi*min(1, .06 + .55*i/(K - 1)))) for i in range(K)], lambda u, k, c, n: mz(W3, W1, acota(.5 + .5*n[1])), 'Piel', n=6, jit=.05)
    m.loft([ovalo(q(h, *ser(-abajo + .10)[:2]), s, f, w, w, n=12, p=2.1, fase=.5) for h, w in ((-abajo - .02, .006), (-abajo + .035, .034), (-abajo + .10, .046), (-abajo + .115, .036))], met, 'Metal', jit=.02); aro(m, q(-abajo + .070, *ser(-abajo + .10)[:2]), a, .046, .010, G0, n=18)
    for i, h in enumerate(np.arange(-.150, .152, .033)): m.loft([ovalo(q(h + e, *ser(h)[:2]), s, f, (r(h) + .008)*k, (r(h) + .008)*k*.94, n=10, p=2.1, fase=.5) for e, k in ((-.018, .86), (-.011, 1.02), (.011, 1.04), (.019, .86))], (T2, T3)[i % 2], 'Tela', jit=.05)
    for h in (-.185, .190): m.loft([ovalo(q(h + e, *ser(h)[:2]), s, f, (r(h) + .016)*k, (r(h) + .016)*k, n=12, p=2.1, fase=.5) for e, k in ((-.020, .80), (-.012, 1.05), (.012, 1.05), (.020, .80))], met, 'Metal', jit=.02)
    hc = arriba + .06; c = q(hc); Rx = .235; ba = hc - Rx - .055
    m.loft([ovalo(q(ba + h), s, f, w, w*.9, n=14, p=2.2, fase=.5) for h, w in ((-.115, .066), (-.100, .082), (-.060, .086), (-.030, .072), (-.010, .080), (.012, .060), (.030, .030))], met, 'Metal', jit=.02)
    for e in (1, -1): fr = f*e; g = superficie(lambda x, y, fr=fr: q(ba - .066) + np.cross(a, fr)*x + a*y + fr*(.092 - 1.8*x*x), q(ba - .066)); ojo_en(m, g, (0, 0), .044, (1, 1), 0, .03, .03)
    # las garras de madera: cuatro raíces que suben, abrazan la esfera y terminan en espiral
    for i, (t, alt) in enumerate(((0, 1.0), (math.pi, 1.0), (math.pi/2, .52), (-math.pi/2, .62))):
        e = s*math.cos(t) + f*math.sin(t); P = []; K = 34; top = .60 + 1.95*alt
        for j in range(K):
            x = j/(K - 1); th = top*x; R_ = Rx + .050 + .010*math.sin(x*14 + i); P.append(c - a*math.cos(th)*R_ + e*math.sin(th)*R_)
        d = uni(P[-1] - P[-3]); o = uni(P[-1] - c); ce = P[-1] + o*.050; r0 = .050                                              # el rulo de la punta, hacia afuera
        for j in range(1, 17): x = j/16; an = x*4.6; rr = r0*(1 - .70*x); P.append(ce - o*math.cos(an)*rr + d*math.sin(an)*rr)
        KK = len(P); m.tubo(P, [float(np.interp(j/(KK - 1), (0, .20, .55, .80, 1), (.046, .034, .025, .017, .007))) for j in range(KK)], ma, 'Piel', n=8, jit=.05)
        for j in (9, 17, 25): p = P[j]; o = uni(p - c); d2 = uni(P[j + 1] - P[j - 1]); m.mechon(p + o*.012, uni(o*.8 + d2*.8), .062, .016, .012, W1, W0, arriba=d2, quilla=1, mat='Piel', perfil=((0, 1), (.5, .7), (1, 0)), jit=.03)
        if i < 2: aro(m, P[20], uni(P[21] - P[19]), .034, .010, G1, n=16); hoja = P[14]; o = uni(hoja - c); petalo(m, hoja + o*.018, uni(o + a*.7), uni(a - o), .10, .034, .010, .008, -.02, (rgb('#2f7a4a'), rgb('#7fd68a')), forma=LOTO, g=.008, canto=.005, nervio=False)
    # los aros de la esfera, con marcas como un reloj de estrellas
    for i, (eje, R_, w) in enumerate(((uni(f + a*.15), Rx, .016), (uni(s*.85 + a*.35 + f*.25), Rx*.88, .012), (uni(a + s*.35 - f*.28), Rx*.94, .012))):
        x_, y_ = marco(eje, a if abs(eje @ a) < .8 else s); K = 40; se = []
        for j in range(K + 1): t = 2*math.pi*j/K; o = x_*math.cos(t) + y_*math.sin(t); se.append(np.array([c + o*(R_ - .006) - eje*w, c + o*(R_ + .008) - eje*w, c + o*(R_ + .008) + eje*w, c + o*(R_ - .006) + eje*w]))
        m.loft(se, met, 'Metal', (False, False), jit=.02)
        for j in range(12): t = 2*math.pi*j/12; o = x_*math.cos(t) + y_*math.sin(t); m.gema(c + o*(R_ + .010), o, .011 if j % 3 == 0 else .006, .012, V(1, 1, 1) if j % 3 == 0 else G0, ('Fuego', 'HieloLuz', 'Rayo')[i] if j % 3 == 0 else 'Metal', n=5)
    cubo(m, c, .108, 20, a); llama = lambda p, d, L, w, mt: m.mechon(p, d, L, w, w*.8, V(1, 1, 1), V(1, 1, 1), arriba=f, dobla=a*.6 + s*az.uniform(-.25, .25), quilla=1, mat=mt, perfil=((0, .35), (.25, 1), (.6, .62), (1, 0)), jit=0, jit_p=0)
    for i in range(12): t = 2*math.pi*i/12 + .2; o = s*math.cos(t) + f*math.sin(t); llama(c + o*.070 - a*.040, uni(a + o*.30), az.uniform(.12, .23), .026, ('Fuego', 'Chispa')[i % 2])
    for i in range(12): o = s*az.uniform(-1, 1) + f*az.uniform(-1, 1); m.gema(c + o*.14 + a*az.uniform(.10, .46), a, az.uniform(.007, .013), .012, V(1, 1, 1), ('Chispa', 'Sol', 'Fuego')[i % 3], n=4)
    # lo que cuelga: el farol de un lado; del otro, dos papeles con runas y una borla
    for sg, L in ((1, .30), (-1, .22)):
        p = q(ba - .02, sg*.080); b = p + s*sg*.110 + a*.030; m.tubo([p, mz(p, b, .5) + a*.030, b], [.014, .011, .008], ma, 'Piel', n=6)
        if sg*(s @ X) < 0: farol(m, b, .125)
        else:
            for j, (dx, LL, co) in enumerate(((-.018, .165, I0), (.020, .130, I1))): t0 = b + s*dx; P = [t0 - Y*x*LL + f*.012*math.sin(x*5 + j) for x in np.linspace(.08, 1, 8)]; banda(m, P, [f]*8, .021, .004, lambda u, k, c, n, co=co: co, 'Tela', jit=.03); [m.gema(P[k] + f*.005, f, .008, .003, rgb('#c23a2a'), 'Piel', n=4) for k in (2, 4, 6)]
            borla(m, b - Y*.10 + f*.012, .12, (M1, M0), .018)
    S['foco'] = c; return c

# ------------------------------------------------------------------------------ ELLA: el loto y la luna
CIR = [rgb(q) for q in ('#a03a92', '#74256e', '#4d174f', '#2c0d33')]; ROS = [rgb(q) for q in ('#d6569a', '#f07fae', '#ffb9d3', '#ffe9f2')]; MAR = [rgb(q) for q in ('#e9cfd8', '#fff3ee')]
def flor(m, p, n, r, tiers, up=None, gema='Gema'):
    """Un loto abierto: vueltas de pétalos (cuántos, largo, ancho, cuánto se abre, giro, colores)."""
    n = uni(n); s, u = marco(n, Y if abs(n[1]) < .9 else Z)
    for n_, L, w, ab, g0, co in tiers:
        for i in range(n_): t = 2*math.pi*(i + g0)/n_; o = s*math.cos(t) + u*math.sin(t); d = uni(n + o*ab); petalo(m, p + o*r*.16, d, uni(o - n*ab*.5), L*r, w*r, -.10*r, .10*r, .06*r, co, forma=LOTO, g=max(.007, .035*r), canto=max(.005, .030*r), nervio=False, dentro=co[1])
    if gema: m.gema(p + n*r*.18, n, r*.15, r*.16, V(1, 1, 1), gema, n=6)
def loto_capucha(m):
    """La capucha de ella es una flor: casco de tela ciruela y dos coronas de pétalos que enmarcan la cara como una melena."""
    HC = S['HC']; m.pieza('Capucha', HC, 'Cabeza'); hu = [R._hueco_oreja(s, .03) for s in (1, -1)]; esc = (.0050, .0050); O = S['O_casco']; plie = lambda l, a: math.cos(math.radians(l*7.5))*suave((a - 96)/40); f = superficie(lambda l, a: R.casco(l, a, .026 + .012*suave((a - 95)/60) + .011*plie(l, a)), O)
    B = linea([(-88, 40), (-84, 22), (-72, 42), (-50, 62), (-26, 70), (0, 62, 1), (26, 70), (50, 62), (72, 42), (84, 22), (88, 40), (88, 150), (78, 196), (50, 224), (0, 234), (-50, 224), (-78, 196), (-88, 150)], cerrada=True, n=4)
    placa(m, f, B, hu, du=4.0, dv=6, grosor=.016, col=lambda u, v, p, n, d: mz(CIR[2], CIR[0], acota(.34 + .40*n[1] + .16*abs(n[2]) + .24*plie(u, v))), mat='Tela', esc=esc, jit=.03)
    for l, a, k in ((0, 150, .044), (22, 158, .028), (-22, 158, .028), (42, 170, .024), (-42, 170, .024), (12, 176, .022), (-12, 176, .022), (60, 160, .018), (-60, 160, .018)): p, n = f(l, a); estrella(m, p + n*.004, n, Y, k)
    L = [(-84, 14), (-83, 24), (-72, 43), (-50, 62), (-26, 70), (0, 61), (26, 70), (50, 62), (72, 43), (83, 24), (84, 14)]; q = linea(L, n=5); m.tubo([R.casco(l, a, .040) for l, a in q], [.024]*len(q), lambda u, k, c, n: met(u, k, c, n), 'Metal', n=8, jit=.02); m.tubo([R.casco(l, a - 4.5, .034) for l, a in q], [.0095]*len(q), lambda u, k, c, n: mz(ROS[0], ROS[2], acota(.4 + .5*n[1])), 'Metal', n=6, jit=.02)
    for sg, l in ((1, 'D'), (-1, 'I')):                                                                                  # los aros por donde salen las orejas
        ho = hu[0 if sg > 0 else 1]; b = list(ho.exterior.coords); ce = np.mean(b[:-1], axis=0); b = linea([tuple(ce + (np.array(z) - ce)*1.02) for z in b[:-1]], cerrada=True, n=2); P = [R.casco(x, y, .042) for x, y in b]; m.loft([ovalo(p, uni(p - O), uni(np.cross(uni(p - O), uni(P[(i + 1) % len(P)] - P[i - 1]))), .016, .014, n=7, p=2.2, fase=.5) for i, p in enumerate(P + [P[0]])], met, 'Metal', (False, False), jit=.02)
    from shapely.geometry import Point
    ln = np.array(linea(L, n=12)); an = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(ln, axis=0).T))]); an /= an[-1]; en = lambda x: (float(np.interp(x, an, ln[:, 0])), float(np.interp(x, an, ln[:, 1])))
    for n_, atras, L_, w, ab, su, cols, sb in ((13, 20, .390, .108, 1.05, .060, (mz(M1, CIR[1], .3), M0), .040), (12, 10, .300, .092, 1.55, .050, (ROS[0], ROS[2]), .046), (13, 2, .185, .062, 2.4, .020, (ROS[1], ROS[3]), .052)):      # de atrás hacia adelante
        for i in range(n_):
            x = (i + .5)/n_; l, a = en(x); a2 = a + atras; p = R.casco(l, a2, sb); n = uni(p - O); at = uni(R.casco(l, a2 + 12, sb) - p); d = uni(at + n*ab)
            if any(h.buffer(4 if atras > 10 else 1).contains(Point(l, a2 + k)) for h in hu for k in (0, 8, 16)): continue
            k = .80 + .38*math.exp(-(l/34)**2) - .04*abs(l)/90; petalo(m, p, d, uni(n - at*ab*.3), L_*k, w*(.92 + .16*(abs(l) < 30)), .030, .030, su, cols, forma=LOTO, g=.013, canto=.0095, nervio=atras > 5, dentro=cols[1], mat='Petalo')
    # el tercer ojo sobre la frente y las cadenas con gotas
    c = R.casco(0, 62, .062); n = uni(V(0, .30, 1)); up = uni(Y - n*Y.dot(n)); h = superficie(lambda x, y: c + X*x + up*y + n*(.022 - 1.5*x*x - .8*y*y), c - n); d = uni(up - n*.05)
    for a, LL, w, co in ((62, .185, .046, (M1, M0)), (-62, .185, .046, (M1, M0)), (32, .235, .054, (ROS[0], ROS[2])), (-32, .235, .054, (ROS[0], ROS[2])), (0, .290, .060, (ROS[1], ROS[3]))): r = math.radians(a); d = uni(up*math.cos(r) + X*math.sin(r) - n*.02); petalo(m, c + d*.035 - n*.006, d, n, LL, w, .016, .014, -.030, co, forma=LOTO, g=.012, nervio=True, canto=.008, mat='Petalo', dentro=co[1])
    ojo_en(m, h, (0, 0), .064, (1, 1), 0, .03, .03)
    for sg in (1, -1):
        for a0, l1, a1, cae in ((55, 60, 46, .040), (49, 74, 28, .075)):
            P = []
            for x in np.linspace(0, 1, 15): l, a = sg*l1*x, a0 + (a1 - a0)*x**1.6; P.append(R.casco(l*.98, a - 6*math.sin(math.pi*x), .030))
            m.tubo(P, [.0050]*15, G1, 'Metal', n=5); [m.gema(P[k] - Y*.016, Y, .009, .015, V(1, 1, 1) if k % 4 else G0, 'Gema' if k % 4 else 'Metal', n=5) for k in range(2, 14, 2)]
    for t, l in ((.42, 'I'), (.55, 'I'), (.68, 'I'), (.48, 'D'), (.62, 'D')):
        pt, U, N, W_ = S['borde_' + l]; m.en('Oreja' + l); p = pt(t, -1 if np.dot(W_, X)*(1 if l == 'I' else -1) > 0 else 1, .0); o = uni(p - pt(t, 0, 0)); aro(m, p + o*.020 - Y*.010, uni(np.cross(o, Y)), .032, .0085, G1, n=14, n2=5, arriba=Y); m.gema(p + o*.020 - Y*.054, Y, .013, .022, V(1, 1, 1), 'Gema', n=5)
def sobre_hombros(Q, d):
    """Corre hacia afuera lo que quedaría metido en la pelerina."""
    A, Vs, P = S['hombros']; P0 = P.reshape(-1, 3); ce = P0.mean(0) - V(0, .25, 0); N0 = np.array([uni(p - ce) for p in P0]); q = Q.reshape(-1, 3).copy()
    for i, x in enumerate(q):
        if i < Q.shape[1]*2: continue
        k = int(np.argmin(((P0 - x)**2).sum(1))); h = (x - P0[k]) @ N0[k]
        if np.linalg.norm(x - P0[k]) < .30 and h < d: q[i] = x + N0[k]*(d - h)
    q = q.reshape(Q.shape)
    for _ in range(2): q[2:-1] = (q[1:-2] + 2*q[2:-1] + q[3:])/4
    return q
def hojas_velo(m, E):
    """El velo: cinco hojas que nacen del ruedo de la capucha y caen una sobre otra hasta la cintura, con nervio y punta de oro."""
    HC = S['HC']; vi = np.asarray(E.d.get('viento', V(0, 0, 0)), float); w_ = lambda p: E.lleva(R.pesos_caida, p[None])[0]; ch = choques(E, True, .150)
    for i, (a0, L, w, c0, c1, z) in enumerate(((180, .600, .330, CIR[1], M0, .02), (148, .640, .270, CIR[1], M0, .02), (212, .640, .270, CIR[1], M0, .02), (161, .500, .270, ROS[0], ROS[2], .050), (199, .500, .270, ROS[0], ROS[2], .050))):
        F, C = 16, 9; o = V(math.sin(math.radians(a0)), 0, math.cos(math.radians(a0))); s = np.cross(Y, o); an = lambda f: float(np.interp(f/(F - 1), (0, .25, .60, .85, 1), (.62, 1, 1.06, .62, .06))); pl = [[((c/(C - 1) - .5)*w*an(f), -L*f/(F - 1)) for c in range(C)] for f in range(F)]
        b = lambda x: HC + V(math.sin(math.radians(a0 + x*22))*(.352 + z), -.030, -.030 + math.cos(math.radians(a0 + x*22))*(.352 + z)); ag = np.array([w_(b(2*c/(C - 1) - 1)) for c in range(C)]); O = E.giro('Cuello', o); S_ = E.giro('Cuello', s); X0 = np.array([[ag[C//2] + S_*pl[f][c][0]*(1 if (ag[-1] - ag[0]) @ S_ > 0 else -1) + (ag[c] - ag[C//2])*max(0, 1 - f/3) - Y*L*.98*f/(F - 1) + O*(.03 + .34*(f/(F - 1))**.8) for c in range(C)] for f in range(F)])
        Q = R_cuelga(E, pl, ag, X0, ch, vi*1.1, 2.4, aire=3.0, doblez=.22); Q = sobre_hombros(Q, .085 + z*.6) if 'en_hombros' in S else Q; f, N = superficie_de(Q, E.mundo('Torso', V(0, 1.2, .1))); m.pieza('Velo%d' % i, (0, 0, 0)); pano(m, Q, N, .014, lambda c, n, u, v, c0=c0, c1=c1: mz(c0, c1, acota(.08 + .75*u + .22*n[1] - .35*abs(2*v - 1)**2 + .12)), 'Tela', dorso=lambda c, n, u, v, c0=c0: c0, borde=G1, jit=.03)
        for e in (0, 1): ribete_en(m, f, [(e, u) for u in np.linspace(0, 1, 18)], .0110)
        ribete_en(m, f, [(.5, u) for u in np.linspace(.04, .90, 14)], .0060); [ribete_en(m, f, [(.5 + g*x*.40, u0 + .10*x) for x in np.linspace(0, 1, 5)], .0036) for u0 in (.22, .36, .50, .64) for g in (1, -1)]; p = f(.5, 1)[0]; m.gema(p - Y*.026, Y, .017, .030, V(1, 1, 1), 'Gema', n=6); m.gema(p - Y*.066, Y, .009, .014, G0, 'Metal', n=5)
def cuello_ella(m, E):
    """Gargantilla alta de oro con el broche de las tres magias."""
    F = S['F2']; W = E.W['Cuello'] if 'Cuello' in E.W else E.W['Torso']; m.pieza('Gargantilla', (0, 0, 0)); A = np.arange(0, 360, 10.0); O = lambda y: E.lleva(R.pesos_caida, V(0, y, .02)[None])[0]
    def ani(y, k): D = np.array([W @ V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) for a in A]); return F.rayo(O(y)[None], D, .30, lambda P: F.base(P, solo=('cuello', 'tronco'))) + D*k
    for y, h, cl in ((1.470, .016, 0), (1.505, .020, 1), (1.540, .016, 0)): m.loft([ani(y + e*h, k) for e, k in ((-1.2, .006), (-1, .024), (1, .024), (1.2, .006))], met if not cl else (lambda u, k, c, n: mz(CIR[2], CIR[0], acota(.4 + .5*n[1] + .2*n[2]))), 'Metal' if not cl else 'Tela', (False, False), jit=.02)
    p = ani(1.500, .030)[0]; n = uni(W @ V(0, -.10, 1)); u = uni(W @ Y - n*np.dot(W @ Y, n)); s = np.cross(u, n); disco(m, p, n, .052, .014, G1, 'Metal', n=16)
    for i, mt in enumerate(('Fuego', 'HieloLuz', 'Rayo')): t = math.radians(90 + 120*i); m.gema(p + (s*math.cos(t) + u*math.sin(t))*.024 + n*.012, n, .019, .015, V(1, 1, 1), mt, n=6)
    for i, a in enumerate((-90, -62, -118, -30, -150)): r = math.radians(a); d = uni(s*math.cos(r) + u*math.sin(r) + n*.15); petalo(m, p + d*.040, d, n, (.120, .100, .100, .080, .080)[i], .028, .010, .006, 0, (ROS[1], ROS[3]) if i else (M1, M0), forma=LOTO, g=.010, nervio=False, canto=.006, mat='Petalo')
def corse(m, E):
    """Corsé con ballenas de oro, filigrana y un frente de marfil con lazos."""
    m.pieza('Tunica', (0, 0, 0)); N = 72; ys = np.linspace(.870, 1.400, 17); O = E.mundo('Torso', V(0, 1.1, 0)); P = np.array([anillo_t(E, y, N, lambda a: .024) for y in ys]); P = alisa(P, 2, True); ce = lambda q: (q - O)*V(1, .1, 1); malla(m, P, lambda c, n, u, v: mz(CIR[2], CIR[0], acota(.34 + .42*n[1] + .28*n[2])), 'Tela', cv=True, ref=ce, jit=.03)
    for a in (34, -34, 58, -58, 84, -84, 116, -116, 150, -150): m.tubo([p for p in np.array([anillo_t(E, y, 2, lambda q: .032, a*(1 - .22*math.sin(math.pi*(y - .87)/.5)), a)[0] for y in np.linspace(.88, 1.36, 12)])], [.0085]*12, met, 'Metal', n=6, jit=.02)
    Fr = np.array([anillo_t(E, y, 11, lambda a: .038, -20, 20) for y in np.linspace(.90, 1.34, 14)]); f, Nn = superficie_de(Fr, O); f2 = lambda v, u: f(v, u, .0); an_ = float(np.linalg.norm(Fr[7, -1] - Fr[7, 0])); esc = (an_, .44); B = [(.20, 0), (.80, 0), (1.0, 1), (0, 1)]; placa(m, f2, B, du=.16, dv=.08, grosor=.012, col=dorado, mat='Metal', esc=esc); placa(m, f2, R.encoge(np.array(B), esc, .014), du=.16, dv=.08, grosor=0, col=lambda u, v, p, n, d: mz(MAR[0], MAR[1], acota(.45 + .5*n[1] + .2*n[2])), mat='Tela', esc=esc, alza=.004, canto=False, cara_interior=False)
    for i, u in enumerate(np.linspace(.12, .86, 6)): k = .16 + .20*u; ribete(m, f2, [(.5 - k, u - .035), (.5, u), (.5 + k, u + .035)], .0060, ROS[0], 'Tela', n=5, alza=.008); ribete(m, f2, [(.5 - k, u + .035), (.5, u), (.5 + k, u - .035)], .0060, ROS[0], 'Tela', n=5, alza=.011); p, n = f(.5, u); m.gema(p + n*.012, n, .014, .010, V(1, 1, 1), 'Gema', n=6)
def filas_ella(): return ((.72, 15, .215, .090, .16, (CIR[1], M0), 0, nervio_oro), (.50, 13, .200, .088, .24, (ROS[0], ROS[2]), .5, nervio_oro), (.28, 11, .165, .080, .34, (ROS[1], ROS[3]), 0, None))
def lotos_hombro(m, E):
    """En cada hombro, un loto que se abre hacia arriba y afuera como un ala; adentro, la luna de un lado y el sol del otro."""
    W = E.W['Torso']
    for sg in (1, -1):
        m.pieza('Astro' + ('D' if sg > 0 else 'I'), (0, 0, 0)); p, n = S['en_hombros'](90 if sg > 0 else 270, .62); o = W @ V(sg, 0, 0); up = W @ Y; fr = W @ Z; b = p + up*.030 + o*.01
        for n_, L, w, ab, g0, co in ((8, .285, .084, 1.55, 0, (mz(M1, ROS[1], .25), mz(M0, MAR[1], .4))), (6, .240, .074, .80, .5, (ROS[1], ROS[3])), (5, .170, .054, .30, 0, (ROS[2], MAR[1]))):
            ej = uni(up + o*.62); s, u = marco(ej, fr)
            for i in range(n_): t = 2*math.pi*(i + g0)/n_; e = s*math.cos(t) + u*math.sin(t); d = uni(ej + e*ab); k = 1 + .22*max(0, e @ o); petalo(m, b + e*.030, d, uni(e - ej*ab*.5), L*k, w, -.022, .026, .022, co, forma=LOTO, g=.013, canto=.010, nervio=True, dentro=co[1], mat='Petalo')
        c = b + uni(up + o*.62)*.150
        if sg > 0: s = uni(o + fr*.3); f = uni(np.cross(s, up)); f = f if f @ fr > 0 else -f; cuerno_luna(m, c + up*.045, s, up, f, .090, .034, math.radians(-90) - 2.2, math.radians(-90) + 2.2, 20); m.gema(c + up*.055, up, .022, .038, V(1, 1, 1), 'HieloLuz', n=6)
        else: m.gema(c + up*.03, up, .044, .060, V(1, 1, 1), 'Sol', n=8); aro(m, c + up*.03, uni(fr + o*.2), .072, .010, G1, n=20)
def faldas_ella(m, E):
    """Un loto boca abajo de cuatro vueltas: hojas largas de ciruela, pétalos lila, rosados y, arriba, los claros; la punta de cada uno se levanta."""
    vi = np.asarray(E.d.get('viento', V(0, 0, 0)))*V(.5, .3, .35); falda(m, E, 'Enagua', 200, 520, .690, 12, 65, 1.40, lambda c, n, u, v: (MAR[1], MAR[0])[int(v*64) % 2] if u < .84 else mz(ROS[0], ROS[2], acota(.5 + .5*n[1])) if u < .90 else mz(G2, G1, acota(.5 + .5*n[1])) if u < .925 else MAR[1], lambda c, n, u, v: MAR[0], G1, vi*.8, k=.028, sale=.46, gordo=.012, plisa=.015); pt = lambda v: 1.0 - .56*abs(2*v - 1)**1.7; k0 = 0
    V_ = [(a, b, .730, .050, .042, (CIR[2], CIR[0])) for a, b in ((100, 168), (192, 260), (44, 112), (248, 316))] + [(a, b, .610, .080, .054, (M3, M0)) for a, b in ((130, 176), (184, 230), (68, 138), (222, 292), (8, 74), (286, 352))] + [(a, b, .470, .110, .068, (ROS[0], ROS[2])) for a, b in ((100, 158), (202, 260), (40, 104), (256, 320), (-32, 32))] + [(a, b, .300, .135, .080, (ROS[1], ROS[3])) for a, b in ((70, 126), (234, 290), (14, 70), (290, 346))]
    for i, (a, b, L, go, k, (c0, c1)) in enumerate(V_):
        f, Q = falda(m, E, f'Petalo{i}', a, b, L, 13 if L > .4 else 9, 9, 1.42, lambda c, n, u, v, c0=c0, c1=c1: mz(c0, c1, acota(.10 + .68*u + .26*n[1])), lambda c, n, u, v, c0=c0: c0, G1, vi, k=k, sale=.55, gordo=go, forma=pt, grosor=.015)
        ribete_en(m, f, [(0, u) for u in np.linspace(.05, 1, 12)] + [(v, 1) for v in np.linspace(.08, 1, 10)] + [(1, u) for u in np.linspace(.93, .05, 11)], .0115); ribete_en(m, f, [(.5, u) for u in np.linspace(.06, .90, 9)], .0058); p = f(.5, 1.0)[0]; m.gema(p - Y*.024, Y, .015, .026, V(1, 1, 1), 'Gema', n=6)
        if L > .55: [ribete_en(m, f, [(.5 + g*x*.36, u0 + .10*x) for x in np.linspace(0, 1, 5)], .0034) for u0 in (.30, .46, .62) for g in (1, -1)]
def cinta_cielo(m, E):
    """Dos cintas que nacen de los lotos de los hombros y quedan flotando a los lados, con un rulo en la punta."""
    W = E.W['Torso']; T = lambda x, y, z: E.mundo('Torso', V(x, y, z)); vi = np.asarray(E.d.get('viento', V(0, 0, 0)), float)
    for sg, k in ((1, 1.0), (-1, .92)):
        m.pieza('Cinta' + ('D' if sg > 0 else 'I'), (0, 0, 0)); P = [T(sg*.400, 1.36, -.16), T(sg*.560, 1.47, -.36), T(sg*.760, 1.34, -.50) + vi*.1, T(sg*.800, 1.02, -.56) + vi*.3, T(sg*.690, .70, -.62) + vi*.5, T(sg*.800, .38, -.74) + vi*.7, T(sg*1.020, .34, -.76) + vi*.8, T(sg*1.110, .52, -.70) + vi*.8, T(sg*1.010, .62, -.66) + vi*.8]; K = len(P); cl = [(i/(K - 1), p) for i, p in enumerate(P)]; M = 56; Q = [curva(cl, i/M) for i in range(M + 1)]; Z_, Nn = [], []; N = W @ V(sg*.5, .6, .6)
        for i, p in enumerate(Q):
            d = uni(Q[min(M, i + 1)] - Q[max(0, i - 1)]); g = .9*math.sin(i/M*2*math.pi*1.5 + k); o = uni(N - d*np.dot(N, d)); s = np.cross(d, o); n = uni(o*math.cos(g) + s*math.sin(g)); s = np.cross(d, n); w = .046*min(1, .35 + 8*i/M)*min(1, 7*(1 - i/M) + .06); Z_.append([p + s*x*w + n*.008*math.sin(x*3) for x in np.linspace(-1, 1, 7)]); Nn.append([n]*7)
        pano(m, np.array(Z_), np.array(Nn), .008, lambda c, n, u, v: mz(G2, G1, .7) if abs(2*v - 1) > .84 else mz(ROS[1], MAR[1], acota(.30 + .5*n[1] + .3*math.sin(u*22))), 'Tela', dorso=lambda c, n, u, v: mz(CIR[0], ROS[0], .4), borde=G1, jit=.02); p = Q[-1]; m.gema(p, uni(Q[-1] - Q[-3]), .016, .026, V(1, 1, 1), 'Gema', n=6)
def baston_ella(m, G_, a, frente, abajo=1.05, arriba=1.00):
    """La vara de la luna: caña de oro rosado con una enredadera, un loto de tres vueltas, la luna grande detrás y campanitas que cuelgan."""
    a = uni(a); f = uni(np.asarray(frente, float) - a*np.dot(frente, a)); s = np.cross(a, f); m.pieza('Baston', (0, 0, 0)); q = lambda h, x=0.0, z=0.0: G_ + a*h + s*x + f*z; az = random.Random(6); R0, R1 = rgb('#8e3a5e'), rgb('#eaa0ba'); V0, V1 = rgb('#1f7a62'), rgb('#7fe0b4')
    H = np.linspace(-abajo + .06, arriba*.66, 34); r = lambda h: .026 + .008*suave((h - .2)/.5); m.loft([ovalo(q(h), s, f, r(h), r(h), n=9, p=2.0, fase=.5) for h in H], lambda u, k, c, n: mz(R0, R1, acota(.45 + .5*n[1] + .2*n[2])), 'Metal', jit=.03)
    an = lambda h, w, e=.012, co=met, mt='Metal': m.loft([ovalo(q(h + x), s, f, w*k, w*k, n=12, p=2.1, fase=.5) for x, k in ((-e*1.4, .78), (-e, 1.0), (e, 1.0), (e*1.4, .78))], co, mt, jit=.02)
    for h, w, e in ((-abajo + .045, .040, .036), (-.175, .042, .013), (.175, .042, .013), (.32, .038, .009), (-.55, .036, .009), (arriba*.60, .050, .018)): an(h, w, e)
    m.gema(q(-abajo + .005), -a, .030, .044, V(1, 1, 1), 'Gema', n=6)
    for i, h in enumerate(np.arange(-.145, .150, .031)): m.loft([ovalo(q(h + e), s, f, .0325*k, .0325*k, n=10, p=2.1, fase=.5) for e, k in ((-.017, .86), (-.010, 1.02), (.010, 1.04), (.018, .86))], (CIR[0], CIR[1])[i % 2], 'Tela', jit=.05)
    for h0, h1, g0 in ((.20, arriba*.60, 0), (-.98, -.20, 1.5)):                                                             # la enredadera
        K = 32; P = [q(h, *(np.array([math.cos(h*11 + g0), math.sin(h*11 + g0)])*(r(h) + .006))) for h in np.linspace(h0, h1, K)]; m.tubo(P, [.0085]*K, lambda u, k, c, n: mz(V0, V1, acota(.4 + .5*n[1])), 'Piel', n=5, jit=.03)
        for j in range(3, K - 2, 5): o = uni(P[j] - q(np.linspace(h0, h1, K)[j])); petalo(m, P[j] + o*.004, uni(o + a*.8), uni(a - o*.6), .064, .021, .006, .005, -.010, (V0, V1), forma=LOTO, g=.006, canto=.004, nervio=False, filo=lambda *z: V1)
    c0 = arriba*.68; b = q(c0); c = q(c0 + .400); an(c0 - .02, .066, .020)
    for n_, L, w, ab, su, g0, co in ((10, .300, .090, 1.15, .090, .5, (mz(M1, ROS[1], .3), mz(M0, MAR[1], .5))), (9, .330, .084, .58, .060, 0, (ROS[1], ROS[3])), (7, .270, .064, .30, .030, .5, (ROS[2], MAR[1]))):
        for i in range(n_): t = 2*math.pi*(i + g0)/n_; o = s*math.cos(t) + f*math.sin(t); d = uni(a + o*ab); petalo(m, b + o*.030 + a*.012, d, uni(o - a*ab*.5), L, w, -.040, .028, su, co, forma=LOTO, g=.012, canto=.010, nervio=True, dentro=co[1], mat='Petalo')
    [m.gema(q(c0 - .020, 0, e*.064), f*e, .024, .016, V(1, 1, 1), 'Gema', n=6) for e in (1, -1)]; cubo(m, c, .082, 20, a)
    a0 = math.pi/2; Lc = c - f*.030; P, ws = cuerno_luna(m, Lc, s, a, f, .275, .060, -a0 - 2.42, -a0 + 2.42, 40); [cuerno_luna(m, Lc + f*e*.034, s, a, f, .275, .020, -a0 - 2.1, -a0 + 2.1, 36, col=lambda *z: mz(G1, G0, .7)) for e in (1, -1)]
    for i in (7, 12, 27, 32): [m.gema(P[i] + f*e*.040, f*e, .016, .011, V(1, 1, 1), 'Gema', n=6) for e in (1, -1)]
    for i in (0, -1): m.gema(P[i] + uni(P[i] - Lc)*.012 + a*.022, a, .018, .032, V(1, 1, 1), 'HieloLuz', n=6)
    for i, L_ in ((5, .10), (10, .145), (29, .145), (34, .10)):                                                              # campanitas
        p = P[i] + uni(P[i] - Lc)*.058; e = p - Y*L_; m.tubo([p, e], [.0045]*2, G1, 'Metal', n=4); m.loft([ovalo(e - Y*h, X, Z, w, w, n=9, p=2.1, fase=.5) for h, w in ((-.004, .006), (.004, .016), (.024, .022), (.040, .032), (.046, .030))], met, 'Metal', jit=.02); bola(m, e - Y*.052, .0085, ROS[0], 'Metal', n=6)
    for i in range(10): t = 2*math.pi*i/10 + .2; o = s*math.cos(t) + f*math.sin(t); m.mechon(c + o*.056 - a*.032, uni(a + o*.35), az.uniform(.10, .19), .021, .016, V(1, 1, 1), V(1, 1, 1), arriba=f, dobla=a*.6 + s*az.uniform(-.25, .25), quilla=1, mat=('Fuego', 'Chispa')[i % 2], perfil=((0, .35), (.25, 1), (.6, .62), (1, 0)), jit=0, jit_p=0)
    for i in range(10): o = s*az.uniform(-1, 1) + f*az.uniform(-1, 1); m.gema(c + o*.13 + a*az.uniform(.05, .38), a, az.uniform(.006, .012), .012, V(1, 1, 1), ('Chispa', 'Sol')[i % 2], n=4)
    S['foco'] = c; return c

# ------------------------------------------------------------------------------ todo junto
def pegada(m, puesto):
    """Lo que se arma en reposo y sigue a la cabeza o a los pies."""
    colores(); La, Fi = np.arange(-88, 89, 4.0), np.arange(-60, 261, 5.0); O = S['HC'] + V(0, -.010, 0); D = np.array([R.casco_d(l, f) for l in La for f in Fi]); P = S['masa'].rayo(O[None], D, .62); S['r_casco'] = R.Red(La, Fi, np.linalg.norm(P - O, axis=1).reshape(len(La), len(Fi))); S['O_casco'] = O
    if 'capucha' in puesto: (loto_capucha if S['ella'] else capucha)(m)
    if 'sandalias' in puesto: [sandalia(m, s) for s in (1, -1)]
def filas_el(): return ((.76, 24, .190, .068, .10, (M4, M1), 0, nervio_oro), (.52, 20, .185, .072, .16, (AZUL[3], AZUL[0]), .5, perla), (.29, 16, .165, .070, .22, (M3, M0), 0, nervio_oro))
def suelta(m, E, puesto):
    _cin.clear(); ella = S['ella']
    if 'sandalias' in puesto: [canillera(m, E, s) for s in (1, -1)]
    if 'falda' in puesto: faldas(m, E); cinto(m, E); colgantes(m, E)
    if 'tunica' in puesto:
        (corse if ella else tunica)(m, E); placas_hombro(m, E, filas_ella() if ella else filas_el()); (lotos_hombro if ella else astros)(m, E); [mangas(m, E, s) for s in (1, -1)]; capa(m, E, 1.200 if not ella else 1.180)
        if ella: cuello_ella(m, E); cinta_cielo(m, E)
    if 'capucha' in puesto: (hojas_velo if ella else cogotera)(m, E)
    if 'baston' in puesto and E.d.get('baston'): (baston_ella if ella else baston)(m, *E.d['baston'])
def tapa(E, puesto):
    """Qué piel no hace falta dibujar porque queda debajo de la tela."""
    ty = {l: E.pos['Antebrazo' + l] for l in 'DI'}
    def f(g, c):
        if 'tunica' in puesto and g == 'tronco' and E.W['Torso'].T[1] @ (c - E.pos['Torso']) > .0 and c[1] < 1.42: return True
        if 'tunica' in puesto and g.startswith('brazo') and np.linalg.norm(c - E.pos['Brazo' + g[-1]]) < np.linalg.norm(ty[g[-1]] - E.pos['Brazo' + g[-1]])*.98: return True
        return False
    return f
