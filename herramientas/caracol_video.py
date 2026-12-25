"""Videos del Caracol ermitaño en el Pantano Pulga: uno con sus ataques (el gato del juego los recibe) y otro con su personalidad.

Uso: python3 herramientas/caracol_video.py mirar <ataques|vida> 6 salida.jpg [escenas] [t0,t1]    cuadros chicos de cada escena
     python3 herramientas/caracol_video.py prueba <video> <escena> 0.5,1.2 salida.jpg
     python3 herramientas/caracol_video.py rodar <video> [escenas] | junta <video> salida.mp4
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
import caracol_ataques as K, caracol_tabla as TB
from caracol_pantano import Pantano, anochecer, ANCHOS, SOLO_SI, CENTRO
from piloto_campo import _tapa
GLB = os.environ.get('CARACOL', os.path.join(RAIZ, 'arte3d/pruebas/caracol/Caracol_ermitano.glb')); OUT = os.environ.get('SALIDA', '/tmp/caracol_video'); W, H, FPS, FOV, TAU = 1280, 720, 30, 30.0, 2*math.pi
LUZ_FONDO = dict(ganancia=1.12, emision=1.0); ALTO = .0225          # el barro de la isla está un poco más arriba que el agua
# ------------------------------------------------------------------------------ partículas: café = barro, oro = campana, verde agua = fatuo y silencio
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
def base():
    """Lo que siempre lleva encima: el fuego fatuo que alumbra el farol."""
    f = Fx(); f += halo(nodo='Fatuo', pos=[0, .03, 0], tex='suave', tam=.46, color=[.20, 1.15, .92, .40], pulso=.12, siempre=False); f += luz(nodo='Fatuo', pos=[0, .03, 0], color=[.35, 1.0, .85], energia=.75, alcance=1.25, parpadeo=.10, siempre=False); f += emisor(nombre='chispitas', nodo='Fatuo', pos=[0, .06, 0], tex='suave', cantidad=7, vida=1.3, radio=.02, vel=[.05, .16], dir=[0, 1, 0], abre=30, turb=.10, tam=[.014, .030], curva=[[0, .3], [.3, 1], [1, .2]], rampa=FATUA, siempre=False); return f
def efectos(c):
    f = base(); G = K.GOLPES.get(c, ()); R = lambda t, i=0: K.RIVAL[c](t)[i]; cab = lambda t, dy=.30: K.cabeza_de(R(t), (0, dy, .1))
    if c == 'Farolazo': h = G[0]; p = (-.04, 1.20, 1.36); f += cola('Farol', h - .30, h + .12, 'llama', 110, .30, (.10, .24), LLAMA_F, pos=[0, -.14, 0]); f += un('fatuas', h, p, 'chispa', 34, vida=.5, radio=.05, vel=[1.2, 4.2], dir=[0, .4, 1], abre=80, grav=[0, -4, 0], amort=2, alinear=True, estira=.1, est_max=5, tam=[.045, .10], rampa=FATUA); f += fogon(h, p, .9, (.8, 2.6, 2.1)); f += luzon(h, p, (.4, 1, .85), 2.0, 2.0)
    elif c == 'Bigotazo':
        for i, h in enumerate(G): f += golpe(h, ((-1)**(i + 1)*.10, 1.12, 1.48), .8 + .4*i); f += polvo(h, (0, 0, 1.8 + .1*i), 12 + 14*i, .14)
        f += viento(G[1] - .05, G[1] + .25, (0, 1.0, 1.7), (0, .1, 1), 40, (3, 7), .35, .25)
    elif c == 'Portazo': h = G[0]; f += polvo(.50, (0, 0, -.1), 34, .40, (.8, 2.2)); f += astillas(h, (0, .60, .72), 30); f += golpe(h, (0, .72, .92), 1.3); f += polvo(h, (0, 0, .6), 40, .25, (1.2, 3.8)); f += polvo(h + .80, (0, 0, 3.25), 26, .35)
    elif c == 'Cuello_de_resorte': h = G[0]; f += golpe(h, (0, 1.02, 2.30), 1.5); f += viento(h - .05, h + .10, (0, .95, 1.0), (0, 0, 1), 90, (5, 10), .55, .22, vida=.22); f += polvo(h + .05, (0, 0, 2.7), 22, .2); f += un('anillo', h, (0, 1.02, 2.25), 'anillo', 1, vida=.30, radio=0, vel=[0, 0], tam=[1.7, 1.7], curva=[[0, .1], [1, 1]], rampa=[[0, [2.0, 1.7, 1.0, .8]], [1, [1, .7, .3, 0]]])
    elif c == 'Concha_rodante':
        a, b = G; f += polvo(.72, (-.2, 0, 0), 26, .35); f += emisor(nombre='salpica', nodo='Suela', tex='gotita', add=False, ventana=[.70, 2.68], cantidad=150, vida=.75, radio=.18, vel=[1.2, 3.6], dir=[0, .75, -1], abre=34, grav=[0, -8, 0], amort=.4, alinear=True, estira=.05, est_max=2, tam=[.030, .080], rampa=LODO, siempre=False); f += emisor(nombre='polvareda', nodo='Suela', tex='humo', add=False, ventana=[.80, 2.60], cantidad=70, vida=.7, radio=.15, vel=[.3, 1.2], dir=[0, .4, -1], abre=40, tam=[.18, .46], curva=CRECE, rampa=POLVO(.26), giro=[-1, 1], suave=.18, siempre=False)
        f += golpe(a, (0, .85, 2.0), 1.6); f += lodo(a, (0, .4, 2.1), 44, 1.1); f += polvo(a + .94, (1.25, 0, 3.0), 30, .35); f += polvo(2.86, (0, 0, 0), 24, .3)
    elif c == 'Templazo': h = G[0]; f += emisor(nombre='tiembla', nodo='Mundo', pos=[0, .05, 0], tex='humo', add=False, ventana=[.70, h - .05], cantidad=40, vida=.5, forma='anillo', anillo=[.55, .08], vel=[.2, .7], vel_radial=[.2, .8], abre=30, tam=[.10, .24], curva=CRECE, rampa=POLVO(.30), suave=.15); f += polvo(h, (0, 0, 0), 90, .55, (2.4, 6.4), (.30, .95), .48); f += lodo(h, (0, .08, .5), 60, 1.25, abre=80); f += lodo(h, (0, .08, -.5), 40, 1.1, abre=80); f += [luzon(h, (0, .5, .4), (1, .85, .6), 2.2, 3.0), onda(h, (0, .03, 0), 2.5, (.85, .68, .45), .55, .55)]; f += polvo(h + 1.06, (0, 0, 2.35), 30, .4)
    elif c == 'Campanazo': h = G[0]; f += cola('Campana', .62, h, 'suave', 90, .28, (.12, .30), [[0, [1.5, 1.0, .3, .5]], [1, [.6, .3, .05, 0]]]); f += golpe(h, (0, .55, 2.0), 1.8, (1, .8, .3)); f += [onda(h, (0, .04, 2.0), 2.0, (1, .75, .25), .9, .6), onda(h + .12, (0, .04, 2.0), 1.6, (1, .75, .25), .6, .6)]; f += polvo(h, (0, 0, 2.0), 60, .40, (1.8, 5.0), (.26, .8), .45); f += lodo(h, (0, .1, 2.0), 40, 1.1, abre=80)
    elif c == 'Coletazo': h = G[0]; f += lodo(.70, (.1, .06, -1.0), 16, .5); f += cola('Pie0', h - .22, h + .16, 'gotita', 240, .7, (.030, .085), LODO, add=False, vel=[1.6, 4.4], vel_tangente=[-3, -6], dir=[0, .55, 0], abre=60, grav=[0, -8, 0], curva=[[0, 1], [1, .8]], alinear=True, estira=.05, est_max=2, radio=.10); f += polvo(h, (0, 0, -.2), 60, .8, (1.6, 4.0), (.22, .7), .40); f += lodo(h, (0, .8, 1.32), 46, 1.0, (0, .5, 1), 50); f += golpe(h, (0, .75, 1.30), 1.0)
    elif c == 'Rastro_de_baba': f += un('escupe', .32, (0, .12, .62), 'gota', 26, add=False, vida=.6, radio=.06, vel=[.6, 1.8], abre=70, grav=[0, -7, 0], tam=[.03, .07], rampa=BABA_); f += cola('Pie5', 1.0, 2.62, 'gota', 200, .55, (.030, .075), BABA_, add=False, vel=[.7, 2.4], dir=[0, 1, 0], abre=55, grav=[0, -7, 0], curva=[[0, 1], [1, .8]], radio=.16); f += cola('Pie2', 1.0, 2.62, 'burbuja', 70, .8, (.05, .12), BABA_, add=False, vel=[.2, .7], dir=[0, 1, 0], abre=60, grav=[0, -.6, 0], curva=[[0, .4], [.4, 1], [1, .9]], radio=.16); f += cola('Templo', 1.05, 2.55, 'trazo', 70, .26, (.05, .10), [[0, [1, 1, 1, 0]], [.3, [1.1, 1.1, 1.1, .35]], [1, [1, 1, 1, 0]]], radio=.45, vel=[.1, .3], alinear=True, estira=.3, est_max=9); f += [un('pega', 3.08 + .33*i, (.12*(-1)**i, .04, 3.12 + .07*i), 'gota', 14, add=False, vida=.5, radio=.05, vel=[.5, 1.5], abre=60, grav=[0, -6, 0], tam=[.025, .06], rampa=BABA_) for i in range(3)]
    elif c == 'Shhh':
        h = G[0]; f += emisor(nombre='soplo', nodo='Mundo', pos=[0, .90, .84], tex='suave', ventana=[1.02, 1.42], cantidad=130, vida=.62, radio=.05, vel=[3.0, 4.6], dir=[0, .06, 1], abre=13, amort=.5, tam=[.05, .13], curva=[[0, .4], [.3, 1], [1, .4]], rampa=VIOL); f += emisor(nombre='mudez', nodo='Mundo', pos=[0, 1.55, 2.95], tex='suave', ventana=[h, 2.70], cantidad=40, vida=1.1, forma='esfera', radio=.42, vel=[.02, .10], abre=180, tam=[.022, .050], curva=[[0, .2], [.4, 1], [1, .2]], rampa=VIOL)
        f += halo(nodo='Mundo', pos=[0, 1.52, 2.93], tex='burbuja', tam=1.35, color=[1.1, .95, 1.6, .55], pulso=.03, ventana=[h, 2.72], curva_t=[[h, 0], [h + .15, 1], [2.55, 1], [2.72, 0]])
    elif c == 'Fuegos_fatuos':
        for i, h in enumerate(G): p = ((-1)**i*.07, 1.02 + .10*(i % 3), 2.52); f += cola(f'FxFat{i}', .45, h, 'llama', 60, .45, (.12, .26), LLAMA_F, grav=[0, .8, 0], radio=.05, umbral=.05); f += halo(nodo=f'FxFat{i}', tex='suave', tam=.55, color=[.15, .9, .72, .42], siempre=False, umbral=.05); f += un('estalla', h, p, 'llama', 30, vida=.45, radio=.06, vel=[.8, 2.4], abre=180, amort=2.4, grav=[0, 1.0, 0], tam=[.14, .30], curva=[[0, .5], [.2, 1], [1, .2]], rampa=LLAMA_F, giro=[-2, 2]); f += fogon(h, p, .7, (.6, 2.4, 1.9)); f += luzon(h, p, (.35, 1, .85), 1.8, 2.0)
        f += emisor(nombre='arde', nodo='Mundo', pos=[0, .60, 2.95], tex='llama', ventana=[1.95, 3.50], cantidad=230, vida=.62, forma='caja', caja=[.40, .50, .34], vel=[.3, .8], abre=20, grav=[0, 1.6, 0], tam=[.18, .42], curva=[[0, .5], [.2, 1], [.7, .7], [1, .2]], rampa=LLAMA_F, giro=[-1, 1]); f += luz(nodo='Mundo', pos=[0, .8, 2.9], color=[.35, 1, .85], energia=1.4, alcance=1.8, parpadeo=.25, ventana=[2.1, 3.45], curva_t=[[2.1, 0], [2.3, 1], [3.3, 1], [3.45, 0]])
    elif c == 'Burbujas_de_pantano':
        for a in (.34, .62, .90): f += polvo(a, (.40, 0, .72), 10, .08, (.5, 1.6), (.14, .34)); f += lodo(a, (.40, .05, .72), 8, .5)
        f += emisor(nombre='hierve', nodo='Mundo', pos=[0, .05, 2.42], tex='burbuja', add=False, ventana=[.55, 2.15], cantidad=60, vida=.7, forma='caja', caja=[.85, .02, .80], vel=[.15, .5], abre=20, tam=[.06, .14], curva=[[0, .2], [.7, 1], [1, 1.1]], rampa=[[0, [.70, .95, .45, 0]], [.15, [.75, 1, .5, .9]], [.95, [.75, 1, .5, .8]], [1, [.8, 1, .6, 0]]])
        for (x, z, r), h in zip(K._BUR, G): f += un('revienta', h, (x, r, z), 'gotita', 14 + 60*r, add=False, vida=.7, radio=r*.7, vel=[.9, 2.4 + 3*r], dir=[0, .8, 0], abre=85, grav=[0, -7, 0], tam=[.030, .080], rampa=[[0, [.62, .86, .30, 1]], [.8, [.45, .62, .22, 1]], [1, [.4, .55, .2, 0]]]); f += lodo(h, (x, .05, z), 10 + 50*r, .7 + r); f += un('vapor', h, (x, .3, z), 'humo', 10 + 20*r, add=False, vida=1.3, radio=.2, vel=[.2, .8], abre=180, amort=1.6, tam=[.30, .70], curva=CRECE, rampa=VENENO, giro=[-1, 1], suave=.2)
        f += emisor(nombre='mal', nodo='Mundo', pos=[0, 1.0, 2.45], tex='burbuja', add=False, ventana=[2.6, 3.65], cantidad=18, vida=.9, forma='caja', caja=[.30, .30, .25], vel=[.25, .55], dir=[0, 1, 0], abre=20, tam=[.05, .11], curva=[[0, .3], [.6, 1], [1, 1.1]], rampa=[[0, [.66, .95, .35, 0]], [.2, [.66, .95, .35, .85]], [1, [.7, 1, .4, 0]]])
    elif c == 'Lluvia_de_un_siglo':
        for (x, z), h in zip(K._GOT, G): y = 1.75 if (x, z) == K._GOT[8] else .06; f += un('salpicon', h, (x, y, z), 'gota', 44, add=False, vida=.75, radio=.10, vel=[1.4, 4.0], dir=[0, 1, 0], abre=62, grav=[0, -8.5, 0], amort=.5, alinear=True, estira=.05, est_max=2, tam=[.035, .085], rampa=AGUA); f += un('onda_agua', h, (x, .035, z), 'anillo', 2, add=False, plano=True, vida=.8, radio=.05, vel=[0, 0], tam=[.9, 1.3], curva=[[0, .1], [1, 1.2]], rampa=[[0, [.80, .95, 1, .7]], [1, [.8, .95, 1, 0]]]); f += un('rocio', h, (x, y + .1, z), 'humo', 8, add=False, vida=.8, radio=.12, vel=[.3, 1.0], abre=180, amort=2, tam=[.25, .55], curva=CRECE, rampa=[[0, [.85, .95, 1, 0]], [.15, [.85, .95, 1, .30]], [1, [.9, .97, 1, 0]]], suave=.2)
        f += emisor(nombre='gotea', nodo='Mundo', pos=[-.30, 1.35, 2.52], tex='gota', add=False, ventana=[G[8] + .1, 4.55], cantidad=46, vida=.55, forma='caja', caja=[.30, .22, .22], vel=[0, .15], dir=[0, -1, 0], grav=[0, -6, 0], tam=[.025, .050], rampa=AGUA); f += un('sacude', G[8] + .45, (-.30, 1.5, 2.50), 'gota', 60, add=False, vida=.7, radio=.20, vel=[1.2, 3.0], dir=[0, .35, 0], abre=90, grav=[0, -7, 0], tam=[.025, .055], rampa=AGUA)
    elif c == 'Espiral_de_barro': a, b = G; p = (0, 0, 2.55); f += emisor(nombre='tiza', nodo='BigoteI12', tex='suave', ventana=[.28, 1.24], cantidad=120, vida=.9, radio=.01, vel=[0, .03], abre=180, tam=[.030, .060], curva=[[0, 1], [1, .2]], rampa=FATUA); f += emisor(nombre='gira', nodo='Mundo', pos=[0, .08, 2.55], tex='gotita', add=False, ventana=[a, b], cantidad=190, vida=.65, forma='anillo', anillo=[1.3, .5], vel=[.4, 1.6], dir=[0, 1, 0], abre=30, vel_tangente=[2.0, 4.0], vel_radial=[-1.6, -.4], grav=[0, -6, 0], tam=[.030, .080], rampa=LODO); f += polvo(a, p, 40, 1.0, (.4, 1.6)); f += lodo(b, (0, .1, 2.55), 120, 1.35, abre=48); f += polvo(b, p, 50, .5, (1.2, 3.6)); f += un('gluglu', b + .5, (0, .05, 2.55), 'burbuja', 20, add=False, vida=1.0, forma='caja', caja=[.5, .02, .5], vel=[.1, .3], abre=20, tam=[.05, .11], curva=[[0, .2], [.7, 1], [1, 1.1]], rampa=[[0, [.62, .46, .30, 0]], [.2, [.62, .46, .30, .9]], [1, [.7, .5, .35, 0]]]); f += lodo(3.42, (0, .1, 2.55), 40, .9, abre=60)
    elif c == 'Meditacion':
        fin = G[2]; f += emisor(nombre='paz', nodo='Mundo', pos=[0, .05, -.05], tex='suave', ventana=[.6, fin], cantidad=70, vida=1.7, forma='anillo', anillo=[.95, .25], vel=[.35, .8], dir=[0, 1, 0], abre=8, vel_tangente=[.4, .7], tam=[.025, .060], curva=[[0, .3], [.3, 1], [1, .2]], rampa=FATUA); f += luz(nodo='Mundo', pos=[0, .25, .1], color=[.35, 1, .8], energia=1.1, alcance=2.0, parpadeo=.06, ventana=[.6, fin], curva_t=[[.6, 0], [1.0, 1], [fin - .02, 1], [fin, 0]])
        for i, h in enumerate(G): f += golpe(h, ((-1)**i*.10, 1.02 + .06*i, .84), .9)
        f += polvo(fin + .22, (0, 0, 0), 44, .45, (1.0, 3.0))
    elif c == 'La_hora_del_silencio':
        c1, c2, c3, h = G; b_ = tuple(K.BELL)
        for i, q in enumerate((c1, c2, c3)): f += [un('campanada', q, b_, 'anillo', 2, vida=.75, radio=.02, vel=[0, 0], tam=[1.6, 2.4], curva=[[0, .1], [1, 1]], rampa=[[0, [1.8, 1.25, .45, .7]], [1, [1, .6, .2, 0]]]), luzon(q, b_, (1, .75, .35), 1.6, 2.2, .45), chispas(q, b_, 16, .6, (0, .6, 0), 120)]
        f += emisor(nombre='quietud', nodo='Mundo', pos=[0, 1.0, 1.0], tex='suave', ventana=[c3 + .3, h], cantidad=90, vida=.9, forma='esfera', radio=2.6, acel_radial=-9.0, vel=[0, .1], abre=180, tam=[.030, .070], curva=[[0, .3], [.6, 1], [1, .5]], rampa=VIOL); f += [luzon(h, (0, 1.0, .6), (.72, .62, 1.0), 6.5, 6.5, .55), luzon(h, (0, .6, 1.8), (.45, 1.0, .9), 4.0, 5.0, .45)]; f += fogon(h, (0, .95, .8), 3.0, (1.8, 1.6, 3.0), .22)
        f += [onda(h + .09*i, (0, .04 + .01*i, 0), 3.6 - .3*i, ((.75, .6, 1.4), (.35, 1.2, 1.05), (.8, .7, 1.5))[i], 1.0, .75) for i in range(3)]; f += un('estallido', h, (0, .9, .5), 'suave', 150, vida=.8, radio=.3, vel=[3.0, 8.0], dir=[0, .15, 1], abre=95, amort=2.6, tam=[.05, .14], rampa=VIOL); f += un('estallido2', h, (0, .9, .5), 'chispa', 80, vida=.7, radio=.3, vel=[3.0, 9.0], dir=[0, .2, 1], abre=90, amort=2.2, alinear=True, estira=.1, est_max=6, tam=[.05, .11], rampa=FATUA); f += polvo(h, (0, 0, 0), 130, .7, (3.0, 9.0), (.35, 1.2), .46); f += lodo(h, (0, .06, 1.2), 50, 1.2, (0, .7, .6), 70); f += polvo(h + .75, (0, 0, 4.3), 34, .4)
    elif c == 'Silencio': h, fin = G[0], 2.62; f += [chispas(q, tuple(K.BELL), 6, .4, (0, .5, 0), 120) for q in (.22, .55, .88, 1.16)]; f += emisor(nombre='grito', nodo='Mundo', pos=[0, .95, 1.0], tex='trazo', ventana=[h, fin - .08], cantidad=120, vida=.42, radio=.10, vel=[6, 12], dir=[0, .02, 1], abre=20, amort=.6, alinear=True, estira=.12, est_max=9, tam=[.05, .12], rampa=[[0, [1.3, 1.1, .8, 0]], [.2, [1.5, 1.2, .8, .55]], [1, [1, .7, .5, 0]]]); f += emisor(nombre='saliva', nodo='Mundo', pos=[0, .90, 1.02], tex='gota', add=False, ventana=[h, fin - .1], cantidad=60, vida=.8, radio=.05, vel=[2.0, 5.0], dir=[0, .30, 1], abre=24, grav=[0, -7, 0], tam=[.020, .050], rampa=AGUA); f += emisor(nombre='arrastra', nodo='Mundo', pos=[0, .06, 1.6], tex='humo', add=False, ventana=[h, fin], cantidad=130, vida=.8, forma='caja', caja=[.7, .02, .9], vel=[2.0, 5.0], dir=[0, .14, 1], abre=22, amort=1.2, tam=[.20, .60], curva=CRECE, rampa=POLVO(.34), giro=[-1, 1], suave=.2); f += emisor(nombre='hojas', nodo='Mundo', pos=[0, .5, 1.2], tex='hoja', add=False, ventana=[h, fin], cantidad=46, vida=1.4, forma='caja', caja=[1.4, .5, .8], vel=[2.4, 5.4], dir=[0, .22, 1], abre=28, grav=[0, -1.2, 0], amort=1.0, turb=.8, tam=[.06, .12], giro=[-7, 7], rampa=[[0, [.42, .56, .24, 0]], [.1, [.48, .62, .28, 1]], [.8, [.50, .55, .26, 1]], [1, [.5, .5, .25, 0]]]); f += fogon(h, (0, .95, .95), 1.6, (2.6, 1.6, .9), .2)
    # ---- personalidad
    elif c == 'Toma_te': f += emisor(nombre='vaho', nodo='FxTaza', pos=[0, .05, 0], tex='humo', add=False, cantidad=22, vida=1.1, radio=.012, vel=[.10, .22], dir=[0, 1, 0], abre=12, turb=.08, tam=[.045, .11], curva=CRECE, rampa=[[0, [.96, .98, .95, 0]], [.25, [.96, .98, .95, .34]], [1, [1, 1, 1, 0]]], suave=.05, siempre=False)
    elif c == 'Contador': f += [chispas(q, tuple(K.BELL), 14, .6, (0, .5, 0), 120) for q in (3.95,)]
    elif c == 'Se_esconde': f += polvo(.44, (0, 0, -.1), 34, .4, (.8, 2.4))
    elif c == 'Espia': f += polvo(2.66, (0, 0, .2), 16, .3, (.6, 1.8))
    elif c == 'Deslizar_loop': f += cola('Pie1', -9, 99, 'gota', 60, .5, (.030, .070), BABA_, add=False, vel=[.8, 2.2], dir=[0, .6, -1], abre=40, grav=[0, -7, 0], curva=[[0, 1], [1, .8]], radio=.2); f += cola('Templo', -9, 99, 'trazo', 46, .30, (.05, .10), [[0, [1, 1, 1, 0]], [.3, [1.1, 1.1, 1.1, .32]], [1, [1, 1, 1, 0]]], radio=.55, vel=[4, 7], dir=[0, 0, -1], abre=4, alinear=True, estira=.12, est_max=9)
    elif c == 'Golpe_fuerte': f += golpe(.03, (0, 1.0, .72), 1.2); f += polvo(.62, (0, 0, .1), 40, .45, (1, 3))
    elif c == 'Golpe': f += golpe(.03, (0, 1.0, .72), .8)
    elif c == 'Muerte': f += golpe(.03, (0, 1.0, .72), 1.2); f += polvo(3.12, (0, 0, -.1), 60, .5, (1.0, 3.2), (.25, .75), .42); f += polvo(2.55, (.4, 0, .8), 12, .1); f += emisor(nombre='paz', nodo='Mundo', pos=[0, .8, .2], tex='suave', ventana=[6.9, 12], cantidad=26, vida=2.6, forma='esfera', radio=.9, vel=[.05, .16], dir=[0, 1, 0], abre=40, turb=.2, tam=[.025, .050], curva=[[0, .2], [.4, 1], [1, .2]], rampa=[[0, [1.8, 1.6, .7, 0]], [.3, [2.0, 1.7, .7, .9]], [1, [1.4, 1, .4, 0]]])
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
def _hora(t):
    c1, c2, c3, h = K.GOLPES['La_hora_del_silencio']; k = 1 - .16*sube(t, c1, c1 + .1) - .18*sube(t, c2, c2 + .1) - .22*sube(t, c3, c3 + .1) - .16*sube(t, c3 + .3, c3 + .6); return k + (1.18 - k)*sube(t, h, h + .04)*(1 - sube(t, h + .1, h + .7)) + (1 - k)*sube(t, h + .1, h + 1.0)
def _est(c, *q):
    """Pastillas de estado: (cuál, segundo en que aparece, hasta)."""
    return [(TB.texto_estado(TB.DE[c]['estados'][i]), TB.color(TB.DE[c]['estados'][i]), a, b) for i, a, b in q]
def guiones():
    G = K.GOLPES; h = lambda c, i=0: G[c][i]; D = dict((n, d) for n, d, _ in K.CLIPS); d = lambda c: D[c] - .02
    A = [
        E_('El ermitaño del pantano solo pide una cosa', 'Idle_loop', 3.4, [C(0, 30, 6, 5.2, .0, .92, 0), C(3.4, -26, 5, 3.9, .08, .88, .05)], titulo=True),
        E_('¡Lo despertaste!', 'Te_vio', 2.88, [C(0, -22, 4, 3.4, 0, .98, .10), C(.55, -18, 3, 2.7, 0, 1.12, .15), C(1.25, -14, 3, 2.7, 0, 1.0, .25), C(1.75, -14, 3, 2.2, 0, .98, .30), C(2.3, -34, 5, 3.9, .05, .90, .1), C(2.88, -40, 5, 3.8, .05, .90, .1)]),
        E_('Farolazo', 'Farolazo', d('Farolazo') + .25, [C(0, -70, 6, 5.0, 0, .90, .72), C(h('Farolazo'), -76, 5, 4.4, 0, .98, .92), C(1.95, -72, 6, 5.0, 0, .90, .85)], tiembla=[(h('Farolazo'), .014)]),
        E_('Bigotazo doble: de ida y de vuelta', 'Bigotazo', d('Bigotazo'), [C(0, -72, 8, 5.2, 0, .92, .85), C(1.3, -82, 7, 5.0, 0, .95, 1.05), C(2.45, -78, 7, 6.0, 0, .88, 1.55)], tiembla=[(h('Bigotazo'), .010), (h('Bigotazo', 1), .020)], lento=[(h('Bigotazo', 1), .10)], est=_est('Bigotazo', (0, h('Bigotazo', 1), 9))),
        E_('¿Se escondió? Acércate a mirar...', 'Portazo', d('Portazo'), [C(0, -72, 6, 5.0, 0, .86, .62), C(1.05, -96, 5, 4.6, 0, .86, .68), C(1.52, -102, 4, 4.1, 0, .86, .72), C(1.80, -82, 6, 6.4, 0, 1.05, 1.55, 'd'), C(3.45, -74, 6, 6.2, 0, .85, 1.6)], tiembla=[(.50, .010), (h('Portazo'), .040), (h('Portazo') + .8, .012)], lento=[(h('Portazo'), .14)], est=_est('Portazo', (0, h('Portazo'), 9))),
        E_('Cuello de resorte', 'Cuello_de_resorte', d('Cuello_de_resorte'), [C(0, -72, 6, 5.4, 0, .86, 1.0), C(1.10, -76, 5, 4.6, 0, .84, 1.0), C(h('Cuello_de_resorte'), -82, 5, 5.0, 0, .92, 1.45, 'a'), C(1.75, -84, 5, 5.6, 0, .95, 1.6), C(2.95, -80, 6, 6.0, 0, .92, 1.6)], tiembla=[(h('Cuello_de_resorte'), .034)], lento=[(h('Cuello_de_resorte'), .16)], est=_est('Cuello_de_resorte', (0, h('Cuello_de_resorte'), 9))),
        E_('Concha rodante (y Ratito, en el circo)', 'Concha_rodante', d('Concha_rodante'), [C(0, -66, 6, 4.8, 0, .74, .35), C(1.05, -72, 7, 4.8, 0, .72, .55), C(1.95, -68, 10, 7.6, .1, .95, 2.2), C(2.85, -62, 8, 6.0, 0, .78, 1.0)], [C(3.02, -30, 5, 3.9, .02, .86, .1), C(5.0, -20, 4, 3.4, .02, .92, .1)], tiembla=[(.70, .012), (h('Concha_rodante'), .030)], lento=[(h('Concha_rodante'), .12)], est=_est('Concha_rodante', (0, h('Concha_rodante'), 3.0), (1, 1.9, 3.0))),
        E_('Templazo: deja caer la casa', 'Templazo', d('Templazo'), [C(0, -60, 6, 5.4, 0, .98, .65), C(1.35, -66, 3, 5.0, 0, 1.08, .75), C(1.60, -70, 9, 7.0, 0, 1.20, 1.05, 'd'), C(3.35, -62, 7, 6.4, 0, .95, 1.05)], tiembla=[(h('Templazo'), .070), (h('Templazo') + .15, .024)], lento=[(h('Templazo'), .16)], est=_est('Templazo', (0, h('Templazo') + .05, 9))),
        E_('Campanazo', 'Campanazo', d('Campanazo'), [C(0, -58, 5, 5.2, 0, 1.08, .55), C(1.45, -68, 4, 5.8, 0, 1.18, .85), C(h('Campanazo'), -74, 8, 5.0, 0, .85, 1.45, 'a'), C(2.30, -76, 8, 4.9, 0, .82, 1.5)], [C(2.301, -118, 7, 3.7, 0, .75, 2.0), C(3.85, -128, 6, 3.5, 0, 1.02, 2.0)], tiembla=[(h('Campanazo'), .060), (h('Campanazo') + .12, .022)], lento=[(h('Campanazo'), .16)], est=_est('Campanazo', (0, h('Campanazo') + .35, 9))),
        E_('Coletazo de barro', 'Coletazo', d('Coletazo') + .2, [C(0, -64, 9, 5.2, 0, .84, .55), C(1.1, -72, 10, 5.4, 0, .84, .65), C(1.44, -76, 9, 5.6, 0, .9, 1.0)], [C(1.441, -126, 4, 3.0, .02, 1.36, 2.15), C(2.85, -136, 4, 2.7, .02, 1.42, 2.28)], tiembla=[(h('Coletazo'), .030)], lento=[(h('Coletazo'), .12)], est=_est('Coletazo', (0, h('Coletazo') + .3, 9))),
        E_('Sobre su propia baba es un rayo', 'Rastro_de_baba', d('Rastro_de_baba'), [C(0, -58, 9, 5.4, 0, .80, .7), C(1.0, -62, 17, 7.6, 0, .55, 1.65), C(2.6, -62, 19, 7.4, 0, .50, 1.65), C(4.05, -84, 9, 6.2, 0, .85, 1.75)], est=_est('Rastro_de_baba', (0, 2.95, 9))),
        E_('Shhh... te roba hasta la voz', 'Shhh', d('Shhh') + .35, [C(0, -56, 5, 4.2, 0, .98, .55), C(.95, -62, 4, 3.9, 0, 1.0, .75), C(1.42, -76, 5, 5.8, 0, 1.0, 1.55, 'd'), C(1.62, -78, 5, 5.8, 0, 1.0, 1.6)], [C(1.621, -124, 3, 3.2, .0, 1.45, 2.93), C(3.1, -134, 3, 3.0, .0, 1.42, 2.93)], est=_est('Shhh', (0, h('Shhh') + .2, 9))),
        E_('Fuegos fatuos: vienen con los primos', 'Fuegos_fatuos', d('Fuegos_fatuos'), [C(0, -54, 4, 4.3, .06, 1.18, .35), C(1.2, -64, 4, 5.4, 0, 1.18, 1.0), C(1.75, -76, 5, 6.0, 0, 1.12, 1.6), C(3.75, -84, 6, 5.2, 0, 1.0, 2.1)], tiembla=[(q, .010) for q in G['Fuegos_fatuos']], est=_est('Fuegos_fatuos', (0, G['Fuegos_fatuos'][3], 9))),
        E_('Burbujas de pantano', 'Burbujas_de_pantano', d('Burbujas_de_pantano') + .1, [C(0, -62, 8, 5.4, 0, .85, 1.0), C(1.4, -68, 10, 5.9, 0, .80, 1.6), C(2.45, -74, 8, 6.0, 0, 1.0, 1.9)], [C(2.46, -122, 6, 3.6, 0, 1.0, 2.5), C(3.75, -132, 5, 3.3, 0, 1.0, 2.5)], tiembla=[(.34, .008), (.62, .008), (.90, .010), (h('Burbujas_de_pantano', 4), .034)], lento=[(h('Burbujas_de_pantano', 4), .10)], est=_est('Burbujas_de_pantano', (0, h('Burbujas_de_pantano', 4) + .3, 9))),
        E_('Lluvia de un siglo: gota... a... gota', 'Lluvia_de_un_siglo', d('Lluvia_de_un_siglo') + .1, [C(0, -60, 3, 5.8, 0, 1.20, .9), C(1.3, -66, 1, 6.8, 0, 1.62, 1.5), C(2.2, -72, 7, 6.6, 0, 1.18, 1.75), C(3.20, -78, 7, 5.6, -.1, 1.15, 2.0), C(3.42, -80, 6, 5.2, -.15, 1.2, 2.1)], [C(3.421, -122, 4, 3.0, -.25, 1.40, 2.55), C(4.65, -134, 4, 2.7, -.25, 1.44, 2.55)], tiembla=[(q, .009) for q in G['Lluvia_de_un_siglo'][:8]] + [(h('Lluvia_de_un_siglo', 8), .030)]),
        E_('Espiral de barro', 'Espiral_de_barro', d('Espiral_de_barro') + .1, [C(0, -54, 8, 4.6, 0, .92, .5), C(1.25, -62, 16, 6.8, 0, .62, 1.9), C(2.35, -68, 18, 6.2, 0, .62, 2.2), C(2.68, -74, 12, 5.4, 0, .66, 2.35, 'd')], [C(2.681, -120, 7, 3.6, 0, .62, 2.55), C(4.1, -132, 6, 3.5, 0, .92, 2.55)], tiembla=[(h('Espiral_de_barro', 1), .038)], lento=[(h('Espiral_de_barro', 1), .10)], est=_est('Espiral_de_barro', (0, 1.55, 2.3), (1, h('Espiral_de_barro', 1) + .1, 9))),
        E_('Medita y se cura: ¡interrúmpelo!', 'Meditacion', d('Meditacion'), [C(0, -34, 5, 4.2, .02, .98, .1), C(1.6, -44, 3, 4.5, .02, 1.16, .2), C(2.3, -70, 4, 5.2, 0, 1.12, .55), C(3.3, -78, 4, 4.6, 0, 1.08, .6), C(3.62, -64, 6, 5.2, 0, .95, .5, 'd'), C(5.35, -48, 5, 4.8, 0, .95, .45)], tiembla=[(q, .010) for q in G['Meditacion']] + [(G['Meditacion'][2] + .22, .026)], ficha=[('Se cura', '#8fe36a', .95, G['Meditacion'][2]), ('Mareado', '#ffe15a', G['Meditacion'][2] + .3, 9)]),
        E_('LA HORA DEL SILENCIO: 3... 2... 1...', 'La_hora_del_silencio', d('La_hora_del_silencio'), [C(0, -58, 5, 4.4, -.02, 1.0, .2), C(.85, -68, 3, 3.3, -.10, .86, .05), C(2.6, -64, 3, 3.6, -.05, .98, .05), C(3.0, -62, 3, 5.0, 0, 1.0, .75), C(3.70, -58, 2, 5.6, 0, 1.02, 1.05), C(4.0, -66, 10, 8.6, 0, 1.05, 1.5, 'd'), C(5.15, -60, 8, 7.2, 0, .95, 1.1)], [C(5.16, -26, 5, 3.6, .02, .96, .1), C(7.25, -16, 4, 3.2, .02, .98, .1)], tiembla=[(h('La_hora_del_silencio', 0), .010), (h('La_hora_del_silencio', 1), .012), (h('La_hora_del_silencio', 2), .014), (h('La_hora_del_silencio', 3), .085), (h('La_hora_del_silencio', 3) + .15, .034)], lento=[(h('La_hora_del_silencio', 3), .20)], luz=_hora, est=_est('La_hora_del_silencio', (0, h('La_hora_del_silencio', 3) + .1, 5.1))),
        E_('Y si no aguanta más... ¡SILENCIO!', 'Silencio', d('Silencio'), [C(0, -44, 4, 3.8, 0, 1.12, 0), C(1.45, -34, 3, 2.8, 0, 1.02, .15), C(1.75, -62, 5, 6.4, 0, 1.18, 1.3, 'd'), C(2.62, -66, 6, 7.4, 0, 1.10, 1.9)], [C(2.63, -12, 4, 3.2, 0, 1.02, .1), C(4.4, -10, 3, 2.7, 0, 1.02, .12), C(6.25, -14, 4, 3.2, .02, .98, .1)], tiembla=[(1.62 + .10*i, .022) for i in range(10)], est=_est('Silencio', (0, h('Silencio') + .1, 2.6)), apaga=.5),
    ]
    from caracol_clips import CLIPS as CV
    DV = dict((n, d_) for n, d_, _ in CV); v = lambda c: DV[c] - .02
    B = [
        E_('Siglo, el ermitaño, y Ratito, que vino por un ratito', 'Idle_loop', 4.0, [C(0, 34, 6, 5.0, .0, .92, 0), C(4.0, -28, 5, 3.7, .05, .90, .02)], titulo=True),
        E_('Camina a su propio paso...', 'Caminar_loop', 3.4, [C(0, -82, 5, 4.6, 0, .80, 0), C(3.4, -58, 5, 4.3, 0, .82, 0)], vel=.42, z0=-.6),
        E_('...salvo que tenga baba por delante', 'Deslizar_loop', 2.4, [C(0, -78, 5, 5.2, 0, .80, 0), C(2.4, -52, 5, 4.6, 0, .82, 0)], vel=2.3, z0=-2.4, extra=('carril',)),
        E_('Un día sin ruido... casi', 'Contador', v('Contador'), [C(0, -40, 5, 3.8, -.05, .90, 0), C(1.0, -58, 5, 2.7, -.16, .70, .05), C(1.9, -40, 5, 3.1, -.02, .92, .05), C(3.0, -30, 4, 3.1, 0, 1.06, .0), C(3.9, -30, 3, 3.5, 0, 1.18, -.05), C(4.9, -26, 4, 3.0, 0, 1.05, .05), C(5.6, -56, 5, 2.8, -.12, .76, .05), C(7.5, -36, 5, 3.5, 0, .90, .02)], tiembla=[(3.95, .010)]),
        E_('La hora del té', 'Toma_te', v('Toma_te'), [C(0, -26, 5, 3.6, .02, .90, .05), C(1.6, -16, 4, 2.5, .04, .96, .25), C(3.6, -14, 4, 2.2, .02, 1.0, .28), C(6.0, -24, 5, 3.3, .02, .92, .08)]),
        E_('Baila si cree que nadie lo ve', 'Baila', v('Baila'), [C(0, -24, 4, 4.0, .02, .95, 0), C(1.8, -22, 4, 3.8, .02, .98, 0), C(4.9, -16, 4, 3.8, .02, .98, 0), C(5.4, -18, 3, 3.0, .02, 1.05, .1, 'd'), C(7.2, -22, 4, 3.5, .02, .95, 0)]),
        E_('Si llega visita, se esconde', 'Se_esconde', .78, [C(0, -34, 6, 4.2, .0, .82, 0), C(.78, -32, 6, 4.0, .02, .76, 0)], tiembla=[(.44, .012)]),
        E_('...y espía. No te muevas', 'Espia', v('Espia'), [C(0, -26, 6, 3.6, .02, .70, 0), C(1.1, -18, 4, 2.3, .04, .46, .15), C(2.35, -14, 3, 1.9, .02, .44, .2), C(2.75, -20, 5, 2.9, .02, .60, .1, 'd'), C(3.5, -24, 5, 3.0, .0, .66, .05)], tiembla=[(2.64, .018)]),
        E_('Hace doce años que Ratito duerme afuera', 'Buenas_noches', v('Buenas_noches'), [C(0, -26, 6, 4.0, .02, .82, .05), C(1.5, -20, 7, 3.3, .02, .55, .2), C(3.2, -16, 8, 2.7, .02, .40, .28), C(5.4, -14, 7, 2.4, .02, .42, .25), C(6.9, -18, 7, 2.8, .02, .52, .2), C(8.3, -20, 6, 3.2, .02, .62, .15), C(9.6, -24, 5, 3.8, .02, .86, .05)], luz=lambda t: 1 - .30*pulso(t, 1.6, 2.6, 7.6, 8.4)),
        E_('Un golpe fuerte le tambalea la casa', 'Golpe_fuerte', v('Golpe_fuerte'), [C(0, -44, 6, 4.4, 0, .92, 0), C(1.4, -34, 5, 4.0, .02, .90, 0)], tiembla=[(.04, .024), (.62, .020)]),
        E_('Ve estrellitas', 'Aturdido_loop', 1.8, [C(0, -26, 4, 3.4, .02, 1.02, .05), C(1.8, -8, 4, 3.2, .02, 1.04, .05)]),
        E_('Duerme... y Ratito, encima', 'Duerme_loop', 4.0, [C(0, -30, 5, 3.6, .02, .92, .1), C(4.0, -10, 5, 2.8, .02, .98, .2)], luz=lambda t: .72),
        E_('Si le ganas, se encierra. Y por fin, un día sin ruido', 'Muerte', v('Muerte'), [C(0, -34, 6, 4.0, .02, .90, .05), C(1.6, -26, 5, 3.2, 0, .92, .1), C(2.8, -30, 6, 4.2, .02, .78, 0), C(3.9, -28, 7, 3.6, .02, .55, .1), C(5.4, -52, 6, 3.0, -.10, .52, .1), C(6.4, -62, 5, 2.3, -.20, .46, .05), C(7.3, -58, 5, 2.4, -.16, .48, .05), C(8.3, -28, 7, 2.9, .02, .42, .25), C(9.6, -22, 7, 3.1, .02, .46, .2), C(10.6, -26, 8, 4.6, .02, .74, 0)], tiembla=[(.04, .016), (3.12, .022)], apaga=.9, luz=lambda t: 1 - .22*sube(t, 7.0, 9.0)),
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
        T = Image.new('RGBA', (1000, 74), (242, 238, 252, 0)); f = letra(48, 900); d = ImageDraw.Draw(T); w1 = d.textlength('Nv 18', font=f)
        for dx, dy, c1, c2 in ((2, 3, (14, 26, 28, 200), (14, 26, 28, 200)), (0, 0, (*ORO, 255), (*CLARO, 255))): d.text((2 + dx, 4 + dy), 'Nv 18', font=f, fill=c1); d.text((2 + w1 + 24 + dx, 4 + dy), 'CARACOL ERMITAÑO', font=f, fill=c2)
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
        kl = e['luz'](t) if 'luz' in e else 1.0; P, pl = s.sim.particulas(tc if s.loop else t); P2, pl2 = s.amb.particulas(t + 20.0 + 7.3*s.i)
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
    elif a[0] == 'junta': import caracol_sonido; caracol_sonido.junta(a[1], a[2])
