"""El jardín de la película: un patio de piedra y arena peinada, con cerezos en flor, un torii, faroles de piedra, una pagoda y la montaña nevada al fondo."""
import math, os, random, sys
A = os.path.dirname(os.path.abspath(__file__)); H = os.path.dirname(A); sys.path[:0] = [H, H + '/esfinge_boceto', H + '/negro_pelicula']
import numpy as np, foto as F, templo as T
from prismas import *
from tejados import caja_, pt
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
P0, P1, P2 = rgb('#6c7078'), rgb('#a8a8a4'), rgb('#cfcabe'); AR0, AR1 = rgb('#c4b498'), rgb('#f2e8d4'); RO0, RO1 = rgb('#8c1c14'), rgb('#dc4a2c'); PAS0, PAS1 = rgb('#4a7038'), rgb('#94bc5c'); TR0, TR1 = rgb('#3a2620'), rgb('#7c5a48'); FL = [(rgb(a), rgb(b)) for a, b in (('#ec90b0', '#fff0f4'), ('#f4a8c0', '#fffafc'), ('#e67ca4', '#ffd4e2'))]
def cerezo(m, c, h, az, k=1.0):
    """Tronco torcido, ramas abiertas y nubes de flor hechas de muchos cubitos."""
    g = az.uniform(0, 6.28); d = V(math.cos(g), 0, math.sin(g)); f = lambda u: c + Y*h*u + d*(.45*math.sin(u*3.0) + .25*u)*k; m.tubo([f(u) for u in np.linspace(-.03, 1, 7)], [.34*k*(1 - .55*u) for u in np.linspace(0, 1, 7)], lambda u, i, p, n: mz(TR0, TR1, .3 + .5*n[1] + .3*az.random()), 'Pelo', n=7, jit=.05); cop = []
    for i in range(6):
        a = g + 6.28*i/6 + az.uniform(-.3, .3); u0 = az.uniform(.55, .98); L = az.uniform(1.2, 2.1)*k; e = V(math.cos(a), az.uniform(.35, .75), math.sin(a)); p = f(u0); q = [p, p + e*L*.5 + Y*.1, p + e*L]; m.tubo(q, [.13*k, .09*k, .04*k], mz(TR0, TR1, .6), 'Pelo', n=5, jit=.05); cop += [(q[2], 1.0), (q[1] + Y*.35, .85)]
    cop.append((f(1) + Y*.6*k, 1.25))
    for p, e in cop:
        a, b = FL[az.randrange(3)]
        for _ in range(int(34*e)):
            y = az.uniform(-1, 1); t = az.uniform(0, 6.28); r = math.sqrt(1 - y*y); n = V(r*math.cos(t), y, r*math.sin(t)); x = p + n*V(.95, .58, .95)*e*k*az.uniform(.72, 1.0); m.gema(x, uni(n + V(0, .3, 0)), az.uniform(.20, .32)*k*e, az.uniform(.13, .20)*k*e, mz(a, b, min(1, max(0, .45 + .45*n[1] + az.uniform(-.2, .25)))), 'Flor', n=5)
def torii(m, c, g, k=1.0):
    R = np.array([[math.cos(g), 0, math.sin(g)], [0, 1, 0], [-math.sin(g), 0, math.cos(g)]]); f = lambda x, y, z=0: c + R @ (V(x, y, z)*k); co = lambda u, i, p, n: mz(RO0, RO1, .4 + .3*n[1] + .3*max(0, n[2])); ne = rgb('#2a2024')
    for s in (1, -1): m.tubo([f(s*1.75, -.1), f(s*1.62, 3.9)], [.21*k, .18*k], co, 'Pelo', n=9, jit=.02); m.tubo([f(s*1.76, -.1), f(s*1.74, .42)], [.27*k, .25*k], ne, 'Pelo', n=9, jit=.02)
    q = lambda pts, a, b, col: m.loft([np.array([f(x, y + sy*a, sz*b) for sy, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]) for x, y in pts], col, 'Pelo', jit=.02)
    q([(-2.3, 3.15), (2.3, 3.15)], .13, .10, co); q([(x, 3.98 + .035*x*x) for x in np.linspace(-2.7, 2.7, 9)], .15, .15, co); q([(x, 4.22 + .035*x*x) for x in np.linspace(-2.9, 2.9, 9)], .09, .22, ne); q([(-.01, 3.55), (.01, 3.55)], .30, .06, co); m.loft([np.array([f(x, y, .09 + z) for x, y in ((-.24, 3.30), (.24, 3.30), (.24, 3.82), (-.24, 3.82))]) for z in (0, .06)], rgb('#e8c060'), 'Pelo', jit=0)
    for i in range(9): x = -1.5 + 3.0*i/8; y = 2.82 - .22*(1 - (x/1.5)**2); m.tubo([f(x, y), f(x + .18, 2.82 - .22*(1 - ((x + .18)/1.5)**2))], [.075*k]*2, rgb('#e8dcb8'), 'Pelo', n=6, jit=.03)
    for i in range(4): x = -.9 + .6*i; [m.loft([np.array([f(x + .10*(j % 2) + s*.09, 2.52 - .20*j + dy, .02*dz) for s, dy, dz in ((-1, -.20, 1), (1, -.20, 1), (1, 0, 1), (-1, 0, 1))] + []) + R @ V(0, 0, z)*k for z in (0, .02)], rgb('#fffaf0'), 'Pelo', jit=0) for j in range(2)]
def farol(m, c, k=1.0):
    o = lambda y, r: ovalo(c + Y*y*k, X, Z, r*k, r*k, n=6, p=2, fase=.5); co = lambda u, i, p, n: mz(P0, P2, .45 + .45*n[1] + .1*u)
    m.loft([o(-.1, .34), o(.12, .32), o(.16, .16), o(.78, .14), o(.84, .32), o(.95, .34)], co, 'Pelo', jit=.03); m.loft([o(.95, .19), o(1.27, .19)], V(1, 1, 1), 'Ventana', (False, False), jit=0); [m.tubo([c + V(math.cos(t)*.22, .95, math.sin(t)*.22)*k, c + V(math.cos(t)*.22, 1.27, math.sin(t)*.22)*k], [.035*k]*2, P1, 'Pelo', n=4, jit=.02) for t in (6.2832*(i + .5)/6 for i in range(6))]; m.loft([o(1.27, .46), o(1.33, .47), o(1.50, .20), o(1.56, .08), o(1.70, .02)], co, 'Pelo', jit=.03)
def pagoda(m, c, g, k=1.0):
    y = 0.0
    for i in range(4):
        w = (2.3 - .36*i)*k; caja_(m, c, (w*.72, w*.72), y - (6 if i == 0 else .2), y + 1.7*k, rgb('#a89c88'), rgb('#efe4d0'), g); [caja_(m, c + pt(w*.73, g + 1.5708*j), (.32*k, .05), y + .25*k, y + 1.3*k, RO0, RO1, g + 1.5708*j) for j in range(4)]; y += 1.7*k; q = lambda y_, r, al=0: np.array([c*V(1, 0, 1) + Y*(y_ + al*(j % 2 == 0)) + V(math.sin(g + .7854*j)*r*(1.414 if j % 2 else 1.0), 0, math.cos(g + .7854*j)*r*(1.414 if j % 2 else 1.0)) for j in range(8)]); m.loft([q(y - .05, w*1.18, -.16*k), q(y + .08, w*1.20, -.16*k), q(y + .45*k, w*.80), q(y + .62*k, w*.58)], lambda u, j, p, n: mz(rgb('#28384c'), rgb('#5c7c98'), .3 + .5*n[1] + .2*u), 'Pelo', jit=.04); y += .55*k
    m.tubo([c*V(1, 0, 1) + Y*y, c*V(1, 0, 1) + Y*(y + 2.4*k)], [.10*k, .03*k], rgb('#d8a83c'), 'Pelo', n=6, jit=0); [m.gema(c*V(1, 0, 1) + Y*(y + (.5 + .35*j)*k), Y, (.26 - .04*j)*k, .06*k, rgb('#e8c060'), 'Pelo', n=8) for j in range(5)]
def arma(sal):
    m = Modelo('Jardin', 7); T.materiales(m); m.material('Ventana', (.2, .12, .03), emis=(1.0, .70, .32), fuerza=1.25, rug=.6); az = random.Random(33); m.material('Flor', (1.0, 1.0, 1.0), emis=(.30, .115, .17), fuerza=1.0, rug=.9); m.pieza('Piso', (0, 0, 0)); R1 = 5.2
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=44, p=2) for y, k in ((-1.0, 10.8), (-.06, 10.8), (-.052, .2))], lambda u, k, c, n_: mz(AR0, AR1, .35), 'Pelo', jit=.02)
    for k in range(6):                                                                                                  # las losas, en anillos
        r0, r1 = (0, .95, 1.85, 2.75, 3.65, 4.5)[k], (.95, 1.85, 2.75, 3.65, 4.5, R1)[k]; n = (1, 7, 12, 17, 22, 27)[k]
        for i in range(n):
            t0, t1 = 6.2832*(i + .5*(k % 2))/n, 6.2832*(i + 1 + .5*(k % 2))/n; e = .022; s = 5 if n > 1 else 20; ts = np.linspace(t0 + e/max(r0, .5), t1 - e/max(r1, .5), s); p = [V(math.cos(t)*(r1 - e), 0, math.sin(t)*(r1 - e)) for t in ts] + ([V(math.cos(t)*(r0 + e), 0, math.sin(t)*(r0 + e)) for t in ts[::-1]] if n > 1 else []); p = np.array(p); h = -.012 + az.uniform(-.010, .006); co = mz(P1, P2, az.random()*.9); ce = p.mean(0); m.loft([p - Y*.10, p + Y*(h - .012), ce + (p - ce)*.985 + Y*h], lambda u, j, cc, n_: mz(co, P0, .4*(n_[1] < .8)), 'Pelo', (False, True), jit=.03, jit_p=.01)
    for k in range(18):                                                                                                 # la arena peinada
        r = R1 + .16 + .30*k; n = 72; q = lambda rr, y: [V(math.cos(6.2832*i/n)*rr, y, math.sin(6.2832*i/n)*rr) for i in range(n + 1)]; a, b, c = q(r - .13, -.05), q(r, .005), q(r + .13, -.05)
        for i in range(n):
            for u, v, s in ((a, b, -1), (b, c, 1)): p = np.array([u[i], v[i], v[i + 1], u[i + 1]]); nn = m._normal(p); sg = 1 if nn[1] > 0 else -1; m.cara(p[::sg], nn*sg, mz(AR0, AR1, .72 + .28*s*math.cos(6.2832*i/n) + az.uniform(-.05, .05)), 'Pelo')
    m.pieza('Muro', (0, 0, 0))
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=48, p=2) for y, k in ((-1.2, 40), (-.10, 40), (-.02, 10.75))], lambda u, k, c, n_: mz(PAS0, PAS1, az.uniform(.35, .7)), 'Pelo', (False, False), jit=.06)
    for i in range(60):                                                                                                 # piedras y matas al borde
        a = 6.2832*i/60; c = pt(10.75 + az.uniform(-.1, .2), a); m.gema(c + Y*.05, uni(V(az.uniform(-.3, .3), 1, az.uniform(-.3, .3))), az.uniform(.34, .56), az.uniform(.16, .34), mz(P0, P2, az.uniform(.2, .8)), 'Pelo', n=7)
        if i % 2: c = pt(az.uniform(11.4, 12.6), a); [m.gema(c + V(az.uniform(-.4, .4), .18, az.uniform(-.4, .4)), Y, az.uniform(.35, .6), az.uniform(.3, .5), mz(PAS0, PAS1, az.uniform(.2, .8)), 'Pelo', n=7) for _ in range(3)]
    [farol(m, pt(r, a), k) for r, a, k in ((7.4, 2.72, 1.15), (7.4, -2.60, 1.15), (7.6, .62, 1.1), (7.6, -.75, 1.1), (7.9, 1.62, 1.1), (7.9, -1.70, 1.1))]; torii(m, pt(12.6, math.pi), 0, 1.25); torii(m, pt(15.5, .05), 0, 1.15); m.pieza('Columnas', (0, 0, 0))
    for i in range(17):
        a = 6.2832*(i + .5)/17
        if min(abs((a - g + math.pi) % 6.2832 - math.pi) for g in (math.pi, .05)) < .24: continue
        cerezo(m, pt((12.2, 14.6)[i % 2] + az.uniform(-.4, .7), a + az.uniform(-.06, .06)) - Y*.05, az.uniform(2.3, 3.1), az, az.uniform(.95, 1.25))
    for a, k, r in ((2.62, 1.15, 25), (-.95, 1.05, 27), (1.35, .85, 24)): pagoda(m, pt(r, a) + Y*0, a, k)
    m.hornear_luz(dirs=30, dist=.9, minimo=.46, suelo=-9, sin_mats=('Fuego', 'Chispa', 'Sol', 'Hielo', 'HieloLuz', 'Ventana'), tinte=(1.0, .90, .88)); m.pieza('Lejos', (0, 0, 0))
    for i in range(34): a = 6.2832*i/34 + az.uniform(-.06, .06); c = pt(az.uniform(30, 40), a); r = az.uniform(4, 8); q = lambda y, k: np.array([c + V(math.cos(t)*r*k, y, math.sin(t)*r*k) for t in (6.2832*(j + .5)/9 for j in range(9))]); h = az.uniform(1.0, 3.2); m.loft([q(-4, 1.15), q(h*.4, .85), q(h*.8, .45), q(h, .06)], lambda u, k, p, n_: mz(rgb('#7ca894'), rgb('#b8dcc0'), .4 + .4*n_[1]) if i % 3 else mz(rgb('#e49cb8'), rgb('#ffdce8'), .4 + .4*n_[1]), 'Pelo', jit=.05)
    for a, h, r in ((math.pi - .36, 24, 25), (.42, 26, 28)):                                                            # la montaña nevada, de los dos lados
        c = pt(78, a); q = lambda y, k: np.array([c + V(math.cos(t)*r*k*(1 + .04*math.sin(5*t)), y + (1.2*math.sin(7*t) if .1 < k < .5 else 0), math.sin(t)*r*k*(1 + .04*math.sin(5*t))) for t in (6.2832*(j + .5)/22 for j in range(22))]); m.loft([q(-6, 1.3), q(h*.25, .80), q(h*.58, .40), q(h*.60, .385), q(h*.86, .17), q(h*.97, .09)], lambda u, k, p, n_, h=h: rgb('#f8f6ff') if p[1] > h*.585 else mz(rgb('#6878a8'), rgb('#94a4cc'), .4 + .4*n_[2]), 'Pelo', jit=.02)
    t = F.de_modelo(m); os.makedirs(os.path.dirname(sal), exist_ok=True); np.savez(sal, *t); print('jardín', len(t[0]))
if __name__ == '__main__': arma(sys.argv[1] if len(sys.argv) > 1 else F.TMP + '/M/jardin.npz')
