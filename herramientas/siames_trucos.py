"""Las quince habilidades del Siamés monje y sus golpes de siempre: las piezas y cómo se mueven. Lo usan el juego (efectos.glb) y la película.

    python3 herramientas/siames_trucos.py            # cuenta las piezas

La forma es la de monje_trucos.py: cada habilidad es f(t, C) -> (lista de (malla, número, lugar, giro, escala), datos). Medidas en bloques, el gato en el origen mirando hacia +Z.
Lo suyo sale de lo que lleva puesto: los puños de elefante, la naga de oro del templo, las flores del collar, el cuenco que canta y las manos doradas de la estatua.
"""
import monje_trucos as MT
from monje_trucos import *
SILM = AQUI + '/siames_siluetas.npz'
def materiales(m):
    NT.materiales(m); MT.materiales(m); f = lambda n, c, e, k=.04: m.material(n, (k, k, k), emis=c, fuerza=e, rug=.5)
    f('Nar', (1.0, .56, .08), 1.05); f('NarC', (1.0, .84, .38), 1.25); f('Chi', (.10, .36, 1.0), 1.0); f('ChiC', (.42, .74, 1.0), 1.25); f('Air', (.80, .88, .92), 1.0); f('AirC', (1.0, .97, .88), 1.35)
    m.material('PunoL', (.66, .66, .66), emis=(.30, .15, .02), fuerza=1.0, rug=.45); m.material('ZarpaL', (.66, .66, .66), emis=(.22, .12, .02), fuerza=1.0, rug=.45); m.material('Escama', (.66, .66, .66), emis=(.09, .06, .03), fuerza=1.0, rug=.35); m.material('LotoL', (.64, .64, .64), emis=(.16, .07, .10), fuerza=1.0, rug=.4); m.material('AireL', (.60, .60, .60), emis=(.09, .12, .13), fuerza=1.0, rug=.6); m.material('Copia', (.56, .56, .50), emis=(.17, .11, .03), fuerza=1.0, rug=.9)
    for n, c, e in (('HazN', (1.0, .62, .16), .18), ('HazC', (.24, .48, 1.0), .18), ('CintaN', (1.0, .62, .14), .42), ('CintaC', (.26, .52, 1.0), .46), ('CintaB', (.86, .90, 1.0), .17), ('Domo', (.22, .46, 1.0), .15)): m.material(n, (0, 0, 0), emis=c, fuerza=e, alfa=0.0)
ORO, AZU, AIR = (rgb('#b8720c'), rgb('#ffd96a')), (rgb('#123a9c'), rgb('#5cb0ff')), (rgb('#5f8296'), rgb('#eef8ff'))
def elefante(m, col, mat, ojo, joya):
    """La cabeza de elefante de sus puños, de luz: mira a +Z con la trompa levantada. Mide un bloque de ancho."""
    c = lz(*col, .42); bola(m, V(0, .02, -.02), (.215, .225, .235), c, mat, n=12, jit=.004); bola(m, V(0, .12, .06), (.150, .130, .150), c, mat, n=10, jit=.004)
    L = [V(0, -.04, .17), V(0, -.14, .30), V(0, -.17, .43), V(0, -.09, .55), V(0, .06, .60), V(0, .19, .56)]; m.tubo(L, [.105, .088, .072, .060, .050, .042], c, mat, n=9, jit=.004)
    for sg in (1, -1):
        P = lambda u, k: V(sg*(.17 + .36*u), .05 + (.30*(1 - .35*u))*k + .05*math.sin(3*u), -.03 - .16*u*u + .05*math.cos(3*k)*u); K, N = 4, 6
        for a in range(K):
            for b in range(N):
                y0, y1 = -1 + 2*b/N, -1 + 2*(b + 1)/N; an = lambda u: math.sin(math.pi*(.25 + .60*u)); q = np.array([P(a/K, y0*an(a/K)), P((a + 1)/K, y0*an((a + 1)/K)), P((a + 1)/K, y1*an((a + 1)/K)), P(a/K, y1*an(a/K))]); n = m._normal(q); l = np.linalg.norm(n)
                if l < 1e-9: continue
                n = n/l; n = n if n[2] > 0 else -n; q = q if m._normal(q) @ n > 0 else q[::-1]; m.cara(q, n, c(0, 0, V(0, 0, 0), V(0, .7 - .5*a/K, 0)) if a < K - 1 else mz(col[1], B, .4), mat); m.cara(q[::-1], -n, mz(col[0], col[1], .35), mat)
        m.tubo([V(sg*.105, -.08, .19), V(sg*.150, -.17, .33), V(sg*.155, -.15, .47), V(sg*.13, -.06, .56)], [.036, .032, .022, .004], B, 'AirC', n=6, jit=0); m.gema(V(sg*.150, .085, .165), uni(V(sg*.8, .2, .6)), .030, .025, B, ojo, n=7)
    m.gema(V(0, .185, .185), uni(V(0, .5, 1)), .058, .040, B, joya, n=8); [m.gema(V(x, y, z), uni(V(x*2, .6, 1)), .026, .02, B, joya, n=6) for x, y, z in ((.09, .20, .15), (-.09, .20, .15))]
def naga(m):
    """La naga del templo: cabeza de serpiente con penacho de llama, tramos de escama azul y oro con aleta y la cola que se enrosca. Todo mira a +Z."""
    o = lambda a, b: lz(rgb(a), rgb(b), .45); az, pa, cr = o('#0c2478', '#2c78e8'), o('#d08a1c', '#ffe89a'), o('#c8780e', '#ffdc6a'); s = lambda z, x, y, c: ovalo(V(0, c, z), X, Y, x, y, n=10, p=2.4, fase=.5)
    m.pieza('NaCab', O_); m.loft([s(-.36, .20, .20, 0), s(-.16, .270, .225, .03), s(.06, .260, .185, .05), s(.26, .200, .130, .04), s(.44, .150, .095, .035), s(.54, .080, .060, .03)], lambda u, k, c, n: pa(u, k, c, n) if n[1] < -.4 else az(u, k, c, n), 'Escama', jit=.02)
    m.loft([ovalo(V(0, y, z), X, Y, a, b, n=8, p=2.4, fase=.5) for z, a, b, y in ((-.12, .16, .05, -.18), (.12, .145, .048, -.215), (.34, .110, .042, -.235), (.44, .05, .028, -.23))], pa, 'Escama', jit=.02); m.gema(V(0, -.075, .28), Z, .070, .09, B, 'NarC', n=8)
    F_ = ((0, .62, .100), (.24, .50, .080), (-.24, .50, .080), (.46, .36, .062), (-.46, .36, .062))
    for a, L, w in F_: d = uni(V(math.sin(a)*1.2, 1, -.55)); m.mechon(V(math.sin(a)*.16, .17, -.06 - .06*abs(a)), d, L, w, .040, rgb('#d9860f'), rgb('#fff0a8'), arriba=Z, dobla=V(0, 0, -.16), mat='Escama', quilla=.6, perfil=((0, .7), (.35, 1), (.7, .55), (1, 0)), jit=0, jit_p=0)          # el penacho, como las llamas de su corona
    m.gema(V(0, .215, .10), uni(V(0, 1, .5)), .062, .045, B, 'ChiC', n=8)
    for sg in (1, -1):
        m.gema(V(sg*.175, .135, .155), uni(V(sg*.8, .35, .55)), .058, .040, B, 'NarC', n=8); m.mechon(V(sg*.13, .17, .26), uni(V(sg*.6, .8, -.9)), .30, .040, .034, rgb('#d9860f'), rgb('#fff0a8'), arriba=Y, mat='Escama', quilla=.6, perfil=((0, .8), (.4, 1), (1, 0)), jit=0, jit_p=0)
        for i in range(4): a = .5 + .42*i; m.mechon(V(sg*.20, .06 - .09*i, -.16), uni(V(sg*1.2, .9 - .75*i, -.35)), .46 - .05*i, .105, .030, rgb('#0c2478'), rgb('#5ca8ff'), arriba=Z, mat='Escama', quilla=.5, perfil=((0, .6), (.35, 1), (.75, .6), (1, 0)), jit=0, jit_p=0)                                   # la capucha
        for i in range(3): m.mechon(V(sg*(.060 + .016*i), -.050, .47 - .13*i), -Y, .12 if i == 0 else .07, .020, .018, B, B, arriba=Z, mat='AirC', quilla=.7, perfil=((0, 1), (1, 0)), jit=0, jit_p=0)
    m.pieza('NaTr', O_)
    for i in range(3):
        z = .18 - .17*i; m.loft([ovalo(V(0, 0, z + dz), X, Y, r, r, n=10, p=2.2, fase=.5) for dz, r in ((.100, .200), (.0, .238), (-.085, .208))], lambda u, k, c, n, i=i: pa(u, k, c, n) if n[1] < -.55 or i == 1 else az(u, k, c, n), 'Escama', (False, False), jit=.03)
        m.mechon(V(0, .20, z + .03), uni(V(0, 1, -.55)), .27, .055, .060, rgb('#d9860f'), rgb('#fff0a8'), arriba=X, mat='Escama', quilla=.6, perfil=((0, .8), (.35, 1), (1, 0)), jit=0, jit_p=0)
    m.pieza('NaCola', O_); m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=9, p=2.2, fase=.5) for z, r in ((.20, .20), (0, .13), (-.24, .055))], az, 'Escama', jit=.02)
    for i in range(7): g = TAU*i/7; m.mechon(V(0, 0, -.14), uni(V(.40*math.cos(g), .40*math.sin(g), -1)), .56 if i % 2 else .40, .070, .040, rgb('#d9860f'), rgb('#fff0a8'), arriba=Y, mat='Escama', quilla=.6, perfil=((0, .5), (.35, 1), (1, 0)), jit=0, jit_p=0)
def flor_(m, c0, c1, ce, n_=9, k=.105):
    """Una flor del collar: pétalos en dos vueltas."""
    for v, (r, fa, h) in enumerate(((1.0, 0, 0), (.62, .5, .022))):
        for i in range(n_): t = TAU*(i + fa)/n_; d = V(math.cos(t), 0, math.sin(t)); s = V(-d[2], 0, d[0]); q = np.array([Y*h, d*k*r*.6 + s*k*r*.30 + Y*(h + .012), d*k*r + Y*(h + .004), d*k*r*.6 - s*k*r*.30 + Y*(h + .012)]); n = m._normal(q); n = uni(n if n[1] > 0 else -n); q = q if m._normal(q) @ n > 0 else q[::-1]; co = mz(c0, c1, .3 + .5*v + .2*(i % 2)); m.cara(q, n, co, 'Hoj'); m.cara(q[::-1], -n, mz(c0, co, .5), 'Hoj')
    m.gema(Y*.028, Y, k*.22, .014, ce, 'Hoj', n=6)
def manos_halo(m, n_=11):
    """El abanico de manos doradas que se abre detrás de la estatua. Radio 1, de cara a +Z."""
    for v, (r, e, fa, n) in enumerate(((1.0, .25, 0, n_), (.70, .20, .5, n_ - 1))):
        for i in range(n):
            a = math.radians(-112 + 224*(i + fa)/(n_ - 1)); d = V(math.sin(a), math.cos(a), 0); m.tubo([d*.18 - Z*(.02*v), d*(r - .16) - Z*(.02*v)], [.030, .024], lz(*ORO, .42), 'ZarpaL', n=5, jit=0); R = rz(-a); c = d*r - Z*(.02*v)
            bola(m, c, (.34*e, .32*e, .13*e), lz(*ORO, .42), 'ZarpaL', n=8, jit=0); m.gema(c + Z*.13*e, Z, .13*e, .02, B, 'ChiC', n=6)
            for x, y, q in ((-.33, .16, .11), (-.12, .32, .12), (.12, .32, .12), (.33, .16, .11)): bola(m, c + R @ V(x, y, 0)*e, (q*e, q*1.25*e, .10*e), lz(*ORO, .42), 'ZarpaL', n=6, jit=0)
    aro(m, V(0, 0, -.03), Z, .20, .020, B, 'NarC', n=24, n2=4)
def ola(m):
    """La ráfaga en que se para para surfear: una lengua de aire que se levanta atrás en rulo. Largo 1,6, mira a +Z."""
    for j, (x, k) in enumerate(((-.26, .8), (0, 1.0), (.26, .8))):
        L = [V(x*(1 - .3*u), .03 + .05*math.sin(6*u), .85 - 1.35*u) for u in np.linspace(0, 1, 7)] + [V(x*.7, .06 + .30*k*math.sin(g) + .04, -.50 - .30*k*(1 - math.cos(g))*.5 - .12*math.sin(g)) for g in np.linspace(.5, 3.4, 7)]; m.tubo(L, [.012 + .050*math.sin(math.pi*min(1, (i + .3)/len(L)))**.8 for i in range(len(L))], lz(*AIR, .45), 'AireL', n=6, jit=0, aplana=.45)
    m.tubo([V(0, .05, .95), V(0, .035, .2), V(0, .05, -.45)], [.006, .020, .004], B, 'AirC', n=4, jit=0)
def mallas():
    m = Modelo('TrucosSiames', 9); materiales(m); p = lambda n: m.pieza(n, O_)
    p('Puno'); elefante(m, ORO, 'PunoL', 'ChiC', 'ChiC'); p('ElefB'); elefante(m, AIR, 'AireL', 'AirC', 'AirC'); p('ZarpaC'); zarpa(m, ORO, 'ZarpaL', 'ChiC', False); p('ZarpaB'); zarpa(m, AIR, 'AireL', 'AirC', False); naga(m); p('Manos'); manos_halo(m); p('Ola'); ola(m)
    for n, a, b in (('LunaO', 'NarC', 'CintaN'), ('LunaB', 'AirC', 'CintaB'), ('LunaC', 'ChiC', 'CintaC'), ('LunaV', 'VioC', 'CintaV'), ('LunaG', 'OroC', 'CintaO')): p(n); medialuna(m, a, b)
    for n, a, b in (('OndaO', 'Nar', 'NarC'), ('OndaB', 'Air', 'AirC'), ('OndaC', 'Chi', 'ChiC')): p(n); onda(m, 1.0, .030, a, b)
    for n, L in (('DestO', ('Nar', 'NarC', 'AirC')), ('DestB', ('Air', 'AirC', 'AirC')), ('DestC', ('Chi', 'ChiC', 'NarC')), ('DestV', ('Vio', 'VioC', 'Blanco')), ('DestG', ('OroL', 'OroC', 'Blanco'))): p(n); destello(m, L, 20, 3, (.45, .9), .032)
    p('EstO'); cinta(m, 1.2, .075, 'CintaN'); p('EstB'); cinta(m, 1.4, .055, 'CintaB'); p('EstC'); cinta(m, 1.2, .060, 'CintaC')
    for i, (w, g, s_) in enumerate(((.070, 2.6, .10), (.045, 3.6, -.06), (.100, 1.9, .05))): p(f'Hebra{i}'); arco_(m, 1.0, w, 0, g, s_, 'CintaB', 18, 'AirC')
    p('Hoja0'); flor_(m, rgb('#e8620f'), rgb('#ffc24d'), rgb('#a8480a')); p('Hoja1'); flor_(m, rgb('#fff0c8'), rgb('#ffffff'), rgb('#ffc24d'), 5, .085); p('Hoja2'); flor_(m, rgb('#f07aa8'), rgb('#ffe6f0'), rgb('#ffd060'), 6, .100)
    p('ChispaO'); m.gema(O_, Z, .030, .11, B, 'NarC', n=4); p('ChispaB'); m.gema(O_, Z, .026, .10, B, 'AirC', n=4); p('ChispaC'); m.gema(O_, Z, .028, .10, B, 'ChiC', n=4); p('Perla'); bola(m, O_, .060, B, 'ChiC', n=7, jit=0); p('PerlaO'); bola(m, O_, .060, B, 'NarC', n=7, jit=0)
    p('Terron'); [m.gema(V(math.cos(t)*.10, .02, math.sin(t)*.10), uni(V(math.cos(t), 1.2, math.sin(t))), .035, .05, rgb('#8a7a64'), 'Hoj', n=5) for t in (TAU*i/6 for i in range(6))]
    humo_(m, 'Polvo', rgb('#a89a84'), rgb('#efe6d4'), 'HumoG', 6); humo_(m, 'Nube', rgb('#c4d4d8'), rgb('#ffffff'), 'HumoG', 9); p('Loto'); loto_s(m)
    p('Petalo'); hoja_(m, rgb('#f07aa8'), rgb('#fff0f6'), [(0, -.50), (.26, -.20), (.30, .16), (0, .60), (-.30, .16), (-.26, -.20)], .22)
    p('Cruz'); [m.gema(V(x, y, 0), Z, .050, .035, B, 'ChiC', n=4) for x, y in ((0, 0), (.075, 0), (-.075, 0), (0, .075), (0, -.075))]
    p('PisoC'); aro(m, V(0, .014, 0), Y, .985, .012, B, 'Nar', n=56, n2=4); aro(m, V(0, .014, 0), Y, .80, .006, B, 'ChiC', n=48, n2=4)
    for i in range(16):                                                                                                  # la rueda del templo: dieciséis pétalos entre los dos aros
        t = TAU*i/16; c = V(math.cos(t), 0, math.sin(t)); s = V(-c[2], 0, c[0]); m.tubo([c*.80 + Y*.014 - s*.10, c*.90 + Y*.014 - s*.055, c*.965 + Y*.014, c*.90 + Y*.014 + s*.055, c*.80 + Y*.014 + s*.10], [.006]*5, B, 'NarC', n=4, jit=0); i % 2 or m.gema(c*.87 + Y*.016, Y, .022, .008, B, 'ChiC', n=6)
    for i in range(8): t = TAU*i/8; m.tubo([V(math.cos(t), 0, math.sin(t))*.22 + Y*.014, V(math.cos(t), 0, math.sin(t))*.80 + Y*.014], [.006]*2, B, 'Chi', n=4, jit=0)
    aro(m, V(0, .014, 0), Y, .22, .007, B, 'NarC', n=24, n2=4); p('Huella')
    for x, z, a, b in ((0, -.10, .225, .165), (-.13, -.19, .11, .09), (.13, -.19, .11, .09), (-.33, .14, .085, .115), (-.125, .29, .090, .120), (.125, .29, .090, .120), (.33, .14, .085, .115)): m.loft([np.array([V(x + math.cos(t)*a*k, y, z + math.sin(t)*b*k) for t in (TAU*i/14 for i in range(14))]) for y, k in ((.010, 1), (.022, .86))], B, 'NarC', (False, True), jit=0, jit_p=0)
    p('HazC'); haz(m, 'HazC'); p('HazN'); haz(m, 'HazN'); p('Domo'); K, N_ = 9, 26; Q = lambda i, j: V(math.sin(math.pi/2*i/K)*math.cos(TAU*j/N_), math.cos(math.pi/2*i/K), math.sin(math.pi/2*i/K)*math.sin(TAU*j/N_))
    for i in range(K):
        for j in range(N_): q = np.array([Q(i, j), Q(i, j + 1), Q(i + 1, j + 1), Q(i + 1, j)]); n = uni(q.mean(0)); q = q[1:] if i == 0 else q; (i + j) % 2 == 0 or i > K - 3 or m.cara(q if m._normal(q) @ n > 0 else q[::-1], n, B, 'Domo')
    z = np.load(SILM)
    for n in ('A', 'B'):
        p('Copia' + n)
        for q in z['T' + n]:
            w = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(w); l > 1e-9 and m.cara(q.astype(float), w/l, mz(rgb('#8a6420'), rgb('#fffbe4'), min(1, max(0, .30 + .55*w[1]/l + .25*abs(w[0]/l)))), 'Copia')
    for n in list(m.piezas):
        if not m.piezas[n]['caras']: raise SystemExit('malla vacía: ' + n)
    return m
def loto_s(m):
    """El loto sagrado, rosado con las puntas claras y el centro de oro. Radio 1."""
    for N_, r, h, L, w, fa in ((10, .28, .05, .74, .190, 0), (9, .20, .13, .58, .170, .5), (7, .10, .22, .40, .140, .25)):
        for i in range(N_):
            g = TAU*(i + fa)/N_; d = V(math.sin(g), 0, math.cos(g)); s = V(d[2], 0, -d[0]); f = lambda u, x: d*(r + L*u) + s*w*x*math.sin(math.pi*min(1, .16 + .84*u))**.8*(1 - .15*u) + Y*(h + .42*u*u + .07*x*x); se = [np.array([f(u, x) for x in (-1, -.4, .4, 1)]) for u in (0, .35, .75, 1.0)]
            for a, b, u in zip(se[:-1], se[1:], (.1, .5, .95)):
                for j in range(3): q = np.array([a[j], a[j + 1], b[j + 1], b[j]]); n = m._normal(q); l = np.linalg.norm(n); n = n/max(l, 1e-9); n = n if n[1] > 0 else -n; q = q if m._normal(q) @ n > 0 else q[::-1]; l > 1e-9 and (m.cara(q, n, mz(rgb('#e85a98'), rgb('#fff4f8'), u), 'LotoL'), m.cara(q[::-1], -n, mz(rgb('#c43e80'), rgb('#ffc4dc'), u), 'LotoL'))
    bola(m, V(0, .20, 0), (.14, .09, .14), B, 'NarC', n=9, jit=0); [m.gema(V(math.cos(t)*.10, .285, math.sin(t)*.10), Y, .022, .014, B, 'ChiC', n=5) for t in (TAU*i/6 for i in range(6))]

# ------------------------------------------------------------------------------ los golpes de siempre
def tiro(t, C, e=1.0, k=0, clip='Ataque1', c='O'):
    """Cada golpe con su huella: el codo corta, el directo abre un aro, la rodilla empuja para arriba y el remate cae con el elefante."""
    L, lu = [], []; x, h = C.pecho(), C.hacia(); F_ = cara_a(h); c2 = c if c in 'OBC' else 'O'
    if clip == 'Ataque2': [L.append(('EstO' if c2 == 'O' else 'Est' + c2, j, x + F_ @ V(.18*(j - 1), -.35 + .75*sale_(u), -.1), lleva(Z, Y), V(2.2, 2.2, .6)*nace(u, .12, .5))) for j in range(3) for u in ((t - .135)/.24,) if 0 < u < 1]; corte(L, t, .465, x - h*.22, F_ @ rz(1.5) @ rx(.3), .62, 'Luna' + c, 0)
    elif clip == 'Ataque3':
        anillo(L, t, .145, x, h, .12, .60, 'Onda' + c2, .24, 0, .5); u = (t - .36)/.30
        if 0 < u < 1: v = min(1, u/.45); L.append(('Puno', 0, x + Y*(1.15*(1 - v*v)) - h*.15, F_ @ rx(1.0*(1 - v) + .35), 1.25*suave(u/.12)*(1 - suave((u - .72)/.28))))
        suelo(L, t, .50, C.bl[0], .2, 1.05, 'OndaO', .42, 3); suelo(L, t, .54, C.bl[0], .2, .75, 'OndaO', .40, 4); chispas(L, t, .50, x, 12, 1.1, 1); terrones(L, t, .50, C.bl[0], 7, 1.6, 7, 2.2)
    else: corte(L, t, .115, x - h*.25, F_ @ rz(-.2) @ rx(math.pi/2 - .2), .55, 'Luna' + c, 0); anillo(L, t, .496, x, h, .15, .66, 'Onda' + c2, .26, 1, .5)
    golpe(L, t, .145, x, 0, 'Dest' + c, .48); golpe(L, t, .496, x, 1, 'Dest' + c, .62 if clip != 'Ataque3' else 1.0); chispas(L, t, .15, x, 4, .8, 5); chispas(L, t, .50, x, 6, .9, 6); lu.append((x, 'F', 1.3*nace((t - .47)/.25, .15, .7))); return fin(L, lu, sale=.145, pega=[.145, .496])

# ------------------------------------------------------------------------------ Puños
def rafaga_de_punos(t, C):
    """Cinco golpes distintos: los puños dejan un elefantito; los codos, un tajo."""
    ts = tuple(.20 + .10*i for i in range(5)); L, lu = [], []; p, h = C.pecho(), C.hacia(); F_ = cara_a(h)
    for i, tp in enumerate(ts):
        b = p + F_ @ V((-.14, .16, -.10, .10, 0)[i], (.05, .10, -.12, .16, .02)[i], 0); golpe(L, t, tp, b, i, 'DestO', .62); chispas(L, t, tp, b, 5, .9, i); lu.append((b, 'F', 1.5*nace((t - tp)/.16, .15, .7)))
        if i % 2: corte(L, t, tp - .03, b - h*.2, F_ @ rz(-.5 if i == 1 else 2.2) @ rx(math.pi/2 - .4), .62, 'LunaO', i, .20)
        else: pu_vuela(L, t, tp, h*.55 + F_ @ V(-.2, 1.1 - (.45 if i == 4 else 0), 0), b, i, 1.0 + .35*(i == 4)); anillo(L, t, tp, b, uni(h + Y*(1.2 if i == 4 else 0)), .10, .55, 'OndaO', .22, i, .3)
    return fin(L, lu, sale=.20, pega=list(ts))
def patada_voladora(t, C):
    """El salto de Hanuman: una media luna de oro que cruza el aire con él y revienta donde cae."""
    L, lu = [], []; ts = .45; h = C.hacia(); D = 4.0; F_ = cara_a(h); c = h*D; f = lambda u: h*(D*u) + Y*(.72 + 1.6*math.sin(math.pi*min(1, max(0, u)))); terrones(L, t, .03, O_, 6, 1.2, 1); suelo(L, t, .04, O_, .2, 1.1, 'OndaO', .4, 9); u = t/.45
    for j in range(9):
        v = u - .07*j
        if 0 < v < 1 and u < 1.5: x = f(v); L.append(('LunaO', j, x + h*.25, F_ @ ry(-math.pi/2) @ rz(-math.pi/2 + .25*j), V(1, 1, 1)*(.85 - .07*j)*nace(min(.99, u/1.5), .12, .4)))
    for i in range(10): v = u - .1*i; w = (t - .045*i)/.6; 0 < w < 1 and i/10 < min(1, u) and L.append((('Hoja2' if C.ella else 'Hoja0') if i % 3 else 'Hoja1', i, f(i/10) + F_ @ V(.35*math.sin(2.4*i), -.7*w*w, 0), ry(5*w + i) @ rx(7*w), 1.5*nace(w, .1, .4)))
    x = c + Y*.55; golpe(L, t, ts, x, 0, 'DestO', 1.7); [suelo(L, t, ts + .05*j, c, .2, 1.75 - .35*j, 'OndaO', .5, j) for j in range(2)]; terrones(L, t, ts, c, 18, 2.8, 2, 3.4); humareda(L, t, ts, c + Y*.05, 9, 1.3, .7, 'Polvo', .34, 3, .35); chispas(L, t, ts, x, 14, 1.3, 3, v=2.4)
    lu.append((x, 'F', 2.8*nace((t - ts + .02)/.4, .08, .8))); return fin(L, lu, sale=.10, pega=[ts], fuerte=True, mueve=(0, ts, D), sube=1.6)
def codazo(t, C):
    """Cae de arriba: tres tajos parados, uno detrás de otro, y el piso que se abre como un coco."""
    L, lu = [], []; ts = .20; p, h = C.pecho(), C.hacia(); F_ = cara_a(h); [corte(L, t, ts - .05 + .025*j, p - h*(.35 - .16*j) + Y*.12, F_ @ ry(math.pi/2) @ rz(.55), 1.05 - .16*j, 'LunaO', j, .28) for j in range(3)]; golpe(L, t, ts, p, 0, 'DestO', 1.3); chispas(L, t, ts, p, 16, 1.2, 1, v=2.4)
    b = C.bl[0]; suelo(L, t, ts + .04, b, .2, 1.25, 'OndaO', .45, 9); terrones(L, t, ts + .04, b, 10, 2.0, 3, 2.6); humareda(L, t, ts + .05, b + Y*.05, 5, .7, .5, 'Polvo', .24, 1, .2); lu.append((p, 'F', 2.2*nace((t - ts)/.25, .1, .8))); return fin(L, lu, sale=ts, pega=[ts])
def cien_golpes(t, C):
    """Ocho entran, pero se ve una estampida: elefantitos de oro por todos lados y, al final, uno enorme que barrita."""
    L, lu = [], []; p, h = C.pecho(), C.hacia(); F_ = cara_a(h); s = F_ @ X
    for i, tp in enumerate(CIEN[:-1]):
        q = azar('sg', i); b = p + s*q.uniform(-.22, .22) + Y*q.uniform(-.25, .30); golpe(L, t, tp, b, i, 'DestO', .62); chispas(L, t, tp, b, 5, .9, i); lu.append((b, 'F', 1.5*nace((t - tp)/.16, .15, .7))); corte(L, t, tp - .03, b - h*.2, F_ @ rz(1.3*i) @ rx(math.pi/2 - .5), .60, 'LunaO', i, .20) if i % 3 == 0 else anillo(L, t, tp, b, h, .10, .52, 'OndaO', .20, i, .3)
    for i in range(26): q = azar('ce', i); tp = .20 + .80*i/26; pu_vuela(L, t, tp, h*.40 + s*q.uniform(-.9, .9) + Y*q.uniform(.45, 1.55), p + s*q.uniform(-.45, .45) + Y*q.uniform(-.5, .5), 40 + i, q.uniform(.45, .80), .14)
    tp = CIEN[-1]; u = (t - tp + .16)/.62
    if 0 < u < 1: v = min(1, u/.26); L.append(('Puno', 99, h*.6 + (p - h*.6)*v + Y*(.15*v), F_ @ rx(-.15 - .5*suave((u - .3)/.4)), (.9 + 1.8*suave(v))*nace(u, .08, .30)))
    golpe(L, t, tp, p, 99, 'DestO', 1.8); [anillo(L, t, tp + .04*j, p, h, .2, 1.5 - .3*j, 'OndaO', .4, 60 + j, .6 + .6*j) for j in range(3)]; chispas(L, t, tp, p, 18, 1.4, 99, v=2.8); suelo(L, t, tp, C.bl[0], .2, 1.5, 'OndaO', .5, 98); terrones(L, t, tp, C.bl[0], 10, 2.2, 9, 2.8); lu.append((p, 'F', 2.8*nace((t - tp)/.35, .08, .8))); return fin(L, lu, sale=.20, pega=list(CIEN))
def puno_del_dragon(t, C):
    """Del puño sale la naga del templo con sus tres cabezas: atraviesa a todos los que están en la línea y se deshace en flores."""
    L, lu = [], []; ts = .20; h = C.hacia(); F_ = cara_a(h); w = t - ts; ca = 1.0 + (DRL - 1.0)*suave(w/DRV)**.92 if w > 0 else 0; k = suave(w/.10)*(1 - suave((w - DRV - .12)/.30)); P = lambda s: F_ @ dr_cola(s, t); D = lambda s: uni(P(s + .05) - P(s - .05)); e = 1.25; ab = suave((w - .06)/.22)
    golpe(L, t, ts, F_ @ V(0, 1.15, 1.0), 0, 'DestO', 1.6); [anillo(L, t, ts + .06*j, F_ @ V(0, 1.15, .9), h, .2, 1.5 - .3*j, 'OndaC' if j == 1 else 'OndaO', .45, j, .4 + .7*j) for j in range(3)]; suelo(L, t, ts, O_, .3, 2.2, 'OndaO', .6, 0); terrones(L, t, ts, O_, 12, 2.4, 1)
    if w > 0 and k > .01:
        cu = lambda sg, u: P(ca - 1.5*(1 - u)) + F_ @ V(sg*.78*ab*math.sin(math.pi/2*u), (-.10 if sg else .22)*ab*u + .10*math.sin(9*t + 2*sg)*u, -.30*abs(sg)*u)
        for sg in (0, 1, -1):                                                                                            # los tres cuellos salen del mismo cuerpo
            d = uni(uni(cu(sg, 1.0) - cu(sg, .8)) + D(ca)*2.2); L.append(('NaCab', sg + 1, cu(sg, 1.0), lleva_y(d) @ rx(.10*math.sin(16*t + sg)), e*(1.30 if not sg else 1.0)*k)); r = (.86 if not sg else .62)*k*e
            [L.append(('NaTr', 40 + 3*(sg + 1) + j, cu(sg, q), lleva_y(uni(cu(sg, q + .05) - cu(sg, q - .05))), V(r, r, 1.05*e))) for j, q in enumerate((.70, .36))]
        n = 12
        for i in range(n):
            s = ca - 1.45 - .47*i
            if s < .55: break
            r = (1.0 + .10*math.sin(math.pi*min(1, i/5)) - .55*max(0, (i - 5)/7))*k; L.append(('NaTr', i, P(s), lleva_y(D(s)), V(r, r, 1.06)*e))
        else: s = ca - 1.45 - .47*n; s > .3 and L.append(('NaCola', 0, P(s), lleva_y(D(s)), e*k))
        for i in range(8): u = (t*3 + i/8) % 1.0; s = max(.6, ca - 6*u); L.append(('EstO' if i % 2 else 'EstC', i, P(s) + F_ @ V(math.cos(2.4*i)*.45, math.sin(2.4*i)*.45, 0), lleva(Z, D(s)), V(3.2, 3.2, 1.3)*k*nace(u, .15, .5)))
    for i in range(26): q = azar('na', i); s = .8 + 9.4*i/26; t0 = max(ts, ts + DRV*(s - 1)/9.0); chispas(L, t, t0, F_ @ V(q.uniform(-.7, .7), 1.1 + q.uniform(-.5, .6), s), 1, 1.3, 40 + i, dura=.7); u = (t - t0 - .10)/.9; 0 < u < 1 and L.append((('Hoja2' if C.ella else 'Hoja0') if i % 3 else 'Hoja1', i, F_ @ V(q.uniform(-.9, .9), 1.3 + q.uniform(-.4, .6) + .3*u - 1.1*u*u, s), ry(4*u + i) @ rx(5*u), 1.7*nace(u, .12, .4)))
    for i in range(9): s = 1.2 + 1.05*i; suelo(L, t, ts + DRV*(s - 1)/9.0, h*s, .2, .85, 'OndaO', .45, 10 + i)
    pe = [ts + max(.02, DRV*(float(np.linalg.norm(b)) - 1)/9.0) for b in C.bl]; [(golpe(L, t, tp, C.pecho(i), 20 + i, 'DestO', 1.5), chispas(L, t, tp, C.pecho(i), 12, 1.3, 80 + i, v=2.4)) for i, tp in enumerate(pe)]; lu.append((P(max(1, ca)), 'F', 3.0*k)); return fin(L, lu, sale=ts, pega=pe, fuerte=True)

# ------------------------------------------------------------------------------ Viento
def torbellino(t, C):
    """La pierna deja un aro de tajos y el viento trae todo hacia él."""
    L, d = MT.torbellino(t, C); L = [q for q in L]; k = suave((t - .15)/.20)*(1 - suave((t - 1.90)/.25)); g = -TAU*6*(t - .10)/1.85
    if k > .01: [L.append(('LunaB', 20 + j, Y*(.82 + .10*math.sin(3*t)), ry(g + 1.05*j) @ rx(math.pi/2), 1.35*k*(1 - .22*j))) for j in range(3)]
    for i in range(3): u = TAU*i/3 - 3.2*t; r = 2.35 - .5*math.sin(2.2*t + i); k > .01 and L.append(('ElefB', i, V(math.cos(u)*r, .55 + .18*math.sin(5*t + i), math.sin(u)*r), ry(-u + math.pi) @ rz(.2), .80*k))              # tres elefantes de aire que corren en ronda
    return L, d
def paso_del_viento(t, C):
    """Surfea la ráfaga: la ola va debajo de él, y atrás quedan sus siluetas de aire dorado."""
    L, lu = [], []; h = C.hacia(); F_ = cara_a(h); D = 6.0; T0, T1 = .05, .55
    for i, z in enumerate((0, 1.5, 3.0, 4.5)): t0 = T0 + (T1 - T0)*z/D; w = t - t0 - .03; k = suave(w/.05)*(1 - suave((w - .18)/.34)); w > 0 and k > .01 and L.append(('Copia' + 'BA'[i % 2], i, h*z + Y*.12, F_, V(k**.5, 1, .35 + .65*k)*(.80 + .20*k)))
    u = (t - T0)/(T1 - T0); ca = D*suave(u); k = suave(u/.15)*(1 - suave((u - .95)/.35))
    if k > .01: L.append(('Ola', 0, h*(ca - .05) + Y*.02, F_ @ rz(.10*math.sin(14*t)), V(1.25, 1.35, 1.35)*k)); [L.append(('Polvo', j, h*(ca - .7 - .35*j) + F_ @ V(.25*math.sin(5*j), .10, 0), ry(j + 5*t), (.30 - .04*j)*k)) for j in range(5)]
    for i in range(14): q = azar('pv', i); v = (t - T0 - .30*i/14)/.34; z = D*(.3*i/14/(T1 - T0)) + 1.6*v; 0 < v < 1 and L.append(('EstB', i, F_ @ V(q.uniform(-.55, .55), q.uniform(.15, 1.6), z), F_, V(1.8, 1.8, 1.5)*nace(v, .2, .5)))
    for i in range(12): q = azar('ph', i); v = (t - T0 - .35*i/12)/.8; 0 < v < 1 and L.append((('Hoja2' if C.ella else 'Hoja0') if i % 3 else 'Hoja1', i, F_ @ V(q.uniform(-.7, .7), .2 + 1.1*q.random() + .35*math.sin(5*v), D*i/12 + .9*v), ry(6*v + i) @ rx(9*v), 1.6*nace(v, .12, .4)))
    suelo(L, t, T0, O_, .2, 1.1, 'OndaB', .4, 0); suelo(L, t, T1 - .03, h*D, .2, 1.2, 'OndaB', .45, 1); humareda(L, t, T1 - .04, h*D + Y*.05, 5, .7, .5, 'Polvo', .22, 4, .15); lu.append((h*ca + Y, 'H', 1.2*nace((t - T0)/.7, .15, .6))); return fin(L, lu, sale=T0, pega=[], mueve=(T0, T1, D))
def palmada_de_aire(t, C):
    """Dos manos de aire enormes copian la suya: se cierran de golpe y el aplauso sale disparado."""
    L, lu = [], []; ts, D, T = .20, 6.0, .42; h = C.hacia(); F_ = cara_a(h); x = lambda v: h*(.9 + (D - .9)*v) + Y*1.05; u = (t - ts)/T; w = (t - .02)/.42
    if 0 < w < 1:
        c = suave((t - .08)/.12); a = 1 - .96*c; [L.append(('ZarpaB', i, h*1.35 + F_ @ V(sg*(.10 + 1.15*a), 1.12, 0), F_ @ ry(-sg*(math.pi/2 - .25*a)), 1.45*suave(w/.15)*(1 - suave((w - .75)/.25)))) for i, sg in enumerate((1, -1))]
    golpe(L, t, ts, x(.08), 0, 'DestB', 1.5)
    for j in range(7): v = u - .09*j; 0 < v < 1 and L.append(('OndaB', j, x(min(1, sale_(v)*.5 + v*.5)), F_ @ rx(math.pi/2), V(1, 2.2, 1)*(.35 + .85*v)*(1 - .07*j)*(1 - suave((v - .75)/.25))))
    if 0 < u < 1.2: v = min(1, u); [L.append(('LunaB', j, x(v*.98), F_ @ rx(math.pi/2) @ rz(math.pi) if j == 0 else F_ @ rz(TAU*j/3) @ rx(math.pi/2) @ rz(math.pi), (.55 + .65*v)*(1 - suave((u - .9)/.3)))) for j in range(3)]
    for i in range(14): q = azar('pa', i); v = (t - ts - .02*i)/.75; 0 < v < 1 and L.append((('Hoja2' if C.ella else 'Hoja0') if i % 3 else 'Hoja1', i, F_ @ V(q.uniform(-.8, .8)*(.5 + v), .3 + 1.5*q.random() - .3*v*v, .8 + 5.6*sale_(v)*q.uniform(.6, 1.05)), ry(9*v + i) @ rx(12*v), 1.6*nace(v, .1, .4)))
    humareda(L, t, ts, h*1.0 + Y*.05, 6, .8, .6, 'Polvo', .22, 2, .1); pe = [ts + T*max(.02, float(np.linalg.norm(b)) - .9)/(D - .9) for b in C.bl]; [(golpe(L, t, tp, C.pecho(i), 5 + i, 'DestB', .9), chispas(L, t, tp, C.pecho(i), 7, 1.0, 9 + i, 'ChispaB')) for i, tp in enumerate(pe)]; lu.append((x(.4), 'H', 1.8*nace((t - ts)/.4, .1, .7))); return fin(L, lu, sale=ts, pega=pe)
def remolino(t, C):
    """Cada vuelta de baile abre un abanico de plumas de viento y siembra un anillo de flores."""
    R = 3.0; L, lu = [], []; k = suave((t - .15)/.15)*(1 - suave((t - 1.62)/.30)); pe = [.20, .60, 1.00, 1.40]; vientos(L, t, k, O_, R, 1.9, 18, 5.0, 1.35, 0, -.25); hojas(L, t, k, O_, R*.85, 1.8, 26, 4.2, 0, -.15, C.ella, .7)
    for j, tp in enumerate(pe):
        suelo(L, t, tp, O_, .5, R, 'OndaB', .55, j); terrones(L, t, tp, O_, 6, 3.0, j, 2.0); lu.append((Y*.8, 'H', 1.3*nace((t - tp)/.4, .12, .7))); u = (t - tp + .05)/.42; sg = 1 if j % 2 else -1
        if 0 < u < 1: [L.append(('LunaB', j*4 + i, Y*(.45 + .30*i), ry(sg*(TAU*sale_(u)*.6 + 1.57*i)) @ rx(math.pi/2 - .25*sg), (.9 + .75*sale_(u))*nace(u, .15, .5))) for i in range(4)]
        for i in range(9): g = TAU*i/9 + .35*j; v = (t - tp - .03)/.95; r = .6 + (R - .75)*sale_(v); 0 < v < 1 and L.append((('Hoja2' if C.ella else 'Hoja0') if i % 2 else 'Hoja1', 30 + j*9 + i, V(math.cos(g)*r, .06 + 1.0*v*(1 - v), math.sin(g)*r), ry(g + 5*v), 2.0*nace(v, .1, .35)))
        for i in C.cerca(R): golpe(L, t, tp, C.pecho(i), j*5 + i, 'DestB', .75); chispas(L, t, tp, C.pecho(i), 4, .9, 30 + j*5 + i, 'ChispaB')
    return fin(L, lu, sale=.20, pega=pe)
def tornado(t, C):
    """El tornado es la trompa: adelante lo empuja un elefante de aire del tamaño de una carreta, con las orejas abiertas."""
    L, d = MT.tornado(t, C); ts, D, T = .20, 10.0, 1.30; h = C.hacia(); w = t - ts; z = 1.0 + (D - 1.0)*min(1, max(0, w)/T); k = suave(w/.25)*(1 - suave((w - T - .02)/.35)); F_ = cara_a(h)
    if w > 0 and k > .01: x = h*(z - .55) + Y*(1.55 + .10*math.sin(9*t)); L.append(('ElefB', 9, x, F_ @ rx(-.30 + .16*math.sin(7*t)) @ rz(.08*math.sin(5*t)), 3.1*k)); [L.append(('EstB', 30 + j, x + F_ @ V(math.cos(1.05*j)*1.1, math.sin(1.05*j)*.9, -.5), F_, V(3, 3, 1.8)*k)) for j in range(6)]
    return L, d

# ------------------------------------------------------------------------------ Chi
def meditacion(t, C):
    """El cuenco canta: de él salen aros parejos, y debajo se abre el loto sobre la rueda del templo."""
    L, lu = [], []; k = suave((t - .25)/.30)*(1 - suave((t - 2.12)/.28)); c = Y*1.02 + C.hacia()*.42
    if k > .01:
        L += [('Loto', 0, Y*(.14 + .05*math.sin(3.3*(t - .3))), ry(.5*t), V(k, .35 + .65*k, k)*.98), ('PisoC', 0, Y*.008, ry(-.5*t), V(1, 1, 1)*1.55*k), ('HazC', 0, O_, I3, V(.95*k, 2.5, .95*k)*(1 + .05*math.sin(6*t)))]
        for i in range(16): q = azar('me', i); u = (t*.75 + i/16) % 1.0; g = 2.4*i + 1.5*u; r = q.uniform(.5, 1.25); L.append((('Cruz', 'PerlaO', 'Perla', 'ChispaC')[i % 4], i, V(math.cos(g)*r, .15 + 2.1*u, math.sin(g)*r), ry(3*u + i), 1.25*k*nace(u, .15, .4)))
    for j in range(7): u = (t - .40 - .26*j)/.85; 0 < u < 1 and L.append(('OndaC' if j % 2 else 'OndaO', j, c, ry(u), V(1, 1.2, 1)*(.12 + 1.75*sale_(u))*(1 if u < .7 else 1)*V(1, 1 - .85*suave(u), 1)))
    [suelo(L, t, .45 + .5*j, O_, .4, 1.9, 'OndaC', .8, 10 + j) for j in range(4)]; lu.append((Y*.6, 'A', 1.6*k*(1 + .15*math.sin(6*t)))); return fin(L, lu, sale=.20, pega=[])
def palma_interior(t, C):
    """La mano de oro toca por delante; la cabeza de la naga, de luz azul, sale por la espalda."""
    L, lu = [], []; ts = .20; p, h = C.pecho(), C.hacia(); F_ = cara_a(h); u = (t - ts + .05)/.40; a = h*.95 + Y*1.12
    if 0 < u < 1: v = sale_(u); x = a + (p - h*.28 - a)*v; L.append(('ZarpaC', 0, x, F_, (.55 + .65*v)*nace(u, .12, .45)))
    u = (t - ts)/.62
    if 0 < u < 1: v = sale_(u); x = p + h*(.15 + 1.75*v); e = (.75 + .55*v)*nace(u, .10, .40); L.append(('NaCab', 0, x, lleva_y(h) @ rx(.15*math.sin(12*t)), e)); [L.append(('NaTr', j, p + h*max(0, (.15 + 1.75*v) - .45*e*(j + 1)), lleva_y(h), V(.8 - .2*j, .8 - .2*j, 1)*e)) for j in range(3)]; [L.append(('EstC', j, x + F_ @ V(math.cos(1.26*j), math.sin(1.26*j), 0)*.45*e, F_, V(2.4, 2.4, 1.4*v + .1)*nace(u, .15, .5))) for j in range(5)]
    golpe(L, t, ts, p, 0, 'DestC', 1.15); [anillo(L, t, ts + .07*j, p + h*.35*j, h, .15, 1.0 - .12*j, 'OndaC', .42, j, .3) for j in range(4)]; chispas(L, t, ts, p, 12, 1.2, 1, 'ChispaC', v=2.0); chispas(L, t, ts + .08, p + h*.5, 12, 1.2, 2, v=2.4); lu.append((p, 'A', 2.4*nace((t - ts + .02)/.4, .1, .7))); return fin(L, lu, sale=ts, pega=[ts])
def toque_vital(t, C):
    """El toquecito en la nariz: una perla va derecho al compañero y le florece un collar de flores, con el loto a los pies."""
    L, lu = [], []; ts = .20; b = C.bl[0]; p, h = C.pecho(), C.hacia(); a = h*.95 + Y*1.4; T = .22 + .03*float(np.linalg.norm(b)); golpe(L, t, ts, a, 0, 'DestC', .60)
    for i in range(10): u = (t - ts - .035*i)/T; 0 < u < 1 and L.append(('PerlaO' if i % 2 else 'Perla', i, a + (p - a)*u + Y*(.55*4*u*(1 - u)*.6) + cara_a(h) @ X*(.16*math.sin(6*u + 2.1*i)), I3, 1.7*(1 - .05*i)*nace(u, .1, .15)))
    tb = ts + T; w = t - tb; k = suave(w/.22)*(1 - suave((w - .95)/.35))
    if w > 0 and k > .01:
        L += [('Loto', 0, b + Y*.03, ry(.8*t), V(k, .3 + .7*k, k)*.85), ('PisoC', 0, b + Y*.008, ry(-.8*t), V(1, 1, 1)*1.05*k), ('HazC', 0, b, I3, V(.6*k, 2.2, .6*k))]; al = 2*C.al[0]*.58
        for i in range(14): g = TAU*i/14 + 1.6*t; r = .62*(1 + .5*(1 - suave(w/.25))); L.append((('Hoja2' if C.ella else 'Hoja0') if i % 2 else 'Hoja1', i, b + V(math.cos(g)*r, al*.62 + .06*math.sin(3*g + 4*t), math.sin(g)*r), ry(-g) @ rz(.6), 1.8*k))
        for i in range(12): u = (w*1.1 + i/12) % 1.0; g = 2.4*i + 5*u; L.append(('Cruz' if i % 2 else 'PerlaO', 20 + i, b + V(math.cos(g)*.55, .1 + 1.9*u, math.sin(g)*.55), ry(4*u + i), (1.3 if i % 2 else .9)*k*nace(u, .15, .35)))
    golpe(L, t, tb, p, 1, 'DestC', .9); suelo(L, t, tb, b, .2, 1.4, 'OndaC', .6, 0); lu.append((p, 'A', 2.0*k)); return fin(L, lu, sale=ts, pega=[], cura=[tb])
def explosion_de_chi(t, C):
    """Los puños rompen el piso y de la grieta sale un loto tan ancho como el golpe, que se abre y se deshoja."""
    ts, R = .60, 3.5; L, lu = [], []; c = Y*1.0
    for i in range(22): q = azar('ex', i); u = (t - .02 - .20*q.random())/.40; d = uni(V(math.cos(2.4*i), q.uniform(-.2, .9), math.sin(2.4*i))); 0 < u < 1 and L.append((('EstC', 'Perla', 'PerlaO')[i % 3], i, Y*1.55 + d*2.0*(1 - suave(u)), lleva(Z, -d), (1.6 if i % 3 == 0 else 1.2)*nace(u, .25, .15)))
    golpe(L, t, ts, Y*.35, 0, 'DestC', 2.6); w = t - ts; u = w/.55
    if 0 < u < .8: L.append(('Domo', 0, Y*.02, ry(1.2*u), V(1, .70, 1)*(.4 + (R - .4)*sale_(u))))
    v = w/.88
    if 0 < v < 1: q = sale_(min(1, v*1.7)); f = 1 - suave((v - .62)/.38); L += [('Loto', 0, Y*(.05 - .25*(1 - f)), ry(.5*w), V(.6 + (R - .75)*q, (.35 + 1.55*suave(v*3.2))*max(.02, f)*(1 - .35*q), .6 + (R - .75)*q)*(.55 + .45*f)), ('PisoC', 0, Y*.01, ry(-.6*w), V(1, 1, 1)*R*min(1, q)*max(.01, f)), ('HazC', 0, O_, I3, V(1.3, 4.2, 1.3)*f)]
    [suelo(L, t, ts + .06*j, O_, .3, R*(1 - .16*j), 'OndaO' if j == 1 else 'OndaC', .6, j) for j in range(3)]
    for i in range(20): q = azar('ep', i); v = (w - .10)/q.uniform(.7, .95); g = 2.4*i; 0 < v < 1 and L.append(('Petalo', i, V(math.cos(g), 0, math.sin(g))*R*q.uniform(.4, .95)*sale_(v) + Y*(.7 + 1.5*v - 1.8*v*v), ry(g + 4*v) @ rx(5*v), 1.5*nace(v, .1, .4)))
    terrones(L, t, ts, O_, 16, 4.0, 1, 3.2); chispas(L, t, ts, Y*.4, 16, 1.4, 70, v=3.6); pe = [ts + .03]*len(C.cerca(R)) or [ts]; [(golpe(L, t, ts + .06, C.pecho(i), 5 + i, 'DestC', .9), chispas(L, t, ts + .06, C.pecho(i), 7, 1.0, 9 + i, 'ChispaC')) for i in C.cerca(R)]; lu.append((c, 'A', 3.4*nace((t - ts + .02)/.5, .08, .8))); return fin(L, lu, sale=ts, pega=pe, fuerte=True)
def mil_palmas(t, C):
    """Detrás de él se abre el abanico de brazos de oro de la estatua: cada palmada suya son siete manos que caen, y la última tapa el círculo entero."""
    L, d = MT.mil_palmas(t, C); h = C.hacia(); F_ = cara_a(h); k = suave((t - .06)/.22)*(1 - suave((t - 1.85)/.35)); la = max(math.exp(-((t - tp - .02)/.07)**2) for tp in PALM)
    if k > .01: L += [('Manos', 0, -h*.42 + Y*1.18, F_ @ rz(.10*math.sin(2.2*t)), V(1, 1, 1)*1.75*k*(1 + .07*la)), ('Manos', 1, -h*.55 + Y*1.18, F_ @ rz(-.10*math.sin(2.2*t) + .12), V(1, 1, 1)*1.35*k*(1 - .05*la))]
    return L, d
TODOS = {n: (globals()[f.__name__], T) for n, (f, T) in MT.TODOS.items()}
if __name__ == '__main__':
    m = mallas(); print(len(m.piezas), 'piezas', sum(len(c[0]) - 2 for q in m.piezas.values() for c in q['caras']), 'triángulos'); print({n: sum(len(c[0]) - 2 for c in q['caras']) for n, q in m.piezas.items()})
    for n, (f, T) in TODOS.items(): C = De(blancos=((0, 1.8, 1.2), (1.2, 2.2, 1.0), (-1.2, 2.0, 1.0))); mx = max(len(f(T*i/60, C)[0]) for i in range(61)); print(n, 'hasta', mx, 'piezas a la vez')
