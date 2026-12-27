"""Los ataques del Zorrillo Granadero contra el recluta de trapo. Cada uno está en zorrillo_tabla.py con su daño, su estado y cómo se esquiva; aquí se
actúan los dos a la vez, y se ve qué le hace el estado al que lo recibe.

Todos avisan antes: círculo del color del estado, franja, o algo que prende. IMP guarda el segundo exacto en que cae o pega cada cosa.
El zorrillo mira a +z; el recluta lo mira a él. En su propio piso, +z también es «hacia el zorrillo».
"""
import math
import numpy as np
from marcial import *
import zorrillo_cuerpo as L, recluta as Q, zorrillo as Zo
from zorrillo_cuerpo import APUNTA, LISTA, CUELGA, EMP, FORE, BAJO_T, NADA, NADAP, LOMO
from zorrillo_fx import *
from comando_ataques import rec, toque, SUELTO, AIRE, BOCARRIBA, BOCABAJO, vuela, une_k

ATQ, IMP = {}, {}
# dónde cae cada cosa, en medidas del modelo. En el juego el rival no está ensayado: la ráfaga parte por donde está y barre a los lados, y el cinturón
# deja un hueco al medio (zorrillo_tecnicas.py lee de acá los lugares para que el golpe caiga donde se ve)
RAFAGA_X = (0, .42, -.42, 0, -.42, .42) if JUEGO else (1.05, .62, .22, -.30, -.60, -1.05)
_hex = lambda D, r=1.64: tuple((round(r*math.sin(a), 3), round(D - r*math.cos(a), 3)) for a in (math.radians(q) for q in (300, 60, 240, 0, 120, 180)))
CINTURON = _hex(2.8) if JUEGO else ((-.92, 2.25), (.92, 2.18), (-.98, 3.32), (0, 1.78), (.96, 3.30), (0, 3.80))
ATERRIZA = 0.0 if JUEGO else -1.95          # cuánto se corre el salto cohete en el clip: en el juego lo lleva zorrillo_granadero.gd
def atq(nombre, T, golpes=(), hay=((0, 3.0, 180),)):
    def dec(f): ATQ[nombre] = (T, f, hay); IMP[nombre] = tuple(golpes); return f
    return dec

# ------------------------------------------------------------------------------ el zorrillo
def zor(x=0, z=0, yaw=0, y=0, k=1.0, **e):
    """En guardia, parado en (x, z) y mirando hacia yaw."""
    R = ry(math.radians(yaw)); o = dict(raiz=(x, y, z), gir=(0, yaw, 0))
    for l in 'DI': p = L.GUARDIA['p' + l]; v = R @ (V(*p['v'])*k); o['p' + l] = pie(x + v[0], z + v[2], yaw + p['g'][0], p['g'][1], arco=.05)
    return dict(o, **e)
def arm(dx=0, dy=0, dz=0, gx=0, gy=0, gz=0): p = APUNTA['p']; return lugar('raiz', (p[0] + dx, p[1] + dy, p[2] + dz), (1 + gx, gy, gz))
def tiro(t, n=1, f=1.0, gx=0, gy=0, dx=0, dy=0, vuelve=.26):
    """Disparo: patada del arma hacia atrás, el cuerpo la absorbe y el tambor avanza una recámara."""
    a = lambda **k: arm(dx, dy, gx=gx, gy=gy) if not k else arm(dx, dy + .015*f, -.080*f, gx - 13*f, gy)
    return [(t - .01, dict(arma=a())), (t + .045, dict(arma=a(p=1), cad=(0, -.034, -.040*f), pec=(-3*f, 0, 0), cab=(-7*f, -3, 0)), 'd', .05), (t + .05 + vuelve, dict(arma=a(), cad=(0, -.028, 0), pec=(6, 0, 0), cab=(-1, -3, 0)), 's', vuelve), (t + .10, dict(tam=60*(n - 1))), (t + .22, dict(tam=60*n), 's')]
SOLA = lugar('Pecho', (-.075, .455, .285), (24, -66, 4))          # el arma en la zurda, con la diestra libre
ZURDA = mano((-.004, -.030*L.A_, .235*L.A_), 'Arma', (.30, .10, 1), (1, .10, -.2), 'agarra', codo=(-.8, -.8, -.2))
DIENTES = tuple(grande(V(.030, .872, .335)))
def saca(t, i, pieza, dur=.22):
    """La diestra toma la granada i de la bandolera y la deja en la palma."""
    c = Zo_granada(i); q = mano((c[0] + .012, c[1], c[2] + .035), 'Pecho', (-.75, .15, .25), (0, .10, -1), 'agarra', codo=(1, -.5, -.2)); ca = [1]*5; ca[i] = 0
    return [(t - .02, dict(arma=SOLA, mI=ZURDA), 's', dur), (t, dict(mD=q), 's', dur), (t + .01, {pieza: PALMA}, 'p', .01), (t + .01, dict(carga=tuple(ca)), 'p', .01)]
PALMA = lugar('ManoD', (0, -.004, .012), (0, 0, 0))
def Zo_granada(i): return {0: (-.155, .698, .165), 1: (-.040, .672, .232), 2: (.075, .640, .235), 3: (.180, .600, .190), 4: (.235, .570, .100)}[i]
def lanza(t, pieza, alto=1.0, antes=.34):
    """Lanzamiento por encima del hombro: el cuerpo se carga atrás, sale desde el pie y la mano llega última. t = cuando suelta."""
    return [(t - .14, dict(mD=mano((.420, .930, -.170), 'raiz', (.2, 1, -.5), (-.2, .4, 1), 'agarra', codo=(1, .1, -.6)), tw=-34, cadg=(-6, 0, 0), pec=(-6, 0, 0), cad=(0, -.045, -.045), pD=pie(.150, -.150, 60)), 's', antes), (t - .13, dict(cola=(.35, .1, 0))),
            (t, dict(mD=mano((.330, 1.010, .330), 'raiz', (0, .7, .8), (0, -.6, 1), 'abierta', codo=(1, .2, -.1)), tw=52, cadg=(12, 0, 0), pec=(14, 0, 0), cad=(0, -.030, .045), pD=pie(.140, -.110, 40, 26)), 'a', .13), (t, {pieza: NADA}, 'p', .01), (t + .14, dict(mD=mano((.060, .560, .400), 'raiz', (-.4, -.7, .8), (-.4, -.3, -.6), 'suave', codo=(1, -.2, 0)), cad=(0, -.040, .055)), 'd', .13), (t + .20, dict(cola=(0, 0, 0)))]
VUELVE = lambda t, d=.32: [(t, zor(cad=(0, -.028, 0), cadg=(4, 0, 0), pec=(6, 0, 0), tw=46, cab=(-1, -3, 0), arma=APUNTA, mD=EMP, mI=FORE, cola=(0, 0, 0)), 's', d)]
def suelta(l='D'): return lambda C: C[0].espacio('Mano' + l)[1]((0, .02, .03))          # desde dónde sale lo que se lanza con la mano
def grito(t, b=24, dur=.22): return [(t - .05, dict(boca=0)), (t + .02, dict(boca=b), 'd'), (t + dur, dict(boca=0))]
def meche(*K): return [(t, d, *r) for t, d, *r in K]
SALTITO = lambda t, n=2, h=.05: [q for i in range(n) for q in ((t + .24*i, dict(me=(h, 0, 0, 0), mbD=(110, 30), mbI=(110, 30)), 'd', .11), (t + .24*i + .12, dict(me=(0, 0, 0, 0), mbD=(30, 0), mbI=(30, 0)), 'a', .11))]
ESCONDE = lambda t: [(t, dict(me=(-.022, 14, 0, 0), mant=-1, mbD=(150, 40), mbI=(150, 40), mcab=(14, 0, 0)), 's', .14)]
BIEN = lambda t: [(t, dict(me=(0, 0, 0, 0), mant=0, mbD=(0, 0), mbI=(0, 0), mcab=(0, 0, 0)), 's', .2)]

# ------------------------------------------------------------------------------ el recluta con cada estado
TOSE = dict(mD=mano((.035, .985, .235), 'raiz', (-.5, .8, 0), (0, .1, -1), 'puno', codo=(1, -.8, 0)), mI=mano((-.10, .74, .20), 'raiz', (.9, -.2, .2), (0, 0, -1), 'suave', codo=(-1, -.3, 0)))
def tos(t0, t1, x=0, z=0, cada=.42):
    K = [(t0, dict(TOSE, c='mareo'), 's', .2)]
    for i in range(int((t1 - t0)/cada)): t = t0 + .10 + cada*i; K += [(t, dict(pec=(30, 0, 0), cab=(20, 6*(-1)**i, 0), cad=(0, -.07, .02)), 'a', .10), (t + .20, dict(pec=(12, 0, 0), cab=(2, 0, 0), cad=(0, -.04, 0)), 's', .18)]
    return K
def a_ciegas(t0, t1, x=0, z=0):
    """Con los brazos por delante, tanteando, y un golpe al aire para el lado que no es."""
    d = t1 - t0; return [(t0, dict(c='duda', mD=mano((.16, .92, .42), 'raiz', (.1, .3, 1), (0, -1, .2), 'abierta'), mI=mano((-.16, .90, .40), 'raiz', (-.1, .3, 1), (0, -1, .2), 'abierta')), 's', .24), (t0 + d*.22, dict(rec(x - .10, z + .04, 34), cab=(0, 24, 8)), 's', .3), (t0 + d*.40, dict(mD=mano((.30, .96, .34), 'raiz', (.4, .3, 1), (0, -1, .2), 'abierta'))), (t0 + d*.52, dict(tw=-20, mD=mano((.16, .86, -.02), 'raiz', (0, .4, 1), (-1, 0, 0), 'puno'))), (t0 + d*.62, dict(tw=60, mD=mano((.02, .96, .52), 'raiz', (0, 0, 1), (-1, 0, 0), 'puno'), cadg=(16, 0, 0)), 'a', .12), (t0 + d*.70, dict(rec(x - .05, z + .16, 60), cab=(10, 20, 14))  , 's', .2), (t0 + d*.9, dict(tw=34, cadg=(5, 0, 0), mD=mano((.16, .92, .42), 'raiz', (.1, .3, 1), (0, -1, .2), 'abierta')), 's', .24)]

# ============================================================================== 1. granadazo: el básico
@atq('Granadazo', 3.4, (.70, 1.02, 1.90, 2.12))
def _(IM):
    a, ha, b, hb = IM; D = 3.0; T1 = Tiro('FxNar0', a, ha, (.0, .55, 4.15), .03, gira=(0, 0, 900)); T2 = Tiro('FxNar1', b, hb, (0, .82, D - .20), .02, gira=(0, 0, 900))
    K = une_k([(.0, dict(c='serio')), (.20, dict(c='concentra')), (.30, dict(cad=(0, -.05, .01)), 's')], tiro(a, 1), [(a + .35, dict(c='enojo')), (1.25, dict(c='concentra', mira=(0, 0)))], tiro(b, 2, 1.1), [(b + .30, dict(c='astuto', comis=(.7, .3)))],
              [(2.55, dict(arma=lugar('raiz', (.115, .60, .15), (-46, -8, 0)), cab=(8, 0, 0)), 's', .24), (2.62, dict(c='sereno', cach=(1.25, 1.25), boca=5)), (2.86, dict(cach=(.8, .8), boca=9), 'a', .12), (3.05, dict(boca=0, c='astuto', comis=(.7, .3)))], [(3.36, dict(arma=APUNTA, cab=(-1, -3, 0), c='serio', comis=(0, 0)), 's', .26)], meche((.62, dict(mbD=(110, 60))), (.72, dict(mbD=(0, 0)), 'a', .08), *SALTITO(2.2, 2)))
    R = une_k([(0, dict(c='bravo')), (a - .30, dict(c='susto')), (a + .10, dict(rec(-.60, 0, 0), cad=(0, -.10, 0), cadg=(4, 0, 14)), 's', .30), (a + .40, dict(cad=(0, -.035, 0), cadg=(5, 0, 0), c='bravo'), 's', .2), (1.62, dict(rec(0, .05)), 's', .34)], [(hb, dict(c='ay')), (hb + .22, dict(rec(0, -.30), cad=(0, -.09, -.04)), 'd', .20), (hb + .60, dict(cad=(0, -.035, 0), c='duda'), 's', .3), (3.1, dict(c='bravo'))])
    return dict(D=D, K=K, R=[R], hit=[[toque(hb, (-30, 0, 0), (-18, 0, 0), cad=(0, 0, -.07), tp=.09)]], fx=lambda t, C: une(franja(t, .16, a, (0, .55), (0, D + .3), .34), franja(t, 1.36, b, (0, .55), (0, D + .1), .34), T1(t, C), T2(t, C), fogon(0, t, a, C), fogon(1, t, b, C), estalla(2, t, ha, (0, .45, 4.15), .8), estalla(3, t, hb, (0, .82, D - .20), 1.0, piso=False), palabra_('FxPum', t, hb + .01, (-.10, 1.50, D - .1), 1.0)))

# ============================================================================== 2. bomba de tufo: nube que envenena y se queda
@atq('Bomba_de_tufo', 4.8, (1.05, 1.95))
def _(IM):
    a, h = IM; D = 2.8; T1 = Tiro('FxTufo', a, h, (0, .06, D), .95, gira=(520, 0, 200))
    K = une_k([(0, dict(c='serio')), (.22, dict(c='astuto', comis=(.8, .8))), (.55, dict(arma=arm(-.03, .06, -.02, -40), cad=(0, -.055, -.02), cadg=(-4, 0, 0), cab=(-12, -3, 0)), 's', .30), (.62, dict(c='concentra'))], tiro(a, 1, 1.2, gx=-40, dx=-.03, dy=.06), [(a + .40, dict(cab=(-16, -3, 0), c='alerta', mira=(0, 8))), (h, dict(cab=(0, -3, 0), mira=(0, 0), arma=APUNTA), 's', .3)],
              [(h + .25, dict(c='feliz', comis=(1, 1), cola=(.5, 0, 0))), (2.65, dict(c='sereno', nariz=1, cab=(-16, -10, 0), comis=(.8, .8), pec=(-4, 0, 0)), 's', .3), (3.40, dict(nariz=1, cab=(-18, -6, 0))), (3.7, dict(nariz=0, c='orgullo', comis=(.8, .8), cab=(-6, 6, 0))), (4.7, dict(cab=(-1, -3, 0), c='astuto', comis=(.4, .4), cola=(0, 0, 0)))], [(h + .2, dict(flor=1)), (2.9, dict(flor=.45)), (4.7, dict(flor=.7))], meche(*SALTITO(h + .1, 5, .06), (h + .1, dict(mfeliz=1)), (3.6, dict(mfeliz=0))))
    R = une_k([(0, dict(c='bravo')), (a + .1, dict(c='duda', cab=(-20, 0, 0))), (h - .12, dict(cab=(16, 0, 0), c='susto')), (h + .05, dict(cab=(0, 0, 0)))], tos(h + .22, 4.5), [(2.9, rec(.10, -.12, -20), 's', .4), (3.7, rec(-.06, -.24, 14), 's', .4)])
    return dict(D=D, K=K, R=[R], hit=[[]], fx=lambda t, C: une(marca(1, t, .62, h, (0, D), 1.15), T1(t, C), fogon(0, t, a, C), estalla(1, t, h, (0, .20, D), 1.1, 1), veneno(t, h + .35, 4.75)))

# ============================================================================== 3. chispazo: prende la nube
@atq('Chispazo', 4.4, (1.55, 1.80, 2.72))
def _(IM):
    a, h, c = IM; D = 2.6; T1 = Tiro('FxAji', a, h, (0, .60, D - .35), .06, gira=(900, 0, 0), tam=1.2)
    mecha = lambda t, C: {} if not .38 < t < a else {'FxEstrella5': dict(p=C[0].espacio('Arma')[1](C[0].m.arma['boca'] + V(0, .03, .02)), g=(0, GY, t*500), s=.30 + .12*math.sin(t*50))}
    K = une_k([(0, dict(c='astuto', comis=(.8, .2))), (.30, dict(arma=arm(0, .02, 0, -4), cab=(4, -8, 0))), (.46, dict(c='alerta', mira=(4, -12))), (1.0, dict(c='furia', comis=(.9, .9), cad=(0, -.05, 0), mira=(0, 0), cab=(-1, -3, 0))), (1.35, dict(boca=12))], tiro(a, 1, 1.1), [(a + .10, dict(boca=0, c='concentra'))], [(h, dict(c='susto', boca=16)), (h + .10, dict(cad=(0, -.05, -.10), pec=(-14, 0, 0), cab=(-14, 0, 0), viento=1.0, arma=arm(0, .10, -.03, -20)), 'd', .10), (h + .5, dict(viento=0, cad=(0, -.028, 0), pec=(6, 0, 0), cab=(-1, -3, 0), arma=APUNTA, boca=0, c='sorpresa'), 's', .3), (2.9, dict(c='feliz', comis=(1, 1), boca=10)), (4.2, dict(boca=0, c='astuto', comis=(.5, .5)))],
              meche((.34, dict(mbD=(70, 80), mcab=(14, 0, 0))), (.60, dict(mbD=(30, 90))), (1.3, dict(mbD=(70, 80))), *ESCONDE(1.5), *BIEN(2.5), *SALTITO(2.8, 4)))
    R = une_k([(0, dict(TOSE, c='mareo'))], tos(.05, 1.0), [(1.05, dict(c='duda', cab=(-6, 0, 0))), (1.40, dict(c='susto', cab=(0, 0, 0)))], vuela(h + .02, 0, 1.05, .62, c - h - .02, gx=-90, gz=20))
    return dict(D=D, K=K, R=[R], hit=[[]], fx=lambda t, C: une(marca(4, t, .40, h, (0, D), 1.25), mecha(t, C), T1(t, C), fogon(0, t, a, C, .6), estalla(4, t, h, (0, .55, D), 2.2), onda(3, t, h + .06, 0, D, 2.3, .5), quema(t, h, 4.4, 0, D, .75), palabra_('FxBum', t, h + .02, (.05, 1.55, D - .1), 1.25, .8), aturdido(t, c + .5, 4.35, p=(0, 1.12, .28), r=.18)))

# ============================================================================== 4. bomba de cebolla: ciega
@atq('Bomba_de_cebolla', 5.0, (.42, 1.62, 2.16))
def _(IM):
    s0, a, h = IM; D = 2.6; T1 = Tiro('FxCeb', a, h, (0, .62, D - .25), .55, desde=suelta(), gira=(680, 0, 90)); B = mano(DIENTES, 'Cabeza', (-.7, .5, -.2), (-.3, .2, -1), 'agarra', codo=(1, -.7, .1))
    K = une_k([(0, dict(c='serio'))], saca(s0, 0, 'gc'), [(.80, dict(mD=B, cab=(8, 8, 0), c='enojo', boca=12), 's', .26), (.90, dict(boca=3)), (1.10, dict(mD=mano((.24, .80, .34), 'raiz', (-.3, .8, .4), (-.6, .2, -.6), 'agarra', codo=(1, -.5, 0)), cab=(-2, -14, 0), grun=1), 'd', .12)], lanza(a, 'gc'), grito(a, 26, .3), [(a + .02, dict(c='enojo', cab=(4, -3, 0)))],
              [(h + .1, dict(c='llora', comis=(-.6, -.6), cab=(-6, 0, 0), nariz=1)), (2.6, dict(mD=mano(tuple(grande(V(.105, .960, .245))), 'Cabeza', (-.6, .7, 0), (0, 0, -1), 'suave', codo=(1, -.5, .1)), cab=(8, 0, 6)), 's', .28), (3.3, dict(cab=(10, 0, -4))), (3.7, dict(c='astuto', nariz=0, comis=(.6, .6), cab=(-1, -3, 0)))], VUELVE(4.1), [(4.5, dict(c='serio', comis=(0, 0))), (4.55, dict(carga=(0, 1, 1, 1, 1))), (4.95, dict(carga=(1, 1, 1, 1, 1)), 'r')], meche(*ESCONDE(h - .05), *BIEN(3.6)))
    R = une_k([(0, dict(c='bravo')), (1.2, dict(c='duda')), (h - .05, dict(c='susto')), (h + .02, dict(c='ay', mD=mano((.07, 1.10, .24), 'raiz', (-.5, .8, 0), (0, 0, -1), 'abierta'), mI=mano((-.07, 1.10, .24), 'raiz', (.5, .8, 0), (0, 0, -1), 'abierta')), 's', .12), (h + .4, dict(rec(0, -.10), pec=(16, 0, 0), cab=(14, 0, 0)), 's', .25)], a_ciegas(2.75, 4.9, 0, -.10))
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (-20, 0, 0), (-8, 0, 0))]], fx=lambda t, C: une(marca(2, t, 1.05, h, (0, D), 1.05), T1(t, C), estalla(2, t, h, (0, .62, D - .25), 1.0, 2), palabra_('FxPuaj', t, h + .02, (.0, 1.52, D), .0), lagrimas(t, h + .25, 3.5), cegado(t, h + .45, 4.95)))

# ============================================================================== 5. huevo podrido: charco que frena
@atq('Huevo_podrido', 5.2, (.40, 1.30, 1.82))
def _(IM):
    s0, a, h = IM; D = 2.5; T1 = Tiro('FxHuevo', a, h, (0, .05, D - .15), .42, desde=suelta(), gira=(560, 0, 0)); TA = mano(tuple(grande(V(.030, .905, .325))), 'Cabeza', (-.9, .3, 0), (0, .1, -1), 'pinza', codo=(1, -.4, .2))
    K = une_k([(0, dict(c='serio'))], saca(s0, 1, 'gh'), [(.72, dict(mD=mano((.16, .84, .40), 'raiz', (-.2, .9, .3), (-.2, 0, -1), 'agarra', codo=(1, -.6, 0)), cab=(4, 6, 0)), 's', .24), (.78, dict(nariz=1)), (.92, dict(c='asco', cab=(-10, -8, 0), nariz=0, lengua=.6, boca=9), 'd', .10)], lanza(a, 'gh', antes=.24), [(a - .05, dict(c='enojo', lengua=0, boca=0)), (h + .1, dict(c='astuto', comis=(.8, .8), cab=(-1, -3, 0)))], VUELVE(2.2, .3))
    pas = lambda t, z: [(t, zor(0, z), 's', .30)]; K += une_k(pas(2.75, -.22), pas(3.25, -.44), pas(3.75, -.64), [(2.6, dict(c='feliz', comis=(1, 1))), (3.0, dict(mD=mano((.30, .86, .26), 'raiz', (.1, 1, .1), (0, 0, 1), 'abierta', codo=(1, -.6, 0)), arma=SOLA, mI=ZURDA), 's', .3)], *[[(3.15 + .22*i, dict(mD=mano((.30 + .05*(-1)**i, .88, .26), 'raiz', (.35*(-1)**i, 1, .1), (0, 0, 1), 'abierta', codo=(1, -.6, 0))))] for i in range(7)], [(5.1, dict(c='astuto'))])
    st = lambda t, x, z, l: [(t, {'p' + l: pie(x, z, 20 if l == 'D' else -4, arco=.02), 'cad': (0, -.10, .05), 'cadg': (16, 0, 6 if l == 'D' else -6)}, 's', .62), (t + .10, dict(cad=(0, -.06, .02), cadg=(10, 0, 0)))]
    R = une_k([(0, dict(c='bravo')), (h - .2, dict(c='susto', cab=(20, 0, 0))), (h + .3, dict(c='ay', cab=(28, 0, 0))), (2.3, dict(c='bravo', cab=(0, 0, 0), raiz=(0, 0, .05)))], st(2.95, .12, .10, 'D'), [(3.1, dict(raiz=(0, -.01, .12)), 's', .6)], st(3.75, -.10, .36, 'I'), [(3.9, dict(raiz=(0, -.01, .26), c='susto'), 's', .6)], st(4.60, .12, .42, 'D'), [(4.8, dict(raiz=(0, -.02, .38), c='bravo'), 's', .6)], [(2.6, dict(mD=mano((.10, .92, .46), 'raiz', (0, .5, 1), (-1, 0, 0), 'garra'))), (4.4, dict(mD=mano((.12, .98, .50), 'raiz', (0, .6, 1), (-1, 0, 0), 'garra')))])
    return dict(D=D, K=K, R=[R], hit=[[]], fx=lambda t, C: une(marca(3, t, .85, h, (0, D - .15), .85), T1(t, C), estalla(3, t, h, (0, .10, D - .15), .8, 3), palabra_('FxFlop', t, h + .02, (.30, .75, D + .3), 1.0), charco(t, h, 5.19, 0, D - .10, .78), frenado(t, h + .5, 5.15)))

# ============================================================================== 6. granada de ají: pared de fuego
@atq('Aji_picante', 4.6, (.85, 1.10, 2.62))
def _(IM):
    a, h, q = IM; D = 2.7; Zf = 1.55; T1 = Tiro('FxAji', a, h, (0, .06, Zf), .04, gira=(760, 0, 0))
    K = une_k([(0, dict(c='enojo')), (.26, dict(boca=10, lengua=.9, c='esfuerzo')), (.44, dict(boca=0, lengua=0, c='furia')), (.40, dict(arma=arm(0, -.02, 0, 9), cad=(0, -.05, .01), pec=(10, 0, 0)), 's', .3)], tiro(a, 1, 1.1, gx=9, dy=-.02), [(1.3, dict(arma=APUNTA, c='astuto', comis=(.8, .3), cab=(-1, 6, 0)), 's', .3)], [(q + .05, dict(c='sorpresa', boca=8)), (q + .5, dict(c='feliz', comis=(1, 1), boca=12)), (4.4, dict(boca=0, c='astuto', comis=(.4, .4)))], meche((1.4, dict(mbD=(40, 80), mbI=(40, 80))), *SALTITO(q + .3, 4)))
    R = une_k([(0, dict(c='bravo')), (h, dict(c='susto', cad=(0, -.06, -.05))), (1.6, dict(c='duda', cad=(0, -.035, 0))), (1.95, dict(rec(0, .30), c='bravo'), 's', .3), (2.3, dict(rec(0, .62)), 's', .3), (q, dict(rec(0, .90)), 's', .3), (q + .04, dict(c='ay')), (q + .14, dict(cad=(0, .16, -.04), pD=pata((.16, .30, .16), (.1, -.2, 1), (0, -1, 0)), pI=pata((-.16, .34, .10), (-.1, -.2, 1), (0, -1, 0)), mD=mano((.36, 1.16, .10), 'raiz', (.3, 1, 0), (0, 0, 1), 'abierta'), mI=mano((-.36, 1.16, .10), 'raiz', (-.3, 1, 0), (0, 0, 1), 'abierta')), 'd', .13), (q + .34, dict(rec(0, .42), cad=(0, -.08, 0)), 'a', .16)],
              *[[(q + .55 + .30*i, dict(rec((-.30, .26, -.22, .20, -.12)[i], (.10, -.10, .08, -.06, .0)[i], (70, -80, 60, -70, 20)[i]), c='susto' if i % 2 else 'ay', cad=(0, -.03 - .04*(i % 2), 0)), 's', .26)] for i in range(5)], [(q + .5, dict(mD=mano((.17, .56, -.20), 'raiz', (-.3, -.9, -.2), (0, 0, 1), 'abierta', codo=(1, -.2, -.6)), mI=mano((-.17, .56, -.20), 'raiz', (.3, -.9, -.2), (0, 0, 1), 'abierta', codo=(-1, -.2, -.6))), 's', .2)])
    return dict(D=D, K=K, R=[R], hit=[[toque(q, (-20, 0, 0), (-10, 0, 0))]], fx=lambda t, C: une(marca(4, t, .30, h, (0, Zf), .55), T1(t, C), fogon(0, t, a, C), estalla(4, t, h, (0, .20, Zf), 1.0), quema(t, h, 4.6, 0, Zf, .5), palabra_('FxPaf', t, q + .02, (-.05, 1.50, 1.75), .0), quemado(t, q + .02, 4.5)))

# ============================================================================== 7. ráfaga del tambor: seis tiros y se queda sin nada
@atq('Rafaga_del_tambor', 5.6, (.80, .97, 1.14, 1.31, 1.48, 1.65, 1.60, 2.10, 2.36))
def _(IM):
    S = IM[:6]; hh, c1, c2 = IM[6:]; D = 3.0; X_ = RAFAGA_X; TT = [Tiro(f'FxNar{i}', s, s + .24, (X_[i], .62 if i == 3 else .10, D - .25 if i == 3 else D + .1), .03, gira=(0, 0, 700)) for i, s in enumerate(S)]; gy = [math.degrees(math.atan2(x, D)) for x in X_]
    K = [(0, dict(c='enojo')), (.30, dict(c='furia', cad=(0, -.075, 0), pD=pie(.170, -.150, 52), pI=pie(-.140, .160, 0), arma=arm(gy=gy[0]), cola=(.45, 0, 0)), 's', .26)]
    for i, s in enumerate(S): K += [(s - .01, dict(arma=arm(gy=gy[i]), gir=(0, gy[i]*.5, 0)), 's', .11), (s + .035, dict(arma=arm(0, .012, -.055, -8, gy[i]), cad=(0, -.080, -.030), pec=(1, 0, 0)), 'd', .04), (s + .10, dict(tam=60*(i + 1), cad=(0, -.072, 0), pec=(6, 0, 0)))]
    K = une_k(K, [(.72, dict(tam=0)), (.70, dict(boca=18, grun=1)), (1.80, dict(boca=0))], [(1.90, dict(arma=APUNTA, gir=(0, 0, 0), c='concentra', cola=(0, 0, 0)), 's', .2), (c1, dict(arma=arm(0, -.004, 0, 3))), (c1 + .08, dict(arma=APUNTA)), (c1 + .14, dict(c='sorpresa')), (c2, dict(arma=arm(0, -.004, 0, 3))), (c2 + .08, dict(arma=APUNTA)), (c2 + .16, dict(c='susto', ore=((40, 0), (40, 0)))), (2.75, dict(arma=lugar('Pecho', (.040, .530, .300), (8, -78, 0)), cab=(26, 6, 0), tw=10, mD=mano((0, -.036*L.A_, -.014*L.A_), 'Arma', (-.10, -.22, 1), (-1, 0, .05), 'agarra', codo=(.9, -.55, -.5)), mI=mano((-.02, .080, .118), 'Arma', (.4, -.8, .2), (.6, -.5, 0), 'pinza', codo=(-1, -.3, .1))), 's', .28), (2.8, dict(c='miedo', mira=(0, -14)))],
              *[[(2.95 + .30*i, dict(mI=mano((-.02, .135, .118), 'Arma', (.4, -.8, .2), (.6, -.5, 0), 'pinza', codo=(-1, -.2, .1))), 's', .12), (3.09 + .30*i, dict(mI=mano((-.02, .080, .118), 'Arma', (.4, -.8, .2), (.6, -.5, 0), 'pinza', codo=(-1, -.3, .1)), tam=360 + 60*(i + 1)), 's', .12)] for i in range(6)], [(3.5, dict(mira=(0, 10))), (3.7, dict(mira=(0, -14))), (4.2, dict(mira=(0, 10))), (4.4, dict(mira=(0, -14)))], [(5.10, dict(arma=APUNTA, mI=FORE, tw=46, cab=(-1, -3, 0), c='enojo', mira=(0, 0), ore=((0, 0), (0, 0)), pD=L.GUARDIA['pD'], pI=L.GUARDIA['pI'], cad=(0, -.028, 0)), 's', .24)],
              meche((2.55, dict(mbD=(140, 0), mbI=(140, 0), mant=1)), *[q for i in range(6) for q in ((2.92 + .30*i, dict(me=(.10, 24, 0, 0), mbD=(20, 120), mbI=(20, 120)), 'd', .12), (3.06 + .30*i, dict(me=(0, 0, 0, 0), mbD=(140, 0), mbI=(140, 0)), 'a', .12))], *BIEN(4.9)))
    R = une_k([(0, dict(c='bravo')), (.55, dict(c='susto')), (.95, dict(rec(-.55, 0, 60), cad=(0, -.07, 0)), 's', .30), (1.20, dict(rec(-.10, .02, 74)), 's', .24), (1.48, dict(rec(.26, .02, 70)), 's', .24)], [(hh, dict(c='ay')), (hh + .28, dict(rec(.50, -.22, 30), cad=(0, -.10, 0)), 'd', .22), (2.2, dict(c='duda', cad=(0, -.035, 0))), (2.7, dict(c='bravo'))], *[[(3.05 + .36*i, dict(rec(.50 - .12*i, -.22 + .36*(i + 1), 20 - 4*i), cad=(0, -.03, 0)), 's', .30)] for i in range(5)], [(4.7, dict(mD=mano((.18, .98, -.02), 'raiz', (0, 1, .1), (-1, 0, 0), 'puno'), tw=-10), 's', .26), (5.2, dict(c='duda'))])
    return dict(D=D, K=K, R=[R], hit=[[toque(hh, (-20, 0, 14), (-10, 0, 6))]], fx=lambda t, C: une(*[marca(0, t, .25, S[0], (0, D), 0.01)], *[f(t, C) for f in TT], *[fogon(i, t, s, C, .7) for i, s in enumerate(S)], *[estalla(i + 3, t, s + .24, (X_[i], .62 if i == 3 else .16, D - .25 if i == 3 else D + .1), .62) for i, s in enumerate(S)], {} if JUEGO else palabra_('FxPum', t, hh + .02, (-.35, 1.50, D), .9), palabra_('FxClic', t, c1, (.12, .98, .55), 1.0, .22), palabra_('FxClic', t, c2, (.12, .98, .55), 1.15, .30), palabra_('FxAlerta2', t, c2 + .18, (0, 1.72, .05), 1.0, .5), sudor(t, 2.7, 3.6, 'I'), sudor(t, 3.7, 4.6, 'I')))

# ------------------------------------------------------------------------------ armar
def _cintas(est, t):
    """Qué deja estela y cuándo: la cola (C) o la culata (A)."""
    P = dict(C=(('Cola5', tuple(V(0, 1.44, -.18))), ('Cola4', tuple(V(0, 1.10, -.48)))), A=(('Arma', (0, .03, -.27)), ('Arma', (0, -.05, -.27))), PD=(('PieD', (.142, .10, .10)), ('PieD', (.142, .02, .14)))); o = []
    for a, b, q, k in est:
        f = pulso(t, a, a + .05, b, b + .12)
        if f > .02: o.append(dict(k=k, a=P[q][0], b=P[q][1], dura=.14, f=f))
    return tuple(o)
def clips(solo=None):
    import zorrillo_ataques2          # noqa: suma los otros a ATQ
    out = []
    for n, (T, f, hay) in ATQ.items():
        if solo and n not in solo: continue
        d = f(IMP[n]); hay = d.get('hay') or ((0, d['D'], 180),); est = d.get('est', ()); ex = d.get('extra'); X = (lambda t, q, est=est, ex=ex: dict((ex(t, q) if ex else None) or {}, estelas=_cintas(est, t))); pose = actuar(L, d['K'], X, d.get('fx'), d.get('base'), pestañea=d.get('pest', ())); B = d.get('baseR') or [None]*len(hay); XR = d.get('extraR') or [None]*len(hay)
        out.append(Clip(n, T, pose, [(actuar(Q, k, XR[i], None, B[i], golpes=d['hit'][i]), g) for i, (k, g) in enumerate(zip(d['R'], hay))]))
    return out
