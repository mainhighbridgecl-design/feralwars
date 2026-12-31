"""El templo donde se filma al Siamés: losas de arenisca, el salón dorado con sus techos en punta, dos torres de campana, elefantes de piedra, estanques con lotos, palmeras y, a la tarde, farolitos de papel que suben."""
import math, os, random, sys
A = os.path.dirname(os.path.abspath(__file__)); H = os.path.dirname(A); sys.path[:0] = [H, H + '/esfinge_boceto', H + '/negro_pelicula', H + '/monje_pelicula']
import numpy as np, foto as F, templo as T
from prismas import *
from tejados import caja_, pt
from patio import gi, farol_p
from raton_ladron import bola, aro
import siames_trucos as TR
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
P0, P1, P2 = rgb('#8a6a5c'), rgb('#c09a80'), rgb('#ead0b0'); OR0, OR1 = rgb('#b06a14'), rgb('#ffd468'); RO0, RO1 = rgb('#7c201c'), rgb('#dc4c34'); TE0, TE1 = rgb('#a83a1c'), rgb('#f08a44'); VE0, VE1 = rgb('#1c6450'), rgb('#4cb890'); CR0, CR1 = rgb('#c0a890'), rgb('#fff0dc')
o_ = lambda c0, c1, b=.42: (lambda u, k, p, n: mz(c0, c1, min(1, max(0, b + .40*n[1] + .22*n[2]))))
def aguas(m, c, a, w, l, y, h, borde=.30):
    """Un techo de dos aguas, hundido como los de los templos: teja naranja, orilla verde, cresta y puntas de oro."""
    R = gi(a); q = lambda x, yy, z: c + R @ V(x, yy, z); perf = lambda u: (w*(1 - u), y + h*u**1.45); zs = np.linspace(-l, l, 9); us = np.linspace(0, 1, 8)
    for s in (1, -1):
        for i in range(7):
            for j in range(8): (x0, y0), (x1, y1) = perf(us[i]), perf(us[i + 1]); p = np.array([q(s*x0, y0, zs[j]), q(s*x0, y0, zs[j + 1]), q(s*x1, y1, zs[j + 1]), q(s*x1, y1, zs[j])]); n = uni(m._normal(p)); n = n if n[1] > 0 else -n; p = p if m._normal(p) @ n > 0 else p[::-1]; ve = i == 0 or j in (0, 7) or i == 6; m.cara(p, n, mz(*((VE0, VE1) if ve else (TE0, TE1)), .35 + .3*((i + j) % 2) + .1*u_(i, j)), 'Pelo'); m.cara(p[::-1] - Y*.05, -n, RO0*.8, 'Pelo')
        for z in (-l, l):
            L = [q(s*perf(u)[0], perf(u)[1] + .05, z) for u in us]; m.tubo(L, [.11, .10, .10, .09, .09, .08, .08, .08], o_(OR0, OR1), 'Pelo', n=5, jit=.02); m.mechon(L[0], uni(R @ V(s*.7, 1, 0)), .75, .10, .07, OR0, OR1, arriba=R @ Z, dobla=R @ V(-s*.18, 0, 0), mat='Pelo', quilla=.6, perfil=((0, 1), (.5, .7), (1, 0)), jit=0, jit_p=0)
            for i in range(1, 7): m.mechon(L[i], uni(R @ V(s*.6, 1, 0)), .24, .06, .04, OR0, OR1, arriba=R @ Z, mat='Pelo', quilla=.6, perfil=((0, 1), (1, 0)), jit=0, jit_p=0)
    for z in (-l, l):
        g = np.array([q(-w*.86, y + .02, z*.97), q(w*.86, y + .02, z*.97), q(0, y + h*.93, z*.97)]); n = R @ V(0, 0, np.sign(z)); m.cara(g if m._normal(g) @ n > 0 else g[::-1], n, mz(OR0, OR1, .35), 'Pelo'); b = q(0, y + h, z); m.tubo([b, b + Y*.5 + R @ V(0, 0, .10*np.sign(z)), b + Y*1.05 + R @ V(0, 0, .42*np.sign(z)), b + Y*1.7 + R @ V(0, 0, .30*np.sign(z))], [.10, .09, .06, .01], o_(OR0, OR1), 'Pelo', n=6, jit=.02)
        for i, (gx, gy, r) in enumerate(((0, .34, .24), (-.32, .16, .15), (.32, .16, .15))): aro(m, q(gx*w, y + h*gy + .1, z*.985), R @ Z, r*w*.5, .035, OR1, 'Pelo', n=14, n2=4); m.gema(q(gx*w, y + h*gy + .1, z*.99), n, r*w*.25, .05, rgb('#3c8cf0'), 'Pelo', n=8)
    m.tubo([q(0, y + h + .04, z) for z in np.linspace(-l, l, 5)], [.12]*5, o_(OR0, OR1), 'Pelo', n=6, jit=.02)
def u_(i, j): return ((i*7 + j*13) % 5)/5
def wat(m, c, a, w=4.2, l=3.4, y0=1.1, h=2.9):
    R = gi(a); q = lambda x, y, z: c + R @ V(x, y, z); caja_(m, c, (w + 1.0, l + 1.0), -.3, y0*.5, P0, P2, a); caja_(m, c, (w + .5, l + .5), y0*.4, y0, P0, P2, a); caja_(m, c, (w - .7, l - .5), y0, y0 + h, CR0, CR1, a)
    for x in np.linspace(-w, w, 6): m.tubo([q(x, y0, l), q(x, y0 + h, l)], [.19, .17], o_(RO0, RO1), 'Pelo', n=8, jit=.03); [aro(m, q(x, y0 + yy, l), Y, .20, .035, OR1, 'Pelo', n=10, n2=4) for yy in (.12, h*.5, h - .2)]
    for x, e in ((0, 1.25), (-w*.42, .85), (w*.42, .85)):                                                              # la puerta y las ventanas, con su punta de llama
        z = l - .48; p = np.array([q(x + dx*e, y0 + yy, z) for dx, yy in ((-.55, 0 if x == 0 else .7), (.55, 0 if x == 0 else .7), (.55, 1.7), (0, 2.35), (-.55, 1.7))]); m.cara(p if m._normal(p) @ (R @ Z) > 0 else p[::-1], R @ Z, V(1, 1, 1), 'Ventana'); L = [q(x + dx*e*1.08, y0 + yy, z + .05) for dx, yy in ((-.55, 0 if x == 0 else .7), (-.55, 1.7), (0, 2.45), (.55, 1.7), (.55, 0 if x == 0 else .7))]; m.tubo(L, [.07]*5, OR1, 'Pelo', n=5, jit=0); m.mechon(q(x, y0 + 2.35, z + .05), Y, .55, .10, .05, OR0, OR1, arriba=R @ Z, mat='Pelo', quilla=.6, perfil=((0, 1), (1, 0)), jit=0, jit_p=0)
    for i, (k, dy, dl) in enumerate(((1.24, 0, 1.18), (.98, .75, .98), (.70, 1.55, .78))): aguas(m, c, a, w*k, l*dl + .3, y0 + h + dy, 2.5 - .25*i)
    for i in range(5): caja_(m, c + R @ V(0, 0, l + 1.1 + .34*i), (1.7, .20), -.2, y0*(1 - .2*i) - .10, P0, P2, a)
def chedi(m, c, e=1.0):
    S_ = ((0, 2.2), (.5, 2.2), (.55, 1.95), (1.0, 1.95), (1.05, 1.7), (1.5, 1.7), (1.55, 1.52), (1.9, 1.50), (2.5, 1.34), (3.1, 1.02), (3.5, .74), (3.7, .62), (3.75, .80), (4.05, .80), (4.1, .50), (4.6, .44), (5.2, .32), (5.9, .20), (6.8, .08), (7.6, .012)); m.loft([ovalo(c + Y*y*e, X, Z, r*e, r*e, n=16, p=2.0 if y > 1.5 else 4.0, fase=.5) for y, r in S_], lambda u, k, p, n: mz(OR0, OR1, min(1, max(0, .46 + .36*n[1] + .26*n[2] + .06*(k % 2)))), 'Pelo', jit=.02)
    [aro(m, c + Y*y*e, Y, r*e, .05*e, OR1, 'Pelo', n=20, n2=5) for y, r in ((4.45, .50), (4.75, .45), (5.05, .39), (5.35, .33), (5.65, .27))]
def elefante_p(m, c, a, e=1.0):
    """El elefante de piedra que cuida la entrada, sentado sobre su pedestal con la trompa en alto."""
    R = gi(a)*e; q = lambda x, y, z: c + R @ V(x, y, z); pi = o_(rgb('#8c8290'), rgb('#e4dce4')); caja_(m, c, (1.05*e, 1.25*e), -.1, .5*e, P0, P2, a); n0 = len(m.piezas[m.act]['caras'])
    bola(m, V(0, 1.30, -.25), (.62, .66, .82), pi, 'Pelo', n=12, jit=.01); [m.tubo([V(x, 1.15, z), V(x, .52, z + .05)], [.25, .23], pi, 'Pelo', n=8, jit=.01) for x in (-.36, .36) for z in (.35, -.75)]; m.loft([np.array([V(x, y, z) for x, z in ((-.45, -.75), (.45, -.75), (.45, .25), (-.45, .25))])*V(k, 1, k) for y, k in ((1.88, 1.18), (1.96, 1.18), (2.0, 1.0))], o_(RO0, RO1), 'Pelo', jit=0)
    for k in m.piezas[m.act]['caras'][n0:]: k[0] = c + np.asarray(k[0]) @ R.T; k[1] = uni(gi(a) @ np.asarray(k[1]))
    n0 = len(m.piezas[m.act]['caras']); TR.elefante(m, (rgb('#8c8290'), rgb('#e4dce4')), 'Pelo', 'Pelo', 'Pelo')
    for k in m.piezas[m.act]['caras'][n0:]: k[0] = c + (np.asarray(k[0])*2.1 + V(0, 1.72, .62)) @ R.T; k[1] = uni(gi(a) @ np.asarray(k[1])); k[3] = 'Pelo'
def palmera(m, c, h, az):
    d = V(az.uniform(-.8, .8), 0, az.uniform(-.8, .8)); L = [c + d*u*u + Y*h*u for u in np.linspace(0, 1, 7)]; m.tubo(L, [.22, .17, .15, .14, .13, .12, .13], lambda u, k, p, n: mz(rgb('#5c4032'), rgb('#b0876a'), .35 + .25*(k % 2) + .25*n[1]), 'Pelo', n=7, jit=.04); b = L[-1]
    for i in range(11): g = 2.4*i; k = V(math.cos(g), .55 - .06*i, math.sin(g)); m.mechon(b, uni(k), h*.42, .24, .03, rgb('#2c6a44'), rgb('#a8d468'), arriba=Y, dobla=V(0, -h*.22, 0), mat='Pelo', quilla=.4, perfil=((0, .35), (.3, 1), (.7, .8), (1, 0)))
    [bola(m, b + V(math.cos(t)*.2, -.15, math.sin(t)*.2), .13, o_(rgb('#5a3a22'), rgb('#a87a4c')), 'Pelo', n=7, jit=.02) for t in (0, 2.1, 4.2)]
def franchipan(m, c, h, az, c0, c1):
    P = [c, c + V(.1, h*.35, 0), c + V(-.1, h*.6, .1)]; m.tubo(P, [.22, .17, .12], o_(rgb('#5c4640'), rgb('#a88a7c')), 'Pelo', n=7, jit=.05)
    for i in range(7):
        g = 2.4*i; e = P[2] + V(math.cos(g)*h*.34, h*(.12 + .035*i), math.sin(g)*h*.34); m.tubo([P[1 + i % 2], (P[2] + e)/2, e], [.09, .06, .04], rgb('#8a6c60'), 'Pelo', n=5, jit=.04); bola(m, e, (h*.17, h*.11, h*.17), o_(rgb('#2f6a48'), rgb('#8cc870')), 'Pelo', n=9, jit=.10)
        for j in range(5): t = 1.26*j + i; f = e + V(math.cos(t)*h*.13, h*.09, math.sin(t)*h*.13); [m.mechon(f, uni(V(math.cos(q), .5, math.sin(q))), .16, .06, .012, c1, c0, arriba=Y, mat='Pelo', perfil=((0, .4), (.5, 1), (1, 0)), jit=0, jit_p=0) for q in (TAU*k/5 for k in range(5))]
def loto_p(m, c, r, az, ro=True):
    m.loft([ovalo(c + Y*.02, X, Z, r, r, n=12, p=2, fase=.5), ovalo(c + Y*.05, X, Z, r*.9, r*.9, n=12, p=2, fase=.5)], rgb('#4a9a64'), 'Pelo', (False, True), jit=.05)
    if ro:
        for N, R_, L, y in ((8, .06, .34, .3), (6, .03, .28, .8)): [m.mechon(c + V(math.cos(t)*R_, .06, math.sin(t)*R_), uni(V(math.cos(t), y, math.sin(t))), L*r*1.6, .10*r*2, .02, rgb('#e85a98'), rgb('#fff0f6'), arriba=Y, mat='Pelo', perfil=((0, .6), (.45, 1), (1, 0)), jit=0, jit_p=0) for t in (TAU*i/N + y for i in range(N))]
def arma(sal):
    m = Modelo('Templo', 7); T.materiales(m); m.material('Ventana', (.2, .12, .03), emis=(1.0, .62, .20), fuerza=1.25, rug=.6); m.material('AirC', (.9, .9, .9), rug=.5); m.material('Agua', (.10, .24, .32), rug=.15); az = random.Random(31); m.pieza('Piso', (0, 0, 0)); L = 1.30; n = 13
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            c = V(i*L + .5*L*(j % 2), 0, j*L); r = float(np.linalg.norm(c))
            if r > 11.5: continue
            h = -.014 + az.uniform(-.012, .006); co = mz(P1, P2, az.random()*.9); a = L/2 - .022; t = np.array([c + V(x*a, h, z*a) for x, z in ((1, 1), (1, -1), (-1, -1), (-1, 1))]); m.loft([t*V(1, 0, 1) - Y*.10, t - Y*.012, (t - c)*.98 + c], lambda u, k, cc, n_: mz(co, P0, .35*(n_[1] < .8)), 'Pelo', jit=.03, jit_p=.015)
    for i in range(16): t = TAU*i/16; c = V(math.cos(t), 0, math.sin(t)); s = V(-c[2], 0, c[0]); m.tubo([c*3.3 - s*.42 + Y*.002, c*3.75 - s*.22 + Y*.002, c*4.0 + Y*.002, c*3.75 + s*.22 + Y*.002, c*3.3 + s*.42 + Y*.002], [.035]*5, mz(OR0, OR1, .55), 'Pelo', n=4, jit=0)
    aro(m, V(0, .0, 0), Y, 3.25, .035, mz(OR0, OR1, .55), 'Pelo', n=64, n2=4); aro(m, V(0, .0, 0), Y, 4.08, .035, mz(OR0, OR1, .55), 'Pelo', n=64, n2=4)
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=40, p=2) for y, k in ((-.6, 34), (-.13, 33), (-.10, .3))], rgb('#5c7a4c'), 'Pelo', jit=.03); m.pieza('Cosas', (0, 0, 0))
    wat(m, V(0, 0, -16.0), 0.0); wat(m, pt(20.5, 2.25)*V(1, 0, 1), 2.25 + math.pi, 3.0, 2.6, .8, 2.4); [chedi(m, V(x, -.1, z), e) for x, z, e in ((-10.5, -14.5, 1.05), (10.5, -14.5, 1.05), (-19, 5, 1.2), (18, 14, 1.25), (-13, 19, .95), (4, 23, 1.3))]
    [elefante_p(m, V(x, 0, z), a, e) for x, z, a, e in ((-4.6, -10.6, .25, 1.0), (4.6, -10.6, -.25, 1.0), (-10.8, -3.2, 1.15, .9), (10.8, -3.2, -1.15, .9), (-9.6, 7.2, 2.2, .9), (9.6, 7.2, -2.2, .9))]; [farol_p(m, x, z, 1.05) for x, z in ((-7.6, -8.2), (7.6, -8.2), (-3.4, 11.2), (3.4, 11.2), (11.4, 2.0), (-11.4, 2.0))]
    for x, z, r in ((-14.5, -4.5, 3.0), (14.5, -4.5, 3.0), (-14, 9.5, 2.8), (13.5, 7.5, 2.6)):
        m.loft([ovalo((x, y, z), X, Z, k, k, n=24, p=2.4) for y, k in ((-.12, r + .35), (.10, r + .35), (.10, r), (-.05, r))], o_(P0, P2), 'Pelo', (False, False), jit=.03); m.loft([ovalo((x, y, z), X, Z, k, k, n=24, p=2.4) for y, k in ((-.05, r + .02), (-.02, .2))], lambda u, k, p, n_: mz(rgb('#2a6a80'), rgb('#6cb8c0'), .3 + .3*az.random()), 'Pelo', (False, True), jit=.05)
        for i in range(8): g = 2.4*i; q = r*.80*math.sqrt((i + .5)/8); loto_p(m, V(x + math.cos(g)*q, -.02, z + math.sin(g)*q), az.uniform(.28, .46), az, i % 2 == 0)
    for a, r, h in ((.72, 28, 7.5), (.95, 30, 8.5), (-.70, 28.5, 8), (-1.0, 30, 7.2), (1.75, 19, 8), (-1.9, 19, 8.4), (2.75, 23, 9), (-2.7, 23, 8.6), (.35, 27, 9), (-.35, 27, 9.4), (1.35, 24, 9), (-1.4, 25, 9.2)): palmera(m, pt(r, a) - Y*.1, h, az)
    for a, r, h, c in ((1.25, 14.6, 3.6, ('#ff8ab4', '#fff0f6')), (-1.28, 14.8, 3.8, ('#ffd25c', '#fffbe8')), (.42, 17.5, 4.0, ('#ffd25c', '#fffbe8')), (-.42, 17.5, 4.0, ('#ff8ab4', '#fff0f6')), (2.62, 12.8, 3.4, ('#ff8ab4', '#fff0f6')), (-2.55, 13.4, 3.4, ('#ffd25c', '#fffbe8'))): franchipan(m, pt(r, a) - Y*.1, h, az, rgb(c[0]), rgb(c[1]))
    for i in range(80): g = az.uniform(0, 6.28); r = az.uniform(3.4, 12); c = pt(r, g, .012); [m.cara(*(lambda p: (p if m._normal(p)[1] > 0 else p[::-1], Y, mz(rgb('#ff8a3c') if i % 3 else rgb('#fff0dc'), rgb('#ffd27a'), az.random()), 'Pelo'))(np.array([c, c + V(math.cos(t), 0, math.sin(t))*.07 + V(-math.sin(t), 0, math.cos(t))*.03, c + V(math.cos(t), 0, math.sin(t))*.10, c + V(math.cos(t), 0, math.sin(t))*.07 - V(-math.sin(t), 0, math.cos(t))*.03]))) for t in (TAU*k/5 + i for k in range(5))]
    m.hornear_luz(dirs=30, dist=.9, minimo=.50, suelo=-9, sin_mats=('Fuego', 'Chispa', 'Sol', 'Hielo', 'HieloLuz', 'Ventana'), tinte=(1.0, .90, .86)); m.pieza('Lejos', (0, 0, 0))
    for i in range(40): g = 6.2832*i/40 + az.uniform(-.06, .06); d = az.uniform(42, 66); c = pt(d, g); h = az.uniform(6, 15)*(1 if d > 52 else .6); w = az.uniform(7, 11); m.loft([ovalo(c + Y*y, X, Z, r, r, n=9, p=2.6, fase=az.random()) for y, r in ((-2, w), (h*.5, w*.80), (h*.85, w*.55), (h, w*.2))], lambda u, k, p, n_: mz(rgb('#6a4a8a'), rgb('#d08aa8'), .25 + .5*u + .25*n_[1]), 'Pelo', jit=.03)
    for i in range(46):                                                                                                  # los farolitos de papel
        g = az.uniform(0, 6.28); d = az.uniform(18, 48); c = pt(d, g, az.uniform(6, 22)); e = az.uniform(.35, .6); m.loft([ovalo(c + Y*y*e, X, Z, r*e, r*e, n=8, p=2, fase=.5) for y, r in ((-.7, .42), (.2, .62), (.75, .48), (.85, .1))], V(1, 1, 1), 'Ventana', jit=0)
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=40, p=2) for y, k in ((-3, 90), (-1.2, 90), (-1.1, .5))], rgb('#7a6a6a'), 'Pelo', jit=.01)
    t = F.de_modelo(m); os.makedirs(os.path.dirname(sal), exist_ok=True); np.savez(sal, *t); print('templo', len(t[0]))
if __name__ == '__main__': arma(sys.argv[1] if len(sys.argv) > 1 else F.TMP + '/M/siam.npz')
