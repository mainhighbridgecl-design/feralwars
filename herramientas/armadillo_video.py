"""Videos del Armadillo caballero en la liza de la Fortaleza del Huargo: uno con sus ataques (el gato del juego los recibe) y otro con su personalidad.

Uso: python3 herramientas/armadillo_video.py mirar <ataques|vida> 6 salida.jpg [escenas] [t0,t1]    cuadros chicos de cada escena
     python3 herramientas/armadillo_video.py prueba <video> <escena> 0.5,1.2 salida.jpg
     python3 herramientas/armadillo_video.py rodar <video> [escenas] | junta <video> salida.mp4
"""
import math, os, subprocess, sys
import multiprocessing as mp
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'espectro_elementos')); RAIZ = os.path.dirname(AQUI)
from lamina_personaje import *
from prismas import V, uni
import piloto_video, blando          # piloto_video acelera el dibujo; blando lee el esqueleto
from caracol_rapido import fija          # y este lo acelera más: lo que no se mueve queda listo una sola vez
from actor import ks as claves, sube, pulso, campana, lim
from shinobi_video import Sim, C, E, pega, Fx, CRECE, ORO_
from vfx import emisor, luz, halo
import armadillo_ataques as K, armadillo_tabla as TB
from armadillo_liza import Liza, atardecer, ANCHOS, SOLO_SI, CENTRO, BRASAS
from piloto_campo import _tapa
GLB = os.environ.get('ARMADILLO', os.path.join(RAIZ, 'arte3d/pruebas/armadillo/Armadillo_caballero.glb')); OUT = os.environ.get('SALIDA', '/tmp/armadillo_video'); W, H, FPS, FOV, TAU = 1280, 720, 30, 30.0, 2*math.pi
LUZ_FONDO = dict(ganancia=1.10, emision=1.0); ALTO = .0135          # la tierra de la pista está un poquito más arriba que el cero
# ------------------------------------------------------------------------------ partículas: chispa clara = acero, dorado = honor, café rosado = tierra de la pista
TIERRA = [[0, [.50, .36, .30, 1]], [.8, [.42, .30, .25, 1]], [1, [.4, .28, .24, 0]]]; PAJA = [[0, [.92, .74, .36, 1]], [.8, [.80, .62, .30, 1]], [1, [.76, .58, .28, 0]]]
POLVO = lambda a=.42, c=(.68, .54, .47): [[0, [*c, 0]], [.10, [*c, a]], [.5, [*(min(1, x*1.10) for x in c), a*.6]], [1, [*(min(1, x*1.2) for x in c), 0]]]
ACERO = [[0, [3.2, 2.9, 2.2, 1]], [.35, [2.6, 1.9, .9, .95]], [.75, [1.6, .8, .25, .6]], [1, [.7, .3, .1, 0]]]; HONOR = [[0, [2.6, 2.0, .8, 0]], [.15, [2.4, 1.7, .55, .95]], [.7, [1.7, 1.0, .25, .6]], [1, [1.0, .5, .1, 0]]]
BLANCA = [[0, [1, 1, 1, 0]], [.25, [1.1, 1.1, 1.05, .5]], [1, [1, 1, 1, 0]]]; BABA = [[0, [1.0, .72, .78, .95]], [.8, [1.0, .78, .84, .85]], [1, [1, .8, .86, 0]]]; SAL = [[0, [1.25, 1.25, 1.3, 1]], [.8, [1.1, 1.1, 1.15, .95]], [1, [1, 1, 1, 0]]]; GOTA = [[0, [.72, .92, 1.0, .95]], [.8, [.66, .88, 1.0, .85]], [1, [.7, .9, 1, 0]]]; ACEITE = [[0, [.95, .66, .16, 1]], [.8, [.85, .55, .10, .95]], [1, [.8, .5, .1, 0]]]
LLAMA = [[0, [3.0, 2.0, .8, 0]], [.10, [3.0, 1.8, .6, .85]], [.35, [2.6, 1.0, .22, .75]], [.7, [1.4, .30, .06, .4]], [1, [.4, .08, .05, 0]]]; BRASA = [[0, [3.0, 1.6, .4, 1]], [.6, [2.2, .7, .1, .9]], [1, [1.0, .2, .05, 0]]]; PLUMA = [[0, [.24, .78, .74, 1]], [.8, [.20, .66, .64, 1]], [1, [.2, .6, .6, 0]]]
def un(nombre, t, p, tex, n, nodo='Mundo', **k): return emisor(nombre=nombre, nodo=nodo, pos=[float(x) for x in p], tex=tex, ventana=[t, t + .05], una_vez=True, cantidad=int(max(1, n)), **k)
def polvo(t, p, n=28, r=.25, v=(.8, 2.8), tam=(.22, .62), a=.38, sube_=.06): return un('polvo', t, (p[0], sube_, p[2]), 'humo', n, add=False, vida=.85, forma='anillo', anillo=[r, .05], vel_radial=list(v), vel=[.1, .5], abre=25, amort=2.8, tam=list(tam), curva=CRECE, rampa=POLVO(a), giro=[-1, 1], suave=.18)
def chispas(t, p, n=30, f=1.0, dir=(0, .3, 1), abre=70, rampa=ACERO, tam=(.045, .10), nodo='Mundo'): return un('chispas', t, p, 'chispa', n, nodo, vida=.45, radio=.05, vel=[1.4*f, 5.4*f], dir=list(dir), abre=abre, grav=[0, -7.0, 0], amort=2.0, alinear=True, estira=.10, est_max=6, tam=list(tam), rampa=rampa)
def fogon(t, p, tam=.8, col=(2.6, 2.2, 1.5), dura=.13, nodo='Mundo'): return [halo(nodo=nodo, pos=[float(x) for x in p], tex='destello', tam=tam*.8, color=[*[c*.8 for c in col], .5], pulso=0, ventana=[t, t + dura], curva_t=[[t, .5], [t + .025, 1], [t + dura, .02]]), halo(nodo=nodo, pos=[float(x) for x in p], tex='suave', tam=tam, color=[*[c*.3 for c in col], .28], pulso=0, ventana=[t, t + dura], curva_t=[[t, .6], [t + .025, 1], [t + dura, .02]])]
def luzon(t, p, col, e=2.0, al=2.4, dura=.3): return luz(nodo='Mundo', pos=[float(x) for x in p], color=list(col), energia=e, alcance=al, ventana=[t, t + dura], curva_t=[[t, 1], [t + dura, 0]])
def golpe(t, p, f=1.0, col=(1, .85, .55)): return [chispas(t, p, 24*f, .7 + .3*f), *fogon(t, p, .5 + .35*f), luzon(t, p, col, 1.0*f, 1.7)]
def clanc_(t, f=1.0): return [chispas(t, (0, .02, .22), 22*f, .7, (0, .5, 1), 60, nodo='Visera'), *fogon(t, (0, .02, .24), .55*f, (2.2, 2.1, 1.8), .12, 'Visera')]
def onda(t, p, r, col=(1, .8, .35), a=.8, dura=.5): return un('onda', t, (p[0], max(.03, p[1]), p[2]), 'onda', 1, plano=True, vida=dura, radio=0, vel=[0, 0], tam=[r*2, r*2], curva=[[0, .12], [.35, .72], [1, 1]], rampa=[[0, [*[c*1.6 for c in col], a]], [.5, [*[c*1.2 for c in col], a*.6]], [1, [*col, 0]]])
def tierrita(t, p, n=34, f=1.0, dir=(0, 1, 0), abre=70, tam=(.028, .075)): return un('tierrita', t, (p[0], max(.08, p[1]), p[2]), 'gotita', n, add=False, vida=.95, radio=.18*f, vel=[1.2*f, 4.0*f], dir=list(dir), abre=abre, grav=[0, -8.5, 0], amort=.5, alinear=True, estira=.05, est_max=2, tam=list(tam), rampa=TIERRA)
def porrazo(t, p, f=1.0): return [polvo(t, p, 44*f, .30*f, (1.4*f, 4.2*f), (.26, .80), .44), tierrita(t, (p[0], .08, p[2]), 34*f, f), onda(t, (p[0], .04, p[2]), 1.3*f, (.95, .78, .62), .55, .45)]
def paja(t, p, n=30, f=1.0, dir=(0, .6, -1)): return un('paja', t, p, 'trazo', n, add=False, vida=1.1, radio=.25, vel=[1.2*f, 4.2*f], dir=list(dir), abre=55, grav=[0, -5.0, 0], amort=1.2, turb=.3, alinear=True, estira=.05, est_max=2.5, tam=[.035, .075], rampa=PAJA)
def viento(a, b, p, dir, n=26, v=(3, 7), al=.45, radio=.35, tam=(.05, .11), vida=.34): return emisor(nombre='viento', nodo='Mundo', pos=[float(x) for x in p], tex='trazo', add=True, ventana=[a, b], cantidad=n, vida=vida, radio=radio, vel=list(v), dir=list(dir), abre=8, amort=1.0, alinear=True, estira=.16, est_max=9, tam=list(tam), rampa=[[0, [1, 1, 1, 0]], [.25, [1.1, 1.1, 1.0, al]], [1, [1, 1, 1, 0]]])
def motas(a, b, p, r, n=60, rampa=HONOR, sube_=(.25, .9), tam=(.030, .065), vida=1.2, forma='anillo', ancho=.25): return emisor(nombre='motas', nodo='Mundo', pos=[float(x) for x in p], tex='suave', ventana=[a, b], cantidad=n, vida=vida, vel=list(sube_), dir=[0, 1, 0], abre=14, turb=.15, tam=list(tam), curva=[[0, .3], [.3, 1], [1, .2]], rampa=rampa, **(dict(forma='anillo', anillo=[r, ancho]) if forma == 'anillo' else dict(forma='esfera', radio=r)))
def rastro(zf, a, b, paso=.055, n=5, xf=None, r=.16, v=(.4, 1.5), tam=(.20, .52), al=.34, atras=0.0):
    """Polvo que va quedando por donde pasa algo que rueda o galopa."""
    L = []; t = a
    while t < b: z = zf(t); d = math.copysign(1, zf(t + .02) - z) if abs(zf(t + .02) - z) > .004 else 0; L.append(polvo(t, ((xf(t) if xf else 0.0), 0, z - atras*d), n, r, v, tam, al)); t += paso
    return L
def base():
    """Lo que siempre lleva encima: nada. Su brillo es de él (y de Miga, que lo lustra)."""
    return Fx()
def efectos(c):
    f = base(); G = K.GOLPES.get(c, ()); R = lambda t, i=0: K.RIVAL[c](t)[i]; cab = lambda t, dy=.30: K.cabeza_de(R(t), (0, dy, .1))
    if c == 'Lanzazo': h = G[0]; f += golpe(h, (0, 1.06, 2.82), 1.2); f += viento(h - .12, h + .05, (0, 1.06, 1.2), (0, 0, 1), 60, (5, 10), .5, .16); f += polvo(h - .08, (0, 0, .5), 16, .14); f += polvo(h, (0, 0, 3.1), 10, .16)
    elif c == 'Escudazo': h = G[0]; f += golpe(h, (0, 1.0, 1.52), 1.9); f += un('anillo', h, (0, 1.0, 1.55), 'anillo', 1, vida=.32, radio=0, vel=[0, 0], tam=[1.9, 1.9], curva=[[0, .1], [1, 1]], rampa=[[0, [2.0, 1.8, 1.3, .8]], [1, [1, .7, .4, 0]]]); f += polvo(h - .10, (0, 0, .2), 30, .22, (1.0, 3.0)); f += polvo(h + .62, (0, 0, 4.4), 26, .3)
    elif c == 'Colazo': h = G[0]; f += golpe(h, (0, .95, 1.78), 1.7); f += viento(h - .20, h + .04, (.7, .8, 1.0), (-1, .1, .3), 70, (4, 9), .5, .30); f += polvo(h - .22, (0, 0, -.1), 26, .25); f += polvo(h, (0, 0, 2.0), 20, .2)
    elif c == 'Justa':
        h = G[0]; z = lambda t: float(claves(t, (1.52, 0), (h, 1.50, 'a'), (2.36, 2.86, 'l'), (2.52, 3.05, 'd'))); f += clanc_(1.02); f += [un('escarba', q, (0, .06, -.30), 'gotita', 12, add=False, vida=.6, radio=.08, vel=[1.0, 2.6], dir=[0, .7, -1], abre=26, grav=[0, -7, 0], alinear=True, estira=.05, est_max=2, tam=[.025, .055], rampa=TIERRA) for q in (1.12, 1.28, 1.44)]; f += [polvo(q, (0, 0, -.35), 7, .10, (.3, 1.2), (.14, .36), .30) for q in (1.12, 1.28, 1.44)]
        f += rastro(z, 1.54, 2.52, .05, 8, atras=.4); f += viento(1.60, 2.36, (0, 1.4, 1.0), (0, 0, -1), 70, (3, 7), .45, .7); f += golpe(h, (0, 1.15, 3.42), 2.2); f += [luzon(h, (0, 1.2, 3.4), (1, .9, .6), 2.4, 3.0)]; f += polvo(2.38, (0, 0, 3.4), 40, .3, (1.4, 4.0)); f += porrazo(h + .74, (0, 0, 5.7), .9)
    elif c == 'Rodada':
        a, b = G; f += emisor(nombre='patina', nodo='Mundo', pos=[0, .06, -.30], tex='humo', add=False, ventana=[.70, 1.30], cantidad=70, vida=.7, forma='caja', caja=[.28, .02, .12], vel=[.8, 2.4], dir=[0, .45, -1], abre=26, tam=[.16, .50], curva=CRECE, rampa=POLVO(.36), giro=[-1, 1], suave=.18); f += emisor(nombre='piedritas', nodo='Mundo', pos=[0, .08, -.35], tex='gotita', add=False, ventana=[.70, 1.30], cantidad=60, vida=.6, radio=.12, vel=[1.6, 4.0], dir=[0, .6, -1], abre=22, grav=[0, -8, 0], alinear=True, estira=.05, est_max=2, tam=[.022, .050], rampa=TIERRA)
        f += rastro(K._zr, 1.28, 3.10, .055, 7, atras=.35); f += golpe(a, (.05, .85, 2.55), 1.3); f += golpe(b, (0, .85, 3.10), 1.1); f += porrazo(2.12, (0, 0, 5.45), .7); f += [paja(2.12, (0, .65, 5.92), 60, 1.2), *golpe(2.12, (0, .70, 5.88), 1.0)]; f += polvo(3.32, (0, 0, .1), 26, .25)
    elif c == 'Topo':
        h = G[0]; f += porrazo(.86, (0, 0, .72), 1.0); f += [tierrita(.86 + .07*i, (0, .1, .62), 22, 1.0, (0, 1, -.35), 30) for i in range(4)]
        for k in range(7): x, z_ = K._huye_t(max(.95, 1.02 + .13*k - .10)); q = lim((k + 1)/4); f += polvo(1.02 + .13*k, (x*lim((k + 1)/3), 0, .95 + (z_ - .95)*q), 9, .14, (.3, 1.2), (.14, .38), .32); f += tierrita(1.02 + .13*k, (x*lim((k + 1)/3), .1, .95 + (z_ - .95)*q), 10, .55)
        f += emisor(nombre='tiembla', nodo='Mundo', pos=[0, .06, K._ZT], tex='gotita', add=False, ventana=[1.95, h], cantidad=46, vida=.45, forma='anillo', anillo=[.45, .3], vel=[.6, 1.7], dir=[0, 1, 0], abre=30, grav=[0, -8, 0], tam=[.020, .045], rampa=TIERRA)
        f += porrazo(h, (0, 0, K._ZT), 1.7); f += [tierrita(h, (0, .2, K._ZT), 90, 1.6, (0, 1, 0), 34, (.035, .10)), *golpe(h + .04, (0, 1.05, K._ZT), 1.6)]; f += viento(h - .02, h + .30, (0, 1.6, K._ZT), (0, 1, 0), 100, (6, 12), .5, .5); f += porrazo(h + 1.02, (0, 0, K._ZT + 1.3), .8); f += polvo(3.60, (0, 0, 0), 26, .25)
    elif c == 'Catapulta':
        h = G[0]; f += polvo(.98, (0, 0, .05), 18, .2); f += polvo(1.40, (0, 0, .05), 36, .22, (1.2, 3.4)); f += viento(1.38, 1.62, (0, 1.6, .5), (0, .8, .6), 80, (6, 11), .5, .35); f += viento(h - .26, h, (0, 2.2, 3.1), (0, -1, .35), 90, (7, 13), .55, .5, vida=.20); f += porrazo(h, (0, 0, K._ZC), 1.9); f += [luzon(h, (0, .6, K._ZC), (1, .85, .55), 2.4, 3.0), *fogon(h, (0, .45, K._ZC), 1.4), tierrita(h, (0, .2, K._ZC), 60, 1.6, (0, 1, 0), 62, (.035, .10))]; f += polvo(3.64, (0, 0, K._ZC), 16, .2); f += polvo(4.10, (0, 0, 0), 26, .25)
    elif c == 'Molinete':
        f += emisor(nombre='remolino', nodo='Mundo', pos=[0, 1.05, 0], tex='trazo', ventana=[1.30, 2.62], cantidad=230, vida=.30, forma='anillo', anillo=[2.15, .40], vel_tangente=[7.0, 12.0], vel=[0, .3], alinear=True, estira=.16, est_max=9, tam=[.05, .12], rampa=BLANCA); f += emisor(nombre='polvareda', nodo='Mundo', pos=[0, .05, 0], tex='humo', add=False, ventana=[1.30, 2.60], cantidad=110, vida=.8, forma='anillo', anillo=[1.3, .7], vel_radial=[.4, 1.6], vel_tangente=[2.4, 4.8], vel=[.1, .5], abre=30, tam=[.18, .52], curva=CRECE, rampa=POLVO(.30), giro=[-1, 1], suave=.18)
        for i, h in enumerate(G): f += golpe(h, (0, 1.05, 1.86), .8 + .3*i)
    elif c == 'Guantazo': h = G[0]; p = cab(h, .22); f += golpe(h, (0, 1.22, 3.42), .9); f += un('talco', h, (0, 1.24, 3.40), 'humo', 26, add=False, vida=.7, radio=.10, vel=[.5, 1.8], dir=[0, .2, -.3], abre=120, amort=2.4, tam=[.14, .36], curva=CRECE, rampa=POLVO(.45, (.95, .92, .88)), giro=[-1, 1], suave=.15); f += viento(1.18, h, (0, 1.3, 2.0), (0, 0, 1), 60, (5, 9), .45, .16)
    elif c == 'Titulos': h = G[0]; f += un('polvito', .62, (0, 1.2, .75), 'humo', 16, add=False, vida=.8, radio=.18, vel=[.2, .8], dir=[0, -1, .3], abre=80, amort=2.0, tam=[.10, .28], curva=CRECE, rampa=POLVO(.30, (.86, .80, .68)), suave=.15); f += motas(1.0, 2.6, (0, .5, .9), .5, 22, sube_=(.2, .7), tam=(.022, .045)); f += clanc_(3.62, .7)
    elif c == 'Lenguazo':
        a, h = G; q = cab(a, .05); f += un('baba', a, (0, 1.20, 3.70), 'gota', 34, add=False, vida=.7, radio=.10, vel=[1.0, 3.0], dir=[0, .5, -.3], abre=95, grav=[0, -7, 0], tam=[.024, .055], rampa=BABA); f += golpe(a, (0, 1.20, 3.72), .6)
        f += rastro(lambda t: float(claves(t, (1.34, 4.0), (h, 1.65, 'a'))), 1.40, h, .06, 7); f += un('baba2', h, (0, 1.10, 1.45), 'gota', 26, add=False, vida=.7, radio=.10, vel=[1.0, 2.8], dir=[0, .6, .3], abre=95, grav=[0, -7, 0], tam=[.022, .050], rampa=BABA); f += golpe(h, (0, 1.05, 1.45), 1.0); f += polvo(h, (0, 0, 1.7), 24, .2)
    elif c == 'Colonia':
        a, h = G; f += [q for p in ((-.72, 0, 1.12), (.74, 0, 1.02)) for q in (polvo(.45, p, 18, .14, (.5, 1.8), (.16, .42)), tierrita(.45, p, 22, .7))]; f += rastro(lambda t: float(claves(t, (.7, 1.3), (1.62, 4.1))), .75, 1.60, .08, 5, r=.35, tam=(.12, .30), al=.28); f += polvo(a, (0, 0, 4.1), 26, .3); f += rastro(K._zc_col, 1.84, 2.76, .06, 7, r=.42, tam=(.14, .36), al=.30); q = cab(h, .28); f += golpe(h, tuple(float(x) for x in q), .9); f += polvo(h + .42, (0, 0, 2.0), 22, .25); f += rastro(lambda t: float(claves(t, (2.98, 1.6), (3.6, 1.1))), 3.0, 3.6, .10, 4, r=.4, tam=(.10, .26), al=.22)
    elif c == 'Lluvia':
        f += [*fogon(.84, (.36, 2.95, .42), 1.4, (2.8, 2.2, 1.2), .3), un('honor', .84, (.36, 2.95, .42), 'suave', 70, vida=1.0, radio=.05, vel=[1.0, 3.2], abre=180, amort=2.0, tam=[.03, .075], curva=[[0, 1], [1, .2]], rampa=HONOR), luzon(.84, (.3, 2.8, .8), (1, .85, .5), 2.6, 3.4, .5)]; f += emisor(nombre='asta', nodo='Lanza', pos=[0, .9, 0], tex='suave', ventana=[.60, 2.50], cantidad=50, vida=.7, forma='caja', caja=[.05, .9, .05], vel=[.2, .7], dir=[0, 1, 0], abre=30, tam=[.025, .055], curva=[[0, .3], [.3, 1], [1, .2]], rampa=HONOR)
        for i, (h, (x, z)) in enumerate(zip(G, K._PL)): f += chispas(h, (x, .15, z), 34, 1.0, (0, 1, 0), 60, HONOR); f += [*fogon(h, (x, .4, z), 1.0, (2.6, 2.0, .9), .16), luzon(h, (x, .5, z), (1, .82, .4), 1.6, 2.2, .35)]; f += polvo(h, (x, 0, z), 18, .15, (.7, 2.2), (.18, .46)); f += tierrita(h, (x, .1, z), 16, .8); f += emisor(nombre='chorro', nodo='Mundo', pos=[x, 3.0, z], tex='suave', ventana=[h - .24, h], cantidad=70, vida=.35, forma='caja', caja=[.05, 2.4, .05], vel=[0, .2], tam=[.03, .07], curva=[[0, 1], [1, .1]], rampa=HONOR)
    elif c == 'Estandarte': h = G[0]; f += porrazo(h, (.12, 0, K._ZE), 1.2); f += [*fogon(h, (.12, .3, K._ZE), 1.6, (2.8, 2.2, 1.0), .25), luzon(h, (.12, .7, K._ZE), (1, .82, .4), 3.0, 3.6, .6)]; f += un('ronda', h, (.12, .10, K._ZE), 'suave', 120, vida=.8, forma='anillo', anillo=[.3, .1], vel_radial=[2.0, 3.0], vel=[.1, .6], amort=.6, tam=[.035, .085], curva=[[0, 1], [1, .2]], rampa=HONOR); f += motas(h + .15, 2.95, (.12, .05, K._ZE), K._RE*.92, 90, tam=(.030, .070)); f += motas(h + .15, 2.95, (.12, .05, K._ZE), 1.0, 40, ancho=.8, tam=(.022, .050))
    elif c == 'Muralla':
        h, h2 = G; f += [q for b in (.50, .80, 1.10) for q in (chispas(b, (-.12, 1.20, .92), 26, .8, (.2, .5, 1), 70), *fogon(b, (-.12, 1.20, .94), .8), luzon(b, (-.1, 1.2, 1.0), (1, .85, .5), 1.0, 1.8))]; f += un('ronda', h, (0, .45, 0), 'suave', 150, vida=.9, forma='anillo', anillo=[.9, .1], vel_radial=[2.6, 3.8], vel=[-.1, .5], amort=.3, tam=[.035, .085], curva=[[0, 1], [1, .2]], rampa=HONOR); f += [onda(h, (0, .04, 0), 3.4, (1.5, 1.1, .4), .7, .9)]; f += polvo(h, (0, 0, 0), 40, .9, (1.6, 3.6)); f += golpe(h2, (0, .95, 2.72), 1.6); f += polvo(h2 + .6, (0, 0, 4.9), 26, .3)
    elif c == 'Caballo':
        h, ca = G; HO = K._hoyos_cab(); f += [q for i, p in enumerate(HO) for q in (polvo(.50 + .06*i, p, 16, .14, (.5, 1.8), (.16, .42)), tierrita(.50 + .06*i, p, 20, .7))]; f += emisor(nombre='obra', nodo='Mundo', pos=[0, .06, 0], tex='humo', add=False, ventana=[.80, 2.2], cantidad=46, vida=.6, forma='anillo', anillo=[.9, .5], vel=[.1, .5], abre=40, tam=[.10, .28], curva=CRECE, rampa=POLVO(.26), suave=.15); f += clanc_(3.30); f += [polvo(3.02, (0, 0, -.7), 22, .2), polvo(3.34, (0, 0, .9), 40, .35, (1.4, 4.0)), tierrita(3.34, (0, .1, .9), 30, 1.0)]
        f += rastro(K._z_cab, 3.44, 5.2, .045, 9, r=.30, tam=(.24, .66), atras=.7); f += rastro(K._z_cab, 3.46, 5.0, .10, 5, r=.5, v=(.6, 2.0), tam=(.18, .5), atras=-.6); f += viento(3.6, 4.9, (0, 1.9, 3.4), (0, 0, -1), 110, (4, 9), .42, 1.2); f += golpe(h, (.15, 1.45, K._ZQ - .22), 2.8); f += [luzon(h, (0, 1.4, 4.3), (1, .88, .6), 3.6, 4.0, .4), un('anillo', h, (.15, 1.45, K._ZQ - .22), 'anillo', 1, vida=.36, radio=0, vel=[0, 0], tam=[2.8, 2.8], curva=[[0, .1], [1, 1]], rampa=[[0, [2.2, 1.9, 1.2, .8]], [1, [1, .7, .3, 0]]])]; f += porrazo(h + .95, (1.75, 0, K._ZQ + .55), .8)
        f += porrazo(ca, (0, 0, 7.35), 1.7); f += tierrita(ca, (0, .2, 7.35), 60, 1.4, (0, 1, .2), 60, (.035, .095)); f += emisor(nombre='patalea', nodo='Mundo', pos=[0, .06, 7.35], tex='humo', add=False, ventana=[ca + .3, 7.0], cantidad=30, vida=.6, forma='anillo', anillo=[.7, .4], vel=[.1, .4], abre=40, tam=[.10, .26], curva=CRECE, rampa=POLVO(.24), suave=.15); f += rastro(K._z_cab, 7.56, 8.28, .05, 7, r=.4, tam=(.14, .36), al=.28)
    elif c == 'Montura':
        h, re = G; f += emisor(nombre='patina', nodo='Mundo', pos=[0, .06, -.30], tex='humo', add=False, ventana=[1.14, 1.66], cantidad=70, vida=.7, forma='caja', caja=[.28, .02, .12], vel=[.8, 2.4], dir=[0, .45, -1], abre=26, tam=[.16, .50], curva=CRECE, rampa=POLVO(.36), giro=[-1, 1], suave=.18); f += rastro(K._zmo, 1.66, 4.02, .055, 7, K._xmo, atras=.35); f += golpe(h, (0, 1.35, K._ZM - .20), 1.9); f += [luzon(h, (0, 1.3, 3.3), (1, .9, .6), 2.2, 3.0)]; f += porrazo(re, (0, 0, 5.45), .8); f += [paja(re, (0, .65, 5.92), 70, 1.3), *golpe(re, (0, .70, 5.88), 1.1)]; f += porrazo(h + .66, (1.35, 0, K._ZM + 1.62), .8); f += polvo(4.14, (0, 0, 0), 26, .25)
    # ---- personalidad
    elif c == 'Idle_loop': f += un('soplido', 3.18, (0, .02, .34), 'trazo', 14, 'Nariz', vida=.30, radio=.03, vel=[.8, 2.0], dir=[0, 1, -.25], abre=16, alinear=True, estira=.12, est_max=4, tam=[.025, .05], rampa=BLANCA)
    elif c == 'Correr_loop': f += emisor(nombre='galope', nodo='Mundo', pos=[0, .05, -.45], tex='humo', add=False, cantidad=46, vida=.8, forma='caja', caja=[.26, .02, .25], vel=[2.0, 3.0], dir=[0, .16, -1], abre=14, amort=.4, tam=[.16, .48], curva=CRECE, rampa=POLVO(.32), giro=[-1, 1], suave=.18)
    elif c == 'Te_vio': f += clanc_(1.04, 1.2); f += [polvo(q, (0, 0, 0), 6, .2, (.2, .8), (.10, .24), .26) for q in (1.30, 1.50, 2.24, 2.68)]
    elif c == 'Reverencia': f += clanc_(1.22, 1.2); f += un('achis', 2.04, (-.90, .52, .92), 'gotita', 30, add=False, vida=.5, radio=.03, vel=[1.4, 3.4], dir=[.2, .05, 1], abre=24, grav=[0, -4, 0], tam=[.014, .030], rampa=GOTA); f += un('puf', 2.04, (-.90, .52, .94), 'humo', 12, add=False, vida=.6, radio=.04, vel=[.6, 1.8], dir=[.2, .1, 1], abre=26, amort=2.0, tam=[.08, .22], curva=CRECE, rampa=POLVO(.34, (.95, .95, .98)), suave=.12); f += [un('plumita', 2.06, (0, .32, .02), 'trazo', 7, 'Penacho0', add=False, vida=1.6, radio=.05, vel=[.3, 1.0], dir=[0, 1, .2], abre=70, grav=[0, -.9, 0], amort=1.2, turb=.5, alinear=True, estira=.04, est_max=2, tam=[.030, .055], rampa=PLUMA)]
    elif c == 'La_lengua': f += [un('babita', q, (0, -.02, .30), 'gota', 3, 'Mandibula', add=False, vida=.7, radio=.04, vel=[0, .3], dir=[0, -1, .2], abre=30, grav=[0, -5, 0], tam=[.020, .036], rampa=BABA) for q in (1.7, 2.0, 2.3, 2.6, 2.85)]; f += un('chas', 4.40, (0, .02, .30), 'gota', 14, 'Mandibula', add=False, vida=.5, radio=.04, vel=[.6, 1.6], dir=[0, .5, 1], abre=60, grav=[0, -6, 0], tam=[.016, .030], rampa=BABA)
    elif c == 'Pule': f += [un('lustre', q, (0, 0, .10), 'suave', 9, 'Escudo', vida=.45, radio=.20, vel=[.05, .3], abre=180, tam=[.025, .055], curva=[[0, .2], [.4, 1], [1, .1]], rampa=HONOR) for q in (.8, 1.3, 1.9, 2.5, 3.3)]
    elif c == 'Aceite': f += chispas(.64, (0, 0, .05), 8, .4, (0, .4, .4), 90, nodo='AntebrazoD', tam=(.025, .055)); f += un('gotas', 2.62, (0, .02, 0), 'gota', 14, 'AntebrazoD', add=False, vida=.5, radio=.04, vel=[.4, 1.3], dir=[0, 1, .2], abre=80, grav=[0, -6, 0], tam=[.014, .030], rampa=ACEITE); f += emisor(nombre='molino', nodo='Mundo', pos=[.60, 1.24, .15], tex='trazo', ventana=[2.80, 3.50], cantidad=70, vida=.22, forma='esfera', radio=.55, vel=[.4, 1.4], abre=180, alinear=True, estira=.14, est_max=5, tam=[.030, .060], rampa=BLANCA)
    elif c == 'Susto': f += polvo(1.86, (0, 0, 0), 34, .22, (1.2, 3.6)); f += viento(1.86, 2.10, (0, 1.2, 0), (0, 1, 0), 60, (4, 9), .5, .3); f += porrazo(2.52, (0, 0, 0), 1.0); f += chispas(2.52, (0, .1, .2), 20, .7, (0, .6, .3), 90); f += polvo(2.86, (0, 0, 0), 20, .25)
    elif c == 'Nombra_a_Miga': f += [un('honor', q, (0, .50, 1.62), 'suave', n, vida=1.1, radio=.10, vel=[.3, 1.2], dir=[0, 1, 0], abre=70, amort=1.2, tam=[.022, .050], curva=[[0, 1], [1, .2]], rampa=HONOR) for q, n in ((1.62, 24), (2.46, 40), (3.12, 46))]; f += polvo(2.48, (0, 0, 1.62), 12, .15, (.3, 1.2), (.12, .30)); f += motas(3.1, 4.6, (0, .05, 1.62), .45, 26, tam=(.020, .042), sube_=(.15, .5))
    elif c == 'Ensalada': f += emisor(nombre='migas', nodo='Mandibula', pos=[0, -.03, .28], tex='gotita', add=False, ventana=[1.42, 2.44], cantidad=26, vida=.6, radio=.04, vel=[.3, .9], dir=[0, .2, .6], abre=60, grav=[0, -5, 0], tam=[.012, .026], rampa=[[0, [.42, .72, .24, 1]], [.8, [.34, .60, .20, 1]], [1, [.3, .5, .2, 0]]], siempre=False); f += [emisor(nombre='sal', nodo='Mundo', pos=list(p), tex='suave', add=False, ventana=[a, b], cantidad=190, vida=.44, radio=.028, vel=list(v), dir=list(d), abre=15, grav=[0, -5.5, 0], tam=[.018, .034], rampa=SAL) for a, b, p, d, v in ((3.10, 3.60, (-.23, .88, .77), (.35, -.1, .6), (.40, .70)), (3.94, 4.40, (-.10, .94, .80), (-.05, .1, .7), (.62, .92)))]
    elif c == 'Victoria': f += clanc_(3.18, 1.2); f += un('papelitos', .60, (0, 2.6, .1), 'suave', 90, vida=1.8, radio=.6, vel=[.3, 1.4], abre=180, grav=[0, -1.2, 0], turb=.5, tam=[.022, .050], rampa=HONOR); f += [polvo(2.32, (0, 0, .1), 26, .22, (.9, 2.8)), polvo(4.24, (0, 0, .2), 22, .22)]
    elif c == 'Golpe_fuerte': f += golpe(.03, (0, 1.10, .50), 1.3); f += porrazo(.46, (0, 0, -.12), .9); f += chispas(.46, (0, .1, -.3), 18, .7, (0, .5, -.6), 80); f += polvo(2.04, (0, 0, 0), 20, .2)
    elif c == 'Golpe': f += golpe(.03, (0, 1.10, .48), .9)
    elif c == 'Muerte': f += golpe(.03, (0, 1.10, .48), 1.3); f += porrazo(2.24, (0, 0, -.15), 1.1); f += chispas(2.24, (0, .1, -.4), 22, .7, (0, .5, -.6), 85); f += [polvo(q, (1.05, 0, .46), 8, .08, (.3, 1.0), (.10, .26)) for q in (2.54, 2.74)]; f += clanc_(6.42, .5); f += rastro(lambda t: -.16 - 1.05*max(0, t - 8.46), 8.5, 10.5, .14, 3, r=.12, tam=(.08, .22), al=.22); f += emisor(nombre='paz', nodo='Mundo', pos=[0, .7, -.2], tex='suave', ventana=[6.6, 12], cantidad=30, vida=2.6, forma='esfera', radio=1.0, vel=[.05, .16], dir=[0, 1, 0], abre=40, turb=.2, tam=[.022, .048], curva=[[0, .2], [.4, 1], [1, .2]], rampa=HONOR)
    return f.dic()

def ambiente(gira=False):
    """Polvillo dorado del atardecer, bruma baja y el fuego de los braseros."""
    f = Fx(); f += emisor(nombre='polvillo', nodo='Mundo', pos=[0, 1.2, 1.8], tex='suave', cantidad=70, vida=5.0, forma='caja', caja=[4.6, 1.2, 6.0], vel=[.05, .20], dir=[1, .1, .3], abre=60, turb=.35, tam=[.012, .028], curva=[[0, .3], [.3, 1], [.7, .6], [1, .2]], rampa=[[0, [1.5, 1.0, .5, 0]], [.25, [1.7, 1.15, .6, .70]], [.7, [1.5, .9, .5, .55]], [1, [1.2, .7, .4, 0]]])
    f += emisor(nombre='bruma', nodo='Mundo', pos=[0, .20, 1.8], tex='humo', add=False, cantidad=30, vida=9.0, forma='anillo', anillo=[8.6, 1.6], vel=[.03, .10], vel_tangente=[.05, .16], abre=60, tam=[1.8, 3.2], curva=[[0, .7], [1, 1.2]], rampa=[[0, [.86, .66, .70, 0]], [.3, [.86, .68, .72, .13]], [.7, [.86, .68, .72, .11]], [1, [.88, .70, .74, 0]]], giro=[-.1, .1], suave=.6)
    for i, (x, z) in enumerate(BRASAS):
        p = [-x, 1.12, 2*CENTRO[1] - z] if gira else [x, 1.12, z]
        f += emisor(nombre=f'fuego{i}', nodo='Mundo', pos=p, tex='llama', cantidad=16, vida=.60, radio=.11, vel=[.5, 1.1], dir=[0, 1, 0], abre=12, tam=[.20, .38], curva=[[0, .6], [.25, 1], [1, .12]], rampa=LLAMA, giro=[-1.5, 1.5]); f += emisor(nombre=f'brasas{i}', nodo='Mundo', pos=p, tex='suave', cantidad=7, vida=1.5, radio=.12, vel=[.5, 1.1], dir=[0, 1, 0], abre=20, turb=.5, tam=[.012, .026], rampa=BRASA); f += halo(nodo='Mundo', pos=[p[0], 1.30, p[2]], tex='suave', tam=1.5, color=[.95, .40, .10, .26], pulso=.12)
    return f.dic()

# ------------------------------------------------------------------------------ guion
E_ = lambda texto, clip, dur, *tomas, **k: dict(texto=texto, clip=clip, dur=dur, tomas=[list(q) for q in tomas], **k)
def _est(c, *q):
    """Pastillas de estado: (cuál, segundo en que aparece, hasta)."""
    return [(TB.texto_estado(TB.DE[c]['estados'][i]), TB.color(TB.DE[c]['estados'][i]), a, b) for i, a, b in q]
def guiones():
    G = K.GOLPES; h = lambda c, i=0: G[c][i]; D = dict((n, d) for n, d, _ in K.CLIPS); d = lambda c: D[c] - .02
    A = [
        E_('En esta esquina, sin caballo: ¡Don Rodela!', 'Idle_loop', 3.6, [C(0, 32, 5, 7.2, .0, 1.12, .1), C(3.6, -24, 4, 5.9, -.05, 1.10, .10)], titulo=True),
        E_('¡Alto ahí! ¿Quién va?', 'Te_vio', 3.58, [C(0, -28, 3, 5.9, .05, 1.14, .10), C(.90, -30, 3, 5.6, .10, 1.18, .15), C(1.30, -34, 4, 6.0, 0, 1.12, .05), C(2.0, -34, 5, 5.7, -.10, 1.06, .05), C(3.58, -36, 4, 5.9, .10, 1.06, .15)], tiembla=[(1.04, .014)]),
        E_('Lanzazo', 'Lanzazo', d('Lanzazo') + .30, [C(0, -66, 6, 7.4, 0, 1.12, 1.45), C(h('Lanzazo'), -72, 5, 6.9, 0, 1.08, 1.70), C(2.18, -68, 6, 7.5, 0, 1.10, 1.55)], tiembla=[(h('Lanzazo'), .018)], lento=[(h('Lanzazo'), .10)]),
        E_('Escudazo', 'Escudazo', d('Escudazo') + .30, [C(0, -62, 6, 6.6, 0, 1.12, .95), C(.95, -68, 5, 6.1, 0, 1.08, 1.05), C(1.55, -72, 6, 7.9, 0, 1.05, 2.0), C(2.68, -70, 6, 7.6, 0, 1.08, 1.8)], tiembla=[(h('Escudazo'), .032)], lento=[(h('Escudazo'), .14)], est=_est('Escudazo', (0, h('Escudazo'), 9))),
        E_('Colazo de maza («es puro adorno»)', 'Colazo', d('Colazo') + .25, [C(0, -60, 6, 6.6, 0, 1.12, .80), C(h('Colazo'), -70, 6, 6.2, 0, 1.02, 1.05), C(2.83, -66, 6, 6.8, 0, 1.08, 1.10)], tiembla=[(h('Colazo'), .034)], lento=[(h('Colazo'), .14)], est=_est('Colazo', (0, h('Colazo') + .1, 9))),
        E_('Justa de verdad: las patas las pone Miga', 'Justa', d('Justa') + .15, [C(0, -54, 5, 7.6, 0, 1.18, 1.35), C(1.02, -56, 5, 7.2, 0, 1.20, 1.35), C(1.50, -62, 6, 8.2, 0, 1.18, 1.8), C(h('Justa'), -72, 6, 8.4, 0, 1.18, 2.8, 'a'), C(2.60, -74, 6, 9.0, 0, 1.12, 3.8), C(3.10, -70, 6, 9.2, 0, 1.10, 3.6), C(4.33, -66, 6, 9.6, 0, 1.12, 2.9)], tiembla=[(1.02, .012), (h('Justa'), .046)], lento=[(h('Justa'), .16)], est=_est('Justa', (0, h('Justa'), 9))),
        E_('Rodada: ojo, que rebota y vuelve', 'Rodada', d('Rodada') + .15, [C(0, -56, 7, 7.0, 0, 1.05, 1.0), C(.70, -58, 7, 7.2, 0, .95, 1.3), C(1.30, -64, 8, 9.0, 0, .98, 2.6), C(2.12, -70, 8, 9.4, 0, .98, 3.4), C(3.15, -64, 8, 8.8, 0, 1.0, 2.2), C(4.73, -52, 6, 6.8, 0, 1.12, .9)], tiembla=[(h('Rodada'), .024), (2.12, .030), (h('Rodada', 1), .020)], extra=('tope',), est=_est('Rodada', (0, h('Rodada'), 9))),
        E_('Desde abajo: un armadillo cava', 'Topo', d('Topo') + .15, [C(0, -58, 7, 6.6, 0, 1.12, .70), C(.86, -62, 10, 7.8, 0, 1.0, 1.6), C(1.85, -68, 13, 7.4, 0, .85, 2.2), C(h('Topo'), -70, 8, 8.6, 0, 1.45, 2.3, 'a'), C(3.0, -68, 8, 8.8, 0, 1.40, 2.2), C(4.33, -60, 7, 7.8, 0, 1.12, 1.5)], tiembla=[(.86, .024), (1.95, .010), (2.15, .012), (h('Topo'), .060)], lento=[(h('Topo') + .04, .16)], est=_est('Topo', (0, h('Topo') + .05, 9))),
        E_('Catapulta Miga: carga 50 veces su peso', 'Catapulta', d('Catapulta') + .15, [C(0, -54, 6, 7.4, 0, 1.15, 1.25), C(.98, -56, 5, 7.6, 0, 1.35, 1.35), C(1.40, -60, 6, 9.0, 0, 1.70, 1.7), C(1.90, -64, 7, 10.2, 0, 1.80, 2.0), C(h('Catapulta'), -70, 9, 8.8, 0, 1.12, 2.8, 'a'), C(3.40, -72, 9, 8.6, 0, .95, 3.1), C(4.63, -66, 7, 8.8, 0, 1.10, 2.5)], tiembla=[(1.40, .012), (h('Catapulta'), .064), (h('Catapulta') + .16, .020)], lento=[(h('Catapulta'), .14)], est=_est('Catapulta', (0, h('Catapulta'), 9))),
        E_('Molinete (el pendón lo marea a él)', 'Molinete', d('Molinete') + .15, [C(0, -52, 7, 7.0, 0, 1.15, .60), C(1.25, -56, 10, 8.0, 0, 1.08, .80), C(2.55, -64, 9, 8.2, 0, 1.08, 1.3), C(3.98, -52, 7, 6.8, 0, 1.18, .70)], tiembla=[(h('Molinete'), .014), (h('Molinete', 1), .018), (h('Molinete', 2), .030)], lento=[(h('Molinete', 2), .10)], est=_est('Molinete', (0, h('Molinete', 2), 9))),
        E_('El guantazo: ahora todo te duele más', 'Guantazo', d('Guantazo') - .05, [C(0, -40, 4, 5.8, .05, 1.14, .30), C(1.00, -48, 4, 6.2, 0, 1.16, .80), C(h('Guantazo'), -66, 5, 7.4, 0, 1.15, 1.95, 'a'), C(1.76, -68, 5, 7.4, 0, 1.12, 2.0)], [C(1.761, -122, 4, 4.8, 0, 1.12, 3.4), C(2.93, -130, 4, 4.5, 0, 1.14, 3.4)], tiembla=[(h('Guantazo'), .016)], lento=[(h('Guantazo'), .12)], est=_est('Guantazo', (0, h('Guantazo') + .15, 9))),
        E_('Todos sus títulos. Todos.', 'Titulos', d('Titulos'), [C(0, -42, 4, 5.8, .05, 1.12, .40), C(.90, -50, 4, 5.8, 0, 1.12, .70), C(h('Titulos'), -62, 6, 7.2, 0, 1.10, 1.6), C(2.80, -64, 6, 7.0, 0, 1.06, 1.7)], [C(2.801, -44, 4, 6.0, -.20, 1.24, .15), C(4.88, -41, 4, 5.9, -.20, 1.24, .15)], tiembla=[(3.62, .008)], est=_est('Titulos', (0, h('Titulos'), 9))),
        E_('Lenguazo (y mil disculpas)', 'Lenguazo', d('Lenguazo') + .15, [C(0, -48, 5, 5.8, 0, 1.18, .60), C(.92, -56, 5, 6.4, 0, 1.12, 1.4), C(h('Lenguazo'), -68, 6, 7.8, 0, 1.08, 2.2, 'a'), C(h('Lenguazo', 1), -70, 5, 7.2, 0, 1.32, 1.3, 'a'), C(3.53, -58, 5, 6.4, 0, 1.18, .95)], tiembla=[(h('Lenguazo'), .010), (h('Lenguazo', 1), .018)], est=_est('Lenguazo', (0, 1.42, 9), (1, h('Lenguazo', 1), 9))),
        E_('La colonia te lleva en andas', 'Colonia', d('Colonia') + .15, [C(0, -48, 8, 6.4, -.1, 1.0, .60), C(.62, -54, 12, 7.4, 0, .82, 1.6), C(h('Colonia'), -62, 11, 8.4, 0, .82, 2.5), C(2.70, -68, 9, 6.8, 0, .92, 1.4), C(4.23, -56, 8, 6.8, 0, 1.02, 1.0)], tiembla=[(h('Colonia', 1), .012)], est=_est('Colonia', (0, h('Colonia') + .2, 9))),
        E_('Lluvia de lanzas de honor', 'Lluvia', d('Lluvia') + .15, [C(0, -56, 5, 7.2, 0, 1.35, 1.0), C(.84, -58, 4, 8.8, 0, 1.80, 1.4), C(1.40, -64, 8, 8.8, 0, 1.40, 2.1), C(2.45, -68, 9, 8.2, 0, 1.18, 2.3), C(3.83, -62, 7, 7.8, 0, 1.12, 1.7)], tiembla=[(q, .012) for q in G['Lluvia'][:3]] + [(h('Lluvia', 3), .026), (h('Lluvia', 4), .012)], lento=[(h('Lluvia', 3), .10)]),
        E_('Campo de honor: adentro nadie corre', 'Estandarte', d('Estandarte') + .15, [C(0, -50, 6, 7.0, 0, 1.30, .60), C(.86, -54, 5, 8.0, 0, 1.55, .9), C(h('Estandarte'), -58, 11, 8.0, 0, 1.18, 1.3, 'a'), C(2.60, -64, 11, 8.2, 0, 1.24, 1.4), C(3.73, -60, 8, 7.6, 0, 1.16, 1.4)], tiembla=[(h('Estandarte'), .034)], lento=[(h('Estandarte'), .10)], est=_est('Estandarte', (0, h('Estandarte') + .1, 3.2))),
        E_('Muralla de escudos: busca el hueco', 'Muralla', d('Muralla') + .15, [C(0, -44, 6, 5.6, 0, 1.12, .40), C(1.10, -48, 8, 6.2, 0, 1.08, .60), C(h('Muralla'), -54, 12, 8.2, 0, .92, .9, 'a'), C(h('Muralla', 1), -62, 12, 9.0, 0, .95, 1.5), C(3.43, -58, 8, 8.0, 0, 1.05, 1.3)], tiembla=[(.50, .008), (.80, .008), (1.10, .010), (h('Muralla'), .014), (h('Muralla', 1), .026)], lento=[(h('Muralla', 1), .10)], est=_est('Muralla', (0, h('Muralla', 1), 9))),
        E_('Definitivo: ¡el caballo de la colonia!', 'Caballo', d('Caballo') + .05, [C(0, -40, 6, 7.0, 0, 1.25, .20), C(.80, -42, 8, 8.4, 0, 1.30, .25), C(2.30, -46, 7, 9.2, 0, 1.85, .40), C(2.90, -48, 4, 8.8, 0, 2.20, .55), C(3.36, -54, 5, 10.0, 0, 1.90, 1.6), C(h('Caballo'), -64, 7, 12.4, 0, 1.75, 3.8, 'a'), C(4.90, -68, 8, 12.4, 0, 1.55, 5.4), C(5.36, -70, 8, 11.6, 0, 1.30, 6.2), C(5.85, -70, 9, 10.6, 0, 1.10, 6.4)], [C(5.851, -46, 9, 6.6, -.05, .80, 7.15), C(7.40, -42, 8, 6.0, -.05, .80, 7.15)], [C(7.401, -62, 10, 10.6, 0, 1.0, 4.4), C(8.25, -60, 9, 9.4, 0, 1.05, 2.4), C(8.63, -56, 8, 8.6, 0, 1.10, 1.7)], tiembla=[(3.34, .014), (h('Caballo'), .090), (h('Caballo') + .18, .034), (h('Caballo', 1), .046)], lento=[(h('Caballo'), .20)], est=_est('Caballo', (0, h('Caballo') + .05, 5.7))),
        E_('Con poca vida... ¡ahora la jinete es Miga!', 'Montura', d('Montura'), [C(0, -40, 5, 5.8, -.1, 1.05, .30), C(.92, -46, 6, 6.2, -.1, 1.0, .40), C(1.62, -54, 7, 8.0, 0, 1.05, 1.5), C(h('Montura'), -64, 8, 9.4, 0, 1.12, 3.0, 'a'), C(h('Montura', 1), -70, 8, 9.6, 0, 1.12, 3.7), C(4.10, -58, 7, 8.0, 0, 1.10, 1.6)], [C(4.101, -34, 4, 6.2, .05, 1.10, .20), C(5.88, -26, 4, 5.9, .05, 1.10, .15)], tiembla=[(h('Montura'), .048), (h('Montura', 1), .034)], lento=[(h('Montura'), .16)], extra=('tope',), est=_est('Montura', (0, h('Montura'), 4.0))),
    ]
    from armadillo_clips import CLIPS as CV
    DV = dict((n, d_) for n, d_, _ in CV); v = lambda c: DV[c] - .02
    B = [
        E_('Don Rodela nació con la armadura puesta. Miga le cree todo', 'Idle_loop', 6.0, [C(0, 30, 5, 7.2, 0, 1.08, .10), C(1.4, 6, 4, 5.8, .0, 1.25, .10), C(2.4, -16, 3, 3.9, .04, 1.58, .10), C(3.7, -20, 3, 3.8, .04, 1.60, .10), C(4.7, -24, 4, 6.2, -.05, 1.06, .10), C(6.0, -26, 4, 6.4, -.05, 1.06, .10)], titulo=True),
        E_('Marcha como en un desfile. Nadie más desfila', 'Caminar_loop', 4.8, [C(0, -84, 5, 7.2, 0, 1.04, .15), C(4.8, -44, 5, 6.8, -.05, 1.02, .20)], vel=.68, z0=-1.4),
        E_('Un caballero no corre: cabalga', 'Correr_loop', 2.8, [C(0, -88, 5, 7.6, 0, 1.22, 0), C(2.8, -60, 5, 6.8, 0, 1.22, 0)], vel=3.0, z0=-4.2),
        E_('Una reverencia de libro. ¡CLANC!', 'Reverencia', v('Reverencia'), [C(0, -24, 4, 6.2, -.05, 1.04, .10), C(1.10, -30, 5, 5.2, -.12, .92, .35), C(1.90, -34, 6, 4.4, -.35, .72, .50), C(2.50, -32, 5, 4.7, -.28, .78, .42), C(3.3, -28, 4, 5.8, -.10, 1.0, .20), C(4.18, -24, 4, 6.0, -.05, 1.04, .10)], tiembla=[(1.22, .012)]),
        E_('Juró no comérsela. Su lengua no juró nada', 'La_lengua', v('La_lengua'), [C(0, -42, 5, 6.2, 0, 1.02, .40), C(1.50, -50, 5, 5.2, 0, .90, .62), C(2.90, -52, 5, 4.8, 0, .84, .74), C(3.40, -42, 4, 5.0, 0, .94, .52), C(4.50, -32, 4, 5.2, -.05, 1.0, .30), C(5.38, -26, 4, 6.1, -.05, 1.03, .10)]),
        E_('El escudo es para defenderse... y de espejo', 'Pule', v('Pule'), [C(0, -28, 4, 6.1, -.05, 1.03, .10), C(.90, -34, 5, 5.2, -.05, .92, .35), C(2.70, -34, 5, 5.0, -.05, .92, .35), C(3.15, -32, 5, 4.7, -.05, .96, .35), C(3.80, -30, 5, 4.8, -.05, .96, .30), C(4.78, -26, 4, 6.0, -.05, 1.03, .10)]),
        E_('Una gotita de aceite y como nuevo', 'Aceite', v('Aceite'), [C(0, -16, 4, 6.1, .0, 1.03, .10), C(.80, -2, 4, 5.6, .15, 1.0, .15), C(1.60, 4, 5, 5.6, .20, .92, .25), C(2.10, 10, 5, 5.2, .30, .92, .35), C(2.80, 6, 4, 5.6, .20, 1.0, .25), C(3.50, -4, 4, 5.9, .10, .98, .25), C(4.58, -16, 4, 6.0, 0, 1.03, .10)]),
        E_('Los armadillos de verdad también saltan del susto', 'Susto', v('Susto'), [C(0, -26, 4, 4.4, 0, 1.55, .20), C(1.60, -26, 4, 4.2, 0, 1.62, .22), C(1.98, -28, 3, 6.8, 0, 1.50, 0), C(2.60, -28, 5, 6.0, 0, .92, .05), C(3.30, -30, 5, 5.4, -.08, .92, .25), C(4.28, -26, 4, 6.0, -.05, 1.03, .10)], tiembla=[(2.52, .030), (2.86, .012)]),
        E_('La nombra caballera. Es la única vez que Miga sonríe', 'Nombra_a_Miga', v('Nombra_a_Miga'), [C(0, -92, 6, 6.6, 0, 1.18, .70), C(1.50, -98, 5, 5.2, 0, .92, 1.05), C(2.95, -102, 5, 4.6, 0, .82, 1.25)], [C(2.951, -146, 5, 3.4, 0, .46, 1.60), C(3.55, -146, 5, 2.7, 0, .43, 1.62), C(4.42, -142, 5, 2.5, 0, .43, 1.62)], [C(4.421, -50, 4, 5.9, 0, 1.0, .60), C(5.58, -30, 4, 6.1, -.05, 1.03, .15)], tiembla=[(2.46, .008)]),
        E_('Desde el juramento come lechuga. Ojo con la sal...', 'Ensalada', v('Ensalada'), [C(0, -44, 5, 6.1, 0, 1.02, .35), C(1.20, -60, 5, 5.3, 0, .96, .50), C(2.60, -66, 5, 4.9, 0, .92, .58), C(4.00, -76, 6, 4.7, 0, .88, .66), C(4.70, -70, 5, 4.9, 0, .92, .60), C(5.58, -46, 5, 6.0, 0, 1.02, .30)]),
        E_('¡Victoria! La estatua es él; el esfuerzo, de Miga', 'Victoria', v('Victoria'), [C(0, -26, 4, 7.4, .05, 1.38, .10), C(1.30, -28, 4, 7.4, .05, 1.36, .10), C(2.40, -32, 3, 7.6, .05, 1.50, .10), C(3.18, -28, 3, 7.2, .05, 1.46, .10), C(4.00, -28, 3, 7.0, .05, 1.42, .10), C(5.18, -26, 4, 6.4, 0, 1.08, .10)], tiembla=[(3.18, .012)]),
        E_('De espaldas es una tortuga. Miga lo da vuelta con una pata', 'Golpe_fuerte', v('Golpe_fuerte') + .30, [C(0, -52, 5, 5.8, 0, 1.0, .0), C(.60, -54, 7, 5.0, 0, .75, -.05), C(1.60, -52, 7, 5.0, 0, .80, -.05), C(2.78, -42, 5, 6.2, -.05, 1.02, .10)], tiembla=[(.04, .022), (.46, .030)]),
        E_('Ve estrellitas', 'Aturdido_loop', 1.8, [C(0, -26, 4, 6.0, 0, 1.04, .10), C(1.8, -8, 4, 5.8, 0, 1.04, .10)]),
        E_('Duerme dieciséis horas al día. La hamaca es él', 'Duerme_loop', 6.0, [C(0, -46, 9, 5.8, .1, .82, .1), C(3.0, -40, 10, 4.6, .05, .88, .05), C(6.0, -34, 10, 4.7, .05, .88, .05)], luz=lambda t: .74),
        E_('Al final, su lengua solo quería despedirse', 'Muerte', v('Muerte'), [C(0, -44, 6, 6.6, -.05, 1.0, .10), C(1.70, -48, 7, 6.2, -.15, .92, .05), C(2.30, -50, 9, 5.2, -.30, .72, -.05), C(4.16, -48, 11, 4.3, -.45, .66, -.05)], [C(4.161, -12, 12, 3.9, -.55, .62, -.10), C(5.40, -10, 11, 3.4, -.62, .60, -.10), C(6.15, -12, 11, 3.5, -.55, .64, -.10)], [C(6.151, -48, 10, 4.7, -.30, .70, -.05), C(7.90, -44, 9, 5.0, -.15, .76, -.05), C(8.50, -40, 8, 5.6, -.05, 1.0, -.15), C(10.58, -30, 7, 7.2, 0, 1.05, -.9)], tiembla=[(.04, .016), (2.24, .034)], apaga=.9, luz=lambda t: 1 - .22*sube(t, 6.4, 8.6)),
    ]
    return dict(ataques=A, vida=B)


# ------------------------------------------------------------------------------ rodaje
_CAMPO = None
class Rodaje:
    def __init__(s, video, i, e=None):
        global _CAMPO
        os.makedirs(OUT, exist_ok=True); s.i, s.e, s.a = i, e or guiones()[video][i], Escena(GLB); s.st = Estudio(W, H, ss=2, R=2048); s.st.sin_sombra = .6; c = s.e['clip']; s.dur = s.a.duracion(c); s.loop = c.endswith('_loop'); s.gira = s.e.get('gira', i % 2 == 1)
        s.sim = Sim(s.a, efectos(c), fps=FPS); s.sim.fijar(c); s.sim.suelo = .004; s.amb = Sim(s.a, ambiente(s.gira), fps=FPS); s.amb.fijar(c); s.amb.suelo = -9; s.riv = K.RIVAL.get(c) if s.e.get('rival', video == 'ataques') else None; s.g = K.jugador() if s.riv else None
        _CAMPO = _CAMPO or Liza(); s.vel, s.z0 = s.e.get('vel', 0), s.e.get('z0', 0.0); s.ini = [q[0][0] for q in s.e['tomas']]; fin = s.ini[1:] + [s.e['dur']]; s.fondos = []; s.masas = []
        for i_, (a_, b_) in enumerate(zip(s.ini, fin)):          # cada toma esconde la utilería que le tapa la vista
            L = [s.cam(t)[0] for t in np.linspace(a_, b_ - .02, 9)]; g0 = float(np.median([math.degrees(q['giro']) for q in L])); ojos = [(camara(**q)[0], q['foco']) for q in L]; ent = []; fuera = []
            for k, (f_, R, q) in enumerate(_CAMPO.P):
                if q in SOLO_SI and q not in s.e.get('extra', ()): continue
                p = R[:3, 3]*np.array([-1, 1, -1]) + np.array([0, 0, 2*CENTRO[1]]) if s.gira and q not in SOLO_SI else R[:3, 3]
                if k > 1 and q not in SOLO_SI and (estorba(q, p, ojos) or ANCHOS.get(q, .8) and any(_tapa(p, o, c_, ANCHOS.get(q, .8)*np.linalg.norm(R[:3, 0]), 1.9) for o, c_ in ojos)):
                    if q == 'brasero': fuera.append(p)
                    continue
                T = _CAMPO._t(s.st, k, LUZ_FONDO)
                if s.gira and q not in SOLO_SI: T = (T[0]*np.array([-1, 1, -1]) + np.array([0, 0, 2*CENTRO[1]]), *T[1:])          # media vuelta: la misma isla con otro fondo
                x = T[0].reshape(-1, 3); ce = (x.min(0) + x.max(0))/2; ent.append((fija(T), ce, float(np.linalg.norm(x - ce, axis=1).max()), k))
            s.fondos.append((g0, ent, fuera))
        p = letra(27, 600); t = f'{i + 1:02d}'; d = ImageDraw.Draw(Image.new('L', (4, 4))); w1, w2 = d.textlength(t, font=letra(24, 800)), d.textlength(s.e['texto'], font=p); w, h = int(w1 + w2 + 62), 48; k = 4; s.R = Image.new('RGBA', (w, h), (40, 27, 48, 0)); ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=226); s.R.putalpha(ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(s.R); d.text((22, h/2), t, font=letra(24, 800), fill=(*ORO, 255), anchor='lm'); d.text((22 + w1 + 16, h/2), s.e['texto'], font=p, fill=(*CLARO, 255), anchor='lm'); s.R = np.array(s.R)
        T = Image.new('RGBA', (1000, 74), (242, 238, 252, 0)); f = letra(48, 900); d = ImageDraw.Draw(T); w1 = d.textlength('Nv 20', font=f)
        for dx, dy, c1, c2 in ((2, 3, (34, 18, 40, 210), (34, 18, 40, 210)), (0, 0, (*ORO, 255), (*CLARO, 255))): d.text((2 + dx, 4 + dy), 'Nv 20', font=f, fill=c1); d.text((2 + w1 + 24 + dx, 4 + dy), 'ARMADILLO CABALLERO', font=f, fill=c2)
        s.Tt = np.array(T); s.F = [(s._ficha(tx, col), a, b) for tx, col, a, b in s.e.get('est', []) + s.e.get('ficha', [])]
    @staticmethod
    def _ficha(tx, col):
        f = letra(27, 800); w, h, k = int(ImageDraw.Draw(Image.new('L', (4, 4))).textlength(tx, font=f)) + 66, 48, 4; rg = tuple(int(col[j:j + 2], 16) for j in (1, 3, 5)); R = Image.new('RGBA', (w, h), (*rg, 0)); ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=248); R.putalpha(ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(R); d.ellipse((20, h/2 - 6, 32, h/2 + 6), fill=(30, 22, 46, 255)); d.text((44, h/2), tx, font=f, fill=(30, 22, 46, 255), anchor='lm'); return np.array(R)
    def reloj(s, t):
        """Segundo del clip para el segundo t del video: en los golpes grandes el tiempo se estira un instante."""
        x = t
        for a, d in s.e.get('lento', ()):
            if x > a: x = a + max(.18*min(x - a, d), x - a - d*.82)
        return x
    def largo(s): return s.e['dur'] + sum(.82*d for _, d in s.e.get('lento', ()))
    def toma(s, t): return max(0, int(np.searchsorted(s.ini, t + 1e-6, side='right')) - 1)
    def cam(s, t):
        v = claves(t, *s.e['tomas'][s.toma(t)]); dy = dx = 0.0; av = s.z0 + s.vel*t if s.vel else 0.0
        for a, am in s.e.get('tiembla', ()):
            if t >= a: u = t - a; dy += am*math.exp(-8*u)*math.sin(u*70 + 1.3); dx += am*.7*math.exp(-8*u)*math.sin(u*57)
        return dict(giro=math.radians(v[0]), altura=math.radians(v[1]), distancia=v[2], foco=(v[3] + dx, v[4] + dy, v[5] + av)), v[0]
    def cuadro(s, tv, letrero=True):
        e = s.e; t = s.reloj(tv); g0, ent, fuera = s.fondos[s.toma(t)]; tc = t % s.dur if s.loop else min(s.dur, max(0, t)); T = []; av = s.z0 + s.vel*t if s.vel else 0.0; c, g = s.cam(t); f = np.asarray(c['foco'], float); cm = camara(**c)
        q = s.st.sobre_piso(s.st.triangulos(s.a, s.a.pose(e['clip'], tc), ocultar=e.get('sin', ()), **LUZ_JUEGO)); T.append((q[0] + np.array([0, ALTO, av]), *q[1:]))
        if s.riv: T += [(q[0] + np.array([0, ALTO, 0]), *q[1:]) for q in (s.st.sobre_piso(s.g.tris(s.st, P)) for P in s.riv(tc))]
        pos, r, u, fw = cm; th = math.tan(math.radians(FOV/2)); tw = th*W/H; nh, nw = 1/math.hypot(1, th), 1/math.hypot(1, tw); ra = 2.6 if c['distancia'] < 4.0 else (4.8 if c['distancia'] > 6.0 else 3.6)
        for Q, ce, R_, k in ent:          # solo lo que se ve, o lo que alcanza a tirar sombra en el cuadro
            d = ce - pos; z = float(d @ fw); ve = z > -R_ and abs(float(d @ r))*nw < z*tw*nw + R_ and abs(float(d @ u))*nh < z*th*nh + R_
            if k < 2 or ve or np.linalg.norm((ce - f)[[0, 2]]) < R_ + ra: T.append(Q)
        kl = e['luz'](t) if 'luz' in e else 1.0; P, pl = s.sim.particulas(tc if s.loop else t); P2, pl2 = s.amb.particulas(t + 20.0 + 7.3*s.i); P2 = despeja(P2, pos, fw); P2 = apaga(P2, fuera); pl2 = [q for q in (pl2 or []) if not any(np.hypot(*(np.asarray(q[0]).reshape(-1, 3).mean(0) - b)[[0, 2]]) < .8 for b in fuera)]
        P = mueve(P, av); pl = mueve(pl, av, True)
        U = s.st.dibujar(T, cm, fov=FOV, amb=atardecer(g0, k=kl), luces=s.sim.luces(t), particulas=junta_p(P, P2), planos=(pl or []) + (pl2 or []), centro=(f[0], max(.5, f[1]*.7), f[2]), radio=ra, vineta=.22, glow=1.0); D = s.largo()
        if not letrero: return U
        if e.get('titulo'): pega(U, s.Tt, 32, 26, 1 - sube(tv, D - .45, D - .05))
        pega(U, s.R, 30, H - 30 - s.R.shape[0], (1.0 if s.i == 0 else sube(tv, -.05, .11))*(1 - sube(tv, D - .12, D))); y = H - 30 - 48
        for R_, a, b in s.F:
            al = sube(t, a, a + .10)*(1 - sube(t, min(b, s.reloj(D) - .12), min(b, s.reloj(D) - .12) + .12))
            if al > 0: k = 1 + .22*campana(t, a + .07, .07); im = R_ if k < 1.01 else cv2.resize(R_, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); x0, y0 = W - 30 - (R_.shape[1] + im.shape[1])//2, y - (im.shape[0] - R_.shape[0])//2; x0 = min(x0, W - im.shape[1]); pega(U, im, max(0, x0), y0, al); y -= 58
        if e.get('apaga') and tv > D - e['apaga']: U = cv2.convertScaleAbs(U, alpha=max(0.0, 1 - sube(tv, D - e['apaga'], D - .08)))
        return U
def estorba(q, p, ojos):
    """¿La cámara quedó del otro lado de un muro o de las gradas? Entonces ese pedazo no se dibuja."""
    if q in ('muro', 'pendon_muro', 'torre'): return any(abs(o[0]) > 10.0 and o[0]*p[0] > 0 and abs(p[0]) > 10.0 or o[2] > 15.0 and p[2] > 14.9 or o[2] < -10.8 and p[2] < -10.8 for o, _ in ojos)
    if q == 'gradas': return any(o[0]*p[0] > 0 and abs(o[0]) > 3.4 for o, _ in ojos)
    if q not in ('volcan', 'peñon') and abs(p[0]) > 3.4 and any(o[0]*p[0] > 0 and abs(o[0]) > 3.3 and math.hypot(o[0] - p[0], o[2] - p[2]) < 6.4 for o, _ in ojos): return True          # lo de este lado de la valla
    if q in ('volcan', 'peñon'): return any(np.linalg.norm(np.asarray(o)[[0, 2]] - p[[0, 2]]) < 14 for o, _ in ojos)
    return False
def apaga(P, fuera):
    """Sin brasero no hay fuego: si el brasero se escondió porque tapaba, su llama también."""
    if not fuera or not isinstance(P, dict) or not len(P['pos']): return P
    x = P['pos'][:, [0, 2]]; m = np.ones(len(x), bool)
    for b in fuera: m &= np.hypot(x[:, 0] - b[0], x[:, 1] - b[2]) > .8
    return {k: v[m] for k, v in P.items()}
def despeja(P, pos, fw, a=2.6, b=4.6):
    """La neblina que le pasa por delante al lente se hace transparente: un velo de un metro tapa al personaje entero."""
    if not isinstance(P, dict) or not len(P['pos']): return P
    q = np.clip(((P['pos'] - pos) @ fw - a)/(b - a), 0, 1); q = np.where((P['add'] > .5) | (P['tam'] < .5), 1.0, q*q*(3 - 2*q)); C_ = np.array(P['col'], float); C_[:, 3] *= q; return dict(P, col=C_)
def mueve(P, dz, planos=False):
    if P is None or not len(P): return P
    if planos: return [(np.asarray(q[0]) + np.array([0, ALTO, dz]), *q[1:]) for q in P]
    if isinstance(P, np.ndarray): Q = P.copy(); Q[:, 2] += dz; Q[:, 1] += ALTO; return Q
    if isinstance(P, dict): Q = dict(P); k = 'pos' if 'pos' in Q else 'p'; Q[k] = np.asarray(Q[k]) + np.array([0, ALTO, dz]); return Q
    return P
def junta_p(A, B):
    if A is None or not len(A): return B
    if B is None or not len(B): return A
    if isinstance(A, np.ndarray): return np.concatenate([A, B])
    if isinstance(A, dict): return {k: np.concatenate([A[k], B[k]]) for k in A}
    return list(A) + list(B) if isinstance(A, list) else tuple(np.concatenate([x, y]) for x, y in zip(A, B))
def al_video_(e):
    from piloto_sonido import al_video
    return al_video(e)
def cuadros_de(e): return int(round((e['dur'] + sum(.82*d for _, d in e.get('lento', ())))*FPS))
def _tramo(a):
    v, i, k0, k1_ = a; r = _tramo.r.get((v, i)) or _tramo.r.setdefault((v, i), Rodaje(v, i)); f = f'{OUT}/{v}_{i:02d}_{k0:04d}.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', f], stdin=subprocess.PIPE)
    for k in range(k0, k1_): p.stdin.write(r.cuadro(k/FPS).tobytes())
    p.stdin.close(); p.wait(); return v, i, k0, f
_tramo.r = {}
def _escena_entera(a):
    v, i = a; f = f'{OUT}/{v}_{i:02d}.mp4'; r = Rodaje(v, i); t = f'{f}.{os.getpid()}.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', t], stdin=subprocess.PIPE)
    for k in range(cuadros_de(r.e)): p.stdin.write(r.cuadro(k/FPS).tobytes())
    p.stdin.close(); p.wait(); os.replace(t, f); return v, i
def rodar(video, cuales=None, n=2):
    G = guiones()[video]; J = sorted([(video, i) for i in (cuales if cuales is not None else range(len(G)))], key=lambda q: -cuadros_de(G[q[1]])); Liza(); K.jugador()
    with mp.get_context('fork').Pool(n, maxtasksperchild=1) as p:
        for v, i in p.imap_unordered(_escena_entera, J, 1): print('lista', v, i, flush=True)
def _mira(a): v, i, ts, w, h = a; r = Rodaje(v, i); return i, [Image.fromarray(r.cuadro(t)).resize((w, h), Image.LANCZOS) for t in ts]
def mirar(video, n, salida, cuales=None, w=480, h=270, tramos=None):
    G = guiones()[video]; L = cuales if cuales is not None else list(range(len(G))); J = []; Liza(); K.jugador()
    for i in L: D = cuadros_de(G[i])/FPS; a, b = tramos or (0, D); J.append((video, i, [a + (b - a)*(k + .5)/n for k in range(n)], w, h))
    with mp.get_context('fork').Pool(2, maxtasksperchild=2) as p: R = p.map(_mira, J, 1)
    ims = [im for _, q in R for im in q]; c = n if len(L) > 1 else 4; o = Image.new('RGB', (w*c, h*math.ceil(len(ims)/c)))
    for k, im in enumerate(ims): o.paste(im, ((k % c)*w, (k//c)*h))
    o.save(salida, quality=88)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'mirar': mirar(a[1], int(a[2]), a[3], [int(x) for x in a[4].split(',')] if len(a) > 4 and a[4] != '-' else None, tramos=tuple(float(x) for x in a[5].split(',')) if len(a) > 5 else None)
    elif a[0] == 'prueba': r = Rodaje(a[1], int(a[2])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[3].split(',')]; o = Image.new('RGB', (W*len(ims), H)); [o.paste(q, (k*W, 0)) for k, q in enumerate(ims)]; o.save(a[4], quality=90)
    elif a[0] == 'rodar': rodar(a[1], [int(x) for x in a[2:]] or None)
    elif a[0] == 'junta': import armadillo_sonido; armadillo_sonido.junta(a[1], a[2])
