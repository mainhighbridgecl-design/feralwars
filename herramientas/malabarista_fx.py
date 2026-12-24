"""Efectos de la Salamandra Malabarista: piezas(m) las modela y cada función mira el segundo t y devuelve {pieza Fx: lugar, giro y tamaño}. Se juntan con une(...).

Todo es de función: el aviso es una marquesina en el piso (un aro de ampolletas que corren, el dibujo de neón que dice qué te va a hacer y los puntos que
crecen hasta el borde), los golpes son fuegos artificiales con papel picado y las palabras son de afiche. Un color, un estado: los de malabarista_tabla.py,
iguales a los de los otros monstruos. El humo fino, las chispas y las brasas son partículas: las pone el juego (o el video) leyendo de estas piezas.

Lo que está en el piso se lee derecho desde la cámara de los videos con giro LEE; en el juego, con 180 (el jugador la mira de frente).
"""
import math
import numpy as np
from prismas import *
from escultura import *
from raton_ladron import bola, aro as aro_, disco
from marcial import *
from shinobi_fx import une, chispa, aro, dice, corazones
from rockero_fx import lagrimas, sudor, rubor, corazones_, humito          # ayudas de movimiento (sin dibujo propio)
import malabarista_tabla as TB
from malabarista import EC, cara_, HC, K0, K1, K2, K3, F0, F1, F2, F3, T0, T1, T2, T3, B0, B1, B2, R0, R1, R2, R3, A0, A1, A2, llama, lava, tono

def _lin(h): return tuple(float(x)**1.75 for x in rgb(h))          # el color que se ve en pantalla es el de la tabla
BLANCO, NEGRO, LEE = rgb('#fffaf0'), rgb('#1c161a'), 130.0; C8 = TB.TIEMPO
EST = ('empujado', 'derribado', 'elevado', 'aturdido', 'frenado', 'cegado', 'debilitado', 'quemado', 'enredado', 'marcado', 'curada', 'danio'); NUM = {e: i for i, e in enumerate(EST)}
COL = {e: (TB.ESTADOS[e][1] if e in TB.ESTADOS else '#f22a2a') for e in EST}; MATE = {e: 'FxE_' + e for e in EST}
PALABRAS = dict(FxZas=('ZAS!', .24, 'danio', -5), FxPaf=('PAF!', .26, 'danio', 5), FxPum0=('PUM!', .20, 'quemado', -5), FxPum1=('PUM!', .24, 'danio', 5), FxPum2=('PUM!', .22, 'quemado', 6), FxFuaa=('FUAAA!', .28, 'quemado', -4), FxAlto=('¡ALTO!', .27, 'quemado', 4), FxHop=('¡HOP!', .27, 'elevado', -5), FxTachan=('¡TACHÁN!', .22, 'quemado', 4), FxClonc=('CLONC!', .29, 'danio', -5), FxBoing0=('BOING!', .20, 'frenado', 5), FxBoing1=('BOING!', .22, 'frenado', -5),
                FxBoing2=('BOING!', .26, 'frenado', 4), FxFlash=('FLASH!', .28, 'cegado', -4), FxClac=('CLAC!', .24, 'enredado', 5), FxPlaf=('PLAF!', .28, 'derribado', -5), FxOle=('¡OLÉ!', .25, 'aturdido', 5), FxFiu0=('FIUUU', .15, 'marcado', -4), FxFiu1=('FIUUU', .15, 'marcado', 4), FxBravo=('¡BRAVO!', .22, 'curada', 4), FxUy=('¡UY!', .22, 'danio', -5), FxUno=('UNO', .22, 'quemado', -4), FxDos=('DOS', .24, 'quemado', 4), FxTres=('TRES', .26, 'quemado', -3), FxPlop=('PLOP!', .25, 'debilitado', 5),
                FxFuncion=('¡FUNCIÓN!', .22, 'quemado', 4), FxPrrt=('PRRRT!', .17, 'quemado', -5), FxFin=('¡TACHÁN!', .34, 'aturdido', -3), FxAlerta=('!', .24, 'danio', 4), FxPica=('¡PICA!', .20, 'quemado', 5), FxZum=('ZUM!', .22, 'empujado', -5), FxPuf=('PUF', .16, 'empujado', 4),
                FxAchis=('¡ACHÍS!', .26, 'empujado', -4), FxHic=('¡HIC!', .18, 'quemado', 6), FxBu=('¡BU!', .24, 'cegado', -5), FxPlic=('PLIC', .13, 'debilitado', 6), FxPsss=('PSSS', .16, 'empujado', -5), FxClin=('CLIN!', .15, 'aturdido', 5), FxTic0=('TIC', .12, 'danio', -8), FxTic1=('TIC', .12, 'danio', 7), FxTic2=('TOC', .15, 'danio', -5), FxShh=('SHHH', .15, 'empujado', 4))
# el dibujo de cada estado, en un cuadro de -1 a 1 (los mismos de los otros monstruos)
_st = [(.95*math.sin(TAU*k/5*2), .95*math.cos(TAU*k/5*2)) for k in range(6)]
DIBUJO = dict(danio=[[(-.7, -.7), (.7, .7)], [(-.7, .7), (.7, -.7)]], quemado=[[(0, -.9), (-.55, -.55), (-.60, 0), (-.28, .30), (-.30, .02), (-.02, .45), (0, .95), (.38, .40), (.42, .10), (.62, .30), (.62, -.45), (.30, -.82), (0, -.9)]], frenado=[[(math.cos(a)*(.92 - a*.075), math.sin(a)*(.92 - a*.075)) for a in np.linspace(0, 11, 34)]],
              cegado=[[(-.95, 0), (-.5, .42), (0, .55), (.5, .42), (.95, 0), (.5, -.42), (0, -.55), (-.5, -.42), (-.95, 0)], [(-.75, -.75), (.75, .75)]], derribado=[[(-.9, -.5), (.9, -.5)], [(-.5, .7), (-.1, .1), (.5, .3)], [(.5, .3), (.18, .62)], [(.5, .3), (.12, -.05)]], elevado=[[(0, -.9), (0, .8)], [(-.6, .2), (0, .85), (.6, .2)]], empujado=[[(-.9, 0), (.8, 0)], [(.2, .6), (.85, 0), (.2, -.6)]],
              enredado=[[(-.6, .1), (-.6, -.8), (.6, -.8), (.6, .1), (-.6, .1)], [(-.38, .1), (-.38, .5), (0, .85), (.38, .5), (.38, .1)]], aturdido=[_st], debilitado=[[(0, .9), (0, -.8)], [(-.6, -.2), (0, -.85), (.6, -.2)]], curada=[[(-.8, 0), (.8, 0)], [(0, -.8), (0, .8)]],
              marcado=[[(-.9, .3), (-.6, -.15), (-.3, .3), (0, -.15), (.3, .3), (.6, -.15), (.9, .3)], [(-.9, -.6), (-.6, -.2), (-.3, -.6), (0, -.2), (.3, -.6), (.6, -.2), (.9, -.6)]])
ABAJO = lambda x, y, h=.006: V(-x, h, y)          # del dibujo al piso
PIC = (R1, T1, A1, B0, F2)          # papel picado
ANCHO_CEBRA, LARGO_CEBRA = 2.10, 1.60          # el paso de cebra, el lugar seguro del Gran final

def neon(m, P, w, mat, h=.012, n=5): m.tubo([ABAJO(x, y, h) for x, y in P], [w]*len(P), BLANCO, mat, n=n, arriba=Y, aplana=.55, jit=0)
def foco_(m, x, y, r, col, mat, h=.018): m.gema(ABAJO(x, y, h), Y, r, r*.95, col, mat, n=7, h2=r*.3)
def bordes(n=24, r=1.0): return [(math.cos(TAU*(k + .5)/n)*r, math.sin(TAU*(k + .5)/n)*r) for k in range(n)]
def estalla_(k, n=12, s=1.0, r0=.055, r1=.165): return [V(math.cos(TAU*j/(2*n))*(r1 if j % 2 == 0 else r0)*k*s*(1 if j % 4 else 1.12), math.sin(TAU*j/(2*n))*(r1 if j % 2 == 0 else r0)*k*s*(1 if j % 4 else 1.12), 0) for j in range(2*n)]

def piezas(m):
    from shinobi import palabra, plana, grumo, nubecita, TRAZOS; from punk import letras; letras(); TRAZOS.setdefault('Á', TRAZOS['A'] + [[(.46, 1.14), (.68, 1.36)]]); TRAZOS.setdefault('É', TRAZOS['E'] + [[(.42, 1.14), (.64, 1.36)]]); TRAZOS.setdefault('Í', TRAZOS['I'] + [[(.42, 1.14), (.64, 1.36)]]); TRAZOS.setdefault('Ú', TRAZOS['U'] + [[(.42, 1.14), (.64, 1.36)]])
    R = 'Salamandra'; F = lambda n, p=(0, 0, 0), pa=R: m.pieza(n, p, pa, .002); lil = lambda a, b: (lambda *q: mz(a, b, min(1, max(0, .5 + .5*float([w for w in q if np.ndim(w) == 1][-1][1]))))); o = V(0, 0, 0); m.material('Sombra', (.02, .015, .03), rug=1.0, alfa=.40)
    for e in EST: c = _lin(COL[e]); m.material(MATE[e], tuple(.05*x + .008 for x in c), emis=c, fuerza=1.12, rug=.7)
    ring = lambda r, y, n=40: np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/n for j in range(n))])
    # avisos: la marquesina
    CAB, AMP = rgb('#463d56'), rgb('#fff0cc')
    for i, e in enumerate(EST):
        if e == 'curada': continue
        mt = MATE[e]; F(f'FxMarca{i}'); m.loft([ring(r, y, 48) for r, y in ((1.030, .002), (1.022, .018), (.978, .018), (.970, .002))], CAB, 'Tela', (False, False), jit=.02); [foco_(m, x, y, .024, AMP, 'Tela') for x, y in bordes()]; m.loft([ring(r, y, 40) for r, y in ((.905, .003), (.900, .010), (.880, .010), (.875, .003))], BLANCO, mt, (False, False), jit=0); [neon(m, [(x*.40, y*.40) for x, y in L], .034, mt) for L in DIBUJO[e]]
        for g in range(3): F(f'FxFocos{i}_{g}'); [foco_(m, x, y, .046, BLANCO, mt if (k // 3) % 2 else 'Sol', .020) for k, (x, y) in enumerate(bordes()) if k % 3 == g]
        F(f'FxLleno{i}'); [foco_(m, math.cos(a)*(.90 + .05*(k % 2)), math.sin(a)*(.90 + .05*(k % 2)), .021 + .010*(k % 2), BLANCO, mt, .008) for k, a in enumerate(np.linspace(0, TAU, 33)[:-1])]
    for e in ('danio', 'derribado', 'marcado', 'quemado', 'empujado'):          # franjas: dos corridas de luces y flechas
        F('FxFranja_' + e); mt = MATE[e]
        for x in (.5, -.5): m.loft([biselada(ABAJO(x, q, .008), X, Y, .020, .008, .4) for q in (-.5, .5)], CAB, 'Tela', jit=.02); [m.loft([biselada(ABAJO(x, q + d, .018), X, Y, w, w*.7, .5) for d, w in ((-.013, .010), (-.007, .036), (.007, .036), (.013, .010))], BLANCO, mt if k % 2 else 'Sol', jit=0) for k, q in enumerate(np.linspace(-.46, .46, 12))]
        for q in np.linspace(-.38, .38, 5): m.loft([np.array([ABAJO(w, z, .004), ABAJO(0, z, .012), ABAJO(-w, z, .004)]) for z, w in ((q - .035, .26), (q + .030, .004))], BLANCO, mt, jit=0); m.loft([np.array([ABAJO(w, z, .005), ABAJO(0, z, .013), ABAJO(-w, z, .005)]) for z, w in ((q - .055, .27), (q - .045, .26))], BLANCO, mt, jit=0)
    for e, an in (('quemado', 27), ):
        F('FxCuna_' + e); mt = MATE[e]; [m.tubo([ABAJO(math.sin(math.radians(g))*r, math.cos(math.radians(g))*r, .010) for r in np.linspace(.08, 1.0, 9)], [.010]*9, BLANCO, mt, n=5, arriba=Y, aplana=.6, jit=0) for g in (-an, an)]
        [foco_(m, math.sin(math.radians(g))*r, math.cos(math.radians(g))*r, .017, BLANCO, 'Sol', .016) for g in (-an, an) for r in np.linspace(.16, .94, 7)]; [m.tubo([ABAJO(math.sin(math.radians(g))*r, math.cos(math.radians(g))*r, .008) for g in np.linspace(-an, an, 13)], [w]*13, BLANCO, mt, n=5, arriba=Y, aplana=.6, jit=0) for r, w in ((1.0, .013), (.66, .006), (.33, .005))]; [neon(m, [(x*.15, .60 + y*.15) for x, y in L], .015, mt) for L in DIBUJO[e]]
    for i, e in enumerate(EST): F(f'FxOnda{i}'); m.loft([ring(r, y) for r, y in ((1.0, .004), (.960, .030), (.885, .010), (.885, .002), (1.0, .002))], BLANCO, MATE[e], (False, False), jit=0)
    for i in range(4): F(f'FxAnillo{i}'); aro_(m, o, Z, 1.0, .040, BLANCO, ('FxSol', 'FxNaranja', MATE['elevado'], 'FxHueso')[i], n=30, n2=5)
    # golpes: fuegos artificiales
    for i, e in enumerate(EST): F(f'FxEstV{i}'); plana(m, estalla_(1.0), .012, MATE[e]); plana(m, estalla_(.62, 8), .030, 'Sol'); plana(m, estalla_(.34, 6), .044, 'Brillo'); [m.gema(V(math.cos(a)*.205, math.sin(a)*.205, 0), Z, .014, .010, BLANCO, MATE[e] if k % 2 else 'Sol', n=6, h2=.010) for k, a in enumerate(np.linspace(0, TAU, 13)[:-1])]
    for i in range(6): F(f'FxGolpe{i}'); mt = ('FxSol', 'FxNaranja', 'FxHueso', 'FxSol', 'FxRojo', 'FxNaranja')[i]; plana(m, estalla_(1.0, 9 + i % 3), .012, mt); plana(m, estalla_(.52, 7), .032, 'Brillo')
    for i in range(6): F(f'FxEstrella{i}'); plana(m, [V(math.cos(a)*r, math.sin(a)*r, 0) for a, r in ((TAU*j/10 + math.pi/2, .068 if j % 2 == 0 else .030) for j in range(10))], .020, ('FxSol', 'FxRojo', 'FxNaranja')[i % 3])
    for i in range(24): F(f'FxPapel{i}'); m.loft([np.array([V(x*w, .010*math.sin(z*60), z) for x in (-1, 0, 1)]) + V(0, .001, 0)*k for k, z, w in ((0, -.022, .012), (0, -.007, .013), (0, .007, .013), (0, .022, .012))], PIC[i % 5], 'Papel', (False, False), jit=.05); m.loft([np.array([V(-x*w, .010*math.sin(z*60) - .0015, z) for x in (-1, 0, 1)]) for z, w in ((-.022, .012), (-.007, .013), (.007, .013), (.022, .012))], PIC[(i + 1) % 5]*.8, 'Papel', (False, False), jit=.05)
    for k in range(3):
        for i in range(12): F(f'FxCinta{k}_{i}'); m.loft([biselada(V(0, 0, z), X, Y, .5, .10, .4) for z in (0, 1.0)], BLANCO, (('Lava', 'Sol', 'FxHueso')[k] if i > 1 else 'Sol') if k < 2 else 'FxHueso', jit=0)
    # fuego
    for i in range(30): F(f'FxFuego{i}'); llama(m, o - Y*.010, Y, .165 + .02*(i % 3), .058, 4, 100 + i, fuera=.35)
    for i in range(18): F(f'FxSoplo{i}'); grumo(m, o, .085, BLANCO, ('Sol', 'Lava', 'Lava', 'Brasa')[(i*7) % 4], 30 + i, n=8, picos=.55)
    for i in range(6):
        F(f'FxQuema{i}'); bo = [1 + .14*math.sin(3*a + i) + .11*math.sin(5*a + 2*i) + .07*math.sin(9*a + 1) for a in (TAU*k/26 for k in range(26))]; q = lambda k, y: np.array([V(math.cos(TAU*j/26)*bo[j]*k*.30, y, math.sin(TAU*j/26)*bo[j]*k*.30) for j in range(26)]); m.loft([q(1.0, .003), q(.97, .010), q(.88, .009)], F2, 'Brasa', (False, False), jit=0); m.loft([q(.90, .008), q(.62, .007), q(.04, .006)], [rgb('#3a2a22'), rgb('#241914')], 'Tela', (False, True), jit=.05)
    for i in range(10): F(f'FxHumo{i}'); nubecita(m, .085, lil(rgb('#6a6472'), rgb('#cfc8d2')) if i < 6 else lil(rgb('#c9c2cc'), rgb('#fbf8ff')), 60 + i, 4)
    for i in range(14): F(f'FxChispa{i}'); m.loft([ovalo((0, 0, z), X, Y, r, r, n=5) for z, r in ((-.07, .001), (0, .011), (.035, .005), (.05, .001))], BLANCO, 'FxSol' if i % 2 else 'FxNaranja', jit=0)
    for i in range(6): F(f'FxSombra{i}'); m.loft([ring(k, .006, 34) for k in (1.0, .985, .02)], BLANCO, 'Sombra', (False, True), jit=0)
    F('FxDestello'); [plana(m, [r_ @ q for q in estalla_(6.0, 10, 1.0, .030, .165)], .05, mt) for r_, mt in ((I3, 'Brillo'), (rx(.9), 'Bicho'), (ry(1.1), 'Bicho'), (rx(-.8) @ ry(-.7), 'Brillo'))]
    # el paso de cebra: seis franjas y su borde de luces
    F('FxCebra')
    for i in range(6): x = ANCHO_CEBRA*((i + .5)/6 - .5); m.loft([np.array([V(x + w*ANCHO_CEBRA/22, y, z*LARGO_CEBRA/2) for w, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))])[::-1] for y in (.004, .016)], BLANCO, 'FxHueso', (False, True), jit=0)
    F('FxCebraLuz')
    for s in (1, -1): x = s*(ANCHO_CEBRA/2 + .10); m.loft([biselada(V(x, .016, z), X, Y, .030, .012, .4) for z in (-LARGO_CEBRA/2 - .08, LARGO_CEBRA/2 + .08)], BLANCO, MATE['curada'], jit=0); z = s*(LARGO_CEBRA/2 + .10); m.loft([biselada(V(x_, .016, z), Z, Y, .030, .012, .4) for x_ in (-ANCHO_CEBRA/2 - .12, ANCHO_CEBRA/2 + .12)], BLANCO, MATE['curada'], jit=0)
    for i in range(3): F(f'FxSeguro{i}'); m.loft([np.array([V(x*(ANCHO_CEBRA/2 + .10)*k, y, z*(LARGO_CEBRA/2 + .10)*k) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for y, k in ((0, 1.0), (.030, 1.012), (.060, 1.0), (.030, .988), (0, 1.0))], BLANCO, MATE['curada'], (False, False), jit=0)
    # palabras
    for n, (tx, al, e, gi) in PALABRAS.items(): F(n); palabra(m, o, tx, al, MATE[e], BLANCO, gira=gi, crece=.04)
    for i in range(8): F(f'FxClap{i}'); palabra(m, o, 'CLAP', .13 + .02*(i % 3), (MATE['curada'], 'FxSol', 'FxHueso')[i % 3], BLANCO, gira=(-9, 7, -4, 10, -6)[i % 5], crece=.04)
    # las señales de cada estado, las mismas que usan los otros monstruos
    for i in range(3): F(f'FxDuda{i}'); palabra(m, o, '?', .15 + .02*i, MATE['cegado'], BLANCO)
    for i in range(5): F(f'FxGiro{i}'); plana(m, [V(math.cos(a)*r, math.sin(a)*r, 0) for a, r in ((TAU*j/10 + math.pi/2, .056 if j % 2 == 0 else .025) for j in range(10))], .016, 'FxSol')
    F('FxCaracol'); a0, a1, a2 = rgb('#ffe98a'), rgb('#f2c22e'), rgb('#b8820f'); bola(m, V(0, .050, -.010), (.026, .046, .046), lambda u, k, c, n: a2 if u < .3 or u > .7 else a1, 'Laca', n=12, eje=X); m.tubo([V(.030, .050 + .030*(1 - k/22)*math.cos(k*.62), -.010 + .030*(1 - k/22)*math.sin(k*.62)) for k in range(20)], [.0055]*19 + [.002], K2, 'Tela', n=4, jit=0); m.tubo([V(0, .012, -.080), V(0, .014, -.02), V(0, .016, .040), V(0, .034, .066), V(0, .058, .076)], [.004, .017, .018, .015, .013], a0, 'Laca', n=8); [m.tubo([V(s*.006, .066, .078), V(s*.014, .094, .086)], [.004, .0035], a0, 'Laca', n=4) for s in (1, -1)]; [m.gema(V(s*.014, .096, .087), Y, .007, .006, NEGRO, 'Tinta', n=6) for s in (1, -1)]
    for i in range(3): F(f'FxBaja{i}'); plana(m, [V(x, y, 0) for x, y in ((0, -.085), (.066, -.010), (.028, -.010), (.028, .070), (-.028, .070), (-.028, -.010), (-.066, -.010))], .020, MATE['debilitado'])
    for i in range(3): F(f'FxSube{i}'); m.loft([ring(r, y, 30) for r, y in ((.27, 0), (.285, .012), (.27, .024), (.255, .012))], BLANCO, MATE['elevado'], (False, False), jit=0)
    for i in range(5): F(f'FxCura{i}'); plana(m, [V(x, y, 0) for x, y in ((.022, .070), (.022, .022), (.070, .022), (.070, -.022), (.022, -.022), (.022, -.070), (-.022, -.070), (-.022, -.022), (-.070, -.022), (-.070, .022), (-.022, .022), (-.022, .070))], .020, MATE['curada'])
    F('FxBlanco'); mt = MATE['marcado']; [m.loft([np.array([V(math.cos(a)*r*k, math.sin(a)*r*k, z) for a in (TAU*j/26 for j in range(26))]) for k, z in ((1.0, 0), (1.03, .010), (.90, .010), (.87, 0), (.90, -.010), (1.03, -.010), (1.0, 0))], BLANCO, mt_, (False, False), jit=0) for r, mt_ in ((.135, mt), (.078, 'Brillo'))]; m.gema(o, Z, .036, .016, BLANCO, mt, n=12, h2=.016); [m.tubo([V(math.cos(a)*.105, math.sin(a)*.105, 0), V(math.cos(a)*.175, math.sin(a)*.175, 0)], [.011]*2, BLANCO, mt, n=5, jit=0) for a in np.linspace(0, TAU, 5)[:-1]]          # marcado: un blanco de tiro
    for i in range(6): F(f'FxRaya{i}'); m.loft([biselada(V(0, 0, z), X, Y, w, w*.5, .5) for z, w in ((-.5, .002), (-.1, .016), (.5, .010))], BLANCO, MATE['empujado'], jit=0)
    # ánimo
    for i in range(5): F(f'FxCorazon{i}'); H = [(0, -.95), (.62, -.32), (.98, .22), (.84, .70), (.46, .84), (.12, .64), (0, .42), (-.12, .64), (-.46, .84), (-.84, .70), (-.98, .22), (-.62, -.32)]; plana(m, [V(x*.066, y*.066, 0) for x, y in H], .026, ('FxRojo', 'FxRosa')[i % 2]); m.gema(V(-.030, .030, .020), Z, .010, .006, BLANCO, 'Brillo', n=6)
    for i in range(6): F(f'FxNota{i}'); mt = ('FxSol', 'FxRojo', MATE['elevado'])[i % 3]; m.gema(V(-.024, -.052, 0), Z, .034, .018, BLANCO, mt, n=9, aplana=.75); m.tubo([V(.008, -.046, 0), V(.008, .066, 0)] + ([V(.044, .040, 0), V(.052, .010, 0)] if i % 2 else [V(.008, .070, 0)]), [.0080, .0080, .010, .003] if i % 2 else [.0080, .0080, .006], BLANCO, mt, n=5, jit=0)
    for i in range(3): F(f'FxZzz{i}'); k = .040 + .011*i; m.tubo([V(-k, k, 0), V(k, k, 0), V(-k, -k, 0), V(k, -k, 0)], [.0105]*4, BLANCO, MATE['debilitado'], n=5, arriba=Z, jit=0)
    for i in range(6): F(f'FxGota{i}'); m.loft([ovalo((0, y, 0), X, Z, r_, r_, n=7) for y, r_ in ((-.016, .003), (-.010, .008), (0, .0085), (.012, .004), (.020, .0006))], BLANCO, 'FxAgua', jit=0)
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l] + V(s*.026, -.072, .046); F('FxLagrima' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r_, r_*.8, n=9) for y, r_ in ((-.028, .005), (-.022, .017), (-.007, .021), (.013, .013), (.034, .0010))], [rgb('#5f6f8f'), BLANCO], 'FxAgua', jit=0); m.gema(c + V(-.006, -.004, .018), Z, .005, .003, BLANCO, 'Brillo', n=6)
        c = cara_(s*70, 14, .018); F('FxSudor' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r_, r_*.8, n=9) for y, r_ in ((-.030, .005), (-.023, .017), (-.007, .021), (.014, .012), (.035, .0010))], BLANCO, 'FxAgua', jit=0); m.gema(c + V(-.006*s, -.004, .018), Z, .005, .003, BLANCO, 'Brillo', n=6)
        c = cara_(s*52, -1, .004); n = uni(c - HC); F('FxRubor' + l, c, 'Cabeza'); t, w = marco(n); m.loft([np.array([c + n*h + t*math.cos(a)*.036*k + w*math.sin(a)*.022*k for a in (TAU*j/12 for j in range(12))]) for h, k in ((-.004, 1), (.004, .92), (.006, .05))], BLANCO, 'FxRosa', jit=0)

# ------------------------------------------------------------------------------ marcas y ondas
def _n(e): return NUM[e] if isinstance(e, str) else e
def _pulso(t, t0): return 1 + .05*math.exp(-6*(((t - t0)/C8) % 1.0))
def marca(e, t, t0, t1, p, r):
    """Aviso en el piso: la marquesina se enciende en t0, las luces corren cada vez más rápido y los puntos de adentro llegan al borde en t1, justo cuando pega."""
    if not t0 <= t < t1: return {}
    i = _n(e); k = FORMA['r'](min(1.0, (t - t0)/.16)); u = (t - t0)/(t1 - t0); q = V(p[0], .012, p[-1]); la = _pulso(t, t0); s = r*k*la; h = min(1.0, .5 + .5*r); o = {f'FxMarca{i}': dict(p=q, g=(0, LEE, 0), s=(s, h, s)), f'FxLleno{i}': dict(p=q + Y*.004, g=(0, LEE + 40*u, 0), s=(max(.01, r*u), .5 + .5*u, max(.01, r*u)))}
    g = int((t - t0)*(7 + 9*u)); fin = t1 - t < .12
    for j in range(3): b = 1.0 if fin or (g + j) % 3 == 0 else .002; o[f'FxFocos{i}_{j}'] = dict(p=q + Y*.002, g=(0, LEE, 0), s=(s, h*(1.4 if fin else 1), s) if b > .5 else .002)
    return o
def franja(e, t, t0, t1, a, b, ancho=.5):
    if not t0 <= t < t1: return {}
    a, b = V(a[0], .012, a[-1]), V(b[0], .012, b[-1]); d = b - a; L = float(np.linalg.norm(d)); u = sube(t, t0, t0 + .22); k = min(1.0, (t1 - t)/.08); return {'FxFranja_' + e: dict(p=a + d*u/2, g=(0, math.degrees(math.atan2(d[0], d[2])), 0), s=(ancho*k*_pulso(t, t0), 1, max(.02, L*u)))}
def cuna(e, t, t0, t1, p, largo, giro_=0.0): u = lim((t - t0)/.22)*_pulso(t, t0); return {} if not t0 <= t < t1 else {'FxCuna_' + e: dict(p=(p[0], .012, p[-1]), g=(0, giro_, 0), s=(largo*u, 1, largo*u))}
def onda(e, t, t0, x, z, r=.9, dur=.42): return aro(_n(e), t, t0, (x, .012, z), (.10, r), dur, que='FxOnda')
def sombra(i, t, t0, t1, p, r, crece=True): u = lim((t - t0)/max(1e-3, t1 - t0)); return {} if not t0 <= t < t1 else {f'FxSombra{i}': dict(p=(p[0], .006, p[-1]), s=(max(.02, r*((.25 + .75*u) if crece else 1)),)*2 + (max(.02, r*((.25 + .75*u) if crece else 1)),))}
def papel(t, t0, p, s=1.0, n=12, i0=0, dur=1.3, sube_=2.4, abre=1.0):
    """Papel picado: salta, se frena en el aire y baja bailando."""
    o = {}; u = t - t0
    if not 0 <= u < dur: return o
    for k in range(n):
        a = k*2.39996 + i0; r = (.35 + .65*((k*.618) % 1))*abre; v = V(math.cos(a)*r*1.5, sube_*(.55 + .45*((k*.37) % 1)), math.sin(a)*r*1.5)*s; f = (1 - math.exp(-3.2*u))/3.2; q = np.asarray(p, float) + v*f*1.35 - Y*(.62*u*u*s + .25*u) + V(.05*math.sin(u*7 + k), 0, .05*math.cos(u*6 + k)); q[1] = max(.02, q[1]); o[f'FxPapel{(i0 + k) % 24}'] = dict(p=q, g=(u*420*(1 + .3*(k % 3)) + 40*k, 50*k, u*300 + 30*k), s=1.35*s*min(1, u/.05)*min(1, (dur - u)/.18))
    return o
def estalla(i, t, t0, p, s=1.0, e=None, gy=-50, piso=True, an=None, picado=8):
    """El fuego artificial de un golpe: estrella de rayos, aro, papel picado y la onda del color del estado."""
    an = dict(empujado=3, elevado=2, aturdido=0, curada=0).get(e, i % 2) if an is None else an; p = np.asarray(p, float); o = {}; u = (t - t0 + 1e-6)/.24; es = f'FxEstV{_n(e)}' if e else f'FxGolpe{i % 6}'
    if 0 <= u < 1: o[es] = dict(p=p, g=(0, gy, 40*i + 16*u), s=s*2.3*(min(1, (u + .30)/.4)*(1 - u**3)))
    u = (t - t0 + 1e-6)/.28
    if 0 <= u < 1: q = 1 - (1 - u)**2.4; k = s*(.06 + .36*q); f = max(.02, (1 - u)**.8); o[f'FxAnillo{an}'] = dict(p=p, g=(0, gy, 0), s=(k, k, k*f))
    if picado: o.update(papel(t, t0, p, .75*s, picado, (i*8) % 24, 1.1, 2.0))
    if piso: o.update(onda(e or 'danio', t, t0, p[0], p[2], .95*s))
    return o
def golpe(i, t, t0, p, s=1.0, en=None, gy=-50, e=None):
    u = (t - t0 + 1e-6)/.20; o = {}; ex = dict(en=en, gira=False) if en else {}
    if 0 <= u < 1: o[f'FxEstV{_n(e)}' if e else f'FxGolpe{i % 6}'] = dict(p=p, g=(0, gy, 40*i + 24*u), s=s*1.7*(min(1, (u + .30)/.4)*(1 - u**2.8)), **ex)
    return o
def palabra_(n, t, t0, p, s=1.0, dura=.60, gy=-50, tiembla=.004): return dice(n, t, t0, t0 + dura, p, s, tiembla=tiembla*math.exp(-6*max(0, t - t0)), sube_=.10, gy=gy)

# ------------------------------------------------------------------------------ fuego
def llama_(i, t, p, s=1.0, en=None): k = max(.002, s); o = dict(p=p, g=(0, 40*i + 60*math.sin(t*5 + i), 6*math.sin(t*13 + i)), s=(1.5*k, 1.7*k*(.84 + .28*math.sin(t*17 + i*2.3)), 1.5*k)); en and o.update(en=en, gira=False); return {f'FxFuego{i}': o}
def fogata(t, t0, t1, p, i0=0, n=4, r=.22, s=1.0, quema=None):
    """Un pedazo de piso que arde: n llamas en ronda y la mancha negra."""
    o = {}; k = pulso(t, t0, t0 + .12, t1 - .4, t1)
    if quema is not None and t0 <= t < t1 + .4: o[f'FxQuema{quema}'] = dict(p=(p[0], .002, p[-1]), g=(0, 60*quema, 0), s=max(.002, s*FORMA['d'](lim((t - t0)/.12))*(1 - sube(t, t1 - .2, t1 + .4))))
    if k < .02: return o
    for j in range(n): a = TAU*j/n + i0; o.update(llama_(i0 + j, t, (p[0] + math.cos(a)*r, .02, p[-1] + math.sin(a)*r) if j else (p[0], .02, p[-1]), k*s*(1.25 if j == 0 else .85)))
    return o
def bocanada_(t, t0, t1, de, hacia, largo=3.0, abre=.46, n=18, vel=1.9):
    """El soplido de fuego: bolas que salen de la boca, crecen y se apagan. de, hacia: puntos o funciones."""
    o = {}
    if not t0 <= t < t1 + 1/vel: return o
    a = np.asarray(de(t) if callable(de) else de, float); d = uni(np.asarray(hacia(t) if callable(hacia) else hacia, float)); la = uni(np.cross(Y, d)); ar = uni(np.cross(d, la))
    for i in range(n):
        x = (t - t0)*vel + i/n; v = x % 1.0; na = t - v/vel
        if na < t0 or na > t1: continue
        h = i*2.4 + math.floor(x)*1.3; q = a + d*largo*(1 - (1 - v)**1.35) + (la*math.sin(h) + ar*math.cos(h))*abre*largo*.42*v**1.1*((i*.618) % 1) + Y*.18*v*v; k = (.30 + 3.1*v**.8)*(1 - v**7); j = (i*7) % 4; k *= (1.25 - .9*v if j == 0 else .7 + .5*v if j == 3 else 1.0); o[f'FxSoplo{i}'] = dict(p=(q[0], max(.05, q[1]), q[2]), g=(t*300 + 50*i, 70*i, t*200), s=max(.002, k))
    return o
def humo(t, t0, p, s=1.0, n=5, i0=0, dur=.9, alza=.5, r=.25, blanco=False):
    o = {}; u = (t - t0)/dur
    if not 0 <= u < 1: return o
    for k in range(n): a = k*2.4 + i0; q = np.asarray(p, float) + V(math.cos(a)*r*(1 - (1 - u)**2.2), alza*u + .04*(k % 2), math.sin(a)*r*(1 - (1 - u)**2.2)); o[f'FxHumo{(i0 + k) % 6 if not blanco else 6 + (i0 + k) % 4}'] = dict(p=(q[0], max(.05, q[1]), q[2]), g=(60*u, 40*k, 0), s=s*(.55 + 1.3*u)*(1 - u**3))
    return o
def chispas(t, t0, t1, p, n=8, s=1.0, d=(0, .8, 0), i0=0, vel=4.5):
    """Chispas que saltan de un punto mientras dura."""
    o = {}
    if not t0 <= t < t1 + 1/vel: return o
    q0 = np.asarray(p(t) if callable(p) else p, float)
    for i in range(n):
        x = (t - t0)*vel + i/n; v = x % 1.0
        if t - v/vel > t1 or t - v/vel < t0: continue
        h = i*2.4 + math.floor(x)*1.9; ve = uni(V(math.sin(h)*.9, .4 + .5*abs(math.cos(h)), math.cos(h)*.9) + V(*d)*.8); q = q0 + ve*.60*s*v - Y*.55*v*v*s; o[f'FxChispa{(i + i0) % 14}'] = dict(p=(q[0], max(.02, q[1]), q[2]), g=lleva(Z, ve - Y*v), s=s*1.6*(1 - v**2))
    return o
def rayas(t, t0, t1, p, d, n=6, largo=.8, ancho=.5): u = lim((t - t0)/(t1 - t0)); d = uni(V(*d)); la = uni(np.cross(Y, d)) if abs(d[1]) < .9 else X; ar = np.cross(d, la); return {} if not t0 <= t < t1 else {f'FxRaya{i}': dict(p=np.asarray(p, float) + la*math.sin(i*2.1)*ancho + ar*math.cos(i*2.1)*ancho*.7 + d*(((i*.37 + u*1.6) % 1) - .5)*largo, g=lleva(Z, d), s=(1.4, 1.4, .55*math.sin(math.pi*min(1, u + .02))))for i in range(n)}
def destello(t, t0, p, s=1.0, dur=.55): u = (t - t0)/dur; return {} if not 0 <= u < 1 else {'FxDestello': dict(p=p, g=(0, 60*u, 80*u), s=max(.002, s*(FORMA['D'](min(1, u/.18)) if u < .18 else (1 - (u - .18)/.82)**1.6)))}
def cebra(t, t0, t1, p, yaw=0.0):
    """El paso de cebra se pinta solo y brilla: el lugar seguro."""
    o = {}; k = FORMA['r'](lim((t - t0)/.35))*(1 - sube(t, t1 - .4, t1))
    if t < t0 or k < .01: return o
    q = V(p[0], 0, p[-1]); o['FxCebra'] = dict(p=q, g=(0, yaw, 0), s=(1, 1, k)); o['FxCebraLuz'] = dict(p=q, g=(0, yaw, 0), s=(k, 1, k))
    for i in range(3): v = ((t - t0)*.9 + i/3) % 1.0; o[f'FxSeguro{i}'] = dict(p=q + Y*.75*v, g=(0, yaw, 0), s=(k, k*(1 - v)*1.4 + .02, k))
    return o
def claps(t, t0, t1, p, r=1.1, n=8, vel=1.7):
    o = {}
    if not t0 <= t < t1 + .6: return o
    for i in range(n):
        x = (t - t0)*vel + i/n*1.7; v = (x % 1.0); na = t - v/vel
        if na < t0 or na > t1: continue
        a = i*2.39996 + math.floor(x)*1.1; o[f'FxClap{i}'] = dict(p=np.asarray(p, float) + V(math.cos(a)*r, .55*math.sin(a*1.7) + .20*v, math.sin(a)*r*.5), g=(0, -50, 10*math.sin(a)), s=1.15*min(1, v/.15)*(1 - v**4))
    return o

# ------------------------------------------------------------------------------ cómo se ve cada estado en quien lo recibe
def cegado(t, t0, t1, en='o:Cabeza', p=(0, 1.42, 0), gy=-50):
    o = {}; k = pulso(t, t0, t0 + .2, t1 - .25, t1)
    if k < .02: return o
    for i in range(3): o[f'FxDuda{i}'] = dict(p=np.asarray(p, float) + V((i - 1)*.17, .05*math.sin(t*4 + i*2) + (.06 if i == 1 else 0), 0), en=en, gira=False, g=(0, gy, 14*math.sin(t*3 + i*2)), s=k*(1.05 if i == 1 else .8))
    return o
def aturdido(t, t0, t1, en='o:Cabeza', p=(0, 1.36, 0), r=.22):
    o = {}; k = pulso(t, t0, t0 + .12, t1 - .18, t1)
    if k < .02: return o
    for i in range(5): a = TAU*(t*1.05 + i/5); o[f'FxGiro{i}'] = dict(p=np.asarray(p, float) + V(math.sin(a)*r, .022*math.sin(t*9 + i*2), math.cos(a)*r), en=en, gira=False, g=(0, -50, t*200 + 40*i), s=k*1.1)
    return o
def frenado(t, t0, t1, p=(0, 1.42, 0), en='o:Cabeza', gy=-90): k = pulso(t, t0, t0 + .2, t1 - .25, t1); return {} if k < .02 else {'FxCaracol': dict(p=np.asarray(p, float) + V(0, .012*abs(math.sin(t*4)), 0), en=en, gira=False, g=(0, gy + 12*math.sin(t*1.4), 0), s=(k*1.5, k*1.5*(1 + .10*math.sin(t*4)), k*1.5*(1 - .10*math.sin(t*4))))}
def debilitado(t, t0, t1, p=(0, 1.42, 0), en='o:Cabeza', gy=-50):
    o = {}; k = pulso(t, t0, t0 + .15, t1 - .25, t1)
    if k < .02: return o
    for i in range(3): v = (t*1.1 + i/3) % 1.0; o[f'FxBaja{i}'] = dict(p=np.asarray(p, float) + V((i - 1)*.15, .14 - .22*v, 0), en=en, gira=False, g=(0, gy, 0), s=k*1.05*math.sin(math.pi*v)**.6)
    return o
def quemado(t, t0, t1, en='o:Pecho', de=26):
    o = {}; k = pulso(t, t0, t0 + .12, t1 - .3, t1)
    if k < .02: return o
    for i, q in enumerate(((.17, .86, .06), (-.15, .74, .10), (.05, .62, -.14), (-.10, .92, -.10))): o.update(llama_(i + de, t, q, k*.62, en))
    return o
def elevado(t, t0, t1, C):
    o = {}; k = pulso(t, t0, t0 + .10, t1 - .15, t1)
    if k < .02: return o
    p = C[1].pos['Cadera']
    for j in range(3): v = (t*1.6 + j/3) % 1.0; o[f'FxSube{j}'] = dict(p=(p[0], max(.02, (p[1] - .42)*v), p[2]), s=(k*(1.15 - .35*v), k, k*(1.15 - .35*v)))
    return o
def marcado(t, t0, t1, p=(0, 1.52, 0), en='o:Cabeza', gy=-50): k = pulso(t, t0, t0 + .12, t1 - .2, t1); return {} if k < .02 else {'FxBlanco': dict(p=np.asarray(p, float), en=en, gira=False, g=(0, gy, 30*math.sin(t*1.6)), s=k*(1 + .10*math.sin(t*9)))}
def curada(t, t0, t1, p=(0, 1.75, .1), en='raiz', gy=-50, n=5, r=.42):
    o = {}; k = pulso(t, t0, t0 + .15, t1 - .25, t1)
    if k < .02: return o
    for i in range(n): v = (t*.9 + i/n) % 1.0; a = i*2.4; o[f'FxCura{i}'] = dict(p=np.asarray(p, float) + V(math.cos(a)*r, -.5 + .9*v, math.sin(a)*r*.6), en=en, gira=False, g=(0, gy, 0), s=k*1.15*math.sin(math.pi*v)**.6)
    return o
def melodia(t, t0, t1, p, n=(0, 6), r=.45, alto=.70, vel=.75):
    o = {}
    if not t0 < t < t1 + .6: return o
    for j, i in enumerate(range(*n)):
        a = (t - t0)*vel + j/(n[1] - n[0]); v = a % 1.0; na = t - v/vel
        if na < t0 or na > t1: continue
        h = i*2.4 + math.floor(a); o[f'FxNota{i}'] = dict(p=np.asarray(p, float) + V(math.sin(h)*r*(.4 + .6*v) + .06*math.sin(v*8 + i), alto*v, math.cos(h)*r*.4*v), g=(0, -30, 14*math.sin(t*5 + i)), s=1.05*min(1, v/.14)*(1 - v**4))
    return o
def zzz(t, T, p, gy=-30): return {f'FxZzz{i}': dict(p=np.asarray(p, float) + V(.10*math.sin(((t/T + i/3) % 1.0)*5 + i) + .16*((t/T + i/3) % 1.0), .50*((t/T + i/3) % 1.0), 0), g=(0, gy, 10*math.sin(t*2 + i)), s=1.1*math.sin(math.pi*((t/T + i/3) % 1.0))**.7 + .002) for i in range(3)}
def _hace(n): return None
