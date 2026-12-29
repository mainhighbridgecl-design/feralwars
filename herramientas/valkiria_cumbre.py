"""El escenario del video: la cumbre más alta de los Picos del Aullido, donde Brunilda toma examen desde hace trescientos años.
Un ruedo de lajas con un nudo de oro gastado, su nido-trono (ramas, astas, lanzas y escudos de los que no fueron dignos), piedras paradas con nudos tallados,
la piedra del puntaje (DIGNOS: 0), cascos con orejas de gato y de perro colgados de estacas, banderines al viento y, alrededor, un mar de nubes.

cumbre(ruta) arma el lugar; cosas(ruta), lo que mueve el viento (estandartes, banderines, llamas); camino(ruta), la cresta del cerro para las marchas;
cielo(q) devuelve los triángulos pintados del fondo: q = 0 el amanecer dorado, 1 la noche de tormenta con aurora.
Todo va un tono más apagado que ella. Uso: python3 valkiria_cumbre.py <carpeta> [cumbre cosas camino]
"""
import math, os, sys
import numpy as np
from prismas import *
from raton_ladron import bola, disco
from raton_ladron import aro as _aro
import valkiria as E
from valkiria import palabra, cifra
E.TRAZOS.setdefault('G', [[(.22, .34), (0, .50), (-.26, .26), (-.26, -.26), (0, -.50), (.24, -.30), (.24, .0), (.04, .0)]])
def aro(m, c, e, r, w, col, mat='Pelo', **k): _aro(m, c, e, r, w, col, mat, **k)
X, Y, Z, TAU = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), 2*math.pi
CZ, RB = .80, 8.4          # centro del ruedo y a qué distancia se acaba la cumbre
def c_(h, k=.60): return rgb(h)*k
RO = [c_(h, .60) for h in ('#a39cb0', '#948ea6', '#b1a9b8', '#868199', '#9f98a4')]; JU = c_('#4a4560', .62); MU = [c_(h, .60) for h in ('#7f9a68', '#9aa866')]; NI = [c_(h, .66) for h in ('#e6e8f6', '#cdd3ec')]
MA = [c_(h, .58) for h in ('#8c6850', '#74543f', '#a88264', '#5e4334')]; OS = c_('#2c2436', .6)
CO = {n: c_(h, .60) for n, h in dict(oro='#d8a848', oro2='#a87a34', acero='#9aa6c0', acero2='#66708c', rojo='#a83a48', rojo2='#7c2638', teal='#3f9c98', azul='#4c68a8', hueso='#eadfca', crema='#e6d6b4', uva='#6a4c88', verde='#5f8a58', verdeo='#3f6248', gris='#8c8aa0', naranja='#c87838').items()}
def lim_(x, a=0.0, b=1.0): return min(b, max(a, x))
def pol(a, r, y=0.0, cz=CZ): return V(math.sin(a)*r, y, cz + math.cos(a)*r)
def g_(a): return math.radians(a)
def materiales(m):
    m.gema = lambda p, nn_, r, h, col, mat='Pelo', **k: Modelo.gema(m, p, nn_, r, h, col, mat, **k)
    for n in ('Pelo', 'Seda'): m.material(n, (.5, .5, .5), rug=.95)
    m.material('Metal', (.5, .5, .5), met=.2, rug=.6); m.material('Fuego0', (.03, .02, .01), emis=(1.0, .86, .42), fuerza=1.05); m.material('Fuego1', (.03, .02, .01), emis=(1.0, .50, .12), fuerza=.95)
LUZ = dict(dist=.6, minimo=.48, gama=.85, tinte=(.95, .93, 1.0))


# ------------------------------------------------------------------------------ el suelo: lajas que calzan como un rompecabezas
def lajas(m, dentro, paso, az, y=0.0, tono=None, alza=.016):
    """Pavimento irregular: celdas de Voronoi achicadas, con canto. dentro(p) dice si la laja va."""
    from scipy.spatial import Voronoi; nr = np.random.default_rng(17)
    P = [];
    for i in range(-40, 41):
        for j in range(-60, 61):
            p = np.array([(i + .5*(j % 2))*paso, j*paso*.87]) + nr.uniform(-.27, .27, 2)*paso
            if abs(p[0]) < 24 and abs(p[1]) < 26: P.append(p)
    P = np.array(P); v = Voronoi(P)
    for k, p in enumerate(P):
        r = v.regions[v.point_region[k]]
        if -1 in r or not r: continue
        q = v.vertices[r]; c = q.mean(0)
        if not dentro(c) or np.abs(q - c).max() > paso*1.6: continue
        a = np.arctan2(q[:, 0] - c[0], q[:, 1] - c[1]); q = q[np.argsort(a)]; h = -az.random()*alza; tn = tono(c); inc = nr.uniform(-.010, .010, 2)
        sup = [V(*(c + (x - c)*(1 - .045/max(.05, np.linalg.norm(x - c))))[[0]], 0, (c + (x - c)*(1 - .045/max(.05, np.linalg.norm(x - c))))[1]) for x in q]; sup = [s + Y*(y + h - max(0, float(np.dot(s[[0, 2]] - c, inc)))) for s in sup]; inf = [V(x[0], y - .055, x[1]) for x in (c + (q - c)*.985)]
        Q = np.array(sup); Q = Q if Modelo._normal(Q)[1] > 0 else Q[::-1]; m.cara(Q, uni(Modelo._normal(Q)), tn, 'Pelo'); n = len(sup)
        for i in range(n):
            C = np.array([sup[i], sup[(i + 1) % n], inf[(i + 1) % n], inf[i]]); nn = Modelo._normal(C)
            if np.dot(nn, C.mean(0) - V(c[0], y, c[1])) < 0: C = C[::-1]; nn = -nn
            m.cara(C, uni(nn), tn*.74, 'Pelo')
borde = lambda a: RB + .55*math.sin(3*a + .6) + .35*math.sin(7*a + 2) + .22*math.sin(13*a)
def _tono(az):
    def f(c):
        r = math.hypot(c[0], c[1] - CZ); w = math.sin(c[0]*1.1 + 1.7*math.sin(c[1]*.7)) + math.sin(c[1]*1.6 - c[0]*.5); t = mz(RO[0], RO[int(az.random()*4.99)], .55)*az.uniform(.96, 1.03)
        if r > 4.6 and w > .9: return mz(t, NI[int(az.random()*1.99)], lim_((w - .9)*1.6 + (r - 4.6)*.10, 0, .92))
        if w < -1.25: return mz(t, MU[int(az.random()*1.99)], .42)
        return t
    return f
def suelo(m):
    az = m.az; m.pieza('Piso', (0, 0, 0)); n = 64; A = [TAU*k/n for k in range(n)]
    m.cara(np.array([pol(a, borde(a)*.985, -.050) for a in A]), Y, JU, 'Pelo')
    lajas(m, lambda c: math.hypot(c[0], c[1] - CZ) < borde(math.atan2(c[0], c[1] - CZ)) - .10, .60, az, tono=_tono(az))
    m.pieza('Barranco', (0, 0, 0)); prof = ((0, 1.0, -.05), (1, 1.035, -.22), (2, .995, -1.0), (3, 1.07, -1.9), (4, 1.03, -3.4), (5, 1.16, -6.0))          # la pared que cae a las nubes
    R = [[pol(a, borde(a)*f + (.16*math.sin(11*a + 2*i) + .10*math.sin(23*a + i) if i else 0), y) for a in A] for i, f, y in prof]
    for i in range(len(R) - 1):
        for k in range(n):
            for T in ((R[i][k], R[i + 1][k], R[i + 1][(k + 1) % n]), (R[i][k], R[i + 1][(k + 1) % n], R[i][(k + 1) % n])):
                T = np.array(T); nn = Modelo._normal(T); c = T.mean(0)
                if np.dot(nn, c - V(0, c[1], CZ)) < 0: T = T[::-1]; nn = -nn
                nn = uni(nn); m.cara(T, nn, mz(RO[3]*.80, NI[0], lim_(nn[1]*1.6 - .25)*(i < 4))*az.uniform(.94, 1.04), 'Pelo')
def cinta_piso(m, P, w, col, y=.004):
    """Una raya de metal gastado metida en la piedra (se dibuja cerrada)."""
    n = len(P)
    for i in range(n):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]; s0 = uni(np.cross(Y, c - a))*w; s1 = uni(np.cross(Y, d - b))*w; Q = np.array([b + s0, c + s1, c - s1, b - s0]) + Y*y; Q = Q if Modelo._normal(Q)[1] > 0 else Q[::-1]; m.cara(Q, Y, col*(.90 + .16*((i*7) % 5)/4), 'Metal')
def nudo_piso(m):
    """El ruedo: dos aros y, entre ellos, una trenza de dos hebras. Afuera de donde se pelea, para no tapar los avisos rojos."""
    m.pieza('Nudo', (0, 0, 0)); N = 168
    for r, w in ((3.62, .022), (4.34, .030)): cinta_piso(m, [pol(TAU*k/N, r) for k in range(N)], w, CO['oro2'])
    for f, dy in ((1, .002), (-1, .0)): cinta_piso(m, [pol(TAU*k/N, 3.98 + f*.20*math.sin(14*TAU*k/N)) for k in range(N)], .040, CO['oro']*(1.0 if f > 0 else .84), .005 + dy)
    for k in range(28): p = pol(TAU*(k + .5)/28 - 0*TAU/56, 3.98, .006); m.gema(p + (0 if k % 2 else 0), Y, .040, .010, CO['teal'] if k % 4 == 1 else CO['oro2'], 'Metal', n=6, h2=.002)


# ------------------------------------------------------------------------------ las cosas que hay en la cumbre
def marco_(a, r, gira=0.0):
    """Punto a la vuelta a (grados) y distancia r, mirando al centro: (p, S = derecha, e = hacia el centro)."""
    p = pol(g_(a), r); e = -uni(pol(g_(a), 1) - pol(0, 0)); e = ry(g_(gira)) @ e; return p, uni(np.cross(Y, e)), e
def piedra(m, p, S, e, w, h, col=None, inclina=0.0, sem=0, punta=.55, nieve=True):
    """Una piedra parada, tallada a golpes: caras planas, canto roto y nieve arriba."""
    az = np.random.default_rng(sem + 5); col = RO[sem % 3] if col is None else col; up = uni(Y + S*inclina); secs = []
    for y, f, g in ((-.10, 1.10, 1.0), (0, 1.06, 1.0), (.14, 1.0, 1.0), (.48, 1.02, .95), (.78, .94, .86), (.93, punta + .14, .66), (1.0, punta*.62, .42)): c = p + up*h*y; o = ovalo(c, S, e, w*f, w*.46*g, n=9, p=3.2); secs.append(np.array([q + (S*az.uniform(-1, 1) + e*az.uniform(-1, 1)*.6 + up*az.uniform(-1, 1)*(y > .8)*1.2)*w*.055 for q in o]))
    m.loft(secs, lambda u, k, c, n: mz(col*(.98 if n[1] < .35 else 1.0), NI[0], lim_((n[1] - .42)*2.4) if nieve else 0) if u > .1 else mz(col, MU[k % 2], .30), 'Pelo', jit=.045)
    return lambda x, y, o=0.0: p + up*h*y + S*x*w + e*(w*.46*(.98 - .13*lim_((y - .5)/.4)) + o)
def nudo_en(m, c, S, T, e, k, g, col, forma='trebol', n=40):
    f = dict(trebol=lambda t: ((math.sin(t) + 2*math.sin(2*t))/3, (math.cos(t) - 2*math.cos(2*t))/3, math.sin(3*t)), ocho=lambda t: (.52*math.sin(2*t), math.sin(t), math.cos(3*t)), lazo=lambda t: (math.cos(t)*(1 + .28*math.cos(4*t)), math.sin(t)*(1 + .28*math.cos(4*t)), math.sin(4*t)))[forma]; P = [c + S*q[0]*k + T*q[1]*k + e*g*.5*q[2] for q in (f(t) for t in np.linspace(0, TAU, n + 1))]; m.tubo(P, [g]*(n + 1), col, 'Pelo', n=5, tapas=(False, False), arriba=e, jit=.03)
def pluma_(m, p, d, L, w, col, col2, arriba=Y): m.mechon(p, d, L, w, w*.18, col, col2, arriba=arriba, perfil=((0, .3), (.2, .9), (.6, 1), (1, .1)))
def escudo_(m, c, e, r, a=None, b=None, dibujo='cuartos', roto=False):
    """Un escudo redondo, de los que no fueron dignos."""
    e = uni(e); S, T = marco(e, Y); a = CO['rojo'] if a is None else a; b = CO['crema'] if b is None else b; n = 16; P = lambda f, z, k: c + (S*math.cos(TAU*k/n) + T*math.sin(TAU*k/n))*r*f*(1 - (.24 if roto and k % n in (3, 4) and f > .8 else 0)) + e*z
    for f0, f1, z0, z1 in ((.18, .60, .070, .056), (.60, .94, .056, .024)):
        for k in range(n): Q = np.array([P(f0, z0*r*1.4, k), P(f1, z1*r*1.4, k), P(f1, z1*r*1.4, k + 1), P(f0, z0*r*1.4, k + 1)]); nn = Modelo._normal(Q); Q, nn = (Q, nn) if np.dot(nn, e) > 0 else (Q[::-1], -nn); m.cara(Q, uni(nn), {'cuartos': (a, b)[(k//4) % 2], 'rayos': (a, b)[(k//2) % 2], 'aro': b if f0 > .5 else a, 'liso': a}[dibujo]*(1 if k % 2 else .93), 'Pelo')
    m.cara(np.array([P(.96, 0, -k) for k in range(n)]), -e, MA[1], 'Pelo'); m.tubo([P(.97, .012, k) for k in range(n + 1)], [r*.050]*(n + 1), CO['acero2'], 'Metal', n=5, tapas=(False, False), arriba=e); bola(m, c + e*r*.09, (r*.20, r*.11, r*.20), CO['oro'], 'Metal', n=9, eje=e); [m.gema(P(.80, r*.052, k), e, r*.036, r*.03, CO['oro2'], 'Metal', n=5) for k in range(0, n, 2)]
def lanza_(m, a, b, w=.026, asta=None, cinta=None):
    """De a (abajo) a b (punta)."""
    d = uni(b - a); L = np.linalg.norm(b - a); S, N = marco(d, Z); k = b - d*.42; m.tubo([a, k], [w, w*.9], MA[0] if asta is None else asta, 'Pelo', n=6); m.loft([[k + d*y + S*x*q for x in (1,)] + [k + d*y + N*q*.30] + [k + d*y - S*q] + [k + d*y - N*q*.30] for y, q in ((-.02, .030), (.05, .036), (.12, .078), (.24, .056), (.42, .002))], lambda u, j, c, n: CO['acero'] if j % 2 else CO['acero2']*1.15, 'Metal', jit=.03); m.tubo([k - d*.03, k + d*.05], [w*1.7, w*1.5], CO['oro2'], 'Metal', n=7)
    if cinta is not None: [m.mechon(k - d*(.04 + .03*j), uni(-d + S*(.7 - .6*j)), .24 - .03*j, .030, .006, cinta, cinta*.8, arriba=N, dobla=V(0, -.35, 0), perfil=((0, .6), (.5, 1), (1, .5))) for j in range(3)]
def casco_(m, p, e, tipo='gato', col=None):
    """Casco en su estaca, con agujeros para las orejas: gato (triángulos) o perro (caídas)."""
    e = uni(e); S = uni(np.cross(Y, e)); col = CO['acero'] if col is None else col; h = 1.0; m.tubo([p - Y*.05, p + Y*h], [.035, .026], MA[1], n=6); c = p + Y*(h + .02); m.loft([ovalo(c + Y*y, S, e, r, r*1.08, n=12, p=2.2) for y, r in ((-.06, .175), (.0, .180), (.09, .160), (.16, .110), (.20, .04))], lambda u, k, q, n: col*(1.05 if k % 2 else .92), 'Metal', jit=.03); m.tubo([c + (S*math.cos(a) + e*1.08*math.sin(a))*.184 - Y*.055 for a in np.linspace(0, TAU, 17)], [.020]*17, CO['oro2'], 'Metal', n=5, tapas=(False, False)); m.mechon(c + e*.19 - Y*.04, -Y, .13, .024, .012, CO['oro2'], CO['oro2'], arriba=e, mat='Metal', perfil=((0, 1), (.7, .8), (1, .2)))
    for s in (1, -1):
        if tipo == 'gato': m.mechon(c + S*s*.105 + Y*.12, uni(S*s*.35 + Y), .15, .062, .024, col*.9, CO['oro2'], arriba=e, mat='Metal', perfil=((0, 1), (.4, .72), (1, 0)))
        else: m.mechon(c + S*s*.150 + Y*.09, uni(S*s + Y*.1), .20, .056, .022, col*.85, CO['oro2'], arriba=uni(Y + e*.3), dobla=-Y*.75, mat='Metal', perfil=((0, .6), (.6, 1), (1, .25)))
def espada_(m, p, d, L=.95, e=Z):
    d = uni(d); S = uni(np.cross(d, e)); N = np.cross(S, d); m.loft([[p + d*y + S*w, p + d*y + N*.012, p + d*y - S*w, p + d*y - N*.012] for y, w in ((-.10, .030), (L*.3, .040), (L*.72, .046))], lambda u, k, c, n: CO['acero'] if k % 2 else CO['acero2']*1.2, 'Metal', jit=.03); q = p + d*L*.72; m.caja(q, S, d, N, (.15, .022, .026), CO['oro2'], 'Metal', b=.3); m.tubo([q, q + d*.20], [.024, .022], MA[1], n=6); bola(m, q + d*.23, .036, CO['oro'], 'Metal', n=7)
def monton(m, p, r, h, n=7, col=None, sem=0):
    """Montoncito de nieve o de piedras."""
    az = np.random.default_rng(sem + 11); [m.gema(p + V(math.sin(a)*r*f, 0, math.cos(a)*r*f), uni(V(az.uniform(-.2, .2), 1, az.uniform(-.2, .2))), r*az.uniform(.40, .62)*(1.2 - .5*f), h*az.uniform(.6, 1.0)*(1.15 - .6*f), (NI[k % 2] if col is None else col[k % len(col)]), n=7, h2=.03, jit=.05) for k in range(n) for a, f in [(2.4*k, math.sqrt(k/n))]]
def pino(m, p, h=1.6, viento=.30, sem=0):
    """Pino doblado por el viento, con nieve en las ramas."""
    az = np.random.default_rng(sem + 3); T = [p + V(viento*u*u*h*.6, u*h, 0) for u in np.linspace(0, 1, 6)]; m.tubo([p - Y*.1] + T, [.085, .075, .062, .050, .036, .022, .004], MA[1], n=6)
    for i in range(9):
        u = .22 + .76*i/8; c = p + V(viento*u*u*h*.6, u*h, 0); L = (1 - u)*.62*h*.62 + .10
        for k in range(6): a = TAU*k/6 + i*.7; d = V(math.cos(a) + viento, .12 - .20*(1 - u), math.sin(a)); m.mechon(c, uni(d), L*(1 + .35*math.cos(a))*az.uniform(.85, 1.1), .085 + .06*(1 - u), .030, CO['verdeo'], mz(CO['verde'], NI[0], .55 if k % 2 else .12), dobla=-Y*.30, perfil=((0, .45), (.4, 1), (1, .05)))
def brasero(m, p, s=1.0):
    [m.tubo([p + V(math.sin(a)*.20*s, 0, math.cos(a)*.20*s), p + V(-math.sin(a)*.03*s, .42*s, -math.cos(a)*.03*s), p + V(-math.sin(a)*.14*s, .60*s, -math.cos(a)*.14*s)], [.022*s]*3, CO['acero2'], 'Metal', n=5) for a in (0, 2.1, 4.2)]; m.loft([ovalo(p + Y*y*s, X, Z, r*s, r*s, n=12, p=2) for y, r in ((.44, .08), (.50, .17), (.60, .215), (.63, .215), (.60, .16))], lambda u, k, c, n: CO['acero2']*(1.05 if k % 2 else .9) if u < .7 else CO['oro2'], 'Metal', jit=.03); [m.gema(p + V(math.sin(a)*.09, .60, math.cos(a)*.09)*V(s, s, s), Y, .07*s, .05*s, OS, n=6) for a in (0, 1.6, 3.2, 4.8)]
BRASEROS = [pol(g_(150), 4.95), pol(g_(212), 4.95)]; NIDO = pol(g_(180), 6.05)
def nido(m):
    """El nido-trono: ramas y astas trenzadas, plumón, y un abanico de lanzas y escudos por respaldo."""
    az = np.random.default_rng(21); o = NIDO; m.pieza('Nido', o)
    monton(m, o - Y*.02, 1.9, .30, 16, col=RO[:3], sem=2)
    for k in range(150):          # las ramas del anillo
        a = TAU*k/150*7.03; h = .16 + .62*((k*.618) % 1); r = 1.22 + .20*math.sin(math.pi*h) + az.uniform(-.09, .09); p = o + V(math.sin(a)*r, h + .10*(math.cos(a) < 0), math.cos(a)*r*.86); t = V(math.cos(a), az.uniform(-.32, .32), -math.sin(a)*.86); L = az.uniform(.42, .74); q = uni(t); hu = k % 13 == 0; m.tubo([p - q*L, p + V(math.sin(a), 0, math.cos(a))*.10, p + q*L], [.016, .040 if not hu else .034, .010], CO['hueso'] if hu else MA[k % 4]*az.uniform(.9, 1.08), n=5)
    m.loft([ovalo(o + Y*y, X, Z, r, r*.86, n=18, p=2) for y, r in ((.30, .2), (.34, .85), (.52, 1.06), (.70, 1.14))], lambda u, k, c, n: MA[1]*.7, tapas=(True, False), hueco=True)
    for k in range(70): a = 2.4*k; r = 1.06*math.sqrt((k + .5)/70); p = o + V(math.sin(a)*r, .50 + .20*r*r, math.cos(a)*r*.86); pluma_(m, p, uni(V(math.sin(a + 1.2), .5, math.cos(a + 1.2))), .30, .055, (CO['crema'], NI[0], CO['oro2'], MA[2])[k % 4], (NI[0], NI[1], CO['oro'], CO['crema'])[k % 4])
    for x, h, g in ((-.86, 1.15, -34), (.86, 1.15, 34)):          # dos astas de ciervo a los lados
        b = o + V(x*1.12, .55, .30); s = 1 if x > 0 else -1; P = [b, b + V(s*.22, .34, .05), b + V(s*.30, .74, .02), b + V(s*.16, h, -.05)]; m.tubo(P, [.060, .052, .040, .008], CO['hueso'], n=7); [m.tubo([P[i], P[i] + V(s*.22, .16, .16), P[i] + V(s*.26, .36, .22)], [.038, .030, .004], CO['hueso'], n=6) for i in (1, 2)]
    for j, a in enumerate((-62, -44, -27, -11, 11, 27, 44, 62)): d = uni(V(math.sin(g_(a)), math.cos(g_(a)), -.18)); L = 2.30 - .30*abs(math.sin(g_(a))) + .16*(j % 2); b = o + V(d[0]*.30, .62, -.72); lanza_(m, b, b + d*L, cinta=(CO['rojo'], None, CO['teal'], None)[j % 4])
    for x, y, r, a, b, q, roto in ((0, 1.36, .50, CO['rojo'], CO['oro'], 'rayos', False), (-.74, 1.10, .38, CO['azul'], CO['crema'], 'cuartos', False), (.74, 1.12, .38, CO['verdeo'], CO['crema'], 'cuartos', True), (-1.22, .74, .30, CO['naranja'], CO['uva'], 'aro', False), (1.24, .72, .31, CO['uva'], CO['crema'], 'rayos', False)): escudo_(m, o + V(x, y, -.60 + .10*abs(x)), uni(V(x*.35, .08, 1)), r, a, b, q, roto)
    for x, z, t in ((-1.10, .82, 'huevo'), (1.18, .74, 'casco')):
        if t == 'huevo': m.loft([ovalo(o + V(x, .0 + y, z + .35), X, Z, r, r, n=12, p=2) for y, r in ((.0, .10), (.08, .19), (.22, .24), (.38, .19), (.50, .09), (.54, .02))], lambda u, k, c, n: CO['crema'] if (k + int(u*7)) % 5 else CO['oro'], 'Pelo', jit=.03)
def cumbre(ruta):
    m = Modelo('Cumbre', 41); materiales(m); suelo(m); nudo_piso(m); nido(m); m.pieza('Cosas', (0, 0, 0))
    # las piedras paradas (atrás y a los lados; adelante no, que ahí va la cámara)
    for i, (a, r, w, h, inc, forma) in enumerate(((146, 6.35, .62, 2.9, -.06, 'trebol'), (124, 6.7, .52, 2.1, .08, 'ocho'), (216, 6.35, .62, 2.7, .05, 'lazo'), (238, 6.8, .50, 2.2, -.09, 'trebol'), (98, 7.1, .46, 1.7, .10, 'lazo'), (264, 7.1, .48, 1.9, .04, 'ocho'), (62, 7.6, .34, .8, .16, None), (302, 7.7, .32, .9, -.14, None))):
        p, S, e = marco_(a, r); q = piedra(m, p, S, e, w, h, inclina=inc, sem=i)
        if forma: nudo_en(m, q(0, .66), S, Y, e, w*.52, .030, CO['oro2'] if i % 2 == 0 else CO['teal']*.9, forma); m.tubo([q(-.62, .40), q(.62, .40)], [.018, .018], JU*1.1, n=4); m.tubo([q(-.58, .34), q(.58, .34)], [.018, .018], JU*1.1, n=4); nudo_en(m, q(0, .18), S, Y, e, w*.24, .018, JU*1.2, 'ocho')
    # la piedra del puntaje: DIGNOS 0, y las rayitas de los demás
    p, S, e = marco_(168.5, 5.25, -4); p, S, e = marco_(133, 5.2, 0); q = piedra(m, p, S, e, .74, 1.34, col=RO[2]*1.03, inclina=.03, sem=9, punta=.86); t = lambda x, y: q(x, y, .008); palabra(m, 'DIGNOS', t(0, .82), S, Y, .20, .021, CO['rojo2'], 'Pelo'); cifra(m, 'O', t(0, .60), S, Y, .26, .027, CO['oro'], 'Pelo')
    for f in range(3):
        for g in range(4):
            for j in range(5): b = t(-.66 + .36*g + .052*min(j, 3.0) - (.0 if j < 4 else .20), .385 - .115*f); (m.tubo([b - Y*.055, b + Y*.055], [.009, .009], JU, n=4) if j < 4 else m.tubo([b + S*.02 - Y*.03, b + S*.225 + Y*.035], [.009, .009], JU, n=4))
    # los trofeos: cascos con orejas de gato y de perro, espadas y lanzas clavadas
    for a, r, t, cc in ((158, 5.0, 'gato', CO['acero']), (203, 5.15, 'perro', CO['oro2']*1.05), (222, 5.45, 'gato', CO['azul']*1.1), (110, 5.9, 'perro', CO['acero']), (250, 5.8, 'gato', CO['rojo'])): p, S, e = marco_(a, r, -12 if a < 180 else 12); casco_(m, p, e, t, cc)
    for a, r, x, z in ((115, 5.15, .25, .1), (229, 5.05, -.3, .1), (243, 5.3, .2, -.2), (83, 6.4, .2, .3), (278, 6.2, -.25, .1), (48, 6.9, .3, 0), (318, 7.0, -.2, .1)): p, S, e = marco_(a, r); espada_(m, p, uni(Y + S*x + e*z), .95, e); monton(m, p, .16, .06, 4, col=RO[:2] if a % 2 else None, sem=a)
    for a, r, x in ((104, 6.3, .2), (257, 6.4, -.18), (72, 7.2, -.2), (290, 7.2, .22)): p, S, e = marco_(a, r); lanza_(m, p - Y*.1, p + Y*1.75 + S*x*1.75, cinta=CO['rojo'] if a % 2 else CO['teal']); monton(m, p, .2, .10, 5, sem=a)
    for a, r, n in ((128, 5.9, 0), (233, 5.95, 1)): p, S, e = marco_(a, r); escudo_(m, p + Y*.30, uni(e + Y*.42), .34, (CO['teal'], CO['rojo'])[n], CO['crema'], ('aro', 'cuartos')[n])
    [brasero(m, p) for p in BRASEROS]
    for i, (a, r, h) in enumerate(((112, 7.5, 1.7), (131, 7.7, 2.3), (226, 7.6, 2.4), (247, 7.7, 1.8), (275, 7.8, 1.3), (86, 7.9, 1.25))): pino(m, pol(g_(a), r), h, .34, i)
    for i, (a, r, s, h) in enumerate(((140, 7.2, .7, .28), (200, 7.4, .9, .30), (160, 7.4, .8, .30), (232, 7.0, .6, .24), (104, 7.0, .55, .20), (258, 7.4, .7, .24), (70, 7.6, .5, .12), (40, 7.8, .5, .10), (12, 7.9, .5, .08), (345, 7.9, .55, .10), (318, 7.8, .5, .12), (292, 7.6, .5, .12))): monton(m, pol(g_(a), r), s, h, 8, sem=i)
    for k in range(46): a = 2.4*k + .4; r = 4.75 + 3.2*((k*.618) % 1); m.gema(pol(a, r), uni(V(.2*math.sin(k), 1, .2*math.cos(3*k))), .05 + .07*((k*.37) % 1), .04 + .05*((k*.71) % 1), RO[k % 5]*.95, n=6, h2=.02, jit=.08)
    for k in range(20): a = 2.4*k + 1.1; p = pol(a, 4.7 + 2.4*((k*.618) % 1), .012); pluma_(m, p, uni(V(math.sin(k*1.9), .06, math.cos(k*1.9))), .20, .030, MA[3], CO['oro'] if k % 3 == 0 else MA[2])          # plumas sueltas
    m.hornear_luz(sin_piezas=['Piso', 'Nudo'], sin_mats=('Fuego0', 'Fuego1'), **LUZ); m.clip('Quieto', .1, lambda t: {'Piso': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)


# ------------------------------------------------------------------------------ lo que mueve el viento
MASTILES = [(153, 5.9, 'E0'), (206, 5.9, 'E1')]; CUERDAS = [((146, 6.35, 2.72), (124, 6.7, 1.94), 6), ((216, 6.35, 2.54), (238, 6.8, 2.05), 6), ((124, 6.7, 1.9), (98, 7.1, 1.55), 6), ((238, 6.8, 2.0), (264, 7.1, 1.75), 6)]
def cosas(ruta):
    m = Modelo('Moviles', 43); materiales(m)
    for a, r, nm in MASTILES:          # estandartes largos: cuatro paños que cuelgan uno del otro
        p, S, e = marco_(a, r); m.pieza('Mastil' + nm, p); m.tubo([p - Y*.1, p + Y*3.7], [.052, .034], MA[1], n=7); bola(m, p + Y*3.76, .075, CO['oro'], 'Metal', n=8); m.tubo([p + Y*3.40 - S*.42, p + Y*3.40 + S*.42], [.026, .026], MA[0], n=6); [m.gema(p + Y*3.40 + S*.45*s, S*s, .045, .06, CO['oro2'], 'Metal') for s in (1, -1)]
        for s in (1, -1): [m.mechon(p + Y*(3.66 + .02*j) + S*s*.05, uni(S*s*(1 - .22*j) + Y*(.25 + .4*j)), .34 - .06*j, .045, .012, CO['oro'], CO['oro2'], arriba=e, mat='Metal', perfil=((0, .6), (.4, 1), (1, .1))) for j in range(3)]          # alitas
        q = p + Y*3.38 + e*.05; padre = 'Mastil' + nm; H = .46; W = [.36, .37, .375, .38, .38]
        for i in range(4):
            n = f'Pano{nm}{i}'; b = q - Y*H*i; m.pieza(n, b, padre); padre = n; f = lambda x, y, z: b + S*x + Y*y + e*(z + .018*math.sin(x*9))
            for z, cc in ((.0, 1), (-.004, .7)):
                xs = np.linspace(-1, 1, 7); fin = i == 3
                for j in range(6):
                    x0, x1 = xs[j], xs[j + 1]; y1 = lambda x: -H*1.02 - (.20*(1 - abs(x)) if fin else 0); co = CO['oro2'] if j in (0, 5) else CO['rojo']*(1.0 if j % 2 else .93); Q = np.array([f(x0*W[i], 0, z), f(x1*W[i], 0, z), f(x1*W[i + 1], y1(x1), z), f(x0*W[i + 1], y1(x0), z)]); nn = Modelo._normal(Q); d = e if cc == 1 else -e; Q, nn = (Q, nn) if np.dot(nn, d) > 0 else (Q[::-1], -nn); m.cara(Q, uni(nn), co*cc, 'Seda')
            if i == 0: m.tubo([f(-.30, -.16, .012), f(.30, -.16, .012)], [.014, .014], CO['oro'], 'Seda', n=4)
            if i == 1:          # un águila de alas abiertas
                c = b - Y*.16 + e*.024; [m.mechon(c + S*s*.03, uni(S*s*math.cos(u) + Y*math.sin(u)), L, .038, .010, CO['oro'], CO['crema'], arriba=e, perfil=((0, .6), (.5, 1), (1, .1))) for s in (1, -1) for u, L in ((.75, .27), (.40, .28), (.05, .25), (-.35, .19))]; m.mechon(c + Y*.10, -Y, .30, .052, .014, CO['oro'], CO['oro2'], arriba=e, perfil=((0, .5), (.4, 1), (1, .4))); m.gema(c + Y*.13, e, .042, .02, CO['oro'], n=7); m.mechon(c + Y*.13 + S*.03, uni(S - Y*.4), .06, .018, .01, CO['crema'], CO['crema'], arriba=e)
            if i == 2: nudo_en(m, b - Y*.24 + e*.022, S, Y, e, .15, .013, CO['oro'], 'trebol')
            if i == 3: [m.mechon(f(x*W[4], y, .004), uni(-Y), .13, .012, .008, CO['oro'], CO['oro2'], arriba=e, perfil=((0, .8), (1, .5))) for x in np.linspace(-.92, .92, 9) for y in [-H*1.02 - .20*(1 - abs(x))]]
    cols = [CO['rojo'], CO['crema'], CO['teal'], CO['oro'], CO['azul'], CO['uva']]
    for c, (a, b, n) in enumerate(CUERDAS):          # banderines entre piedra y piedra
        A, B = pol(g_(a[0]), a[1] - .2, a[2]), pol(g_(b[0]), b[1] - .2, b[2]); f = lambda u: A*(1 - u) + B*u - Y*.42*4*u*(1 - u)*.5; m.pieza(f'Cuerda{c}', A); m.tubo([f(u) for u in np.linspace(0, 1, 15)], [.010]*15, MA[2], n=4); t = uni((B - A)*V(1, 0, 1))
        for k in range(n):
            u = (k + .7)/(n + .4); p = f(u); m.pieza(f'Bandera{c}{k}', p); e = np.cross(t, Y)
            for d in (1, -1):
                for P in ([p - t*.12, p + t*.12, p + t*.10 - Y*.22, p - t*.10 - Y*.22], [p - t*.10 - Y*.22, p + t*.10 - Y*.22, p - Y*.36]): Q = np.array(P); nn = Modelo._normal(Q); Q, nn = (Q, nn) if np.dot(nn, e*d) > 0 else (Q[::-1], -nn); m.cara(Q, uni(nn), cols[(k + 2*c) % 6]*(1 if d > 0 else .85), 'Seda')
    for i, p in enumerate(BRASEROS):
        m.pieza(f'Fuego{i}', p + Y*.62)
        for k in range(9): a = 2.4*k; r = .03 + .10*(k % 3 > 0); q = p + V(math.sin(a)*r, .60, math.cos(a)*r); L = (.46, .32, .25)[k % 3]; m.mechon(q, uni(V(-math.sin(a)*.12, 1, -math.cos(a)*.12)), L, .055, .05, V(1, 1, 1), V(1, 1, 1), arriba=X, dobla=V(math.cos(a), 0, math.sin(a))*.18, mat=('Fuego0', 'Fuego1', 'Fuego1')[k % 3], perfil=((0, .5), (.3, 1), (1, 0)), jit=0, jit_p=0)
    m.hornear_luz(sin_mats=('Fuego0', 'Fuego1'), **LUZ); m.clip('Quieto', .1, lambda t: {'MastilE0': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)

def camino(ruta):
    """La cresta del cerro (de z = -13 a 13), para las marchas: un sendero de lajas entre dos precipicios, con montones de piedras, estacas y banderines."""
    m = Modelo('Camino', 47); materiales(m); az = m.az; L = 14.0; an = lambda z: 2.5 + .35*math.sin(z*.8) + .2*math.sin(z*2.1 + 1); m.pieza('Piso', (0, 0, 0)); m.cara(np.array([V(x, -.05, z) for x, z in ((-3.4, L + 5), (3.4, L + 5), (3.4, -L - 5), (-3.4, -L - 5))]), Y, JU, 'Pelo'); to = _tono(az)
    lajas(m, lambda c: abs(c[0]) < an(c[1]) + .25 and abs(c[1]) < L + 5, .60, az, tono=lambda c: mz(to((c[0]*.5, c[1] % 7)), NI[int(az.random()*1.99)], lim_((abs(c[0]) - 1.35)*.75, 0, .9)))
    m.pieza('Barranco', (0, 0, 0)); zs = np.linspace(-L - 6, L + 6, 50)
    for s in (1, -1):
        R = [[V(s*(an(z) + f + (.25*math.sin(z*2.3 + i*2) if i else 0)), y, z) for z in zs] for i, (f, y) in enumerate(((.15, -.06), (.40, -.35), (.55, -1.4), (1.1, -2.6), (1.5, -5.0)))]
        for i in range(4):
            for k in range(len(zs) - 1): Q = np.array([R[i][k], R[i + 1][k], R[i + 1][k + 1], R[i][k + 1]]); nn = Modelo._normal(Q); Q, nn = (Q, nn) if nn[0]*s + nn[1]*.3 > 0 else (Q[::-1], -nn); nn = uni(nn); m.cara(Q, nn, mz(RO[3]*.8, NI[0], lim_(nn[1]*1.6 - .25))*az.uniform(.94, 1.04), 'Pelo')
    m.pieza('Cosas', (0, 0, 0))
    for k in range(13):          # del lado de allá (x menos): estacas con cascos, piedras, lanzas; del de acá, solo cosas bajas
        z = -L - 3 + 2.75*k; x = -2.05 - .25*math.sin(k*2.0); p = V(x, 0, z); q = k % 5
        if q == 0: casco_(m, p, V(1, 0, .5), 'gato' if k % 2 else 'perro', (CO['acero'], CO['oro2'], CO['rojo'])[k % 3])
        elif q == 1: f = piedra(m, p, V(0, 0, -1), X, .40, 1.5 + .3*math.sin(k), inclina=.08, sem=k); nudo_en(m, f(0, .60), V(0, 0, -1), Y, X, .19, .024, CO['oro2'], ('trebol', 'ocho', 'lazo')[k % 3])
        elif q == 2: lanza_(m, p - Y*.1, p + V(-.15, 1.8, .15), cinta=CO['rojo']); escudo_(m, p + V(.12, .28, .25), uni(V(1, .4, 0)), .30, CO['azul'], CO['crema'], 'cuartos')
        elif q == 3: pino(m, p + V(-.25, 0, 0), 1.5, .3, k)
        else: [m.gema(p + Y*(.10 + .17*j), Y, .26 - .045*j, .10, RO[(j + k) % 5], n=8, h2=.09, jit=.07) for j in range(5)]          # montón de piedras del que pasa
        monton(m, p + V(-.35, 0, .8), .45, .20, 6, sem=k); monton(m, V(2.15 + .2*math.sin(k), 0, z + 1.1), .36, .10, 5, sem=k + 30)
    for k in range(50): z = az.uniform(-L - 4, L + 4); x = az.choice([-1, 1])*az.uniform(1.0, 2.3); m.gema(V(x, 0, z), uni(V(az.uniform(-.2, .2), 1, 0)), az.uniform(.03, .10), az.uniform(.03, .08), RO[k % 5], n=6, h2=.02, jit=.08)
    m.hornear_luz(sin_piezas=['Piso'], **LUZ); m.clip('Quieto', .1, lambda t: {'Piso': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)


# ------------------------------------------------------------------------------ el cielo, pintado: triángulos que brillan solos
SOL = (152.0, 9.5, 4.6); LUNA = (124.0, 9.6, 2.5)          # azimut, altura y radio, en grados
def _dir(a, e, r=60.0): a, e = math.radians(a), math.radians(e); return V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e))*r
def lin(h, k=1.0): c = rgb(h)*k; return np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)
ALBA = [(-30, '#8a8fc0'), (-4, '#d8c8dc'), (0, '#fff2e0'), (4, '#ffe9d4'), (8, '#f8d6d4'), (12.5, '#d4c2e0'), (19, '#a0aee0'), (32, '#6890d8'), (90, '#4064b0')]
NOCHE_ = [(-30, '#0e1230'), (-4, '#1c2150'), (0, '#343a78'), (5, '#262d66'), (12, '#1a2154'), (24, '#121844'), (90, '#0a0e2c')]
def cielo(q=0.0):
    """(T, C, E, M) para el estudio."""
    az = np.random.default_rng(9); T, Em = [], []; no = lim_(q); w = (1 - no)**2.4; f = lambda K, e: np.array([np.interp(e, [k[0] for k in K], np.array([lin(k[1]) for k in K])[:, i]) for i in range(3)]); grad = lambda e: f(ALBA, e)*w + f(NOCHE_, e)*(1 - w)*1.15
    def al(c, luz=.62): c = np.asarray(c); return c*w + float(np.mean(c))*np.array([.26, .32, .84])*luz*(1 - w)
    def cara(P, c):
        for i in range(1, len(P) - 1): T.append([P[0], P[i], P[i + 1]]); Em.append(c)
    dif = lambda a, b: (a - b + 180) % 360 - 180
    el = [-30, -14, -8, -4, -1.5, 0, 1.5, 3, 5, 7, 9, 11.5, 14, 18, 23, 32, 48, 80]
    for i in range(len(el) - 1):
        for j in range(72): a0, a1 = 5*j, 5*j + 5; m_ = (el[i] + el[i + 1])/2; g = math.exp(-(dif(a0 + 2.5, SOL[0])/34)**2 - ((m_ - SOL[1])/11)**2); gl = math.exp(-(dif(a0 + 2.5, LUNA[0])/16)**2 - ((m_ - LUNA[1])/9)**2); cara([_dir(a0, el[i]), _dir(a1, el[i]), _dir(a1, el[i + 1]), _dir(a0, el[i + 1])], grad(m_)*az.uniform(.975, 1.03) + lin('#ffd890')*.13*g*w + lin('#9ad8ff')*.07*gl*(1 - w))
    for _ in range(420):          # estrellas: de noche todas; al amanecer quedan pocas y altas
        a, e = az.uniform(0, 360), 3 + 44*az.random()**1.3; s = az.uniform(.05, .12)*(1 + 1.6*(az.random() < .08)); br = az.uniform(.35, 1.0)*(.85*max(0, no - .15)/.85 + .14*w*lim_((e - 24)/12)); c = lin(('#fff4d8', '#dfe4ff', '#cdeaff')[int(az.random()*2.99)])*br + grad(e)*(1 - br)
        if br < .03 or math.hypot(dif(a, LUNA[0]), e - LUNA[1]) < LUNA[2] + 1.0: continue
        for q_ in (0, 90): cara([_dir(a + s*math.cos(math.radians(q_ + u))*l, e + s*math.sin(math.radians(q_ + u))*l, 58) for u, l in ((0, 1), (90, .20), (180, 1), (270, .20))], c)
    if no > .30:          # la aurora: cortinas que ondulan, del verde al violeta
        b = lim_((no - .30)/.45)
        for a0, a1, e0, h, k in ((84, 236, 4.2, 14, 0), (150, 268, 14, 12, 1), (50, 160, 13, 12, 2), (250, 420, 6, 14, 3)):
            n = 96
            for i in range(n):
                u0, u1 = i/n, (i + 1)/n; y = lambda u: e0 + 2.4*math.sin(u*7.5 + k*1.7) + 1.1*math.sin(u*17 + k); am = (a0 + a1)/2; v = math.sin(math.pi*(u0 + u1)/2)**.6*(.55 + .45*math.sin(u0*46 + k*2))*(.70 + .30*math.sin(u0*19)); HH = lambda u: h*(.62 + .38*math.sin(u*31 + k))
                for z0, z1, c, o in ((0, .07, '#9affd0', .50), (.07, .18, '#48ecb8', .44), (.18, .32, '#34d8bc', .33), (.32, .50, '#2ab4c8', .23), (.50, .72, '#5a80e0', .15), (.72, 1.0, '#7a58e8', .08)): A, B = a0 + (a1 - a0)*u0, a0 + (a1 - a0)*u1; ym = y(u0) + HH(u0)*(z0 + z1)/2; o*max(0, v)*b > .015 and cara([_dir(A, y(u0) + HH(u0)*z0, 57.9 - .1*k), _dir(B, y(u1) + HH(u1)*z0, 57.9 - .1*k), _dir(B, y(u1) + HH(u1)*z1, 57.9 - .1*k), _dir(A, y(u0) + HH(u0)*z1, 57.9 - .1*k)], grad(ym) + lin(c)*o*max(0, v)*b)
    disco_ = lambda A, H, r, d, c, n=34: cara([_dir(A + r*math.cos(TAU*i/n)/math.cos(math.radians(H)), H + r*math.sin(TAU*i/n), d) for i in range(n)], c)
    if no < .55: b = (1 - no/.55); [disco_(SOL[0], SOL[1] - 13*no, SOL[2]*k, 57.4 - .1*i, grad(SOL[1])*(1 - q_*b) + lin('#fff0b8')*q_*b) for i, (k, q_) in enumerate(((1.9, .12), (1.4, .26), (1.0, .95)))]
    if no > .3: b = lim_((no - .3)/.4); [disco_(LUNA[0], LUNA[1], LUNA[2]*k, 57.0 - .1*i, grad(LUNA[1])*(1 - q_*b) + lin(h)*q_*b) for i, (k, q_, h) in enumerate(((1.7, .07, '#cfe6ff'), (1.35, .14, '#cfe6ff'), (1.0, .90, '#eef4ff')))]; [disco_(LUNA[0] + x, LUNA[1] + y, r, 56.7, lin('#b8c4e8')*.88*b + grad(LUNA[1])*(1 - b), 12) for x, y, r in ((-.9, .7, .6), (.8, -.9, .8), (1.0, 1.1, .4), (-.4, -1.3, .35))]
    sol = lambda a: math.exp(-(dif(a, SOL[0])/52)**2)
    def pico(a, w_, h, d, hue, base=-1.0, sem=0):          # cerro facetado, con nieve en la punta y un lado al sol
        r = np.random.default_rng(sem + 77); L = [(-1, 0), (-.62, .34 + r.uniform(-.05, .08)), (-.30, .66 + r.uniform(-.06, .08)), (0, 1), (.26, .70 + r.uniform(-.06, .06)), (.58, .36 + r.uniform(-.06, .06)), (1, 0)]; lado_ = 1 if dif(SOL[0], a) > 0 else -1; q_ = lambda x, y: _dir(a + x*w_, base + y*h, d); co = lin(hue)
        for (x0, y0), (x1, y1) in zip(L[:-1], L[1:]): luz = (x0 + x1)*lado_ > 0; m0, m1 = (x0*.28 + r.uniform(-.05, .05), y0*.34), (x1*.28 + r.uniform(-.05, .05), y1*.34); c = co*(1.24 if luz else .86) + lin('#ffc890')*.20*luz*sol(a); cara([q_(x0, 0), q_(x1, 0), q_(x1, y1), q_(x0, y0)] if y0 + y1 > 0 else [q_(x0, 0), q_(x1, 0), q_(x1, y1)], al(c))
        ni = [(-.34, .60), (-.20, .52), (-.10, .62), (.02, .50), (.12, .60), (.24, .53), (.30, .62)]; cr = [(-.30, .66), (0, 1), (.26, .70)]; ce = (0, .74)
        borde_ = [(x, min(y, float(np.interp(x, [p[0] for p in L], [p[1] for p in L])))) for x, y in ni]; arr = [(x, float(np.interp(x, [p[0] for p in L], [p[1] for p in L]))) for x, _ in ni[:3]] + [(0, 1)] + [(x, float(np.interp(x, [p[0] for p in L], [p[1] for p in L]))) for x, _ in ni[4:]]
        for i in range(6): luz = (borde_[i][0] + borde_[i + 1][0])*lado_ > 0; c = lin('#fff0e0' if luz else '#b8bce0')*(.92 if luz else .80); cara([_dir(a + p[0]*w_, base + p[1]*h, d - .15) for p in (borde_[i], borde_[i + 1], arr[i + 1], arr[i])], al(c, .75))
    def mar(e, d, h, w_, c0, c1, sem):          # una fila del mar de nubes: cada nube es un montón de globos; claros arriba, y abajo del color de la fila que sigue
        r = np.random.default_rng(sem + 300); a = 0.0
        while a < 360:
            W = w_*r.uniform(.8, 1.3); H = h*r.uniform(.8, 1.2); s = sol(a + W/2); c = lin(c0)*(.84 + .22*s) + lin('#ffcf98')*.13*s; b_ = lin(c1)*(.90 + .14*s); L = [(.12, .42, .20), (.32, .80, .24), (.56, 1.0, .27), (.78, .66, .23), (.92, .36, .17)]; L = L if r.random() < .5 else [(1 - x, y, q) for x, y, q in L]
            for x, y, q in L:
                R_ = q*W*.62; cx, cy = a + W*x, e + H*y - R_*.55; n = 12; P = [(cx + R_*1.08*math.cos(k_)/math.cos(math.radians(e)), cy + R_*.62*math.sin(k_)) for k_ in np.linspace(0, math.pi, n)]
                for k in range(n - 1): f = .5 + .5*math.sin(math.pi*(k + .5)/(n - 1)); p, p2 = P[k], P[k + 1]; m1, m2 = (cx + (p[0] - cx)*.72, cy + (p[1] - cy)*.50), (cx + (p2[0] - cx)*.72, cy + (p2[1] - cy)*.50); cara([_dir(*m1, d), _dir(*m2, d), _dir(*p2, d), _dir(*p, d)], al(mz(b_, c, .55 + .45*f), .60)); cara([_dir(cx, cy, d - .02), _dir(*m2, d - .02), _dir(*m1, d - .02)], al(mz(b_, c, .52), .56))
                cara([_dir(cx - R_*1.08, e - h*1.5, d + .02), _dir(cx + R_*1.08, e - h*1.5, d + .02), _dir(cx + R_*1.08, cy, d + .02), _dir(cx - R_*1.08, cy, d + .02)], al(mz(b_, c, .30), .54))
            a += W*.78
        for k in range(36): cara([_dir(10*k, e - h*2.2, d + .05), _dir(10*k + 10, e - h*2.2, d + .05), _dir(10*k + 10, e + h*.12, d + .05), _dir(10*k, e + h*.12, d + .05)], al(lin(c1), .54))
    for i, (a, w_, h, hue) in enumerate(((128, 9, 9.0, '#a99cc8'), (172, 11, 11.5, '#a598c6'), (228, 12, 10.0, '#948fc4'), (262, 10, 8.0, '#8c8ac2'), (96, 10, 8.5, '#a398c6'), (300, 12, 9, '#8a88c0'), (338, 11, 8, '#8a88c0'), (20, 13, 9.5, '#8f8cc2'), (58, 11, 8, '#988fc4'))): pico(a, w_, h, 55 - .1*i, hue, sem=i)
    mar(-.4, 53, 2.2, 15, '#fff0e0', '#dcc4d8', 1)
    for i, (a, w_, h, hue) in enumerate(((112, 6.5, 8.0, '#8f84b8'), (141, 5.0, 6.6, '#9486b8'), (190, 6.0, 9.6, '#8a7fb6'), (212, 5.0, 7.0, '#8078b2'), (246, 7.0, 9.0, '#7a76b2'), (78, 6, 7.5, '#8a80b4'), (318, 7, 8.5, '#7674b0'), (2, 6, 7, '#7a76b2'), (40, 6, 8.5, '#807ab2'), (284, 6, 7.4, '#7674b0'))): pico(a, w_, h, 51.5 - .1*i, hue, base=-1.6, sem=i + 20)
    for i, (e, d, h, w_, c0, c1) in enumerate(((-2.4, 49, 2.8, 20, '#fff2e6', '#d4bed8'), (-5.4, 46, 3.6, 27, '#f8e6e4', '#c0b0d6'), (-10, 43, 5.0, 36, '#ecdce6', '#aca4d0'), (-17, 40, 7.5, 48, '#dcd2e6', '#9a98cc'))): mar(e, d, h, w_, c0, c1, i + 5)
    for k, (a, e) in enumerate(((133, 14.5), (137, 16.0), (129, 17.2))): [cara([_dir(a, e, 47), _dir(a + s*.7, e + .42, 47), _dir(a + s*1.5, e + .10, 47), _dir(a + s*.7, e + .18, 47)], al(lin('#5a4a70'))) for s in (1, -1)]          # tres aves lejos
    T, Em = np.array(T), np.array(Em); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m_ = (n*T.mean(1)).sum(1) > 0; T[m_] = T[m_][:, ::-1]          # todas de cara al centro
    return T, np.zeros((len(T), 3)), Em, np.zeros(len(T))
if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else '/tmp/valkiria_video'; os.makedirs(d, exist_ok=True); L = sys.argv[2:] or ['cumbre', 'cosas', 'camino']; [print(n, globals()[n](f'{d}/{n}.glb')) for n in L]
