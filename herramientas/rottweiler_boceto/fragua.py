"""fragua.py: el escenario del Rottweiler. La boca del horno le queda justo detrás, como un sol; por la puerta de la derecha entra la noche fría.

  estudio()                      lo que no cambia: cosas para pantera_luz.foto (se guarda en /tmp y se rearma si cambia este archivo)
  luces(k, ...), ambiente()      el fuego, la luz de adelante y la luna
  foto(W, H, cosas, cam, ...)    la foto, ya con todo eso
"""
import hashlib, math, os, pickle, random, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.environ.get("HERR", os.path.dirname(AQUI)); sys.path.insert(0, HERR)
import pantera_luz as L
import rottweiler as H, rottweiler_ropa as R, rottweiler_poses as PO
from rottweiler import V, X, Y, Z, uni, mz, c_, Modelo, suave, curva, marco, ovalo, bola, aro, disco
from PIL import Image
TMP = os.path.join(tempfile.gettempdir(), 'rottweiler'); os.makedirs(os.path.join(TMP, 'M'), exist_ok=True); os.makedirs(os.path.join(TMP, 'S'), exist_ok=True)
L.MATERIALES.update(Pelo=(.58, 0, .12, .30, .75, .30, 0, .03, 9, 0), Cuero=(.60, 0, .20, .30, .8, .05, 0, .06, 22, 0), Trufa=(.28, 0, .85, .12, 1, 0, 0, .02, 10, 0), Losa=(.50, 0, .55, .17, .9, 0, 0, .14, 4, 0), Nieve=(.75, 0, .10, .35, .6, .25, 0, .03, 6, 0)); L.PARECIDO.update(IrisMedio='Iris', IrisLuz='Iris')

P0, P1, P2, P3, P4 = c_('#90877f', '#6a625c', '#4b4541', '#34302e', '#1f1c1b')                                          # la piedra, tiznada
M0, M1, M2, M3 = c_('#b98a5a', '#80573a', '#523524', '#2f1e16')
A1, A2, A3 = c_('#8b94a3', '#565d6b', '#30343f')
CEN = V(0, 1.80, -2.55); RI, RE = 1.30, 1.72; HOLLIN = .30                                                                 # hollín: cuánto se tiznó la pared                                                                              # la boca del horno
def piedra(n, az, a=.42, calor=0.0, ho=None): return mz(mz(P4, P1, min(1, max(0, a + .42*n[1] + .16*n[2]))), V(.42, .12, .05), calor)*(1 + az.uniform(-.13, .13))*(HOLLIN if ho is None else ho)
def bloque(m, c, h, az, mat='Piedra', b=.22, calor=0.0, col=None):
    """Una piedra de canto partido, un poco torcida."""
    R_ = H.eje_giro(V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1)), math.radians(az.uniform(-1.6, 1.6))) if hasattr(H, 'eje_giro') else np.eye(3); m.caja(c, R_ @ X, R_ @ Y, R_ @ Z, h, col or (lambda u, k, cc, n: piedra(n, az, calor=calor)), mat, b=b, jit=.05)

def piso(m, az):
    m.pieza('Piso', (0, 0, 0)); z = -2.60
    while z < 4.6:
        fo = az.uniform(.46, .74); x = -6.6 + az.uniform(0, .5)
        while x < 6.6:
            an = az.uniform(.52, 1.05); cx, cz = x + an/2, z + fo/2; d = math.hypot(cx, cz + 2.4); y = az.uniform(-.014, .010); g = .014 + .006*az.random()
            q = lambda s, h: np.array([V(cx + a*(an/2 - g)*s - a*.0, h, cz + b*(fo/2 - g)*s) for a, b in ((-1, -.9), (-.92, -1), (.92, -1), (1, -.9), (1, .9), (.92, 1), (-.92, 1), (-1, .9))]); s1 = 1 - .030/max(an, fo)
            m.loft([q(1, y - .10), q(1, y - .014), q(s1, y)], lambda u, k, c, n: piedra(n, az, .10 + .10*az.random(), 0, .75), 'Losa', (False, True), jit=.05); x += an
        z += fo
    for i in range(40):                                                                                                   # abajo, donde está más caliente, las juntas al rojo
        for j in range(20): x0, z0 = -3 + i*.15, -2.6 + j*.15; d = math.hypot(x0*.8, z0 + 2.5); ca = max(0, 1 - d/2.0); m.cara(np.array([V(x0, -.045, z0), V(x0, -.045, z0 + .15), V(x0 + .15, -.045, z0 + .15), V(x0 + .15, -.045, z0)]), Y, V(1, 1, 1) if ca > .12 else V(.01, .01, .01), f'Brasa{min(4, int(ca*6))}' if ca > .12 else 'Piedra')
def pared(m, az):
    m.pieza('Pared', (0, 0, 0)); y = 0.0; f = 0
    for i in range(-15, 15):
        for j in range(14):
            x0, y0 = i*.5, j*.5; r = min(math.hypot(x0 + a - CEN[0], y0 + b - CEN[1]) for a in (0, .5) for b in (0, .5)); (r > RI + .1 and not (2.95 < x0 + .25 < 4.9 and y0 < 3.2)) and m.cara(np.array([V(x0, y0, -2.71), V(x0 + .5, y0, -2.71), V(x0 + .5, y0 + .5, -2.71), V(x0, y0 + .5, -2.71)]), Z, mz(P4, P3, az.random())*.4, 'Piedra')
    while y < 7.0:
        al = az.uniform(.26, .38); x = -7.4 + az.uniform(0, .4)
        while x < 7.4:
            an = az.uniform(.40, .86); cx, cy = x + an/2, y + al/2; r = math.hypot(cx - CEN[0], cy - CEN[1])
            if r > RE + .02 and not (3.0 < cx < 4.9 and cy < 3.3): bloque(m, V(cx, cy, -2.86 + az.uniform(-.035, .035)), (an/2 - .007, al/2 - .007, .22), az, calor=.45*max(0, 1 - (r - RE)/.7))
            x += an
        y += al
    N = 19                                                                                                                # las dovelas
    for i in range(N):
        a0, a1 = 2*math.pi*(i + .04)/N - math.pi/2, 2*math.pi*(i + .96)/N - math.pi/2; cl = i in (N//2,); ro = RE + (.16 if cl else az.uniform(-.03, .05)); ri = RI + az.uniform(-.02, .02); zf = -2.34 + (.08 if cl else az.uniform(-.03, .03)); q = lambda z, e: np.array([V(math.cos(a)*r, math.sin(a)*r, 0) + V(CEN[0], CEN[1], z) for a, r in ((a0 + e, ri + e), (mz(a0, a1, .5), ri + e*.6), (a1 - e, ri + e), (a1 - e, ro - e), (mz(a0, a1, .5), ro - e*.6), (a0 + e, ro - e))])
        m.loft([q(-3.05, 0), q(zf - .03, 0), q(zf, .022)], lambda u, k, c, n, i=i: piedra(n, az, .50, calor=.22 + .45*max(0, -float(np.dot(uni((c - CEN)*V(1, 1, 0)), n))), ho=.52), 'Piedra', jit=.06)
    c = V(CEN[0], CEN[1] + (RI + RE)/2 + .08, -2.255); R.herradura(m, R.plano(c, Z), .125, .034, alza=.02)                 # en la clave, una herradura
def horno(m, az):
    """Adentro: el fondo al rojo, los carbones y las llamas."""
    m.pieza('Horno', (0, 0, 0)); K = 44; an = lambda r, z: np.array([V(CEN[0] + math.cos(a)*r, CEN[1] + math.sin(a)*r, z) for a in np.linspace(0, 2*math.pi, K + 1)[:-1]])
    for z0, z1, r0, r1, b in ((-2.95, -3.15, RI + .02, RI - .02, .55), (-3.15, -3.40, RI - .02, RI - .06, .8), (-3.40, -3.75, RI - .06, RI - .10, 1.0)):
        A, B = an(r0, z0), an(r1, z1)
        for i in range(K): p = np.array([A[i], A[(i + 1) % K], B[(i + 1) % K], B[i]]); n = uni(V(CEN[0], CEN[1], 0) - p.mean(0)*V(1, 1, 0)); w = np.cross(p[1] - p[0], p[2] - p[0]); p = p if np.dot(w, n) > 0 else p[::-1]; y0 = p.mean(0)[1] - CEN[1]; m.cara(p, n, V(1, 1, 1), f'Fondo{int(np.clip(round(23*b*.86*math.exp(-((y0 + RI)/1.0)**2) + 1 + az.uniform(-.5, .5)), 0, 23))}')
    n_ = 48; pa = 2*RI/n_
    for i in range(n_):
        for j in range(n_):
            x0, y0 = -RI + i*pa, -RI + j*pa; r = math.hypot(x0 + pa/2, y0 + pa/2)
            if r < RI - .08: v = .92*math.exp(-((y0 + 1.15)/.98)**2)*(1 - .35*(x0/RI)**2) + .10*(1 - r/RI); m.cara(np.array([V(x0, y0, 0), V(x0 + pa, y0, 0), V(x0 + pa, y0 + pa, 0), V(x0, y0 + pa, 0)]) + V(CEN[0], CEN[1], -3.72), Z, V(1, 1, 1), f'Fondo{int(np.clip(round(23*v + az.uniform(-.5, .5)), 0, 23))}')
    for i in range(270):                                                                                                  # la cama de carbón
        x = az.uniform(-1.12, 1.12); z = az.uniform(-3.5, -2.52); s = math.sqrt(max(0, RI**2 - x*x)); h = CEN[1] - s + .06 + .36*math.exp(-(x/.62)**2)*math.exp(-((z + 3.1)/.38)**2); r = az.uniform(.050, .105); br = az.random(); m.gema(V(x, h, z), uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), r, r*.8, V(1, 1, 1) if br > .30 else mz(P4, V(0, 0, 0), .5), f'Brasa{az.choice((1, 2, 2, 3, 3, 4, 5))}' if br > .30 else 'Piedra', n=6, jit=.1)
def llamas(m, az, n=27):
    m.pieza('Llamas', (0, 0, 0))
    for i in range(n): x = (i/(n - 1)*2 - 1)*1.06 + az.uniform(-.05, .05); z = az.uniform(-3.25, -2.80); s = math.sqrt(max(0, RI**2 - x*x)); PO.lengua_fuego(m, V(x, CEN[1] - s + .22, z), uni(V(-x*.32 + az.uniform(-.1, .1), 1, .06)), (1.05 + 1.15*(1 - (x/1.10)**2))*az.uniform(.70, 1.20), .185*az.uniform(.8, 1.35), az, 3, .12)
def viga(m, a, b, h, az, tr=0):
    d = uni(np.asarray(b, float) - a); S, N = marco(d, Y); Lr = np.linalg.norm(np.asarray(b, float) - a); q = lambda t, k: R.biselada(np.asarray(a, float) + d*Lr*t, S, N, h[0]*k, h[1]*k, .22); m.loft([q(t, 1 + az.uniform(-.03, .03)) for t in np.linspace(0, 1, 9)], lambda u, k, c, n: mz(M3, M1, min(1, max(0, .30 + .40*n[1] + .22*n[2])))*(1 + az.uniform(-.16, .16)), 'Madera', jit=.08)
def utileria(m, az):
    """Lo que hay en una fragua: vigas, cadenas, herraduras, el estante, el barril del temple y el montón de carbón."""
    m.pieza('Utileria', (0, 0, 0)); viga(m, V(-7, 3.98, -2.42), V(7, 3.98, -2.42), (.20, .17), az); [viga(m, V(x, 4.24, -2.9), V(x, 4.40, 4.0), (.13, .15), az) for x in (-3.6, -1.85, 1.85, 3.6)]; [viga(m, V(x, 0, -2.40), V(x, 3.96, -2.40), (.15, .15), az) for x in (-2.35, 2.35)]
    for x in (-3.3, -2.9, -2.0, -1.62, 1.62, 1.98, 2.85): g = az.uniform(.085, .105); p = V(x, 3.98 - .17 - g*1.4, -2.20 - .02); R.herradura(m, R.plano(p, uni(V(az.uniform(-.1, .1), .05, 1)), uni(V(az.uniform(-.12, .12), 1, 0))), g, g*.27, alza=.01)
    for x, z, y1, r in ((-1.42, -.55, 2.62, .034), (1.34, -.9, 2.30, .034), (-1.72, .8, 2.95, .040), (1.80, .5, 2.75, .040), (-2.7, -1.2, 2.2, .034)):          # cadenas con ganchos
        R.cadena(m, [V(x, 4.5, z), V(x + .01, y1 + .25, z)], r, r*.36, A2); m.tubo([V(x, y1 + .25, z) + V(q[0], q[1], 0)*r*2.4 for q in ((0, 0), (0, -.9), (.55, -1.5), (1.15, -1.1), (1.2, -.5))], [r*.42, r*.46, r*.44, r*.34, r*.05], A2, 'Metal', n=7, jit=.05)
    bx, bz = 2.05, -1.62                                                                                                  # el barril del agua
    m.loft([ovalo(V(bx, y, bz), X, Z, r, r, n=20, p=2, fase=.5) for y, r in ((0, .36), (.20, .42), (.45, .44), (.70, .42), (.92, .37))], lambda u, k, c, n: mz(M3, M1, .35 + .35*max(0, n[2]) + .12*(k % 2))*(1 + az.uniform(-.10, .10)), 'Madera', (True, False), jit=.06); m.loft([ovalo(V(bx, y, bz), X, Z, r, r, n=20, p=2, fase=.5) for y, r in ((.92, .37), (.92, .32), (.80, .33))], lambda *a: M2, 'Madera', (False, False), jit=.05); m.cara(ovalo(V(bx, .84, bz), X, -Z, .335, .335, n=20, p=2, fase=.5), Y, V(.02, .035, .045), 'Charco')
    for y, r in ((.13, .405), (.34, .438), (.60, .435), (.82, .400)): m.tubo([V(bx + math.cos(a)*r, y, bz + math.sin(a)*r) for a in np.linspace(0, 2*math.pi, 25)], [.022]*25, A2, 'Metal', n=6, tapas=(False, False), jit=.04)
    R.hacha.__wrapped__ if hasattr(R.hacha, '__wrapped__') else None
    for i in range(150):                                                                                                  # el carbón, en el rincón
        a, r = az.uniform(0, 6.28), abs(az.gauss(0, .36)); p = V(-2.15 + math.cos(a)*r, max(0, .50 - r*.72) + az.uniform(-.03, .04), -1.55 + math.sin(a)*r*.8); s = az.uniform(.045, .100); m.gema(p, uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), s, s*.8, mz(P4, V(.006, .006, .008), az.random()), 'Laca', n=6, jit=.15)
    sx, sz = -3.45, -2.30                                                                                                 # el estante de las herramientas
    for y in (1.05, 1.75, 2.45): viga(m, V(sx - .85, y, sz), V(sx + .85, y, sz), (.10, .035), az)
    for i, x in enumerate(np.linspace(-.7, .7, 5)): p = V(sx + x, 1.70, sz + .13); m.tubo([p, p - Y*.46], [.020, .024], M1, 'Madera', n=6, jit=.05); m.caja(p - Y*.50, X, Y, Z, (.095, .048, .046), A2, 'Metal', b=.3, jit=.05)
def noche(m, az):
    """La puerta de la derecha: afuera es de noche, está nevando y se ven los techos del pueblo."""
    m.pieza('Afuera', (0, 0, 0)); c0, c1, c2 = c_('#2c4a86', '#16264f', '#0a1230'); x0, x1, z = 2.4, 6.2, -5.4
    for j in range(12): y0, y1 = j*.36, (j + 1)*.36; v = j/11; m.cara(np.array([V(x0, y0, z), V(x1, y0, z), V(x1, y1, z), V(x0, y1, z)]), Z, V(1, 1, 1), f'Cielo{j}')
    for x, w, h, zz in ((3.1, .55, .95, -4.6), (3.95, .62, 1.18, -4.9), (4.75, .50, .85, -4.4)):
        m.caja(V(x, h/2, zz), X, Y, Z, (w*.5, h/2, .3), V(.028, .030, .055), 'Piedra', b=.05); m.loft([np.array([V(x - w*.62, h - .02, zz + .36), V(x + w*.62, h - .02, zz + .36), V(x + w*.62, h - .02, zz - .3), V(x - w*.62, h - .02, zz - .3)]), np.array([V(x - w*.58, h + .42, zz + .04), V(x + w*.58, h + .42, zz + .04), V(x + w*.58, h + .42, zz), V(x - w*.58, h + .42, zz)])], lambda u, k, c, n: V(.55, .62, .78) if n[1] > .2 and k == 0 else V(.16, .05, .05), 'Nieve', jit=.05); m.caja(V(x, h*.55, zz + .31), X, Y, Z, (.075, .10, .01), V(1, 1, 1), 'Llama1', b=.05)
    m.cara(np.array([V(2.4, .0, -2.7), V(2.4, .02, z), V(6.2, .02, z), V(6.2, .0, -2.7)]), Y, V(.62, .70, .86), 'Nieve')
def materiales(m):
    H.materiales(m); R.materiales_ropa(m)
    for n in ('Piedra', 'Losa', 'Madera', 'Charco', 'Laca', 'Nieve'): m.material(n, (.5, .5, .5), rug=.8)
    for i in range(24): v = i/23; m.material(f'Fondo{i}', (0, 0, 0), emis=tuple(mz(mz(V(.045, .006, .004), V(.62, .075, .008), min(1, v*2)), V(1.25, .52, .10), max(0, v*2 - 1))), fuerza=1.0)
    for j in range(12): m.material(f'Cielo{j}', (0, 0, 0), emis=tuple(mz(V(.060, .110, .260), V(.012, .022, .075), j/11)), fuerza=1.0)
def estudio(sin=()):
    k = hashlib.md5(open(__file__, 'rb').read() + open(os.path.join(HERR, 'rottweiler_poses.py'), 'rb').read()[:0]).hexdigest()[:10]; r = TMP + f'/M/fragua_{k}_{"-".join(sin)}.pkl'
    if not os.path.exists(r):
        R.pal('superior'); m = Modelo('Fragua', 9); materiales(m); az = random.Random(20)
        for n, f in (('piso', piso), ('pared', pared), ('horno', horno), ('llamas', llamas), ('utileria', utileria), ('noche', noche)): n in sin or f(m, az)
        c = L.de_mundo(m); pickle.dump((c.T, c.C, c.E, c.M, c.nombres), open(r, 'wb'))
    return L.Cosas(*pickle.load(open(r, 'rb')))
def aire(n=160, sem=4, x=2.2, z=(-2.0, 2.2), y=(.1, 3.9), k=1.0):
    """Las chispas que suben con el calor."""
    m = Modelo('Aire', 3); materiales(m); m.pieza('Aire', (0, 0, 0)); az = random.Random(sem)
    for _ in range(n): p = V(az.gauss(0, x*.5), az.uniform(*y), az.uniform(*z)); d = uni(V(az.uniform(-.8, .8), az.uniform(.3, 1.2), az.uniform(-.5, .5))); m.gema(p, d, az.choice((.004, .006, .006, .009))*k, az.uniform(.012, .034)*k, V(1, 1, 1), f'Brasa{az.choice((3, 4, 4, 5, 6))}', n=4, jit=0)
    return L.de_mundo(m)
def gira_(q, g): a = math.radians(g); return (q[0]*math.cos(a) + q[2]*math.sin(a), q[1], -q[0]*math.sin(a) + q[2]*math.cos(a))
def luces(fuego=1.0, frente=1.0, luna=1.0, brasa=1.0, gira=0.0): return [L.farol(gira_((0, 1.55, -2.20), gira), tuple(np.array([24., 8.2, 1.9])*fuego), .70), L.farol(gira_((-1.15, .8, -1.9), gira), tuple(np.array([5., 1.7, .4])*fuego), .30), L.farol(gira_((1.15, .8, -1.9), gira), tuple(np.array([5., 1.7, .4])*fuego), .30), L.farol((-1.9, 3.0, 2.9), tuple(np.array([13.5, 10.6, 7.8])*frente), .42), L.farol((2.5, 2.7, -.75), tuple(np.array([3.4, 7.0, 15.])*luna), .40), L.farol((-2.5, 2.5, -.9), tuple(np.array([1.6, 3.2, 7.0])*luna), .35), L.farol((.4, .22, 1.7), tuple(np.array([1.1, .36, .07])*brasa), .12)]
def ambiente(k=1.0): return L.ambiente(tuple(np.array([.050, .048, .070])*k), tuple(np.array([.085, .062, .062])*k), tuple(np.array([.075, .040, .026])*k))
def camara(dist, mira, alt=2.0, giro=0.0):
    a, g = math.radians(alt), math.radians(giro); d = V(math.sin(g)*math.cos(a), math.sin(a), math.cos(g)*math.cos(a)); f = -d; r = uni(np.cross(f, Y)); return np.asarray(mira, float) + d*dist, r, np.cross(r, f), f
def de_pose(pose, giro=0.0, x=(0, 0, 0), k=1.0, re=False):
    """El personaje en una postura, ya con su material; se guarda para no rearmarlo."""
    h = hashlib.md5(b''.join(open(os.path.join(HERR, q), 'rb').read() for q in ('rottweiler.py', 'rottweiler_ropa.py', 'rottweiler_poses.py'))).hexdigest()[:10]; r = TMP + f'/M/{pose}_{h}.pkl'
    if re or not os.path.exists(r): c = L.de_mundo(H.construir(pose, 0)); pickle.dump((c.T, c.C, c.E, c.M, c.nombres), open(r, 'wb'))
    c = L.Cosas(*pickle.load(open(r, 'rb'))); a = math.radians(giro); return c.corrida(x, np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]), k)
def foto(W, H_, cosas, cam, fov=30, muestras=32, lz=None, amb=None, **k):
    CI = L.Cosas(np.array([[(-90, -40, -60), (90, -40, -60), (90, 60, -60)], [(-90, -40, -60), (90, 60, -60), (-90, 60, -60)]]), np.zeros((2, 3)), np.tile([.006, .006, .010], (2, 1)), np.zeros(2, int), ['Base']); return L.foto(W, H_, cosas, cam, fov=fov, luces=lz or luces(), amb=amb if amb is not None else ambiente(), muestras=muestras, cielo=CI, **k)
if __name__ == '__main__':
    e = float(sys.argv[2]) if len(sys.argv) > 2 else .35; im = foto(int(1600*e), int(2240*e), [estudio(), aire(), de_pose(sys.argv[1], 8)], camara(8.2, (0, 1.42, 0), 0), 31, 24); Image.fromarray(im).save(sys.argv[3] if len(sys.argv) > 3 else '/tmp/perros/fragua.jpg', quality=92)
