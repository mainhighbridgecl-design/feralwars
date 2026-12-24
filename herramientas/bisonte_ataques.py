"""Los ataques del Bisonte Blindado contra el recluta de trapo. Cada uno está en bisonte_tabla.py con su daño, su estado y cómo se esquiva; aquí se
actúan los dos a la vez, y se ve qué le hace el estado al que lo recibe.

Todos avisan antes: círculo o franja del color del estado, el faro que cambia a rojo, el visor que cae o la cola que se para. IMP guarda el segundo
exacto en que pega cada cosa. El bisonte mira a +z; el recluta lo mira a él. En su propio piso, +z también es «hacia el bisonte».
Pesa mucho: cada golpe parte en el pie, el cuerpo entero va detrás del escudo y después le cuesta frenar.
"""
import math
import numpy as np
from marcial import *
import bisonte_cuerpo as L, recluta as Q, bisonte as B
from bisonte_cuerpo import esc, ESC, MANGO, MANGOD, PUNO, NADA, NADAP, CINTO, FUNDA, PUESTO
from bisonte_fx import *
from comando_ataques import rec, toque, SUELTO, AIRE, BOCARRIBA, BOCABAJO, vuela, une_k

ATQ, IMP = {}, {}
def atq(nombre, T, golpes=(), hay=((0, 2.0, 180),)):
    def dec(f): ATQ[nombre] = (T, f, hay); IMP[nombre] = tuple(golpes); return f
    return dec

# ------------------------------------------------------------------------------ el bisonte
def bis(x=0, z=0, yaw=0, y=0, k=1.0, **e):
    """En guardia, parado en (x, z) y mirando hacia yaw."""
    R = ry(math.radians(yaw)); o = dict(raiz=(x, y, z), gir=(0, yaw, 0))
    for l in 'DI': p = L.GUARDIA['p' + l]; v = R @ (V(*p['v'])*k); o['p' + l] = pie(x + v[0], z + v[2], yaw + p['g'][0], p['g'][1], arco=.06)
    return dict(o, **e)
GDIA = {k: L.GUARDIA[k] for k in ('cad', 'cadg', 'cin', 'pec', 'tw', 'cab', 'mD', 'mI', 'escudo')}
FRENTE = esc(.02, .800, .790, -4, 0, 0)          # el escudo tapándolo entero
def grito(t, b=24, dur=.22): return [(t - .05, dict(boca=0)), (t + .02, dict(boca=b), 'd'), (t + dur, dict(boca=0))]
def vapor_(t, d=.35): return [(t, dict(sopla=0)), (t + .10, dict(sopla=1.2), 'd'), (t + d, dict(sopla=0))]
SALTITO = lambda t, n=2, h=.05: [q for i in range(n) for q in ((t + .24*i, dict(bo=(h, 0, 0, 0), boD=(120, 20), boI=(120, 20)), 'd', .11), (t + .24*i + .12, dict(bo=(0, 0, 0, 0), boD=(30, 0), boI=(30, 0)), 'a', .11))]
ESCONDE = lambda t: [(t, dict(bo=(-.17, 6, 0, 0), boore=-1, tapa=.12), 's', .16)]
ASOMA = lambda t: [(t, dict(bo=(0, 0, 0, 0), boore=.4, tapa=1), 'r', .26)]
MANDA = lambda t, y=0: [(t, dict(boD=(25, 95), bocab=(-4, y, 0), boore=1), 'd', .12)]          # apunta con el bracito: «¡a la carga!»
FIN = lambda t, d=.4: [(t, bis(**GDIA, visor=0, faro=0, cola=0, c='serio', boca=0, comis=(0, 0)), 's', d)]

AL_LADO = esc(-.72, .700, .160, -4, -72, 0); MLADO = mano((0, 0, -.068), 'Escudo', (.80, -.05, .60), (.60, .05, -.80), 'agarra', codo=(-.25, -.9, -.5))          # el escudo recogido a un costado: deja libres los cuernos
DOS = mano((.225, -.02, -.050), 'Escudo', (-.1, 1, .15), (0, 0, 1), 'abierta', codo=(1, -.5, -.3))          # la diestra empuja el escudo por detrás
RIN = lambda x=.52, y=.86, z=-.06: mano((x, y, z), 'raiz', (.1, .2, 1), (-1, 0, 0), 'puno', codo=(1, -.3, -.8))
CARGA = dict(cad=(0, -.13, .03), cadg=(20, 0, 0), pec=(13, 0, 0), tw=14, cab=(34, 0, 0), escudo=AL_LADO, mI=MLADO, mD=RIN())          # cabeza gacha, cuernos adelante
RG = dict(mD=Q.GUARDIA['mD'], mI=Q.GUARDIA['mI'])
def pasos(t0, t1, z0, z1, n, x=.19, arco=.13, primero='D', yaw=0, x0=0.0, x1=0.0, sale=.14, tal=0):
    """Carrera: los pies se turnan; cada uno cae un poco adelante del cuerpo."""
    K = []; h = (t1 - t0)/n; s = 1 if z1 >= z0 else -1; gi = 180 if s < 0 else 0
    for i in range(n):
        l = primero if i % 2 == 0 else ('I' if primero == 'D' else 'D'); g = (1 if l == 'D' else -1)*s; u = (i + 1)/n; K.append((t0 + h*(i + .85), {'p' + l: pie(x0 + (x1 - x0)*u + g*x, z0 + (z1 - z0)*u + s*sale*(u < .999), gi + yaw + g*s*8, tal, arco=arco)}, 's', h*1.35))
    return K
def trote(t0, t1, n, y=-.12, h=.05):
    """El cuerpo que sube y baja con cada zancada, y lo que lleva encima."""
    K = []; d = (t1 - t0)/n
    for i in range(n): K += [(t0 + d*(i + .5), dict(cad=(0, y + h, .03), cadg=(17, 0, 5*(-1)**i), bo=(.035, 0, 0, 0))), (t0 + d*(i + 1), dict(cad=(0, y - .02, .03), cadg=(22, 0, 3*(-1)**i), bo=(0, 0, 0, 0)))]
    return K
def avisa(t, faro=1): return [(t, dict(visor=1), 'a', .10), (t + .02, dict(faro=faro), 'p', .01), (t, dict(cola=1), 's', .25)]

# ------------------------------------------------------------------------------ los ataques
@atq('Escudazo', 2.4, (.74,))
def _(IM):
    h, = IM; D = 1.52
    K = une_k([(0, dict(c='serio')), (.16, dict(c='concentra'))], vapor_(.22), [(.46, dict(tw=8, escudo=esc(-.42, .72, .34, 0, -28, 6), cad=(0, -.10, -.07), cadg=(-3, 0, 0), pec=(-3, 0, 0), cab=(6, -4, 0), pD=pie(.225, -.215, 44), pI=pie(-.200, .120, 0, -14), mD=mano((.30, .86, .42), 'raiz', (-.2, .8, .6), (-.9, 0, -.3), 'puno', codo=(1, -.6, -.4))), 's', .34)],
              [(h - .02, dict(pI=pie(-.190, .520, 0, 0, arco=.10)), 's', .20), (h, dict(raiz=(0, 0, .34), tw=60, escudo=esc(-.05, .80, .845, -7, 0, 0), cad=(0, -.10, .05), cadg=(13, 0, 0), pec=(11, 0, 0), mD=mano((.44, .72, -.14), 'raiz', (.1, .2, 1), (-1, 0, 0), 'puno', codo=(1, -.2, -.8))), 'a', .15), (h - .04, dict(c='furia', boca=20, llama=0)), (h + .10, dict(raiz=(0, 0, .40), escudo=esc(-.05, .82, .86, -10, 0, 0), pD=pie(.215, .10, 34, 22)), 'd', .10), (h + .36, dict(boca=0, c='enojo'))],
              [(h + .62, dict(raiz=(0, 0, .30), tw=40, escudo=ESC, cad=(0, -.052, 0), cadg=(4, 0, 0), pec=(5, 0, 0), cab=(2, -4, 0), pD=pie(.215, .135, 40, arco=.05), pI=pie(-.205, .45, 2), mD=PUNO), 's', .34), (1.62, dict(c='orgullo', comis=(.5, .5), cab=(-6, 6, 0))), (2.3, dict(raiz=(0, 0, .30), cab=(2, -4, 0), c='serio', comis=(0, 0)))], MANDA(h - .1), [(h + .05, dict(bo=(.05, 0, 0, 0))), (h + .2, dict(bo=(0, 0, 0, 0))), (h + .6, dict(boD=(0, 0), bocab=(0, 0, 0)))], SALTITO(1.5, 2))
    R = une_k([(0, dict(c='bravo')), (.45, dict(c='susto')), (h, dict(c='ay')), (h + .05, dict(mD=mano((.30, 1.05, .18), 'raiz', (.3, 1, .4), (0, 0, 1), 'abierta'), mI=mano((-.30, 1.02, .16), 'raiz', (-.3, 1, .4), (0, 0, 1), 'abierta')), 'd', .06), (h + .42, dict(rec(0, -1.0), cadg=(16, 0, 0), cad=(0, -.07, .03), pec=(12, 0, 0)), 'd', .42), (1.55, dict(c='duda', cadg=(5, 0, 0), pec=(6, 0, 0), cad=(0, -.035, 0), **RG), 's', .4), (2.2, dict(c='bravo'))])
    return dict(D=D, K=K, R=[R], est=[(h - .14, h + .02, 'E', 0)], hit=[[toque(h, (-30, 0, 0), (-16, 0, 0), cad=(0, 0, -.06), tp=.08)]], fx=lambda t, C: une(linea(t, .10, h, (0, .75), (0, 2.1), .8, 'FxFranjaB'), impacto(0, t, h, (.0, .86, D - .30), 1.1, 2), palabra_('FxTonk', t, h + .02, (.0, 1.62, D + .10), .95), empujado(t, h + .03, h + .42, C)))

@atq('Cabezazo', 2.9, (.86,))
def _(IM):
    h, = IM; D = 1.28
    K = une_k([(0, dict(c='serio')), (.16, dict(c='enojo', ore=((20, 0), (20, 0))))], vapor_(.30), [(.60, dict(pec=(-15, 0, 0), cadg=(-9, 0, 0), cab=(-32, 0, 0), cad=(0, -.05, -.07), tw=8, escudo=esc(-.62, .72, .26, -4, -56, 4), mI=MLADO, mD=mano((.52, .78, .10), 'raiz', (.1, -.2, 1), (-1, 0, 0), 'puno', codo=(1, -.2, -.8)), pD=pie(.225, -.19, 40), pI=pie(-.20, .14, 0, -12)), 's', .40), (.62, dict(c='esfuerzo', boca=8))],
              [(h, dict(raiz=(0, 0, .13), pec=(24, 0, 0), cadg=(19, 0, 0), cab=(40, 0, 0), cad=(0, -.10, .07), c='furia', boca=0, llama=0), 'A', .20), (h - .02, dict(pI=pie(-.19, .30, 0, arco=.08)), 's', .16), (h + .09, dict(cab=(30, 0, 0), pec=(18, 0, 0)), 'd'), (h + .20, dict(cab=(36, 0, 0)))],
              [(1.36, dict(pec=(4, 0, 0), cadg=(3, 0, 0), cab=(0, 0, 0), cad=(0, -.05, 0), c='mareo'), 's', .34), (1.52, dict(cab=(-4, 0, 14))), (1.70, dict(cab=(4, 0, -14))), (1.88, dict(cab=(0, 0, 8), c='dolor')), (1.86, dict(mD=mano((.120, 1.40, .52), 'Cabeza', (-.7, .5, -.2), (0, -.4, -1), 'suave', codo=(1, .2, .1))), 's', .30), (2.05, dict(cab=(6, 0, 5))), (2.2, dict(cab=(4, 0, -3))), (2.32, dict(c='verguenza', comis=(.7, .3))), (2.85, dict(cab=(2, -4, 0), c='serio', comis=(0, 0), raiz=(0, 0, .10), tw=40, escudo=ESC, mI=MANGO, mD=PUNO), 's', .36)], ESCONDE(h - .16), ASOMA(1.45), [(1.75, dict(bocab=(12, 0, -10), boD=(20, 120), boI=(20, 120))), (2.5, dict(bocab=(0, 0, 0), boD=(0, 0), boI=(0, 0)))])
    R = une_k([(0, dict(c='bravo', **rec(0, -.42))), (.44, rec(0, 0), 's', .32), (.55, dict(c='duda', cab=(-10, 0, 0))), (h, dict(c='mareo')), (h + .24, dict(rec(.02, -.36), cadg=(-8, 0, 0), cad=(0, -.05, -.05), **SUELTO), 'd', .24)], *[[(h + .45 + .30*i, dict(cadg=(3*(-1)**i, 0, 9*(-1)**i), cab=(8, 0, 16*(-1)**i), cad=(.04*(-1)**i, -.06, -.02)))] for i in range(3)], [(h + .95, dict(rec(-.06, -.44, -20)), 's', .3), (2.25, dict(rec(0, -.40), c='bravo', cab=(0, 0, 0), cadg=(5, 0, 0), cad=(0, -.035, 0), **RG), 's', .4)])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (-34, 0, 0), (-14, 0, 0), cad=(0, -.05, -.05), tp=.09)]], fx=lambda t, C: une(marca(2, t, .12, h, (0, D - .1), .62), impacto(1, t, h, (.04, 1.14, D - .24), 1.0, 2), palabra_('FxPoc', t, h + .02, (.0, 1.72, D), 1.1), aturdido(t, h + .12, h + 1.3)))

@atq('Embestida', 4.9, (.42, .78, 2.02))
def _(IM):
    e1, e2, h = IM; D = 4.3; a = 1.42; Zc = 3.42
    ras = lambda t: [(t - .16, dict(pD=pata((.215, .20, .10), (.05, -.2, 1), (0, -1, .1))), 's', .18), (t, dict(pD=pie(.215, -.02, 14, 12)), 'a', .13), (t + .14, dict(pD=pie(.220, -.33, 26, 30)), 'l', .14)]
    K = une_k([(0, dict(c='enojo'))], avisa(.14), [(.30, dict(CARGA, cad=(0, -.10, -.04)), 's', .30), (.32, dict(c='furia'))], ras(e1), ras(e2), vapor_(e1 - .05, .3), vapor_(e2 - .02, .3), MANDA(1.0), [(1.12, dict(cab=(40, 0, 0), cad=(0, -.17, -.12), pD=pie(.215, -.30, 24, 26)), 's', .24), (1.16, dict(sopla=1.2)), (a, dict(cad=(0, -.13, .03), raiz=(0, 0, .02)))],
              pasos(a, 2.04, .05, Zc, 5, x=.17, arco=.16), trote(a, 2.02, 5), [(a + .01, dict(raiz=(0, 0, .02)), 'l'), (a + .16, dict(raiz=(0, 0, .52)), 'a', None), (h, dict(raiz=(0, 0, Zc)), 'l', None), (a + .1, dict(viento=1.2, sopla=1)), (h, dict(viento=1.0)), (h - .10, dict(cab=(44, 0, 0))), (h + .06, dict(cab=(8, 0, 0), pec=(2, 0, 0), boca=22), 'd')],
              [(h + .55, dict(raiz=(0, 0, 4.55), viento=0), 'd', None), (h + .12, dict(pI=pie(-.21, 3.98, 4, -18, arco=.08)), 's', .14), (h + .16, dict(pD=pie(.22, 3.72, 44, -10, arco=.06)), 's', .14), (h + .55, dict(pI=pie(-.21, 4.86, 4, -18), pD=pie(.22, 4.42, 44, 0)), 'd', .39), (h + .30, dict(cadg=(-13, 0, 0), cad=(0, -.13, -.10), pec=(-4, 0, 0), mD=mano((.62, 1.02, .02), 'raiz', (.7, .5, .3), (0, -1, 0), 'abierta', codo=(1, 0, -.4))), 's', .22), (h + .32, dict(boca=0, c='sorpresa', cab=(0, 0, 0)))],
              [(2.98, dict(bis(0, 4.52), cadg=(4, 0, 0), cad=(0, -.052, 0), pec=(5, 0, 0), tw=40, escudo=ESC, mI=MANGO, mD=PUNO), 's', .32), (3.0, dict(visor=0, faro=0, cola=0, sopla=0), 's', .2), (3.30, dict(c='normal', cab=(-4, 6, 0))), (3.62, dict(c='cuidado', cab=(10, 0, 0), mira=(0, -6))), (4.0, dict(c='verguenza', comis=(.6, .2), mD=mano((.235, 1.32, .30), 'Cabeza', (-.8, .4, -.3), (-.2, -.3, -1), 'suave', codo=(1, .2, -.2)), cab=(4, -10, 8)), 's', .34), (4.85, dict(cab=(2, -4, 0), c='serio', comis=(0, 0), mira=(0, 0), mD=PUNO), 's', .3)], [(h + .02, dict(bo=(.10, -14, 0, 0), boD=(150, 0), boI=(150, 0)), 'd', .08), (h + .40, dict(bo=(0, 0, 0, 0))), (3.2, dict(boD=(0, 0), boI=(0, 0), bocab=(0, 0, 0)))], SALTITO(3.3, 3))
    R = une_k([(0, dict(c='bravo')), (.35, dict(c='duda', cab=(-6, 0, 0))), (.9, dict(c='susto', cab=(0, 0, 0))), (1.5, dict(rec(0, -.10), mD=mano((.24, .98, .40), 'raiz', (.1, 1, .2), (0, 0, 1), 'abierta'), mI=mano((-.24, .98, .40), 'raiz', (-.1, 1, .2), (0, 0, 1), 'abierta')), 's', .2)], vuela(h, -.10, 2.6, .85, .72, gx=-90, gy=0, gz=30, resbala=.5, rebote=.2), [(3.6, dict(c='mareo'))])
    return dict(D=D, K=K, R=[R], hit=[[]], fx=lambda t, C: une(linea(t, .16, h - .1, (0, .7), (0, 5.4), .95), palabra_('FxClac', t, .15, (.35, 1.55, .55), 1.1, .3), impacto(2, t, h, (0, .95, D - .06), 1.7, 1), onda(1, t, h, 0, D, 1.4), palabra_('FxBum', t, h + .02, (.1, 1.9, D - .1), 1.05, .7), aturdido(t, 3.0, 4.85, p=(0, 1.12, .28), r=.20)))

@atq('Cornada_al_cielo', 4.3, (.98, 2.30))
def _(IM):
    h, c2 = IM; D = 1.30; BAN = esc(.0, .80, 1.00, -84, 0, 0); zt = D - 1.20          # zt: dónde cae, encima del escudo
    K = une_k([(0, dict(c='serio')), (.16, dict(c='concentra')), (.10, dict(cola=1), 's', .3)], [(.66, dict(cad=(0, -.21, -.02), cadg=(24, 0, 0), pec=(22, 0, 0), cab=(58, 0, 0), tw=6, escudo=esc(-.72, .74, .22, -4, -66, 6), mI=MLADO, mD=mano((.56, .55, .10), 'raiz', (.1, -.3, 1), (-1, 0, 0), 'puno', codo=(1, 0, -.8)), pD=pie(.24, -.18, 36), pI=pie(-.24, .20, -4)), 's', .44)], vapor_(.42),
              [(h - .02, dict(raiz=(0, 0, .16), pI=pie(-.22, .36, -4, arco=.06)), 's', .16), (h - .08, dict(cab=(44, 0, 0), cad=(0, -.20, .06))), (h + .12, dict(cad=(0, .035, .04), cadg=(-10, 0, 0), pec=(-17, 0, 0), cab=(-34, 0, 0), c='furia', llama=0, boca=22, mD=mano((.60, .98, .14), 'raiz', (.5, .8, .3), (-1, 0, 0), 'puno', codo=(1, 0, -.4)), pD=pie(.24, -.14, 36, 30), pI=pie(-.22, .36, -4, 26)), 'd', .16), (h + .40, dict(boca=0, cad=(0, -.05, 0), pD=pie(.24, -.10, 36), pI=pie(-.22, .36, -4)), 's', .2)],
              [(1.52, dict(c='alerta', cab=(-26, 0, 0), mira=(0, 16), pec=(-6, 0, 0), cadg=(0, 0, 0))), (1.92, dict(escudo=BAN, mI=mano((-.24, .36, -.050), 'Escudo', (.2, -1, .1), (0, 0, 1), 'abierta', codo=(-1, -.6, -.3)), mD=mano((.24, .36, -.050), 'Escudo', (-.2, -1, .1), (0, 0, 1), 'abierta', codo=(1, -.6, -.3)), tw=4, cad=(0, -.07, -.03), cadg=(6, 0, 0), pec=(2, 0, 0)), 's', .34), (1.95, dict(c='cuidado', lengua=0))],
              [(c2, dict(c='sorpresa', boca=9)), (c2 + .07, dict(escudo=esc(0, .69, 1.00, -84, 0, 0), cad=(0, -.14, -.02), cab=(4, 0, 0)), 'd', .06), (c2 + .30, dict(escudo=BAN, cad=(0, -.07, -.03), boca=0), 's', .2), (2.86, dict(c='cuidado', cab=(18, 0, 0), mira=(0, -10))), (3.05, dict(escudo=esc(0, .90, .98, -36, 0, 0)), 's', .26), (3.35, dict(c='verguenza', comis=(.5, .1), cab=(16, 0, 8)))],
              [(4.2, dict(bis(0, .12), **GDIA, c='serio', comis=(0, 0), cola=0, mira=(0, 0)), 's', .5)], [(h + .1, dict(bo=(.12, -16, 0, 0), boD=(150, 0), boI=(150, 0)), 'd', .1), (h + .4, dict(bo=(0, 0, 0, 0), bocab=(-28, 0, 0))), (c2 - .1, dict(bocab=(0, 0, 0), boD=(20, 110), boI=(20, 110))), (c2 + .5, dict(bofel=1, boD=(130, 0), boI=(130, 0))), (3.6, dict(bofel=0, boD=(0, 0), boI=(0, 0)))])
    R = une_k([(0, dict(c='bravo', **rec(0, -.42))), (.50, rec(0, 0), 's', .32), (.6, dict(c='duda', cab=(16, 0, 0))), (h - .02, dict(raiz=(0, 0, 0), c='ay', cab=(0, 0, 0)), 's'), (h + .02, dict(AIRE), 's', .10), (h + .26, dict(raiz=(0, 1.35, .10), gir=(-60, 0, 10)), 'd'), (h + .60, dict(raiz=(0, 1.62, .20), gir=(-150, 40, 20), flojo=.6), 's'), (h + .95, dict(raiz=(0, 1.52, .30), gir=(-230, 60, 10))), (c2 - .02, dict(raiz=(0, .44, zt), gir=(-272, 0, 0), flojo=1, c='mareo'), 'a'), (c2 + .08, dict(raiz=(0, .33, zt)), 'd'), (c2 + .30, dict(raiz=(0, .44, zt), **BOCARRIBA), 's', .25), (2.92, dict(raiz=(0, .44, zt), gir=(-272, 0, 0))), (3.18, dict(raiz=(0, .26, zt - .42), gir=(-306, 0, 0)), 'a'), (3.38, dict(raiz=(0, -.40, zt - .86), gir=(-272, 0, 0), c='ko'), 'l'), (3.39, dict(cae=1, bota=0), 'l', .04), (3.50, dict(bota=.07, raiz=(0, -.42, zt - .98)), 'd', .1), (3.62, dict(bota=0, raiz=(0, -.42, zt - 1.05)), 'a', .1)])
    return dict(D=D, K=K, R=[R], hit=[[]], fx=lambda t, C: une(marca(3, t, .12, h, (0, D), .75), impacto(3, t, h, (0, .55, D - .15), 1.2, 3), tajo(1, t, h, (0, .75, .70), (0, 0, -90), .85, .20, -70), palabra_('FxPum', t, h + .03, (.45, 1.75, .9), 1.0), elevado(t, h + .12, c2 - .05, C), impacto(4, t, c2, (0, .92, 1.1), .9, 2), palabra_('FxTonk', t, c2 + .02, (.35, 1.75, 1.0), .85)))

@atq('Topadora', 3.6, (1.02, 1.32, 1.62, 1.92))
def _(IM):
    h = IM[0]; D = 1.95; z0 = .92; f1 = 2.12; L_ = 3.0; EMPUJA = dict(tw=30, escudo=esc(.03, .80, .860, 4, 0, 0), mI=MANGO, mD=DOS, cadg=(13, 0, 0), pec=(5, 0, 0), cab=(15, 0, 0), cad=(0, -.17, -.09))
    K = une_k([(0, dict(c='serio')), (.14, dict(c='concentra'))], [(.40, dict(EMPUJA, cadg=(8, 0, 0), pec=(4, 0, 0), cad=(0, -.12, -.10), cab=(10, 0, 0)), 's', .30)], vapor_(.45), MANDA(.70), [(.78, dict(EMPUJA, cad=(0, -.19, -.11)), 's', .2), (.82, dict(c='esfuerzo', cola=1)), (.80, dict(raiz=(0, 0, 0))), (h, dict(raiz=(0, 0, z0)), 'a', None), (f1, dict(raiz=(0, 0, z0 + L_)), 's', None)], pasos(.80, f1, 0, z0 + L_, 11, x=.19, arco=.09, sale=.02, tal=14), [(h + .15*i, dict(cadg=(13 + 2*(-1)**i, 0, 4*(-1)**i))) for i in range(8)],
              [(h, dict(boca=14)), (f1, dict(boca=26, grun=1))], [(f1 + .10, dict(escudo=esc(.03, .84, .92, -6, 0, 0), cadg=(12, 0, 0)), 'd', .08), (f1 + .5, dict(boca=0, c='orgullo', comis=(.6, .6)))], [(f1 + .62, dict(bis(0, z0 + L_), **GDIA, cola=0), 's', .36)], [(f1 + .9, dict(cab=(-8, 8, 0))), (3.5, dict(cab=(2, -4, 0), c='serio', comis=(0, 0)))], *[[(h + .1 + .24*i, dict(bo=(.05, 6, 0, 0)), 'd'), (h + .22 + .24*i, dict(bo=(0, 0, 0, 0)), 'a')] for i in range(5)], [(f1 + .5, dict(boD=(0, 0), bocab=(0, 0, 0))), (2.6, dict(bofel=1)), (3.5, dict(bofel=0))], SALTITO(2.6, 3))
    A_ = dict(mD=mano((.32, 1.00, .30), 'raiz', (.3, 1, 0), (0, 0, 1), 'abierta'), mI=mano((-.32, .96, .30), 'raiz', (-.3, 1, 0), (0, 0, 1), 'abierta')); zf = f1 - h
    R = une_k([(0, dict(c='bravo')), (.55, dict(c='duda')), (.88, dict(c='susto')), (h - .02, dict(raiz=(0, 0, 0))), (h, dict(c='ay', raiz=(0, 0, -.02)), 'l'), (h + .06, dict(A_), 'd', .06), (h + .12, dict(cadg=(-10, 0, 0), pec=(4, 0, 0), cab=(-10, 0, 0), cad=(0, -.10, 0), tw=0), 'd'), (f1, dict(raiz=(0, 0, -L_)), 's', None), (h - .01, dict(pD=pie(.15, .10, 10, -14), pI=pie(-.15, .24, -10, -14)), 's', .10), (f1, dict(pD=pie(.15, .26 - L_, 10, -24), pI=pie(-.15, .34 - L_, -10, -24)), 's', zf)], vuela(f1 + .02, -L_, 1.0, .16, .36, resbala=.35, rebote=.08), [(3.2, dict(c='mareo'))])
    return dict(D=D, K=K, R=[R], hit=[[toque(q, (-16, 0, 6*(-1)**i), (-8, 0, 0), cad=(0, .02, -.02), tp=.05) for i, q in enumerate(IM)]], fx=lambda t, C: une(linea(t, .10, h, (0, .9), (0, 5.2), .95, 'FxFranjaB'), *[impacto(i, t, q, (.10*(-1)**i, .95 + .10*(i % 2), 1.0), .7 + .15*i, 0, en='raiz') for i, q in enumerate(IM)], empujado(t, h + .1, f1, C), palabra_('FxTonk', t, h + .02, (.2, 1.9, 2.2), .8, .4), palabra_('FxPum', t, f1 + .03, (.2, 1.75, z0 + L_ + 1.0), 1.1)))

TRES = tuple((1.22*math.sin(math.radians(a)), 1.22*math.cos(math.radians(a)), a + 180) for a in (0, 118, -122))
@atq('Barrido', 3.5, (1.12, 1.292, 1.466), hay=TRES)
def _(IM):
    a, b = .95, 1.52; LARGO = esc(-.84, .78, .14, -2, 2, 0); GD = lambda y: ry(math.radians(y))
    def pies(y, l): p = L.GUARDIA['p' + l]; v = GD(y) @ V(p['v'][0]*1.1, 0, p['v'][2]*.9); return pie(v[0], v[2], y + p['g'][0]*.5, 0, arco=.07)
    K = une_k([(0, dict(c='serio')), (.14, dict(c='alerta', mira=(-16, 0))), (.32, dict(mira=(16, 0))), (.50, dict(c='enojo', mira=(0, 0)))], [(.72, dict(gir=(0, -40, 0), tw=6, escudo=esc(-.80, .76, -.04, -2, -34, 4), mI=MLADO, mD=mano((.52, .82, .30), 'raiz', (.2, .1, 1), (0, -1, 0), 'abierta', codo=(1, -.2, -.5)), cad=(0, -.13, 0), cadg=(8, 0, 0), pec=(6, 0, 0)), 's', .42), (.74, dict(c='esfuerzo'))], vapor_(.56),
              [(a, dict(gir=(0, -44, 0), escudo=esc(-.82, .76, -.02, -2, -30, 4))), (a + .08, dict(escudo=LARGO), 's', .10), (b, dict(gir=(0, 334, 0)), 'l', None), (b + .26, dict(gir=(0, 364, 0)), 'd'), (2.3, dict(gir=(0, 360, 0))), (a + .1, dict(cadg=(4, 0, 10), boca=24, viento=.5)), (b, dict(cadg=(4, 0, 8), viento=.3, boca=18)), (b + .3, dict(cadg=(4, 0, 0), viento=0, boca=0))],
              *[[(a + .02 + .108*i, {'p' + 'DI'[i % 2]: pies((40, 110, 175, 245, 310, 360)[i], 'DI'[i % 2])}, 's', .13)] for i in range(6)], [(1.86, {k: v for k, v in bis(0, 0, 360).items() if k in ('pD', 'pI')}, 's', .2)], [(1.72, dict(c='mareo')), (2.0, dict(cab=(4, 0, 12))), (2.2, dict(cab=(4, 0, -10))), (2.42, dict(c='sorpresa', cab=(0, 0, 0))), (2.05, dict(GDIA, cab=(4, 0, 12)), 's', .36), (2.75, dict(c='orgullo', comis=(.6, .6), cab=(-6, 0, 0))), (3.4, dict(c='serio', comis=(0, 0), cab=(2, -4, 0)))],
              [(a, dict(boD=(70, 70), boI=(70, 70), boore=-1)), (1.7, dict(bocab=(0, 0, 16))), (1.95, dict(bocab=(0, 0, -16))), (2.2, dict(bocab=(0, 0, 10))), (2.45, dict(bocab=(0, 0, 0), boore=0, boD=(0, 0), boI=(0, 0)))])
    def riv(h, i): return une_k([(0, dict(c='bravo', **rec(0, -.35 - .1*i))), (.55 + .1*i, rec(0, 0), 's', .36), (.80, dict(c='duda')), (a, dict(c='susto'))], vuela(h, 0, 1.25, .42, .46, x=0, x1=-1.45, gx=-90, gy=-50, gz=20, resbala=.4), [(2.9, dict(c='mareo'))])
    return dict(D=1.22, K=K, R=[riv(h, i) for i, h in enumerate(IM)], hay=TRES, hit=[[], [], []], fx=lambda t, C: une(marca(0, t, .14, IM[0] - .05, (0, 0), 1.9), *[impacto(i, t, h, (1.1*math.sin(math.radians(g)), .85, 1.1*math.cos(math.radians(g))), 1.1, (0, 2, 0)[i]) for i, (h, g) in enumerate(zip(IM, (0, 118, -122)))], tajo(0, t, a + .10, (0, .80, 0), (0, 40, 0), 1.45, .24, 150), tajo(2, t, a + .30, (0, .80, 0), (0, 190, 0), 1.45, .26, 170), palabra_('FxTonk', t, IM[0] + .02, (.5, 1.85, 1.0), .75, .4), palabra_('FxZas', t, IM[2] + .02, (-.2, 2.05, .5), 1.0, .5)))

DOSR = ((0, 1.72, 180), (1.78, .28, 261))
@atq('Pisoton', 3.3, (1.20,), hay=DOSR)
def _(IM):
    h, = IM
    K = une_k([(0, dict(c='serio')), (.16, dict(c='concentra')), (.12, dict(cola=1), 's', .3)], [(.44, dict(cad=(-.02, -.14, 0), tw=20, escudo=esc(-.66, .72, .30, -2, -46, 6), mI=MLADO), 's', .3)], [(.92, dict(pD=pata((.25, .74, .34), (.05, .25, 1), (0, -1, .25)), cad=(-.10, .02, -.05), cadg=(-13, 0, -7), pec=(-9, 0, 0), cab=(-12, 0, 6), mD=mano((.62, 1.18, .10), 'raiz', (.4, 1, .2), (-1, 0, 0), 'puno', codo=(1, 0, -.4))), 's', .42), (.94, dict(c='esfuerzo', boca=10)), (1.02, dict(cad=(-.11, .035, -.05))), (1.08, dict(cad=(-.10, .03, -.04)))],
              [(h, dict(pD=pie(.27, .20, 20), cad=(.03, -.20, .03), cadg=(20, 0, 5), pec=(16, 0, 0), cab=(18, 0, 0), mD=mano((.52, .52, .24), 'raiz', (.1, -1, .3), (-1, 0, 0), 'puno', codo=(1, .1, -.6)), c='furia', boca=26), 'A', .13), (h + .10, dict(cad=(.03, -.23, .03)), 'd'), (h + .45, dict(cad=(.02, -.12, .02), cadg=(10, 0, 0), pec=(8, 0, 0), cab=(6, 0, 0), boca=0)), (h + .5, dict(c='enojo'))], [(2.1, dict(GDIA, c='serio', cola=0), 's', .4), (2.1, dict(pD=L.GUARDIA['pD']), 's', .3)],
              [(2.25, dict(c='cuidado', cab=(24, 10, 0), mira=(4, -10))), (2.75, dict(c='verguenza', comis=(.5, .2), cab=(20, -6, 0))), (3.25, dict(c='serio', comis=(0, 0), cab=(2, -4, 0), mira=(0, 0)))], [(h - .02, dict(bo=(0, 0, 0, 0))), (h + .16, dict(bo=(.42, 0, 60, 0), boD=(150, 0), boI=(150, 0), boore=-1), 'd'), (h + .40, dict(bo=(-.04, 0, 0, 0)), 'a'), (h + .55, dict(bo=(0, 0, 0, 0), boD=(30, 40), boI=(30, 40), boore=0)), (2.4, dict(bocab=(20, 20, 0))), (3.0, dict(bocab=(0, 0, 0), boD=(0, 0), boI=(0, 0)))])
    A_ = lambda q: une_k([(0, dict(c='bravo')), (.70, dict(c='duda', cab=(-8, 0, 0))), (1.0, dict(c='susto', cab=(0, 0, 0)))], vuela(q, 0, .42, .34, .40, resbala=.10, rebote=.10, gz=12), [(2.6, dict(c='mareo'))])
    return dict(D=1.72, K=K, R=[A_(h + .03), A_(h + .07)], hay=DOSR, hit=[[], []], fx=lambda t, C: une(marca(0, t, .12, h, (.15, .20), 2.25), crater(t, h, (.27, .28), 1.05, 3.2), rocas(t, h, (.27, .28), .75, (0, 12), .75, .8, 1.35), onda(0, t, h, .27, .28, 2.2, .45), onda(2, t, h + .07, .27, .28, 1.4, .35), palabra_('FxBum', t, h + .02, (.0, 2.05, .9), 1.05, .7)))

@atq('Rompesuelo', 4.4, (1.16, 1.42))
def _(IM):
    h, g = IM; D = 3.6; ALTO = esc(0, 1.34, .72, -12, 0, 0); CLAVA = esc(0, .580, .97, 9, 0, 0)
    K = une_k([(0, dict(c='serio')), (.14, dict(c='concentra'))], [(.36, dict(tw=30, escudo=esc(.02, .76, .82, 0, 0, 0), mD=DOS, cad=(0, -.13, -.05), pec=(5, 0, 0)), 's', .26), (.82, dict(tw=16, escudo=ALTO, cad=(0, .01, -.05), cadg=(-5, 0, 0), pec=(-5, 0, 0), cab=(-6, 0, 0), pD=pie(.23, -.19, 40, 22)), 's', .38), (.84, dict(c='esfuerzo', boca=12)), (1.0, dict(cad=(0, .03, -.06)))],
              [(h, dict(tw=16, escudo=CLAVA, cad=(0, -.24, -.04), cadg=(17, 0, 0), pec=(15, 0, 0), cab=(4, 0, 0), c='furia', boca=26, pI=pie(-.21, .30, 2, arco=.08), pD=pie(.23, -.19, 40)), 'A', .15), (h + .5, dict(boca=0)), (h + .55, dict(c='orgullo', comis=(.6, .6))), (1.95, dict(cad=(0, -.10, 0), cadg=(10, 0, 0), pec=(8, 0, 0), cab=(-4, 0, 0)), 's', .3)],
              [(2.12, dict(mD=DOS, tw=6), 's', .24), (2.15, dict(c='sorpresa', comis=(0, 0), cab=(16, 0, 0))), (2.32, dict(cad=(0, -.17, -.02), cadg=(4, 0, 0), c='esfuerzo'), 'd'), (2.55, dict(cad=(0, -.12, .06), cadg=(13, 0, 0), c='alerta')), (2.76, dict(cad=(0, -.20, -.04), cadg=(2, 0, 0), c='esfuerzo', boca=8), 'd'), (3.0, dict(cad=(0, -.21, -.04), cab=(0, 0, 8))), (3.14, dict(cab=(0, 0, -8))), (3.24, dict(escudo=esc(-.14, 1.02, .76, -30, 0, 0), raiz=(0, 0, -.26), cad=(0, -.16, -.10), cadg=(-18, 0, 0), c='susto', boca=16, pD=pie(.26, -.52, 40, arco=.05), pI=pie(-.24, -.06, 2, -20)), 'd', .10), (3.62, dict(raiz=(0, 0, -.10), boca=0)), (3.86, dict(bis(0, -.10), **GDIA, c='verguenza', comis=(.6, .2)), 's', .34), (4.35, dict(c='serio', comis=(0, 0)))],
              [(h, dict(bo=(.10, 0, 0, 0)), 'd', .08), (h + .3, dict(bo=(0, 0, 0, 0))), (2.4, dict(boD=(20, 90), bocab=(20, 0, 0))), (3.2, dict(boD=(150, 0), boI=(150, 0), bocab=(0, 0, 0))), (3.8, dict(boD=(0, 0), boI=(0, 0)))])
    st = lambda t, x, z, l: [(t, {'p' + l: pie(x, z, 18 if l == 'D' else -4, arco=.03), 'cad': (0, -.10, .04), 'cadg': (15, 0, 6 if l == 'D' else -6)}, 's', .55), (t + .10, dict(cad=(0, -.06, .02), cadg=(9, 0, 0)))]
    R = une_k([(0, dict(c='bravo')), (.95, dict(c='duda')), (h + .10, dict(c='susto')), (g, dict(c='ay', raiz=(0, 0, 0)), 's'), (g + .02, dict(AIRE), 's', .08), (g + .16, dict(raiz=(0, .36, -.10), gir=(-14, 0, 10)), 'd'), (g + .36, dict(raiz=(0, 0, -.16), gir=(0, 0, 0), cad=(0, -.14, 0)), 'a'), (g + .37, dict(pD=pie(.14, -.26, 30), pI=pie(-.12, -.02, -4), **RG), 'a', .16), (g + .62, dict(cad=(0, -.05, 0), c='duda', cab=(20, 0, 0)))], st(2.55, .12, .10, 'D'), [(2.8, dict(raiz=(0, 0, .02), c='bravo', cab=(0, 0, 0)))], st(3.25, -.12, .34, 'I'), [(3.5, dict(raiz=(0, 0, .18)))], st(3.95, .12, .46, 'D'), [(4.2, dict(raiz=(0, 0, .34)))])
    return dict(D=D, K=K, R=[R], hit=[[]], fx=lambda t, C: une(linea(t, .12, h, (0, .9), (0, 5.4), .8, 'FxFranjaB'), grieta(t, h, (0, .92), (0, 5.2), 8, 4.45), rocas(t, h, (0, 1.0), .55, (0, 6), .6, .7, 1.2), rocas(t, g - .04, (0, D), .45, (6, 12), .7, .7, 1.2), onda(0, t, h, 0, .95, 1.3), impacto(2, t, g, (0, .25, D), 1.0, 0), tajo(0, t, h - .09, (0, .78, .30), (0, 0, -90), .95, .20, 110), palabra_('FxCrac', t, h + .02, (.2, 1.75, 1.3), 1.15, .7), frenado(t, g + .35, 4.35), sudor(t, 2.3, 3.2)))

@atq('Planchazo', 5.4, (1.50,))
def _(IM):
    h, = IM; D = 2.45; a = .98; Y0 = -.165; BAJO = esc(0, .74, .385, 0, 0, 0); zb = D - .30
    nada = lambda t, k: [(t, dict(pD=pata((.24, .22 + .10*k, -.10 - .18*k), (.1, -.9, -.2), (0, -.2, -1), rod=(.3, 0, 1)), pI=pata((-.24, .32 - .10*k, -.10 - .18*(1 - k)), (-.1, -.9, -.2), (0, -.2, -1), rod=(-.3, 0, 1)), mD=mano((.66, 1.00 + .12*k, .02 + .14*k), 'raiz', (.8, .5, .2), (0, .2, 1), 'abierta', codo=(1, .2, -.4))), 's', .16)]
    K = une_k([(0, dict(c='serio')), (.14, dict(c='astuto', comis=(.7, .3)))], avisa(.30), [(.62, dict(escudo=esc(0, .93, .60, 0, 0, 0), tw=8, cad=(0, -.23, -.02), cadg=(10, 0, 0), pec=(4, 0, 0), cab=(-62, 0, 0), mD=mano((.50, .60, -.22), 'raiz', (.1, -.6, -.6), (-1, 0, 0), 'abierta', codo=(1, .2, -.8))), 's', .30), (.66, dict(c='concentra', comis=(0, 0))), (.40, dict(cab=(-44, 0, 0))), (a - .06, dict(cad=(0, -.27, 0)))], vapor_(.6),
              [(a, dict(raiz=(0, 0, .04)), 'l'), (a + .10, dict(cad=(0, .03, 0), pec=(-8, 0, 0), escudo=BAJO, boca=20, c='furia'), 'd'), (a + .10, dict(pD=pie(.215, -.165, 30, 40), pI=pie(-.205, .10, 0, 40)), 's', .12), (a + .22, dict(raiz=(0, 1.15, zb*.50), gir=(38, 0, 0)), 'd', None), (a + .30, dict(raiz=(0, 1.22, zb*.72), gir=(66, 0, 0), cab=(-70, 0, 0), pD=pata((.26, .20, -.22), (.1, -.9, -.2), (0, -.2, -1), rod=(.3, 0, 1)), pI=pata((-.26, .20, -.22), (-.1, -.9, -.2), (0, -.2, -1), rod=(-.3, 0, 1)), mD=mano((.70, 1.10, .10), 'raiz', (.9, .5, .2), (0, 0, 1), 'abierta', codo=(1, .2, -.3)), cadg=(0, 0, 0)), 's', .22), (h, dict(raiz=(0, Y0, zb), gir=(90, 0, 0), cab=(-86, 0, 0), cad=(0, 0, 0), pec=(-6, 0, 0)), 'a'), (h + .07, dict(raiz=(0, Y0 + .10, zb + .04), boca=0, c='equis'), 'd'), (h + .18, dict(raiz=(0, Y0, zb + .06)), 'a'), (h + .10, dict(cab=(-70, 0, 0))), (h + .3, dict(cab=(-84, 0, 0)))],
              [(2.05, dict(c='sorpresa', visor=0, faro=0, cola=0)), (2.25, dict(c='feliz', comis=(1, 1), cab=(-86, 14, 0))), (2.6, dict(c='alerta', comis=(0, 0), cab=(-84, 0, 0)))], *[nada(2.72 + .15*i, i % 2) for i in range(8)], [(2.85, dict(c='esfuerzo', boca=8)), (3.4, dict(c='susto', boca=14)), (3.75, dict(c='esfuerzo', boca=6))], [(2.72 + .15*i, dict(gir=(90, 0, 5*(-1)**i))) for i in range(8)],
              [(3.98, dict(mD=mano((.44, 1.16, .46), 'raiz', (.1, 1, 0), (0, 0, 1), 'abierta', codo=(1, .2, -.4)), gir=(86, 0, 0)), 's', .2), (4.12, dict(pD=pie(.25, zb - .75, 30), pI=pie(-.25, zb - .55, -4)), 's', .3), (4.42, dict(gir=(24, 0, 0), raiz=(0, -.06, zb - .75), cad=(0, -.12, 0), cab=(-40, 0, 0), boca=0)), (4.66, dict(bis(0, zb - 1.15), **GDIA, c='verguenza', comis=(.6, .3)), 's', .3), (5.3, dict(c='serio', comis=(0, 0)))],
              [(a, dict(bo=(0, 0, 0, 0))), (a + .3, dict(boD=(150, 0), boI=(150, 0))), (h + .06, dict(bo=(-.12, 0, 0, 0), boore=-1), 'a'), (h + .5, dict(bo=(0, 0, 0, 0), boore=0, bocab=(-50, 0, 0))), (2.7, dict(boD=(20, 60), boI=(20, 60), bocab=(-60, 0, 0)))], *[[(2.8 + .24*i, dict(bo=(.05, 0, 0, 0)), 'd'), (2.92 + .24*i, dict(bo=(0, 0, 0, 0)), 'a')] for i in range(5)], [(4.5, dict(bocab=(0, 0, 0), boD=(0, 0), boI=(0, 0)))])
    R = une_k([(0, dict(c='bravo')), (.50, dict(c='duda')), (a + .06, dict(c='susto', cab=(-26, 0, 0), mD=mano((.20, 1.22, .20), 'raiz', (.2, 1, 0), (0, 0, 1), 'abierta'), mI=mano((-.20, 1.22, .20), 'raiz', (-.2, 1, 0), (0, 0, 1), 'abierta')), 's', .2), (h - .02, dict(aplasta=1.0, cad=(0, -.16, 0)), 'l'), (h + .02, dict(aplasta=.13, c='ko'), 'l'), (h + .03, dict(cab=(0, 0, 0), pec=(0, 0, 0))), (h + .03, dict(vis=0), 'p', .01), (4.34, dict(vis=1), 'p', .01), (4.46, dict(aplasta=.13)), (4.58, dict(aplasta=1.22, cad=(0, -.05, 0), c='mareo'), 'd'), (4.70, dict(aplasta=.86)), (4.84, dict(aplasta=1.06)), (4.98, dict(aplasta=1.0))], [(4.6, dict(**SUELTO), 's', .2), (4.9, dict(cadg=(4, 0, 8))), (5.2, dict(cadg=(4, 0, -8)))])
    return dict(D=D, K=K, R=[R], hit=[[]], fx=lambda t, C: une(marca(0, t, .34, h, (0, D - .1), 1.55), crater(t, h, (0, D - .15), 1.5, 5.3), rocas(t, h, (0, D - .15), 1.0, (0, 12), .8, .8, 1.4), onda(0, t, h, 0, D - .15, 2.4, .5), onda(2, t, h + .07, 0, D - .15, 1.8, .45), palabra_('FxBum', t, h + .02, (.1, 1.55, D), 1.2, .8), palabra_('FxClac', t, .31, (.35, 1.65, .55), 1.0, .3), sudor(t, 3.0, 3.9), aturdido(t, h + .3, 2.25, en='Cabeza', p=(0, 1.72, .30), r=.24)))

# ------------------------------------------------------------------------------ armar
def _cintas(est, t):
    """Qué deja estela y cuándo: el borde del escudo (E), los cuernos (C) o el puño (P)."""
    P = dict(E=(('Escudo', (-.42, .45, -.02)), ('Escudo', (-.42, -.35, -.02))), F=(('Escudo', (.42, .45, -.02)), ('Escudo', (.42, -.35, -.02))), C=(('CuernoD', tuple(B.EJE_CU[-1])), ('CuernoD', tuple(B.EJE_CU[2]))), G=(('CuernoI', tuple(B.esp(B.EJE_CU[-1], -1))), ('CuernoI', tuple(B.esp(B.EJE_CU[2], -1))))); o = []
    for a, b, q, k in est:
        f = pulso(t, a, a + .05, b, b + .12)
        if f > .02: o.append(dict(k=k, a=P[q][0], b=P[q][1], dura=.14, f=f))
    return tuple(o)
def clips(solo=None):
    try: import bisonte_ataques2          # noqa: suma los otros a ATQ
    except ImportError: pass
    out = []
    for n, (T, f, hay) in ATQ.items():
        if solo and n not in solo: continue
        d = f(IMP[n]); hay = d.get('hay') or ((0, d['D'], 180),); est = d.get('est', ()); ex = d.get('extra'); X = (lambda t, q, est=est, ex=ex: dict((ex(t, q) if ex else None) or {}, estelas=_cintas(est, t))); pose = actuar(L, d['K'], X, d.get('fx'), d.get('base'), pestañea=d.get('pest', ())); B_ = d.get('baseR') or [None]*len(hay); XR = d.get('extraR') or [None]*len(hay)
        out.append(Clip(n, T, pose, [(actuar(Q, k, XR[i], None, B_[i], golpes=d['hit'][i]), g) for i, (k, g) in enumerate(zip(d['R'], hay))]))
    return out
