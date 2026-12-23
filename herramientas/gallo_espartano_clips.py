"""Animaciones del Gallo Espartano. El esqueleto y lo que se mueve solo (tela, plumas, cola) están en gallo_espartano_huesos.py.

Es un general viejo de gallinero: tranquilo camina con el pecho afuera y el casco abierto, pasándoles revista a sus pollitos; en cuanto hay
pelea, el casco se cierra de un golpe y no queda más que la mirada. Medidas en unidades del modelo (por ESCALA para el mundo).
"""
import math, multiprocessing, os, random
import numpy as np
from prismas import *
from bipedo import *
from gallo_espartano_huesos import *
import bipedo

E_ = {}
BASE = dict(cadera=(0, -.010, 0), giro=(0, 8, 0), torso=(-3, 0, 0), cabeza=(-1, -4, 0), parpadoD=.30, parpadoI=.34, cenoD=9, cenoI=9, cejaD=0, cejaI=0, pieD=pie(.045, 0, .120, 0, 20), pieI=pie(-.030, 0, -.060, 0, -16), manoD=mano((.60, 1.12, .26), (0, 1, 0), (.1, -.5, .8)), manoI=mano((-.62, 1.34, .24), (0, 1, 0), (0, 0, 1)), **PROPIO)
con, mas, claves = posturas(BASE, AT)

def lanza(Q, eje, d=(0, 0, 1), u=0.0, w='R', polo=(.75, -.60, -.45), inv=False):
    """La mano de la lanza puesta para que el punto u de la lanza quede en Q, con la punta hacia `eje`. d: hacia dónde siguen los dedos.
    inv: agarre por arriba del hombro (usar con arma=180)."""
    e = E_['e']; eje = uni(np.array(eje, float)); a = -eje if inv else eje; RM = M_(a, np.cross(np.array(d, float), a)) @ e.ma['I']['M'].T; return mano(np.array(Q, float) - eje*u - RM @ e.agarre, a, d, 1.0, w, polo)

def B0(**k): return con(**{**dict(manoI=lanza((-.640, 1.355, .250), (-.02, 1, .03), (.25, -.10, 1)), manoD=mano((.640, 1.130, .230), (-.30, .55, .60), (.02, -.80, .60), 1.0, 'R', polo=(1.0, -.25, -.55)), escudo=(.62, .04, .78), recto=1.0, casco=(0, 0), parpadoD=.30, parpadoI=.33, cenoD=12, cenoI=12), **k})
def GU(**k):
    """En guardia: casco cerrado, escudo adelante, la lanza por encima del hombro."""
    return con(**{**dict(cadera=(0, -.085, .010), giro=(5, -30, 0), torso=(6, -4, 0), cabeza=(-6, 30, 0), parpadoD=.34, parpadoI=.34, cenoD=20, cenoI=20, recto=1.0, casco=(1, 1), golilla=.30, pieD=pie(.010, 0, .330, 0, 4), pieI=pie(-.070, 0, -.270, 10, -44), arma=180, manoI=lanza((-.560, 2.020, -.060), (.16, -.10, 1), (-.10, 1, .10), inv=True, polo=(1.0, -.30, -.40)), manoD=mano((.120, 1.420, .640), (.10, 1, .10), (-.90, .05, .45), 1.0, 'R', polo=(1.0, -.50, -.20)), escudo=(.16, .04, 1.0), cola=(8, 10, 0)), **k})


def posar(m, e, ine, nombre, p, dura=1.6):
    """Una postura quieta con la tela y las plumas ya asentadas."""
    ine.reinicia(); q = con() if p is None else p
    for i in range(int(dura*120)): o, W, pos = ine.paso(q, 1/120)
    for v in o.values():
        if 't' in v: v['t'] = np.asarray(v['t'], float)*E_['R'].ESCALA
    m.clip(nombre, .1, lambda t, o=o: o, 30); return o, W, pos

def preparar(m, R):
    e = esqueleto(m, R); E_.update(e=e, R=R, m=m); ine = inercia(m, e, R); return e, ine
