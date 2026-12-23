"""Videos del Lince Comando: uno con sus ataques y otro con su personalidad. Cámara, rótulos, polvo, chispas y el campo de entrenamiento de fondo.

Uso: python3 herramientas/comando_video.py tiempos                                   saca del .glb dónde y cuándo pega cada cosa (correrlo primero y cada vez que cambie el modelo)
     python3 herramientas/comando_video.py mirar <ataques|vida> 6 salida.jpg [escenas]    cuadros chicos de cada escena
     python3 herramientas/comando_video.py prueba <video> <escena> 0.5,1.2 salida.jpg
     python3 herramientas/comando_video.py rodar <video> [escenas] | junta <video> salida.mp4
"""
import json, math, os, subprocess, sys
import multiprocessing as mp
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'espectro_elementos')); RAIZ = os.path.dirname(AQUI)
from lamina_personaje import *
from prismas import V, uni
from shinobi_poses import ks as claves, sube, pulso, campana, lim, TAU
from shinobi_video import Sim, C, E, pega, Fx, humo, chispas, fogonazo, destello, CRECE, ORO_, ROJ_
from vfx import emisor, luz, halo
from comando_campo import Campo, selva
GLB = os.environ.get('LINCE', os.path.join(RAIZ, 'arte3d/pruebas/comando/Lince_comando.glb')); REC = os.environ.get('RECLUTA', os.path.join(RAIZ, 'arte3d/pruebas/comando/Recluta_de_trapo.glb')); OUT = os.environ.get('SALIDA', '/tmp/comando_video'); W, H, FPS = 1280, 720, 30; TIEMPOS = os.path.join(OUT, 'tiempos.json'); T_ = {}
TIERRA = lambda a=.5: [[0, [.62, .50, .34, 0]], [.10, [.66, .53, .36, a]], [.5, [.72, .60, .44, a*.7]], [1, [.78, .68, .54, 0]]]
def tierra(t, p, n=26, r=.25, v=(.7, 2.4), tam=(.22, .60), a=.46, **k): return emisor(nombre='tierra', nodo='Mundo', pos=[p[0], .05, p[2]], tex='humo', add=False, ventana=[t, t + .05], una_vez=True, cantidad=n, vida=.85, forma='anillo', anillo=[r, .05], vel_radial=list(v), vel=[.1, .5], abre=25, amort=2.8, tam=list(tam), curva=CRECE, rampa=TIERRA(a), giro=[-1, 1], suave=.18, **k)
def paja(t, p, n=14, f=1.0, dir=(0, .6, 1)): return emisor(nombre='paja', nodo='Mundo', pos=list(p), tex='trazo', add=False, ventana=[t, t + .04], una_vez=True, cantidad=n, vida=.8, radio=.05, vel=[.8*f, 3.0*f], dir=list(dir), abre=80, grav=[0, -5.0, 0], amort=1.8, alinear=True, estira=.05, est_max=3, tam=[.030, .055], rampa=[[0, [.98, .82, .36, 1]], [.8, [.92, .72, .28, 1]], [1, [.9, .7, .28, 0]]])
def hojas(t, p, n=20, f=1.0, dir=(0, 1, 0), dur=.05): return emisor(nombre='hojas', nodo='Mundo', pos=list(p), tex='trazo', add=False, ventana=[t, t + dur], una_vez=dur < .1, cantidad=n, vida=1.3, radio=.25, vel=[.8*f, 2.6*f], dir=list(dir), abre=100, grav=[0, -2.2, 0], amort=2.0, turb=.5, tam=[.05, .10], giro=[-5, 5], rampa=[[0, [.36, .60, .24, 1]], [.8, [.48, .70, .28, 1]], [1, [.5, .7, .3, 0]]])

# ------------------------------------------------------------------------------ dónde y cuándo pega: se lee del modelo ya animado
def _lee(L):
    a = Escena(GLB); r = {}; ix = {q['name']: k for k, q in enumerate(a.nodos)}; es = [n for n in ix if n.startswith(('FxEstrella', 'FxOnda', 'FxPum', 'FxPaf', 'FxCrac', 'FxToc', 'FxAu', 'FxEpa', 'FxAlerta'))]
    for c in L:
        antes = {}; G, S, P = [], [], []; N = int(round(a.duracion(c)*60)) + 1
        for k in range(N):
            t = k/60; M = a.pose(c, t)
            for n in es:
                m = M[ix[n]]; s = float(np.linalg.norm(m[:3, 0])); v = s > .06
                if v and not antes.get(n) and k > 0: (S if 'Onda' in n else G if 'Estrella' in n else P).append([round(t, 3), *(round(float(x), 3) for x in m[:3, 3]), round(s, 2)] + ([n] if 'Onda' not in n and 'Estrella' not in n else []))
                antes[n] = v
        r[c] = dict(golpes=G, suelo=S, dichos=P, dura=round(float(a.duracion(c)), 3))
    return r
def lee_eventos():
    """De cada clip: [segundo, x, y, z, tamaño] de cada estallido (golpes) y de cada onda en el piso (caídas)."""
    L = sorted(Escena(GLB).anims, key=str); r = {}
    with mp.get_context('fork').Pool(4) as p: [r.update(q) for q in p.map(_lee, [L[i::12] for i in range(12)], 1)]
    return r
def tiempos():
    global T_
    if not T_: T_ = json.load(open(TIEMPOS))
    return T_
def efectos(clip, T):
    """Chispas, paja y polvo en el mismo cuadro del golpe."""
    f = Fx(); q = T[clip]; I = T['_pega'].get(clip, []); nube = clip == 'Tacle'
    for t, x, y, z, s in q['golpes']:
        if nube and 1.0 < t < 2.4: continue
        if not any(abs(t - i) < .06 for i in I): continue
        if clip in ('Te_vio', 'Pasa_revista', 'Curita', 'Saludo'): f += chispas(t, (x, y, z), 9, .5, (0, .6, .3), 90); f += fogonazo(t, (x, y, z), .28, dura=.08); continue          # en su vida diaria, apenas un brillito
        k = .75 + .30*(t >= I[-2] - .02 if len(I) > 1 else 1); tapa = x < -.15 and k < 1; f += chispas(t, (x, y, z), 8 if tapa else int(34*k), .8 + .4*k, (0, .3, .4), 80); f += fogonazo(t, (x, y, z), (.26 if tapa else .70) + .55*k*(k > 1), dura=.11); f += destello(t, (x, y, z), (1, .82, .55), (1.0 if k > 1 else .55)*k, 1.5)
        if z > .3 and clip != 'Curita': f += paja(t, (x, y, z), int(12*k), k)
    for t, x, y, z, s in q['suelo']: f += tierra(t, (x, 0, z), 34, .22, (.9, 3.0))
    for t, x, z, n in POLVO.get(clip, ()): f += tierra(t, (x, 0, z), n, .10, (.4, 1.6), (.16, .42))
    if clip == 'Emboscada': f += [hojas(2.28, (0, .6, .4), 60, 1.5, (0, 1, .4)), hojas(1.0, (0, .7, .35), 6, .4), hojas(4.62, (0, .4, .6), 16, .7)]
    elif clip == 'Salto_de_lince': f += [tierra(.52, (0, 0, 0), 40, .20, (1.2, 3.8), (.3, .8), .55), tierra(2.08, (0, 0, 1.0), 70, .35, (1.8, 5.4), (.4, 1.2), .6), chispas(2.08, (0, .2, 1.0), 80, 1.4, (0, 1, 0), 75, ROJ_), emisor(nombre='circulo', nodo='Mundo', pos=[0, .03, 1.02], tex='chispa', ventana=[1.0, 2.05], cantidad=50, vida=.5, forma='anillo', anillo=[.46, .02], vel=[.5, 1.4], abre=10, tam=[.03, .06], rampa=ROJ_)]
    elif clip == 'Furia_de_lince':
        a = I[-2]; f += [emisor(nombre='rabia', nodo='Mundo', pos=[0, .15, 0], tex='chispa', ventana=[.30, 1.05], cantidad=110, vida=.55, forma='anillo', anillo=[.42, .06], vel=[1.4, 3.6], abre=8, alinear=True, estira=.10, est_max=6, tam=[.03, .07], rampa=ROJ_), luz(nodo='Mundo', pos=[0, .7, .5], color=[1, .16, .08], energia=1.8, alcance=2.2, ventana=[.25, 2.9], curva_t=[[.25, 0], [.6, 1], [2.3, .8], [2.86, 1.3], [2.9, 0]], parpadeo=.3), tierra(.95, (0, 0, .1), 30)]
        f += [chispas(a, (0, .95, .95), 110, 1.7, (0, .2, 1), 80, ROJ_), destello(a, (0, .95, .8), (1, .2, .1), 4, 2.8, .4), paja(a, (0, .95, .95), 50, 1.6)]
    elif clip == 'Correr_loop': f += emisor(nombre='pasos', nodo='Mundo', pos=[0, .05, -.15], tex='humo', add=False, ventana=[0, 9], cantidad=46, vida=.55, radio=.10, dir=[0, .35, -1], abre=26, vel=[1.6, 3.4], amort=1.5, tam=[.14, .40], curva=CRECE, rampa=TIERRA(.36), giro=[-1, 1], suave=.2)
    return f.dic()
# polvo que levantan los pies y las caídas: clip -> (segundo, x, z, cantidad)
POLVO = dict(Rodar=((.30, 0, .1, 16), (.74, 0, 0, 22)), Flexiones=((4.86, 0, .3, 24),), Barrida_y_hachazo=((.60, .1, .3, 18),), Codo_giratorio=((.55, 0, 0, 12),), Patada_frontal=((.40, 0, .3, 10),), Te_vio=((1.02, 0, 0, 14),), Victoria=((2.40, 0, 0, 8),), Mariposa=((2.95, 0, 0, 14),))

# ------------------------------------------------------------------------------ guion
def guiones(T):
    I = T['_pega']; h = lambda c, i=0: I[c][i]; fin = lambda c: T[c]['dura'] - .02; at = lambda x, z=.45, y=.78, d=4.4, g=-58, al=6: C(x, g, al, max(4.05, d*1.06) if y > .60 else d*1.06, 0, max(.74, y - .07) if y > .70 else y - .03, z + (.14 if g > -90 else -.04)); gol = lambda c, *p, a=.012: [(h(c, i), a if i not in p else a*2.2) for i in range(len(I[c]))]
    A = [
        E('Pelea con todo el cuerpo: puños, codos, rodillas y llaves', 'Idle_loop', 2.7, C(0, 28, 5, 4.6, -.10, .90, 0), C(2.7, -20, 4, 4.0, -.10, .92, 0), titulo=True),
        E('¡Te vio!', 'Te_vio', fin('Te_vio'), C(0, -20, 4, 3.4, 0, .92, 0), C(.42, -16, 3, 2.5, 0, 1.12, .05, 'd'), C(.95, -26, 3, 3.2, 0, .92, .05), C(1.4, -40, 4, 3.7, 0, .82, .1), C(2.7, -46, 5, 3.6, 0, .82, .1)),
        E('Combo: uno, dos, codo y gancho', 'Combo_de_combate', fin('Combo_de_combate'), at(0, .50), at(.85, .56, .90, 3.5, -64, 4), at(1.25, .60, .92, 3.7, -56, 4), at(1.75, .90, .74, 4.8, -50, 7), at(2.7, .86, .76, 4.7, -46, 7), tiembla=gol('Combo_de_combate', 3), lento=[(h('Combo_de_combate', 3), .12)]),
        E('Patada frontal: lo manda a volar', 'Patada_frontal', fin('Patada_frontal'), at(0, .55), at(.60, .60, .80, 3.8, -66, 5), at(.95, 1.05, .72, 5.3, -62, 8), at(1.7, 1.24, .74, 5.3, -54, 8), at(2.6, 1.24, .76, 5.2, -50, 7), tiembla=gol('Patada_frontal', 0), lento=[(h('Patada_frontal'), .12)]),
        E('Defensa 360: bloquea y pega al mismo tiempo', 'Defensa_360', fin('Defensa_360'), at(0, .50), at(.62, .52, .92, 3.5, -62, 5), at(1.34, .52, .92, 3.4, -52, 5), at(2.06, .55, .80, 3.5, -64, 5), at(2.7, .58, .88, 3.7, -58, 5), at(3.6, .86, .72, 4.8, -52, 7), at(4.1, .86, .74, 4.7, -50, 7), tiembla=gol('Defensa_360', 5)),
        E('Lo agarra de la nuca: rodillazos', 'Rodillazos', fin('Rodillazos'), at(0, .50), at(.70, .75, .86, 3.7, -60, 5), at(1.55, .75, .86, 3.6, -68, 4), at(2.0, .88, .92, 4.8, -58, 6), at(3.1, .86, .76, 4.7, -50, 7), tiembla=gol('Rodillazos', 2), lento=[(h('Rodillazos', 2), .12)]),
        E('Codo giratorio', 'Codo_giratorio', fin('Codo_giratorio'), at(0, .45), at(.72, .55, .98, 4.0, -62, 4), at(1.2, .60, .99, 4.2, -56, 5), at(1.7, .66, .84, 4.3, -54, 6), at(2.3, .75, .70, 4.6, -52, 8), at(3.2, .60, .76, 4.4, -44, 6), tiembla=gol('Codo_giratorio', 0), lento=[(h('Codo_giratorio'), .14)]),
        E('Patada baja, patada alta', 'Patada_baja_y_alta', fin('Patada_baja_y_alta'), at(0, .50, .72), at(.55, .56, .72, 4.1, -62, 6), at(1.10, .56, .99, 4.5, -58, 5), at(1.5, .62, .97, 4.6, -55, 6), at(1.9, .72, .72, 4.6, -52, 7), at(3.0, .62, .76, 4.6, -44, 7), tiembla=gol('Patada_baja_y_alta', 1), lento=[(h('Patada_baja_y_alta', 1), .12)]),
        E('Barrida al piso... y hachazo con el talón', 'Barrida_y_hachazo', fin('Barrida_y_hachazo'), at(0, .50), at(.70, .55, .72, 4.3, -58, 8), at(1.30, .65, .84, 4.5, -62, 6), at(1.7, .70, .74, 4.6, -56, 9), at(3.3, .68, .76, 4.5, -48, 7), tiembla=gol('Barrida_y_hachazo', 1, 2), lento=[(h('Barrida_y_hachazo', 1), .12)]),
        E('La guadaña: le siega la pierna y remata', 'Guadana', fin('Guadana'), at(0, .50), at(.9, .72, .72, 3.9, -62, 6), at(1.24, .75, .62, 4.0, -58, 8), at(1.8, .80, .55, 3.7, -54, 10), at(3.1, .62, .74, 4.4, -46, 7), tiembla=gol('Guadana', 1, 2), lento=[(h('Guadana'), .14)]),
        E('Lanzamiento de cadera', 'Lanzamiento_de_cadera', fin('Lanzamiento_de_cadera'), at(0, .50), at(.90, .60, .78, 4.2, -74, 6), at(1.50, .25, .66, 4.5, -98, 8), at(2.15, .15, .55, 4.0, -118, 10), at(3.3, .20, .72, 4.2, -132, 7), tiembla=gol('Lanzamiento_de_cadera', 0, 1), lento=[(1.22, .16)]),
        E('Tacle: lo monta y no para', 'Tacle', fin('Tacle'), at(0, .50), at(.72, .75, .62, 4.4, -58, 7), at(1.2, .92, .74, 4.5, -56, 9), at(2.4, .92, .72, 4.2, -50, 10), at(3.8, .85, .72, 4.4, -44, 8), tiembla=gol('Tacle', 1)),
        E('Llave de brazo: hasta que golpea el piso', 'Llave_de_brazo', fin('Llave_de_brazo'), at(0, .45), at(.55, .45, .92, 3.7, -58, 5), at(1.35, .42, .80, 4.0, -60, 9), at(2.0, .36, .78, 3.9, -56, 10), at(3.1, .38, .78, 3.9, -48, 10), at(4.2, .36, .82, 4.2, -44, 8), tiembla=gol('Llave_de_brazo', 1, a=.007)),
        E('¿Un abrazo por la espalda? Mala idea', 'Escape_abrazo', fin('Escape_abrazo'), at(0, .05, .82, 4.1, -66, 5), at(1.1, .0, .86, 3.6, -72, 5), at(1.8, .0, .98, 4.2, -80, 5), at(2.4, -.30, .92, 4.8, -96, 6), at(2.9, -.72, .78, 5.1, -102, 7), at(3.6, -.80, .78, 5.0, -108, 7), tiembla=gol('Escape_abrazo', 3)),
        E('Lo ahorcan: arranca las manos y contraataca', 'Escape_ahorcamiento', fin('Escape_ahorcamiento'), at(0, .40, .90, 4.3), at(1.1, .42, 1.0, 4.2, -62, 4), at(1.9, .55, 1.0, 4.5, -60, 5), at(2.5, .72, .72, 4.6, -52, 7), at(3.5, .6, .76, 4.6, -46, 7), tiembla=gol('Escape_ahorcamiento', 2)),
        E('Desarme: parte el palo y lo tumba con un dedo', 'Desarme', fin('Desarme'), at(0, .50, .86, 4.4), at(.62, .50, .92, 3.7, -60, 5), at(1.35, .42, .90, 4.0, -48, 5), at(2.05, .40, 1.02, 4.2, -42, 5), at(2.6, .40, 1.0, 4.2, -40, 5), at(3.0, .30, .92, 4.1, -42, 5), at(3.60, .20, .94, 3.9, -42, 5), at(4.10, .52, .84, 4.7, -46, 6), at(4.8, .52, .86, 4.6, -44, 6), tiembla=gol('Desarme', 1)),
        E('Emboscada: ese arbusto no era un arbusto', 'Emboscada', fin('Emboscada'), at(0, .55, .62, 4.9, -55, 7), at(1.2, .55, .62, 4.4, -55, 6), at(2.0, .50, .66, 4.2, -55, 6), at(2.5, .45, .94, 4.7, -56, 6), at(3.9, .42, .90, 4.3, -58, 6), at(4.3, .50, 1.12, 5.0, -56, 5), at(4.9, .52, .82, 4.6, -52, 7), at(6.2, .46, .82, 4.4, -44, 7), tiembla=gol('Emboscada', 0)),
        E('Rodeado por tres... pobres de ellos', 'Rodeado', fin('Rodeado'), C(0, -26, 10, 5.6, 0, .74, .10), C(.8, -40, 10, 5.4, 0, .76, .10), C(1.6, -84, 10, 5.4, 0, .74, .0), C(2.4, -122, 10, 5.4, 0, .74, .0), C(3.42, -134, 9, 5.0, 0, .78, -.05), C(4.6, -142, 8, 4.8, 0, .76, -.05), tiembla=gol('Rodeado')),
        E('Salto de lince: desaparece y cae encima', 'Salto_de_lince', fin('Salto_de_lince'), at(0, .50, .78, 4.5, -54), at(.50, .50, .80, 4.5, -54), at(.95, .50, 1.35, 5.6, -54, 4), at(1.6, .75, .95, 4.6, -54, 8), at(2.06, .80, .72, 4.5, -56, 10), at(3.0, .75, .78, 4.1, -52, 8), at(4.3, .50, .78, 4.5, -46, 7), tiembla=[(h('Salto_de_lince'), .050), (h('Salto_de_lince', 2), .012)], lento=[(h('Salto_de_lince'), .14)]),
        E('Furia de lince: once golpes y el zarpazo final', 'Furia_de_lince', fin('Furia_de_lince'), at(0, .20, .86, 3.9, -44, 4), at(.7, .10, 1.02, 2.7, -34, 3), at(1.1, .52, .99, 4.2, -56, 5), at(2.2, .56, 1.0, 4.2, -64, 5), at(2.6, .52, 1.0, 4.4, -60, 5), at(3.0, .66, 1.0, 4.8, -62, 5), at(3.8, .15, .84, 4.6, -112, 5), at(4.5, -.05, .84, 4.4, -132, 5), at(5.4, -.10, .90, 4.0, -138, 4), tiembla=[(a, .007) for a in I['Furia_de_lince'][:11]] + [(h('Furia_de_lince', 11), .045)], lento=[(h('Furia_de_lince', 11), .18)]),
        E('Lince Comando, a sus órdenes', 'Saludo', fin('Saludo'), C(0, -24, 4, 3.8, 0, .84, 0), C(.5, -20, 3, 2.9, 0, 1.0, .02), C(2.6, -14, 3, 2.7, 0, 1.02, .02), apaga=.5),
    ]
    B = [
        E('El soldado más duro de la selva...', 'Idle_loop', 3.2, C(0, 30, 5, 4.6, -.10, .90, 0), C(3.2, -16, 3, 3.4, -.08, 1.02, .02), titulo=True),
        E('...hasta que llega carta de su mamá', 'Carta_de_mama', fin('Carta_de_mama'), C(0, -20, 4, 3.6, 0, .86, 0), C(1.4, -22, 4, 2.9, 0, 1.02, .06), C(3.2, -18, 4, 2.55, 0, 1.10, .08), C(5.4, -14, 3, 2.5, 0, 1.10, .06), C(6.6, -20, 4, 2.9, 0, .98, .04), C(8.3, -22, 4, 3.0, 0, .98, .02), C(9.4, -16, 4, 3.0, 0, .98, 0)),
        E('Pasa revista a su único recluta: el Cabo Cascarón', 'Pasa_revista', fin('Pasa_revista'), C(0, -34, 5, 4.4, 0, .80, .1), C(1.0, -46, 7, 4.3, 0, .76, .2), C(3.2, -44, 8, 4.2, 0, .70, .22), C(4.3, -44, 9, 4.7, 0, .64, .2), C(5.8, -42, 8, 4.5, 0, .66, .16), C(6.5, -34, 5, 3.8, 0, .84, .12), C(7.4, -26, 4, 3.7, 0, .90, .05)),
        E('Toca la armónica cuando extraña su casa', 'Armonica', fin('Armonica'), C(0, -26, 6, 4.1, -.04, .72, .02), C(1.6, -28, 8, 3.8, -.10, .54, .08), C(4.2, -16, 8, 3.6, -.12, .56, .08), C(5.8, -12, 7, 3.6, -.10, .58, .08), C(7.2, -16, 6, 3.7, -.04, .64, .05)),
        E('Flexiones con peso extra', 'Flexiones', fin('Flexiones'), C(0, -50, 7, 4.2, 0, .66, .1), C(1.0, -58, 15, 3.8, 0, .46, .12), C(3.6, -50, 17, 3.4, 0, .47, .18), C(4.75, -48, 16, 3.4, 0, .46, .2), C(5.3, -47, 14, 3.3, 0, .40, .2), C(6.4, -42, 13, 2.9, 0, .34, .26), tiembla=(4.86, .014)),
        E('Entrena hasta contra su sombra', 'Sombra', fin('Sombra'), C(0, -50, 6, 4.4, 0, .78, .15), C(1.7, -58, 5, 4.2, 0, .80, .2), C(3.0, -46, 5, 3.5, 0, .90, .15), C(4.6, -34, 4, 3.0, 0, .98, .08)),
        E('Puede con un ejército. Con una mariposa, no', 'Mariposa', fin('Mariposa'), C(0, -34, 5, 4.1, 0, .86, .1), C(1.5, -40, 5, 3.9, 0, .84, .18), C(2.7, -40, 4, 4.2, 0, .90, .18), C(3.6, -28, 3, 2.7, 0, 1.08, .12), C(4.8, -22, 3, 2.3, 0, 1.14, .12), C(6.2, -24, 4, 3.4, 0, .96, .05)),
        E('Primero cura a los suyos', 'Curita', fin('Curita'), C(0, -36, 5, 4.3, 0, .82, .1), C(1.2, -40, 5, 3.6, 0, .92, .15), C(3.3, -34, 5, 3.2, 0, .98, .18), C(3.95, -35, 5, 5.0, 0, 1.04, .18), C(4.7, -36, 6, 5.1, 0, 1.0, .2), C(5.0, -36, 7, 4.5, 0, .76, .2), C(6.4, -30, 6, 3.8, 0, .80, .15), C(8.2, -26, 4, 3.8, 0, .86, .05)),
        E('Sin su mantita no hay siesta', 'Mantita', fin('Mantita'), C(0, -40, 6, 4.1, 0, .72, .1), C(1.8, -46, 9, 3.6, 0, .52, .2), C(4.3, -48, 11, 3.7, 0, .42, .15), C(5.4, -52, 12, 3.5, .02, .42, .10), C(8.0, -44, 12, 3.1, .02, .40, .10)),
        E('Camina como si marchara', 'Caminar_loop', 1.84, C(0, -62, 5, 4.2, 0, .80, 0), C(1.84, -34, 5, 3.9, 0, .80, 0), vel=.68),
        E('Corre a la carga', 'Correr_loop', 1.68, C(0, -76, 6, 4.6, 0, .80, 0), C(1.68, -40, 5, 4.1, 0, .80, 0), vel=2.6),
        E('Acecha sin hacer ruido', 'Acechar_loop', 1.7, C(0, -80, 6, 4.0, 0, .68, 0), C(1.7, -48, 5, 3.5, 0, .72, .04), vel=.27),
        E('Rueda y vuelve a la guardia', 'Rodar', fin('Rodar'), C(0, -66, 6, 4.4, 0, .68, .1), C(1.15, -52, 5, 4.0, 0, .78, .1)),
        E('Le pegan fuerte: cae y se levanta', 'Golpe_fuerte', fin('Golpe_fuerte'), C(0, -56, 6, 4.5, 0, .76, -.2), C(.6, -54, 8, 4.6, 0, .55, -.35), C(1.9, -44, 6, 4.1, 0, .78, -.05), tiembla=[(.04, .020), (.52, .024)]),
        E('Ve pollitos', 'Aturdido_loop', 1.8, C(0, -24, 4, 3.1, 0, 1.0, 0), C(1.8, 4, 4, 2.9, 0, 1.02, 0)),
        E('Gana... y el Cabo se lleva el mérito', 'Victoria', fin('Victoria'), C(0, -34, 5, 3.9, 0, .90, .1), C(1.2, -36, 4, 4.8, 0, 1.18, .12), C(1.9, -35, 4, 4.8, 0, 1.18, .12), C(2.7, -32, 4, 3.0, 0, 1.0, .12), C(4.0, -26, 3, 2.6, 0, 1.04, .1), C(5.9, -20, 4, 3.2, 0, .94, .05)),
        E('Una despedida de película', 'Muerte', fin('Muerte'), C(0, -42, 5, 3.8, 0, .84, 0), C(1.2, -44, 5, 3.4, 0, .72, .05), C(2.5, -48, 6, 3.6, 0, .66, -.05), C(3.0, -56, 13, 3.9, 0, .34, -.25, 'd'), C(4.4, -52, 14, 3.4, 0, .42, -.35), C(5.3, -49, 13, 3.8, 0, .60, -.35), C(6.6, -45, 13, 3.6, 0, .60, -.35), tiembla=[(.05, .012), (2.75, .030), (4.10, .012)], apaga=.7),
    ]
    return dict(ataques=A, vida=B)

# ------------------------------------------------------------------------------ rodaje
class Rodaje:
    def __init__(s, video, i, e=None):
        """e: una toma suelta (para las láminas) en vez de una escena del guion."""
        os.makedirs(OUT, exist_ok=True); s.T = tiempos(); s.i, s.e, s.a, s.b = i, e or guiones(s.T)[video][i], Escena(GLB), Escena(REC); s.st = Estudio(W, H, ss=2, R=2048); s.st.sin_sombra = .6; c = s.e['clip']
        s.riv = [q for q in [c] + [f'{c}__{k}' for k in (2, 3, 4)] if q in s.b.anims] if video == 'ataques' else []; s.dur = s.a.duracion(c); s.sim = Sim(s.a, efectos(c, s.T), fps=FPS); s.sim.fijar(c); s.sim.suelo = .004
        s.campo = Campo()
        p = letra(27, 600); t = f'{i + 1:02d}'; d = ImageDraw.Draw(Image.new('L', (4, 4))); w1, w2 = d.textlength(t, font=letra(24, 800)), d.textlength(s.e['texto'], font=p); w, h = int(w1 + w2 + 62), 48; k = 4; s.R = Image.new('RGBA', (w, h), (30, 38, 28, 0)); ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=226); s.R.putalpha(ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(s.R); d.text((22, h/2), t, font=letra(24, 800), fill=(*ORO, 255), anchor='lm'); d.text((22 + w1 + 16, h/2), s.e['texto'], font=p, fill=(*CLARO, 255), anchor='lm'); s.R = np.array(s.R)
        niv = nivel_de('lince_salvaje'); T = Image.new('RGBA', (980, 74), (242, 238, 252, 0)); f = letra(48, 900); n1 = d.textlength(niv, font=f)
        for dx, dy, col in ((2, 3, (24, 34, 30, 190)), (0, 0, None)): d = ImageDraw.Draw(T); d.text((2 + dx, 4 + dy), niv, font=f, fill=col or (*ORO, 255)); d.text((2 + n1 + 26 + dx, 4 + dy), 'LINCE COMANDO', font=f, fill=col or (*CLARO, 255))
        s.Tt = np.array(T)
    def reloj(s, t):
        """Segundo del clip para el segundo t del video: en los golpes grandes el tiempo se estira un instante."""
        x = t
        for a, d in s.e.get('lento', ()):
            if x > a: x = a + max(.18*min(x - a, d), x - a - d*.82)
        return x
    def largo(s): return s.e['dur'] + sum(.82*d for _, d in s.e.get('lento', ()))
    def cam(s, t):
        v = claves(t, *s.e['cam']); q = s.e.get('tiembla', []); q = [q] if isinstance(q, tuple) else q; dy = dx = 0.0
        for a, am in q:
            if t >= a: u = t - a; dy += am*math.exp(-8*u)*math.sin(u*70 + 1.3); dx += am*.7*math.exp(-8*u)*math.sin(u*57)
        return dict(giro=math.radians(v[0]), altura=math.radians(v[1]), distancia=v[2], foco=(v[3] + dx, v[4] + dy, v[5])), v[0]
    def cuadro(s, tv):
        e = s.e; t = s.reloj(tv); tc = t % s.dur if e['clip'].endswith('_loop') else min(s.dur, max(0, t)); T = [s.st.sobre_piso(s.st.triangulos(s.a, s.a.pose(e['clip'], tc), **LUZ_JUEGO))]; av = e.get('vel', 0)*t
        for q in s.riv:
            try: T.append(s.st.sobre_piso(s.st.triangulos(s.b, s.b.pose(q, tc), **LUZ_JUEGO)))
            except ValueError: pass          # ese rival todavía no aparece
        c, g = s.cam(t); fondo = s.campo.tris(s.st, [g], luz=LUZ_JUEGO); fondo = [corre_z(q, -av) for q in fondo] if av else fondo; f = c['foco']; P, pl = s.sim.particulas(t if not e['clip'].endswith('_loop') else tc); U = s.st.dibujar(T + list(fondo), camara(**c), fov=26, amb=selva(g), luces=s.sim.luces(t), particulas=P, planos=pl, corre=(0, av), centro=(f[0], .5, f[2]), radio=2.6 if c['distancia'] < 4.8 else 3.6, vineta=.26, glow=1.0); D = s.largo()
        if e.get('titulo'): pega(U, s.Tt, 32, 26, 1 - sube(tv, D - .45, D - .05))
        pega(U, s.R, 30, H - 30 - s.R.shape[0], (1.0 if s.i == 0 else sube(tv, -.05, .11))*(1 - sube(tv, D - .12, D)))
        if e.get('apaga') and tv > D - e['apaga']: U = cv2.convertScaleAbs(U, alpha=max(0.0, 1 - sube(tv, D - e['apaga'], D - .08)))
        return U
def corre_z(q, dz):
    """El campo pasa de largo cuando camina o corre."""
    P = np.array(q[0], copy=True); P[..., 2] += dz; return (P, *q[1:])

def cuadros_de(e): return int(round((e['dur'] + sum(.82*d for _, d in e.get('lento', ())))*FPS))
def _tramo(a):
    v, i, k0, k1_ = a; r = Rodaje(v, i); f = f'{OUT}/{v}_{i:02d}_{k0:04d}.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', f], stdin=subprocess.PIPE)
    for k in range(k0, k1_): p.stdin.write(r.cuadro(k/FPS).tobytes())
    p.stdin.close(); p.wait(); return v, i, k0, f
def rodar(video, cuales=None, n=4, paso=30):
    G = guiones(tiempos())[video]; J = []
    for i in (cuales or range(len(G))): N = cuadros_de(G[i]); J += [(video, i, a, min(N, a + paso)) for a in range(0, N, paso)]
    R, falta = {}, {}
    for v, i, a, b in J: falta[i] = falta.get(i, 0) + 1
    with mp.get_context('fork').Pool(n) as p:
        for v, i, k0, f in p.imap_unordered(_tramo, J):
            R.setdefault(i, []).append((k0, f)); falta[i] -= 1
            if falta[i]: continue
            L = sorted(R[i]); l = f'{OUT}/{video}_{i:02d}.txt'; open(l, 'w').writelines(f"file '{f}'\n" for _, f in L); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-c', 'copy', f'{OUT}/{video}_{i:02d}.mp4'], check=True); [os.remove(f) for _, f in L]; os.remove(l); print('lista', video, i, flush=True)
def _mira(a): v, i, ts, w, h = a; r = Rodaje(v, i); return i, [Image.fromarray(r.cuadro(t)).resize((w, h), Image.LANCZOS) for t in ts]
def mirar(video, n, salida, cuales=None, w=480, h=270, tramos=None):
    G = guiones(tiempos())[video]; L = cuales or list(range(len(G))); J = []
    for i in L: D = cuadros_de(G[i])/FPS; a, b = tramos or (0, D); ts = [a + (b - a)*(k + .5)/n for k in range(n)]; J += [(video, i, [t], w, h) for t in ts] if len(L) < 4 else [(video, i, ts, w, h)]
    with mp.get_context('fork').Pool(4) as p: R = p.map(_mira, J, 1)
    c = 4 if len(L) < 4 else n; ims = [im for _, q in R for im in q]; o = Image.new('RGB', (w*c, h*math.ceil(len(ims)/c)))
    for k, im in enumerate(ims): o.paste(im, ((k % c)*w, (k//c)*h))
    o.save(salida, quality=88)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'tiempos': import comando_clips; os.makedirs(OUT, exist_ok=True); q = lee_eventos(); q['_pega'] = {k: list(v) for k, v in comando_clips.estados().items()}; json.dump(q, open(TIEMPOS, 'w')); print({k: (len(v['golpes']), len(v['suelo'])) for k, v in q.items() if k != '_pega'})
    elif a[0] == 'mirar': mirar(a[1], int(a[2]), a[3], [int(x) for x in a[4].split(',')] if len(a) > 4 else None, tramos=tuple(float(x) for x in a[5].split(',')) if len(a) > 5 else None)
    elif a[0] == 'prueba': r = Rodaje(a[1], int(a[2])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[3].split(',')]; o = Image.new('RGB', (W*len(ims), H)); [o.paste(q, (k*W, 0)) for k, q in enumerate(ims)]; o.save(a[4], quality=88)
    elif a[0] == 'rodar': rodar(a[1], [int(x) for x in a[2:]] or None)
    elif a[0] == 'junta': import comando_sonido; comando_sonido.junta(a[1], a[2])
