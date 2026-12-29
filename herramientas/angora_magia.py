"""Lo que hace cada clase del Angora cuando pelea: luz, fuego, hielo, rayo, hojas. Todo sale de él: de las manos, del arma o de lo que lleva puesto."""
import math, random
import numpy as np
from prismas import *
from angora_pelo import cinta, spl, PLUMA, LLAMA
import angora_ropa as R
from raton_ladron import aro, estrella, bola
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); B1_ = V(1, 1, 1)


def flama(m, p, d, L, w, dobla=V(0, 0, 0), capas=3, frente=Z, aplana=.55):
    """Una lengua de fuego: tres capas, una dentro de otra, con la punta que se dobla."""
    p, d = np.asarray(p, float), uni(d); s = uni(cruz(frente, d)); P = spl([p, p + d*L*.38 - s*L*.05, p + d*L*.72 + s*L*.07 + dobla*L*.35, p + d*L + dobla*L], 9)
    for k, mt, ad in ((1.0, 'LlamaN', 0), (.70, 'LlamaA', .30), (.40, 'LlamaB', .55))[:capas]:
        S_ = []
        for u, f in ((0, .30), (.14, .84), (.30, 1.0), (.48, .86), (.66, .56), (.84, .24), (1, .01)):
            i = u*k*9; a = int(min(8, i)); c = mz(P[a], P[a + 1], i - a) + frente*w*ad; t = uni(P[a + 1] - P[a]); e = uni(frente - t*np.dot(frente, t)); g = cruz(t, e); S_.append(np.array([c + g*w*f*k, c + e*w*f*k*aplana, c - g*w*f*k, c - e*w*f*k*aplana]))
        m.loft(S_, B1_, mt, (False, False), 0, 0)
def cristal(m, p, d, h, r, giro_=0.0, mats=('HieloC', 'Hielo', 'LuzB', 'Hielo')):
    """Una punta de hielo de seis caras, cada cara con su brillo."""
    d = uni(d); S, N = marco(d, Z if abs(d[2]) < .9 else Y); an = [2*math.pi*(i + .5)/6 + giro_ for i in range(6)]; F = [[np.asarray(p, float) + d*h*u + (S*math.cos(t) + N*math.sin(t))*r*f for t in an] for u, f in ((0, .05), (.16, .80), (.62, 1.0), (1, .02))]; c = np.asarray(p, float) + d*h*.5
    for i in range(3):
        for j in range(6): j2 = (j + 1) % 6; Q = np.array([F[i][j], F[i][j2], F[i + 1][j2], F[i + 1][j]]); n = uni(np.cross(Q[2] - Q[0], Q[3] - Q[1])); Q, n = (Q, n) if np.dot(n, Q.mean(0) - c) > 0 else (Q[::-1], -n); m.cara(Q, n, B1_, mats[(j + i) % len(mats)])
def copo(m, c, n, r, mat='LuzB', giro_=0.0):
    n = uni(n); S, N = marco(n, Y if abs(n[1]) < .9 else X); c = np.asarray(c, float)
    for i in range(6):
        t = math.pi*i/3 + giro_; d = S*math.cos(t) + N*math.sin(t); s = cruz(n, d); m.tubo([c + d*r*.06, c + d*r], [r*.050, r*.040], B1_, mat, n=4, jit=0)
        for e in (1, -1): m.tubo([c + d*r*.52, c + d*r*.76 + s*e*r*.26], [r*.040, r*.026], B1_, mat, n=4, jit=0)
def rayo(m, a, b, az, r=.012, salto=.16, ramas=3, mat='Chispa', frente=Z):
    """Un rayo de a hasta b: el camino se quiebra a medio trecho, y cada pedazo otra vez."""
    P = [np.asarray(a, float), np.asarray(b, float)]
    for n in range(4):
        Q = [P[0]]
        for x, y in zip(P[:-1], P[1:]): d = y - x; L = np.linalg.norm(d); s = uni(cruz(uni(d), frente)); Q += [(x + y)/2 + (s*az.uniform(-1, 1) + frente*az.uniform(-.4, .4))*L*salto, y]
        P = Q; salto *= 1.05
    K = len(P) - 1; m.tubo(P, [r*(.55 + .75*math.sin(math.pi*min(1, .12 + i/K*.88))) for i in range(K + 1)], B1_, mat, n=4, jit=0); m.tubo([p + frente*r*.9 for p in P], [r*.42]*(K + 1), B1_, 'EstrellaC', n=4, jit=0)
    for _ in range(ramas): i = az.randrange(2, K - 3); d = uni(P[i + 2] - P[i]); s = uni(cruz(d, frente))*az.choice((-1, 1)); L = az.uniform(.12, .30); q = P[i]; W_ = [q]; [W_.append(W_[-1] + (uni(d + s*az.uniform(.4, 1.6)))*L/4) for _ in range(4)]; m.tubo(W_, [r*.55, r*.5, r*.42, r*.30, .001], B1_, mat, n=4, jit=0)
def pluma_oro(m, c, d, n, L=.22, w=.034, luz=False, dobla=.22):
    """Una pluma dorada en el aire."""
    d = uni(d); n = uni(n - d*np.dot(n, d)); s = cruz(n, d); c = np.asarray(c, float); P = spl([c - d*L*.5, c - d*L*.12 + n*L*dobla*.35, c + d*L*.24 + n*L*dobla*.30 + s*L*.04, c + d*L*.5 - n*L*dobla*.10 + s*L*.12], 7)
    if luz: R.pluma(m, P, [n]*8, w, lambda u, x: B1_, B1_, mat='AlaOro', comba=.25, g=.004)
    else: R.pluma(m, P, [n]*8, w, lambda u, x: mz(R.G2, R.G0, min(1, .35 + .8*u)), R.C0, 'Metal', comba=.10, g=.004, muescas=((.42, 1), (.60, -1), (.74, 1)))
def motas(m, n, caja, az, mat='EstrellaC', r=(.006, .016), sin=None):
    for _ in range(n):
        p = V(*(az.uniform(a, b) for a, b in caja))
        if sin and sin(p): continue
        q = az.uniform(*r); m.gema(p, V(az.uniform(-.3, .3), 1, az.uniform(-.3, .3)), q, q*1.6, B1_, mat, n=4, jit=0, jit_p=0)
def sello(m, c, r, mat, dibujo='estrella', k=1.0, g=0.0):
    """Un círculo de magia en el suelo."""
    c = np.asarray(c, float); an = lambda a, q, h=.004: c + V(math.sin(a)*q, h, math.cos(a)*q)
    def banda(q0, q1, n=64, a0=0, a1=2*math.pi):
        for i in range(n): x, y = a0 + (a1 - a0)*i/n, a0 + (a1 - a0)*(i + 1)/n; m.cara([an(x, q0), an(y, q0), an(y, q1), an(x, q1)][::-1], Y, B1_, mat)
    banda(r*.965, r); banda(r*.90, r*.915); banda(r*.60, r*.615)
    def linea_(a, b, w): d = uni(b - a); s = cruz(Y, d)*w; q = np.array([a - s, a + s, b + s, b - s]); nn = np.cross(q[1] - q[0], q[2] - q[0]); m.cara(q if nn[1] > 0 else q[::-1], Y, B1_, mat)
    if dibujo == 'estrella':
        for i in range(8): linea_(an(math.pi*i/4 + g, r*.90), an(math.pi*(i + 3)/4 + g, r*.90), .006*k)
        for i in range(16): a = math.pi*i/8 + g; linea_(an(a, r*.925), an(a, r*.955), .010*k)
    else:
        for i in range(6): linea_(an(math.pi*i/3 + g, r*.90), an(math.pi*(i + 2)/3 + g, r*.90), .006*k)
        for i in range(24): a = math.pi*i/12 + g; linea_(an(a, r*.925), an(a, r*.955), .010*k)

def alas_luz(m, E, k=1.0, abre=0.0, partes=None):
    """Renacer: las dos alitas de pelo de la espalda se encienden y se abren enormes, de pura luz. partes(lado, u): en qué pieza va cada pluma, para poder batirlas."""
    if not partes: m.pieza('AlasLuz', (0, 0, 0))
    T = lambda x, y, z: E.mundo('Pecho', V(x, y, z)); gi = lambda *x: E.giro('Pecho', V(*x)); az = random.Random(3); mt = lambda u, x: 'AlaOro' if abs(x) < .1 else 'AlaLuz2' if u > .62 else 'AlaLuz1' if u < .30 else 'AlaLuz3'
    for sg in (1, -1):
        O = V(sg*.060, 1.270, -.260); hu = spl([(0, 0, .0), (.22, .30, .06), (.52, .60, .13), (.88, .74, .20), (1.10, .64, .24)], 50)
        def pl(u, L, a, w, z, cu=.10, pf=PLUMA):
            if partes: m.en(partes(sg, u))
            b = hu[int(round(max(0, min(1, u))*50))]; a = math.radians(a + abre); d = V(math.sin(a), -math.cos(a), 0); s_ = V(math.cos(a), math.sin(a), 0); q = lambda t: T(*(O + V(sg*(b[0] + d[0]*L*t - s_[0]*cu*L*t*t)*k, (b[1] + d[1]*L*t - s_[1]*cu*L*t*t)*k, -(b[2] + z + .10*L*t*t)*k))); P = spl([q(t) for t in (0, .3, .65, 1)], 11); R.pluma(m, P, [uni(gi(0, 0, 1))]*12, w*k, lambda u_, x: B1_, B1_, mat=mt, comba=.10, g=.006, perfil=pf, xs=(-1, -.62, -.09, .09, .62, 1))
        for i in range(9): u = 1 - i*.045; pl(u, 1.02 - .045*i + (.0 if i else -.10), 128 - 9.5*i, .060, .0 + .008*i, .14)
        for i in range(9): u = .60 - i*.062; pl(u, .70 - .030*i, 46 - 4.6*i, .058, .07 + .006*i, .08)
        for i in range(12): u = 1 - i*.082; pl(u, .42 - .012*i, 112 - 8.6*i, .050, .11 + .004*i, .08)
        for i in range(13): u = 1 - i*.078; pl(u, .225 - .004*i, 100 - 7.6*i, .040, .145 + .003*i, .05)
        for a, b_ in ((0, 28), (27, 50)):
            if partes: m.en(partes(sg, .2 if a == 0 else .9))
            m.tubo([T(*(O + V(sg*b[0]*k, (b[1] + .012)*k, -(b[2] + .13)*k))) for b in hu[a:b_ + 1]], [.020*(1 - .55*i/50) for i in range(a, b_ + 1)], B1_, 'AlaOro', n=6, jit=0)

def mechas_fuego(m, P, az, k=1.0, n=26, sube=.55, frente=Z):
    """Fuego que corre por un camino: las lenguas salen a lo largo y se levantan. Chico al nacer, grande al final."""
    K = len(P) - 1
    for i in range(n):
        u = (i + .5)/n; x = u*K; a = int(min(K - 1, x)); p = mz(P[a], P[a + 1], x - a); d = uni(P[a + 1] - P[a]); w = (.35 + .65*math.sin(math.pi*min(1, .15 + u*.80)))*k; s = uni(cruz(frente, d)); q = p + s*az.uniform(-.045, .045)*w + frente*az.uniform(-.05, .05)*w; flama(m, q, uni(d*(1 - sube) + Y*sube + s*az.uniform(-.35, .35)), az.uniform(.20, .34)*w, az.uniform(.046, .070)*w, dobla=(d*.25 + V(az.uniform(-.2, .2), .1, 0)), frente=frente)
    for i in range(n): u = az.random(); x = u*K; a = int(min(K - 1, x)); p = mz(P[a], P[a + 1], x - a) + V(az.uniform(-.22, .22), az.uniform(-.05, .42), az.uniform(-.12, .12))*k; r = az.uniform(.006, .014); m.gema(p, V(az.uniform(-.5, .5), 1, 0), r, r*1.8, B1_, 'LlamaA' if i % 3 else 'LlamaN', n=4, jit=0)
