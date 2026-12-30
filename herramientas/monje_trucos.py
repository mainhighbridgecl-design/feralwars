"""Las quince habilidades del gato negro monje (puños, viento y chi) y sus golpes de siempre: las piezas y cómo se mueven. Lo usan el juego (efectos_monje.glb) y la película.

    python3 herramientas/monje_trucos.py            # cuenta las piezas

La misma forma de negro_trucos.py: cada habilidad es f(t, C) -> (lista de (malla, número, lugar, giro, escala), datos). Medidas en bloques, el gato en el origen mirando hacia +Z.
Los puños son naranjos, el viento es blanco con hojas de arce y el chi es celeste, con zarpas de gato y lotos. Todo sale de sus manos, de sus pies o del aire que mueve.
"""
from negro_trucos import *
import negro_trucos as NT
def materiales(m):
    NT.materiales(m); f = lambda n, c, e, k=.04: m.material(n, (k, k, k), emis=c, fuerza=e, rug=.5)
    f('Nar', (1.0, .42, .05), 1.05); f('NarC', (1.0, .74, .26), 1.25); f('Chi', (.12, .62, 1.0), 1.0); f('ChiC', (.52, .92, 1.0), 1.25); f('Air', (.74, .90, .92), 1.0); f('AirC', (.96, 1.0, .98), 1.35)
    m.material('PunoL', (.62, .62, .62), emis=(.34, .12, .01), fuerza=1.0, rug=.5); m.material('ZarpaL', (.60, .60, .60), emis=(.02, .17, .30), fuerza=1.0, rug=.5); m.material('AireL', (.62, .62, .62), emis=(.20, .24, .24), fuerza=1.0, rug=.6); m.material('Escama', (.66, .66, .66), emis=(.22, .07, .01), fuerza=1.0, rug=.4); m.material('Hoj', (.66, .66, .66), emis=(.05, .02, .01), fuerza=1.0, rug=.8); m.material('LotoL', (.62, .62, .62), emis=(.06, .20, .30), fuerza=1.0, rug=.4); m.material('Copia', (.42, .56, .60), emis=(.02, .13, .19), fuerza=1.0, rug=.9)
    for n, c, e in (('HazN', (1.0, .50, .10), .18), ('HazC', (.20, .70, 1.0), .16), ('CintaN', (1.0, .48, .08), .42), ('CintaC', (.22, .74, 1.0), .42), ('CintaB', (.70, .88, 1.0), .17), ('Domo', (.18, .68, 1.0), .14)): m.material(n, (0, 0, 0), emis=c, fuerza=e, alfa=0.0)
NAR, CEL, BLA = (rgb('#c4470e'), rgb('#ffc05a')), (rgb('#1f86c8'), rgb('#c8f4ff')), (rgb('#8fb0b4'), rgb('#ffffff'))
def zarpa(m, col, mat, pad, garra=True):
    """Una zarpa de gato abierta que mira a +Z: la palma, cuatro dedos y sus almohadillas de luz. Mide un bloque de alto."""
    c = lz(*col, .42); bola(m, V(0, -.12, 0), (.34, .30, .125), c, mat, n=14, jit=.004)
    for x, y, r in ((-.33, .14, .125), (-.125, .29, .135), (.125, .29, .135), (.33, .14, .125)):
        bola(m, V(x, y, 0), (r, r*1.22, .105), c, mat, n=10, jit=.004); bola(m, V(x, y + .012, .075), (r*.60, r*.76, .062), B, pad, n=8, jit=0)
        if garra: m.mechon(V(x, y + r*1.02, .010), uni(V(x*.25, 1, .55)), .115, .030, .026, B, B, arriba=Z, mat=pad, quilla=.8, perfil=((0, .9), (.35, 1), (1, 0)), jit=0, jit_p=0)
    for x, y, a, b in ((0, -.10, .175, .135), (-.125, -.185, .100, .085), (.125, -.185, .100, .085)): bola(m, V(x, y, .085), (a, b, .062), B, pad, n=10, jit=0)
def puno_(m):
    """El puño de luz: cerrado, los nudillos hacia +Z."""
    c = lz(*NAR, .42); bola(m, V(0, 0, -.03), (.255, .215, .235), c, 'PunoL', n=12, jit=.004)
    for i in range(4): x = -.165 + .11*i; bola(m, V(x, .045 - .02*abs(i - 1.5), .150), (.068, .110, .105), c, 'PunoL', n=9, jit=.004); m.gema(V(x, .080, .235), Z, .040, .070, B, 'NarC', n=6)
    bola(m, V(-.06, -.125, .135), (.155, .062, .075), c, 'PunoL', n=9, jit=.004); m.tubo([V(0, 0, -.24), V(0, 0, -.34)], [.200, .225], lz(rgb('#a83210'), rgb('#ffdc8a')), 'PunoL', n=12, jit=0)
def dragon(m):
    """El dragón chino: cabeza con cuernos de ciervo y bigotes, tramos de escamas con cresta y panza clara, garras y una cola de fuego. Todo mira a +Z."""
    o = lambda a, b: lz(rgb(a), rgb(b), .45); ro, pa, cu, cr = o('#b8330c', '#ff9a2c'), o('#e0922a', '#ffe9a0'), o('#c98a2a', '#fff0b4'), o('#8e160c', '#f0482a')
    m.pieza('DrCab', O_); s = lambda z, x, y, c: ovalo(V(0, c, z), X, Y, x, y, n=10, p=2.5, fase=.5)
    m.loft([s(-.34, .22, .20, .02), s(-.16, .285, .265, .05), (s(.06, .270, .215, .05)), s(.24, .205, .135, .015), s(.44, .185, .110, .005), s(.54, .125, .075, .0)], ro, 'Escama', jit=.02)                    # el cráneo y el hocico
    m.loft([ovalo(V(0, y, z), X, Y, a, b, n=8, p=2.4, fase=.5) for z, a, b, y in ((-.10, .17, .05, -.20), (.14, .150, .052, -.225), (.38, .120, .045, -.215), (.46, .06, .03, -.20))], pa, 'Escama', jit=.02)               # la quijada, abierta
    for sg in (1, -1):
        bola(m, V(sg*.095, .100, .470), (.062, .052, .062), ro, 'Escama', n=8, jit=0); m.gema(V(sg*.190, .185, .115), uni(V(sg*.75, .45, .55)), .075, .050, B, 'NarC', n=8); m.loft([ovalo(V(sg*.205, .245, .11) + V(sg*.05, .03, -.10)*u, X, Z, .035*(1 - .6*u), .085*(1 - .5*u), n=6) for u in (0, .5, 1.2)], cr, 'Escama', jit=0)
        m.tubo([V(sg*.12, .25, -.10), V(sg*.20, .42, -.26), V(sg*.23, .56, -.48), V(sg*.30, .72, -.60)], [.040, .034, .026, .006], cu, 'Escama', n=6, jit=0); m.tubo([V(sg*.21, .46, -.32), V(sg*.33, .52, -.26), V(sg*.40, .62, -.28)], [.028, .020, .004], cu, 'Escama', n=5, jit=0)
        L = [V(sg*.15, .04, .48) + V(sg*(.52*u), .10*math.sin(5*u) + .06*u, .06 - .85*u*u) for u in np.linspace(0, 1, 9)]; m.tubo(L, [.022*(1 - .85*u) for u in np.linspace(0, 1, 9)], pa, 'Escama', n=5, jit=0)          # los bigotes
        for i in range(5): m.mechon(V(sg*.24, .16 - .11*i, -.20), uni(V(sg*(.55 + .1*i), .35 - .30*i, -1)), .40 - .03*i, .085, .030, rgb('#f0482a'), rgb('#ffd060'), arriba=Y, dobla=V(0, .10, 0), mat='Escama', quilla=.6, perfil=((0, .7), (.3, 1), (.7, .6), (1, 0)), jit=0, jit_p=0)
        for i in range(4): m.mechon(V(sg*(.070 + .012*(i % 2)), -.070, .47 - .11*i), -Y, .085 if i else .125, .022, .020, B, B, arriba=Z, mat='AirC', quilla=.7, perfil=((0, 1), (1, 0)), jit=0, jit_p=0)
    for i in range(4): m.mechon(V(0, .27 - .02*i, -.02 - .12*i), uni(V(0, .75, -1)), .34, .050, .060, rgb('#f0482a'), rgb('#ffd060'), arriba=X, mat='Escama', quilla=.6, perfil=((0, .8), (.4, 1), (1, 0)), jit=0, jit_p=0)
    m.mechon(V(0, -.25, .38), uni(V(0, -.8, -.35)), .34, .075, .040, rgb('#ffd060'), rgb('#fff0b4'), arriba=Z, mat='Escama', perfil=((0, .7), (.4, 1), (1, 0)), jit=0, jit_p=0); m.gema(V(0, -.09, .30), Z, .075, .10, B, 'NarC', n=8)
    m.pieza('DrTr', O_)                                                                                                 # un tramo: largo 0,5
    for i in range(3):
        z = .18 - .17*i; m.loft([ovalo(V(0, 0, z + dz), X, Y, r, r, n=10, p=2.2, fase=.5) for dz, r in ((.100, .205), (.0, .245), (-.085, .215))], lambda u, k, c, n: pa(u, k, c, n) if n[1] < -.62 else ro(u, k, c, n), 'Escama', (False, False), jit=.03)
        m.mechon(V(0, .21, z + .03), uni(V(0, .95, -.65)), .215, .050, .060, rgb('#e23a1c'), rgb('#ffd060'), arriba=X, mat='Escama', quilla=.6, perfil=((0, .9), (.4, 1), (1, 0)), jit=0, jit_p=0)
    m.pieza('DrPa', O_)                                                                                                 # la garra: nace arriba, cae hacia adelante
    m.tubo([V(0, 0, 0), V(.10, -.10, -.10), V(.16, -.26, .02), V(.16, -.34, .16)], [.085, .070, .052, .046], ro, 'Escama', n=7, jit=0)
    for a in (-.6, 0, .6): m.mechon(V(.16, -.34, .16), uni(V(math.sin(a), -.35, math.cos(a))), .16, .030, .030, rgb('#ffe9a0'), rgb('#ffffff'), arriba=Y, mat='Escama', quilla=.7, perfil=((0, .9), (.4, 1), (1, 0)), jit=0, jit_p=0)
    m.pieza('DrCola', O_); m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=9, p=2.2, fase=.5) for z, r in ((.20, .20), (0, .13), (-.22, .06))], ro, 'Escama', jit=.02)
    for i in range(9): g = TAU*i/9; m.mechon(V(0, 0, -.12), uni(V(.55*math.cos(g), .55*math.sin(g), -1)), .52 if i % 2 else .38, .075, .040, rgb('#f0482a'), rgb('#ffe27a'), arriba=Y, mat='Escama', quilla=.6, perfil=((0, .5), (.35, 1), (1, 0)), jit=0, jit_p=0)
def arco_(m, r, w, g0, g1, sube, mat, K=16, filo=None):
    """Una hebra de viento: una cinta curva alrededor del eje Y, que se afina en las dos puntas."""
    P = lambda u, k: V(math.cos(g0 + (g1 - g0)*u)*(r + k*w*.35), sube*u + k*w, math.sin(g0 + (g1 - g0)*u)*(r + k*w*.35))*1.0; an = lambda u: math.sin(math.pi*min(1, max(0, u)))**.7
    for i in range(K):
        a, b = i/K, (i + 1)/K
        for k0, k1, mt in (((-1, .72, mat), (.72, 1, filo)) if filo else ((-1, 1, mat),)):
            p = np.array([P(a, k0*an(a)), P(b, k0*an(b)), P(b, k1*an(b)), P(a, k1*an(a))]); n = m._normal(p)
            if np.linalg.norm(n) > 1e-9: n = uni(n); m.cara(p, n, B, mt); m.cara(p[::-1], -n, B, mt)
def hoja_(m, c0, c1, F_, k=.13):
    P = np.array([V(x*k, .010*math.cos(x*5), y*k) for x, y in F_]); ce = V(0, .018, -.01)
    for a in range(len(P)): q = np.array([ce, P[a], P[(a + 1) % len(P)]]); n = uni(np.cross(q[1] - q[0], q[2] - q[0])); co = mz(c0, c1, .35 + .6*(a % 2)); m.cara(q, n, co, 'Hoj'); m.cara(q[::-1], -n, mz(c0, co, .6), 'Hoj')
ARCE = [(0, -.50), (.07, -.26), (.40, -.30), (.30, -.10), (.52, .10), (.22, .12), (0, .58), (-.22, .12), (-.52, .10), (-.30, -.10), (-.40, -.30), (-.07, -.26)]
def loto_(m, n_=8):
    """El loto abierto, de luz y pétalos celestes. Radio 1."""
    for N_, r, h, L, w, fa in ((n_, .30, .06, .74, .215, 0), (n_, .20, .13, .56, .180, .5), (6, .08, .18, .38, .140, .25)):
        for i in range(N_):
            g = TAU*(i + fa)/N_; d = V(math.sin(g), 0, math.cos(g)); s = V(d[2], 0, -d[0]); f = lambda u, x: d*(r + L*u) + s*w*x*math.sin(math.pi*min(1, .16 + .84*u))**.8*(1 - .15*u) + Y*(h + .34*u*u + .06*x*x); se = [np.array([f(u, x) for x in (-1, -.5, 0, .5, 1)]) for u in (0, .3, .6, .85, 1.0)]
            for a, b, u in zip(se[:-1], se[1:], (.1, .4, .7, .95)):
                for j in range(4): q = np.array([a[j], a[j + 1], b[j + 1], b[j]]); n = m._normal(q); l = np.linalg.norm(n); n = n/max(l, 1e-9); n = n if n[1] > 0 else -n; q = q if m._normal(q) @ n > 0 else q[::-1]; l > 1e-9 and (m.cara(q, n, mz(rgb('#3aa8dc'), rgb('#f4ffff'), u), 'LotoL'), m.cara(q[::-1], -n, mz(rgb('#2a86bc'), rgb('#a8e4ff'), u), 'LotoL'))
    bola(m, V(0, .20, 0), (.12, .08, .12), B, 'ChiC', n=9, jit=0)
SILM = AQUI + '/monje_siluetas.npz'
def mallas():
    m = Modelo('TrucosMonje', 9); materiales(m); p = lambda n: m.pieza(n, O_)
    p('Puno'); puno_(m); p('ZarpaC'); zarpa(m, CEL, 'ZarpaL', 'ChiC'); p('ZarpaB'); zarpa(m, BLA, 'AireL', 'AirC', False); dragon(m)
    for n, a, b in (('LunaO', 'NarC', 'CintaN'), ('LunaB', 'AirC', 'CintaB'), ('LunaC', 'ChiC', 'CintaC'), ('LunaV', 'VioC', 'CintaV'), ('LunaG', 'OroC', 'CintaO')): p(n); medialuna(m, a, b)
    for n, a, b in (('OndaO', 'Nar', 'NarC'), ('OndaB', 'Air', 'AirC'), ('OndaC', 'Chi', 'ChiC')): p(n); onda(m, 1.0, .030, a, b)
    for n, L in (('DestO', ('Nar', 'NarC', 'AirC')), ('DestB', ('Air', 'AirC', 'AirC')), ('DestC', ('Chi', 'ChiC', 'AirC')), ('DestV', ('Vio', 'VioC', 'Blanco')), ('DestG', ('OroL', 'OroC', 'Blanco'))): p(n); destello(m, L, 20, 3, (.45, .9), .032)
    p('EstO'); cinta(m, 1.2, .075, 'CintaN'); p('EstB'); cinta(m, 1.4, .055, 'CintaB'); p('EstC'); cinta(m, 1.2, .060, 'CintaC')
    for i, (w, g, s_) in enumerate(((.070, 2.6, .10), (.045, 3.6, -.06), (.100, 1.9, .05))): p(f'Hebra{i}'); arco_(m, 1.0, w, 0, g, s_, 'CintaB', 18, 'AirC')
    p('Hoja0'); hoja_(m, rgb('#d9541e'), rgb('#ffb347'), ARCE); p('Hoja1'); hoja_(m, rgb('#7fae3a'), rgb('#d8ee7a'), ARCE, .11); p('Hoja2'); hoja_(m, rgb('#f08ab0'), rgb('#fff0f6'), [(0, -.50), (.26, -.20), (.36, .16), (.20, .44), (0, .38), (-.20, .44), (-.36, .16), (-.26, -.20)], .10)
    p('ChispaO'); m.gema(O_, Z, .030, .11, B, 'NarC', n=4); p('ChispaB'); m.gema(O_, Z, .026, .10, B, 'AirC', n=4); p('ChispaC'); m.gema(O_, Z, .028, .10, B, 'ChiC', n=4); p('Perla'); bola(m, O_, .060, B, 'ChiC', n=7, jit=0)
    p('Terron'); [m.gema(V(math.cos(t)*.10, .02, math.sin(t)*.10), uni(V(math.cos(t), 1.2, math.sin(t))), .035, .05, rgb('#8a7a64'), 'Hoj', n=5) for t in (TAU*i/6 for i in range(6))]
    humo_(m, 'Polvo', rgb('#a89a84'), rgb('#efe6d4'), 'HumoG', 6); humo_(m, 'Nube', rgb('#c4d4d8'), rgb('#ffffff'), 'HumoG', 9); p('Loto'); loto_(m)
    p('Petalo'); hoja_(m, rgb('#49b6e6'), rgb('#f4ffff'), [(0, -.50), (.26, -.20), (.30, .16), (0, .60), (-.30, .16), (-.26, -.20)], .22)
    p('Cruz'); [m.gema(V(x, y, 0), Z, .050, .035, B, 'ChiC', n=4) for x, y in ((0, 0), (.075, 0), (-.075, 0), (0, .075), (0, -.075))]
    p('PisoC'); aro(m, V(0, .014, 0), Y, .985, .012, B, 'Chi', n=56, n2=4); aro(m, V(0, .014, 0), Y, .84, .006, B, 'ChiC', n=48, n2=4)
    for i in range(8): t = TAU*i/8; c = V(math.cos(t), 0, math.sin(t))*.915 + Y*.016; k = 1 - abs(((i/8 + .5) % 1)*2 - 1); aro(m, c, Y, .055, .007, B, 'ChiC', n=12, n2=4); m.gema(c, Y, .010 + .036*k, .008, B, 'ChiC', n=8)
    for i in range(3): t = TAU*i/3; m.tubo([V(math.cos(t + a)*.80, .014, math.sin(t + a)*.80)*V(1 - .45*math.sin(a*1.5), 1, 1 - .45*math.sin(a*1.5)) for a in np.linspace(0, TAU/3, 9)], [.007]*9, B, 'Chi', n=4, jit=0)
    p('Huella')                                                                                                          # la marca que deja en el suelo: almohadilla y cuatro dedos, radio 0,5
    for x, z, a, b in ((0, -.10, .225, .165), (-.13, -.19, .11, .09), (.13, -.19, .11, .09), (-.33, .14, .085, .115), (-.125, .29, .090, .120), (.125, .29, .090, .120), (.33, .14, .085, .115)): m.loft([np.array([V(x + math.cos(t)*a*k, y, z + math.sin(t)*b*k) for t in (TAU*i/14 for i in range(14))]) for y, k in ((.010, 1), (.022, .86))], B, 'ChiC', (False, True), jit=0, jit_p=0)
    p('HazC'); haz(m, 'HazC'); p('HazN'); haz(m, 'HazN'); p('Domo'); K, N_ = 9, 26; Q = lambda i, j: V(math.sin(math.pi/2*i/K)*math.cos(TAU*j/N_), math.cos(math.pi/2*i/K), math.sin(math.pi/2*i/K)*math.sin(TAU*j/N_))
    for i in range(K):
        for j in range(N_):
            q = np.array([Q(i, j), Q(i, j + 1), Q(i + 1, j + 1), Q(i + 1, j)]); n = uni(q.mean(0)); q = q[1:] if i == 0 else q; (i + j) % 2 == 0 or i > K - 3 or m.cara(q if m._normal(q) @ n > 0 else q[::-1], n, B, 'Domo')
    z = np.load(SILM)
    for n in ('A', 'B'):
        p('Copia' + n)
        for q in z['T' + n]:
            w = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(w); l > 1e-9 and m.cara(q.astype(float), w/l, mz(rgb('#2a6a80'), rgb('#e4ffff'), min(1, max(0, .30 + .55*w[1]/l + .25*abs(w[0]/l)))), 'Copia')
    for n in list(m.piezas):
        if not m.piezas[n]['caras']: raise SystemExit('malla vacía: ' + n)
    return m

# ------------------------------------------------------------------------------ ayudas
def fin(L, lu, **k): return L, dict(luces=[q for q in lu if q[2] > .01], **k)
def anillo(L, t, t0, c, d, r0, r1, malla='OndaO', dura=.32, k=0, av=0.0):
    """Un aro parado, de cara a d, que se abre (y avanza)."""
    u = (t - t0)/dura
    if 0 < u < 1: L.append((malla, 200 + k, c + d*av*sale_(u), lleva(Y, d) @ ry(2*u), V(1, 1, 1)*(r0 + (r1 - r0)*sale_(u))*V(1, 1.6*(1 - .6*u), 1)))
def suelo(L, t, t0, c, r0, r1, malla='OndaO', dura=.5, k=0): u = (t - t0)/dura; 0 < u < 1 and L.append((malla, k, c + Y*.02, ry(u), V(1, 1, 1)*(r0 + (r1 - r0)*sale_(u))*V(1, 1 - .6*u, 1)))
def chispas(L, t, t0, x, n=8, e=1.0, k=0, malla='ChispaO', **q): esquirlas(L, t, t0, x, n, e, k, malla, **q)
def terrones(L, t, t0, c, n, v=1.8, k0=0, h=2.6):
    for i in range(n):
        q = azar('te', k0, i); g = q.uniform(0, TAU); w = t - t0; T = q.uniform(.4, .75); r = q.uniform(.3, 1)*v
        if 0 < w < T: L.append(('Terron', k0*40 + i, V(c[0] + math.cos(g)*(.2 + r*w), max(.02, c[1] + h*q.uniform(.4, 1)*w - 5*w*w), c[2] + math.sin(g)*(.2 + r*w)), ry(6*w + i), q.uniform(.9, 2.0)*nace(w/T, .1, .5)))
def vientos(L, t, k, c, R, H, n, vel=5.0, e=1.0, base=0, cono=0.0, mete=0.0):
    """Hebras de viento que giran alrededor de c. cono: cuánto más ancho arriba. mete: se van cerrando hacia el centro."""
    if k <= .01: return
    for i in range(n):
        u = (t*(.9 if mete else .55) + i/n) % 1.0; h = (i*.618) % 1.0; r = R*(1 - mete*u)*(1 - cono + cono*h)*(.80 + .20*((i*.37) % 1)); al = nace(u, .2, .3)
        L.append((f'Hebra{i % 3}', base + i, c + Y*(H*h + .05), ry(-(vel*t*(1.25 - .4*h) + 2.4*i)) @ rx(.10*math.sin(3*t + i)), V(r, e*(.25 + .95*al), r)*(.55 + .45*k)*(1 if al > .05 else .001)))
def hojas(L, t, k, c, R, H, n, vel=5.0, base=0, cono=0.0, ella=False, sube=.5):
    if k <= .01: return
    for i in range(n):
        q = azar('hv', i); u = (t*sube + i/n) % 1.0; h = u; r = R*(1 - cono + cono*h)*q.uniform(.55, 1.08); g = -(vel*t*q.uniform(.8, 1.15) + 2.4*i); L.append((('Hoja2' if ella else 'Hoja0') if i % 3 else 'Hoja1', base + i, c + V(math.cos(g)*r, .15 + H*h + .12*math.sin(4*t + i), math.sin(g)*r), ry(-g + 1) @ rx(5*t + i) @ rz(3*t), 1.35*q.uniform(.8, 1.3)*k*nace(u, .12, .25)))
def pu_vuela(L, t, tp, a, b, k, e=1.0, T=.10):
    """Un puño de luz sale de la mano y se estrella."""
    u = (t - tp + T)/(T + .05); d = uni(b - a)
    if 0 < u < 1: v = min(1, u*(T + .05)/T); x = a + (b - a)*v - d*.16; L.append(('Puno', k, x, lleva(Z, d) @ rz(.3*(1 if k % 2 else -1)), e*(.55 + .55*v)*(1 if u < .75 else 1 - suave((u - .75)/.25)))); L.append(('EstO', k, x - d*.2, lleva(Z, d), V(3.0, 3.0, .35 + .55*v)*e*nace(u, .1, .4)))

# ------------------------------------------------------------------------------ los golpes de siempre
def tiro(t, C, e=1.0, k=0, clip='Ataque1', c='O'):
    L, lu = [], []; x, h = C.pecho(), C.hacia(); F_ = cara_a(h); c2 = c if c in 'OBC' else 'O'
    if clip == 'Ataque2': corte(L, t, .115, x - h*.25, F_ @ rz(1.75), .55, 'Luna' + c, 0); anillo(L, t, .49, x, h, .15, .62, 'Onda' + c2, .26, 1, .5)
    elif clip == 'Ataque3': corte(L, t, .43, x - h*.2 + Y*.10, F_ @ rx(math.pi/2 - .25) @ rz(-.3), 1.05, 'Luna' + c, 0, .30); anillo(L, t, .49, x + Y*.1, h, .2, 1.05, 'Onda' + c2, .34, 1, .7); chispas(L, t, .50, x, 10, 1.1, 1); suelo(L, t, .50, C.bl[0], .2, .9, 'OndaO', .4, 3)
    else: anillo(L, t, .145, x, h, .10, .45, 'Onda' + c2, .22, 0, .35); anillo(L, t, .496, x, h, .15, .62, 'Onda' + c2, .26, 1, .5)
    golpe(L, t, .145, x, 0, 'Dest' + c, .48); golpe(L, t, .496, x, 1, 'Dest' + c, .62 if clip != 'Ataque3' else .95); chispas(L, t, .15, x, 4, .8, 5); chispas(L, t, .50, x, 6, .9, 6); lu.append((x, 'F', 1.3*nace((t - .47)/.25, .15, .7))); return fin(L, lu, sale=.145, pega=[.145, .496])

# ------------------------------------------------------------------------------ Puños
def _serie(t, C, ts, e, sem):
    L, lu = [], []; p, h = C.pecho(), C.hacia(); s = cara_a(h) @ X
    for i, tp in enumerate(ts):
        q = azar(sem, i); sg = 1 if i % 2 else -1; a = h*.55 + s*.26*sg + Y*(1.02 + .20*q.uniform(-1, 1)); b = p + s*q.uniform(-.22, .22) + Y*q.uniform(-.25, .32); pu_vuela(L, t, tp, a, b, i, e*q.uniform(.9, 1.15)); golpe(L, t, tp, b, i, 'DestO', .60*e); chispas(L, t, tp, b, 5, .9*e, i); anillo(L, t, tp, b, h, .10, .50*e, 'OndaO', .20, i, .3); lu.append((b, 'F', 1.5*nace((t - tp)/.16, .15, .7)))
    return L, lu, p, h, s
def rafaga_de_punos(t, C): ts = tuple(.20 + .10*i for i in range(5)); L, lu, *_ = _serie(t, C, ts, 1.0, 'rp'); return fin(L, lu, sale=.20, pega=list(ts))
def patada_voladora(t, C):
    """Vuela cuatro bloques con una estela de fuego en el pie y cae como un martillo."""
    L, lu = [], []; ts = .45; h = C.hacia(); D = 4.0; F_ = cara_a(h); c = h*D; f = lambda u: h*(D*u) + Y*(.72 + 1.6*math.sin(math.pi*min(1, max(0, u))))
    terrones(L, t, .03, O_, 6, 1.2, 1); u = t/.45
    for j in range(7):
        v = u - .09*j
        if 0 < v < 1 and u < 1.5: x = f(min(1, v)); d = uni(f(min(1, v) + .02) - f(min(1, v) - .02)); L.append(('EstO', j, x + d*.45, lleva(Z, d) @ rz(j), V(4.5, 4.5, 1.1)*(1 - .11*j)*nace(min(.99, u/1.5), .15, .4)))
    if 0 < u < 1: d = uni(f(u + .02) - f(u - .02)); L.append(('LunaO', 0, f(u) + d*.55, lleva(Y, d) @ ry(9*t), V(.55, .75, .55)*nace(u, .2, .15)))
    x = c + Y*.55; golpe(L, t, ts, x, 0, 'DestO', 1.6); [suelo(L, t, ts + .05*j, c, .2, 1.75 - .35*j, 'OndaO', .5, j) for j in range(2)]; terrones(L, t, ts, c, 20, 2.8, 2, 3.4); humareda(L, t, ts, c + Y*.05, 9, 1.3, .7, 'Polvo', .34, 3, .35); chispas(L, t, ts, x, 14, 1.3, 3, v=2.4)
    lu.append((x, 'F', 2.8*nace((t - ts + .02)/.4, .08, .8))); return fin(L, lu, sale=.10, pega=[ts], fuerte=True, mueve=(0, ts, D), sube=1.6)
def codazo(t, C):
    L, lu = [], []; ts = .20; p, h = C.pecho(), C.hacia(); golpe(L, t, ts, p, 0, 'DestB', 1.25); [anillo(L, t, ts + .03*j, p, h, .15, 1.05 - .25*j, 'OndaB', .34, j, .5 + .6*j) for j in range(3)]; chispas(L, t, ts, p, 12, 1.2, 1, 'ChispaB', v=2.2); chispas(L, t, ts, p, 8, 1.1, 2)
    for j in range(5): u = (t - ts - .01*j)/.24; g = TAU*j/5; s = cara_a(h) @ V(math.cos(g), math.sin(g), 0); 0 < u < 1 and L.append(('EstB', j, p + s*.22 + h*(.2 + 1.5*sale_(u)), lleva(Z, h), V(2, 2, .9)*nace(u, .1, .6)))
    suelo(L, t, ts + .06, C.bl[0], .2, 1.0, 'OndaB', .4, 9); humareda(L, t, ts + .05, C.bl[0] + Y*.05, 5, .7, .5, 'Polvo', .24, 1, .2); lu.append((p, 'H', 2.0*nace((t - ts)/.25, .1, .8))); return fin(L, lu, sale=ts, pega=[ts])
CIEN = tuple(.20 + .12*i for i in range(8))
def cien_golpes(t, C):
    """Ocho entran, pero se ven cien: una lluvia de puños fantasma, y el último es uno solo, gigante."""
    L, lu, p, h, s = _serie(t, C, CIEN[:-1], 1.05, 'cg')
    for i in range(34):
        q = azar('cf', i); tp = .20 + .80*i/34; pu_vuela(L, t, tp, h*.45 + s*q.uniform(-.7, .7) + Y*q.uniform(.55, 1.65), p + s*q.uniform(-.45, .45) + Y*q.uniform(-.5, .55), 40 + i, q.uniform(.45, .8), .12)
    tp = CIEN[-1]; pu_vuela(L, t, tp, h*.5 + Y*1.1, p, 99, 2.3, .11); golpe(L, t, tp, p, 99, 'DestO', 1.7); [anillo(L, t, tp + .04*j, p, h, .2, 1.4 - .3*j, 'OndaO', .4, 60 + j, .6 + .6*j) for j in range(3)]; chispas(L, t, tp, p, 18, 1.4, 99, v=2.8); suelo(L, t, tp, C.bl[0], .2, 1.5, 'OndaO', .5, 98); lu.append((p, 'F', 2.8*nace((t - tp)/.35, .08, .8))); return fin(L, lu, sale=.20, pega=list(CIEN))
DRV, DRL = .82, 10.0                                                                                                    # lo que demora el dragón en recorrer sus diez bloques
def dr_cola(s, t): return V(.62*math.sin(1.25*s - 5.0*t)*min(1, s/1.5), 1.15 + .42*math.sin(1.05*s - 4.2*t + 1.1)*min(1, s/1.5), s)       # por dónde va su cuerpo: s, bloques desde el gato
def puno_del_dragon(t, C):
    """Del puño sale un dragón chino, largo como la calle: atraviesa a todos los que están en la línea y se deshace en chispas."""
    L, lu = [], []; ts = .20; h = C.hacia(); F_ = cara_a(h); w = t - ts; ca = 1.0 + (DRL - 1.0)*suave(w/DRV)**.92 if w > 0 else 0; k = suave(w/.10)*(1 - suave((w - DRV - .12)/.30)); P = lambda s: F_ @ dr_cola(s, t); D = lambda s: uni(P(s + .05) - P(s - .05))
    golpe(L, t, ts, F_ @ V(0, 1.15, 1.0), 0, 'DestO', 1.6); [anillo(L, t, ts + .06*j, F_ @ V(0, 1.15, .9), h, .2, 1.5 - .3*j, 'OndaO', .45, j, .4 + .7*j) for j in range(3)]; suelo(L, t, ts, O_, .3, 2.2, 'OndaO', .6, 0); terrones(L, t, ts, O_, 12, 2.4, 1); e = 1.25
    if w > 0 and k > .01:
        L.append(('DrCab', 0, P(ca), lleva_y(D(ca)) @ rx(.10*math.sin(16*t)), e*1.35*k)); n = 13
        for i in range(n):
            s = ca - .52 - .47*i
            if s < .55: break
            r = (1.0 + .10*math.sin(math.pi*min(1, i/5)) - .55*max(0, (i - 6)/7))*k; L.append(('DrTr', i, P(s), lleva_y(D(s)), V(r, r, 1.06)*e))
            if i in (2, 7): [L.append(('DrPa', i*2 + (sg > 0), P(s) + lleva_y(D(s)) @ V(sg*.20, -.10, 0)*e, lleva_y(D(s)) @ rx(.5*math.sin(11*t + sg + i)), V(sg*1.0, 1, 1)*e*k)) for sg in (1, -1)]
        else: s = ca - .52 - .47*n; L.append(('DrCola', 0, P(s), lleva_y(D(s)), e*k))
        for i in range(8): u = (t*3 + i/8) % 1.0; s = max(.6, ca - 6*u); L.append(('EstO', i, P(s) + F_ @ V(math.cos(2.4*i)*.45, math.sin(2.4*i)*.45, 0), lleva(Z, D(s)), V(3.2, 3.2, 1.3)*k*nace(u, .15, .5)))
    for i in range(30):
        q = azar('dg', i); s = .8 + 9.4*i/30; t0 = ts + DRV*(s - 1)/9.0; chispas(L, t, max(ts, t0), F_ @ V(q.uniform(-.7, .7), 1.1 + q.uniform(-.5, .6), s), 2, 1.3, 40 + i, dura=.7)
    for i in range(9): s = 1.2 + 1.05*i; suelo(L, t, ts + DRV*(s - 1)/9.0, h*s, .2, .85, 'OndaO', .45, 10 + i)
    pe = [ts + max(.02, DRV*(float(np.linalg.norm(b)) - 1)/9.0) for b in C.bl]; [(golpe(L, t, tp, C.pecho(i), 20 + i, 'DestO', 1.5), chispas(L, t, tp, C.pecho(i), 12, 1.3, 80 + i, v=2.4)) for i, tp in enumerate(pe)]; lu.append((P(max(1, ca)), 'F', 3.0*k)); return fin(L, lu, sale=ts, pega=pe, fuerte=True)
def lleva_y(d):
    """Mira hacia d sin torcerse: la cresta siempre para arriba."""
    d = uni(d); s = uni(np.cross(Y, d)); return np.column_stack([s, np.cross(d, s), d])

# ------------------------------------------------------------------------------ Viento
def torbellino(t, C):
    R = 3.0; L, lu = [], []; k = suave((t - .15)/.20)*(1 - suave((t - 1.95)/.30)); vientos(L, t, k, O_, R, 1.7, 21, 6.5, 1.5, 0, .25, .62); vientos(L, t, k, O_, .95, 1.9, 7, 11, 1.2, 40); hojas(L, t, k, O_, R*.72, 1.9, 20, 5.5, 0, .2, C.ella, .6); pe = [.20, .70, 1.20, 1.70]
    for j, tp in enumerate(pe):
        u = (t - tp)/.5; 0 < u < 1 and L.append(('OndaB', j, Y*.03, ry(-3*t), V(1, 1, 1)*(R*(1 - .80*sale_(u)))*V(1, 1.2, 1)*(1 if u < .85 else 1 - suave((u - .85)/.15)*.99))); lu.append((Y*1.0, 'H', 1.4*nace(u, .12, .7)))         # los aros se cierran: atrae
        for i in C.cerca(R): golpe(L, t, tp, C.pecho(i), j*5 + i, 'DestB', .75); chispas(L, t, tp, C.pecho(i), 4, .9, 30 + j*5 + i, 'ChispaB')
    for i in range(8): u = (t*1.4 + i/8) % 1.0; g = -(TAU*i/8 + 4*t); k > .01 and L.append(('Polvo', i, V(math.cos(g), 0, math.sin(g))*R*(1 - .6*u) + Y*.08, ry(g), .20*k*nace(u, .25, .4)))
    return fin(L, lu, sale=.20, pega=pe)
def paso_del_viento(t, C):
    """Donde estaba queda él mismo, de aire; y otro más allá, y otro más."""
    L, lu = [], []; h = C.hacia(); F_ = cara_a(h); D = 6.0; T0, T1 = .05, .55
    for i, z in enumerate((0, 1.5, 3.0, 4.5)): t0 = T0 + (T1 - T0)*z/D; w = t - t0 - .03; k = suave(w/.05)*(1 - suave((w - .22)/.38)); w > 0 and k > .01 and L.append(('Copia' + 'AB'[i % 2], i, h*z + Y*.10*(1 - k), F_, V(k**.5, 1, .35 + .65*k)*(.80 + .20*k)))
    ca = D*suave((t - T0)/(T1 - T0))
    for i in range(14): q = azar('pv', i); u = (t - T0 - .30*i/14)/.34; z = D*(.3*i/14/(T1 - T0)) + 1.6*u; 0 < u < 1 and L.append(('EstB', i, F_ @ V(q.uniform(-.55, .55), q.uniform(.25, 1.8), z), F_, V(1.8, 1.8, 1.5)*nace(u, .2, .5)))
    for i in range(12): q = azar('ph', i); u = (t - T0 - .35*i/12)/.8; 0 < u < 1 and L.append((('Hoja2' if C.ella else 'Hoja0') if i % 3 else 'Hoja1', i, F_ @ V(q.uniform(-.7, .7), .2 + 1.3*q.random() + .35*math.sin(5*u), D*i/12 + .9*u), ry(6*u + i) @ rx(9*u), 1.4*nace(u, .12, .4)))
    suelo(L, t, T0, O_, .2, 1.1, 'OndaB', .4, 0); suelo(L, t, T1 - .03, h*D, .2, 1.2, 'OndaB', .45, 1); lu.append((h*ca + Y, 'H', 1.2*nace((t - T0)/.7, .15, .6))); return fin(L, lu, sale=T0, pega=[], mueve=(T0, T1, D))
def palmada_de_aire(t, C):
    """Una zarpa de aire tan grande como él, que se lleva todo por delante."""
    L, lu = [], []; ts, D, T = .20, 6.0, .42; h = C.hacia(); F_ = cara_a(h); u = (t - ts)/T; x = lambda v: h*(.9 + (D - .9)*v) + Y*1.05; golpe(L, t, ts, x(0), 0, 'DestB', 1.0)
    if 0 < u < 1.25: v = min(1, sale_(min(1, u))*.55 + min(1, u)*.45); L.append(('ZarpaB', 0, x(v), F_, 1.75*(.55 + .45*suave(u*4))*(1 - suave((u - .95)/.30)))); [L.append(('EstB', j, x(v) + F_ @ V(math.cos(1.05*j)*.62, math.sin(1.05*j)*.62, -.1), F_, V(2.4, 2.4, 1.5)*nace(min(.99, u/1.25), .15, .4))) for j in range(6)]
    for j in range(6): anillo(L, t, ts + T*j/6*.9, x(j/6), h, .25, 1.0 + .05*j, 'OndaB', .36, j, .25)
    for i in range(14): q = azar('pa', i); w = (t - ts - .02*i)/.75; 0 < w < 1 and L.append((('Hoja2' if C.ella else 'Hoja0') if i % 3 else 'Hoja1', i, F_ @ V(q.uniform(-.8, .8)*(.5 + w), .3 + 1.5*q.random() - .3*w*w, .8 + 5.6*sale_(w)*q.uniform(.6, 1.05)), ry(9*w + i) @ rx(12*w), 1.5*nace(w, .1, .4)))
    humareda(L, t, ts, h*1.0 + Y*.05, 6, .8, .6, 'Polvo', .22, 2, .1); pe = [ts + T*max(.02, float(np.linalg.norm(b)) - .9)/(D - .9) for b in C.bl]; [(golpe(L, t, tp, C.pecho(i), 5 + i, 'DestB', .9), chispas(L, t, tp, C.pecho(i), 7, 1.0, 9 + i, 'ChispaB')) for i, tp in enumerate(pe)]; lu.append((x(.4), 'H', 1.8*nace((t - ts)/.4, .1, .7))); return fin(L, lu, sale=ts, pega=pe)
def remolino(t, C):
    """Barre a ras de suelo y el viento sube en espiral con todo lo que encontró en el piso."""
    R = 3.0; L, lu = [], []; k = suave((t - .15)/.15)*(1 - suave((t - 1.62)/.30)); pe = [.20, .60, 1.00, 1.40]; al = mz(.35, 2.6, suave((t - .3)/1.0)); vientos(L, t, k, O_, R, al, 24, 5.0, 1.35, 0, -.25); hojas(L, t, k, O_, R*.85, al, 26, 4.2, 0, -.15, C.ella, .7)
    corte(L, t, .16, Y*.16, cara_a(C.hacia()) @ rx(math.pi/2), 1.5, 'LunaB', 0, .3); corte(L, t, .36, Y*.20, cara_a(-C.hacia()) @ rx(math.pi/2), 1.7, 'LunaB', 1, .3)
    for j, tp in enumerate(pe):
        suelo(L, t, tp, O_, .5, R, 'OndaB', .55, j); terrones(L, t, tp, O_, 8, 3.0, j, 2.0); lu.append((Y*.8, 'H', 1.3*nace((t - tp)/.4, .12, .7)))
        for i in C.cerca(R): golpe(L, t, tp, C.pecho(i), j*5 + i, 'DestB', .75); chispas(L, t, tp, C.pecho(i), 4, .9, 30 + j*5 + i, 'ChispaB')
    for i in range(12): u = (t*1.1 + i/12) % 1.0; g = -(TAU*i/12 + 4.5*t); k > .01 and L.append(('Polvo', i, V(math.cos(g), 0, math.sin(g))*R*(.55 + .4*u) + Y*(.06 + .4*u), ry(g), .26*k*nace(u, .25, .4)))
    return fin(L, lu, sale=.20, pega=pe)
def tornado(t, C):
    """Un tornado de cuatro bloques de alto que camina diez, con hojas, tierra y todo el que se le cruza."""
    L, lu = [], []; ts, D, T = .20, 10.0, 1.30; h = C.hacia(); w = t - ts; z = 1.0 + (D - 1.0)*min(1, max(0, w)/T); k = suave(w/.22)*(1 - suave((w - T - .05)/.40)); c = h*z; H = 4.0
    if w > 0 and k > .01:
        for i in range(30):
            u = i/30; y = H*u; r = (.32 + 1.35*u**1.25)*k; co = c + V(math.sin(3.2*t + 2.2*u)*.26*u, 0, math.cos(2.7*t + 2.0*u)*.22*u) - h*.75*u*u; L.append((f'Hebra{i % 3}', i, co + Y*(y*(.15 + .85*k) + .05), ry(-(13 - 6*u)*t - 2.1*i) @ rx(.10), V(r, (1.0 + .8*u)*k, r)))
        for i in range(9): u = i/9; g = -(9*t + TAU*i/9*2); r = .45 + 1.1*u; L.append(('Nube', i, c + V(math.cos(g)*r*.55, .25 + H*.92*u, math.sin(g)*r*.55) - h*.75*u*u, ry(g), (.26 + .40*u)*k))
        hojas(L, t, k, c, 1.6, H*.95, 24, 9.0, 0, .72, C.ella, .8)
        for i in range(12): u = (t*1.6 + i/12) % 1.0; g = -(8*t + 2.4*i); L.append(('Terron', 80 + i, c + V(math.cos(g), 0, math.sin(g))*(.5 + .8*u) + Y*(2.2*u), ry(g), 2.0*k*nace(u, .15, .4)))
        for i in range(8): u = (t*2.2 + i/8) % 1.0; g = 2.4*i; L.append(('Polvo', i, c + V(math.cos(g), 0, math.sin(g))*(.3 + 1.0*u) + Y*.08, ry(g), .34*k*nace(u, .2, .5)))
    for j in range(8): s = 1.0 + 1.15*j; suelo(L, t, ts + T*(s - 1)/9.0, h*s, .3, 1.4, 'OndaB', .5, j)
    golpe(L, t, ts, h*.9 + Y*1.1, 0, 'DestB', 1.2); pe = [ts + T*max(.03, float(np.linalg.norm(b)) - 1.0)/(D - 1.0) for b in C.bl]; [golpe(L, t, tp, C.pecho(i), 5 + i, 'DestB', 1.2) for i, tp in enumerate(pe)]; lu.append((c + Y*1.5, 'H', 1.6*k)); return fin(L, lu, sale=ts, pega=pe, fuerte=True, lanza=1.0)

# ------------------------------------------------------------------------------ Chi
def meditacion(t, C):
    L, lu = [], []; k = suave((t - .25)/.30)*(1 - suave((t - 2.12)/.28))
    if k > .01:
        L += [('Loto', 0, Y*(.14 + .05*math.sin(3.3*(t - .3))), ry(.5*t), V(k, .35 + .65*k, k)*.98), ('PisoC', 0, Y*.008, ry(-.6*t), V(1, 1, 1)*1.45*k), ('HazC', 0, O_, I3, V(.95*k, 2.5, .95*k)*(1 + .05*math.sin(6*t)))]
        for i in range(8): g = 1.7*t + TAU*i/8; L.append(('Perla', i, V(math.cos(g)*.92, 1.05 + .32*math.sin(2*g + i), math.sin(g)*.92), I3, 1.25*k*(1 + .2*math.sin(7*t + i))))
        for i in range(16): q = azar('me', i); u = (t*.75 + i/16) % 1.0; g = 2.4*i + 1.5*u; r = q.uniform(.4, 1.2); L.append(('Cruz' if i % 4 == 0 else 'ChispaC', i, V(math.cos(g)*r, .15 + 2.1*u, math.sin(g)*r), ry(3*u + i) if i % 4 == 0 else lleva(Z, Y), 1.25*k*nace(u, .15, .4)))
    [suelo(L, t, .45 + .5*j, O_, .4, 1.9, 'OndaC', .8, j) for j in range(4)]; lu.append((Y*.6, 'A', 1.6*k*(1 + .15*math.sin(6*t)))); return fin(L, lu, sale=.20, pega=[])
def palma_interior(t, C):
    """La zarpa de chi entra por el pecho y sale por la espalda, sin tocar la armadura."""
    L, lu = [], []; ts = .20; p, h = C.pecho(), C.hacia(); F_ = cara_a(h); u = (t - ts + .05)/.55; a = h*.95 + Y*1.12
    if 0 < u < 1: v = sale_(u); x = a + (p + h*1.7 - a)*v; e = (.55 + 1.15*v)*nace(u, .12, .45); L.append(('ZarpaC', 0, x, F_, e)); [L.append(('EstC', j, x - h*.1 + F_ @ V(math.cos(1.26*j), math.sin(1.26*j), 0)*.33*e, F_, V(2.4, 2.4, 1.5*v + .1)*nace(u, .15, .5))) for j in range(5)]
    golpe(L, t, ts, p, 0, 'DestC', 1.15); [anillo(L, t, ts + .07*j, p + h*.35*j, h, .15, 1.0 - .12*j, 'OndaC', .42, j, .3) for j in range(4)]; chispas(L, t, ts, p, 12, 1.2, 1, 'ChispaC', v=2.0); chispas(L, t, ts + .08, p + h*.5, 12, 1.2, 2, 'ChispaC', v=2.4); lu.append((p, 'A', 2.4*nace((t - ts + .02)/.4, .1, .7))); return fin(L, lu, sale=ts, pega=[ts])
def toque_vital(t, C):
    """Un hilo de perlas de luz va de sus dedos al compañero, y a los pies del compañero se abre un loto."""
    L, lu = [], []; ts = .20; b = C.bl[0]; p, h = C.pecho(), C.hacia(); a = h*.95 + Y*1.2; T = .22 + .03*float(np.linalg.norm(b)); golpe(L, t, ts, a, 0, 'DestC', .55)
    for i in range(10): u = (t - ts - .035*i)/T; 0 < u < 1 and L.append(('Perla', i, a + (p - a)*u + Y*(.55*4*u*(1 - u)*.6) + cara_a(h) @ X*(.16*math.sin(6*u + 2.1*i)), I3, 1.5*(1 - .05*i)*nace(u, .1, .15)))
    tb = ts + T; w = t - tb; k = suave(w/.22)*(1 - suave((w - .95)/.35))
    if w > 0 and k > .01:
        L += [('Loto', 0, b + Y*.03, ry(.8*t), V(k, .3 + .7*k, k)*.85), ('PisoC', 0, b + Y*.008, ry(-.8*t), V(1, 1, 1)*1.05*k), ('HazC', 0, b, I3, V(.6*k, 2.2, .6*k))]
        for i in range(14): u = (w*1.1 + i/14) % 1.0; g = 2.4*i + 5*u; L.append(('Cruz' if i % 2 else 'Perla', 20 + i, b + V(math.cos(g)*.55, .1 + 1.9*u, math.sin(g)*.55), ry(4*u + i), (1.3 if i % 2 else .9)*k*nace(u, .15, .35)))
    golpe(L, t, tb, p, 1, 'DestC', .9); suelo(L, t, tb, b, .2, 1.4, 'OndaC', .6, 0); lu.append((p, 'A', 2.0*k)); return fin(L, lu, sale=ts, pega=[], cura=[tb])
def explosion_de_chi(t, C):
    """Todo el chi se le junta en el pecho y a los 0,60 revienta en una cúpula con zarpas en todas direcciones."""
    ts, R = .60, 3.5; L, lu = [], []; c = Y*1.0
    for i in range(26): q = azar('ex', i); u = (t - .02 - .22*q.random())/.40; d = uni(V(math.cos(2.4*i), q.uniform(-.5, .9), math.sin(2.4*i))); 0 < u < 1 and L.append(('EstC' if i % 2 else 'Perla', i, c + d*2.0*(1 - suave(u)), lleva(Z, -d), (1.6 if i % 2 else 1.1)*nace(u, .25, .15)))
    u = (t - .05)/.56; 0 < u < 1 and L.append(('DestC', 90, c, ry(7*t), .40*suave(u)*(1 + .15*math.sin(40*t)))); golpe(L, t, ts, c, 0, 'DestC', 2.6); w = t - ts; u = w/.55
    if 0 < u < 1: L.append(('Domo', 0, Y*.02, ry(1.2*u), V(1, .80, 1)*(.4 + (R - .4)*sale_(u))*1.0)) if u < .8 else None
    [suelo(L, t, ts + .06*j, O_, .3, R*(1 - .16*j), 'OndaC', .6, j) for j in range(3)]
    for i in range(8): g = TAU*i/8 + .2; d = V(math.sin(g), 0, math.cos(g)); v = (w - .01*(i % 2))/.50; 0 < v < 1 and (L.append(('ZarpaC', i, d*(.6 + (R - .7)*sale_(v)) + Y*(.75 + .1*math.sin(3*v)), cara_a(d), 1.05*nace(v, .12, .4))), L.append(('EstC', 40 + i, d*(.4 + (R - .8)*sale_(v)) + Y*.75, cara_a(d), V(4, 4, 1.4)*nace(v, .12, .5))))
    for i in range(16): q = azar('ep', i); v = w/q.uniform(.7, 1.1); g = 2.4*i; 0 < v < 1 and L.append(('Petalo', i, V(math.cos(g), 0, math.sin(g))*R*q.uniform(.4, .95)*sale_(v) + Y*(.9 + 1.0*v - 1.6*v*v), ry(g + 4*v) @ rx(5*v), 1.25*nace(v, .1, .4)))
    terrones(L, t, ts, O_, 16, 4.0, 1, 3.2); pe = [ts + .03]*len(C.cerca(R)) or [ts]; [(golpe(L, t, ts + .06, C.pecho(i), 5 + i, 'DestC', .9), chispas(L, t, ts + .06, C.pecho(i), 7, 1.0, 9 + i, 'ChispaC')) for i in C.cerca(R)]; lu.append((c, 'A', 3.4*nace((t - ts + .02)/.5, .08, .8))); return fin(L, lu, sale=ts, pega=pe, fuerte=True)
PALM = tuple(.20 + .25*i for i in range(6))
def mil_palmas(t, C):
    """El cielo se llena de zarpas: seis tandas que caen sobre el círculo, y la última es una sola, del tamaño del área."""
    L, lu = [], []; R = 3.0; h = C.hacia(); c = h*float(np.linalg.norm(C.bl[0])); k = suave((t - .05)/.2)*(1 - suave((t - 1.75)/.35)); k > .01 and L.extend([('PisoC', 0, c + Y*.010, ry(.6*t), V(1, 1, 1)*R*k), ('HazC', 0, c, I3, V(R*.96, 1.1, R*.96)*k)]); ab = rx(math.pi/2)
    for j, tp in enumerate(PALM[:-1]):
        for n in range(7):
            q = azar('mp', j, n); g = TAU*n/7 + 1.3*j + q.uniform(-.3, .3); r = R*(.18 if n == 0 else q.uniform(.45, .88)); b = c + V(math.cos(g), 0, math.sin(g))*r; t1 = tp + .16*(n/7); w = t - t1 + .17
            if 0 < w < .40: v = min(1, w/.17); y = 4.4*(1 - v*v) + .22; L.append(('ZarpaC', j*8 + n, b + Y*y, ry(g) @ ab, q.uniform(1.0, 1.35)*suave(w/.05)*V(1, 1, 1 if w < .17 else .45)*(1 - suave((w - .24)/.15)))); w < .2 and L.append(('EstC', j*8 + n, b + Y*(y - .1), lleva(Z, -Y), V(6, 6, 2.0)*nace(w/.2, .2, .3)))
            suelo(L, t, t1, b, .15, .85, 'OndaC', .32, 10 + j*8 + n); 0 < t - t1 < .55 and L.append(('Huella', j*8 + n, b + Y*.012, ry(g), q.uniform(1.05, 1.35)*(1 - suave((t - t1 - .3)/.25)))); golpe(L, t, t1, b + Y*.25, j*8 + n, 'DestC', .5)
        lu.append((c + Y*1.0, 'A', 1.6*nace((t - tp)/.22, .12, .7))); [golpe(L, t, tp, C.pecho(i), 60 + j*4 + i, 'DestC', .8) for i in range(len(C.bl))]
    tp = PALM[-1]; w = t - tp + .24
    if 0 < w < .85: v = min(1, w/.24); L.append(('ZarpaC', 99, c + Y*(6.5*(1 - v*v) + .35), cara_a(h) @ ab, 5.2*suave(w/.08)*V(1, 1, 1 if w < .24 else .55)*(1 - suave((w - .40)/.16))))
    0 < t - tp - .05 < .78 and L.append(('Huella', 99, c + Y*.03, cara_a(h), V(5.4, 2, 5.4)*(1 - suave((t - tp - .55)/.25))))
    [suelo(L, t, tp + .07*j, c, .5, R*(1.15 - .15*j), 'OndaC', .6, 90 + j) for j in range(3)]; golpe(L, t, tp, c + Y*.6, 99, 'DestC', 3.0); terrones(L, t, tp, c, 24, 4.2, 5, 3.6); chispas(L, t, tp, c + Y*.5, 22, 1.5, 99, 'ChispaC', v=3.4, dura=.7); lu.append((c + Y, 'A', 3.4*nace((t - tp)/.5, .07, .8))); return fin(L, lu, sale=.20, pega=list(PALM), fuerte=True)
TODOS = dict(Rafaga_de_punos=(rafaga_de_punos, 1.1), Patada_voladora=(patada_voladora, 1.3), Codazo=(codazo, .8), Cien_golpes=(cien_golpes, 1.7), Puno_del_dragon=(puno_del_dragon, 1.9), Torbellino=(torbellino, 2.4), Paso_del_viento=(paso_del_viento, 1.3), Palmada_de_aire=(palmada_de_aire, 1.2), Remolino=(remolino, 2.1), Tornado=(tornado, 2.1), Meditacion=(meditacion, 2.7), Palma_interior=(palma_interior, 1.0), Toque_vital=(toque_vital, 2.0), Explosion_de_chi=(explosion_de_chi, 1.7), Mil_palmas=(mil_palmas, 2.5))
if __name__ == '__main__':
    m = mallas(); print(len(m.piezas), 'piezas', sum(len(c[0]) - 2 for q in m.piezas.values() for c in q['caras']), 'triángulos'); print({n: sum(len(c[0]) - 2 for c in q['caras']) for n, q in m.piezas.items()})
    for n, (f, T) in TODOS.items(): C = De(blancos=((0, 1.8, 1.2), (1.2, 2.2, 1.0), (-1.2, 2.0, 1.0))); mx = max(len(f(T*i/60, C)[0]) for i in range(61)); print(n, 'hasta', mx, 'piezas a la vez')
