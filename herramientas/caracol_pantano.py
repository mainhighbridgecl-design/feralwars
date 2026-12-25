"""El Pantano Pulga a la hora en que se prenden los fuegos fatuos: la isla de barro donde vive el Caracol ermitaño, con agua quieta alrededor, cipreses de raíz gorda,
barba de viejo colgando, totoras, nenúfares, brotes de helecho y los letreros con que pide silencio (y el que le agregó Ratito).

`Pantano()` arma los adornos una sola vez; `tris(st, camaras)` devuelve los que no tapan la acción. `anochecer(giro)` es la luz.
Va más apagado que los personajes a propósito: lo que tiene que brillar es la pelea.
"""
import math, os, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
from estudio import dire, hx, Escena
import piloto_campo as PC
from piloto_campo import _tapa
TAU, X, Y, Z = 2*math.pi, V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
AIRE = np.array(rgb('#9db9a6'))
def lej(c, k=.20): return np.array(rgb(c) if isinstance(c, str) else c)*(1 - k) + AIRE*k
def _suelo(m, n): m.pieza(n, (0, 0, 0))
def ruido1(a, s): return math.sin(a*3 + s) + .55*math.sin(a*5 + 2.1*s) + .35*math.sin(a*9 + 3.7*s)
CENTRO, RX, RZ = (0.0, 1.6), 3.7, 6.3          # la isla
def orilla(a, f=1.0): k = f*(1 + .055*ruido1(a, 1.3)); return CENTRO[0] + math.sin(a)*RX*k, CENTRO[1] + math.cos(a)*RZ*k

def mancha(m, c, R_, y, col, n=16, semi=0, sube=.0):
    g = np.linspace(0, TAU, n, endpoint=False); k = [R_*(1 + .13*math.sin(a*3 + semi) + .08*math.sin(a*7 + 2*semi)) for a in g]; P = [V(c[0] + math.cos(a)*q, y, c[1] + math.sin(a)*q) for a, q in zip(g, k)]
    m.loft([np.array([V(c[0], y + sube*(1 - f), c[1]) + (p - V(c[0], y, c[1]))*f for p in P]) for f in (1.0, .55, .02)], col, tapas=(False, True), jit=.05)
def terreno(m, n):
    """La isla de barro: orilla mojada, charcos que brillan, musgo y piedritas. Casi a ras, para que se lean encima las marcas de los ataques."""
    _suelo(m, n); r = np.random.default_rng(11); b0, b1, b2, b3 = lej('#4b3f30', .10), lej('#3b3329', .08), lej('#655640', .10), lej('#7a6a4c', .10); mu, mu2 = lej('#5f7440', .10), lej('#74894b', .10); N = 60; G = []
    from scipy.spatial import Delaunay
    ru = lambda c: math.sin(c[0]*1.9 + 1.3*math.sin(c[2]*1.1))*.5 + math.sin(c[2]*2.3 + c[0]*.7)*.5
    for f, y in ((1.05, .002), (1.0, .010), (.93, .020)): G.append(np.array([V(orilla(TAU*k/N, f)[0], y, orilla(TAU*k/N, f)[1]) for k in range(N)]))
    m.loft(G, lambda u, k, c, nn: b1 if u < .5 else mz(b0, b1, .5), tapas=(False, False), jit=.05, jit_p=0)
    Q = [orilla(TAU*k/N, .93) for k in range(N)]          # la planicie: triángulos sueltos de barro, cada uno de su tono
    for i in range(-14, 15):
        for j in range(-24, 25):
            x, z = CENTRO[0] + i*.36 + r.uniform(-.13, .13) + .18*(j % 2), CENTRO[1] + j*.33 + r.uniform(-.12, .12); a = math.atan2(x - CENTRO[0], z - CENTRO[1]); ox, oz = orilla(a, .87)
            if math.hypot(x - CENTRO[0], z - CENTRO[1]) < math.hypot(ox - CENTRO[0], oz - CENTRO[1]): Q.append((x, z))
    Q = np.array(Q)
    for t in Delaunay(Q).simplices:
        p = np.array([V(Q[i][0], .020, Q[i][1]) for i in t]); c = p.mean(0); a = math.atan2(c[0] - CENTRO[0], c[2] - CENTRO[1]); ox, oz = orilla(a, .935)
        if math.hypot(c[0] - CENTRO[0], c[2] - CENTRO[1]) > math.hypot(ox - CENTRO[0], oz - CENTRO[1]): continue
        nn = Modelo._normal(p); p = p[::-1] if nn[1] < 0 else p; h = min(1, max(0, .5 + .55*ru(c) + r.uniform(-.16, .16))); m.cara(p, Y, mz(b2, b0, h)*r.uniform(.94, 1.06), 'Pelo')
    for x, z, w in ((-1.55, -1.1, .42), (1.75, -1.6, .34), (-2.05, 4.3, .48), (1.9, 5.7, .40), (-1.3, 6.5, .30), (2.35, 1.9, .26)):          # charcos que copian el cielo
        mancha(m, (x, z), w*1.18, .0222, b1, 18, x*3); mancha(m, (x, z), w, .0236, lej('#5f8f94', .12), 18, x*3); mancha(m, (x - w*.18, z + w*.12), w*.50, .0244, lej('#a9cdbf', .10), 14, x*3 + 1)
    for k in range(34):          # musgo y barro más claro, a parches
        a = r.uniform(0, TAU); f = r.uniform(.30, .90) if k % 3 else r.uniform(.74, .95); x, z = orilla(a, f); mancha(m, (x, z), r.uniform(.14, .46), .0232 + .0004*(k % 5), (mu, b3, mu2, b0)[k % 4], 13, k, .006)
    for k in range(80):          # piedritas y huellas
        a = r.uniform(0, TAU); x, z = orilla(a, math.sqrt(r.uniform(.05, .92))); w = r.uniform(.016, .050); p = V(x, .022, z); m.loft([ovalo(p + Y*h, X, Z, w*f, w*f*.8, n=6, p=2.4, fase=float(k)) for h, f in ((0, 1.0), (w*.45, .80), (w*.75, .35))], (b3, lej('#8d8f86', .12), b1)[k % 3], jit=.08)
def pasto(m, n):
    """Matas de pasto de orilla y brotes de helecho, solo en el borde: el medio queda limpio."""
    _suelo(m, n); r = np.random.default_rng(23); C = [lej(c, .10) for c in ('#5e7a3a', '#48642f', '#7b9446', '#8aa04e')]
    for k in range(64):
        a = TAU*k/64 + r.uniform(-.05, .05); x, z = orilla(a, r.uniform(.88, 1.0)); p = V(x, .012, z)
        for j in range(int(r.integers(5, 9))): g = r.uniform(0, TAU); L = r.uniform(.12, .30); m.mechon(p + V(math.cos(g), 0, math.sin(g))*.03, uni(V(math.cos(g)*.55, 1, math.sin(g)*.55)), L, .015, .006, C[(k + j) % 4], C[(k + j + 2) % 4], arriba=V(math.cos(g), .2, math.sin(g)), dobla=V(math.cos(g), -.55, math.sin(g))*.5)
    for k in range(17):
        a = TAU*k/17 + .1; x, z = orilla(a, r.uniform(.90, .99)); brote(m, V(x, .01, z), r.uniform(.16, .34), r, C)
def brote(m, p, L, r, C):
    """Brote de helecho enrollado, de los que usa Ratito."""
    g = r.uniform(0, TAU); d = V(math.cos(g), 0, math.sin(g)); P = [p + Y*L*u + d*.10*L*math.sin(u*2.5) for u in np.linspace(0, .8, 6)]; t = uni(P[-1] - P[-2]); e = uni(np.cross(t, d)); x = P[-1]; ra = [.013*(1 - .35*u) for u in np.linspace(0, .8, 6)]
    for i in range(13): t = eje_giro(e, .60) @ t; x = x + t*L*.11*(1 - .062*i); P.append(x); ra.append(.0092*(1 - .055*i))
    m.tubo(P, ra, C[int(r.integers(0, 4))], n=5, jit=.05)

def cipres(m, n, r):
    """Ciprés de pantano: base acanalada, copa en pisos y barba de viejo colgando de cada rama."""
    _suelo(m, n); t0, t1, t2 = lej('#6a5a4a', .16), lej('#54473b', .14), lej('#7d6b57', .18); V_ = [lej(c, .16) for c in ('#3f5f45', '#34523f', '#517048', '#64824f')]; ba, bb = lej('#b9c6a4', .10), lej('#95a684', .10); H = 6.4; inc = V(r.uniform(-.12, .12), 0, r.uniform(-.12, .12)); fa = r.uniform(0, TAU); eje_ = lambda y: inc*y + V(.10*math.sin(y*.9 + fa), 0, .10*math.cos(y*.8 + fa)); nb = int(r.integers(6, 8))
    def rad(y, a): k = math.exp(-y*1.25); return (.23*(1 - .085*y) + .34*k*(1 + .62*math.cos(nb*a + fa) + .20*math.cos(2*nb*a + 1)))
    M = 28; S_ = [np.array([eje_(y) + V(math.sin(a), 0, math.cos(a))*rad(y, a) + Y*y for a in (TAU*k/M for k in range(M))]) for y in (0, .12, .30, .55, .85, 1.25, 1.8, 2.6, 3.6, 4.8, 6.0, H)]
    m.loft(S_, lambda u, k, c, nn: (t0, t1, t2, t1)[(k*3 + int(u*20)) % 4], jit=.06)
    for k in range(5): a = TAU*k/5 + fa; d = V(math.sin(a), 0, math.cos(a)); p = d*r.uniform(.80, 1.35); h = r.uniform(.14, .42); m.loft([ovalo(p + Y*y*h, X, Z, .085*f, .085*f, n=7, p=2.2) for y, f in ((0, 1), (.4, .78), (.8, .62), (1, .25))], (t2, t0)[k % 2], jit=.06)          # rodillas: raíces que salen a respirar
    for i in range(9):
        y = 2.35 + .50*i; a = fa + 2.4*i; L = (2.35 - .17*i)*r.uniform(.82, 1.12); d = V(math.sin(a), 0, math.cos(a)); o = eje_(y) + Y*y; P = [o + d*L*u + Y*(.16*L*u - .22*L*u*u) for u in np.linspace(0, 1, 6)]; m.tubo(P, [.085, .070, .055, .042, .030, .014], t1, n=5, jit=.05)
        for j in range(5):
            u = .34 + .66*j/4; c = P[0] + (P[-1] - P[0])*u + Y*(.16*L*u - .22*L*u*u - (P[-1] - P[0])[1]*u) + V(r.uniform(-.16, .16), .08, r.uniform(-.16, .16)); w = r.uniform(.42, .70)*(1 - .25*abs(u - .6)); m.loft([ovalo(c + Y*h, X, Z, w*f, w*f*.86, n=9, p=2.3, fase=r.uniform(0, 1)) for h, f in ((-.06, .55), (.0, 1.0), (.10, .84), (.20, .40))], V_[int(r.integers(0, 4))], jit=.10)
            for q in range(3):
                if r.random() < .82: g = r.uniform(0, TAU); s = c + V(math.cos(g)*w*.7, -.03, math.sin(g)*w*.7); LB = r.uniform(.35, 1.15); m.mechon(s, uni(V(r.uniform(-.08, .08), -1, r.uniform(-.08, .08))), LB, r.uniform(.035, .075), .020, bb, ba, arriba=V(math.cos(g), 0, math.sin(g)), dobla=V(r.uniform(-.06, .06), 0, r.uniform(-.06, .06)), perfil=((0, .7), (.25, 1), (.65, .62), (1, .05)))
def totora(m, n, r):
    """Totoras: hojas largas y las varas con su puro café."""
    _suelo(m, n); C = [lej(c, .12) for c in ('#587a3c', '#46642f', '#77924a')]; ca, ca2, va = lej('#6d4327', .08), lej('#55331f', .08), lej('#8a9a52', .1)
    for k in range(26): g = r.uniform(0, TAU); d = r.uniform(0, .42); p = V(math.cos(g)*d, 0, math.sin(g)*d); h = r.uniform(.7, 1.55); q = r.uniform(0, TAU); m.mechon(p, uni(V(math.cos(q)*.20, 1, math.sin(q)*.20)), h, .024, .008, C[k % 3], C[(k + 1) % 3], arriba=V(math.cos(q), 0, math.sin(q)), dobla=V(math.cos(q), -.35, math.sin(q))*.34, perfil=((0, .7), (.3, 1), (.7, .7), (1, .05)))
    for k in range(6): g = TAU*k/6 + r.uniform(-.4, .4); d = r.uniform(.05, .34); p = V(math.cos(g)*d, 0, math.sin(g)*d); h = r.uniform(1.15, 1.75); t = p + V(r.uniform(-.10, .10), h, r.uniform(-.10, .10)); e = uni(t - p); m.tubo([p, (p + t)/2, t], [.013, .011, .009], va, n=5); m.tubo([t - e*.02, t + e*.01, t + e*.22, t + e*.25], [.018, .036, .034, .016], (ca, ca2)[k % 2], n=8, jit=.05); m.tubo([t + e*.25, t + e*.36], [.007, .003], va, n=4)
def nenufar(m, n, r):
    """Hojas de nenúfar flotando, con su tajo, y una que otra flor."""
    _suelo(m, n); C = [lej(c, .10) for c in ('#4f8050', '#5f9458', '#3f6c48')]; ro, ro2, am = lej('#e79ab4', .05), lej('#f7dfe4', .05), lej('#f2c14a', .04)
    for k in range(7):
        g = r.uniform(0, TAU); d = 1.05*math.sqrt(k/7)*r.uniform(.85, 1.15); c = V(math.cos(g)*d, .012 + .002*k, math.sin(g)*d); w = r.uniform(.16, .34); a0 = r.uniform(0, TAU); A = np.linspace(a0 + .22, a0 + TAU - .22, 16); q = lambda f, y: np.array([c + V(math.cos(a)*w*f, y, math.sin(a)*w*f) for a in A] + [c + V(math.cos(a0)*w*.10*f, y, math.sin(a0)*w*.10*f)]); m.loft([q(1.0, 0), q(1.02, .016), q(.90, .012), q(.05, .006)], lambda u, i, c_, nn, k=k: C[(k + (i % 2)*(u > .4)) % 3], tapas=(False, True), jit=.05)
        if k in (1, 4):
            for f_, (h, L, el) in enumerate(((.02, .115, .45), (.03, .095, .95), (.04, .070, 1.6))): [m.mechon(c + Y*(.012 + h*.4), uni(V(math.cos(b), el, math.sin(b))), L, .032, .008, ro, ro2, arriba=Y, dobla=Y*.25) for b in (TAU*(j + .5*f_)/8 for j in range(8))]
            m.gema(c + Y*.055, Y, .024, .020, am, 'Pelo', n=8)
def tronco(m, n, r):
    """Tronco caído con musgo y repisas de hongos."""
    _suelo(m, n); t0, t1, t2 = lej('#6a5a4a', .12), lej('#54473b', .10), lej('#a98f6c', .12); mu = [lej(c, .10) for c in ('#63803f', '#7b9446')]; L = 1.5
    m.loft([ovalo(V(x, .17 + .02*math.sin(x*3), .05*math.sin(x*2)), Z, Y, .19*f, .18*f, n=11, p=2.3, fase=x) for x, f in ((-L, .86), (-L*.6, 1.0), (0, .96), (L*.6, .90), (L, .78))], lambda u, k, c, nn: (t0, t1)[k % 2], jit=.07); [m.gema(V(s*L*1.003, .17 + .02*math.sin(s*L*3), .05*math.sin(s*L*2)), X*s, .13, .01, t2, 'Pelo', n=11) for s in (1, -1)]
    for k in range(26): x = r.uniform(-L*.95, L*.95); g = r.uniform(-1.0, 1.0); p = V(x, .17 + .175*math.cos(g), .185*math.sin(g)); m.loft([ovalo(p + V(0, h, 0), X, Z, .10*f, .075*f, n=8, p=2.2) for h, f in ((-.01, 1), (.022, .7), (.034, .2))], mu[k % 2], jit=.10)
    for k in range(7): x = -1.1 + .34*k; p = V(x, .15 + .05*(k % 2), .185); m.loft([ovalo(p + Y*h + Z*.02, X, Z, .085*f, .070*f, n=9, p=2) for h, f in ((0, .5), (.014, 1.0), (.040, .72), (.052, .2))], (lej('#d98a4a', .06), lej('#e6b06a', .06))[k % 2], jit=.05)
def farol_piedra(m, n):
    """Farol de barro del ermitaño: cuatro patas, un nicho con fatuo y techito de tejas."""
    _suelo(m, n); b0, b1, b2 = lej('#a58562', .10), lej('#8a6c4d', .10), lej('#6e573f', .10); te, te2 = lej('#2f9a94', .14), lej('#237a78', .14); mu = lej('#74894b', .08); sq = lambda y, r_, n_=8, g=0.0: np.array([V(math.sin(a), 0, math.cos(a))*r_ + Y*y for a in (TAU*(k + .5)/n_ + g for k in range(n_))])
    m.loft([sq(0, .20), sq(.05, .21), sq(.10, .12), sq(.42, .085), (sq(.48, .11)), sq(.52, .19), sq(.57, .20)], lambda u, k, c, nn: (b0, b1, b2)[(k + int(u*7)) % 3], jit=.06); [m.caja(V(math.sin(a), 0, math.cos(a))*.145 + Y*.69, V(math.cos(a), 0, -math.sin(a)), Y, V(math.sin(a), 0, math.cos(a)), (.030, .13, .022), b1, b=.2, jit=.05) for a in (TAU*k/4 + .4 for k in range(4))]; m.gema(Y*.68, Y, .070, .095, np.ones(3), 'Fatuo', n=9)
    m.loft([sq(.82, .16), sq(.84, .30), sq(.93, .20), sq(1.02, .10), sq(1.09, .03)], lambda u, k, c, nn: (te, te2)[k % 2], jit=.05); m.gema(Y*1.13, Y, .035, .045, lej('#c79a3a', .05), 'Pelo', n=7); [m.loft([ovalo(V(math.sin(a)*.17, .57 + h, math.cos(a)*.17), X, Z, .05*f, .05*f, n=7, p=2) for h, f in ((0, 1), (.02, .6))], mu, jit=.08) for a in (.8, 2.9, 4.4)]
def _tabla_letras(m, n, L, tabla_, tinta, ancho, alto, inclina=0.0):
    from caracol_formas import escribe
    _suelo(m, n); pa, pb = lej('#7a5a3c', .10), lej('#63492f', .10); m.tubo([V(0, 0, -.03), V(.015, .5, -.03), V(0, 1.05, -.03)], [.042, .036, .030], pa, n=6, jit=.05); R_ = rz(math.radians(inclina)); f = lambda x, y, z=0.0: V(0, .88, .02) + R_ @ V(x, y, z)
    k = len(L); H = .5*alto*k*1.55 + .05
    for i in range(3): m.caja(f(0, H*(1 - (2*i + 1)/3)), R_ @ X, R_ @ Y, Z, (ancho/2 + .03*math.sin(i*2.3), H/3 - .005, .022), mz(tabla_, pb, .18*(i % 2)), b=.12, jit=.05)
    for i, t in enumerate(L): escribe(m, lambda x, y, i=i: f(x, y + H - alto*1.55*(i + .5) - .02, .028), t, alto, alto*.62, alto*.86, alto*.105, tinta, 'Pelo')
def letrero_silencio(m, n): _tabla_letras(m, n, ('SILENCIO', 'POR FAVOR'), lej('#d8bd8c', .06), lej('#4a2f4e', .04), 1.05, .125, -3)
def letrero_shhh(m, n): _tabla_letras(m, n, ('SHHH...',), lej('#d8bd8c', .06), lej('#4a2f4e', .04), .85, .17, 4)
def letrero_no(m, n): _tabla_letras(m, n, ('NO TOCAR', 'LA CAMPANA'), lej('#d8bd8c', .06), lej('#4a2f4e', .04), 1.12, .118, 2)
def letrero_hola(m, n): _tabla_letras(m, n, ('¡HOLA!',), lej('#f4b9c8', .06), lej('#c2305e', .04), .80, .18, -6)
def tablas(m, n):
    """Pasarela de tablas que entra al agua."""
    _suelo(m, n); C = [lej(c, .10) for c in ('#8a6b4a', '#765a3d', '#9c7c57')]
    for i in range(9): z = .28*i; m.caja(V(.02*math.sin(i*2), .11 + .006*math.sin(i*3), z), uni(V(1, 0, .05*math.sin(i*1.7))), Y, Z, (.52 + .03*math.sin(i*4), .022, .118), C[i % 3], b=.12, jit=.05)
    for i in (0, 4, 8): [m.tubo([V(s*.50, 0, .28*i), V(s*.50, .34, .28*i)], [.045, .040], C[1], n=7, jit=.05) for s in (1, -1)]
def hongos(m, n, r):
    """Hongos que brillan un poquito."""
    _suelo(m, n); pi, so = lej('#cfc3a6', .08), lej('#4f8f93', .06)
    for k in range(7): g = r.uniform(0, TAU); d = r.uniform(.02, .26); p = V(math.cos(g)*d, 0, math.sin(g)*d); h = r.uniform(.08, .26); w = h*r.uniform(.42, .60); e = uni(V(r.uniform(-.25, .25), 1, r.uniform(-.25, .25))); t = p + e*h; S, N = marco(e, Z); m.tubo([p, t], [w*.24, w*.18], pi, n=6); m.loft([ovalo(t + e*y*w, S, N, w*f, w*f, n=9, p=2) for y, f in ((-.10, .30), (-.06, .98), (.18, .90), (.44, .56), (.56, .10))], so, jit=.06); [m.gema(t + e*w*.34 + (S*math.cos(b) + N*math.sin(b))*w*.66, uni(e + S*math.cos(b) + N*math.sin(b)), w*.14, .004, np.ones(3), 'Fatuo', n=6) for b in (TAU*j/4 + k for j in range(4))]

def carril(m, n):
    """El rastro de baba por el que se desliza."""
    _suelo(m, n); m.material('Baba', (.46, .46, .50), emis=(.13, .10, .22), fuerza=.55, rug=.18); b0, b1, b2 = (np.array(rgb(c)) for c in ('#a88ae0', '#c9b0f2', '#eee6ff')); L = []
    for i in range(70): z = -4.3 + 10.4*i/69; w0, w1 = .46 + .05*math.sin(z*3.1) + .03*math.sin(z*7.3), .46 + .05*math.sin(z*2.7 + 1) + .03*math.sin(z*8.1); L.append(np.array([V(-w0, .024, z), V(-w0*.90, .038, z), V(0, .036, z), V(w1*.90, .038, z), V(w1, .024, z)]))
    m.loft(L, lambda u, k, c, nn: b2 if abs(c[0]) > .41 else mz(b0, b1, min(1, max(0, .5 + .5*math.sin(c[2]*4.3 + c[0]*5)))), 'Baba', tapas=(False, False), jit=.03); r = np.random.default_rng(4)
    for k in range(64): x, z, q = r.uniform(-.34, .34), r.uniform(-4.1, 5.9), r.uniform(.05, .16); m.caja(V(x, .0405, z), X, Y, Z, (.012, .001, q), np.ones(3), 'Pelo', b=0, jit=0)
# (qué, x, z, giro en grados, tamaño)
def _aro(r0, r1, k, semi, qs, e0, e1, cz=1.6):
    g = np.random.default_rng(semi); L = []
    for i in range(k): a = TAU*(i + g.uniform(-.3, .3))/k; d = g.uniform(r0, r1); L.append((qs[i % len(qs)], math.sin(a)*d*.92, cz + math.cos(a)*d*1.12, float(g.uniform(0, 360)), float(g.uniform(e0, e1))))
    return L
LUGARES = _aro(7.6, 9.6, 9, 5, ('cipres',), .92, 1.15) + _aro(11.5, 14.5, 13, 8, ('cipres',), 1.1, 1.45) + _aro(17, 21, 15, 9, ('cipres',), 1.4, 1.9) + _aro(4.2, 5.6, 15, 3, ('totora', 'totora', 'nenufar'), .85, 1.15) + _aro(5.6, 8.4, 14, 4, ('nenufar', 'nenufar', 'totora'), .9, 1.4) + _aro(3.15, 3.5, 7, 6, ('hongos',), .8, 1.25) + [
    ('letrero_silencio', 2.75, .1, -78, 1.0), ('letrero_hola', 2.95, 1.15, -96, .86), ('letrero_no', -2.75, 3.1, 82, 1.0), ('letrero_shhh', -2.65, -.6, 74, 1.0), ('letrero_shhh', .9, 6.6, 172, 1.0), ('letrero_silencio', -1.0, -3.6, 8, 1.0), ('farol_piedra', 2.75, 2.7, 0, 1.05), ('farol_piedra', -2.7, 1.2, 0, 1.05), ('farol_piedra', 1.5, -3.2, 0, 1.0), ('farol_piedra', -1.6, 6.4, 0, 1.0), ('tronco', 3.1, 4.6, 74, 1.0), ('tronco', -3.1, 5.1, 104, .95), ('tablas', 3.2, -1.9, 100, 1.0), ('tablas', -3.4, -2.3, -96, 1.0), ('carril', 0, 0, 0, 1.0)]; SOLO_SI = ('carril',)          # esto solo sale cuando una escena lo pide
CON_AZAR = ('cipres', 'totora', 'nenufar', 'tronco', 'hongos'); ANCHOS = dict(cipres=1.5, totora=.8, nenufar=.0, tronco=1.0, hongos=.3, letrero_silencio=.7, letrero_no=.7, letrero_shhh=.6, letrero_hola=.6, farol_piedra=.4, tablas=.0)
def _arma(a):
    q, v, f_ = a; m = Modelo('Pantano', 5 + v); m.material('Pelo', (.5, .5, .5), rug=.95); m.material('Tinta', (.5, .5, .5), rug=.8); m.material('Fatuo', (.02, .08, .07), emis=(.14, .95, .72), fuerza=1.3, rug=.6); r = np.random.default_rng(40 + v*7 + len(q)); f = globals()[q]; f(*((m, 'A', r) if q in CON_AZAR else (m, 'A')))
    if q not in ('terreno', 'pasto', 'nenufar', 'carril'): m.hornear_luz(dist=.35, dirs=40, minimo=.45, gama=.85, tinte=(.95, 1.0, 1.0), sin_mats=('Fatuo',))
    m.escribir(f'{f_}.{os.getpid()}'); os.replace(f'{f_}.{os.getpid()}', f_)
class Pantano:
    def __init__(s, carpeta=None):
        carpeta = carpeta or os.path.join(tempfile.gettempdir(), 'caracol_pantano'); os.makedirs(carpeta, exist_ok=True); s.P = []; hechos = {}; sello = int(os.path.getmtime(os.path.abspath(__file__))); faltan = {}
        for i, (q, x, z, g, e) in enumerate([('terreno', 0, 0, 0, 1), ('pasto', 0, 0, 0, 1)] + LUGARES):
            v = i % 3 if q in CON_AZAR else 0; f_ = hechos.setdefault((q, v), os.path.join(carpeta, f'{q}_{v}_{sello}.glb'))
            if not os.path.exists(f_): faltan[(q, v)] = (q, v, f_)
            h = math.radians(g); R = np.eye(4); R[:3, :3] = np.array([[math.cos(h), 0, math.sin(h)], [0, 1, 0], [-math.sin(h), 0, math.cos(h)]])*e; R[:3, 3] = (x, 0, z); s.P.append((f_, R, q))
        if faltan:
            import multiprocessing as mp
            if mp.current_process().daemon: [_arma(a) for a in faltan.values()]
            else:
                with mp.get_context('fork').Pool(2) as p: p.map(_arma, list(faltan.values()), 1)
        s.esc, s.escenas = {}, {}
    _t = PC.Aerodromo._t
    def tris(s, st, camaras, luz={}, holgura=1.25): return [s._t(st, i, luz) for i, (f, R, q) in enumerate(s.P) if q not in SOLO_SI and (i < 2 or not any(_tapa(R[:3, 3], o, c, ANCHOS.get(q, .8)*np.linalg.norm(R[:3, 0]), holgura) for o, c in camaras))]

def anochecer(cam=0.0, clave=42.0, alto=44.0, k=1.0):
    """La hora de los fuegos fatuos: último sol tibio de costado, neblina verdosa y cielo que se va a azul. k baja toda la luz (para cuando se hace el silencio)."""
    return dict(clave=(dire(cam + clave, alto), hx('ffe8c2')*1.98*k), relleno=(dire(cam - 50, 20), hx('8fc4c8')*.44*k), contraluz=(dire(cam + 190, 28), hx('ffcf8f')*.74*k), amb=(hx('a8cbc6')*.62*k, hx('6f7c58')*.38*k), borde=hx('f2ffd8')*.24*k,
                cielo=(hx('dfe3b6')*.80*k, hx('a5cbb0')*.66*k, hx('5c989c')*.56*k, hx('2c5a78')*.56*k), lejos=hx('a9c4a6')*.62*k, sol=(dire(cam + 150, 11), np.array([1.0, .84, .52])*.85*k), nubes=.55, estrellas=.25,
                piso=dict(piedra=hx('3d5a52')*.40*k, junta=hx('38544d')*.40*k, oro=hx('3d5a52'), emblema=0.0, reflejo=.55, niebla=19.0, baldosa=500.0))
if __name__ == '__main__':
    from lamina_personaje import *
    import piloto_video, multiprocessing as mp
    c = Pantano(); st = Estudio(960, 540, ss=2, R=2048); CAM = [(-58, 6, 6.5, 0, .9, 1.2), (-24, 7, 7.5, 0, 1.2, .5), (-100, 7, 7, 0, 1.0, 1.2), (64, 6, 7, 0, 1.0, 1.0), (10, 8, 6, 0, 1.0, 0), (-40, 26, 15, 0, .6, 2)]
    def una(k): g, al, d, *f = CAM[k]; cm = camara(giro=math.radians(g), altura=math.radians(al), distancia=d, foco=f); return Image.fromarray(st.dibujar(c.tris(st, [(cm[0], f)], luz=dict(ganancia=1.1, emision=1.0)), cm, fov=30, amb=anochecer(g), centro=(f[0], .5, f[2]), radio=7.0, vineta=.16))
    with mp.get_context('fork').Pool(2) as p: I = p.map(una, range(len(CAM)))
    o = Image.new('RGB', (1920, 540*3)); [o.paste(q, ((k % 2)*960, (k//2)*540)) for k, q in enumerate(I)]; o.save(sys.argv[1], quality=88)
