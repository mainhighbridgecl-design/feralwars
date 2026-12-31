"""El claro donde se filma al Labrador brujo: un círculo de piedras paradas con runas, el costillar de un perro gigante haciendo de arco, hongos que brillan, árboles torcidos con faroles y el bosque de noche."""
import math, os, random, sys
A = os.path.dirname(os.path.abspath(__file__)); H = os.path.dirname(A); sys.path[:0] = [H, H + '/esfinge_boceto', H + '/negro_pelicula', H + '/monje_pelicula']
import numpy as np, foto as F, templo as T
from prismas import *
from tejados import pt
from raton_ladron import bola, aro
import labrador_maleficios as LM, labrador_ropa as LR
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi; B = V(1, 1, 1)
P0, P1, P2 = rgb('#4a4c62'), rgb('#8488a4'), rgb('#c4c8dc'); T0, T1 = rgb('#3c3450'), rgb('#7c6c94'); H0, H1 = rgb('#8c7c64'), rgb('#f4e8cc'); G0, G1 = rgb('#24483c'), rgb('#5c9c64'); M0, M1 = rgb('#2c2034'), rgb('#6c5068')
o_ = lambda c0, c1, b=.42: (lambda u, k, p, n: mz(c0, c1, min(1, max(0, b + .40*n[1] + .22*n[2]))))
def piedra(m, c, h, w, g, az, runa=None):
    """Una piedra parada, gastada, con su runa encendida mirando al centro."""
    o, s = V(math.sin(g), 0, math.cos(g)), V(math.cos(g), 0, -math.sin(g)); inc = s*az.uniform(-.12, .12) + o*az.uniform(-.08, .04); q = lambda y, a, b: np.array([c + inc*y + Y*y + s*x*a + o*z*b for x, z in ((1, .7), (.7, 1), (-.7, 1), (-1, .7), (-1, -.7), (-.7, -1), (.7, -1), (1, -.7))])
    m.loft([q(-.2, w*1.08, w*.50), q(h*.12, w*1.02, w*.46), q(h*.55, w*.92, w*.42), q(h*.88, w*.80, w*.36), q(h, w*.45, w*.24)], o_(P0, P2, .38), 'Pelo', (False, True), jit=.07, jit_p=.02)
    for i in range(3): bola(m, c + s*w*az.uniform(-1, 1) + o*w*az.uniform(.3, .6) + Y*az.uniform(-.02, .05), (w*.30, w*.14, w*.24), o_(G0, G1), 'Pelo', n=7, jit=.12)
    if runa is not None: LM.glifo(m, runa, c + inc*h*.60 + Y*h*.60 + o*(w*.46 + .015), s, uni(Y + inc), w*.52, .014, 'RunaL', 'RunaV')
def hongo(m, c, h, az, i):
    b = c + V(az.uniform(-.06, .06), h, az.uniform(-.06, .06)); m.tubo([c, (c + b)/2 + X*.02, b], [h*.12, h*.085, h*.09], rgb('#cfc4e4'), 'Pelo', n=6, jit=.02); r = h*az.uniform(.36, .52); m.loft([ovalo(b + Y*y*r, X, Z, k*r, k*r, n=10, p=2, fase=.5) for y, k in ((-.10, .30), (-.16, .98), (.06, 1.0), (.42, .72), (.64, .30), (.70, .04))], lambda u, k, p, n: B, ('HongoV', 'HongoM', 'HongoV')[i % 3], jit=0)
    for j in range(4): a = TAU*j/4 + i; m.gema(b + V(math.cos(a)*r*.62, r*.40, math.sin(a)*r*.62), uni(V(math.cos(a), 1.1, math.sin(a))), r*.14, r*.05, B, 'RunaL', n=6)
def arbol(m, c, h, az, farol=True):
    """Un árbol pelado y torcido, con ramas como dedos."""
    g = az.uniform(0, TAU); P = [c - Y*.2]; d = uni(V(math.cos(g)*.18, 1, math.sin(g)*.18))
    for k in range(5): P.append(P[-1] + d*h*.17); d = uni(d + V(az.uniform(-.34, .34), .12, az.uniform(-.34, .34)))
    R_ = [h*.075, h*.055, h*.046, h*.038, h*.030, h*.018]; m.tubo(P, R_, o_(M0, M1), 'Pelo', n=8, jit=.06); [m.tubo([P[0] + Y*.25, P[0] + V(math.cos(a)*h*.09, .16, math.sin(a)*h*.09), P[0] + V(math.cos(a)*h*.17, .10, math.sin(a)*h*.17)], [h*.040, h*.028, h*.008], o_(M0, M1), 'Pelo', n=5, jit=.05) for a in (TAU*i/6 + g for i in range(6))]
    for i in range(9):
        k = 2 + i % 4; a = 2.4*i + g; q = P[k] if k < 6 else P[5]; e = uni(V(math.cos(a), .55 + .2*(i % 3), math.sin(a))); L = h*az.uniform(.18, .32); p1 = q + e*L*.5 + Y*L*.05; p2 = p1 + uni(e + V(az.uniform(-.5, .5), .5, az.uniform(-.5, .5)))*L*.5; m.tubo([q, p1, p2], [h*.022, h*.014, h*.003], o_(M0, M1), 'Pelo', n=5, jit=.05); [m.tubo([p1, p1 + uni(e*.6 + V(az.uniform(-.8, .8), .4, az.uniform(-.8, .8)))*L*.38], [h*.010, h*.002], o_(M0, M1), 'Pelo', n=4, jit=.05) for _ in range(2)]
        if farol and i in (1, 4, 6): f = p1 - Y*(.25 + .2*(i % 3)); m.tubo([p1, f + Y*.14], [.010, .010], M0, 'Pelo', n=4, jit=0); m.gema(f, Y, .11, .15, B, ('HongoV', 'HongoM')[i % 2], n=7); aro(m, f + Y*.02, Y, .115, .016, H1, 'Pelo', n=10, n2=4); m.gema(f + Y*.15, Y, .05, .05, H1, 'Pelo', n=6)
def costillar(m, z0, r, n=7):
    """El espinazo y las costillas del primer perro: el arco del fondo."""
    c = V(0, -.4, z0); q = lambda i: V(0, r*1.30 - .06*r*abs(i - 2), 0) + Z*(-i*r*.42)
    for i in range(n):
        k = 1 - .05*abs(i - 2); t = c + q(i); bola(m, t, (r*.13, r*.12, r*.15), o_(H0, H1), 'Pelo', n=8, jit=.06); m.mechon(t + Y*r*.08, uni(V(0, 1, -.35)), r*.30, r*.07, r*.04, H0, H1, arriba=Z, mat='Pelo', quilla=.4, jit=.03)
        for e in (1, -1): P = [t + V(e*math.sin(a)*r*1.02*k, -r*1.30*k*(1 - math.cos(a))*.52, .10*r*math.sin(a)) for a in np.linspace(0, 2.55, 10)]; m.tubo(P, [r*x for x in (.075, .080, .078, .074, .070, .064, .058, .050, .040, .014)], o_(H0, H1), 'Pelo', n=7, jit=.03)
def calavera(m, c, g, k):
    t = Modelo('t', 9); t.mats.update(m.mats)
    for n in ('Hueso', 'Sombra', 'VidW', 'VidV'): t.material(n, (1, 1, 1))
    t.pieza('c', (0, 0, 0)); f = uni(V(math.sin(g), .10, math.cos(g))); LR.craneo(t, c, f, Y, k, luz='VidV', col=lambda u, j, ce, n: mz(H0, H1, min(1, max(0, .42 + .45*n[1] + .25*float(n @ f))))); m.mats.setdefault('Hueco', dict(base=(.02, .015, .03), emis=None, fuerza=1, met=0, rug=1, alfa=1)); ca = {'Hueso': 'Pelo', 'Sombra': 'Hueco', 'VidV': 'HongoV', 'VidW': 'RunaL'}
    m.piezas[m.act]['caras'] += [[a, b, B if q == 'VidV' or q == 'VidW' else d, ca[q]] for a, b, d, q in t.piezas['c']['caras']]
def arma(sal):
    m = Modelo('Claro', 7); T.materiales(m); az = random.Random(12)
    for n, c, f in (('HongoV', (.10, .92, .30), 1.0), ('HongoM', (.42, .10, 1.0), 1.05), ('RunaL', (.60, 1.0, .62), 1.25), ('RunaV', (.10, .90, .28), 1.0), ('LunaP', (.10, .34, .18), .34)): m.material(n, tuple(x*.2 for x in c), emis=c, fuerza=f, rug=.6)
    m.pieza('Piso', (0, 0, 0)); R0 = 8.6
    for k in range(12):                                                                                                  # las losas del ruedo, con tierra y pasto entre medio
        ra, rb = 1.25 + .62*k, 1.25 + .62*(k + 1); n = 11 + 6*k
        for i in range(n):
            a, b = TAU*(i + .5*(k % 2))/n, TAU*(i + 1 + .5*(k % 2))/n; g = .035/rb; h = -.010 + az.uniform(-.022, .004); falta = az.random() < .07 + .02*k
            co = mz(G0, G1, az.uniform(.2, .6)) if falta else mz(P0, P1, az.uniform(.35, .95)); q = lambda r, t, y: V(math.sin(t)*r, y, math.cos(t)*r); t = [q(ra + .03, a + g, h), q(ra + .03, b - g, h), q(rb - .03, b - g, h), q(rb - .03, a + g, h)]; m.loft([np.array(t)*V(1, 0, 1) - Y*.12, np.array(t)], lambda u, k_, cc, n_: mz(co, P0, .35*(n_[1] < .8)), 'Pelo', (False, True), jit=.05, jit_p=.012)
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=40, p=2) for y, k in ((-.5, 34), (-.12, 33), (-.055, 9.0), (-.050, .3))], lambda u, k, p, n: mz(G0*.8, G1*.7, .35 + .3*az.random()), 'Pelo', (False, True), jit=.12)
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=36, p=2) for y, k in ((-.10, 1.22), (-.020, 1.20), (-.014, .2))], mz(P1, P2, .4), 'Pelo', (False, True), jit=.01)
    LM.media(m, Y*(-.006), Y, V(.6, 0, -.8), .95, .50, .006, 'LunaP', abre=50, K=20)                                      # la luna de piedra verde del centro
    for r in (1.22, 4.35, 7.45): aro(m, V(0, -.012, 0), Y, r, .035, mz(P0, P1, .3), 'Pelo', n=60, n2=4)
    m.pieza('Cosas', (0, 0, 0))
    for i in range(14):
        g = TAU*(i + .5)/14 + az.uniform(-.05, .05); c = pt(10.4 + az.uniform(-.3, .5), g)*V(1, 0, 1)
        if abs((g + math.pi) % TAU - math.pi) < .28: continue                                                             # del lado de la cámara queda abierto
        piedra(m, c, az.uniform(1.9, 3.3), az.uniform(.55, .78), g + math.pi, az, i % 4)
    costillar(m, -14.0, 5.2); calavera(m, V(0, 2.3, -15.8), 0.0, 5.2); [calavera(m, pt(12.2, a)*V(1, 0, 1) + Y*.34, a + math.pi + .3, .95) for a in (1.05, -1.25, 2.2, -2.5)]
    for i in range(70): g = az.uniform(0, TAU); r = az.uniform(9.4, 19); hongo(m, pt(r, g)*V(1, 0, 1) - Y*.05, az.uniform(.22, .75)*(1 if r > 11 else .7), az, i)
    for i in range(30):
        g = TAU*i/30 + az.uniform(-.07, .07); r = az.uniform(15.5, 25); c = pt(r, g)*V(1, 0, 1)
        if abs(c[0]) < 7 and c[2] < 0 and c[2] > -26: continue
        arbol(m, c - Y*.1, az.uniform(5.5, 9.5), az, i % 2 == 0)
    for i in range(170):                                                                                                 # matas de pasto
        g = az.uniform(0, TAU); r = az.uniform(8.8, 17); c = pt(r, g)*V(1, 0, 1) - Y*.05
        for j in range(3): a = 2.1*j + g; m.mechon(c + V(math.cos(a), 0, math.sin(a))*.04, uni(V(math.cos(a)*.35, 1, math.sin(a)*.35)), az.uniform(.18, .40), .045, .012, G0, mz(G0, G1, .8), arriba=V(math.cos(a), 0, math.sin(a)), dobla=V(math.cos(a), -.4, math.sin(a))*.08, mat='Pelo', quilla=.4, jit=.02, jit_p=0)
    m.hornear_luz(dirs=30, dist=.9, minimo=.50, suelo=-9, sin_mats=('HongoV', 'HongoM', 'RunaL', 'RunaV', 'LunaP'), tinte=(.88, .90, 1.0)); m.pieza('Lejos', (0, 0, 0))
    for k, (d0, d1, h0, h1, c0, c1) in enumerate(((30, 40, 7, 13, '#2a2440', '#5a5480'), (46, 60, 12, 22, '#3a3458', '#6c6896'))):          # el bosque: dos cortinas de pinos en sombra
        for i in range(64):
            g = TAU*i/64 + az.uniform(-.04, .04); d = az.uniform(d0, d1); c = pt(d, g)*V(1, 0, 1) - Y*1.0; h = az.uniform(h0, h1)
            for j in range(4): y = h*(.18 + .20*j); w = h*(.20 - .038*j); m.loft([ovalo(c + Y*yy, X, Z, r, r, n=7, p=2, fase=az.random()) for yy, r in ((y, w), (y + h*.30, w*.10))], o_(rgb(c0), rgb(c1), .34), 'Pelo', (False, True), jit=.05)
    t = F.de_modelo(m); os.makedirs(os.path.dirname(sal), exist_ok=True); np.savez(sal, *t); print('claro', len(t[0]))
if __name__ == '__main__': arma(sys.argv[1] if len(sys.argv) > 1 else F.TMP + '/M/claro_t.npz')
