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


def CA(**k):
    """El canto del alba: pecho afuera, alas abiertas de par en par (adentro llevan el amanecer), golilla de sol y la cresta en llamas."""
    q = dict(d=(.96, .22, .10), a=(0, .96, -.26)); D = mano((1.110, 1.800, .060), q['a'], q['d'], 1.0, 'R', polo=(1, -.42, -.55)); return con(**{**dict(cadera=(0, .010, .020), giro=(-3, 0, 0), torso=(-9, 0, 0), cabeza=(-15, 0, 0), boca=34, parpadoD=.36, parpadoI=.36, cenoD=18, cenoI=18, cejaD=.10, cejaI=.10, casco=(0, 0), golilla=1.0, llamas=(1,)*7, pieD=pie(.075, 0, .080, 0, 24), pieI=pie(-.075, 0, .030, 0, -26), manoD=D, manoI=lanza((-1.150, 1.790, .070), (-.06, 1, .05), (-.96, .16, .16), polo=(1, -.42, -.55)),
        alaD=(1, .06, -1, .02, .55), alaI=(1, .06, -1, .02, .55), escudo=(.15, .10, -1.0), recto=0.0, cola=(16, 34, 0), barba=8, respira=2.4, penacho=(8, 6)), **k})
def ES(**k):
    """La estocada: todo el cuerpo detrás de la punta."""
    return con(**{**dict(cadera=(.02, -.200, .260), giro=(12, 26, 0), torso=(12, 14, 0), cabeza=(-12, -30, 0), boca=22, parpadoD=.22, parpadoI=.22, cenoD=24, cenoI=24, casco=(1, 1), golilla=.75, brasas=1.0, pieD=pie(.060, 0, .620, 0, 8), pieI=pie(-.120, 0, -.420, 34, -30), manoI=lanza((-.180, 1.500, 1.120), (.05, -.05, 1), (.10, .10, .60), polo=(.9, -.5, -.6)), manoD=mano((.700, 1.270, .040), (.10, .9, .10), (.05, -.3, 1), 1.0, 'R', polo=(.45, .15, -1)), escudo=(1, .10, .25), recto=1.0, cola=(18, 22, -10)), **k})

def posar(m, e, ine, nombre, p, dura=1.6, viento=None):
    """Una postura quieta con la tela y las plumas ya asentadas. viento: (fuerza, segundos) para que la capa quede volando."""
    ine.reinicia(); q = con() if p is None else p
    for i in range(int(dura*120)):
        e.tic = i/120
        if viento: q['viento'][0] = viento*suave(i/120/dura*1.4)
        o, W, pos = ine.paso(q, 1/120)
    for v in o.values():
        if 't' in v: v['t'] = np.asarray(v['t'], float)*E_['R'].ESCALA
    m.clip(nombre, .1, lambda t, o=o: o, 30); return o, W, pos

def preparar(m, R):
    e = esqueleto(m, R); E_.update(e=e, R=R, m=m); ine = inercia(m, e, R); return e, ine
