"""Clips del Jabalí Rockero: esperas, paseos y emociones. Los ataques están en rockero_ataques.py y rockero_ataques2.py.

Quién es: se hace el pesado, pero le tiembla la guata antes de salir a tocar, escribe canciones de cuna a escondidas y guarda la única carta que le
mandó un fan. Fusa, la pulga baterista que vive en su cresta, lleva el tiempo de todo lo que hace. Su único fan es un caracol que siempre llega tarde.
"""
import math
import numpy as np
from marcial import *
import rockero_cuerpo as L, rockero as Ro
from rockero_cuerpo import gui, toca, TOCA, TRASTE, RASG, HD, HI, NADA, NADAP, ESPALDA, PLANTADA
from rockero_fx import *
from rockero_ataques import jab, une_k, rasgueo, molino, late_, VUELVE, grito, CUERNOS, SALTITO, TOCAN, ESCONDE, BIEN, baquetas, SUELTA, LLEVA, UNA, BOCARRIBA, AIRE
from rockero_ataques2 import HINCADO, PARL, ASA, solea

CLIPS, MARCAS = {}, {}
def clip(nombre, T, marcas=(), base=None):
    def dec(f): CLIPS[nombre] = (T, f, base); MARCAS[nombre] = tuple(marcas); return f
    return dec

# ------------------------------------------------------------------------------ manos y posturas de siempre
def ld(l, q): return ref(l, q)
def lado(l, x=.440, y=.560, z=.060, pose='suave'): return ld(l, mano((x, y, z), 'raiz', (.10, -1, .22), (-1, 0, .1), pose, codo=(.9, -.2, -.6)))
def hoc(l, x=.110, y=1.120, z=.440, d=(-.5, .8, .1), n=(-.2, 0, -1), pose='suave', codo=(1, -.6, .1)): return ld(l, mano((x, y, z), 'Cabeza', d, n, pose, codo=codo))          # cerca de la trompa
CAD = lambda l: ld(l, mano((.300, .600, .110), 'raiz', (-.5, -.6, .2), (-.7, 0, -.1), 'suave', codo=(1, .1, -.5)))          # en la cadera
MASTIL = mano((0, .640, .004), 'Arma', (-.3, .2, 1), (0, -1, 0), 'suave', codo=(1, -.1, -.4))          # apoyado en la guitarra clavada
PARADO = dict(raiz=(0, 0, 0), gir=(0, 0, 0), cad=(0, -.010, 0), cadg=(0, 0, 0), cin=(0, 0, 0), pec=(0, 0, 0), tw=0.0, cab=(0, 0, 0), pD=pie(.185, .020, 14), pI=pie(-.185, .000, -14), arma=PLANTADA, mD=MASTIL, mI=lado('I'))
LIBRE = dict(PARADO, arma=gui((.560, .352, -.10), (-.10, 1, -.10), (1, .1, .15)), mD=lado('D'))          # la guitarra clavada al lado y las dos manos libres
TOCANDO = dict(PARADO, arma=TOCA, mD=TRASTE(), mI=RASG(), tw=-6)
def ojos(t, *K):
    """Miradas que saltan de un punto a otro."""
    v = K[0][1]
    for a, b in zip(K, K[1:]):
        if t >= b[0]: u = lim((t - b[0])/.07); v = tuple(np.array(a[1], float)*(1 - u) + np.array(b[1], float)*u)
    return v
def piso_(x, z, yaw=0, y=0, g=None, s=1.0, arco=0.0): return lugar('piso', (x, y, z), g or (0, yaw, 0), s, arco=arco)
def huele(t0, t1): return [(t0, dict(nariz=1), 's', .08), (t1, dict(nariz=1)), (t1 + .1, dict(nariz=0), 's', .1)]
MICRO = piso_(0, .72)
CAR = lambda x, z, yaw=0, s=1.6, **k: lugar('piso', (x, 0, z), (0, yaw, 0), s, **k)

# ============================================================================== estar y moverse
@clip('Idle_loop', 6.4, base=TOCANDO)
def _(M):
    T = 6.4; NOTAS_ = ((0, .44), (.8, .36), (1.6, .48), (2.4, .40), (3.2, .44), (4.0, .32), (4.8, .52), (5.6, .40), (6.4, .44))
    def ex(t, q):
        a = TAU*t/T; r = TAU*t/3.2; m = ojos(t, (0, (0, 0)), (1.3, (-15, 0)), (2.5, (12, 2)), (3.5, (4, -14)), (5.0, (0, 0))); ba = TAU*t/.8; ras = (t/.4) % 1.0; pu = pulso(t, 5.05, 5.15, 5.7, 5.9); o1 = pulso(t, 1.2, 1.28, 1.45, 1.55); o2 = pulso(t, 4.4, 4.48, 4.6, 4.7); hu = pulso(t, 3.55, 3.65, 4.2, 4.35)
        u = -1 + 2*min(1, ras/.35) if int(t/.4) % 2 == 0 else 1 - 2*min(1, ras/.35)
        return {'mira': m, 'nariz': hu, 'ore': ((24*o1 + 4*math.sin(a), 8*o1), (24*o2 + 4*math.sin(a + 1), 8*o2)), 'cola': (.15*math.sin(2*a), .6*math.sin(2*a + .6)), 'mD': [(1.0, TRASTE(k1(t, *NOTAS_)))], 'mI': [(1.0, RASG(.7*u))], 'fbD': (22, 50 + 24*math.cos(ba)), 'fbI': (22, 50 - 24*math.cos(ba)), 'fcab': (6*math.cos(ba), 10*math.sin(a), 0), 'fu': (.004*abs(math.sin(ba)), 0, 0, 0), 'fant': .3*math.sin(ba),
                '+aire': .8*math.sin(r), '+cad': (.016*math.sin(a), -.006 + .008*math.cos(ba), 0), '+cadg': (0, 0, 2.0*math.sin(a)), '+pec': (-1.2*math.sin(r) + 1.5*math.cos(ba), 0, -1.6*math.sin(a)), '+cab': (3.0*math.cos(ba - .4) + 8*hu, -12*pulso(t, 1.35, 1.8, 2.3, 2.6) + 10*pulso(t, 2.5, 2.8, 3.3, 3.6), 4*math.sin(a)), 'pI': [(1.0, pie(-.185, 0, -14, -9*max(0, math.sin(ba))))], 'comis': (.3 + .5*pu, .3 + .5*pu), 'late': .3 + .1*math.cos(ba), 'cresta': .10*math.cos(ba)}
    return dict(K=[(0, dict(c='normal'))], extra=ex, vive=0, pest=(.7, 2.52, 5.02), fx=lambda t, C: melodia_(t, T, (.42, 1.02, .34), r=.22))
def melodia_(t, T, p, n=(0, 4), vel=None, r=.45, alto=.7):
    """Notas en bucle exacto."""
    o = {}; N = n[1] - n[0]
    for j, i in enumerate(range(*n)): v = (2*t/T + j/N) % 1.0; h = j*2.4; o[f'FxNota{i}'] = dict(p=np.asarray(p, float) + V(math.sin(h)*r*v + .05*math.sin(v*9 + j), alto*v, .08*math.cos(h)*v), g=(0, 0, 16*math.sin(v*8 + j)), s=1.0*min(1, v/.14)*(1 - v**3))
    return o

@clip('Guardia_loop', 1.6)
def _(M):
    def ex(t, q): a = TAU*t/.8; b = TAU*t/1.6; return {'+cad': (.012*math.sin(b), -.010 + .012*math.cos(a), 0), '+tw': 3*math.sin(b), '+aire': .7*math.sin(b), '+cab': (3.0*math.cos(a - .4), 0, 0), 'mira': (4*math.sin(b), 0), 'cola': (.35 + .1*math.sin(b), .4*math.sin(a)), 'fbD': (22, 50 + 24*math.cos(a)), 'fbI': (22, 50 - 24*math.cos(a)), 'fcab': (6*math.cos(a), 0, 0), 'mD': [(1.0, TRASTE(.44 + .03*math.sin(b)))], 'mI': [(1.0, RASG(.5*math.cos(a)))], 'late': .35, 'cresta': .35 + .08*math.cos(a)}
    return dict(K=[(0, dict(c='concentra'))], extra=ex, vive=0)

def _paso(t, T, f, L_, h, x, yaw, st=.6, tal=24, y0=0.0):
    """Un pie que apoya, empuja con la punta y vuela hacia adelante."""
    u = (t/T + f) % 1.0
    if u < st: v = u/st; return pie(x, L_*(.5 - v), yaw, -10*max(0, 1 - v/.16) + tal*max(0, (v - .62)/.38)**1.4, y0)
    v = (u - st)/(1 - st); return pie(x, -L_*.5 + L_*(v*v*(3 - 2*v)), yaw, tal*(1 - v)**1.3*1.1 - 10*max(0, (v - .7)/.3), y0 + h*math.sin(math.pi*v)**.8)
def _marcha(T, L_, h, st, x=.150, yaw=10, tal=24, bob=.016, incl=4, tws=10):
    def ex(t, q): a = TAU*t/T; return {'pD': [(1.0, _paso(t, T, 0, L_, h, x, yaw, st, tal))], 'pI': [(1.0, _paso(t, T, .5, L_, h, -x, -yaw, st, tal))], '+tw': -tws*math.cos(a - .25), '+cad': (.022*math.sin(a + .3), -bob*math.cos(2*a + .5), 0), '+cadg': (incl, 0, 4.0*math.sin(a + .3)), '+pec': (0, 0, -3.0*math.sin(a + .3)), '+cab': (3.0*math.cos(2*a), 0, 2*math.sin(a)), 'cola': (.15 + .1*math.cos(2*a), .9*math.sin(a - .5)), 'cresta': .1*math.cos(2*a), 'fcab': (6*math.cos(2*a), 0, 0), 'fu': (.010*abs(math.sin(a + .4)), 0, 0, 5*math.sin(a))}
    return ex
@clip('Caminar_loop', .80, base=TOCANDO)
def _(M): f = _marcha(.80, .40, .085, .60, bob=.020); return dict(K=[(0, dict(c='serio', cad=(0, -.030, 0), comis=(.5, .2)))], extra=lambda t, q: dict(f(t, q), fbD=(22, 50 + 24*math.cos(TAU*t/.4)), fbI=(22, 50 - 24*math.cos(TAU*t/.4)), mI=[(1.0, RASG(.7*math.cos(TAU*t/.8)))]), vive=0)
@clip('Correr_loop', .50, base=dict(TOCANDO, arma=LLEVA, mD=UNA))
def _(M): f = _marcha(.50, .60, .16, .42, tal=46, bob=.032, incl=22, tws=14); return dict(K=[(0, dict(c='enojo', cad=(0, -.055, 0), pec=(10, 0, 0), cab=(2, 0, 0), ore=((40, 0), (40, 0)), viento=1.3, fbD=(150, 30), fbI=(150, 30), fant=-.5))], extra=lambda t, q: dict(f(t, q), raiz=(0, .034*max(0, math.cos(2*TAU*t/.50 + 2.6)), 0), mI=[(1.0, mano((-.42, .74 + .10*math.sin(TAU*t/.5), .12 + .20*math.sin(TAU*t/.5)), 'raiz', (.1, .2, 1), (1, 0, 0), 'puno', codo=(-1, -.2, -.7)))]), vive=0)

# ============================================================================== personalidad
@clip('Te_vio', 3.2, (.80, 1.6, 2.4), base=TOCANDO)
def _(M):
    a, g, r = M; NE = lambda k: gui((-.115, .705, .372), (.87, .47, .10), tuple(V(.47, -.87, .02)*math.cos(math.radians(k)) + np.cross(uni(V(.87, .47, .10)), V(.47, -.87, .02))*math.sin(math.radians(k))))
    K = une_k([(0, dict(c='trance', cab=(10, 0, 8), comis=(.6, .6)))], [(.3, dict(cab=(4, 0, -8)))], [(a - .12, dict(ore=((-6, 20), (-6, 20)), nariz=1)), (a, dict(c='sorpresa', cab=(-8, 0, 0), raiz=(0, .05, 0), cresta=1, nariz=0, comis=(0, 0)), 'r', .10), (a + .14, dict(raiz=(0, 0, 0)), 'a', .1), (a + .34, dict(c='enojo', ore=((0, 0), (0, 0))))],
              # la guitarra da una vuelta entera alrededor del mástil
              [(g - .42, dict(mI=SUELTA(-.44, .92, .20, 'abierta')), 's', .2), *[(g - .40 + .055*k, dict(arma=NE(90*k)), 'l', .055) for k in range(1, 9)], (g + .06, dict(arma=TOCA)), (g + .10, dict(mI=RASG(), c='astuto', comis=(.9, .3)), 's', .2)], molino(r, .4), late_(r, .7, 1.2), [(r + .02, dict(c='rock', boca=16, cresta=1)), (r + .45, dict(cab=(4, 0, 0), boca=0, c='enojo', comis=(0, 0))), (3.18, dict(L.GUARDIA, ampli=None, fusa=None), 's', .3)],
              fus_((a, dict(fu=(.06, 0, 0, 0), fant=1, fbD=(130, 0), fbI=(130, 0)), 'd', .1), (a + .16, dict(fu=(0, 0, 0, 0)), 'a', .12)), baquetas((g, g + .4)), TOCAN(r, r + .6, .1))
    return dict(K=K, fx=lambda t, C: une(palabra_('FxAlerta', t, a, (-.05, 2.0, .05), 1.2, .5, gy=0), cuenta(t, (g, g + .4), C), golpe(0, t, r, (-.05, .80, .62), 1.0, gy=0), palabra_('FxChan', t, r + .01, (0, 2.0, .3), .9, .6, gy=0), melodia(t, r, 3.0, (-.05, .9, .5), (0, 6), .7, .7, 1.4)))
def fus_(*K): return [(t, d, *r) for t, d, *r in K]

@clip('Prueba_de_sonido', 6.4, (.8, 1.2, 2.8, 4.8), base=LIBRE)
def _(M):
    a, b, ch, ok = M; TOC = lambda k: mano((-.10 + .012*k, 1.130, .800 - .02*k), 'mundo', (.6, .5, .1), (.4, -.2, -1), 'apunta', codo=(-1, -.5, 0)); AG = mano((.030, .930, .715), 'mundo', (-.6, .1, -.4), (-.3, 0, -1), 'agarra', codo=(1, -.7, 0)); OR = lambda l: ld(l, mano((.215, 1.420, .040), 'Cabeza', (-.3, .9, 0), (-1, 0, 0), 'plana', codo=(1, .1, .1)))
    K = une_k([(0, dict(micro=MICRO, c='serio', mD=AG)), (.50, dict(mI=TOC(0), cab=(2, -6, 0), c='concentra'), 's', .3)], *[[(t - .09, dict(mI=TOC(-1)), 's', .1), (t, dict(mI=TOC(1)), 'a', .07), (t + .10, dict(mI=TOC(0)))] for t in (a, b)], [(1.6, dict(c='astuto', comis=(.6, .6), mI=lado('I', .44, .66, .16)), 's', .28)],
              [(1.78, dict(boca=14, cab=(6, 0, 0))), (1.96, dict(boca=2)), (2.14, dict(boca=18)), (2.36, dict(boca=0))], [(2.62, dict(cad=(0, -.02, .05), cadg=(8, 0, 0), cab=(6, 0, 0), boca=20, c='orgullo'), 's', .24)],
              [(ch, dict(boca=30, c='orgullo')), (ch + .06, dict(c='susto', boca=26, late=2.0, cada=.1), 's', .05), (ch + .30, dict(mI=OR('I'), mD=OR('D')), 's', .24), (ch + .20, dict(cad=(0, -.10, -.05), cadg=(10, 0, 0), pec=(16, 0, 0), cab=(16, 0, 0), c='dolor', parp=1, boca=0, ore=((60, 0), (60, 0)), cresta=1), 's', .14)], *[[(ch + .20 + .08*i, dict(cadg=(10, 0, 2.5*(-1)**i)), 's', .07)] for i in range(1, 12)],
              [(4.0, dict(late=0, cada=.4)), (4.16, dict(parp=(0, 1), c='alerta', cab=(6, 10, 0)), 's', .1), (4.5, dict(parp=0, cadg=(0, 0, 0), pec=(0, 0, 0), cad=(0, -.01, 0), cab=(0, 0, 0), mD=AG, mI=lado('I', .44, .66, .16), c='verguenza', comis=(.7, .7), ore=((0, 0), (0, 0)), cresta=0), 's', .3), (ok, dict(mI=ld('I', mano((.390, 1.060, .340), 'raiz', (-.2, .1, 1), (-1, 0, 0), 'pulgar', codo=(.9, -.8, 0))), c='orgullo', comis=(1, 1), cab=(-4, 0, 8)), 'r', .24), (5.6, dict(cab=(-2, 0, 4), parp=(0, 1))), (5.85, dict(parp=0))],
              ESCONDE(ch + .06), BIEN(4.4), SALTITO(5.0, 2))
    return dict(K=K, extra=lambda t, q: {'cola': (.1, .6*math.sin(t*3))}, fx=lambda t, C: une(golpe(0, t, a, (0, 1.12, .84), .4, gy=0), golpe(1, t, b, (0, 1.12, .84), .4, gy=0), *[chillo_(t, 1.80 + .36*i, .4) for i in range(2)], *[chillo_(t, ch + .02 + .2*j, 2.0, j % 2) for j in range(5)], palabra_('FxSkri', t, ch + .02, (0, 2.02, .2), 1.2, 1.1, gy=0, tiembla=.02), sudor(t, 4.3, 5.4)))
def chillo_(t, t0, r, i=0):
    u = (t - t0)/.4; return {} if not 0 <= u < 1 else {f'FxChillo{i}': dict(p=(0, 1.22, -.20), g=(0, 180, 0), s=(r*(.2 + u), 2.0*(1 - u**3), r*(.2 + u)))}

@clip('Afina', 6.4, (3.2,), base=TOCANDO)
def _(M):
    c = M[0]; OI = toca(-.03, .10, .02, .20); CLA = lambda g: mano((.062, .725, .016), 'Arma', (.2, .3, 1), (-1, 0, 0), 'pinza', codo=(1, -.2, .2), gl=(0, 0, g)); PU = lambda k: mano((-.010 + .03*k, .03, .070), 'Arma', (.9, .34, .12), (.10, -.05, -1), 'pinza', codo=(-1, -.1, -.35))
    K = une_k([(0, dict(c='concentra')), (.45, dict(arma=OI, mD=CLA(0), cab=(20, 16, 10), mira=(6, -12)), 's', .4)], *[[(t, dict(mI=PU(-1)), 's', .1), (t + .06, dict(mI=PU(1)), 'a', .06), (t + .3, dict(mD=CLA(26 if i % 2 == 0 else -10)), 's', .24)] for i, t in enumerate((.8, 1.6, 2.4))], [(1.3, dict(c='asco', ore=((0, 24), (0, 0)))), (2.0, dict(c='concentra')), (2.75, dict(c='esfuerzo', lengua=.6, boca=6, mD=CLA(60)), 's', .3)],
              [(c, dict(c='esfuerzo')), (c + .05, dict(c='dolor', cab=(-20, 6, 0), lengua=0, boca=16, equis=0, nariz=1), 'd', .05), (c + .12, dict(mD=mano((.32, 1.0, .34), 'raiz', (.5, .7, .3), (-.3, 0, 1), 'abierta')), 'd', .1), (c + .45, dict(mI=hoc('I', .03, 1.17, .56, (.8, .5, .1), (.1, 0, -1)), mD=hoc('D', .03, 1.21, .56, (-.8, .5, .1), (-.1, 0, -1)), cab=(12, 0, 0), c='llora', boca=0, nariz=0), 's', .26)], *[[(c + .6 + .2*i, dict(cab=(12, 5*(-1)**i, 0), cad=(0, -.02 + .015*(i % 2), 0)), 's', .18)] for i in range(5)],
              [(4.9, dict(c='enojo', cab=(16, 14, 0), mira=(8, -12), mD=TRASTE(.44), mI=RASG(), arma=TOCA), 's', .34), (5.6, dict(c='rock', cab=(16, 0, 0), boca=6), 's', .1), (6.0, dict(c='orgullo', comis=(.9, .9), cab=(-4, 0, 6), boca=0, mira=(0, 0)), 's', .24)], rasgueo(5.6, 1.4), late_(5.6, .5, 1.0), [(1.3, dict(fcab=(0, 0, 20), fbD=(150, 40), fant=-.6)), (2.0, dict(fcab=(0, 0, 0), fbD=(0, 0), fant=0)), (c + .1, dict(fu=(.06, 0, 0, 0), fant=1), 'd', .1), (c + .25, dict(fu=(0, 0, 0, 0)), 'a', .12), (c + .8, dict(fbD=(130, 90), fcab=(12, 0, 0))), (5.0, dict(fbD=(0, 0), fcab=(0, 0, 0), fant=0))])
    def cu_(t, C):
        if not c <= t < c + .55: return {}
        u = (t - c)/.55; from rockero_ataques import linea; p0 = C[0].espacio('Arma')[1](V(.01, .62, .03)); nz = C[0].pos['Nariz'] + V(0, .02, .08); e = p0*(1 - min(1, u*7)) + nz*min(1, u*7) if u < .30 else nz + V(.25*(u - .3), .5*(u - .3), .3*(u - .3)); return cuerda(linea(p0, e, .10*(1 - u), t, .03))
    return dict(K=K, fx=lambda t, C: une(*[une(golpe(i, t, q + .06, (-.12, .84, .52), .4, gy=0), {f'FxNota{i}': dict(p=(-.10 + .1*i, .95 + .5*(t - q), .50), s=1.2*pulso(t, q + .05, q + .15, q + .5, q + .7))} if q < t < q + .7 else {}) for i, q in enumerate((.8, 1.6, 2.4))], palabra_('FxTin', t, c, (.30, 1.95, .2), 1.2, .8, gy=0), cu_(t, C), golpe(3, t, c + .05, (0, 1.24, .60), .8, gy=0), lagrimas(t, c + .4, 4.8), melodia(t, 5.6, 6.2, (-.05, .9, .5), (3, 8), .7, .7, 1.6)))

@clip('Cancion_de_cuna', 9.6, (6.8,), base=dict(TOCANDO, vol=.08))
def _(M):
    a = M[0]; SH = ld('D', mano((.012, 1.150, .545), 'Cabeza', (-.05, 1, 0), (-1, 0, .2), 'apunta', codo=(1, -.6, .1)))
    K = une_k([(0, dict(c='alerta', vol=.45)), (.35, dict(cab=(2, 34, 0), mira=(18, 0)), 's', .24), (.85, dict(cab=(2, -34, 0), mira=(-18, 0)), 's', .30), (1.3, dict(cab=(4, 0, 0), mira=(0, 0), c='tierno', comis=(.6, .6), vol=.08), 's', .3)], *[[(1.6 + .8*i, dict(cab=(10, 0, 9*(-1)**i), cadg=(0, 0, 3*(-1)**i), cad=(.03*(-1)**i, -.02, 0)), 's', .78)] for i in range(6)], *[[(1.6 + .4*i, dict(mD=TRASTE((.36, .44, .50, .44, .40, .48)[i % 6])), 's', .2)] for i in range(12)], *[rasgueo(1.6 + .4*i, .45, False) for i in range(12)], [(2.0, dict(c='sereno', comis=(.8, .8))), (3.6, dict(c='tierno', mira=(0, 20))), (4.2, dict(c='sereno', mira=(0, 0)))],
              # Fusa se duerme
              [(1.5, dict(fcab=(6, 0, 8))), (2.6, dict(fcab=(14, 0, -10), fant=-.4)), (3.4, dict(fcab=(22, 0, 8), fant=-.7, ffeliz=1)), (4.4, dict(fu=(-.004, 0, 0, 24), fcab=(26, 0, 14), fant=-1), 's', .6), (a + .2, dict(fu=(-.004, 0, 0, 24), fcab=(26, 0, 14)))],
              [(5.7, dict(c='amor', cab=(6, 0, 0), mira=(0, 22), comis=(1, 1), cadg=(0, 0, 0), cad=(0, -.01, 0)), 's', .3), (6.3, dict(c='tierno'))],
              # se da cuenta de que lo estás mirando
              [(a - .1, dict(mira=(0, 10))), (a, dict(c='sorpresa', mira=(0, 0), comis=(0, 0), cab=(-4, 0, 0), ore=((-6, 20), (-6, 20))), 'r', .1), (a + .5, dict(c='furia', cab=(8, 0, 0), cresta=1, grun=1, boca=0, ore=((0, 0), (0, 0))), 's', .16), (a + .62, dict(mI=ld('I', mano((.40, 1.02, .30), 'raiz', (.1, .8, .6), (-1, 0, 0), 'puno'))), 's', .2), (8.05, dict(c='enojo')), (8.10, dict(mira=(0, 22), cab=(4, 0, 0)), 's', .12), (8.35, dict(mD=SH, mI=RASG(), c='tierno', cresta=0, grun=0, cab=(6, 0, 0), mira=(0, 0), comis=(.3, .3)), 's', .28), (9.4, dict(c='verguenza', comis=(.6, .6), cab=(6, 0, 8)))])
    return dict(K=K, extra=lambda t, q: {'cola': (.1, .4*math.sin(t*2.6)), 'late': .15 if 1.6 < t < 6.2 else 0}, fx=lambda t, C: une(melodia(t, 1.6, 6.0, (-.05, .92, .48), (0, 5), .5, .7, .45, abre=1.2), zetas_(t, 4.6, 9.6, C), corazones_(t, 5.7, (0, 1.95, .2), 1.2, 3, .22), rubor(t, 5.6, 9.6), palabra_('FxAlerta', t, a, (.40, 1.80, .1), .8, .45, gy=0), sudor(t, 8.5, 9.5)))
def zetas_(t, t0, t1, C):
    if not t0 < t < t1: return {}
    p = C[0].pos['Fusa'] + V(.08, .14, .05); o = {}
    for i in range(3): v = ((t - t0)*.55 + i/3) % 1.0; o[f'FxZzz{i}'] = dict(p=p + V(.16*v + .03*math.sin(v*9), .30*v, 0), g=(0, 0, 12*math.sin(v*7)), s=.95*min(1, v/.2)*(1 - v**4)*min(1, (t - t0)/.3))
    return o

@clip('La_carta', 8.0, (1.4, 5.4), base=LIBRE)
def _(M):
    a, g = M; CA = lugar('raiz', (-.02, .905, .505), (-24, 180, 0), 1.35); bo = lambda l, x=.125, y=.880, z=.500: ld(l, mano((x, y, z), 'raiz', (-.3, .5, .7), (-1, 0, .1), 'pinza', codo=(1, -.6, -.1))); PE = lambda l, x=.040, y=.860: ld(l, mano((x, y, .335), 'raiz', (-.8, .5, .1), (0, .1, -1), 'plana', codo=(1, -.5, .1)))
    K = une_k([(0, dict(c='serio')), (.30, dict(cab=(0, 30, 0), mira=(16, 0)), 's', .24), (.70, dict(cab=(0, -30, 0), mira=(-16, 0)), 's', .30), (.95, dict(mD=mano((-.10, .90, .270), 'Pecho', (-.8, -.4, 0), (0, 0, -1), 'pinza', codo=(1, -.3, 0)), cab=(18, -10, 0), mira=(-6, -14)), 's', .24), (.96, dict(carta=lugar('raiz', (-.10, .88, .25), (0, 180, 0), .3))), (a, dict(carta=CA, mD=bo('D', .100), mI=bo('I', .145), cab=(20, 0, 0), mira=(0, -12), c='tierno', comis=(.4, .4)), 's', .42)],
              *[[(1.8 + .5*i, dict(mira=(-9, -10 - 2*i)), 's', .1), (2.2 + .5*i, dict(mira=(9, -10 - 2*i)), 's', .38)] for i in range(4)], [(2.6, dict(c='ilusion', boca=0)), (3.4, dict(c='emocion', cab=(22, 0, 6), comis=(.5, .5))), (4.1, dict(c='llora', comis=(.8, .8), corrido=.5, boca=5, cab=(20, 0, -4)), 's', .4), (4.6, dict(corrido=1, boca=0))],
              [(g, dict(carta=lugar('raiz', (0, .84, .315), (0, 180, 0), 1.35), mD=PE('D'), mI=PE('I', .040, .800), c='llora', parp=1, cab=(6, 0, 16), comis=(1, 1), cola=(.6, .6)), 's', .4)], *[[(g + .3 + .4*i, dict(cadg=(0, 0, 5*(-1)**i), cab=(6, 0, 16 - 4*(i % 2))), 's', .38)] for i in range(3)],
              [(6.7, dict(parp=0, c='sorpresa', cab=(0, 0, 0), mira=(0, 0), cadg=(0, 0, 0), cola=(0, 0)), 's', .1), (6.95, dict(carta=lugar('raiz', (-.10, .88, .25), (0, 180, 0), .3), mD=mano((-.10, .90, .270), 'Pecho', (-.8, -.4, 0), (0, 0, -1), 'plana', codo=(1, -.3, 0)), mI=lado('I')), 's', .2), (7.0, dict(carta=NADA), 'p', .01), (7.2, dict(mD=CAD('D'), mI=CAD('I'), c='enojo', comis=(0, 0), cab=(-4, 0, 0), cresta=.6), 's', .24), (7.6, dict(boca=0, c='serio'))], [(2.0, dict(fcab=(20, 0, 0), fu=(.012, 16, 0, 0))), (4.2, dict(ffeliz=1, fant=-.5)), (5.6, dict(fcab=(10, 0, 16))), (6.8, dict(fcab=(0, 0, 0), fu=(0, 0, 0, 0), ffeliz=0, fant=0))])
    return dict(K=K, fx=lambda t, C: une(lagrimas(t, 3.9, 6.7, 1.1), corazones_(t, g + .1, (0, 1.85, .15), 1.5, 4, .28), rubor(t, 3.0, 8.0)), pest=(.5, 3.1))

@clip('Miedo_escenico', 8.0, (4.0, 5.6), base=dict(TOCANDO))
def _(M):
    z, r = M; TE = lambda x: lugar('piso', (x, 0, .60)); TM = lambda t, f=17: .010*math.sin(t*f)
    K = une_k([(0, dict(telon=TE(-.14), c='miedo', cab=(10, 0, 0), cad=(0, -.05, -.05), cadg=(4, 0, 0), cresta=-.35, ore=((40, 10), (40, 10)), comis=(-.6, -.6), pD=pie(.120, .040, -10), pI=pie(-.120, .040, 10))), (.6, dict(cad=(.16, -.05, .02), cab=(4, 0, 18), raiz=(.20, 0, 0), mira=(-10, 0), c='susto'), 's', .5), (1.3, dict(mira=(12, 0))), (1.7, dict(raiz=(0, 0, 0), cad=(0, -.07, -.05), cab=(16, 0, 0), mira=(0, 0), c='miedo'), 's', .16)],
              *[[(2.1 + .34*i, dict(cach=(1.22, 1.22), pec=(-8, 0, 0), aire=2.4), 's', .15), (2.27 + .34*i, dict(cach=(.80, .80), boca=10, pec=(10, 0, 0), aire=-.8), 's', .15), (2.36 + .34*i, dict(boca=0))] for i in range(4)], [(3.5, dict(c='llora', cach=(.92, .92), pec=(6, 0, 0), aire=.3))],
              # Fusa le da una cachetada
              [(3.3, dict(fcab=(20, 0, 0), fceja=1, fant=1)), (3.65, dict(fusa=lugar('Cabeza', (.115, 1.215, .430), (0, 214, 0), arco=.12)), 's', .30), (3.66, dict(fbD=(140, 20), fceja=1)), (z - .06, dict(fbD=(165, -10))), (z + .02, dict(fbD=(40, 110)), 'a', .07), (z, dict(c='dolor', cab=(16, 0, 0)), 'p', .02), (z + .06, dict(cab=(10, -44, -12), cach=(.92, 1.25), boca=10), 'd', .06), (z + .5, dict(c='sorpresa', cab=(6, -30, -6), cach=(.92, .92), boca=0)), (z + .55, dict(fusa=None, fbD=(0, 0)), 's', .32)],
              [(4.9, dict(c='enojo', cab=(4, 0, 0), comis=(0, 0), cresta=.4, ore=((0, 0), (0, 0)), pD=pie(.220, .110, 10), pI=pie(-.225, -.110, -34), cad=(0, -.04, 0)), 's', .4), (5.3, dict(telon=TE(-.14))), (5.55, dict(telon=TE(-1.9)), 'a', .26), (5.56, dict(telon=NADAP), 'p', .01), (5.2, dict(c='furia', cresta=1))], molino(r, .44), late_(r, .9, 1.6), [(r + .02, dict(c='rock', boca=30, grun=1)), (6.3, dict(boca=0, grun=0, c='orgullo', comis=(1, 1), cab=(-8, 0, 0)))], *[[(6.4 + .4*i, dict(cab=(12, 0, 0)), 'a', .15), (6.62 + .4*i, dict(cab=(-8, 0, 0)), 's', .18)] for i in range(3)], TOCAN(r, 7.6, .2), [(7.6, dict(ffeliz=1, fcab=(-6, 0, 0), fceja=0))])
    def ex(t, q):
        k = pulso(t, .1, .4, 3.7, 4.0); return {'+cad': (k*.007*math.sin(t*61), 0, 0), '+cadg': (0, 0, k*1.2*math.sin(t*55)), 'cola': (-.6*k, k*.4*math.sin(t*40))} if t < 4.6 else {'cola': (.5, .8*math.sin(t*7.8))}
    return dict(K=K, extra=ex, fx=lambda t, C: une(sudor(t, .5, 2.0, 'D', 1.3), sudor(t, 1.6, 3.4, 'I', 1.3), sudor(t, 2.4, 3.8, 'D', 1.2), palabra_('FxZas', t, z, (.42, 1.55, .45), .9, .5, gy=0), golpe(5, t, z, (.16, 1.16, .52), .9, gy=0), palabra_('FxChan', t, r + .01, (0, 2.05, .3), 1.2, .8, gy=0), golpe(1, t, r, (-.05, .80, .62), 1.2, gy=0), onda('empujado', t, r, 0, .1, 1.6, .5), melodia(t, r, 7.6, (0, .9, .5), (0, 10), 1.0, .8, 1.0)))

@clip('Firma_autografos', 6.4, (1.2, 2.8, 4.0), base=LIBRE)
def _(M):
    a, fi, da = M; FT = lugar('raiz', (.03, .800, .420), (-38, 180, 0), 1.4); TU = lugar('raiz', (.06, .930, .560), (-6, 0, -5), 1.4); bo = lambda x=.150, y=.780, z=.415: mano((x, y, z), 'raiz', (-.4, .5, .6), (-1, 0, .1), 'pinza', codo=(1, -.7, -.1)); FM = lambda k: mano((-.02 + .035*math.sin(k*2.1), .800 + .018*math.cos(k*3.3), .435), 'raiz', (.6, .2, .6), (.3, -.6, -.4), 'pinza', codo=(-1, -.3, 0))
    K = une_k([(0, dict(c='astuto', comis=(.8, .3))), (.4, dict(mD=mano((.12, .70, -.24), 'raiz', (-.6, -.2, -.6), (0, 0, -1), 'pinza', codo=(1, -.1, -.6)), cab=(0, 14, 0)), 's', .3), (.9, dict(foto=FT, mD=bo(), cab=(18, 0, 0), mira=(0, -14)), 's', .36), (.62, dict(foto=lugar('raiz', (.12, .70, -.30), (0, 180, 0), .4))), (.70, dict(mI=mano((-.20, 1.34, .06), 'raiz', (.5, .5, .2), (1, 0, 0), 'pinza', codo=(-1, .2, .1))), 's', .46), (.72, dict(plumon=lugar('ManoI', (0, 0, .03), (40, 0, 0), 1.3)), 'p', .01), (a, dict(mI=FM(0), c='concentra', lengua=.7, boca=5), 's', .3)], *[[(a + .13*i, dict(mI=FM(i)), 's', .12)] for i in range(1, 12)],
              [(fi, dict(mI=mano((-.30, .96, .30), 'raiz', (.2, .7, .5), (1, 0, 0), 'pinza', codo=(-1, -.4, 0)), lengua=0, boca=0, c='orgullo', comis=(.9, .9), cab=(6, 0, 0)), 'r', .24), (fi + .5, dict(foto=TU, mD=bo(.190, .910, .555), cab=(0, 0, 8), mira=(0, 0), c='ilusion', comis=(1, 1)), 's', .4)],
              # nadie la toma: espera, espera... y se la lleva el caracol
              [(da - .3, dict(caracol=CAR(-1.15, .95, 90))), (da, dict(c='triste', comis=(-.3, -.3), mira=(8, 0), cab=(4, 10, 0)), 's', .3), (4.55, dict(caracol=CAR(-.52, .92, 60)), 'l', .85), (4.6, dict(c='sorpresa', mira=(-12, -14), cab=(16, -20, 0), comis=(0, 0)), 's', .16), (5.0, dict(c='emocion', comis=(1, 1))), (5.3, dict(foto=lugar('Caracol', (0, .19, .02), (-14, 0, 0), 1.0, arco=.10), mD=mano((-.20, .46, .56), 'raiz', (-.3, -.6, .6), (0, -1, 0), 'abierta', codo=(1, -.4, 0)), cad=(0, -.12, .05), cadg=(26, 0, 0), pec=(12, 0, 0), mI=lado('I', .42, .66, .1)), 's', .34), (5.5, dict(plumon=NADA, carcab=(-22, 20, 0))), (5.9, dict(car=(.03, 0, 0, 0))), (6.05, dict(car=(0, 0, 0, 0))), (6.2, dict(car=(.03, 0, 0, 0))), (6.38, dict(car=(0, 0, 0, 0)))], SALTITO(fi, 2))
    return dict(K=K, extra=lambda t, q: {'cola': (.2, .7*math.sin(t*(3 if t < 4.6 else 9)))}, fx=lambda t, C: une(golpe(0, t, fi - .05, (-.02, .82, .50), .5, gy=0), corazones_(t, 5.4, (-.45, .60, .90), .9, 3, .18), palabra_('FxAlerta', t, 4.6, (.35, 1.80, .1), .7, .4, gy=0)), pest=(.55, 3.5, 4.3))

@clip('Headbang_loop', 1.6)
def _(M):
    s = solea(-1, 99, .1, .28, .54)
    def ex(t, q):
        a = TAU*t/.4; b = TAU*t/1.6; o = s(t % 1.6, q); o['mD'] = [(1.0, TRASTE(.41 + .13*math.sin(b*2)))]; o['mI'] = [(1.0, RASG(1.1*math.cos(TAU*t/.2)))]
        o.update({'+cab': (24*math.cos(a), 0, 8*math.sin(b)), '+pec': (10*math.cos(a - .3), 0, 0), '+cadg': (4*math.cos(a - .5), 0, 3*math.sin(b)), '+cad': (.02*math.sin(b), -.04 - .025*math.cos(a), 0), 'cresta': .9, 'viento': 0.0, 'cola': (.6, .9*math.sin(a)), 'boca': 8 + 6*math.cos(a), 'late': 1.2, 'fbD': (22, 50 + 26*math.cos(TAU*t/.2)), 'fbI': (22, 50 - 26*math.cos(TAU*t/.2)), 'fcab': (14*math.cos(a), 0, 0), 'pI': [(1.0, pie(-.24, -.16, -40, 20*max(0, math.cos(a + 2))))]}); return o
    return dict(K=[(0, dict(c='rock', cadg=(6, 0, 0), cab=(6, 0, 0), pD=pie(.24, .16, 12)))], extra=ex, vive=0, fx=lambda t, C: melodia_(t, 1.6, (-.05, .9, .5), (0, 8), r=.8, alto=.9))

@clip('Se_peina', 8.0, (.9, 4.4, 5.6), base=LIBRE)
def _(M):
    ge, li, ca = M; ES = lugar('raiz', (-.345, 1.030, .560), (0, 150, 0), 1.35); EM = mano((-.350, .925, .555), 'raiz', (.8, .3, .3), (.3, 0, -1), 'agarra', codo=(-1, -.7, 0)); PC = lambda k: mano((.13 - .03*k, 1.50 + .07*math.sin(k*1.5), .16 - .15*k), 'Cabeza', (-.6, .5, -.3), (-.6, -.5, 0), 'pinza', codo=(1, .1, .2)); PEI = lugar('ManoD', (0, -.01, .05), (0, 90, 90), 1.2)
    K = une_k([(0, dict(gel=piso_(.36, .42, 0, s=1.6), c='astuto', comis=(.5, .5), mI=EM, espejo=ES, cresta=-.25, mira=(-10, 2), cab=(2, -10, 0))), (.5, dict(mD=mano((.36, .32, .42), 'mundo', (0, -1, .2), (-1, 0, 0), 'abierta', codo=(1, .1, -.4)), cad=(.03, -.13, .04), cadg=(22, 0, -8), pec=(12, 0, 0), cab=(16, 14, 0)), 's', .36), (ge, dict(mD=mano((.36, .20, .42), 'mundo', (0, -1, .2), (-1, 0, 0), 'garra', codo=(1, .1, -.4))), 's', .2), (1.05, dict(c='ilusion')), (1.4, dict(mD=PC(0), cad=(0, -.01, 0), cadg=(0, 0, 0), pec=(0, 0, 0), cab=(6, -10, 0)), 's', .36)],
              *[[(1.6 + .2*i, dict(mD=PC(i % 4)), 's', .18)] for i in range(8)], [(1.7, dict(c='sereno', comis=(.8, .8))), (2.0, dict(cresta=.4)), (3.1, dict(cresta=.6))], [(3.3, dict(mD=mano((.30, .64, -.06), 'raiz', (0, -1, -.2), (-1, 0, 0), 'pinza')), 's', .24), (3.32, dict(peine=PEI), 'p', .01), (3.6, dict(mD=PC(0)), 's', .24)], *[[(3.75 + .16*i, dict(mD=PC((i % 3)*1.4)), 's', .15)] for i in range(4)],
              [(li + .22, dict(mD=lado('D', .46, .80, .24)), 's', .42), (li, dict(cresta=1, c='orgullo', comis=(1, 1), cab=(-6, -10, 6)), 'r', .24), (4.9, dict(parp=(0, 1))), (5.15, dict(parp=0))],
              # y se le cae para el lado
              [(ca, dict(cresta=1)), (ca + .5, dict(cresta=-1), 'R', .5), (ca + .3, dict(mira=(-8, 20))), (ca + .55, dict(c='aburrido', comis=(-.2, -.2), mira=(-10, 2))), (6.6, dict(cach=(1.2, 1.2))), (6.75, dict(cach=(.8, .8), boca=8), 'a', .1), (6.8, dict(cresta=.8), 'r', .16), (7.05, dict(cresta=-.9), 'R', .4), (7.2, dict(boca=0, cach=(.92, .92))), (7.4, dict(c='verguenza', mira=(0, 0), cab=(4, 0, 10), comis=(.6, .6)))],
              [(ca + .1, dict(fant=1, fbD=(130, 0), fbI=(130, 0), fu=(0, 0, 0, 0))), (ca + .5, dict(fu=(-.01, 0, 0, -50), fant=-1)), (7.2, dict(fu=(0, 0, 0, 0), fcab=(0, 0, 0), fbD=(0, 0), fbI=(0, 0), fant=0))])
    return dict(K=K, extra=lambda t, q: {'cola': (.1, .7*math.sin(t*3.2))}, fx=lambda t, C: une(golpe(0, t, li, (.16, 1.72, .14), .6, gy=0), golpe(1, t, li + .16, (-.12, 1.82, .0), .5, gy=0), palabra_('FxFlop', t, ca + .12, (.40, 1.85, .05), .8, .6, gy=0), rubor(t, 7.2, 8.0), *[{f'FxBarro{i}': dict(p=C[0].espacio('ManoD')[1]((.01*i, .02, .03)), s=.5)} if ge < t < 1.5 + .4*i else {} for i in range(2)]), pest=(2.6,))

# ============================================================================== pelea
@clip('Golpe', .80)
def _(M): return dict(K=[(0, dict(c='serio')), (.05, dict(c='dolor', cab=(-18, 18, 0), pec=(-6, 0, 0), raiz=(0, 0, -.05), tw=16, ore=((44, 0), (44, 0)), cresta=.4, fu=(.03, 0, 0, 0), fbD=(140, 0), fbI=(140, 0)), 'd', .05), (.28, dict(c='enojo', fu=(0, 0, 0, 0))), (.74, dict(c='serio', cab=(2, 0, 0), pec=(4, 0, 0), raiz=(0, 0, 0), tw=-14, ore=((0, 0), (0, 0)), cresta=0, fbD=(0, 0), fbI=(0, 0)), 's', .38)], fx=lambda t, C: golpe(0, t, .03, (-.12, 1.10, .46), .9, gy=0))
@clip('Bloqueo', 2.4, (.20,))
def _(M):
    b = M[0]; CR = gui((.0, .92, .44), (.96, .28, 0), (.28, -.96, .05), a=.10); MI = mano((-.02, -.30, .02), 'Arma', (.3, 0, 1), (0, 1, .1), 'agarra', codo=(-1, -.5, 0)); CE = gui((-.02, .82, .36), (.90, .42, .06), (.42, -.9, .3), a=0)
    return dict(K=une_k([(0, dict(c='concentra')), (.15, dict(arma=CR, mD=TRASTE(.52), mI=MI, tw=0, cad=(0, -.09, -.02), cadg=(8, 0, 0), pec=(10, 0, 0), cab=(16, 0, 0), c='esfuerzo', parp=1, ore=((40, 0), (40, 0))), 'd', .13), (b + .06, dict(raiz=(0, 0, -.09)), 'd', .07), (.60, dict(parp=0, c='sorpresa', cab=(8, 0, 0))),
                 # lo primero es ver si se rayó
                 (.92, dict(arma=CE, cab=(22, 0, 0), mira=(-6, -14), c='miedo', cad=(0, -.03, 0), pec=(4, 0, 0)), 's', .26), (1.15, dict(mI=mano((.14, .10, .05), 'Arma', (.3, .8, 0), (0, 0, -1), 'plana', codo=(-1, -.4, .1))), 's', .2), (1.35, dict(mI=mano((.14, -.10, .05), 'Arma', (.3, .8, 0), (0, 0, -1), 'plana', codo=(-1, -.4, .1))), 's', .18), (1.55, dict(c='tierno', comis=(.8, .8)))], VUELVE(2.2, .4), [(2.1, dict(c='enojo', comis=(0, 0), mira=(0, 0), ore=((0, 0), (0, 0)))), (2.36, dict(c='serio', raiz=(0, 0, 0)))], ESCONDE(.14), BIEN(.9)), fx=lambda t, C: une(golpe(0, t, b, (-.02, .95, .56), 1.1, gy=0), palabra_('FxTon', t, b + .01, (.0, 1.92, .30), .9, .5, gy=0), corazones_(t, 1.6, (-.05, 1.10, .45), .8, 2, .16)))
@clip('Golpe_fuerte', 3.2, (.04, .60))
def _(M):
    h, s0 = M
    K = une_k([(0, dict(c='serio')), (.06, dict(c='dolor', cab=(-32, 18, 0), pec=(-16, 0, 0), cin=(-8, 0, 0), boca=18, ore=((50, 0), (50, 0)), cresta=.6), 'd', .06), (.32, dict(raiz=(0, .20, -.28), gir=(-30, 0, 0), arma=lugar('raiz', (.52, .95, .30), (20, 0, 60)), pD=pata((.18, .24, .26), (.1, .5, 1)), pI=pata((-.17, .18, .28), (-.1, .4, 1)), mD=mano((.46, 1.08, .26), 'raiz', (.3, .4, 1), (0, -1, 0), 'abierta'), mI=mano((-.46, 1.04, .26), 'raiz', (-.3, .4, 1), (0, -1, 0), 'abierta'), tw=0), 'd', .26), (.54, dict(cae=0), 'l'), (s0, dict(raiz=(0, -.34, -.55), gir=(-40, 0, 0), cae=1, bota=0, boca=0, c='equis', equis=0, parp=1, arma=lugar('piso', (.62, .040, -.20), (-86, 0, -40))), 'a', .26), (s0 + .08, dict(bota=.07), 'd', .08), (s0 + .19, dict(bota=0), 'a', .1), (s0 + .32, dict(gir=(-8, 0, 0), cin=(0, 0, 0), pec=(10, 0, 0), cab=(6, 0, 12), c='mareo', parp=0, cresta=-.5, pD=pata((.23, .12, .36), (.2, .4, 1), (0, -1, .4)), pI=pata((-.23, .12, .36), (-.2, .4, 1), (0, -1, .4)), mD=mano((.40, .30, -.14), 'raiz', (.3, -.2, -1), (0, -1, 0), 'plana'), mI=mano((-.40, .30, -.14), 'raiz', (-.3, -.2, -1), (0, -1, 0), 'plana')), 's', .24), (1.25, dict(cab=(6, 0, -14))), (1.55, dict(cab=(0, 24, 0), c='sorpresa', mira=(16, -8))), (1.62, dict(cae=1))],
              [(1.95, dict(cae=0, raiz=(0, -.16, -.40), gir=(0, 0, 0), cadg=(28, 0, 0), pD=pie(.19, -.22, 10), pI=pie(-.19, -.50, -20, 30), mD=mano((.50, .06, -.05), 'mundo', (0, -.2, 1), (0, -1, 0), 'agarra', codo=(1, 0, -.3)), c='enojo', mira=(0, 0)), 's', .28), (2.0, dict(cresta=1))], VUELVE(2.55, .42, 0, -.30), [(2.55, dict(arma=dict(TOCA, arco=.10)), 's', .42), (3.18, dict(jab(0, 0), c='serio', cresta=0, ore=((0, 0), (0, 0))), 's', .4)], [(.08, dict(fu=(.10, 0, 0, 0), fant=1, fbD=(150, 0), fbI=(150, 0))), (s0 + .1, dict(fu=(0, 0, 0, 0))), (1.3, dict(fbD=(130, 90), fbI=(0, 0), fant=0))], BIEN(2.2))
    return dict(K=K, fx=lambda t, C: une(golpe(0, t, h, (0, 1.10, .48), 1.5, gy=0), onda('danio', t, s0, 0, -.50, 1.0), palabra_('FxPlaf', t, s0, (.0, 1.0, .1), .0), aturdido(t, s0 + .3, 1.5, 'Cabeza', (0, 1.80, 0), .24)))
@clip('Aturdido_loop', 1.6, base=TOCANDO)
def _(M):
    def ex(t, q): a = TAU*t/1.6; return {'+cadg': (6*math.sin(a), 0, 7*math.cos(a)), '+pec': (4*math.sin(a + .6), 0, 5*math.cos(a + .6)), '+cab': (9*math.sin(a + 1.2), 0, 13*math.cos(a + 1.2)), '+cad': (.030*math.cos(a), 0, .020*math.sin(a)), 'fcab': (0, 0, 24*math.sin(a)), 'fu': (0, 0, 0, 14*math.cos(a)), 'mD': [(1.0, lado('D', .46, .56 + .02*math.sin(a), .10 + .05*math.sin(a), 'floja'))], 'mI': [(1.0, lado('I', .46, .56 + .02*math.cos(a), .16 + .05*math.cos(a), 'floja'))], 'cola': (-.25, .8*math.sin(a)), 'cresta': -.45 + .2*math.sin(a)}
    def gira(t, C):
        o = {}
        for i in range(5): a = TAU*(t/1.6 + i/5); o[f'FxGiro{i}'] = dict(p=V(math.sin(a)*.27, 1.80 + .022*math.sin(TAU*t/.8 + i*2), math.cos(a)*.27), en='Cabeza', gira=False, g=(0, 0, t*225 + 40*i), s=1.2)
        return o
    return dict(K=[(0, dict(c='mareo', cad=(0, -.05, 0), cadg=(8, 0, 0), boca=12, lengua=1, ore=((30, 24), (30, 24)), fant=-1))], extra=ex, fx=gira, vive=0)
@clip('Duerme_loop', 4.8, base=LIBRE)
def _(M):
    AC = dict(raiz=(0, -.42, 0), gir=(-90, 0, 0), cad=(0, 0, 0), cadg=(0, 0, 0), cae=1, bota=0, flojo=0, cab=(26, 16, 0), pD=pata((.20, .095, .05), (.45, .1, 1), (0, -1, 0), rod=(.4, .2, 1)), pI=pata((-.24, .30, .16), (-.2, -.5, 1), (0, -1, -.4), rod=(-.2, .8, 1)), mI=mano((-.10, .80, .33), 'raiz', (.8, -.3, 0), (0, 0, -1), 'suave', codo=(-1, -.2, .1)))
    def ex(t, q): a = TAU*t/4.8; r = math.sin(a); ro = pulso(t, .3, .7, 1.9, 2.3); return {'+aire': 2.2*r, '+pec': (-2.6*r, 0, 0), '+cab': (2.0*math.sin(a - .4), 0, 0), 'cach': (.90 + .22*max(0, -math.cos(a)),)*2, 'boca': 5 + 9*max(0, r), 'nariz': ro, 'late': 1.0*ro, 'cada': .1, 'lengua': .7, 'fu': (0, 0, 0, 70), 'fcab': (0, 0, 6*r), 'pI': [(1.0, pata((-.24, .30, .16 + .03*pulso(t, 3.2, 3.3, 3.4, 3.6)*math.sin(t*50)), (-.2, -.5, 1), (0, -1, -.4), rod=(-.2, .8, 1)))]}
    return dict(K=[(0, dict(AC, c='sereno', comis=(.5, .5), antifaz=lugar('Cabeza', (0, 0, 0)), ampli=lugar('piso', (0, Ro.AD + .01, -1.02), (-90, 0, 0)), arma=lugar('piso', (.58, .040, -.52), (-90, 0, 14)), mD=mano((-.02, .10, .06), 'Arma', (-.3, .9, .1), (0, 0, -1), 'suave', codo=(1, 0, .3)), cresta=-.6, fbD=(20, 0), fbI=(20, 0), fant=-1, ffeliz=1))], extra=ex, vive=0, fx=lambda t, C: zetas(t, 4.8, (.20, .75, -.75)))

@clip('Victoria', 11.2, (1.6, 3.2, 6.0, 8.0), base=TOCANDO)
def _(M):
    a, gr, si, ot = M; BR = lambda l, k=0: ld(l, mano((.560, 1.150 + .03*k, .160), 'raiz', (.7, .7, .2), (-.2, 0, 1), 'abierta', codo=(.9, -.5, -.2)))
    K = une_k([(0, dict(c='rock', cresta=1, boca=8)), (.1, dict(pD=pie(.250, .14, 16), pI=pie(-.255, -.14, -40)))], *[[(.4*i, dict(cab=(16, 0, 0)), 'a', .15), (.2 + .4*i, dict(cab=(-8, 0, 0)), 's', .18)] for i in range(1, 3)], [(1.12, dict(cad=(0, -.13, 0), cadg=(12, 0, 0)), 's', .2), (1.10, dict(raiz=(0, 0, 0)), 'l'), (1.36, dict(raiz=(0, .55, 0), cad=(0, 0, 0), cadg=(-4, 0, 0), pD=pata((.32, .30, .16), (.4, -.4, 1), (0, -1, -.2)), pI=pata((-.32, .30, .10), (-.4, -.4, 1), (0, -1, -.2))), 'd', .22), (a, dict(raiz=(0, 0, 0), cad=(0, -.13, 0), cadg=(12, 0, 0), pD=pie(.250, .14, 16), pI=pie(-.255, -.14, -40)), 'a', .2)], molino(a, .3), late_(a, 1.0, 1.8), [(a + .5, dict(cad=(0, -.03, 0), cadg=(0, 0, 0)))],
              # «¡gracias, gracias!»
              [(2.5, dict(mD=BR('D'), mI=BR('I'), c='feliz', comis=(1, 1), boca=14, cab=(-12, 0, 0), pec=(-4, 0, 0)), 'r', .34), (gr, dict(c='ilusion', boca=8)), (3.7, dict(mI=mano((.02, .74, .33), 'raiz', (.9, .1, .1), (0, .3, -1), 'plana', codo=(-1, -.3, 0)), mD=mano((.56, .80, -.10), 'raiz', (.8, 0, -.6), (0, 1, 0), 'plana'), cadg=(30, 0, 0), pec=(24, 0, 0), cab=(40, 0, 0), cad=(0, -.04, -.08), c='sereno', boca=0), 's', .4), (4.4, dict(cadg=(0, 0, 0), pec=(0, 0, 0), cab=(-4, 0, 0), cad=(0, -.01, 0), mD=BR('D'), mI=BR('I'), c='ilusion', comis=(1, 1)), 's', .4)],
              # silencio
              [(4.9, dict(mira=(16, 0), cab=(-2, 20, 0)), 's', .24), (5.4, dict(mira=(-16, 0), cab=(-2, -20, 0), comis=(.4, .4)), 's', .3), (si, dict(c='triste', mira=(0, -8), cab=(14, 0, 0), comis=(-.6, -.6), mD=lado('D'), mI=RASG(), cresta=-.9, cola=(-.6, 0), pec=(8, 0, 0)), 's', .5), (6.9, dict(c='llora', corrido=.6))],
              # llega su fan
              [(6.4, dict(caracol=CAR(-1.55, 1.30, 72))), (ot - .1, dict(caracol=CAR(-.72, .92, 34)), 'l', 1.5), (ot - .3, dict(cartel=-24)), (ot, dict(cartel=10, car=(.05, 0, 0, 0)), 'r', .2), (ot + .2, dict(car=(0, 0, 0, 0)))], *[[(ot + .4 + .4*i, dict(cartel=16*(-1)**i, car=(.05, 0, 0, 0)), 's', .2), (ot + .6 + .4*i, dict(car=(0, 0, 0, 0)), 'a', .18)] for i in range(6)], [(ot + .1, dict(c='sorpresa', mira=(-14, -14), cab=(16, -22, 0), ore=((-6, 20), (-6, 20))), 's', .12), (ot + .5, dict(c='emocion', comis=(1, 1), agua=1, ore=((0, 0), (0, 0)))), (ot + .75, dict(cresta=1, corrido=.3, cola=(.7, .5)), 'r', .3), (9.2, dict(c='feliz', mira=(0, 0), cab=(4, -10, 0), agua=0, mD=TRASTE(), pec=(0, 0, 0)), 's', .26)],
              molino(9.6, .3), late_(9.6, 1.4, 1.4), [(9.62, dict(c='rock', boca=14, comis=(1, 1)))], *[[(10.0 + .4*i, dict(cab=(16, -8, 0)), 'a', .15), (10.2 + .4*i, dict(cab=(-8, -8, 0)), 's', .18)] for i in range(3)], TOCAN(0, 1.6, .1), [(a, dict(plat=1.2), 'p', .02), (a + .8, dict(plat=0)), (6.2, dict(fant=-1, fcab=(16, 0, 0), fbD=(0, 0), fbI=(0, 0))), (ot + .2, dict(fant=1, fcab=(0, -30, 0), ffeliz=1)), (9.4, dict(fcab=(0, 0, 0)))], TOCAN(9.6, 11.1, .1))
    return dict(K=K, extra=lambda t, q: solea(9.75, 11.3)(t, q) or solea(.05, 1.0)(t, q), fx=lambda t, C: une(melodia(t, 0, 1.4, (0, .9, .5), (0, 6), .9, .8, 1.2), golpe(1, t, a, (-.05, .80, .62), 1.3, gy=0), palabra_('FxChan', t, a + .01, (0, 2.05, .3), 1.2, .7, gy=0), onda('empujado', t, a, 0, 0, 1.5, .5), palabra_('FxGracias', t, 2.56, (0, 2.05, .2), 1.25, 1.0, gy=0), lagrimas(t, 6.6, 8.0), nube_triste(t, 6.3, 8.1, (0, 2.1, .02)), corazones_(t, ot + .6, (0, 1.95, .2), 1.3, 4, .3), melodia(t, 9.6, 11.1, (0, .9, .5), (0, 10), 1.0, .9, 1.2)))
@clip('Saludo', 4.0, (.8, 2.4), base=TOCANDO)
def _(M):
    a, b = M
    K = une_k([(0, dict(c='serio')), (.5, dict(cab=(6, 0, 0)))], molino(a, .4), late_(a, .7, 1.0), [(a + .02, dict(c='rock', boca=14)), (1.50, dict(mI=CUERNOS('I')), 's', .42), (1.45, dict(cab=(-8, 0, 6), c='orgullo', comis=(1, 1), boca=0, cresta=1, tw=4), 'r', .28), (1.7, dict(lengua=1, boca=14)), (b - .2, dict(lengua=0, boca=0)), (b, dict(parp=(0, 1), cab=(-4, 0, 12)), 's', .12), (b + .35, dict(parp=0)), (3.0, dict(c='tierno', comis=(.9, .9))), (3.9, dict(TOCANDO, c='serio', comis=(0, 0), cresta=0), 's', .4)], [(1.5, dict(fbD=(160, 0), fbI=(160, 0), ffeliz=1, fant=1)), (3.4, dict(fbD=(0, 0), fbI=(0, 0), ffeliz=0, fant=0))])
    return dict(K=K, fx=lambda t, C: une(golpe(0, t, a, (-.05, .80, .62), 1.0, gy=0), palabra_('FxChan', t, a + .01, (0, 2.0, .3), .9, .6, gy=0), golpe(2, t, b + .02, (.20, 1.36, .30), .5, gy=0), melodia(t, a, 2.0, (0, .9, .5), (0, 6), .8, .7, 1.2)))
CAIDO = dict(raiz=(0, -.42, -.30), gir=(-90, 0, 0), cad=(0, 0, 0), cadg=(0, 0, 0), pec=(0, 0, 0), cin=(0, 0, 0), tw=0, cab=(8, 34, 0), flojo=0, cae=1, bota=0, mD=mano((.60, .92, -.13), 'raiz', (.8, .4, 0), (0, 0, 1), 'floja', codo=(1, -.2, -.3)), mI=mano((-.12, .76, .32), 'raiz', (.8, -.2, 0), (0, 0, -1), 'floja', codo=(-1, -.3, .1)), pD=pata((.25, .100, -.20), (.55, .05, 1), (0, -1, 0), rod=(.5, .2, 1)), pI=pata((-.24, .135, -.18), (-.45, .05, 1), (0, -1, 0), rod=(-.4, .2, 1)), arma=lugar('piso', (.86, .040, .10), (-88, 0, -30)))
@clip('Muerte', 8.0, (.05, 1.6, 2.4, 3.2), base=None)
def _(M):
    h, ro, ca, _f = M
    K = une_k([(0, dict(c='serio')), (.07, dict(c='dolor', cab=(-28, 16, 0), pec=(-14, 0, 0), boca=16, cresta=.6), 'd', .07), (.6, dict(jab(0, -.14), cad=(0, -.07, 0), cadg=(8, 0, 6), cab=(10, 0, -8), c='mareo', boca=4), 's', .3), (1.1, dict(cad=(0, -.05, 0), cadg=(4, 0, -5), cab=(6, 0, 8), c='triste'), 's', .4)],
              # el último acorde, y cae de rodillas
              rasgueo(ro, 1.2, False), late_(ro, .7, .7), [(ro + .02, dict(c='trance', cab=(-10, 0, 0))), (2.05, dict(HINCADO(-.215, -.14), cad=(0, 0, 0), cadg=(0, 0, 0), pec=(6, 0, 0), cab=(14, 0, 6), cresta=-.5, c='triste'), 'a', .28)],
              [(ca - .06, dict(cae=0, gir=(0, 0, 0)), 'l'), (ca + .08, dict(raiz=(0, .02, -.20)), 's', .16), (ca + .15, dict(pD=pata((.24, .14, .16), (.4, -.1, 1), (0, -1, -.1), rod=(.4, .3, 1)), pI=pata((-.24, .15, .14), (-.4, -.1, 1), (0, -1, -.1), rod=(-.4, .3, 1))), 's', .15), (ca + .34, dict(gir=CAIDO['gir'], raiz=CAIDO['raiz'], pD=CAIDO['pD'], pI=CAIDO['pI']), 'a', .21), (ca + .34, dict({k: v for k, v in CAIDO.items() if k not in ('raiz', 'gir', 'pD', 'pI')}), 'a', .42), (ca + .33, dict(cae=1), 's', .10), (ca + .36, dict(bota=0), 'l', .02), (ca + .44, dict(bota=.05), 'd', .08), (ca + .56, dict(bota=0), 'a', .1), (ca + .2, dict(c='equis', cresta=-1, boca=12, lengua=1), 's', .2)],
              # Fusa baja, le pone una rosa y le toca un último redoble
              [(3.7, dict(fu=(0, 0, 0, 0), fant=-1, fcab=(10, 0, 0))), (3.6, dict(fusa=None)), (4.1, dict(fusa=lugar('piso', (.06, .785, -.36), (0, 150, 0), 1.0, arco=.25)), 's', .5), (4.4, dict(fcab=(20, 0, 0), fceja=-1)), (4.5, dict(rosa=lugar('Fusa', (.07, .10, .06), (20, 0, -30), .8)), 'p', .02), (4.9, dict(fbD=(60, 60))), (5.4, dict(rosa=lugar('piso', (-.02, .865, -.56), (80, 0, 20), 1.0)), 's', .4), (5.6, dict(fbD=(0, 0))), (7.9, dict(fcab=(24, 0, 0)))], [(6.0 + .1*i, dict([('fbD', (22, 80 if i % 2 else 30)), ('fbI', (22, 30 if i % 2 else 80))]), 's', .09) for i in range(8)], [(6.9, dict(fbD=(0, 0), fbI=(0, 0)), 's', .2)])
    return dict(K=K, fx=lambda t, C: une(golpe(0, t, h, (0, 1.10, .48), 1.5, gy=0), melodia(t, ro, 2.2, (0, .9, .4), (0, 3), .4, .7, 1.2), onda('danio', t, 2.05, 0, -.14, .8), onda('danio', t, ca + .34, 0, -.70, 1.1), humito(t, 3.0, 8.0, 'Ampli', (0, Ro.AH*.6, .02), 1.0)))
@clip('Derrotado_loop', 3.2)
def _(M):
    def ex(t, q): a = TAU*t/3.2; return {'+aire': 1.2*math.sin(a), 'fcab': (18 + 4*math.sin(a), 0, 8*math.sin(a)), 'fant': -1.0, 'fbD': (22, 40 + 30*pulso(t, 1.6, 1.66, 1.72, 1.9)), 'lengua': 1.0}
    def fx(t, C):
        o = {}
        for i in range(3): v = (t/3.2*2 + i/3) % 1.0; o[f'FxHumo{i}'] = dict(p=V(.20 + .05*math.sin(v*6 + i), .10 + .5*v, -1.0), g=(v*60, 40*i, 0), s=(.45 + 1.0*v)*(1 - v**3))
        return o
    return dict(K=[(0, dict(CAIDO, c='equis', cresta=-1, boca=12, lengua=1, fusa=lugar('piso', (.06, .785, -.36), (0, 150, 0)), rosa=lugar('piso', (-.02, .865, -.56), (80, 0, 20)), fceja=-1))], extra=ex, vive=0, fx=fx)

# ------------------------------------------------------------------------------ armar
def recluta():
    """El rival de práctica, con tapones de algodón en las orejas: ya sabe quién toca hoy."""
    import recluta as Q; m = Q.construir(); H = rgb('#fffaf0')
    for s, l in ((1, 'D'), (-1, 'I')): c = Q.cara_(s*96, 2, .012); m.pieza('Algodon' + l, c, 'Cabeza'); [m.gema(c + V(s*x, y, z), X*s, r, .030, H, 'Tela', n=8) for x, y, z, r in ((.006, 0, 0, .030), (.014, .012, .012, .018), (.014, -.010, -.008, .018))]
    return Q.montar(m)
def clips(solo=None):
    out = []
    for n, (T, f, b) in CLIPS.items():
        if solo and n not in solo: continue
        d = f(MARCAS[n]); ex = d.get('extra'); p = actuar(L, d['K'], ex, d.get('fx'), d.get('base', b), pestañea=d.get('pest', ()), vive=d.get('vive', 1.0)); out.append(Clip(n, T, p))
    return out
def todos(solo=None): import rockero_ataques as A; return clips(solo) + A.clips(solo)
def animar(m, solo=None):
    mr = recluta(); hornear(m, mr, todos(solo)); return mr
def estados():
    """Los segundos en que pega cada cosa, para el video y el sonido."""
    from rockero_ataques import IMP; import rockero_ataques2; return dict(MARCAS, **IMP)
