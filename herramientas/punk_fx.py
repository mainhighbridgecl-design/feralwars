"""Efectos de la Hiena Punk: piezas(m) las modela y cada función mira el segundo t y devuelve {pieza Fx: lugar, giro y tamaño}. Se juntan con une(...).

Todo parece pintado con spray: el aviso es un garabato en el piso (borde chorreado, un dibujito que dice qué te va a hacer y puntos que crecen hasta el
borde), los golpes son manchas de pintura que revientan y las palabras son grafitis. Un color, un estado: los de punk_tabla.py, iguales a los de los
otros monstruos. La nube del spray, las chispas y el humo fino son partículas: las pone punk_video.py leyendo de estas piezas dónde y cuándo.

Lo pintado en el piso se lee derecho desde la cámara de los videos con giro LEE; en el juego, con 180 (el jugador la mira de frente).
"""
import math, os
import numpy as np
from prismas import *
from escultura import *
from raton_ladron import bola, aro as aro_, disco
from marcial import *
from shinobi_fx import une, chispa, aro, dice, corazones
from rockero_fx import Tiro, lagrimas, sudor, rubor, corazones_, humito          # ayudas de movimiento (sin dibujo propio)
import punk as Pu, punk_tabla as TB
from punk import letras, eslabon, EC, cara_, HC, CUE, C1, C2, L0, L1, L2, L3, N2, N3, TINTA, TINTAS

def _lin(h): return tuple(float(x)**1.75 for x in rgb(h))          # el color que se ve en pantalla es el de la tabla
BLANCO, NEGRO = rgb('#fffaf0'), rgb('#1c161a')
JUEGO = os.environ.get('PUNK_JUEGO') == '1'          # lo prende punk_juego.py: la versión que se mete al juego
LEE, GY = (180.0, 0) if JUEGO else (130.0, -50)          # hacia dónde se lee lo pintado y miran las palabras: a la cámara del video o al jugador, que la tiene de frente
EST = ('empujado', 'derribado', 'elevado', 'frenado', 'cegado', 'debilitado', 'quemado', 'aterrorizado', 'arrastrado', 'enredado', 'marcado', 'acelerada', 'danio'); NUM = {e: i for i, e in enumerate(EST)}
COL = {e: (TB.ESTADOS[e][1] if e in TB.ESTADOS else '#f22a2a') for e in EST}; MATE = {e: 'FxE_' + e for e in EST}
PALABRAS = dict(FxClanc=('CLANC!', .24, 'danio', -5), FxZum=('ZUM!', .22, 'danio', 5), FxZum2=('ZUM!', .26, 'empujado', -5), FxCrac=('CRAC!', .25, 'marcado', 5), FxPsss=('PSSS!', .19, 'cegado', -4), FxPsss2=('PSSS!', .19, 'frenado', 4), FxFuaa=('FUAAA!', .27, 'quemado', -5), FxVamos=('VAMOS!', .22, 'arrastrado', 5), FxClic=('CLIC!', .22, 'enredado', -5), FxToc=('TOC!', .27, 'elevado', 5), FxPaf=('PAF!', .27, 'derribado', -6),
                FxSkrrr=('SKRRR!', .24, 'empujado', 5), FxNac=('RAAAC!', .26, 'danio', -5), FxPlop=('PLOP!', .25, 'debilitado', 5), FxPlaf0=('PLAF!', .19, 'acelerada', 5), FxPlaf1=('PLAF!', .20, 'cegado', -5), FxPlaf2=('PLAF!', .24, 'danio', 5), FxOtra=('OTRA!', .21, 'acelerada', 5), FxGrr=('GRRR!', .25, 'acelerada', -5), FxAlerta=('!', .24, 'danio', 4), FxEpa=('?', .21, 'cegado', 0), FxPerdon=('PERDÓN', .10, 'empujado', 3), FxOhoh=('OH OH', .17, 'empujado', -4), FxObra=('FUAAAA!', .34, 'quemado', -4), FxJaja=('JA JA!', .20, 'aterrorizado', 5), FxAuu=('AUUU', .16, 'debilitado', 4))
ABAJO = lambda x, y, h=.006: V(-x, h, y)          # del dibujo al piso

def brocha(m, P, w, mat, h=.005, alto=.007, sem=0, cierra=False):
    """Un trazo de spray acostado en el piso: P = puntos (x, y) del dibujo; el ancho tiembla y las puntas son redondas."""
    P = [np.asarray(p, float) for p in P]; Q = [P[0]]
    for a, b in zip(P, P[1:]): n = max(1, int(np.linalg.norm(b - a)/max(.05, w*2.2))); Q += [a + (b - a)*(k + 1)/n for k in range(n)]
    n = len(Q); S = []; r = np.random.default_rng(sem + 7); D = [Q[(i + 1) % n if cierra else min(n - 1, i + 1)] - Q[(i - 1) % n if cierra else max(0, i - 1)] for i in range(n)]
    for i, (q, d) in enumerate(zip(Q, D)): L = np.linalg.norm(d); t = d/L if L > 1e-9 else np.array([1.0, 0]); la = np.array([-t[1], t[0]]); k = w*(1 + .16*r.uniform(-1, 1)); S.append((q, t, la, k))
    sec = lambda q, la, k: np.array([ABAJO(*(q + la*k), h), ABAJO(*(q + la*k*.7), h + alto), ABAJO(*(q - la*k*.7), h + alto), ABAJO(*(q - la*k), h)]); L = [sec(q, la, k) for q, t, la, k in S]
    if not cierra: q, t, la, k = S[0]; L = [sec(q - t*k*.98, la, k*.12), sec(q - t*k*.72, la, k*.68)] + L; q, t, la, k = S[-1]; L += [sec(q + t*k*.72, la, k*.68), sec(q + t*k*.98, la, k*.12)]
    else: L.append(L[0])
    m.loft(L, BLANCO, mat, (False, False), jit=0)
def gota_(m, x, y, r, mat, h=.005): m.loft([np.array([ABAJO(x + math.cos(a)*r*k, y + math.sin(a)*r*k, h + z) for a in (TAU*j/9 for j in range(9))]) for k, z in ((1, 0), (.72, .007), (.05, .008))], BLANCO, mat, (False, True), jit=0)
circ = lambda r, n=40, a0=0.0, a1=TAU, cx=0.0, cy=0.0: [(cx + math.cos(a)*r, cy + math.sin(a)*r) for a in np.linspace(a0, a1, n)]
# el dibujito de cada estado, en un cuadro de -1 a 1
DIBUJO = dict(danio=[[(-.7, -.7), (.7, .7)], [(-.7, .7), (.7, -.7)]], quemado=[[(0, -.9), (-.55, -.55), (-.60, 0), (-.28, .30), (-.30, .02), (-.02, .45), (0, .95), (.38, .40), (.42, .10), (.62, .30), (.62, -.45), (.30, -.82), (0, -.9)]], frenado=[[(math.cos(a)*(.92 - a*.075), math.sin(a)*(.92 - a*.075)) for a in np.linspace(0, 11, 34)]],
              cegado=[[(-.95, 0), (-.5, .42), (0, .55), (.5, .42), (.95, 0), (.5, -.42), (0, -.55), (-.5, -.42), (-.95, 0)], [(-.75, -.75), (.75, .75)]], derribado=[[(-.9, -.5), (.9, -.5)], [(-.5, .7), (-.1, .1), (.5, .3)], [(.5, .3), (.18, .62)], [(.5, .3), (.12, -.05)]], elevado=[[(0, -.9), (0, .8)], [(-.6, .2), (0, .85), (.6, .2)]], empujado=[[(-.9, 0), (.8, 0)], [(.2, .6), (.85, 0), (.2, -.6)]],
              enredado=[[(-.6, .1), (-.6, -.8), (.6, -.8), (.6, .1), (-.6, .1)], [(-.38, .1), (-.38, .5), (0, .85), (.38, .5), (.38, .1)]], arrastrado=[[(0, .9), (0, -.3), (-.3, -.75), (-.65, -.5), (-.6, -.1)], [(-.85, -.3), (-.6, -.05), (-.36, -.3)]], aterrorizado=[[(-.75, .7), (-.25, .7)], [(-.42, .7), (-.42, -.5), (-.75, -.6), (-.9, -.3)], [(.05, -.65), (.45, .7), (.85, -.65)], [(.2, -.15), (.7, -.15)]],
              debilitado=[[(0, .9), (0, -.8)], [(-.6, -.2), (0, -.85), (.6, -.2)]], marcado=[[(-.9, .3), (-.6, -.15), (-.3, .3), (0, -.15), (.3, .3), (.6, -.15), (.9, .3)], [(-.9, -.6), (-.6, -.2), (-.3, -.6), (0, -.2), (.3, -.6), (.6, -.2), (.9, -.6)]], acelerada=[[(-.8, .6), (-.1, 0), (-.8, -.6)], [(.1, .6), (.8, 0), (.1, -.6)]])
# la obra maestra: su propia cara, de 1 de radio. Los ojos son el lugar seguro
OJO_M = ((-.42, .16, .235), (.42, .16, .235))

def mancha_(k, n=9, s=1.0, sem=0):
    """Mancha de pintura que revienta: brazos con la punta gorda."""
    r = np.random.default_rng(sem); P = []
    for i in range(n): a = TAU*(i + r.uniform(-.14, .14))/n; L = r.uniform(.105, .175)*s; g = TAU/n; P += [(math.cos(a - g*.40)*.060*s*k, math.sin(a - g*.40)*.060*s*k), (math.cos(a - g*.16)*L*.62*k, math.sin(a - g*.16)*L*.62*k), (math.cos(a - g*.17)*L*.90*k, math.sin(a - g*.17)*L*.90*k), (math.cos(a)*L*k, math.sin(a)*L*k), (math.cos(a + g*.17)*L*.90*k, math.sin(a + g*.17)*L*.90*k), (math.cos(a + g*.16)*L*.62*k, math.sin(a + g*.16)*L*.62*k)]
    return [V(x, y, 0) for x, y in P]

def piezas(m):
    from shinobi import palabra, plana, grumo; letras(); R = 'Hiena'; F = lambda n, p=(0, 0, 0), pa=R: m.pieza(n, p, pa, .002); lil = lambda a, b: (lambda *q: mz(a, b, min(1, max(0, .5 + .5*float([w for w in q if np.ndim(w) == 1][-1][1]))))); o = V(0, 0, 0)
    for e in EST: c = _lin(COL[e]); m.material(MATE[e], tuple(.05*x + .008 for x in c), emis=c, fuerza=1.12, rug=.7)
    ring = lambda r, y, n=40: np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/n for j in range(n))])
    # golpes: manchas de pintura (magenta, limón, hueso) y una por estado
    for i in range(6): F(f'FxSplat{i}'); [plana(m, mancha_(k, 9 + i % 3, 1.0, 20 + i), .012 + z*1.6, mt) for mt, k, z in ((('FxRosa', 'FxLimon', 'FxRosa', 'FxSol', 'FxLimon', 'FxRojo')[i], 1.0, 0), ('Brillo', .50, .012))]
    for i, e in enumerate(EST): F(f'FxEstV{i}'); [plana(m, mancha_(k, 9 + i % 3, 1.0, 40 + i), .012 + z*1.6, mt) for mt, k, z in ((MATE[e], 1.0, 0), ('Brillo', .46, .012))]
    for i in range(10): F(f'FxSalpica{i}'); m.loft([ovalo((0, y, 0), X, Z, r_, r_, n=8) for y, r_ in ((-.030, .003), (-.021, .018), (0, .022), (.022, .011), (.040, .001))], BLANCO, ('FxRosa', 'FxLimon')[i % 2], jit=0)
    for k in range(3):
        for i in range(12): F(f'FxCinta{k}_{i}'); m.loft([biselada(V(0, 0, z), X, Y, .5, .10, .4) for z in (0, 1.0)], BLANCO, ('FxLimon', 'FxRosa', 'FxHueso')[k] if i > 1 else 'Brillo', jit=0)
    for i, e in enumerate(EST): F(f'FxOnda{i}'); m.loft([ring(r, y) for r, y in ((1.0, .004), (.960, .028), (.875, .008), (.875, .002), (1.0, .002))], BLANCO, MATE[e], (False, False), jit=0)
    for i in range(4): F(f'FxAnillo{i}'); aro_(m, o, Z, 1.0, .045, BLANCO, ('FxRosa', 'FxLimon', MATE['empujado'], MATE['aterrorizado'])[i], n=30, n2=5)
    # avisos: el garabato del piso
    for i, e in enumerate(EST):
        mt = MATE[e]; F(f'FxMarca{i}'); g = np.random.default_rng(60 + i); brocha(m, [(math.cos(a)*(.965 + .018*math.sin(a*3 + i)), math.sin(a)*(.965 + .018*math.sin(a*3 + i))) for a in np.linspace(.12, TAU + .30, 52)], .034, mt, sem=i); [gota_(m, math.cos(a)*r_, math.sin(a)*r_, s_, mt) for a, r_, s_ in ((g.uniform(0, TAU), g.uniform(1.02, 1.10), g.uniform(.010, .022)) for _ in range(9))]
        for a in g.uniform(0, TAU, 4): L = g.uniform(.07, .14); brocha(m, [(math.cos(a)*.97, math.sin(a)*.97), (math.cos(a)*(.97 + L), math.sin(a)*(.97 + L))], .013, mt, sem=i)          # chorreado
        for L in DIBUJO[e]: brocha(m, [(x*.42, y*.42) for x, y in L], .040, mt, h=.006, sem=i + 3)
        F(f'FxLleno{i}'); [gota_(m, math.cos(a)*(.93 + .05*(k % 2)), math.sin(a)*(.93 + .05*(k % 2)), .020 + .010*(k % 3), mt, h=.004) for k, a in enumerate(np.linspace(0, TAU, 35)[:-1])]
    for e in ('empujado', 'quemado', 'derribado', 'arrastrado', 'enredado'):          # franjas: dos rayas temblorosas y flechas
        F('FxFranja_' + e); mt = MATE[e]; [brocha(m, [(x*.5 + .012*math.sin(q*17 + x), q) for q in np.linspace(-.5, .5, 15)], .016, mt, sem=9) for x in (1, -1)]
        for q in np.linspace(-.40, .40, 6): m.loft([np.array([ABAJO(w, z*(-1 if e == 'arrastrado' else 1), .006) for w in (.0, )] + [ABAJO(s*w, z*(-1 if e == 'arrastrado' else 1), h) for s, h in ((1, .006), (1, .012), (-1, .012), (-1, .006))][1:]) for z, w in ((q - .035, .24), (q + .032, .004))] if False else [np.array([ABAJO(w, z, .006), ABAJO(0, z, .013), ABAJO(-w, z, .006)]) for z, w in (((q - .035), .24), ((q + .032), .003)) ], BLANCO, mt, jit=0)
    for e, an in (('cegado', 30), ('aterrorizado', 62)): F('FxCuna_' + e); mt = MATE[e]; [brocha(m, [(math.sin(math.radians(g))*r, math.cos(math.radians(g))*r) for r in np.linspace(.10, 1.0, 9)], .014, mt, sem=3) for g in (-an, an)]; [brocha(m, [(math.sin(math.radians(g))*r, math.cos(math.radians(g))*r) for g in np.linspace(-an, an, 17)], w, mt, sem=5) for r, w in ((1.0, .016), (.66, .007), (.33, .005))]; [brocha(m, [(x*.17, .58 + y*.17) for x, y in L], .017, mt, h=.006) for L in DIBUJO[e]]
    # palabras
    for n, (tx, al, e, gi) in PALABRAS.items(): F(n); _palabra(m, palabra, tx, al, MATE[e], gi)
    for i in range(8): F(f'FxJa{i}'); palabra(m, o, ('JA', 'JA', 'JAA')[i % 3], .22, (MATE['aterrorizado'], 'FxRosa')[i % 2], BLANCO, gira=(-8, 6, -4, 9)[i % 4], crece=.10)
    # la nube del spray: cinco pinturas
    for j, (n, c0, c1) in enumerate((('morado', '#5b2a96', '#c79bff'), ('amarillo', '#b8820f', '#ffe88a'), ('rojo', '#a32212', '#ff9a5a'), ('negro', '#17131f', '#5a5070'), ('limon', '#5f8a0c', '#dcff7a'))):
        for i in range(6): F(f'FxNube_{n}{i}'); [m.loft([ovalo((x, y, z + dz), X, Y, r, r, n=5) for z, r in ((-.16, .0012), (-.05, .0075), (.03, .0105), (.075, .0065), (.095, .001))], mz(rgb(c0), rgb(c1), .45 + .2*(k % 3)), 'Pintura', jit=.04) for k, (x, y, dz) in enumerate(((0, 0, 0), (.045, .030, -.10), (-.040, .036, .06), (.020, -.046, .10), (-.034, -.030, -.06)))]
    # el charco con su firma
    F('FxCharco'); mt = MATE['frenado']; bo = [1 + .10*math.sin(3*a + 1) + .08*math.sin(5*a + .4) + .05*math.sin(9*a + 2) for a in (TAU*k/40 for k in range(40))]; q = lambda k, y: np.array([V(math.cos(TAU*j/40)*bo[j]*k, y, math.sin(TAU*j/40)*bo[j]*k) for j in range(40)]); am = rgb('#f2c22e'), rgb('#ffe07a'), rgb('#c98f14'); m.loft([q(.93, .003), q(.90, .018), q(.80, .022), q(.02, .020)], [am[2], am[1], am[0]], 'Pintura', (False, True), jit=.05); [gota_(m, math.cos(a)*r_, math.sin(a)*r_, s_, mt) for a, r_, s_ in ((.4, 1.10, .05), (1.5, 1.16, .035), (2.7, 1.12, .06), (3.9, 1.14, .04), (5.2, 1.10, .05))]
    for i, (tx, x0) in enumerate((('J', -.42), ('A', .06), ('!', .46))):
        from shinobi import TRAZOS
        F(f'FxFirma{i}'); [brocha(m, [(x0 + (a - .5)*.40, (b - .5)*.86) for a, b in L], .062, 'FxRosa', h=.020, alto=.012, sem=i) for L in TRAZOS[tx]]
    for i in range(6): F(f'FxHilo{i}'); m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=7) for y, r in ((0, .060), (.10, .034), (.45, .013), (.85, .016), (1.0, .040))], [am[2], am[0], am[1]], 'Pintura', jit=.04)          # pintura que se estira en la suela
    # la raya caliente, el fuego y lo quemado
    F('FxLinea'); brocha(m, [(.02*math.sin(z*21), z) for z in np.linspace(0, 1, 13)], .20, MATE['quemado'], sem=2); brocha(m, [(.16 + .03*math.sin(z*30), z) for z in np.linspace(.04, .96, 9)], .035, MATE['quemado'], h=.004, sem=4)
    LL = [(0, -.02), (.042, -.012), (.060, .030), (.046, .072), (.062, .118), (.030, .092), (.020, .128), (.004, .205), (-.014, .132), (-.030, .090), (-.054, .128), (-.044, .066), (-.058, .026), (-.040, -.012)]
    for i in range(34): F(f'FxFuego{i}'); [plana(m, [V((x + .010*(1 if i % 2 else -1)*(y > .1))*k, y*k*(.92 + .08*(i % 3)) - .02*(1 - k), 0) for x, y in LL], .010 + z, mt) for mt, k, z in (('FxRojo', 1.0, 0), ('FxNaranja', .72, .012), ('FxSol', .42, .022))]
    F('FxQuema'); m.loft([np.array([V(x*w, .003 + y, z) for x, y in ((-1, 0), (-.55, .003), (.55, .003), (1, 0))]) for z, w in ((-.5, .10), (-.46, .34), (-.2, .40), (.1, .36), (.42, .40), (.5, .12))], [rgb('#5a4a3c'), rgb('#33291f'), rgb('#5a4a3c')], 'Tela', (False, False), jit=.05)
    for i in range(12): F(f'FxChispa{i}'); m.loft([ovalo((0, 0, z), X, Y, r, r, n=5) for z, r in ((-.06, .001), (0, .011), (.035, .005), (.05, .001))], BLANCO, 'FxSol' if i % 2 else 'FxNaranja', jit=0)
    # los hoyos pintados: negro con un fondo que engaña
    for i in range(2):
        F(f'FxHoyo{i}'); bo = [1 + .06*math.sin(3*a + i) + .05*math.sin(7*a + 2) for a in (TAU*k/36 for k in range(36))]; q = lambda k, y, dy=0.0: np.array([V(math.cos(TAU*j/36)*bo[j]*k, y, math.sin(TAU*j/36)*bo[j]*k + dy) for j in range(36)])
        m.loft([q(1.0, .003), q(.98, .010), q(.93, .010)], rgb('#6a607c'), 'Pintura', (False, False), jit=0); m.loft([q(.93, .010), q(.80, .009, -.02), q(.62, .008, -.05), q(.02, .008, -.08)], [rgb('#3b3150'), rgb('#241c33'), rgb('#0d0a13')], 'Tinta', (False, True), jit=0); brocha(m, [(math.cos(a)*1.05, math.sin(a)*1.05) for a in np.linspace(.3, TAU + .1, 40)], .018, 'FxHueso', sem=i); [brocha(m, [(math.cos(a)*(.90 - .04*(a - b)), math.sin(a)*(.90 - .04*(a - b))) for a in np.linspace(b, b + .8, 7)], .012, 'FxLimon', h=.010, sem=i) for b in (.4, 2.5, 4.6)]
    # la obra maestra: el borde en 24 pedazos, y la cara por partes
    mt = MATE['quemado']; rj = 'FxRosa'
    for i in range(24): F(f'FxMural{i}'); a0, a1 = math.pi/2 - TAU*i/24 + .02, math.pi/2 - TAU*(i + 1)/24 - .02; brocha(m, [(math.cos(a)*.985, math.sin(a)*.985) for a in np.linspace(a0, a1, 6)], .017, mt, sem=i)
    F('FxMuOjos'); [(brocha(m, circ(r, 26, 0, TAU, cx, cy), .018, 'FxLimon', sem=5, h=.007), gota_(m, cx + .02, cy + .01, .055, 'FxLimon', h=.007)) for cx, cy, r in OJO_M]
    F('FxMuCejas'); [brocha(m, [(s*.16, .40), (s*.42, .50), (s*.66, .42)], .030, rj, sem=6) for s in (1, -1)]
    F('FxMuBoca'); su = [(-.70, -.20), (-.42, -.38), (0, -.44), (.42, -.38), (.70, -.20)]; ba = [(-.70, -.20), (-.48, -.62), (0, -.78), (.48, -.62), (.70, -.20)]; brocha(m, su, .020, rj, sem=7); brocha(m, ba, .020, rj, sem=8); zg = [(x, (-.40 - .04*math.cos(x*2.2) + .20*x*x) if k % 2 == 0 else -.60 + .30*x*x) for k, x in enumerate(np.linspace(-.60, .60, 13))]; brocha(m, zg, .015, 'FxHueso', h=.007, sem=9)
    F('FxMuCresta'); [brocha(m, [(x - .06, .70 - .10*x*x), (x*1.12, .93 - .16*x*x), (x + .06, .70 - .10*x*x)], .017, 'FxLimon', sem=10 + k) for k, x in enumerate((-.40, -.20, 0, .20, .40))]
    F('FxMuNariz'); brocha(m, [(-.10, -.06), (.10, -.06), (0, -.18), (-.10, -.06)], .022, rj, sem=12)
    for i, (cx, cy, r) in enumerate(OJO_M): F(f'FxSeguro{i}'); m.loft([ring(k, y, 34) for k, y in ((1.0, .004), (1.03, .10), (1.0, .20), (.985, .10), (.99, .004))], BLANCO, 'FxLimon', (False, False), jit=0)          # una vereda de luz: aquí no quema
    # chicle, amarras, mordida, huellas
    ch = rgb('#2f62b8'), rgb('#5b9df2'), rgb('#a9d0ff')
    for i in range(2): F(f'FxGoma{i}'); grumo(m, o, .085, lil(ch[0], ch[2]), 'Pintura', 11 + i, n=9, picos=.2); [m.mechon(V(x, -.05, 0), (x*2, -1, .1), L, .018, .014, ch[1], ch[0], arriba=Z, mat='Pintura', perfil=((0, .9), (.5, .45), (.85, .8), (1, .3))) for x, L in ((-.03, .11), (.02, .15), (.05, .08))]
    F('FxGomaHilo'); m.tubo([V(0, -.02*math.sin(math.pi*z)*4, z - .5) for z in np.linspace(0, 1, 7)], [.030, .014, .009, .008, .009, .014, .030], [ch[1], ch[2], ch[1]], 'Pintura', n=6, jit=0)
    for i in range(7): F(f'FxTrozo{i}'); m.loft([np.array([V(math.cos(a)*(.055 + .018*math.sin(a*3 + i))*k, math.sin(a)*(.040 + .014*math.cos(a*4 + i))*k, z + .3*(math.cos(a)*.055)**2) for a in (TAU*j/12 for j in range(12))]) for k, z in ((.9, -.006), (1, 0), (.9, .008), (.04, .010))], [ch[0], ch[1], ch[2]], 'Pintura', jit=.04)
    F('FxAmarra'); [eslabon(m, V(math.sin(a)*(.205 + .012*j), .055 + .062*j + .012*math.sin(a*2 + j), math.cos(a)*(.150 + .010*j)), V(math.cos(a), .02, -math.sin(a)*.75), uni(V(math.sin(a), .4*(k % 2), math.cos(a))), .046, .024, .0085, k) for j in range(2) for k, a in enumerate(np.linspace(0, TAU, 17)[:-1])]
    F('FxMordida'); mt = MATE['marcado']
    for sg in (1, -1):
        m.tubo([V(math.sin(a)*.135, sg*(.036 + .100*math.cos(a)), 0) for a in np.linspace(-1.15, 1.15, 13)], [.013]*13, BLANCO, mt, n=5, jit=0)
        for a in np.linspace(-.95, .95, 6): m.loft([np.array([V(math.sin(a)*.128*k + x, sg*(.030 + .094*math.cos(a)) - sg*y, z) for x, z in ((-w, 0), (0, .012), (w, 0), (0, -.012))]) for y, w, k in ((0, .019, 1), (.066, .002, .94))], BLANCO, 'Brillo', jit=0)
    for i in range(2): F(f'FxHuella{i}'); [m.loft([np.array([V(x + w*s, .003 + .004*(s == 0), z - .5) for s in (-1, 0, 1)]) for z, w in ((0, .008), (.06, .022), (.5, .028), (.94, .022), (1, .006))], N2, 'Tinta', jit=0) for x in (-.082, .082)]
    for i in range(5): F(f'FxPegote{i}'); [(m.loft([np.array([V(math.cos(a)*(1 + .22*math.sin(a*3 + i) + .16*math.sin(a*7 + 2*i))*k*.40, y, math.sin(a)*(1 + .22*math.sin(a*3 + i) + .16*math.sin(a*7 + 2*i))*k*.40) for a in (TAU*j/32 for j in range(32))]) for k, y in ((1, .003), (.94, .016), (.03, .018))], TINTA[('limon', 'morado', 'rojo', 'limon', 'amarillo')[i]][0], 'Pintura', (False, True), jit=.05))]          # donde cae una lata
    # las latas que suelta Pelusa
    for i in range(3): F(f'FxBote{i}'); a_, b_ = TINTA[('limon', 'morado', 'rojo')[i]]; an = lambda k, y, n=12: np.array([V(math.cos(a)*.040*k, y, math.sin(a)*.040*k) for a in (TAU*(j + .5)/n for j in range(n))]); m.loft([an(.84, -.082), an(1.0, -.074), an(1.0, .052), an(.62, .070), an(.60, .076)], [Pu.S2, Pu.S1, Pu.S0], 'Metal', jit=.03); m.loft([an(1.03, -.052), an(1.05, -.048), an(1.05, .030), an(1.03, .034)], a_, 'Pintura', (False, False), jit=.02); m.loft([an(.30, .074), an(.30, .092), an(.16, .096)], b_, 'Pintura')
    # las señales de cada estado, las mismas que usan los otros monstruos
    for i in range(3): F(f'FxDuda{i}'); palabra(m, o, '?', .15 + .02*i, MATE['cegado'], BLANCO)
    for i in range(5): F(f'FxGiro{i}'); plana(m, [V(math.cos(a)*r, math.sin(a)*r, 0) for a, r in ((TAU*j/10 + math.pi/2, .056 if j % 2 == 0 else .025) for j in range(10))], .016, 'FxSol')
    F('FxCaracol'); a0, a1, a2 = rgb('#ffe98a'), rgb('#f2c22e'), rgb('#b8820f'); bola(m, V(0, .050, -.010), (.026, .046, .046), lambda u, k, c, n: a2 if u < .3 or u > .7 else a1, 'Goma', n=12, eje=X); m.tubo([V(.030, .050 + .030*(1 - k/22)*math.cos(k*.62), -.010 + .030*(1 - k/22)*math.sin(k*.62)) for k in range(20)], [.0055]*19 + [.002], N3, 'Tela', n=4, jit=0); m.tubo([V(0, .012, -.080), V(0, .014, -.02), V(0, .016, .040), V(0, .034, .066), V(0, .058, .076)], [.004, .017, .018, .015, .013], a0, 'Goma', n=8); [m.tubo([V(s*.006, .066, .078), V(s*.014, .094, .086)], [.004, .0035], a0, 'Goma', n=4) for s in (1, -1)]; [m.gema(V(s*.014, .096, .087), Y, .007, .006, NEGRO, 'Tinta', n=6) for s in (1, -1)]
    for i in range(3): F(f'FxBaja{i}'); plana(m, [V(x, y, 0) for x, y in ((0, -.085), (.066, -.010), (.028, -.010), (.028, .070), (-.028, .070), (-.028, -.010), (-.066, -.010))], .020, MATE['debilitado'])
    for i in range(3): F(f'FxSube{i}'); m.loft([ring(r, y, 30) for r, y in ((.27, 0), (.285, .012), (.27, .024), (.255, .012))], BLANCO, MATE['elevado'], (False, False), jit=0)
    F('FxGrito'); palabra(m, o, '!', .24, MATE['aterrorizado'], BLANCO)
    for i in range(6): F(f'FxRaya{i}'); m.loft([biselada(V(0, 0, z), X, Y, w, w*.5, .5) for z, w in ((-.5, .002), (-.1, .016), (.5, .010))], BLANCO, MATE['empujado'] if i < 4 else MATE['acelerada'], jit=0)
    for i in range(6): F(f'FxVeloz{i}'); m.loft([np.array([V(math.sin(a)*(1 + .0), y, math.cos(a)) for y in (-w, 0, w)]) for a, w in ((0, .002), (.35, .022), (.8, .026), (1.25, .003))], BLANCO, MATE['acelerada'], jit=0)
    # la pintura violeta en plena cara del otro
    F('FxMancha'); bo = [1 + .22*math.sin(3*a + 1) + .18*math.sin(5*a + .4) + .10*math.sin(9*a + 2) for a in (TAU*k/30 for k in range(30))]; q = lambda k, z: np.array([V(math.cos(TAU*j/30)*bo[j]*k, math.sin(TAU*j/30)*bo[j]*k*.82, z - .30*(k**2)*.12) for j in range(30)]); mo = rgb('#5b2a96'), rgb('#9a52e6'), rgb('#cfa0ff'); m.loft([q(.135, -.010), q(.130, .012), q(.095, .024), q(.004, .028)], [mo[0], mo[1], mo[2]], 'Pintura', (False, True), jit=.05); [m.mechon(V(x, -.075, .010), (0, -1, .05), L, .018, .012, mo[1], mo[0], arriba=Z, mat='Pintura', perfil=((0, .8), (.5, .5), (.85, 1), (1, .3))) for x, L in ((-.065, .10), (.010, .14), (.070, .08))]
    # ánimo
    for i in range(5): F(f'FxCorazon{i}'); H = [(0, -.95), (.62, -.32), (.98, .22), (.84, .70), (.46, .84), (.12, .64), (0, .42), (-.12, .64), (-.46, .84), (-.84, .70), (-.98, .22), (-.62, -.32)]; plana(m, [V(x*.066, y*.066, 0) for x, y in H], .026, ('FxRojo', 'FxRosa')[i % 2]); m.gema(V(-.030, .030, .020), Z, .010, .006, BLANCO, 'Brillo', n=6)
    for i in range(6): F(f'FxNota{i}'); mt = ('FxRosa', 'FxLimon', MATE['elevado'])[i % 3]; m.gema(V(-.024, -.052, 0), Z, .034, .018, BLANCO, mt, n=9, aplana=.75); m.tubo([V(.008, -.046, 0), V(.008, .066, 0)] + ([V(.044, .040, 0), V(.052, .010, 0)] if i % 2 else [V(.008, .070, 0)]), [.0080, .0080, .010, .003] if i % 2 else [.0080, .0080, .006], BLANCO, mt, n=5, jit=0)
    for i in range(3): F(f'FxZzz{i}'); k = .040 + .011*i; m.tubo([V(-k, k, 0), V(k, k, 0), V(-k, -k, 0), V(k, -k, 0)], [.0105]*4, BLANCO, MATE['debilitado'], n=5, arriba=Z, jit=0)
    for i in range(6): F(f'FxGota{i}'); m.loft([ovalo((0, y, 0), X, Z, r_, r_, n=7) for y, r_ in ((-.016, .003), (-.010, .008), (0, .0085), (.012, .004), (.020, .0006))], BLANCO, 'FxAgua', jit=0)
    for i in range(3): F(f'FxHumo{i}'); grumo(m, o, .085, lil(rgb('#5a5560'), rgb('#a8a2ac')), 'Humo', 90 + i, n=8)
    for i in range(3): F(f'FxPluma{i}'); m.loft([np.array([V(x*w, .003*(x == 0), z) for x in (-1, 0, 1)]) for z, w in ((-.05, .002), (-.02, .016), (.03, .018), (.055, .002))], Pu.G1 if hasattr(Pu, 'G1') else BLANCO, 'Pelo', jit=.04)
    # el grafiti de la pared: la risa y, abajo y chiquito, el perdón (de pie, hacia +z)
    pared = lambda P, w, mat, z=0.0: m.tubo([V(x, y, z) for x, y in P], [w]*len(P), BLANCO, mat, n=6, arriba=Z, aplana=.35, jit=0)
    from shinobi import TRAZOS
    for i, (tx, x0) in enumerate((('J', -.44), ('A', .02), ('!', .42))):
        F(f'FxMuro{i}'); [(pared([(x0 + (a - .5)*.40, (b - .5)*.62 + .02*(i % 2)) for a, b in L], .062, 'FxRosa'), pared([(x0 + (a - .5)*.40, (b - .5)*.62 + .02*(i % 2)) for a, b in L], .030, 'FxLimon', .018)) for L in TRAZOS[tx]]; [pared([(x0 + dx, -.30), (x0 + dx, -.30 - L)], .014, 'FxRosa') for dx, L in ((-.08, .14), (.10, .09))]
    F('FxPared'); g = np.random.default_rng(5); pi = [rgb(c) for c in ('#8f8a94', '#7c7884', '#a29ca4', '#6d6a78')]          # un pedazo de muralla para firmar (de pie, el frente en z = 0)
    for j in range(8):
        n = 5 if j % 2 == 0 else 6; w_ = 2.30/n; hb = .235
        for i in range(n):
            x = -1.15 + w_*(i + .5); y = hb*(j + .5); alto_ = 1.88 - .34*abs(x)**1.6 - .10*math.sin(x*5 + 1)
            if y + hb*.3 > alto_ or (j % 2 and i in (0, n - 1) and j > 3): continue
            m.loft([biselada(V(x, y, z), X, Y, w_*.5*k - .008, hb*.5*k - .008, .22) for z, k in ((-.30, .92), (-.26, 1), (-.02 + .012*g.uniform(-1, 1), 1), (.0, .95))], [pi[int(g.integers(0, 4))]]*4, 'Tela', jit=.05)
    m.caja(V(0, .86, -.17), X, Y, Z, (1.00, .80, .10), rgb('#4e4a58'), 'Tela', b=.1); [m.mechon(V(x, .0, .06), (dx, 1, .3), L, .030, .010, L3, L1, arriba=Z, mat='Pelo') for x, dx, L in ((-1.0, -.3, .16), (-.92, .2, .22), (.86, .3, .20), (.98, -.1, .14), (.10, .2, .10))]
    F('FxMuroP'); x = -.30
    for q_ in 'PERDÓN': [pared([(x + a*.075, (b - .5)*.105) for a, b in L], .0095, 'FxHueso') for L in TRAZOS[q_]]; x += .104
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l] + V(s*.030, -.074, .046); F('FxLagrima' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r_, r_*.8, n=9) for y, r_ in ((-.030, .005), (-.023, .018), (-.007, .023), (.014, .014), (.036, .0010))], [rgb('#5f6f8f'), BLANCO], 'FxAgua', jit=0); m.gema(c + V(-.006, -.004, .019), Z, .005, .003, BLANCO, 'Brillo', n=6)
        c = cara_(s*70, 14, .018); F('FxSudor' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r_, r_*.8, n=9) for y, r_ in ((-.032, .005), (-.024, .018), (-.007, .023), (.015, .013), (.037, .0010))], BLANCO, 'FxAgua', jit=0); m.gema(c + V(-.006*s, -.004, .019), Z, .005, .003, BLANCO, 'Brillo', n=6)
        c = cara_(s*50, -6, .004); n = uni(c - HC); F('FxRubor' + l, c, 'Cabeza'); t, w = marco(n); m.loft([np.array([c + n*h + t*math.cos(a)*.040*k + w*math.sin(a)*.025*k for a in (TAU*j/12 for j in range(12))]) for h, k in ((-.004, 1), (.004, .92), (.006, .05))], BLANCO, 'FxRosa', jit=0)
def _palabra(m, palabra, tx, al, mt, gi):
    """Palabras con espacio: cada pedazo en su lugar."""
    P = tx.split(' ')
    if len(P) == 1: palabra(m, V(0, 0, 0), tx, al, mt, BLANCO, gira=gi, crece=.05); return
    an = .74*al*1.24; L = [an*len(p) for p in P]; x = -(sum(L) + an*.5*(len(P) - 1))/2
    for p, l in zip(P, L): palabra(m, V(x + l/2, 0, 0), p, al, mt, BLANCO, gira=gi, crece=.03); x += l + an*.5

# ------------------------------------------------------------------------------ marcas y ondas
def _n(e): return NUM[e] if isinstance(e, str) else e
BEAT = TB.TIEMPO
def marca(e, t, t0, t1, p, r):
    """Aviso en el piso: el garabato aparece en t0 y los puntos de adentro llegan al borde en t1, justo cuando pega."""
    if not t0 <= t < t1: return {}
    i = _n(e); k = FORMA['r'](min(1.0, (t - t0)/.16)); u = (t - t0)/(t1 - t0); q = V(p[0], .012, p[-1]); la = 1 + .05*math.exp(-6*(((t - t0)/BEAT) % 1.0)); return {f'FxMarca{i}': dict(p=q, g=(0, LEE, 0), s=(r*k*la, 1, r*k*la)), f'FxLleno{i}': dict(p=q + Y*.004, g=(0, 50*u, 0), s=(max(.01, r*u),  .4 + .6*u, max(.01, r*u)))}
def franja(e, t, t0, t1, a, b, ancho=.5):
    if not t0 <= t < t1: return {}
    a, b = V(a[0], .012, a[-1]), V(b[0], .012, b[-1]); d = b - a; L = float(np.linalg.norm(d)); u = sube(t, t0, t0 + .22); k = min(1.0, (t1 - t)/.08); la = 1 + .06*math.exp(-6*(((t - t0)/BEAT) % 1.0)); return {'FxFranja_' + e: dict(p=a + d*u/2, g=(0, math.degrees(math.atan2(d[0], d[2])), 0), s=(ancho*k*la, 1, max(.02, L*u)))}
def cuna(e, t, t0, t1, p, largo, giro_=0.0): u = lim((t - t0)/.22); return {} if not t0 <= t < t1 else {'FxCuna_' + e: dict(p=(p[0], .012, p[-1]), g=(0, giro_, 0), s=(largo*u, 1, largo*u))}
def onda(e, t, t0, x, z, r=.9, dur=.42): return aro(_n(e), t, t0, (x, .012, z), (.10, r), dur, que='FxOnda')
def estalla(i, t, t0, p, s=1.0, e=None, gy=GY, piso=True, an=None, gotas=True):
    """Revienta la pintura: mancha, aro, gotas que saltan y la onda del color del estado."""
    an = dict(empujado=2, elevado=2, aterrorizado=3, acelerada=1).get(e, i % 2) if an is None else an; p = np.asarray(p, float); o = {}; u = (t - t0 + 1e-6)/.24; es = f'FxEstV{_n(e)}' if e else f'FxSplat{i % 6}'; ck = math.radians(gy)
    if 0 <= u < 1: o[es] = dict(p=p, g=(0, gy, 40*i + 22*u), s=s*2.2*(min(1, (u + .30)/.4)*(1 - u**3)))
    u = (t - t0 + 1e-6)/.26
    if 0 <= u < 1: q = 1 - (1 - u)**2.4; k = s*(.06 + .32*q); f = max(.02, (1 - u)**.8); o[f'FxAnillo{an}'] = dict(p=p, g=(0, gy, 0), s=(k, k, k*f))
    u = (t - t0 + 1e-6)/.42
    if gotas and 0 <= u < 1:
        for j in range(5): a = j*1.257 + i*.9; v = V(math.cos(a)*math.cos(ck), .5 + .7*abs(math.sin(a)), -math.cos(a)*math.sin(ck))*s; q = p + v*.62*u*(1.4 - .4*u) - Y*1.15*u*u*s; o[f'FxSalpica{(j + 5*(i % 2))}'] = dict(p=(q[0], max(.03, q[1]), q[2]), g=lleva(Y, uni(-(v - Y*2.6*u))), s=s*1.25*(1 - u**3))
    if piso: o.update(onda(e or 'danio', t, t0, p[0], p[2], .95*s))
    return o
def golpe(i, t, t0, p, s=1.0, en=None, gy=GY, e=None):
    u = (t - t0 + 1e-6)/.20; o = {}; ex = dict(en=en, gira=False) if en else {}
    if 0 <= u < 1: o[f'FxEstV{_n(e)}' if e else f'FxSplat{i % 6}'] = dict(p=p, g=(0, gy, 40*i + 24*u), s=s*1.7*(min(1, (u + .30)/.4)*(1 - u**2.8)), **ex)
    return o
def palabra_(n, t, t0, p, s=1.0, dura=.60, gy=GY, tiembla=.004): return dice(n, t, t0, t0 + dura, p, s, tiembla=tiembla*math.exp(-6*max(0, t - t0)), sube_=.10, gy=gy)

# ------------------------------------------------------------------------------ pintura
def boquilla(C, en='Lata'): return C[0].pos[en] + C[0].W[en] @ V(0, .080, .020)
def chorro(t, t0, t1, C, a, tinta='morado', abre=.9, n=6, vel=3.6, desde=None, s=1.0):
    """Nube de spray que sale de la lata hacia el punto a (o a(t)). abre = cuánto se abre al llegar."""
    if not t0 <= t < t1 + .18: return {}
    b = boquilla(C) if desde is None else np.asarray(desde(C), float); a = np.asarray(a(t) if callable(a) else a, float); d = a - b; o = {}; la = uni(np.cross(Y, d) if abs(uni(d)[1]) < .95 else X); ar = uni(np.cross(d, la))
    for i in range(n):
        v = ((t - t0)*vel + i/n) % 1.0; na = t - v/vel
        if na < t0 - .02 or na > t1: continue
        h = i*2.4 + math.floor((t - t0)*vel + i/n)*1.3; q = b + d*v + (la*math.sin(h) + ar*math.cos(h))*.16*abre*v; k = s*(.55 + 1.5*abre*v)*(1 - v**6); o[f'FxNube_{tinta}{i}'] = dict(p=(q[0], max(.04, q[1]), q[2]), g=lleva(Z, uni(d + (la*math.sin(h) + ar*math.cos(h))*.16*abre)) @ rz(h), s=(k, k, s*1.15*(1 - v**6)))
    return o
def agita(t, golpes, C, tinta='limon', en='Lata'):
    """Clac, clac: en cada golpe de la bolita saltan gotas del color que viene."""
    o = {}
    for i, g in enumerate(golpes):
        u = (t - g + 1e-6)/.24
        if 0 <= u < 1: p = boquilla(C, en); a = i*2.1; o[f'FxNube_{tinta}{4 + i % 2}'] = dict(p=p + V(.05*math.cos(a), .06 + .10*u, .05*math.sin(a)), g=lleva(Z, uni(V(math.cos(a)*.5, 1, math.sin(a)*.5))), s=.60*(1 - u*u)*(.5 + u))
    return o
def firma(t, t0, t1, p, r):
    """El charco crece mientras escribe: J, A, !"""
    o = {}
    if t < t0: return o
    k = FORMA['d'](lim((t - t0)/(t1 - t0))); o['FxCharco'] = dict(p=(p[0], .004, p[1]), g=(0, LEE, 0), s=(r*max(.05, k), 1, r*max(.05, k)))
    for i in range(3):
        a = t0 + (t1 - t0)*(.25 + .25*i); u = lim((t - a)/.12)
        if u > 0: o[f'FxFirma{i}'] = dict(p=(p[0], .006, p[1]), g=(0, LEE, 0), s=(r*.86, 1, r*.86*(.3 + .7*u)))
    return o
def pegado(t, t0, t1, C, i_=1, lados='DI'):
    """Hilos de pintura entre el piso y la suela cuando levanta el pie."""
    o = {}; k = pulso(t, t0, t0 + .1, t1 - .2, t1)
    if k < .02: return o
    for j, l in enumerate(lados):
        q = C[i_].pos['Pie' + l]; h = max(0.0, q[1] - C[i_].m.tobillo)
        if h > .012:
            for s in range(3): o[f'FxHilo{3*j + s}'] = dict(p=(q[0] + .05*(s - 1), .008, q[2] + .05*((s*2) % 3 - 1)), s=(k*(1 - .4*lim(h/.3)), h + .03, k*(1 - .4*lim(h/.3))))
    return o
def mancha_cara(t, t0): return {} if t < t0 else dict(FxMancha=dict(p=(0, 1.085, .195), en='o:Cabeza', s=(1.15*min(1, .4 + (t - t0)/.08),)*3))
def llama(i, t, p, s=1.0): return {f'FxFuego{i}': dict(p=p, g=(0, GY + 25*math.sin(t*5 + i), 7*math.sin(t*13 + i)), s=(max(.002, 1.9*s), max(.002, 2.3*s*(.85 + .30*math.sin(t*17 + i*2.3))), max(.002, 1.9*s)))}
def linea(t, t0, t1, tf, a, b, apaga, n=14, llega=.30):
    """La raya: la pinta entre t0 y t1, prende en tf desde la punta de acá y se apaga en «apaga»."""
    o = {}
    if t < t0 or t > apaga + .3: return o
    a, b = V(a[0], .008, a[-1]), V(b[0], .008, b[-1]); d = b - a; L = float(np.linalg.norm(d)); gy = math.degrees(math.atan2(d[0], d[2])); u = lim((t - t0)/(t1 - t0)); fu = 1 - sube(t, apaga - .4, apaga + .25); o['FxLinea'] = dict(p=a, g=(0, gy, 0), s=(fu, 1, max(.02, L*u)))
    if t >= tf:
        v = lim((t - tf)/llega); o['FxQuema'] = dict(p=a + d*v/2 - Y*.002, g=(0, gy, 0), s=(.8*fu, 1, max(.02, L*v)))
        for i in range(n):
            w = (i + .5)/n
            if w <= v: k = (1 - sube(t, apaga - .5, apaga))*min(1, (t - tf - w*llega)/.10); q = a + d*w + V(.09*math.sin(i*2.4), 0, 0); k > .01 and o.update(llama(i, t, (q[0], .02, q[2]), k*(1.05 + .25*(i % 2))))
    return o
def chispas(t, golpes, C, p, n=6, s=1.0, d=(0, .8, 1)):
    """Chispas donde la cadena raspa el piso. golpes = [(t0, t1)]"""
    o = {}
    for a, b in golpes:
        if a <= t < b + .2:
            q0 = np.asarray(p(C) if callable(p) else p, float)
            for i in range(n):
                v = ((t - a)*5 + i/n) % 1.0
                if t - v/5 > b: continue
                h = i*2.4 + math.floor((t - a)*5 + i/n)*1.9; ve = uni(V(math.sin(h)*.9, .5 + .5*abs(math.cos(h)), math.cos(h)*.6) + V(*d)*.8); q = q0 + ve*.55*v - Y*.5*v*v; o[f'FxChispa{i}'] = dict(p=(q[0], max(.02, q[1]), q[2]), g=lleva(Z, ve - Y*v), s=s*1.7*(1 - v**2))
    return o
def hoyo(i, t, t0, t1, p, r, abre=.18, cierra=.18):
    k = pulso(t, t0, t0 + abre, t1 - cierra, t1); return {} if k < .01 else {f'FxHoyo{i}': dict(p=(p[0], .006, p[1]), g=(0, 40*i, 0), s=(r*k, 1, r*k))}
def pegote(i, t, t0, p, s=1.0, hasta=99): return {} if not t0 <= t < hasta else {f'FxPegote{i}': dict(p=(p[0], .004 + .001*i, p[1]), g=(0, 70*i, 0), s=(s*FORMA['d'](lim((t - t0)/.14)),)*2 + (s*FORMA['d'](lim((t - t0)/.14)),))}
def jajas(t, t0, t1, C, y=1.35, r1=3.4, n=8, vel=1.15, an=52, de=(0, 1.30, .40)):
    """La risa con eco: los JA salen en abanico y crecen."""
    o = {}
    if not t0 <= t < t1 + .9: return o
    R, f = C[0].espacio('raiz'); c = f(de)
    for i in range(n):
        x = (t - t0)*vel + i/n; v = x % 1.0; na = t - v/vel
        if na < t0 or na > t1: continue
        k = math.floor(x); a = math.radians(((i*5 + k*3) % n/(n - 1)*2 - 1)*an); d = R @ V(math.sin(a), .10*math.sin(i*2.0 + k), math.cos(a)); q = c + d*r1*v; o[f'FxJa{i}'] = dict(p=(q[0], q[1] + .10*math.sin(v*9 + i) - .25*v, q[2]), g=(0, GY, 9*math.sin(t*22 + i)), s=(.45 + 1.15*v)*min(1, v/.10)*(1 - v**4))
    return o
def revienta_chicle(t, t0, p, s=1.0, gy=GY):
    """El globo se rompe: siete jirones y la mancha azul."""
    u = (t - t0 + 1e-6)/.50; o = {}
    if 0 <= u < 1:
        for i in range(7): a = TAU*i/7 + .4; d = V(math.cos(a), .35 + math.sin(a), math.sin(a*1.7)*.8); q = np.asarray(p, float) + d*.52*s*(1 - (1 - u)**2.2) - Y*.75*u*u; o[f'FxTrozo{i}'] = dict(p=(q[0], max(.03, q[1]), q[2]), g=(200*u + 40*i, 60*i, 300*u), s=s*1.5*(1 - u**4))
    return o

# ------------------------------------------------------------------------------ la obra maestra
def mural(t, K, r, p=(0, 0), fin=99):
    """K = dict(borde=(t0, t1), ojos=t, cejas=t, nariz=t, boca=t, cresta=t, fuego=t). El borde se pinta por donde pasa ella."""
    o = {}; q = V(p[0], .010, p[1]); ap = 1 - sube(t, fin - .6, fin); a, b = K['borde']; u = (t - a)/(b - a)*24
    if ap < .02 or t < a: return o
    for i in range(24):
        w = lim((u - i)/.8)
        if w > 0: o[f'FxMural{i}'] = dict(p=q, g=(0, LEE, 0), s=(r*ap, 1, r*ap))
    for n, k in (('FxMuOjos', 'ojos'), ('FxMuCejas', 'cejas'), ('FxMuNariz', 'nariz'), ('FxMuBoca', 'boca'), ('FxMuCresta', 'cresta')):
        w = FORMA['r'](lim((t - K[k])/.22))
        if t > K[k]: o[n] = dict(p=q + Y*.001, g=(0, LEE, 0), s=(r*ap*w, 1, r*ap*w))
    return o
def en_mural(x, y, r, p=(0, 0), h=0.0): R = ry(math.radians(LEE)); v = R @ V(-x*r, 0, y*r); return V(p[0] + v[0], h, p[1] + v[2])
def arde(t, t0, t1, r, p=(0, 0), n=30):
    """Arde todo menos los ojos: las llamas evitan los dos círculos y sus bordes brillan."""
    o = {}; k = pulso(t, t0, t0 + .16, t1 - .5, t1)
    if k < .02: return o
    j = 0; i = 0
    while j < n and i < 200:
        a = i*2.39996; q = math.sqrt((i + .5)/44)*.98; i += 1; x, y = math.cos(a)*q, math.sin(a)*q
        if q > .97 or q < .17 or any(math.hypot(x - cx, y - cy) < re + .07 for cx, cy, re in OJO_M): continue
        v = en_mural(x, y, r, p); w = min(1, max(0, (t - t0 - q*.14)/.12)); o.update(llama(j, t, (v[0], .02, v[2]), k*w*(1.5 + .4*(j % 3)))); j += 1
    for i, (cx, cy, re) in enumerate(OJO_M): v = en_mural(cx, cy, r, p); o[f'FxSeguro{i}'] = dict(p=(v[0], .012, v[2]), s=(r*re, .8 + .3*math.sin(t*9 + i), r*re))
    return o

# ------------------------------------------------------------------------------ cómo se ve cada estado en quien lo recibe
def cegado(t, t0, t1, en='o:Cabeza', p=(0, 1.42, 0), gy=GY):
    o = {}; k = pulso(t, t0, t0 + .2, t1 - .25, t1)
    if k < .02: return o
    for i in range(3): o[f'FxDuda{i}'] = dict(p=np.asarray(p, float) + V((i - 1)*.17, .05*math.sin(t*4 + i*2) + (.06 if i == 1 else 0), 0), en=en, gira=False, g=(0, gy, 14*math.sin(t*3 + i*2)), s=k*(1.05 if i == 1 else .8))
    return o
def mareado(t, t0, t1, en='o:Cabeza', p=(0, 1.36, 0), r=.22):
    o = {}; k = pulso(t, t0, t0 + .12, t1 - .18, t1)
    if k < .02: return o
    for i in range(5): a = TAU*(t*1.05 + i/5); o[f'FxGiro{i}'] = dict(p=np.asarray(p, float) + V(math.sin(a)*r, .022*math.sin(t*9 + i*2), math.cos(a)*r), en=en, gira=False, g=(0, GY, t*200 + 40*i), s=k*1.1)
    return o
def frenado(t, t0, t1, p=(0, 1.42, 0), en='o:Cabeza', gy=-90): k = pulso(t, t0, t0 + .2, t1 - .25, t1); return {} if k < .02 else {'FxCaracol': dict(p=np.asarray(p, float) + V(0, .012*abs(math.sin(t*4)), 0), en=en, gira=False, g=(0, gy + 12*math.sin(t*1.4), 0), s=(k*1.5, k*1.5*(1 + .10*math.sin(t*4)), k*1.5*(1 - .10*math.sin(t*4))))}
def debilitado(t, t0, t1, p=(0, 1.42, 0), en='o:Cabeza', gy=GY):
    o = {}; k = pulso(t, t0, t0 + .15, t1 - .25, t1)
    if k < .02: return o
    for i in range(3): v = (t*1.1 + i/3) % 1.0; o[f'FxBaja{i}'] = dict(p=np.asarray(p, float) + V((i - 1)*.15, .14 - .22*v, 0), en=en, gira=False, g=(0, gy, 0), s=k*1.05*math.sin(math.pi*v)**.6)
    return o
def quemado(t, t0, t1, en='o:Pecho', de=30):
    o = {}; k = pulso(t, t0, t0 + .12, t1 - .3, t1)
    if k < .02: return o
    for i, q in enumerate(((.17, .86, .06), (-.15, .74, .10), (.05, .62, -.14), (-.10, .92, -.10))): f = .85 + .30*math.sin(t*19 + i*1.7); o[f'FxFuego{i + de}'] = dict(p=q, en=en, gira=False, g=(0, GY + 20*math.sin(t*7 + i), 8*math.sin(t*13 + i)), s=(k*.95, k*f*1.05, k*.95))
    return o
def elevado(t, t0, t1, C):
    o = {}; k = pulso(t, t0, t0 + .10, t1 - .15, t1)
    if k < .02: return o
    p = C[1].pos['Cadera']
    for j in range(3): v = (t*1.6 + j/3) % 1.0; o[f'FxSube{j}'] = dict(p=(p[0], max(.02, (p[1] - .42)*v), p[2]), s=(k*(1.15 - .35*v), k, k*(1.15 - .35*v)))
    return o
def asustado(t, t0, t1, p=(0, 1.44, 0), en='o:Cabeza', gy=GY): k = pulso(t, t0, t0 + .08, t1 - .15, t1); return {} if k < .02 else {'FxGrito': dict(p=np.asarray(p, float) + V(.010*math.sin(t*61), .02, 0), en=en, gira=False, g=(0, gy, 6*math.sin(t*50)), s=k*1.1)}
def marcado(t, t0, t1, p=(0, 1.50, 0), en='o:Cabeza', gy=GY):
    """La mordida roja sobre la cabeza: se abre y se cierra mientras dura."""
    k = pulso(t, t0, t0 + .12, t1 - .2, t1); return {} if k < .02 else {'FxMordida': dict(p=np.asarray(p, float), en=en, gira=False, g=(0, gy, 5*math.sin(t*3)), s=(k*1.0, k*(.86 + .20*abs(math.sin(t*4.5))), k))}
def amarrado(t, t0, t1, C, i_=1):
    if not t0 <= t < t1: return {}
    a, b = C[i_].pos['PieD'], C[i_].pos['PieI']; c = (a + b)/2; k = min(1, (t - t0)/.06); return {'FxAmarra': dict(p=(c[0], max(.0, c[1] - C[i_].m.tobillo), c[2]), g=(0, 25*math.sin(t*2), 0), s=k*(1.0 + .5*(1 - k)))}
def empujado(t, t0, t1, C, i_=1, d=(0, 0, 1)):
    o = {}; k = pulso(t, t0, t0 + .05, t1 - .12, t1)
    if k < .02: return o
    p = C[i_].pos['Cadera']; d = uni(np.asarray(d, float)); la = np.cross(Y, d); gy = math.degrees(math.atan2(d[0], d[2]))
    for i, (x, y) in enumerate(((.16, .85), (-.18, .62), (.10, .40), (-.08, .98))): q = p + la*x - d*(.46 + .06*i); o[f'FxRaya{i}'] = dict(p=(q[0], y, q[2]), g=(0, gy, 0), s=(k, k, .46*k + .06*math.sin(t*40 + i)))
    return o
def acelerada(t, t0, t1, C, r=.42):
    """Rayas limón que le dan vueltas."""
    o = {}; k = pulso(t, t0, t0 + .15, t1 - .2, t1)
    if k < .02: return o
    p = C[0].pos['Cadera']
    for i in range(6): o[f'FxVeloz{i}'] = dict(p=(p[0], .16 + .24*i, p[2]), g=(0, -t*560 - 137*i, 0), s=(r*k*(1 + .12*math.sin(i*2)), 1.1*k, r*k*(1 + .12*math.sin(i*2))))
    return o

# ------------------------------------------------------------------------------ ánimo
def notas_(t, t0, t1, p=(.10, 1.2, .3), n=6, r=.5, alto=.7, vel=.75, en=None):
    o = {}
    if not t0 < t < t1 + .6: return o
    for i in range(n):
        a = (t - t0)*vel + i/n; v = a % 1.0; na = t - v/vel
        if na < t0 or na > t1: continue
        h = math.floor(a)*2.399 + i*1.7; d = dict(p=np.asarray(p, float) + V(math.sin(h)*r*v + .05*math.sin(v*9 + i), alto*v, .10*math.cos(h)*v), g=(0, -30, 16*math.sin(v*8 + i)), s=1.15*min(1, v/.14)*(1 - v**4))
        if en: d.update(en=en, gira=False)
        o[f'FxNota{i}'] = d
    return o
def zetas_(t, T, p=(.10, 1.0, .06)):
    o = {}
    for i in range(3): v = (t/T*1.0 + i/3) % 1.0; o[f'FxZzz{i}'] = dict(p=np.asarray(p, float) + V(-.34*v + .04*math.sin(v*9), .74*v, .10*v), g=(0, GY, 12*math.sin(v*7)), s=(.8 + .9*v)*min(1, v/.2)*(1 - v**4))
    return o
def goteo(t, t0, t1, p, n=6, cae=.5):
    o = {}; k = pulso(t, t0, t0 + .1, t1 - .1, t1)
    if k > .02:
        for i in range(n): v = (t*1.9 + i*.37) % 1.0; o[f'FxGota{i}'] = dict(p=np.asarray(p, float) + V(.05*math.sin(i*2.1), -cae*v*v, .04*math.cos(i*3)), s=k*1.3*min(1, (1 - v)/.1))
    return o
def plumas(t, t0, p, dur=1.2):
    o = {}; u = (t - t0)/dur
    if 0 <= u < 1:
        for i in range(3): a = i*2.1; o[f'FxPluma{i}'] = dict(p=np.asarray(p, float) + V(math.cos(a)*.28*u + .05*math.sin(u*11 + i), .16*math.sin(math.pi*min(1, u*1.6)) - .30*u, math.sin(a)*.22*u), g=(60*math.sin(u*9 + i), 200*u, 40*i), s=1.3*(1 - u**4))
    return o

# ------------------------------------------------------------------------------ la versión para el juego
# El aviso del piso y los estados del que recibe los pone el juego (a él le consta si le pegó): acá se callan.
if JUEGO:
    _nada = lambda *a, **k: {}
    marca = franja = cuna = pegado = mancha_cara = frenado = debilitado = quemado = elevado = asustado = marcado = amarrado = empujado = cegado = _nada
    _mareo = mareado
    def mareado(t, t0, t1, en='o:Cabeza', *a, **k): return {} if en.startswith('o:') else _mareo(t, t0, t1, en, *a, **k)
