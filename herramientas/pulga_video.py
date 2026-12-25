"""Videos de la Pulga luchadora en el Pantano Pulga: uno con sus ataques (el gato del juego los recibe) y otro con su personalidad.

Uso: python3 herramientas/pulga_video.py mirar <ataques|vida> 6 salida.jpg [escenas] [t0,t1]    cuadros chicos de cada escena
     python3 herramientas/pulga_video.py prueba <video> <escena> 0.5,1.2 salida.jpg
     python3 herramientas/pulga_video.py rodar <video> [escenas] | junta <video> salida.mp4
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
import pulga_ataques as K, pulga_tabla as TB
from pulga_pantano import Pantano, anochecer, ANCHOS, SOLO_SI, CENTRO
from piloto_campo import _tapa
GLB = os.environ.get('PULGA', os.path.join(RAIZ, 'arte3d/pruebas/pulga/Pulga_luchadora.glb')); OUT = os.environ.get('SALIDA', '/tmp/pulga_video'); W, H, FPS, FOV, TAU = 1280, 720, 30, 30.0, 2*math.pi
LUZ_FONDO = dict(ganancia=1.12, emision=1.0); ALTO = .0225          # el barro de la isla está un poco más arriba que el agua
# ------------------------------------------------------------------------------ partículas: amarillo = golpe de lucha, fucsia = picazón, café = tierra
LODO = [[0, [.34, .23, .13, 1]], [.8, [.28, .19, .11, 1]], [1, [.26, .18, .10, 0]]]; LODO2 = [[0, [.50, .36, .22, 1]], [.8, [.42, .30, .18, 1]], [1, [.4, .28, .17, 0]]]
POLVO = lambda a=.42, c=(.62, .54, .42): [[0, [*c, 0]], [.10, [*c, a]], [.5, [*(min(1, x*1.10) for x in c), a*.6]], [1, [*(min(1, x*1.2) for x in c), 0]]]
FATUA = [[0, [1.6, 3.2, 2.8, 1]], [.35, [.4, 2.6, 2.0, .95]], [.75, [.08, 1.2, 1.0, .6]], [1, [.02, .4, .5, 0]]]; LLAMA_F = [[0, [1.2, 2.6, 2.3, 0]], [.08, [1.1, 2.6, 2.2, .85]], [.35, [.3, 1.9, 1.5, .75]], [.7, [.06, .8, .8, .4]], [1, [.02, .2, .35, 0]]]
VIOL = [[0, [2.2, 1.8, 3.4, 1]], [.5, [1.1, .8, 2.8, .85]], [1, [.4, .2, 1.6, 0]]]; BABA_ = [[0, [.86, .80, 1.0, 1]], [.8, [.80, .72, .98, .9]], [1, [.8, .72, 1, 0]]]; AGUA = [[0, [.72, .92, 1.0, .95]], [.8, [.66, .88, 1.0, .85]], [1, [.7, .9, 1, 0]]]; VENENO = [[0, [.62, .90, .30, 0]], [.15, [.62, .90, .30, .30]], [.6, [.56, .84, .30, .18]], [1, [.6, .9, .4, 0]]]
def un(nombre, t, p, tex, n, **k): return emisor(nombre=nombre, nodo='Mundo', pos=[float(x) for x in p], tex=tex, ventana=[t, t + .05], una_vez=True, cantidad=int(n), **k)
def lodo(t, p, n=40, f=1.0, dir=(0, 1, 0), abre=62, tam=(.030, .085)): return [un('lodo', t, p, 'gotita', n, add=False, vida=.95, radio=.10, vel=[1.3*f, 4.4*f], dir=list(dir), abre=abre, grav=[0, -8.8, 0], amort=.5, alinear=True, estira=.05, est_max=2.2, tam=list(tam), rampa=LODO), un('lodo2', t, p, 'gota', n*.5, add=False, vida=.8, radio=.10, vel=[1.0*f, 3.4*f], dir=list(dir), abre=abre, grav=[0, -8.8, 0], amort=.5, tam=[tam[0]*.8, tam[1]*.7], rampa=LODO2)]
def polvo(t, p, n=28, r=.25, v=(.8, 2.8), tam=(.22, .62), a=.38): return un('polvo', t, (p[0], .06, p[2]), 'humo', n, add=False, vida=.85, forma='anillo', anillo=[r, .05], vel_radial=list(v), vel=[.1, .5], abre=25, amort=2.8, tam=list(tam), curva=CRECE, rampa=POLVO(a), giro=[-1, 1], suave=.18)
def chispas(t, p, n=30, f=1.0, dir=(0, .3, 1), abre=70, rampa=ORO_, tam=(.045, .10)): return un('chispas', t, p, 'chispa', n, vida=.45, radio=.05, vel=[1.4*f, 5.4*f], dir=list(dir), abre=abre, grav=[0, -7.0, 0], amort=2.0, alinear=True, estira=.10, est_max=6, tam=list(tam), rampa=rampa)
def fogon(t, p, tam=.8, col=(2.6, 2.2, 1.5), dura=.13): return [halo(nodo='Mundo', pos=[float(x) for x in p], tex='destello', tam=tam*.8, color=[*[c*.8 for c in col], .5], pulso=0, ventana=[t, t + dura], curva_t=[[t, .5], [t + .025, 1], [t + dura, .02]]), halo(nodo='Mundo', pos=[float(x) for x in p], tex='suave', tam=tam, color=[*[c*.3 for c in col], .28], pulso=0, ventana=[t, t + dura], curva_t=[[t, .6], [t + .025, 1], [t + dura, .02]])]
def luzon(t, p, col, e=2.0, al=2.4, dura=.3): return luz(nodo='Mundo', pos=[float(x) for x in p], color=list(col), energia=e, alcance=al, ventana=[t, t + dura], curva_t=[[t, 1], [t + dura, 0]])
def golpe(t, p, f=1.0, col=(1, .85, .55)): return [chispas(t, p, 22*f, .7 + .3*f), *fogon(t, p, .5 + .35*f), luzon(t, p, col, 1.0*f, 1.7)]
def onda(t, p, r, col=(1, .8, .35), a=.8, dura=.5): return un('onda', t, (p[0], max(.03, p[1]), p[2]), 'onda', 1, plano=True, vida=dura, radio=0, vel=[0, 0], tam=[r*2, r*2], curva=[[0, .12], [.35, .72], [1, 1]], rampa=[[0, [*[c*1.6 for c in col], a]], [.5, [*[c*1.2 for c in col], a*.6]], [1, [*col, 0]]])
def astillas(t, p, n=22, f=1.0, dir=(0, .5, 1)): return un('astillas', t, p, 'trazo', n, add=False, vida=.8, radio=.10, vel=[1.4*f, 4.6*f], dir=list(dir), abre=48, grav=[0, -6.5, 0], amort=.8, alinear=True, estira=.05, est_max=2.5, tam=[.040, .085], rampa=[[0, [.70, .44, .26, 1]], [.8, [.55, .33, .20, 1]], [1, [.5, .3, .18, 0]]])
def viento(a, b, p, dir, n=26, v=(3, 7), al=.45, radio=.35, tam=(.05, .11), vida=.34): return emisor(nombre='viento', nodo='Mundo', pos=[float(x) for x in p], tex='trazo', add=True, ventana=[a, b], cantidad=n, vida=vida, radio=radio, vel=list(v), dir=list(dir), abre=8, amort=1.0, alinear=True, estira=.16, est_max=9, tam=list(tam), rampa=[[0, [1, 1, 1, 0]], [.25, [1.1, 1.1, 1.0, al]], [1, [1, 1, 1, 0]]])
def cola(nodo, a, b, tex='suave', n=60, vida=.45, tam=(.10, .22), rampa=FATUA, **k): return emisor(nombre='cola', nodo=nodo, tex=tex, ventana=[a, b], cantidad=n, vida=vida, **{**dict(radio=.03, vel=[0, .15], abre=180, tam=list(tam), curva=[[0, 1], [1, .15]], rampa=rampa, siempre=False), **k})
PICA = [[0, [3.0, 1.3, 2.2, 1]], [.35, [2.4, .35, 1.2, .95]], [.75, [1.2, .10, .55, .6]], [1, [.5, .04, .25, 0]]]; NUBE = lambda a=.42: [[0, [1.0, .52, .76, 0]], [.12, [1.0, .48, .74, a]], [.55, [1.0, .60, .82, a*.6]], [1, [1.0, .75, .90, 0]]]; BLANCA = [[0, [1, 1, 1, 0]], [.25, [1.1, 1.1, 1.1, .5]], [1, [1, 1, 1, 0]]]; SUDOR = [[0, [.72, .92, 1.0, .95]], [.8, [.66, .88, 1.0, .85]], [1, [.7, .9, 1, 0]]]; ESPUMA = [[0, [1, 1, 1, 0]], [.15, [1, 1, 1, .9]], [.8, [.95, .98, 1, .8]], [1, [1, 1, 1, 0]]]
def pica(t, p, n=30, f=1.0, dir=(0, .4, 0), abre=120, tam=(.045, .10)): return [un('pica', t, p, 'chispa', n, vida=.50, radio=.06, vel=[1.2*f, 4.6*f], dir=list(dir), abre=abre, grav=[0, -4.5, 0], amort=2.0, alinear=True, estira=.10, est_max=5, tam=list(tam), rampa=PICA), un('nubecita', t, p, 'humo', n*.35, add=False, vida=.75, radio=.10, vel=[.4*f, 1.6*f], dir=list(dir), abre=abre, amort=2.4, tam=[.18, .42], curva=CRECE, rampa=NUBE(.40), giro=[-1, 1], suave=.18)]
def porrazo(t, p, f=1.0): return [polvo(t, p, 44*f, .30*f, (1.4*f, 4.2*f), (.26, .80), .44), un('tierrita', t, (p[0], .08, p[2]), 'gotita', 34*f, add=False, vida=.9, radio=.18*f, vel=[1.2*f, 4.0*f], dir=[0, 1, 0], abre=70, grav=[0, -8.5, 0], amort=.5, alinear=True, estira=.05, est_max=2, tam=[.028, .075], rampa=[[0, [.50, .38, .24, 1]], [.8, [.42, .31, .20, 1]], [1, [.4, .3, .2, 0]]]), onda(t, (p[0], .04, p[2]), 1.3*f, (.95, .80, .45), .55, .45)]
def base():
    """Lo que siempre lleva encima: nada. Su brillo es de ella."""
    return Fx()
def efectos(c):
    f = base(); G = K.GOLPES.get(c, ()); R = lambda t, i=0: K.RIVAL[c](t)[i]; cab = lambda t, dy=.30: K.cabeza_de(R(t), (0, dy, .1))
    if c == 'Manazo': h = G[0]; f += golpe(h, (-.03, 1.30, 1.34), 1.3); f += viento(h - .10, h + .05, (-.3, 1.15, .8), (.3, .1, 1), 40, (3, 7), .45, .20); f += polvo(1.08, (0, 0, .70), 18, .16); f += polvo(1.64, (0, 0, 0), 12, .14)
    elif c == 'Patadas': h = G[0]; f += polvo(.82, (0, 0, 0), 34, .22, (1.0, 3.2)); f += viento(.86, h, (0, .9, .6), (0, .1, 1), 60, (4, 8), .5, .30); f += golpe(h, (0, .98, 1.68), 1.8); f += un('anillo', h, (0, .98, 1.70), 'anillo', 1, vida=.30, radio=0, vel=[0, 0], tam=[1.7, 1.7], curva=[[0, .1], [1, 1]], rampa=[[0, [2.0, 1.7, 1.0, .8]], [1, [1, .7, .3, 0]]]); f += porrazo(1.72, (0, 0, .15), .7); f += polvo(h + .66, (0, 0, 4.4), 34, .35)
    elif c == 'Resortera':
        h = G[0]; f += emisor(nombre='derrape', nodo='Mundo', pos=[0, .05, .15], tex='humo', add=False, ventana=[.45, 1.30], cantidad=46, vida=.6, forma='caja', caja=[.25, .02, .12], vel=[.2, .8], dir=[0, .5, -1], abre=40, tam=[.12, .30], curva=CRECE, rampa=POLVO(.30), giro=[-1, 1], suave=.15); f += polvo(1.31, (0, 0, .1), 50, .25, (1.4, 4.0)); f += viento(1.30, 1.54, (0, .85, 1.2), (0, 0, 1), 150, (7, 13), .6, .30, vida=.20)
        f += golpe(h, (0, .92, 2.92), 2.0); f += polvo(h + .58, (0, 0, 4.4), 34, .35); f += porrazo(2.36, (0, 0, 0), .5); f += polvo(1.75, (0, 0, -2.0), 14, .12)
    elif c == 'Plancha':
        h = G[0]; f += polvo(.48, (0, 0, 0), 44, .25, (1.2, 4.0)); f += viento(.46, .70, (0, 1.2, 0), (0, 1, 0), 60, (5, 10), .5, .25); f += viento(h - .22, h, (0, 2.0, 2.3), (0, -1, 0), 80, (7, 13), .55, .5, vida=.20); f += porrazo(h, (0, 0, 2.3), 1.7); f += [luzon(h, (0, .6, 2.3), (1, .85, .5), 2.4, 3.0), *fogon(h, (0, .35, 2.3), 1.3)]; f += polvo(3.68, (0, 0, 0), 24, .2)
    elif c == 'Avion': a, b = G; f += golpe(a, (0, .72, 1.12), .7); f += emisor(nombre='remolino', nodo='Mundo', pos=[0, 1.5, .5], tex='trazo', ventana=[1.45, 2.42], cantidad=120, vida=.34, forma='anillo', anillo=[1.05, .25], vel_tangente=[4.0, 7.0], vel=[0, .3], alinear=True, estira=.16, est_max=8, tam=[.05, .11], rampa=BLANCA); f += polvo(1.5, (0, 0, .5), 20, .25); f += viento(b, b + .25, (0, 1.5, 1.2), (0, .1, 1), 60, (4, 9), .5, .35); f += porrazo(b + .60, (0, 0, 3.75), .9)
    elif c == 'Cuenta_de_tres':
        f += polvo(.66, (0, 0, 0), 32, .22, (1.0, 3.2))
        for i, h in enumerate(G): f += golpe(h, (0, 1.70, 2.04), .8 + .4*i); f += polvo(h, (0, 0, 2.10), 12 + 14*i, .22)
        f += porrazo(2.72, (0, 0, 0), .5)
    elif c == 'Capazo':
        a, b = G; f += emisor(nombre='giro', nodo='Mundo', pos=[0, .85, 0], tex='trazo', ventana=[1.08, 1.98], cantidad=170, vida=.32, forma='anillo', anillo=[1.15, .30], vel_tangente=[5.0, 9.0], vel=[0, .4], alinear=True, estira=.16, est_max=9, tam=[.05, .12], rampa=BLANCA); f += emisor(nombre='tierra', nodo='Mundo', pos=[0, .05, 0], tex='humo', add=False, ventana=[1.08, 1.95], cantidad=90, vida=.7, forma='anillo', anillo=[.8, .3], vel_radial=[.6, 2.0], vel_tangente=[2.0, 4.0], vel=[.1, .5], abre=30, tam=[.16, .46], curva=CRECE, rampa=POLVO(.32), giro=[-1, 1], suave=.18)
        f += golpe(a, (.04, .95, 1.20), .8); f += golpe(b, (-.04, 1.0, 1.28), 1.3)
    elif c == 'Cinturonazo': h = G[0]; f += golpe(h, (0, 1.45, 1.46), 1.5, (1, .8, .35)); f += pica(h, (0, 1.45, 1.42), 22, .8, (0, .3, -.4)); f += emisor(nombre='brillos', nodo='Cinturon', pos=[0, 0, .10], tex='suave', ventana=[.46, 1.10], cantidad=46, vida=.35, radio=.05, vel=[0, .2], abre=180, tam=[.05, .11], curva=[[0, 1], [1, .1]], rampa=ORO_, siempre=False); f += viento(h - .12, h + .03, (0, 1.5, .8), (0, -.3, 1), 40, (4, 8), .45, .2)
    elif c == 'Pica_pica':
        h = G[0]; f += emisor(nombre='junta', nodo='Mundo', pos=[0, .84, .36], tex='suave', ventana=[.20, 1.10], cantidad=70, vida=.40, radio=.05, vel=[.05, .35], abre=180, tam=[.030, .075], curva=[[0, .3], [.4, 1], [1, .2]], rampa=PICA); f += emisor(nombre='toma', nodo='Mundo', pos=[0, 1.0, .60], tex='trazo', ventana=[.84, 1.10], cantidad=34, vida=.28, radio=.35, vel=[1.4, 2.4], dir=[0, 0, -1], abre=26, alinear=True, estira=.14, est_max=5, tam=[.03, .06], rampa=BLANCA)
        f += emisor(nombre='soplo', nodo='Mundo', pos=[0, .98, .56], tex='humo', add=False, ventana=[1.16, 1.46], cantidad=150, vida=1.05, radio=.06, vel=[2.6, 5.6], dir=[0, .06, 1], abre=17, amort=1.6, tam=[.26, .74], curva=CRECE, rampa=NUBE(.50), giro=[-1.5, 1.5], suave=.2); f += emisor(nombre='polvitos', nodo='Mundo', pos=[0, .98, .56], tex='suave', ventana=[1.16, 1.46], cantidad=190, vida=.95, radio=.06, vel=[2.4, 6.0], dir=[0, .06, 1], abre=17, amort=1.5, grav=[0, -.8, 0], tam=[.028, .070], curva=[[0, .6], [.3, 1], [1, .2]], rampa=PICA); f += emisor(nombre='comezon', nodo='Mundo', pos=[0, .95, 2.45], tex='suave', ventana=[h, 3.15], cantidad=60, vida=.8, forma='caja', caja=[.36, .60, .30], vel=[.05, .30], dir=[0, 1, 0], abre=60, tam=[.026, .060], curva=[[0, .2], [.4, 1], [1, .2]], rampa=PICA)
    elif c == 'Ronchas':
        for x, z, a in ((.26, .52, .70), (-.26, .52, .82), (.20, .36, .94), (-.20, .36, 1.06)): f += polvo(a, (x, 0, z), 10, .08, (.5, 1.6), (.14, .34)); f += pica(a, (x, .06, z), 8, .5)
        for i, ((x, z, r), h) in enumerate(zip(K._RO, G)): g = 1 + .9*(i == 4); f += pica(h, (x, r*.6, z), 24*g, .8*g, (0, 1, 0), 80); f += polvo(h, (x, 0, z), 10*g, .12, (.5, 1.8)); f += luzon(h, (x, .4, z), (1, .3, .6), 1.0*g, 1.7)
    elif c == 'Roncha_mayor':
        a, h = G; f += emisor(nombre='estela', nodo='FxPicada', tex='suave', ventana=[.45, a], cantidad=110, vida=.32, radio=.02, vel=[0, .2], abre=180, tam=[.06, .14], curva=[[0, 1], [1, .15]], rampa=PICA, siempre=False, umbral=.05); f += halo(nodo='FxPicada', tex='suave', tam=.42, color=[1.6, .30, .80, .40], siempre=False, umbral=.05); f += pica(a, tuple(cab(a)), 20, .7); q = cab(h, .72); f += pica(h, tuple(q), 120, 1.6, (0, .3, 0), 180, (.05, .13)); f += [*fogon(h, tuple(q), 2.2, (2.6, 1.0, 1.8), .2), luzon(h, tuple(q), (1, .35, .65), 4.0, 4.0, .45), onda(h, (float(q[0]), .04, float(q[2])), 1.9, (1.6, .4, .9), .9, .55)]; f += polvo(h, (float(q[0]), 0, float(q[2])), 50, .4, (1.8, 5.0))
    elif c == 'Destello': h = G[0]; f += [*fogon(h, (0, .70, .42), 2.2, (2.8, 2.4, 1.4), .30), luzon(h, (0, .8, .6), (1, .9, .6), 4.5, 5.0, .7), luzon(h + .02, (0, 1.2, 2.2), (1, .92, .7), 3.0, 3.0, .6)]; f += emisor(nombre='rayo', nodo='Mundo', pos=[0, .74, .40], tex='suave', ventana=[h - .02, h + .42], cantidad=130, vida=.55, radio=.05, vel=[4.0, 7.0], dir=[0, .10, 1], abre=20, amort=.6, tam=[.035, .085], curva=[[0, 1], [1, .3]], rampa=ORO_); f += un('lustre', .62, (-.1, .66, .32), 'suave', 10, vida=.4, radio=.06, vel=[.1, .5], abre=180, tam=[.03, .06], rampa=ORO_); f += un('lustre', .92, (.05, .66, .32), 'suave', 14, vida=.4, radio=.06, vel=[.1, .5], abre=180, tam=[.03, .06], rampa=ORO_)
    elif c == 'Ola_de_picazon': s0, h = G; f += emisor(nombre='nervios', nodo='Mundo', pos=[0, .85, .05], tex='suave', ventana=[.25, .98], cantidad=90, vida=.42, forma='esfera', radio=.42, vel=[.1, .6], abre=180, tam=[.028, .065], curva=[[0, .3], [.4, 1], [1, .2]], rampa=PICA); f += porrazo(s0, (0, 0, 0), .9); f += emisor(nombre='cresta', nodo='Mundo', pos=[0, .12, 0], tex='suave', ventana=[s0, s0 + .10], una_vez=True, cantidad=190, vida=1.05, forma='anillo', anillo=[.35, .10], vel_radial=[3.4, 4.6], vel=[.2, 1.2], dir=[0, 1, 0], abre=20, grav=[0, -2.0, 0], tam=[.05, .13], curva=[[0, 1], [1, .3]], rampa=PICA); f += [onda(s0 + .06*i, (0, .04 + .01*i, 0), 4.3 - .4*i, (1.5, .35, .85), .7, 1.0) for i in range(2)]; f += pica(h, (0, .35, 2.35), 40, 1.0, (0, .8, .4), 60)
    elif c == 'Cuatro_esquinas':
        h = G[0]; f += pica(.34, (0, .85, .05), 90, 1.4, (0, .3, 0), 180); f += [*fogon(.34, (0, .85, .1), 1.4, (2.4, 1.0, 1.8), .2)]
        for i in range(3): c1 = K._CE*2 - K._ES[i + 1]; f += pica(2.20, (float(c1[0]), .75, float(c1[2])), 46, 1.1, (0, .5, 0), 180); f += emisor(nombre=f'estela{i}', nodo=f'FxCopiaB{i}', tex='suave', ventana=[1.66, 2.20], cantidad=120, vida=.30, radio=.16, vel=[0, .3], abre=180, tam=[.05, .13], curva=[[0, 1], [1, .1]], rampa=PICA, siempre=False, umbral=.05); f += pica(.92, tuple(float(q) for q in K._ES[i + 1]), 12, .5, (0, 1, 0), 60)
        f += golpe(h, (0, 1.0, 2.45), 2.0); f += pica(h, (0, 1.0, 2.45), 90, 1.5, (0, .3, 0), 180); f += [luzon(h, (0, 1.1, 2.45), (1, .5, .7), 4.0, 4.0, .45), onda(h, (0, .04, 2.45), 2.0, (1.6, .6, .8), .9, .55)]; f += polvo(1.66, (-1.45, 0, 1.0), 30, .2, (1.0, 3.0)); f += polvo(2.22, (1.45, 0, 3.9), 30, .25); f += polvo(3.04, (0, 0, 0), 24, .2)
    elif c == 'Invasion':
        h = G[0]; f += pica(.48, (0, .85, -.25), 40, .9, (0, .8, -.4), 80)
        for i in range(12): f += un('patita', 1.60 + .035*((i*5) % 12), (.16*(-1)**i, .3 + .06*(i % 5), 2.45), 'humo', 3, add=False, vida=.45, radio=.05, vel=[.2, .7], abre=180, tam=[.08, .20], curva=CRECE, rampa=POLVO(.28))
        f += pica(h, (0, .60, 2.35), 26, .8); f += emisor(nombre='trote', nodo='Mundo', pos=[0, .04, 1.5], tex='humo', add=False, ventana=[.95, 1.80], cantidad=60, vida=.5, forma='caja', caja=[.7, .02, .8], vel=[.1, .5], abre=40, tam=[.10, .24], curva=CRECE, rampa=POLVO(.26), suave=.15); f += emisor(nombre='trote2', nodo='Mundo', pos=[0, .04, 1.3], tex='humo', add=False, ventana=[3.0, 3.6], cantidad=36, vida=.5, forma='caja', caja=[.7, .02, .8], vel=[.1, .5], abre=40, tam=[.10, .24], curva=CRECE, rampa=POLVO(.26), suave=.15)
    elif c == 'Caida_del_siglo':
        h = G[0]; f += porrazo(1.0, (0, 0, 0), 1.2); f += viento(.98, 1.35, (0, 1.6, 0), (0, 1, 0), 110, (7, 14), .6, .3); f += emisor(nombre='cola', nodo='FxMeteoro', tex='llama', ventana=[h - .48, h], cantidad=260, vida=.40, radio=.30, vel=[1.0, 3.0], dir=[0, 1, 0], abre=24, tam=[.30, .70], curva=[[0, .6], [.2, 1], [1, .1]], rampa=[[0, [3.2, 2.4, 1.0, .9]], [.4, [2.6, .9, .7, .8]], [1, [1.0, .1, .5, 0]]], giro=[-2, 2], siempre=False, umbral=.05); f += halo(nodo='FxMeteoro', tex='suave', tam=3.0, color=[1.6, .8, .6, .45], siempre=False, umbral=.05); f += luz(nodo='Mundo', pos=[0, 1.6, .4], color=[1, .6, .4], energia=5.0, alcance=6.0, ventana=[h - .40, h + .6], curva_t=[[h - .40, 0], [h, 1], [h + .6, 0]])
        f += [*fogon(h, (0, .6, 0), 4.0, (3.0, 2.0, 1.6), .28)]; f += [onda(h + .08*i, (0, .04 + .01*i, 0), 3.7 - .4*i, ((1.6, 1.2, .5), (1.6, .4, .9), (1.5, 1.2, .6))[i], 1.0, .75) for i in range(3)]; f += polvo(h, (0, 0, 0), 150, .8, (3.0, 9.0), (.35, 1.3), .50); f += un('escombro', h, (0, .15, 0), 'gotita', 130, add=False, vida=1.2, radio=.35, vel=[2.4, 8.0], dir=[0, 1, 0], abre=72, grav=[0, -9, 0], amort=.4, alinear=True, estira=.05, est_max=2, tam=[.035, .11], rampa=LODO2); f += chispas(h, (0, .4, 0), 90, 1.7, (0, .7, 0), 85); f += pica(h, (0, .5, 0), 90, 1.8, (0, .7, 0), 90); f += emisor(nombre='humareda', nodo='Mundo', pos=[0, .15, 0], tex='humo', add=False, ventana=[h + .1, h + 1.6], cantidad=50, vida=1.5, radio=.35, vel=[.3, .9], dir=[0, 1, 0], abre=24, tam=[.35, .95], curva=CRECE, rampa=POLVO(.30), giro=[-.6, .6], suave=.25); f += polvo(h + 1.0, (0, 0, 5.6), 34, .4)
        f += emisor(nombre='patalea', nodo='Mundo', pos=[0, .06, 0], tex='gotita', add=False, ventana=[4.2, 6.0], cantidad=50, vida=.6, radio=.25, vel=[.6, 1.8], dir=[0, 1, 0], abre=50, grav=[0, -7, 0], tam=[.025, .055], rampa=LODO2); f += lodo(6.10, (0, .1, 0), 50, 1.1, abre=50); f += polvo(6.58, (0, 0, -.1), 26, .25)
    elif c == 'Relevo':
        a, h = G; f += golpe(a, (-.37, 1.06, .16), 1.1); f += pica(a, (-.37, 1.06, .16), 40, 1.0, (0, .4, 0), 180)
        for q in (1.42, 1.66, 1.90): f += emisor(nombre='traga', nodo='Mundo', pos=[0, .35, 1.75], tex='trazo', ventana=[q, q + .14], cantidad=60, vida=.24, radio=.45, vel=[2.0, 4.0], dir=[0, 0, -1], abre=24, alinear=True, estira=.14, est_max=6, tam=[.04, .08], rampa=BLANCA)
        f += emisor(nombre='rueda', nodo='Roncha', tex='humo', add=False, ventana=[2.20, 2.98], cantidad=150, vida=.7, radio=.30, vel=[.4, 1.6], dir=[0, .5, -1], abre=50, tam=[.20, .60], curva=CRECE, rampa=POLVO(.36), giro=[-1, 1], suave=.2); f += golpe(h, (0, .92, 2.75), 2.2); f += polvo(h + .76, (0, 0, 5.9), 36, .4); f += emisor(nombre='pffft', nodo='Roncha', tex='trazo', ventana=[2.98, 4.36], cantidad=150, vida=.30, radio=.05, vel=[2.0, 4.5], abre=60, amort=1.4, alinear=True, estira=.10, est_max=6, tam=[.05, .11], rampa=BLANCA); f += emisor(nombre='pffft2', nodo='Roncha', tex='humo', add=False, ventana=[2.98, 4.36], cantidad=80, vida=.6, radio=.08, vel=[.3, 1.0], abre=180, tam=[.14, .36], curva=CRECE, rampa=POLVO(.30, (.92, .92, .95)), suave=.15)
    # ---- personalidad
    elif c == 'Te_vio': f += polvo(.88, (0, 0, 0), 30, .2, (1.0, 3.0)); f += porrazo(1.62, (0, 0, .1), .8)
    elif c == 'Correr_loop': f += un('salto', .20, (0, .05, -.35), 'humo', 1, add=False, vida=.1, radio=.1, vel=[0, .1], tam=[.01, .02], rampa=POLVO(.01))
    elif c == 'Relevo_sola': f += golpe(1.72, (-.41, .99, .17), .7)
    elif c == 'Se_rasca': f += emisor(nombre='pelusa', nodo='Mundo', pos=[-.22, .82, -.08], tex='suave', ventana=[.9, 2.5], cantidad=46, vida=.8, radio=.06, vel=[.3, 1.0], dir=[-.4, .6, -.4], abre=50, grav=[0, -1.2, 0], tam=[.020, .045], curva=[[0, 1], [1, .3]], rampa=PICA); f += polvo(2.98, (.02, 0, .72), 6, .05, (.2, .6), (.08, .18))
    elif c == 'Peine': f += polvo(1.94, (0, 0, 0), 46, .25, (1.4, 4.4)); f += viento(1.92, 2.2, (0, 1.3, 0), (0, 1, 0), 60, (5, 10), .5, .22); f += porrazo(3.12, (0, 0, 0), .7)
    elif c == 'Lava_la_mascara':
        f += emisor(nombre='espuma', nodo='Mundo', pos=[0, .72, .38], tex='burbuja', add=False, ventana=[2.0, 5.5], cantidad=80, vida=1.2, radio=.12, vel=[.10, .45], dir=[0, 1, .1], abre=60, grav=[0, .10, 0], turb=.15, tam=[.035, .095], curva=[[0, .3], [.3, 1], [1, 1.1]], rampa=ESPUMA); f += emisor(nombre='gotea', nodo='Mundo', pos=[0, .62, .38], tex='gota', add=False, ventana=[2.0, 5.7], cantidad=40, vida=.5, radio=.08, vel=[0, .2], dir=[0, -1, 0], grav=[0, -6, 0], tam=[.018, .038], rampa=SUDOR); f += un('sacude', 5.36, (0, .74, .40), 'gota', 60, add=False, vida=.7, radio=.10, vel=[1.4, 3.4], dir=[0, .4, .6], abre=90, grav=[0, -7, 0], tam=[.022, .050], rampa=SUDOR)
        for q in (1.25, 6.25): f += un('puf', q, (0, 1.05, .05), 'humo', 26, add=False, vida=.6, radio=.20, vel=[.8, 2.4], abre=180, amort=2.6, tam=[.25, .60], curva=CRECE, rampa=NUBE(.55), giro=[-1, 1], suave=.2)
    elif c == 'Entrena': f += [polvo(q, (0, 0, .15), 8, .2, (.3, 1.0), (.10, .24)) for q in (1.10, 1.80, 2.50, 3.20)]; f += polvo(3.66, (0, 0, 0), 26, .25); f += porrazo(4.42, (0, 0, 0), .5)
    elif c == 'Victoria': f += [polvo(q, (0, 0, 0), 16, .16, (.7, 2.2)) for q in (1.61, 2.21)]; f += polvo(3.48, (-.52, 0, .48), 22, .15); f += un('confeti', 1.2, (0, 2.3, .1), 'suave', 70, vida=1.6, radio=.5, vel=[.2, 1.0], abre=180, grav=[0, -1.2, 0], turb=.5, tam=[.022, .050], rampa=ORO_)
    elif c == 'Golpe_fuerte': f += golpe(.03, (0, 1.06, .42), 1.2); f += porrazo(.53, (0, 0, -.35), .8); f += polvo(1.34, (0, 0, 0), 20, .2)
    elif c == 'Golpe': f += golpe(.03, (0, 1.08, .40), .8)
    elif c == 'Muerte': f += golpe(.03, (0, 1.06, .42), 1.3); f += porrazo(1.44, (-.2, 0, -.15), 1.0); f += [polvo(q, (-.66, 0, .10), 7, .06, (.3, .9), (.10, .24)) for q in (3.0, 3.8)]; f += emisor(nombre='paz', nodo='Mundo', pos=[0, .7, .1], tex='suave', ventana=[7.6, 12], cantidad=26, vida=2.4, forma='esfera', radio=.9, vel=[.05, .16], dir=[0, 1, 0], abre=40, turb=.2, tam=[.025, .050], curva=[[0, .2], [.4, 1], [1, .2]], rampa=[[0, [1.8, 1.4, 1.0, 0]], [.3, [2.0, 1.5, .9, .9]], [1, [1.4, .8, .6, 0]]])
    return f.dic()
LEJANOS = [(-7.4, 1.0, 7.0), (6.9, 1.3, 7.6), (-6.6, .8, -4.6), (7.4, 1.1, -3.4), (-9.5, 1.5, 1.4), (9.2, 1.4, 3.0), (1.6, 1.2, -8.4), (-2.0, 1.1, 11.0), (4.6, .9, 10.4)]
def ambiente():
    """Luciérnagas, neblina a ras de agua y fuegos fatuos que vagan a lo lejos."""
    f = Fx(); L = [[0, [1.5, 1.8, .4, 0]], [.18, [2.1, 2.3, .6, .95]], [.42, [1.0, 1.1, .3, .25]], [.68, [2.1, 2.3, .6, .95]], [1, [1.5, 1.8, .4, 0]]]
    f += emisor(nombre='luciernagas', nodo='Mundo', pos=[0, .85, 1.6], tex='suave', cantidad=60, vida=4.6, forma='caja', caja=[5.0, .70, 6.4], vel=[.04, .18], abre=180, turb=.45, tam=[.026, .050], curva=[[0, .4], [.2, 1], [.45, .5], [.7, 1], [1, .3]], rampa=L)
    f += emisor(nombre='neblina', nodo='Mundo', pos=[0, .16, 1.6], tex='humo', add=False, cantidad=46, vida=9.0, forma='anillo', anillo=[6.6, 3.2], vel=[.03, .10], vel_tangente=[.05, .16], abre=60, tam=[1.8, 3.4], curva=[[0, .7], [1, 1.2]], rampa=[[0, [.70, .83, .74, 0]], [.3, [.72, .85, .76, .17]], [.7, [.72, .85, .76, .15]], [1, [.74, .86, .78, 0]]], giro=[-.1, .1], suave=.6)
    for i, p in enumerate(LEJANOS): f += emisor(nombre=f'vaga{i}', nodo='Mundo', pos=list(p), tex='llama', cantidad=9, vida=.9, radio=.05, vel=[.05, .2], abre=40, grav=[0, .5, 0], turb=.10, tam=[.12, .24], curva=[[0, .5], [.2, 1], [1, .2]], rampa=LLAMA_F); f += halo(nodo='Mundo', pos=list(p), tex='suave', tam=.9, color=[.08, .50, .40, .28], pulso=.2)
    return f.dic()

# ------------------------------------------------------------------------------ guion
E_ = lambda texto, clip, dur, *tomas, **k: dict(texto=texto, clip=clip, dur=dur, tomas=[list(q) for q in tomas], **k)
def _est(c, *q):
    """Pastillas de estado: (cuál, segundo en que aparece, hasta)."""
    return [(TB.texto_estado(TB.DE[c]['estados'][i]), TB.color(TB.DE[c]['estados'][i]), a, b) for i, a, b in q]
def guiones():
    G = K.GOLPES; h = lambda c, i=0: G[c][i]; D = dict((n, d) for n, d, _ in K.CLIPS); d = lambda c: D[c] - .02; LUNA = lambda t: 1 - .20*sube(t, 1.0, 1.5)*(1 - sube(t, 3.4, 3.75)) + .35*campana(t, 3.80, .18)
    A = [
        E_('Y en esta esquina... ¡La Picazón!', 'Idle_loop', 3.6, [C(0, 34, 5, 4.7, .0, .80, 0), C(3.6, -24, 4, 3.2, .03, .80, .02)], titulo=True),
        E_('¡Rival a la vista!', 'Te_vio', 2.98, [C(0, -24, 3, 3.0, 0, .96, .05), C(.80, -28, 3, 3.8, 0, 1.04, 0), C(1.10, -36, 1, 5.0, 0, 1.25, 0), C(1.62, -40, 5, 4.0, 0, .72, .05, 'a'), C(2.98, -34, 4, 3.4, .02, .80, .12)], tiembla=[(1.62, .030)]),
        E_('Manazo', 'Manazo', d('Manazo') + .25, [C(0, -70, 6, 4.7, 0, .86, .75), C(h('Manazo'), -76, 5, 4.3, 0, 1.06, .95), C(2.03, -72, 6, 4.8, 0, .88, .85)], tiembla=[(h('Manazo'), .016)]),
        E_('Patadas voladoras', 'Patadas', d('Patadas') + .75, [C(0, -70, 6, 5.0, 0, .84, .85), C(.80, -74, 5, 4.8, 0, .86, .95), C(h('Patadas'), -80, 4, 4.8, 0, 1.0, 1.35, 'a'), C(1.75, -78, 6, 6.6, 0, .92, 2.1, 'd'), C(3.33, -72, 6, 6.6, 0, .85, 2.2)], tiembla=[(h('Patadas'), .036), (1.72, .014)], lento=[(h('Patadas'), .16)], est=_est('Patadas', (0, h('Patadas'), 9))),
        E_('Resortera (Roncha pone la fuerza)', 'Resortera', d('Resortera') + .3, [C(0, -60, 7, 4.7, 0, .72, .0), C(1.22, -66, 6, 4.5, 0, .66, -.25), C(1.32, -74, 6, 5.6, 0, .82, .6), C(h('Resortera'), -80, 6, 6.6, 0, 1.0, 1.7, 'a'), C(2.36, -74, 8, 7.4, 0, .88, 1.5), C(3.40, -68, 7, 6.6, 0, .82, 1.4)], tiembla=[(1.30, .016), (h('Resortera'), .044)], lento=[(h('Resortera'), .16)], est=_est('Resortera', (0, h('Resortera'), 9))),
        E_('Plancha: ¿dónde está? Mira para arriba', 'Plancha', d('Plancha') + .3, [C(0, -64, 7, 5.6, 0, .92, 1.2), C(.48, -66, 5, 5.8, 0, 1.0, 1.3), C(1.65, -70, 9, 6.4, 0, .92, 1.7), C(h('Plancha'), -72, 10, 5.4, 0, .75, 1.8, 'a')], [C(h('Plancha') + .30, -104, 11, 3.6, 0, .45, 2.2), C(3.08, -112, 10, 3.4, 0, .50, 2.2), C(3.55, -96, 9, 5.4, 0, .85, 1.5), C(4.32, -84, 8, 5.6, 0, .85, 1.4)], tiembla=[(h('Plancha'), .062), (h('Plancha') + .14, .020)], lento=[(h('Plancha'), .14)], est=_est('Plancha', (0, h('Plancha') + .1, 9))),
        E_('Avión: no es un abrazo', 'Avion', d('Avion') + .25, [C(0, -64, 6, 4.8, 0, .90, .70), C(1.0, -70, 5, 4.6, 0, .95, .80), C(1.45, -66, 10, 6.6, 0, 1.15, .60, 'd'), C(2.35, -66, 9, 6.8, 0, 1.15, .75), C(3.0, -76, 7, 7.0, 0, .92, 2.0), C(4.15, -74, 7, 6.4, 0, .85, 1.9)], tiembla=[(h('Avion'), .012), (h('Avion', 1) + .60, .034)], est=_est('Avion', (0, 1.36, 9))),
        E_('Cuenta de tres... en tu cabeza', 'Cuenta_de_tres', d('Cuenta_de_tres'), [C(0, -68, 6, 5.0, 0, .92, 1.0), C(.62, -70, 5, 5.6, 0, 1.15, 1.1), C(h('Cuenta_de_tres'), -74, 5, 7.0, 0, 1.62, 1.5), C(1.8, -76, 5, 7.6, 0, 1.90, 1.6), C(h('Cuenta_de_tres', 2), -78, 5, 7.0, 0, 1.62, 1.6), C(2.8, -74, 6, 6.4, 0, 1.22, 1.2), C(3.70, -70, 6, 5.4, 0, .92, 1.1)], tiembla=[(h('Cuenta_de_tres'), .016), (h('Cuenta_de_tres', 1), .022), (h('Cuenta_de_tres', 2), .044)], lento=[(h('Cuenta_de_tres', 2), .12)], est=_est('Cuenta_de_tres', (0, h('Cuenta_de_tres', 2) + .1, 9))),
        E_('Trompo de capa, con pasajero', 'Capazo', d('Capazo') + .2, [C(0, -58, 9, 4.6, 0, .82, .40), C(1.05, -62, 9, 4.6, 0, .84, .55), C(1.65, -68, 9, 5.0, 0, .86, .85), C(2.90, -72, 8, 5.4, 0, .86, 1.2)], tiembla=[(h('Capazo'), .012), (h('Capazo', 1), .024)], lento=[(h('Capazo', 1), .10)], est=_est('Capazo', (0, h('Capazo', 1), 9))),
        E_('Cinturonazo: te deja la marca', 'Cinturonazo', d('Cinturonazo'), [C(0, -60, 6, 4.5, 0, .92, .50), C(.95, -66, 5, 4.7, 0, 1.05, .70), C(h('Cinturonazo'), -74, 5, 4.2, 0, 1.12, .95, 'a'), C(1.42, -76, 5, 4.4, 0, 1.08, 1.05)], [C(1.421, -140, 3, 2.9, .0, 1.42, 2.0), C(2.43, -148, 3, 2.6, .0, 1.46, 2.0)], tiembla=[(h('Cinturonazo'), .032)], lento=[(h('Cinturonazo'), .14)], est=_est('Cinturonazo', (0, h('Cinturonazo') + .2, 9))),
        E_('Polvos pica-pica', 'Pica_pica', d('Pica_pica'), [C(0, -50, 4, 3.4, .02, .94, .30), C(1.08, -58, 4, 3.5, 0, .98, .50), C(1.50, -74, 5, 5.2, 0, .96, 1.3, 'd'), C(1.86, -78, 5, 5.2, 0, .96, 1.4)], [C(1.861, -124, 4, 3.5, 0, 1.15, 2.45), C(3.48, -134, 4, 3.2, 0, 1.18, 2.45)], est=_est('Pica_pica', (0, h('Pica_pica') + .3, 9))),
        E_('Le hace cosquillas al piso... y le salen ronchas', 'Ronchas', d('Ronchas') + .1, [C(0, -52, 7, 4.2, 0, .70, .40), C(1.10, -58, 10, 4.8, 0, .62, .90), C(1.75, -66, 13, 6.4, 0, .70, 1.8), C(2.62, -72, 11, 6.0, 0, .85, 2.0), C(3.65, -78, 8, 5.4, 0, .95, 2.1)], tiembla=[(q, .008) for q in (.70, .82, .94, 1.06)] + [(q, .010) for q in G['Ronchas'][:4]] + [(h('Ronchas', 4), .028)], lento=[(h('Ronchas', 4), .10)]),
        E_('La roncha mayor', 'Roncha_mayor', d('Roncha_mayor') + .25, [C(0, -44, 4, 3.3, .02, 1.02, .25), C(.96, -54, 4, 3.6, 0, 1.0, .50), C(1.42, -76, 5, 5.6, 0, 1.05, 1.6, 'a'), C(1.75, -78, 5, 5.6, 0, 1.05, 1.7)], [C(1.751, -112, 6, 4.4, 0, 1.15, 2.5), C(3.10, -118, 6, 4.3, 0, 1.20, 2.6), C(h('Roncha_mayor', 1), -110, 6, 4.9, 0, 1.25, 2.4), C(4.63, -100, 6, 5.4, 0, 1.0, 2.0)], tiembla=[(h('Roncha_mayor'), .010), (h('Roncha_mayor', 1), .050)], lento=[(h('Roncha_mayor', 1), .14)]),
        E_('Destello de campeona', 'Destello', d('Destello'), [C(0, -36, 2, 2.6, .0, .72, .15), C(.95, -44, 2, 2.7, 0, .78, .25), C(h('Destello'), -60, 4, 4.4, 0, .92, .9, 'a'), C(1.62, -74, 5, 5.4, 0, .98, 1.45)], [C(1.621, -122, 3, 3.3, .02, 1.38, 2.75), C(3.28, -134, 3, 3.1, .02, 1.40, 2.80)], est=_est('Destello', (0, h('Destello') + .35, 9))),
        E_('Aguanta la comezón... aguanta...', 'Ola_de_picazon', d('Ola_de_picazon') + .1, [C(0, -34, 4, 3.0, 0, .86, .05), C(.92, -40, 4, 3.3, 0, 1.0, .05), C(1.32, -60, 13, 6.0, 0, .72, .9, 'a'), C(1.90, -70, 13, 7.0, 0, .70, 1.5), C(3.18, -78, 9, 5.8, 0, .85, 1.8)], tiembla=[(h('Ola_de_picazon'), .038)], est=_est('Ola_de_picazon', (0, h('Ola_de_picazon', 1), 9))),
        E_('Las cuatro esquinas', 'Cuatro_esquinas', d('Cuatro_esquinas') + .1, [C(0, -46, 7, 4.6, 0, .85, .2), C(.45, -52, 12, 6.4, 0, .80, 1.2), C(1.50, -58, 16, 7.6, 0, .70, 2.1), C(h('Cuatro_esquinas'), -62, 14, 6.4, 0, .85, 2.3, 'a'), C(2.6, -68, 12, 7.2, 0, 1.0, 2.2), C(3.68, -76, 8, 6.0, 0, .90, 1.7)], tiembla=[(h('Cuatro_esquinas'), .050)], lento=[(h('Cuatro_esquinas'), .16)]),
        E_('Invasión de ring', 'Invasion', d('Invasion'), [C(0, -34, 5, 3.6, .0, .95, .05), C(.60, -44, 6, 4.0, 0, .90, .30), C(1.45, -66, 10, 5.8, 0, .72, 1.5), C(1.95, -76, 7, 5.0, 0, .80, 2.0)], [C(1.951, -122, 5, 3.6, 0, .92, 2.5), C(2.85, -128, 5, 3.4, 0, .90, 2.5), C(3.4, -112, 8, 5.4, 0, .80, 1.7), C(4.28, -104, 7, 5.2, 0, .85, 1.5)], tiembla=[(h('Invasion'), .012)], est=_est('Invasion', (0, h('Invasion') + .05, 2.95))),
        E_('Definitivo: la caída del siglo', 'Caida_del_siglo', d('Caida_del_siglo') + .1, [C(0, -46, 4, 4.4, 0, 1.0, .3), C(.95, -50, 3, 4.8, 0, .95, .4), C(1.30, -54, 10, 6.6, 0, .95, .8), C(3.30, -60, 13, 8.8, 0, 1.05, 1.1), C(h('Caida_del_siglo'), -62, 13, 9.0, 0, 1.0, 1.2), C(4.5, -66, 12, 9.0, 0, .95, 1.6)], [C(4.501, -34, 7, 3.6, -.05, .60, .05), C(5.6, -28, 6, 3.3, -.08, .58, .05), C(6.1, -28, 6, 3.7, -.05, .80, 0), C(7.68, -26, 5, 3.6, 0, .80, .05)], tiembla=[(1.0, .026), (h('Caida_del_siglo'), .110), (h('Caida_del_siglo') + .18, .045), (6.08, .016)], lento=[(h('Caida_del_siglo'), .20)], luz=LUNA, est=_est('Caida_del_siglo', (0, h('Caida_del_siglo') + .1, 4.5))),
        E_('Con poca vida... ¡RELEVO!', 'Relevo', d('Relevo'), [C(0, -26, 4, 2.9, -.08, .92, .05), C(.72, -28, 4, 3.3, -.10, 1.14, .05), C(1.20, -40, 6, 4.5, 0, .98, .40), C(2.10, -56, 7, 5.6, 0, .85, 1.1), C(h('Relevo'), -76, 7, 6.8, 0, .95, 2.2, 'a'), C(3.0, -66, 8, 8.2, 0, 1.15, 2.4), C(4.05, -46, 6, 6.2, 0, 1.15, .9)], [C(4.051, -30, 4, 3.8, 0, 1.05, .10), C(5.88, -22, 4, 3.0, 0, .92, .10)], tiembla=[(h('Relevo'), .014), (h('Relevo', 1), .055)], lento=[(h('Relevo'), .10), (h('Relevo', 1), .14)], est=_est('Relevo', (0, h('Relevo', 1), 4.0))),
    ]
    from pulga_clips import CLIPS as CV
    DV = dict((n, d_) for n, d_, _ in CV); v = lambda c: DV[c] - .02
    B = [
        E_('La Picazón y Roncha, que hace años espera el relevo', 'Idle_loop', 5.6, [C(0, 30, 5, 4.4, .0, .82, 0), C(3.0, -24, 4, 2.9, -.03, .90, .02), C(5.6, -26, 4, 3.0, 0, .84, .02)], titulo=True),
        E_('Entra al ring aunque no haya ring', 'Caminar_loop', 3.6, [C(0, -80, 4, 4.0, 0, .74, 0), C(3.6, -50, 4, 3.7, 0, .78, 0)], vel=.80, z0=-1.2),
        E_('No corre: rebota', 'Correr_loop', 2.1, [C(0, -84, 5, 5.6, 0, .95, 0), C(2.1, -70, 5, 5.2, 0, .95, 0)], vel=3.4, z0=-3.2),
        E_('Cuatro bíceps, cuatro besos', 'Posa', v('Posa'), [C(0, -22, 4, 3.4, 0, .82, .02), C(1.0, -12, 4, 2.9, 0, .90, .05), C(2.9, -16, 4, 2.7, -.08, .94, .05), C(3.9, -18, 4, 2.7, -.05, .95, .05), C(5.33, -22, 4, 3.3, 0, .85, .02)]),
        E_('¡Por fin el relevo! ...para ella misma', 'Relevo_sola', v('Relevo_sola'), [C(0, -26, 4, 3.0, -.02, .90, .02), C(1.4, -24, 4, 2.4, -.14, .96, .05), C(2.2, -24, 4, 2.6, -.06, .95, .05), C(3.58, -24, 4, 2.7, -.08, .93, .04)], tiembla=[(1.72, .010)]),
        E_('Hasta a las pulgas les pica', 'Se_rasca', v('Se_rasca'), [C(0, -26, 4, 3.4, 0, .84, .02), C(.9, -30, 6, 3.2, 0, .66, .02), C(2.5, -30, 7, 3.2, 0, .60, .10), C(3.1, -24, 8, 2.9, .02, .52, .22), C(4.38, -26, 5, 3.4, 0, .82, .02)]),
        E_('Le tiene terror a los peines', 'Peine', v('Peine'), [C(0, -16, 5, 3.8, -.16, .70, .10), C(1.5, -16, 5, 4.0, -.18, .92, .10), C(2.2, -14, 6, 4.0, -.22, .74, .10), C(3.05, -16, 5, 3.8, -.18, .74, .08), C(4.88, -18, 5, 3.4, -.08, .80, .04)], tiembla=[(1.92, .012), (3.12, .022)]),
        E_('La máscara se lava a mano (y nadie mira)', 'Lava_la_mascara', v('Lava_la_mascara'), [C(0, -14, 4, 3.2, 0, .90, .02), C(1.7, -14, 4, 3.0, 0, .95, .05), C(3.9, -12, 3, 2.6, -.03, 1.08, .05), C(4.9, -14, 4, 2.7, 0, 1.02, .05), C(6.2, -14, 4, 3.2, 0, .92, .02), C(7.98, -20, 4, 3.0, 0, .92, .02)]),
        E_('Entrena con Roncha de pesa. Uno, dos, uno, dos...', 'Entrena', v('Entrena'), [C(0, -44, 5, 3.8, 0, .72, 0), C(1.0, -56, 7, 3.6, 0, .50, .05), C(3.3, -44, 7, 3.6, 0, .52, .08), C(4.0, -36, 4, 4.4, 0, .85, 0), C(5.78, -26, 4, 3.3, 0, .84, .02)], tiembla=[(4.42, .012)]),
        E_('Un autógrafo para la afición', 'Firma', v('Firma'), [C(0, -20, 4, 3.0, 0, .88, .05), C(1.5, -14, 5, 2.3, 0, .92, .20), C(3.3, -12, 4, 2.3, 0, .96, .20), C(4.2, -10, 3, 2.9, 0, .96, .15), C(5.38, -20, 4, 3.0, 0, .88, .05)]),
        E_('¡Campeona otra vez!', 'Victoria', v('Victoria'), [C(0, -20, 4, 3.6, 0, .86, .02), C(1.1, -18, 3, 4.2, 0, 1.05, .02), C(2.4, -18, 4, 4.0, -.05, .95, .05), C(3.1, -18, 7, 3.3, -.20, .62, .18), C(4.2, -18, 7, 3.2, -.20, .60, .18), C(4.98, -20, 4, 3.4, -.02, .84, .04)], tiembla=[(3.46, .010)]),
        E_('Un golpe fuerte la tumba... un segundo', 'Golpe_fuerte', v('Golpe_fuerte') + .3, [C(0, -60, 5, 4.4, 0, .72, -.05), C(1.88, -46, 5, 4.0, 0, .80, 0)], tiembla=[(.04, .024), (.53, .020)]),
        E_('Ve estrellitas', 'Aturdido_loop', 1.8, [C(0, -24, 4, 3.2, 0, .92, .02), C(1.8, -8, 4, 3.0, 0, .94, .02)]),
        E_('Nunca le han contado hasta tres. Ni dormida', 'Duerme_loop', 6.0, [C(0, -34, 6, 3.5, .02, .55, .05), C(3.0, -28, 6, 2.7, .0, .62, .05), C(6.0, -24, 6, 2.8, .0, .62, .05)], luz=lambda t: .74),
        E_('Uno... dos... El tres, Roncha no lo dice', 'Muerte', v('Muerte'), [C(0, -34, 5, 3.9, 0, .78, .0), C(1.4, -28, 8, 4.0, -.05, .50, .0), C(2.6, -24, 11, 3.2, -.10, .34, .05), C(4.2, -22, 11, 2.8, -.14, .32, .05), C(5.7, -22, 11, 2.6, -.18, .30, .05), C(6.9, -22, 11, 3.0, -.05, .38, .05), C(8.4, -20, 10, 2.6, -.02, .44, .02), C(9.78, -24, 12, 4.2, 0, .55, 0)], tiembla=[(.04, .016), (1.42, .030)], apaga=.9, luz=lambda t: 1 - .20*sube(t, 6.8, 8.6)),
    ]
    return dict(ataques=A, vida=B)

# ------------------------------------------------------------------------------ rodaje
_CAMPO = None
class Rodaje:
    def __init__(s, video, i, e=None):
        global _CAMPO
        os.makedirs(OUT, exist_ok=True); s.i, s.e, s.a = i, e or guiones()[video][i], Escena(GLB); s.st = Estudio(W, H, ss=2, R=2048); s.st.sin_sombra = .6; c = s.e['clip']; s.dur = s.a.duracion(c); s.loop = c.endswith('_loop'); s.gira = s.e.get('gira', i % 2 == 1)
        s.sim = Sim(s.a, efectos(c), fps=FPS); s.sim.fijar(c); s.sim.suelo = .004; s.amb = Sim(s.a, ambiente(), fps=FPS); s.amb.fijar(c); s.amb.suelo = -9; s.riv = K.RIVAL.get(c) if s.e.get('rival', video == 'ataques') else None; s.g = K.jugador() if s.riv else None
        _CAMPO = _CAMPO or Pantano(); s.vel, s.z0 = s.e.get('vel', 0), s.e.get('z0', 0.0); s.ini = [q[0][0] for q in s.e['tomas']]; fin = s.ini[1:] + [s.e['dur']]; s.fondos = []; s.masas = []
        for i_, (a_, b_) in enumerate(zip(s.ini, fin)):          # cada toma esconde la utilería que le tapa la vista
            L = [s.cam(t)[0] for t in np.linspace(a_, b_ - .02, 9)]; g0 = float(np.median([math.degrees(q['giro']) for q in L])); ojos = [(camara(**q)[0], q['foco']) for q in L]; ent = []
            for k, (f_, R, q) in enumerate(_CAMPO.P):
                if q in SOLO_SI and q not in s.e.get('extra', ()): continue
                p = R[:3, 3]*np.array([-1, 1, -1]) + np.array([0, 0, 2*CENTRO[1]]) if s.gira else R[:3, 3]
                if k > 1 and q not in SOLO_SI and any(_tapa(p, o, c_, ANCHOS.get(q, .8)*np.linalg.norm(R[:3, 0]), 1.9) for o, c_ in ojos): continue
                T = _CAMPO._t(s.st, k, LUZ_FONDO)
                if s.gira and q != 'carril': T = (T[0]*np.array([-1, 1, -1]) + np.array([0, 0, 2*CENTRO[1]]), *T[1:])          # media vuelta: la misma isla con otro fondo
                x = T[0].reshape(-1, 3); ce = (x.min(0) + x.max(0))/2; ent.append((fija(T), ce, float(np.linalg.norm(x - ce, axis=1).max()), k))
            s.fondos.append((g0, ent))
        p = letra(27, 600); t = f'{i + 1:02d}'; d = ImageDraw.Draw(Image.new('L', (4, 4))); w1, w2 = d.textlength(t, font=letra(24, 800)), d.textlength(s.e['texto'], font=p); w, h = int(w1 + w2 + 62), 48; k = 4; s.R = Image.new('RGBA', (w, h), (22, 34, 40, 0)); ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=226); s.R.putalpha(ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(s.R); d.text((22, h/2), t, font=letra(24, 800), fill=(*ORO, 255), anchor='lm'); d.text((22 + w1 + 16, h/2), s.e['texto'], font=p, fill=(*CLARO, 255), anchor='lm'); s.R = np.array(s.R)
        T = Image.new('RGBA', (1000, 74), (242, 238, 252, 0)); f = letra(48, 900); d = ImageDraw.Draw(T); w1 = d.textlength('Nv 17', font=f)
        for dx, dy, c1, c2 in ((2, 3, (14, 26, 28, 200), (14, 26, 28, 200)), (0, 0, (*ORO, 255), (*CLARO, 255))): d.text((2 + dx, 4 + dy), 'Nv 17', font=f, fill=c1); d.text((2 + w1 + 24 + dx, 4 + dy), 'PULGA LUCHADORA', font=f, fill=c2)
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
        e = s.e; t = s.reloj(tv); g0, ent = s.fondos[s.toma(t)]; tc = t % s.dur if s.loop else min(s.dur, max(0, t)); T = []; av = s.z0 + s.vel*t if s.vel else 0.0; c, g = s.cam(t); f = np.asarray(c['foco'], float); cm = camara(**c)
        q = s.st.sobre_piso(s.st.triangulos(s.a, s.a.pose(e['clip'], tc), ocultar=e.get('sin', ()), **LUZ_JUEGO)); T.append((q[0] + np.array([0, ALTO, av]), *q[1:]))
        if s.riv: T += [(q[0] + np.array([0, ALTO, 0]), *q[1:]) for q in (s.st.sobre_piso(s.g.tris(s.st, P)) for P in s.riv(tc))]
        pos, r, u, fw = cm; th = math.tan(math.radians(FOV/2)); tw = th*W/H; nh, nw = 1/math.hypot(1, th), 1/math.hypot(1, tw); ra = 2.6 if c['distancia'] < 4.0 else (4.8 if c['distancia'] > 6.0 else 3.6)
        for Q, ce, R_, k in ent:          # solo lo que se ve, o lo que alcanza a tirar sombra en el cuadro
            d = ce - pos; z = float(d @ fw); ve = z > -R_ and abs(float(d @ r))*nw < z*tw*nw + R_ and abs(float(d @ u))*nh < z*th*nh + R_
            if k < 2 or ve or np.linalg.norm((ce - f)[[0, 2]]) < R_ + ra: T.append(Q)
        kl = e['luz'](t) if 'luz' in e else 1.0; P, pl = s.sim.particulas(tc if s.loop else t); P2, pl2 = s.amb.particulas(t + 20.0 + 7.3*s.i); P2 = despeja(P2, pos, fw)
        P = mueve(P, av); pl = mueve(pl, av, True)
        U = s.st.dibujar(T, cm, fov=FOV, amb=anochecer(g0, k=kl), luces=s.sim.luces(t), particulas=junta_p(P, P2), planos=(pl or []) + (pl2 or []), centro=(f[0], max(.5, f[1]*.7), f[2]), radio=ra, vineta=.22, glow=1.0); D = s.largo()
        if not letrero: return U
        if e.get('titulo'): pega(U, s.Tt, 32, 26, 1 - sube(tv, D - .45, D - .05))
        pega(U, s.R, 30, H - 30 - s.R.shape[0], (1.0 if s.i == 0 else sube(tv, -.05, .11))*(1 - sube(tv, D - .12, D))); y = H - 30 - 48
        for R_, a, b in s.F:
            al = sube(t, a, a + .10)*(1 - sube(t, min(b, s.reloj(D) - .12), min(b, s.reloj(D) - .12) + .12))
            if al > 0: k = 1 + .22*campana(t, a + .07, .07); im = R_ if k < 1.01 else cv2.resize(R_, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); x0, y0 = W - 30 - (R_.shape[1] + im.shape[1])//2, y - (im.shape[0] - R_.shape[0])//2; x0 = min(x0, W - im.shape[1]); pega(U, im, max(0, x0), y0, al); y -= 58
        if e.get('apaga') and tv > D - e['apaga']: U = cv2.convertScaleAbs(U, alpha=max(0.0, 1 - sube(tv, D - e['apaga'], D - .08)))
        return U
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
    G = guiones()[video]; J = sorted([(video, i) for i in (cuales if cuales is not None else range(len(G)))], key=lambda q: -cuadros_de(G[q[1]])); Pantano(); K.jugador()
    with mp.get_context('fork').Pool(n, maxtasksperchild=1) as p:
        for v, i in p.imap_unordered(_escena_entera, J, 1): print('lista', v, i, flush=True)
def _mira(a): v, i, ts, w, h = a; r = Rodaje(v, i); return i, [Image.fromarray(r.cuadro(t)).resize((w, h), Image.LANCZOS) for t in ts]
def mirar(video, n, salida, cuales=None, w=480, h=270, tramos=None):
    G = guiones()[video]; L = cuales if cuales is not None else list(range(len(G))); J = []; Pantano(); K.jugador()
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
    elif a[0] == 'junta': import pulga_sonido; pulga_sonido.junta(a[1], a[2])
