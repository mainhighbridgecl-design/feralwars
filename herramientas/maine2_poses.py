"""Posturas del Maine Coon del estilo nuevo, para las láminas del diseño: el mandoble al hombro, plantado, el tajo del león y el rugido.

    import maine2_poses as PO; PO.empieza(e); p = PO.HOMBRO()        p se le da a Inercia.paso hasta que la tela se aquieta
"""
import math
import numpy as np
from prismas import *
from bipedo import *
from maine2_huesos import PROPIO, AT
import maine2_ropa as Q
from esfinge_cuerpo import S
E_ = {}
_e = V(-1, 1, 1)
def el(a, b): return b if S['ella'] else a
def palma(l, c, d, n, cierra=.10, w='R', polo=(1.0, -.5, -.3), pulgar=.1):
    """La mano abierta con el centro de la palma en c, los dedos hacia d y la palma mirando a n."""
    e = E_['e']; d = uni(np.array(d, float)); n = np.array(n, float); n = uni(n - d*np.dot(n, d)); th = cruz(n, d) if l == 'D' else cruz(d, n); q = e.ma[l]; RM = np.column_stack([d, n, cruz(d, n)]) @ np.column_stack([q['d'], q['n'], cruz(q['d'], q['n'])]).T; a = RM @ q['a']; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, cierra, w, polo, pulgar)
def puño(l, c, a, d, w='R', polo=(1.0, -.5, -.3), ci=1.0):
    """El puño con el pulgar hacia a y los nudillos hacia d."""
    e = E_['e']; a = uni(np.array(a, float)); d = np.array(d, float); d = uni(d - a*np.dot(d, a)); RM = M_(a, cruz(d, a)) @ e.ma[l]['M'].T; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, ci, w, polo)
def kat(c, hoja, filo, dos=1, u2=-.150, w='R', polo=(1.0, -.55, -.45), polo2=(1.0, -.55, -.45), d2=None):
    """El mandoble: c, el puño derecho (la x crece hacia SU derecha); hoja, hacia dónde apunta; filo, hacia dónde mira. dos=1: la izquierda agarra más abajo."""
    e = E_['e']; c = np.array(c, float)*_e; a = uni(np.array(hoja, float)*_e); f = np.array(filo, float)*_e; f = uni(f - a*np.dot(f, a)); r = dict(manoI=puño('I', c, a, f, w, polo), sue=(0, 0, 0, 1, 0, 1, 0, 0, 0, 1), dosm=(0, u2, *f))
    if dos: d = f if d2 is None else uni(np.array(d2, float)*_e); RM = M_(a, cruz(d, a)) @ e.ma['D']['M'].T; r.update(manoD=mano(c + a*u2 - RM @ e.agarre['D'], a, d, 1.0, w, polo2), dosm=(1, u2, *d))
    return r
def empieza(e):
    E_['e'] = e; suelta = mano((.72, .82, .16), (-.18, .10, .98), (-.10, -.98, .16), .30, 'T', polo=(1.0, -.2, -.7))
    BASE = dict(cadera=(.030, -.045, 0), giro=(0, 13, -2.4), torso=(0, 5, 3.4), cabeza=(-3, -4, -2.5), parpadoD=.24, parpadoI=.28, cejaD=.04, cejaI=.02, cenoD=3, cenoI=4, sonrie=(.80, .25), pieD=pie(.045, 0, -.060, 0, 22), pieI=pie(-.050, 0, .080, 0, -16), manoD=suelta, manoI=tuple(-q if i in (0, 3, 6) else q for i, q in enumerate(suelta)), **{k: v for k, v in PROPIO.items() if k != 'sonrie'})
    E_['con'], E_['mas'], E_['claves'] = posturas(BASE, AT, arco=('manoD', 'manoI'))
def con(*a, **k): return E_['con'](*a, **k)
def cintura(l='D', y=.93, z=.10, x=None):
    """El puño en la cadera, con el dorso hacia adelante."""
    x = (.430 if not S['ella'] else .360) if x is None else x; sg = 1 if l == 'D' else -1; return puño(l, (sg*x, y, z), (sg*.10, .86, -.40), (-sg*.86, -.30, .40), 'T', (1.0, .05, -.55))
def REPOSO(): return con()
CARA = dict(pupila=1.0, parpadoD=.10, parpadoI=.17, grune=(.30, 0), sonrie=(.95, .25), cejaD=.10, cejaI=-.02, cenoD=2, cenoI=6)
def HOMBRO(**k):
    """La de siempre: el mandoble al hombro, el puño en la cadera y la media sonrisa."""
    return con(**{**dict(CARA, manoD=cintura('D'), mirada=(6, 1), cabeza=(-3, 0, -2.5), **kat((.505, .985, .350), (.46, .84, -.30), (-.88, .46, .0), dos=0, polo=(1.0, -.35, -.35))), **k})
def RUGIDO(**k):
    """El grito del león: el mandoble al cielo, la otra garra abierta, bien plantado, y la capa al viento."""
    return con(**{**dict(pupila=.55, parpadoD=.10, parpadoI=.10, grune=(1, 1), sonrie=(.2, .2), boca=30, cenoD=15, cenoI=15, cejaD=.02, cejaI=.02, orejaD=(-8, 14, -10), orejaI=(-8, 14, -10), lengua=(.10, .05), eriza=0.0, mirada=(0, 2),
        cadera=(.020, -.115, .010), giro=(2, 16, -3), torso=(-9, 6, 5), cabeza=(-9, -4, -5), pieD=pie(.110, 0, .090, 0, 26), pieI=pie(-.120, 0, -.080, 0, -34), manoD=palma('D', (.800, 1.000, .420), (.62, .20, .75), (-.20, .70, .68), .42, 'R', (1.0, -.7, -.5), .35),
        viento=2.6, cola=(10, 10, 0), **kat((.690, 1.830, .080), (.30, .95, -.12), (-.95, .30, .05), dos=0, polo=(1.0, -.15, -.55))), **k})
def PLANTADO(**k):
    """Ella: el mandoble apoyado en el piso, a su lado, la mano en la cadera y la ceja levantada."""
    return con(**{**dict(pupila=1.0, parpadoD=.17, parpadoI=.12, grune=(0, 0), sonrie=(.95, .45), cejaD=.0, cejaI=.16, cenoD=1, cenoI=-3, mirada=(-3, 1), cadera=(-.034, -.040, 0), giro=(0, -12, 3.4), torso=(0, 9, -5.0), cabeza=(-3, 4, 5.0), pieD=pie(.020, 0, .080, 0, 20), pieI=pie(-.030, 0, -.040, 0, -24),
        manoD=cintura('D'), **kat((.660, 1.035, .190), (.47, -.70, .35), (.80, .55, .0), dos=0, polo=(1.0, -.35, -.55))), **k})
def GUARDIA(**k):
    """Los dos: el mandoble con las dos manos, listo para lo que venga."""
    return con(**{**dict(pupila=.8, parpadoD=.16, parpadoI=.16, grune=(.3, .3), sonrie=(.4, .4), cenoD=9, cenoI=9, cadera=(0, -.110, .010), giro=(3, -26, 0), torso=(6, 4, 0), cabeza=(-2, 6, 0), mirada=(0, 0), pieD=pie(.060, 0, .200, 0, 8), pieI=pie(-.110, 0, -.170, 0, -42), **kat((.270, .980, .520), (.06, .80, .52), (0, .52, -.80), dos=1, u2=-.165)), **k})
def DESNUDO(**k):
    """Sin nada puesto: una mano en la cadera y la otra suelta."""
    q = E_['con']()['manoI']; f = CARA if not S['ella'] else dict(pupila=1.0, parpadoD=.17, parpadoI=.12, sonrie=(.95, .45), cejaI=.14, cenoD=1, cenoI=-3)
    return con(**{**dict(f, manoD=cintura('D', x=.385 if not S['ella'] else .325), manoI=q, mirada=(-4, 1), ve=0.0), **k})
