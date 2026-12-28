"""orilla.py: el escenario del Golden Retriever, la orilla de un lago con el sol bajo. Todo facetado, como los personajes.

  lejos()     los cerros del otro lado, con su bosque y la bruma
  lago()      el agua: turquesa, con el camino que hace el sol
  orilla()    el suelo donde está parado: pasto, arena mojada, juncos, nenúfares, el muelle y el sauce
  fondo()     todo junto, ya guardado para las fotos de foto.py
"""
import math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.path.dirname(AQUI); sys.path[:0] = [HERR, os.path.join(HERR, 'maine_coon_hembra_boceto')]
import foto as F
from prismas import *
from raton_ladron import bola, disco, cuerda
F.TMP = os.path.join(os.path.dirname(F.TMP), 'golden_boceto'); [os.makedirs(os.path.join(F.TMP, q), exist_ok=True) for q in 'MS']
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
c_ = lambda *h: [rgb(q) for q in h]
PASTO = c_('#dbe07c', '#a5c258', '#6f9a45', '#456f3a'); ARENA = c_('#f4dcae', '#d8b482', '#a67f58', '#6f5442'); AGUA = c_('#e9fff8', '#8fe6dc', '#3fb9c0', '#1f8099', '#155a78'); CERRO = c_('#9fd08e', '#5fa886', '#3a8079', '#2b5f6c'); HOJA = c_('#e4ec92', '#a9cf5c', '#6fa648', '#3f7a42', '#28563a'); PALO = c_('#c79a6a', '#96694a', '#694634', '#432c26'); PIEDRA = c_('#c2c8c4', '#949f9f', '#68777d', '#465560'); FLOR = c_('#fff7ea', '#ffd9e6', '#f79ab8', '#ffd564')
NIVEL = -.20                                                                                                            # dónde está el agua; él pisa en 0

def ruido(P, semilla, f=1.0):
    az = np.random.default_rng(semilla); q = np.zeros(len(P)); a = 1.0
    for o in range(5): g = az.uniform(0, 2*math.pi, 3); k = f*(1.9**o); q += a*sum(np.sin(P[:, 0]*k*math.cos(t) + P[:, 1]*k*math.sin(t) + az.uniform(0, 6.28)) for t in g)/3; a *= .52
    return q
def malla(xs, zs, alto, semilla=1, tiembla=.32):
    """Triángulos de un terreno, con los nudos corridos al azar para que no se note la cuadrícula."""
    az = np.random.default_rng(semilla); Xg, Zg = np.meshgrid(xs, zs); dx, dz = xs[1] - xs[0], zs[1] - zs[0]; Xg = Xg + az.uniform(-tiembla, tiembla, Xg.shape)*dx; Zg = Zg + az.uniform(-tiembla, tiembla, Zg.shape)*dz; H = alto(np.stack([Xg.ravel(), Zg.ravel()], 1)).reshape(Xg.shape); P = np.stack([Xg, H, Zg], 2); a, b, c, d = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]; al = az.random(a.shape[:2]) < .5
    T1 = np.where(al[..., None, None], np.stack([a, d, c], 2), np.stack([a, d, b], 2)); T2 = np.where(al[..., None, None], np.stack([a, c, b], 2), np.stack([b, d, c], 2)); return np.concatenate([T1.reshape(-1, 3, 3), T2.reshape(-1, 3, 3)]).astype(np.float32)
def normal(T): n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = n/np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True)); return n*np.where(n[:, 1:2] < 0, -1, 1)
def lista(T, C, E=None, M=None): return tuple(np.asarray(q, np.float32) for q in (T, C, np.zeros_like(C) if E is None else E, np.zeros(len(T)) if M is None else M))
def junta(*L): return tuple(np.concatenate([q[i] for q in L]) for i in range(4))
mez = lambda a, b, t: a + (b - a)*t

BRUMA = rgb('cfe6e2'); SOL_X = .23                                                                                     # el sol: un poco a la derecha, bajo
LOMAS = ((-34, -62, 9.5, 26), (-12, -70, 13.5, 24), (14, -72, 10.0, 24), (37, -64, 14.0, 27), (62, -76, 17, 30), (-64, -74, 17, 32), (-22, -50, 3.2, 17), (25, -50, 3.0, 18), (2, -54, 2.2, 16))
def lejos():
    def alto(P):
        h = np.full(len(P), -1.5)
        for i, (x, z, a, w) in enumerate(LOMAS): d = P - np.array([x, z]); q = np.hypot(d[:, 0], d[:, 1]*1.3)/w; h = np.maximum(h, a*np.clip(1 - q*q, 0, 1)**1.15 - .6)
        return h + ruido(P, 5, .20)*.7
    T = malla(np.arange(-84, 85, 1.7), np.arange(-90, -33, 1.7), alto, 3); n = normal(T); c = T.mean(1); az = np.random.default_rng(8); t = np.clip(.45 + .55*n[:, 0:1] + .30*n[:, 2:3] + az.uniform(-.22, .22, (len(T), 1)), 0, 1); C = mez(CERRO[3], CERRO[0], t); d = np.hypot(c[:, 0]*.5, c[:, 2]); k = (np.clip((d - 34)/50, 0, 1)[:, None]**.8*.44 + np.clip((1.2 - c[:, 1])/4, 0, 1)[:, None]*.22).clip(0, .8); L = [lista(T, C*.58*(1 - k) + BRUMA*k*.80)]
    m = Modelo('Bosque', 6); m.material('Lejos', (.60, .60, .60), rug=1.0); m.pieza('B', (0, 0, 0)); rz_ = random.Random(6)                # el bosque del otro lado
    for i in range(520):
        x = rz_.uniform(-46, 46); z = -39 - rz_.random()**2.2*24; y = float(alto(np.array([[x, z]]))[0])
        if y < -.9: y = -.5
        s = rz_.uniform(.55, 1.15)*(1 if y < 2.5 else .72); k = min(.40, .04 + (-z - 38)/80)
        if rz_.random() < (.45 if y < 1.2 else 1): m.loft([ovalo(V(x, y + s*h, z), X, Z, s*r, s*r, n=7, fase=rz_.random()) for h, r in ((.1, .50), (.7, .46), (1.6, .26), (2.7, .02))], lambda u, q, cc, nn, k=k: mz(mz(HOJA[4], CERRO[1], min(1, max(0, .45 + .5*nn[0] + .3*nn[1]))), BRUMA*1.25, k), 'Lejos', jit=.05)
        else: bola(m, V(x, y + s*.9, z), (s*.80, s*.75, s*.7), lambda u, q, cc, nn, k=k: mz(mz(HOJA[4], HOJA[2], min(1, max(0, .40 + .5*nn[0] + .35*nn[1]))), BRUMA*1.25, k), 'Lejos', n=8, jit=.05)
    return junta(*L, F.de_modelo(m))

def lago():
    L = []
    for xs, zs, f, a, s in ((np.arange(-17, 17.1, .30), np.arange(-14, -.7, .30), 1.35, .030, 11), (np.arange(-62, 63, 1.5), np.arange(-60, -12.5, 1.1), .55, .070, 12)):
        T = malla(xs, zs, lambda P: NIVEL + a*ruido(P, s, f), s, .34); n = normal(T); c = T.mean(1); az = np.random.default_rng(s); d = -c[:, 2:3]; le = np.clip(d/46, 0, 1)**.55; p = np.clip(.42 + (3.6 if s == 11 else 4.6)*n[:, 2:3] + 2.4*n[:, 0:1] + az.uniform(-.16, .16, (len(T), 1)), 0, 1)
        C = np.where(p < .5, mez(AGUA[4], AGUA[2], p*2), mez(AGUA[2], AGUA[1], p*2 - 1)); C = mez(C, rgb('a8e2de'), le*.55); o = np.clip(1 - (d - 1.0)/2.2, 0, 1)*.55; C = mez(C, ARENA[1]*.9, o*.5)
        w = np.abs(c[:, 0] - (.2 - c[:, 2]*SOL_X))/(.7 + .11*d[:, 0]); g = (az.random(len(T)) < .62*np.exp(-w*w*1.3)*np.clip((d[:, 0] - 3.2)/3.5, 0, 1))*(p[:, 0] > .35); E = np.zeros_like(C); E[g] = np.array([1.0, .74, .38])*(.40 + .60*az.random((int(g.sum()), 1))); L.append(lista(T, C*.50, E))
    return junta(*L)

BORDE = lambda x: -1.30 - .16*math.sin(x*1.3 + .4) - .10*math.sin(x*2.9)
def suelo_alto(x, z):
    r = math.hypot(x*.9, z + .1); lom = .060*float(ruido(np.array([[x, z]]), 21, 1.3)[0])*min(1, max(0, (r - .95)/1.2)); b = BORDE(x); return lom - .62*max(0, min(1, (b + .55 - z)/1.4))**1.5 - max(0, r - 4.2)**2*.03 + .05*max(0, abs(x) - 1.6)

def junco(m, p, h, az, puro=True):
    g = V(az.uniform(-.10, .10), 0, az.uniform(-.06, .06)); m.tubo([p, p + Y*h*.5 + g*h*.3, p + Y*h + g*h], [.011, .010, .007], HOJA[3], n=5)
    if puro: q = p + Y*h + g*h; u = uni(Y + g); m.loft([ovalo(q + u*y, X, Z, r, r, n=7) for y, r in ((-.17, .010), (-.155, .026), (-.02, .027), (0, .012), (.07, .003))], lambda u_, k, c, n: PALO[2] if u_ < .75 else PALO[1], jit=.06)
    for i in range(3): a = az.uniform(0, 6.28); d = V(math.cos(a), 0, math.sin(a)*.6); m.mechon(p + d*.02, uni(Y + d*az.uniform(.12, .30)), h*az.uniform(.70, 1.10), .022, .006, HOJA[3], HOJA[1], arriba=d, dobla=tuple(d*.55 - Y*.12), quilla=.4, perfil=((0, .7), (.4, 1), (.8, .55), (1, .04)))
def mata(m, x, z, az, n=6, h=.16):
    y = suelo_alto(x, z) - .01
    for i in range(n): a = az.uniform(0, 6.28); d = V(math.cos(a), 0, math.sin(a)); m.mechon(V(x, y, z) + d*az.uniform(0, .035), uni(Y + d*az.uniform(.2, .6)), h*az.uniform(.6, 1.2), .016, .005, PASTO[3 if i % 3 else 2], PASTO[0 if i % 2 else 1], arriba=d, dobla=tuple(d*.4 - Y*.1), quilla=.4, perfil=((0, .8), (.4, 1), (.8, .55), (1, .04)))
def florcita(m, x, z, az, col, k=1.0):
    y = suelo_alto(x, z); h = az.uniform(.10, .20)*k; c = V(x + az.uniform(-.03, .03), y + h, z); m.tubo([V(x, y - .01, z), c], [.006, .005], HOJA[3], n=4); u = uni(V(az.uniform(-.3, .3), .8, .6)); s = uni(np.cross(u, X)); w = np.cross(s, u)
    for i in range(5): t = 2*math.pi*i/5; e = s*math.cos(t) + w*math.sin(t); m.mechon(c, uni(e + u*.25), .052*k, .020*k, .006, col, FLOR[0], arriba=u, quilla=.3, perfil=((0, .3), (.5, 1), (.85, .75), (1, .2)))
    m.gema(c + u*.004, u, .014*k, .010*k, FLOR[3], 'Pelo', n=6)
def roca(m, c, r, az):
    n = 8; K = [1 + az.uniform(-.2, .2) for _ in range(n)]; fa = az.random(); q = lambda y, k: np.array([c + V(math.cos(t)*r[0]*k*K[i], y*r[1], math.sin(t)*r[2]*k*K[i]) for i, t in enumerate(2*math.pi*(j + fa)/n for j in range(n))]); m.loft([q(-.5, .92), q(-.05, 1.04), q(.42, .90), q(.78, .60), q(.94, .26)], lambda u, k, cc, nn: mz(HOJA[3], HOJA[1], az.random()) if nn[1] > .74 and u > .55 else mz(PIEDRA[3], PIEDRA[0], min(1, max(0, .36 + .45*nn[1] + .25*nn[0] + az.uniform(-.1, .1)))), jit=.07)
def nenufar(m, x, z, az, r=.20, flor=False):
    c = V(x, NIVEL + .035, z); g = az.uniform(0, 6.28); P = [c + V(math.cos(t), 0, math.sin(t))*r for t in np.linspace(g + .22, g + 6.06, 13)]; m.loft([np.array([c - Y*.008] + [p - Y*.012 for p in P]), np.array([c + Y*.004] + [p + Y*.012 for p in P])], lambda u, k, cc, n: mz(HOJA[3], HOJA[1], az.random()) if n[1] > .5 else HOJA[4], jit=.03)
    if flor:
        for j, (n, el, L) in enumerate(((8, .35, .13), (7, .9, .115), (5, 1.7, .09))):
            for i in range(n): t = 2*math.pi*(i + .5*(j % 2))/n; e = V(math.cos(t), 0, math.sin(t)); m.mechon(c + Y*.02 + e*.012, uni(e + Y*el), L, .032, .010, FLOR[2], FLOR[0], arriba=Y, quilla=.4, perfil=((0, .4), (.45, 1), (.8, .7), (1, .05)))
        m.gema(c + Y*.07, Y, .022, .03, FLOR[3], 'Pelo', n=7)

def muelle(m, x0, z0, gir, largo=5.2):
    """Tablas viejas sobre pilotes: de ahí se tira al agua."""
    az = random.Random(5); a = math.radians(gir); f = V(math.sin(a), 0, -math.cos(a)); s = V(math.cos(a), 0, math.sin(a)); c = V(x0, .16, z0); n = int(largo/.23)
    for i in range(n):
        if az.random() < .05: continue
        m.caja(c + f*(i*.23) + Y*az.uniform(-.008, .008), uni(s + f*az.uniform(-.03, .03)), Y, f, (.52*az.uniform(.94, 1.05), .024, .103), lambda u, k, cc, nn, t=az.random(): mz(PALO[2], PALO[0], min(1, max(0, .30 + .35*nn[1] + .35*t))), b=.15, jit=.06)
    for i in range(5):
        for sg in (1, -1): p = c + f*(.15 + i*1.22) + s*sg*.50; h = .38 if i % 2 == 0 or i == 4 else .02; m.tubo([p - Y*.8, p + Y*h], [.062, .056], lambda u, k, cc, nn: mz(PALO[3], PALO[1], min(1, max(0, .45 + .4*nn[0] + .3*nn[1]))), n=8); h > .1 and m.loft([ovalo(p + Y*(h - y), X, Z, r, r, n=8) for y, r in ((.14, .062), (.12, .070), (.07, .070), (.05, .062))], FLOR[0], jit=.05)
    for sg in (1, -1): cuerda(m, [c + f*.15 + s*sg*.5 + Y*.27, c + f*1.37 + s*sg*.5 + Y*.12, c + f*2.59 + s*sg*.5 + Y*.27, c + f*3.8 + s*sg*.5 + Y*.12, c + f*5.03 + s*sg*.5 + Y*.27], .020, ARENA[0], ARENA[2], n=5)

def sauce(m, c, h, az, ramas=15, fin=None):
    """El sauce de la orilla: las ramas le caen como el pelo a él."""
    c = np.asarray(c, float); m.tubo([c - Y*.2, c + V(.06, h*.25, 0), c + V(-.05, h*.5, .04), c + V(.05, h*.78, 0)], [h*.075, h*.055, h*.050, h*.035], lambda u, k, cc, n: mz(PALO[3], PALO[1], min(1, max(0, .40 + .35*n[0] + .30*n[2]))), n=9, jit=.07)
    for i in range(ramas):
        a = 2*math.pi*i/ramas + az.uniform(-.2, .2); d = V(math.cos(a), 0, math.sin(a)); r = h*az.uniform(.22, .52); o = c + Y*h*az.uniform(.62, .80); t = c + d*r*.62 + Y*h*az.uniform(.90, 1.06); e = c + d*r + Y*h*az.uniform(.80, .94); m.tubo([o, mz(o, t, .6) + Y*h*.04, t, e], [.045*h/3, .034*h/3, .022*h/3, .012*h/3], PALO[2], n=5, jit=.06)
        for j in range(5):
            p = mz(mz(o, t, .7), e, j/4) + V(az.uniform(-.12, .12), 0, az.uniform(-.12, .12))*h*.4; L = h*az.uniform(.34, .72); K = 9; sw = V(az.uniform(-.05, .05), 0, az.uniform(-.03, .03)); Q = [p + d*L*.10*math.sin(k/K*2) - Y*L*k/K + sw*L*(k/K)**2 for k in range(K + 1)]; m.tubo(Q, [.006*h/3]*(K + 1), HOJA[3], n=4, jit=0)
            for k in range(1, K + 1):
                for s_ in (1, -1): e_ = V(math.cos(k*2.1 + j), 0, math.sin(k*2.1 + j))*s_; m.mechon(Q[k], uni(-Y + e_*.62), h*.066*az.uniform(.8, 1.2), h*.0125, h*.004, HOJA[3 if (k + j) % 3 else 2], HOJA[0 if (i + k) % 3 == 0 else 1], arriba=e_, quilla=.4, perfil=((0, .4), (.4, 1), (.8, .55), (1, .04)))

def orilla(pies=((.37, .20), (-.39, .10)), sin=()):
    m = Modelo('Orilla', 9); az = random.Random(9); m.material('Pelo', (.60, .60, .60), rug=.9); m.pieza('Todo', (0, 0, 0))
    for x, z, a, b, c in ((-2.45, -1.55, .42, .34, .34), (-2.95, -1.15, .26, .22, .24), (2.30, -1.70, .46, .42, .36), (2.85, -1.30, .28, .24, .26), (1.60, -2.15, .24, .20, .22), (-1.45, -2.30, .20, .16, .18), (3.5, .3, .34, .22, .30), (-3.6, .2, .36, .24, .30)): roca(m, V(x, suelo_alto(x, z) - .02, z), (a, b, c), az)
    for x, z in ((-2.0, -1.72), (-1.78, -1.95), (-2.2, -2.05), (-1.95, -2.3), (-3.3, -1.7), (-3.5, -2.0), (1.95, -1.9), (2.12, -2.15), (1.78, -2.35), (2.45, -2.3), (3.2, -1.9), (3.45, -2.2), (3.0, -2.4), (4.1, -1.9), (4.4, -2.4), (-4.2, -2.2)):
        for i in range(3): junco(m, V(x + az.uniform(-.14, .14), max(NIVEL - .1, suelo_alto(x, z)) - .02, z + az.uniform(-.12, .12)), az.uniform(.75, 1.35), az, i < 2)
    for x, z, r, fl in ((-1.1, -3.0, .22, 1), (-.72, -3.35, .17, 0), (-1.45, -3.5, .20, 0), (1.15, -3.3, .22, 0), (1.55, -3.05, .18, 1), (1.6, -3.9, .24, 0), (.55, -4.3, .22, 1), (-.4, -4.6, .18, 0), (2.7, -4.2, .24, 1), (3.1, -3.6, .2, 0), (-2.6, -4.6, .22, 0)): nenufar(m, x, z, az, r, fl)
    if 'muelle' not in sin: muelle(m, -2.55, -1.75, -17)
    if 'sauce' not in sin: sauce(m, V(4.35, suelo_alto(4.35, -2.5), -3.0), 4.6, az, 16); sauce(m, V(-6.6, -.1, -4.6), 4.4, random.Random(3), 13)
    n = 0
    while n < 300:
        a, r = az.uniform(0, 6.28), az.uniform(.85, 4.4); x, z = r*math.cos(a), r*math.sin(a)*.92
        if z < BORDE(x) + .16: continue
        mata(m, x, z, az, 5, az.uniform(.07, .19)*(1 if r > 1.3 else .55)); n += 1
    n = 0
    while n < 64:
        a, r = az.uniform(0, 6.28), az.uniform(1.15, 4.0); x, z = r*math.cos(a), r*math.sin(a)*.9
        if z < BORDE(x) + .30: continue
        florcita(m, x, z, az, FLOR[2] if n % 3 == 0 else FLOR[1] if n % 3 == 1 else FLOR[3], az.uniform(.8, 1.2)); n += 1
    for i in range(70):                                                                                                 # piedritas en la arena mojada
        x = az.uniform(-4, 4); z = BORDE(x) + az.uniform(-.45, .12); s = az.uniform(.018, .055); m.gema(V(x, suelo_alto(x, z) + s*.2, z), uni(V(az.uniform(-.2, .2), 1, az.uniform(-.2, .2))), s*1.4, s*.6, mz(PIEDRA[2], ARENA[0], az.random()), 'Pelo', n=7, h2=s*.2)
    m.hornear_luz(dirs=26, dist=.6, suelo=-9); R = F.de_modelo(m)
    T = malla(np.arange(-7.4, 7.5, .17), np.arange(-3.2, 6.4, .17), lambda P: np.array([suelo_alto(*q) for q in P]), 4); n = normal(T); c = T.mean(1); q = np.random.default_rng(6); u = q.uniform(0, 1, (len(T), 1)); b = np.array([BORDE(x) for x in c[:, 0]]); h = np.clip((c[:, 2] - b - .02 + q.uniform(-.10, .10, len(T)))/.22, 0, 1)[:, None]; mo_ = np.clip((b - c[:, 2] + .10)/.30, 0, 1)[:, None]
    A = mez(mez(ARENA[1], ARENA[0], u), ARENA[2], mo_*.8); G = mez(PASTO[2], PASTO[1], np.clip(.15 + u*.75 + 2.2*(n[:, 0:1]*-.4), 0, 1)); C = mez(A, G, h); so = np.ones((len(T), 1))
    for x0, z0 in pies: so *= 1 - .50*np.exp(-(((c[:, 0] - x0)/.26)**2 + ((c[:, 2] - z0)/.32)**2))[:, None]
    return junta(R, lista(T, C*.47*so))

def fondo(pies=True, sin=()):
    r = F.TMP + f"/M/orilla{'' if pies else '_sp'}{''.join('_' + s for s in sin)}.npz"
    if not os.path.exists(r): np.savez(r + '.tmp.npz', *junta(orilla(((.37, .20), (-.39, .10)) if pies else (), sin), lago(), lejos())); os.replace(r + '.tmp.npz', r)
    return F.abre(r)

def aire(n, semilla=3, caja_=((-3.4, 3.4), (.10, 3.8), (-3.0, 1.8)), k=1.0):
    """Pelusas y semillas que brillan a contraluz, y unas hojitas."""
    az = random.Random(semilla); m = Modelo('Aire', 3); m.material('Pelusa', (.3, .3, .2), emis=(1.0, .86, .50), fuerza=.95); m.material('Pelo', (.60, .60, .60)); m.pieza('A', (0, 0, 0))
    for i in range(n):
        p = V(*(az.uniform(a, b) for a, b in caja_))
        if i % 7 == 0: d = uni(V(az.uniform(-1, 1), az.uniform(-.5, .5), az.uniform(-1, 1))); m.mechon(p, d, .085*k, .022*k, .006, HOJA[2], HOJA[0], arriba=uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), quilla=.5, perfil=((0, .3), (.45, 1), (.8, .6), (1, .05)))
        else: r = az.uniform(.005, .012)*k; m.gema(p, Y, r, r*1.3, V(1, 1, 1), 'Pelusa', n=4, jit=0, jit_p=0)
    return F.de_modelo(m)

def cielo(sol=(SOL_X, .135, -1)):
    s = np.array(sol, float); s /= np.linalg.norm(s); A, M, B, P, C = [rgb(x) for x in ('2f7fc4', '86cbe6', 'ffe9c4', '9fd6d6', 'fff0c4')]
    def f(d):
        e = d[:, 1:2]; a = np.clip((e + .01)/.20, 0, 1); a = a*a*(3 - 2*a); b = np.clip((e - .10)/.52, 0, 1); b = b*b*(3 - 2*b); c = B*(1 - a) + M*a; c = c*(1 - b) + A*b; c = np.where(e < -.03, P, c); x = np.arctan2(d[:, 0], -d[:, 2])[:, None]                       # nubes en capas, de borde quebrado
        for y0, h, fr, fa, k in ((.175, .030, 5.0, .4, .55), (.255, .040, 3.6, 2.1, .50), (.36, .050, 2.7, 4.0, .42)): o = y0 + .012*np.sin(x*fr*3.1 + fa); w = h*np.clip(.25 + .75*np.sin(x*fr + fa)+ .16*np.sin(x*fr*2.7 + fa*2) + .08*np.sin(x*fr*7.1 + fa), 0, 1); q = np.clip((w - np.abs(e - o)*np.where(e < o, 2.2, 1.0))/.008, 0, 1); lu = np.clip((e - o)/h + .55, 0, 1); c = c*(1 - q*k) + (rgb('ffd9b0')*(1 - lu) + rgb('fffaf0')*lu)*q*k
        g = np.clip((d*s).sum(1, keepdims=True), 0, 1); return (c + C*(g**10*.16 + g**160*.26)).astype(np.float32)
    return f

def luces(clave=-34, el=40, k=1.0, contra=1.0, az_sol=160):
    L = F.luz; return dict(luces=[L(clave, el, 'fff1d6', 2.15*k, True, espec=.5, deja=.10), L(az_sol, 22, 'ffcf8a', 1.8*contra, True, espec=.5), L(az_sol + 46, 36, 'ffe0b0', .85*contra, solo=True), L(clave + 105, 12, 'b8e4ee', .62*k, solo=True)], cielo='bfe0f4', cielo_e=.68, suelo='b9c596', suelo_e=.46, borde='ffeed0', borde_e=.34, refleja='eef8ff', refleja_e=1.0)
NIEBLA = ('cfe9e4', 12.0, 60.0, .26)
if __name__ == '__main__':                                                                                              # una mirada al lugar, con él puesto
    f = [a for a in sys.argv[1:]]; fo = fondo(); c = [(fo, 0), (aire(150), 0)] + ([(F.pon(F.abre(F.TMP + f'/M/{f[0]}.npz'), 12), 1)] if f else [])
    F.foto(c, dict(giro=0, alt=2, dist=8.2, mira=(0, 1.3, 0), fov=30), 900, 1100, luces(), ss=1, fondo=cielo(), abre=1.6, centro=(0, 1.2, 0), radio=3.4, niebla=NIEBLA, glow=.55, satura=1.08).save('/tmp/orilla.jpg', quality=90)
