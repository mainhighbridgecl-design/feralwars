"""Los quince milagros del Angora clérigo y el tiro del bastón: las piezas y cómo se mueven. Lo usan el juego (efectos.glb) y la película: los dos ven lo mismo.

    python3 herramientas/angora2_milagros.py            # dice cuántos triángulos tiene cada pieza

Medidas en bloques, con el clérigo en el origen mirando hacia +Z. Conservan los tamaños, los alcances y los tiempos de juego/datos/habilidades.json; cambia el dibujo.
Todo es suyo: la luz de la lámpara pasa por vidrios de colores, los sellos son rondas de tulipanes, y de cada cosa buena caen plumas. En lo que dura en el suelo brota un tulipán de luz por
segundo y se van cerrando de a uno, así el que está adentro sabe cuánto le queda.
Los movimientos parten de los del Angora anterior (angora_milagros.py, en cuenta-b); las piezas y varios de los gestos son nuevos. Ella los tiene en rosado y coral; él, en azul y turquesa.
Cada milagro es una función f(t, C) -> lista de (malla, número, lugar, giro, escala), con t desde que empieza el gesto y C = de dónde sale, a quién cura y a quién le pega.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from bipedo import rx, ry, rz, lleva, suave, I3
from raton_ladron_huesos import campana, tramo
from raton_ladron import bola
from esfinge_hechizos import onda, destello, lengua, nace, sale_, azar
X, Y, Z, B, TAU, O = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), V(1, 1, 1), 2*math.pi, V(0, 0, 0)
G_ = 9.8

# ------------------------------------------------------------------------------ las mallas
def materiales(m, ella=False):
    f = lambda n, c, e: m.material(n, (.05, .05, .05), emis=c, fuerza=e, rug=.5); c = (lambda a, b: b) if ella else (lambda a, b: a)
    f('Oro', (1.0, .45, .05), 1.32); f('OroLuz', (1.0, .80, .34), 1.55); f('Santa', (1.0, .97, .86), 1.65); f('Cielo', c((.10, .46, 1.0), (1.0, .22, .52)), 1.20); f('CieloLuz', c((.46, .90, 1.0), (1.0, .66, .82)), 1.45); f('Coral', (1.0, .17, .09), 1.25); f('Turq', (.06, .80, .70), 1.20)
    m.material('Blanca', (.70, .74, .86), emis=(.09, .10, .15), fuerza=1.0, rug=.8); m.material('Nube', c((.58, .74, .98), (.98, .72, .84)), emis=c((.08, .16, .32), (.30, .12, .20)), fuerza=1.0, rug=.8); m.material('Marfil', (.90, .84, .72), emis=(.15, .12, .07), fuerza=1.0, rug=.6); m.material('OroM', (.98, .62, .16), emis=(.26, .13, .015), fuerza=1.0, rug=.45); m.material('Pena', (.30, .30, .34), emis=(.030, .030, .042), fuerza=1.0, rug=1.0); m.material('Hoja', (.10, .52, .42), emis=(.02, .16, .12), fuerza=1.0, rug=.7)
    m.material('VeloO', (0, 0, 0), emis=(1.0, .80, .36), fuerza=.92, alfa=.12); m.material('VeloB', (0, 0, 0), emis=c((.80, .92, 1.0), (1.0, .84, .92)), fuerza=.95, alfa=.15); m.material('VeloA', (0, 0, 0), emis=c((.36, .78, 1.0), (1.0, .50, .72)), fuerza=.95, alfa=.50)
    for n, q in (('VitA', (1.0, .62, .10)), ('VitT', (.08, .84, .76)), ('VitC', (1.0, .22, .12)), ('VitB', c((.10, .36, 1.0), (1.0, .34, .62)))): m.material(n, (0, 0, 0), emis=q, fuerza=1.0, alfa=.34)                                 # los vidrios de la lámpara: se ve a través de ellos
    for n, q, e in (('HazO', (1.0, .74, .26), .27), ('HazB', (1.0, .97, .88), .22), ('HazC', c((.20, .62, 1.0), (1.0, .40, .66)), .25), ('BordeO', (1.0, .70, .22), .62), ('BordeB', c((.84, .93, 1.0), (1.0, .86, .93)), .58), ('Fulgor', (1.0, .84, .44), .30)): m.material(n, (0, 0, 0), emis=q, fuerza=e, alfa=0.0)          # alfa 0: se suma a lo de atrás
def haz(m, mat, n=28, K=3):
    """Un cilindro de luz que se suma: más fuerte abajo. En la película son tres, uno dentro de otro; en el juego lo hace el sombreador."""
    for k in range(K):
        b = (1 - k/K)**1.4 + .02
        for i in range(n): t0, t1 = TAU*i/n, TAU*(i + 1)/n; q = lambda t, y: V(math.cos(t), y, math.sin(t)); m.cara(np.array([q(t0, 0), q(t0, b), q(t1, b), q(t1, 0)]), V(math.cos(t0), 0, math.sin(t0)), B, mat)
def dos(m, q, mat, col=B):
    """Una cara que se ve por los dos lados."""
    q = np.asarray(q, float); n = m._normal(q); m.cara(q, n, col, mat); m.cara(q[::-1], -n, col, mat)
def placa(m, P, g, mat, canto=None, c=O, ex=X, ey=Y):
    """Un polígono convexo con espesor. P: puntos (x, y) en orden; g: medio espesor; ex, ey: hacia dónde van la x y la y."""
    n = cruz(ex, ey); a = np.array([c + ex*x + ey*y + n*g for x, y in P]); b = np.array([c + ex*x + ey*y - n*g for x, y in P]); s = m._normal(a) @ n; a, b = (a, b) if s > 0 else (a[::-1], b[::-1]); m.cara(a, n, B, mat); m.cara(b[::-1], -n, B, mat); k = len(a)
    for i in range(k): j = (i + 1) % k; q = np.array([a[i], b[i], b[j], a[j]]); m.cara(q, m._normal(q), B, canto or mat)
PER = ((0, 0), (.08, .05), (.16, .40), (.34, .86), (.56, 1.0), (.76, .86), (.91, .48), (1.0, .02)); US = (.09, .16, .30, .45, .60, .74, .88, 1.0)
def plumita(m, c, d, n, L=1.0, w=.17, mats=('Santa', 'Oro', 'Cielo'), eje='OroLuz', dobla=.16, tuerce=.05, cortes=((3, 1), (5, -1)), seg=US):
    """Una pluma de luz: el plumón claro abajo, el oro al medio y la punta celeste, como la que le cayó en la nariz."""
    d = uni(d); n = np.asarray(n, float); n = uni(n - d*(n @ d)); s = cruz(n, d); c = np.asarray(c, float); P = lambda u: c + d*L*u + n*dobla*L*2*u*(1 - u) + s*tuerce*L*math.sin(math.pi*u); per = lambda u: float(np.interp(u, [q[0] for q in PER], [q[1] for q in PER]))
    for la in (1, -1):
        for i, (a, b) in enumerate(zip(seg[:-1], seg[1:])): f = lambda u, k=1.0: P(min(1.0, u + .07*per(u)*k)) + (s*la - n*.26)*w*L*per(u)*k; u = (a + b)/2; dos(m, [P(a), P(b), f(b, .60 if (i, la) in cortes else 1.0), f(a)], mats[0] if u < .24 else mats[1] if u < .80 else mats[2])
    m.tubo([P(0), P(.30), P(.62), P(.98)], [.013*L, .014*L, .010*L, .002*L], B, eje, n=3, jit=0)
ALM = ((0, .02), (.10, .42), (.26, .86), (.42, 1.0), (.62, .78), (.82, .36), (1, 0))                                       # el contorno del pétalo de tulipán: almendrado, con la punta fina
def petalito(m, c, d, s, L, w, g, mat, rizo=0.0, canto=None):
    """Un pétalo plano con espesor, de c hacia d; s es su costado y rizo, cuánto se le va la punta hacia ese lado."""
    lat = lambda u: rizo*L*u*u; P = [(-ww*w + lat(u), u*L) for u, ww in ALM] + [(ww*w + lat(u), u*L) for u, ww in ALM[-2:0:-1]]; ce = c + d*L*.42 + s*lat(.42); n = uni(cruz(s, d))
    Q = [c + s*x + d*y for x, y in P]; k = len(Q)
    for i in range(k):
        a, b = Q[i], Q[(i + 1) % k]
        for e in (1, -1): t = np.array([ce + n*g*e, a + n*g*.35*e, b + n*g*.35*e]); nn = m._normal(t); t, nn = (t, nn) if nn @ n*e > 0 else (t[::-1], -nn); m.cara(t, nn, B, mat if e > 0 else canto or mat)
def tulip(m, r, g, mat, mat2=None, c=O, ex=X, ey=Y):
    """El emblema: tres pétalos y dos hojitas."""
    q = lambda x, y: c + ex*x*r + ey*y*r; mat2 = mat2 or mat
    for sg in (1, -1): d = uni(ey*.90 + ex*sg*.46); petalito(m, q(sg*.10, -.34), d, uni(ex*.90 - ey*sg*.46), 1.12*r, .24*r, g, mat2, .20*sg); d = uni(ex*sg + ey*.10); petalito(m, q(sg*.04, -.62), d, uni(ey - ex*sg*.10)*sg, .60*r, .10*r, g, mat2, .34*sg*sg)
    petalito(m, q(0, -.42) + uni(cruz(ex, ey))*g*.8, ey, ex, 1.24*r, .30*r, g, mat)
def astro(m, r, g, mat, mat2, c=O, ex=X, ey=Y, k=.62):
    """La estrella de ocho puntas de los azulejos: dos cuadrados cruzados."""
    q = lambda i, e: c + (ex*math.sin(TAU*i/16) + ey*math.cos(TAU*i/16))*r*(1 if i % 2 == 0 else k) + uni(cruz(ex, ey))*g*e
    ce = lambda e: c + uni(cruz(ex, ey))*g*2.2*e
    for i in range(16):
        for e in (1, -1): t = np.array([ce(e), q(i, .2*e), q(i + 1, .2*e)]); n = m._normal(t); n0 = uni(cruz(ex, ey))*e; t, n = (t, n) if n @ n0 > 0 else (t[::-1], -n); m.cara(t, n, B, mat if (i//2 + i) % 2 else mat2)
def glifo(m, k):
    """Los azulejos que dan la vuelta: tulipán, estrella de ocho, pluma y polilla, con su marco de rombo."""
    P = [V(0, .50, 0), V(.42, 0, 0), V(0, -.50, 0), V(-.42, 0, 0)]
    for a, b in zip(P, P[1:] + P[:1]): d = uni(b - a); L = float(np.linalg.norm(b - a)); placa(m, [(-.02, -.028), (L + .02, -.028), (L + .02, .028), (-.02, .028)], .035, 'Oro', None, a, d, cruz(Z, d))
    dos(m, [P[0], P[3], P[2], P[1]], ('VitB', 'VitT', 'VitC', 'VitA')[k])
    if k == 0: tulip(m, .27, .030, 'OroLuz', 'Santa', Y*.04)
    elif k == 1: astro(m, .25, .030, 'OroLuz', 'Santa')
    elif k == 2: placa(m, [(-.17, -.27), (-.02, -.08), (.15, .27), (-.10, .10)], .045, 'OroLuz'); placa(m, [(-.17, -.27), (.12, -.02), (.15, .27)], .045, 'Santa')
    else: [(petalito(m, V(sg*.02, .02, 0), uni(V(sg, .70, 0)), uni(V(.70, -sg, 0)), .28, .10, .030, 'OroLuz'), petalito(m, V(sg*.02, -.02, 0), uni(V(sg, -.75, 0)), uni(V(.75, sg, 0)), .21, .085, .030, 'Santa')) for sg in (1, -1)]; m.gema(O, Y, .035, .15, B, 'Santa', n=4)
def banda(m, r0, r1, mat, n=56, y=.012):
    q = lambda k, r: V(math.sin(TAU*k/n)*r, y, math.cos(TAU*k/n)*r)
    for i in range(n): m.cara(np.array([q(i, r0), q(i, r1), q(i + 1, r1), q(i + 1, r0)]), Y, B, mat)
def raya(m, a, b, w, mat, y=.012): a, b = np.asarray(a, float)*V(1, 0, 1) + Y*y, np.asarray(b, float)*V(1, 0, 1) + Y*y; s = uni(cruz(Y, b - a))*w; q = np.array([a - s, a + s, b + s, b - s]); n = m._normal(q); m.cara(q if n[1] > 0 else q[::-1], Y, B, mat)
def ico(k=2):
    """Una esfera de triángulos parejos."""
    f = (1 + math.sqrt(5))/2; P = [uni(V(*q)) for q in ((-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1))]; T = [(P[a], P[b], P[c]) for a, b, c in ((0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1))]
    for _ in range(k): T = [t for a, b, c in T for ab, bc, ca in ((uni(a + b), uni(b + c), uni(c + a)),) for t in ((a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca))]
    return T
def ala(m, sg, n=(9, 8, 10)):
    """Un ala de luz desplegada hacia su lado, vista de frente, con el hombro en el origen."""
    H = np.array([(0, 0, 0), (.22, .30, .06), (.52, .60, .13), (.88, .74, .20), (1.10, .64, .24)]); hu = lambda u: np.array([np.interp(u, np.linspace(0, 1, 5), H[:, i]) for i in range(3)])*V(sg, 1, -1)
    def pl(u, L, a, w, z, mats): a = math.radians(a); d = uni(V(sg*math.sin(a), -math.cos(a), -.10)); plumita(m, hu(u) + V(0, 0, z), d, Z, L, w/L, mats, 'OroLuz', dobla=-.10, tuerce=-.06*sg, cortes=(), seg=(.03, .16, .40, .66, .86, 1.0))
    for i in range(n[0]): pl(1 - i*.045, 1.02 - .045*i - (0 if i else .10), 128 - 9.5*i, .085, .000 + .006*i, (('Nube', 'Blanca', 'CieloLuz'), ('Nube', 'Nube', 'CieloLuz'))[i % 2])
    for i in range(n[1]): pl(.60 - i*.068, .70 - .032*i, 46 - 5*i, .085, .060 + .005*i, (('Nube', 'Nube', 'OroLuz'), ('Nube', 'Blanca', 'OroLuz'))[i % 2])
    for i in range(n[2]): pl(1 - i*.096, .40 - .012*i, 112 - 10*i, .075, .100 + .004*i, (('Nube', 'Blanca', 'Santa'), ('Nube', 'Nube', 'Santa'))[i % 2])
    m.tubo([hu(u) + Z*.12 for u in np.linspace(0, 1, 9)], [.034*(1 - .6*u) for u in np.linspace(0, 1, 9)], B, 'OroLuz', n=5, jit=0)
def vitral(m, k=2, domo=False):
    """La burbuja: un globo de vidrios de colores con sus plomos de oro, como la lámpara. De frente casi no se ve."""
    F = ('VitA', 'VitT', 'VitB', 'VitC', 'VitT', 'VitA', 'VitB')
    for i, t in enumerate(ico(k)):
        c = sum(t)/3
        if (i*7 + i//5) % 5 > 1: continue                                                                               # dos de cada cinco: los demás son aire, para que se lo vea adentro
        q = np.array([c + (p - c)*.80 for p in t]); dos(m, q, F[(i*5 + i//4) % 7]); [m.tubo([q[j], q[(j + 1) % 3]], [.0075]*2, B, 'OroLuz', n=3, jit=0) for j in range(3)]
def mallas(ella=False):
    m = Modelo('Milagros', 9); materiales(m, ella); p = lambda n: m.pieza(n, (0, 0, 0)); az = random.Random(6)
    p('Pluma0'); plumita(m, -Y*.5, Y, Z, mats=('Santa', 'Santa', 'Cielo'), cortes=()); p('Pluma1'); plumita(m, -Y*.5, Y, Z, w=.20, dobla=-.22, tuerce=-.08, mats=('Santa', 'Oro', 'Cielo'), cortes=((4, 1),)); p('PlumaB'); plumita(m, -Y*.5, Y, Z, w=.19, mats=('Blanca', 'Blanca', 'CieloLuz'), dobla=.24, tuerce=.07)
    p('Cruz'); tulip(m, .50, .060, 'Santa', 'Oro')                                                                         # lo que sube cuando cura: tulipanes de luz (en el juego conserva el nombre de siempre)
    for k in range(4): p(f'Runa{k}'); glifo(m, k)
    p('Sello'); banda(m, .980, 1.0, 'Oro', 72); banda(m, .935, .943, 'OroLuz', 72); banda(m, .620, .630, 'Oro', 64); an = lambda i, r: V(math.sin(TAU*i/8)*r, 0, math.cos(TAU*i/8)*r)
    for i in range(8):                                                                                                  # ocho tulipanes en ronda, con sus hojas dándose la mano
        d = uni(an(i, 1.0)); s = V(d[2], 0, -d[0]); tulip(m, .150, .0010, 'OroLuz', 'Cielo', d*.790 + Y*.013, s, d); d2 = uni(an(i + .5, 1.0)); s2 = V(d2[2], 0, -d2[0]); [petalito(m, d2*.660 + Y*.013, uni(d2*.5 + s2*e), uni(s2*.5 - d2*e), .150, .026, .0010, 'Turq', .3*e) for e in (1, -1)]; m.gema(d2*.890 + Y*.013, Y, .022, .003, B, 'Coral', n=6)
    astro(m, .30, .0014, 'OroLuz', 'Cielo', Y*.014, X, -Z, .70); astro(m, .15, .0016, 'Santa', 'OroLuz', Y*.017, X, -Z, .70)
    p('Sello2'); banda(m, .430, .438, 'OroLuz'); banda(m, .845, .851, 'Oro')
    for i in range(12): a = TAU*i/12; d, s = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); petalito(m, d*.445 + Y*.013, d, s, .150, .036, .001, ('Oro', 'Cielo')[i % 2])
    for n, a, b in (('OndaO', 'Oro', 'OroLuz'), ('OndaB', 'CieloLuz', 'Santa'), ('OndaC', 'Cielo', 'CieloLuz')): p(n); onda(m, 1.0, .030 if n == 'OndaC' else .016, a, b)
    for n, q in (('DestO', ('Oro', 'OroLuz', 'Santa')), ('DestB', ('CieloLuz', 'Santa')), ('DestC', ('Cielo', 'CieloLuz'))): p(n); destello(m, q)
    for n in ('HazO', 'HazB', 'HazC'): p(n); haz(m, n)
    for sg, l in ((1, 'D'), (-1, 'I')): p('Ala' + l); ala(m, sg)
    p('BordeO'); [m.cara(np.array(t), uni(sum(t)), B, 'BordeO') for t in ico(2)]; p('BordeB'); [m.cara(np.array(t), uni(sum(t)), B, 'BordeB') for t in ico(2)]; p('Vitral'); vitral(m)
    p('BordeDomo'); [m.cara(np.array(t), uni(sum(t)), B, 'BordeB') for t in ico(2) if min(q[1] for q in t) > -.05]
    p('PlumaDomo'); te = lambda u: u*math.pi/2; Pd = lambda u, x=0.0, r=1.0: V(math.sin(x)*math.cos(te(u))*r, math.sin(te(u))*r, math.cos(x)*math.cos(te(u))*r); wd = lambda u: .250*float(np.interp(u, (0, .05, .14, .55, .85, 1), (.10, .34, .96, 1.0, .96, .90))); ud = np.linspace(0, .97, 11)       # doce plumas gigantes que cierran la cúpula, con vidrio entre las barbas
    for i, (a, b) in enumerate(zip(ud[:-1], ud[1:])): [dos(m, [Pd(a), Pd(b), Pd(b, la*wd(b), 1 - .012), Pd(a, la*wd(a), 1 - .012)], 'VeloB' if i < 7 else ('VitB', 'VitT', 'VitA')[i - 7]) for la in (1, -1)]
    m.tubo([Pd(u) for u in ud], [.0135*(1 - .75*u) for u in ud], B, 'OroLuz', n=3, jit=0); [m.tubo([Pd(u, la*wd(u), 1 - .012) for u in ud], [.0055]*len(ud), B, 'Santa', n=3, jit=0) for la in (1, -1)]
    for la in (1, -1): [m.tubo([Pd(u, la*.02), Pd(u + .07, la*wd(u + .05)*.94, 1 - .010)], [.0040, .0016], B, 'CieloLuz', n=3, jit=0) for u in (.14, .27, .40, .53, .66, .79)]
    p('Grieta')                                                                                                         # la burbuja quebrada
    for k in range(3):
        c = uni(V(math.sin(2.1*k + .4), .25 + .3*math.cos(3*k), math.cos(2.1*k + .4))); s, n = marco(c)
        for i in range(5):
            a = TAU*i/5 + az.uniform(-.3, .3); P = [c]
            for j in range(3): a += az.uniform(-.7, .7); P.append(uni(P[-1] + (s*math.cos(a) + n*math.sin(a))*az.uniform(.12, .22)))
            m.tubo([q*1.006 for q in P], [.013, .011, .008, .001], B, 'Santa', n=3, jit=0)
    [(p(n), placa(m, [(-.40, -.34), (.44, -.22), (.02, .50)], .045, v_, 'OroLuz')) for n, v_ in (('Esquirla', 'OroLuz'), ('EsquirlaT', 'Turq'), ('EsquirlaC', 'Cielo'))]; p('Cubito'); m.caja(O, X, Y, Z, (.5, .5, .5), B, 'OroLuz', b=.2, jit=0)
    p('Gota'); R_ = [np.array([V(math.cos(TAU*i/6)*r, y, math.sin(TAU*i/6)*r) for i in range(6)]) for y, r in ((-.34, .10), (-.24, .25), (-.06, .30), (.14, .20), (.34, .09), (.52, .004))]; m.loft(R_, B, 'Cielo', (True, False), jit=0, jit_p=0); m.gema(V(.17, .02, .17), V(.6, .4, .6), .06, .06, B, 'CieloLuz', n=4)
    p('Humito')
    for i in range(6): a = 2.4*i; r = .30 - .025*i; bola(m, V(math.cos(a)*.34, -.30 + .15*i, math.sin(a)*.30), r, lambda u, k, c, n: mz(rgb('#6b6878'), rgb('#cfcbd8'), min(1, max(0, .35 + .55*float(n[1])))), 'Pena', n=7, jit=.012)
    p('Vela')                                                                                                            # el tulipán de luz que brota del suelo: el tallo, dos hojas y el cáliz; se abre con la luz adentro
    m.tubo([O, V(.012, .10, 0), V(-.006, .20, 0), Y*.27], [.016, .014, .013, .020], B, 'Hoja', n=5, jit=0)
    for sg in (1, -1): petalito(m, V(sg*.010, .01, 0), uni(V(sg*.62, 1, .1*sg)), uni(V(1, -sg*.62, 0)), .24, .034, .010, 'Hoja', .22*sg)
    for i in range(6): a = TAU*i/6; o = V(math.cos(a), 0, math.sin(a)); s = V(-math.sin(a), 0, math.cos(a)); petalito(m, Y*.27 + o*(.020 if i % 2 else .034), uni(Y + o*(.10 if i % 2 else .24)), s, .17, .050, .007, ('OroLuz' if i % 2 else 'Cielo'))
    p('Flama'); lengua(m, O, V(.05, 1, .02), 1.0, .21, V(.05, 0, 0), cols=('Santa', 'OroLuz', 'Oro'), n=6, ese=.05)
    p('Lengua'); lengua(m, O, V(.02, 1, .05), 1.0, .13, V(.10, 0, 0), cols=('Santa', 'OroLuz', 'Oro')); lengua(m, V(.08, 0, .02), V(.30, 1, .10), .62, .085, V(-.2, .1, 0), cols=('OroLuz', 'Oro', 'Cielo'), fase=1); lengua(m, V(-.08, 0, -.02), V(-.30, 1, -.10), .52, .080, V(.2, .1, 0), cols=('OroLuz', 'Oro', 'Cielo'), fase=2)
    p('Farol')                                                                                                           # la lamparita de vidrios que lleva la luz curativa
    R_ = lambda y, r, n=10: [V(math.cos(TAU*(i + .5*(j_ % 2))/n)*r, y, math.sin(TAU*(i + .5*(j_ % 2))/n)*r) for j_ in (0,) for i in range(n)]; an_ = ((-.42, .10), (-.30, .30), (-.05, .44), (.20, .36), (.38, .14))
    for j in range(4):
        a, b = R_(*an_[j]), R_(*an_[j + 1])
        for i in range(10): q = np.array([a[i], b[i], b[(i + 1) % 10], a[(i + 1) % 10]]); ce = q.mean(0); q = ce + (q - ce)*.90; m.cara(q, uni(ce*V(1, .5, 1)), B, ('VitA', 'VitT', 'VitC', 'VitB')[(i*3 + j*2) % 4])
    for y, r in an_[1:4]: h = R_(y, r*1.02); m.tubo(h + h[:2], [.016]*12, B, 'OroLuz', n=3, jit=0)
    m.gema(-Y*.44, -Y, .09, .14, B, 'OroLuz', n=6); m.gema(Y*.42, Y, .12, .16, B, 'OroLuz', n=6); m.gema(O, Y, .16, .24, B, 'Santa', n=6)
    p('Martillo')                                                                                                       # el mango va de 0 a 1,6 en Z; la cabeza, parada, con sus dos caras en Y
    m.tubo([O, Z*.10, Z*1.62], [.050, .056, .052], B, 'OroM', n=6, jit=0); [m.tubo([Z*z, Z*(z + .06)], [.070, .070], B, c_, n=6, jit=0) for z, c_ in ((.16, 'Turq'), (.30, 'Coral'), (.44, 'Turq'), (.58, 'Coral'))]; m.gema(-Z*.03, Z, .085, .12, B, 'OroLuz', n=6); m.caja(Z*1.62, X, Y, Z, (.225, .40, .225), B, 'Marfil', b=.14, jit=0)
    for y in (1, -1): m.caja(Z*1.62 + Y*.37*y, X, Y, Z, (.285, .055, .285), B, 'OroM', b=.3, jit=0); m.caja(Z*1.62 + Y*.445*y, X, Y, Z, (.225, .040, .225), B, 'Santa', b=.3, jit=0); [m.caja(Z*1.62 + Y*.20*y, X, Y, Z, (.240, .050, .240), B, 'Cielo', b=.3, jit=0)]
    for ex, n in ((X, Z), (-X, Z)): astro(m, .20, .018, 'OroLuz', 'Coral', Z*1.62 + ex*.232, -Z*ex[0], Y, .66)
    astro(m, .20, .018, 'OroLuz', 'Coral', Z*1.852, X, Y, .66)
    for s in (1, -1): [plumita(m, Z*1.44 + X*.10*s + Y*(.05*k - .05), uni(V(s*(.62 + .10*k), .34*(k - 1), -.70 + .14*k)), Y, .62 - .07*k, .20, ('Blanca', 'Santa', 'Cielo'), cortes=()) for k in range(3)]
    p('EstrellaL')                                                                                                       # la estrella de ocho puntas
    for sg in (1, -1): astro(m, 1.0, .15, 'OroLuz', 'Oro', O, X, Y*sg, .58)
    m.gema(Z*.30, Z, .15, .08, B, 'Cielo', n=8); m.gema(-Z*.30, -Z, .15, .08, B, 'Cielo', n=8)
    for n, a, b in (('Brillo', 'OroLuz', 'Santa'), ('BrilloC', 'Cielo', 'CieloLuz')): p(n); [m.gema(O, d, .10, h, B, mt, n=4, h2=h) for d, h, mt in ((Y, 1.0, b), (X, .62, a), (Z, .62, a))]
    p('Cometa')                                                                                                         # la cola de la estrella, hacia +Y
    for i in range(18): a = TAU*i/18 + .3*(i % 2); e = V(math.cos(a), 0, math.sin(a)); q = (.46, .30, .40)[i % 3]; lengua(m, e*q + Y*(.10 + .25*(i % 3)), uni(Y + e*(.05 - .10*(i % 2))), (3.4, 2.2, 2.9, 1.7)[i % 4], (.115, .085, .10)[i % 3], -e*.10, e, cols=(('Santa', 'OroLuz', 'Oro'), ('OroLuz', 'Oro', 'Cielo'), ('Santa', 'OroLuz', 'Oro'))[i % 3], n=4, fase=i)
    for no, ma in (('Espiral', ('OroLuz', 'Santa')), ('EspiralC', ('Cielo', 'CieloLuz'))):
     p(no)
     for k in range(2): U = np.linspace(0, 1, 30); m.tubo([V(math.cos(TAU*(k/2 + 1.25*u)), u, math.sin(TAU*(k/2 + 1.25*u))) for u in U], [.026*math.sin(math.pi*min(1, .02 + .97*u)) for u in U], B, ma[k], n=3, jit=0)
    p('EspiralG'); U = np.linspace(0, 1, 40); [m.tubo([V(math.cos(TAU*(k/3 + 1.1*u)), u, math.sin(TAU*(k/3 + 1.1*u))) for u in U], [.0115*math.sin(math.pi*min(1, .02 + .97*u)) for u in U], B, ('OroLuz', 'Santa', 'Oro')[k], n=3, jit=0) for k in range(3)]          # la de los círculos grandes, más fina
    p('Nimbo'); K = 36; T_ = [[V(math.cos(TAU*i/K)*(1 + .035*math.cos(a)), .035*math.sin(a), math.sin(TAU*i/K)*(1 + .035*math.cos(a))) for a in (0, TAU/4, TAU/2, 3*TAU/4)] for i in range(K)]
    for i in range(K):
        for j in range(4): q = np.array([T_[i][j], T_[i][(j + 1) % 4], T_[(i + 1) % K][(j + 1) % 4], T_[(i + 1) % K][j]]); c = V(math.cos(TAU*(i + .5)/K), 0, math.sin(TAU*(i + .5)/K)); n = m._normal(q); q, n = (q, n) if (q.mean(0) - c) @ n > 0 else (q[::-1], -n); m.cara(q, n, B, 'OroLuz' if j in (0, 3) else 'Oro')
    for i in range(12): c = V(math.cos(TAU*i/12), 0, math.sin(TAU*i/12)); m.gema(c*1.12, c, .035, (.13, .08)[i % 2], B, 'Santa', n=4)
    p('GrietaPiso')
    for i in range(9):
        a = TAU*i/9 + az.uniform(-.15, .15); r, P = .12, []
        while r < 1: P.append(V(math.cos(a)*r, 0, math.sin(a)*r)); r += az.uniform(.16, .26); a += az.uniform(-.24, .24)
        for j, (u, w) in enumerate(zip(P[:-1], P[1:])): e = 1 - j/len(P); raya(m, u, w, .030*e, 'Oro', .012); raya(m, u, w, .013*e, 'Santa', .018)
    p('Barra'); q8 = lambda r, z: np.array([V(math.cos(TAU*i/6)*r, math.sin(TAU*i/6)*r, z) for i in range(6)]); m.loft([q8(1, 0), q8(1, 1)], B, 'Santa', (True, True), jit=0, jit_p=0); p('Fulgor'); q16 = lambda z: [V(math.cos(TAU*i/16), math.sin(TAU*i/16), z) for i in range(17)]; [m.cara(np.array([a, b, c_, d_]), uni((a + b)*V(1, 1, 0)), B, 'Fulgor') for a, b, c_, d_ in ((q16(0)[i], q16(0)[i + 1], q16(1)[i + 1], q16(1)[i]) for i in range(16))]
    p('Rayito'); m.loft([np.array([V(math.cos(TAU*i/4)*r_, math.sin(TAU*i/4)*r_, z) for i in range(4)]) for z, r_ in ((0, .3), (.12, 1.0), (.45, .62), (1, .01))], B, 'Santa', (True, False), jit=0, jit_p=0)
    p('Saeta'); m.gema(O, Z, .10, .46, B, 'Santa', n=6, h2=.30); [plumita(m, -Z*.10 + (X*math.cos(a) + Y*math.sin(a))*.04, uni(-Z + (X*math.cos(a) + Y*math.sin(a))*.34), X*math.cos(a) + Y*math.sin(a), .74, .20, ('Santa', 'OroLuz', 'Oro'), cortes=()) for a in (TAU/12, TAU*5/12, TAU*9/12)]
    return m

# ------------------------------------------------------------------------------ cómo se mueven
class De:
    """De dónde sale y a quién le toca, en el marco del clérigo. mano(t), estrella(t): la palma izquierda y la estrella del cayado; blancos y aliados: [(x, z, alto)], el primero es el elegido."""
    def __init__(s, mano=None, estrella=None, blancos=((0, 4.0, 1.6),), aliados=((1.6, 2.4, 2.0),)):
        s.mano, s.estrella = mano or (lambda t: V(.16, 1.44, .96)), estrella or (lambda t: V(-.45, 1.95, .55)); f = lambda L: ([V(q[0], 0, q[1]) for q in L], [float(q[2]) if len(q) > 2 else 1.6 for q in L]); s.bl, s.hb = f(blancos); s.am, s.ha = f(aliados)
    def pecho(s, i=0): return s.bl[i] + Y*s.hb[i]*.55
DU = dict(luz_curativa=2.9, circulo_de_luz=6.8, bendicion=6.0, oracion=4.2, renacer=2.9, escudo_de_luz=7.0, purificar=1.9, luz_cegadora=1.4, barrera_sagrada=7.0, santuario=6.2, rayo_sagrado=1.5, martillo_de_luz=2.6, chispas_santas=1.5, estrella_fugaz=2.4, juicio=2.6)
SALE = dict(luz_curativa=.80, circulo_de_luz=.20, bendicion=.20, oracion=1.50, renacer=.20, escudo_de_luz=.20, purificar=.20, luz_cegadora=.20, barrera_sagrada=.20, santuario=.20, rayo_sagrado=.20, martillo_de_luz=.20, chispas_santas=.20, estrella_fugaz=.20, juicio=.20)
def rebota(u): return 1 + .22*math.exp(-6*u)*math.sin(11*u) if u > 0 else 0.0
def crece(w, T=.22): return 0.0 if w <= 0 else suave(min(1, w/T))*(1 + .16*math.exp(-9*w)*math.cos(16*w))
def se_va(t, t1, T=.35): return 1 - suave((t - t1 + T)/T)
def polvo_luz(L, t, t0, t1, f, n, k0=0, e=.07, malla='Brillo', T=(.7, 1.3)):
    """Chispitas que nacen, suben y se apagan, una y otra vez, entre t0 y t1. f(i, u, azar) dice dónde."""
    for i in range(n):
        q = azar('pl', k0, i); D = q.uniform(*T); u = ((t - t0)/D + q.random()) % 1.0
        if t0 < t < t1 + .3: L.append((malla, k0*60 + i, f(i, u, q), ry(3*u + i), e*q.uniform(.6, 1.35)*nace(u, .25, .4)*suave(min(1, (t - t0)/.2))*suave(min(1, (t1 + .3 - t)/.3))))
def cruces(L, t, t0, c, h, n=9, r=.55, dura=1.0, k0=0, e=.20):
    """Las crucecitas que suben en caracol alrededor del que se cura."""
    for i in range(n):
        q = azar('cr', k0, i); w = (t - t0 - .055*i)/(dura*q.uniform(.75, 1.0)); a = TAU*(i/n*2.4 + .55*w) + k0
        if 0 < w < 1: L.append(('Cruz', k0*20 + i, c + V(math.cos(a)*r*(1 - .25*w), .15 + h*1.12*sale_(w*.75), math.sin(a)*r*(1 - .25*w)), ry(2.2*t + i), e*q.uniform(.75, 1.2)*nace(w, .18, .40)))
def plumas(L, t, t0, c, n, r, alto, k0=0, e=.34, cae=.75, malla=None, D=9.0, quedan=.5, reparte=1.6):
    """Plumas que bajan meciéndose, llegan al suelo, descansan un momento y se apagan."""
    for i in range(n):
        q = azar('pu', k0, i); a, d = q.uniform(0, TAU), r*math.sqrt(q.random()); h = alto*q.uniform(.75, 1.15); s = t0 + q.uniform(0, reparte); w = t - s; T = h/(cae*q.uniform(.8, 1.25)); f = q.uniform(1.5, 2.3); ph = q.uniform(0, TAU)
        if w <= 0 or t > t0 + D: continue
        y = max(.05, h - h*w/T); k = suave(w/.25)*(1 - suave((w - T - quedan)/.4))*(1 - suave((t - t0 - D + .4)/.4)); m_ = math.sin(TAU*w/f + ph)*(1 if y > .06 else 0)
        if k > .01: L.append((malla or f'Pluma{i % 2}', k0*60 + i, c + V(math.cos(a)*d, y, math.sin(a)*d) + V(math.cos(ph), 0, math.sin(ph))*.24*math.sin(TAU*min(w, T)/f + ph), ry(a + .5*min(w, T)) @ (rz(math.radians(90)) @ rx(math.radians(90)) if y < .06 else rz(math.radians(66 + 34*m_)) @ rx(math.radians(30*m_))), e*q.uniform(.8, 1.2)*k))
def velas(L, t, t0, c, n, r, D, k0=0, e=1.0, giro=0.0):
    """Los tulipanes de luz del suelo: uno por segundo que dura. Brotan uno detrás de otro y se van cerrando de a uno."""
    for i in range(n):
        a = giro + TAU*i/n; x = c + V(math.sin(a)*r, 0, math.cos(a)*r); w = t - t0 - .05*i; ap = t0 + D*(i + 1)/n; k = crece(w, .18)*(1 - suave((t - t0 - D - .15)/.35))
        if k <= .01: continue
        ab = suave((w - .05)/.35)*(1 - .55*suave((t - ap + .15)/.3)); L.append(('Vela', k0 + i, x, ry(a), V(.60 + .80*ab, 1.35, .60 + .80*ab)*e*k)); f = suave((w - .10)/.12)*(1 - suave((t - ap + .10)/.10)); s = 1 + .10*math.sin(TAU*(3.1*t + i*.37)) + .06*math.sin(TAU*(7.3*t + i*.71))
        if f > .01: L.append(('Flama', k0 + i, x + Y*.36*e*k, ry(a + .4*math.sin(5*t + i)), V(.26, .30*s, .26)*e*f)); L.append(('HazO', 200 + k0 + i, x, I3, V(.24, .62, .24)*e*f))
        u = (t - ap)/.8
        if 0 < u < 1: L.append((f'Pluma{i % 2}', 900 + k0 + i, x + Y*(.45*e + .75*u) + X*.10*math.sin(7*u), ry(3*u) @ rz(.5*math.sin(6*u)), .24*e*nace(u, .2, .5)))
def estallido(L, t, t0, c, r, k0=0, malla='O', n=10, onda_=True, vy=(2.0, 4.0), brilla=True):
    """Reventón de luz: el destello, la onda y chispas con peso."""
    u = (t - t0)/.30
    if brilla and 0 < u < 1: L.append(('Dest' + malla, k0, c, ry(k0 + 2*u) @ rx(u), r*nace(u, .15, .70)))
    u = (t - t0)/.50
    if onda_ and 0 < u < .9: L.append(('Onda' + malla, k0, c*V(1, 0, 1) + Y*.02, ry(k0), V(1, .6 + .6*(1 - u), 1)*r*(.25 + 1.0*sale_(u))))
    for i in range(n):
        q = azar('es', k0, i); w = t - t0; T = q.uniform(.45, .80); a = q.uniform(0, TAU); v = q.uniform(1.2, 2.6)*r**.5; g = q.uniform(*vy)
        if 0 < w < T: x = c + V(math.cos(a)*v*w, g*w - G_*.5*w*w, math.sin(a)*v*w); x[1] = max(.05, x[1]); L.append(('BrilloC' if malla == 'C' else 'Brillo', k0*20 + i, x, ry(9*w + i) @ rx(5*w), .11*(1 - (w/T)**2)))

# ---- sanación
def luz_curativa(t, C):
    """Una lamparita de vidrios que se le prende en la zarpa y le regala al otro. Donde cae se abre una columna de luz tibia."""
    ts = .80; L, lu = [], []; c, h = C.am[0], C.ha[0]; m_ = C.mano(min(t, ts)); k = suave((t - .24)/.34)
    if .22 < t < ts: s = 1 + .12*math.sin(TAU*t*7); L.append(('Farol', 0, m_ + Y*.24, ry(2*t), .42*s*k)); L.append(('BordeO', 0, m_ + Y*.22, I3, .34*k*(1 + .06*math.sin(TAU*t*5)))); lu.append((m_ + Y*.2, 'O', 1.2*k))
    for i in range(7):                                                                                                  # junta plumitas de luz
        w = (t - .16 - .055*i)/.40
        if 0 < w < 1 and t < ts: a = TAU*(i/7*2 + .7*w); r = .85*(1 - w)**1.2; L.append((f'Pluma{i % 2}', i, m_ + V(math.cos(a)*r, .18 + .55*(1 - w), math.sin(a)*r), ry(a) @ rz(1.2 - w), .24*nace(w, .2, .25)))
    u = (t - ts)/.16; a, b = C.mano(ts) + Y*.2, c + Y*(h*1.05)
    if 0 <= u < 1: x = mz(a, b, u) + Y*.55*math.sin(math.pi*u); L.append(('Farol', 0, x, ry(9*t) @ rz(.4*math.sin(9*t)), .46)); [L.append(('Brillo', 300 + i, mz(a, b, u - .07*i) + Y*.55*math.sin(math.pi*(u - .07*i)), ry(i), .13*(1 - i/8))) for i in range(1, 7) if u - .07*i > 0]; lu.append((x, 'O', 1.6))
    t1 = ts + .13; w = t - t1; k = crece(w, .18)*(1 - suave((w - .75)/.45))
    if k > .01: L += [('HazO', 0, c, I3, V(.78*k, h*1.70, .78*k)), ('HazB', 0, c, I3, V(.46*k, h*2.1, .46*k)), ('Espiral', 0, c, ry(-4.2*t), V(.72*k, h*1.25*suave(w/.4) + .05, .72*k)), ('Sello', 0, c, ry(.9*t), V(1, 1, 1)*.92*k)]; lu.append((c + Y*h*.6, 'O', 2.6*k))
    cruces(L, t, t1 + .02, c, h, 11, .62, 1.10); plumas(L, t, t1 + .05, c, 6, .75, h*1.25, 1, .28, 1.1, quedan=.1, reparte=.4)
    u = (t - t1 - .10)/.85
    if 0 < u < 1: L.append(('Nimbo', 0, c + Y*(h*1.06 + .30*(1 - sale_(u*1.6)) + .04*math.sin(6*u)), ry(2*t), V(1, 1.2, 1)*.34*nace(u, .18, .30)))
    estallido(L, t, t1, c + Y*.10, .85, 0, n=6); return L, dict(sale=ts, cura=[t1], luces=lu)
def circulo_de_luz(t, C, R=3.0, D=6.0):
    """Un círculo con su huella en el medio, runas que dan la vuelta y seis velas: una por cada segundo."""
    ts = .20; L, lu = [], []; w = t - ts; c = O; k = crece(w, .30)*(1 - suave((w - D - .05)/.40))
    if k > .01:
        la = 1 + .035*math.exp(-5*(w % 1.0)); L += [('Sello', 0, c, ry(.22*t), V(R*k, 1, R*k)), ('Sello2', 0, c + Y*.004, ry(-.34*t), V(R*k*la, 1, R*k*la)), ('HazO', 0, c, I3, V(R*.985*k, .58 + .30*math.exp(-3*(w % 1.0)), R*.985*k))]; lu.append((c + Y*1.0, 'O', (1.3 + 1.1*math.exp(-4*(w % 1.0)))*k))
        for i in range(8): a = TAU*i/8 + .42*t; r = R*.80; e = crece(w - .10 - .03*i, .2)*k; L.append((f'Runa{i % 4}', i, c + V(math.sin(a)*r, .34 + .07*math.sin(TAU*(.45*t + i/8)), math.cos(a)*r), ry(a), .46*e))
    velas(L, t, ts + .12, c, 6, R*.955, D)
    for j in range(int(D)):                                                                                             # cada segundo, una ondita: ahí cura
        u = (w - .12 - j)/.75
        if 0 < u < 1: L.append(('OndaO', j, c + Y*.02, ry(j), V(1, .8, 1)*(R*sale_(u))*1.0)); [cruces(L, t, ts + .12 + j, C.am[i], C.ha[i], 4, .50, .85, 10 + i*7 + j, .16) for i in range(len(C.am)) if float(np.linalg.norm(C.am[i])) < R + .2]
    polvo_luz(L, t, ts + .1, ts + D, lambda i, u, q: c + V(math.cos(TAU*q.random()), 0, math.sin(TAU*q.random()))*R*.92*math.sqrt(q.random()) + Y*(.05 + 1.35*u), 26, 1, .085); return L, dict(sale=ts, cura=[ts + .12 + j for j in range(int(D))], luces=lu)
def bendicion(t, C, R=4.0, D=5.0):
    """Un puñado de plumas al aire que caen despacio, meciéndose, sobre todos los que están cerca."""
    ts = .20; L, lu = [], []; w = t - ts; c = O; a = C.mano(ts)
    for i in range(14):                                                                                                 # el puñado que tira
        q = azar('be', i); u = w/q.uniform(.55, .85); g = TAU*i/14 + q.uniform(-.2, .2); r = R*q.uniform(.25, .85)
        if 0 < u < 1: x = a + V(math.cos(g)*r*sale_(u), 0, math.sin(g)*r*sale_(u)) + Y*(1.9*sale_(u) - .3*u); L.append((f'Pluma{i % 2}', 100 + i, x, ry(g + 6*u) @ rz(1.0 + 5*u), .40*nace(u, .12, .30)))
    k = crece(w - .05, .35)*(1 - suave((w - D)/.4))
    if k > .01:
        for i in range(28): g = TAU*i/28 + .05*t; pu = math.exp(-4*((w - i/28*.0) % 1.0)); L.append((f'Pluma{i % 2}', 200 + i, c + V(math.sin(g)*R, .05, math.cos(g)*R)*V(k, 1, k), ry(g) @ rx(math.radians(82)), (.50 + .10*pu)*k))          # el borde: plumas acostadas en ronda
        L.append(('HazO', 0, c, I3, V(R*.98*k, .50, R*.98*k))); lu.append((c + Y*1.4, 'O', 1.2*k))
    plumas(L, t, ts + .35, c, 34, R*.94, 3.0, 2, .36, .70, D=D, quedan=.35, reparte=D - 2.2)
    for j in range(int(D)):
        u = (w - .3 - j)/.9
        if 0 < u < 1: L.append(('OndaO', j, c + Y*.02, ry(j), V(1, .6, 1)*(R*sale_(u)))); [cruces(L, t, ts + .3 + j, x, h, 3, .5, .85, 30 + 7*i + j, .14) for i, (x, h) in enumerate(zip(C.am, C.ha)) if float(np.linalg.norm(x)) < R + .2]
    polvo_luz(L, t, ts, ts + D, lambda i, u, q: c + V(math.cos(TAU*q.random()), 0, math.sin(TAU*q.random()))*R*.95*math.sqrt(q.random()) + Y*(2.2 - 1.7*u), 18, 2, .07); return L, dict(sale=ts, cura=[ts + .3 + j for j in range(int(D))], luces=lu)
def oracion(t, C):
    """Mientras reza, arriba del otro se van abriendo aureolas. Al terminar caen una por una, con el haz de luz por dentro."""
    ts = 1.50; L, lu = [], []; c, h = C.am[0], C.ha[0]; k = suave((t - .30)/.5)*(1 - suave((t - ts)/.2))
    if k > .01: polvo_luz(L, t, .3, ts, lambda i, u, q: V(math.cos(TAU*(q.random() + .4*u)), 0, math.sin(TAU*(q.random() + .4*u)))*(.85 - .3*u) + Y*(.1 + 2.3*u), 14, 1, .08); L.append(('Sello', 1, O, ry(.8*t), V(1, 1, 1)*1.05*k)); L.append(('HazO', 1, O, I3, V(.98*k, .9, .98*k))); lu.append((V(0, 1.2, .5), 'O', 1.0*k))
    for i in range(4):                                                                                                  # las aureolas
        t0 = .42 + .24*i; H = h + 1.05 + .62*i; r = .50 + .20*i; e = crece(t - t0, .25); s = (t - ts - .07*i)/.30; y = H if s <= 0 else mz(H, .06, min(1, s**1.6)); e = e*(1 - suave((s - 1)/.6)) if s > 0 else e
        if e > .01: L.append(('Nimbo', i, c + Y*(y + (.05*math.sin(TAU*(.5*t + i*.2)) if s <= 0 else 0)), ry((1.2 if i % 2 else -1.0)*t + i), V(1, 1.4, 1)*r*e*(1 + (.35*max(0, min(1, s - 1)) if s > 1 else 0))))
    if .42 < t < ts: e = suave((t - .42)/1.0); L.append(('HazO', 0, c, I3, V(.42*e, h + 3.0, .42*e)*V(1, .6 + .4*e, 1))); lu.append((c + Y*(h + 1.2), 'O', 1.2*e))
    w = t - ts; k = crece(w, .12)*(1 - suave((w - .85)/.50))
    if k > .01: p_ = math.exp(-9*w); L += [('HazO', 0, c, I3, V(1.10*k, 8.5, 1.10*k)), ('HazB', 0, c, I3, V((.40 + .32*p_)*k, 9.5, (.40 + .32*p_)*k)), ('Espiral', 0, c, ry(-5*t), V(.98*k, h*1.7, .98*k)), ('Espiral', 1, c, ry(4*t), V(.60*k, h*2.2, .60*k)), ('Sello', 0, c, ry(1.1*t), V(1, 1, 1)*1.45*k)]; lu.append((c + Y*h*.7, 'O', 4.0*k))
    cruces(L, t, ts + .10, c, h, 18, .85, 1.25, 1, .24); plumas(L, t, ts + .05, c, 11, 1.1, h*1.5, 3, .34, 1.2, quedan=.15, reparte=.5); estallido(L, t, ts + .05, c + Y*.12, 1.4, 1, n=12); return L, dict(sale=ts, cura=[ts], fuerte=True, luces=lu, cielo=('O', .5*suave((t - .5)/.8)*(1 - suave((t - ts - .8)/.6))))
def renacer(t, C):
    """Unas alas blancas bajan, lo envuelven como quien abraza, y cuando se abren está de pie. Las estrellitas que le daban vuelta se hacen de oro y se van para arriba."""
    ts = .20; L, lu = [], []; c, h = C.am[0], C.ha[0]; w = t - ts; ab = suave(w/.30); ci = suave((w - .34)/.34); su = suave((w - 1.05)/.22); k = crece(w, .28)*(1 - suave((w - 1.45)/.40)); q = h/2.0
    for i in range(4):                                                                                                  # las estrellitas del KO
        a = TAU*(i/4 + .55*t); s = suave((w - .15 - .06*i)/1.1); r = .42*q*(1 - .5*s) + .15*math.sin(math.pi*s); y = .62*q + 2.5*q*s*s
        if -.2 < w < 1.5: L.append(('EstrellaL', i, c + V(math.cos(a + 5*s)*r, y, math.sin(a + 5*s)*r), ry(3*t + i), (.085 + .055*suave(w/.3))*q*(1 - suave((w - 1.0)/.4))))
    if k > .01:
        y0 = mz(2.35, 1.16, suave((w - .12)/.40))*q; an = math.radians(mz(mz(-34, 10, ab), 104, ci) - 128*su); e = 1.32*q*k; el = math.radians(mz(18, -16, ci) + 42*su)
        for l, sg in (('D', 1), ('I', -1)): L.append(('Ala' + l, 0, c + V(sg*.10*q, y0, -.40*q), ry(-sg*an) @ rz(sg*el), e))
        L += [('HazB', 0, c, I3, V(.95*q*k, 3.4*q, .95*q*k)), ('HazO', 0, c, I3, V(1.35*q*k, 1.5*q, 1.35*q*k)), ('Sello', 0, c, ry(.8*t), V(1, 1, 1)*1.5*q*k), ('Sello2', 0, c, ry(-1.2*t), V(1, 1, 1)*1.5*q*k)]; lu.append((c + Y*h*.6, 'B', 2.2*k + 3*campana(t, ts + 1.10, .2)))
    t1 = ts + 1.08; estallido(L, t, t1, c + Y*h*.45, 1.6*q, 2, 'O', 12); u = (t - t1)/.45
    if 0 < u < 1: L.append(('BordeO', 0, c + Y*h*.5, I3, (.6 + 1.1*sale_(u))*q*suave((1 - u)/.5)))
    for i in range(16):                                                                                                 # las plumas que sueltan las alas al abrirse
        z = azar('re', i); v = t - t1; T = z.uniform(1.0, 1.5); g = TAU*i/16 + z.uniform(-.2, .2)
        if 0 < v < T: L.append(('PlumaB', i, c + V(math.cos(g), 0, math.sin(g))*(.4 + 1.5*z.uniform(.6, 1.2)*sale_(v/T))*q + Y*(h*.6 + .9*z.uniform(.4, 1.2)*sale_(v*1.6) - .85*v*v*.55), ry(g + 3*v) @ rz(1.1 + 1.4*math.sin(4*v + i)), .38*q*nace(v/T, .08, .4)))
    return L, dict(sale=ts, cura=[t1], fuerte=True, luces=lu)

# ---- protección
def _anillo_cubitos(L, t, c, R, k, n=20, giro=(0, 0), v=1.2, k0=0, e=.085, apaga=None):
    A = rx(math.radians(giro[0])) @ rz(math.radians(giro[1]))
    for i in range(n): a = TAU*i/n + v*t; L.append(('Cubito', k0 + i, c + A @ V(math.cos(a)*R, 0, math.sin(a)*R), A @ ry(-a) @ rx(2*t + i), e*k*(1 + .35*math.sin(TAU*(1.3*t + i*3/n)))*(1.0 if apaga is None else apaga(i))))
def escudo_de_luz(t, C, D=6.0):
    """La burbuja se infla con él adentro. En el último segundo se empieza a quebrar, y al irse salta en pedacitos."""
    ts = .20; L, lu = [], []; w = t - ts; c = Y*1.02; R = 1.32; k = suave(w/.16)*rebota(w) if w > 0 else 0; q = suave((w - D + 1.3)/1.2); vi = w < D
    if vi and k > .01:
        ti = 1 + .02*math.sin(TAU*22*t)*q; L.append(('BordeO', 0, c, ry(.35*t), R*k*ti)); L.append(('Vitral', 0, c, ry(.35*t), R*k*ti*1.004)); _anillo_cubitos(L, t, c, R*k*1.01, 1.0, 22, (16, 10), 1.1); _anillo_cubitos(L, t, c, R*k*1.01, 1.0, 22, (74, -20), -.9, 40); lu.append((c, 'O', 1.0 + 1.6*math.exp(-5*w)))
        if q > .01: L.append(('Grieta', 0, c, ry(.35*t), R*k*ti*V(1, 1, 1)*(.90 + .10*q))); q > .5 and L.append(('Grieta', 1, c, ry(.35*t + 1.1) @ rx(1.9), R*k*ti))
    estallido(L, t, ts, c, 1.15, 0, n=12, onda_=False, brilla=False); u = (t - ts)/.45
    if 0 < u < 1: L.append(('OndaO', 0, Y*.02, I3, V(1, .8, 1)*(.4 + 1.5*sale_(u))))
    pedazos(L, t, ts + D, c, R, 26); return L, dict(sale=ts, luces=lu)
def pedazos(L, t, t0, c, R, n=26, k0=0):
    w = t - t0
    if not 0 < w < .75: return
    g = math.pi*(3 - math.sqrt(5))
    for i in range(n): y = 1 - 2*(i + .5)/n; r = math.sqrt(1 - y*y); d = V(r*math.cos(g*i), y, r*math.sin(g*i)); q = azar('pe', k0, i); x = c + d*(R + 1.7*q.uniform(.6, 1.2)*w) - Y*3.2*w*w; x[1] = max(.05, x[1]); L.append((('Esquirla', 'EsquirlaT', 'EsquirlaC')[i % 3], k0 + i, x, lleva(Z, d) @ rz(7*w*q.uniform(-1, 1) + i) @ rx(8*w), .26*q.uniform(.7, 1.3)*(1 - (w/.75)**2)))
    if w < .28: L.append(('DestO', 50 + k0, c, ry(w), 1.4*nace(w/.28, .15, .7)))
def purificar(t, C):
    """Agua bendita: un manotazo de gotas que le cae encima al otro (y a él mismo), le lava lo malo y eso se va en humitos grises."""
    ts = .20; L, lu = [], []; m_ = C.mano(ts); P = [(C.am[0], C.ha[0], .24), (O, 2.0, .10)]
    for i in range(15):                                                                                                 # del manotazo al aliado
        q = azar('pr', i); T = q.uniform(.24, .34); u = (t - ts - .008*i)/T; b = C.am[0] + V(q.uniform(-.35, .35), C.ha[0]*q.uniform(.7, 1.15), q.uniform(-.35, .35))
        if 0 < u < 1: d = b - m_ + Y*1.6*(1 - 2*u); L.append(('Gota', i, mz(m_, b, u) + Y*1.6*u*(1 - u), lleva(Y, -uni(d)), .15*q.uniform(.7, 1.3)))
    for j, (c, h, de) in enumerate(P):
        t0 = ts + de; e_ = 1.0 if j == 0 else .75
        for i in range(int(20*e_)):                                                                                     # la llovizna
            q = azar('ll', j, i); a, r = q.uniform(0, TAU), .62*math.sqrt(q.random()); s = t0 + q.uniform(0, .45); T = q.uniform(.34, .46); u = (t - s)/T; x = c + V(math.cos(a)*r, 0, math.sin(a)*r)
            if 0 < u < 1: L.append(('Gota', 100*(j + 1) + i, x + Y*((h + .75)*(1 - u*u) + .04), I3, V(1, 1.35, 1)*.14*q.uniform(.7, 1.25)*suave(u*6)))
            u = (t - s - T)/.30
            if 0 < u < 1 and i % 2 == 0: L.append(('OndaC', 100*(j + 1) + i, x + Y*.015, ry(i), V(1, .7, 1)*.26*sale_(u)*suave((1 - u)/.5)))
        k = suave((t - t0)/.15)*(1 - suave((t - t0 - .75)/.4))
        if k > .01: L += [('HazC', j, c, I3, V(.72*k, h*1.35, .72*k)), ('EspiralC', j, c, ry(5*t), V(.66*k, h*1.15, .66*k)*e_)] if j == 0 else [('HazC', j, c, I3, V(.72*k, h*1.1, .72*k))]; lu.append((c + Y*h*.6, 'C', 1.8*k*e_))
        for i in range(int(7*e_)):                                                                                      # lo malo, que se va
            q = azar('hu', j, i); u = (t - t0 - .22 - .05*i)/q.uniform(.60, .85); a = 2.4*i + j
            if 0 < u < 1: r = .30 + .85*sale_(u); L.append(('Humito', 20*j + i, c + V(math.cos(a)*r, h*q.uniform(.25, .85) + .75*u, math.sin(a)*r), ry(3*u + i), .30*q.uniform(.7, 1.2)*e_*(1 + .5*u)*nace(u, .18, .60)))
        for i in range(8):                                                                                              # y queda reluciente
            q = azar('bl', j, i); u = (t - t0 - .62 - .05*i)/.42; a = 2.4*i
            if 0 < u < 1: L.append(('BrilloC', 20*j + i, c + V(math.cos(a)*.48, h*(.12 + .9*i/8), math.sin(a)*.48), ry(a) @ rz(.5*u), .24*e_*nace(u, .3, .5)))
    return L, dict(sale=ts, cura=[ts + .24], luces=lu)
def luz_cegadora(t, C, R=3.0):
    """¡Flash! Sale de la estrella y llena el círculo hasta el borde."""
    ts = .20; L, lu = [], []; s = C.estrella(ts); w = t - ts; u = (t - .06)/.14
    if 0 < u < 1: [L.append(('Brillo', i, C.estrella(t) + V(math.cos(2.4*i), math.sin(3.1*i), math.sin(2.4*i))*.55*(1 - u), ry(i), .15*nace(u, .3, .2))) for i in range(9)]
    if 0 < w < .55:
        u = w/.55; L.append(('DestB', 0, s, ry(1.5*u) @ rx(.6*u), 2.5*nace(min(.999, w/.42), .10, .75))); L.append(('DestO', 0, s, ry(-2*u), 1.5*nace(min(.999, w/.34), .12, .7))); r = R*sale_(w/.26); L.append(('BordeDomo', 0, O, I3, V(r, r*.86, r)*suave((1 - u)/.25))); L.append(('HazB', 0, O, I3, V(r*.99, 2.6*(1 - u) + .02, r*.99))); lu.append((s, 'B', 7*(1 - u)**1.5))
    u = w/.50
    if 0 < u < 1: L.append(('OndaB', 0, Y*.02, I3, V(1, 1.4*(1 - u) + .4, 1)*R*sale_(u*1.3))); L.append(('OndaO', 0, Y*.025, ry(.3), V(1, 1.0, 1)*R*.82*sale_(u*1.1)))
    for i in range(12):                                                                                                 # rayos largos que barren desde la estrella
        a = TAU*i/12 + .5*w; d = uni(V(math.cos(a), -.10 - .28*(i % 3), math.sin(a))); e = nace(w/.40, .15, .6)
        if e > .01: L.append(('Rayito', i, s + d*.20, lleva(Z, d), V(.055*e, .055*e, R*(1.05 if i % 2 else .80)*sale_(w/.12))))
    for i, (x, h) in enumerate(zip(C.bl, C.hb)):                                                                       # al que cegó le quedan estrellitas dando vueltas
        dd = float(np.linalg.norm(x)); v = w - .10*dd/R
        if dd < R + .3 and 0 < v < 1.15: [L.append(('EstrellaL', i*5 + j, x + V(math.cos(TAU*(j/4 + .9*v))*.34, h + .22 + .04*math.sin(9*v + j), math.sin(TAU*(j/4 + .9*v))*.34), ry(5*v + j), .085*nace(min(.999, v/1.15), .15, .2))) for j in range(4)]
    polvo_luz(L, t, ts + .1, ts + .8, lambda i, u, q: V(math.cos(TAU*q.random()), 0, math.sin(TAU*q.random()))*R*math.sqrt(q.random()) + Y*(.2 + 1.8*q.random() + .3*u), 22, 3, .09); return L, dict(sale=ts, pega=[ts + .06], fuerte=True, luces=lu, blanco=max(0.0, .55*(1 - w/.16)) if 0 < w < .16 else 0.0)
def barrera_sagrada(t, C, D=6.0):
    """La estrella del cayado dibuja el círculo en el aire y con él se cierra la burbuja. Le dan la vuelta seis runas: una por cada segundo que le queda."""
    ts = .20; L, lu = [], []; c = Y*1.04; w = t - .42; R = 1.42
    for i in range(26):                                                                                                 # el trazo
        s = .10 + .32*i/25; e = suave((t - s)/.05)*(1 - suave((t - .46 - .006*i)/.16))
        if e > .01: L.append(('Cubito', 100 + i, C.estrella(s), ry(3*t + i) @ rx(t + i), .11*e)); i % 3 == 0 and L.append(('Brillo', 100 + i, C.estrella(s), ry(i), .17*e*(1 + .3*math.sin(20*t + i))))
    if .10 < t < .42: lu.append((C.estrella(t), 'O', 1.8))
    k = suave(w/.18)*rebota(w) if w > 0 else 0; v = t - ts
    if k > .01 and v < D:
        L.append(('BordeO', 0, c, ry(.20*t), R*k)); L.append(('Vitral', 0, c, ry(-.30*t), R*k*1.004)); L.append(('Nimbo', 0, c + Y*R*.88*k, ry(.8*t), V(1, 1, 1)*R*.47*k)); L.append(('Nimbo', 1, c - Y*R*.70*k, ry(-.8*t), V(1, 1, 1)*R*.71*k)); q = suave((v - D + 1.0)/.9); lu.append((c, 'O', 1.1 + 1.6*math.exp(-5*w)))
        for i in range(6):
            a = TAU*i/6 + .50*t; fin = D*(i + 1)/6; e = crece(w - .04*i, .2)*(1 - suave((v - fin + .12)/.12)); d = V(math.sin(a), .0, math.cos(a))
            if e > .01: L.append((f'Runa{i % 4}', i, c + d*R*1.03 + Y*.05*math.sin(TAU*(.4*t + i/6)), ry(a), .62*e))
            u = (v - fin)/.30
            if 0 < u < 1: L.append(('Brillo', 200 + i, c + d*R*1.05, ry(a + u), .55*nace(u, .2, .6)))
        for i in range(8): a = TAU*(i + .5)/8 - .35*t; L.append((f'Runa{(i + 2) % 4}', 20 + i, c + V(math.sin(a)*.76, .72, math.cos(a)*.76)*R*k*1.02, ry(a) @ rx(math.radians(-44)), .30*k)); L.append((f'Runa{(i + 1) % 4}', 40 + i, c + V(math.sin(a + .4)*.80, -.62, math.cos(a + .4)*.80)*R*k*1.02, ry(a + .4) @ rx(math.radians(38)), .30*k))
        if q > .3: L.append(('Grieta', 0, c, ry(.20*t), R*k*(.9 + .1*q)))
    estallido(L, t, .42, c, 1.2, 0, n=12, onda_=False, brilla=False); u = (t - .42)/.5
    if 0 < u < 1: L.append(('OndaO', 0, Y*.02, I3, V(1, .8, 1)*(.4 + 1.8*sale_(u))))
    pedazos(L, t, ts + D, c, R, 28); return L, dict(sale=ts, luces=lu)
def santuario(t, C, R=4.0, D=5.0):
    """Clava el cayado: doce plumas gigantes se levantan del suelo y se cierran sobre todos como las alas de una gallina. En el medio, un pilar de luz. Cinco velas, cinco segundos."""
    ts = .20; L, lu = [], []; w = t - ts; c = O; fin = suave((w - D)/.45)
    for i in range(12):
        a = TAU*i/12; s = suave((w - .03 - .026*((i*5) % 12))/.42); re = math.exp(-5*max(0, w - .45))*math.sin(15*max(0, w - .45))*3.2; b = math.radians(mz(128, 0, s) + re + 80*fin); k = suave(w/.14)*(1 - fin); M_ = ry(a) @ rx(b)
        if k > .01: L.append(('PlumaDomo', i, c + V(math.sin(a), 0, math.cos(a))*R - M_ @ (Z*R*k), M_, V(R, R*.88, R)*k))          # la bisagra, en el suelo
    k = crece(w, .3)*(1 - fin)
    if k > .01:
        e = suave((w - .22)/.3)*(1 - fin); L += [('Sello', 0, c, ry(.16*t), V(R*k, 1, R*k)), ('Sello2', 0, c + Y*.004, ry(-.26*t), V(R*k, 1, R*k)), ('HazB', 0, c, I3, V(.52*e, 7.5*e + .01, .52*e)), ('HazO', 0, c, I3, V(.92*e, 4.2*e + .01, .92*e)), ('HazB', 1, c, I3, V(R*.99*k, .9, R*.99*k)), ('EspiralG', 0, c, ry(-2.2*t), V(1.30*e, 3.3*e + .01, 1.30*e)), ('EspiralG', 1, c, ry(1.7*t), V(.85*e, 3.4*e + .01, .85*e))]
        L.append(('BordeDomo', 0, c, I3, V(R*.985, R*.866, R*.985)*k*suave((w - .40)/.3))) if w > .4 else None; lu += [(c + Y*2.2, 'B', 2.6*k + 4*math.exp(-6*max(0, w)))]
    velas(L, t, ts + .30, c, 5, R*.80, D - .3, e=1.25); estallido(L, t, ts, c + V(0, .1, .5), 2.2, 1, 'B', 14)
    plumas(L, t, ts + .55, c, 30, R*.86, 3.1, 5, .40, .62, 'PlumaB', D - .4, .4, D - 2.4)
    for i, (x, h) in enumerate(zip(C.am, C.ha)):                                                                       # al que está adentro no lo tumban
        if float(np.linalg.norm(x)) < R and k > .01: e = crece(w - .45 - .1*i, .25)*(1 - fin); L.append(('Nimbo', 10 + i, x + Y*(h + .30 + .04*math.sin(3*t + i)), ry(1.5*t), V(1, 1.3, 1)*.32*e))
    return L, dict(sale=ts, cura=[ts + .45], fuerte=True, luces=lu)

# ---- castigo
def rayo_sagrado(t, C, A=8.0):
    ts = .20; L, lu = [], []; a = C.estrella(min(t, ts + .3)); b = C.pecho(0); d = uni(b - a); D = float(np.linalg.norm(b - a)); w = t - ts; v = 34.0; tp = ts + D/v; u = (t - .05)/.15
    if 0 < u < 1: L.append(('Brillo', 0, a, rz(4*u), .55*u)); [L.append(('Brillo', 1 + i, a + V(math.cos(2.4*i), math.sin(2.4*i), .3*math.sin(5*i))*.65*(1 - u), ry(i), .13*nace(u, .3, .2))) for i in range(9)]; lu.append((a, 'O', 1.6*u))
    if 0 <= w < .40:
        l = min(D, v*w); e = suave((.40 - w)/.22)*(1 + .12*math.sin(TAU*23*t)); L += [('Barra', 0, a, lleva(Z, d), V(.040*e, .040*e, l)), ('Fulgor', 0, a, lleva(Z, d), V(.15*e, .15*e, l)), ('Fulgor', 1, a, lleva(Z, d), V(.34*e, .34*e, l))]
        for j in range(2): L.append(('Espiral', j, a, lleva(Y, d) @ ry((-14 if j else 16)*t), V((.15 + .09*j)*e, l, (.15 + .09*j)*e)))
        if l < D: L.append(('Saeta', 0, a + d*l, lleva(Z, d) @ rz(12*t), 1.15))
        L.append(('DestO', 0, a, rz(5*t), .55*nace(min(.999, w/.30), .15, .6))); lu.append((a + d*l, 'O', 3.0*e))
    estallido(L, t, tp, b, 1.25, 0, n=12, onda_=False); x = (t - tp)/.42
    if 0 < x < 1: L.append(('Cruz', 0, b, lleva(Z, -d), V(1, 1, .6)*(.5 + 1.1*sale_(x))*suave((1 - x)/.5))); lu.append((b, 'O', 4.0*(1 - x)))
    for i in range(18):                                                                                                 # el polvillo que queda flotando por donde pasó
        q = azar('ra', i); s = (i + .5)/18; x = (t - ts - s*D/v - .06)/q.uniform(.5, .9)
        if 0 < x < 1: L.append(('Brillo', 40 + i, a + d*D*s + V(q.uniform(-.2, .2), q.uniform(-.1, .2) + .25*x, q.uniform(-.2, .2)), ry(4*x + i), .11*nace(x, .1, .6)))
    return L, dict(sale=ts, pega=[tp], empuja=.3, luces=lu)
def martillo_de_luz(t, C, R=2.5):
    """Arriba del otro se arma un martillo de luz más grande que él. Baja junto con el cayado. Perdón."""
    ts, tp = .20, .60; L, lu = [], []; c = C.bl[0]; at = uni(-c) if np.linalg.norm(c) > .1 else -Z; g = math.atan2(-at[0], -at[2]); E = 1.55; k = crece(t - ts, .16)*(1 - suave((t - tp - .62)/.30)); u = min(1, max(0, (t - ts - .15)/(tp - ts - .15))); an = mz(-118, 0, u**2.6)
    if t > tp: w = t - tp; an = -13*math.exp(-6*w)*abs(math.sin(13*w))
    if k > .01: L.append(('Martillo', 0, c + at*1.62*E + Y*.485*E, ry(g) @ rx(math.radians(an)), E*k)); lu.append((c + at*.9 + Y*(3.0*(1 - u) + .3), 'O', 1.0*k))
    a = suave((t - ts)/.12)*(1 - suave((t - tp)/.10))
    if a > .01: L.append(('Sello', 0, c, ry(2*t), V(1, 1, 1)*R*a)); L.append(('OndaO', 20, c + Y*.02, ry(-t), V(1, .7, 1)*R*(1.25 - .95*u)*a))
    e = suave((t - tp)/.05)*(1 - suave((t - tp - .75)/.45))
    if e > .01: L.append(('GrietaPiso', 0, c, ry(.4), V(1, 1, 1)*R*.96*(.55 + .45*sale_((t - tp)/.12))*V(1, 1, 1) if e > .99 else V(e, 1, e)*R*.96)); L.append(('HazO', 0, c, I3, V(R*.90, 1.5*e, R*.90)))
    estallido(L, t, tp, c + Y*.15, 2.4, 0, n=18, vy=(3.0, 5.5)); w = (t - tp - .06)/.55
    if 0 < w < 1: L.append(('OndaB', 1, c + Y*.02, ry(.7), V(1, .8, 1)*R*sale_(w))); lu.append((c + Y*.8, 'O', 5.0*(1 - w)))
    for i in range(14):                                                                                                 # se deshace en plumas
        q = azar('ma', i); v = t - tp - .60 - .02*i; T = q.uniform(.7, 1.0); x0 = c + at*(1.62*E*(i/14)) + Y*(.85 + .5*q.random()); a_ = 2.4*i
        if 0 < v < T: L.append((f'Pluma{i % 2}', i, x0 + V(math.cos(a_)*.7*v, .8*sale_(v/T) - .35*v, math.sin(a_)*.7*v), ry(a_ + 3*v) @ rz(1 + 1.2*math.sin(5*v + i)), .40*nace(v/T, .12, .5)))
    return L, dict(sale=ts, pega=[tp], fuerte=True, avisa=(ts, tp), tiembla=[(tp, 1.0)], luces=lu)
def chispas_santas(t, C):
    """La estrellita que soltó de un zarpazo va saltando de uno en uno. Suena como una campanita en cada cabeza."""
    ts = .20; L, lu = [], []; P = [C.estrella(ts)] + [C.bl[i] + Y*(C.hb[i]*.92) for i in range(min(3, len(C.bl)))]; T = .16; pe = [ts + T*(i + .5) for i in range(len(P) - 1)]; pe = [ts + .10 + T*i for i in range(len(P) - 1)]; pa = lambda s: None
    def donde(s):
        if s <= ts: return P[0]
        for i in range(len(P) - 1):
            a = ts if i == 0 else pe[i - 1]; b = pe[i]
            if s <= b: u = (s - a)/(b - a); return mz(P[i], P[i + 1], u) + Y*(.30 if i == 0 else .75)*4*u*(1 - u)
        u = s - pe[-1]; return P[-1] + V(.5*u, 2.2*u - 2.6*u*u, 0)
    if ts - .02 < t < pe[-1] + .42: e = 1 - suave((t - pe[-1] - .12)/.30); x = donde(t); L.append(('EstrellaL', 0, x, ry(16*t) @ rz(9*t), .20*e)); L.append(('Brillo', 0, x, rz(5*t), .42*e)); lu.append((x, 'O', 1.8*e))
    for i in range(16):                                                                                                 # la estela
        s = t - .011*(i + 1)
        if ts < s < pe[-1] + .3: L.append(('Brillo', 1 + i, donde(s) + V(.04*math.sin(9*i), .04*math.cos(7*i), 0), ry(i + 9*t), .19*(1 - i/16)*(1 - suave((t - pe[-1] - .12)/.3))))
    for i, tp in enumerate(pe):
        estallido(L, t, tp, P[i + 1], .95, i, n=6, onda_=False); u = (t - tp)/.40
        if 0 < u < 1: L.append(('Nimbo', i, P[i + 1] + Y*.10, ry(3*u), V(1, 1.3, 1)*(.18 + .55*sale_(u))*suave((1 - u)/.4))); L.append(('Cruz', i, P[i + 1] + Y*(.25 + .5*u), ry(4*u), .26*nace(u, .2, .5))); lu.append((P[i + 1], 'O', 2.4*(1 - u)))
    w = (t - ts + .02)/.16
    if 0 < w < 1: L.append(('DestO', 9, P[0], rz(w), .50*nace(w, .2, .6)))
    return L, dict(sale=ts, pega=pe, luces=lu)
def estrella_fugaz(t, C, R=2.0):
    """Titila allá arriba, cae dejando la cola encendida y se parte en estrellitas que rebotan."""
    ts, tp = .20, 1.00; L, lu = [], []; c = C.bl[0]; d = uni(V(-.46, 1, .52)); H = 11.0; u = (t - .44)/(tp - .44); x = c + d*H*(1 - max(0, u)**1.7) + Y*.35; k = suave((t - ts)/.2)
    if t > .16 and u < 0: L.append(('Brillo', 0, x, rz(2*t), (.8 + .35*math.sin(TAU*t*8))*k)); lu.append((x, 'O', 2*k))
    if 0 <= u < 1: L.append(('EstrellaL', 0, x, lleva(Y, uni(d + V(.2, 0, .5))) @ rz(9*t), .78)); L.append(('Cometa', 0, x, lleva(Y, d) @ ry(3*t), V(1.0, 1.0 + .10*math.sin(30*t), 1.0)*suave(u/.15))); L.append(('Brillo', 0, x, rz(6*t), .95)); lu.append((x, 'O', 4.0)); [L.append(('Brillo', 1 + i, x + d*(.5 + .42*i) + V(math.sin(5*i), math.cos(4*i), math.sin(3*i))*.22, ry(i + 5*t), .20*(1 - i/16))) for i in range(16) if .5 + .42*i < H*max(0, u)**1.7]
    a = suave((t - ts)/.25)*(1 - suave((t - tp)/.10))
    if a > .01: v = min(1, (t - ts)/(tp - ts)); L.append(('Sello', 0, c, ry(1.5*t), V(1, 1, 1)*R*a)); L.append(('OndaO', 20, c + Y*.02, ry(-t), V(1, .7, 1)*R*(1.5 - 1.25*v)*a)); L.append(('HazO', 1, c, I3, V(R*.97, .35 + .7*v, R*.97)*a))
    estallido(L, t, tp, c + Y*.25, 2.3, 0, n=16, vy=(2.5, 5.0)); w = t - tp; e = suave(w/.05)*(1 - suave((w - .30)/.40))
    if e > .01: L.append(('HazO', 0, c, I3, V(R*.80*e, 4.2, R*.80*e))); L.append(('HazB', 0, c, I3, V(R*.42*e, 5.5, R*.42*e))); lu.append((c + Y*.9, 'O', 5.5*e))
    if 0 < w < 1.1: e = 1 - suave((w - .6)/.5); L.append(('GrietaPiso', 0, c, ry(1.0), V(e, 1, e)*R*.75))
    for i in range(9):                                                                                                  # las estrellitas que rebotan
        q = azar('ef', i); g = TAU*i/9 + q.uniform(-.25, .25); v = q.uniform(1.4, 2.6); vy = q.uniform(3.4, 5.0); T1 = 2*vy/G_; y = lambda s: vy*s - 4.9*s*s
        if 0 < w < 1.25: s = w; h = y(s) if s < T1 else .42*(y((s - T1)/.65)) if s < T1*1.65 else 0; L.append(('EstrellaL', 10 + i, c + V(math.cos(g)*v*min(s, T1*1.65)*.8, max(.10, h + .10), math.sin(g)*v*min(s, T1*1.65)*.8), ry(g) @ rx(9*min(s, T1*1.65)), .17*q.uniform(.7, 1.3)*(1 - suave((w - .85)/.4))))
    return L, dict(sale=ts, pega=[tp], fuerte=True, avisa=(ts, tp), tiembla=[(tp, .8)], luces=lu, cielo=('O', .25*a))
def juicio(t, C, R=3.0):
    """Allá arriba se abre una aureola enorme. Baja la palma, y con ella la columna entera."""
    ts, tp = .20, .70; L, lu = [], []; c = C.bl[0]; u = min(1, max(0, (t - ts)/(tp - ts))); a = suave((t - ts)/.20); w = t - tp; f = 1 - suave((w - .95)/.45); H = 5.6
    if a > .01 and f > .01: L.append(('Sello', 0, c, ry(.9*t), V(1, 1, 1)*R*a*f)); L.append(('Sello2', 0, c + Y*.004, ry(-1.6*t), V(1, 1, 1)*R*a*f)); w < 0 and L.append(('OndaO', 20, c + Y*.02, ry(-t), V(1, .7, 1)*R*(1.4 - 1.15*u)*a)); w < 0 and L.append(('HazO', 1, c, I3, V(R*.98, .3 + 1.0*u, R*.98)))
    for i in range(3): e = crece(t - ts - .07*i, .22)*(1 - suave((w - .10 - .06*i)/.25)); r = R*(1.0, .74, .46)[i]; e > .01 and L.append(('Nimbo', i, c + Y*(H + .55*i - .0*w), ry((1.6 if i % 2 else -1.3)*t), V(1, 1.6, 1)*r*e))
    if w < 0: lu.append((c + Y*H, 'O', 3.0*a)); [L.append(('Brillo', i, c + V(math.cos(2.4*i + 3*t), 0, math.sin(2.4*i + 3*t))*R*.9*math.sqrt((i + .5)/14)*(1.3 - .3*u) + Y*(H + .8*math.sin(i)), ry(i), .30*a*(1 - .3*math.sin(9*t + i)))) for i in range(14)]
    k = suave(w/.07)*f
    if k > .01:
        r = R*(.96 - .30*suave((w - .55)/.8)); L += [('HazO', 0, c, I3, V(r*k, 12.0, r*k)), ('HazB', 0, c, I3, V(r*(.40 + .26*math.exp(-6*w))*k, 13.5, r*(.40 + .26*math.exp(-6*w))*k)), ('HazO', 2, c, I3, V(r*1.02*k, 2.2, r*1.02*k))]; [L.append(('EspiralG', i, c, ry((-6.5, 5.2, -4.0)[i]*t + i*2.1), V((.92, .68, .42)[i]*r*k, (5.4, 6.4, 7.0)[i], (.92, .68, .42)[i]*r*k))) for i in range(3)]; lu += [(c + Y*1.4, 'O', 7.0*k), (c + Y*4, 'B', 3.0*k)]
        for i in range(15): q = azar('ju', i); v = (w*q.uniform(.9, 1.5) + q.random()) % 1.0; g = TAU*q.random() + 5*w; rr = r*q.uniform(.35, .95); L.append((f'Pluma{i % 2}', i, c + V(math.cos(g)*rr, .2 + 4.6*v, math.sin(g)*rr), ry(-g) @ rz(.6 + 3*v), .52*nace(v, .15, .3)*k))
    estallido(L, t, tp, c + Y*.2, 3.1, 0, n=20, vy=(3.0, 6.0)); v = (w - .05)/.6
    if 0 < v < 1: L.append(('OndaB', 1, c + Y*.02, ry(.7), V(1, 1.0, 1)*R*1.15*sale_(v)))
    if w > 0: e = 1 - suave((w - 1.1)/.6); e > .01 and L.append(('GrietaPiso', 0, c, ry(.3), V(e, 1, e)*R*.90)); cr = suave(w/.1)
    return L, dict(sale=ts, pega=[tp], fuerte=True, avisa=(ts, tp), tiembla=[(tp, 1.2)], luces=lu, cielo=('O', .55*a*f))
def tiro(t, C, ts=.32, k=0, dest=None, v=11.0):
    """El ataque básico: una estrellita del cayado, con una pluma por cola."""
    L = []; a = C.estrella(ts); b = C.pecho(0) if dest is None else dest; T = float(np.linalg.norm(b - a))/v; u = (t - ts)/T; d = uni(b - a); lu = []
    if 0 < u < 1: x = a + (b - a)*u; e = .6 + .4*min(1, u*5); L.append(('EstrellaL', k, x, lleva(Z, d) @ rz(11*t), .15*e)); L.append(('Brillo', k*20, x, lleva(Z, d) @ rz(5*t), .34*e)); lu.append((x, 'O', 1.0)); [L.append((f'Pluma{j % 2}', k*4 + j, x - d*.24, lleva(Y, uni(-d + (marco(d)[0]*math.cos(TAU*j/3 + 6*t) + marco(d)[1]*math.sin(TAU*j/3 + 6*t))*.35)), .30*e)) for j in range(3)]; [L.append(('Brillo', k*20 + 1 + i, x - d*(.35 + .16*i) + V(.05*math.sin(9*i + 20*t), .05*math.cos(7*i + 17*t), 0), ry(i), .12*(1 - i/7))) for i in range(7) if (.35 + .16*i) < u*T*v]
    w = (t - ts)/.16
    if 0 < w < 1: L.append(('DestO', k*2, a, rz(w), .36*nace(w, .2, .6)))
    estallido(L, t, ts + T, b, .70, 40 + k, n=5, onda_=False); return L, dict(sale=ts, pega=[ts + T], luces=lu)
TODOS = {n: globals()[n] for n in DU}
if __name__ == '__main__':
    m = mallas(); T = {n: sum(len(f[0]) - 2 for f in q['caras']) for n, q in m.piezas.items()}; print({k: v for k, v in sorted(T.items(), key=lambda q: -q[1])}); print('en total', sum(T.values())); C = De(blancos=((0, 4, 1.6), (1.6, 4.8, 1.2), (-1.5, 5.2, 1.6)), aliados=((1.6, 1.8, 2.0), (-1.4, 1.2, 1.9)))
    for n, f in TODOS.items():
        pe = max(((sum(T[q[0]] for q in f(i/30, C)[0]), len({q[0] for q in f(i/30, C)[0]}), i/30) for i in range(int(DU[n]*30))), key=lambda q: q[0]); fin = f(DU[n], C)[0]; rep = [q for i in range(int(DU[n]*15)) for q in [f(i/15, C)[0]] if len({(a, b) for a, b, *_ in q}) != len(q)]; print(f'{n:18s} lo más {pe[0]:6d} triángulos en {pe[1]:2d} mallas a los {pe[2]:.2f} s', '· al final quedan %d' % len(fin) if fin else '', '· números repetidos en %d cuadros' % len(rep) if rep else '')
