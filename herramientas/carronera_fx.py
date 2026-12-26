"""Efectos de la Hiena Carroñera: piezas(m) las modela y cada función mira el segundo t y devuelve {pieza Fx: lugar, giro y tamaño}. Se juntan con une(...).

Todo parece rasguñado, golpeado o forjado. El aviso del piso es una boca de trampa: un cerco de dientes hacia adentro, un dibujo rasguñado con garras (qué te va a
hacer) y un anillo de puntas que avanza A SALTOS, uno por golpe de tambor: cuando toca los dientes, pega. Con cada golpe sale del tambor un aro del mismo color.
Los golpes son esquirlas de fierro. Un color, un estado: los de carronera_tabla.py, iguales a los de los otros monstruos. El polvo, las brasas, el humo y las
chispas finas son partículas: las pone carronera_video.py leyendo de estas piezas dónde y cuándo.

Lo escrito en el piso se lee derecho desde la cámara de los videos con giro LEE; en el juego, con 180 (el jugador la mira de frente).
"""
import math, os
import numpy as np
from prismas import *
from escultura import *
from raton_ladron import bola, aro as aro_, disco
from marcial import *
from shinobi_fx import une, chispa, aro, dice, corazones
from rockero_fx import lagrimas, sudor, rubor, corazones_, humito          # ayudas de movimiento (sin dibujo propio)
import carronera as Ca, carronera_tabla as TB
from carronera import ESCALA, EC, cara_, HC, CUE, S0, S1, S2, S3, S4, O0, O1, O2, O3, H0, H1, H2, H3, L0, L1, L2, L3, R0, R1, R2, R3, NEGRO

def letras():
    import zorrillo as Zo; T = Zo.letras(); T['O'] = [[(.50, 1.0), (.14, .84), (.02, .50), (.14, .16), (.50, 0), (.86, .16), (.98, .50), (.86, .84), (.50, 1.0)]]; T['H'] = [[(.10, 1.0), (.10, 0)], [(.90, 1.0), (.90, 0)], [(.10, .50), (.90, .50)]]; T['U'] = [[(.08, 1.0), (.08, .28), (.34, 0), (.66, 0), (.92, .28), (.92, 1.0)]]; T['L'] = [[(.12, 1.0), (.12, 0), (.88, 0)]]
    T['Ñ'] = [[(.08, 0), (.08, .92)], [(.08, .92), (.92, 0)], [(.92, 0), (.92, .92)], [(.16, 1.16), (.40, 1.30), (.60, 1.14), (.84, 1.28)]]; T[','] = [[(.50, .10), (.36, -.18)]]; return T
def _lin(h): return tuple(float(x)**1.75 for x in rgb(h))          # el color que se ve en pantalla es el de la tabla
BLANCO = rgb('#fffaf0'); BEAT = TB.TIEMPO
JUEGO = os.environ.get('CARRONERA_JUEGO') == '1'          # lo prende carronera_juego.py: la versión que se mete al juego
LEE, GY = (180.0, 0) if JUEGO else (130.0, -50)          # hacia dónde se lee lo del piso y miran las palabras: a la cámara del video o al jugador, que la tiene de frente
EST = ('empujado', 'derribado', 'elevado', 'aturdido', 'frenado', 'cegado', 'debilitado', 'quemado', 'veneno', 'aterrorizado', 'enredado', 'marcado', 'se_cura', 'enfurecida', 'danio'); NUM = {e: i for i, e in enumerate(EST)}
COL = {e: (TB.ESTADOS[e][1] if e in TB.ESTADOS else '#ff2f2a') for e in EST}; MATE = {e: 'FxE_' + e for e in EST}
PALABRAS = dict(FxHorda=('HORDA!', .26, 'enfurecida', -4), FxTajo_=('TCHAC!', .24, 'danio', -5), FxTajo2=('CHAC!', .22, 'marcado', 5), FxZas=('ZAAAS!', .24, 'debilitado', 5), FxClong=('CLOOONG!', .24, 'aturdido', -5), FxFuera=('ARRIBA!', .23, 'elevado', 5), FxPum=('PUUUM!', .32, 'derribado', -5), FxNam=('ÑAM!', .27, 'se_cura', 5), FxFiu=('FIUUU', .20, 'danio', -4), FxPlaf=('PLAF!', .22, 'enredado', 5), FxBum=('BOM!', .21, 'frenado', -5), FxTuuu=('TUUUUU!', .30, 'empujado', -4), FxFsss=('FSSSH!', .24, 'quemado', 5),
                FxSplosh=('SPLOSH!', .23, 'veneno', -5), FxTonc=('TONC!', .25, 'cegado', 5), FxBurp=('BUUURP!', .25, 'veneno', -5), FxClonc=('CLONC!', .22, 'danio', 5), FxCrash=('CRASH!', .31, 'danio', -5), FxAAA=('AAAUUU!', .26, 'aterrorizado', 4), FxFin=('PUUUUM!', .42, 'danio', -4), FxAlerta=('!', .24, 'danio', 4), FxEpa=('?', .21, 'cegado', 0), FxCric=('CRIC, CRIC', .10, 'empujado', 3), FxCrac=('CRAC', .20, 'danio', 5), FxTrrr=('RRRAAA!', .22, 'danio', 5), FxShin=('SHIIING', .15, 'empujado', -4), FxPuf=('PUF', .13, 'empujado', 5), FxClinc=('CLINC', .14, 'empujado', -5), FxToc=('TOC', .13, 'empujado', 5))
ABAJO = lambda x, y, h=.006: V(-x, h, y)          # del dibujo al piso

def garra(m, P, w, mat, h=.005, alto=.008, sem=0, punta=(.05, .05)):
    """Un rasguño en el piso: ancho al medio, filudo en las puntas y con el borde quebrado. P = puntos (x, y) del dibujo."""
    P = [np.asarray(p, float) for p in P]; Q = [P[0]]
    for a, b in zip(P, P[1:]): n = max(1, int(np.linalg.norm(b - a)/max(.045, w*1.9))); Q += [a + (b - a)*(k + 1)/n for k in range(n)]
    n = len(Q); r = np.random.default_rng(sem + 3); L = []
    for i, q in enumerate(Q): d = Q[min(n - 1, i + 1)] - Q[max(0, i - 1)]; t = d/max(1e-9, np.linalg.norm(d)); la = np.array([-t[1], t[0]]); u = i/max(1, n - 1); f = min(1, punta[0] + u*4.0, punta[1] + (1 - u)*4.0); k1, k2 = w*f*r.uniform(.72, 1.16), w*f*r.uniform(.72, 1.16); L.append(np.array([ABAJO(*(q + la*k1), h), ABAJO(*(q + la*k1*.5), h + alto), ABAJO(*(q - la*k2*.5), h + alto), ABAJO(*(q - la*k2), h)]))
    m.loft(L, BLANCO, mat, (False, False), jit=0)
def diente(m, a, r0, r1, w, mat, h=.005): c, s = math.cos(a), math.sin(a); q = lambda r, x: (c*r - s*x, s*r + c*x); m.loft([np.array([ABAJO(*q(r, w*k), h), ABAJO(*q(r, 0), h + .011*k + .002), ABAJO(*q(r, -w*k), h)]) for r, k in ((r0, 1), (r0*.72 + r1*.28, .80), (r1, .04))], BLANCO, mat, (False, False), jit=0)
circ = lambda r, n=40, a0=0.0, a1=TAU, cx=0.0, cy=0.0: [(cx + math.cos(a)*r, cy + math.sin(a)*r) for a in np.linspace(a0, a1, n)]
# el dibujo de cada estado, en un cuadro de -1 a 1
DIBUJO = dict(danio=[[(-.75, .85), (-.35, -.85)], [(-.20, .95), (.20, -.95)], [(.35, .85), (.75, -.85)]], quemado=[[(0, -.9), (-.6, -.45), (-.45, .15), (-.15, .5), (0, .98)], [(0, .98), (.22, .4), (.62, .05), (.5, -.55), (0, -.9)], [(0, -.6), (.12, -.05)]], frenado=[[(math.cos(a)*(.92 - a*.075), math.sin(a)*(.92 - a*.075)) for a in np.linspace(0, 11, 34)]],
              cegado=[[(-.95, 0), (-.5, .42), (0, .55), (.5, .42), (.95, 0)], [(-.95, 0), (-.5, -.42), (0, -.55), (.5, -.42), (.95, 0)], [(-.75, -.8), (.75, .8)]], derribado=[[(-.8, .9), (-.35, .0)], [(0, 1.0), (0, .05)], [(.8, .9), (.35, .0)], [(-.95, -.55), (.95, -.55)], [(-.6, -.2), (.6, -.2)]], elevado=[[(0, -.9), (0, .9)], [(-.65, .2), (0, .95)], [(.65, .2), (0, .95)]], empujado=[[(-.95, .45), (-.1, .45)], [(-.95, -.45), (-.1, -.45)], [(.0, .85), (.9, 0)], [(.0, -.85), (.9, 0)]],
              enredado=[[(-.9, -.5), (.9, -.5)], [(-.9, .15), (.9, .15)], [(-.55, -.95), (-.55, .75)], [(.05, -.95), (.05, .9)], [(.6, -.95), (.6, .75)]], aterrorizado=[[(-.85, .85), (-.85, -.55), (-.5, -.95), (-.15, -.5), (.2, -.95), (.55, -.5), (.85, -.85)], [(.85, -.85), (.85, .4), (0, 1.0), (-.85, .4)], [(-.40, .35), (-.32, .05)], [(.40, .35), (.32, .05)]],
              debilitado=[[(0, .95), (0, -.85)], [(-.65, -.15), (0, -.92)], [(.65, -.15), (0, -.92)]], marcado=[[(-.9, .75), (-.55, .0), (-.25, .7), (0, -.05), (.25, .7), (.55, .0), (.9, .75)], [(-.7, -.7), (-.35, -.1), (0, -.75), (.35, -.1), (.7, -.7)]], aturdido=[[(math.sin(a)*(.95 if k % 2 == 0 else .40), math.cos(a)*(.95 if k % 2 == 0 else .40)) for k, a in enumerate(np.linspace(0, TAU, 11))]], veneno=[[(0, .95), (-.55, -.05), (-.55, -.55), (0, -.92), (.55, -.55), (.55, -.05), (0, .95)], [(-.25, -.35), (-.05, -.35)], [(.12, -.55), (.32, -.55)]], se_cura=[[(-.8, .5), (-.4, .1), (0, .5), (.4, .1), (.8, .5)], [(-.8, -.5), (-.4, -.1), (0, -.5), (.4, -.1), (.8, -.5)]], enfurecida=[[(-.7, -.5), (0, .3)], [(.7, -.5), (0, .3)], [(-.7, .1), (0, .95)], [(.7, .1), (0, .95)]])

def esquirla(k, n=11, s=1.0, sem=0):
    """Estallido de fierro: puntas largas y cortas, ninguna igual."""
    r = np.random.default_rng(sem); P = []
    for i in range(n): a = TAU*i/n + r.uniform(-.10, .10); L = r.choice([.10, .135, .19])*r.uniform(.9, 1.1)*s; g = TAU/n; P += [(math.cos(a - g*.42)*.050*s*k, math.sin(a - g*.42)*.050*s*k), (math.cos(a - .04)*L*k, math.sin(a - .04)*L*k)]
    return [V(x, y, 0) for x, y in P]

def piezas(m):
    from shinobi import palabra, plana, grumo; letras(); R = 'Hiena'; F = lambda n, p=(0, 0, 0), pa=R: m.pieza(n, p, pa, .002); lil = lambda a, b: (lambda *q: mz(a, b, min(1, max(0, .5 + .5*float([w for w in q if np.ndim(w) == 1][-1][1]))))); o = V(0, 0, 0)
    for e in EST: c = _lin(COL[e]); m.material(MATE[e], tuple(.05*x + .008 for x in c), emis=c, fuerza=1.12, rug=.7)
    ring = lambda r, y, n=40: np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/n for j in range(n))])
    for i in range(6): F(f'FxSplat{i}'); [plana(m, esquirla(k, 11 + i % 3, 1.0, 20 + i), .012 + z*1.6, mt) for mt, k, z in ((('FxNaranja', 'FxSol', 'FxHueso')[i % 3], 1.0, 0), ('Brillo', .55, .012))]
    for i, e in enumerate(EST): F(f'FxEstV{i}'); [plana(m, esquirla(k, 11 + i % 3, 1.0, 40 + i), .012 + z*1.6, mt) for mt, k, z in ((MATE[e], 1.0, 0), ('Brillo', .50, .012))]
    for i in range(10): F(f'FxSalpica{i}'); m.loft([np.array([V(x*w, y, z*w*.5) for x, z in ((1, 0), (.2, 1), (-1, .2), (-.1, -1))]) for y, w in ((-.045, .003), (-.01, .022), (.018, .016), (.040, .001))], (S1, O0, S2, H1)[i % 4], 'Hierro' if i % 2 else 'Oxido', jit=.05)          # esquirlas que saltan
    for k in range(3):
        for i in range(12): F(f'FxCinta{k}_{i}'); m.loft([biselada(V(0, 0, z), X, Y, .5, .10, .4) for z in (0, 1.0)], BLANCO, ('FxHueso', 'FxNaranja', 'FxRojo')[k] if i > 0 else 'Brillo', jit=0)
    for i, e in enumerate(EST): F(f'FxOnda{i}'); m.loft([ring(r, y) for r, y in ((1.0, .004), (.955, .034), (.86, .008), (.86, .002), (1.0, .002))], BLANCO, MATE[e], (False, False), jit=0); [diente(m, TAU*j/20, .86, .74, .036, MATE[e]) for j in range(20)]
    for i, e in enumerate(EST): F(f'FxBom{i}'); aro_(m, o, Z, 1.0, .040, BLANCO, MATE[e], n=30, n2=5); [m.loft([np.array([V(math.cos(a)*r - math.sin(a)*x, math.sin(a)*r + math.cos(a)*x, z) for x, z in ((w, 0), (0, .02), (-w, 0), (0, -.02))]) for r, w in ((1.02, .060), (1.20, .003))], BLANCO, MATE[e], jit=0) for a in np.linspace(0, TAU, 13)[:-1]]
    for i in range(4): F(f'FxAnillo{i}'); aro_(m, o, Z, 1.0, .045, BLANCO, ('FxNaranja', 'FxHueso', MATE['elevado'], MATE['aterrorizado'])[i], n=30, n2=5)
    # avisos: el cerco de dientes, el rasguño del medio y las puntas que avanzan con el tambor
    for i, e in enumerate(EST):
        mt = MATE[e]; F(f'FxMarca{i}'); m.loft([ring(r, y, 44) for r, y in ((1.0, .004), (.985, .013), (.955, .013), (.94, .004))], BLANCO, mt, (False, False), jit=0); [diente(m, TAU*j/22 + .04*math.sin(j*3), .955, .955 - (.150 if j % 2 else .095), .046 if j % 2 else .034, mt) for j in range(22)]
        for n_, L in enumerate(DIBUJO[e]): garra(m, [(x*.40, y*.40) for x, y in L], .052, mt, h=.006, sem=i*7 + n_)
        F(f'FxLleno{i}'); [m.loft([np.array([ABAJO(*(np.array([math.cos(a), math.sin(a)])*r + np.array([-math.sin(a), math.cos(a)])*x), h) for x, h in ((w, .004), (0, .012), (-w, .004))]) for r, w in ((.90, .050), (.94, .040), (1.0, .003))], BLANCO, mt, jit=0) for a in np.linspace(0, TAU, 19)[:-1]]
    for e in ('empujado', 'enredado', 'derribado', 'danio', 'veneno', 'cegado'):          # franjas: dos filas de dientes y flechas de punta
        F('FxFranja_' + e); mt = MATE[e]
        for s in (1, -1): garra(m, [(s*.5, q) for q in np.linspace(-.5, .5, 13)], .016, mt, sem=5, punta=(1, 1)); [m.loft([np.array([ABAJO(s*.5, q - .020, .005), ABAJO(s*(.5 - w*.5), q, .011), ABAJO(s*.5, q + .020, .005)]) if False else np.array([ABAJO(s*(.5 - x), q + (-.022 + x*.02)*k, .006) for k in (1, -1)] + [ABAJO(s*(.5 - x), q, .012)]) for x, w in ((0, 1), (.10, .3), (.150, 0))], BLANCO, mt, jit=0) for q in np.linspace(-.45, .45, 11)]
        for q in np.linspace(-.38, .38, 5): [garra(m, [(s*.24, q - .035), (0, q + .035)], .020, mt, h=.007, sem=int(q*50) + 60, punta=(.1, .6)) for s in (1, -1)]
    for i in range(4): F(f'FxCarril{i}'); mt = MATE['aterrorizado']; [garra(m, [(s*.5, q) for q in np.linspace(-.5, .5, 13)], .020, mt, sem=5 + i, punta=(1, 1)) for s in (1, -1)]; [[garra(m, [(s*.26, q - .030), (0, q + .030)], .028, mt, h=.007, sem=int(q*50) + 60 + i, punta=(.1, .6)) for s in (1, -1)] for q in np.linspace(-.40, .40, 6)]
    F('FxRoca'); grumo(m, V(0, .55, 0), .85, lil(rgb('#3a3430'), rgb('#8f8578')), 'Tela', 77, n=11, picos=.12); [m.mechon(V(math.cos(a)*.75, .05, math.sin(a)*.75), uni(V(math.cos(a), .5, math.sin(a))), .34, .24, .16, rgb('#4a423b'), rgb('#7d7367'), arriba=Y, mat='Tela') for a in np.linspace(0, TAU, 9)[:-1]]
    for e, an in (('empujado', 32), ('quemado', 34), ('debilitado', 74)):
        F('FxCuna_' + e); mt = MATE[e]; [garra(m, [(math.sin(math.radians(g))*r, math.cos(math.radians(g))*r) for r in np.linspace(.08, 1.0, 9)], .020, mt, sem=3) for g in (-an, an)]; [garra(m, [(math.sin(math.radians(g))*r, math.cos(math.radians(g))*r) for g in np.linspace(-an, an, 17)], w, mt, sem=5) for r, w in ((1.0, .022), (.66, .010), (.33, .008))]
        for g in np.linspace(-an*.92, an*.92, int(an/4)): a = math.radians(90 - g); diente(m, a, .985, .885, .030, mt)
        for n_, L in enumerate(DIBUJO[e]): garra(m, [(x*.17, .56 + y*.17) for x, y in L], .024, mt, h=.007, sem=n_)
    for n, (tx, al, e, gi) in PALABRAS.items(): F(n); _palabra(m, palabra, tx, al, MATE[e], gi)
    # lo que deja cada golpe en la tierra
    ti = rgb('#6b4a30'), rgb('#4a3120'), rgb('#2c1b11'); r = np.random.default_rng(2)
    F('FxGrieta'); [m.loft([np.array([V(math.cos(a + .12*math.sin(q*9 + a*3))*q - math.sin(a)*w, .004 + (.012 if w == 0 else 0), math.sin(a + .12*math.sin(q*9 + a*3))*q + math.cos(a)*w) for w in (-k, 0, k)]) for q, k in ((.12, .055), (.35, .045), (.6, .030), (.82, .018), (1.0, .002))], ti[2], 'Tinta', (False, False), jit=.04) for a in np.linspace(0, TAU, 10)[:-1] + r.uniform(-.2, .2, 9)]; m.loft([np.array([V(math.cos(a)*(.30 + .05*math.sin(a*5))*k, y, math.sin(a)*(.30 + .05*math.sin(a*5))*k) for a in np.linspace(0, TAU, 19)[:-1]]) for k, y in ((1.0, .004), (.85, .016), (.4, .012), (.05, .010))], [ti[1], ti[2], ti[2]], 'Tela', (False, True), jit=.05)
    F('FxCorte'); m.loft([np.array([V(x*w, .004 + (.014 if abs(x) == 1 else -.0), z) for x in (-1, -.5, .5, 1)]) for z, w in ((-.5, .010), (-.3, .055), (0, .070), (.3, .050), (.5, .008))], [ti[0], ti[2], ti[2]], 'Tela', (False, False), jit=.06); [m.mechon(V(s*.05, .0, z), uni(V(s*1.2, .8, .3*math.sin(z*30))), .085, .050, .028, ti[1], ti[0], arriba=Y, mat='Tela') for s in (1, -1) for z in (-.30, -.10, .08, .26)]          # el tajo en la tierra
    for i in range(9): F(f'FxTerron{i}'); grumo(m, o, .060 + .022*(i % 3), lil(ti[2], ti[0]), 'Tela', 60 + i, n=7, picos=.25); (i % 3 == 0) and [m.mechon(V(x, .045, 0), (x*6, 1, .2), .10, .020, .008, rgb('#4f6a2a'), rgb('#8aa84a'), arriba=Z, mat='Tela') for x in (-.02, .01, .03)]
    F('FxFoso'); m.loft([np.array([V(math.cos(a)*(.34 + .05*math.sin(a*4 + 1))*k, y, math.sin(a)*(.26 + .04*math.sin(a*3))*k) for a in np.linspace(0, TAU, 21)[:-1]]) for k, y in ((1.22, .003), (1.05, .055), (.92, .040), (.6, .012), (.04, .008))], [ti[0], ti[1], ti[2], ti[2]], 'Tela', (False, True), jit=.07)
    # fuego: el aliento de Tizón y las brasas del final
    LL = [(0, -.02), (.040, -.014), (.064, .024), (.040, .066), (.068, .104), (.036, .098), (.030, .150), (.006, .215), (-.004, .140), (-.034, .120), (-.030, .080), (-.062, .092), (-.050, .040), (-.060, .014), (-.036, -.014)]
    for i in range(34): F(f'FxFuego{i}'); [plana(m, [V((x*(1 if i % 2 else -1))*k, y*k*(.92 + .08*(i % 3)) - .02*(1 - k), 0) for x, y in (LL if i % 2 else LL[::-1])], .010 + z, mt) for mt, k, z in (('FxRojo', 1.0, 0), ('FxNaranja', .72, .012), ('FxSol', .42, .022))]
    for i in range(12): F(f'FxChispa{i}'); m.loft([ovalo((0, 0, z), X, Y, r_, r_, n=5) for z, r_ in ((-.06, .001), (0, .011), (.035, .005), (.05, .001))], BLANCO, 'FxSol' if i % 2 else 'FxNaranja', jit=0)
    F('FxQuema'); m.loft([np.array([V(math.cos(a)*(1 + .12*math.sin(a*5) + .06*math.sin(a*11))*k, y, math.sin(a)*(1 + .12*math.sin(a*5) + .06*math.sin(a*11))*k) for a in np.linspace(0, TAU, 37)[:-1]]) for k, y in ((1.0, .003), (.86, .006), (.03, .006))], [rgb('#4a3324'), rgb('#1f1510')], 'Tela', (False, True), jit=.05)
    # el estofado: el charco, las burbujas y el chorro
    F('FxCaldo'); bo = [1 + .09*math.sin(3*a + 1) + .08*math.sin(5*a + .4) + .05*math.sin(9*a + 2) for a in (TAU*k/40 for k in range(40))]; q = lambda k, y: np.array([V(math.cos(TAU*j/40)*bo[j]*k, y, math.sin(TAU*j/40)*bo[j]*k) for j in range(40)]); ve = rgb('#3f5a18'), rgb('#6d9424'), rgb('#94c238'); m.loft([q(.94, .003), q(.91, .020), q(.82, .026), q(.02, .022)], [ve[0], ve[1], ve[2]], 'Caldo', (False, True), jit=.06); [m.loft([np.array([V(math.cos(a)*r_ + math.cos(b)*s_*k, y, math.sin(a)*r_ + math.sin(b)*s_*k) for b in np.linspace(0, TAU, 11)[:-1]]) for k, y in ((1, .003), (.7, .018), (.05, .020))], ve[1], 'Caldo', (False, True), jit=.04) for a, r_, s_ in ((.4, 1.08, .07), (1.7, 1.12, .05), (2.9, 1.10, .08), (4.1, 1.12, .05), (5.3, 1.08, .06))]
    for i in range(8): F(f'FxBurbuja{i}'); bola(m, V(0, .045, 0), (.062, .055, .062), lambda u, k, c, n: ve[2] if u > .4 else ve[1], 'Caldo', n=9); m.gema(V(-.02, .085, .02), Y, .012, .006, BLANCO, 'Brillo', n=6)
    for i in range(6): F(f'FxGrumo{i}'); grumo(m, o, .085 - .008*(i % 3), lil(ve[0], ve[2]), 'Caldo', 30 + i, n=8, picos=.15)
    F('FxChorro'); m.tubo([V(0, 0, 0), V(.01, 0, .25), V(-.01, 0, .5), V(.012, 0, .75), V(0, 0, 1)], [.070, .055, .050, .060, .085], [ve[1], ve[2], ve[1]], 'Caldo', n=8, jit=.06)
    # las sombras de la horda: cuatro bestias de humo con los ojos prendidos
    neg = lambda u, k, c, n: mz(rgb('#0e0b13'), rgb('#40344f'), lim(.5 + .5*float(n[1])))
    for i in range(4):
        F(f'FxSombra{i}'); s = 1 + .08*(i % 2); m.loft([ovalo(V(0, y*s, z), X, Z, w, d, n=12, p=2.3) for y, z, w, d in ((.02, -.10, .02, .05), (.25, -.06, .16, .14), (.60, -.02, .26, .20), (.95, .02, .40, .26), (1.15, .06, .36, .24), (1.30, .14, .20, .18))], neg, 'Sombra', jit=.07); m.loft([ovalo(V(0, y*s, z), X, Y, w, h, n=11) for y, z, w, h in ((1.30, .02, .10, .10), (1.32, .16, .20, .19), (1.28, .32, .16, .13), (1.24, .46, .10, .08), (1.23, .54, .04, .03))], neg, 'Sombra', jit=.06)
        for g in (1, -1): m.mechon(V(g*.14, 1.42*s, .12), uni(V(g*.7, 1, -.15)), .27, .13, .05, rgb('#141018'), rgb('#2c2434'), arriba=Z, mat='Sombra'); m.gema(V(g*.080, 1.345*s, .345), uni(V(g*.35, .1, 1)), .042, .012, BLANCO, MATE['aterrorizado'], n=5, aplana=.55); m.tubo([V(g*.36, 1.08*s, .08), V(g*.52, .92*s, .26), V(g*.44, .86*s, .50)], [.10, .08, .05], neg, 'Sombra', n=8); [m.mechon(V(g*.44 + x, .86*s, .50), uni(V(x*3, -.2, 1)), .12, .030, .022, BLANCO, BLANCO, arriba=Y, mat=MATE['aterrorizado']) for x in (-.04, 0, .04)]
        [m.mechon(V(x, 1.235*s + .01*abs(x)*6, .47 - abs(x)*.6), (0, -1, .1), .055, .022, .016, BLANCO, BLANCO, arriba=Z, mat=MATE['aterrorizado']) for x in (-.09, -.03, .03, .09)]; m.tubo([V(.30, .2, .42), V(.40, 1.9*s, .52)], [.022, .018], rgb('#141018'), 'Sombra', n=6); m.loft([np.array([V(.40 + x, (1.86 + y)*s, .52 + z) for x, z in ((w, 0), (0, .02), (-w, 0), (0, -.02))]) for y, w in ((0, .05), (.08, .085), (.32, .004))], rgb('#2c2434'), 'Sombra', jit=.05)
        [m.mechon(V(math.sin(a)*.18, .18, math.cos(a)*.14 - .06), uni(V(math.sin(a)*1.0, -.5, math.cos(a) - .8)), .30, .11, .05, rgb('#1b1622'), rgb('#0c0a10'), arriba=Y, mat='Sombra') for a in np.linspace(0, TAU, 9)[:-1]]
    # lugar seguro: el soldado al que hay que abrazar brilla
    for i in range(3): F(f'FxSeguro{i}'); m.loft([ring(k, y, 26) for k, y in ((1.0, .004), (1.05, .10), (1.0, .20), (.975, .10), (.99, .004))], BLANCO, MATE['se_cura'], (False, False), jit=0); [m.loft([np.array([V(math.cos(a)*r_ - math.sin(a)*x, y, math.sin(a)*r_ + math.cos(a)*x) for x in (-w, 0, w)]) for r_, w, y in ((1.20, .10, .006), (1.42, .003, .006))], BLANCO, MATE['se_cura'], jit=0) for a in np.linspace(0, TAU, 5)[:-1]]
    # la sal, lo que la cura y lo que la enfurece
    for i in range(10): F(f'FxSal{i}'); m.caja(o, X, Y, Z, (.013, .013, .013), BLANCO, 'Hueso', b=.2)
    for i in range(4): F(f'FxMas{i}'); [m.caja(o, X, Y, Z, h, BLANCO, MATE['se_cura'], b=.2) for h in ((.055, .018, .016), (.018, .055, .017))]
    for i in range(4): F(f'FxFuria{i}'); plana(m, [V(x, y, 0) for x, y in ((0, .075), (.080, -.005), (.050, -.035), (0, .018), (-.050, -.035), (-.080, -.005))][::-1], .020, MATE['enfurecida'])
    # las señales de cada estado, las mismas que usan los otros monstruos
    for i in range(3): F(f'FxDuda{i}'); palabra(m, o, '?', .15 + .02*i, MATE['cegado'], BLANCO)
    for i in range(5): F(f'FxGiro{i}'); plana(m, [V(math.cos(a)*r_, math.sin(a)*r_, 0) for a, r_ in ((TAU*j/10 + math.pi/2, .056 if j % 2 == 0 else .025) for j in range(10))], .016, 'FxSol')
    F('FxCaracol'); a0, a1, a2 = rgb('#ffe98a'), rgb('#f2c22e'), rgb('#b8820f'); bola(m, V(0, .050, -.010), (.026, .046, .046), lambda u, k, c, n: a2 if u < .3 or u > .7 else a1, 'Cuero', n=12, eje=X); m.tubo([V(.030, .050 + .030*(1 - k/22)*math.cos(k*.62), -.010 + .030*(1 - k/22)*math.sin(k*.62)) for k in range(20)], [.0055]*19 + [.002], NEGRO, 'Tela', n=4, jit=0); m.tubo([V(0, .012, -.080), V(0, .014, -.02), V(0, .016, .040), V(0, .034, .066), V(0, .058, .076)], [.004, .017, .018, .015, .013], a0, 'Cuero', n=8); [m.tubo([V(s*.006, .066, .078), V(s*.014, .094, .086)], [.004, .0035], a0, 'Cuero', n=4) for s in (1, -1)]; [m.gema(V(s*.014, .096, .087), Y, .007, .006, NEGRO, 'Tinta', n=6) for s in (1, -1)]
    for i in range(3): F(f'FxBaja{i}'); plana(m, [V(x, y, 0) for x, y in ((0, -.085), (.066, -.010), (.028, -.010), (.028, .070), (-.028, .070), (-.028, -.010), (-.066, -.010))], .020, MATE['debilitado'])
    for i in range(3): F(f'FxSube{i}'); m.loft([ring(r_, y, 30) for r_, y in ((.27, 0), (.285, .012), (.27, .024), (.255, .012))], BLANCO, MATE['elevado'], (False, False), jit=0)
    F('FxGrito'); palabra(m, o, '!', .24, MATE['aterrorizado'], BLANCO); F('FxMordida'); mt = MATE['marcado']
    for sg in (1, -1):
        m.tubo([V(math.sin(a)*.135, sg*(.036 + .100*math.cos(a)), 0) for a in np.linspace(-1.15, 1.15, 13)], [.013]*13, BLANCO, mt, n=5, jit=0)
        for a in np.linspace(-.95, .95, 6): m.loft([np.array([V(math.sin(a)*.128*k + x, sg*(.030 + .094*math.cos(a)) - sg*y, z) for x, z in ((-w, 0), (0, .012), (w, 0), (0, -.012))]) for y, w, k in ((0, .019, 1), (.066, .002, .94))], BLANCO, 'Brillo', jit=0)
    for i in range(6): F(f'FxRaya{i}'); m.loft([biselada(V(0, 0, z), X, Y, w, w*.5, .5) for z, w in ((-.5, .002), (-.1, .016), (.5, .010))], BLANCO, MATE['empujado'] if i < 4 else MATE['enfurecida'], jit=0)
    for i in range(6): F(f'FxViento{i}'); m.loft([np.array([V(math.cos(a)*r_*(1 + .02*k), math.sin(a)*r_*(1 + .02*k), z) for a in np.linspace(.2 + i, 4.6 + i, 16) for k in (0,)]) for r_, z in ((.98, -.03), (1.0, 0), (.98, .03))], BLANCO, MATE['empujado'], (False, False), jit=0) if False else aro_(m, o, Z, 1.0, .052, BLANCO, MATE['empujado'], n=24, n2=4, desde=.03 + .13*i, hasta=.88 + .13*i)          # el soplido del cuerno
    for i in range(3): F(f'FxTos{i}'); m.loft([ovalo(V(0, y, 0), X, Z, r_, r_, n=7) for y, r_ in ((0, .008), (.02, .030), (.05, .026), (.07, .006))], ve[2], 'Caldo')
    # ánimo
    for i in range(5): F(f'FxCorazon{i}'); H = [(0, -.95), (.62, -.32), (.98, .22), (.84, .70), (.46, .84), (.12, .64), (0, .42), (-.12, .64), (-.46, .84), (-.84, .70), (-.98, .22), (-.62, -.32)]; plana(m, [V(x*.066, y*.066, 0) for x, y in H], .026, ('FxRojo', 'FxRosa')[i % 2]); m.gema(V(-.030, .030, .020), Z, .010, .006, BLANCO, 'Brillo', n=6)
    for i in range(6): F(f'FxNota{i}'); mt = ('FxNaranja', 'FxHueso', 'FxRojo')[i % 3]; m.gema(V(-.024, -.052, 0), Z, .034, .018, BLANCO, mt, n=9, aplana=.75); m.tubo([V(.008, -.046, 0), V(.008, .066, 0)] + ([V(.044, .040, 0), V(.052, .010, 0)] if i % 2 else [V(.008, .070, 0)]), [.0080, .0080, .010, .003] if i % 2 else [.0080, .0080, .006], BLANCO, mt, n=5, jit=0)
    for i in range(3): F(f'FxZzz{i}'); k = .040 + .011*i; m.tubo([V(-k, k, 0), V(k, k, 0), V(-k, -k, 0), V(k, -k, 0)], [.0105]*4, BLANCO, MATE['debilitado'], n=5, arriba=Z, jit=0)
    for i in range(6): F(f'FxGota{i}'); m.loft([ovalo((0, y, 0), X, Z, r_, r_, n=7) for y, r_ in ((-.016, .003), (-.010, .008), (0, .0085), (.012, .004), (.020, .0006))], BLANCO, 'FxAgua', jit=0)
    for i in range(3): F(f'FxHumo{i}'); grumo(m, o, .085, lil(rgb('#4a4448'), rgb('#9a9296')), 'Humo', 90 + i, n=8)
    F('FxLlamita'); [plana(m, [V(x*k*.42, y*k*.42, 0) for x, y in LL], .006 + z, mt) for mt, k, z in (('FxNaranja', 1.0, 0), ('FxSol', .55, .007))]          # el primer fuego de Tizón
    F('FxCadena'); m.tubo([V(0, 0, 0), V(0, .02, .5), V(0, 0, 1)], [.012]*3, rgb('#cdb98c'), 'Tela', n=5)
    K = ESCALA; up = lambda c: c*K
    for l, s in (('D', 1), ('I', -1)):
        c = up(EC[l] + V(s*.030, -.074, .050)); F('FxLagrima' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r_, r_*.8, n=9) for y, r_ in ((-.032, .005), (-.025, .019), (-.007, .025), (.015, .015), (.039, .0010))], [rgb('#5f6f8f'), BLANCO], 'FxAgua', jit=0); m.gema(c + V(-.006, -.004, .020), Z, .005, .003, BLANCO, 'Brillo', n=6)
        c = up(cara_(s*70, 14, .020)); F('FxSudor' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r_, r_*.8, n=9) for y, r_ in ((-.034, .005), (-.026, .020), (-.007, .025), (.016, .014), (.040, .0010))], BLANCO, 'FxAgua', jit=0); m.gema(c + V(-.006*s, -.004, .020), Z, .005, .003, BLANCO, 'Brillo', n=6)
        c = up(cara_(s*47, -4, .006)); n = uni(c - up(HC)); F('FxRubor' + l, c, 'Cabeza'); t, w = marco(n); m.loft([np.array([c + n*h + t*math.cos(a)*.044*k + w*math.sin(a)*.027*k for a in (TAU*j/12 for j in range(12))]) for h, k in ((-.004, 1), (.005, .92), (.007, .05))], BLANCO, 'FxRosa', jit=0)
def _palabra(m, palabra, tx, al, mt, gi):
    """Palabras con espacio: cada pedazo en su lugar."""
    P = tx.split(' ')
    if len(P) == 1: palabra(m, V(0, 0, 0), tx, al, mt, BLANCO, gira=gi, crece=.05); return
    an = .74*al*1.24; L = [an*len(p) for p in P]; x = -(sum(L) + an*.5*(len(P) - 1))/2
    for p, l in zip(P, L): palabra(m, V(x + l/2, 0, 0), p, al, mt, BLANCO, gira=gi, crece=.03); x += l + an*.5

# ------------------------------------------------------------------------------ marcas, ondas y el tambor
def _n(e): return NUM[e] if isinstance(e, str) else e
def salto_(t, t0, t1):
    """0 a 1 a saltos, uno por golpe de tambor; llega a 1 justo en t1."""
    n = max(1, int(round((t1 - t0)/BEAT))); x = (t - t0)/((t1 - t0)/n); k = math.floor(x); return min(1.0, (k + FORMA['d'](lim((x - k)/.45)))/n)
def marca(e, t, t0, t1, p, r):
    """Aviso en el piso: el cerco de dientes aparece en t0 y las puntas de adentro lo alcanzan en t1, justo cuando pega."""
    if not t0 <= t < t1: return {}
    i = _n(e); k = FORMA['r'](min(1.0, (t - t0)/.16)); u = salto_(t, t0, t1); q = V(p[0], .012, p[-1]); la = 1 + .06*math.exp(-7*(((t - t0)/BEAT) % 1.0)); return {f'FxMarca{i}': dict(p=q, g=(0, LEE, 0), s=(r*k*la, 1, r*k*la)), f'FxLleno{i}': dict(p=q + Y*.004, g=(0, 20*u, 0), s=(max(.01, r*u),  1, max(.01, r*u)))}
def franja(e, t, t0, t1, a, b, ancho=.5):
    if not t0 <= t < t1: return {}
    a, b = V(a[0], .012, a[-1]), V(b[0], .012, b[-1]); d = b - a; L = float(np.linalg.norm(d)); u = sube(t, t0, t0 + .22); k = min(1.0, (t1 - t)/.08); la = 1 + .07*math.exp(-7*(((t - t0)/BEAT) % 1.0)); return {'FxFranja_' + e: dict(p=a + d*u/2, g=(0, math.degrees(math.atan2(d[0], d[2])), 0), s=(ancho*k*la, 1, max(.02, L*u)))}
def carriles(t, t0, t1, X_, a, b, ancho=.9):
    """Cuatro carriles: por ahí van a pasar las sombras. Entre carril y carril queda un hueco."""
    if not t0 <= t < t1: return {}
    u = sube(t, t0, t0 + .30); la = 1 + .08*math.exp(-7*(((t - t0)/BEAT) % 1.0)); return {f'FxCarril{i}': dict(p=(x, .012, a + (b - a)*u/2), s=(ancho*la, 1, max(.02, (b - a)*u))) for i, x in enumerate(X_)}
def roca(p, s=1.0): return {'FxRoca': dict(p=(p[0], 0, p[-1]), g=(0, 30, 0), s=s)}
def cuna(e, t, t0, t1, p, largo, giro_=0.0): u = FORMA['r'](lim((t - t0)/.22)); la = 1 + .05*math.exp(-7*(((t - t0)/BEAT) % 1.0)); return {} if not t0 <= t < t1 else {'FxCuna_' + e: dict(p=(p[0], .012, p[-1]), g=(0, giro_, 0), s=(largo*max(.02, u)*la, 1, largo*max(.02, u)*la))}
def onda(e, t, t0, x, z, r=.9, dur=.42): return aro(_n(e), t, t0, (x, .012, z), (.10, r), dur, que='FxOnda')
def bom(t, T, C, e='danio', r=.62, en='TaParche', gy=GY, dur=.40):
    """El aro que sale del tambor con cada golpe, del color de lo que viene. Lo último es el golpe de verdad: ahí no suena."""
    o = {}
    for g in T:
        u = (t - g + 1e-6)/dur
        if 0 <= u < 1: k = r*(.30 + .70*(1 - (1 - u)**2.2)); o[f'FxBom{_n(e)}'] = dict(p=C[0].pos[en] + Y*.05, g=(0, gy, 40*u), s=(k, k, k*max(.05, (1 - u))))
    return o
def estalla(i, t, t0, p, s=1.0, e=None, gy=GY, piso=True, an=None, gotas=True):
    """Revienta: esquirlas, aro, pedazos que saltan y la onda del color del estado."""
    an = dict(elevado=2, aterrorizado=3, empujado=1).get(e, i % 2) if an is None else an; p = np.asarray(p, float); o = {}; u = (t - t0 + 1e-6)/.24; es = f'FxEstV{_n(e)}' if e else f'FxSplat{i % 6}'; ck = math.radians(gy)
    if 0 <= u < 1: o[es] = dict(p=p, g=(0, gy, 40*i + 16*u), s=s*2.2*(min(1, (u + .30)/.4)*(1 - u**3)))
    u = (t - t0 + 1e-6)/.26
    if 0 <= u < 1: q = 1 - (1 - u)**2.4; k = s*(.06 + .32*q); f = max(.02, (1 - u)**.8); o[f'FxAnillo{an}'] = dict(p=p, g=(0, gy, 0), s=(k, k, k*f))
    u = (t - t0 + 1e-6)/.46
    if gotas and 0 <= u < 1:
        for j in range(5): a = j*1.257 + i*.9; v = V(math.cos(a)*math.cos(ck), .5 + .7*abs(math.sin(a)), -math.cos(a)*math.sin(ck))*s; q = p + v*.62*u*(1.4 - .4*u) - Y*1.15*u*u*s; o[f'FxSalpica{(j + 5*(i % 2))}'] = dict(p=(q[0], max(.03, q[1]), q[2]), g=(500*u + 40*j, 90*j, 700*u), s=s*1.35*(1 - u**4))
    if piso: o.update(onda(e or 'danio', t, t0, p[0], p[2], .95*s))
    return o
def golpe(i, t, t0, p, s=1.0, en=None, gy=GY, e=None):
    u = (t - t0 + 1e-6)/.20; o = {}; ex = dict(en=en, gira=False) if en else {}
    if 0 <= u < 1: o[f'FxEstV{_n(e)}' if e else f'FxSplat{i % 6}'] = dict(p=p, g=(0, gy, 40*i + 24*u), s=s*1.7*(min(1, (u + .30)/.4)*(1 - u**2.8)), **ex)
    return o
def palabra_(n, t, t0, p, s=1.0, dura=.60, gy=GY, tiembla=.004): return dice(n, t, t0, t0 + dura, p, s, tiembla=tiembla*math.exp(-6*max(0, t - t0)), sube_=.10, gy=gy)

# ------------------------------------------------------------------------------ tierra, fuego y caldo
def grieta(t, t0, p, r=1.0, fin=99): k = FORMA['d'](lim((t - t0)/.10))*(1 - sube(t, fin - .5, fin)); return {} if t < t0 or k < .02 else {'FxGrieta': dict(p=(p[0], .004, p[-1]), s=(r*k, 1, r*k))}
def corte(t, t0, p, g=0.0, L=1.0, fin=99): k = FORMA['d'](lim((t - t0)/.06))*(1 - sube(t, fin - .4, fin)); return {} if t < t0 or k < .02 else {'FxCorte': dict(p=(p[0], .002, p[-1]), g=(0, g, 0), s=(k*(.8 + .2*L), k, L*k))}
def terrones(t, t0, p, n=7, s=1.0, v=2.6, abre=1.0, d=(0, 0, 0), de=0, dur=.85):
    """Pedazos de tierra que saltan, dan vueltas y rebotan."""
    o = {}; u = t - t0
    if not 0 <= u < dur: return o
    for i in range(n):
        a = i*2.39996 + .5; ve = V(math.cos(a)*abre*(.6 + .3*(i % 3)), v*(.70 + .16*(i % 3)), math.sin(a)*abre*(.6 + .3*(i % 3))) + np.asarray(d, float); y = p[1] + ve[1]*u - 4.9*u*u; y = y if y > .04 else .04 + abs(math.sin((u*5 + i)))*.05*max(0, 1 - u/dur); o[f'FxTerron{(i + de) % 9}'] = dict(p=(p[0] + ve[0]*u, y, p[2] + ve[2]*u), g=(u*400 + i*40, i*70, u*310), s=s*(1 - (u/dur)**5))
    return o
def llama(i, t, p, s=1.0): return {f'FxFuego{i}': dict(p=p, g=(0, GY + 25*math.sin(t*5 + i), 7*math.sin(t*13 + i)), s=(max(.002, 1.9*s), max(.002, 2.3*s*(.85 + .30*math.sin(t*17 + i*2.3))), max(.002, 1.9*s)))}
def aliento(t, t0, t1, C, a, n=26, abre=.62, vel=2.6, s=1.0, en='TiCabeza', de=(0, .150, .085)):
    """El fuego sale de la boca de Tizón hacia a y se abre: lenguas que nacen chicas, crecen y se deshacen."""
    o = {}
    if not t0 <= t < t1 + .45: return o
    b = C[0].punto(en, de) if en else np.asarray(de, float); a = np.asarray(a, float); d = a - b; la = uni(np.cross(Y, d)); ar = uni(np.cross(d, la))
    for i in range(n):
        x = (t - t0)*vel + i/n; v = x % 1.0; na = t - v/vel
        if na < t0 or na > t1: continue
        h = i*2.4 + math.floor(x)*1.7; q = b + d*v + (la*math.sin(h)*1.25 + ar*math.cos(h)*.55)*abre*v + Y*.16*v*v; k = s*(.28 + 1.15*v)*(1 - v**4); o[f'FxFuego{i}'] = dict(p=(q[0], max(.04, q[1]), q[2]), g=lleva(Y, uni(d*.9 + Y*(.25 + .5*v) + la*.3*math.sin(h))) @ ry(h), s=(1.5*k, 1.9*k*(.85 + .25*math.sin(t*31 + i)), 1.5*k))
    return o
def quema(t, t0, p, r, fin): k = sube(t, t0, t0 + .25)*(1 - sube(t, fin - .5, fin)); return {} if k < .02 else {'FxQuema': dict(p=(p[0], .004, p[-1]), s=(r*k, 1, r*k))}
def caldo(t, t0, p, r, fin=99):
    """El charco verde: crece, borbotea y al final se seca."""
    o = {}; k = FORMA['d'](lim((t - t0)/.30))*(1 - sube(t, fin - .5, fin))
    if t < t0 or k < .02: return o
    o['FxCaldo'] = dict(p=(p[0], .004, p[-1]), g=(0, 30, 0), s=(r*k, 1, r*k))
    for i in range(8): v = (t*.9 + i*.31) % 1.0; a = i*2.39996 + math.floor(t*.9 + i*.31)*1.1; q = r*k*(.25 + .55*((i*.37) % 1)); f = math.sin(math.pi*min(1, v*1.15))**.7 if v < .86 else 0; o[f'FxBurbuja{i}'] = dict(p=(p[0] + math.cos(a)*q, .014, p[-1] + math.sin(a)*q), s=max(.002, (.7 + .5*(i % 3))*f))
    return o
def chorro(t, t0, t1, a, b):
    """El caldo que cae de la olla: del borde a al piso b."""
    if not t0 <= t < t1: return {}
    a, b = np.asarray(a, float), np.asarray(b, float); u = lim((t - t0)/.12); q = a + (b - a)*u; d = q - a; w = pulso(t, t0, t0 + .06, t1 - .12, t1); return {'FxChorro': dict(p=a, g=lleva(Z, uni(d + V(0, -1e-4, 0))), s=(max(.01, 1.3*w), max(.01, 1.3*w), max(.02, float(np.linalg.norm(d)))))}
def grumos(t, t0, p, s=1.0, n=6, v=2.4):
    o = {}; u = t - t0
    if not 0 <= u < .55: return o
    for i in range(n): a = i*1.047 + .3; q = V(p[0] + math.cos(a)*.95*u, p[1] + v*(.8 + .2*(i % 2))*u - 4.9*u*u, p[2] + math.sin(a)*.95*u); o[f'FxGrumo{i}'] = dict(p=(q[0], max(.03, q[1]), q[2]), g=(u*300, i*50, 0), s=s*(1 - (u/.55)**3))
    return o
def sombra(i, t, t0, t1, a, b, s=1.0, sale=.16):
    """Un soldado de mentira que corre de a hasta b."""
    if not t0 <= t < t1 + sale: return {}
    a, b = V(a[0], 0, a[-1]), V(b[0], 0, b[-1]); d = b - a; u = lim((t - t0)/(t1 - t0)); k = min(1, (t - t0)/.16)*(1 - lim((t - t1)/sale)); return {f'FxSombra{i}': dict(p=a + d*u + Y*(.10*abs(math.sin((t - t0)*13 + i))), g=giro(14, 0, 0) if False else (0, math.degrees(math.atan2(d[0], d[2])), 5*math.sin((t - t0)*13 + i)), s=(s*k*(1.0 + .5*(1 - k)), s*max(.02, k), s*(1.0 + .45*(1 - k))))}
def chispas(t, golpes, p, n=8, s=1.0, d=(0, .8, 1), C=None):
    o = {}
    for a, b in golpes:
        if a <= t < b + .2:
            q0 = np.asarray(p(C) if callable(p) else p, float)
            for i in range(n):
                v = ((t - a)*5 + i/n) % 1.0
                if t - v/5 > b: continue
                h = i*2.4 + math.floor((t - a)*5 + i/n)*1.9; ve = uni(V(math.sin(h)*.9, .5 + .5*abs(math.cos(h)), math.cos(h)*.6) + V(*d)*.8); q = q0 + ve*.55*v - Y*.5*v*v; o[f'FxChispa{i}'] = dict(p=(q[0], max(.02, q[1]), q[2]), g=lleva(Z, ve - Y*v), s=s*1.7*(1 - v**2))
    return o
def sal(t, golpes, p, en=None):
    o = {}
    for a, b in golpes:
        if a <= t < b + .35:
            for i in range(10):
                v = ((t - a)*2.8 + i/10) % 1.0
                if not a <= t - v/2.8 <= b: continue
                q = np.asarray(p, float) + V(.10*math.sin(i*2.4), -.75*v*v - .05*v, .10*math.cos(i*3.1)); o[f'FxSal{i}'] = dict(p=(q[0], max(.02, q[1]), q[2]), g=(t*300 + i*30, i*50, 0), s=1.15*(1 - v**6))
    return o
def cura(t, t0, C, n=4, dur=1.1, y=1.0):
    o = {}
    for i in range(n):
        v = (t - t0 - .10*i)/dur
        if 0 <= v < 1: p = C[0].pos['Cadera']; o[f'FxMas{i}'] = dict(p=(p[0] + .34*math.sin(i*2.1), y + .75*v, p[2] + .34*math.cos(i*2.1)), g=(0, GY, 0), s=1.5*min(1, v/.12)*(1 - v**3))
    return o
def furia(t, t0, t1, C, i_=0):
    """Flechas rojas que suben: pega más fuerte."""
    o = {}; k = pulso(t, t0, t0 + .12, t1 - .2, t1)
    if k < .02: return o
    p = C[i_].pos['Cadera']
    for i in range(4): v = (t*1.25 + i/4) % 1.0; a = i*1.57 + .8; o[f'FxFuria{i}'] = dict(p=(p[0] + .52*math.cos(a), .25 + 1.35*v, p[2] + .52*math.sin(a)), g=(0, GY, 0), s=1.6*k*math.sin(math.pi*v)**.6)
    return o
def soplido(t, t0, t1, a, d, largo=3.4, r=(.12, .95)):
    """Los aros del cuerno: salen de la boca y crecen."""
    o = {}; a = np.asarray(a, float); d = uni(np.asarray(d, float))
    if not t0 <= t < t1 + .5: return o
    for i in range(6):
        x = (t - t0)*2.2 + i/6; v = x % 1.0; na = t - v/2.2
        if na < t0 or na > t1: continue
        k = r[0] + (r[1] - r[0])*v; o[f'FxViento{i}'] = dict(p=a + d*largo*v, g=lleva(Z, d) @ rz(t*7 + i), s=(k, k, k*max(.05, 1 - v**2)))
    return o
def seguro(i, t, t0, t1, p, r=.42): k = pulso(t, t0, t0 + .15, t1 - .2, t1); la = 1 + .10*math.exp(-7*((t/BEAT) % 1.0)); return {} if k < .02 else {f'FxSeguro{i}': dict(p=(p[0], .012, p[-1]), g=(0, 45 + 20*t, 0), s=(r*k*la, k*(1.0 + .3*math.sin(t*9 + i)), r*k*la))}

# ------------------------------------------------------------------------------ cómo se ve cada estado en quien lo recibe
def cegado(t, t0, t1, en='o:Cabeza', p=(0, 1.46, 0), gy=GY):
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
def envenenado(t, t0, t1, en='o:Cabeza', p=(0, 1.40, .05)):
    """Burbujas verdes que le suben de la cabeza."""
    o = {}; k = pulso(t, t0, t0 + .15, t1 - .3, t1)
    if k < .02: return o
    for i in range(3): v = (t*1.0 + i/3) % 1.0; o[f'FxTos{i}'] = dict(p=np.asarray(p, float) + V(.13*math.sin(i*2.1 + v*3), .28*v, .06*math.cos(i*2)), en=en, gira=False, s=k*1.5*math.sin(math.pi*v)**.6)
    return o
def elevado(t, t0, t1, C):
    o = {}; k = pulso(t, t0, t0 + .10, t1 - .15, t1)
    if k < .02: return o
    p = C[1].pos['Cadera']
    for j in range(3): v = (t*1.6 + j/3) % 1.0; o[f'FxSube{j}'] = dict(p=(p[0], max(.02, (p[1] - .42)*v), p[2]), s=(k*(1.15 - .35*v), k, k*(1.15 - .35*v)))
    return o
def asustado(t, t0, t1, p=(0, 1.44, 0), en='o:Cabeza', gy=GY): k = pulso(t, t0, t0 + .08, t1 - .15, t1); return {} if k < .02 else {'FxGrito': dict(p=np.asarray(p, float) + V(.010*math.sin(t*61), .02, 0), en=en, gira=False, g=(0, gy, 6*math.sin(t*50)), s=k*1.1)}
def marcado(t, t0, t1, p=(0, 1.50, 0), en='o:Cabeza', gy=GY): k = pulso(t, t0, t0 + .12, t1 - .2, t1); return {} if k < .02 else {'FxMordida': dict(p=np.asarray(p, float), en=en, gira=False, g=(0, gy, 5*math.sin(t*3)), s=(k*1.0, k*(.86 + .20*abs(math.sin(t*4.5))), k))}
def empujado(t, t0, t1, C, i_=1, d=(0, 0, 1)):
    o = {}; k = pulso(t, t0, t0 + .05, t1 - .12, t1)
    if k < .02: return o
    p = C[i_].pos['Cadera']; d = uni(np.asarray(d, float)); la = np.cross(Y, d); gy = math.degrees(math.atan2(d[0], d[2]))
    for i, (x, y) in enumerate(((.16, .85), (-.18, .62), (.10, .40), (-.08, .98))): q = p + la*x - d*(.46 + .06*i); o[f'FxRaya{i}'] = dict(p=(q[0], y, q[2]), g=(0, gy, 0), s=(k, k, .46*k + .06*math.sin(t*40 + i)))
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
def puf(t, t0, p, s=1.0, dur=.6, d=(0, .35, 0)):
    """Tres bolitas de humo: el fuego que no le sale a Tizón."""
    o = {}; u = (t - t0)/dur
    if 0 <= u < 1:
        for i in range(3): q = np.asarray(p, float) + np.asarray(d, float)*u*(1 + .4*i) + V(.05*math.sin(i*2.2)*u, .05*i*u, .05*math.cos(i*2.2)*u); o[f'FxHumo{i}'] = dict(p=q, g=(0, 60*i, 90*u), s=s*(.35 + .9*u)*(1 - u**3))
    return o

# ------------------------------------------------------------------------------ la versión para el juego
# El aviso del piso, el charco y los estados del que recibe los pone el juego (a él le consta si le pegó): acá se callan.
if JUEGO:
    _nada = lambda *a, **k: {}
    marca = franja = cuna = carriles = seguro = roca = caldo = chorro = frenado = debilitado = quemado = envenenado = elevado = asustado = marcado = empujado = _nada
    _mareo, _ciego = mareado, cegado
    def mareado(t, t0, t1, en='o:Cabeza', *a, **k): return {} if en.startswith('o:') else _mareo(t, t0, t1, en, *a, **k)
    def cegado(t, t0, t1, en='o:Cabeza', *a, **k): return {} if en.startswith('o:') else _ciego(t, t0, t1, en, *a, **k)
