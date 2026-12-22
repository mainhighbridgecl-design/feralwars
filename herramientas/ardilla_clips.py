"""Lo que hace la Ardilla bellotera: 29 acciones con el motor de actor.py.

Su tic es la bellota con carita: nunca la suelta. Si necesita las dos manos, se la sostiene con la cola. La resortera se la guarda en el
cinturón. La mariquita vive en el casco y el gusanito en la bandolera: los dos reaccionan a lo que pasa.
"""
import math, random
import numpy as np
from prismas import *
from actor import *
import actor

#            pieza      Hz  freno tope aire peso piso
CUELGA = [('OrejaD', 7.5, .30, 38, 1.0, .3, .04), ('OrejaI', 7.2, .30, 38, 1.0, .3, .04), ('Pluma', 4.6, .26, 34, 2.4, .6, .03), ('HojaA', 3.0, .28, 46, 3.0, 1.6, .02), ('HojaB', 3.4, .28, 46, 3.0, 1.6, .02),
          ('Nuez', 2.8, .22, 34, .8, 2.6, .03), ('Cartel', 3.6, .30, 30, 3.4, .8, .02)] + [(f'Falda{i}', 3.4 + .25*i, .28, 50, 2.6, 1.4, .012) for i in range(5)]

RB = .094          # radio de su bellota
def agarra(l, punto, dedos, cara, en='pecho', codo=(1, -.55, -.75)):
    """Mano con la palma apoyada en un punto. dedos = hacia dónde apuntan, cara = hacia dónde mira la palma."""
    s = 1 if l == 'D' else -1; R = palma(s, dedos, cara); return mano(np.asarray(punto, float) - R @ V(-s*.003, 0, .029), en, R, codo=codo)
def sobre(l, d, dedos, r=RB, codo=(1, -.55, -.75)):
    """Mano apoyada sobre la bellota, por el lado d."""
    d = uni(d); return agarra(l, d*r, dedos, -d, 'bellota', codo)

PIES = dict(D=pie(.016, 0, .024, 0, 16), I=pie(-.022, 0, -.014, 0, -22)); JUNTOS = dict(D=pie(.004, 0, 0, 0, 10), I=pie(-.004, 0, 0, 0, -10))
ABRAZO = lugar('pecho', (.158, .392, .172), (6, 16, -8))                    # la bellota contra el costado
M_ABRAZO = sobre('D', (.80, -.42, .12), (-.30, .15, 1))
M_HONDA = agarra('I', (-.262, .352, .128), (-.20, .10, 1), (1, .10, .15))      # la resortera a un lado, lista
CINTO = lugar('cadera', (-.150, .252, -.075), (0, 82, 16))                 # resortera guardada en el cinturón
EN_COLA = lugar('cola', (0, 1.075, -.395), (0, 0, 0))                       # la sostiene la punta de la cola
def dos_manos(alto=.42, z=.205, x=0.0, g=(0, 0, 0)): return lugar('pecho', (x, alto, z), g)
M2 = dict(D=sobre('D', (.86, -.40, -.10), (-.15, .25, 1)), I=sobre('I', (-.86, -.40, -.10), (.15, .25, 1)))
BRAZOS = dict(D=M_ABRAZO, I=M_HONDA)
QUIETA = con(pies=PIES, manos=BRAZOS, bellota=ABRAZO, cad=(.010, -.010, 0), cadg=(0, -5, 3), pecho=(1, 6, -4), cab=(0, -4, 5), cola=dict(onda=5))
def q_(b=None, **k): return con(QUIETA if b is None else b, **k)
def mezcla_manos(a, b, w):
    """De una mano a otra (mismo espacio)."""
    return mano(np.asarray(a['p'])*(1 - w) + np.asarray(b['p'])*w, a['en'], mezcla_giro(mat(a['g']), mat(b['g']), w), codo=tuple(np.asarray(a['codo'])*(1 - w) + np.asarray(b['codo'])*w))
def resp(t, T=2.4, f=0.0): return .5 - .5*math.cos(TAU*(t/T + f))
def parpadea(t, *cuando): return max([campana(t, c, .085) for c in cuando] + [0.0])


# ------------------------------------------------------------------------------ quieta
T_IDLE = 4.8
def p_idle(t):
    """Quieta: respira, vigila de reojo a un lado, se derrite mirando su bellota y vuelve a desconfiar."""
    b = resp(t); y = float(ks(t, (0, -4), (.95, -4), (1.07, -32, 'd'), (1.95, -30), (2.12, 24, 'd'), (3.10, 26), (3.22, 38, 'd'), (4.10, 36), (4.32, -4, 'd'), (4.8, -4))); a = pulso(t, 2.05, 2.25, 3.0, 3.15); d = pulso(t, 3.15, 3.27, 4.05, 4.25) + pulso(t, 1.0, 1.1, 1.85, 2.05)*.7
    ym = float(ks(t, (0, 2), (.90, 2), (.98, -20, 'd'), (1.88, -16), (1.98, 14, 'd'), (3.05, 12), (3.14, 24, 'd'), (4.05, 22), (4.2, 2, 'd'), (4.8, 2))); p = parpadea(t, .50, 1.98, 4.18); s = seno(t, T_IDLE)
    return q_(cad=(.012 + .008*s, -.010 + .005*b, 0), cadg=(0, -5 + y*.06, 3 + 1.5*s), pecho=(1 - 1.5*b, 6 + y*.16, -4 - 1.5*s), cab=(1 + 13*a - 2*b + 3*d, y, 5 + 7*a - 5*d), respira=b, mira=(ym, -10*a), parp=(p + .30*d, p + .46*d), ceno=(16*d - 3, 16*d - 3), bajo=(.35*a + .35*d, .35*a + .35*d), feliz=(.96*a, .96*a),
              cejas=((.006*a - .006*d, 12*d - 4), (.010*a + .004*d, 14*d - 4)), boca=2*b + 5*a, orejas=((-6*a + 10*campana(t, 1.35, .15) + 4*d, 0), (-6*a + 12*campana(t, 3.5, .15) + 4*d, 0)), cola=dict(onda=6, fase=t/T_IDLE*2, sube=2*s), bicho=dict(giro=30*seno(t, T_IDLE)), cach=(1 + .05*a, 1 + .05*a),
              bellota=lugar('pecho', (.158, .392 + .012*a*seno(t, .5), .172), (6, 16, -8 + 5*a*seno(t, 1.0))))


CLIPS = [('Idle_loop', T_IDLE, p_idle)]

def animar(m, solo=None, lista=None):
    a = Actor(m); r = Resortes(a, CUELGA)
    for n, T, f in (lista or CLIPS):
        if solo is None or n in solo: hornear(m, r, n, T, f)
