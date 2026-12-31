"""puerta.py: su secreto. La puerta de una casa sin leña, una noche de helada. Donde él se acuesta, la nieve se derrite.

  estudio(), luces(), ambiente()   lo mismo que en fragua.py, para la escena de noche
"""
import hashlib, os, pickle, random, math
import numpy as np
from fragua import *
import fragua as FR
PX, PZ_ = .95, -.62                                                                                                       # dónde está la puerta
W0, W1, W2 = c_('#e6dccb', '#c9bca8', '#a1937f'); S0, S1, S2 = c_('#ffffff', '#dfe8fa', '#a9bbe0')
def alto_nieve(x, z):
    """La altura de la nieve: montones contra la pared y un hoyo seco alrededor de él."""
    d = math.hypot((x - PX)/1.45, (z - .35)/1.18); h = .15 + .05*math.sin(x*1.7 + .4) + .04*math.sin(z*2.3 + x) + .16*math.exp(-((z + .55)/.30)**2) + .035*max(0, -x - 1); return h*suave((d - .92)/.42) - .06*(1 - suave((d - .80)/.25))
def casa(m, az):
    m.pieza('Casa', (0, 0, 0)); z = PZ_; vi = lambda a, b, h: FR.viga(m, a, b, h, az)
    for i in range(-14, 16):                                                                                              # el zócalo de piedra
        for j in range(2): x = i*.42 + (.2 if j else 0); abs(x - PX) > .62 and FR.bloque(m, V(x, .14 + j*.26, z + .02), (.200, .120, .12), az, col=lambda u, k, c, n: FR.piedra(n, az, .45, 0, .8))
    nx, ny = 58, 17; GX = [[(-6.2 + 13.2*i/nx + az.uniform(-.06, .06), .50 + 3.3*j/ny + az.uniform(-.05, .05), az.uniform(-.010, .010)) for i in range(nx + 1)] for j in range(ny + 1)]      # el revoque, a mano y con sus bultos
    for j in range(ny):
        for i in range(nx):
            q = [V(x, y, z + dz) for x, y, dz in (GX[j][i], GX[j][i + 1], GX[j + 1][i + 1], GX[j + 1][i])]; c = sum(q)/4
            if abs(c[0] - PX) < .50 and c[1] < 2.05 or abs(c[0] - (PX + 1.72)) < .34 and 1.10 < c[1] < 1.90: continue
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])): t = np.array(t); n = uni(np.cross(t[1] - t[0], t[2] - t[0])); m.cara(t, n, mz(W1, W2, .35 + .30*az.random() + .25*max(0, 1 - (c[1] - .5)/.7))*.52, 'Piedra')
    for x in (-5.4, -3.9, -2.4, -1.0, PX - .70, PX + .70, PX + 2.35, PX + 3.8): vi(V(x, .46, z + .05), V(x, 3.3, z + .05), (.095, .06))
    for y in (.52, 2.22, 3.10): vi(V(-6, y, z + .06), V(7, y, z + .06), (.09, .07)) if y > 1 else (vi(V(-6, y, z + .06), V(PX - .66, y, z + .06), (.08, .06)), vi(V(PX + .66, y, z + .06), V(7, y, z + .06), (.08, .06)))
    for a, b in ((-3.9, -2.4), (-1.0, PX - .70), (PX + 3.8, PX + 2.35)): vi(V(a, .60, z + .045), V(b, 2.14, z + .045), (.075, .05))
    n = 7                                                                                                                 # la puerta de tablas
    for i in range(n): x = PX - .54 + (i + .5)*1.08/n; m.caja(V(x, 1.06, z + .01 + az.uniform(-.006, .006)), X, Y, Z, (1.08/n/2 - .007, 1.02, .035), lambda u, k, c, nn: mz(M3, M1, .34 + .26*nn[2])*(1 + az.uniform(-.14, .14)), 'Madera', b=.2, jit=.08)
    for y in (.62, 1.62): m.caja(V(PX - .10, y, z + .060), X, Y, Z, (.42, .038, .010), A3, 'Metal', b=.3); [R.remache(m, V(PX - .46 + i*.14, y, z + .070), Z, .014, .010, A2) for i in range(6)]
    aro(m, V(PX + .40, 1.10, z + .085), Z, .055, .012, A1, n=16, n2=6); disco(m, V(PX + .40, 1.155, z + .060), Z, .035, .012, A3, n=12); m.caja(V(PX, .030, z + .048), X, Y, Z, (.50, .010, .004), V(1, 1, 1), 'Llama0', b=.1)      # la aldaba y la luz por debajo
    for sx in (1, -1): vi(V(PX + sx*.60, .02, z + .06), V(PX + sx*.60, 2.16, z + .06), (.075, .085))
    vi(V(PX - .74, 2.18, z + .07), V(PX + .74, 2.18, z + .07), (.10, .10)); m.caja(V(PX, .025, z + .30), X, Y, Z, (.80, .045, .26), lambda u, k, c, nn: FR.piedra(nn, az, .4, 0, .7), 'Losa', b=.2)
    wx, wy = PX + 1.72, 1.50                                                                                              # la ventana, con quien mira desde adentro
    for i in range(10):
        for j in range(12): x0, y0 = wx - .40 + i*.08, wy - .45 + j*.075; v = math.exp(-(((x0 + .04 - wx)/.38)**2 + ((y0 + .04 - wy + .12)/.42)**2)); m.cara(np.array([V(x0, y0, z - .06), V(x0 + .08, y0, z - .06), V(x0 + .08, y0 + .075, z - .06), V(x0, y0 + .075, z - .06)]), Z, V(1, 1, 1), f'Vela{int(np.clip(round(7*v), 0, 7))}')
    g = V(.012, .008, .010); c = V(wx - .215, wy - .255, z - .045); m.loft([ovalo(c + Y*y, X, Z, r, .01, n=14, p=2, fase=.5) for y, r in ((-.24, .17), (-.13, .145), (-.075, .092), (-.03, .110), (.03, .128), (.09, .114), (.130, .075))], g, 'Piedra')      # un gato chico
    for sx in (1, -1): m.loft([np.array([c + V(sx*x + dx, y, dz) for dx, dz in ((-w, 0), (w, 0), (0, .008))]) for x, y, w in ((.070, .082, .046), (.088, .150, .022), (.098, .192, .003))], g, 'Piedra')
    [m.gema(c + V(sx*.045, .035, .014), Z, .0125, .004, V(1, 1, 1), 'Vela7', n=8) for sx in (1, -1)]
    for x in (wx - .43, wx, wx + .43): vi(V(x, wy - .50, z + .03), V(x, wy + .50, z + .03), (.030 if x == wx else .045, .035))
    for y in (wy - .50, wy, wy + .50): vi(V(wx - .46, y, z + .03), V(wx + .46, y, z + .03), (.026 if y == wy else .045, .035))
    for sx in (1, -1): m.caja(V(wx + sx*.70, wy, z + .055), X, Y, Z, (.215, .50, .022), lambda u, k, c, nn: mz(V(.05, .11, .12), V(.10, .21, .22), .4 + .4*nn[2]), 'Madera', b=.15, jit=.08); [m.caja(V(wx + sx*.70, wy + y, z + .082), X, Y, Z, (.19, .030, .010), M2, 'Madera', b=.2) for y in (-.34, .34)]
    m.loft([ovalo(V(x, wy - .47, z + .11), Y, Z, .055*k, .10*k, n=10, p=2.2, fase=.5) for x, k in ((wx - .52, .3), (wx - .42, .9), (wx - .1, 1.1), (wx + .2, .95), (wx + .44, .9), (wx + .53, .3))], S1, 'Nieve', jit=.04)
    for i in range(-15, 17):                                                                                              # el alero nevado, con carámbanos que se derriten sobre él
        x = i*.42; m.loft([ovalo(V(x + dx, 3.42 + .02*math.sin(i*2.1), z + .55), Y, Z, a, b, n=10, p=2.3, fase=.5) for dx, a, b in ((-.22, .10, .50), (-.08, .13, .60), (.08, .13, .60), (.22, .10, .50))], lambda u, k, c, nn: mz(S2, S0, .5 + .5*nn[1]), 'Nieve', jit=.03)
        for k in range(2): xx = x + az.uniform(-.18, .18); L_ = az.uniform(.10, .34)*(.35 if abs(xx - PX) < .9 else 1); m.loft([ovalo(V(xx, 3.33 - L_*t, z + 1.02), X, Z, r, r, n=6, p=2, fase=.5) for t, r in ((0, .030), (.4, .020), (1, .002))], S1, 'Hielo', jit=.04)
    vi(V(-6.5, 3.22, z + .92), V(7.5, 3.22, z + .92), (.06, .06))
def nieve(m, az):
    m.pieza('Nieve', (0, 0, 0)); pa = .16; xs = np.arange(-7.0, 7.4, pa); zs = np.arange(PZ_ - .1, 4.8, pa); P = np.array([[V(x + az.uniform(-.045, .045), alto_nieve(x, z) + az.uniform(-.010, .010), z + az.uniform(-.045, .045)) for x in xs] for z in zs])
    for i in range(len(zs) - 1):
        for j in range(len(xs) - 1):
            a, b, c, d = P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]
            for t in ((a, d, c), (a, c, b)):
                q = np.array(t); n = np.cross(q[1] - q[0], q[2] - q[0]); n = uni(n if n[1] > 0 else -n); y = q[:, 1].mean()
                if y > -.02: m.cara(q if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), n) > 0 else q[::-1], n, mz(S2, S0, min(1, .45 + .55*n[1]))*.92, 'Nieve')
    z = PZ_ + .3
    while z < 2.4:                                                                                                        # el empedrado que quedó seco
        fo = az.uniform(.20, .28); x = PX - 2.1
        while x < PX + 2.1:
            an = az.uniform(.20, .36); cx, cz = x + an/2, z + fo/2
            if alto_nieve(cx, cz) < .08: h = az.uniform(-.012, .012); q = lambda s, y: np.array([V(cx + a*(an/2 - .012)*s, y, cz + b*(fo/2 - .012)*s) for a, b in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))]); m.loft([q(1, -.12), q(1, h - .020), q(.86, h)], lambda u, k, c, n: FR.piedra(n, az, .32, .10, .85), 'Losa', (False, True), jit=.05)
            x += an
        z += fo
    m.cara(np.array([V(-7, -.05, -1), V(-7, -.05, 5), V(8, -.05, 5), V(8, -.05, -1)]), Y, V(.012, .011, .013), 'Piedra')
def huellas(m, az):
    """Vino caminando desde la izquierda, y cada pisada derritió la nieve hasta el piso."""
    m.pieza('Huellas', (0, 0, 0))
    for i in range(7):
        u = i/6; x, zz = mz(-5.6, -.95, u), mz(2.7, 1.15, u) + (.17 if i % 2 else -.17); di = uni(V(1, 0, -.33)); s = np.cross(Y, di)
        for dx, dy, r in ((0, -.055, .098), (-.128, .085, .042), (-.046, .148, .046), (.046, .148, .046), (.128, .085, .042)):
            c = V(x, 0, zz) + s*dx + di*dy; an = np.linspace(0, 2*math.pi, 13)[:-1]; O_ = [V(q[0], 3, q[2]) for k in (1.10, .90, .45, .02) for q in (c + s*math.cos(t)*r*k + di*math.sin(t)*r*k*1.1 for t in an)]; h = m.pegar(['Nieve'], O_, [-Y]*len(O_)); P = [np.array(q[0]) + Y*.009 for q in h]
            m.loft([np.array(P[k*12:k*12 + 12]) for k in range(4)], lambda u_, k, cc, n: S2*.46 if k == 0 else V(.075, .085, .135), 'Nieve', (False, False), jit=.03, jit_p=0)          # pegada a la nieve, siga la lomada que siga
from chapas import superficie
def pueblo(m, az):
    """Al fondo a la izquierda, la calle: más casas a oscuras."""
    m.pieza('Pueblo', (0, 0, 0))
    for i in range(170): x, y = az.uniform(-9, 9), az.uniform(3.4, 7.5); m.gema(V(x*2.6, y*2.0 - 1, -9), Z, az.choice((.012, .018, .026)), .01, V(1, 1, 1), 'Estrella', n=5)
def cosas_suyas(m, az, hachas=True):
    """Las hachas apoyadas en la pared y el atado de leña que les deja."""
    m.pieza('Suyas', (0, 0, 0)); R.pal('superior'); z = PZ_ + .22
    if hachas: R.hacha(m, V(PX - .98, .62, z + .02), uni(V(.10, -1, .26)), uni(V(-.55, .1, .83)), 1.20, 'HachaA', 0.0, 0); R.hacha(m, V(PX - 1.42, .60, z + .10), uni(V(.05, -1, .22)), uni(V(-.2, .1, .97)), 1.20, 'HachaB', 0.0, 1)
    m.en('Suyas'); c = V(PX + .98, .20, z + .16); ej = uni(V(1, 0, .28)); s = np.cross(ej, Y)
    for x, y, r, L_ in ((-.10, 0, .058, .27), (.02, .0, .062, .29), (.14, .01, .056, .26), (-.05, .10, .055, .28), (.08, .10, .058, .27), (.01, .19, .052, .26)): q = lambda t, k: ovalo(c + s*x + Y*y + ej*L_*t, s, Y, r*k, r*k*.94, n=9, p=2.2, fase=.5); m.loft([q(-1, .93), q(-.96, 1), q(-.3, .96), q(.4, 1.03), q(.96, 1), q(1, .93)], lambda u, k, cc, n: M0 if k < 0 else mz(M3, M1, .35 + .4*max(0, n[1]))*(1 + az.uniform(-.2, .2)), 'Madera', jit=.09)
    for t in (-.42, .42): R.cuerda(m, [c + ej*.29*t + s*(.02 + .185*math.cos(a)) + Y*(.085 + .165*math.sin(a)) for a in np.linspace(0, 2*math.pi, 23)], .016, *c_('#d8b98a', '#9a7648'))
def materiales_noche(m):
    materiales(m); m.material('Estrella', (0, 0, 0), emis=(.75, .85, 1.0), fuerza=.9); m.material('Hielo', (.5, .5, .5), rug=.2)
    for i in range(8): m.material(f'Vela{i}', (0, 0, 0), emis=tuple(mz(V(.60, .16, .02), V(1.5, .82, .26), i/7)), fuerza=1.0)
L.MATERIALES.update(Hielo=(.15, 0, .9, .06, 1, 0, 0, .02, 5, .4))
def estudio(hachas=True):
    k = hashlib.md5(b''.join(open(os.path.join(AQUI, q), 'rb').read() for q in ('puerta.py', 'fragua.py'))).hexdigest()[:10]; r = TMP + f'/M/puerta_{k}{"" if hachas else "_sin"}.pkl'
    if not os.path.exists(r):
        R.pal('superior'); m = Modelo('Puerta', 9); materiales_noche(m); az = random.Random(20)
        for f in (casa, nieve, huellas, pueblo): f(m, az)
        cosas_suyas(m, az, hachas)
        c = L.de_mundo(m); pickle.dump((c.T, c.C, c.E, c.M, c.nombres), open(r, 'wb'))
    return L.Cosas(*pickle.load(open(r, 'rb')))
def copos(n=420, sem=2):
    m = Modelo('Copos', 3); m.material('Copo', (.9, .9, .9), emis=(.30, .34, .44), fuerza=1.0); m.pieza('C', (0, 0, 0)); az = random.Random(sem)
    for _ in range(n):
        p = V(az.uniform(-5.5, 5.5), az.uniform(.1, 4.2), az.uniform(-.1, 4.2)); d = math.hypot(p[0] - PX, p[2] - .3)
        if d < 1.3 and p[1] < 2.6: continue
        r = az.choice((.007, .009, .012, .016)); m.gema(p, uni(V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))), r, r*.7, V(1, 1, 1), 'Copo', n=5, jit=0)
    return L.de_mundo(m)
def luces_noche(k=1.0): return [L.sol(-58, 40, tuple(np.array([.15, .25, .56])*k), 5), L.farol((PX + 1.72, 1.45, PZ_ + .55), (3.4, 1.5, .36), .32), L.farol((PX, .52, .95), (2.6, .74, .11), .26), L.farol((PX - .1, 1.25, .95), (1.0, .30, .045), .20), L.farol((PX - 1.2, 2.3, 3.4), (3.4, 3.3, 3.9), .5)]
def ambiente_noche(): return L.ambiente((.010, .019, .054), (.018, .029, .068), (.022, .029, .052))
def vapor(k=1.0): return L.nubes([(V(PX + x, y, zz), r, 'cfd6ea', .10*k) for x, y, zz, r in ((-1.05, .35, .9, .55), (-.75, .75, .4, .5), (1.05, .35, .9, .55), (.85, .8, .35, .5), (-.35, .30, 1.5, .5), (.45, .28, 1.5, .5), (-.95, 1.25, .1, .45), (.95, 1.35, .05, .42))])
if __name__ == '__main__':
    e = float(sys.argv[1]); im = FR.foto(int(2304*e), int(860*e), [estudio(), copos(), de_pose('duerme', 0, (PX, .0, .02))], camara(8.0, (-.15, 1.22, 0), 3), 20.5, 24, lz=luces_noche(), amb=ambiente_noche(), extra=vapor()); Image.fromarray(im).save(sys.argv[2], quality=93)
