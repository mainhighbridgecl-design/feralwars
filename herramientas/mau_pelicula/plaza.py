"""El patio de tiro de la película: losas de piedra, pasto, palmeras y blancos de paja, al caer la tarde. Más apagado que los personajes."""
import math, os, random, sys
A = os.path.dirname(os.path.abspath(__file__)); H = os.path.dirname(A); sys.path[:0] = [H, H + '/esfinge_boceto']
import numpy as np, foto as F, templo as T
from prismas import *
P0, P1, P2 = rgb('#7d6a55'), rgb('#a58d6d'), rgb('#c0a783'); G0, G1 = rgb('#3f6236'), rgb('#7d9a4c'); D1, D2 = rgb('#8f8a52'), rgb('#b3a25f')
T.P0, T.P1, T.P2, T.P3 = P2, rgb('#b39b78'), P1, rgb('#6e5c49'); T.D0, T.D1, T.D2 = rgb('#d9b878'), rgb('#a99a5c'), rgb('#7c8450')
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
pt = lambda r, a, y=0.0: V(math.sin(a)*r, y, math.cos(a)*r)
def palmera(m, x, z, h, sem):
    az = random.Random(sem); g = az.uniform(0, 6.28); K = 11; P = [V(x, 0, z) + V(math.cos(g), 0, math.sin(g))*.9*(k/K)**2 + Y*h*k/K for k in range(K + 1)]
    for k in range(K): m.tubo([P[k], P[k] + (P[k + 1] - P[k])*.7, P[k + 1]], [.17 - .005*k, .20 - .006*k, .15 - .005*k], lambda u, q, c, n: mz(rgb('#4e3a28'), rgb('#8b6a45'), .4 + .5*n[1] + .2*u), 'Pelo', n=8, jit=.05)
    c = P[-1]
    for i in range(16):
        t = 2.4*i; e = az.uniform(-.1, .75); d = uni(V(math.cos(t), e, math.sin(t))); L = az.uniform(1.7, 2.4); Q = [c + d*L*u + Y*(-1.15*u*u*L*.45) for u in np.linspace(0, 1, 8)]; la = uni(np.cross(d, Y)); m.tubo(Q, [.030*(1 - .8*i_/7) for i_ in range(8)], G1, 'Pelo', n=4, jit=0)
        for j in range(1, 8):
            for sg in (1, -1): q = Q[j]; dd = uni(la*sg + (Q[j] - Q[j - 1])*1.6 - Y*.35); m.mechon(q, dd, .78*(1 - .55*abs(j/7 - .45)), .135, .012, G0, G1, arriba=Y, mat='Pelo', quilla=.4, perfil=((0, .3), (.3, 1), (1, 0)), jit=.03)
    for i in range(5): m.gema(c + V(math.cos(1.3*i)*.18, -.12, math.sin(1.3*i)*.18), Y, .09, .10, rgb('#8a4a26'), 'Pelo', n=7)
def blanco(m, x, z):
    """Un blanco de paja con sus aros y unas flechas clavadas."""
    c = V(x, 1.15, z); d = uni(V(-x, .12, -z)); s = uni(np.cross(Y, d)); u = np.cross(d, s); aro_ = lambda r, h: np.array([c + d*h + s*math.cos(t)*r + u*math.sin(t)*r for t in (6.2832*i/22 for i in range(22))]); m.loft([aro_(.70, -.16), aro_(.74, -.02), aro_(.70, .02)], lambda a, k, q, n: mz(rgb('#8f7038'), rgb('#c9a95c'), .5 + .4*n[1]), 'Pelo', jit=.05)
    for k, (r, co) in enumerate(((.66, '#e8dcc0'), (.50, '#4a7a5a'), (.34, '#e8dcc0'), (.18, '#b8402e'))): m.loft([aro_(r, .022 + .010*k), aro_(r, .034 + .010*k)], rgb(co), 'Pelo', jit=.02)
    for sg in (1, -1): m.tubo([c + s*.42*sg - u*.2 - d*.12, c + s*.62*sg - d*.10 - Y*1.15], [.045, .05], rgb('#5e4128'), 'Pelo', n=6, jit=.03)
    m.tubo([c - d*.15, c - d*.95 - Y*1.15], [.045, .05], rgb('#5e4128'), 'Pelo', n=6, jit=.03); az = random.Random(int(x*10))
    for i in range(3): p = c + d*.05 + s*az.uniform(-.35, .35) + u*az.uniform(-.35, .35); m.tubo([p, p + d*.45 + Y*.02], [.014, .014], rgb('#caa06a'), 'Pelo', n=5, jit=0); [m.mechon(p + d*(.32), uni(d + (s*math.cos(t) + u*math.sin(t))*.7), .16, .035, .004, rgb('#c23a28'), rgb('#f07a4a'), mat='Pelo', jit=0) for t in (0, 2.1, 4.2)]
def arma(sal):
    m = Modelo('Patio', 7); T.materiales(m); az = random.Random(12); m.pieza('Piso', (0, 0, 0)); ra = [0.0, .95, 2.0, 3.1, 4.2, 5.3, 6.5, 7.8]
    for i in range(len(ra) - 1):                                                                                        # losas en anillos, con pasto en las juntas
        n = 1 if i == 0 else 7 + 6*i; g0 = az.random()
        for j in range(n):
            q = .022; r0, r1 = ra[i] + q, ra[i + 1] - q; h = -.012 + az.uniform(-.010, .006); co = mz(P1, P2, az.random()*.8 + .1)
            if i == 0: tapa = np.array([pt(r1, 6.2832*k/16, h) for k in range(16)])
            else: a, b = 6.2832*(j + g0)/n, 6.2832*(j + g0 + 1)/n; K = 3; A_ = [a + q/r1 + (b - a - 2*q/r1)*k/K for k in range(K + 1)]; tapa = np.array([pt(r1, x, h) for x in A_] + [pt(r0, x, h) for x in A_[::-1]])
            if i >= 5 and az.random() < .28*(i - 4): continue                                                           # hacia afuera faltan losas y asoma el pasto
            c = tapa.mean(0); m.loft([tapa*V(1, 0, 1) - Y*.09, tapa - Y*.012, (tapa - c)*.985 + c], lambda u, k, cc, n_: mz(co, P0, .3*(n_[1] < .8)), 'Pelo', jit=.03, jit_p=.02)
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=60, p=2.0) for y, k in ((-.70, 13.0), (-.10, 12.6), (-.050, 12.3), (-.045, 6.0), (-.045, .2))], lambda u, k, c, n: mz(G0, G1, .30 + .3*u), 'Pelo', jit=.06)
    m.pieza('Matas', (0, 0, 0))
    for i in range(330):
        r = 5.6 + 6.4*az.random()**.8; a = az.uniform(0, 6.2832); p = pt(r, a, -.05); s = az.uniform(.6, 1.3)
        for j in range(4): t = az.uniform(0, 6.28); m.mechon(p + V(math.cos(t)*.04, 0, math.sin(t)*.04), uni(V(math.cos(t)*.5, 1, math.sin(t)*.5)), .26*s*az.uniform(.6, 1.1), .022, .008, G0, mz(G1, D2, az.random()*.6), mat='Pelo', dobla=V(math.cos(t), 0, math.sin(t))*.12, jit=.04)
    m.pieza('Columnas', (0, 0, 0))
    for i in range(10): a = 6.2832*(i + .5)/10; palmera(m, math.sin(a)*(10.6 + .8*(i % 2)), math.cos(a)*(10.6 + .8*(i % 2)), (4.6, 5.6, 4.0, 5.2, 4.8)[i % 5], i)
    for a, r in ((.0, 9.6), (.42, 9.9), (-.42, 9.9), (3.14, 9.6), (2.72, 9.9), (-2.72, 9.9)): blanco(m, math.sin(a)*r, math.cos(a)*r)
    for i in range(5): a = 6.2832*(i + .25)/5 + .3; T.columna(m, math.sin(a)*11.6, math.cos(a)*11.6, (2.2, 3.6, 1.6, 4.2, 2.8)[i], .42, True, i)
    m.hornear_luz(dirs=36, dist=.9, minimo=.42, suelo=-9, sin_mats=('Fuego', 'Chispa', 'Sol', 'Hielo', 'HieloLuz'), tinte=(1.0, .92, .88)); m.pieza('Lejos', (0, 0, 0))
    for i in range(40): a0, a1 = 2*math.pi*i/40, 2*math.pi*(i + 1)/40; [m.cara(np.array([(math.sin(t)*r, -.75, math.cos(t)*r) for t, r in ((a0, ri), (a0, re), (a1, re), (a1, ri))]), Y, mz(D1, D2, .35 + .2*(ri > 30)), 'Pelo') for ri, re in ((3, 26), (26, 120))]
    for i in range(16): g = 2*math.pi*i/16 + az.uniform(-.1, .1); d = az.uniform(24, 46); T.duna(m, math.sin(g)*d, math.cos(g)*d, az.uniform(10, 19), az.uniform(6, 10), az.uniform(1.6, 5.2), i)
    t = F.de_modelo(m); os.makedirs(os.path.dirname(sal), exist_ok=True); np.savez(sal, *t); print('patio', len(t[0]))
if __name__ == '__main__': arma(sys.argv[1] if len(sys.argv) > 1 else F.TMP + '/M/patio.npz')
