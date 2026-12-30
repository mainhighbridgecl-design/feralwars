"""La caja de música por dentro: donde ella baila en lugar de la muñequita. La tapa abierta, forrada en raso acolchado, y un tocador de tres espejos con sus ampolletas.

Los espejos no muestran el cuarto: muestran dónde cree ella que está bailando. El de la Clériga, una feria de noche con su noria; el de la Maga, un lago mitad fuego y mitad
hielo; el de la Arquera, un bosque con luna. Y en los tres se la ve a ella de espaldas, con su llave.

  caja()        tapa, espejos, piso de terciopelo, la maquinita, las joyas. Devuelve triángulos para foto.py
  plato()       el plato que gira, con un pentagrama en espiral
  toma(...)     la foto: espejo = cuál queda detrás (-1 el del bosque, 0 el de la feria, 1 el del lago)
"""
import math, os, random, sys
import numpy as np
import comun as C; F = C.F
sys.path.append(os.path.join(C.HERR, 'angora_boceto'))
from capilla import moldura, estrella_, disco_, hoja_, copo_, llama_, cristal_, caras_2d, junta
from prismas import *
from placas import linea, _partes
from raton_ladron import bola, aro
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity
from shapely.prepared import prep
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
ZM = -2.75                                                    # el plano de los espejos
ESP = (dict(t='bosque', x=-3.75, a=1.20, b=1.72, y=2.12), dict(t='feria', x=0.0, a=1.60, b=2.06, y=2.36), dict(t='lago', x=3.75, a=1.20, b=1.72, y=2.12))
hx = lambda *c: [rgb(q) for q in c]
RA = hx('#e07ea4', '#c25a86', '#9a3f6c', '#6c2852', '#42173a')                                                            # el raso de la tapa
OR = rgb('#e8a93a')
os.makedirs(os.path.join(C.TMP, 'M'), exist_ok=True)
class Papel:
    """Dibujos planos con luz propia, uno delante del otro, como un teatro de papel."""
    def __init__(s): s.T, s.C, s.E = [], [], []
    def pon(s, t, c, e=None): s.T.append(np.asarray(t, float)); s.C.append(np.asarray(c, float)); s.E.append(np.zeros(3) if e is None else np.asarray(e, float))
    def forma(s, P, z, col, k=1.0, dx=0.0):
        """col: color, o función (x, y) -> color. k: cuánta luz propia."""
        for g in _partes(P):
            for t in caras_2d(g, z, dx): c = col(*t.mean(0)[:2]) if callable(col) else np.asarray(col, float); s.pon(t, c*.10, c*k)
    def grilla(s, x0, x1, y0, y1, z, n, m_, col, dx=0.0, k=1.0):
        xs, ys = np.linspace(x0, x1, n + 1), np.linspace(y0, y1, m_ + 1)
        for i in range(n):
            for j in range(m_):
                a, b, c, d = ((xs[i] + dx, ys[j], z), (xs[i + 1] + dx, ys[j], z), (xs[i + 1] + dx, ys[j + 1], z), (xs[i] + dx, ys[j + 1], z))
                for t in (((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))): t = np.array(t); u = t.mean(0); q = col(u[0] - dx, u[1]); s.pon(t, q*.10, q*k)
    def triangulos(s): return np.array(s.T, np.float32), np.array(s.C, np.float32), np.array(s.E, np.float32), np.zeros(len(s.T), np.float32)
def grada(P, u):
    """Un degradé por paradas [(u, color)]."""
    return np.array([np.interp(u, [q[0] for q in P], [q[1][i] for q in P]) for i in range(3)])

# ------------------------------------------------------------------------------ lo que se ve en cada espejo
def feria(p, dx):
    """Para la Clériga: la feria de noche. La noria queda justo detrás de su cabeza."""
    az = random.Random(5); G_ = [(0, rgb('#e86a9c')), (.16, rgb('#8c3f9e')), (.42, rgb('#3a2f94')), (1, rgb('#10154a'))]; p.grilla(-6, 6, -1.6, 8.4, -13.0, 26, 22, lambda x, y: grada(G_, (y + .4)/7.0)*az.uniform(.94, 1.06)*.52, dx)
    for _ in range(90): x, y = az.uniform(-5, 5), az.uniform(1.6, 7.6); p.forma(estrella_(x, y, az.uniform(.03, .10), 4, .32), -12.9, rgb('#fff3c4'), az.uniform(.5, 1.2), dx)
    c, r, z = V(0, 3.12, 0), 2.10, -9.2; q = lambda a, k=1.0: (c[0] + math.sin(a)*r*k, c[1] + math.cos(a)*r*k)                                                                    # la noria
    p.forma(disco_(0, c[1], r*1.02, 72).difference(disco_(0, c[1], r*.965, 72)), z, rgb('#ffc24a'), .62, dx); p.forma(disco_(0, c[1], r*.60, 60).difference(disco_(0, c[1], r*.575, 60)), z, rgb('#ff86b2'), .55, dx)
    for i in range(16):
        a = 2*math.pi*i/16; n = (math.cos(a), -math.sin(a)); A_, B_ = q(a, .10), q(a, .98); w = .017; p.forma(Polygon([(A_[0] + n[0]*w, A_[1] + n[1]*w), (B_[0] + n[0]*w, B_[1] + n[1]*w), (B_[0] - n[0]*w, B_[1] - n[1]*w), (A_[0] - n[0]*w, A_[1] - n[1]*w)]), z - .02, rgb('#c48ae0'), .40, dx)
        for k_, col in ((.985, '#fff0b0'), (.59, '#ffd0e4'), (.80, '#bfe0ff')): p.forma(disco_(*q(a, k_), .040, 8), z + .02, rgb(col), 1.5, dx)
        if i % 2 == 0: x, y = q(a, 1.0); co = hx('#4d8dff', '#ff6f9d', '#ffc04a', '#58d0b0')[i//2 % 4]; p.forma(Polygon([(x - .17, y - .10), (x + .17, y - .10), (x + .12, y - .34), (x - .12, y - .34)]), z + .04, co, .58, dx); p.forma(Polygon([(x - .20, y - .08), (x + .20, y - .08), (x, y + .08)]), z + .05, mz(co, V(1, 1, 1), .5), .66, dx)
    for s_ in (1, -1): p.forma(Polygon([(s_*.06, c[1]), (s_*.14, c[1]), (s_*1.20, -.9), (s_*1.06, -.9)]), z - .04, rgb('#7a4fb4'), .40, dx)
    p.forma(estrella_(0, c[1], .34, 8, .55), z + .06, rgb('#ffe58c'), 1.1, dx)
    for x0, w, h, co in ((-2.9, 1.5, 1.5, 0), (2.9, 1.5, 1.7, 1), (-1.75, .95, 1.05, 2), (1.80, 1.0, .95, 0), (-4.3, 1.3, 1.2, 1), (4.4, 1.3, 1.1, 2)):                                       # las carpas a rayas
        col = (hx('#4d7ee0', '#e8f0ff'), hx('#e0588a', '#fff0f4'), hx('#e8a040', '#fff4d8'))[co]
        for i in range(6):
            u0, u1 = -1 + i/3, -1 + (i + 1)/3; p.forma(Polygon([(x0 + w*.5*u0, -.4), (x0 + w*.5*u1, -.4), (x0 + w*.5*u1*.96, h*.52), (x0 + w*.5*u0*.96, h*.52)]), -8.6, col[i % 2], .34, dx); p.forma(Polygon([(x0 + w*.60*u0, h*.50), (x0 + w*.60*u1, h*.50), (x0, h)]), -8.55, col[i % 2], .44, dx)
        p.forma(Polygon([(x0, h - .03), (x0 + .24, h + .10), (x0, h + .20)]), -8.5, rgb('#ffcf5a'), .7, dx)
    for k in range(3):                                                                                                 # guirnaldas de luces
        for i in range(30): t = i/29; x = -4.2 + 8.4*t; y = 4.75 - .5*k - .62*math.sin(math.pi*((t*3 + .33*k) % 1)); p.forma(disco_(x, y, .034, 7), -7.4 + .1*k, (rgb('#ffe9a0'), rgb('#ff9ec0'), rgb('#a8d4ff'))[(i + k) % 3], 1.4, dx)
    p.grilla(-6, 6, -2.4, -.38, -8.4, 16, 5, lambda x, y: mz(rgb('#5a2a78'), rgb('#2a174e'), (-.38 - y)/2)*az.uniform(.8, 1.1)*.42, dx)
def lago(p, dx):
    """Para la Maga: un lago partido en dos. A un lado (el de su ojo ámbar, a la derecha de quien mira) arde el sol; al otro, luna y hielo."""
    az = random.Random(7); A_ = [(0, rgb('#ffd27a')), (.25, rgb('#ff7a3a')), (.6, rgb('#b02a50')), (1, rgb('#4a1450'))]; B_ = [(0, rgb('#c8f0ff')), (.25, rgb('#4aa0e8')), (.6, rgb('#2a4cb0')), (1, rgb('#141c5c'))]
    def cielo(x, y): u = min(1, max(0, (y - .5)/6.0)); k = min(1, max(0, .5 + x*3.2)); return (grada(B_, u)*(1 - k) + grada(A_, u)*k)*az.uniform(.93, 1.07)*.56
    p.grilla(-6, 6, .5, 8.4, -13.0, 40, 22, cielo, dx)
    c, r = (0, 3.20), 1.25                                                                                              # medio sol y media luna, detrás de su cabeza
    for i in range(13): a = math.radians(6 + 14*i); L = r*(1.95 if i % 2 else 1.55); w = .085; p.forma(Polygon([(c[0] + math.sin(a - w)*r*1.06, c[1] + math.cos(a - w)*r*1.06), (c[0] + math.sin(a)*L, c[1] + math.cos(a)*L), (c[0] + math.sin(a + w)*r*1.06, c[1] + math.cos(a + w)*r*1.06)]), -11.6, rgb('#ffb03a') if i % 2 else rgb('#ff7a2c'), .80, dx)
    D = disco_(*c, r, 64); p.forma(D.intersection(box(0, -9, 9, 9)), -11.5, lambda x, y: mz(rgb('#fff0a8'), rgb('#ffae3a'), min(1, math.hypot(x - c[0], y - c[1])/r)), .95, dx); p.forma(D.intersection(box(-9, -9, 0, 9)), -11.5, lambda x, y: mz(rgb('#f4fbff'), rgb('#a8d6ff'), min(1, math.hypot(x - c[0], y - c[1])/r)), .74, dx)
    for x, y, q in ((-.55, 3.5, .20), (-.85, 2.9, .14), (-.35, 2.65, .11)): p.forma(disco_(x, y, q, 14), -11.45, rgb('#8fc0f0'), .62, dx)
    for i in range(11): x = -5.6 + .52*i + az.uniform(-.1, .1); h = az.uniform(1.0, 2.5)*(1.25 if i < 6 else .75); p.forma(cristal_(x, .4, h, az.uniform(.34, .60), az.uniform(-9, 9)), -10.6 + .02*i, lambda a, b, h=h: mz(rgb('#3f7cd0'), rgb('#dff6ff'), min(1, max(0, (b - .4)/h))), .52, dx)
    for i in range(11): x = .40 + .52*i + az.uniform(-.1, .1); h = az.uniform(1.1, 2.4)*(1.25 if i > 4 else .75); p.forma(llama_(x, .4, h, az.uniform(.5, .8), 1 if i % 2 else -1), -10.6 + .02*i, lambda a, b, h=h: mz(rgb('#ffd860'), rgb('#e8401c'), min(1, max(0, (b - .4)/h))), .72, dx)
    for i in range(30): x, y = az.uniform(-5, -.3), az.uniform(1.0, 6.5); p.forma(copo_(x, y, az.uniform(.05, .12), az.uniform(0, 60)), -9.8, rgb('#ffffff'), .85, dx); x = az.uniform(.3, 5); p.forma(estrella_(x, y, az.uniform(.03, .08), 4, .5), -9.8, rgb('#ffd05a'), 1.3, dx)
    def agua(x, y): k = min(1, max(0, .5 + x*3.2)); f = .55 + .45*math.sin(y*26 + math.sin(x*3)*1.5); return (mz(rgb('#123a8a'), rgb('#9adcff'), f*.55)*(1 - k) + mz(rgb('#7a1a3a'), rgb('#ffb04a'), f*.62)*k)*.52
    p.grilla(-6, 6, -2.6, .5, -10.0, 46, 26, agua, dx)
def bosque(p, dx):
    """Para la Arquera: el bosque de noche, con la luna entera entre los troncos."""
    az = random.Random(9); G_ = [(0, rgb('#9adfb0')), (.25, rgb('#3f9a8a')), (.6, rgb('#1f5470')), (1, rgb('#122a4c'))]; p.grilla(-6, 6, -2, 8.4, -13.0, 26, 22, lambda x, y: grada(G_, (y - .2)/6.0)*az.uniform(.93, 1.07)*.44, dx)
    p.forma(disco_(.10, 3.28, 2.05, 60), -12.6, rgb('#7fd0c0'), .40, dx); p.forma(disco_(.10, 3.28, 1.52, 60), -12.5, lambda x, y: mz(rgb('#fffbe6'), rgb('#e8f0b8'), min(1, math.hypot(x - .1, y - 3.28)/1.5)), .86, dx); [p.forma(disco_(x, y, q, 14), -12.45, rgb('#cfe0a8'), .70, dx) for x, y, q in ((-.5, 3.8, .26), (.7, 2.9, .20), (.3, 4.1, .14), (-.3, 2.5, .17))]
    for z, col, k, n, w0 in ((-11.6, '#2c6a68', .34, 9, .22), (-10.4, '#1f4c50', .30, 7, .32), (-9.0, '#14333a', .26, 5, .46)):                                                    # troncos y copas, tres capas
        for i in range(n):
            x = (i - (n - 1)/2)*(11/n) + az.uniform(-.3, .3)
            if abs(x) < .75: x = math.copysign(.95, x or 1)
            w = w0*az.uniform(.8, 1.2); p.forma(Polygon(linea([(x - w*.9, -2.4), (x - w*.42, .6), (x - w*.36, 3.0), (x - w*.5 - .1, 7.8), (x + w*.5 + .1, 7.8), (x + w*.36, 3.0), (x + w*.42, .6), (x + w*.9, -2.4)], cerrada=True, n=3)).buffer(0), z, rgb(col), k*2.0, dx)
        for i in range(34):
            x = az.uniform(-5.4, 5.4); y = az.uniform(4.6, 6.6) + .5*abs(x)*(-.28) + (.4 if abs(x) < 1.6 else 0); p.forma(hoja_(x, y, az.uniform(0, 360), az.uniform(.5, .9), az.uniform(.14, .24)), z + .05 + .001*i, mz(rgb(col), rgb('#6fd07a'), az.uniform(.10, .45)), k*2.1, dx)
    for i in range(46): x = az.uniform(-5, 5); p.forma(hoja_(x, az.uniform(-.9, .1), az.uniform(-35, 35), az.uniform(.5, 1.1), az.uniform(.07, .13)), -8.4 + .002*i, mz(rgb('#1f6a48'), rgb('#8fdc70'), az.uniform(.1, .7)), .50, dx)
    for i in range(34): p.forma(disco_(az.uniform(-3, 3), az.uniform(.2, 4.6), az.uniform(.020, .042), 7), -8.2, rgb('#e8ff9a'), 1.5, dx)
    p.grilla(-6, 6, -2.6, -.5, -8.3, 12, 5, lambda x, y: rgb('#0f3438')*az.uniform(.8, 1.2)*.5, dx)
MUNDOS = dict(feria=feria, lago=lago, bosque=bosque)

# ------------------------------------------------------------------------------ la caja
def oval(e, k=0.0, n=72): return Polygon([(e['x'] + (e['a'] + k)*math.cos(t), e['y'] + (e['b'] + k)*math.sin(t)) for t in np.linspace(0, 2*math.pi, n + 1)[:-1]])
def acolchado(p, hue):
    """El raso de la tapa: rombos inflados con un botón de oro en cada punta."""
    W, H, n = .96, 1.22, 6; no = prep(hue); az = random.Random(4); B = []
    f = lambda u, v: V((u + v)/2*W, (u - v)/2*H + 3.0, ZM - .10 + .20*(abs(math.sin(math.pi*u)*math.sin(math.pi*v)))**.52)
    for i in range(-15, 16):
        for j in range(-15, 16):
            c = f(i + .5, j + .5)
            if not (-7.8 < c[0] < 7.8 and -.8 < c[1] < 7.9): continue
            q = f(i, j)
            if not no.contains(Point(q[0], q[1])): B.append(q)
            k0 = az.uniform(.92, 1.08); G_ = [[f(i + a/n, j + b/n) for b in range(n + 1)] for a in range(n + 1)]
            for a in range(n):
                for b in range(n):
                    for t in ((G_[a][b], G_[a + 1][b], G_[a + 1][b + 1]), (G_[a][b], G_[a + 1][b + 1], G_[a][b + 1])):
                        t = np.array(t); m_ = t.mean(0)
                        if no.contains(Point(m_[0], m_[1])): continue
                        h = (m_[2] - ZM + .10)/.20; p.pon(t, mz(RA[3], RA[0], h**1.4)*k0*az.uniform(.97, 1.03)*(1 - .055*max(0, m_[1] - 2)))
    return B
def caja():
    r = os.path.join(C.TMP, 'M', 'caja.npz')
    if os.path.exists(r) and os.path.getmtime(r) > os.path.getmtime(__file__): return F.abre(r)
    p = Papel(); hue = unary_union([oval(e, .05) for e in ESP]); az = random.Random(3); B = acolchado(p, hue); T = [p.triangulos()]
    for e in ESP:                                                                                                      # los marcos: una moldura gorda y otra fina por dentro
        for sec, col in (([(-.02, -.12), (-.02, .10), (.03, .19), (.10, .235), (.17, .205), (.21, .12), (.235, .02), (.235, -.12)], (OR*.42, OR*.70, OR*.86, OR*.80, OR*.58, OR*.44, OR*.36)), ([(-.050, .02), (-.050, .10), (-.018, .125), (.005, .10)], (rgb('#fff1dc')*.6, rgb('#fff1dc')*.8, rgb('#fff1dc')*.6))): a_, b_ = moldura(oval(e), sec, ZM, col); T.append((a_, b_, np.zeros_like(b_), np.full(len(a_), 0.0 if len(sec) < 5 else .0, np.float32)))
    m = Modelo('Caja', 6); m.material('Pelo', (.60,)*3, rug=.9); m.material('Metal', (.60,)*3, met=.4, rug=.4); m.material('Piel', (.62,)*3, rug=.5); m.material('Tela', (.60,)*3, rug=.8); m.material('Luz', (.2, .15, .08), emis=(1.0, .80, .46), fuerza=1.75); m.material('LuzR', (.2, .1, .12), emis=(1.0, .55, .70), fuerza=1.3); m.pieza('Adornos', (0, 0, 0)); dor = lambda u, k, c, n: OR*(.62 + .50*n[1] + .22*n[2])
    for q in B: bola(m, q + Z*.03, (.062, .062, .040), dor, 'Metal', n=9, eje=Z)
    for e in ESP:
        n = 18 if e['t'] == 'feria' else 14
        for i in range(n):                                                                                             # las ampolletas del camarín
            t = 2*math.pi*(i + .5)/n + math.pi/2; c = V(e['x'] + (e['a'] + .115)*math.cos(t), e['y'] + (e['b'] + .115)*math.sin(t), ZM + .235); m.en('Adornos'); m.loft([ovalo(c + Z*z, X, Y, q, q, n=9, p=2) for z, q in ((-.02, .062), (.03, .062), (.045, .048))], dor, 'Metal', jit=.02); bola(m, c + Z*.085, .060, V(1, 1, 1), 'Luz', n=9)
        c = V(e['x'], e['y'] + e['b'] + .20, ZM + .18); s_ = .82 if e['a'] < 1.5 else 1.0                              # el copete del marco: hojas, volutas y una perla grande
        for sg in (1, -1):
            for a0, L, w in ((28, .46, .085), (56, .62, .10), (82, .70, .10)): a = math.radians(a0); d = V(sg*math.sin(a), math.cos(a)*.9 - .10, .06); m.mechon(c + V(sg*.05, -.05, 0), uni(d), L*s_, w*s_, .050*s_, OR*.62, OR*1.02, arriba=Z, dobla=V(0, -.55 if a0 > 40 else -.2, 0), quilla=.7, mat='Metal', perfil=((0, .5), (.3, 1), (.7, .72), (1, 0)))
        bola(m, c + V(0, .06, .08), .135*s_, lambda u, k, c_, n: mz(rgb('#c9b4c8'), V(1, 1, 1), .5 + .5*n[1]), 'Piel', n=14); aro(m, c + V(0, .06, .06), Z, .150*s_, .026*s_, dor, n=20)
    for y, h in ((.02, .30),):                                                                                         # el zócalo de madera laqueada
        m.loft([biselada(V(0, y + h/2, ZM + z), X, Y, 7.2, h/2*k, .05) for z, k in ((-.05, 1), (.26, 1), (.32, .8))], lambda u, k, c, n: mz(rgb('#3a1430'), rgb('#7a3058'), max(0, n[1])*.7 + .15), 'Piel', jit=.02); m.tubo([V(-7.2, y + h + .01, ZM + .30), V(7.2, y + h + .01, ZM + .30)], [.030]*2, dor, 'Metal', n=6)
    perlas(m, az); maquinita(m, V(1.98, 0, -1.72)); joyas(m, V(-2.02, 0, -1.70)); frascos(m, V(5.75, 0, -1.70)); maquinita(m, V(-5.80, 0, -1.72), 1.0, 1)
    m.hornear_luz(sin_mats=('Luz', 'LuzR'), dirs=36, dist=.7, suelo=0.0); T.append(F.de_modelo(m)); q = Papel(); az = random.Random(8); xs = np.arange(-7.0, 7.01, .25); zs = np.arange(ZM, 5.0, .25)
    for i in range(len(xs) - 1):                                                                                       # el piso de terciopelo, con un ribete de oro en rombos
        for j in range(len(zs) - 1):
            a, b, c, d = V(xs[i], 0, zs[j]), V(xs[i + 1], 0, zs[j]), V(xs[i + 1], 0, zs[j + 1]), V(xs[i], 0, zs[j + 1])
            for t in (((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))): q.pon(np.array(t), mz(rgb('#5a2450'), rgb('#3c1640'), az.random())*.80)
    T.append(q.triangulos()); q = junta(*T); np.savez(r, *q); print('caja', len(q[0]), flush=True); return F.abre(r)
def mundo(t):
    """Lo que hay detrás del espejo t, con el centro en x = 0."""
    r = os.path.join(C.TMP, 'M', f'mundo_{t}.npz')
    if not os.path.exists(r) or os.path.getmtime(r) < os.path.getmtime(__file__): p = Papel(); MUNDOS[t](p, 0.0); np.savez(r, *p.triangulos())
    return F.abre(r)
def por_el_espejo(e, dx, ojo, k=1.0):
    """El mundo de ese espejo, puesto para que la cámara (ojo) lo vea centrado, y nada más que lo que cabe por el marco."""
    t = mundo(e['t']); Q = t[0].copy(); cx = e['x'] + dx; f = (ojo[2] - Q[:, :, 2])/(ojo[2] - ZM); Q[:, :, 0] += ojo[0] + (cx - ojo[0])*f; P = np.concatenate([Q, Q.mean(1, keepdims=True)], 1); f = (ojo[2] - ZM)/(ojo[2] - P[:, :, 2]); x, y = ojo[0] + (P[:, :, 0] - ojo[0])*f, ojo[1] + (P[:, :, 1] - ojo[1])*f; q = (((x - cx)/(e['a'] + .10))**2 + ((y - e['y'])/(e['b'] + .10))**2 < 1).any(1)
    return Q[q], t[1][q], t[2][q]*k, t[3][q]
def perlas(m, az):
    """Collares colgados de los botones de la tapa: caen entre espejo y espejo."""
    pe = lambda u, k, c, n: mz(rgb('#bfa6bd'), V(1, 1, 1), .5 + .5*n[1])
    for x0, x1, y0, h, r in ((-2.40, -1.55, 4.05, 1.25, .050), (-2.30, -1.70, 4.05, .80, .040), (1.55, 2.40, 4.05, 1.25, .050), (1.70, 2.30, 4.05, .80, .040), (-6.1, -5.2, 3.7, 1.1, .048), (5.2, 6.1, 3.7, 1.1, .048)):
        L = np.array([(mz(x0, x1, t), y0 - h*(1 - (2*t - 1)**2)**.62, ZM + .22) for t in np.linspace(0, 1, 90)]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); n = int(s[-1]/(r*2.05))
        for i in range(n + 1): u = s[-1]*i/n; bola(m, V(*[np.interp(u, s, L[:, k]) for k in range(3)]), r, pe if (i*7) % 9 else (lambda u, k, c, n: mz(rgb('#c23c70'), rgb('#ffb0cc'), .5 + .5*n[1])), 'Piel', n=8)
def caja_(m, c, h, col, mat, b=.2, ex=X, ey=Y, ez=Z): m.caja(c, ex, ey, ez, h, col, mat, b)
def maquinita(m, o, k=1.0, v=0):
    """La que tocaba: el cilindro de bronce con sus púas, el peine de acero (le falta un diente) y los engranajes."""
    az = random.Random(12 + v); br = lambda u, j, c, n: rgb('#d8923a')*(.60 + .45*n[1] + .22*n[2]); ac = lambda u, j, c, n: mz(rgb('#7d86a4'), rgb('#eef2ff'), .5 + .5*n[1]); q = lambda x, y, z: o + V(x, y, z)*k; m.en('Adornos')
    caja_(m, q(0, .07, 0), (.78*k, .07*k, .46*k), lambda u, j, c, n: mz(rgb('#7a4a1c'), rgb('#e0a04a'), .45 + .5*n[1]), 'Metal'); R_, y0 = .34, .56
    m.loft([ovalo(q(x, y0, -.04), Z, Y, r*k, r*k, n=26, p=2) for x, r in ((-.62, .10), (-.60, R_*.96), (-.58, R_), (.58, R_), (.60, R_*.96), (.62, .10))], br, 'Metal', jit=.02)
    for i in range(150):
        a = az.uniform(-.9, 2.6); x = -.54 + 1.08*(i % 24)/23; d = V(0, math.cos(a), math.sin(a)); m.gema(q(x, y0, -.04) + d*R_*k*.99, d, .013*k, .040*k, rgb('#fff0c0'), 'Metal', n=5)
    for sg in (1, -1): caja_(m, q(sg*.70, .40, -.04), (.040*k, .34*k, .14*k), br, 'Metal'); bola(m, q(sg*.75, y0, -.04), .070*k, br, 'Metal', n=9)
    caja_(m, q(0, .30, .40), (.60*k, .035*k, .085*k), ac, 'Metal')
    for i in range(24):
        if i == 15: continue                                                                                           # el diente que se rompió: por eso enmudeció
        x = -.54 + 1.08*i/23; caja_(m, q(x, .37, .33 - .0), (.017*k, .010*k, .13*k), ac, 'Metal', .1, X, uni(V(0, 1, .45)), uni(V(0, -.45, 1)))
    for x, y, z, r, n in ((.93, .56, .02, .27, 16), (.96, .23, .20, .17, 11)):                                         # los engranajes
        c = q(x, y, z); m.loft([ovalo(c + X*d*k, Z, Y, r*k*.86, r*k*.86, n=24, p=2) for d in (-.025, .025)], br, 'Metal', jit=.02); bola(m, c + X*.03*k, .055*k, ac, 'Metal', n=9)
        for i in range(n): a = 2*math.pi*i/n; e = V(0, math.cos(a), math.sin(a)); caja_(m, c + e*r*k*.90, (.024*k, .030*k, .075*k*r/.27), br, 'Metal', .2, X, cruz(e, X), e)
def joyas(m, o):
    """Un anillo con su rubí, un broche y perlas sueltas: las joyas de quien fue la caja."""
    dor = lambda u, k, c, n: OR*(.60 + .48*n[1] + .24*n[2]); q = lambda x, y, z: o + V(x, y, z); m.en('Adornos')
    aro(m, q(-.10, .42, 0), uni(V(.25, .10, 1)), .36, .052, dor, n=30, n2=8); c = q(-.10, .82, .02); m.loft([ovalo(c + Y*y, X, Z, r, r, n=10, p=2) for y, r in ((-.06, .10), (.02, .17), (.05, .15))], dor, 'Metal', jit=.02); m.loft([ovalo(c + Y*y, X, Z, r, r, n=8, p=2) for y, r in ((.0, .10), (.06, .185), (.13, .20), (.20, .14), (.22, .10))], lambda u, k, c_, n: mz(rgb('#8e1040'), rgb('#ff7aa8'), min(1, max(0, .35 + .55*n[1] + .25*n[2] - .2*n[0]))), 'Piel', jit=.10)
    az = random.Random(3)
    for i in range(15): a = az.uniform(0, 6.28); r = az.uniform(.35, .85); bola(m, q(math.cos(a)*r*1.1, .062, math.sin(a)*r*.7 + .1), .062, lambda u, k, c_, n: mz(rgb('#bfa6bd'), V(1, 1, 1), .5 + .5*n[1]), 'Piel', n=9)
    c = q(.62, .20, .30); d = uni(V(.1, .45, 1)); s, u_ = marco(d); m.loft([ovalo(c + d*z, s, u_, a, b, n=18, p=2) for z, a, b in ((-.05, .17, .22), (.0, .20, .25), (.03, .17, .22))], dor, 'Metal', jit=.02); m.loft([ovalo(c + d*z, s, u_, a, b, n=18, p=2) for z, a, b in ((.02, .16, .21), (.055, .11, .15))], lambda u, k, c_, n: mz(rgb('#2f6ad0'), rgb('#bfe0ff'), .5 + .5*n[1]), 'Piel', jit=.03)
def frascos(m, o):
    """Dos frascos de perfume, de los de pera."""
    dor = lambda u, k, c, n: OR*(.60 + .48*n[1] + .24*n[2]); q = lambda x, y, z: o + V(x, y, z); m.en('Adornos')
    for x, z, k, co in ((-.42, .05, 1.0, ('#7a2a86', '#ffb8ee')), (.35, -.10, 1.25, ('#1f6a9c', '#b8f0ff'))):
        m.loft([ovalo(q(x, y*k, z), X, Z, r*k, r*k, n=12, p=2.6) for y, r in ((0, .20), (.04, .26), (.20, .32), (.36, .27), (.46, .12), (.52, .09))], lambda u, j, c, n: mz(rgb(co[0]), rgb(co[1]), min(1, max(0, .40 + .4*n[1] + .3*n[2]))), 'Piel', jit=.06); m.loft([ovalo(q(x, y*k, z), X, Z, r*k, r*k, n=12, p=2) for y, r in ((.50, .10), (.60, .10), (.62, .06), (.70, .06), (.73, .09), (.80, .02))], dor, 'Metal', jit=.02)
        m.tubo([q(x + .05*k, .66*k, z), q(x + .22*k, .70*k, z + .05), q(x + .34*k, .58*k, z + .10)], [.018*k]*3, dor, 'Metal', n=6); bola(m, q(x + .38*k, .50*k, z + .12), (.10*k, .13*k, .10*k), lambda u, j, c, n: mz(rgb('#b0406c'), rgb('#ffb8d0'), .5 + .5*n[1]), 'Tela', n=10, eje=Y)

def corchea_(m, c, s, u, n, k, col, mat='Metal', doble=False):
    """Una corchea dibujada con piezas: la cabeza en c, el palito hacia u."""
    m.loft([ovalo(c + n*z*k, uni(s + u*.35), uni(u - s*.35), .085*k*q, .062*k*q, n=12, p=2) for z, q in ((-.018, .8), (0, 1), (.018, .8))], col, mat, jit=.02); a = c + s*.075*k; m.tubo([a + u*.02*k, a + u*.40*k], [.016*k]*2, col, mat, n=5)
    if doble: b = c + s*.30*k + u*.05*k; m.loft([ovalo(b + n*z*k, uni(s + u*.35), uni(u - s*.35), .085*k*q, .062*k*q, n=12, p=2) for z, q in ((-.018, .8), (0, 1), (.018, .8))], col, mat, jit=.02); b = b + s*.075*k; m.tubo([b + u*.02*k, b + u*.40*k], [.016*k]*2, col, mat, n=5); [m.tubo([a + u*(.40 - h)*k, b + u*(.40 - h)*k], [.026*k]*2, col, mat, n=5) for h in (0, .08)]
    else: m.tubo([a + u*.40*k, a + u*.33*k + s*.08*k, a + u*.20*k + s*.13*k, a + u*.12*k + s*.10*k], [.028*k, .026*k, .016*k, .003*k], col, mat, n=5)
def plato(r=1.34, h=.10):
    """El plato que gira: laca de color crema, con un pentagrama de oro en espiral y sus notas."""
    f = os.path.join(C.TMP, 'M', 'plato.npz')
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(__file__): return F.abre(f)
    m = Modelo('Plato', 4); m.material('Pelo', (.60,)*3, rug=.9); m.material('Metal', (.60,)*3, met=.4, rug=.4); m.material('Piel', (.62,)*3, rug=.5); m.pieza('T', (0, 0, 0)); n = 48; an = lambda y, k: ovalo(V(0, y, 0), X, Z, r*k, r*k, n=n, p=2); dor = lambda u, k, c, d: OR*(.62 + .48*d[1] + .2*d[2])
    m.loft([an(-h, .96), an(-h*.8, 1.03), an(-h*.35, 1.03), an(-.012, 1.0), an(0, .975)], lambda u, k, c, d: mz(rgb('#8c3a66'), rgb('#e88fb4'), min(1, max(0, .4 + .5*d[1] + .2*d[2]))), 'Piel', tapas=(False, False), jit=.03); P = hx('#ffe9ee', '#f6cfdc', '#ffdfe8', '#f0c0d2')
    for r0, r1, k, a_ in ((0, .24, 8, 0), (.24, .56, 16, 1), (.56, .86, 24, 0), (.86, .975, 32, 1)):
        for i in range(k): m.cara([V(math.cos(2*math.pi*(i + a)/k)*r*q, 0, math.sin(2*math.pi*(i + a)/k)*r*q) for a, q in ((0, r0), (1, r0), (1, r1), (.5, r1*1.003), (0, r1))][::-1] if r0 else [V(0, 0, 0)] + [V(math.cos(2*math.pi*(i + a)/k)*r*r1, 0, math.sin(2*math.pi*(i + a)/k)*r*r1) for a in (1, .5, 0)], Y, P[(i + a_) % 2 + (2 if a_ else 0)]*(.92 + .10*((i*7) % 5)/4), 'Piel')
    ra = lambda t: r*(.30 + .60*t); an_ = lambda t: 2*math.pi*(1.35*t + .1)
    for j in range(5): m.tubo([V(math.cos(an_(t))*(ra(t) + (j - 2)*.040), .004, math.sin(an_(t))*(ra(t) + (j - 2)*.040)) for t in np.linspace(0, 1, 90)], [.0060]*90, OR*.80, 'Metal', n=4)
    for i, t in enumerate(np.linspace(.08, .94, 13)): a = an_(t); e = V(math.cos(a), 0, math.sin(a)); s = V(-math.sin(a), 0, math.cos(a)); corchea_(m, e*(ra(t) + ((i*3) % 5 - 2)*.040) + Y*.010, s, -e if i % 2 else e, Y, .42, (rgb('#2b58b4'), rgb('#c23c70'), rgb('#7a41c0'))[i % 3], 'Piel', i % 4 == 2)
    aro(m, V(0, .002, 0), Y, r*.985, .020, dor, n=60, n2=6); [bola(m, V(math.cos(a)*r*1.03, -h*.55, math.sin(a)*r*1.03), .032, lambda u, k, c, d: mz(rgb('#c9b4c8'), V(1, 1, 1), .5 + .5*d[1]), 'Piel', n=7) for a in np.linspace(0, 2*math.pi, 33)[:-1]]
    np.savez(f, *F.de_modelo(m)); return F.abre(f)
def notas(L, semilla=3):
    """Notas de luz en el aire: [(x, y, z, tamaño, giro en grados, color)]. La tonada la tararea ella."""
    m = Modelo('Notas', 4); m.material('Pelo', (.6,)*3); m.pieza('N', (0, 0, 0)); co = {}
    for x, y, z, k, g, c, *do in L:
        if c not in co: co[c] = f'L{len(co)}'; q = rgb(c); m.material(co[c], tuple(q*.3), emis=tuple(q), fuerza=1.25)
        a = math.radians(g); corchea_(m, V(x, y, z), V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0), Z, k, V(1, 1, 1), co[c], bool(do))
    return F.de_modelo(m)
def chispas(n, caja_, col=('#fff0b8', '#ffc0d8', '#c8e6ff'), r=(.010, .028), semilla=2):
    az = random.Random(semilla); p = Papel(); (x0, x1), (y0, y1), (z0, z1) = caja_
    for i in range(n): c = V(az.uniform(x0, x1), az.uniform(y0, y1), az.uniform(z0, z1)); q = az.uniform(*r); w = q*.30; co = rgb(col[i % len(col)]); [p.pon(np.array([c + V(math.cos(a), math.sin(a), 0)*q, c + V(math.cos(a + 1.57), math.sin(a + 1.57), 0)*w, c + V(math.cos(a - 1.57), math.sin(a - 1.57), 0)*w]), co*.2, co*1.4) for a in (0, 1.5708, 3.1416, 4.7124)]
    return p.triangulos()

# ------------------------------------------------------------------------------ la foto
def luces(clave=-34, el=44, k=1.0, contra=1.0, izq='8fd0ff', der='ffb0d0', cie=.70, fi=1.0):
    L = F.luz; return dict(luces=[L(clave, el, 'fff4e6', 2.05*k, True, espec=.4, deja=.12), L(178, 36, 'ffe6d0', 1.10*contra, True, espec=.4), L(128, 30, der, 1.50*contra, solo=True, espec=.4), L(-128, 30, izq, 1.50*contra, solo=True, espec=.4), L(clave + 96, 14, 'eadcff', 1.05*fi, solo=True)], cielo='e6dcfa', cielo_e=cie, suelo='d0a0c0', suelo_e=.52, borde='ffffff', borde_e=.24, refleja='fff0fa', refleja_e=1.0)
NIEBLA = ('5a2458', 7.0, 34.0, .40)
AMPO = [(V(e['x'] + sg*e['a']*1.05, y, ZM + .75), 'ffc27a', 1.25, 2.4, False) for e in ESP for sg in (1, -1) for y in (1.1, 3.3)]
def espejado(t, corre=0.0, k=.62): Q = t[0].copy(); Q[:, :, 2] = 2*ZM - Q[:, :, 2]; Q[:, :, 0] += corre; return Q, t[1]*np.array([.80, .84, 1.0], np.float32)*k, t[2]*.8, t[3]
def toma(modelos, cam, W, H, espejo=0, l=None, ss=2, abre=2.2, radio=3.2, puntos=(), extra=(), base=True, pared=1.0, mundo_=1.0, corre=0.0, refleja=True, baja=None, **k):
    """modelos: [dict(t=triángulos, giro, esc, x, tono)]. espejo: cuál queda detrás (se corre la caja entera). corre: cuánto se ladea el reflejo, para que asome."""
    dx = -ESP[espejo + 1]['x']; y0 = baja if baja is not None else -.10 if base else 0.0; S = F.pon(caja(), 0, 1, (dx, y0, 0)); S = (S[0], S[1]*pared, S[2]*pared, S[3]); ojo = np.asarray(cam['mira'], float) + F.dire(cam.get('giro', 0), cam.get('alt', 8))*cam['dist']; M_ = [por_el_espejo(e, dx, ojo, mundo_) for e in ESP]; c = [(S, 0)] + [((q[0] + np.array([0, y0, 0], np.float32), *q[1:]), 0) for q in M_ if len(q[0])] + ([(plato(), 0)] if base else []) + [(q, 0) for q in extra]
    for z in modelos:
        t = F.pon(z['t'], z.get('giro', 0), z.get('esc', 1), z.get('x', (0, 0, 0)), z.get('tono', 1.0)); c.append((t, 1))
        if refleja and z.get('refleja', True): c.append((espejado(t, z.get('corre', corre)), 0))
    if base and refleja: c.append((espejado(plato()), 0))
    P = [(p + V(dx, 0, 0), *r) for p, *r in AMPO] + list(puntos)
    return F.foto(c, cam, W, H, l or luces(), ss=ss, fondo=lambda d: np.tile(np.asarray(rgb('#1c0f2c'), np.float32), (len(d), 1)), abre=abre, centro=(0, 1.2, 0), radio=radio, niebla=NIEBLA, glow=k.pop('glow', .62), satura=k.pop('satura', 1.10), contraste=1.06, puntos=P, **k)
if __name__ == '__main__':
    e = float(sys.argv[2]) if len(sys.argv) > 2 else .5; im = toma([], dict(giro=0, alt=3, dist=12.6, mira=(0, 2.0, 0), fov=22), round(2304*e), round(1000*e)); im.save(sys.argv[1], quality=92)
