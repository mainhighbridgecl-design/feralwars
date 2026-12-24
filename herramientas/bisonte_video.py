"""Videos del Bisonte Blindado: uno con sus ataques y otro con su personalidad. En el de ataques, cada letrero dice el daño, el estado que pone
con su color y cuánto dura, y cómo se esquiva; sale de bisonte_tabla.py. La cámara, el rodaje y las tomas son los del halcón (piloto_video.py).

Uso: python3 herramientas/bisonte_video.py tiempos                                   saca del .glb dónde y cuándo pega cada cosa (correrlo primero y cada vez que cambie el modelo)
     python3 herramientas/bisonte_video.py mirar <ataques|vida> 6 salida.jpg [escenas] [t0,t1]
     python3 herramientas/bisonte_video.py prueba <video> <escena> 0.5,1.2 salida.jpg
     python3 herramientas/bisonte_video.py rodar <video> [escenas] | junta <video> salida.mp4
"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import lamina_personaje as LP, piloto_video as PV
from piloto_video import *
from bisonte_campo import Puesto, amanecer
import bisonte_tabla as TB
if not os.path.exists(LP.MONT): LP.MONT = os.path.join(RAIZ, 'juego/fuentes/Montserrat.ttf')          # en un equipo sin esa letra instalada, la del juego
P_ = os.path.join(RAIZ, 'arte3d/pruebas'); GLB = os.environ.get('BISONTE', f'{P_}/bisonte/Bisonte_blindado.glb'); REC = os.environ.get('RECLUTA', f'{P_}/bisonte/Recluta_del_bisonte.glb'); OUT = os.environ.get('SALIDA', '/tmp/bisonte_video'); TIEMPOS = os.path.join(OUT, 'tiempos.json')
AMIGOS = dict(zorrillo=f'{P_}/zorrillo/Zorrillo_granadero.glb', lince=f'{P_}/comando/Lince_comando.glb')
PUNTOS = ('Cabeza', 'Casco', 'Cadera', 'PieD', 'PieI', 'ManoD', 'ManoI', 'Rabo2', 'Torax', 'Escotilla'); PUNTOS_R = PV.PUNTOS_R
HUM = lambda c, d, a: [[0, [*c, 0]], [.10, [*c, a]], [.5, [*d, a*.7]], [1, [*d, 0]]]
TIERRA = lambda a=.45: HUM((.52, .46, .36), (.68, .62, .52), a); BLANCO_ = lambda a=.5: HUM((.92, .95, .99), (.98, .99, 1), a); ROSA = lambda a=.45: HUM((1, .66, .62), (1, .84, .80), a); CELE = lambda a=.5: HUM((.45, .80, 1), (.75, .92, 1), a); GRIS_ = lambda a=.5: HUM((.72, .78, .86), (.88, .92, .97), a)
LANA = lambda a=1.0: [[0, [.96, .42, .36, a]], [.7, [1, .62, .55, a*.9]], [1, [1, .7, .65, 0]]]
CIELO_ = [[0, [1.2, 2.4, 3.4, 1]], [.5, [.5, 1.7, 2.9, .9]], [1, [.15, .7, 1.6, 0]]]

# ------------------------------------------------------------------------------ partículas
def polvo(t, p, n=26, r=.25, v=(.8, 2.8), tam=(.22, .62), a=.42, **k): return emisor(nombre='polvo', nodo='Mundo', pos=[p[0], .05, p[2]], tex='humo', add=False, ventana=[t, t + .05], una_vez=True, cantidad=n, vida=.85, forma='anillo', anillo=[r, .05], vel_radial=list(v), vel=[.1, .5], abre=25, amort=2.8, tam=list(tam), curva=CRECE, rampa=TIERRA(a), giro=[-1, 1], suave=.18, **k)
def terrones(t, p, n=14, f=1.0): return emisor(nombre='terrones', nodo='Mundo', pos=list(p), tex='gota', add=False, ventana=[t, t + .04], una_vez=True, cantidad=n, vida=.85, radio=.10, vel=[1.6*f, 4.2*f], dir=[0, 1, 0], abre=55, grav=[0, -9.0, 0], amort=.8, tam=[.03, .085], giro=[-5, 5], rampa=[[0, [.40, .33, .24, 1]], [.8, [.36, .30, .21, 1]], [1, [.34, .28, .2, 0]]])
def pasto(t, p, n=10, f=1.0): return emisor(nombre='pasto', nodo='Mundo', pos=list(p), tex='trazo', add=False, ventana=[t, t + .04], una_vez=True, cantidad=n, vida=1.0, radio=.12, vel=[1.0*f, 3.0*f], dir=[0, 1, 0], abre=60, grav=[0, -5, 0], amort=1.6, alinear=True, estira=.05, est_max=3, tam=[.030, .055], rampa=[[0, [.42, .66, .30, 1]], [.8, [.36, .58, .26, 1]], [1, [.36, .58, .26, 0]]])
def suelo(t, p, s=1.0): return [polvo(t, p, int(34*s), .24*s, (1.0*s, 3.4*s), (.24*s**.5, .72*s**.5), .46), terrones(t, (p[0], .06, p[2]), int(16*s), .8 + .3*s), pasto(t, (p[0], .05, p[2]), int(12*s), .8 + .3*s)]
def trote(a, b, n=70, v=1.0): return [emisor(nombre='trote', nodo=q, pos=[0, -.05, -.05], sin_escala=True, tex='humo', add=False, ventana=[a, b], cantidad=n, vida=.60, radio=.07, vel=[.3*v, 1.1*v], dir=[0, .7, 0], abre=60, amort=1.6, tam=[.14, .42], curva=CRECE, rampa=TIERRA(.34), giro=[-1, 1], suave=.2) for q in ('PieD', 'PieI')]
def patina(a, b, n=130, nodo='Escudo', pos=(0, -.45, 0)): return [emisor(nombre='patina', nodo=nodo, pos=list(pos), sin_escala=True, tex='humo', add=False, ventana=[a, b], cantidad=n, vida=.70, radio=.26, vel=[.4, 1.6], dir=[0, .8, -.4], abre=60, amort=1.5, tam=[.18, .56], curva=CRECE, rampa=TIERRA(.40), giro=[-1, 1], suave=.2)]
def choque(t, p, s=1.0, dir=(0, .3, .6), rampa=None): return [chispas(t, p, int(30*s), .9 + .3*s, dir, 85, rampa or ORO_), destello(t, p, (1, .84, .58), 1.3*s, 1.8*s)] + fogonazo(t, p, .30 + .16*s, dura=.10)
def bufa(t, d=.22, n=40, a=.55, dir=(0, -.35, 1), v=(.9, 2.2), tam=(.06, .24), nodo='Nariz', pos=(0, 0, .06), vida=.75): return emisor(nombre='bufa', nodo=nodo, pos=list(pos), tex='humo', add=False, ventana=[t, t + d], cantidad=int(n/d*.3), vida=vida, radio=.05, vel=list(v), dir=list(dir), abre=22, amort=2.4, tam=list(tam), curva=CRECE, rampa=BLANCO_(a), giro=[-1, 1], suave=.1)
def pelusa(t, p, n=20, f=1.0): return emisor(nombre='pelusa', nodo='Mundo', pos=list(p), tex='humo', add=False, ventana=[t, t + .05], una_vez=True, cantidad=n, vida=1.5, radio=.12, vel=[.5*f, 2.0*f], dir=[0, .6, 0], abre=120, grav=[0, -.5, 0], amort=2.4, turb=.6, tam=[.04, .11], rampa=LANA(), giro=[-2, 2])

# ------------------------------------------------------------------------------ dónde y cuándo pega: se lee del modelo ya animado
PAL = ('FxTonk', 'FxBum', 'FxPum', 'FxPoc', 'FxCrac', 'FxClac', 'FxZas', 'FxMuu', 'FxEpa', 'FxPerdon', 'FxAlerta')
ESQ = ((-.36, .60, 0), (.36, .60, 0), (.36, -.60, 0), (-.36, -.60, 0))
LEJOS = dict(Embestida=1.36, Lazo_de_lana=2.2, Trineo=1.45, Bola_Bolita=4.4, Rompesuelo=4.4, Devuelve_el_golpe=4.0)          # hasta qué segundo el rival lejano tiene que caber entero
def _lee(L):
    a, b = Escena(GLB), Escena(REC); r = {}; ix = {q['name']: k for k, q in enumerate(a.nodos)}; ib = {q['name']: k for k, q in enumerate(b.nodos)}; es = [n for n in ix if n.startswith(('FxEstrella', 'FxImp', 'FxGolpe', 'FxOnda', *PAL))]; PU = [n if n in ix else 'Casco' for n in PUNTOS]
    for c in L:
        antes = {}; G, S, P = [], [], []; N = int(round(a.duracion(c)*60)) + 1; Q, R = [], []
        for k in range(N):
            t = k/60; M = a.pose(c, t)
            if k % 2 == 0:
                E_ = M[ix['Escudo']]; Q.append([[round(float(x), 3) for x in M[ix[n]][:3, 3]] for n in PU] + [[round(float(x), 3) for x in E_[:3, 3] + E_[:3, :3] @ np.array(q)] for q in ESQ] + [[round(float(M[ix['Bolita']][i, 3]) + (.34 if i == 1 else 0), 3) for i in range(3)]])
                if t < LEJOS.get(c, 0) and c in b.anims: Mb = b.pose(c, t); Q[-1] += [[round(float(Mb[ib[n]][i, 3]) + (dy if i == 1 else .25 if i == 2 else 0), 3) for i in range(3)] for n, dy in (('Cabeza', .26), ('PieD', 0))]
                if c == 'Muro': Q[-1] += [[.30, 1.45, -1.9], [.30, 0, -2.2]]
                if c in b.anims: Mb = b.pose(c, t); R.append([[round(float(x), 3) for x in Mb[ib[n]][:3, 3]] for n in PUNTOS_R if n in ib] if np.linalg.norm(Mb[ib['Torax']][:3, 0]) > .1 else None)
            for n in es:
                m = M[ix[n]]; s = float(np.linalg.norm(m[:3, 0])); v = s > .06
                if v and not antes.get(n) and k > 0: (S if 'Onda' in n else P if n.startswith(PAL) else G).append([round(t, 3), round(float(m[0, 3]), 3), round(float(m[1, 3]) + (.62 if n == 'FxMuu' else .30 + .10*s if n.startswith(PAL) else 0), 3), round(float(m[2, 3]), 3), round(s, 2)] + ([n] if n.startswith(PAL) else []))
                antes[n] = v
        P += [[d[0] + k, *d[1:]] for d in P for k in dict(FxMuu=(.5, 1.0), FxBum=(.45,)).get(d[-1], ())]          # las palabras grandes duran más: la cámara las espera
        r[c] = dict(golpes=G, suelo=S, dichos=P, dura=round(float(a.duracion(c)), 3), va=Q, riv=R)
    return r

FRIO = {'Idle_loop': (1.3, 4.1), 'Te_vio': (2.62,), 'Teje': (1.9, 5.0), 'Se_esconde': (4.6,), 'Casi_la_pisa': (3.6,), 'Espejo': (1.9,), 'Se_rasca': (1.6, 6.2), 'Levanta_tronco': (1.4, 5.6), 'La_mosca': (1.6,), 'Bufanda_para_Bolita': (2.2, 5.8), 'Guardia_loop': (.5,), 'Saludo': (1.6,)}          # la mañana está fría: se le ve el aliento
def efectos(clip, T):
    """Polvo, chispas, aliento y pelusa de lana en el mismo cuadro de cada cosa. Los efectos con forma están en el modelo; los que se deshacen, aquí."""
    f = Fx(); q = T[clip]; I = T['_pega'].get(clip, []); D = q['dura']
    for t, x, y, z, s in q['suelo']: f += polvo(t, (x, 0, z), 14 + int(9*s), .12 + .1*s, (.6, 1.4 + .9*s), (.18, .50))
    for t in FRIO.get(clip, ()): f += [bufa(t, .30, 22, .34, v=(.3, .8), tam=(.05, .17), vida=.9)]
    if clip == 'Escudazo': h, = I; f += choque(h, (0, .92, 1.25), 1.1) + [polvo(h - .02, (.1, 0, .3), 16, .1), bufa(1.5)]
    elif clip == 'Cabezazo': h, = I; f += choque(h, (.02, 1.18, 1.05), 1.15) + [polvo(h, (.1, 0, .2), 14, .1), bufa(.42), bufa(1.8, .3)]
    elif clip == 'Embestida': e1, e2, h = I; f += [x for t in (e1, e2) for x in (terrones(t, (.2, .06, -.3), 14, .9), pasto(t, (.2, .05, -.3), 10), polvo(t, (.2, 0, -.35), 18, .1), bufa(t + .08, .16, 34))] + trote(1.36, h + .5, 110, 1.4) + choque(h, (0, 1.0, 4.15), 1.8) + suelo(h, (0, 0, 4.2), 1.1) + [bufa(3.3, .3)]
    elif clip == 'Cornada_al_cielo': h, c2 = I; f += [emisor(nombre='sube', nodo='Mundo', pos=[0, .1, 1.3], tex='trazo', ventana=[h, h + .5], cantidad=60, vida=.5, radio=.30, vel=[2.0, 4.0], dir=[0, 1, 0], abre=8, alinear=True, estira=.08, tam=[.04, .08], rampa=CIELO_)] + choque(h, (0, .70, 1.1), 1.1, (0, 1, .1)) + suelo(h, (0, 0, 1.0), .7) + choque(c2, (0, .95, 1.1), 1.0, (0, .8, .3)) + [bufa(.5, .2), bufa(3.2, .3)]
    elif clip == 'Topadora': f += [x for t in I for x in choque(t, (.05, 1.0, 2.0 + (t - I[0])*3.2), .75)] + trote(.94, 2.2, 150, 1.3) + [emisor(nombre='empuja', nodo='Escudo', pos=[0, -.55, .1], sin_escala=True, tex='humo', add=False, ventana=[1.0, 2.15], cantidad=170, vida=.6, radio=.25, vel=[.6, 2.0], dir=[0, .5, .8], abre=50, amort=1.6, tam=[.18, .55], curva=CRECE, rampa=TIERRA(.42), giro=[-1, 1], suave=.2), bufa(2.7, .3)]
    elif clip == 'Barrido': f += [x for (t, g) in zip(I, (0, 118, -122)) for x in choque(t, (1.1*math.sin(math.radians(g)), .85, 1.1*math.cos(math.radians(g))), 1.0, (math.sin(math.radians(g)), .3, math.cos(math.radians(g))))] + [emisor(nombre='barrida', nodo='Mundo', pos=[0, .08, 0], tex='humo', add=False, ventana=[.98, 1.55], cantidad=190, vida=.6, forma='anillo', anillo=[.85, .15], vel_radial=[.8, 2.6], vel=[0, .3], tam=[.18, .50], curva=CRECE, rampa=TIERRA(.42), giro=[-1, 1], suave=.15), bufa(2.4, .3)]
    elif clip == 'Pisoton': h, = I; f += suelo(h, (.27, 0, .28), 2.0) + [polvo(h + .03, (.27, 0, .28), 60, .4, (2.6, 6.4), (.3, .9), .46), destello(h, (.27, .2, .28), (1, .8, .55), 2.0, 2.4), bufa(.6, .24), bufa(2.2, .3)]
    elif clip == 'Rompesuelo': h, g = I; f += suelo(h, (0, 0, 1.0), 1.3) + [x for k in range(5) for x in (terrones(h + .05*k, (0, .06, 1.3 + .55*k), 10, .8), polvo(h + .05*k, (0, 0, 1.3 + .55*k), 14, .1))] + suelo(g, (0, 0, 3.6), 1.2) + choque(h, (0, .15, 1.0), 1.0, (0, 1, .4)) + [bufa(3.3, .3)]
    elif clip == 'Planchazo': h, = I; f += suelo(.98, (0, 0, 0), .9) + suelo(h, (0, 0, 2.3), 2.4) + [polvo(h + .03, (0, 0, 2.3), 90, .6, (3.0, 7.6), (.36, 1.1), .50), destello(h, (0, .4, 2.3), (1, .82, .55), 2.8, 3.2), bufa(2.9, .2, 20), bufa(4.8, .3)]
    elif clip == 'Lazo_de_lana': s, c, h = I; f += [pelusa(c, (0, .95, 4.3), 26), pelusa(h, (0, 1.0, 1.55), 22)] + choque(h, (0, 1.05, 1.35), 1.1) + [emisor(nombre='arrastra', nodo='Mundo', pos=[0, .06, 3.2], tex='humo', add=False, ventana=[c + .25, h - .05], cantidad=130, vida=.6, forma='caja', caja=[.15, .02, .9], dir=[0, .6, 1], abre=30, vel=[.4, 1.4], tam=[.16, .45], curva=CRECE, rampa=TIERRA(.40), giro=[-1, 1], suave=.2), bufa(3.4, .3)]
    elif clip == 'Abrazo_blindado': g, *H = I; f += [polvo(g, (0, 0, .9), 22, .2)] + [pelusa(t, (.05, 1.0, .85), 12, .8) for t in H] + [polvo(t, (0, 0, .7), 12, .15, (.4, 1.3), (.12, .34)) for t in H]
    elif clip == 'Bola_Bolita': s, h, v = I; f += [emisor(nombre='estela', nodo='BolaF', pos=[0, 0, 0], sin_escala=True, tex='humo', add=False, ventana=[s, v], cantidad=90, vida=.45, radio=.03, vel=[0, .2], abre=180, tam=[.08, .22], curva=CRECE, rampa=BLANCO_(.40), giro=[-1, 1], suave=.1)] + choque(h, (0, .95, 3.7), 1.0) + [polvo(v, (0, 0, .5), 14, .1), bufa(.6, .2)]
    elif clip == 'Resoplido':
        a, b = I; f += [emisor(nombre='nube', nodo='Mundo', pos=[.02, 1.05, .85], tex='humo', add=False, ventana=[a, a + .55], cantidad=330, vida=1.15, radio=.07, vel=[2.4, 4.6], dir=[0, -.22, 1], abre=17, amort=2.0, tam=[.26, 1.05], curva=CRECE, rampa=GRIS_(.62), giro=[-1, 1], suave=.25), emisor(nombre='queda', nodo='Mundo', pos=[0, .75, 2.2], tex='humo', add=False, ventana=[b, 3.5], cantidad=70, vida=1.3, radio=.55, vel=[.1, .5], abre=180, amort=1.0, tam=[.45, 1.0], curva=CRECE, rampa=GRIS_(.34), giro=[-.6, .6], suave=.3)]
        f += [emisor(nombre='arrastra', nodo='Mundo', pos=[0, .06, 1.6], tex='humo', add=False, ventana=[a, a + .6], cantidad=130, vida=.7, radio=.35, vel=[1.4, 3.6], dir=[0, .2, 1], abre=28, amort=1.4, tam=[.2, .55], curva=CRECE, rampa=TIERRA(.40), giro=[-1, 1], suave=.2), bufa(.5, .16, 24)]
    elif clip == 'Bramido': a, b = I; f += [emisor(nombre='onda', nodo='Mundo', pos=[0, .10, .3], tex='humo', add=False, ventana=[a, b], cantidad=200, vida=.8, forma='anillo', anillo=[.7, .2], vel_radial=[2.0, 4.6], vel=[0, .3], amort=1.0, tam=[.2, .6], curva=CRECE, rampa=TIERRA(.34), giro=[-1, 1], suave=.2), bufa(a, b - a - .2, 110, .5, (0, .05, 1), (1.4, 3.2), (.10, .42), 'Mandibula', (0, 0, .12)), luz(nodo='Mundo', pos=[0, 1.2, 1.1], color=[1, .42, .30], energia=1.4, alcance=3.0, ventana=[a, b], curva_t=[[a, 0], [a + .1, 1], [b - .2, .8], [b, 0]], parpadeo=.3)]
    elif clip == 'Trineo': s, h = I; f += trote(.5, s, 100) + suelo(s + .24, (0, 0, 1.75), .9) + patina(s + .24, 2.85, 210) + choque(h, (0, .45, 3.9), 1.3, (0, .9, .4)) + suelo(h, (0, 0, 4.0), .8) + [terrones(s + .3 + .12*k, (.2*(-1)**k, .05, 2.2 + .42*k), 7, .7) for k in range(9)]
    elif clip == 'Muro': p, a, b = I; f += suelo(p, (0, 0, .8), 1.2) + choque(a, (0, 1.0, 1.0), .9, (0, .3, 1), CIEL_) + choque(b, (0, 1.0, 1.0), 1.0, (0, .3, 1), CIEL_) + [emisor(nombre='escuda', nodo='Mundo', pos=[0, .1, -.1], tex='trazo', ventana=[p, 4.4], cantidad=46, vida=1.0, forma='caja', caja=[1.0, .05, .9], vel=[.5, 1.3], dir=[0, 1, 0], abre=6, alinear=True, estira=.06, tam=[.030, .055], rampa=CIELO_), luz(nodo='Mundo', pos=[0, 1.0, .2], color=[.45, .8, 1], energia=.9, alcance=3.0, ventana=[p, 4.5], curva_t=[[p, 0], [p + .2, 1], [4.2, .8], [4.5, 0]])]
    elif clip == 'Devuelve_el_golpe': a, h = I; f += choque(a, (0, .98, 1.0), .8) + choque(h, (0, .95, 1.3), 1.7) + [polvo(h, (0, 0, 1.0), 40, .3, (1.2, 4.0)), bufa(2.6, .3)]
    elif clip == 'Estampida': h1, h2, h3, fin = I; f += trote(1.36, 2.5, 130, 1.5) + trote(2.98, 4.1, 130, 1.5) + trote(4.58, 5.9, 130, 1.5) + [x for t, z, k in ((h1, 2.85, 1.3), (h2, 3.75, 1.4), (h3, 1.65, 1.8)) for x in choque(t, (0, .95, z), k) + suelo(t, (0, 0, z), .8 + .2*k)] + [emisor(nombre='jadeo', nodo='Nariz', pos=[0, 0, .06], tex='humo', add=False, ventana=[6.2, 9.0], cantidad=40, vida=.6, radio=.04, vel=[.5, 1.2], dir=[0, -.2, 1], abre=20, amort=2.4, tam=[.06, .22], curva=CRECE, rampa=BLANCO_(.42), giro=[-1, 1], suave=.1)]
    # ------------------------------------------------------------------ la vida
    elif clip == 'Teje': f += [pelusa(t, (.05, .95, .55), 5, .4) for t in (1.3, 3.0)]
    elif clip == 'Se_esconde': f += [pasto(I[0], (.04, .4, .74), 16)]
    elif clip == 'Revolcon': f += [pasto(t, (.1*(-1)**k, .05, .2), 12, .9) for k, t in enumerate((.95, 1.6, 2.0, 2.4, 2.8, 3.2, 3.6))] + [polvo(t, (0, 0, .1), 16, .5, (.4, 1.4)) for t in (.95, 1.7, 2.3, 2.9, 3.5)] + [bufa(2.0, .3), bufa(5.4, .3)]
    elif clip == 'Toma_mate': f += [emisor(nombre='vapor', nodo='Mate', pos=[0, .10, 0], sin_escala=True, tex='humo', add=False, ventana=[0, D], cantidad=22, vida=1.2, radio=.02, vel=[.12, .34], dir=[0, 1, 0], abre=14, tam=[.03, .13], curva=CRECE, rampa=BLANCO_(.36), giro=[-1, 1], suave=.05), bufa(3.55, .7, 34, .36, v=(.3, .8), tam=(.06, .22), vida=1.0)]
    elif clip == 'Se_rasca': f += [polvo(I[2], (0, 0, -1.0), 40, .4), terrones(I[1], (0, .3, -.8), 10)]
    elif clip == 'Levanta_tronco': f += suelo(I[3], (.1, 0, .35), .8) + [polvo(I[1], (0, 0, .4), 14, .5)]
    elif clip == 'La_mosca': f += choque(I[1], (0, 1.45, .55), 1.0) + choque(I[0], (.26, 1.16, .68), .5)
    elif clip == 'Se_estrella': h, = I; z = q['golpes'][0][3] if q['golpes'] else 2.4; f += trote(.55, h, 110, 1.4) + choque(h, (0, 1.0, z), 1.5) + suelo(h + .02, (0, 0, z - .3), 1.0) + [pasto(h + .1, (0, 2.6, z), 20, .5)]
    elif clip == 'Victoria': a, p, s_ = I; f += [bufa(a, .8, 70, .5, (0, .5, 1), (1.2, 2.6), (.08, .34), 'Mandibula', (0, 0, .12)), polvo(p, (-.98, 0, .1), 26, .2)]
    elif clip == 'Golpe_fuerte': f += choque(I[0], (.04, 1.2, .74), 1.0, (0, .3, -.4)) + suelo(I[1], (0, 0, -.45), .8)
    elif clip == 'Muerte': f += choque(I[0], (.04, 1.2, .74), 1.0, (0, .3, -.4)) + suelo(I[3], (0, 0, .85), 1.7) + [polvo(I[3] + .02, (0, 0, .85), 60, .6, (1.6, 5.0), (.3, .9), .46), polvo(5.98, (-1.0, 0, .4), 26, .3)]
    elif clip in ('Golpe', 'Bloqueo'): f += choque(I[0] if I else .03, (0, 1.0, 1.0) if I else (.06, 1.2, .74), .8, (0, .3, .6 if I else -.4))
    elif clip == 'Correr_loop': f += trote(-1, 9, 90, 1.4)
    return f.dic()

# ------------------------------------------------------------------------------ guion
def guiones(T):
    I = T['_pega']; h = lambda c, i=0: I[c][i]; fin = lambda c: T[c]['dura'] - .02
    def A_(c, *g, le=(), gr=(), a=.012, corta=0.0, t1=None, amigo=None, **k): k.setdefault('suelta', T[c]['dura'] - .5); k.setdefault('dmin', 4.5); k.setdefault('sube_', -.17); return dict(E(TB.DE[c]['nombre'], c, t1 or fin(c) - corta, Auto(*g, **k), tiembla=[(h(c, i), a*2.4) for i in gr], lento=[(h(c, i), d) for i, d in le]), tabla=TB.DE[c], amigo=amigo)
    A = [
        E('El tanque del pelotón: pone el escudo y pone el cuerpo', 'Idle_loop', 3.0, C(0, 24, 5, 6.0, -.10, 1.00, 0), C(3.0, 44, 4, 4.8, -.05, 1.12, 0), titulo=True),
        E('Te vio', 'Te_vio', fin('Te_vio'), C(0, 30, 4, 4.6, 0, 1.12, 0), C(.50, 28, 3, 3.5, 0, 1.34, .1, 'd'), C(1.3, 34, 3, 3.8, 0, 1.22, .1), C(1.72, 40, 3, 3.4, 0, 1.30, .15), C(2.4, 46, 5, 5.0, 0, 1.02, .1), C(3.4, 50, 5, 5.0, 0, 1.0, .1)),
        A_('Escudazo', (0, 52, 5, 1), (.6, 60, 5, .97), (2.4, 46, 6, 1), gr=(0,), le=((0, .14),)),
        A_('Cabezazo', (0, 54, 5, 1), (.7, 62, 4, .96), (2.9, 46, 6, 1), gr=(0,), le=((0, .14),)),
        A_('Embestida', (0, 42, 6, 1), (1.2, 50, 5, 1), (2.0, 68, 5, 1), (4.9, 52, 7, 1), gr=(2,), a=.016, le=((2, .18),), dmin=4.6, dmax=9, tomas=((1.40, 'golpe', ((1.4, 66, 4, 1), (4.9, 58, 7, 1)), 5.0, 8.0),)),
        A_('Cornada_al_cielo', (0, 50, 6, 1), (.9, 58, 5, 1), (1.8, 54, 2, 1), (4.2, 46, 6, 1), gr=(0,), le=((0, .12),)),
        A_('Topadora', (0, 48, 6, 1), (1.0, 60, 6, 1), (2.1, 70, 6, 1), (3.6, 56, 7, 1), gr=(0, 3), a=.009),
        A_('Barrido', (0, 40, 14, 1), (1.1, 48, 17, 1), (3.4, 38, 10, 1), gr=(0, 2), a=.009, le=((2, .10),), dmin=5.0),
        A_('Pisoton', (0, 44, 9, 1), (1.1, 54, 10, 1), (3.3, 46, 8, 1), gr=(0,), a=.018, le=((0, .14),), dmin=5.4),
        A_('Rompesuelo', (0, 44, 9, 1), (1.2, 54, 10, 1), (4.4, 46, 11, 1), gr=(0,), a=.014, le=((0, .10),), t1=4.0),
        A_('Planchazo', (0, 48, 6, 1), (.95, 58, 4, 1), (1.5, 62, 7, 1), (5.4, 44, 9, 1), gr=(0,), a=.022, le=((0, .18),), dmin=4.8),
        A_('Lazo_de_lana', (0, 44, 8, 1), (1.3, 54, 8, 1), (2.2, 60, 6, .98), (4.8, 48, 7, 1), gr=(2,), t1=4.2),
        A_('Abrazo_blindado', (0, 50, 6, 1), (1.4, 58, 5, .96), (3.3, 48, 5, .96), (5.6, 40, 6, 1), gr=(1, 2, 3), a=.006),
        A_('Bola_Bolita', (0, 42, 7, 1), (1.1, 54, 7, 1), (2.4, 46, 6, 1), (4.4, 40, 6, 1), le=((1, .12),)),
        A_('Resoplido', (0, 50, 5, 1), (1.1, 58, 5, .98), (4.0, 50, 7, 1), gr=(0,), a=.007),
        A_('Bramido', (0, 40, 7, 1), (1.4, 46, 6, .96), (2.6, 52, 8, 1), (5.0, 42, 8, 1), gr=(0,), a=.014, dmin=4.8),
        A_('Trineo', (0, 48, 7, 1), (1.1, 58, 6, 1), (1.9, 68, 6, 1), (4.9, 52, 8, 1), gr=(1,), le=((1, .14),), dmax=9, tomas=((1.50, 'golpe', ((1.5, 60, 5, 1), (4.9, 54, 8, 1)), 5.0, 8.0), (2.42, 'solo', ((2.4, 52, 7, 1), (4.9, 40, 6, 1)), 4.8, 6.5))),
        A_('Muro', (0, 58, 9, 1), (1.0, 66, 9, 1), (3.0, 84, 9, 1), (5.0, 96, 9, 1), gr=(0, 2), a=.010, dmin=6.0, amigo=('zorrillo', 'Cuerpo_a_tierra', .30, -1.55, 0, 1.0, -.55)),
        A_('Devuelve_el_golpe', (0, 52, 5, 1), (1.2, 60, 5, .97), (4.0, 56, 7, 1), gr=(1,), a=.014, le=((1, .16),), suelta=3.98),
        A_('Estampida', (0, 44, 8, 1), (1.4, 54, 7, 1), (3.0, 60, 9, 1), (5.2, 56, 8, 1), (6.6, 44, 6, 1), (9.4, 34, 6, 1), gr=(0, 1, 2), a=.014, le=((2, .18),), dmin=5.0, dmax=9.5, tomas=((6.55, 'solo', ((6.5, 44, 5, 1), (9.4, 30, 5, 1)), 4.2, 5.5),)),
        E('Bisonte Blindado, a la orden. Y Bolita, que da las órdenes', 'Saludo', fin('Saludo'), C(0, 30, 4, 4.8, 0, 1.06, 0), C(.6, 26, 3, 3.6, 0, 1.30, .02), C(3.2, 20, 3, 3.5, 0, 1.32, .02), apaga=.5),
    ]
    B = [
        E('El más grande del pelotón. Y el más cuidadoso', 'Idle_loop', 3.6, C(0, 20, 5, 6.0, -.10, 1.00, 0), C(3.6, 40, 4, 3.9, 0, 1.28, .02), titulo=True),
        E('Teje con su propia lana. Le queda chueco y le da lo mismo', 'Teje', fin('Teje'), C(0, 32, 9, 4.8, 0, .74, .10), C(2.2, 30, 9, 3.7, .02, .70, .22), C(4.0, 28, 9, 3.6, .02, .70, .22), C(4.5, 26, 6, 3.9, 0, .86, .12), C(7.4, 34, 7, 4.5, 0, .80, .10)),
        E('Bolita tenía frío', 'Bufanda_para_Bolita', fin('Bufanda_para_Bolita'), C(0, 30, 5, 4.4, 0, 1.16, .05), C(1.6, 32, 4, 3.4, .05, 1.26, .12), C(3.2, 32, 4, 2.9, .10, 1.28, .20), C(4.8, 30, 4, 3.0, .08, 1.30, .18), C(7.0, 28, 4, 3.9, .02, 1.24, .08)),
        E('Bolita manda. Él obedece', 'Se_esconde', fin('Se_esconde'), C(0, 38, 6, 5.0, 0, .96, .05), C(.7, 36, 7, 4.6, 0, .84, .15), C(2.0, 34, 7, 4.8, 0, .90, .20), C(3.2, 32, 6, 4.4, 0, .86, .15), C(6.4, 36, 6, 4.8, 0, .92, .05)),
        E('Mira dónde pisa. Siempre', 'Casi_la_pisa', fin('Casi_la_pisa'), C(0, 36, 6, 4.9, 0, 1.0, .05), C(.8, 38, 7, 4.5, .05, 1.02, .16, 'd'), C(2.3, 37, 8, 4.4, .08, .98, .20), C(3.2, 36, 9, 3.4, .13, .60, .36), C(4.2, 36, 9, 3.1, .15, .54, .38), C(5.0, 34, 7, 3.8, .08, .82, .25), C(6.8, 30, 5, 4.5, 0, 1.06, .08)),
        E('Se arregla en el reverso del escudo', 'Espejo', fin('Espejo'), C(0, 44, 5, 4.6, 0, 1.06, .1), C(1.3, 50, 4, 3.4, 0, 1.24, .2), C(4.5, 46, 4, 3.0, 0, 1.28, .2), C(7.0, 40, 5, 4.2, 0, 1.12, .1)),
        E('Rasquidos: nivel bisonte', 'Se_rasca', fin('Se_rasca'), C(0, 62, 6, 5.4, 0, 1.0, -.2), C(1.2, 66, 5, 4.4, .02, 1.16, -.15), C(3.5, 62, 5, 4.2, .02, 1.18, -.15), C(4.0, 60, 6, 5.4, 0, 1.0, -.25, 'd'), C(5.4, 48, 6, 4.6, 0, 1.0, -.10), C(7.6, 34, 5, 4.4, 0, 1.12, .0)),
        E('El pelotón entero en su escudo. Él va en el medio', 'La_foto_del_peloton', fin('La_foto_del_peloton'), C(0, 38, 17, 5.0, 0, .62, .42), C(1.4, 38, 21, 4.2, .02, .54, .62), C(2.8, 34, 20, 3.9, .02, .58, .62), C(4.2, 36, 15, 3.6, .02, .70, .55), C(5.6, 38, 14, 3.5, .04, .70, .55), C(7.6, 38, 16, 4.4, 0, .64, .48)),
        E('Hora del mate', 'Toma_mate', fin('Toma_mate'), C(0, 36, 6, 4.9, 0, .92, .05), C(1.6, 38, 5, 3.4, .05, .96, .20), C(3.4, 36, 5, 3.6, .02, 1.06, .12), C(4.6, 32, 4, 3.8, .04, 1.18, .02), C(5.4, 30, 4, 3.9, .02, 1.16, .0), C(7.4, 36, 5, 4.6, 0, 1.0, .05)),
        E('Entrena con lo que pilla', 'Levanta_tronco', fin('Levanta_tronco'), C(0, 42, 6, 5.4, 0, 1.0, .05), C(2.1, 44, 5, 5.4, 0, 1.04, .05), C(3.2, 42, 3, 6.0, 0, 1.24, .05), C(4.9, 40, 4, 5.6, 0, 1.14, .05), C(5.1, 42, 7, 4.2, .06, .94, .15, 'd'), C(7.0, 36, 6, 4.4, .04, 1.0, .10)),
        E('Una mosca contra un escudo de cuarenta kilos', 'La_mosca', fin('La_mosca'), C(0, 34, 4, 4.5, 0, 1.14, .05), C(1.6, 32, 3, 3.4, .02, 1.26, .15), C(2.9, 34, 3, 3.4, .04, 1.26, .15), C(3.6, 34, 3, 3.8, 0, 1.28, .10), C(4.4, 38, 3, 4.9, 0, 1.34, .10), C(6.6, 30, 4, 4.2, 0, 1.22, .05)),
        E('Marcha', 'Caminar_loop', 2.08, C(0, 62, 5, 5.0, 0, 1.0, 0), C(2.08, 40, 5, 4.6, 0, 1.02, 0), vel=.65),
        E('Y si corre, tiembla el piso', 'Correr_loop', 1.8, C(0, 74, 5, 5.6, 0, 1.0, 0), C(1.8, 46, 5, 5.0, 0, 1.0, 0), vel=2.3),
        E('No todas las embestidas salen bien', 'Se_estrella', fin('Se_estrella'), Auto((0, 52, 6, 1), (1.4, 64, 5, 1), (3.0, 52, 5, 1), (6.0, 40, 6, 1), dmin=4.8, dmax=8), tiembla=[(h('Se_estrella'), .034)], lento=[(h('Se_estrella'), .16)]),
        E('Le pegan fuerte y vuelve a su puesto', 'Golpe_fuerte', fin('Golpe_fuerte'), C(0, 46, 5, 4.9, 0, .98, 0), C(.6, 42, 7, 4.8, 0, .80, -.15), C(3.0, 34, 5, 4.7, 0, 1.0, 0), tiembla=[(.04, .02), (.62, .020)]),
        E('Mareado', 'Aturdido_loop', 2.0, C(0, 24, 4, 4.4, 0, 1.16, 0), C(2.0, 42, 4, 4.0, 0, 1.18, 0)),
        E('Se revuelca en el pasto cuando no hay nadie mirando', 'Revolcon', fin('Revolcon'), C(0, 46, 9, 5.2, 0, .86, .05), C(1.0, 58, 22, 4.9, .10, .40, .05), C(2.6, 66, 25, 4.5, .10, .36, .02), C(4.0, 56, 16, 4.7, .05, .56, .05), C(6.2, 38, 7, 4.8, 0, .98, .05)),
        E('Duerme con su ovillo', 'Duerme_loop', 5.0, C(0, 50, 8, 5.2, 0, .82, .05), C(5.0, 32, 7, 4.7, .02, .84, .08)),
        E('Gana, y baila donde lo vea todo el mundo', 'Victoria', fin('Victoria'), C(0, 32, 3, 4.9, 0, 1.06, 0), C(.95, 30, 1.5, 5.9, 0, 1.38, 0, 'd'), C(2.4, 32, 2, 5.8, 0, 1.36, 0), C(3.4, 30, 4, 4.9, 0, 1.04, 0), C(4.4, 28, 4, 4.6, 0, 1.04, 0), C(7.0, 30, 4, 4.0, 0, 1.20, 0)),
        E('Antes de caer, deja a Bolita a salvo', 'Muerte', fin('Muerte'), C(0, 46, 5, 4.9, 0, .98, 0), C(1.0, 44, 6, 4.2, 0, .98, .20), C(2.6, 42, 5, 4.2, .05, 1.10, .10), C(3.4, 44, 8, 4.0, .30, .72, .40), C(4.3, 46, 8, 5.0, .20, .84, .35), C(4.7, 50, 12, 5.8, .15, .60, .55, 'd'), C(6.2, 50, 13, 5.2, .25, .40, .70), C(8.2, 46, 13, 3.9, .60, .36, .80), tiembla=[(.05, .014), (4.95, .034)], apaga=.7),
    ]
    for e_, g_ in zip(B, (0, 196, 62, 118, 304, 236, 150, 40, 200, 330, 90, 0, 0, 0, 20, 0, 270, 180, 100, 0)): e_['campo'] = g_
    return dict(ataques=A, vida=B)

# ------------------------------------------------------------------------------ rodaje: el del halcón, con el letrero que explica el ataque
def etiqueta(i, e):
    """Número y nombre; si es un ataque, su daño, una ficha por estado con su color y cómo se esquiva."""
    k = 3; tb = e.get('tabla'); p, pn = letra(27*k, 650), letra(24*k, 800); d0 = ImageDraw.Draw(Image.new('L', (4, 4))); L = lambda t, f: d0.textlength(t, font=f); num = '' if i is None and not tb else f'{i + 1:02d}' if not tb else f"{[q['clip'] for q in TB.ATAQUES].index(tb['clip']) + 1:02d}"; FO = (26, 38, 56)
    if not tb:
        sp = 16*k if num else 0; w, h = int(L(num, pn) + L(e['texto'], p) + sp + 46*k), 48*k; I = Image.new('RGBA', (w, h), (*FO, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), h//2, fill=228); I.putalpha(m); d = ImageDraw.Draw(I); d.text((22*k, h/2), num, font=pn, fill=(*ORO, 255), anchor='lm'); d.text((22*k + L(num, pn) + sp, h/2), e['texto'], font=p, fill=(*CLARO, 255), anchor='lm'); return np.array(I.resize((w//k, h//k), Image.LANCZOS))
    pf, pq, pd = letra(21*k, 750), letra(20*k, 600), letra(21*k, 700); da = '' if not tb['danio'] else (f"{tb['golpes']} de " if tb['golpes'] > 1 else '') + TB.num(tb['danio']) + (f" + {TB.num(tb['extra'])}" if tb['extra'] and tb['golpes'] == 1 else '') + ' × ATQ'; F = [(TB.texto_estado(q), TB.color(q)) for q in tb['estados']] or [('Los de atrás reciben 60 % menos por 6 s', '#7fd0ff')]; esq = 'Esquiva: ' + tb['esquiva']
    w1 = L(num, pn) + 16*k + L(tb['nombre'], p) + (L(da, pd) + 26*k if da else 0); w2 = sum(L(t, pf) + 40*k for t, _ in F) + 9*k*(len(F) - 1); w3 = L(esq, pq); w, h = int(max(w1, w2, w3) + 46*k), 124*k; I = Image.new('RGBA', (w, h), (*FO, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 22*k, fill=230); I.putalpha(m); d = ImageDraw.Draw(I); x = 22*k
    d.text((x, 25*k), num, font=pn, fill=(*ORO, 255), anchor='lm'); x += L(num, pn) + 16*k; d.text((x, 25*k), tb['nombre'], font=p, fill=(*CLARO, 255), anchor='lm'); x += L(tb['nombre'], p) + 26*k; da and d.text((x, 25*k), da, font=pd, fill=(255, 214, 150, 255), anchor='lm'); x = 20*k
    for t, c in F: c = tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)); a = L(t, pf) + 40*k; d.rounded_rectangle((x, 45*k, x + a, 78*k), 16*k, fill=(*c, 255)); d.ellipse((x + 11*k, 57*k, x + 20*k, 66*k), fill=(*FO, 255)); d.text((x + 28*k, 61.5*k), t, font=pf, fill=(24, 32, 48, 255), anchor='lm'); x += a + 9*k
    d.text((22*k, 101*k), esq, font=pq, fill=(222, 232, 244, 255), anchor='lm'); return np.array(I.resize((w//k, h//k), Image.LANCZOS))
class Rodaje(PV.Rodaje):
    def __init__(s, video, i, e=None):          # en los ataques el rival cae a la izquierda: el letrero va a la derecha
        PV._CAMPO = PV._CAMPO or Puesto(); PV._CAMPO.gira((e or guiones(tiempos())[video][i]).get('campo', 0)); super().__init__(video, i, e); s.R = etiqueta(i if video == 'vida' else None, s.e); s.R = np.pad(s.R, ((0, 0), (max(0, W - 60 - s.R.shape[1]) if s.e.get('tabla') else 0, 0), (0, 0))); T = Image.new('RGBA', (1000, 74), (238, 244, 252, 0)); f = letra(48, 900)
        for dx, dy, col in ((2, 3, (22, 36, 58, 200)), (0, 0, (*CLARO, 255))): ImageDraw.Draw(T).text((2 + dx, 4 + dy), 'BISONTE BLINDADO', font=f, fill=col)
        s.Tt = np.array(T); a = s.e.get('amigo'); s.am = Escena(AMIGOS[a[0]]) if a and os.path.exists(AMIGOS[a[0]]) else None
    def cuadro(s, tv, letrero=True):
        """Si la escena lleva un compañero del pelotón, entra detrás del escudo: (quién, animación, x, z, giro, tamaño, desde qué segundo suyo parte)."""
        if s.am is None: return super().cuadro(tv, letrero)
        _, c, x, z, g, k, t0 = s.e['amigo']; t = max(0.0, s.reloj(tv) + t0); D = s.am.duracion(c); h = math.radians(g); R = np.array([[math.cos(h), 0, math.sin(h)], [0, 1, 0], [-math.sin(h), 0, math.cos(h)]]); q = s.st.sobre_piso(s.st.triangulos(s.am, s.am.pose(c, min(t, D)), **LUZ_JUEGO)); P = np.asarray(q[0], float)
        P = (P @ R.T)*k + [x, 0, z]; j = s.auto.toma(s.reloj(tv)) if s.auto else 0; v = s.fondos[j]; s.fondos[j] = (v[0], [*v[1], (P.astype(q[0].dtype), *q[1:])])
        try: return super().cuadro(tv, letrero)
        finally: s.fondos[j] = v
for k_, v_ in dict(GLB=GLB, REC=REC, OUT=OUT, TIEMPOS=TIEMPOS, _lee=_lee, efectos=efectos, guiones=guiones, Aerodromo=Puesto, cielo_claro=amanecer, Rodaje=Rodaje).items(): setattr(PV, k_, v_)
rodar, mirar, tiempos, lee_eventos = PV.rodar, PV.mirar, PV.tiempos, PV.lee_eventos
if __name__ == '__main__':
    sys.modules['bisonte_video'] = sys.modules['__main__']; a = sys.argv[1:]
    if a[0] == 'tiempos':
        import bisonte_clips; os.makedirs(OUT, exist_ok=True); q = lee_eventos(); q['_pega'] = {k: list(v) for k, v in bisonte_clips.estados().items()}; json.dump(q, open(TIEMPOS, 'w')); print({k: (len(v['golpes']), len(v['suelo']), len(v['dichos'])) for k, v in q.items() if k[0] != '_'})
    elif a[0] == 'mirar': mirar(a[1], int(a[2]), a[3], [int(x) for x in a[4].split(',')] if len(a) > 4 and a[4] != '-' else None, tramos=tuple(float(x) for x in a[5].split(',')) if len(a) > 5 else None)
    elif a[0] == 'prueba': r = Rodaje(a[1], int(a[2])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[3].split(',')]; o = Image.new('RGB', (W*len(ims), H)); [o.paste(q, (k*W, 0)) for k, q in enumerate(ims)]; o.save(a[4], quality=88)
    elif a[0] == 'rodar': rodar(a[1], [int(x) for x in a[2:]] or None)
    elif a[0] == 'junta': import bisonte_sonido; bisonte_sonido.junta(a[1], a[2])
