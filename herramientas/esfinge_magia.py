"""Los hechizos del Esfinge para el boceto: la Bola de fuego de él, la Lanza de hielo de ella y la Chispa que comparten. Todo nace de la mano o del bastón."""
import math, random
import numpy as np
import esfinge as G
from prismas import *
from raton_ladron import bola, aro
X, Y, Z, S = G.X, G.Y, G.Z, G.S
B = V(1, 1, 1)
def lengua(m, p, d, L, w, mt, dobla=V(0, 0, 0), arriba=Z): m.mechon(p, d, L, w, w*.8, B, B, arriba=arriba, dobla=dobla, quilla=1, mat=mt, perfil=((0, .30), (.18, .95), (.40, 1), (.66, .60), (.86, .26), (1, 0)), jit=0, jit_p=0)
def bola_fuego(m, c, r, va, sem=3, chispas=26, sube=1.0):
    """Un corazón blanco, y lenguas que se enrollan y se van hacia atrás: va = hacia dónde vuela."""
    az = random.Random(sem); va = uni(va); s, n = marco(va, Y); bola(m, c, r*.62, B, 'Sol', n=12, eje=va)
    for ca, (n_, r0, L, w, mt) in enumerate(((16, .60, .80, .30, 'Chispa'), (20, .74, 1.15, .27, 'Fuego'), (12, .50, .55, .24, 'Sol'))):
        for i in range(n_):
            t = 2*math.pi*(i + .5*ca)/n_ + az.uniform(-.12, .12); q = az.uniform(-.75, .55); e = s*math.cos(t) + n*math.sin(t); o = uni(e*math.sqrt(1 - q*q) + va*q); tg = np.cross(va, e); lengua(m, c + o*r*r0, uni(o*.50 + tg*.60 - va*.25 + Y*.45*sube), L*r*az.uniform(.8, 1.3), w*r*az.uniform(.8, 1.1), mt, -va*.35 - tg*.25 + Y*.85*sube, o)
    for _ in range(chispas): o = V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1)); m.gema(c + uni(o)*r*az.uniform(1.1, 2.3) - va*r*az.uniform(.2, 2.2) + Y*r*az.uniform(0, .9), Y, r*az.uniform(.03, .075), r*az.uniform(.05, .11), B, az.choice(('Chispa', 'Sol', 'Fuego')), n=4)
def cristal(m, c, d, L, w, n=6, claro=.5, sem=1):
    """Un cristal de seis caras, cada una con su tono; no brilla parejo, así se lee como hielo."""
    az = random.Random(sem); d = uni(d); s, k = marco(d, Y if abs(d[1]) < .9 else X); q = lambda t, f, g=0: np.array([c + d*L*t + (s*math.cos(a) + k*math.sin(a))*w*f for a in (2*math.pi*(j + g)/n for j in range(n))]); T_ = [az.random() for _ in range(n)]; a, b, e = rgb('#2f7fd6'), rgb('#9fe2ff'), rgb('#f4fdff')
    m.loft([q(-.50, .02), q(-.36, .62), q(-.05, 1.0), q(.18, .90), q(.50, .012)], lambda u, j, cc, nn: mz(mz(a, b, T_[j % n]), e, .55*(u > .7) + claro*max(0, nn[1])*.6), 'Escarcha', jit=.03, jit_p=.0)
    for j in range(0, n, 2): P = [q(t, f*1.01)[j] for t, f in ((-.36, .62), (-.05, 1.0), (.18, .90), (.49, .03))]; m.tubo(P, [w*.045]*4, B, 'HieloLuz', n=4, jit=0)
def copo(m, c, n, r):
    s, u = marco(n, Y)
    for i in range(3):
        a = math.pi*i/3; d = s*math.cos(a) + u*math.sin(a); m.tubo([c - d*r, c + d*r], [r*.07]*2, B, 'HieloLuz', n=4, jit=0)
        for e in (1, -1):
            for g in (.55, -.55): b = d*e; o = uni(b*math.cos(g*1.6) + np.cross(n, b)*math.sin(g*1.6)); m.tubo([c + b*r*.55, c + b*r*.55 + o*r*.32], [r*.055]*2, B, 'HieloLuz', n=4, jit=0)
def lanza_hielo(m, c, d, L=.95, sem=2):
    """La lanza grande y, alrededor, las esquirlas que la siguen y el viento que la apunta."""
    az = random.Random(sem); d = uni(d); s, n = marco(d, Y); cristal(m, c, d, L, .105, sem=1)
    for i in range(5): t = 2*math.pi*i/5 + .3; o = s*math.cos(t) + n*math.sin(t); cristal(m, c - d*L*.26 + o*.060, uni(d*.80 - o*-.62), L*.34, .045, sem=5 + i)
    for i in range(7): t = 2*math.pi*i/7 + .6; o = s*math.cos(t) + n*math.sin(t); R = az.uniform(.26, .40); cristal(m, c + o*R + d*az.uniform(-.25, .20), uni(d + o*.10), az.uniform(.18, .30), az.uniform(.026, .038), sem=20 + i)
    for i in range(11): o = V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1)); copo(m, c + uni(o)*az.uniform(.32, .72), uni(V(az.uniform(-.4, .4), az.uniform(-.4, .4), 1)), az.uniform(.022, .050))
    for i in range(2):
        t0 = math.pi*i; P = [c + d*(-.42 + .85*u)*L + (s*math.cos(t0 + u*7.5) + n*math.sin(t0 + u*7.5))*(.24 - .14*u) for u in np.linspace(0, 1, 34)]; m.tubo(P, [.0085*math.sin(math.pi*min(1, .03 + .96*u)) for u in np.linspace(0, 1, 34)], B, 'Hielo', n=4, jit=0)
def rayo(m, a, b, w=.016, sem=1, ramas=4, aspero=.16, mt='RayoLuz', mr='Rayo'):
    """Quiebres de verdad: el camino se parte por la mitad una y otra vez. Tronco blanco y ramas amarillas."""
    az = random.Random(sem); a, b = np.asarray(a, float), np.asarray(b, float)
    def parte(p, q, k, h):
        if k == 0: return [p]
        L = np.linalg.norm(q - p); s, n = marco(uni(q - p), Y if abs(uni(q - p)[1]) < .9 else X); m_ = (p + q)/2 + (s*az.uniform(-1, 1) + n*az.uniform(-1, 1))*L*h; return parte(p, m_, k - 1, h*1.12) + parte(m_, q, k - 1, h*1.12)
    P = parte(a, b, 4, aspero) + [b]; r = [w*(1 - .55*i/(len(P) - 1)) for i in range(len(P))]; m.tubo(P, r, B, mt, n=4, jit=0); m.tubo(P, [x*1.9 for x in r], B, mr, n=4, jit=0) if False else None
    for _ in range(ramas): i = az.randrange(2, len(P) - 3); d = uni(P[i + 1] - P[i]); o = uni(d + V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))*.9); L = np.linalg.norm(b - a)*az.uniform(.12, .28); Q = parte(P[i], P[i] + o*L, 3, .20) + [P[i] + o*L]; m.tubo(Q, [w*.55*(1 - .8*j/(len(Q) - 1)) for j in range(len(Q))], B, mr, n=4, jit=0)
def circulo(m, c, n, r, mt='Escrito', giro=0.0, signos=True, arriba=Y):
    """Círculo mágico: dos aros, el ojo al medio y los signos de sus magias alrededor."""
    import esfinge_ropa as R
    n = uni(n); s, u = marco(n, arriba); P = lambda a, k: c + (s*math.cos(a) + u*math.sin(a))*r*k
    def anillo(k, w, N=64): m.loft([np.array([P(a, k - w), P(a, k - w) + n*r*.012, P(a, k + w) + n*r*.012, P(a, k + w)]) for a in (2*math.pi*i/N for i in range(N + 1))], B, mt, (False, False), jit=0, jit_p=0)
    for k, w in ((1.0, .011), (.94, .005), (.70, .008), (.40, .006)): anillo(k, w)
    def raya(a, b, w): d = uni(b - a); o = np.cross(n, d)*w*r; m.loft([np.array([a - o, a - o + n*r*.012, a + o + n*r*.012, a + o]), np.array([b - o, b - o + n*r*.012, b + o + n*r*.012, b + o])], B, mt, jit=0, jit_p=0)
    for j in range(2):
        for i in range(3): a = giro + math.pi/2 + 2*math.pi*(i + .5*j)/3; raya(P(a, .70), P(a + 2*math.pi/3, .70), .006)
    for i in range(48): a = giro + 2*math.pi*i/48; raya(P(a, .94), P(a, .975 if i % 4 else 1.0), .004)
    def figura(pts, cen, k, gi):
        from placas import region, _triangulos, _partes
        for q in _partes(region(np.asarray(pts)[:, :2])):
            v, t = _triangulos(q)
            for tr in t:
                X_ = []
                for x, y in v[list(tr)]: X_.append(cen + (s*(x*math.cos(gi) - y*math.sin(gi)) + u*(x*math.sin(gi) + y*math.cos(gi)))*k*r + n*r*.012)
                X_ = np.array(X_); w = np.cross(X_[1] - X_[0], X_[2] - X_[0]); X_ = X_ if np.dot(w, n) > 0 else X_[::-1]; m.cara(X_, n, B, mt)
    if signos:
        for i in range(6): a = giro + math.pi/2 + 2*math.pi*i/6 + math.pi/6; [figura(p, P(a, .82), .085, a - math.pi/2) for p in ([R.LLAMA], R.COPO, [R.RAYO])[i % 3]]
        figura(R.OJO_A, c, .30, giro)
        for i in range(12): a = giro + 2*math.pi*i/12; raya(P(a, .43), P(a, .50 if i % 3 else .60), .008)

def materiales(m): m.material('Escarcha', (.62, .62, .62), emis=(.015, .06, .11), fuerza=1.0, rug=.15)
def efecto(m, E, cual):
    materiales(m); m.pieza('Magia', (0, 0, 0)); MD = E.mundo('Manos' if 'Manos' in E.pos else 'ManoD', E.P['ManoD']); d, n, s = (E.W['ManoD'] @ q for q in G.EJES_MANO['D']); f = S['foco']; az = random.Random(5)
    if cual == 'fuego':
        va = uni(V(.30, .06, 1)); c = MD + d*.115 + n*.330; circulo(m, MD + d*.11 + n*.115, n, .27, giro=.3, arriba=Z); bola_fuego(m, c, .170, va)
        for i in range(3):                                                                                              # hilos de fuego que suben girando desde la palma
            P = [MD + d*.11 + n*(.10 + .62*u) + (d*math.cos(i*2.1 + u*7) + s*math.sin(i*2.1 + u*7))*(.23 - .10*u) for u in np.linspace(0, 1, 26)]; m.tubo(P, [.003 + .009*math.sin(math.pi*k/25) for k in range(26)], B, 'Chispa', n=4, jit=0)
    if cual == 'hielo':
        c = MD + d*.16 + V(-.10, .36, .12); circulo(m, MD + d*.24, uni(V(.10, 1, .35)), .30, 'Hielo', giro=.2, arriba=Z); lanza_hielo(m, c + V(.02, .10, .05), V(.52, -.22, .62), .86)
        P = [mz(f, MD + d*.2, u) + V(0, .55*math.sin(math.pi*u), -.38*math.sin(math.pi*u)) for u in np.linspace(.05, .95, 30)]; m.tubo(P, [.004 + .008*math.sin(math.pi*i/29) for i in range(30)], B, 'Hielo', n=4, jit=0)
