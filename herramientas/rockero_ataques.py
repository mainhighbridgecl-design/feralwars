"""Los ataques del Jabalí Rockero contra el recluta de trapo. Cada uno está en rockero_tabla.py con su daño, su estado y cómo se esquiva; aquí se
actúan los dos a la vez, y se ve qué le hace el estado al que lo recibe.

Todo va a ritmo: un tiempo dura 0,4 s y cuatro son un compás (1,6 s). El primer golpe cae siempre en el segundo 1,6 del clip (el solo, en el 4,8), así el
aviso parte en «IM[0] - aviso» y la música del video calza sin tocar nada. Los clips duran compases enteros. IMP guarda el segundo de cada golpe.
El jabalí mira a +z; el recluta lo mira a él. En su propio piso, +z también es «hacia el jabalí».
"""
import math
import numpy as np
from marcial import *
import rockero_cuerpo as L, recluta as Q, rockero as Ro, rockero_tabla as TB
from rockero_cuerpo import gui, toca, TOCA, TRASTE, RASG, HD, HI, HI2, NADA, NADAP, ESPALDA, FUSA0, PLANTADA
from rockero_fx import *
from comando_ataques import rec, toque, SUELTO, AIRE, BOCARRIBA, BOCABAJO, vuela, une_k
from zorrillo_ataques import tos, a_ciegas

ATQ, IMP = {}, {}
EJ = 1.4          # cuánto se agranda en el juego: con eso las ondas llegan justo hasta donde pegan
def atq(nombre, T, golpes=(), hay=((0, 3.0, 180),)):
    def dec(f): ATQ[nombre] = (T, f, hay); IMP[nombre] = tuple(golpes); return f
    return dec
def cu(nombre, t=None):
    """Los segundos en que Fusa golpea las baquetas: uno por tiempo desde que parte el aviso."""
    a = TB.DE[nombre]; t = IMP[nombre][0] if t is None else t; n = a['cuenta']; return tuple(round(t - TB.TIEMPO*(n - i), 3) for i in range(n))
def desde(nombre): return max(.02, IMP[nombre][0] - TB.DE[nombre]['aviso'])

# ------------------------------------------------------------------------------ el jabalí
def jab(x=0, z=0, yaw=0, y=0, k=1.0, **e):
    """En guardia, parado en (x, z) y mirando hacia yaw."""
    R = ry(math.radians(yaw)); o = dict(raiz=(x, y, z), gir=(0, yaw, 0))
    for l in 'DI': p = L.GUARDIA['p' + l]; v = R @ (V(*p['v'])*k); o['p' + l] = pie(x + v[0], z + v[2], yaw + p['g'][0], p['g'][1], arco=.06)
    return dict(o, **e)
def ax(h, d, e, a=.43, **k): return gui(h, tuple(-np.asarray(d, float)), e, a=a, **k)          # el hacha: manos en h, la hoja hacia d y el filo hacia e
DOS = dict(mD=HD, mI=HI)
ALTO, CIMA, PEGA, PISO_ = ax((.33, .98, .02), (.34, .74, -.58), (-.05, .62, .78)), ax((.27, 1.08, .24), (.13, .90, .42), (0, -.42, .90)), ax((.08, .86, .34), (-.06, .10, 1), (0, -1, .10)), ax((.05, .64, .33), (-.04, -.52, .85), (0, -.85, -.52))
DER, DER1, MED, IZQ1, IZQ = ax((.36, .84, .02), (.80, .22, -.56), (.56, 0, .80)), ax((.24, .84, .24), (.76, .08, .64), (-.64, 0, .76)), ax((.03, .82, .36), (.0, .04, 1), (-1, 0, 0)), ax((-.17, .82, .27), (-.76, .02, .64), (-.64, 0, -.76)), ax((-.28, .84, .12), (-.90, .10, -.42), (.42, 0, -.90))
BAJO_, SUBE_ = ax((.24, .60, .22), (.42, -.55, -.10), (.2, .1, 1)), ax((.10, 1.02, .34), (-.05, .80, .62), (0, .62, -.80))
LLEVA = gui((.440, .720, .030), (-.05, .66, .75), (1, .10, 0), a=.56)          # en la diestra, con la hoja atrás: para correr
UNA = mano((0, .560, .004), 'Arma', (.2, .1, 1), (-1, 0, 0), 'puno', codo=(1, -.2, -.5)); SUELTA = lambda x=-.42, y=.62, z=.12, pose='suave': mano((x, y, z), 'raiz', (-.2, -1, .3), (1, 0, 0), pose, codo=(-1, -.2, -.4))
def hachazo(t, h=1.0, vuelve=None):
    """De arriba abajo: el peso se va atrás, sale desde el pie y el filo llega último."""
    return [(t - .16, dict(arma=ALTO, tw=34, cadg=(-6, 0, 0), pec=(-8, 0, 0), cin=(-4, 0, 0), cad=(0, -.035, -.05), cab=(-2, 0, 0)), 's', .34), (t - .06, dict(arma=CIMA), 'a', .10), (t, dict(arma=PEGA), 'l', .06), (t + .10, dict(arma=PISO_), 'd', .10), (t + .02, dict(tw=-26, cadg=(16, 0, 0), pec=(18, 0, 0), cin=(8, 0, 0), cad=(0, -.085*h, .06), cab=(10, 0, 0)), 'a', .16)]
def tajo_(t, va='I', antes=.18):
    """De lado: va hacia la izquierda (I) o vuelve hacia la derecha (D), con la otra hoja."""
    P = (DER, DER1, MED, IZQ1, IZQ); P = P if va == 'I' else P[::-1]; s = 1 if va == 'I' else -1
    return [(t - antes, dict(arma=P[0], tw=38*s, cad=(.02*s, -.05, -.03), cadg=(2, 0, 0)), 's', .22), (t - .055, dict(arma=P[1]), 'a', antes - .055), (t, dict(arma=P[2]), 'l', .055), (t + .055, dict(arma=P[3]), 'l', .055), (t + .16, dict(arma=P[4]), 'd', .105), (t + .03, dict(tw=-40*s, cadg=(10, 0, 0), pec=(10, 0, 0), cad=(-.02*s, -.06, .05)), 'a', antes)]
def rasgueo(t, k=1.0, vuelve=True): return [(t - .05, dict(mI=RASG(-1.2*k)), 's', .10), (t + .035, dict(mI=RASG(1.3*k)), 'a', .08)] + ([(t + .22, dict(mI=RASG(0)), 's', .17)] if vuelve else [])
ARRIBA = mano((-.440, 1.360, .060), 'raiz', (-.10, 1, .05), (1, 0, .1), 'puno', codo=(-1, .1, -.2))
def molino(t, antes=.42):
    """El rasgueo de molino: el brazo da la vuelta entera y cae sobre las cuerdas justo en t."""
    return [(t - .24, dict(mI=ARRIBA, tw=26, cab=(-12, 0, 0), pec=(-8, 0, 0), cad=(0, .01, -.04)), 's', antes), (t - .10, dict(mI=mano((-.330, 1.060, .330), 'raiz', (.2, .3, 1), (.4, -.8, 0), 'puno', codo=(-1, .1, 0))), 'a', .14), (t, dict(mI=RASG(-.4)), 'l', .10), (t + .05, dict(mI=RASG(1.7)), 'l', .05), (t + .20, dict(mI=mano((-.260, .560, .330), 'raiz', (.3, -.7, .6), (.6, .1, -1), 'puno', codo=(-1, -.2, -.3))), 'd', .15), (t + .02, dict(tw=-30, cab=(16, 0, 0), pec=(14, 0, 0), cadg=(8, 0, 0), cad=(0, -.07, .02)), 'a', .20)]
def late_(t, dur=.5, f=1.0, vol=None): return [(t - .02, dict(late=0)), (t, dict(late=f), 'p', .01), (t + dur, dict(late=0))] + ([(t - .5, dict(vol=.45)), (t - .2, dict(vol=vol), 's', .2)] if vol else [])
VUELVE = lambda t, d=.34, x=0, z=0, **e: [(t, dict(jab(x, z), cad=(0, -.030, 0), cadg=(4, 0, 0), cin=(2, 0, 0), pec=(4, 0, 0), tw=-14, cab=(2, 0, 0), arma=TOCA, mD=TRASTE(), mI=RASG(), cola=(0, 0), **e), 's', d)]
def grito(t, b=30, dur=.30): return [(t - .05, dict(boca=0)), (t + .02, dict(boca=b, grun=1), 'd'), (t + dur, dict(boca=0, grun=0))]
CUERNOS = lambda l='I', x=.40, y=1.36, z=.16: ref(l, mano((x, y, z), 'raiz', (0, 1, .05), (0, 0, 1), 'cuernos', codo=(1, -.3, .1)))
DEDOS['cuernos'] = ((46, 52), (-4, 2), (84, 88), (-4, 2))          # la pezuña con cuernos: índice y chico arriba
def fus(*K): return [(t, d, *r) for t, d, *r in K]
SALTITO = lambda t, n=2, h=.05, cada=.4: [q for i in range(n) for q in ((t + cada*(i + .4), dict(fu=(h, 0, 0, 0), fbD=(120, 30), fbI=(120, 30)), 'd', cada*.4), (t + cada*(i + 1), dict(fu=(0, 0, 0, 0), fbD=(30, 0), fbI=(30, 0)), 'a', cada*.45))]
TOCAN = lambda t0, t1, cada=.2: [q for i in range(int(round((t1 - t0)/cada))) for q in ((t0 + cada*i, dict([('fbD', (22, 74)), ('fbI', (22, 24))] if i % 2 == 0 else [('fbD', (22, 24)), ('fbI', (22, 74))]), 's', cada*.8),)]          # Fusa le da a la batería
ESCONDE = lambda t: [(t, dict(fu=(-.020, 14, 0, 0), fant=-1, fbD=(150, 40), fbI=(150, 40), fcab=(14, 0, 0), fceja=-1), 's', .12)]
BIEN = lambda t: [(t, dict(fu=(0, 0, 0, 0), fant=0, fbD=(0, 0), fbI=(0, 0), fcab=(0, 0, 0), fceja=0, ffeliz=0), 's', .2)]
QUIEN = lambda: [(0, dict(c='bravo'))]

# ------------------------------------------------------------------------------ el recluta con cada estado
def pasos(K):
    """Camina: [(segundo, x, z, yaw)], un pie por vez."""
    return [(t, rec(x, z, yaw), 's', .30) for t, x, z, yaw in K]
def lento(t0, t1, z0, z1, x=0.0):
    """Frenado: cada paso le cuesta el doble, como con barro hasta las rodillas."""
    K = []; n = max(2, int((t1 - t0)/.8)); dz = (z1 - z0)/n
    for i in range(n): t = t0 + (t1 - t0)*(i + .8)/n; l = 'DI'[i % 2]; s = 1 if l == 'D' else -1; K += [(t, {'p' + l: pie(x + s*.12, z0 + dz*(i + 1) + .10, 12*s, arco=.03), 'cad': (.02*s, -.11, .04), 'cadg': (18, 0, 7*s)}, 's', .60), (t + .10, dict(cad=(0, -.06, .02), cadg=(12, 0, 0))), (t + .05, dict(raiz=(x, 0, z0 + dz*(i + 1))), 's', .58)]
    return K
def arrastra(t, d=1.6, x=0.0, z=0.0, dur=.5):
    """Empujado: de pie, con los talones clavados, hasta que los pies no dan más y cae sentado."""
    z1 = z - d; return [(t, dict(c='ay')), (t + dur, dict(raiz=(x, 0, z1), pD=pie(x + .15, z1 + .26, 14, -24), pI=pie(x - .14, z1 + .22, -14, -24)), 'd', dur), (t + .10, dict(cad=(0, -.08, .10), cadg=(-16, 0, 0), pec=(26, 0, 0), cab=(16, 0, 0), mD=mano((.20, .98, .46), 'raiz', (.1, .3, 1), (0, -1, 0), 'abierta'), mI=mano((-.20, .94, .46), 'raiz', (-.1, .3, 1), (0, -1, 0), 'abierta')), 'd', .10)]
SENTON = lambda t, x, z: [(t, dict(raiz=(x, -.42, z - .10), cadg=(-22, 0, 0), pec=(10, 0, 0), cab=(0, 0, 0), cad=(0, 0, 0), pD=pie(x + .16, z + .34, 18, -30), pI=pie(x - .16, z + .30, -18, -30), mD=mano((.26, .52, -.18), 'raiz', (.2, -.5, -1), (0, -1, 0), 'abierta', codo=(1, -.2, -.6)), mI=mano((-.26, .52, -.18), 'raiz', (-.2, -.5, -1), (0, -1, 0), 'abierta', codo=(-1, -.2, -.6)), c='mareo'), 'a', .24), (t + .10, dict(raiz=(x, -.37, z - .12)), 'd', .10), (t + .20, dict(raiz=(x, -.42, z - .12)), 'a', .10)]
def baila(t0, t1, cada=.4):
    """Cabecea a ritmo: no se dio ni cuenta."""
    K = []
    for i in range(int(round((t1 - t0)/cada))): t = t0 + cada*i; K += [(t, dict(cab=(24, 0, 0), pec=(12, 0, 0), cad=(0, -.075, 0)), 'a', cada*.4), (t + cada*.55, dict(cab=(-10, 0, 0), pec=(2, 0, 0), cad=(0, -.03, 0)), 's', cada*.5)]
    return K

# ============================================================================== 1. hachazo: el básico
@atq('Hachazo', 3.2, (1.6,))
def _(IM):
    h = IM[0]; D = 1.66; c = cu('Hachazo'); t0 = desde('Hachazo')
    K = une_k([(0, dict(c='serio')), (.62, dict(c='enojo')), (.90, DOS, 's', .28), (1.10, dict(jab(0, -.06), cresta=.6), 's', .3), (h, dict(jab(0, .26), c='esfuerzo'), 's', .22)], hachazo(h), grito(h, 28, .3), [(h + .16, dict(c='enojo'))], VUELVE(2.12, .36, 0, .10), rasgueo(2.4, 1.2), late_(2.4, .5, .8), [(2.42, dict(c='rock', cab=(14, 0, 0), cresta=1, boca=8), 'a', .12), (2.62, dict(cab=(-4, 0, 0))), (2.8, dict(cab=(12, 0, 0))), (3.18, dict(jab(0, 0), cab=(2, 0, 0), c='serio', cresta=0, boca=0), 's', .3)], baquetas(c), SALTITO(h + .4, 2))
    R = une_k(QUIEN(), [(1.05, dict(c='susto', cab=(-14, 0, 0))), (h, dict(c='ay')), (h + .20, dict(rec(0, -.22), cad=(0, -.12, -.02), cadg=(10, 0, 0)), 'd', .18), (2.3, dict(c='mareo', cad=(0, -.04, 0), cadg=(5, 0, 0)), 's', .4), (2.9, dict(c='bravo'))])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (34, 0, 0), (20, 0, 0), cad=(0, -.06, 0), tp=.08)]], est=[(h - .12, h + .06, 'F', 0)], fx=lambda t, C: une(cuenta(t, c, C), marca('danio', t, t0, h, (0, D), .9), estalla(0, t, h, (0, 1.14, D - .16), 1.0, piso=False), onda('danio', t, h, 0, D, 1.0), palabra_('FxCrac', t, h + .01, (.05, 1.66, D), 1.0), melodia(t, 2.4, 2.75, (-.10, .85, .45), (0, 4), .4, .6, 1.6)))

# ============================================================================== 2. riff de hachazos: tres a compás
@atq('Riff_de_hachazos', 4.8, (1.6, 2.0, 2.4))
def _(IM):
    a, b, h = IM; D = 1.62; c = cu('Riff_de_hachazos'); t0 = desde('Riff_de_hachazos')
    K = une_k([(0, dict(c='astuto', comis=(.7, .2))), (.75, dict(c='enojo')), (1.0, DOS, 's', .3), (a - .1, jab(0, .10), 's', .2), (b - .06, jab(0, .30, 0), 's', .22), (h - .04, jab(0, .55, 0), 's', .22)], tajo_(a, 'I', .20), tajo_(b, 'D', .16), hachazo(h), [(a, dict(c='esfuerzo')), (h + .02, dict(boca=26, grun=1), 'd', .06), (h + .3, dict(boca=0, grun=0)), (h + .2, dict(c='enojo'))],
              # y el remate: una vuelta de la guitarra alrededor del mástil y el último acorde
              VUELVE(3.12, .40, 0, .30, c='orgullo', comis=(.8, .8)), molino(3.6, .34), late_(3.6, .7, 1.0), [(3.62, dict(c='rock', boca=14, cresta=1)), (4.0, dict(cab=(-4, 0, 0), cresta=.8))], VUELVE(4.30, .3), [(4.7, dict(jab(0, 0), c='serio', cresta=0, boca=0, comis=(0, 0)), 's', .3)], baquetas(c), TOCAN(a, h + .1, .2), SALTITO(3.2, 3))
    R = une_k(QUIEN(), [(1.1, dict(c='susto')), (a + .14, dict(rec(-.10, -.16, 24)), 's', .16), (a, dict(c='ay')), (b + .14, dict(rec(.10, -.36, -24)), 's', .18)], [(h, dict(c='ay')), (h + .06, dict(cad=(0, -.10, 0)))], vuela(h + .06, -.36, .95, .22, .42, x=.10, x1=.04))
    return dict(D=D, K=K, R=[R], hit=[[toque(a, (0, -34, -14), (0, -22, 0)), toque(b, (0, 34, 14), (0, 22, 0)), toque(h, (34, 0, 0), (20, 0, 0))]], est=[(a - .12, a + .14, 'F', 0), (b - .10, b + .14, 'B', 2), (h - .12, h + .06, 'F', 0)], fx=lambda t, C: une(cuenta(t, c, C), marca('danio', t, t0, a, (0, D), .9), marca('danio', t, a + .01, b, (0, D + .2), .9), marca('danio', t, b + .01, h, (0, D + .4), .9), estalla(0, t, a, (-.05, .92, D - .16), .8, piso=False), estalla(1, t, b, (.05, .96, D), .9, piso=False, an=0), estalla(2, t, h, (0, 1.05, D + .22), 1.15, piso=False), onda('danio', t, h, 0, D + .3, 1.1), palabra_('FxZas', t, a + .01, (-.35, 1.55, D - .1), .0), palabra_('FxPum', t, b + .01, (.0, 1.62, D), .8, .34), palabra_('FxCrac', t, h + .02, (.05, 1.70, D + .25), 1.15), aturdido(t, 3.05, 4.7, p=(0, 1.12, .28), r=.18), melodia(t, 3.6, 4.1, (-.10, .85, .45), (0, 6), .6, .7, 1.5)))

# ============================================================================== 3. acorde de poder: la onda que empuja
@atq('Acorde_de_poder', 4.8, (1.6,))
def _(IM):
    h = IM[0]; D = 2.5; c = cu('Acorde_de_poder'); t0 = desde('Acorde_de_poder')
    K = une_k([(0, dict(c='serio')), (.40, dict(c='concentra', vol=.45)), (.42, dict(pD=pie(.250, .190, 16), pI=pie(-.255, -.190, -52), cad=(0, -.06, 0), arma=toca(0, -.02, 0)), 's', .3), (.9, dict(vol=1, cresta=.7, late=.25), 's', .4)], molino(h, .50), late_(h, 1.0, 1.6), grito(h, 32, .6), [(h - .2, dict(c='furia')), (h + .05, dict(c='rock', cresta=1, viento=1.2), 'd', .05), (h + .10, dict(raiz=(0, 0, -.16), pD=pie(.250, .06, 16), pI=pie(-.255, -.33, -52)), 'd', .22), (h + .8, dict(viento=0))],
              [(2.6, dict(cab=(-8, 0, 0), mI=CUERNOS('I'), c='orgullo', comis=(.9, .9), tw=8), 's', .34), (2.7, dict(lengua=1, boca=12)), (3.2, dict(c='sereno', cab=(-16, 0, 8))), (3.7, dict(lengua=0, boca=0))], VUELVE(4.2, .34, vol=.45), [(4.3, dict(c='serio', comis=(0, 0), cresta=0))], baquetas(c), [(h, dict(plat=1), 'p', .02), (h + .5, dict(plat=0))], TOCAN(h, h + .8, .1), SALTITO(2.8, 3))
    R = une_k(QUIEN(), [(1.0, dict(c='duda'))], arrastra(h + .04, 2.4, dur=.62), SENTON(h + .86, 0, -2.4), [(3.4, dict(c='duda', cab=(-6, 10, 0))), (4.2, dict(cab=(-6, -12, 0)))])
    return dict(D=D, K=K, R=[R], hit=[[toque(h + .04, (-24, 0, 0), (-10, 0, 0))]], fx=lambda t, C: une(cuenta(t, c, C), franja('empujado', t, t0, h, (0, .45), (0, 6.0), 1.4), acordes(t, h, C, 5, .4, 6.0/EJ if JUEGO else 6.2, .62, .075, .78, 1.0), golpe(1, t, h, (-.05, .78, .62), 1.2, e='empujado'), onda('empujado', t, h, 0, .1, 1.5, .5), palabra_('FxChan', t, h + .01, (0, 1.95, .30), 1.15, .75), empujado(t, h + .06, h + .85, C), melodia(t, h, 2.5, (-.05, .9, .5), (0, 6), .8, .9, 1.2)))

# ============================================================================== 4. púas de regalo: un abanico de cinco
@atq('Puas_de_regalo', 4.8, (1.6, 2.0))
def _(IM):
    a, h = IM; D = 3.3; c = cu('Puas_de_regalo'); t0 = desde('Puas_de_regalo'); AN = (-30, -15, 0, 15, 30); fin = [(4.4*math.sin(math.radians(g)), .10 if abs(g) > 5 else .92, 4.4*math.cos(math.radians(g))) if abs(g) > 5 else (0, .92, D - .20) for g in AN]
    if JUEGO: fin = [(10/EJ*math.sin(math.radians(g)), .62, 10/EJ*math.cos(math.radians(g))) for g in AN]          # las cinco llegan a diez bloques, a la velocidad con que las mide el juego (jabali_rockero.gd)
    sale = lambda C: C[0].espacio('ManoI')[1]((0, .02, .05)); TT = [Tiro(f'FxPua{i}', a, a + .60 if JUEGO else h if i == 2 else a + .52, q, .02, desde=sale, gira=(0, 0, 1500), tam=1.15, g0=(70, AN[i], 0)) for i, q in enumerate(fin)]
    MEDALLA = mano((-.030, .930, .330), 'raiz', (.85, .4, -.1), (.2, .2, -1), 'pinza', codo=(-1, -.3, 0)); CARGA = mano((.120, 1.000, .400), 'raiz', (.9, .3, .1), (.1, -1, 0), 'plana', codo=(-1, .2, .2)); SUEL = mano((-.560, .960, .330), 'raiz', (-.8, .2, .7), (.3, -1, .2), 'plana', codo=(-1, .1, -.2))
    K = une_k([(0, dict(c='serio')), (.70, dict(arma=toca(0, -.07, .01)), 's', .3), (.72, dict(mI=MEDALLA, c='astuto', comis=(.8, .2), cab=(10, 4, 0)), 's', .3), (1.02, dict(cab=(0, 0, 0))), (a - .10, dict(mI=CARGA, tw=-34, cad=(0, -.05, -.03), pec=(8, 0, 0)), 's', .34), (a + .07, dict(mI=SUEL, tw=26, cad=(0, -.05, .05), pec=(6, 0, 0)), 'a', .15), (a, dict(c='enojo')), (h + .05, dict(c='sorpresa')), (h + .5, dict(c='feliz', comis=(1, 1)))],
              # sopla la última y se la guarda detrás de la oreja; después señala: «para ti»
              [(2.9, dict(mI=mano((-.190, .990, .420), 'raiz', (.6, .8, 0), (.6, 0, -1), 'pinza', codo=(-1, -.4, .1)), cab=(6, -10, 0), c='sereno', tw=-6), 's', .34), (3.05, dict(cach=(1.2, 1.2))), (3.2, dict(cach=(.8, .8), boca=6), 'a', .1), (3.5, dict(cach=(.92, .92), boca=0)), (3.62, dict(mI=mano((-.300, .930, .480), 'raiz', (.35, .1, 1), (0, -1, 0), 'apunta', codo=(-1, -.3, 0)), c='astuto', cab=(-2, 0, 8), comis=(.9, .4), parp=(0, 1)), 's', .24), (4.05, dict(parp=(0, 0)))], VUELVE(4.5, .32, c='serio', comis=(0, 0)), baquetas(c), SALTITO(2.4, 4))
    R = une_k(QUIEN(), [(1.2, dict(c='susto')), (h, dict(c='ay')), (h + .20, dict(rec(0, -.24), cad=(0, -.08, -.03)), 'd', .18), (2.7, dict(c='duda', cad=(0, -.035, 0), mD=mano((.05, 1.12, .24), 'raiz', (-.7, .7, 0), (0, 0, -1), 'suave')), 's', .3), (3.3, dict(cab=(10, 0, 8)))])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (-30, 0, 0), (-16, 0, 0), cad=(0, 0, -.05))]], fx=lambda t, C: une(cuenta(t, c, C), cuna('danio', t, t0, a + .1, (0, .30), 3.8), *[f(t, C) for f in TT], golpe(4, t, a, (-.30, 1.0, .50), .9), *([] if JUEGO else [estalla(2, t, h, (0, .92, D - .20), .9, piso=False), *[golpe(5 + k, t, a + .52, fin[i], .5) for k, i in enumerate((1, 3))], palabra_('FxTin', t, h + .01, (.05, 1.62, D), .0), palabra_('FxPum', t, h + .01, (.05, 1.60, D), .8)])))

# ============================================================================== 5. mosh: embestida de cabeza
@atq('Mosh', 4.8, (1.6,))
def _(IM):
    h = IM[0]; D = 4.0; Zf = 3.05; c = cu('Mosh'); t0 = desde('Mosh'); PASO = [(1.18, .10, 'D'), (1.28, .75, 'I'), (1.38, 1.45, 'D'), (1.48, 2.20, 'I'), (1.58, 2.95, 'D'), (1.74, 3.35, 'I'), (1.90, 3.45, 'D')]
    K = une_k([(0, dict(c='serio')), (.44, dict(c='furia', arma=LLEVA, mD=UNA, mI=SUELTA()), 's', .3), (.60, dict(cad=(0, -.10, -.06), cadg=(22, 0, 0), pec=(22, 0, 0), cab=(34, 0, 0), cola=(.7, 0), cresta=.3), 's', .3)], [q for i in range(2) for q in ((.66 + .26*i, dict(pI=pie(-.190, -.34, -20, 30, .05)), 's', .13), (.79 + .26*i, dict(pI=pie(-.190, -.10, -20)), 'a', .13))],
              [(1.12, dict(cad=(0, -.12, -.12)), 's', .12), (h, dict(raiz=(0, 0, Zf - .32)), 'a', .46), (h + .35, dict(raiz=(0, 0, Zf)), 'd', .34), (1.26, dict(cad=(0, -.06, .08), cadg=(34, 0, 0), pec=(26, 0, 0), cab=(56, 0, 0), viento=2.0, c='esfuerzo'), 's', .12), (h + .03, dict(cab=(40, 0, 0), pec=(14, 0, 0)), 'd', .06)], [(t, {'p' + l: pie(.10 if l == 'D' else -.10, z, 0, 0, arco=.12)}, 's', .16) for t, z, l in PASO],
              [(h + .1, dict(viento=0)), (2.05, dict(jab(0, Zf), cad=(0, -.05, 0), cadg=(6, 0, 0), pec=(4, 0, 0), cab=(6, 0, 0), c='dolor'), 's', .3)], *[[(2.18 + .11*i, dict(cab=(6, 16*(-1)**i, 8*(-1)**i)), 's', .10)] for i in range(4)], [(2.66, dict(cab=(-6, 0, 0), c='orgullo', comis=(.8, .8)), 's', .2), (2.95, dict(mI=CUERNOS('I'), cresta=1, c='rock', boca=16, lengua=.6, cab=(-10, 0, 0)), 'r', .26), (3.8, dict(boca=0, lengua=0))], VUELVE(4.4, .4, 0, Zf, cresta=0), [(4.5, dict(c='serio', comis=(0, 0)))], baquetas(c), ESCONDE(1.24), BIEN(2.2), SALTITO(2.8, 3))
    R = une_k(QUIEN(), [(1.0, dict(c='duda')), (1.4, dict(c='susto', cad=(0, -.07, -.05)))], vuela(h + .01, 0, 1.35, .62, .62, gx=-90, gz=20))
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (20, 0, 0), (26, 0, 0), cad=(0, 0, -.08))]], fx=lambda t, C: une(cuenta(t, c, C), franja('derribado', t, t0, h, (0, .35), (0, 6.6), 1.2), estalla(3, t, h, (0, .82, D - .20), 1.6, 'derribado', piso=False), onda('derribado', t, h, 0, D - .2, 1.6, .5), palabra_('FxPlaf', t, h + .02, (.05, 1.72, D - .1), 1.2, .7), aturdido(t, h + .95, 4.6, p=(0, 1.12, .28), r=.18), aturdido(t, 2.1, 2.62, 'Cabeza', (0, 1.75, 0), .20)))

# ============================================================================== 6. colmillazo: el único que eleva
@atq('Colmillazo', 4.8, (1.6, 2.68))
def _(IM):
    h, ca = IM; D = 1.44; c = cu('Colmillazo'); t0 = desde('Colmillazo')
    K = une_k([(0, dict(c='enojo')), (.7, dict(arma=LLEVA, mD=UNA, mI=SUELTA(-.44, .64, -.06, 'puno')), 's', .3), (.86, dict(c='furia')), (1.36, dict(jab(0, .02), cad=(0, -.150, -.02), cadg=(26, 0, 0), pec=(24, 0, 0), cab=(58, 0, 0), tw=0, cola=(-.3, 0)), 's', .42), (h, dict(cad=(0, .060, .14), cadg=(-4, 0, 0), pec=(-14, 0, 0), cab=(-34, 0, 0), cresta=1), 'a', .17), (h - .06, dict(c='esfuerzo')), (h + .10, dict(cab=(-44, 0, 0), raiz=(0, .05, .05), pD=pie(.185, .20, 4, 34), pI=pie(-.190, -.03, -40, 34)), 'd', .10), (h + .28, dict(raiz=(0, 0, .02), cad=(0, -.03, 0), cadg=(0, 0, 0), pec=(-8, 0, 0), pD=pie(.185, .11, 4), pI=pie(-.190, -.12, -40)), 'a', .14)], grito(h, 26, .3),
              # lo mira subir, da un paso atrás y le muestra el piso
              [(2.0, dict(c='alerta', cab=(-44, 0, 0), mira=(0, 16), comis=(.5, .5)), 's', .2), (2.36, dict(jab(0, -.62), cab=(-30, 0, 0)), 's', .4), (ca, dict(cab=(12, 0, 0), mira=(0, -14)), 'a', .26), (ca + .08, dict(c='dolor', cad=(0, -.06, 0))), (ca + .5, dict(c='astuto', comis=(.9, .3), mira=(0, 0), cab=(4, 8, 6), cresta=.2))], VUELVE(3.7, .4, 0, -.30), rasgueo(4.0, 1.0), [(4.7, dict(jab(0, 0), c='serio', comis=(0, 0), cresta=0), 's', .4)], baquetas(c), [(ca + .4, dict(fbD=(22, 74)), 's', .1), (ca + .6, dict(fbI=(22, 74)), 's', .1), (ca + .72, dict(plat=1, fbD=(150, 20), fbI=(150, 20), ffeliz=1)), (ca + 1.2, dict(plat=0))], BIEN(4.4))
    R = une_k(QUIEN(), [(1.1, dict(c='duda', cab=(18, 0, 0))), (h, dict(c='susto', raiz=(0, 0, 0)), 'l'), (h + .07, dict(AIRE, cab=(-30, 0, 0)), 's', .10), (h + .46, dict(raiz=(0, 1.55, -.10), gir=(-60, 0, 0), flojo=.3), 'd', .45), (h + .60, dict(raiz=(0, 1.55, -.12), gir=(-130, 0, 0)), 'l', .14), (ca - .02, dict(raiz=(0, .05, -.18), gir=(-290, 30, 0), flojo=1, cae=0), 'a', .46), (ca, dict(raiz=(0, -.42, -.18), gir=(-450, 30, 0), cae=1, bota=0, c='ay'), 'l', .03), (ca + .12, dict(bota=.12), 'd', .12), (ca + .26, dict(bota=0), 'a', .14), (ca + .4, dict(BOCARRIBA, c='ko'), 's', .3)])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (-40, 0, 0), (-20, 0, 0))]], fx=lambda t, C: une(cuenta(t, c, C), marca('elevado', t, t0, h, (0, D), .9), estalla(5, t, h, (0, .92, D - .16), 1.3, 'elevado', piso=False), palabra_('FxZas', t, h + .02, (.45, 1.80, D - .3), 1.1, .6), elevado(t, h + .05, ca - .05, C), onda('danio', t, ca, 0, D + .15, 1.1), estalla(6, t, ca, (0, .20, D + .15), .9, piso=False), palabra_('FxFlop', t, ca, (0, .9, D), .0), aturdido(t, ca + .5, 4.6, p=(0, 1.12, .28), r=.18)))

# ============================================================================== 7. acople: el chillido del amplificador
@atq('Acople', 4.8, (1.6,))
def _(IM):
    h = IM[0]; D = 2.25; c = cu('Acople'); t0 = desde('Acople'); f2 = 2.6
    K = une_k([(0, dict(c='astuto', comis=(.8, .3))), (.40, dict(c='concentra')), (.55, dict(jab(0, 0, 90), cad=(0, -.02, 0)), 's', .4), (.95, dict(jab(0, .06, 180), cad=(0, -.05, 0)), 's', .4), (1.25, dict(cad=(0, -.09, .10), cadg=(26, 0, 0), pec=(20, 0, 0), cab=(4, 30, 0), mira=(16, 0), vol=1), 's', .3), (h - .1, dict(mD=TRASTE(.30))), (h, dict(c='rock', boca=20, grun=1, ore=((60, 0), (60, 0)))), (f2, dict(boca=0, grun=0))], rasgueo(h, 1.4), [(h, dict(late=1.8, cada=.1), 'p', .01), (f2, dict(late=.6)), (f2 + .1, dict(late=0, cada=.4))], *[[(h + .10*i, dict(arma=toca(.012*(-1)**i, .008*(-1)**i, 0)), 's', .09)] for i in range(1, 10)],
              [(f2 + .2, dict(c='sorpresa', cab=(0, 40, 0), ore=((0, 0), (0, 0)), arma=TOCA, vol=.45)), (3.0, dict(c='verguenza', comis=(.6, .6)))], [(3.3, dict(jab(0, 0, 90), cadg=(4, 0, 0), pec=(4, 0, 0), cad=(0, -.03, 0), cab=(2, 0, 0)), 's', .4)], VUELVE(3.75, .42), [(4.0, dict(c='feliz', comis=(1, 1))), (4.7, dict(c='serio', comis=(0, 0), mira=(0, 0)))], baquetas(c), [(h - .06, dict(fant=-1, fbD=(150, 10), fbI=(150, 10), fceja=-1, fcab=(16, 0, 0)), 's', .1)], BIEN(3.1))
    TAPA = dict(mD=mano((.150, 1.10, .02), 'Cabeza', (-.2, 1, 0), (-1, 0, 0), 'plana', codo=(1, .1, 0)), mI=mano((-.150, 1.10, .02), 'Cabeza', (.2, 1, 0), (1, 0, 0), 'plana', codo=(-1, .1, 0)))
    R = une_k(QUIEN(), [(.9, dict(c='duda', cab=(4, 0, 12)))], [(h + .05, dict(TAPA, c='ay', cad=(0, -.12, 0), pec=(24, 0, 0), cab=(20, 0, 0)), 's', .12)], *[[(h + .1*i, dict(cadg=(6, 0, 5*(-1)**i)), 's', .09)] for i in range(1, 11)], [(2.8, dict(SUELTO, c='mareo', cadg=(10, 0, 0), pec=(26, 0, 0), cab=(20, 0, 0), cad=(0, -.10, 0)), 's', .4), (3.4, dict(cab=(24, 14, 6))), (4.2, dict(cab=(24, -14, -6)))])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (-20, 0, 0), (-10, 0, 0))]], fx=lambda t, C: une(cuenta(t, c, C), cuna('debilitado', t, t0, h + .05, (0, .35), 3.2), *[acordes(t, h + .2*j, C, 1, .35, 3.2/EJ if JUEGO else 3.3, .40, .10, .90, 1.0, 'Ampli', (0, 0, .1), chillo=j % 2) for j in range(5)], golpe(3, t, h, (0, .95, .75), 1.2, e='debilitado'), palabra_('FxSkri', t, h + .02, (0, 1.95, .55), 1.35, 1.0, tiembla=.02), debilitado(t, h + .5, 4.75)))

# ============================================================================== 8. bombo: tres pisotones que hay que saltar
@atq('Bombo', 4.8, (1.6, 2.0, 2.4))
def _(IM):
    D = 1.75; c = cu('Bombo'); t0 = desde('Bombo'); r = (1.3, 1.7, 2.1)
    alza = lambda l: {'p' + l: pata((.19 if l == 'D' else -.19, .42, .26), (0, -.25, 1), (0, -1, -.25))}
    pis = lambda t, l: [(t - .10, dict(alza(l), cad=((-.05 if l == 'D' else .05), .015, -.02), cadg=(-6, 0, (-7 if l == 'D' else 7)), cab=(-6, 0, 0)), 's', .24), (t, dict({'p' + l: pie(.21 if l == 'D' else -.21, .10 if l == 'D' else -.02, 10 if l == 'D' else -20)}, cad=(0, -.12, .02), cadg=(10, 0, 0), cab=(12, 0, 0)), 'A', .10)]
    K = une_k([(0, dict(c='serio')), (.5, dict(c='concentra')), (.9, dict(cresta=.5, c='enojo'))], pis(IM[0], 'D'), pis(IM[1], 'I'), pis(IM[2], 'D'), *[late_(t, .3, 1.5) for t in IM], *[rasgueo(t, 1.0, False) for t in IM], [(IM[0], dict(c='esfuerzo')), (IM[2], dict(boca=26, grun=1), 'd', .05), (IM[2] + .4, dict(boca=0, grun=0)), (3.0, dict(c='orgullo', comis=(.8, .8), cab=(-6, 0, 0), cad=(0, -.03, 0), cadg=(4, 0, 0)))], *[[(3.2 + .4*i, dict(cab=(10, 0, 0)), 'a', .16), (3.4 + .4*i, dict(cab=(-6, 0, 0)), 's', .2)] for i in range(3)], VUELVE(4.6, .3, c='serio', comis=(0, 0), cresta=0), baquetas(c), [(t, dict(fu=(0, 0, 0, 0)), 'a', .10) for t in IM], [(t - .12, dict(fu=(.05, 0, 0, 0)), 'd', .14) for t in IM], TOCAN(3.0, 4.4, .2))
    a, b, h = IM; ho = b + .28*0 + .10
    R = une_k(QUIEN(), [(a - .15, dict(c='susto', cad=(0, -.11, 0)), 's', .2), (a + .14, dict(raiz=(0, .42, 0), pD=pata((.12, .26, .10), (0, -.3, 1), (0, -1, 0)), pI=pata((-.12, .24, .06), (0, -.3, 1), (0, -1, 0)), cad=(0, 0, 0)), 'd', .20), (a + .32, dict(rec(0, 0), cad=(0, -.10, 0), c='bravo'), 'a', .18)], [(ho, dict(c='ay')), (ho + .12, dict(rec(.03, -.10, 8), cad=(0, -.14, 0), cadg=(14, 0, 8)), 'd', .12), (h + .22, dict(rec(-.03, -.18, -8), cad=(0, -.13, 0), cadg=(14, 0, -8)), 'd', .12)], lento(2.75, 4.75, -.18, .34), [(2.9, dict(c='bravo')), (4.0, dict(c='susto'))])
    return dict(D=D, K=K, R=[R], hit=[[toque(ho, (18, 0, 0), (12, 0, 0), cad=(0, -.05, 0)), toque(h + .10, (18, 0, 0), (12, 0, 0), cad=(0, -.05, 0))]], fx=lambda t, C: une(cuenta(t, c, C), marca('frenado', t, t0, a, (0, .05), r[0]), marca('frenado', t, a + .02, b, (0, .05), r[1]), marca('frenado', t, b + .02, h, (0, .05), r[2]), *[pisoton(i, t, q, .05*(-1)**i, .12, r[i]*(1.0 if JUEGO else 1.12)) for i, q in enumerate(IM)], *[palabra_(f'FxBom{i}', t, q, ((.55, 1.05, .1), (-.60, 1.25, .1), (.50, 1.55, .2))[i], 1.1 + .1*i, .38) for i, q in enumerate(IM)], frenado(t, h + .35, 4.75)))

# ============================================================================== 9. cuerda suelta: te trae hasta él
def linea(a, b, onda_=0.0, t=0.0, cae=0.0, lazo=0.0):
    """13 puntos de a hasta b, con una onda que corre y un lazo al final."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); la = uni(np.cross(Y, d)); P = []
    for k in range(13):
        u = k/12; q = a*(1 - u) + b*u + (la*math.sin(u*9 - t*30) + Y*math.cos(u*8 - t*26))*onda_*math.sin(math.pi*min(1, u*1.05)) - Y*cae*math.sin(math.pi*u)
        if lazo and k > 8: w = (k - 8)/4*TAU; q = b + la*lazo*math.sin(w) + d*lazo*(1 - math.cos(w)) + Y*.02*(k - 10)
        P.append(q)
    return P
@atq('Cuerda_suelta', 4.8, (1.6, 2.4))
def _(IM):
    h, ll = IM; D = 3.0; c = cu('Cuerda_suelta'); t0 = desde('Cuerda_suelta'); T_ = 3.6
    TIRA = mano((-.360, .980, .330), 'raiz', (.1, .5, 1), (1, 0, 0), 'puno', codo=(-1, -.1, -.3)); JALA = mano((-.480, .900, -.120), 'raiz', (.3, .4, 1), (1, 0, 0), 'puno', codo=(-1, 0, -1))
    K = une_k([(0, dict(c='astuto', comis=(.7, .2))), (.75, dict(c='concentra', cab=(16, 0, 0), mira=(0, -12)), 's', .3), (1.05, dict(mI=mano((.010, -.050, .075), 'Arma', (.5, .6, .2), (.1, 0, -1), 'pinza', codo=(-1, -.1, -.3)))), (1.36, dict(mI=JALA, tw=-34, c='enojo', cab=(0, 0, 0), mira=(0, 0), cad=(0, -.05, -.05)), 's', .30), (h - .04, dict(mI=TIRA, tw=30, cad=(0, -.05, .06), pec=(12, 0, 0)), 'a', .16), (h + .30, dict(c='astuto', comis=(.9, .9))), (2.02, dict(mI=JALA, tw=-36, cad=(0, -.08, -.10), cadg=(-8, 0, 0), pec=(-6, 0, 0), c='esfuerzo'), 'a', .20), (ll, dict(c='sorpresa', cadg=(4, 0, 0), pec=(4, 0, 0), cad=(0, -.03, 0), tw=-14, cab=(8, 0, 0)), 's', .2)],
              # y ahí lo tiene, con el hacha en alto
              [(2.72, dict(DOS), 's', .26), (2.95, dict(arma=ALTO, tw=30, cadg=(-4, 0, 0), pec=(-6, 0, 0), cad=(0, -.02, -.03), c='furia', cresta=1, cab=(8, 0, 0)), 's', .36), (3.1, dict(c='astuto', comis=(1, 1))), (T_, dict(cab=(10, 0, 8)))], [(4.0, dict(arma=ALTO)), (4.02, dict(c='furia', boca=20), 's', .1)], baquetas(c), baquetas((2.8, 3.2)), [(3.6, dict(ffeliz=1, fcab=(10, 0, 0)))])
    R = une_k(QUIEN(), [(1.3, dict(c='duda')), (h, dict(c='ay', mD=mano((.13, .66, .12), 'raiz', (-.5, -.8, .2), (-1, 0, 0), 'puno'), mI=mano((-.13, .66, .12), 'raiz', (.5, -.8, .2), (1, 0, 0), 'puno')), 's', .08), (1.98, dict(rec(0, -.10), cad=(0, -.10, -.05), cadg=(-6, 0, 0)), 's', .2), (2.02, dict(cadg=(20, 0, 0), pec=(14, 0, 0), cab=(-16, 0, 0), c='susto'), 'a', .08), (ll, dict(raiz=(0, 0, 1.85), pD=pata((.13, .10, -.26), (0, -.6, 1), (0, -1, -.4)), pI=pata((-.13, .14, -.34), (0, -.6, 1), (0, -1, -.4))), 's', .38), (2.2, dict(raiz=(0, .20, .92)), 'l', .18), (ll + .10, dict(rec(0, 1.78), cad=(0, -.10, 0), cadg=(6, 0, 0), pec=(4, 0, 0), cab=(-10, 0, 0)), 'd', .12), (2.9, dict(c='duda', cab=(-22, 0, 0), cad=(0, -.04, 0)), 's', .3), (3.3, dict(SUELTO, c='susto', cab=(-26, 0, 0)), 's', .2), (3.8, dict(cad=(0, -.12, -.02), cab=(-26, 0, 8)), 's', .3)])
    def fx(t, C):
        o = une(cuenta(t, c, C), cuenta(t, (2.8, 3.2), C), franja('atraido', t, t0, h, (0, .4), (0, 4.6), .6), palabra_('FxTin', t, h, (.05, 1.62, D), 1.0, .5), golpe(7, t, h, (0, .72, D - .18), 1.0, e='atraido'), palabra_('FxAlerta2', t, 3.3, (0, 1.72, D - 1.8), .8, .9), sudor_o(t, 3.3, 4.75))
        g = C[0].espacio('ManoI')[1]((0, .01, .05)); q = C[1].pos['Cadera'] + V(0, .16, .12*0)
        if 1.30 < t < h - .12: o.update(cuerda(linea(g, g + V(-.5, -.3, -.8), .10, t, .15)))
        elif h - .12 <= t < h: u = (t - h + .12)/.12; o.update(cuerda(linea(g, g*(1 - u) + (q + V(0, 0, -.10))*u, .16*(1 - u*.6), t)))
        elif h <= t < ll + .06: f = lim((t - h)/.1); o.update(cuerda(linea(g, q + V(0, 0, -.15), .10*math.exp(-5*(t - h)), t, 0, .15*f)))
        elif ll + .06 <= t < ll + .30: u = (t - ll - .06)/.24; o.update(cuerda(linea(g, g + V(.1, -.5*u - .1, .5*(1 - u)), .08, t, .1)))
        return o
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (-10, 0, 0), (-10, 0, 0))]], fx=fx)
def sudor_o(t, t0, t1):
    o = {}
    for i in range(2): v = ((t - t0)*1.1 + i*.5) % 1.0; o[f'FxGota{i}'] = dict(p=np.array([(.17 if i else -.17), 1.20 - .22*v, .10]), en='o:Cabeza', gira=False, s=1.5*math.sin(math.pi*v)**.5) if t0 < t < t1 else dict(s=.002, p=(0, .1, 0))
    return o

# ------------------------------------------------------------------------------ armar
def _cintas(est, t):
    """Qué deja estela y cuándo: el filo grande (F), la otra hoja (B)."""
    a_ = Ro_arma(); P = dict(F=(('Arma', a_['filo']), ('Arma', a_['punta'])), B=(('Arma', a_['filo']*V(-.8, 1, 1)), ('Arma', a_['punta']*V(-.8, .9, 1)))); o = []
    for a, b, q, k in est:
        f = pulso(t, a, a + .04, b, b + .10)
        if f > .02: o.append(dict(k=k, a=P[q][0], b=P[q][1], dura=.12, f=f))
    return tuple(o)
def Ro_arma(): return dict(filo=V(.352, -.03, 0), punta=V(.225, .365, 0))
def clips(solo=None):
    try: import rockero_ataques2          # noqa: suma los otros a ATQ
    except ModuleNotFoundError: pass
    out = []
    for n, (T, f, hay) in ATQ.items():
        if solo and n not in solo: continue
        d = f(IMP[n]); hay = d.get('hay') or ((0, d['D'], 180),); est = d.get('est', ()); ex = d.get('extra'); X_ = (lambda t, q, est=est, ex=ex: dict((ex(t, q) if ex else None) or {}, estelas=_cintas(est, t))); pose = actuar(L, d['K'], X_, d.get('fx'), d.get('base'), pestañea=d.get('pest', ())); B = d.get('baseR') or [None]*len(hay); XR = d.get('extraR') or [None]*len(hay)
        out.append(Clip(n, T, pose, [(actuar(Q, k, XR[i], None, B[i], golpes=d['hit'][i]), g) for i, (k, g) in enumerate(zip(d['R'], hay))]))
    return out
