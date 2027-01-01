"""Los quince tiros del Beagle rastreador: las piezas. Cómo se mueven está en beagle_tiros.py, que lo usan igual la película y el juego.

    python3 herramientas/beagle_disparos.py            # dice cuántos triángulos tiene cada pieza

Medidas en bloques. Todo es suyo: el fogonazo con forma de hoja de roble o de rosa que se abre, anillos de humo, hojas de otoño y bellotas en él, pétalos y rosas con espinas en ella, la brújula que
huele y el sabueso de estrellas. Él tira en ámbar con luz de hoja nueva; ella en coral con turquesa. Lo del cielo (las estrellas) es celeste en los dos, y el láser, rojo.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beagle_formas as F, beagle_ropa as BR, esfinge as G
from prismas import *
from bipedo import rx, ry, rz, lleva, suave, I3
from raton_ladron import bola
from esfinge_hechizos import onda, destello, lengua
from angora2_milagros import haz, placa, banda, raya, ico
X, Y, Z, B, TAU, O = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), V(1, 1, 1), 2*math.pi, V(0, 0, 0)

# ------------------------------------------------------------------------------ los colores: (cómo, color, fuerza o segunda luz, alfa). luz: brilla entera; mate: con sombra; velo: se ve a través; suma: aclara lo de atrás
def tabla(ella=False):
    c = (lambda a, b: b) if ella else (lambda a, b: a); pinta = lambda e=.0: ('mate', (.62, .62, .62), (e, e, e))          # las pintadas llevan su color en cada punta
    return dict(
        FueO=('luz', c((.52, .050, .004), (.46, .012, .050)), 1.0), Fue=('luz', c((1.0, .30, .018), (1.0, .125, .150)), 1.20), FueL=('luz', c((1.0, .76, .20), (1.0, .60, .42)), 1.50),
        BruO=('luz', c((.030, .30, .020), (.008, .27, .25)), 1.0), Bru=('luz', c((.26, .92, .075), (.05, .90, .74)), 1.14), BruL=('luz', c((.80, 1.0, .42), (.62, 1.0, .90)), 1.46),
        EspO=('luz', (.030, .16, .62), 1.0), Esp=('luz', (.11, .52, 1.0), 1.18), EspL=('luz', (.62, .93, 1.0), 1.50), RojO=('luz', (.34, .002, .006), 1.0), Roj=('luz', (1.0, .022, .030), 1.25), RojL=('luz', (1.0, .42, .34), 1.50), Blanco=('luz', (1.0, 1.0, .94), 1.65),
        Pluma=pinta(.010), Flor=pinta(.016), TelaS=pinta(), Madera=pinta(), Metal=pinta(.006), Negro=('mate', (.020, .014, .012), (.004, .002, .001)),
        HumoL=('mate', c((.50, .44, .34), (.60, .44, .41)), c((.15, .125, .090), (.18, .115, .105))), Humo=('mate', c((.36, .30, .225), (.45, .29, .28)), c((.085, .068, .048), (.110, .060, .058))), HumoO=('mate', c((.20, .155, .11), (.27, .155, .16)), c((.040, .029, .020), (.055, .027, .029))),
        VeloN=('velo', (.020, .010, .006), .62), VeloE=('velo', (.10, .42, .92), .36), VeloF=('velo', c((1.0, .34, .03), (1.0, .16, .16)), .34),
        HazF=('suma', c((1.0, .42, .08), (1.0, .22, .20)), .27), HazB=('suma', c((.42, 1.0, .16), (.14, 1.0, .82)), .24), HazE=('suma', (.22, .62, 1.0), .26),
        BordeF=('suma', c((1.0, .46, .10), (1.0, .28, .26)), .60), BordeE=('suma', (.32, .72, 1.0), .60),
        FulgorF=('suma', c((1.0, .42, .08), (1.0, .22, .20)), .30), FulgorB=('suma', c((.42, 1.0, .16), (.14, 1.0, .82)), .27), FulgorE=('suma', (.24, .62, 1.0), .30), FulgorR=('suma', (1.0, .04, .05), .34))
FI = dict(HazF=.42, HazB=.38, HazE=.38, FulgorF=.42, FulgorB=.45, FulgorE=.50, FulgorR=.55, BordeF=.75, BordeE=.75)          # lo que en el juego hace el sombreador y en la película se calcula: cuánto de cada uno queda
def materiales(m, ella=False):
    for n, (k, q, e, *_) in tabla(ella).items():
        if k == 'luz': m.material(n, (.05, .05, .05), emis=q, fuerza=e, rug=.5)
        elif k == 'mate': m.material(n, q, emis=e, fuerza=1.0, rug=.75)
        else: m.material(n, (0, 0, 0), emis=q, fuerza=1.0 if k == 'velo' else e, alfa=e if k == 'velo' else 0.0)
TRES = dict(fF=('FueL', 'Fue', 'FueO'), fB=('BruL', 'Bru', 'BruO'), fE=('EspL', 'Esp', 'EspO'), fR=('RojL', 'Roj', 'RojO'), fH=('HumoL', 'Humo', 'HumoO'))
UMBRAL = dict(fF=.60, fB=.66, fE=.80, fR=.66, fH=.42)
def facetas(m, dir_=uni(V(.25, 1, .45)), b=-.22):
    """Lo que brilla no tiene sombra: a cada cara le toca el tono claro, el del medio o el oscuro según adónde mira. Así se lee la forma."""
    for p in m.piezas.values():
        for c in p['caras']:
            if c[3] in TRES: k = float(c[1] @ dir_); c[3] = TRES[c[3]][0 if k > UMBRAL[c[3]] else 1 if k > b else 2]
def sin_luz(m, n, cambia):
    """Lo que viene de la ropa trae los materiales de la ropa: aquí se cambian por los de los efectos."""
    for c in m.piezas[n]['caras']: c[3] = cambia.get(c[3], c[3])
LUCES = dict(VidV='FueL', VidW='Blanco', VidM='BruL', LuzP='Bru', LuzQ='BruL', LuzO='BruO', Gema='FueL', Hueso='Flor', Pelaje='Flor', TelaP='TelaS')

# ------------------------------------------------------------------------------ las piezas
def rosita(m, c, u, r, hojas=3, gira=0.0):
    """Una rosa de pocas caras: dos vueltas de pétalos, el corazón encendido y sus hojitas."""
    u = uni(u); a, b = marco(u)[:2]; M = [F.petalo_cols(i) for i in range(4)]; dr = lambda t: a*math.cos(t) + b*math.sin(t)
    for i in range(hojas): o = dr(TAU*i/max(1, hojas) + .5 + gira); m.mechon(c + o*r*.3 - u*r*.05, uni(o - u*.1), r*1.15, r*.32, r*.06, rgb('#2f6b3c'), rgb('#8fd070'), arriba=u, mat='Flor', quilla=.5, perfil=((0, .3), (.35, 1), (.7, .7), (1, .04)), jit=.03, jit_p=0)
    for j, (n_, L, w, ab, h) in enumerate(((5, 1.0, .46, 1.9, .0), (4, .80, .40, .80, .08), (3, .66, .30, .28, .12))):
        for i in range(n_): o = dr(TAU*(i + .5*(j % 2))/n_ + gira); m.mechon(c + o*r*.06 + u*r*h, uni(u + o*ab), r*L, r*w, r*.10, M[j][0], M[(j + i) % 4][3], arriba=uni(u*ab - o), dobla=o*r*.20, mat='Flor', quilla=-.3, perfil=((0, .34), (.35, .86), (.68, 1.0), (.90, .74), (1, .30)), jit=.03, jit_p=0)
    bola(m, c + u*r*.42, r*.20, B, 'FueL', n=6, jit=0)
def perro(m, pre, mt, lu, fuego=True):
    """El sabueso, por partes: el cuerpo, la cabeza, la mandíbula, la oreja larga, la pata en dos tramos y la cola parada. Mira a +Z y mide 1 hasta la cruz. De fuego, se deshace en llamas por el lomo; de
    estrellas, es un vidrio celeste con su constelación."""
    p = lambda n: m.pieza(pre + n, (0, 0, 0)); e_ = lambda z, w, h, y, n=10: np.array([V(math.cos(t)*w, y + math.sin(t)*h, z) for t in (TAU*(i + .5)/n for i in range(n))]); ve = mt if fuego else 'VeloE'
    me = lambda c, d, L, w, dob, ar=Y: m.mechon(c, uni(d), L, w, w*.5, B, B, arriba=ar, dobla=dob, mat=mt, quilla=.6, perfil=((0, .7), (.3, 1), (.7, .52), (1, 0)), jit=0, jit_p=0); pt = lambda q, r: F.estrella(m, q, X, Y, r, 'Blanco') if not fuego else None; hi = lambda *P: m.tubo([np.asarray(q, float) for q in P], [.016]*len(P), B, 'EspL', n=4, jit=0, jit_p=0) if not fuego else None
    p('T'); m.loft([e_(-.56, .10, .11, .01), e_(-.46, .175, .185, .00), e_(-.24, .165, .165, .02), e_(.04, .200, .210, -.02), e_(.28, .220, .255, -.05), e_(.44, .175, .225, .02), e_(.56, .125, .155, .12)], B, ve, jit=0, jit_p=0)
    if fuego:                                                                                                           # el lomo arde con llamas anchas, no con púas
        for i, (z, y, L, a) in enumerate(((.40, .20, .50, .75), (.18, .19, .62, .60), (-.06, .17, .56, .55), (-.30, .16, .48, .55), (-.48, .13, .36, .5))): lengua(m, V(0, y - .04, z), V(0, a, -1), L, .15, V(0, .24, -.05), X, cols=('Blanco', 'FueL', 'Fue'), n=4, ese=.06, fase=i); [lengua(m, V(s*.12, y - .09, z - .05), V(s*.5, a*.7, -1), L*.70, .09, V(0, .16, 0), X, cols=('FueL', 'Fue', 'FueO'), n=4, ese=.05, fase=i + 1) for s in (1, -1) if i % 2 == 0]
        m.loft([e_(.10, .10, .05, -.225, 8), e_(.30, .15, .08, -.245, 8), e_(.47, .12, .13, -.10, 8), e_(.56, .07, .09, .06, 8)], B, 'FueL', jit=0, jit_p=0)          # la pechera clara
    else: q = [(0, .13, .54), (0, -.02, .30), (0, .16, .06), (0, .12, -.24), (0, .10, -.52)]; hi(*q); hi(q[1], (0, -.26, .30)); [pt(V(*z), r) for z, r in zip(q, (.085, .070, .060, .085, .070))]; pt(V(0, -.26, .30), .06)
    p('C'); m.loft([e_(-.12, .12, .13, -.01), e_(-.02, .195, .185, .03), e_(.10, .200, .190, .050), e_(.19, .160, .155, .030), e_(.225, .118, .112, -.018)], B, ve, jit=0, jit_p=0); m.loft([e_(.18, .110, .100, -.020), e_(.25, .116, .102, -.030), e_(.36, .114, .096, -.036), e_(.415, .090, .078, -.030), e_(.435, .050, .046, -.020)], B, 'FueL' if fuego else ve, jit=0, jit_p=0); m.gema(V(0, .018, .425), uni(V(0, .45, 1)), .052, .036, B, 'Negro' if fuego else 'Blanco', n=7)
    for s in (1, -1):
        m.gema(V(s*.098, .078, .172), uni(V(s*.50, .25, .8)), .056, .026, B, lu, n=8); m.gema(V(s*.100, .080, .192), uni(V(s*.45, .25, .8)), .030, .020, B, 'Negro' if fuego else 'Blanco', n=6); [m.gema(V(s*(.052 + .05*(.37 - z)), -.100 - L*.4, z), -Y, .015, L*.62, B, 'Blanco', n=4) for z, L in ((.375, .070), (.315, .038))]
        if fuego: m.mechon(V(s*.05, .135, .150), uni(V(s*1, .25, .1)), .11, .024, .016, B, B, arriba=Z, mat='FueO', quilla=.5, perfil=((0, .6), (.4, 1), (1, .1)), jit=0, jit_p=0)
    if fuego: [lengua(m, V(0, .15, z), V(0, .8, -1), L, .10, V(0, .15, 0), X, cols=('FueL', 'Fue', 'FueO'), n=4, ese=.05, fase=z*9) for z, L in ((.06, .26), (-.06, .30))]
    else: hi((0, .18, .02), (0, .14, .17), (0, .03, .43)); pt(V(0, .18, .02), .085)
    p('M'); m.loft([e_(.00, .115, .042, -.005, 7), e_(.14, .088, .038, -.015, 7), e_(.24, .078, .032, -.018, 7), e_(.29, .042, .020, -.012, 7)], B, 'FueL' if fuego else 'Esp', jit=0, jit_p=0); [m.gema(V(s*.052, .020, z), Y, .013, L, B, 'Blanco', n=4) for s in (1, -1) for z, L in ((.255, .050), (.190, .028))]; m.loft([ovalo(V(0, .032 - .25*max(0, z - .20), z), X, Y, a, .013, n=7, p=2) for z, a in ((.06, .03), (.18, .054), (.32, .050), (.39, .020))], B, 'Roj' if fuego else 'EspL', jit=0, jit_p=0)
    p('O')                                                                                                              # la oreja larga: nace arriba y cuelga hacia -Y; la misma para los dos lados
    m.mechon(V(0, .02, 0), -Y, .56, .185, .040, B, B, arriba=X, dobla=V(0, 0, 0), mat='FueO' if fuego else 'VeloE', quilla=.45, perfil=((0, .48), (.25, .80), (.62, 1.0), (.86, .80), (1, .22)), jit=0, jit_p=0)
    if not fuego: hi((0, .02, 0), (0, -.22, .09), (0, -.46, .0)); pt(V(0, -.46, 0), .065)
    p('A'); m.tubo([V(0, .10, 0), V(0, -.06, .015), V(0, -.24, -.01), V(0, -.36, 0)], [.120, .112, .078, .062], B, ve, n=7, jit=0, jit_p=0); hi((0, .05, 0), (0, -.34, 0))
    p('B'); m.tubo([V(0, .02, 0), V(0, -.16, .012), V(0, -.32, 0)], [.066, .058, .054], B, ve, n=6, jit=0, jit_p=0); m.loft([ovalo(V(0, y, .035), X, Z, a, b, n=8, p=2.4, fase=.5) for y, a, b in ((-.27, .064, .068), (-.345, .084, .100), (-.385, .086, .102))], B, 'FueL' if fuego else ve, jit=0, jit_p=0); hi((0, .02, 0), (0, -.34, .03)); pt(V(0, -.35, .03), .060)
    p('K'); P = [V(0, 0, 0), V(0, .20, -.10), V(0, .42, -.13), V(0, .62, -.06)]; m.tubo(P, [.055, .058, .050, .030], B, ve, n=6, jit=0, jit_p=0)
    if fuego: lengua(m, V(0, .50, -.10), V(0, 1, .22), .40, .12, V(0, 0, .15), Z, cols=('FueL', 'Blanco', 'FueL'), n=5, ese=.06); lengua(m, V(0, .26, -.13), V(0, .8, -1), .28, .08, V(0, .2, 0), X, cols=('FueL', 'Fue', 'FueO'), n=4)
    else: hi(*P); pt(P[-1], .09)
def teja(m, mat, a, b):
    """Un pedazo de arco en el suelo, de 1 de ancho: el filo adelante encendido y la cola que se apaga hacia atrás."""
    U = np.linspace(-.53, .53, 7); f = lambda u, r: V(math.sin(u*.0)*r + u, .012, r - .10*(2*u)**2*0)
    for u0, u1 in zip(U[:-1], U[1:]):
        for r0, r1, mt in ((.10, .30, b), (-.34, .10, a)): q = np.array([V(u0, .012 if mt == a else .03, r0), V(u0, .012 if mt == a else .03, r1), V(u1, .012 if mt == a else .03, r1), V(u1, .012 if mt == a else .03, r0)]); n = m._normal(q); m.cara(q if n[1] > 0 else q[::-1], Y, B, mt)
    for i, x in enumerate((-.40, -.13, .15, .41)): L = (.62, .95, .74, 1.0)[i]; q = np.array([V(x - .075, .012, -.30), V(x + .075, .012, -.30), V(x, .012, -.30 - L)]); n = m._normal(q); m.cara(q if n[1] > 0 else q[::-1], Y, B, a)
def mallas(ella=False):
    antes = dict(G.S); G.S['ella'] = ella
    try:
        with BR.tonos(): return _mallas(ella)
    finally: G.S.clear(); G.S.update(antes)
def _mallas(ella):
    m = Modelo('Disparos', 9); materiales(m, ella); p = lambda n: m.pieza(n, (0, 0, 0)); t_ = F.t_
    [m.material(n, (1, 1, 1)) for n in TRES]; [m.material(n, (1, 1, 1)) for n in LUCES if n not in m.mats]
    # ---- el fogonazo: mira a +Z y mide 1. En él, lenguas con lóbulos de hoja de roble; en ella, una rosa de luz que se abre
    p('Fogon'); bola(m, Z*.10, .17, B, 'Blanco', n=8, jit=0); lengua(m, O, Z, 1.0, .20, V(0, .04, 0), Y, cols=('Blanco', 'FueL', 'Fue'), n=6, ese=.02)
    if ella:
        for j, (n_, ab, L, w, cs) in enumerate(((5, .62, .74, .235, ('FueL', 'Fue')), (5, 1.25, .66, .255, ('Fue', 'FueO')))):
            for i in range(n_): t = TAU*(i + .5*j)/n_; e = V(math.cos(t), math.sin(t), 0); d = uni(Z + e*ab); m.mechon(e*.05, d, L, w, .05, B, B, arriba=uni(Z*.8 - e), dobla=e*.16, mat=cs[0], quilla=.35, perfil=((0, .30), (.35, .86), (.66, 1.0), (.88, .66), (1, .12)), jit=0, jit_p=0); m.mechon(e*.05 - Z*.02, d, L*1.10, w*1.18, .03, B, B, arriba=uni(Z*.8 - e), dobla=e*.17, mat=cs[1], quilla=.20, perfil=((0, .30), (.35, .86), (.66, 1.0), (.88, .70), (1, .08)), jit=0, jit_p=0)
    else:
        for i in range(7):
            t = TAU*i/7 + .2; e = V(math.cos(t), math.sin(t), 0); d = uni(Z + e*(.75, .95)[i % 2]); L = (.80, .62)[i % 2]; lengua(m, e*.04, d, L, .115, e*.06, Z, cols=('FueL', 'Fue', 'FueO'), n=4, ese=.05, fase=i)
            for u, k in ((.34, .36), (.60, .25)): [m.mechon(e*.04 + d*L*u, uni(d + uni(cruz(d, Z))*sg*1.1), k*L*1.1, .055, .040, B, B, arriba=uni(Z*.8 - e), dobla=d*.10, mat='Fue' if u < .5 else 'FueO', quilla=.6, perfil=((0, .8), (.35, 1), (1, .04)), jit=0, jit_p=0) for sg in (1, -1)]
    # ---- lo que vuela: la estela de la bala (la punta en el origen, la cola hacia -Z), el perdigón, la bala maciza, el cartucho y la vaina
    q6 = lambda r, z, n=6: np.array([V(math.cos(TAU*i/n)*r, math.sin(TAU*i/n)*r, z) for i in range(n)])
    for n_, c3 in (('Trazo', ('Blanco', 'FueL', 'Fue')), ('TrazoB', ('Blanco', 'BruL', 'Bru')), ('TrazoE', ('Blanco', 'EspL', 'Esp'))): p(n_); m.loft([q6(.10, .10), q6(.62, .03), q6(1.0, -.04), q6(.92, -.12)], B, c3[0], (True, False), jit=0, jit_p=0); m.loft([q6(.92, -.12), q6(.66, -.40)], B, c3[1], jit=0, jit_p=0); m.loft([q6(.66, -.40), q6(.02, -1.0)], B, c3[2], jit=0, jit_p=0)
    p('Posta'); bola(m, O, .5, B, 'FueL', n=7, jit=0); m.gema(V(0, .12, .30), uni(V(0, .3, 1)), .26, .18, B, 'Blanco', n=6)
    p('Tapon')                                                                                                          # la bala maciza, hacia +Z: una bellota de bronce en él, un pimpollo de bronce en ella
    if ella:
        m.loft([q6(r, z, 10) for z, r in ((-.42, .16), (-.34, .27), (-.05, .31), (.22, .25), (.44, .13), (.58, .02))], B, 'FueL', jit=0, jit_p=0)
        for i in range(5): t = TAU*i/5; e = V(math.cos(t), math.sin(t), 0); m.mechon(e*.16 - Z*.44, uni(Z + e*.34), .78, .17, .05, t_('G1'), t_('G0'), arriba=e, dobla=-e*.22 + V(-e[1], e[0], 0)*.14, mat='Metal', quilla=.4, perfil=((0, .6), (.35, 1.0), (.7, .70), (1, .06)), jit=.02, jit_p=0)
        m.loft([q6(.13, -.54, 8), q6(.20, -.44, 8)], t_('G2'), 'Metal', (True, False), jit=.02)
    else: F.bellota(m, -Z*.40, Z, .36, 'FueL'); sin_luz(m, 'Tapon', {'Madera': 'Metal'}); [c.__setitem__(2, mz(t_('G2'), t_('G0'), F.ac(.45 + .4*c[1][1]))) for c in m.piezas['Tapon']['caras'] if c[3] == 'Metal']
    for i in range(2): p(f'Casquillo{i}'); F.cartucho(m, -Z*.5, Z, .24, .92, i); sin_luz(m, f'Casquillo{i}', {**LUCES, 'VidV': 'Negro'})
    p('Vaina'); m.loft([q6(r, z, 8) for z, r in ((-.5, .19), (-.42, .19), (-.40, .14), (-.34, .14), (-.32, .18), (.46, .17), (.50, .15), (.40, .12))], F.met, 'Metal', (True, True), jit=.02)
    # ---- el humo
    for k in range(3):                                                                                                  # bolas de copos, redondas y con bollos
        p(f'Humo{k}'); az = random.Random(30 + k); C_ = [(uni(V(az.uniform(-1, 1), az.uniform(-.8, 1), az.uniform(-1, 1))), az.uniform(.16, .28)) for _ in range(7)]; bu = lambda v_: v_*(.40 + max(h*max(0.0, 1 - float(np.linalg.norm(v_ - c_))/.85)**.6 for c_, h in C_))
        for t in ico(2) if k == 0 else ico(1): q = np.array([bu(v_) for v_ in t]); n = m._normal(q); m.cara(q, n if n @ sum(t) > 0 else -n, B, 'fH')
    # ---- hojas y pétalos, de 1 de largo, acostados (la cara hacia +Y); y lo que cae entero: la bellota o la rosa
    for i in range(6):
        p(f'Hoja{i}')
        if ella: F.petalo_rosa(m, V(0, -.02, -.44), Z, Y, .92, .40, 68, 100, F.petalo_cols((i*3) % 4), NU=5, NV=5, filo=0, g=.020)
        else: F.hoja(m, -Z*.5, Z, Y, 1.0, .33, F.hoja_cols((5, 3, 1, 4, 2, 5)[i]), (.16, -.14)[i % 2], vena=.016)
        sin_luz(m, f'Hoja{i}', LUCES)
    p('Fruto'); (rosita(m, O, Y, .50, 3) if ella else F.bellota(m, Y*.48, -Y, .40, 'VidV', .12)); sin_luz(m, 'Fruto', LUCES)
    # ---- el fuego del aliento de dragón: mide 1 de alto
    for k in range(2):
        p(f'Llama{k}')
        if ella:                                                                                                        # una rosa que arde: pétalos de fuego alrededor de la llama
            for i in range(5): t = TAU*i/5 + k; e = V(math.cos(t), 0, math.sin(t)); m.mechon(e*.06, uni(Y*(.8 + .2*k) + e*.9), .52, .19, .05, B, B, arriba=uni(Y - e), dobla=e*.16 + Y*.10, mat=('Fue', 'FueO')[i % 2], quilla=.35, perfil=((0, .3), (.35, .86), (.66, 1.0), (.88, .62), (1, .08)), jit=0, jit_p=0)
            lengua(m, O, V(.04, 1, .03), 1.0, .17, V(.10, 0, 0), cols=('Blanco', 'FueL', 'Fue'), fase=k); [lengua(m, V(x, .02, z), V(x*2.2, 1, z*2.2), .66, .10, V(-x, .1, -z), cols=('FueL', 'Fue', 'FueO'), fase=i) for i, (x, z) in enumerate(((.12, .05), (-.10, .08), (.0, -.13)))]
        else:
            lengua(m, O, V(.02, 1, .05), 1.0, .22, V(.12, 0, 0), cols=('Blanco', 'FueL', 'Fue'), fase=k*1.5); [lengua(m, V(x, 0, z), V(x*2.4, 1, z*2.4), L, .13, V(-x, .1, -z), cols=('FueL', 'Fue', 'FueO'), fase=i + k) for i, (x, z, L) in enumerate(((.14, .04, .72), (-.13, .06, .62), (.03, -.14, .78), (.02, .15, .50)))]; [m.gema(V(x, y, z), Y, .035, .07, B, 'FueL', n=4, h2=.05) for x, y, z in ((.20, .74, .05), (-.16, .88, -.04))]
    p('Quemado'); az = random.Random(4); n_ = 26; an = [az.uniform(.80, 1.0) for _ in range(n_)]; [m.cara(np.array([V(0, .012, 0), V(math.sin(TAU*i/n_)*an[i], .012, math.cos(TAU*i/n_)*an[i]), V(math.sin(TAU*(i + 1)/n_)*an[(i + 1) % n_], .012, math.cos(TAU*(i + 1)/n_)*an[(i + 1) % n_])]), Y, B, 'VeloN') for i in range(n_)]
    for i in range(7):
        a = TAU*i/7 + az.uniform(-.2, .2); r, P = .06, []
        while r < .9: P.append(V(math.cos(a)*r, 0, math.sin(a)*r)); r += az.uniform(.16, .28); a += az.uniform(-.3, .3)
        for j, (u, w) in enumerate(zip(P[:-1], P[1:])): e = 1 - j/len(P); raya(m, u, w, .034*e, 'FueO', .016); raya(m, u, w, .014*e, 'Fue', .020)
    # ---- lo que agarra los pies: nace en el origen, sube 1 y se dobla hacia +Z. Raíces de roble con su brote; zarzas con espinas y una rosa
    for k in range(3):
        p(f'Raiz{k}'); P = [V(.10*(k - 1), -.12, -.10), V(.14*(k - 1), .28, -.16), V(-.04*(k - 1), .66, -.02), V(-.12*(k - 1), .92, .26), V(0, .86, .52), V(.05, .66, .56)]
        if ella:
            v0, v1 = rgb('#2f6b3c'), rgb('#7fbf5a'); Q_ = [curva([(i/5, z) for i, z in enumerate(P)], t) for t in np.linspace(0, 1, 15)]; m.tubo(Q_, [mz(.085, .034, i/14) for i in range(15)], lambda u, k_, c, n: mz(v0, v1, F.ac(.35 + .5*n[1])), 'Flor', n=6, jit=.03)
            for i in range(2, 13, 2): d = uni(cruz(Q_[i + 1] - Q_[i], V(math.cos(i*2.1), .2, math.sin(i*2.1)))); m.mechon(Q_[i], uni(d - Y*.25), .17, .040, .030, rgb('#a23245'), rgb('#ffd3c4'), arriba=Y, mat='Flor', quilla=.6, perfil=((0, 1), (.5, .5), (1, 0)), jit=0, jit_p=0)
            rosita(m, Q_[-1], uni(V(0, .5, 1)), .21, 2); [F.hoja(m, Q_[i], uni(V(sg, .4, -.2)), Y, .26, .075, [rgb(h) for h in ('#2f6b3c', '#3f8a49', '#6fb65a', '#9ad277')], .2, forma=F.ROSAL, vena=.006) for i, sg in ((5, 1), (8, -1))]
        else:
            F.rama(m, P, .125, .040, 7, 15); F.rama(m, [P[1], P[1] + V(.20*(1 if k else -1), .20, .06), P[1] + V(.24*(1 if k else -1), .44, .20)], .055, .016, 5, 7); F.rama(m, [V(0, -.05, -.12), V(.22, .06, -.30), V(.34, -.08, -.42)], .070, .020, 5, 7)
            [F.hoja(m, curva([(i/5, z) for i, z in enumerate(P)], t), uni(V(sg, .5, .1)), Y, .30, .095, F.hoja_cols(c_), .2, vena=.007) for t, sg, c_ in ((.45, 1, 1), (.70, -1, 3), (.95, .2, 4))]; F.bellota(m, P[-1], uni(V(0, -1, .15)), .060)
        sin_luz(m, f'Raiz{k}', LUCES)
    # ---- la brújula, parada: mira a +Z y mide 1 de radio. El aro y la rosa van aparte para que giren cada uno por su lado
    for l, a, b_, f in (('B', 'Bru', 'BruL', 'fB'), ('E', 'Esp', 'EspL', 'fE'), ('R', 'Roj', 'RojL', 'fR')):
        L_ = lambda r: [V(math.cos(TAU*i/44)*r, math.sin(TAU*i/44)*r, 0) for i in range(44)]; dr = lambda t, r: V(math.sin(t)*r, math.cos(t)*r, 0)
        p('Brujula' + l); [m.tubo(L_(r) + L_(r)[:2], [w]*46, B, mt, n=4, arriba=Z, jit=0) for r, w, mt in ((1.0, .034, a), (.86, .014, b_))]
        for i in range(24): t = TAU*i/24; o_, L = dr(t, 1), (.17 if i % 6 == 0 else .10 if i % 2 == 0 else .06); placa(m, [(-.016, .865 - L), (.016, .865 - L), (.016, .865), (-.016, .865)], .012, b_ if i % 6 == 0 else a, None, O, V(o_[1], -o_[0], 0), o_)
        for i in range(4): t = TAU*i/4; o_ = dr(t, 1); s_ = V(o_[1], -o_[0], 0); placa(m, [(-.085, 1.03), (.085, 1.03), (0, 1.24)], .020, b_, None, O, s_, o_)
        p('Rosa' + l); F.rosa_vientos(m, O, Z, Y, .66, .42, .115, .095, .075, (B, B), (B, B), mat=f, dos=True); [F.huella(m, Z*.085*e, Z*e, Y, .185, 'Blanco' if l != 'R' else 'RojL', .020) for e in (1, -1)]
    p('Estrella'); F.rosa_vientos(m, O, Z, Y, 1.0, .58, .115, .10, .10, (B, B), (B, B), mat='fE', dos=True); F.rosa_vientos(m, O, Z, Y, .80, .46, .075, .065, .15, (B, B), (B, B), mat='Blanco', dos=True); bola(m, O, .16, B, 'Blanco', n=8, jit=0)          # la bala cegadora: la rosa de los vientos hecha luz
    p('Estrellita'); F.estrella(m, O, Z, Y, 1.0, 'fE'); F.estrella(m, O, Z, Y, .55, 'Blanco')
    p('Huella'); F.huella(m, V(0, .012, 0), Y, Z, 1.0, 'Bru', .030); F.huella(m, V(0, .040, 0), Y, Z, .74, 'BruL', .016)
    # ---- el culatazo: media luna de madera con vetas, acostada, de 1 de radio y con el filo hacia +Z
    p('Tajo'); K = 18; A0 = math.radians(74); an = lambda u: -A0 + 2*A0*u; w_ = lambda u: .40*math.sin(math.pi*min(1, max(0, .03 + .94*u)))**.8; f = lambda u, v: V(math.sin(an(u))*(1 - w_(u)*(1 - v)), 0, math.cos(an(u))*(1 - w_(u)*(1 - v))); U = np.linspace(0, 1, K + 1); L0, L1, L3 = t_('L0'), t_('L1'), t_('L3')
    for a_, b_ in zip(U[:-1], U[1:]):
        for j in range(4):
            v0, v1 = j/4, (j + 1)/4; h = lambda v: .075*math.sin(math.pi*min(1, v*.9 + .05)); col = mz(mz(L3, L1, v1), L0, .5*(.5 + .5*math.sin(9*v1 + 5*a_)))
            for e in (1, -1): q = np.array([f(a_, v0) + Y*e*h(v0), f(a_, v1) + Y*e*h(v1), f(b_, v1) + Y*e*h(v1), f(b_, v0) + Y*e*h(v0)]); n = m._normal(q); m.cara(q if n[1]*e > 0 else q[::-1], n if n[1]*e > 0 else -n, col, 'Madera')
    m.tubo([f(u, 1.0)*1.01 for u in U], [.004 + .034*math.sin(math.pi*u) for u in U], B, 'FueL', n=4, jit=0, jit_p=0); [m.tubo([f(u, v) + Y*.07*math.sin(math.pi*v) for u in U[3:-3]], [.002 + .010*math.sin(math.pi*i/(K - 6)) for i in range(K - 5)], B, 'Fue', n=3, jit=0, jit_p=0) for v in (.45, .72)]
    p('Astilla'); m.loft([np.array([V(x*w, y*w*.6, z) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))]) for z, w in ((-.5, .03), (-.1, .13), (.5, .02))], lambda u, k, c, n: mz(L3, L0, F.ac(.4 + .5*n[1])), 'Madera', jit=.05)
    # ---- los sabuesos
    perro(m, 'Can', 'fF', 'Blanco', True); perro(m, 'Est', 'fE', 'Blanco', False)
    # ---- lo de siempre: ondas, destellos, chispas, aros, rayos, arcos en el suelo
    for l, a, b_, q in (('F', 'Fue', 'FueL', ('Fue', 'FueL', 'Blanco')), ('B', 'Bru', 'BruL', ('Bru', 'BruL', 'Blanco')), ('E', 'Esp', 'EspL', ('Esp', 'EspL', 'Blanco')), ('R', 'Roj', 'RojL', ('Roj', 'RojL', 'Blanco'))):
        p('Onda' + l); onda(m, 1.0, .026, a, b_); p('Dest' + l); destello(m, q); p('Brillo' + l); [m.gema(O, d, .10, h, B, mt, n=4, h2=h) for d, h, mt in ((Y, 1.0, b_), (X, .62, a), (Z, .62, a))]
        p('Aro' + l); C_ = [V(math.cos(TAU*i/40), math.sin(TAU*i/40), 0) for i in range(40)]; m.tubo(C_ + C_[:2], [.035]*42, B, a, n=4, arriba=Z, jit=0); [m.gema(V(math.cos(TAU*i/8), math.sin(TAU*i/8), 0)*1.08, V(math.cos(TAU*i/8), math.sin(TAU*i/8), 0), .050, (.16, .09)[i % 2], B, b_, n=4) for i in range(8)]
        p('Barra' + l); m.loft([q6(1, 0), q6(1, 1)], B, b_, (True, True), jit=0, jit_p=0); p('Teja' + l); teja(m, None, a, b_)
        p('Fulgor' + l); q16 = lambda z: [V(math.cos(TAU*i/16), math.sin(TAU*i/16), z) for i in range(17)]; [m.cara(np.array([c0, c1, c2, c3]), uni((c0 + c1)*V(1, 1, 0)), B, 'Fulgor' + l) for c0, c1, c2, c3 in ((q16(0)[i], q16(0)[i + 1], q16(1)[i + 1], q16(1)[i]) for i in range(16))]
    for l, ma in (('F', ('Fue', 'FueL')), ('B', ('Bru', 'BruL')), ('E', ('Esp', 'EspL'))):
        p('Espiral' + l); [m.tubo([V(math.cos(TAU*(k/2 + 1.25*u)), u, math.sin(TAU*(k/2 + 1.25*u))) for u in np.linspace(0, 1, 30)], [.030*math.sin(math.pi*min(1, .02 + .97*u)) for u in np.linspace(0, 1, 30)], B, ma[k], n=3, jit=0) for k in range(2)]
    for n in ('HazF', 'HazB', 'HazE'): p(n); haz(m, n)
    for n, mt in (('BordeF', 'BordeF'), ('BordeE', 'BordeE')): p(n); [m.cara(np.array(t), uni(sum(t)), B, mt) for t in ico(2)]
    p('DomoF'); [m.cara(np.array(t), uni(sum(t)), B, 'BordeF') for t in ico(2) if min(q[1] for q in t) > -.05]
    facetas(m)
    for n in m.orden:
        for c in m.piezas[n]['caras']:
            if c[3] in LUCES and c[3] not in tabla(ella): c[3] = LUCES[c[3]]
    for n in ('EspiralE', 'Fruto', 'Posta', 'RosaE', 'TejaB', 'TejaE', 'TejaR'):                                   # las que al final no usa ningún tiro
        if n in m.piezas: m.piezas.pop(n); m.orden.remove(n)
    return m
if __name__ == '__main__':
    for ella in (False, True):
        m = mallas(ella); tot = 0; us = set()
        for n in m.orden: k = sum(len(c[0]) - 2 for c in m.piezas[n]['caras']); tot += k; us |= {c[3] for c in m.piezas[n]['caras']}; print(n, k, end='  ')
        print('\ntotal', tot, 'piezas', len(m.orden), 'materiales sin tabla', us - set(tabla(ella)))
