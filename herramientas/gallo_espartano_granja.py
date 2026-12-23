"""Las Termópilas del gallinero: el escenario del Gallo Espartano para la lámina y el video.

Un claro de tierra apisonada delante de un paso angosto entre dos murallas de fardos. Detrás, el trigal, los cerros y el granero con su veleta.
Medidas del mundo (metros). El gallo se para en el origen mirando a +Z; el paso queda a su espalda y por ahí sale el sol.

  python3 herramientas/gallo_espartano_granja.py [salida.glb]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from placas import superficie, linea, franja, region, placa, ribete
from raton_ladron import bola, aro, disco, cuerda

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
TI = [rgb(c) for c in ('#c99a68', '#b58455', '#9a6c44', '#7c5436')]                                                   # tierra
PA = [rgb(c) for c in ('#a9c25a', '#86a844', '#668a38', '#4a6b30')]                                                   # pasto
TR = [rgb(c) for c in ('#ffe08a', '#f0bd52', '#d1922f', '#9c6420')]                                                   # trigo y paja
MA = [rgb(c) for c in ('#b98557', '#96643c', '#6f4729', '#4a2d1b')]                                                   # madera
RO = [rgb(c) for c in ('#d8483a', '#b8332c', '#8c2424', '#5e1719')]                                                   # granero
BL, PI = rgb('#f4ead8'), [rgb(c) for c in ('#b9b0a4', '#968d84', '#6f6862')]
LUCES = ('Farol',)

def ruido(x, z, s=1.0):
    """Ondas suaves, siempre las mismas."""
    return (math.sin(x*.61*s + 1.3) * math.cos(z*.47*s - .8) + .55*math.sin(x*1.37*s - z*.93*s + 2.1) + .3*math.cos(x*2.3*s + z*1.9*s))/1.85
def alto(x, z):
    r = math.hypot(x, z); h = .012*ruido(x, z, 1.6)*suave((r - 1.0)/2) + .22*suave((r - 9)/14)*(.5 + .5*ruido(x, z, .4)); d = z*-1
    return h + (9 + 6*ruido(x, z, .09) + 4*math.sin(math.atan2(x, -z)*5 + 1))*suave((r - 62)/75)*(1 + .5*suave(d/90))*(1 - .80*math.exp(-((math.atan2(x, -z) - .10)/.30)**2))
def tierra(x, z):
    """1 = tierra pisada, 0 = pasto: el claro y el camino que pasa entre los fardos."""
    r = math.hypot(x, z*1.06)
    if r > 40: return 0.0
    b = 7.2 + 1.1*math.sin(math.atan2(z, x)*3 + .6) + .6*math.sin(math.atan2(z, x)*7); a = 1 - suave((r - b)/1.6); c = (1 - suave((abs(x - .35*math.sin(z*.35)) - 1.25)/.8)) if z < 0 else (1 - suave((abs(x + .5*math.sin(z*.22)) - 1.7)/1.0)); return max(a, c)
def suelo(m):
    m.pieza('Suelo', (0, 0, 0)); R = [0, .5]; az = random.Random(3)
    while R[-1] < 190: R.append(R[-1] + max(.52, R[-1]*.062))
    K = 96; P = [[V(0, alto(0, 0), 0)]*K] + [[(lambda x, z: V(x, alto(x, z), z))(*(q*math.cos(2*math.pi*(k + .5*(i % 2))/K), q*math.sin(2*math.pi*(k + .5*(i % 2))/K))) for k in range(K)] for i, q in enumerate(R[1:], 1)]
    for i in range(len(R) - 1):
        for k in range(K):
            a, b, c, d = P[i][k], P[i][(k + 1) % K], P[i + 1][k], P[i + 1][(k + 1) % K]
            for t in ((a, b, d), (a, d, c)) if i % 2 else ((a, b, c), (b, d, c)):
                t = np.array(t); n = np.cross(t[1] - t[0], t[2] - t[0]); l = np.linalg.norm(n)
                if l < 1e-9: continue
                n = n/l
                if n[1] < 0: t, n = t[::-1], -n
                o = t.mean(0); q = tierra(o[0], o[2]); r = math.hypot(o[0], o[2]); w = .5 + .5*ruido(o[0], o[2], .8); g = mz(PA[1], PA[2], w); tr = suave((r - 12)/3)*(1 - suave((r - 60)/30)); g = mz(g, mz(TR[1], TR[2], w), .85*tr); g = mz(g, mz(rgb('#8fa86a'), rgb('#7a8f9a'), suave((r - 90)/70)), suave((r - 62)/30)); c = mz(g, mz(TI[0], TI[1], w), q); c = c*(1 + az.uniform(-.045, .045)); m.cara(t, n, np.clip(c, 0, 1), 'Mate')
    # piedritas, huellas de gallina y matas
    for i in range(150):
        a, r = az.uniform(0, 6.283), az.uniform(1.2, 12); x, z = r*math.cos(a), r*math.sin(a); s = az.uniform(.025, .075)*(1.6 if az.random() < .1 else 1); m.gema(V(x, alto(x, z) + s*.15, z), V(az.uniform(-.3, .3), 1, az.uniform(-.3, .3)), s, s*.7, PI[az.randrange(3)], 'Mate', n=6, h2=s*.4)
    for i in range(9):
        t = i/8; x, z = -1.6 + 3.4*t + .25*(-1)**i, 3.6 + 1.7*math.sin(t*3) + .1; h = .55
        for g in (-34, 0, 34): d = V(math.sin(h + math.radians(g)), 0, math.cos(h + math.radians(g))); o = V(x, alto(x, z) + .006, z); m.mechon(o, d, .17, .020, .004, TI[3], TI[3], arriba=Y, mat='Mate', quilla=.1, jit_p=0)
    m.pieza('Matas', (0, 0, 0))
    for i in range(430):
        a, r = az.uniform(0, 6.283), 6.2 + 9*az.random()**.8; x, z = r*math.cos(a), r*math.sin(a)
        if tierra(x, z) > .55 + az.uniform(-.2, .2): continue
        for k in range(az.randrange(3, 6)): d = V(az.uniform(-.55, .55), 1, az.uniform(-.55, .55)); m.mechon(V(x + az.uniform(-.06, .06), alto(x, z) - .01, z + az.uniform(-.06, .06)), d, az.uniform(.14, .34), .018, .008, PA[2], PA[az.randrange(2)], arriba=Z, mat='Mate', dobla=V(d[0], -.25, d[2])*.4, quilla=.3)
    for i in range(46):                                                                                                # flores del campo
        a, r = az.uniform(0, 6.283), az.uniform(7.5, 13); x, z = r*math.cos(a), r*math.sin(a)
        if tierra(x, z) > .3: continue
        h = az.uniform(.22, .36); o = V(x, alto(x, z), z); m.tubo([o, o + V(.02, h, .01)], [.008, .006], PA[2], 'Mate', n=4); c = (rgb('#ff5148'), rgb('#ffffff'), rgb('#ffd23f'))[i % 3]
        for k in range(6): b = 2*math.pi*k/6; m.mechon(o + V(.02, h, .01), V(math.cos(b), .35, math.sin(b)), .062, .026, .006, c, c, arriba=Y, mat='Mate', quilla=.3)
        m.gema(o + V(.02, h + .012, .01), Y, .018, .012, TR[2], 'Mate', n=6)

def fardo(m, c, giro_, h=(.62, .30, .34), az=None, inclina=0.0):
    """Fardo cuadrado con dos hilos y paja suelta."""
    R = ry(giro_) @ rz(inclina); ex, ey, ez = R @ X, R @ Y, R @ Z; c = np.asarray(c, float); m.caja(c, ex, ey, ez, h, lambda u, k, q, n: TR[1] if n @ ey > .6 else mz(TR[1], TR[2], az.random()*.7), 'Mate', b=.16, jit=.07)
    for s in (-.36, .36): m.loft([np.array([c + ex*(s*h[0]/.62*1.0 + d) + ey*y*(h[1] + .010) + ez*z*(h[2] + .010) for y, z in ((1, .88), (.88, 1), (-.88, 1), (-1, .88), (-1, -.88), (-.88, -1), (.88, -1), (1, -.88))]) for d in (-.014, .014)], MA[2], 'Mate', (False, False), jit=.03)
    for i in range(11):
        s = az.choice((-1, 1)); f = az.randrange(3); p = c + ex*az.uniform(-.95, .95)*h[0] + (ey*h[1] + ez*az.uniform(-.9, .9)*h[2] if f == 0 else ez*s*h[2] + ey*az.uniform(-.9, .9)*h[1]); n = ey if f == 0 else ez*s; m.mechon(p - n*.02, uni(n*.8 + V(az.uniform(-1, 1), az.uniform(-.6, .6), az.uniform(-1, 1))), az.uniform(.10, .24), .012, .008, TR[2], TR[0], arriba=n, mat='Mate', quilla=.6)
def rollo(m, c, giro_, r=1.05, l=1.25, az=None):
    """Rollo de pasto con su espiral."""
    R = ry(giro_); e, u, s = R @ X, Y, R @ Z; c = np.asarray(c, float); K = 22; q = lambda z, f: np.array([c + e*z + (u*math.cos(a) + s*math.sin(a))*r*f for a in (2*math.pi*(k + .5)/K for k in range(K))]); m.loft([q(-l/2, .93), q(-l/2 + .07, 1), q(-.18, 1.008), q(.18, 1.008), q(l/2 - .07, 1), q(l/2, .93)], lambda t, k, o, n: mz(TR[1], TR[2], .5*(k % 3 == 0) + .3*az.random()), 'Mate', jit=.06)
    for sg in (1, -1):
        P = []
        for i in range(58): a = i*.42; f = .90*(1 - i/60); P.append(c + e*sg*(l/2 + .012) + (u*math.cos(a) + s*math.sin(a))*r*f)
        m.tubo(P, [.020]*len(P), TR[2], 'Mate', n=4, jit=.05)
    for z in (-.35, 0, .35): m.loft([q(z - .012, 1.016), q(z + .012, 1.016)], MA[2], 'Mate', (False, False), jit=.02)
    for i in range(46): a, z = az.uniform(0, 6.283), az.uniform(-.5, .5)*l; n = u*math.cos(a) + s*math.sin(a); m.mechon(c + e*z + n*r*.98, uni(n*.7 + V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))), az.uniform(.10, .28), .012, .008, TR[2], TR[0], arriba=n, mat='Mate', quilla=.6)
def murallas(m):
    """Las dos paredes del paso, con un rollo encima de cada una y unos fardos caídos."""
    az = random.Random(12); m.pieza('Fardos', (0, 0, -7))
    for sg in (1, -1):
        for f in range(6 if sg > 0 else 7):
            n = 5 - f//2; 
            for i in range(n):
                for k in (0, 1):
                    x = sg*(2.35 + 1.27*i + .30*(f % 2) + .20*f + az.uniform(-.05, .05)); z = -7.2 - .72*k - .10*f + az.uniform(-.05, .05) + .35*i; fardo(m, (x, alto(x, z) + .30 + .605*f, z), az.uniform(-.07, .07) + sg*.10, az=az)
        rollo(m, (sg*4.4, 1.03, -4.6 + .5*sg), .5*sg + .2, az=az); rollo(m, (sg*7.4, 1.05, -3.6), -.7*sg, 1.08, az=az)
    fardo(m, (3.0, .30, -4.35), .5, az=az); fardo(m, (-2.9, .30, -5.2), -.35, az=az); fardo(m, (-3.05, .90, -5.25), -.15, az=az, inclina=.03); fardo(m, (5.9, .30, 1.2), 1.2, az=az); fardo(m, (-6.3, .30, .8), .25, az=az); fardo(m, (-6.2, .90, .85), .6, az=az)

def cerca(m):
    az = random.Random(5); m.pieza('Cerca', (0, 0, 0))
    for sg in (1, -1):
        P = [V(sg*(8.6 + .25*i), 0, -4.0 + 2.05*i) for i in range(7)]
        for i, p in enumerate(P):
            p = p + V(0, alto(p[0], p[2]), 0); t = V(az.uniform(-.05, .05), 1, az.uniform(-.05, .05)); m.caja(p + t*.55, X, uni(t), Z, (.085, .68, .085), lambda u, k, c, n: MA[1] if n[1] < .6 else MA[0], 'Mate', b=.25, jit=.06); P[i] = p; m.gema(p + t*1.23, Y, .10, .10, MA[1], 'Mate', n=4)
        for i in range(6):
            a, b = P[i], P[i + 1]; rota = sg > 0 and i == 3
            for h in (.42, .86):
                q = b if not (rota and h > .5) else mz(a, b, .62) - V(0, .62, 0); d = uni(q - a); s = uni(np.cross(Y, d)); L = np.linalg.norm(q - a)/2; m.caja((a + q)/2 + V(0, h, 0), s, np.cross(d, s), d, (.030, .070, L + .10), lambda u, k, c, n: MA[0] if n[1] > .5 else MA[1], 'Mate', b=.3, jit=.06)
def trigal(m):
    az = random.Random(8); m.pieza('Trigo', (0, 0, 0)); n = 0
    while n < 900:
        a, r = az.uniform(0, 6.283), 10.8 + 17*az.random()**1.3; x, z = r*math.cos(a), r*math.sin(a)
        if tierra(x, z) > .15 or (z > 6 and abs(x) < 7): continue
        n += 1; h = az.uniform(.75, 1.15); o = V(x, alto(x, z) - .02, z); v = V(az.uniform(-.10, .10) + .10, 0, az.uniform(-.10, .10)); t = o + V(0, h, 0) + v; m.tubo([o, mz(o, t, .55) + v*-.15, t], [.012, .010, .008], [TR[2], TR[1]], 'Mate', n=3, jit=.05); d = uni(v*1.6 + V(0, 1, 0)); m.loft([ovalo(t + d*q, X, Z, w, w, n=5) for q, w in ((-.02, .010), (.05, .034), (.13, .032), (.24, .004))], lambda u, k, c, nn: TR[0] if k % 2 else TR[1], 'Mate', jit=.06)
        for k in range(3): b = k*2.1 + a; m.mechon(t + d*.10, uni(d + V(math.cos(b), 0, math.sin(b))*.35), .20, .006, .004, TR[1], TR[0], arriba=Z, mat='Mate', quilla=1)

def texto(m, txt, f, h, col, mat='Mate', fuente=None, alza=.004, grosor=.006, **k):
    """Letras recortadas en chapa: f(x, y) -> (punto, normal); h = alto de la mayúscula."""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    from shapely.geometry import Polygon
    tp = TextPath((0, 0), txt, size=100, prop=FontProperties(fname=fuente) if fuente else FontProperties(family='DejaVu Sans', weight='bold')); P = [Polygon(q) for q in tp.to_polygons() if len(q) > 3]; q = None
    for g in P: g = g if g.is_valid else g.buffer(0); q = g if q is None else q.symmetric_difference(g)
    x0, y0, x1, y1 = q.bounds; e = h/72.0
    from shapely.affinity import affine_transform
    q = affine_transform(q, [e, 0, 0, e, -(x0 + x1)/2*e, 0]); q = q.simplify(h*.012)
    for g in ([q] if q.geom_type == 'Polygon' else q.geoms): placa(m, f, g, du=h*3, dv=h*3, grosor=grosor, alza=alza, col=col, mat=mat, cara_interior=False, **k)
    return (x1 - x0)*e
def letrero(m):
    """«PROHIBIDO ZORROS», con el retrato tachado."""
    c = V(4.55, 1.28, -1.45); g = -.42; R = ry(g) @ rz(-.05); ex, ey, ez = R @ X, R @ Y, R @ Z; m.pieza('Letrero', c); az = random.Random(4)
    for s in (-.55, .55): m.caja(c + ex*s + ey*-.62 - ez*.05, ex, ey, ez, (.055, .78, .045), lambda u, k, q, n: MA[1], 'Mate', b=.3, jit=.06)
    for i in range(3): m.caja(c + ey*(.30 - .27*i) + ex*az.uniform(-.03, .03), ex, ey, ez, (.80 + az.uniform(-.03, .03), .125, .028), lambda u, k, q, n: MA[0] if n @ ez > .5 else MA[1], 'Mate', b=.3, jit=.05)
    f = lambda dx, dy: (lambda x, y: (c + ex*(x + dx) + ey*(y + dy) + ez*.029, ez)); ne = MA[3]; texto(m, 'PROHIBIDO', f(.16, .235), .115, ne); texto(m, 'ZORROS', f(.16, .035), .155, RO[1]); texto(m, 'firmado: el General', f(.16, -.235), .055, ne)
    cx, cy = -.52, .10; pl = lambda L, col, h=.0: placa(m, f(cx, cy), L, du=9, dv=9, grosor=.004, alza=.004 + h, col=col, mat='Mate', cara_interior=False); pl([(-.13, .16), (-.06, .06), (.06, .06), (.13, .16), (.135, .0), (.06, -.10), (0, -.155), (-.06, -.10), (-.135, .0)], rgb('#e0702a')); pl([(-.10, -.02), (0, .02), (.10, -.02), (.05, -.10), (0, -.15), (-.05, -.10)], BL, .003)
    for s in (1, -1): pl([(s*.03, .015), (s*.075, .040), (s*.065, .005)], ne, .006)
    pl([(-.018, -.125), (.018, -.125), (0, -.155)], ne, .006); ci = [(.205*math.cos(a), .205*math.sin(a)) for a in np.linspace(0, 2*math.pi, 25)[:-1]]; placa(m, f(cx, cy), ci, [[(x*.80, y*.80) for x, y in ci]], du=9, dv=9, grosor=.004, alza=.010, col=RO[0], mat='Mate', cara_interior=False); pl(franja([(-.14, .14), (.14, -.14)], .040), RO[0], .009)

def granero(m):
    """Lejos: el granero rojo con veleta de gallo, el silo y el molino."""
    o = V(-23, alto(-23, -34) - .2, -34); g = .5; R = ry(g); ex, ez = R @ X, R @ Z; m.pieza('Granero', o); W, H, L, T = 5.0, 5.2, 7.5, 9.0; pt = lambda x, y, z: o + ex*x + Y*y + ez*z; S = [(-W, 0), (-W, H), (-W*.62, H + 2.4), (0, T), (W*.62, H + 2.4), (W, H), (W, 0)]
    m.loft([np.array([pt(x, y, z) for x, y in S]) for z in (-L, L)], lambda u, k, c, n: RO[1] if abs(n @ ez) > .5 or k in (0, 5) else MA[3], 'Mate', jit=.03)
    for i in range(-4, 5): m.caja(pt(i*1.05, 3.2, L + .03), ex, Y, ez, (.035, 3.2, .03), RO[2], 'Mate', b=.2)
    def bl(a, b, w=.14): a, b = pt(*a, L + .07), pt(*b, L + .07); d = uni(b - a); s = np.cross(d, ez); m.caja((a + b)/2, s, ez, d, (w, .05, np.linalg.norm(b - a)/2 + w*.6), BL, 'Mate', b=.2)
    for a, b in (((-1.9, 0), (-1.9, 3.6)), ((1.9, 0), (1.9, 3.6)), ((-1.9, 3.6), (1.9, 3.6)), ((-1.8, .1), (1.8, 3.5)), ((1.8, .1), (-1.8, 3.5)), ((-W, H), (-W*.62, H + 2.4)), ((-W*.62, H + 2.4), (0, T)), ((0, T), (W*.62, H + 2.4)), ((W*.62, H + 2.4), (W, H)), ((-.8, 5.4), (.8, 5.4)), ((-.8, 6.9), (.8, 6.9)), ((-.8, 5.4), (-.8, 6.9)), ((.8, 5.4), (.8, 6.9))): bl(a, b)
    q = pt(0, T, 0); m.tubo([q, q + Y*1.5], [.07, .05], MA[3], 'Mate', n=5); ga = [(-.55, .1), (-.75, .45), (-.45, .35), (-.2, .15), (.05, .2), (.2, .5), (.15, .75), (.3, .85), (.42, .7), (.55, .62), (.42, .55), (.38, .2), (.2, -.1), (0, -.2), (-.3, -.15)]; placa(m, lambda x, y: (q + Y*(1.6 + y*1.3) + ex*x*1.3, ez), ga, du=9, dv=9, grosor=.06, col=TR[2], mat='Mate')
    c = pt(W + 3.4, 0, -2); K = 16; q = lambda y, r: np.array([c + V(math.cos(2*math.pi*k/K)*r, y, math.sin(2*math.pi*k/K)*r) for k in range(K)]); m.loft([q(0, 2.2), q(8.2, 2.2), q(9.4, 1.5), q(9.9, .2)], lambda u, k, cc, n: PI[0] if u < .7 else RO[2], 'Mate', jit=.04)
    c = V(24, alto(24, -40), -40); m.pieza('Molino', c + V(0, 10.4, .9), None)
    for a in range(4): b = math.pi/4 + math.pi/2*a; m.tubo([c + V(math.cos(b)*1.9, 0, math.sin(b)*1.9), c + V(math.cos(b)*.35, 10.4, math.sin(b)*.35)], [.10, .07], MA[2], 'Mate', n=4)
    for h, r in ((2.6, 1.50), (5.2, 1.12), (7.8, .73)): [m.tubo([c + V(math.cos(math.pi/4 + math.pi/2*a)*r, h, math.sin(math.pi/4 + math.pi/2*a)*r), c + V(math.cos(math.pi/4 + math.pi/2*(a + 1))*r, h, math.sin(math.pi/4 + math.pi/2*(a + 1))*r)], [.05, .05], MA[2], 'Mate', n=4) for a in range(4)]
    c = c + V(0, 10.4, .9)
    for k in range(12): b = 2*math.pi*k/12; d = V(math.cos(b), math.sin(b), 0); s = V(-math.sin(b), math.cos(b), .5); m.mechon(c + d*.4, d, 1.9, .34, .03, BL, PI[0], arriba=uni(np.cross(d, s)), mat='Mate', perfil=((0, .4), (.5, .85), (1, 1)))

def armar(m):
    m.material('Mate', (0.60, 0.60, 0.60), rug=0.95); suelo(m); murallas(m); cerca(m); trigal(m); letrero(m); granero(m)
if __name__ == '__main__':
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(RAIZ, 'arte3d/pruebas/gallo/Granja.glb')); m = Modelo('Granja', 6); armar(m); m.hornear_luz(sin_piezas=('Trigo', 'Granero', 'Molino'), dirs=48, dist=1.2, minimo=.42, suelo=-1e9); print(m.escribir(sal))
