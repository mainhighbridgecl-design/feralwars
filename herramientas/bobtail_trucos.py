"""Las quince habilidades del Bobtail samurái (katana, guardia y ki) y sus golpes de siempre: las piezas y cómo se mueven. Lo usan el juego (efectos.glb) y la película.

    python3 herramientas/bobtail_trucos.py            # cuenta las piezas

Medidas en bloques, con el gato en el origen mirando hacia +Z. Conservan alcances, áreas y tiempos de juego/datos/habilidades.json. Todo nace del filo, de los pétalos que lo siguen y
de su voluntad: luz rosada para la katana, dorada para el ki, roja de sol naciente para el grito, blanca para la luna y la grulla.
Cada habilidad es una función f(t, C) -> (lista de (malla, número, lugar, giro, escala), datos), con t desde que empieza el gesto y C = de dónde sale y a quién le pega.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
import negro_trucos as NT
from negro_trucos import *
from negro_trucos import lz
def materiales(m):
    NT.EH.materiales(m); f = lambda n, c, e, k=.04: m.material(n, (k, k, k), emis=c, fuerza=e, rug=.5)
    f('Ros', (1.0, .24, .50), 1.0); f('RosC', (1.0, .58, .76), 1.2); f('Blanco', (1.0, .97, .96), 1.5); f('Celes', (.66, .86, 1.0), 1.2); f('OroL', (1.0, .60, .08), 1.0); f('OroC', (1.0, .84, .38), 1.2); f('Rojo', (1.0, .075, .035), 1.0); f('RojoC', (1.0, .34, .14), 1.15)
    m.material('Pet', (.62, .62, .62), emis=(.36, .15, .22), fuerza=1.0, rug=.8); m.material('Pluma', (.46, .46, .47), emis=(.07, .08, .11), fuerza=1.0, rug=.8); m.material('Tela', (.60, .60, .60), emis=(.10, .05, .04), fuerza=1.0, rug=.9); m.material('Palo', (.50, .50, .50), rug=.8); m.material('Tierra', (.42, .42, .42), rug=1.0)
    for n, c, e in (('HazR', (1.0, .40, .64), .24), ('HazO', (1.0, .64, .12), .10), ('HazB', (.86, .94, 1.0), .085), ('HazK', (1.0, .10, .05), .22), ('CintaR', (1.0, .32, .58), .50), ('CintaO', (1.0, .62, .12), .42), ('CintaB', (.80, .92, 1.0), .46), ('CintaK', (1.0, .10, .05), .50)): m.material(n, (0, 0, 0), emis=c, fuerza=e, alfa=0.0)
PET = ((0, -1), (.55, -.35), (.62, .35), (.32, .95), (0, .68), (-.32, .95), (-.62, .35), (-.55, -.35))
def _petalo(m, k, c0, c1): q = np.array([V(x, y, .35*y*y - .2)*k for x, y in PET]); m.loft([q - Z*k*.09, q + Z*k*.09], lambda u, i, c, n: mz(c0, c1, min(1, max(0, .5 + c[1]/k*.5))), 'Pet', jit=0, jit_p=0)
def _flor(m, r, a, b, mat):
    for i in range(5):
        t = TAU*i/5; d = V(math.sin(t), math.cos(t), 0); p = V(d[1], -d[0], 0); q = np.array([(d*x + p*y)*r for x, y in ((.12, 0), (.42, .30), (.74, .36), (.98, .20), (.86, 0), (.98, -.20), (.74, -.36), (.42, -.30))]); m.loft([q - Z*.02*r, q + Z*.02*r], a, mat, jit=0, jit_p=0)
    m.gema(Z*.02*r, Z, r*.20, r*.10, B, b, n=8); m.gema(-Z*.02*r, -Z, r*.20, r*.10, B, b, n=8)
def sol(m, a='Rojo', b='RojoC'):
    """El sol naciente, acostado en el suelo: disco y dieciséis rayos que se abren. Radio 1."""
    q = [V(math.cos(t)*.30, .010, math.sin(t)*.30) for t in np.arange(26)*TAU/26]; m.cara(np.array(q[::-1]), Y, B, b); aro(m, Y*.014, Y, .335, .014, B, 'Blanco', n=36, n2=4)
    for i in range(16): t = TAU*i/16; f = lambda g, r: V(math.cos(t + g)*r, .010, math.sin(t + g)*r); g0, g1 = .060, .085; p = np.array([f(-g0, .40), f(g0, .40), f(g1, .97), f(-g1, .97)]); p = p if m._normal(p)[1] > 0 else p[::-1]; m.cara(p, Y, B, a)
def raya(m, a, b):
    """Un corte limpio: una línea finísima con el centro ancho, a lo largo de X (de -1 a 1)."""
    for w, mt in ((.020, a), (.075, b)):
        L = [(x, w*(1 - abs(x)**1.6)) for x in np.linspace(-1, 1, 13)]
        for (x0, w0), (x1, w1) in zip(L[:-1], L[1:]):
            p = np.array([V(x0, -w0, 0), V(x1, -w1, 0), V(x1, w1, 0), V(x0, w0, 0)])
            for e in (V(0, 0, 1), V(0, 1, 0)): q = p if e[2] else p[:, [0, 2, 1]]; [m.cara(q[::s] + (0 if mt == a else 0), e*s, B, mt) for s in (1, -1)]
def cubito(m, c, r, a, b, mat='Pluma'): m.caja(V(*c), X, Y, Z, V(*r), lambda *q: mz(a, b, .75), mat, b=.12, jit=.02)
def grulla(m):
    """La grulla de cubitos: el cuerpo mira a +Z; el ala va aparte y sale hacia +X."""
    b0, b1, n0, n1, r0, r1 = (rgb(h) for h in ('#c4ccdc', '#ffffff', '#1c1c28', '#4a4a5c', '#b01818', '#f04030')); m.pieza('GrullaC', O_)
    cubito(m, (0, 0, 0), (.13, .12, .26), b0, b1); cubito(m, (0, .03, .24), (.09, .09, .10), b0, b1); [cubito(m, (0, .10 + .11*i, .33 + .035*math.sin(i*1.2)), (.045, .065, .045), *((n0, n1) if i < 3 else (b0, b1))) for i in range(5)]; cubito(m, (0, .66, .40), (.065, .06, .085), b0, b1); cubito(m, (0, .73, .39), (.045, .025, .055), r0, r1); m.loft([np.array([V(x, .65 + y, z) for x, y in ((-w, -w), (w, -w), (w, w), (-w, w))]) for z, w in ((.48, .030), (.70, .004))], rgb('#d8a83c'), 'Pluma', jit=0); [m.gema(V(s*.067, .675, .42), V(s, 0, 0), .014, .008, n0, 'Pluma', n=5) for s in (1, -1)]
    for i in range(3): cubito(m, ((i - 1)*.075, -.02, -.33 - .03*(i == 1)), (.036, .035, .13), n0, n1)
    for s in (1, -1): m.tubo([V(s*.05, -.10, -.02), V(s*.05, -.30, -.16), V(s*.05, -.36, -.44)], [.014]*3, n1, 'Pluma', n=4, jit=0)
    for nm, sg in (('GrullaA', 1), ('GrullaA2', -1)):
        m.pieza(nm, O_)
        for i in range(6): L = (.24, .32, .38, .40, .36, .26)[i]; cubito(m, (sg*(.08 + .135*i), .012*i, .04 - L*.45), (.064, .022, L*.55), b0, b1); cubito(m, (sg*(.08 + .135*i), .012*i, .04 - L*.98), (.062, .020, .075), n0, n1)
def estandarte(m):
    """El estandarte del duelo: palo de caña, tela con el sol naciente y borlas. Mira a +Z, clavado en el origen."""
    m.tubo([V(0, y, 0) for y in np.linspace(0, 2.75, 8)], [.032]*8, lz(rgb('#4a2c18'), rgb('#a8743c')), 'Palo', n=7, jit=.03); m.tubo([V(-.02, 2.62, 0), V(.66, 2.62, 0)], [.022]*2, rgb('#8a5a2c'), 'Palo', n=6, jit=0); m.gema(V(0, 2.80, 0), Y, .055, .075, rgb('#ffd45a'), 'Palo', n=8); c0, c1 = rgb('#c8bfb0'), rgb('#fffaf0'); W_, H_ = .58, 1.55; f = lambda u, v, z=0.0: V(.045 + W_*u, 2.60 - H_*v, .045*math.sin(v*5.2 + u*2)*(.3 + v) + z)
    for i in range(6):
        for j in range(14): p = [f(i/6, j/14), f(i/6, (j + 1)/14), f((i + 1)/6, (j + 1)/14), f((i + 1)/6, j/14)]; u, v = (i + .5)/6, (j + .5)/14; r = rgb('#e23a2c') if v > .93 or v < .05 else mz(c0, c1, .7 + .3*math.sin(v*5 + u)); [m.cara(np.array(p)[::s] + Z*.006*s, Z*s, r, 'Tela') for s in (1, -1)]
    for s in (1, -1):
        c = lambda x, y: f(.5 + x/W_, .40 - y/H_, .012*s + .006*s); q = np.array([c(math.cos(t)*.175, math.sin(t)*.175) for t in np.arange(20)*TAU/20]); m.cara(q[::s], Z*s, rgb('#e23a2c'), 'Tela')
        for i in range(12): t = TAU*i/12; g = .09; p = np.array([c(math.cos(t - g)*.205, math.sin(t - g)*.205), c(math.cos(t + g)*.205, math.sin(t + g)*.205), c(math.cos(t + g)*.275, math.sin(t + g)*.275), c(math.cos(t - g)*.275, math.sin(t - g)*.275)]); m.cara(p[::s], Z*s, rgb('#e23a2c'), 'Tela')
    m.gema(V(0, .0, 0), Y, .10, .06, rgb('#6a5038'), 'Palo', n=7)
SIL = AQUI + '/bobtail_siluetas.npz'
def silueta(m):
    """La silueta dorada que queda atrás en el Paso fugaz: el mismo gato hecho luz. La escribe bobtail_siluetas.py."""
    m.pieza('Silueta', O_)
    if not os.path.exists(SIL): m.gema(Y, Y, .5, 1.0, B, 'OroL', n=8); return
    z = np.load(SIL)
    for p in z['TA']:
        q = np.cross(p[1] - p[0], p[2] - p[0]); l = np.linalg.norm(q)
        if l > 1e-9: m.cara(p.astype(float), q/l, B, 'OroC' if q[1]/l > .25 or abs(q[0]/l) > .82 else 'OroL')
def mallas():
    m = Modelo('Trucos', 9); materiales(m); p = lambda n: m.pieza(n, O_)
    for n, a, b in (('LunaR', 'RosC', 'CintaR'), ('LunaO', 'OroC', 'CintaO'), ('LunaB', 'Blanco', 'CintaB')): p(n); medialuna(m, a, b)
    p('LunaG'); medialuna(m, 'Blanco', 'CintaB', 96, .42)                                                               # la media luna que vuela
    for n, a, b in (('OndaR', 'Ros', 'RosC'), ('OndaO', 'OroL', 'OroC'), ('OndaB', 'Celes', 'Blanco'), ('OndaK', 'Rojo', 'RojoC')): p(n); onda(m, 1.0, .026, a, b)
    for n, L in (('DestR', ('Ros', 'RosC', 'Blanco')), ('DestO', ('OroL', 'OroC', 'Blanco')), ('DestB', ('Celes', 'Blanco', 'Blanco')), ('DestK', ('Rojo', 'RojoC', 'OroC'))): p(n); destello(m, L, 20, 3, (.45, .9), .030)
    for i, (a, b) in enumerate((('#f07aa6', '#ffd9e6'), ('#ee92b6', '#fff0f5'), ('#e0588c', '#ffbcd2'))): p(f'Petalo{i}'); _petalo(m, .072 + .010*i, rgb(a), rgb(b))
    p('Flor'); _flor(m, 1.0, B, 'OroC', 'Ros'); p('FlorO'); _flor(m, 1.0, B, 'Blanco', 'OroL')
    for n in 'ROB': p('Est' + n); cinta(m, 1.2, .070, 'Cinta' + n)
    p('Raya'); raya(m, 'Blanco', 'CintaB'); p('RayaR'); raya(m, 'Blanco', 'CintaR'); p('RayaO'); raya(m, 'OroC', 'CintaO')
    p('Esquirla'); m.gema(O_, Z, .028, .10, B, 'RosC', n=4); p('EsquirlaB'); m.gema(O_, Z, .028, .10, B, 'Blanco', n=4); p('Chispita'); m.gema(O_, Y, .034, .050, B, 'OroC', n=4); p('ChispitaK'); m.gema(O_, Y, .036, .055, B, 'RojoC', n=4)
    for n in 'ROBK': p('Haz' + n); haz(m, 'Haz' + n)
    p('Sol'); sol(m); p('SolO'); sol(m, 'OroL', 'OroC'); p('Terron'); [m.gema(V(math.cos(t)*.10, .02, math.sin(t)*.10), uni(V(math.cos(t), 1.2, math.sin(t))), .035, .05, rgb('#a08c70'), 'Tierra', n=5) for t in (TAU*i/6 for i in range(6))]
    for k in range(3): p(f'Llama{k}'); lengua(m, O_, V(.05*(k - 1), 1, .05), 1.0, .110, V(.14*(k - 1), 0, 0), cols=('OroL', 'OroC', 'OroC'), fase=(0, .9, 2.0)[k]); p(f'LlamaK{k}'); lengua(m, O_, V(.05*(k - 1), 1, .05), 1.0, .080, V(.14*(k - 1), 0, 0), cols=('Rojo', 'RojoC', 'RojoC'), fase=(0, .9, 2.0)[k])
    p('Escudo'); aro(m, O_, Z, 1.0, .030, B, 'OroC', n=44, n2=5); aro(m, O_, Z, .86, .012, B, 'OroL', n=40, n2=4); [m.gema(V(math.sin(t), math.cos(t), 0), V(math.sin(t), math.cos(t), 0), .055, .11, B, 'OroC', n=4) for t in (TAU*i/8 for i in range(8))]
    grulla(m); p('Estandarte'); estandarte(m); silueta(m)
    for n in list(m.piezas):
        if not m.piezas[n]['caras']: raise SystemExit('malla vacía: ' + n)
    return m

# ------------------------------------------------------------------------------ pétalos
def lluvia(L, t, t0, c, n=14, r=.8, dura=1.1, e=1.0, k0=0, hacia=O_, sube=1.0, cae=1.0):
    """Pétalos que revientan de c, se frenan en el aire y bajan planeando."""
    c = np.asarray(c, float)
    for i in range(n):
        q = azar('pe', k0, i); T = dura*q.uniform(.7, 1.25); w = t - t0 - .05*q.random(); u = w/T
        if not 0 < u < 1: continue
        g = q.uniform(0, TAU); d = V(math.cos(g), q.uniform(-.2, .9)*sube, math.sin(g)); s_ = sale_(u*1.3); x = c + d*r*q.uniform(.35, 1.0)*s_ + np.asarray(hacia)*s_*q.uniform(.5, 1.1) - Y*cae*.85*u*u*T + V(math.sin(5*u + i), 0, math.cos(4*u + i))*.10*u
        L.append((f'Petalo{i % 3}', k0*60 + i, V(x[0], max(.03, x[1]), x[2]), ry(4*w + i) @ rx(5*w + 2*i) @ rz(3*w), e*q.uniform(.8, 1.35)*nace(u, .08, .35)))
def ronda(L, t, k, R, n=26, k0=0, v=3.4, alto=2.0, e=1.0):
    """Pétalos en remolino alrededor suyo."""
    if k < .01: return
    for i in range(n): q = azar('ro', k0, i); u = (t*q.uniform(.28, .5) + q.random()) % 1.0; g = q.uniform(0, TAU) - v*t*q.uniform(.8, 1.2); r = R*(.30 + .70*u)*q.uniform(.8, 1.05); L.append((f'Petalo{i % 3}', k0*80 + i, V(math.cos(g)*r, .10 + alto*u, math.sin(g)*r), ry(-g) @ rx(6*t + i) @ rz(4*t), e*k*q.uniform(.9, 1.5)*nace(u, .15, .25)))
def chispas(L, t, t0, c, n=14, v=2.6, dura=.55, k0=0, malla='Chispita', e=1.0, hacia=O_):
    z = t - t0
    if z <= 0: return
    for i in range(n):
        q = azar('cs', k0, i); g, h = q.uniform(0, TAU), q.uniform(-.2, 1.2); T = dura*q.uniform(.6, 1.2); x = np.asarray(c, float) + (V(math.cos(g), h, math.sin(g))*v*q.uniform(.3, 1) + np.asarray(hacia))*z*(1 - .35*z/T) - Y*4.2*z*z
        if z < T: L.append((malla, k0*40 + i, V(x[0], max(.03, x[1]), x[2]), rx(9*z + i), e*q.uniform(.7, 1.5)*nace(z/T, .05, .45)))
def sal(L, d, luces, **k): return L, dict(d, luces=[q for q in luces if q[2] > .01], **k)

# ------------------------------------------------------------------------------ los golpes de siempre
def tiro(t, C, e=1.0, k=0, clip='Ataque1'):
    """Un tajo y tres pétalos. El de arriba (Ataque3) parte el aire de punta a punta."""
    L, lu = [], []; x, h = C.pecho(), C.hacia(); F_ = cara_a(h); f = h*-.22; tp = .32
    if clip == 'Ataque3': corte(L, t, tp - .04, x + f, F_ @ rz(math.pi/2) @ rx(.0), .98, 'LunaR', 0, .28); golpe(L, t, tp, x, 0, 'DestR', .75); u = (t - tp)/.34; 0 < u < 1 and L.append(('OndaR', 0, C.bl[0] + Y*.02, ry(u), V(1, 1, 1)*(.2 + .75*sale_(u))))
    else: corte(L, t, tp - .04, x + f, F_ @ rz(-.85 if clip == 'Ataque1' else 2.25), .84, 'LunaB', 0, .24); golpe(L, t, tp, x, 0, 'DestB', .55)
    esquirlas(L, t, tp, x, 6, .8, 5, 'EsquirlaB'); lluvia(L, t, tp, x, 5 if clip != 'Ataque3' else 10, .55, .9, .9, 3); lu.append((x, 'R', 1.0*nace((t - tp)/.25, .15, .7))); return sal(L, dict(sale=tp, pega=[tp]), lu)
def corte_limpio(t, C):
    """El cuarto golpe seguido al mismo enemigo: una sola línea blanca que lo cruza, un instante de silencio, y se abre en flor."""
    L, lu = [], []; x, h = C.pecho(), C.hacia(); F_ = cara_a(h); tp = .32; u = (t - tp + .02)/.42
    if 0 < u < 1: L.append(('Raya', 0, x - h*.25, F_ @ rz(-.62), V(1.75*sale_(u*4), 1.5*(1 - suave((u - .3)/.7)), 1.5)))
    u = (t - tp - .12)/.36; 0 < u < 1 and L.append(('Flor', 0, x - h*.30, F_ @ rz(.8*u), .75*sale_(u*2)*nace(u, .02, .45))); golpe(L, t, tp + .12, x, 0, 'DestB', 1.1); lluvia(L, t, tp + .12, x, 16, .9, 1.1, 1.1, 9); lu.append((x, 'R', 2.2*nace((t - tp)/.4, .2, .6))); return sal(L, dict(sale=tp, pega=[tp + .12]), lu)

# ------------------------------------------------------------------------------ Katana
def tajo_del_cerezo(t, C):
    """Medio cielo rosado a la altura del pecho y una bocanada de pétalos que se va con él."""
    L, lu = [], []; ts, R = .20, 2.5; h = C.hacia(); F_ = cara_a(h); pe = []
    for i, (e, y, d) in enumerate(((2.35, 1.00, 0), (1.95, 1.10, .02), (1.50, .92, .035))): corte(L, t, ts - .05 + d, Y*y, F_ @ rx(math.pi/2) @ rz(.12*(1 - i)), e, 'LunaR' if i != 1 else 'LunaB', i, .36)
    for j in range(3): a = math.radians(-46 + 46*j); d = F_ @ V(math.sin(a), 0, math.cos(a)); lluvia(L, t, ts - .02 + .03*j, d*1.3 + Y*1.05, 12, .75, 1.4, 1.15, 10 + j, d*1.0, .8)
    for i in C.cerca(R): tp = ts + .02*i; pe.append(tp); golpe(L, t, tp, C.pecho(i), i, 'DestR', .85); esquirlas(L, t, tp, C.pecho(i), 7, 1.0, 20 + i)
    lu.append((h*1.2 + Y, 'R', 2.4*nace((t - ts + .03)/.4, .12, .7))); return sal(L, dict(sale=ts, pega=pe or [ts]), lu)
def corte_en_cruz(t, C):
    """Una equis dorada queda escrita en el aire sobre el otro, late una vez y se rompe en chispas."""
    L, lu = [], []; ts, t2, tb = .20, .45, .95; x, h = C.pecho() + Y*.10, C.hacia(); F_ = cara_a(h); p = x - h*.42
    for i, (tp, a) in enumerate(((ts, -.80), (t2, .80))):
        corte(L, t, tp - .04, x - h*.25, F_ @ rz(a), 1.12, 'LunaO', i, .28); golpe(L, t, tp, x, i, 'DestO', .80 + .3*i); esquirlas(L, t, tp, x, 6, .9, i, 'EsquirlaB'); u = (t - tp + .02)/.10
        if u > 0 and t < tb: k = suave(u)*(1 + .16*campana(t, .74, .10)); L.append(('RayaO', i, p, F_ @ rz(a), V(1.12*k, 2.6*k, 2.0)))
    chispas(L, t, tb, p, 34, 3.0, .7, 1, e=1.3); golpe(L, t, tb, p, 5, 'DestO', 1.5); u = (t - tb)/.4; 0 < u < 1 and L.append(('OndaO', 0, p, F_ @ rx(math.pi/2), V(1, 1, 1)*(.3 + 1.0*sale_(u)))); lluvia(L, t, t2, x, 8, .7, 1.0, .9, 4)
    lu += [(p, 'O', 1.6*suave((t - ts)/.05)*(1 - suave((t - tb)/.35)))]; return sal(L, dict(sale=ts, pega=[ts, t2]), lu)
def corte_ascendente(t, C):
    """El arco sube desde el suelo como una ola rosada, y con él toda una rama de pétalos."""
    L, lu = [], []; ts, R = .20, 3.0; h = C.hacia(); F_ = cara_a(h); pe = []
    for i, d in enumerate((.0, .035, .07)): corte(L, t, ts - .05 + d, h*(1.0 + .45*i) + Y*(1.0 + .12*i), F_ @ ry(-math.pi/2 + .20*(i - 1)) @ rz(-1.2), 1.35 - .12*i, 'LunaR' if i != 1 else 'LunaB', i, .40)
    for i in range(5):
        u = (t - ts - .035*i)/.45; a = math.radians(-34 + 17*i); d = F_ @ V(math.sin(a), 0, math.cos(a))
        if 0 < u < 1: L.append(('EstR', i, d*(1.0 + 1.3*sale_(u)) + Y*(.2 + 2.6*sale_(u)), lleva(Z, uni(Y + d*.35)), V(1.6, 1.6, 1.0)*nace(u, .15, .6)))
        lluvia(L, t, ts + .03*i, d*(1.1 + .35*(i % 2)) + Y*.5, 7, .45, 1.6, 1.15, 30 + i, Y*1.7 + d*.4, 1.0, .9)
    for i in range(12): q = azar('ca', i); a = math.radians(-40 + 80*(i + .5)/12); w = t - ts - .01*i; T = q.uniform(.35, .6); x = F_ @ V(math.sin(a), 0, math.cos(a))*(1.0 + 1.6*q.random()) + Y*(2.8*q.uniform(.5, 1)*w - 5*w*w); 0 < w < T and L.append(('Terron', i, V(x[0], max(.02, x[1]), x[2]), ry(6*w + i), q.uniform(.8, 1.7)*nace(w/T, .1, .5)))
    for i in C.cerca(R): tp = ts + .03*np.linalg.norm(C.bl[i]); pe.append(tp); golpe(L, t, tp, C.pecho(i), i, 'DestR', .85); esquirlas(L, t, tp, C.pecho(i), 7, 1.0, 40 + i)
    lu.append((h*1.3 + Y*1.2, 'R', 2.4*nace((t - ts + .03)/.45, .12, .7))); return sal(L, dict(sale=ts, pega=pe or [ts]), lu)
def hoja_de_luna(t, C):
    """Una media luna blanca, más alta que él, que atraviesa a todos en línea y deja una alfombra de pétalos."""
    L, lu = [], []; ts, D, T = .20, 6.0, .42; h = C.hacia(); F_ = cara_a(h); u = (t - ts)/T; pe = []; s = F_ @ X
    corte(L, t, ts - .05, h*.35 + Y*1.05, F_ @ rx(math.pi/2), 1.5, 'LunaB', 9, .30)
    if 0 < u < 1.12:
        x = h*(.7 + D*u) + Y*1.10; k = nace(u/1.12, .08, .22); [L.append(('LunaG', i, x - h*.16*i, F_ @ rz(.42) @ rx(math.pi/2 - .10), V(1.45 - .15*i, 1.45 - .15*i, 1.8)*k*(1 if i == 0 else .9))) for i in range(3)]
        [L.append(('EstB', i, x + s*(i - 1)*.95 + Y*(i - 1)*.42 - h*.1, F_, V(.9, .9, 1.7)*k*min(1, u*3))) for i in range(3)]; lu.append((x, 'B', 2.6*k))
    for j in range(8): lluvia(L, t, ts + T*(j + .5)/8, h*(.9 + D*(j + .5)/8) + Y*1.0, 7, .75, 1.7, 1.15, 50 + j, h*.5, .6, .9)
    for i in range(len(C.bl)):
        z = float(C.bl[i] @ h)
        if 0 < z < D + .5 and np.linalg.norm(C.bl[i] - h*z) < 1.0: tp = ts + T*min(1, z/D); pe.append(tp); golpe(L, t, tp, C.pecho(i), i, 'DestB', 1.15); esquirlas(L, t, tp, C.pecho(i), 10, 1.2, 60 + i, 'EsquirlaB'); w = (t - tp)/.35; 0 < w < 1 and L.append(('Raya', 5 + i, C.pecho(i) - h*.2, F_ @ rz(.15), V(1.5*sale_(w*3), 1.4*(1 - w), 1)))
    return sal(L, dict(sale=ts, pega=pe or [ts + .2], fuerte=True), lu)
TORM = tuple(round(.20 + .375*i, 3) for i in range(8)); CLAC = 3.30
def tormenta_de_cerezos(t, C):
    """Tres segundos adentro de un remolino de pétalos. Al envainar, todo se congela un instante: ¡clac!, y cada golpeado se abre en una flor de luz."""
    R = 3.0; L, lu = [], []; k = suave((t - .08)/.25)*(1 - suave((t - 3.02)/.30)); ce = C.cerca(R)
    ronda(L, t, k, R, 54, 1, 3.6, 2.3, 1.35); ronda(L, t, k, R*.62, 22, 2, 5.0, 1.6, 1.1)
    if k > .01:
        for i in range(7): g = -(7.5*t + TAU*i/7*(1 if i % 2 else -1)); y = (.55, 1.0, 1.5)[i % 3] + .10*math.sin(9*t + i); L.append(('LunaR' if i % 3 else 'LunaB', i, Y*y, ry(g) @ rx(math.pi/2 + .14*(i % 3 - 1)), V(1, 1, 1)*(R*(.55 + .40*((i*.37) % 1)))*(.35 + .65*k)))
        L.append(('OndaR', 9, Y*.03, ry(-2*t), V(1, 1, 1)*R*k)); lu.append((Y*1.1, 'R', 1.5*k))
    for j, tp in enumerate(TORM):
        u = (t - tp + .03)/.42; 0 < u < 1 and L.append(('OndaR', j, Y*(.10 + .42*(j % 3)), ry(3*t + j) @ rx(.10*(j % 2 - .5)), V(1, 1.4, 1)*R*(.35 + .70*sale_(u))*(1 - .15*u)))
        for i in ce: golpe(L, t, tp, C.pecho(i), j*5 + i, 'DestR', .70); corte(L, t, tp - .02, C.pecho(i) - C.hacia(i)*.2, cara_a(C.hacia(i)) @ rz((-1)**j*1.1 + i), .72, 'LunaR', 40 + j*5 + i, .22); lluvia(L, t, tp, C.pecho(i), 4, .6, .8, 1.0, 70 + j*5 + i)
    z = t - CLAC
    for i in (ce or [0]):
        p = C.pecho(i); F_ = cara_a(C.hacia(i)); q = suave((t - 3.05)/.10)*(1 - suave((z - .10)/.25)); q > .01 and [L.append(('Raya', 10 + i*3 + n, p - C.hacia(i)*.25, F_ @ rz(a), V(1.35*q, (.35 + 1.4*(z > 0))*q, 1))) for n, a in enumerate((-.7, .5, 1.5))]                        # las líneas ya estaban ahí: se abren con el clac
        golpe(L, t, CLAC, p, 90 + i, 'DestB', 1.7); w = (z - .02)/.55; 0 < w < 1 and L.append(('Flor', i, p - C.hacia(i)*.30, F_ @ rz(1.2*w), .85*sale_(w*2)*nace(w, .02, .4))); lluvia(L, t, CLAC, p, 22, 1.3, 1.5, 1.3, 120 + i, O_, 1.4)
    u = z/.55; 0 < u < 1 and L.append(('OndaB', 0, Y*.03, ry(u), V(1, 1, 1)*(.3 + R*sale_(u)))); lu.append((Y*1.2, 'B', 3.4*nace(z/.45, .06, .8))); return sal(L, dict(sale=.20, pega=list(TORM) + [CLAC], fuerte=True, clac=CLAC), lu)

# ------------------------------------------------------------------------------ Guardia
def guardia_de_acero(t, C, bloquea=1.2, ve=2.0):
    """El aro dorado se planta delante de él y gira despacio. Cuando algo lo toca, saltan chispas."""
    L, lu = [], []; h = C.hacia(); F_ = cara_a(h); k = suave((t - .08)/.16)*(1 - suave((t - ve)/.25)); c = h*.95 + Y*1.10; b = nace((t - bloquea)/.30, .1, .8)
    if k > .01: L.append(('Escudo', 0, c, F_ @ rz(.8*t), V(1, 1, 1)*(.92*k*(1 + .12*b)))); L.append(('FlorO', 0, c, F_ @ rz(-.6*t), .34*k*(1 + .5*b))); L.append(('OndaO', 0, Y*.02, ry(t), V(1, 1, 1)*.95*k)); [L.append(('Chispita', i, c + F_ @ V(math.sin(g)*.95, math.cos(g)*.95, 0), rx(5*t + i), .9*k)) for i in range(6) for g in (2.4*t + TAU*i/6,)]; lu.append((c, 'O', (1.0 + 2.2*b)*k))
    golpe(L, t, bloquea, c + h*.05, 1, 'DestO', 1.5); chispas(L, t, bloquea, c + h*.1, 30, 3.0, .6, 1, e=1.3, hacia=h*1.2); u = (t - bloquea)/.35; 0 < u < 1 and L.append(('OndaO', 1, c, F_ @ rx(math.pi/2), V(1, 1, 1)*(.4 + 1.1*sale_(u)))); return sal(L, dict(sale=.05, pega=[bloquea]), lu)
def kiai(t, C):
    """El sol naciente se dibuja en el suelo y el grito sale en ondas rojas."""
    L, lu = [], []; ts, R = .20, 2.5; u = (t - ts)/.95; pe = []
    if 0 < u < 1: k = sale_(u*2.2)*(1 - suave((u - .62)/.38)); L.append(('Sol', 0, Y*.014, ry(.5*u), V(1, 1, 1)*R*max(.01, k)))
    for j in range(4): w = (t - ts - .10*j)/.52; 0 < w < 1 and L.append(('OndaK', j, Y*(.05 + .32*j), ry(w), V(1, 1.8, 1)*(.35 + R*sale_(w))*(1 - .12*j)))
    for i in range(12): g = TAU*i/12; w = (t - ts - .02*(i % 3))/.62; d = V(math.cos(g), 0, math.sin(g)); 0 < w < 1 and L.append((f'LlamaK{i % 3}', i, d*(.5 + 1.7*sale_(w)), ry(g), V(1.6, 1.5 + .5*(i % 2), 1.6)*nace(w, .15, .6)))
    chispas(L, t, ts, Y*.9, 30, 3.4, .8, 2, 'ChispitaK', 1.3); golpe(L, t, ts, Y*1.55 + C.hacia()*.55, 0, 'DestK', 1.0); w = (t - ts)/.5; 0 < w < 1 and L.append(('HazK', 0, O_, I3, V(1.1, 2.6, 1.1)*nace(w, .1, .7)))
    for i in C.cerca(R):
        tp = ts + .10*np.linalg.norm(C.bl[i])/R; pe.append(tp); golpe(L, t, tp, C.pecho(i), 3 + i, 'DestK', .75); k = suave((t - tp - .1)/.12)*(1 - suave((t - tp - 1.0)/.15))
        k > .01 and [L.append(('Chispita', 200 + i*5 + j, C.bl[i] + Y*(C.al[i] + .22) + V(math.cos(q), .08*math.sin(2*q), math.sin(q))*.34, ry(q), 1.8*k)) for j in range(4) for q in (5*t + TAU*j/4,)]
    lu.append((Y*1.0, 'K', 3.2*nace((t - ts)/.7, .08, .8))); return sal(L, dict(sale=ts, pega=pe or [ts], fuerte=True, aturde=(ts + .1, ts + 1.1)), lu)
def contragolpe(t, C):
    """Un chispazo donde desvió, y la estocada que lo atraviesa de lado a lado."""
    L, lu = [], []; x, h = C.pecho(), C.hacia(); F_ = cara_a(h); ts = .20; c = C.filo(.09) if C.filo else h*.6 + Y*1.3; golpe(L, t, .08, h*.75 + Y*1.35, 0, 'DestO', .9); chispas(L, t, .08, h*.75 + Y*1.35, 14, 2.4, .45, 1, hacia=-h*.4)
    u = (t - ts + .05)/.24; 0 < u < 1 and [L.append(('EstO', i, x + h*(.2 + 1.2*u) + F_ @ V(.10*(i - 1), .06*(i % 2), 0), F_, V(2.4 - abs(i - 1), 2.4 - abs(i - 1), 1.6)*nace(u, .15, .6))) for i in range(3)]
    golpe(L, t, ts, x, 1, 'DestO', 1.45); golpe(L, t, ts + .03, x + h*.5, 2, 'DestB', .9); chispas(L, t, ts, x, 30, 3.0, .7, 2, e=1.3, hacia=h*1.6); u = (t - ts)/.36; 0 < u < 1 and [L.append(('OndaO', j, x + h*(.15 + .45*j), F_ @ rx(math.pi/2), V(1, 1, 1)*(.15 + (.85 - .25*j)*sale_(u)))) for j in range(2)]
    w = t - ts - .32; 0 < w < .5 and L.append(('OndaO', 5, C.bl[0] + h*.7 + Y*.02, ry(w), V(1, 1, 1)*(.2 + 1.1*sale_(w/.5)))); lu.append((x, 'O', 2.6*nace((t - ts)/.35, .1, .7))); return sal(L, dict(sale=ts, pega=[ts], derriba=ts + .05), lu)
def postura_de_la_grulla(t, C, ve=3.2):
    """Aparece una grulla de papel y cubitos, da una vuelta alrededor suyo batiendo las alas y se va para arriba."""
    L, lu = [], []; k = suave((t - .10)/.25)*(1 - suave((t - ve)/.35)); k > .01 and L.extend([('HazB', 0, O_, I3, V(.72, 2.3, .72)*k), ('OndaB', 0, Y*.02, ry(.7*t), V(1, 1, 1)*.92*k), ('OndaB', 1, Y*.02, ry(-.7*t), V(1, 1, 1)*.70*k)])
    for i in range(10): u = (t*.55 + i/10) % 1.0; g = 2.4*i - .8*t; k > .01 and L.append(('EsquirlaB', i, V(math.cos(g), 0, math.sin(g))*.75 + Y*(.1 + 2.0*u), ry(g) @ rx(math.pi/2), .9*k*nace(u, .2, .4)))
    u = (t - .22)/2.6
    if 0 < u < 1:
        f = lambda u: V(math.sin(TAU*1.15*u + 2.4)*(1.60 + .5*max(0, u - .7)*3), .80 + 1.95*suave(u*1.25) + 2.6*max(0, u - .72)**1.4*3, math.cos(TAU*1.15*u + 2.4)*(1.60 + .5*max(0, u - .7)*3)); x = f(u); d = uni(f(u + .02) - x); G = lleva(Z, uni(V(d[0], 0, d[2]))) @ rx(-math.asin(max(-.7, min(.7, d[1])))*.6) @ rz(.25); e = 1.05*nace(u, .10, .16); al = .55*math.sin(TAU*t*2.3); L += [('GrullaC', 0, x, G, e), ('GrullaA', 0, x + G @ V(.10, .06, .02)*e, G @ rz(al), e), ('GrullaA2', 1, x + G @ V(-.10, .06, .02)*e, G @ rz(-al), e)]; [L.append(('EstB', 5 + s, x + G @ V(.80*s, .1, -.2)*e, G, V(.35, .35, .8)*e)) for s in (1, -1)]
    lu.append((Y*1.2, 'B', 1.3*k)); return sal(L, dict(sale=.05, pega=[]), lu)
def voluntad_inquebrantable(t, C, ve=4.2):
    """Clava la katana y del suelo sube un fuego dorado con el borde rojo que no lo suelta."""
    L, lu = [], []; ts = .20; k = suave((t - ts)/.35)*(1 - suave((t - ve)/.4)); golpe(L, t, ts, C.hacia()*.62 + Y*.06, 0, 'DestO', 1.0); q = campana(t, .60, .18)
    if k > .01:
        L += [('HazO', 0, O_, I3, V(.80, 2.6 + .5*q, .80)*k), ('SolO', 0, Y*.012, ry(-.25*t), V(1, 1, 1)*1.25*k*(1 + .15*q))]
        for i in range(12): u = (t*1.25 + i*.31) % 1.0; g = TAU*i/12 + .2*t; L.append((f'Llama{i % 3}', i, V(math.cos(g), 0, math.sin(g))*(.78 - .12*u) + Y*.5*u, ry(g), V(1.2, 1.0 + .6*(i % 2) + .8*q, 1.2)*k*nace(u, .25, .5)))
        for i in range(10): u = (t*1.05 + i*.41) % 1.0; g = TAU*(i + .5)/10 - .2*t; L.append((f'LlamaK{i % 3}', i, V(math.cos(g), 0, math.sin(g))*1.0 + Y*.2*u, ry(g), V(1.3, .9 + .5*q, 1.3)*k*nace(u, .25, .5)))
        for i in range(14): u = (t*.7 + i/14) % 1.0; g = 2.4*i + t; L.append(('Chispita' if i % 3 else 'ChispitaK', i, V(math.cos(g), 0, math.sin(g))*(.55 + .3*math.sin(i)) + Y*(.1 + 2.7*u), rx(4*t + i), 1.1*k*nace(u, .15, .4)))
    u = (t - .52)/.6; 0 < u < 1 and [L.append((n, 7, Y*.03, ry(u), V(1, 1.4, 1)*(.4 + r*sale_(u)))) for n, r in (('OndaO', 2.0), ('OndaK', 1.5))]; lu.append((Y*1.1, 'O', (1.3 + 1.6*q)*k)); return sal(L, dict(sale=ts, pega=[], fuerte=True), lu)

# ------------------------------------------------------------------------------ Ki
def paso_fugaz(t, C, D=4.0):
    """Ya no está: queda su silueta de oro, que se deshace en chispas, y un camino de pétalos hasta donde apareció."""
    L, lu = [], []; ts = .06; h = C.hacia(); F_ = cara_a(h); k = suave((t - ts)/.03)*(1 - suave((t - .42)/.35))
    k > .01 and L.append(('Silueta', 0, O_, F_, V(1, 1, 1)*(.55 + .45*k) if t > .42 else 1.0)); chispas(L, t, .45, Y*1.0, 26, 1.6, .8, 1, e=1.2)
    u = (t - ts)/.20
    if 0 < u < 1.4: z = D*min(1, u); q = nace(u/1.4, .1, .5); [L.append((n, i, h*z + Y*y + F_ @ X*x, F_, V(2.6, 2.6, 2.4*min(1, u*1.6) + .1)*q)) for i, (n, x, y) in enumerate((('EstR', -.22, .7), ('EstO', .20, 1.0), ('EstR', .05, 1.45), ('EstB', 0, .35)))]
    for j in range(7): lluvia(L, t, ts + .20*(j + .5)/7, h*D*(j + .5)/7 + Y*.95, 8, .55, 1.4, 1.15, 200 + j, h*.7, .7, .8)
    u = (t - .24)/.4; 0 < u < 1 and L.append(('OndaO', 0, h*D + Y*.02, ry(u), V(1, 1, 1)*(.3 + 1.0*sale_(u)))); lu.append((Y, 'O', 1.8*k)); return sal(L, dict(sale=ts, pega=[], aparece=(ts, h*D, 0)), lu)
def onda_de_filo(t, C):
    """Una hoja de oro parada, del alto de él, que corre rasando el suelo."""
    L, lu = [], []; ts, D, T = .45, 6.0, .48; h = C.hacia(); F_ = cara_a(h); u = (t - ts)/T; pe = []; q = suave((t - .10)/.15)*(1 - suave((t - .40)/.06)); f = C.filo(t) if q > .01 else O_
    if q > .01: L.append(('DestO', 9, f, rz(6*t), .34*q*(1 + .3*math.sin(30*t)))); [L.append(('Chispita', i, f + V(math.cos(g), .5*math.sin(3*g), math.sin(g))*(.75*(1 - v)), rx(8*t), 1.1*q*nace(v, .2, .3))) for i in range(10) for g in (2.4*i + 3*t,) for v in ((t*2.2 + i/10) % 1.0,)]; lu.append((f, 'O', 1.4*q))
    corte(L, t, ts - .05, h*.4 + Y*1.1, F_ @ ry(-math.pi/2) @ rz(-1.1), 1.2, 'LunaO', 9, .30)
    if 0 < u < 1.12:
        x = h*(.7 + D*u) + Y*.95; k = nace(u/1.12, .08, .22); [L.append(('LunaO', i, x - h*(.75 + .20*i), F_ @ ry(-math.pi/2) @ rz(-math.pi/2), V(1.15 - .16*i, 1.05 - .16*i, 1.8)*k)) for i in range(3)]; [L.append(('EstO', i, x + Y*(.75*(i - 1)) - h*.25, F_, V(1.9, 1.9, 1.7)*k*min(1, u*3))) for i in range(3)]; lu.append((x, 'O', 2.4*k))
        for i in range(8): g = azar('of', i, int(t*30)); L.append(('Terron', i, V(x[0], .05, x[2]) - h*.35*g.random() + F_ @ X*(.3*g.uniform(-1, 1)) + Y*.35*g.random(), ry(i + 9*t), 1.3*k))
    for j in range(7): lluvia(L, t, ts + T*(j + .5)/7, h*(.8 + D*(j + .5)/7) + Y*.9, 6, .45, 1.4, 1.05, 230 + j, h*.4, .8, .8)
    for i in range(len(C.bl)):
        z = float(C.bl[i] @ h)
        if 0 < z < D + .5 and np.linalg.norm(C.bl[i] - h*z) < .9: tp = ts + T*min(1, z/D); pe.append(tp); golpe(L, t, tp, C.pecho(i), i, 'DestO', 1.05); chispas(L, t, tp, C.pecho(i), 12, 2.4, .5, 10 + i, hacia=h)
    return sal(L, dict(sale=ts, pega=pe or [ts + .2]), lu)
def filo_de_viento(t, C):
    """Una media luna de viento que gira sobre sí misma, con los pétalos atrapados adentro."""
    L, lu = [], []; ts, v = .20, 15.0; h = C.hacia(); F_ = cara_a(h); x1 = C.pecho(); x0 = h*.8 + Y*1.15; d = np.linalg.norm(x1 - x0); T = max(.12, d/v); u = (t - ts)/T; tp = ts + T; corte(L, t, ts - .04, h*.35 + Y*1.15, F_ @ rx(math.pi/2) @ rz(-.4), 1.25, 'LunaB', 9, .26)
    if 0 < u < 1:
        x = x0 + (x1 - x0)*u; k = suave(u*6); [L.append(('LunaB', i, x - h*.12*i, F_ @ rx(math.pi/2 - .25) @ rz(.35*(i - 1)), V(.88 - .14*i, .88 - .14*i, 1.6)*k)) for i in range(3)]; [L.append(('EstB', i, x + F_ @ V(math.cos(a), math.sin(a), 0)*.42, F_, V(1.3, 1.3, 1.1)*k)) for i in range(3) for a in (14*t + TAU*i/3,)]
        for i in range(8): a = 12*t + TAU*i/8; L.append((f'Petalo{i % 3}', 400 + i, x - h*(.15 + .09*i) + F_ @ V(math.cos(a), math.sin(a), 0)*(.26 + .03*i), rx(9*t + i) @ ry(i), 1.1*k))
        lu.append((x, 'B', 1.5*k))
    golpe(L, t, tp, x1, 0, 'DestB', 1.0); esquirlas(L, t, tp, x1, 10, 1.1, 1, 'EsquirlaB'); lluvia(L, t, tp, x1, 16, .95, 1.2, 1.15, 5, h*.5); w = (t - tp)/.4; 0 < w < 1 and L.append(('OndaB', 0, x1, F_ @ rx(math.pi/2), V(1, 1, 1)*(.2 + .95*sale_(w)))); return sal(L, dict(sale=ts, pega=[tp]), lu)
MILF = tuple(round(.20 + .25*i, 2) for i in range(5))
def mil_filos(t, C, c=None):
    """Las líneas blancas cruzan el lugar una tras otra; se quedan un instante en el aire y después se cierran de golpe."""
    L, lu = [], []; R = 2.5; c = C.bl[0]*V(1, 0, 1) if c is None else c; k = suave((t - .10)/.15)*(1 - suave((t - 1.55)/.25)); k > .01 and L.append(('OndaB', 0, c + Y*.02, ry(.6*t), V(1, 1, 1)*R*k)); ce = C.cerca(R, c)
    for j, tp in enumerate(MILF):
        for n in range(5 + (j == 4)*5):
            q = azar('mf', j, n); a = q.uniform(0, math.pi); of = q.uniform(-.75, .75)*R*.7; w = (t - tp + .05 + .012*n)/(.40 if j < 4 else .55); d = V(math.cos(a), 0, math.sin(a)); s = V(-d[2], 0, d[0]); y = q.uniform(.35, 1.7)
            if 0 < w < 1: L.append(('Raya' if n % 3 else 'RayaR', j*12 + n, c + s*of + Y*y, ry(-a) @ rz(q.uniform(-.38, .38)), V(math.sqrt(max(.1, R*R - of*of))*1.12*sale_(w*5), 1.5*(1 - suave((w - .35)/.65)), 1.5)))
        for i in ce: golpe(L, t, tp, C.pecho(i), j*5 + i, 'DestB', .75 + .4*(j == 4)); esquirlas(L, t, tp, C.pecho(i), 4, .9, 80 + j*5 + i, 'EsquirlaB'); lluvia(L, t, tp, C.pecho(i), 4, .6, .9, 1.0, 300 + j*5 + i)
        u = (t - tp)/.22; 0 < u < 1 and lu.append((c + Y*1.1, 'B', (1.6 + 1.6*(j == 4))*nace(u, .12, .7)))
    u = (t - MILF[-1])/.5; 0 < u < 1 and L.append(('OndaB', 1, c + Y*.03, ry(u), V(1, 1, 1)*(.4 + R*1.05*sale_(u)))); return sal(L, dict(sale=.20, pega=list(MILF), centro=c), lu)
def duelo_de_honor(t, C, ve=5.0):
    """El sol rojo se enciende debajo del elegido y el estandarte cae del cielo y se clava a su lado."""
    L, lu = [], []; ts, tc = .20, .78; c = C.bl[0]; h = C.hacia(); F_ = cara_a(-h); k = suave((t - ts)/.30)*(1 - suave((t - ve)/.4)); p = c + F_ @ V(1.05, 0, -.30)
    if k > .01: L += [('Sol', 0, c + Y*.014, ry(.30*t), V(1, 1, 1)*1.25*k*(1 + .04*math.sin(4*t))), ('OndaB', 0, c + Y*.03, ry(-.5*t), V(1, 1, 1)*1.32*k), ('HazK', 0, c, I3, V(1.0, 1.9, 1.0)*k*.9)]; [L.append(('ChispitaK', i, c + V(math.cos(g), 0, math.sin(g))*1.1 + Y*(.1 + 1.6*u), rx(4*t + i), 1.1*k*nace(u, .2, .4))) for i in range(12) for u in ((t*.6 + i/12) % 1.0,) for g in (2.4*i + .5*t,)]; lu.append((c + Y*.5, 'K', 1.5*k))
    w = (t - tc + .16)/.16
    if w > 0 and k > .01: b = max(0, t - tc); L.append(('Estandarte', 0, p + Y*(5.0*(1 - min(1, w))**1.0), F_ @ rz(.10*math.sin(26*b)*math.exp(-5*b)) @ ry(.10*math.sin(2.6*t)), 1.0*min(1, k*1.2)))
    golpe(L, t, tc, p + Y*.1, 1, 'DestK', .9); chispas(L, t, tc, p, 16, 2.2, .6, 3, 'ChispitaK', 1.1); u = (t - tc)/.5; 0 < u < 1 and (L.append(('OndaK', 1, p + Y*.02, ry(u), V(1, 1, 1)*(.2 + 1.5*sale_(u)))), [L.append(('Terron', i, p + V(math.cos(1.05*i), 0, math.sin(1.05*i))*(.15 + .6*u) + Y*(1.2*u - 1.6*u*u + .05), ry(i), 1.5*nace(u, .05, .5))) for i in range(6)])
    u = (t - ts)/.5; 0 < u < 1 and L.append(('OndaK', 0, c + Y*.03, ry(u), V(1, 1, 1)*(.3 + 1.6*sale_(u)))); return sal(L, dict(sale=ts, pega=[], marca=(ts, ve)), lu)
TODOS = dict(Tajo_del_cerezo=(tajo_del_cerezo, 1.8), Corte_en_cruz=(corte_en_cruz, 1.8), Corte_ascendente=(corte_ascendente, 2.0), Hoja_de_luna=(hoja_de_luna, 2.4), Tormenta_de_cerezos=(tormenta_de_cerezos, 5.0), Guardia_de_acero=(guardia_de_acero, 2.4), Kiai=(kiai, 1.6), Contragolpe=(contragolpe, 1.2), Postura_de_la_grulla=(postura_de_la_grulla, 3.7), Voluntad_inquebrantable=(voluntad_inquebrantable, 4.7), Paso_fugaz=(paso_fugaz, 1.8), Onda_de_filo=(onda_de_filo, 2.4), Filo_de_viento=(filo_de_viento, 1.8), Mil_filos=(mil_filos, 2.2), Duelo_de_honor=(duelo_de_honor, 5.5))
if __name__ == '__main__':
    m = mallas(); print({n: sum(len(c[0]) - 2 for c in q['caras']) for n, q in m.piezas.items()})
    for n, (f, T) in TODOS.items(): C = De(blancos=((0, 1.8, 1.2), (1.2, 2.2, 1.0), (-1.2, 2.0, 1.0))); mx = max(len(f(T*i/60, C)[0]) for i in range(61)); print(n, 'hasta', mx, 'piezas a la vez')
