"""Las quince habilidades del gato negro jugable (dagas, sombras y trucos) y sus golpes de siempre: las piezas y cómo se mueven. Lo usan el juego (efectos.glb) y la película.

    python3 herramientas/negro_trucos.py            # cuenta las piezas

Medidas en bloques, con el gato en el origen mirando hacia +Z. Conservan alcances, áreas y tiempos de juego/datos/habilidades.json. Todo nace de sus dagas, de su sombra o de lo que
lleva en el cinto: filos, humo, pimienta, un cascabel y monedas. Nada aparece de la nada.
Cada habilidad es una función f(t, C) -> (lista de (malla, número, lugar, giro, escala), datos), con t desde que empieza el gesto y C = de dónde sale y a quién le pega.
"""
import math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
from bipedo import rx, ry, rz, lleva, suave, I3
from raton_ladron_huesos import campana, ps, tramo
from raton_ladron import bola, aro
import esfinge_hechizos as EH
from esfinge_hechizos import lengua, disco, onda, destello, haz, nace, sale_, azar, G_, TAU, B, X, Y, Z
O_ = V(0, 0, 0)
def materiales(m):
    EH.materiales(m); f = lambda n, c, e, k=.04: m.material(n, (k, k, k), emis=c, fuerza=e, rug=.5)
    f('Vio', (.36, .07, 1.0), 1.0); f('VioC', (.58, .28, 1.0), 1.1); f('VioO', (.17, .05, .42), .9); f('Plata', (.66, .80, 1.0), 1.25); f('Blanco', (.92, .97, 1.0), 1.55); f('Ver', (.24, .95, .12), 1.1); f('VerC', (.66, 1.0, .36), 1.35); f('OroL', (1.0, .62, .08), 1.0); f('OroC', (1.0, .84, .36), 1.2); f('RojoL', (1.0, .20, .06), 1.1); f('OjoS', (1.0, .74, .06), 1.6)
    m.material('Negro', (.045, .035, .075), emis=(.004, .001, .012), fuerza=1.0, rug=.95); m.material('HumoN', (.12, .10, .17), emis=(.030, .016, .062), fuerza=1.0, rug=1.0); m.material('HumoG', (.42, .42, .42), emis=(.110, .105, .150), fuerza=1.0, rug=1.0); m.material('HumoR', (.46, .46, .46), emis=(.20, .030, .012), fuerza=1.0, rug=1.0)
    m.material('Acero', (.62, .64, .68), rug=.25); m.material('Mango', (.56, .56, .56), rug=.7); m.material('OroD', (.66, .66, .66), emis=(.12, .07, .01), fuerza=1.0, rug=.3); m.material('Grano', (.66, .66, .66), emis=(.10, .01, .0), fuerza=1.0, rug=.8)
    for n, c, e in (('HazV', (.46, .14, 1.0), .30), ('HazO', (1.0, .64, .12), .16), ('HazG', (.30, 1.0, .16), .09), ('CintaP', (.60, .78, 1.0), .42), ('CintaV', (.34, .06, 1.0), .55), ('CintaO', (1.0, .64, .12), .30), ('CintaG', (.30, 1.0, .20), .42)): m.material(n, (0, 0, 0), emis=c, fuerza=e, alfa=0.0)
lz = lambda a, b, k=.45: lambda u, q, c, n: mz(a, b, min(1, max(0, k + .5*n[1] + .15*n[2])))
def medialuna(m, filo, estela, a=78, w=.30, K=22):
    """Un tajo: el filo fino por fuera y la estela que se suma por dentro. En el plano XY, radio 1, abierto hacia abajo; barre de izquierda a derecha."""
    P = lambda g, r: V(math.sin(g)*r, math.cos(g)*r, 0); G = np.linspace(-math.radians(a), math.radians(a), K + 1); an = lambda i: math.sin(math.pi*min(1, (i + .02)/K)**1.35)
    for i in range(K):
        w0, w1 = an(i), an(i + 1); q = np.array([P(G[i], 1.0), P(G[i + 1], 1.0), P(G[i + 1], 1 - w*.30*w1), P(G[i], 1 - w*.30*w0)]); r = np.array([P(G[i], 1 - w*.26*w0), P(G[i + 1], 1 - w*.26*w1), P(G[i + 1], 1 - w*1.25*w1), P(G[i], 1 - w*1.25*w0)])
        for p, mt in ((q, filo), (r, estela)):
            if np.linalg.norm(m._normal(p)) > 1e-8: m.cara(p, Z, B, mt); m.cara(p[::-1], -Z, B, mt)
def cinta(m, L, w, mat, n=3):
    for i in range(n):
        e = V(math.cos(math.pi*i/n), math.sin(math.pi*i/n), 0); K = 7
        for k in range(K): z0, z1 = -L*k/K, -L*(k + 1)/K; w0, w1 = (w*(1 - k/K)**1.25*(1 if k else .55), w*(1 - (k + 1)/K)**1.25); p = np.array([e*w0 + Z*z0, -e*w0 + Z*z0, -e*w1 + Z*z1, e*w1 + Z*z1]); nn = np.cross(e, Z); [m.cara(p[::s], nn*s, B, mat) for s in (1, -1)]
def cuchillo(m, e=1.0):
    """El cuchillo de lanzar de la bandolera, apuntando a +Z."""
    q = lambda z, x, y: np.array([V(x, 0, z), V(0, y, z), V(-x, 0, z), V(0, -y, z)])*e; m.loft([q(.02, .020, .020), q(.05, .062, .020), q(.16, .052, .016), q(.36, .001, .001)], lz(rgb('#8ea0c0'), rgb('#ffffff'), .5), 'Acero', jit=0, jit_p=0); m.tubo([V(0, 0, .02)*e, V(0, 0, -.13)*e], [.018*e, .016*e], lz(rgb('#5a0f1c'), rgb('#e8412f')), 'Mango', n=6, jit=0); aro(m, V(0, 0, -.165)*e, X, .034*e, .010*e, rgb('#c8d2e4'), 'Acero', n=12, n2=5)
def moneda(m, r=.11): m.loft([np.array([V(math.cos(t)*a, math.sin(t)*a, z) for t in (TAU*(i + .5)/14 for i in range(14))]) for a, z in ((r*.88, -.016), (r, -.012), (r, .012), (r*.88, .016))], lz(rgb('#b06a14'), rgb('#ffe27a'), .6), 'OroD', (True, True), jit=0, jit_p=0); [m.gema(V(0, 0, s*.016), V(0, 0, s), r*.42, .012, rgb('#fff0a8'), 'OroD', n=4) for s in (1, -1)]
def cascabel(m, r=.17):
    bola(m, V(0, r, 0), r, lz(rgb('#a8641a'), rgb('#ffe070'), .55), 'OroD', n=14, jit=.004); aro(m, V(0, r, 0), Y, r*1.02, r*.13, rgb('#fff0a8'), 'OroD', n=20, n2=5); m.tubo([V(math.sin(a)*r*1.0, r*(.62 - .25*math.cos(a)), math.cos(a)*r*.96) for a in np.linspace(-.8, .8, 7)], [r*.10]*7, rgb('#2a140c'), 'Mango', n=5, jit=0); aro(m, V(0, r*2.18, 0), X, r*.24, r*.08, rgb('#ffd058'), 'OroD', n=12, n2=5)
def trebol(m):
    """El trébol de cuatro hojas, dorado. Mira a +Z."""
    for i in range(4):
        g = TAU*i/4 + TAU/8; d = V(math.sin(g), math.cos(g), 0); s = V(d[1], -d[0], 0)
        co = [(0, 0), (.30, .42), (.62, .62), (.92, .54), (1.02, .30), (.90, .0), (1.02, -.30), (.92, -.54), (.62, -.62), (.30, -.42)]; f = lambda k, z: np.array([d*(.46 + (a - .46)*k)*.56 + s*b*k*.40 + Z*z for a, b in co]); m.loft([f(.96, -.05), f(1, 0), f(.90, .05), f(.40, .085)], lz(rgb('#a8620f'), rgb('#ffe27a'), .52), 'OroD', (True, True), jit=0, jit_p=0); m.tubo([d*.10 + Z*.07, d*.46 + Z*.085], [.026, .012], rgb('#fff0a8'), 'OroD', n=5, jit=0)
    m.tubo([V(0, 0, 0), V(.06, -.40, 0), V(.20, -.74, 0)], [.045, .040, .030], lz(rgb('#a8620f'), rgb('#ffd860'), .5), 'OroD', n=6, jit=0); m.gema(V(0, 0, .06), Z, .09, .06, B, 'OroC', n=8)
def humo_(m, n, c0, c1, mat, sem):
    """Una bocanada: una bola grande con otras chicas encima, redondas y de poco contraste. Con caras grandes y sombra fuerte parecían piedras o uvas."""
    az = random.Random(sem); m.pieza(n, O_); co = lambda u, q, c, nn: mz(c0, c1, min(1, max(0, .45 + .40*nn[1] + .22*float(c[1])))); bola(m, V(0, .02, 0), .50, co, mat, n=14, jit=.012)
    for i in range(6): g = 2.4*i + az.uniform(-.3, .3); h = (.02, .26, .10, .34, -.04, .20)[i]; bola(m, V(math.cos(g)*.40, h, math.sin(g)*.40), az.uniform(.22, .36), co, mat, n=10, jit=.012)
SIL = AQUI + '/negro_siluetas.npz'
def siluetas(m):
    """Las sombras: el mismo gato, hecho mancha, en tres posturas, con los ojos aparte. Las escribe negro_siluetas.py."""
    z = np.load(SIL)
    for n in ('A', 'B', 'C'):
        m.pieza('Sombra' + n, O_)
        for p in z['T' + n]:
            q = np.cross(p[1] - p[0], p[2] - p[0]); l = np.linalg.norm(q)
            if l > 1e-9: m.cara(p.astype(float), q/l, mz(rgb('#0e0b16'), rgb('#3c3460'), min(1, max(0, .20 + .55*q[1]/l + .25*abs(q[0]/l)))), 'Negro')
        for c, d in z['O' + n]: m.gema(c.astype(float) + d*.13, d.astype(float), .100, .10, B, 'OjoS', n=8, aplana=.72)
def mallas():
    m = Modelo('Trucos', 9); materiales(m); p = lambda n: m.pieza(n, O_)
    for n, a, b in (('LunaP', 'Blanco', 'CintaP'), ('LunaV', 'VioC', 'CintaV'), ('LunaO', 'OroC', 'CintaO'), ('LunaG', 'VerC', 'CintaG')): p(n); medialuna(m, a, b)
    p('Rasguño'); medialuna(m, 'Vio', 'CintaV', 60, .17); p('Aro'); [medialuna(m, 'Blanco', 'CintaP', 62, .20) for _ in (0,)]
    for n, a, b in (('OndaP', 'Plata', 'Blanco'), ('OndaV', 'Vio', 'VioC'), ('OndaO', 'OroL', 'OroC'), ('OndaG', 'Ver', 'VerC')): p(n); onda(m, 1.0, .026, a, b)
    for n, L in (('DestP', ('Plata', 'Blanco', 'Blanco')), ('DestV', ('Vio', 'VioC', 'Blanco')), ('DestO', ('OroL', 'OroC', 'Blanco')), ('DestG', ('Ver', 'VerC', 'VerC')), ('DestR', ('RojoL', 'OroL', 'OroC'))): p(n); destello(m, L, 20, 3, (.45, .9), .030)
    p('Cuchillo'); cuchillo(m, 1.35); p('EstP'); cinta(m, 1.1, .055, 'CintaP'); p('EstV'); cinta(m, 1.4, .085, 'CintaV'); p('EstO'); cinta(m, 1.0, .055, 'CintaO')
    p('Charco'); disco(m, 1.0, 'Negro', 3, 30, .014, .10, h=.010); onda(m, 1.0, .022, 'Vio', 'VioC', 40, 9)
    for k in range(3): p(f'Jiron{k}'); lengua(m, O_, V(.05*(k - 1), 1, .05), 1.0, .120, V(.14*(k - 1), 0, 0), cols=('Vio', 'VioO', 'Negro'), fase=(0, .9, 2.0)[k]); lengua(m, V(.08, 0, .02), V(.30, 1, .1), .60, .075, V(-.2, .1, 0), cols=('Vio', 'VioO', 'Negro'), fase=1.4 + k)
    humo_(m, 'HumoN', rgb('#3a3548'), rgb('#8a8498'), 'HumoN', 4); humo_(m, 'HumoG', rgb('#5c5a68'), rgb('#a4a2b2'), 'HumoG', 6); humo_(m, 'HumoR', rgb('#5a0e0c'), rgb('#e0402a'), 'HumoR', 8)
    p('Esquirla'); m.gema(O_, Z, .030, .10, B, 'VioC', n=4); p('EsquirlaP'); m.gema(O_, Z, .028, .10, B, 'Blanco', n=4); p('Chispita'); m.gema(O_, Y, .034, .050, B, 'OroC', n=4); p('Grano'); m.gema(O_, Y, .042, .040, rgb('#ff5a2a'), 'Grano', n=5); p('Grano1'); m.gema(O_, Y, .034, .036, rgb('#7a1a10'), 'Grano', n=5)
    p('Veneno'); m.loft([np.array([V(math.cos(t)*r, y, math.sin(t)*r) for t in (TAU*i/8 for i in range(8))]) for y, r in ((-.055, .006), (-.040, .032), (-.010, .040), (.030, .022), (.085, .002))], B, 'Ver', (True, True), jit=0, jit_p=0); p('Mancha'); disco(m, 1.0, 'Ver', 4, 14, .012, .24)
    p('Moneda'); moneda(m); p('Cascabel'); cascabel(m); p('Trebol'); trebol(m); p('Terron'); [m.gema(V(math.cos(t)*.10, .02, math.sin(t)*.10), uni(V(math.cos(t), 1.2, math.sin(t))), .035, .05, rgb('#8a8294'), 'HumoG', n=5) for t in (TAU*i/6 for i in range(6))]
    p('PisoV'); aro(m, V(0, .014, 0), Y, .985, .012, B, 'Vio', n=56, n2=4); aro(m, V(0, .014, 0), Y, .86, .006, B, 'VioC', n=48, n2=4)
    for i in range(8):                                                                                                  # las fases de la luna, alrededor
        t = TAU*i/8; c = V(math.cos(t), 0, math.sin(t))*.925 + Y*.016; k = (i % 4 + 1)/4; aro(m, c, Y, .050, .007, B, 'VioC', n=12, n2=4); m.gema(c, Y, .036*k, .008, B, 'VioC', n=8)
    for n, mt in (('HazV', 'HazV'), ('HazO', 'HazO'), ('HazG', 'HazG')): p(n); haz(m, mt)
    siluetas(m)
    for n in list(m.piezas):
        if not m.piezas[n]['caras']: raise SystemExit('malla vacía: ' + n)
    return m

# ------------------------------------------------------------------------------ de dónde sale y a quién le pega
class De:
    """filo(t, l): la punta de la daga l; mano(t, l): la palma; blancos: [(x, z, alto)], el primero es el elegido."""
    def __init__(s, filo=None, mano=None, blancos=((0, 1.7, 1.0),), ella=False): s.filo = filo or (lambda t, l='D': V(.3, 1.0, 1.0)); s.mano = mano or (lambda t, l='D': V(.25, 1.0, .5)); s.bl = [V(x, 0, z) for x, z, *_ in blancos]; s.al = [float(q[2]) if len(q) > 2 else 1.0 for q in blancos]; s.ella = ella
    def pecho(s, i=0): return s.bl[i] + Y*s.al[i]*.58
    def hacia(s, i=0): return uni(s.bl[i]*V(1, 0, 1))
    def cerca(s, R, c=O_): return [i for i, x in enumerate(s.bl) if np.linalg.norm((x - c)*V(1, 0, 1)) < R + .35]
def cara_a(d): return ry(math.atan2(d[0], d[2]))
def corte(L, t, t0, x, R, e, malla='LunaP', k=0, dura=.24):
    """El tajo: aparece entero en un parpadeo, se abre un poco y se afina hasta borrarse."""
    u = (t - t0)/dura
    if 0 <= u < 1: L.append((malla, k, x, R, V(1, 1, 1)*e*(.82 + .26*sale_(u*1.5))*V(1, 1 if u < .35 else 1 - .55*suave((u - .35)/.65), 1)*(1 if u < .6 else 1 - suave((u - .6)/.4)*.6)))
def golpe(L, t, tp, x, k=0, dest='DestP', e=.6):
    w = (t - tp)/.24
    if 0 < w < 1: L.append((dest, 500 + k, x, rz(w + k), e*nace(w, .14, .7)))
def esquirlas(L, t, t0, x, n=8, e=1.0, k0=0, malla='Esquirla', dura=.42, v=1.6, cae=2.4):
    for i in range(n):
        q = azar('es', k0, i); w = t - t0; T = dura*q.uniform(.6, 1.2); g, h = q.uniform(0, TAU), q.uniform(-.2, 1.0); d = uni(V(math.cos(g), h, math.sin(g)))
        if 0 < w < T: L.append((malla, k0*40 + i, x + d*v*q.uniform(.4, 1.0)*sale_(w/T)*T*1.6 - Y*cae*w*w, lleva(Z, d) @ rz(9*w), e*nace(w/T, .08, .5)))
def humareda(L, t, t0, c, n, r, dura, malla='HumoN', e=.42, k0=0, sube=.6):
    for i in range(n):
        q = azar('hu', k0, i); u = (t - t0 - .012*i)/(dura*q.uniform(.75, 1.15)); g = 2.4*i + k0
        if 0 < u < 1: L.append((malla, k0*40 + i, c + V(math.cos(g), 0, math.sin(g))*r*q.uniform(.25, 1.0)*sale_(u*1.2) + Y*(q.uniform(0, .5) + sube*u), ry(g + u) @ rx(.5*u), e*q.uniform(.65, 1.25)*nace(u, .14, .62)))
def charco(L, t, t0, t1, c, r=.85, k=0):
    """Su sombra, que se abre en el suelo como tinta."""
    a = suave((t - t0)/.09)*(1 - suave((t - t1)/.20))
    if t > t0 and a > .01:
        L.append(('Charco', k, c + Y*.008, ry(.8*t + k), V(r*a, 1, r*a)))
        for i in range(7): u = ((t - t0)*2.6 + i/7) % 1.0; g = 2.4*i + k; L.append((f'Jiron{i % 3}', k*20 + i, c + V(math.cos(g), 0, math.sin(g))*r*(.55 + .35*(i % 2))*a, ry(g), V(.55, .60, .55)*a*nace(u, .25, .5)))

# ------------------------------------------------------------------------------ los golpes de siempre
def tiro(t, C, e=1.0, k=0, clip='Ataque1'):
    """Dos tajos, uno por mano. En el remate, el segundo son dos en cruz."""
    L, lu = [], []; x, F_ = C.pecho(), cara_a(C.hacia()); f = C.hacia()*-.22
    if clip == 'Ataque2': corte(L, t, .115, x + f, F_ @ rz(-1.9), .62, 'LunaP', 0); corte(L, t, .466, x + f, F_ @ rz(.75), .70, 'LunaP', 1)
    elif clip == 'Ataque3':
        corte(L, t, .115, x + f, F_ @ rz(1.45), .62, 'LunaP', 0); [corte(L, t, .460 + .02*i, x + f, F_ @ rz(sg*.80), .92, 'LunaV', 1 + i, .30) for i, sg in enumerate((1, -1))]; golpe(L, t, .49, x, 3, 'DestV', .8); esquirlas(L, t, .49, x, 9, 1.0, 1); lu.append((x, 'V', 1.8*nace((t - .47)/.3, .15, .7)))
    else: corte(L, t, .115, x + f, F_ @ rz(1.45), .62, 'LunaP', 0); u = (t - .455)/.16; 0 < u < 1 and L.append(('EstP', 1, x + C.hacia()*(.25 + .3*u), F_, V(1.7, 1.7, 1.1)*nace(u, .2, .6)))
    golpe(L, t, .145, x, 0, 'DestP', .46); golpe(L, t, .496, x, 1, 'DestP', .55 if clip != 'Ataque3' else .3); esquirlas(L, t, .15, x, 4, .7, 5, 'EsquirlaP'); esquirlas(L, t, .50, x, 5, .8, 6, 'EsquirlaP'); return L, dict(sale=.145, pega=[.145, .496], luces=[q for q in lu if q[2] > .01])

# ------------------------------------------------------------------------------ Dagas
def doble_punalada(t, C):
    L, lu = [], []; x, h = C.pecho(), C.hacia(); F_ = cara_a(h); f = h*-.20
    for i, (tp, sg) in enumerate(((.20, 1), (.35, -1))): corte(L, t, tp - .02, x + f, F_ @ rz(sg*.80), 1.02, 'LunaV', i, .34); golpe(L, t, tp, x, i, 'DestV', .85); esquirlas(L, t, tp, x, 8, 1.0, i); u = (t - tp + .05)/.17; 0 < u < 1 and L.append(('EstV', i, x + h*(.1 + .5*u), F_, V(1.9, 1.9, 1.15)*nace(u, .2, .6))); lu.append((x, 'V', 1.7*nace((t - tp)/.22, .15, .7)))
    return L, dict(sale=.20, pega=[.20, .35], luces=[q for q in lu if q[2] > .01])
def abanico_de_dagas(t, C):
    """Seis cuchillos en estrella que se abren girando hasta los cuatro bloques y se clavan en el suelo del borde."""
    ts, R, T = .20, 4.0, .36; L, lu = [], []; pe = []; g0 = math.atan2(*(C.hacia()[[0, 2]]))
    for i in range(12):
        g = g0 + TAU*i/12; u = (t - ts - (i % 2)*.05)/T; f = lambda v: V(math.sin(g + .55*(1 - v)), 0, math.cos(g + .55*(1 - v)))*(.45 + (R - .55)*v) + Y*(1.05 - .15*v)
        if 0 <= u < 1: x = f(u); d = uni(f(u + .02) - x); L.append(('Cuchillo', i, x, lleva(Z, d) @ rz(26*t), 1.0)); L.append(('EstP', i, x - d*.2, lleva(Z, d), V(1.2, 1.2, min(1.1, .3 + u*2))))
        w = t - ts - (i % 2)*.05 - T; q = suave(w/.04)*(1 - suave((w - .75)/.2))
        if w > 0 and q > .01: d = uni(V(math.sin(g), -1.25, math.cos(g))); x = V(math.sin(g), 0, math.cos(g))*(R + .15) + Y*.17; L.append(('Cuchillo', i, x, lleva(Z, d) @ rz(.25*math.sin(44*w)*math.exp(-9*w)), q)); L.append(('Terron', i, x*V(1, 0, 1), ry(i), .9*q))
    u = (t - ts)/.5; 0 < u < 1 and L.append(('OndaP', 0, Y*.02, ry(u), V(1, 1, 1)*(.4 + (R - .4)*sale_(u))*1.0)); u = (t - ts)/.26; 0 < u < 1 and [L.append(('LunaP', 20 + i, Y*(1.05), ry(TAU*i/3 + 7*t) @ rx(math.pi/2), V(1.4, 1.4, 1)*(.7 + .5*u)*nace(u, .1, .6))) for i in range(3)]
    for i in C.cerca(R): d = float(np.linalg.norm(C.bl[i])); tp = ts + T*min(1, d/R); pe.append(tp); golpe(L, t, tp, C.pecho(i), i, 'DestP', .8); esquirlas(L, t, tp, C.pecho(i), 6, .9, 20 + i, 'EsquirlaP')
    lu.append((Y*1.1, 'H', 2.2*nace((t - ts)/.35, .12, .7))); return L, dict(sale=ts, pega=pe or [ts + .2], luces=[q for q in lu if q[2] > .01])
def corte_bajo(t, C):
    L, lu = [], []; ts = .20; F_ = cara_a(C.hacia()); c = C.bl[0]
    for i, (e, y) in enumerate(((1.95, .16), (1.45, .24))): corte(L, t, ts - .035 + .02*i, Y*y, F_ @ rx(math.pi/2), e, 'LunaP', i, .34)
    for i in range(14):                                                                                                 # la tierra que levanta el filo
        q = azar('cb', i); a = math.radians(-70 + 140*(i + .5)/14); w = t - ts - .004*i; T = q.uniform(.35, .6)
        if 0 < w < T: x = F_ @ V(math.sin(a), 0, math.cos(a))*(1.5 + .5*q.random() + .8*w) + Y*(2.2*q.uniform(.4, 1)*w - 5*w*w); L.append(('Terron', i, V(x[0], max(.02, x[1]), x[2]), ry(6*w + i), q.uniform(.8, 1.7)*nace(w/T, .1, .5)))
    golpe(L, t, ts, c + Y*.22, 0, 'DestP', .8); k = suave((t - ts - .05)/.12)*(1 - suave((t - ts - 2.0)/.25))                    # frenado: dos aros que le pesan en los tobillos
    if k > .01: [L.append(('OndaP', 5 + i, c + Y*(.05 + .11*i), ry((1 - 2*i)*2.2*t), V(1, 1.2, 1)*(.42 - .06*i)*k)) for i in range(2)]
    lu.append((c + Y*.4, 'H', 1.4*nace((t - ts)/.3, .12, .7))); return L, dict(sale=ts, pega=[ts], luces=[q for q in lu if q[2] > .01])
ACERO = (.20, .45, .70, .95)
def tormenta_de_acero(t, C):
    R = 2.4; L, lu = [], []; k = suave((t - .08)/.10)*(1 - suave((t - 1.08)/.18))
    if k > .01:
        for i in range(9): g = -(16*t + TAU*i/9*(1 if i % 2 else -1)); y = (.55, 1.0, 1.45)[i % 3] + .10*math.sin(9*t + i); L.append(('LunaP', i, Y*y, ry(g) @ rx(math.pi/2 + .16*(i % 3 - 1)), V(1, 1, 1)*(R*(.62 + .30*((i*.37) % 1)))*(.35 + .65*k)))
    for j, tp in enumerate(ACERO):
        u = (t - tp + .03)/.42
        if 0 < u < 1: L.append(('OndaP', j, Y*(.10 + .42*(j % 3)), ry(3*t + j) @ rx(.10*(j % 2 - .5)), V(1, 1.4, 1)*R*(.35 + .70*sale_(u))*(1 - .15*u))); lu.append((Y*1.0, 'H', 1.5*nace(u, .12, .7)))
        for i in C.cerca(R): golpe(L, t, tp, C.pecho(i), j*5 + i, 'DestP', .75); esquirlas(L, t, tp, C.pecho(i), 5, .9, 30 + j*5 + i, 'EsquirlaP'); corte(L, t, tp - .02, C.pecho(i) - C.hacia(i)*.2, cara_a(C.hacia(i)) @ rz((-1)**j*1.2 + i), .62, 'LunaP', 40 + j*5 + i, .2)
    for i in range(12): u = (t*1.7 + i/12) % 1.0; g = TAU*i/12 + 9*t; k > .01 and L.append(('Terron', 60 + i, V(math.cos(g), 0, math.sin(g))*R*(.6 + .45*u) + Y*(.05 + .5*u), ry(g), 1.4*k*nace(u, .2, .5)))
    return L, dict(sale=.20, pega=list(ACERO), luces=[q for q in lu if q[2] > .01])
DANZA = tuple(round(.20 + .30*i, 2) for i in range(10))
def danza_de_cuchillas(t, C):
    """Mientras él baila en el centro, su silueta salta de uno a otro: aparece, corta y ya está en el siguiente."""
    R = 5.0; L, lu = [], []; k = suave((t - .05)/.25)*(1 - suave((t - 3.05)/.30)); L += [('PisoV', 0, Y*.010, ry(-.7*t), V(1, 1, 1)*R*k)] if k > .01 else []; ce = C.cerca(R) or [0]
    def lug(j): i = ce[j % len(ce)]; g = 2.2*j + .6; return C.bl[i] + V(math.sin(g), 0, math.cos(g))*.95, i
    for j, tp in enumerate(DANZA):
        x, i = lug(j); p = C.pecho(i); d = uni((C.bl[i] - x)*V(1, 0, 1)); w = t - tp + .13; q = suave(w/.05)*(1 - suave((w - .24)/.12))
        if w > 0 and q > .01: L.append(('Sombra' + 'ABC'[j % 3], j, x + d*.45*suave((w - .05)/.12) + Y*(.35*math.sin(math.pi*min(1, w/.34)) if j % 3 == 1 else 0), cara_a(d), V(1, .25 + .75*q, 1)*(.60 + .40*q)))
        if j: x0, _ = lug(j - 1); v = (t - tp + .17)/.12; dd = x - x0; 0 < v < 1 and L.append(('EstV', 100 + j, x0 + dd*v + Y*.75, lleva(Z, uni(dd + 1e-6)), V(3.2, 3.2, 1.0)*nace(v, .3, .5)))
        F_ = cara_a(-d); [corte(L, t, tp - .02 + .03*n, p - d*.22, F_ @ rz(sg*(.5 + .37*(j % 4))), 1.0, 'LunaV', j*2 + n, .30) for n, sg in enumerate((1, -1)[:1 + j % 2])]; golpe(L, t, tp, p, j, 'DestV', .85); esquirlas(L, t, tp, p, 6, 1.0, 60 + j); u = (t - tp)/.22; 0 < u < 1 and lu.append((p, 'V', 1.8*nace(u, .12, .7)))
        humareda(L, t, tp + .10, x + Y*.4, 3, .3, .5, 'HumoN', .30, 70 + j)
    u = (t - 3.10)/.6; 0 < u < 1 and L.append(('OndaV', 0, Y*.02, ry(u), V(1, 1, 1)*(.4 + R*sale_(u))))
    return L, dict(sale=.20, pega=list(DANZA), fuerte=True, luces=lu)

# ------------------------------------------------------------------------------ Sombras
def detras(C): return C.bl[0] + C.hacia()*1.0
def paso_sombrio(t, C):
    """Se hunde en su sombra; la sombra corre por el suelo y sale detrás del otro."""
    L, lu = [], []; b = detras(C); h = C.hacia(); charco(L, t, .0, .26, O_, .85, 0); charco(L, t, .13, .50, b, .85, 1); u = (t - .09)/.10
    if 0 < u < 1: L.append(('Charco', 3, b*u + Y*.012, cara_a(h), V(.34, 1, .9)*(.5 + .5*math.sin(math.pi*u)))); L.append(('EstV', 3, b*min(1, u + .1) + Y*.05, cara_a(h), V(4, 1, 1.5)*nace(u, .3, .4)))
    humareda(L, t, .04, O_ + Y*.1, 6, .6, .6, 'HumoN', .34, 1); humareda(L, t, .17, b + Y*.1, 8, .7, .7, 'HumoN', .38, 2, .9); p = C.pecho(); corte(L, t, .20, p + h*.22, cara_a(-h) @ rz(-1.75), .95, 'LunaV', 0, .30); golpe(L, t, .21, p, 0, 'DestV', .9); esquirlas(L, t, .21, p, 9, 1.0, 1)
    lu += [(p, 'V', 1.9*nace((t - .19)/.3, .12, .7))]; return L, dict(sale=.20, pega=[.21], luces=[q for q in lu if q[2] > .01], aparece=(.185, b, 180))
def invisible(t, C):
    """Los jirones le suben desde los pies y lo borran: quedan el borde violeta y los dos ojos."""
    L, lu = [], []; charco(L, t, .0, .75, O_, .75, 0); u = (t - .05)/.9; 0 < u < 1 and L.append(('HazV', 0, O_, I3, V(.62, 2.1*suave(u*2), .62)*nace(u, .15, .6)*V(1, 1, 1)))
    for i in range(16):
        w = (t - .04 - .025*i)/.75; g = 2.4*i + 5*w
        if 0 < w < 1: L.append((f'Jiron{i % 3}', i, V(math.cos(g), 0, math.sin(g))*(.62 - .18*w) + Y*(1.75*w), ry(g), V(.7, .75, .7)*nace(w, .18, .5)))
    for j in range(2): w = (t - .08 - .16*j)/.5; 0 < w < 1 and L.append(('OndaV', j, Y*(.1 + 1.7*w), ry(3*w), V(1, 1, 1)*.62*nace(w, .15, .5)))
    lu.append((Y*1.0, 'V', 1.7*nace((t - .05)/.8, .15, .6))); return L, dict(sale=.05, pega=[], luces=[q for q in lu if q[2] > .01], borra=(.18, .55))
def garra_sombria(t, C):
    """Tres zarpazos morados, más grandes que él, y el humo negro que les queda en los ojos."""
    L, lu = [], []; ts = .20; p, h = C.pecho() + Y*.12, C.hacia(); F_ = cara_a(h); s = F_ @ X
    for i in range(3): corte(L, t, ts - .03 + .022*i, p - h*.28 + s*(.30*(i - 1)) + Y*(.10*(1 - abs(i - 1))), F_ @ rz(-1.95 + .10*(i - 1)), 1.18 - .12*abs(i - 1), 'Rasguño', i, .42)
    golpe(L, t, ts, p, 0, 'DestV', 1.0); esquirlas(L, t, ts, p, 12, 1.2, 2); humareda(L, t, ts, p, 9, .55, .7, 'HumoN', .36, 3, .3); k = suave((t - ts - .1)/.15)*(1 - suave((t - ts - 1.5)/.2)); c = C.bl[0] + Y*C.al[0]*.86
    if k > .01: [L.append(('HumoN', 200 + i, c + V(math.cos(3*t + TAU*i/5)*.26, .05*math.sin(5*t + i), math.sin(3*t + TAU*i/5)*.26), ry(3*t + i), .17*k*(1 + .15*math.sin(6*t + i)))) for i in range(5)]                          # la venda de humo: ciego
    lu.append((p, 'V', 2.2*nace((t - ts + .02)/.35, .12, .7))); return L, dict(sale=ts, pega=[ts], luces=[q for q in lu if q[2] > .01], ciega=(ts + .1, ts + 1.6))
def emboscada(t, C):
    L, lu = [], []; b = detras(C); h = C.hacia(); p = C.pecho(); humareda(L, t, .03, O_ + Y*.3, 14, .75, .75, 'HumoN', .50, 1, .8); humareda(L, t, .13, b + Y*1.5, 10, .6, .55, 'HumoN', .44, 2, .2); charco(L, t, .0, .20, O_, .7, 0)
    for i, sg in enumerate((1, -1)): corte(L, t, .185 + .02*i, p + h*.24, cara_a(-h) @ rz(math.pi + sg*.42), 1.30, 'LunaV', i, .38); u = (t - .15)/.12; 0 < u < 1 and L.append(('EstV', i, b*(1 - .35*u) + p*V(1, 0, 1)*.35*u + Y*(2.2 - 1.6*u) + cara_a(h) @ X*(.2*sg), lleva(Z, uni(V(0, -1, 0) - h*.45)), V(2.2, 2.2, 1.0)*nace(u, .2, .5)))
    golpe(L, t, .215, p, 0, 'DestV', 1.35); esquirlas(L, t, .215, p, 16, 1.3, 4, v=2.2); u = (t - .24)/.5; 0 < u < 1 and L.append(('OndaV', 0, C.bl[0] + Y*.02, ry(u), V(1, 1, 1)*(.3 + 1.5*sale_(u)))); lu.append((p, 'V', 3.0*nace((t - .2)/.4, .1, .7))); return L, dict(sale=.20, pega=[.215], fuerte=True, luces=[q for q in lu if q[2] > .01], aparece=(.150, b, 180))
def mil_sombras(t, C, ve=5.0):
    """Tres sombras se despegan del suelo, con sus ojos amarillos, y salen a cortar por su cuenta. Duran 8 segundos."""
    L, lu = [], []; ts = .20; charco(L, t, .06, 1.0, O_, 1.3, 0); pe = []; n = len(C.bl)
    for i in range(3):
        g = math.radians((-62, 62, 180)[i]) + math.atan2(*(C.hacia()[[0, 2]])); a = V(math.sin(g), 0, math.cos(g))*1.25; charco(L, t, .16, .75, a, .55, 1 + i); b = C.bl[i % n]; di = uni((b - a)*V(1, 0, 1)); ll = b - di*.95; t1 = ts + .75 + .12*i; T_ = .30
        k = suave((t - ts - .06*i)/.32)*(1 - suave((t - ve + .35)/.3))
        if k <= .01: continue
        cy = (t - t1 - T_); j = int(cy//1.0) if cy > 0 else -1; f = cy % 1.0 if cy > 0 else 0; u = suave((t - t1)/T_); x = a + (ll - a)*u; at = cy > 0 and f < .34; sa = .22*math.sin(math.pi*u) if u < 1 else 0
        pose = 'C' if t < t1 else ('A' if (j + i) % 2 == 0 else 'B') if at else 'C'; L.append(('Sombra' + pose, i, x + di*(.28*campana(f, .10, .16) if cy > 0 else 0) + Y*(sa + .015*math.sin(5*t + i)), cara_a(di), V(1, k, 1)*(.55 + .45*k)))
        for q in range(3): v = (t*1.5 + q/3 + i*.21) % 1.0; L.append((f'Jiron{q}', 20 + i*4 + q, x + V(math.cos(2.1*q + i), 0, math.sin(2.1*q + i))*.24, ry(q), V(.45, .5, .45)*k*nace(v, .25, .5)))
        0 < u < 1 and L.append(('EstV', 10 + i, x + Y*.6, cara_a(di), V(3, 3, .9)*math.sin(math.pi*u)))
        for m_ in range(int(max(0, ve - .5 - t1 - T_)) + 1): tp = t1 + T_ + .10 + m_; pe.append(tp); p = C.pecho(i % n); corte(L, t, tp - .02, p - di*.2, cara_a(di) @ rz((-1)**(m_ + i)*(.8 + .3*i)), .80, 'LunaV', 50 + i*8 + m_, .26); golpe(L, t, tp, p, 20 + i*8 + m_, 'DestV', .6); esquirlas(L, t, tp, p, 4, .8, 100 + i*8 + m_)
    humareda(L, t, .16, O_ + Y*.1, 8, 1.0, .8, 'HumoN', .36, 5, .5); u = (t - ts)/.6; 0 < u < 1 and L.append(('OndaV', 0, Y*.02, ry(u), V(1, 1, 1)*(.3 + 2.2*sale_(u)))); lu.append((Y*1.0, 'V', 2.4*nace((t - ts)/.7, .1, .7))); return L, dict(sale=ts, pega=sorted(pe), fuerte=True, luces=[q for q in lu if q[2] > .01])

# ------------------------------------------------------------------------------ Trucos
def dagas_envenenadas(t, C):
    """El verde corre por las dos hojas y gotea. Dura 8 segundos."""
    L, lu = [], []; k = suave((t - .18)/.2)*(1 - suave((t - 2.3)/.3))
    for j, tp in enumerate((.20, .40)): x = C.filo(tp, 'D'); golpe(L, t, tp, x, j, 'DestG', .55); esquirlas(L, t, tp, x, 6, .8, j, 'EsquirlaP', .3)
    for n, l in enumerate('DI'):
        if k > .01: x = C.filo(t, l); L.append(('DestG', 10 + n, x, rz(4*t), .15*k*(1 + .2*math.sin(14*t + n)))); lu.append((x, 'G', .8*k))
        for i in range(9):
            t0 = .30 + .21*i + .1*n; w = t - t0
            if w < 0 or w > .9: continue
            x0 = C.filo(t0, l); y = x0[1] - 4.9*w*w
            if y > .03: L.append(('Veneno', n*20 + i, V(x0[0], y, x0[2]), I3, V(1, 1 + 1.2*w, 1)*1.15*suave(w/.08)))
            else: v = w - math.sqrt(max(0, x0[1] - .03)/4.9); L.append(('Mancha', n*20 + i, V(x0[0], .004 + .001*i, x0[2]), ry(i), V(1, 1, 1)*.13*sale_(v*5)*(1 - suave((v - .25)/.25))))
    u = (t - .20)/.7; 0 < u < 1 and (L.append(('OndaG', 0, Y*.02, ry(u), V(1, 1, 1)*(.25 + .75*sale_(u)))), L.append(('HazG', 0, O_, I3, V(.6, 1.7, .6)*nace(u, .15, .6)))); return L, dict(sale=.05, pega=[], luces=[q for q in lu if q[2] > .01])
def bomba_de_humo(t, C, ve=4.0):
    """Estalla a sus pies y la nube llena los tres bloques: gris, lenta, con él adentro."""
    L, lu = [], []; ts, R = .22, 3.0; c = V(0, 0, .95); golpe(L, t, ts, c + Y*.12, 0, 'DestP', 1.1); esquirlas(L, t, ts, c + Y*.1, 10, 1.1, 0, 'EsquirlaP', .4, 2.4); u = (t - ts)/.5; 0 < u < 1 and L.append(('OndaP', 0, c*(1 - u) + Y*.02, ry(u), V(1, 1, 1)*(.3 + R*sale_(u)))); D = ve + ts
    for i in range(64):                                                                                                 # la alfombra que llena el círculo y, encima, bocanadas que suben y se deshacen
        q = azar('bh', i); g = 2.4*i; r = R*math.sqrt((i + .5)/64)*.94; w = t - ts - .10*(r/R) - .02*q.random(); k = suave(w/.38)*(1 - suave((t - D - .008*i)/.55)); g2 = g + .16*t*(1 if i % 2 else -1)
        if w <= 0 or k <= .01: continue
        x = mz(c, V(math.cos(g2), 0, math.sin(g2))*r, sale_(w/.55)); o = 1 - .30*r/R
        if i % 3: L.append(('HumoG', i, x + Y*(.10 + .22*q.random() + .05*math.sin(1.7*t + i)), ry(g + .3*t) @ rx(.2*math.sin(t + i)), V(1.15, .85, 1.15)*(.60 + .34*q.random())*o*k))
        else: u = (t*.42 + q.random()) % 1.0; L.append(('HumoG', i, x + Y*(.30 + 1.05*o*u), ry(g + .8*t), (.62 + .30*q.random())*o*k*nace(u, .30, .55)))
    lu.append((c + Y*.4, 'H', 2.6*nace((t - ts)/.3, .08, .8))); return L, dict(sale=.20, pega=[ts + .15], luces=[q for q in lu if q[2] > .01], ciega=(ts + .2, D))
def saco_de_pimienta(t, C):
    """Una nube roja en abanico, de tres bloques, y al rato todos estornudan."""
    L, lu = [], []; ts, R = .20, 3.0; a = C.mano(ts, 'D') + Y*.05; F_ = cara_a(C.hacia()); pe = []
    for i in range(30):
        q = azar('pi', i); an = math.radians(40)*q.uniform(-1, 1); d = F_ @ V(math.sin(an), q.uniform(-.10, .16), math.cos(an)); al = R*q.uniform(.35, 1.0); T = q.uniform(.8, 1.35); w = (t - ts - .10*q.random())/T
        if 0 < w < 1: L.append(('HumoR', i, a + d*al*sale_(w*1.5) - Y*(.25*w + .50*sale_(w*1.5)), ry(i + w) @ rx(w), (.16 + .44*sale_(w))*q.uniform(.7, 1.15)*nace(w, .10, .6)))
    for i in range(56):
        q = azar('gr', i); an = math.radians(40)*q.uniform(-1, 1); d = F_ @ V(math.sin(an), 0, math.cos(an)); T = q.uniform(.5, .95); w = t - ts - .08*q.random(); x = a + d*R*q.uniform(.4, 1.05)*sale_(w/T*1.1) + Y*(1.3*q.uniform(-.2, 1)*w - 2.2*w*w)
        if 0 < w < T: L.append(('Grano' if i % 3 else 'Grano1', i, V(x[0], max(.04, x[1]), x[2]), rx(9*w + i) @ ry(7*w), q.uniform(.8, 1.7)*nace(w/T, .06, .4)))
    for i in C.cerca(R):
        tp = ts + .12*np.linalg.norm(C.bl[i])/R + .05; pe.append(tp); golpe(L, t, tp, C.pecho(i), i, 'DestR', .55)
        for j in range(2): te = tp + .55 + .62*j; b = C.bl[i] + Y*C.al[i]*.82 - C.hacia(i)*.30; [L.append(('HumoR', 100 + i*20 + j*8 + n, b - C.hacia(i)*(.75*sale_(w)) + V(.18*(n - 1.5)*w, .12*math.sin(n*2)*w, 0), ry(n), .16*nace(w, .15, .6))) for n in range(4) for w in ((t - te)/.42,) if 0 < w < 1]          # ¡achís!
    lu.append((a, 'F', 1.4*nace((t - ts)/.3, .1, .8))); return L, dict(sale=ts, pega=pe or [ts + .1], luces=[q for q in lu if q[2] > .01], ciega=(ts + .2, ts + 2.2))
def cascabel_trampa(t, C, pisa=1.9):
    """Queda ahí, brillando apenas. El primero que lo toca se lleva la sorpresa. En la película lo pisan a los `pisa` segundos."""
    L, lu = [], []; ts, R = .23, 1.5; c = V(0, 0, 1.15); w = t - ts
    if w > 0 and t < pisa: s = math.exp(-4*w)*math.sin(30*w)*.25 + .30*campana(t, pisa - .08, .12)*math.sin(70*t); L.append(('Cascabel', 0, c + Y*.01, rz(s) @ ry(.4), 1.0)); q = (w*.8) % 1.0; L.append(('OndaO', 0, c + Y*.012, ry(.4*t), V(1, 1, 1)*(.22 + .55*sale_(q))*nace(q, .1, .6) + 1e-3)); q = (w - .05)/.3; 0 < q < 1 and L.append(('DestO', 5, c + Y*.3, rz(q), .35*nace(q, .2, .6)))
    z = t - pisa
    if z > 0:
        golpe(L, t, pisa, c + Y*.45, 1, 'DestO', 1.75); u = z/.55; 0 < u < 1 and (L.append(('OndaO', 1, c + Y*.02, ry(u), V(1, 1, 1)*(.25 + R*sale_(u)))))
        for j in range(3): u = (z - .05*j)/.40; 0 < u < 1 and L.append(('OndaO', 2 + j, c + Y*(.35 + .30*j), rx(.5*(j - 1)) @ ry(u), V(1, 1.3, 1)*(.2 + 1.1*sale_(u))*(1 - .5*u)))
        for i in range(34):
            q = azar('ct', i); g, h = q.uniform(0, TAU), q.uniform(1.6, 4.4); v = q.uniform(.6, 2.1); T = q.uniform(.6, 1.1); y = .3 + h*z - 4.9*z*z
            if z < T: L.append(('Chispita', i, c + V(math.cos(g)*v*z, max(.04, y), math.sin(g)*v*z), rx(8*z + i), q.uniform(.9, 1.9)*nace(z/T, .05, .4)))
        lu.append((c + Y*.6, 'R', 3.2*nace(z/.5, .08, .8)))
    return L, dict(sale=ts, pega=[pisa], luces=[q for q in lu if q[2] > .01], trampa=c)
def golpe_de_suerte(t, C):
    """El trébol dorado se estampa en el otro, gira una vez y revienta en monedas que saltan y rebotan."""
    L, lu = [], []; ts = .20; p, h = C.pecho(), C.hacia(); F_ = cara_a(-h); u = (t - ts)/.30; golpe(L, t, ts, p, 0, 'DestO', 1.4); corte(L, t, ts - .02, p - h*.2, cara_a(h) @ rz(.8), 1.1, 'LunaO', 0, .30); corte(L, t, ts, p - h*.2, cara_a(h) @ rz(-.8), 1.1, 'LunaO', 1, .30)
    if 0 < u < 1: L.append(('Trebol', 0, p - h*.30 + Y*.15, F_ @ rz(1.6*(1 - sale_(u))), 1.55*(.35 + .65*sale_(u*2))*(1 + .10*math.sin(math.pi*u))*(1 - suave((u - .88)/.12))))
    tb = ts + .28; z = t - tb; golpe(L, t, tb, p + Y*.15, 1, 'DestO', 1.7); w = z/.5; 0 < w < 1 and L.append(('OndaO', 0, C.bl[0] + Y*.02, ry(w), V(1, 1, 1)*(.3 + 1.7*sale_(w))))
    for i in range(26):
        q = azar('mo', i); g, v, vy, T = q.uniform(0, TAU), q.uniform(.5, 1.9), q.uniform(2.0, 4.6), q.uniform(1.0, 1.6); y0 = p[1] + .1
        if 0 < z < T:
            t1 = (vy + math.sqrt(vy*vy + 19.6*(y0 - .11)))/9.8; y = y0 + vy*z - 4.9*z*z if z < t1 else .11 + max(0, 1.7*(z - t1) - 4.9*(z - t1)**2); r = v*z if z < t1 else v*(t1 + .35*(z - t1)); L.append(('Moneda', i, C.bl[0] + V(math.cos(g)*r, y, math.sin(g)*r), ry(g + 3*z) @ rx(13*min(z, t1) + i), q.uniform(.85, 1.25)*suave(z/.05)*(1 - suave((z - T + .15)/.15))))
    for i in range(12): q = azar('ch', i); d = uni(V(math.cos(2.4*i), .6, math.sin(2.4*i))); w = z/.6; 0 < w < 1 and L.append(('EstO', i, p + d*(.3 + 1.5*sale_(w)), lleva(Z, d), .7*nace(w, .1, .6)))
    lu += [(p, 'R', 3.0*nace((t - ts)/.7, .1, .7))]; return L, dict(sale=ts, pega=[ts], fuerte=True, luces=[q for q in lu if q[2] > .01])
TODOS = dict(Doble_punalada=(doble_punalada, 1.0), Abanico_de_dagas=(abanico_de_dagas, 1.7), Corte_bajo=(corte_bajo, 2.4), Tormenta_de_acero=(tormenta_de_acero, 1.6), Danza_de_cuchillas=(danza_de_cuchillas, 3.9), Paso_sombrio=(paso_sombrio, 1.1), Invisible=(invisible, 1.3), Garra_sombria=(garra_sombria, 2.0), Emboscada=(emboscada, 1.1), Mil_sombras=(mil_sombras, 5.2), Dagas_envenenadas=(dagas_envenenadas, 2.6), Bomba_de_humo=(bomba_de_humo, 5.0), Saco_de_pimienta=(saco_de_pimienta, 2.4), Cascabel_trampa=(cascabel_trampa, 3.0), Golpe_de_suerte=(golpe_de_suerte, 2.0))
if __name__ == '__main__':
    m = mallas(); print({n: sum(len(c[0]) - 2 for c in q['caras']) for n, q in m.piezas.items()})
    for n, (f, T) in TODOS.items(): C = De(blancos=((0, 1.8, 1.2), (1.2, 2.2, 1.0), (-1.2, 2.0, 1.0))); mx = max(len(f(T*i/60, C)[0]) for i in range(61)); print(n, 'hasta', mx, 'piezas a la vez')
