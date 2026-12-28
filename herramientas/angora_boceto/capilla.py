"""La capilla de Miraluna: donde los tres se preguntan de quién era la pluma. Un muro de piedra violeta con tres vitrales, uno por clase.

El vitral de cada uno está dibujado para verse detrás de él: el del clérigo tiene dos alas que, desde la cámara, le nacen de la espalda; el del mago arde de un
lado y se congela del otro, como sus ojos; y en el del arquero vuela el halcón.

  vitral(tipo)    los vidrios de una ventana, cada uno con su color y su luz, cortados por el plomo
  capilla()       muro, vitrales, columnas, piso con la luz de colores que entra, y velas. Devuelve triángulos para foto.py
"""
import math, os, random, sys
import numpy as np
import comun as C; F = C.F
from prismas import *
from placas import linea, region, _partes, _triangulos
from shapely.geometry import Polygon, MultiPoint, Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
from scipy.spatial import Voronoi
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
ZM = -3.05                                                    # dónde está el muro
VENT = (dict(t='arquero', x=-3.55, a=1.18, ys=2.95), dict(t='clerigo', x=0.0, a=1.62, ys=2.70), dict(t='mago', x=3.55, a=1.18, ys=2.95)); Y0 = .52
junta = lambda *L: tuple(np.concatenate([np.asarray(q[i], np.float32) for q in L]) for i in range(4))

def ojiva(a, ys, y0=Y0, x=0.0, k=0.0, n=12):
    """El contorno de la ventana en punta. a: medio ancho; ys: donde empieza el arco; k: cuánto más grande."""
    r = 2*a; D = [(x + a, y0)] + [(x - a + r*math.cos(t), ys + r*math.sin(t)) for t in np.linspace(0, math.pi/3, n)] + [(x + a - r*math.cos(t), ys + r*math.sin(t)) for t in np.linspace(math.pi/3, 0, n)[1:]] + [(x - a, y0)]; q = Polygon(D); return q.buffer(k, join_style='mitre') if k else q

# ------------------------------------------------------------------------------ dibujos
def pol_pluma(x, y, a, L, w, punta=.22):
    """Una pluma en el plano: nace en (x, y) y va hacia el ángulo a (0 = arriba, 90 = derecha)."""
    a = math.radians(a); d = (math.sin(a), math.cos(a)); s = (d[1], -d[0]); P = [(0, .30), (.18, .72), (.45, 1), (.74, 1), (1 - punta*.4, .74), (1, .0)]; return Polygon([(x + d[0]*L*u + s[0]*w*f, y + d[1]*L*u + s[1]*w*f) for u, f in P] + [(x + d[0]*L*u - s[0]*w*f, y + d[1]*L*u - s[1]*w*f) for u, f in P[::-1][1:]]).buffer(0)
def disco_(x, y, r, n=40, r2=None): return Polygon([(x + r*math.cos(t), y + (r2 or r)*math.sin(t)) for t in np.linspace(0, 2*math.pi, n)[:-1]])
def estrella_(x, y, r, n=5, h=.42, g=0): return Polygon([(x + math.sin(math.pi*i/n + math.radians(g))*r*(1 if i % 2 == 0 else h), y + math.cos(math.pi*i/n + math.radians(g))*r*(1 if i % 2 == 0 else h)) for i in range(2*n)])
def llama_(x, y, h, w, lado=1): return Polygon(linea([(x + lado*u*w, y + v*h) for u, v in ((-.5, 0), (-.62, .22), (-.34, .45), (-.30, .72), (.08, 1.0), (.10, .74), (.34, .55), (.36, .34), (.62, .18), (.50, 0))], cerrada=True, n=3)).buffer(0)
def cristal_(x, y, h, w, g=0): return affinity.rotate(Polygon([(x - w*.5, y), (x - w*.62, y + h*.62), (x - w*.05, y + h), (x + w*.55, y + h*.70), (x + w*.5, y)]), g, origin=(x, y))
def hoja_(x, y, a, L, w): a = math.radians(a); d = (math.sin(a), math.cos(a)); s = (d[1], -d[0]); P = [(0, 0), (.16, .55), (.40, 1), (.68, .74), (1, 0)]; return Polygon([(x + d[0]*L*u + s[0]*w*f, y + d[1]*L*u + s[1]*w*f) for u, f in P] + [(x + d[0]*L*u - s[0]*w*f, y + d[1]*L*u - s[1]*w*f) for u, f in P[::-1][1:-1]]).buffer(0)
def copo_(x, y, r, g=0):
    B = []
    for i in range(6):
        t = math.radians(60*i + g); d = np.array([math.sin(t), math.cos(t)]); s = np.array([d[1], -d[0]]); o = np.array([x, y]); B.append(Polygon([tuple(o + d*r*u + s*r*v) for u, v in ((0, -.07), (1, -.055), (1.08, 0), (1, .055), (0, .07))]))
        for e in (1, -1): B.append(Polygon([tuple(o + d*r*u + s*r*v*e) for u, v in ((.46, 0), (.74, .30), (.82, .24), (.60, 0))]))
    return unary_union([b.buffer(0) for b in B])

def dibujo(t, a, ys):
    """Lo que tiene adentro cada vitral, de adelante hacia atrás: (forma, colores, partido en pedazos). Medidas de la ventana, con x desde su centro."""
    D = []; az = random.Random(11); c = lambda *h: [rgb(q) for q in h]
    if t == 'clerigo':
        cx, cy = 0, 2.20
        for s in (1, -1):                                                                                              # las dos alas: por delante las cobertoras
            hu = lambda u: np.array([s*(.16 + 1.18*u - .06*u*u), 1.62 + 1.52*math.sin(u*1.42)**1.0 - .10*u**3])
            for i in range(7): u = .10 + .13*i; D.append((pol_pluma(*hu(u), s*(150 - 62*u), .34 - .10*u, .082), c('#ffffff', '#fff6dc'), 0))
            for i in range(8): u = .06 + .125*i; D.append((pol_pluma(*(hu(u) + np.array([0, -.10])), s*(158 - 58*u), .66 - .12*u, .090), c('#eef6ff', '#cfe6ff', '#ffffff'), 0))
            for i in range(9): u = .04 + .115*i; D.append((pol_pluma(*(hu(u) + np.array([0, -.16])), s*(166 - 60*u), 1.02 + .20*math.sin(u*3), .096), c('#9fd0ff', '#7fbcff', '#b9deff'), 0))
            for i in range(9): u = .02 + .12*i; D.append((pol_pluma(*(hu(u) + np.array([0, -.20])), s*(170 - 62*u), 1.28 + .24*math.sin(u*3), .100), c('#ffd66a', '#ffc13d', '#ffe39a'), 0))
        D.append((disco_(cx, cy, .56).difference(disco_(cx, cy, .44)), c('#ffe07a', '#ffd04a'), 1)); D.append((disco_(cx, cy, .44), c('#ffc65a', '#ffb03a', '#ffd98a'), 1))
        for i in range(24): t0, t1 = 2*math.pi*(i + .06)/24, 2*math.pi*(i + .94)/24; r = 1.55 if i % 2 else 1.12; D.append((Polygon([(cx + .60*math.sin(t0), cy + .60*math.cos(t0)), (cx + r*math.sin((t0 + t1)/2), cy + r*math.cos((t0 + t1)/2)), (cx + .60*math.sin(t1), cy + .60*math.cos(t1))]), c('#ffb52e', '#ff9a2e', '#ffd057'), 0))
        D.append((estrella_(0, 4.52, .36, 8, .46), c('#fff2b0', '#ffdc62'), 0)); D.append((disco_(0, 4.52, .50), c('#4f7dff', '#6a9bff'), 1))
        for x, y, r in ((-.62, 3.92, .13), (.62, 3.92, .13), (-1.02, 3.42, .10), (1.02, 3.42, .10), (0, 3.72, .15), (-.40, 4.90, .06), (.40, 4.90, .06)): D.append((estrella_(x, y, r, 4, .34), c('#fff0a8'), 0))
        fondo = lambda x, y: (c('#1f3fae', '#2b55c8', '#3a6fe0', '#2446b8') if y > 1.0 else c('#2b1f86', '#3a2aa0', '#27329a'))
    elif t == 'mago':
        cy = 3.72                                                                                                      # arriba, medio sol y media luna
        izq, der = box(-9, -9, 0, 99), box(0, -9, 9, 99); D.append((estrella_(0, cy, .12, 4, .4), c('#ffffff'), 0))
        D.append((disco_(0, cy, .40).intersection(der), c('#ffe06a', '#ffc93d'), 1)); D.append((disco_(0, cy, .40).difference(disco_(.17, cy + .02, .33)).intersection(izq), c('#f2fbff', '#d4f0ff'), 0)); D.append((disco_(0, cy, .40).intersection(izq), c('#2b4fc0', '#3560d6'), 1))
        for i in range(8): t0 = math.radians(4 + 22*i); t1 = t0 + math.radians(18); r = .84 if i % 2 == 0 else .64; D.append((Polygon([(.46*math.sin(t0), cy + .46*math.cos(t0)), (r*math.sin((t0 + t1)/2), cy + r*math.cos((t0 + t1)/2)), (.46*math.sin(t1), cy + .46*math.cos(t1))]), c('#ff9a2e', '#ffbf3a'), 0))
        D.append((copo_(-.60, 2.62, .36, 8), c('#ffffff', '#e2f6ff'), 0)); [D.append((estrella_(x, y, r, 6, .40, g), c('#ffffff', '#e2f6ff'), 0)) for x, y, r, g in ((-.86, 3.60, .16, 10), (-.28, 4.66, .13, 0), (-.30, 1.90, .15, 20), (-.92, 1.98, .11, 0), (-.24, 2.72, .10, 15))]
        for x, h, w, g in ((-.98, 1.10, .34, 10), (-.62, .84, .30, -6), (-.24, 1.18, .32, 4), (-.80, .62, .26, 24), (-.42, .60, .24, -14)): D.append((cristal_(x, Y0 - .02, h, w, g), c('#bfeaff', '#8fd6ff', '#e6f8ff'), 1))
        for k, (H, cc) in enumerate(((1.0, c('#fff3a8', '#ffe06a')), (1.55, c('#ffb22e', '#ff9a24')), (2.35, c('#ff6a1f', '#f5511c', '#ff7d2a')), (3.05, c('#d92f24', '#c22430')))):
            for i, (x, h, w, l) in enumerate(((.24, .92, .46, 1), (.62, 1.0, .52, -1), (1.0, .84, .44, 1))): D.append((llama_(x, Y0 - .05, h*H*(1 - .05*k), w*(.72 + .20*k), l).intersection(der), cc, 1 if k > 1 else 0))
        fondo = lambda x, y: (c('#2a2f9a', '#3440b4', '#26339a', '#4152c8') if x < 0 else c('#6a1f8c', '#7d2a9c', '#5a1a80', '#8a2f8c'))
    else:
        cy = 3.70                                                                                                      # el halcón, con las alas abiertas
        D.append((Polygon([(-.05, cy + .34), (.05, cy + .34), (.13, cy + .20), (.02, cy + .16), (-.13, cy + .20)]), c('#ffd24a'), 0)); D.append((disco_(0, cy + .28, .12, 16, .13), c('#3a5aa8', '#2f4b94'), 0)); D.append((Polygon([(-.13, cy + .16), (.13, cy + .16), (.15, cy - .10), (0, cy - .40), (-.15, cy - .10)]), c('#fff0cc', '#ffe2a6'), 1))
        for s in (1, -1):
            for i in range(6): D.append((pol_pluma(s*(.10 + .11*i), cy + .14 + .055*i, s*(112 - 6*i), .26, .055), c('#5f86d8', '#4a70c4'), 0))
            for i in range(9): D.append((pol_pluma(s*(.10 + .085*i), cy + .10 + .055*i, s*(158 - 11*i), .46 + .030*i, .064), c('#ffc84a', '#ffb52e', '#ffe08a') if i % 2 else c('#8fb2f2', '#6f98e6'), 0))
        for i in range(-3, 4):
            if i != 2: D.append((pol_pluma(i*.035, cy - .32, 180 - i*9, .46, .046), c('#ffd24a', '#ffbd2e'), 0))                                    # en la cola falta una
        for x, y, g, L, w in [(az.uniform(-1.1, 1.1), az.uniform(.5, 4.9), az.uniform(0, 360), az.uniform(.22, .40), az.uniform(.07, .12)) for _ in range(120)]:
            if abs(x) < .92 and 2.95 < y < 4.55: continue
            D.append((hoja_(x, y, g, L, w), c(*(('#c8f06a', '#a4e04a') if az.random() < .35 else ('#5fc24a', '#3fa84a') if az.random() < .6 else ('#ffd95a', '#ffc23a'))), 0))
        for x, w in ((-.78, .10), (.84, .12)): D.append((Polygon([(x - w, .4), (x - w*.7, 2.2), (x - w*.5, 5), (x + w*.5, 5), (x + w*.8, 2.4), (x + w, .4)]), c('#8a5a34', '#a06a3c', '#7a4c2c'), 1))
        fondo = lambda x, y: (c('#1f8a4a', '#2a9c56', '#17743f', '#36ae5c') if y < 2.9 else c('#2f9ea0', '#3fb4ac', '#278c92', '#5cc8b0'))
    return D, fondo

def trozos(P, paso, semilla):
    """Un polígono partido en pedazos desparejos, como vidrio cortado a mano."""
    x0, y0, x1, y1 = P.bounds; az = np.random.default_rng(semilla); n = max(4, int((x1 - x0 + 1)*(y1 - y0 + 1)/paso**2*1.1)); xs = np.arange(x0 - 2*paso, x1 + 2*paso, paso); ys_ = np.arange(y0 - 2*paso, y1 + 2*paso, paso); G = np.array([(x + az.uniform(-.38, .38)*paso, y + az.uniform(-.38, .38)*paso) for x in xs for y in ys_]); Vo = Voronoi(G); o = []
    for r in Vo.point_region:
        q = Vo.regions[r]
        if -1 in q or len(q) < 3: continue
        c = Polygon(Vo.vertices[q]); c = c.buffer(0).intersection(P)
        if not c.is_empty: o += _partes(c)
    return o

def vitral(v, plomo=.0125):
    """Los vidrios de una ventana: [(polígono, color)], de una sola capa: lo de adelante recorta a lo de atrás."""
    a, ys, t = v['a'], v['ys'], v['t']; W_ = ojiva(a, ys, k=-.015); az = random.Random(5); D, fondo = dibujo(t, a, ys); o = []; marco_ = W_.difference(W_.buffer(-.15, join_style='mitre')); resto = W_.buffer(-.15, join_style='mitre')
    for i, (P, cols, parte) in enumerate(D):
        q = P.intersection(resto)
        if q.is_empty: continue
        resto = resto.difference(P)
        for g in (trozos(q, .20, i) if parte else _partes(q)): o.append((g, az.choice(cols)))
    for g in trozos(resto, .27, 99): c = g.centroid; o.append((g, az.choice(fondo(c.x, c.y))))
    per = W_.buffer(-.075).exterior; L = per.length; n = int(L/.20)                                                    # la orilla: cuentas rojas y doradas
    for i in range(n):
        p, q = per.interpolate(L*(i + .5)/n), per.interpolate(L*(i + .5)/n + .01); d = np.array([q.x - p.x, q.y - p.y]); d = d/max(1e-9, np.linalg.norm(d)); s = np.array([d[1], -d[0]]); w = L/n*.5; Q = Polygon([(p.x + d[0]*e*w + s[0]*f*.072, p.y + d[1]*e*w + s[1]*f*.072) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]).intersection(marco_); [o.append((g, rgb(('#ffcf5a', '#d8323a', '#ffe6a0', '#3a62d8')[i % 4]))) for g in _partes(Q)]
    r = []
    for g, c in o:
        for h in _partes(g.buffer(-plomo, join_style='mitre')):
            if h.area > 3e-4: r.append((h, c))
    return r

def caras_2d(P, z, x0=0.0):
    v, t = _triangulos(P); return [np.array([(v[i][0] + x0, v[i][1], z) for i in tr]) for tr in t]
def brillo(v, x, y): return 1.20 - .16*min(2.6, math.hypot(x*.9, y - 2.7))                                                # la luna está justo detrás del medio

def moldura(P, sec, z, col):
    """Una moldura que sigue el contorno: sec = [(hacia afuera, hacia adelante)]."""
    A = np.array(P.exterior.coords[:-1]); A = A if Polygon(A).exterior.is_ccw else A[::-1]; n = len(A); T, C_ = [], []; az = random.Random(2); N = []
    for i in range(n): d0, d1 = A[i] - A[i - 1], A[(i + 1) % n] - A[i]; n0, n1 = (np.array([q[1], -q[0]])/max(1e-9, np.linalg.norm(q)) for q in (d0, d1)); m_ = n0 + n1; l = np.linalg.norm(m_); m_ = m_/max(1e-6, l); N.append(m_/max(.45, np.dot(m_, n1)))
    Q = [[V(*(A[i] + N[i]*o), z + h) for o, h in sec] for i in range(n)]
    for i in range(n):
        j = (i + 1) % n; k_ = az.uniform(.90, 1.08)
        for e in range(len(sec) - 1):
            a, b, c, d = Q[i][e], Q[j][e], Q[j][e + 1], Q[i][e + 1]; co = col[e % len(col)]*k_
            for t in ((a, b, c), (a, c, d)): T.append(t); C_.append(co)
    return np.array(T, np.float32), np.array(C_, np.float32)

SOL = uni(V(.02, -.62, 1.0))                                                                                            # por dónde entra la luz: de los vitrales hacia adelante y abajo
def capilla(velas=True):
    r = C.TMP + f"/M/capilla{'' if velas else '_sv'}.npz"
    if os.path.exists(r): return F.abre(r)
    P1, P2, P3, P4, P5 = (rgb(q) for q in ('#8d86bd', '#6d669f', '#524b82', '#3b3566', '#262147')); OR = rgb('#e8a93a'); az = random.Random(3); T, C_, E, M = [], [], [], []; pon = lambda t, c, e=(0, 0, 0), m=0.0: (T.append(t), C_.append(c), E.append(e), M.append(m)); vid = []
    for v in VENT:
        for g, c in vitral(v):
            ce = g.centroid; k = brillo(v, ce.x, ce.y)*az.uniform(.82, 1.14); vid.append((affinity.translate(g, v['x'], 0), c*k)); f = [(ce.x, ce.y)]
            for t in caras_2d(g, ZM + .02, v['x']): pon(t, c*.20, c*k*az.uniform(.90, 1.10)*.86)
        for t in caras_2d(ojiva(v['a'], v['ys'], k=.05), ZM - .02, v['x']): pon(t, P5*.35)
    hue = unary_union([ojiva(v['a'], v['ys'], x=v['x'], k=.02) for v in VENT]); y, j = 0.0, 0
    while y < 7.2:                                                                                                    # el muro de piedra
        h = az.uniform(.40, .50); x = -7.4 + az.uniform(-.5, 0)
        while x < 7.4:
            w = az.uniform(.62, 1.05); q = box(x + .010, y + .010, x + w - .010, y + h - .010).buffer(-.016).buffer(.016, resolution=1).difference(hue)
            for g in _partes(q):
                c = mz(P3, P2, az.random())*(1 - .045*y); dz = az.uniform(-.014, .022); [pon(t, c*az.uniform(.94, 1.06)) for t in caras_2d(g, ZM + dz)]
            x += w
        y += h; j += 1
    for t in (((-9, 0, ZM - .03), (9, 0, ZM - .03), (9, 8, ZM - .03)), ((-9, 0, ZM - .03), (9, 8, ZM - .03), (-9, 8, ZM - .03))): pon(np.array(t, float), P5*.5)
    for v in VENT:
        for sec, col in (([(-.02, -.03), (-.02, .16), (.05, .22), (.17, .22), (.24, .13), (.24, -.02)], (P3, P2, P1, P2, P3)), ([(-.035, .10), (-.035, .175), (.005, .200), (.030, .185)], (OR*.55, OR*.80, OR*.62))): a_, b_ = moldura(ojiva(v['a'], v['ys'], x=v['x']), sec, ZM, col); [pon(t, c) for t, c in zip(a_, b_)]
    m = Modelo('Piedra', 6); m.material('Pelo', (.60,)*3, rug=.9); m.material('Metal', (.60,)*3, met=.4, rug=.4); m.material('Piel', (.62,)*3, rug=.5); import angora_ropa as R; R.materiales(m); m.pieza('Columnas', (0, 0, 0)); col = lambda u, k, c, n: mz(P4, P1, min(1, max(0, .42 + .35*n[1] + .30*n[2] - .2*n[0])))
    for x in (-5.35, -1.98, 1.98, 5.35):
        o = V(x, 0, ZM + .10); an = lambda y, r: ovalo(o + Y*y, X, Z, r, r, n=12, p=2, fase=.5); m.loft([an(y, r) for y, r in ((0, .34), (.10, .34), (.16, .28), (.26, .28), (.32, .215), (.40, .190), (3.85, .180), (3.92, .215), (4.00, .215), (4.16, .30), (4.30, .33), (4.40, .33))], col, jit=.05); m.loft([an(y, r) for y, r in ((.405, .2), (.425, .215), (.445, .2))], OR, 'Metal'); m.loft([an(y, r) for y, r in ((3.80, .188), (3.82, .206), (3.845, .188))], OR, 'Metal')
        for e in (-1, 1): m.tubo([o + V(e*.10, 4.36, 0), o + V(e*.30, 4.9, .05), o + V(e*.75, 5.7, .25), o + V(e*1.4, 6.5, .60)], [.12, .11, .10, .09], col, n=8)                         # los nervios de la bóveda
    if velas:
        m.pieza('Velas', (0, 0, 0))
        for x0, z0, n in ((-2.55, -1.45, 6), (2.55, -1.45, 6), (-3.35, -.35, 5), (3.35, -.35, 5), (-1.45, -2.35, 4), (1.45, -2.35, 4), (-5.0, -1.7, 5), (5.0, -1.7, 5)):
            for i in range(n):
                t = 2*math.pi*i/n + az.random(); d = (0 if i == 0 else az.uniform(.15, .30)); b = V(x0 + d*math.cos(t), 0, z0 + d*math.sin(t)*.8); h = az.uniform(.16, .52)*(1.25 if i == 0 else .9); r_ = az.uniform(.045, .070); m.loft([ovalo(b + Y*y, X, Z, q, q, n=9, p=2) for y, q in ((0, r_*1.6), (.012, r_*1.4), (.022, r_), (h*.5, r_*.97), (h*.93, r_*.95), (h, r_*.78))], lambda u, k, c, nn: mz(rgb('#c9a27a'), rgb('#fff4dc'), min(1, .25 + .8*u)), 'Piel', jit=.03)
                for q in range(2): a = az.uniform(0, 6.28); e = V(math.cos(a), 0, math.sin(a)); L = az.uniform(.05, .13); m.tubo([b + Y*h*.98 + e*r_*.7, b + Y*(h*.98 - L*.6) + e*r_*1.02, b + Y*(h*.98 - L) + e*r_*1.0], [.011, .012, .015], rgb('#fff4dc'), 'Piel', n=5)
                R.llamita(m, b + Y*(h + .004), az.uniform(.12, .17))
    m.hornear_luz(sin_mats=R.LUCES, dirs=40, dist=.6, suelo=0.0); base = F.de_modelo(m)
    tr = STRtree([g for g, _ in vid]); T2, C2, E2 = [], [], []; pa = .0875                                             # el piso: losas en rombo, con la luz de los vitrales encima
    def luz(p):
        s = (ZM - p[2])/SOL[2]; q = p + SOL*s; k = tr.query(Point(q[0], q[1])); 
        for i in k:
            if vid[int(i)][0].buffer(.02).contains(Point(q[0], q[1])): return vid[int(i)][1]
        return None
    from scipy.ndimage import gaussian_filter
    xs, zs = -6.65 + pa*np.arange(152), ZM + pa*np.arange(86); d0 = pa*7; LZ = np.zeros((len(xs), len(zs), 3))
    for i, x in enumerate(xs):
        for j, z in enumerate(zs): q = luz(V(x + pa/2, 0, z + pa/2)); LZ[i, j] = q if q is not None else 0
    LZ = gaussian_filter(LZ, (1.0, 1.0, 0))
    for i, x in enumerate(xs):
        for j, z in enumerate(zs):
            iu, iw = i//7, j//7; rn = random.Random(iu*7919 + iw*104729); co = mz(P4, P3, rn.random())*(1.0 if (iu + iw) % 2 else .70)*rn.uniform(.92, 1.08); k = max(0, 1 - max(0, z - .6)/3.4)
            for tri in (((x, z), (x + pa, z), (x + pa, z + pa)), ((x, z), (x + pa, z + pa), (x, z + pa))): T2.append([(a, 0, b) for a, b in tri]); C2.append(co*.62*az.uniform(.985, 1.015)); E2.append(LZ[i, j]*.19*k)
    for i in range(0, 153, 7): x = -6.65 + pa*i; w = .011; q = [(x - w, .0015, ZM), (x + w, .0015, ZM), (x + w, .0015, ZM + pa*86), (x - w, .0015, ZM + pa*86)]; [(T2.append([q[a] for a in t]), C2.append(P5*.55), E2.append(V(0, 0, 0))) for t in ((0, 1, 2), (0, 2, 3))]
    for j in range(0, 87, 7): z = ZM + pa*j; w = .011; q = [(-6.65, .0016, z - w), (6.65, .0016, z - w), (6.65, .0016, z + w), (-6.65, .0016, z + w)]; [(T2.append([q[a] for a in t]), C2.append(P5*.55), E2.append(V(0, 0, 0))) for t in ((0, 1, 2), (0, 2, 3))]
    todo = junta((np.array(T), np.array(C_), np.array(E, float), np.array(M)), base, (np.array(T2), np.array(C2), np.array(E2), np.zeros(len(T2)))); np.savez(r, *todo); print('capilla', len(todo[0]), flush=True); return F.abre(r)

def tarima(r=1.30, h=.085):
    """El escalón redondo donde se paran, con un aro de oro."""
    m = Modelo('Tarima', 4); m.material('Pelo', (.60,)*3, rug=.9); m.material('Metal', (.60,)*3, met=.4, rug=.4); m.pieza('T', (0, 0, 0)); P = [rgb(q) for q in ('#9a93c8', '#7a73ad', '#5a5389', '#e8a93a')]; n = 36; an = lambda y, k: ovalo(V(0, y, 0), X, Z, r*k, r*k, n=n, p=2); m.loft([an(-h, 1.02), an(-h*.35, 1.02), an(-.012, 1.0), an(0, .985)], lambda u, k, c, nn: mz(P[2], P[0], min(1, max(0, .4 + .5*nn[1] + .2*nn[2]))), tapas=(False, False), jit=.04)
    for r0, r1, al, k in ((0, .30, P[1], 6), (.30, .62, P[0], 12), (.62, .86, P[1], 18), (.90, .985, P[0], 24)):
        for i in range(k): m.cara([V(math.cos(2*math.pi*(i + a)/k)*r*q, 0, math.sin(2*math.pi*(i + a)/k)*r*q) for a, q in ((.01, r0), (.99, r0), (.99, r1), (.5, r1*1.005), (.01, r1))][::-1] if r0 else [V(0, 0, 0)] + [V(math.cos(2*math.pi*(i + a)/k)*r*r1, 0, math.sin(2*math.pi*(i + a)/k)*r*r1) for a in (.99, .5, .01)], Y, al*(.86 + .22*((i*7) % 5)/4), 'Pelo')
    from raton_ladron import aro; aro(m, V(0, .001, 0), Y, r*.88, .013, P[3], 'Metal', n=48, n2=5); return F.de_modelo(m)

def luces(clave=-36, el=46, k=1.0, contra=1.0, izq='8fb8ff', der='ffc27a', cie=.60, fi=1.0):
    L = F.luz; return dict(luces=[L(clave, el, 'fff1dc', 2.05*k, True, espec=.4, deja=.10), L(178, 34, 'cfe0ff', 1.15*contra, True, espec=.4), L(128, 30, der, 1.55*contra, solo=True, espec=.4), L(-128, 30, izq, 1.55*contra, solo=True, espec=.4), L(clave + 100, 10, 'a99cff', .50*fi, solo=True)], cielo='c2c6fa', cielo_e=cie, suelo='9a86c0', suelo_e=.42, borde='ffffff', borde_e=.26, refleja='e6e0ff', refleja_e=1.0)
NIEBLA = ('4b3f86', 6.5, 30.0, .45)
VELAS_P = [(V(x, .55, z), 'ffa04a', 1.5, 2.3, False) for x, z in ((-2.55, -1.45), (2.55, -1.45), (-3.35, -.35), (3.35, -.35), (-1.45, -2.35), (1.45, -2.35))]
def toma(modelos, cam, W, H, vent=0, l=None, ss=2, abre=2.2, radio=3.2, puntos=(), extra=(), tar=True, piedra=1.0, vidrio=1.0, **k):
    """vent: qué vitral queda detrás (-1 el del arquero, 0 el del clérigo, 1 el del mago): se corre la capilla entera."""
    dx = -VENT[vent + 1]['x']; S = F.pon(capilla(), 0, 1, (dx, -.085 if tar else 0, 0)); S = (S[0], S[1]*piedra, S[2]*vidrio, S[3]); c = [(S, 0)] + ([(tarima(), 0)] if tar else []) + [(q, 0) for q in extra]
    for z in modelos: c.append((F.pon(F.abre(C.M(z['m'])), z.get('giro', 0), z.get('esc', 1), z.get('x', (0, 0, 0)), z.get('tono', 1.0)), 1))
    P = [(p + V(dx, 0, 0), *r) for p, *r in VELAS_P] + list(puntos)
    return F.foto(c, cam, W, H, l or luces(), ss=ss, fondo=lambda d: np.tile(np.asarray(rgb('#1a1636'), np.float32), (len(d), 1)), abre=abre, centro=(0, 1.2, 0), radio=radio, niebla=NIEBLA, glow=k.pop('glow', .62), satura=1.10, contraste=1.06, puntos=P, **k)
if __name__ == '__main__':
    q = [os.remove(C.TMP + '/M/' + f) for f in os.listdir(C.TMP + '/M') if f.startswith('capilla')]; capilla()
