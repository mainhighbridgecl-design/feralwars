"""Los tejados de la película: una azotea de piedra bajo la luna y, alrededor, los techos de la ciudad con sus chimeneas y ventanas encendidas. Más claros que el gato, para que se lea."""
import math, os, random, sys
A = os.path.dirname(os.path.abspath(__file__)); H = os.path.dirname(A); sys.path[:0] = [H, H + '/esfinge_boceto']
import numpy as np, foto as F, templo as T
from prismas import *
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
P0, P1, P2 = rgb('#555a7a'), rgb('#838aae'), rgb('#a3a9c8'); TE = [(rgb(a), rgb(b)) for a, b in (('#5a3c56', '#a0687a'), ('#3f4a78', '#7086b4'), ('#5c4a66', '#947ca0'), ('#7a4a4a', '#bc7c6c'))]; MU = [(rgb(a), rgb(b)) for a, b in (('#6a6a8c', '#a4a4c4'), ('#7c7080', '#b8a8b0'), ('#5c6a88', '#93a4c0'))]
pt = lambda r, a, y=0.0: V(math.sin(a)*r, y, math.cos(a)*r)
def caja_(m, c, s, y0, y1, a, b, giro=0.0, mat='Pelo', jit=.04):
    R = np.array([[math.cos(giro), 0, math.sin(giro)], [0, 1, 0], [-math.sin(giro), 0, math.cos(giro)]]); q = lambda y, k=1.0: np.array([c*V(1, 0, 1) + R @ V(sx*s[0]*k, 0, sz*s[1]*k) + Y*y for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1))]); m.loft([q(y0), q(y1 - .03), q(y1, .985)], lambda u, k, p, n: mz(a, b, min(1, max(0, .30 + .35*u + .35*n[1] + .15*n[2]))), mat, (False, True), jit=jit); return R
def techo(m, c, s, y, h, giro, ti, az, tejas=True):
    """Techo a dos aguas, con tejas en hileras y la cumbrera."""
    R = np.array([[math.cos(giro), 0, math.sin(giro)], [0, 1, 0], [-math.sin(giro), 0, math.cos(giro)]]); f = lambda x, y_, z: c*V(1, 0, 1) + R @ V(x, 0, z) + Y*(y + y_); w, l = s[0]*1.14, s[1]*1.10; t0, t1 = ti
    for sg in (1, -1):
        n = 6
        for i in range(n):
            u0, u1 = i/n, (i + 1)/n + .05; k = max(2, int(l*2/.55)); a = lambda u, z, e=0.0: f(sg*w*(1 - u), h*u + e, z)
            for j in range(k):
                z0, z1 = -l + 2*l*(j + .5*(i % 2)*.0)/k, -l + 2*l*(j + 1)/k - .03; e = az.uniform(.02, .06); co = mz(t0, t1, az.uniform(.25, .95)); p = np.array([a(u0, z0, e), a(u0, z1, e), a(u1, z1, .01), a(u1, z0, .01)]); nn = m._normal(p); nn = nn/np.linalg.norm(nn); sn = 1 if nn[1] > 0 else -1; m.cara(p[::sn], nn*sn, co, 'Pelo'); q = np.array([a(u0, z0, e), a(u0, z1, e), a(u0, z1, e - .07), a(u0, z0, e - .07)]); nn = uni(R @ V(sg, -.2, 0)); m.cara(q, nn, t0*.8, 'Pelo'); m.cara(q[::-1], nn, t0*.8, 'Pelo')
    m.tubo([f(0, h + .02, -l - .02), f(0, h + .02, l + .02)], [.09, .09], mz(t0, t1, .8), 'Pelo', n=6, jit=.03)
    for sz in (1, -1): p = np.array([f(-s[0], 0, sz*s[1]), f(s[0], 0, sz*s[1]), f(0, h*s[0]*1.12/w, sz*s[1])]); n_ = R @ V(0, 0, sz); [m.cara(p[::k], n_, mz(P0, P1, .6), 'Pelo') for k in (1, -1)]
    return f
def ventana(m, c, n, e=1.0, prende=True):
    n = uni(n); s = uni(np.cross(Y, n)); q = lambda a, b, z: np.array([c + s*x*a*e + Y*y*b*e + n*z for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); m.loft([q(.30, .42, 0), q(.30, .42, .05)], rgb('#3a3450'), 'Pelo', (False, True), jit=.02); m.cara(q(.22, .34, .056), n, V(1, 1, 1), 'Ventana') if prende else m.cara(q(.22, .34, .056), n, rgb('#2a3052'), 'Pelo'); [m.tubo([c + s*a*e + Y*b*e + n*.06, c + s*a2*e + Y*b2*e + n*.06], [.016, .016], rgb('#3a3450'), 'Pelo', n=4, jit=0) for a, b, a2, b2 in ((0, -.34, 0, .34), (-.22, 0, .22, 0))]
def chimenea(m, c, h, az): caja_(m, c, (.26, .22), c[1], c[1] + h, rgb('#5c4450'), rgb('#a88088'), az.uniform(0, 1.5)); caja_(m, c, (.32, .28), c[1] + h - .02, c[1] + h + .12, P0, P2, 0); m.tubo([c + Y*(h + .1), c + Y*(h + .40)], [.10, .12], rgb('#8a5a50'), 'Pelo', n=8, jit=.03)
def farol(m, x, z):
    m.tubo([V(x, -.05, z), V(x, 1.7, z)], [.05, .035], rgb('#34304a'), 'Pelo', n=6, jit=.02); m.loft([ovalo((x, y, z), X, Z, r, r, n=6, p=2, fase=.5) for y, r in ((1.68, .06), (1.76, .15), (2.10, .19), (2.14, .24), (2.32, .03))], lambda u, k, c, n: rgb('#34304a'), 'Pelo', jit=.02); m.loft([ovalo((x, y, z), X, Z, r, r, n=6, p=2, fase=.5) for y, r in ((1.79, .165), (2.09, .205))], V(1, 1, 1), 'Ventana', (False, False), jit=0)
def arma(sal):
    m = Modelo('Tejados', 7); T.materiales(m); m.material('Ventana', (.2, .12, .03), emis=(1.0, .62, .20), fuerza=1.35, rug=.6); az = random.Random(21); m.pieza('Piso', (0, 0, 0)); n = 11; L = 1.32
    for i in range(-n//2, n//2 + 1):
        for j in range(-n//2, n//2 + 1):
            c = V(i*L + .5*L*(j % 2), 0, j*L)
            if np.linalg.norm(c) > 7.6: continue
            h = -.014 + az.uniform(-.012, .006); co = mz(P1, P2, az.random()*.9); a = L/2 - .022; t = np.array([c + V(x*a, h, z*a) for x, z in ((1, 1), (1, -1), (-1, -1), (-1, 1))]); m.loft([t*V(1, 0, 1) - Y*.10, t - Y*.012, (t - c)*.98 + c], lambda u, k, cc, n_: mz(co, P0, .35*(n_[1] < .8)), 'Pelo', jit=.03, jit_p=.015)
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=36, p=5.0) for y, k in ((-5.0, 7.4), (-.12, 7.5), (-.08, 7.4), (-.075, .2))], lambda u, k, c, n_: mz(P0, P1, .35 + .3*n_[1]), 'Pelo', jit=.04)
    m.pieza('Muro', (0, 0, 0))
    for k in range(44):                                                                                                 # el borde de la azotea, con almenas bajas
        t = 6.2832*k/44; r = 7.35/max(abs(math.cos(t))**5 + abs(math.sin(t))**5, 1e-6)**.2; c = pt(r, t); caja_(m, c, (.46, .20), -.1, .34 if k % 2 else .50, P0, P2, t)
    [farol(m, x, z) for x, z in ((-5.6, -5.4), (5.7, -5.3), (6.3, 3.6), (-6.3, 3.4))]; m.pieza('Columnas', (0, 0, 0))
    for i in range(30):                                                                                                 # la ciudad, por anillos
        k = i % 2; a = 6.2832*(i + .5*k)/30 + az.uniform(-.05, .05); r = (12.4, 19.0)[k] + az.uniform(-.9, 1.4); c = pt(r, a); s = (az.uniform(1.7, 2.5), az.uniform(1.9, 3.0)); y = az.uniform(-1.9, .5) + .9*k; g = a + az.uniform(-.5, .5) + (1.57 if az.random() < .5 else 0); mu = MU[i % 3]; caja_(m, c, s, -7, y, *mu, g); f = techo(m, c, s, y, az.uniform(1.2, 2.2), g, TE[az.randrange(4)], az)
        R = np.array([[math.cos(g), 0, math.sin(g)], [0, 1, 0], [-math.sin(g), 0, math.cos(g)]])
        for w, nn, sp in ((s[0], X, s[1]), (-s[0], -X, s[1]), (s[1], Z, s[0]), (-s[1], -Z, s[0])):
            if (R @ nn) @ uni(-c) < .2: continue
            for q in (-.5, .5): la = Z if abs(nn[0]) else X; ventana(m, c + R @ (abs(w)*nn + la*q*sp) + Y*(y - 1.0), R @ nn, 1.1, az.random() < .62)
        for sz in (1, -1):
            if (R @ V(0, 0, sz)) @ uni(-c) > .2: ventana(m, c + R @ V(0, 0, sz*s[1]) + Y*(y + .55), R @ V(0, 0, sz), .8, az.random() < .7)
        if az.random() < .75: chimenea(m, f(az.uniform(-.9, .9), .5, az.uniform(-1, 1)), 1.7, az)
    for a, h in ((2.55, 7.5), (-1.2, 6.2), (.75, 6.8)): c = pt(25, a); caja_(m, c, (1.5, 1.5), -7, h - 2.2, *MU[0], a); m.loft([np.array([c + V(math.cos(t)*r, y, math.sin(t)*r) for t in (6.2832*(i + .5)/8 for i in range(8))]) for y, r in ((h - 2.2, 2.1), (h - .8, 1.2), (h + 2.2, .02))], lambda u, k, p, n_: mz(*TE[1], .3 + .5*n_[1] + .2*u), 'Pelo', jit=.04); [ventana(m, c + pt(1.5, a + math.pi + g) *V(1, 0, 1) + Y*(h - 3.2), pt(1, a + math.pi + g), 1.2) for g in (0,)]
    m.hornear_luz(dirs=30, dist=.9, minimo=.46, suelo=-9, sin_mats=('Fuego', 'Chispa', 'Sol', 'Hielo', 'HieloLuz', 'Ventana'), tinte=(.86, .90, 1.0)); m.pieza('Lejos', (0, 0, 0))
    for i in range(46): g = 6.2832*i/46 + az.uniform(-.05, .05); d = az.uniform(34, 52); c = pt(d, g); s = (az.uniform(1.8, 3.4), az.uniform(1.8, 3.4)); y = az.uniform(-1, 3.2); caja_(m, c, s, -8, y, rgb('#3e467e'), rgb('#5c66a4'), g, jit=.02); q = c; m.loft([np.array([q + V(sx*s[0]*1.1*k, y + h, sz*s[1]*1.1*k) for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1))]) for h, k in ((0, 1), (1.9, .05))], lambda u, k, p, n_: mz(rgb('#38407a'), rgb('#6670b0'), .4 + .4*n_[1]), 'Pelo', jit=.02); [ventana(m, c - uni(c*V(1, 0, 1))*(max(s) + .2) + uni(np.cross(Y, c))*q_ + Y*(y - 1.1), -c*V(1, 0, 1), 1.0) for q_ in (-.9, .7) if az.random() < .6]
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=40, p=2) for y, k in ((-9, 90), (-8.2, 90), (-8.1, .5))], rgb('#2c3264'), 'Pelo', jit=.01)
    t = F.de_modelo(m); os.makedirs(os.path.dirname(sal), exist_ok=True); np.savez(sal, *t); print('tejados', len(t[0]))
if __name__ == '__main__': arma(sys.argv[1] if len(sys.argv) > 1 else F.TMP + '/M/tejados.npz')
