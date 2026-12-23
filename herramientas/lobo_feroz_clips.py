"""Animaciones del Lobo Feroz. El esqueleto y lo que se mueve solo (tela, pelo, cola) están en lobo_feroz_huesos.py.

Con la capucha puesta es un señor de lo más educado: camina en puntas, toca la puerta antes de entrar y saluda. Con la capucha atrás, se acabó el cuento.
Lleva años guardando a Merienda para después, y siempre es después.

Los gestos salen y vuelven a Idle; los ataques, a Guardia_loop. Medidas en unidades del modelo (por ESCALA para el mundo).
"""
import math, multiprocessing, os, pickle, random
import numpy as np
from prismas import *
from bipedo import *
from lobo_feroz_huesos import *
import bipedo
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido, brillo

E_ = {}
BASE = dict(cadera=(0, -.040, 0), giro=(6, 0, 0), torso=(10, 0, 0), cabeza=(4, 0, 0), parpadoD=.22, parpadoI=.22, cenoD=4, cenoI=4, cejaD=0, cejaI=0, pieD=pie(.070, 0, .060, 0, 16), pieI=pie(-.070, 0, -.060, 0, -18), manoD=mano((.92, 1.12, .20), (.2, .3, .9), (.05, -.95, .30)), manoI=mano((-.95, 1.20, .25), (0, -1, 0), (-.9, 0, .3)), **PROPIO)
con, mas, claves = posturas(BASE, AT)
Z17 = [0]*17
def mm(x=0, y=0, z=0): return (x, y, z, *[0]*14)                                                                      # corre una mano sin girarla

# ------------------------------------------------------------------------------ manos: el hacha se pide por donde tiene que quedar, y las manos la buscan
HOM = {'D': V(.545, 1.900, .06), 'I': V(-.545, 1.900, .06)}
def _dedos(l, Q, eje, d):
    """Hacia dónde siguen los dedos de la mano l si agarra en Q: como sigue el antebrazo, cruzado con el mango."""
    sg = 1 if l == 'D' else -1; f = np.array(d, float) if d is not None else Q - (HOM[l] + V(sg*.26, -.40, -.06)); f = f - eje*np.dot(f, eje); return uni(f) if np.linalg.norm(f) > .03 else marco(eje)[0]
def hacha(Q, eje, filo, ug=0.0, uq=0.0, u2=None, d=None, d2=None, w='R', polo=(.80, -.60, -.45), polo2=(.80, -.60, -.45), inv2=False):
    """El hacha con el punto uq del mango en Q, la cabeza hacia `eje` y el filo hacia `filo`. La mano derecha la agarra en ug y la izquierda (si u2) en u2.
    u va de -0,78 (regatón) a 1,10 (arriba). Devuelve las posturas de las manos, cuánto corre el mango en la palma y cuánto gira."""
    e = E_['e']; Q, a = np.array(Q, float), uni(np.array(eje, float)); f = np.array(filo, float); f = uni(f - a*np.dot(f, a)); Q1 = Q + a*(ug - uq); d1 = _dedos('I', Q1, a, d); RM = M_(a, cruz(d1, a)) @ e.ma['I']['M'].T; r = dict(manoI=mano(Q1 - RM @ e.agarre['I'], a, d1, 1.0, w, polo), desliza=-ug, rueda=math.degrees(math.atan2(np.dot(cruz(d1, f), a), np.dot(d1, f))))
    if u2 is not None: Q2 = Q + a*(u2 - uq); a2 = -a if inv2 else a; dd = _dedos('D', Q2, a, d2); RM = M_(a2, cruz(dd, a2)) @ e.ma['D']['M'].T; r['manoD'] = mano(Q2 - RM @ e.agarre['D'], a2, dd, 1.0, w, polo2)
    return r

def palma(l, c, d, n, cierra=.10, w='R', polo=(1.0, -.5, -.3), pulgar=.1):
    """La mano abierta con el centro de la palma en c, los dedos hacia d y la palma mirando a n."""
    e = E_['e']; d = uni(np.array(d, float)); n = np.array(n, float); n = uni(n - d*np.dot(n, d)); a = cruz(d, n) if l == 'I' else cruz(n, d); RM = M_(a, cruz(d, a)) @ e.ma[l]['M'].T; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, cierra, w, polo, pulgar)

HA_IDLE = dict(Q=(-1.020, 1.420, .300), eje=(.03, -1, .05), filo=(-.85, 0, .55), ug=.12, d=(-.10, 0, 1), polo=(1.0, -.30, -.70))
def B0(**k): return con(**{**hacha(**HA_IDLE), **k})
def GU(**k):
    """En guardia: agachado, la cabeza adelante y abajo entre los hombros, la zarpa enharinada por delante y el hacha arrastrando atrás."""
    return con(**{**dict(cadera=(-.02, -.200, -.020), giro=(14, -24, 0), torso=(20, -6, 0), cabeza=(2, 2, 0), asoma=(.10, -.06), parpadoD=.30, parpadoI=.30, cenoD=10, cenoI=10, labio=(.75, .75), boca=7, pieD=pie(.120, 0, .330, 0, 8), pieI=pie(-.140, 0, -.300, 12, -40), manoD=mano((.560, 1.330, .930), (-.80, .55, .10), (.10, .22, .97), .22, 'R', polo=(1.0, -.55, -.30), pulgar=.1), melena=.25, cola=(26, 0, -6), orejaD=(14, 6, 0), orejaI=(14, 6, 0)),
        **hacha((-.760, 1.160, -.120), (-.62, -.10, -.78), (-.55, -.80, .30), ug=.18, d=(-.35, -.75, .30), polo=(1.0, .10, -.70)), **k})

# ------------------------------------------------------------------------------ quieto
T_IDLE = 7.0
def p_idle(t):
    T = T_IDLE; b = aire(t, T/2); s = seno(t, T); p = B0(); par = max(campana(t, c, .11) for c in (.75, 2.05, 3.60, 3.86, 5.90))
    mas(p, cadera=(-.012 + .012*s, .012*b - .006, 0), giro=(0, 1.0*s, -1.0 - 1.0*s), torso=(-2.4*b + .8, 0, 1.4*s), cabeza=(-1.2*b, 4, 2.2*s), respira=1.3*b - .25, parpadoD=.75*par, parpadoI=.75*par, manoD=mm(.004*s, .010*b, 0))
    return p
T_GUA = 2.2
def p_guardia(t):
    a = TAU*t/T_GUA; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(.014*w, -.022*b, .008*w), torso=(1.8*b, 0, 1.0*w), cabeza=(-1.8*b, -1.2*w, 1.4*w), respira=.9*b, manoD=mm(.010*w, .014*b, .012*b)); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

def posar(m, e, ine, nombre, p, dura=1.6, viento=None):
    """Una postura quieta con la tela y el pelo ya asentados. viento: cuánto sopla, para que la capa quede volando."""
    ine.reinicia(); q = con() if p is None else p
    for i in range(int(dura*120)):
        e.tic = i/120
        if viento: q['viento'][0] = viento*suave(i/120/dura*1.4)
        o, W, pos = ine.paso(q, 1/120)
    for v in o.values():
        if 't' in v: v['t'] = np.asarray(v['t'], float)*E_['R'].ESCALA
    m.clip(nombre, .1, lambda t, o=o: o, 30); return o, W, pos
def preparar(m, R): e = esqueleto(m, R); E_.update(e=e, R=R, m=m); ine = inercia(m, e, R); return e, ine
