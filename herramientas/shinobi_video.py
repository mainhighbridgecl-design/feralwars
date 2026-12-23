"""Videos del Sapo ninja: uno con sus ataques y otro con su personalidad. Cámara, rótulos, partículas y un muñeco de práctica disfrazado de husky.

Uso: python3 herramientas/shinobi_video.py mirar <ataques|vida> 6 salida.jpg [escenas]    cuadros chicos de cada escena
     python3 herramientas/shinobi_video.py prueba <video> <escena> 0.5,1.2 salida.jpg
     python3 herramientas/shinobi_video.py rodar <video> [escenas] | junta <video> salida.mp4
"""
import math, os, subprocess, sys
import multiprocessing as mp
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'espectro_elementos')); RAIZ = os.path.dirname(AQUI)
from lamina_personaje import *
from prismas import *
from shinobi_poses import k1, ks as claves, sube, pulso, campana, lim, giro as gir_, TAU
import vfx
from vfx import emisor, luz, halo
import shinobi_ataques, shinobi_clips
GLB = os.environ.get('SHINOBI', os.path.join(RAIZ, 'arte3d/pruebas/shinobi/Sapo_ninja.glb')); OUT = os.environ.get('SALIDA', '/tmp/shinobi_video'); W, H, FPS = 1280, 720, 30; HUSKY = os.path.join(OUT, 'husky.glb'); T_ = {}
TIEMPOS = os.path.join(OUT, 'tiempos.json')


# ------------------------------------------------------------------------------ el muñeco de práctica: un saco disfrazado de su rival, el husky ninja
def hacer_husky(ruta):
    m = Modelo('Husky_de_paja', 5); m.material('Pelo', (.5, .5, .5), rug=.85); X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
    s0, s1, pa, pj, pal, neg, ne2, gr, bl, roj, cel, rosa = (rgb(c) for c in ('#d9b479', '#a97f49', '#f2cf63', '#c99a35', '#8a5a33', '#2b2a3c', '#3d3c54', '#8d93ab', '#f5f3ee', '#d8392f', '#4fb4ff', '#f08c9a'))
    m.pieza('Suelo', (0, 0, 0)); [m.caja(V(0, .020, 0), uni(V(math.cos(a), 0, math.sin(a))), Y, uni(V(-math.sin(a), 0, math.cos(a))), (.160, .018, .024), pal, b=.3) for a in (.5, .5 + math.pi/2)]
    m.pieza('Palo', (0, .02, 0), 'Suelo'); m.tubo([V(0, 0, 0), V(.006, .30, 0), V(0, .66, 0)], [.022, .020, .020], [pal, s1], n=6, jit=.08); m.tubo([V(-.270, .500, 0), V(0, .492, 0), V(.270, .505, 0)], [.015, .017, .015], pal, n=6, jit=.08)
    m.loft([ovalo((0, y, 0), X, Z, r, r*.86, n=11, p=2.2) for y, r in ((.225, .060), (.252, .124), (.330, .156), (.420, .152), (.500, .124), (.548, .066))], lambda u, k, c, n: neg if k % 3 else ne2, jit=.07)
    m.tubo([V(.150*math.sin(a), .315, .130*math.cos(a)) for a in np.linspace(0, TAU, 14)], [.017]*14, roj, n=5, tapas=(False, False)); [m.tubo([V(s*.10, .53, .075), V(-s*.02, .42, .134), V(-s*.10, .32, .118)], [.009]*3, roj, n=4) for s in (1, -1)]          # traje negro con ribetes
    m.caja(V(0, .435, .131), X, Y, Z, (.052, .040, .006), bl, b=.3); [m.tubo([V(-.030*s, .463, .140), V(.030*s, .407, .140)], [.0055]*2, roj, n=4) for s in (1, -1)]          # una X en el pecho
    for s in (1, -1):
        m.tubo([V(s*.150, .503, 0), V(s*.215, .500, 0), V(s*.246, .500, 0)], [.040, .036, .030], neg, n=7); m.tubo([V(s*.248, .500 + .028*math.cos(a), .028*math.sin(a)) for a in np.linspace(0, TAU, 9)], [.007]*9, roj, n=4)
        for i in range(6): a = TAU*i/6; m.mechon(V(s*.255, .500, 0), uni(V(s, .4*math.sin(a) - .1, .4*math.cos(a))), .085, .010, .008, pa, pj, arriba=Y)
    for i in range(9): a = TAU*i/9; m.mechon(V(.05*math.sin(a), .235, .05*math.cos(a)), uni(V(.5*math.sin(a), -1, .5*math.cos(a))), .085, .012, .008, pa, pj, arriba=V(math.sin(a), .3, math.cos(a)))
    c = V(0, .700, 0); m.pieza('Cara', (0, .555, 0), 'Palo'); cap = lambda u, k, q, n: (bl if q[1] < c[1] + .012 else gr) if q[2] > .085 and abs(q[0]) < .115 else (neg if k % 2 else ne2)
    m.loft([ovalo(c + V(0, y, 0), X, Z, r, r*.95, n=16, p=2.1) for y, r in ((-.145, .045), (-.115, .110), (-.050, .158), (.020, .168), (.085, .150), (.128, .095), (.145, .030))], cap, jit=.05); m.tubo([V(.056*math.sin(a), .560, .056*math.cos(a)) for a in np.linspace(0, TAU, 11)], [.015]*11, roj, n=5)
    m.loft([ovalo(c + V(0, -.045 + .010*z, .140 + .075*z), X, Y, r, r*.72, n=10) for z, r in ((-.2, .074), (.35, .064), (.85, .048), (1.0, .026))], lambda u, k, q, n: bl, jit=.04); m.gema(c + V(0, -.016, .222), uni(V(0, .5, 1)), .024, .018, neg, 'Pelo', n=8); m.mechon(c + V(.018, -.070, .180), (.15, -1, .5), .070, .022, .008, rosa, rosa, arriba=Z)
    for s in (1, -1):
        m.mechon(c + V(s*.095, .095, .010), uni(V(s*.42, 1, -.05)), .150, .058, .030, neg, neg, arriba=Z); m.mechon(c + V(s*.097, .105, .034), uni(V(s*.42, 1, -.05)), .100, .032, .010, rosa, bl, arriba=Z)
        m.gema(c + V(s*.062, .032, .148), uni(V(s*.35, .1, 1)), .036, .012, bl, 'Pelo', n=9, h2=.01); m.gema(c + V(s*.060, .030, .160), uni(V(s*.3, .1, 1)), .023, .008, cel, 'Pelo', n=8, h2=.01); m.gema(c + V(s*.058, .029, .169), uni(V(s*.3, .1, 1)), .010, .005, neg, 'Pelo', n=6)
        m.tubo([c + V(s*.030, .066, .166), c + V(s*.100, .092, .138)], [.010, .008], neg, n=5)
    m.loft([ovalo(c + V(0, y, -.004), X, Z, r, r*.96, n=16, p=2.1) for y, r in ((.082, .1610), (.120, .1140))], bl, tapas=(False, False), jit=.03); m.gema(c + V(0, .100, -.146), -Z, .026, .020, bl, 'Pelo', n=7); [m.mechon(c + V(s*.012, .095, -.155), uni(V(s*.45, -.55, -1)), .19, .024, .008, bl, gr) for s in (1, -1)]
    m.hornear_luz(dist=.3, minimo=.45, gama=.85, tinte=(1, .92, .86)); m.escribir(ruta)

def bamboleo(t, golpes, f=2.6, ap=3.4):
    """Cuánto se inclina: golpes = [(segundo, fuerza hacia atrás, hacia el lado)]."""
    x = z = 0.0
    for a, fx, fz in golpes:
        if t >= a: q = math.exp(-ap*(t - a))*math.sin(TAU*f*(t - a)); x += fx*q; z += fz*q
    return x, z
def rival(z=1.15, x=0.0, golpes=(), vuela=None, camino=None, fuera=None):
    """vuela = (segundo, cuánto dura, alto, corrimiento x, z, vueltas, cómo queda acostado); camino = función(t) -> corrimiento; fuera = aplastado desde ese segundo."""
    return dict(p=(x, z), golpes=list(golpes), vuela=vuela, camino=camino, aplasta=fuera)
def lugar_rival(q, t):
    """Matriz del muñeco: dónde está, cómo gira y si va por el aire."""
    x, z = q['p']; y = 0.0; ang = math.atan2(-x, -z) if q.get('mira') is None else math.radians(q['mira']); R = ry(ang); s = np.ones(3); ex = 0.0
    if q['camino']: d = q['camino'](t); x, y, z = x + d[0], y + d[1], z + d[2]; ex = d[3] if len(d) > 3 else 0.0
    if q['vuela'] and t > q['vuela'][0]:
        a, du, al, dx, dz, vu, fin = q['vuela']; u = lim((t - a)/du); v = 1 - (1 - u)**1.4; b1 = lim((t - a - du)/.24); b2 = lim((t - a - du - .24)/.16); x += dx*(v + .10*b1); z += dz*(v + .10*b1); y += al*4*u*(1 - u) + (.09*4*b1*(1 - b1) + .03*4*b2*(1 - b2) if u >= 1 else 0); ex = (360*vu + fin)*(u**.9); y += .13*math.sin(math.radians(abs(ex) % 180))**2
    R = R @ rx(math.radians(-ex))
    if q['aplasta'] and t > q['aplasta']: k = k1(t, (q['aplasta'], 1), (q['aplasta'] + .04, .12, 'l')); s = np.array([1 + (1 - k)*.45, k, 1 + (1 - k)*.45])
    M = np.eye(4); M[:3, :3] = R*s; M[:3, 3] = (x, y, z); return M


# ------------------------------------------------------------------------------ partículas
CRECE = [[0, .45], [.3, 1.0], [1, 1.5]]; HUMO_ = lambda a=.55, c=(.62, .60, .80), d=(.80, .80, .95): [[0, [*c, 0]], [.10, [*c, a]], [.5, [*d, a*.7]], [1, [*d, 0]]]
ORO_ = [[0, [4.0, 3.2, 1.8, 1]], [.5, [3.4, 1.7, .4, .95]], [1, [1.8, .4, .1, 0]]]; VIO_ = [[0, [2.6, 1.8, 4.0, 1]], [.5, [1.6, .6, 3.4, .9]], [1, [.7, .1, 1.8, 0]]]; ROJ_ = [[0, [4.0, 1.4, .9, 1]], [.5, [3.4, .35, .2, .9]], [1, [1.6, .05, .05, 0]]]
FUEGO = [[0, [3.4, 2.6, 1.4, 0]], [.08, [3.2, 2.0, .7, .9]], [.35, [2.6, .9, .15, .8]], [.7, [1.2, .25, .05, .5]], [1, [.3, .06, .03, 0]]]
def humo(t, p, n=36, r=.30, v=(.5, 1.9), tam=(.35, .85), a=.55, vida=.95, dir=(0, 1, 0), abre=180, **k): return emisor(nombre='humo', nodo='Mundo', pos=list(p), tex='humo', add=False, ventana=[t, t + .06], una_vez=True, cantidad=n, vida=vida, radio=r, vel=list(v), dir=list(dir), abre=abre, amort=3.0, grav=[0, .35, 0], tam=list(tam), curva=CRECE, rampa=k.pop('rampa', HUMO_(a)), giro=[-1.2, 1.2], suave=.22, **k)
def polvareda(t, p, n=26, r=.25, v=(.7, 2.4), tam=(.22, .60), a=.42, **k): return emisor(nombre='polvareda', nodo='Mundo', pos=[p[0], .05, p[2]], tex='humo', add=False, ventana=[t, t + .05], una_vez=True, cantidad=n, vida=.8, forma='anillo', anillo=[r, .05], vel_radial=list(v), vel=[.1, .5], abre=25, amort=2.8, tam=list(tam), curva=CRECE, rampa=[[0, [.70, .72, .84, 0]], [.12, [.70, .72, .84, a]], [1, [.80, .84, .96, 0]]], giro=[-1, 1], suave=.18, **k)
def chispas(t, p, n=60, f=1.0, dir=(0, .3, 1), abre=70, rampa=ORO_, **k): return emisor(nombre='chispas', nodo='Mundo', pos=list(p), tex='chispa', ventana=[t, t + .04], una_vez=True, cantidad=n, vida=.50, radio=.05, vel=[1.6*f, 6.2*f], dir=list(dir), abre=abre, grav=[0, -7.5, 0], amort=2.0, alinear=True, estira=.10, est_max=6, tam=[.05, .11], rampa=rampa, **k)
def fogonazo(t, p, tam=1.6, col=(3.2, 2.6, 1.8), dura=.14):
    """Destello del golpe: chico y corto, para que se vea quién pega y a quién. El halo suave apenas tiñe."""
    return [halo(nodo='Mundo', pos=list(p), tex='destello', tam=tam*.70, color=[*[c*.80 for c in col], .55], pulso=0, ventana=[t, t + dura], curva_t=[[t, .5], [t + .025, 1.0], [t + dura, .02]]), halo(nodo='Mundo', pos=list(p), tex='suave', tam=tam*.95, color=[*[c*.28 for c in col], .26], pulso=0, ventana=[t, t + dura], curva_t=[[t, .6], [t + .025, 1], [t + dura, .02]])]
def destello(t, p, col=(1.0, .8, .5), e=3.0, al=2.0, dura=.25): return luz(nodo='Mundo', pos=list(p), color=list(col), energia=e, alcance=al, ventana=[t, t + dura], curva_t=[[t, 1], [t + dura, 0]])
class Fx:
    def __init__(s): s.E, s.H, s.L = [], [], []
    def __iadd__(s, x):
        for q in (x if isinstance(x, (list, tuple)) else [x]): (s.H if 'pulso' in q else (s.L if 'energia' in q else s.E)).append(q)
        return s
    def golpe(s, t, p, f=1.0, rampa=ORO_, dir=(0, .3, 1), col=(3.2, 2.6, 1.8), n=46): s += chispas(t, p, int(n*f), .8 + .3*f, dir, 75, rampa); s += fogonazo(t, p, 1.1 + .5*f, col); s += destello(t, p, tuple(c/3.2 for c in col), 1.5*f, 1.8); return s
    def nube(s, t, p, f=1.0): s += humo(t, p, int(34*f), .28*f, tam=(.34, .90)); s += chispas(t, p, 16, .5, (0, 1, 0), 180, VIO_); return s
    def dic(s): return dict(emisores=s.E, halos=s.H, luces=s.L)

# polvo que levantan los pies y las caídas: clip -> (segundo, x, z, cantidad)
POLVO = dict(Voltereta=((.24, 0, 0, 16), (.70, 0, -.14, 22)), Espera_camuflaje=((5.62, -.18, 0, 12),), Espera_se_luce=((4.50, .2, .47, 14),), Patada_giratoria=((.24, 0, 0, 10),), Clones_de_sombra=((2.02, 0, 0, 14), (2.52, 0, .5, 20)), Lenguetazo=((1.10, 0, .2, 16),), Triple_corte=((.62, -.1, .50, 10), (.94, .1, .72, 10)))
def efectos(clip, T):
    """Partículas de cada clip, con los mismos segundos en que pega."""
    f = Fx(); h = T.get(clip); h = h if isinstance(h, (tuple, list)) else ((h,) if h else ())
    if clip == 'Triple_corte':
        for i, a in enumerate(h): f.golpe(a, (.06 - .1*i, .52, 1.02 + .13*i), .9 if i < 2 else 1.7, (ORO_, VIO_, ORO_)[i])
        f += polvareda(h[2], (0, 0, .85), 20)
    elif clip == 'Corte_fantasma':
        f += emisor(nombre='carga', nodo='Mundo', pos=[0, .35, .05], tex='trazo', ventana=[.34, .70], cantidad=70, vida=.32, forma='superficie', radio=.95, vel_radial=[-3.0, -2.3], vel=[0, 0], alinear=True, estira=.34, est_max=7, tam=[.03, .07], rampa=[[0, [2.2, 1.2, 3.6, 0]], [.4, [2.2, 1.2, 3.6, .8]], [1, [3.2, 2.6, 3.8, .95]]])
        f += [emisor(nombre='linea', nodo='Mundo', pos=[0, .45, 1.0], tex='trazo', ventana=[.72, .86], cantidad=60, vida=.22, forma='caja', caja=[.45, .35, 1.0], dir=[0, 0, 1], abre=3, vel=[5, 10], alinear=True, estira=.12, est_max=9, tam=[.02, .05], rampa=[[0, [2.4, 2.2, 3.4, 0]], [.3, [2.4, 2.2, 3.4, .6]], [1, [1.2, .8, 2.4, 0]]]), polvareda(.71, (0, 0, -.1), 18), polvareda(.86, (0, 0, 2.1), 16)]
        for i, a in enumerate(h): f.golpe(a, (.1*(i - 1), .50 + .08*i, 1.12), 1.3, (VIO_, ROJ_, VIO_)[i], (0, .4, .3), (2.6, 1.6, 3.6))
        f.nube(1.98, (0, .45, 2.15)); f.nube(2.26, (0, .45, .05))
    elif clip == 'Caida_del_cielo':
        a = h[0]; f += polvareda(.36, (0, 0, 0), 24); f.nube(.68, (0, 2.12, .16), 1.2); f += emisor(nombre='circulo', nodo='Mundo', pos=[0, .03, 1.15], tex='chispa', ventana=[.9, a], cantidad=50, vida=.5, forma='anillo', anillo=[.52, .02], vel=[.5, 1.4], abre=10, tam=[.03, .06], rampa=ROJ_)
        f.golpe(a, (0, .25, 1.15), 2.6, ORO_, (0, 1, 0)); f += [polvareda(a, (0, 0, 1.15), 60, .35, (1.6, 5.0), (.4, 1.1), .55), humo(a, (0, .2, 1.15), 26, .3, (.6, 2.0)), chispas(a, (0, .2, 1.15), 80, 1.3, (0, 1, 0), 70, ROJ_), luz(nodo='Mundo', pos=[0, .3, 1.15], color=[1, .2, .12], energia=1.6, alcance=1.6, ventana=[.9, a], curva_t=[[.9, 0], [1.3, 1], [a, 1.4]])]
    elif clip == 'Estrella_bumeran':
        for a in h: f.golpe(a, (0, .55, 1.12), 1.4, ORO_, (0, .4, 1 if a < 1.3 else -1))
        f += [polvareda(.78, (0, 0, .1), 14), polvareda(2.04, (0, 0, 0), 18), chispas(2.02, (.42, .58, .30), 26, .8)]; f += fogonazo(2.02, (.42, .58, .34), .9)
    elif clip == 'Rueda_de_cuchillas':
        f += [emisor(nombre='raspa', nodo='Sapo', pos=[0, .06, -.10], sin_escala=True, tex='trazo', ventana=[.64, 1.72], cantidad=200, vida=.34, radio=.05, dir=[0, .5, -1], abre=26, vel=[2.0, 5.5], grav=[0, -8, 0], alinear=True, estira=.22, est_max=7, tam=[.03, .06], rampa=ORO_), emisor(nombre='estela', nodo='Sapo', pos=[0, .10, -.1], sin_escala=True, tex='humo', add=False, ventana=[.62, 1.74], cantidad=90, vida=.8, radio=.10, vel=[.2, .8], tam=[.22, .55], curva=CRECE, rampa=HUMO_(.32), giro=[-1, 1], suave=.2)]
        for a in h: f.golpe(a, (0, .45, 1.10), 1.1)
        f += polvareda(1.76, (0, 0, .1), 26)
    elif clip == 'Torbellino':
        f += [emisor(nombre='viento', nodo='Mundo', pos=[0, .35, .12], tex='trazo', ventana=[.62, 1.66], cantidad=110, vida=.42, forma='anillo', anillo=[.62, .18], vel_tangente=[-6.0, -4.0], vel=[.1, .7], alinear=True, estira=.16, est_max=8, tam=[.025, .055], rampa=[[0, [2.0, 1.8, 3.2, 0]], [.3, [2.0, 1.8, 3.2, .55]], [1, [1.0, .6, 2.4, 0]]]), emisor(nombre='tierra', nodo='Mundo', pos=[0, .05, .12], tex='humo', add=False, ventana=[.62, 1.66], cantidad=80, vida=.7, forma='anillo', anillo=[.55, .1], vel_tangente=[-3.0, -1.6], vel_radial=[.3, 1.0], vel=[.1, .6], tam=[.2, .5], curva=CRECE, rampa=HUMO_(.30), giro=[-1, 1], suave=.2)]
        for i, a in enumerate(h): f.golpe(a, (.1*math.sin(i*3), .52, 1.02), .9)
        f += [polvareda(1.70, (.24, 0, .62), 36, .15, (1.0, 3.4)), chispas(1.70, (.24, .05, .62), 50, 1.1, (0, 1, 0), 60)]
    elif clip == 'Lluvia_de_shurikens':
        f += [polvareda(.32, (0, 0, 0), 16), polvareda(1.12, (0, 0, 0), 16)]; [f.golpe(a, (.14*(i - 2), .10 + (.42 if 0 < i < 4 else 0), 1.12), .6) for i, a in enumerate(h)]
    elif clip == 'Kunai_explosivo':
        b = h[0]; p = (0, .42, 1.15); f += [emisor(nombre='mecha', nodo='Mundo', pos=[.02, .32, .92], tex='chispa', ventana=[.74, b], cantidad=60, vida=.3, radio=.01, dir=[0, 1, 0], abre=60, vel=[.6, 1.8], grav=[0, -3, 0], alinear=True, estira=.08, tam=[.02, .05], rampa=ORO_), luz(nodo='Mundo', pos=[.02, .35, .92], color=[1, .7, .3], energia=.7, alcance=.8, parpadeo=.5, ventana=[.74, b])]
        f += fogonazo(b, p, 5.0, (3.6, 2.6, 1.4), .24); f += [destello(b, (0, .6, 1.1), (1, .62, .28), 7, 4.5, .7), emisor(nombre='bola', nodo='Mundo', pos=list(p), tex='fogata', ventana=[b, b + .10], una_vez=True, cantidad=110, vida=.62, radio=.22, vel=[1.0, 4.6], dir=[0, 1, 0], abre=120, amort=3.4, grav=[0, 1.6, 0], tam=[.45, 1.15], curva=[[0, .5], [.2, 1], [.7, .85], [1, .3]], rampa=FUEGO, giro=[-2.5, 2.5]), chispas(b, p, 150, 1.6, (0, .7, 0), 120), polvareda(b, (0, 0, 1.15), 70, .4, (2.0, 6.0), (.4, 1.2), .5),
              emisor(nombre='humazo', nodo='Mundo', pos=[0, .6, 1.15], tex='humo', add=False, ventana=[b + .10, b + .30], cantidad=70, vida=1.5, radio=.35, vel=[.6, 2.0], abre=60, amort=1.6, grav=[0, .5, 0], tam=[.6, 1.5], curva=CRECE, rampa=[[0, [.22, .18, .26, 0]], [.15, [.24, .20, .30, .62]], [.6, [.40, .38, .52, .40]], [1, [.6, .6, .75, 0]]], giro=[-1, 1], suave=.3)]
    elif clip == 'Emboscada':
        f.nube(.44, (0, .40, .14), 1.4); f.nube(.94, (0, .45, 2.05), .9); f.golpe(h[0], (0, .55, 1.28), 1.7, VIO_, (0, .3, -1), (2.6, 1.6, 3.6)); f.nube(1.82, (0, .45, 1.87), .8); f.nube(2.14, (0, .45, .05), .9)
    elif clip == 'Clones_de_sombra':
        for s in ((-.95, .42, -.10), (0, .42, -.75), (.95, .42, -.10)): f.nube(.90, s, .75)
        for i, a in enumerate(h[:3]): f.golpe(a, (.1*(i - 1), .55, 1.05), 1.1, VIO_, (0, .4, .6), (2.4, 1.4, 3.8)); f += humo(a + .10, (.3*(i - 1), .45, .85), 16, .2, tam=(.3, .7), rampa=HUMO_(.5, (.30, .16, .55), (.5, .4, .8)))
        f.golpe(h[3], (0, .60, 1.08), 2.1)
    elif clip == 'Sustitucion':
        f.golpe(.16, (.04, .62, .36), 1.0, ORO_, (0, .3, -1)); f.nube(.26, (0, .45, .05), 1.2); f.nube(.96, (0, 2.05, -.35), .8); f.golpe(h[0], (0, .68, 1.0), 1.8); f += polvareda(1.86, (0, 0, 0), 20)
    elif clip == 'Patada_giratoria': f.golpe(h[0], (0, .50, 1.0), 1.0); f.golpe(h[1], (0, .62, 1.32), 1.9); f += polvareda(h[1] + .24, (0, 0, .5), 20)
    elif clip == 'Lenguetazo': f += chispas(h[0], (0, .58, 1.0), 16, .5, (0, .5, -1), 80, [[0, [1.8, .8, 1.1, 1]], [1, [1.4, .3, .6, 0]]]); f.golpe(h[1], (0, .74, .52), 1.9)
    elif clip == 'Niebla_venenosa':
        b = [0, .58, .42]; f += [emisor(nombre='veneno', nodo='Mundo', pos=b, tex='humo', add=False, ventana=[1.0, 2.05], cantidad=190, vida=1.25, radio=.03, dir=[0, -.10, 1], abre=17, vel=[1.4, 2.8], amort=1.5, grav=[0, .06, 0], turb=.10, tam=[.30, 1.0], curva=[[0, .25], [.4, 1], [1, 1.5]], rampa=[[0, [.46, .95, .10, 0]], [.08, [.42, .88, .12, .62]], [.5, [.40, .42, .60, .48]], [1, [.36, .20, .62, 0]]], giro=[-1.4, 1.4], suave=.25), emisor(nombre='gotas', nodo='Mundo', pos=b, tex='burbuja', add=False, ventana=[1.0, 2.05], cantidad=46, vida=1.1, radio=.05, dir=[0, .05, 1], abre=20, vel=[1.0, 2.4], amort=1.2, tam=[.04, .12], rampa=[[0, [.7, 1.5, .3, .9]], [.9, [.6, 1.2, .3, .8]], [1, [.6, 1.2, .3, 0]]]), luz(nodo='Mundo', pos=[0, .55, .8], color=[.5, 1, .15], energia=1.5, alcance=1.8, ventana=[1.0, 2.3], curva_t=[[1.0, 0], [1.2, 1], [2.0, 1], [2.3, 0]]),
              emisor(nombre='eructo', nodo='Mundo', pos=[0, .62, .40], tex='humo', add=False, ventana=[2.61, 2.68], una_vez=True, cantidad=10, vida=.8, radio=.03, dir=[0, .8, .5], abre=25, vel=[.4, .9], amort=1.5, tam=[.12, .26], curva=CRECE, rampa=[[0, [.5, .95, .12, 0]], [.15, [.5, .95, .12, .6]], [1, [.5, .5, .7, 0]]])]
    elif clip == 'Croac_sonico':
        a = h[0]; f += [emisor(nombre='onda', nodo='Mundo', pos=[0, .60, .45], tex='anillo', ventana=[a, a + .66], cantidad=9, vida=.55, radio=0, dir=[0, 0, 1], abre=0, vel=[2.6, 2.6], tam=[1.7, 1.7], curva=[[0, .12], [1, 1]], rampa=[[0, [2.8, 2.4, 1.0, .8]], [.6, [1.8, 2.6, .5, .5]], [1, [1.2, 2.2, .3, 0]]], rot0=False), emisor(nombre='viento', nodo='Mundo', pos=[0, .55, .5], tex='trazo', ventana=[a, a + .68], cantidad=120, vida=.34, radio=.10, dir=[0, 0, 1], abre=24, vel=[4, 9], alinear=True, estira=.10, est_max=8, tam=[.025, .055], rampa=[[0, [2.6, 2.4, 1.2, 0]], [.2, [2.6, 2.4, 1.2, .7]], [1, [1.2, 2.0, .4, 0]]]), polvareda(a, (0, 0, .4), 40, .3, (1.4, 4.4)), destello(a, (0, .6, .6), (1, .9, .4), 3, 2.4, .5), humo(a + 1.26, (0, .66, .36), 8, .03, (.1, .5), (.12, .28), .45, .8, (0, 1, .4), 30)]
    elif clip == 'Invocacion':
        a = h[0]; f += [chispas(1.18, (.06, .06, .52), 40, .9, (0, 1, 0), 60, ROJ_), destello(1.18, (0, .2, .5), (1, .2, .1), 3, 1.8, .4), emisor(nombre='sello', nodo='Mundo', pos=[0, .03, 1.21], tex='chispa', ventana=[1.3, a], cantidad=80, vida=.6, forma='anillo', anillo=[.68, .03], vel=[.6, 1.8], abre=8, tam=[.03, .07], rampa=ROJ_), luz(nodo='Mundo', pos=[0, .3, 1.2], color=[1, .18, .1], energia=2.0, alcance=2.0, ventana=[1.2, a], curva_t=[[1.2, 0], [1.6, 1], [a, 1.3]])]
        f += fogonazo(a, (0, .3, 1.0), 3.0); f += [polvareda(a, (0, 0, 1.2), 110, .55, (2.2, 6.6), (.5, 1.5), .60), humo(a, (0, .15, 1.2), 40, .6, (.8, 2.8), (.5, 1.3)), chispas(a, (0, .1, 1.0), 90, 1.5, (0, 1, 0), 80), humo(3.16, (0, 1.2, 1.3), 26, .5, (.4, 1.6), (.5, 1.1), .38, .8)]
    elif clip == 'Bloqueo_estrella': f.golpe(h[0], (.04, .56, .50), 1.5, ORO_, (0, .5, .6)); f.golpe(1.10, (0, .56, .92), 1.4); f += [polvareda(.58, (0, 0, -.1), 14), polvareda(1.10, (0, 0, .2), 16)]
    elif clip == 'Espera_jutsu_fallido': f.nube(1.34, (0, .50, .10), 1.3); f.nube(3.80, (0, .45, .10), 1.3)
    elif clip == 'Victoria': f += humo(.98, (0, .15, -.15), 40, .35, (.8, 2.4), (.4, 1.0), .5, 1.1)
    elif clip == 'Espera_medita': f += [emisor(nombre='paz', nodo='Mundo', pos=[0, .10, 0], tex='destello', ventana=[1.0, 4.5], cantidad=26, vida=1.6, forma='anillo', anillo=[.45, .1], vel=[.2, .5], abre=8, tam=[.03, .08], rampa=[[0, [2.0, 1.6, 3.0, 0]], [.3, [2.0, 1.6, 3.0, .8]], [1, [1.2, .8, 2.4, 0]]]), polvareda(5.36, (0, 0, .05), 26)]
    elif clip == 'Espera_se_luce': f += [chispas(2.55, (.2, .05, .5), 24, .7, (0, 1, 0), 60), polvareda(2.55, (.2, 0, .47), 16, .1)]
    elif clip == 'Espera_croac': f += polvareda(2.48, (0, 0, 0), 14)
    elif clip == 'Muerte': f += polvareda(2.63, (0, 0, -.5), 34, .3, (1.0, 3.2)); f.golpe(0, (0, .62, .38), 1.2, ORO_, (0, .3, -1))
    elif clip == 'Golpe_fuerte': f.golpe(0, (0, .62, .38), 1.8, ORO_, (0, .3, -1)); f += [polvareda(.78, (0, 0, -.6), 24), emisor(nombre='frena', nodo='Sapo', pos=[0, .04, .30], sin_escala=True, tex='humo', add=False, ventana=[.84, 1.2], cantidad=50, vida=.7, radio=.12, dir=[0, .3, 1], abre=30, vel=[.4, 1.2], tam=[.18, .42], curva=CRECE, rampa=HUMO_(.4), suave=.2)]
    elif clip == 'Te_vio': f += polvareda(1.06, (0, 0, 0), 16)
    elif clip == 'Correr_loop': f += emisor(nombre='pasos', nodo='Mundo', pos=[0, .05, -.15], tex='humo', add=False, ventana=[0, 9], cantidad=46, vida=.55, radio=.10, dir=[0, .35, -1], abre=26, vel=[1.6, 3.4], amort=1.5, tam=[.14, .40], curva=CRECE, rampa=HUMO_(.34), giro=[-1, 1], suave=.2)
    for t, x, z, n in POLVO.get(clip, ()): f += polvareda(t, (x, 0, z), n)
    return f.dic()

class Sim(vfx.Simulador):
    def nodo(s, t, n): return np.eye(4) if n == 'Mundo' else super().nodo(t, n)


# ------------------------------------------------------------------------------ guion
def C(t, giro, alt, dist, x, y, z, f='s'): return (t, np.array([giro, alt, dist, x, y, z], float), f)
E = lambda texto, clip, dur, *cam, **k: dict(texto=texto, clip=clip, dur=dur, cam=cam, **k)
def guiones(T):
    h = lambda c, i=0: (T[c][i] if isinstance(T[c], (list, tuple)) else T[c]); jala = lambda t: (0, 0, -1*0, 0)
    ATAQUES = [
        E('Se cree el ninja más silencioso del pantano', 'Idle_loop', 2.8, C(0, 30, 5, 3.1, 0, .54, 0), C(2.8, -16, 3, 2.8, 0, .55, 0), titulo=True),
        E('¡Te vio!', 'Te_vio', 1.75, C(0, -16, 3, 2.9, 0, .62, 0), C(.24, -14, 2, 3.6, 0, .80, 0, 'd'), C(.80, -16, 2, 3.4, 0, .76, 0), C(1.10, -24, 2, 2.4, 0, .58, .06), C(1.75, -28, 2, 2.2, 0, .58, .08)),
        E('Triple corte: avanza y pega tres veces', 'Triple_corte', 2.75, C(0, -52, 6, 3.7, 0, .52, .40), C(1.0, -58, 6, 3.6, 0, .54, .62), C(1.5, -50, 5, 3.3, 0, .52, .80), C(2.75, -46, 6, 3.7, 0, .52, .45), rival=[rival(1.14, golpes=[(h('Triple_corte', 0), 22, -14), (h('Triple_corte', 1), 24, 16)], camino=lambda t: (0, 0, .11*sube(t, h('Triple_corte', 0), h('Triple_corte', 0) + .12) + .16*sube(t, h('Triple_corte', 1), h('Triple_corte', 1) + .14), 0), vuela=(h('Triple_corte', 2), .52, .34, .25, 1.25, 1, 90))], tiembla=[(h('Triple_corte', 0), .008), (h('Triple_corte', 1), .010), (h('Triple_corte', 2), .024)], lento=[(h('Triple_corte', 2), .10)]),
        E('Corte fantasma: el corte llega después', 'Corte_fantasma', 3.0, C(0, -46, 5, 2.9, 0, .44, .10), C(.62, -50, 4, 2.5, 0, .40, .10), C(.86, -66, 6, 4.9, 0, .50, 1.20, 'd'), C(1.9, -60, 6, 4.5, 0, .50, 1.30), C(3.0, -50, 6, 4.3, 0, .52, .80), rival=[rival(1.15, golpes=[(.80, 4, 0)], vuela=(h('Corte_fantasma', 2), .60, .55, .55, -.10, 1, 90))], tiembla=[(h('Corte_fantasma', 0), .014), (h('Corte_fantasma', 2), .022)]),
        E('Salta, desaparece... ¡y cae encima!', 'Caida_del_cielo', 3.55, C(0, -44, 5, 3.6, 0, .60, .40), C(.35, -46, 6, 3.9, 0, .80, .45), C(.75, -46, 4, 5.2, 0, 1.45, .45), C(1.45, -48, 14, 4.6, 0, .72, .85), C(1.90, -50, 12, 4.0, 0, .62, .95, 'd'), C(2.6, -52, 9, 4.0, 0, .62, .80), C(3.55, -44, 6, 3.8, 0, .56, .50), rival=[rival(1.15, fuera=h('Caida_del_cielo'))], tiembla=(h('Caida_del_cielo'), .050), lento=[(h('Caida_del_cielo'), .14)]),
        E('Estrella bumerán: pega de ida y de vuelta', 'Estrella_bumeran', 3.3, C(0, -40, 6, 3.1, 0, .54, .15), C(.70, -44, 7, 3.1, 0, .54, .15), C(1.05, -56, 13, 5.2, 0, .52, 1.15, 'd'), C(1.75, -52, 11, 4.7, 0, .54, .90), C(2.15, -34, 5, 3.0, .1, .56, .10), C(3.3, -26, 4, 2.7, 0, .60, 0), rival=[rival(1.15, golpes=[(h('Estrella_bumeran', 0), 34, 24)], vuela=(h('Estrella_bumeran', 1), .60, .48, .95, .25, 1, 90))], tiembla=[(h('Estrella_bumeran', 0), .012), (h('Estrella_bumeran', 1), .016), (2.02, .012)]),
        E('Rueda de cuchillas... y queda mareadísimo', 'Rueda_de_cuchillas', 3.3, C(0, -42, 6, 3.2, 0, .54, .15), C(.55, -50, 6, 3.6, 0, .54, .50), C(1.0, -58, 8, 4.8, 0, .50, 1.05), C(1.70, -48, 7, 4.0, 0, .52, .60), C(2.05, -22, 4, 2.7, 0, .64, .05), C(3.3, -14, 3, 2.4, 0, .68, 0), rival=[rival(1.10, golpes=[(h('Rueda_de_cuchillas', 0), 14, 8)], vuela=(h('Rueda_de_cuchillas', 1), .70, .85, .75, .35, 2, 90))], tiembla=[(h('Rueda_de_cuchillas', 0), .020), (h('Rueda_de_cuchillas', 2), .014)]),
        E('Torbellino: barre a todos los que lo rodean', 'Torbellino', 2.65, C(0, -28, 12, 3.9, 0, .50, .15), C(1.6, -10, 14, 4.3, 0, .50, .15), C(2.65, -20, 7, 3.4, 0, .54, .10), rival=[rival(1.00, .05, vuela=(h('Torbellino', 0), .55, .40, .30, .95, 1, 90)), rival(.10, 1.02, vuela=(h('Torbellino', 1) - .12, .55, .45, 1.0, .10, 1, 90)), rival(-.05, -1.02, vuela=(h('Torbellino', 1) + .02, .55, .45, -1.0, -.20, 1, 90))], tiembla=[(h('Torbellino', 0), .014), (h('Torbellino', 1), .014), (1.70, .026)]),
        E('Lluvia de shurikens', 'Lluvia_de_shurikens', 2.5, C(0, -44, 6, 3.6, 0, .60, .35), C(.60, -48, 4, 4.4, 0, .98, .50), C(1.0, -52, 9, 4.1, 0, .66, .70), C(2.5, -42, 6, 3.6, 0, .56, .50), rival=[rival(1.12, golpes=[(a, 11, 9*(-1)**i) for i, a in enumerate(T['Lluvia_de_shurikens'])])], tiembla=[(h('Lluvia_de_shurikens', 0), .010), (h('Lluvia_de_shurikens', 2), .010)]),
        E('Kunai explosivo (los ninjas no miran atrás)', 'Kunai_explosivo', 2.72, C(0, -50, 6, 3.6, 0, .54, .45), C(.72, -54, 6, 3.6, 0, .50, .60), C(1.45, -150, 4, 3.8, 0, .62, .20, 's'), C(1.80, -156, 4, 4.0, 0, .70, .25), C(2.72, -166, 4, 2.9, 0, .66, .0), rival=[rival(1.15, golpes=[(.74, 6, 0)], vuela=(h('Kunai_explosivo'), .95, 1.35, .75, .55, 3, 90))], tiembla=(h('Kunai_explosivo'), .060)),
        E('Bomba de humo: aparece por la espalda', 'Emboscada', 2.95, C(0, -40, 6, 3.2, 0, .54, .30), C(.46, -44, 6, 3.4, 0, .52, .40), C(1.0, -62, 7, 4.2, 0, .52, 1.20), C(1.75, -66, 5, 3.6, 0, .56, 1.40), C(2.25, -44, 5, 3.9, 0, .56, .60), C(2.95, -34, 4, 3.0, 0, .58, .10), rival=[rival(1.15, golpes=[(h('Emboscada') - .1, 5, 0)], vuela=(h('Emboscada'), .60, .40, .62, -.35, -1, -90))], tiembla=[(.44, .010), (h('Emboscada'), .026)]),
        E('Clones de sombra', 'Clones_de_sombra', 3.65, C(0, -52, 5, 3.3, 0, .54, .30), C(.85, -52, 5, 3.3, 0, .54, .30), C(1.12, -46, 13, 5.0, 0, .52, .20, 'd'), C(1.9, -50, 10, 4.4, 0, .52, .50), C(2.4, -54, 6, 3.7, 0, .54, .75), C(3.65, -40, 5, 3.5, 0, .56, .30), rival=[rival(1.15, golpes=[(h('Clones_de_sombra', 0), 26, -20), (h('Clones_de_sombra', 1), 28, 0), (h('Clones_de_sombra', 2), 26, 20)], vuela=(h('Clones_de_sombra', 3), .60, .50, .10, 1.45, 2, 90))], tiembla=[(h('Clones_de_sombra', 0), .010), (h('Clones_de_sombra', 1), .012), (h('Clones_de_sombra', 2), .012), (h('Clones_de_sombra', 3), .028)], lento=[(h('Clones_de_sombra', 3), .10)]),
        E('Sustitución: le pegaste... a un tronco', 'Sustitucion', 2.95, C(0, -54, 5, 3.6, 0, .54, .30), C(.45, -54, 5, 3.6, 0, .54, .30), C(1.0, -52, 5, 4.9, 0, 1.0, .35), C(1.35, -54, 7, 4.2, 0, .62, .55, 'd'), C(2.95, -36, 5, 3.3, 0, .56, .15), rival=[rival(1.02, camino=lambda t: (0, 0, -.30*campana(t, .16, .16), -26*campana(t, .16, .16)), vuela=(h('Sustitucion'), .55, .38, -.15, 1.20, 1, 90))], tiembla=[(.16, .012), (h('Sustitucion'), .026)]),
        E('Doble patada giratoria', 'Patada_giratoria', 1.9, C(0, -52, 5, 3.4, 0, .54, .35), C(.85, -58, 4, 3.5, 0, .56, .60), C(1.9, -46, 5, 3.4, 0, .54, .30), rival=[rival(1.16, golpes=[(h('Patada_giratoria', 0), 24, 12)], camino=lambda t: (0, 0, .18*sube(t, h('Patada_giratoria', 0), h('Patada_giratoria', 0) + .14), 0), vuela=(h('Patada_giratoria', 1), .60, .50, .30, 1.35, 2, 90))], tiembla=[(h('Patada_giratoria', 0), .010), (h('Patada_giratoria', 1), .026)], lento=[(h('Patada_giratoria', 1), .10)]),
        E('Se cubre con la estrella y contraataca', 'Bloqueo_estrella', 2.0, C(0, -54, 5, 3.4, 0, .54, .30), C(1.05, -58, 5, 3.2, 0, .54, .40), C(2.0, -44, 4, 3.0, 0, .56, .15), rival=[rival(1.16, camino=lambda t: (0, 0, -.30*campana(t, h('Bloqueo_estrella') + .02, .15), 30*campana(t, h('Bloqueo_estrella') - .18, .14) - 30*campana(t, h('Bloqueo_estrella') + .02, .12)), vuela=(1.10, .58, .40, .25, 1.35, 1, 90))], tiembla=[(h('Bloqueo_estrella'), .018), (1.10, .024)]),
        E('Lengüetazo y cabezazo', 'Lenguetazo', 2.6, C(0, -50, 5, 3.3, 0, .54, .35), C(.50, -54, 4, 3.3, 0, .54, .45), C(1.12, -50, 4, 3.0, 0, .58, .35), C(1.6, -30, 3, 2.7, 0, .60, .10), C(2.6, -18, 3, 2.4, 0, .64, .02), rival=[rival(1.18, golpes=[(h('Lenguetazo', 0), 5, 0)], camino=lambda t: (0, .10*campana(t, 1.0, .14), -.52*k1(t, (.86, 0), (h('Lenguetazo', 1), 1, 'a')), -16*k1(t, (.86, 0), (h('Lenguetazo', 1), 1, 'a'))*(t < h('Lenguetazo', 1))), vuela=(h('Lenguetazo', 1), .62, .45, .05, 1.65, 2, 90))], tiembla=[(h('Lenguetazo', 1), .028)], lento=[(h('Lenguetazo', 1), .10)]),
        E('Niebla venenosa', 'Niebla_venenosa', 3.2, C(0, -46, 4, 3.0, 0, .58, .22), C(.85, -48, 4, 2.9, 0, .58, .22), C(1.25, -56, 6, 4.1, 0, .54, .72), C(2.1, -56, 6, 4.1, 0, .54, .68), C(2.58, -24, 3, 2.5, 0, .64, .0), C(3.2, -16, 3, 2.3, 0, .66, 0), rival=[rival(1.35, golpes=[(1.45 + .16*i, 7, 10*(-1)**i) for i in range(5)], vuela=(2.32, .42, .02, 0, .10, 0, 86))]),
        E('¡CROAC sónico!', 'Croac_sonico', 2.9, C(0, -46, 4, 3.0, 0, .58, .22), C(.95, -48, 3, 2.7, 0, .58, .22), C(1.12, -56, 6, 4.4, 0, .64, .75, 'd'), C(2.0, -58, 6, 4.5, 0, .64, .80), C(2.45, -28, 4, 2.8, 0, .60, .0), C(2.9, -16, 3, 2.5, 0, .62, 0), rival=[rival(1.30, camino=lambda t: (0, 0, .10*sube(t, 1.05, 1.45), 34*sube(t, 1.06, 1.25) + 4*math.sin(t*60)*(1.06 < t < 1.5)), vuela=(1.50, .60, .45, .15, 1.40, 2, 56))], tiembla=[(1.02 + .11*i, .016) for i in range(6)]),
        E('Invocación: el pie del Gran Ancestro', 'Invocacion', 4.4, C(0, -50, 6, 3.4, 0, .52, .35), C(.9, -50, 9, 3.6, 0, .46, .45), C(1.25, -52, 9, 3.7, 0, .50, .55), C(1.80, -48, 3, 6.2, 0, 1.15, .70), C(2.10, -48, 4, 6.4, 0, 1.05, .75, 'd'), C(3.2, -46, 5, 5.8, 0, .90, .60), C(3.9, -34, 4, 3.9, 0, .56, .15), C(4.4, -28, 4, 3.4, 0, .56, .05), rival=[rival(1.18, fuera=h('Invocacion'))], tiembla=[(1.18, .012), (h('Invocacion'), .085), (h('Invocacion') + .12, .030)], lento=[(h('Invocacion'), .16)]),
        E('Pose de victoria... hasta que el maestro lo aplaude', 'Victoria', 4.2, C(0, -10, 5, 3.4, 0, .66, 0), C(1.0, -20, 4, 2.9, 0, .58, 0), C(1.95, -16, 3, 2.2, 0, .70, .05), C(2.8, -8, 4, 3.0, 0, .66, 0), C(4.2, -4, 4, 3.1, 0, .64, 0), apaga=.6),
    ]
    VIDA = [
        E('Siempre alerta (el maestro, no tanto)', 'Idle_loop', 3.4, C(0, 28, 5, 3.1, 0, .54, 0), C(3.4, -14, 3, 2.5, 0, .60, 0), titulo=True),
        E('Se muere de ganas de comerse a su maestro', 'Espera_tentacion', 5.6, C(0, -14, 3, 2.4, 0, .66, 0), C(1.6, -16, 3, 2.1, 0, .68, .05), C(3.1, -20, 4, 1.8, 0, .76, .08), C(3.42, -18, 4, 2.3, 0, .72, .05, 'd'), C(5.6, -8, 3, 2.4, 0, .62, 0)),
        E('Shhh... sigilo total', 'Espera_croac', 4.5, C(0, -20, 4, 2.6, 0, .52, .05), C(1.9, -16, 3, 2.0, 0, .54, .08), C(2.24, -14, 3, 3.2, 0, .68, .05, 'd'), C(3.0, -10, 3, 2.3, 0, .56, .05), C(4.5, -14, 3, 2.4, 0, .58, .02), tiembla=(2.22, .016)),
        E('Medita en paz... hasta que pasa una mosca', 'Espera_medita', 6.8, C(0, -18, 3, 3.0, 0, .60, 0), C(1.2, -14, 3, 3.6, 0, .80, 0), C(3.0, -10, 3, 3.0, 0, .84, .02), C(4.3, -8, 2, 2.0, 0, .88, .08), C(4.75, -14, 3, 2.7, 0, .74, .06), C(5.36, -18, 4, 2.9, 0, .52, .02, 'd'), C(6.8, -14, 3, 2.5, 0, .56, 0), tiembla=(5.36, .020)),
        E('Se luce con la estrella', 'Espera_se_luce', 5.9, C(0, -18, 4, 3.0, .05, .58, 0), C(.9, -20, 3, 3.6, .05, .84, .05), C(2.2, -16, 4, 2.9, .05, .60, .05), C(2.6, -18, 5, 3.0, .08, .54, .10, 'd'), C(4.4, -24, 5, 2.8, .10, .48, .12), C(5.9, -14, 3, 2.7, 0, .60, 0), tiembla=(2.55, .018)),
        E('Onigiri de mosca: su almuerzo favorito', 'Espera_almuerzo', 5.4, C(0, -12, 3, 2.5, 0, .58, 0), C(1.2, -8, 2, 1.9, 0, .64, .06), C(3.0, -10, 3, 2.1, 0, .68, .05), C(3.7, -14, 3, 2.0, 0, .72, .05), C(5.4, -10, 3, 2.3, 0, .62, 0)),
        E('Camuflaje perfecto', 'Espera_camuflaje', 5.9, C(0, -16, 4, 2.8, 0, .56, 0), C(1.5, -14, 5, 2.9, 0, .54, .10), C(4.0, -10, 5, 3.0, -.16, .56, .10), C(5.0, -8, 4, 2.8, -.16, .62, .10), C(5.9, -10, 4, 2.9, 0, .56, 0)),
        E('Jutsu de invisibilidad: se le olvidó alguien', 'Espera_jutsu_fallido', 5.5, C(0, -16, 4, 2.7, 0, .60, 0), C(1.4, -16, 4, 2.9, 0, .64, 0), C(2.3, -12, 3, 1.5, 0, .93, .06), C(3.70, -12, 3, 1.2, 0, .95, .06), C(4.05, -14, 4, 2.9, 0, .64, 0, 'd'), C(5.5, -12, 3, 2.6, 0, .62, 0)),
        E('Duerme con ojos falsos, para que nadie lo note', 'Siesta_loop', 3.6, C(0, -24, 5, 2.9, .04, .66, .03), C(3.6, -6, 4, 2.7, .04, .68, .05)),
        E('El maestro lo reta... y se arrepiente', 'Espera_regano', 7.4, C(0, -12, 3, 2.4, 0, .66, 0), C(1.2, -22, 4, 2.0, 0, .70, .08), C(2.8, -24, 4, 1.8, 0, .66, .10), C(4.4, -16, 3, 2.0, 0, .64, .08), C(5.6, -10, 3, 2.4, 0, .70, .03), C(7.4, -8, 3, 2.5, 0, .68, 0)),
        E('Camina de puntillas', 'Caminar_loop', 2.48, C(0, -62, 5, 3.0, 0, .56, 0), C(2.48, -30, 5, 2.8, 0, .56, 0), vel=.52),
        E('Corre como ninja', 'Correr_loop', 1.84, C(0, -78, 6, 3.4, 0, .54, 0), C(1.84, -40, 5, 3.0, 0, .56, 0), vel=3.4),
        E('Acecha a su presa', 'Acechar_loop', 2.25, C(0, 48, 5, 2.8, 0, .44, .05), C(2.25, 16, 4, 2.4, 0, .48, .08), vel=.33),
        E('Esquiva con un mortal', 'Voltereta', 1.05, C(0, -58, 5, 4.0, 0, .66, 0), C(1.05, -44, 5, 3.6, 0, .60, 0)),
        E('Un mal golpe... y frena clavando los dedos', 'Golpe_fuerte', 1.75, C(0, -48, 6, 3.6, 0, .56, -.2), C(.9, -40, 6, 3.0, 0, .42, -.45), C(1.75, -34, 5, 3.0, 0, .54, -.2), tiembla=(0, .020)),
        E('Ve estrellitas', 'Aturdido_loop', 1.8, C(0, -14, 4, 2.6, 0, .66, 0), C(1.8, 6, 3, 2.5, 0, .68, 0)),
        E('Una muerte muy dramática', 'Muerte', 5.4, C(0, -26, 5, 3.0, 0, .56, 0), C(1.2, -20, 4, 2.3, 0, .60, .05), C(2.3, -34, 5, 2.8, 0, .50, 0), C(2.75, -62, 13, 3.0, 0, .32, -.25, 'd'), C(3.6, -62, 16, 2.6, 0, .34, -.25), C(5.4, -48, 18, 2.1, 0, .32, -.25), tiembla=[(0, .016), (2.63, .030)], apaga=.7),
    ]
    return dict(ataques=ATAQUES, vida=VIDA)


class Rodaje:
    def __init__(s, video, i):
        os.makedirs(OUT, exist_ok=True); s.T = tiempos(); s.i, s.e, s.a = i, guiones(s.T)[video][i], Escena(GLB); s.st = Estudio(W, H, ss=2, R=2048); s.st.sin_sombra = .6
        if not os.path.exists(HUSKY): hacer_husky(HUSKY)
        s.m = Escena(HUSKY); s.ix = {n['name']: k for k, n in enumerate(s.m.nodos)}; s.dur = s.a.duracion(s.e['clip']); s.sim = Sim(s.a, efectos(s.e['clip'], s.T), fps=FPS); s.sim.fijar(s.e['clip']); s.sim.suelo = .004
        p = letra(27, 600); t = f'{i + 1:02d}'; d = ImageDraw.Draw(Image.new('L', (4, 4))); w1, w2 = d.textlength(t, font=letra(24, 800)), d.textlength(s.e['texto'], font=p); w, h = int(w1 + w2 + 62), 48; k = 4; s.R = Image.new('RGBA', (w, h), (22, 25, 38, 0)); ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=222); s.R.putalpha(ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(s.R); d.text((22, h/2), t, font=letra(24, 800), fill=(*ORO, 255), anchor='lm'); d.text((22 + w1 + 16, h/2), s.e['texto'], font=p, fill=(*CLARO, 255), anchor='lm'); s.R = np.array(s.R)
        niv = nivel_de('sapo'); T = Image.new('RGBA', (900, 74), (242, 238, 252, 0)); d = ImageDraw.Draw(T); f = letra(48, 900); d.text((2, 4), niv, font=f, fill=(*ORO, 255)); d.text((2 + d.textlength(niv, font=f) + 26, 4), 'SAPO NINJA', font=f, fill=(*CLARO, 255)); s.Tt = np.array(T)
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
        for q in e.get('rival', ()):
            L = s.m.locales(None, 0); bx, bz = bamboleo(t, [g for g in q['golpes'] if not q['vuela'] or t < q['vuela'][0] + 9]); k = 1.0 if not q['vuela'] else 1 - sube(t, q['vuela'][0], q['vuela'][0] + .1); bx, bz = bx*k, bz*k; L[s.ix['Palo']][1] = cuat(gir_(-min(86, bx), 0, bz)); L[s.ix['Cara']][1] = cuat(gir_(-.6*bamboleo(t - .05, q['golpes'])[0]*k, 0, .5*bamboleo(t - .05, q['golpes'])[1]*k)); M = lugar_rival(q, t); T.append(s.st.sobre_piso(s.st.triangulos(s.m, {k_: M @ v for k_, v in s.m.componer(L).items()}, **LUZ_JUEGO)))
        c, g = s.cam(tv if not e.get('lento') else t); f = c['foco']; P, pl = s.sim.particulas(t if not e['clip'].endswith('_loop') else tc); U = s.st.dibujar(T, camara(**c), fov=26, amb=taller(g, 40, 44, True), luces=s.sim.luces(t), particulas=P, planos=pl, corre=(0, av), centro=(f[0], .5, f[2]), radio=2.4 if c['distancia'] < 4.4 else 3.4, vineta=.26, glow=1.0); D = s.largo()
        if e.get('titulo'): pega(U, s.Tt, 32, 26, 1 - sube(tv, D - .45, D - .05))
        pega(U, s.R, 30, H - 30 - s.R.shape[0], (1.0 if s.i == 0 else sube(tv, -.05, .11))*(1 - sube(tv, D - .12, D)))
        if e.get('apaga') and tv > D - e['apaga']: U = cv2.convertScaleAbs(U, alpha=max(0.0, 1 - sube(tv, D - e['apaga'], D - .08)))
        return U
def pega(U, R, x, y, a):
    if a <= .004: return
    h, w = R.shape[:2]; q = U[y:y + h, x:x + w].astype(np.float32); k = R[..., 3:].astype(np.float32)/255*a; U[y:y + h, x:x + w] = (q*(1 - k) + R[..., :3]*k + .5).astype(np.uint8)
def cuat(R):
    m = np.asarray(R, float); w = math.sqrt(max(0, 1 + m[0, 0] + m[1, 1] + m[2, 2]))/2
    if w < 1e-6: w = 1e-6
    q = np.array([(m[2, 1] - m[1, 2])/(4*w), (m[0, 2] - m[2, 0])/(4*w), (m[1, 0] - m[0, 1])/(4*w), w]); return q/np.linalg.norm(q)

def tiempos():
    """Los segundos en que pega cada ataque (salen de armar los clips; quedan guardados para no armar el modelo cada vez)."""
    import json
    global T_
    if not T_: T_ = json.load(open(TIEMPOS))
    return T_
def guarda_tiempos(m):
    import json
    os.makedirs(OUT, exist_ok=True); [f(m) for f in shinobi_ataques.CLIPS.values()]; json.dump({k: list(v) if isinstance(v, tuple) else v for k, v in shinobi_ataques.T_.items()}, open(TIEMPOS, 'w'))

def cuadros(r): return int(round(r.largo()*FPS))
def _tramo(a):
    v, i, k0, k1_ = a; r = Rodaje(v, i); f = f'{OUT}/{v}_{i:02d}_{k0:04d}.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', f], stdin=subprocess.PIPE)
    for k in range(k0, k1_): p.stdin.write(r.cuadro(k/FPS).tobytes())
    p.stdin.close(); p.wait(); return v, i, k0, f
def rodar(video, cuales=None, n=4, paso=30):
    G = guiones(tiempos())[video]; J = []
    for i in (cuales or range(len(G))): N = int(round((G[i]['dur'] + sum(.82*d for _, d in G[i].get('lento', ())))*FPS)); J += [(video, i, a, min(N, a + paso)) for a in range(0, N, paso)]
    R = {}
    with mp.get_context('fork').Pool(n) as p:
        for v, i, k0, f in p.imap_unordered(_tramo, J): R.setdefault(i, []).append((k0, f))
    for i, L in R.items():
        l = f'{OUT}/{video}_{i:02d}.txt'; open(l, 'w').writelines(f"file '{f}'\n" for _, f in sorted(L)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-c', 'copy', f'{OUT}/{video}_{i:02d}.mp4'], check=True); [os.remove(f) for _, f in L]; os.remove(l)
    print('listas', sorted(R))
def _mira(a): v, i, ts, w, h = a; r = Rodaje(v, i); return i, [Image.fromarray(r.cuadro(t)).resize((w, h), Image.LANCZOS) for t in ts]
def mirar(video, n, salida, cuales=None, w=480, h=270, tramos=None):
    G = guiones(tiempos())[video]; L = cuales or list(range(len(G))); J = []
    for i in L: D = G[i]['dur'] + sum(.82*d for _, d in G[i].get('lento', ())); a, b = tramos or (0, D); ts = [a + (b - a)*(k + .5)/n for k in range(n)]; J += [(video, i, [t], w, h) for t in ts] if len(L) < 4 else [(video, i, ts, w, h)]
    with mp.get_context('fork').Pool(4) as p: R = p.map(_mira, J, 1)
    c = 4 if len(L) < 4 else n; ims = [im for _, q in R for im in q]; o = Image.new('RGB', (w*c, h*math.ceil(len(ims)/c)))
    for k, im in enumerate(ims): o.paste(im, ((k % c)*w, (k//c)*h))
    o.save(salida, quality=88)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'mirar': mirar(a[1], int(a[2]), a[3], [int(x) for x in a[4].split(',')] if len(a) > 4 else None, tramos=tuple(float(x) for x in a[5].split(',')) if len(a) > 5 else None)
    elif a[0] == 'prueba': r = Rodaje(a[1], int(a[2])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[3].split(',')]; o = Image.new('RGB', (W*len(ims), H)); [o.paste(q, (k*W, 0)) for k, q in enumerate(ims)]; o.save(a[4], quality=88)
    elif a[0] == 'rodar': rodar(a[1], [int(x) for x in a[2:]] or None)
    elif a[0] == 'junta': import shinobi_sonido; shinobi_sonido.junta(a[1], a[2])
