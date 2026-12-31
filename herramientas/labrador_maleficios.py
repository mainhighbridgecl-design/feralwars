"""Los quince maleficios del Labrador brujo y el tiro del báculo: las piezas. Cómo se mueven está en labrador_conjuros.py, que lo usan igual la película y el juego.

    python3 herramientas/labrador_maleficios.py            # dice cuántos triángulos tiene cada pieza

Medidas en bloques. Todo es suyo: la luna que se come la sombra, huesos, calaveras de perro, runas y la manada fantasma. Él en morado y verde; ella en magenta y menta, con polillas de luz donde él
tiene fuegos fatuos. Lo de los espíritus es celeste en los dos.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from bipedo import rx, ry, rz, lleva, suave, I3
from raton_ladron import bola
from esfinge_hechizos import onda, destello, lengua
from angora2_milagros import haz, dos, placa, banda, raya, ico
X, Y, Z, B, TAU, O = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), V(1, 1, 1), 2*math.pi, V(0, 0, 0)

# ------------------------------------------------------------------------------ los colores: (cómo, color, fuerza o segunda luz, alfa). luz: brilla entera; mate: con sombra; velo: se ve a través; suma: aclara lo de atrás
def tabla(ella=False):
    c = (lambda a, b: b) if ella else (lambda a, b: a)
    return dict(
        SombO=('luz', c((.085, .010, .30), (.36, .012, .20)), 1.0), Somb=('luz', c((.32, .040, 1.0), (1.0, .045, .50)), 1.12), SombL=('luz', c((.70, .36, 1.0), (1.0, .48, .82)), 1.42),
        AlmaO=('luz', c((.008, .32, .070), (.010, .34, .21)), 1.0), Alma=('luz', c((.045, 1.0, .15), (.07, 1.0, .54)), 1.18), AlmaL=('luz', c((.58, 1.0, .55), (.66, 1.0, .85)), 1.50),
        EspO=('luz', (.030, .16, .62), 1.0), Esp=('luz', (.11, .52, 1.0), 1.18), EspL=('luz', (.62, .93, 1.0), 1.50), Blanco=('luz', (1.0, 1.0, .94), 1.65),
        Negro=('mate', c((.016, .010, .030), (.030, .010, .024)), c((.005, .002, .012), (.012, .002, .008))), Hueso=('mate', (.52, .46, .35), (.07, .055, .03)), HuesoO=('mate', (.22, .17, .12), (.02, .015, .01)),
        Piedra=('mate', (.115, .115, .145), (.008, .008, .012)), PiedraL=('mate', (.20, .20, .245), (.014, .014, .020)), PiedraO=('mate', (.050, .050, .070), (.003, .003, .005)), Parpado=('mate', c((.090, .030, .20), (.24, .035, .14)), c((.035, .010, .075), (.080, .010, .045))),
        Moho=('mate', c((.050, .185, .030), (.030, .190, .110)), c((.006, .050, .006), (.005, .045, .026))), Bicho=('mate', c((.085, .32, .050), (.060, .32, .19)), c((.02, .10, .015), (.015, .10, .06))), BichoL=('mate', c((.32, .55, .17), (.28, .55, .40)), c((.06, .14, .03), (.05, .14, .09))), Corcho=('mate', (.24, .13, .06), (.02, .01, .005)),
        VeloN=('velo', c((.010, .005, .026), (.026, .004, .018)), .76), VeloS=('velo', c((.20, .035, .60), (.62, .030, .32)), .42), VeloA=('velo', c((.030, .62, .11), (.05, .62, .34)), .34), VeloE=('velo', (.10, .42, .92), .36), Vidrio=('velo', c((.10, .85, .20), (.12, .85, .52)), .40),
        HazS=('suma', c((.42, .13, 1.0), (1.0, .16, .56)), .30), HazA=('suma', c((.14, 1.0, .26), (.18, 1.0, .60)), .25), HazE=('suma', (.22, .62, 1.0), .26), HazP=('suma', (.55, .57, .66), .24),
        BordeS=('suma', c((.50, .20, 1.0), (1.0, .24, .62)), .62), BordeA=('suma', c((.18, 1.0, .30), (.22, 1.0, .64)), .56), BordeE=('suma', (.32, .72, 1.0), .60),
        FulgorS=('suma', c((.44, .16, 1.0), (1.0, .20, .58)), .32), FulgorA=('suma', c((.16, 1.0, .28), (.20, 1.0, .62)), .28), FulgorP=('suma', (.60, .62, .72), .26))
def materiales(m, ella=False):
    for n, (k, q, e, *_) in tabla(ella).items():
        if k == 'luz': m.material(n, (.05, .05, .05), emis=q, fuerza=e, rug=.5)
        elif k == 'mate': m.material(n, q, emis=e, fuerza=1.0, rug=.75)
        else: m.material(n, (0, 0, 0), emis=q, fuerza=1.0 if k == 'velo' else e, alfa=e if k == 'velo' else 0.0)
TRES = dict(fS=('SombL', 'Somb', 'SombO'), fA=('AlmaL', 'Alma', 'AlmaO'), fE=('EspL', 'Esp', 'EspO'), fN=('Somb', 'SombO', 'Negro'), fP=('PiedraL', 'Piedra', 'PiedraO'))
UMBRAL = dict(fS=.60, fA=.66, fE=.80, fN=.55, fP=.45)
def facetas(m, dir_=uni(V(.25, 1, .45)), b=-.22):
    """Lo que brilla no tiene sombra: a cada cara le toca el tono claro, el del medio o el oscuro según adónde mira. Así se lee la forma."""
    for p in m.piezas.values():
        for c in p['caras']:
            if c[3] in TRES: k = float(c[1] @ dir_); c[3] = TRES[c[3]][0 if k > UMBRAL[c[3]] else 1 if k > b else 2]

# ------------------------------------------------------------------------------ las piezas
def cuerno(m, p, d, L, w, mat, dobla, arriba=None, filo=None, n=6):
    """Una garra: gruesa abajo, curva, con el filo encendido por fuera."""
    d = uni(d); do = np.asarray(dobla, float); P = [p + d*L*u + do*L*u*u for u in np.linspace(0, 1, 7)]; R_ = [w*k for k in (1.0, 1.02, .90, .72, .50, .26, .02)]; m.tubo(P, R_, B, mat, n=n, arriba=arriba if arriba is not None else marco(d)[0], jit=0, jit_p=0)
    if filo:
        o = -uni(do - d*(do @ d)); T = [P[i] + o*R_[i]*.98 for i in range(7)]; m.tubo(T, [w*.16*k for k in (.5, 1, 1.1, 1, .9, .7, .1)], B, filo, n=4, jit=0, jit_p=0)
def media(m, c, n, u, r, w, g, mat, canto=None, abre=54, K=14):
    """Una medialuna plana con espesor: la espalda hacia -u."""
    n, u = uni(n), uni(u); s = cruz(u, n); A = [c + (u*math.cos(t) + s*math.sin(t))*r for t in np.linspace(math.radians(abre), TAU - math.radians(abre), K)]; I_ = [c + u*w*.95 + (u*math.cos(t) + s*math.sin(t))*(r - w*.62) for t in np.linspace(math.radians(abre*.80), TAU - math.radians(abre*.80), K)]
    for i in range(K - 1):
        q = np.array([A[i], A[i + 1], I_[i + 1], I_[i]])
        for e in (1, -1):
            z = q + n*g*e; k = m._normal(z); m.cara(z if k @ n*e > 0 else z[::-1], n*e, B, mat)
        for a, b, d in ((A[i], A[i + 1], 1), (I_[i], I_[i + 1], -1)): z = np.array([a + n*g, b + n*g, b - n*g, a - n*g]); k = m._normal(z); o = uni((a + b)/2 - c - (u*w if d < 0 else 0))*d; m.cara(z if k @ o > 0 else z[::-1], o, B, canto or mat)
def huesito(m, a, b, r, mat, n=6):
    a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); s, u = marco(d)[:2]; m.tubo([a, mz(a, b, .18), mz(a, b, .5), mz(a, b, .82), b], [r*1.05, r*.80, r*.68, r*.80, r*1.05], B, mat, n=n, jit=0, jit_p=0)
    for p, e in ((a, -1), (b, 1)): [bola(m, p + d*e*r*.35 + s*g*r*.95, r*1.12, B, mat, n=6, jit=0) for g in (1, -1)]
GLIFOS = ('luna', 'pata', 'ojo', 'hueso')
def glifo(m, k, c, ex, ey, r, g, mat, mat2):
    """Los cuatro dibujos del brujo, planos: la luna, la pata, el ojo y el hueso."""
    n = uni(cruz(ex, ey)); q = lambda x, y, z=0.0: c + ex*x*r + ey*y*r + n*z; ov = lambda x, y, a, b, mt, N=8, z=0.0: placa(m, [(x*r + math.cos(TAU*i/N)*a*r, y*r + math.sin(TAU*i/N)*b*r) for i in range(N)], g, mt, None, c + n*z, ex, ey)
    if k == 0: media(m, q(-.10, 0), n, ex, .92*r, .50*r, g, mat, abre=46, K=12); m.gema(q(.52, 0), n, .17*r, g*1.6, B, mat2, n=4)
    elif k == 1: placa(m, [(x*r, y*r) for x, y in ((-.56, -.62), (.56, -.62), (.68, -.34), (.34, .06), (0, .18), (-.34, .06), (-.68, -.34))], g, mat, None, c, ex, ey); [ov(x, y, .185, .26, mat2, 7) for x, y in ((-.74, .22), (-.28, .62), (.28, .62), (.74, .22))]
    elif k == 2:
        for e in (1, -1): P = [(-1.0, 0), (-.55, .40*e), (0, .56*e), (.55, .40*e), (1.0, 0), (.55, .25*e), (0, .36*e), (-.55, .25*e)]; [placa(m, [(P[i][0]*r, P[i][1]*r), (P[i + 1][0]*r, P[i + 1][1]*r), (P[7 - i][0]*r if 7 - i > 3 else P[4][0]*r, P[7 - i][1]*r if 7 - i > 3 else 0), (P[(8 - i) % 8][0]*r, P[(8 - i) % 8][1]*r)][::1], g, mat, None, c, ex, ey) for i in range(4)]
        ov(0, 0, .17, .33, mat2, 6); [placa(m, [(x*r - .05*r, .62*r), (x*r + .05*r, .62*r), (x*1.3*r, (.98 - abs(x)*.4)*r)], g, mat2, None, c, ex, ey) for x in (-.42, 0, .42)]
    else: placa(m, [(-.60*r, -.15*r), (.60*r, -.15*r), (.60*r, .15*r), (-.60*r, .15*r)], g, mat, None, c, ex, ey); [ov(e*.70, f*.20, .24, .24, mat2, 7, .0004) for e in (1, -1) for f in (1, -1)]
def disco(m, r, mat, sem, n=30, y=.010, irr=.10):
    az = random.Random(sem); an = [r*az.uniform(1 - irr, 1.0) for _ in range(n)]
    for i in range(n): a, b = TAU*i/n, TAU*(i + 1)/n; m.cara(np.array([V(0, y, 0), V(math.sin(a)*an[i], y, math.cos(a)*an[i]), V(math.sin(b)*an[(i + 1) % n], y, math.cos(b)*an[(i + 1) % n])]), Y, B, mat)
    return an
def lobo(m, pre, mt, caidas=False, lu='AlmaL', ga='Blanco'):
    """Un lobo fantasma de caras planas, por partes: el cuerpo (que se deshace en llamas por el lomo), la cabeza, la mandíbula, la pata en dos tramos y la cola. Mira a +Z y mide 1 hasta la cruz."""
    p = lambda n: m.pieza(pre + n, (0, 0, 0)); e_ = lambda z, w, h, y, n=9: np.array([V(math.cos(t)*w, y + math.sin(t)*h, z) for t in (TAU*(i + .5)/n for i in range(n))]); me = lambda c, d, L, w, dob, ar=Y: m.mechon(c, uni(d), L, w, w*.5, B, B, arriba=ar, dobla=dob, mat=mt, quilla=.6, perfil=((0, .7), (.3, 1), (.7, .52), (1, 0)), jit=0, jit_p=0)
    p('T')                                                                                                              # el cuerpo: el origen, entre las patas de adelante y de atrás, a la altura del lomo
    m.loft([e_(-.58, .10, .12, -.02), e_(-.46, .185, .200, -.04), e_(-.24, .165, .170, .00), e_(.04, .190, .215, -.05), e_(.30, .225, .275, -.06), e_(.46, .180, .235, .03), e_(.58, .120, .160, .11)], B, mt, jit=0, jit_p=0)
    for i, (z, y, L, a) in enumerate(((.46, .22, .42, 1.1), (.34, .20, .48, .9), (.18, .16, .40, .75), (.00, .14, .36, .65), (-.18, .13, .30, .6), (-.36, .13, .28, .6))): me(V(0, y, z), V(0, a, -1), L, .13, V(0, .20, -.05)); [me(V(s*.11, y - .05, z - .03), V(s*.45, a*.8, -1), L*.78, .10, V(0, .20, 0)) for s in (1, -1)]
    for s in (1, -1): [me(V(s*.17, y, z), V(s*.35, a, -1), L, .11, V(0, .18, 0)) for y, z, L, a in ((-.02, .40, .36, .1), (-.18, .36, .34, -.25), (-.10, .10, .28, .1), (-.02, -.34, .30, .2))]
    me(V(0, -.24, .38), V(0, -.5, -.6), .30, .16, V(0, .1, 0), -Y)
    p('C')                                                                                                              # la cabeza: el origen, en la nuca
    m.loft([e_(-.10, .13, .15, -.02), e_(.02, .185, .185, .02), e_(.14, .178, .170, .035), e_(.22, .135, .130, .010), e_(.30, .088, .085, -.020), e_(.44, .070, .062, -.035), e_(.50, .040, .036, -.030)], B, mt, jit=0, jit_p=0); m.gema(V(0, -.008, .500), Z, .040, .030, B, 'EspO' if mt == 'fE' else 'Negro', n=6)
    for s in (1, -1):
        m.gema(V(s*.098, .070, .205), uni(V(s*.55, .25, .8)), .046, .022, B, lu, n=6); m.gema(V(s*.102, .072, .216), uni(V(s*.55, .25, .8)), .022, .020, B, 'Blanco', n=5)
        if caidas: m.mechon(V(s*.140, .150, .010), uni(V(s*.75, -.55, .05)), .36, .125, .040, B, B, arriba=V(s*.6, .7, .2), dobla=V(-s*.12, -.12, .02), mat=mt, quilla=.35, perfil=((0, .55), (.3, .95), (.65, 1), (1, .15)), jit=0, jit_p=0)
        else: m.mechon(V(s*.105, .150, .000), uni(V(s*.32, 1, -.20)), .27, .085, .040, B, B, arriba=V(s*.3, .1, 1), dobla=V(0, 0, 0), mat=mt, quilla=.35, perfil=((0, .9), (.3, 1), (.7, .52), (1, 0)), jit=0, jit_p=0); m.mechon(V(s*.106, .165, .020), uni(V(s*.32, 1, -.20)), .19, .045, .026, B, B, arriba=V(s*.3, .1, 1), mat=lu, quilla=.3, perfil=((0, .8), (.3, 1), (.7, .5), (1, 0)), jit=0, jit_p=0)
        [m.gema(V(s*(.052 + .10*(.44 - z)), -.080 - L*.4, z), -Y, .016, L*.62, B, ga, n=4) for z, L in ((.435, .085), (.365, .045), (.300, .042))]
        [me(V(s*.13, y, -.02), V(s*.6, a, -1), L, .10, V(0, .15, 0)) for y, a, L in ((.03, .25, .30), (-.08, -.15, .34))]
    [me(V(0, .15, z), V(0, .8, -1), .30, .11, V(0, .15, 0)) for z in (.06, -.06)]
    p('M'); m.loft([e_(.00, .115, .040, -.005, 7), e_(.16, .080, .034, -.015, 7), e_(.30, .056, .026, -.018, 7), e_(.36, .030, .016, -.012, 7)], B, mt, jit=0, jit_p=0); [m.gema(V(s*.045, .020, z), Y, .014, L, B, ga, n=4) for s in (1, -1) for z, L in ((.315, .060), (.240, .034))]          # la mandíbula: el origen, en su bisagra
    p('A'); m.tubo([V(0, .10, 0), V(0, -.06, .015), V(0, -.24, -.01), V(0, -.36, 0)], [.115, .110, .070, .050], B, mt, n=7, jit=0, jit_p=0)
    p('B'); m.tubo([V(0, .02, 0), V(0, -.16, .012), V(0, -.32, 0)], [.054, .046, .040], B, mt, n=6, jit=0, jit_p=0); m.loft([ovalo(V(0, y, .035), X, Z, a, b, n=8, p=2.4, fase=.5) for y, a, b in ((-.30, .050, .055), (-.345, .068, .085), (-.385, .070, .088))], B, mt, jit=0, jit_p=0); [m.gema(V(x, -.372, .125), uni(V(0, -.2, 1)), .014, .040, B, ga, n=4) for x in (-.040, 0, .040)]
    p('K'); me(O, V(0, .15, -1), .82, .17, V(0, .40, 0)); [me(V(s*.03, -.01, -.03), V(s*.35, .05, -1), .60, .12, V(-s*.1, .35, 0)) for s in (1, -1)]; me(V(0, -.04, -.05), V(0, -.25, -1), .50, .11, V(0, .40, 0)); me(V(0, .02, -.08), V(0, .55, -1), .48, .10, V(0, .25, 0))
def mallas(ella=False):
    m = Modelo('Maleficios', 9); materiales(m, ella); p = lambda n: m.pieza(n, (0, 0, 0)); az = random.Random(7)
    [m.material(n, (1, 1, 1)) for n in TRES]
    # ---- la sombra
    p('Orbe')                                                                                                           # el orbe: una cáscara negra partida, y por las grietas se ve el fuego verde
    for i, t in enumerate(ico(1)):
        c = sum(t)/3; k = .86 if i % 5 else .55; q = np.array([c*1.02 + (v_ - c)*k for v_ in t]); q2 = q*.86; m.cara(q, uni(c), B, 'fN' if i % 3 else 'fS')
        for a, b in ((0, 1), (1, 2), (2, 0)): z = np.array([q[a], q2[a], q2[b], q[b]]); n = m._normal(z); m.cara(z if n @ ((q[a] + q[b])/2 - c) > 0 else z[::-1], uni((q[a] + q[b])/2 - c), B, 'Somb')
    [m.cara(np.array(t)*.80, uni(sum(t)), B, 'AlmaL' if i % 4 == 0 else 'Alma') for i, t in enumerate(ico(1))]
    p('Media'); media(m, O, Z, X, 1.0, .52, .075, 'SombL', 'Somb', 48, 14); p('MediaA'); media(m, O, Z, X, 1.0, .52, .075, 'AlmaL', 'Alma', 48, 14)
    p('Cola')                                                                                                           # la cola de todo lo que vuela, hacia +Y
    for i in range(16): a = TAU*i/16 + .3*(i % 2); e = V(math.cos(a), 0, math.sin(a)); lengua(m, e*(.62, .40, .52)[i % 3] + Y*(.05 + .22*(i % 3)), uni(Y + e*(.06 - .14*(i % 2))), (3.1, 2.0, 2.6, 1.5)[i % 4], (.17, .13, .15)[i % 3], -e*.12, e, cols=(('SombL', 'Somb', 'SombO'), ('Somb', 'SombO', 'SombO'), ('AlmaL', 'Alma', 'Somb'))[i % 3], n=4, fase=i)
    p('Fuego'); lengua(m, O, V(.02, 1, .05), 1.0, .19, V(.10, 0, 0), cols=('AlmaL', 'Alma', 'AlmaO')); lengua(m, V(.09, 0, .02), V(.30, 1, .10), .60, .11, V(-.2, .1, 0), cols=('AlmaL', 'Alma', 'Somb'), fase=1); lengua(m, V(-.09, 0, -.02), V(-.30, 1, -.10), .50, .10, V(.2, .1, 0), cols=('Alma', 'AlmaO', 'Somb'), fase=2); bola(m, Y*.10, .13, B, 'Blanco', n=6, jit=0)
    p('FuegoS'); lengua(m, O, V(.02, 1, .05), 1.0, .19, V(.10, 0, 0), cols=('SombL', 'Somb', 'SombO')); lengua(m, V(.09, 0, .02), V(.30, 1, .10), .62, .12, V(-.2, .1, 0), cols=('Somb', 'SombO', 'SombO'), fase=1); lengua(m, V(-.09, 0, -.02), V(-.30, 1, -.10), .52, .11, V(.2, .1, 0), cols=('Somb', 'SombO', 'SombO'), fase=2)
    p('Polilla')                                                                                                        # la de ella: de frente a +Y, con las alas en el plano XZ; para que aletee, se angosta en X
    for sg in (1, -1):
        for d, L, w, mt in ((V(sg, 0, .42), 1.0, .42, 'AlmaL'), (V(sg*.60, 0, -1), 1.35, .26, 'Alma')): m.mechon(V(sg*.05, 0, .06 if mt == 'AlmaL' else -.04), uni(d), L, w, .03, B, B, arriba=Y, dobla=V(sg*.05, 0, -.08), mat=mt, quilla=.25, perfil=((0, .20), (.35, .80), (.62, 1.0), (.86, .62), (1, .05)), jit=0, jit_p=0)
        m.gema(V(sg*.56, .05, .26), Y, .13, .04, B, 'Somb', n=7); m.gema(V(sg*.56, .08, .26), Y, .06, .04, B, 'Blanco', n=6); m.tubo([V(sg*.03, .04, .30), V(sg*.14, .10, .46), V(sg*.28, .10, .52)], [.012, .020, .008], B, 'SombL', n=4, jit=0)
    m.gema(V(0, .02, .02), Z, .085, .30, B, 'Blanco', n=6)
    p('Garra0'); cuerno(m, O, V(0, 1, .10), 1.0, .125, 'Negro', V(0, .02, .62), filo='SombL'); p('Garra1'); cuerno(m, O, V(.10, 1, .02), 1.0, .105, 'Negro', V(-.34, .05, .46), filo='Somb')
    p('Zarpa')                                                                                                          # la pata de sombra: sale del suelo, con los dedos abiertos y las garras encendidas. Mide 1 y mira a +Z
    o = lambda y, w, d, z=0.0, n=10: ovalo(V(0, y, z), X, Z, w, d, n=n, p=2.4, fase=.5); m.loft([o(-.05, .17, .15), o(.14, .155, .135), o(.34, .165, .130, .01), o(.50, .235, .150, .02), o(.64, .265, .150, .03), o(.72, .22, .115, .04)], B, 'fN', jit=0, jit_p=0)
    for i, (x, a, L) in enumerate(((-.21, -.42, .84), (-.075, -.12, 1.0), (.075, .12, 1.0), (.21, .42, .84))): q0 = V(x, .66, .05); d = uni(V(a, 1, .30)); q1 = q0 + d*.20*L; q2 = q1 + uni(V(a*.6, .72, .70))*.15*L; m.tubo([q0 - d*.06, q0 + d*.07, q1, q2], [.078, .080, .068, .058], B, 'fN', n=7, jit=0, jit_p=0); cuerno(m, q2 - Y*.01, uni(V(a*.4, .55, .85)), .27*L, .044, 'Hueso' if ella else 'Negro', V(0, -.50, .10), Y, 'SombL', 5)
    d = V(-.33, .42, .06); cuerno(m, d, uni(V(-.55, .55, .6)), .20, .040, 'Negro', V(.1, -.5, .2), Y, 'Somb', 5)
    m.gema(V(0, .60, .165), uni(V(0, .10, 1)), .095, .030, B, 'Alma', n=7); [m.gema(V(x, .735, .150 - abs(x)*.2), uni(V(0, .15, 1)), .036, .022, B, 'AlmaL', n=6) for x in (-.17, -.06, .06, .17)]; [lengua(m, V(math.cos(t)*.15, .0, math.sin(t)*.13), uni(V(math.cos(t)*.35, 1, math.sin(t)*.35)), .42, .07, V(-math.cos(t)*.1, 0, 0), cols=('Somb', 'SombO', 'SombO'), n=4, fase=i) for i, t in ((i, TAU*i/7) for i in range(7))]
    p('Hoyo'); an = disco(m, 1.0, 'VeloN', 3, 26, .012, .20); [m.cara(np.array([V(math.sin(a)*r0, .016, math.cos(a)*r0), V(math.sin(b)*r1, .016, math.cos(b)*r1), V(math.sin(b)*r1*.90, .016, math.cos(b)*r1*.90), V(math.sin(a)*r0*.93, .016, math.cos(a)*r0*.93)]), Y, B, ('SombL', 'Somb')[i % 2]) for i, a, b, r0, r1 in ((i, TAU*i/26, TAU*(i + 1)/26, an[i], an[(i + 1) % 26]) for i in range(26))]
    p('Sombra'); disco(m, 1.0, 'VeloN', 5, 48, .010, .035); disco(m, .80, 'VeloS', 8, 36, .014, .12)
    p('Nada'); [m.cara(np.array(t), uni(sum(t)), B, 'Negro') for t in ico(2)]
    for n in ('BordeS', 'BordeA', 'BordeE'): p(n); [m.cara(np.array(t), uni(sum(t)), B, n) for t in ico(2)]
    for n, mt in (('DomoE', 'BordeE'), ('DomoS', 'BordeS')): p(n); [m.cara(np.array(t), uni(sum(t)), B, mt) for t in ico(2) if min(q[1] for q in t) > -.05]
    p('Remolino')                                                                                                       # el remolino: seis brazos planos que se tuercen hacia el medio
    for k in range(6):
        U = np.linspace(0, 1, 18); q = lambda u, w: V(math.sin(TAU*k/6 + 3.6*u)*(1 - .90*u), .018 + .16*u*u, math.cos(TAU*k/6 + 3.6*u)*(1 - .90*u))*V(1, 1, 1) + V(math.sin(TAU*k/6 + 3.6*u), 0, math.cos(TAU*k/6 + 3.6*u))*w; wd = lambda u: .115*math.sin(math.pi*min(1, .06 + .92*u))*(1 - .5*u)
        for a, b in zip(U[:-1], U[1:]): z = np.array([q(a, -wd(a)), q(a, wd(a)), q(b, wd(b)), q(b, -wd(b))]); n = m._normal(z); m.cara(z if n[1] > 0 else z[::-1], Y, B, ('Somb', 'SombL', 'SombO', 'Somb', 'Alma', 'SombO')[k])
    p('CuboN'); m.caja(O, X, Y, Z, (.5, .5, .5), B, 'fN', b=.2, jit=0); p('CuboS'); m.caja(O, X, Y, Z, (.5, .5, .5), B, 'fS', b=.2, jit=0); p('CuboA'); m.caja(O, X, Y, Z, (.5, .5, .5), B, 'fA', b=.2, jit=0)
    # ---- la luna negra
    p('Luna'); az2 = random.Random(3); [m.cara(np.array(t)*(1 if az2.random() < .8 else .975), uni(sum(t)), B, 'Negro' if az2.random() < .90 else 'SombO') for t in ico(2)]
    p('Corona')                                                                                                         # el aro de fuego verde de la luna tapada, en el plano XY
    for i in range(30): a = TAU*i/30; e = V(math.cos(a), math.sin(a), 0); lengua(m, e*1.02, uni(e + cruz(Z, e)*.55), (.62, .30, .44, .24, .36)[i % 5], (.085, .065, .075)[i % 3], cruz(Z, e)*.10, Z, cols=(('AlmaL', 'Alma', 'AlmaO'), ('Blanco', 'AlmaL', 'Alma'), ('Alma', 'AlmaO', 'Somb'))[i % 3], n=4, fase=i)
    K = 48; T_ = [[V(math.cos(TAU*i/K)*(1.03 + .045*math.cos(a)), math.sin(TAU*i/K)*(1.03 + .045*math.cos(a)), .045*math.sin(a)) for a in (0, TAU/4, TAU/2, 3*TAU/4)] for i in range(K)]
    for i in range(K):
        for j in range(4): z = np.array([T_[i][j], T_[i][(j + 1) % 4], T_[(i + 1) % K][(j + 1) % 4], T_[(i + 1) % K][j]]); c = V(math.cos(TAU*(i + .5)/K), math.sin(TAU*(i + .5)/K), 0)*1.03; n = m._normal(z); z, n = (z, n) if (z.mean(0) - c) @ n > 0 else (z[::-1], -n); m.cara(z, n, B, 'Blanco' if j in (0, 3) else 'AlmaL')
    # ---- sellos y runas
    def ronda(no, a1, a2, b1, b2):
        p(no); banda(m, .978, 1.0, a1, 72); banda(m, .925, .934, a2, 72); banda(m, .600, .612, a1, 60); banda(m, .300, .310, a2, 40); dr = lambda t, r: V(math.sin(t)*r, 0, math.cos(t)*r)
        for i in range(6):
            t = TAU*i/6; o_ = dr(t, 1); s = V(o_[2], 0, -o_[0]); media(m, o_*.768 + Y*.014, Y, o_, .128, .070, .0010, b1, abre=48, K=11); t2 = t + TAU/12; o2 = dr(t2, 1); s2 = V(o2[2], 0, -o2[0]); glifo(m, i % 4, o2*.768 + Y*.014, s2, o2, .105, .0010, b2, b1)
            for e in (1, -1): placa(m, [(-.090, -.012), (.090, -.012), (.090, .012), (-.090, .012)], .0008, a2, None, o2*.455 + Y*.014, s2, o2); [placa(m, [(e*.100 + math.cos(TAU*j/6)*.022, f*.020 + math.sin(TAU*j/6)*.022) for j in range(6)], .0010, a1, None, o2*.455 + Y*.015, s2, o2) for f in (1, -1)]
        return dr
    dr = ronda('Sello', 'Somb', 'Alma', 'SombL', 'AlmaL'); media(m, Y*.016, Y, V(.6, 0, -.8), .235, .125, .0012, 'AlmaL', abre=50, K=14)
    ronda('SelloP', 'PiedraL', 'Alma', 'PiedraL', 'AlmaL'); media(m, Y*.016, Y, V(.6, 0, -.8), .235, .125, .0012, 'PiedraL', abre=50, K=14)
    ronda('SelloE', 'Esp', 'AlmaL', 'EspL', 'EspL'); glifo(m, 1, Y*.016, X, -Z, .22, .0012, 'EspL', 'AlmaL')
    p('Sello2'); banda(m, .845, .853, 'SombL', 72); banda(m, .505, .512, 'Alma', 56); [placa(m, [(-.020, 0), (.020, 0), (.004, .110), (-.004, .110)], .0010, ('AlmaL', 'SombL')[i % 2], None, dr(TAU*i/16, .512) + Y*.013, V(math.cos(TAU*i/16), 0, -math.sin(TAU*i/16)), dr(TAU*i/16, 1)) for i in range(16)]
    for k in range(4): p(f'Runa{k}'); [placa(m, [(math.cos(TAU*(i + .5)/6)*rr*.50, math.sin(TAU*(i + .5)/6)*rr*.58) for i in range(6)], g, mt) for rr, g, mt in ((1.0, .030, 'SombO'), (.90, .034, 'Negro'))]; [m.tubo([V(math.cos(TAU*(i + .5)/6)*.50, math.sin(TAU*(i + .5)/6)*.58, 0), V(math.cos(TAU*(i + 1.5)/6)*.50, math.sin(TAU*(i + 1.5)/6)*.58, 0)], [.026, .026], B, 'SombL', n=4, jit=0) for i in range(6)]; [glifo(m, k, Z*.042*e, X*e, Y, .27, .010, 'AlmaL', 'Alma') for e in (1, -1)]
    # ---- calaveras, huesos y espíritus
    import labrador_ropa as LR
    p('Calavera'); n0 = len(m.piezas['Calavera']['caras']); m.material('Sombra', (.01, .01, .01)); m.material('VidW', (1, 1, 1)); m.material('Hueso_', (1, 1, 1)); calaca(m, LR, 'fA', 'Negro', 'Blanco')
    p('CalaveraS'); calaca(m, LR, 'fS', 'Negro', 'AlmaL')
    p('HuesoE'); huesito(m, -Y*.36, Y*.36, .115, 'fE'); p('HuesoN'); huesito(m, -Y*.36, Y*.36, .115, 'Hueso')
    lobo(m, 'Lobo', 'fE'); lobo(m, 'Som', 'fN'); p('PerroC'); PE = Modelo('x', 9); PE.mats.update(m.mats); lobo(PE, 'P', 'fE', True); m.piezas['PerroC']['caras'] = PE.piezas['PC']['caras']
    p('Tajo')                                                                                                           # tres zarpazos en arco, de frente a +Z
    for k in range(3): P = [V(-.62 + 1.24*u, .42 - .84*u + .20*math.sin(math.pi*u) - .26*(k - 1), .05*math.sin(math.pi*u)) + V(.10*(k - 1), 0, 0) for u in np.linspace(0, 1, 11)]; m.tubo(P, [.001 + .058*math.sin(math.pi*u)**1.4 for u in np.linspace(0, 1, 11)], B, ('Esp', 'EspL', 'Esp')[k], n=4, jit=0, jit_p=0)
    # ---- la plaga, las pulgas y el ojo
    p('Frasco'); of = lambda y, r: ovalo(V(0, y, 0), X, Z, r, r, n=10, p=2, fase=.5); m.loft([of(-.40, .20), of(-.30, .36), of(-.05, .44), of(.18, .30), of(.30, .13), of(.44, .12)], B, 'Vidrio', jit=0, jit_p=0); m.loft([of(-.36, .17), of(-.28, .32), of(-.05, .39), of(.03, .37)], B, 'fA', jit=0, jit_p=0); m.loft([of(.42, .15), of(.47, .16), of(.50, .11), of(.62, .10)], B, 'Corcho', jit=0); m.tubo([*of(.33, .145), *of(.33, .145)[:2]], [.030]*12, B, 'Hueso', n=4, jit=0); [m.tubo([V(math.cos(t)*.13, .30, math.sin(t)*.13), V(math.cos(t)*.37, .12, math.sin(t)*.37), V(math.cos(t)*.45, -.06, math.sin(t)*.45), V(math.cos(t)*.36, -.30, math.sin(t)*.36), V(math.cos(t)*.18, -.42, math.sin(t)*.18)], [.022, .032, .036, .030, .018], B, 'Hueso', n=5, jit=0) for t in (TAU*i/5 for i in range(5))]; [bola(m, V(x, y, z), r, B, 'AlmaL', n=6, jit=0) for x, y, z, r in ((.10, .10, .20, .05), (-.12, .15, .10, .035), (.05, .20, .05, .03))]
    p('Trozo'); placa(m, [(-.40, -.34), (.44, -.22), (.02, .50)], .035, 'AlmaL', 'Alma'); p('Burbuja'); [m.cara(np.array(t), uni(sum(t)), B, 'BordeA') for t in ico(1)]; m.gema(uni(V(-.4, .6, .7))*.80, uni(V(-.4, .6, .7)), .16, .05, B, 'Blanco', n=6); m.gema(uni(V(.5, -.5, .6))*.86, uni(V(.5, -.5, .6)), .08, .03, B, 'AlmaL', n=5)
    for k in range(2):
        p(f'Nube{k}'); az3 = random.Random(20 + k)
        for i in range(11): g = 2.39996*i; q = math.sqrt((i + .5)/11); r = (.34 - .13*q)*az3.uniform(.85, 1.2); y = az3.uniform(0, .26)*(1 - q); bola(m, V(math.cos(g)*q*.74, y, math.sin(g)*q*.74), (r, r*.82, r), lambda u, k_, c, nn, y=y: mz(rgb('#5a5a5a'), rgb('#ffffff'), min(1, max(0, .30 + .60*nn[1] + .6*y))), 'Moho', n=8, jit=.02)
        [m.gema(V(math.cos(2.4*i)*.5*math.sqrt((i + .5)/6), .24, math.sin(2.4*i)*.5*math.sqrt((i + .5)/6)), Y, .035, .035, B, 'AlmaL', n=4) for i in range(6)]
    p('Pulga')                                                                                                          # la pulga: gordita, con ojos grandes y las patas de saltar
    ob = lambda z, y, a, b: ovalo(V(0, y, z), X, Y, a, b, n=9, p=2, fase=.5); m.loft([ob(-.52, .02, .06, .08), ob(-.40, .05, .22, .30), ob(-.12, .06, .30, .42), ob(.12, .02, .25, .34), ob(.26, -.02, .18, .24)], lambda u, k, c, n: B*(1.0 if int(u*9) % 2 else .78), 'Bicho', jit=0, jit_p=0); m.loft([ob(.22, -.02, .20, .22), ob(.36, -.02, .25, .27), ob(.52, -.05, .18, .19), ob(.60, -.08, .06, .07)], B, 'BichoL', jit=0, jit_p=0)
    for s in (1, -1):
        m.gema(V(s*.150, .070, .475), uni(V(s*.55, .3, .8)), .125, .060, B, 'Blanco', n=8); m.gema(V(s*.165, .078, .520), uni(V(s*.45, .2, .9)), .065, .040, B, 'Negro', n=7); m.tubo([V(s*.07, .20, .44), V(s*.13, .38, .54), V(s*.20, .42, .66)], [.018, .015, .022], B, 'Bicho', n=4, jit=0)
        m.tubo([V(s*.20, -.05, -.20), V(s*.40, .30, -.42), V(s*.44, -.18, -.62), V(s*.46, -.40, -.42)], [.070, .062, .034, .020], B, 'BichoL', n=5, jit=0); [m.tubo([V(s*.17, -.12, z), V(s*.34, -.14, z + .05), V(s*.36, -.40, z + .10)], [.036, .030, .014], B, 'BichoL', n=4, jit=0) for z in (.0, .20)]
    m.tubo([V(-.05, -.14, .56), V(0, -.16, .59), V(.05, -.14, .56)], [.010, .014, .010], B, 'Negro', n=4, jit=0)
    ojo(m); 
    # ---- la piedra
    for k in range(3): p(f'Pico{k}'); c0 = az.uniform(0, 6); m.loft([ovalo(V(0, y, 0) + V(.10, 0, .04)*y*(k - 1), X, Z, r, r*.86, n=6, p=2, fase=c0) for y, r in ((-.06, (.20, .16, .24)[k]), (.30, (.19, .15, .22)[k]), (.72, (.13, .11, .16)[k]), (1.0, .015))], B, 'fP', jit=.10, jit_p=.02); m.loft([ovalo(V(.15, y*.55 - .02, .05) + V(.22, 0, .06)*y, X, Z, r, r*.86, n=5, p=2, fase=c0 + 1) for y, r in ((-.06, .11), (.40, .10), (1.0, .010))], B, 'fP', jit=.10, jit_p=.02)
    p('Lapida')                                                                                                         # la piedra parada de los sellos: con su runa encendida por los dos lados
    m.loft([caja_xy(V(0, y, 0), w, d) for y, w, d in ((-.05, .36, .14), (.10, .35, .135), (.80, .30, .115), (1.02, .22, .10), (1.12, .10, .06))], B, 'fP', jit=.05, jit_p=.012); [glifo(m, 0, V(0, .56, .150*e), X*e, Y, .21, .012, 'AlmaL', 'Alma') for e in (1, -1)]
    for i in range(4): p(f'Lapida{i}'); m.piezas[f'Lapida{i}']['caras'] = [list(q) for q in m.piezas['Lapida']['caras'] if q[3] not in ('AlmaL', 'Alma')]; [glifo(m, i, V(0, .56, .150*e), X*e, Y, .21, .012, 'AlmaL', 'Alma') for e in (1, -1)]
    m.piezas.pop('Lapida'); m.orden.remove('Lapida')
    for k in range(2): p(f'Roca{k}'); m.loft([ovalo(V(0, y, 0), X, Z, r, r*.85, n=6, p=2.3, fase=.3 + k) for y, r in ((-.40, .16), (-.18, .40), (.16, .42), (.40, .18))], B, 'fP', jit=.10, jit_p=.06)
    p('Costra')                                                                                                         # la cáscara de piedra que encierra al que miró: placas sueltas de una elipse
    bul = lambda v_: v_*(1 + .16*math.sin(7.3*v_[0] + 1.3)*math.cos(6.1*v_[1] + .4) + .10*math.sin(9*v_[2] + 5*v_[0]))
    for i, t in enumerate(ico(1)): t = [bul(v_) for v_ in t]; c = sum(t)/3*(1 + .05*(i % 3)); q = np.array([c + (v_ - sum(t)/3)*.93 for v_ in t]); q2 = q*.86; m.cara(q, uni(c), B, 'fP'); [m.cara((lambda z, o_: z if m._normal(z) @ o_ > 0 else z[::-1])(np.array([q[a], q2[a], q2[b], q[b]]), (q[a] + q[b])/2 - c), uni((q[a] + q[b])/2 - c), B, 'PiedraO') for a, b in ((0, 1), (1, 2), (2, 0))]
    for no, a_, b_ in (('GrietaS', 'Somb', 'SombL'), ('GrietaA', 'Alma', 'AlmaL')):
        p(no); az4 = random.Random(12)
        for i in range(9):
            a = TAU*i/9 + az4.uniform(-.15, .15); r, P = .12, []
            while r < 1: P.append(V(math.cos(a)*r, 0, math.sin(a)*r)); r += az4.uniform(.16, .26); a += az4.uniform(-.24, .24)
            for j, (u, w) in enumerate(zip(P[:-1], P[1:])): e = 1 - j/len(P); raya(m, u, w, .042*e, 'SombO' if no == 'GrietaS' else 'PiedraO', .010); raya(m, u, w, .024*e, a_, .013); raya(m, u, w, .010*e, b_, .018)
    # ---- lo de siempre: ondas, destellos, chispas, espirales, haces
    for l, a, b, q in (('S', 'Somb', 'SombL', ('Somb', 'SombL', 'SombO')), ('A', 'Alma', 'AlmaL', ('Alma', 'AlmaL', 'Blanco')), ('E', 'Esp', 'EspL', ('Esp', 'EspL', 'Blanco')), ('P', 'Piedra', 'PiedraL', ('PiedraL', 'Piedra', 'AlmaL'))):
        p('Onda' + l); onda(m, 1.0, .026, a, b); p('Dest' + l); destello(m, q); p('Brillo' + l); [m.gema(O, d, .10, h, B, mt, n=4, h2=h) for d, h, mt in ((Y, 1.0, b), (X, .62, a), (Z, .62, a))]
    for no, ma in (('EspiralS', ('Somb', 'SombL')), ('EspiralA', ('Alma', 'AlmaL')), ('EspiralE', ('Esp', 'EspL'))):
        p(no)
        for k in range(2): U = np.linspace(0, 1, 30); m.tubo([V(math.cos(TAU*(k/2 + 1.25*u)), u, math.sin(TAU*(k/2 + 1.25*u))) for u in U], [.030*math.sin(math.pi*min(1, .02 + .97*u)) for u in U], B, ma[k], n=3, jit=0)
    for n in ('HazS', 'HazA', 'HazE', 'HazP'): p(n); haz(m, n)
    q8 = lambda r, z: np.array([V(math.cos(TAU*i/6)*r, math.sin(TAU*i/6)*r, z) for i in range(6)])
    for n, mt in (('BarraS', 'SombL'), ('BarraA', 'AlmaL'), ('BarraP', 'PiedraL')): p(n); m.loft([q8(1, 0), q8(1, 1)], B, mt, (True, True), jit=0, jit_p=0)
    q16 = lambda z: [V(math.cos(TAU*i/16), math.sin(TAU*i/16), z) for i in range(17)]
    for n in ('FulgorS', 'FulgorA', 'FulgorP'): p(n); [m.cara(np.array([a, b, c_, d_]), uni((a + b)*V(1, 1, 0)), B, n) for a, b, c_, d_ in ((q16(0)[i], q16(0)[i + 1], q16(1)[i + 1], q16(1)[i]) for i in range(16))]
    for n, a, b in (('AroS', 'Somb', 'SombL'), ('AroA', 'Alma', 'AlmaL'), ('AroE', 'Esp', 'EspL'), ('AroP', 'PiedraL', 'AlmaL')): p(n); L_ = [V(math.cos(TAU*i/40), math.sin(TAU*i/40), 0) for i in range(40)]; m.tubo(L_ + L_[:2], [.035]*42, B, a, n=4, arriba=Z, jit=0); [m.gema(V(math.cos(TAU*i/8), math.sin(TAU*i/8), 0)*1.08, V(math.cos(TAU*i/8), math.sin(TAU*i/8), 0), .050, (.16, .09)[i % 2], B, b, n=4) for i in range(8)]
    p('Rayito'); m.loft([np.array([V(math.cos(TAU*i/4)*r_, math.sin(TAU*i/4)*r_, z) for i in range(4)]) for z, r_ in ((0, .3), (.12, 1.0), (.45, .62), (1, .01))], B, 'SombL', (True, False), jit=0, jit_p=0)
    for k in range(3): p(f'Chispazo{k}'); az5 = random.Random(40 + k); P = [V(0, 0, 0)] + [V(az5.uniform(-.13, .13), az5.uniform(-.13, .13), z) for z in (.18, .36, .55, .74)] + [Z]; m.tubo(P, [.030, .036, .032, .028, .020, .002], B, 'Negro', n=4, jit=0); m.tubo([q + V(.012, .016, 0) for q in P], [.012, .016, .015, .012, .009, .001], B, 'SombL', n=3, jit=0)
    facetas(m); return m
def caja_xy(c, w, d, b=.05): return np.array([c + X*x + Z*z for x, z in ((w, d - b), (w - b, d), (-w + b, d), (-w, d - b), (-w, -d + b), (-w + b, -d), (w - b, -d), (w, -d + b))])
def calaca(m, LR, mat, hueco, fuego):
    """La calavera de su capucha, hecha de luz."""
    act = m.act; t = Modelo('t', 9); t.mats.update(m.mats)
    for n in ('Hueso', 'Sombra', 'VidW', 'VidV', 'Metal'): t.material(n, (1, 1, 1))
    t.pieza('c', (0, 0, 0)); LR.craneo(t, O, Z, Y, 1.0, luz='VidV', col=lambda *a: B); cambia = {'Hueso': mat, 'Sombra': hueco, 'VidV': fuego, 'VidW': 'Blanco'}
    m.piezas[act]['caras'] += [[q[0], q[1], B, cambia.get(q[3], mat)] for q in t.piezas['c']['caras']]; m.en(act)
def ojo(m):
    """El ojo malo: mira a +Z, mide 1 de radio. Los párpados se abren girando en X; arriba tiene cuernos y abajo, colmillos."""
    m.pieza('Ojo', (0, 0, 0))
    for t in ico(2):
        c = uni(sum(t)); k = math.degrees(math.acos(min(1, max(-1, c[2])))); m.cara(np.array(t), c, B, ('SombO' if k > 62 else 'Somb' if k > 46 else 'AlmaO' if k > 38 else 'Alma'))
    P = [(0, .60), (.15, .30), (.20, 0), (.15, -.30), (0, -.60), (-.15, -.30), (-.20, 0), (-.15, .30)]; f = lambda x, y, r=1.0: uni(V(x, y, math.sqrt(max(.05, 1 - x*x - y*y))))*r; [m.cara(np.array([f(0, 0, 1.035), f(*P[i], 1.02), f(*P[(i + 1) % 8], 1.02)])[::-1], Z, B, 'Negro') for i in range(8)]; m.gema(f(-.24, .30, 1.0), f(-.24, .30), .13, .05, B, 'Blanco', n=7); m.gema(f(.20, -.26, 1.0), f(.20, -.26), .06, .04, B, 'Blanco', n=5)
    for i in range(14): a = TAU*i/14; m.tubo([f(math.cos(a)*r, math.sin(a)*r, 1.008) for r in (.30, .45, .60)], [.012, .020, .006], B, 'AlmaL', n=3, jit=0)
    for no, sg in (('ParpadoA', 1), ('ParpadoB', -1)):
        m.pieza(no, (0, 0, 0)); q = lambda la, lo, r: V(math.sin(lo)*math.cos(la), sg*math.sin(la), math.cos(lo)*math.cos(la))*r; La = np.linspace(0, 1.45, 6); Lo = np.linspace(-1.72, 1.72, 15); rr = lambda la: 1.10 + .05*math.exp(-la*6)
        for i in range(5):
            for j in range(14): z = np.array([q(La[i], Lo[j], rr(La[i])), q(La[i], Lo[j + 1], rr(La[i])), q(La[i + 1], Lo[j + 1], rr(La[i + 1])), q(La[i + 1], Lo[j], rr(La[i + 1]))]); n = m._normal(z); c = z.mean(0); m.cara(z if n @ c > 0 else z[::-1], uni(c), B*(1.0 if (i + j) % 2 else .82), 'Parpado')
        m.tubo([q(0, lo, 1.13) for lo in Lo], [.05 + .035*math.cos(lo*.9) for lo in Lo], B, 'SombL', n=5, jit=0)
        for lo, L in ((-1.05, .36), (-.62, .46), (-.20, .54), (.20, .54), (.62, .46), (1.05, .36)): b = q(.02, lo, 1.14); d = uni(b*V(1, 0, 1) + Y*sg*(1.1 if sg > 0 else .35)); cuerno(m, b, d, L*(1 if sg > 0 else .62), .060, 'Hueso', V(0, .25*sg, -.12) if sg > 0 else V(0, .30, -.10), n=5)
if __name__ == '__main__':
    m = mallas(); tot = 0
    for n in m.orden: k = sum(len(c[0]) - 2 for c in m.piezas[n]['caras']); tot += k; print(n, k, end='  ')
    print('\ntotal', tot, 'piezas', len(m.orden))
