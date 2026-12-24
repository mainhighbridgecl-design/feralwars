"""Clips del Zorrillo Granadero: esperas, paseos y emociones. Los ataques están en zorrillo_ataques.py y zorrillo_ataques2.py."""
import math
import numpy as np
from marcial import *
import zorrillo_cuerpo as L
from zorrillo_cuerpo import APUNTA, LISTA, CUELGA, EMP, FORE, NADA, NADAP, LOMO
from zorrillo_fx import *
from zorrillo_ataques import zor, tiro, arm, SALTITO, ESCONDE, BIEN, une_k, meche, SOLA, ZURDA, DIENTES, PALMA, BOCARRIBA

CLIPS, MARCAS = {}, {}
def clip(nombre, T, marcas=(), base=None):
    def dec(f): CLIPS[nombre] = (T, f, base); MARCAS[nombre] = tuple(marcas); return f
    return dec

from zorrillo_ataques import BOCABAJO, VUELVE, grito
from zorrillo import grande, KC
# ------------------------------------------------------------------------------ manos y posturas de siempre
def ld(l, q): return ref(l, q)
def lado(l, x=.285, y=.440, z=.050, pose='suave'): return ld(l, mano((x, y, z), 'raiz', (.10, -1, .22), (-1, 0, .1), pose, codo=(.8, -.2, -.7)))
def cara_(l, x=.115, y=.930, z=.330, d=(-.45, .85, .1), n=(-.2, 0, -1), pose='suave'): return ld(l, mano((x, y, z), 'Cabeza', d, n, pose, codo=(1, -.6, .1)))
def venia(l='D'): return ld(l, mano((.235, 1.175, .175), 'Cabeza', (-.78, .55, .22), (0, -.55, .55), 'plana', codo=(1, .1, .1)))
def espalda(l): return ld(l, mano((.050, .470, -.250), 'Cadera', (-.85, -.35, 0), (.1, .1, -1), 'suave', codo=(1, .1, -.6)))
PARADO = dict(raiz=(0, 0, 0), gir=(0, 0, 0), cad=(0, -.012, 0), cadg=(0, 0, 0), cin=(0, 0, 0), pec=(0, 0, 0), tw=0.0, cab=(0, 0, 0), pD=pie(.122, .012, 14), pI=pie(-.122, .012, -14), arma=CUELGA, mD=lado('D'), mI=lado('I'))
DESC = dict(PARADO, arma=LISTA, mD=EMP, mI=FORE)
SENTADO = dict(raiz=(0, -.300, -.05), cad=(0, 0, 0), cadg=(-6, 0, 0), pec=(10, 0, 0), pD=pie(.190, .260, 24, -26), pI=pie(-.190, .260, -24, -26))
BANCO = dict(raiz=(0, -.150, 0), cad=(0, 0, 0), cadg=(-2, 0, 0), pec=(6, 0, 0), pD=pie(.150, .230, 14), pI=pie(-.150, .230, -14))
NARIZ = tuple(grande(V(0, .930, .330)))
def ojos(t, *K):
    """Miradas que saltan de un punto a otro."""
    v = K[0][1]
    for a, b in zip(K, K[1:]):
        if t >= b[0]: u = lim((t - b[0])/.07); v = tuple(np.array(a[1], float)*(1 - u) + np.array(b[1], float)*u)
    return v
def piso_(x, z, yaw=0, y=0, g=None, s=1.0, arco=0.0): return lugar('piso', (x, y, z), g or (0, yaw, 0), s, arco=arco)
def huele(t0, t1): return [(t0, dict(nariz=1), 's', .08), (t1, dict(nariz=1)), (t1 + .1, dict(nariz=0), 's', .1)]
def llora_(t0, t1): return [(t0, dict(agua=1), 's', .3), (t1, dict(agua=0), 's', .2)]

# ============================================================================== estar y moverse
@clip('Idle_loop', 5.2, base=DESC)
def _(M):
    T = 5.2
    def ex(t, q):
        a = TAU*t/T; r = TAU*t/2.6; m = ojos(t, (0, (0, 0)), (1.0, (-17, 1)), (2.0, (15, 0)), (2.9, (0, -14)), (3.9, (0, 0))); o = pulso(t, .9, .98, 1.15, 1.25); o2 = pulso(t, 3.9, 3.98, 4.1, 4.2); hu = pulso(t, 2.95, 3.05, 3.55, 3.7); d = pulso(t, 4.25, 4.35, 4.8, 4.95)
        return {'mira': m, 'nariz': hu, 'ore': ((28*o + 4*math.sin(a), 8*o), (28*o2 + 4*math.sin(a + 1), 8*o2)), 'cola': (.10*math.sin(a), .5*math.sin(a + .6), 0), 'mcab': (-14*pulso(t, 2.9, 3.0, 3.7, 3.8), 40*pulso(t, 1.0, 1.1, 1.8, 1.9) - 40*pulso(t, 2.0, 2.1, 2.7, 2.8), 14*pulso(t, 3.0, 3.1, 3.7, 3.8)), 'me': (.012*abs(math.sin(TAU*t/.65)), 0, 0, 4*math.sin(r)), 'mbD': (80*d, 40*d*math.sin(t*22)), 'mbI': (10 + 10*math.sin(r), 0), 'comis': (.35*pulso(t, 3.9, 4.1, 4.9, 5.1), .35*pulso(t, 3.9, 4.1, 4.9, 5.1)),
                '+aire': .9*math.sin(r), '+cad': (.013*math.sin(a), -.003 + .004*math.sin(r), 0), '+cadg': (0, 0, 2.0*math.sin(a)), '+pec': (-1.2*math.sin(r) + 5*hu, 0, -1.6*math.sin(a)), '+cab': (1.2*math.sin(r - .5) + 13*hu, -12*pulso(t, 1.05, 1.4, 1.8, 2.05) + 13*pulso(t, 2.0, 2.3, 2.75, 2.95), 0), 'tam': 60*sube(t, 4.3, 4.55) - 60*sube(t, 4.3, 4.55)}
    return dict(K=[(0, dict(c='normal'))], extra=ex, vive=0, pest=(.55, 2.82, 4.75))

@clip('Guardia_loop', 1.3)
def _(M):
    def ex(t, q): a = TAU*t/.65; b = TAU*t/1.3; return {'+cad': (.010*math.sin(b), -.012 + .012*math.cos(a), 0), '+tw': 2.5*math.sin(b), '+aire': .7*math.sin(b), '+arma': 0, '+cab': (1.2*math.sin(a), 0, 0), 'mira': (4*math.sin(b), 0), 'cola': (.18 + .08*math.sin(b), .3*math.sin(b), 0), 'me': (.006*math.cos(a), 0, 0, 0), 'mbD': (100, 60 + 8*math.sin(a)), 'mbI': (100, 60 - 8*math.sin(a))}
    f = lambda t, q: {k: v for k, v in ex(t, q).items() if k != '+arma'}
    return dict(K=[(0, dict(c='concentra'))], extra=lambda t, q: dict(f(t, q), arma=[(1.0, arm(0, .004*math.sin(TAU*t/.65), 0))]), vive=0)

def _paso(t, T, f, L_, h, x, yaw, st=.6, tal=26, y0=0.0):
    """Un pie que apoya, empuja con la punta y vuela hacia adelante. L_ negativo = camina hacia atrás."""
    u = (t/T + f) % 1.0
    if u < st: v = u/st; return pie(x, L_*(.5 - v), yaw, -10*max(0, 1 - v/.16) + tal*max(0, (v - .62)/.38)**1.4, y0)
    v = (u - st)/(1 - st); return pie(x, -L_*.5 + L_*(v*v*(3 - 2*v)), yaw, tal*(1 - v)**1.3*1.1 - 10*max(0, (v - .7)/.3), y0 + h*math.sin(math.pi*v)**.8)
def _marcha(T, L_, h, st, x=.105, yaw=8, tal=26, bob=.016, incl=4, tws=10, arma_=None):
    """Paso con el arma en las manos: el tronco se balancea y el arma lo sigue."""
    def ex(t, q):
        a = TAU*t/T; o = dict(pD=[(1.0, _paso(t, T, 0, L_, h, x, yaw, st, tal))], pI=[(1.0, _paso(t, T, .5, L_, h, -x, -yaw, st, tal))]); o.update({'+tw': -tws*math.cos(a - .25), '+cad': (.014*math.sin(a + .3), -bob*math.cos(2*a + .5), 0), '+cadg': (incl, 0, 3.0*math.sin(a + .3)), '+pec': (0, 0, -2.4*math.sin(a + .3)), '+cab': (1.5*math.cos(2*a), 0, 0), 'me': (.012*abs(math.sin(a + .4)), 0, 0, 8*math.sin(a)), 'cola': (.05*math.cos(2*a), .8*math.sin(a - .5), 0)}); return o
    return ex
@clip('Caminar_loop', .84, base=DESC)
def _(M): f = _marcha(.84, .34, .075, .60); return dict(K=[(0, dict(c='serio', cad=(0, -.028, 0), mfeliz=1))], extra=lambda t, q: dict(f(t, q), mbD=(30 + 30*math.sin(TAU*t/.84), 40), mbI=(30 - 30*math.sin(TAU*t/.84), 40)), vive=0)
@clip('Correr_loop', .50, base=DESC)
def _(M): f = _marcha(.50, .52, .14, .42, tal=46, bob=.028, incl=16, tws=16); return dict(K=[(0, dict(c='alerta', cad=(0, -.045, 0), pec=(6, 0, 0), cab=(-8, 0, 0), ore=((40, 0), (40, 0)), viento=1.3, mant=-.6, mbD=(150, 30), mbI=(150, 30)))], extra=lambda t, q: dict(f(t, q), raiz=(0, .028*max(0, math.cos(2*TAU*t/.50 + 2.6)), 0), cola=(-.12, .5*math.sin(TAU*t/.50), 0)), vive=0)
@clip('Retirada_loop', .76)
def _(M):
    f = _marcha(.76, -.30, .065, .58, x=.115, yaw=12, tal=14, bob=.014, incl=-3, tws=3)
    return dict(K=[(0, dict(c='alerta', cad=(0, -.045, -.02), tw=30))], extra=lambda t, q: dict(f(t, q), arma=[(1.0, arm(0, .006*math.sin(TAU*t/.38), 0))], mira=(10*math.sin(TAU*t/.76), 0)), vive=0)

# ============================================================================== personalidad
@clip('Te_vio', 2.8, (.50, 1.50), base=DESC)
def _(M):
    a, b = M
    K = [(0, dict(c='aburrido')), (.20, dict(cab=(10, 0, 8)), 's'), (a - .10, dict(ore=((-6, 20), (-6, 20)), nariz=1)), (a, dict(c='sorpresa', cab=(-8, 0, 0), raiz=(0, .05, 0), pelu=1, nariz=0), 'r', .10), (a + .05, dict(cola=(.7, 0, 0)), 's', .3), (a + .14, dict(raiz=(0, 0, 0)), 'a', .1), (a + .5, dict(c='alerta', cola=(.5, 0, 0), pelu=.3, ore=((0, 0), (0, 0)))), (1.10, dict(arma=lugar('raiz', (.02, .62, .30), (-30, -60, 0)), cab=(12, 0, 0), mira=(0, -16), c='concentra'), 's', .3),
         (1.26, dict(mI=mano((-.020, -.060, .150), 'Arma', (.7, 0, .6), (.1, 1, 0), 'suave', codo=(-.8, -.6, .1))), 's', .14), (1.30, dict(tam=0)), (b, dict(tam=720), 'd', .22), (b + .02, dict(mI=mano((-.060, -.110, .150), 'Arma', (.7, 0, .6), (.1, 1, 0), 'abierta', codo=(-.8, -.6, .1))), 'd', .10)] + VUELVE(1.96, .32) + [(1.80, dict(c='enojo', mira=(0, 0))), (2.02, dict(cola=(.15, 0, 0), pelu=0)), (2.2, dict(c='astuto', comis=(.8, .2))), (2.75, dict(c='serio', comis=(0, 0)))]
    K += meche((a, dict(me=(.06, 0, 0, 0), mant=1, mbD=(130, 0), mbI=(130, 0)), 'd', .1), (a + .16, dict(me=(0, 0, 0, 0)), 'a', .12), (a + .4, dict(mbD=(100, 80), mbI=(0, 0))), (1.8, dict(mbD=(100, 80))), (2.2, dict(mbD=(0, 0), mant=0)))
    return dict(K=K, fx=lambda t, C: une(palabra_('FxAlerta', t, a, (-.05, 1.68, .05), 1.2, .55, gy=0), aro_(t, b, C)))
def aro_(t, t0, C): return golpe(0, t, t0, boca(C), .5, gy=0)

@clip('Se_bana', 7.6, (.70, 3.30, 4.35, 6.10), base=PARADO)
def _(M):
    s0, h1, f2, h2 = M; CA = piso_(.56, .06, -14, .010); base_ = dict(casco=CA, ducha=piso_(0, -.02), arma=piso_(.62, -.34, 0, .20, (0, 60, 84)), patito=piso_(-.30, .30, 40, s=1.5))
    E = lambda x, y, z: lugar('ManoD', (0, -.018, .030), (90, 0, 0), 1.1); res = lambda p, d=(-.8, 0, .3), n=(0, 0, -1): mano(p, 'raiz', d, n, 'agarra', codo=(1, -.4, 0)); BI = mano((-.390, .650, .260), 'raiz', (-.5, .1, 1), (1, .3, 0), 'suave', codo=(-1, -.6, 0)); AL = mano((-.280, 1.160, .020), 'raiz', (.2, 1, 0), (1, 0, 0), 'floja', codo=(-1, .4, 0))
    K = une_k([(0, dict(base_, esponja=E(0, 0, 0), c='sereno', comis=(.8, .8), mI=BI, mD=res((-.22, .66, .24))))], *[[(.24 + .24*i, dict(mD=res((-.24 - .09*(i % 2), .62 + .03*(i % 2), .22 + .06*(i % 2))), cadg=(0, 0, 4*(-1)**(i//2)), boca=9*(i % 2), cab=(-10, 0, 9*(-1)**(i//2))), 's', .22)] for i in range(8)], [(2.40, dict(mI=AL, boca=0), 's', .3)], *[[(2.50 + .18*i, dict(mD=res((-.10, .56 + .07*(i % 2), .20), (-1, 0, .1), (-.4, 0, -1))), 's', .16)] for i in range(4)],
              [(h1, dict(mI=AL, mD=lado('D', .30, .50, .16), cab=(16, -40, 24), pec=(8, 0, -8), c='alerta'), 's', .28)], huele(h1 + .02, h1 + .42), [(h1 + .55, dict(c='asco', cab=(-4, 14, -10), lengua=.6, boca=10), 'r', .14), (h1 + .9, dict(lengua=0, boca=0, c='esfuerzo', cab=(6, 0, 0)))], *[[(f2 + .10*i, dict(mD=res(((-.16, .60, .24), (-.10, .74, .24), (.05, .52, .26), (-.20, .50, .22))[i % 4]), cadg=(0, 0, 3*(-1)**(i//2))), 's', .09)] for i in range(14)], [(f2 + 1.42, dict(cadg=(0, 0, 0)))],
              [(h2, dict(mI=AL, cab=(16, -40, 24), pec=(8, 0, -8), mD=lado('D', .30, .50, .16), c='ilusion'), 's', .24)], huele(h2 + .02, h2 + .36), [(h2 + .44, dict(c='aburrido', cab=(0, 0, 0), pec=(0, 0, 0))), (h2 + .62, dict(mD=ld('D', mano((.330, .640, .240), 'raiz', (.8, .1, .4), (0, 1, .2), 'abierta', codo=(.8, -.8, -.2))), mI=ld('I', mano((.330, .640, .240), 'raiz', (.8, .1, .4), (0, 1, .2), 'abierta', codo=(.8, -.8, -.2))), cad=(0, .012, 0), cab=(-2, 0, 14), comis=(-.3, -.3)), 'r', .22), (7.1, dict(c='tierno', comis=(.7, .7), cab=(0, 0, 8), cad=(0, -.012, 0)))],
              meche((.3, dict(mfeliz=1)), *SALTITO(.8, 6, .03), (h1 + .55, dict(mfeliz=0, mant=-1, mcab=(0, 0, 20))), (f2, dict(mant=0, mcab=(0, 0, 0))), (h2 + .55, dict(me=(0, 0, 0, 90), mant=-1), 'a', .16), (7.5, dict(me=(0, 0, 0, 90)))))
    return dict(K=K, extra=lambda t, q: {'cola': (.12*math.sin(t*2.4), 1.2*math.sin(t*2.4 + 1), 0), 'flor': 1.0}, fx=lambda t, C: une(notas(t, .3, 2.5, (.34, 1.25, .30)), palabra_('FxPuaj', t, h1 + .56, (.40, 1.42, .10), .9, .8, gy=0), corazones_(t, 7.0, (-.30, .22, .30), .55, 2, .1)))

@clip('Colonia', 5.8, (1.0, 1.42, 1.90, 2.95, 3.55), base=PARADO)
def _(M):
    a, b, d, w, me_ = M; EN = lugar('ManoD', (0, -.028, .022), (0, 180, 0), 1.0); bo = lambda p, dd, n: mano(p, 'raiz', dd, n, 'agarra', codo=(1, -.5, -.1))
    K = une_k([(0, dict(c='astuto', comis=(.6, .6))), (.24, dict(mD=mano((.262, .440, .060), 'raiz', (0, -1, .1), (-1, 0, 0), 'agarra')), 's', .22), (.25, dict(colonia=EN), 'p', .01), (.60, dict(mD=bo((.180, .800, .400), (-.3, .9, .3), (-1, 0, -.2)), cab=(4, -10, 6), c='ilusion'), 's', .28)],
              [(a - .05, dict(mD=bo((.300, .840, .230), (-.4, .9, 0), (-1, 0, -.2)), cab=(-14, -24, -10), c='sereno'), 's', .22), (a + .03, dict(cad=(0, -.022, 0)), 'd', .05), (a + .16, dict(cad=(0, -.012, 0))), (b - .05, dict(mD=bo((-.160, .820, .390), (-.5, .8, .2), (-.3, 0, -1)), cab=(-14, 24, 10)), 's', .24), (b + .03, dict(cad=(0, -.022, 0)), 'd', .05), (b + .16, dict(cad=(0, -.012, 0))), (d - .06, dict(mI=mano((-.280, 1.160, .020), 'raiz', (.2, 1, 0), (1, 0, 0), 'floja', codo=(-1, .4, 0)), mD=bo((.010, .600, .320), (-.8, .3, .3), (-.3, 0, -1)), cab=(6, -18, 10)), 's', .28)], *[[(d + .16*i, dict(cad=(0, -.022, 0)), 'd', .04), (d + .10 + .16*i, dict(cad=(0, -.012, 0)))] for i in range(3)],
              [(2.55, dict(mI=lado('I'), mD=lado('D', .33, .56, .16), cab=(-10, 0, 0), pec=(-6, 0, 0), c='orgullo', comis=(.8, .8)), 's', .26)], huele(2.60, 2.95), [(w, dict(flor=1)), (w + .55, dict(flor=0), 's', .55), (me_, dict(me=(0, 0, 0, 0))), (me_ + .20, dict(me=(0, 0, 0, 96), mant=-1), 'a', .2), (me_ + .10, dict(c='alerta', cab=(-14, -10, 0), mira=(-10, 22))), (me_ + .34, dict(c='sorpresa', mira=(-12, 24), comis=(-.3, -.3)), 'r', .1), (me_ + .60, dict(mira=(12, 0), cab=(0, 0, 0))), (me_ + .85, dict(mira=(-12, 0)))],
              [(4.55, dict(mD=espalda('D'), c='verguenza', cab=(4, 14, 8), mira=(14, 4), comis=(.7, .7)), 's', .3), (4.56, dict(colonia=NADA), 'p', .01), (5.7, dict(cab=(4, 14, 4)))])
    return dict(K=K, fx=lambda t, C: une(rubor(t, 4.4, 5.8), moscas(t, .0, w, 'Cabeza', (0, 1.25, 0), .32, 2), sudor(t, 4.5, 5.5), palabra_('FxFlop', t, me_ + .16, (.30, 1.50, .05), .8, .6, gy=0)))

@clip('Puesto_guardado', 11.0, (1.35, 6.75, 7.70), base=PARADO)
def _(M):
    ca, lle, ab = M; Zm = .47; ME = lambda x, z, y=.322, yaw=0, **k: lugar('piso', (x, y, Zm + z), (0, yaw, 0), **k); BA = dict(BANCO, mesa=ME(0, 0, 0), banca=piso_(0, -.03), plato=ME(-.15, .03), arma=piso_(-.62, .02, 0, .20, (0, -60, 84)), casco=None)
    AP = lambda l, x=.17, y=.345, z=.34: ld(l, mano((x, y, z), 'mundo', (-.3, 0, 1), (0, -1, 0), 'plana', codo=(1, -.3, -.4))); CO = lambda l: ld(l, mano((.115, .790, .300), 'Cabeza', (-.3, 1, 0), (-.2, .2, -1), 'puno', codo=(.6, -1, .2)))
    PO0, PO1 = ME(1.5, .1, 0, -90, s=1.55), ME(.175, -.045, yaw=-26, s=1.55); mask = lambda s: (s.pos['Pollo'] + s.W['Pollo'] @ V(0, .098, .052)*s.S['Pollo'], s.W['Pollo'], .98 if s.S['Pollo'][0] > .1 else .002)
    K = une_k([(0, dict(BA, c='ilusion', comis=(.6, .6), mD=lado('D', .25, .40, .20), mI=AP('I'), cola=(0, .4, 0))), (.45, dict(mD=mano((.245, .420, .330), 'mundo', (-.2, -.4, 1), (-1, 0, 0), 'pinza')), 's', .3), (.46, dict(cartel=lugar('ManoD', (0, -.035, .035), (0, -90, 0))), 'p', .01), (ca, dict(mD=mano((.300, .395, Zm + .10), 'mundo', (-.2, -.5, 1), (-1, 0, 0), 'pinza')), 's', .5), (ca + .01, dict(cartel=ME(.325, .130, yaw=10)), 'p', .02), (ca + .5, dict(mD=AP('D'), c='feliz', cab=(0, 0, 6)), 's', .34), (.44, dict(plato2=ME(.165, .085)))],
              [(2.3, dict(c='alerta', mira=(18, 0), cab=(0, 26, 0), comis=(.2, .2)), 's', .3), (3.0, dict(mira=(-18, 0), cab=(0, -28, 0)), 's', .34), (3.7, dict(mira=(0, -10), cab=(6, 0, 0), c='normal', comis=(0, 0)), 's', .34), (4.2, dict(c='triste', cab=(16, 0, 10), mD=CO('D'), mI=CO('I'), pec=(16, 0, 0), comis=(-.5, -.5), cola=(-.35, 0, 0)), 's', .5), (4.5, dict(flor=1)), (5.6, dict(flor=.35), 's', 1.0), (5.2, dict(cach=(1.15, 1.15))), (5.55, dict(cach=(.82, .82), pec=(22, 0, 0)), 's', .3), (5.0, dict(mira=(0, -16)))],
              [(lle - .55, dict(pollo=PO0, pcasco=0, palD=(0, 0), palI=(0, 0))), (lle - .54, dict(mascarita=mask))], *[[(lle - .55 + .18*i, dict(pollo=ME(1.5 - .33*i, .1, 0, -90, s=1.55, arco=.10)), 'l', .18)] for i in range(1, 4)], [(lle, dict(pollo=dict(PO1, arco=.30)), 'l', .28), (lle + .02, dict(palD=(100, 0), palI=(100, 0))), (lle + .20, dict(palD=(0, 0), palI=(0, 0))), (lle - .1, dict(ore=((0, 0), (0, 0)))), (lle, dict(ore=((-8, 26), (0, 0)))), (lle + .12, dict(c='alerta', mira=(22, -14), cab=(12, 20, 0), flor=.35), 's', .12), (lle + .42, dict(c='sorpresa', mira=(20, -16), pec=(6, 0, 0), mD=AP('D', .30, z=.30), mI=AP('I'), cab=(8, 24, 0)), 'r', .16)],
              [(lle + .30, dict(palD=(80, 60))), (lle + .85, dict(palD=(80, 60))), (lle + 1.0, dict(palD=(0, 0))), (ab, dict(c='emocion', comis=(.6, .6), cab=(10, 24, 10), cola=(.1, .8, 0)), 's', .3), (ab + .5, dict(flor=1), 'r', .5), (ab + 1.0, dict(c='llora', comis=(1, 1), boca=6, mI=ld('I', mano((.080, .840, .330), 'Cabeza', (-.6, .6, .1), (-.2, 0, -1), 'suave', codo=(1, -.6, .1)))), 's', .4), (9.5, dict(boca=0, c='tierno', comis=(1, 1), mI=AP('I'), cab=(8, 24, 14)), 's', .4), (9.2, dict(pcab=(0, 0, 0), pfeliz=0)), (9.4, dict(pcab=(-10, -20, 0), pfeliz=1), 's', .2)],
              *[[(9.7 + .2*i, dict(raiz=(0, -.150 + .012*(i % 2), 0), cab=(8, 24, 14 - 6*(i % 2))))] for i in range(6)], meche((1.6, dict(mfeliz=1)), (3.6, dict(mfeliz=0)), (4.6, dict(mant=-1, mcab=(16, 0, 0))), (lle + .4, dict(mant=0, mcab=(0, 30, 0))), *SALTITO(ab + .2, 7)))
    return dict(K=K, fx=lambda t, C: une(nube_triste(t, 4.7, lle + .1, (0, 1.50, .02)), corazones_(t, ab + .35, (.10, 1.30, .30), 1.8, 4, .25), lagrimas(t, ab + .8, 9.4, 1.0), rubor(t, ab + .3, 10.9)), pest=(.8, 1.7, 3.35, 4.0, 5.3, 10.2))

@clip('La_foto', 7.4, (1.0, 3.55), base=PARADO)
def _(M):
    a, g = M; mia = lugar('raiz', (0, .700, .375), (-32, 180, 0), 1.25); tuya = lugar('raiz', (.02, .690, .420), (-6, 0, -5), 1.25); bo = lambda l, x=.150, y=.690, z=.370: ld(l, mano((x, y, z), 'raiz', (-.4, .5, .6), (-1, 0, .1), 'pinza', codo=(1, -.7, -.1)))
    K = une_k([(0, dict(c='normal')), (.40, dict(mD=mano((-.080, .610, .235), 'Pecho', (-.8, -.5, 0), (0, 0, -1), 'pinza', codo=(1, -.3, 0)), cab=(18, -14, 0), mira=(-6, -14)), 's', .34), (.42, dict(foto=lugar('raiz', (-.07, .60, .24), (0, 180, 0), .3))), (a, dict(foto=mia, mD=bo('D'), mI=bo('I'), cab=(18, 0, 0), mira=(0, -14), c='tierno', comis=(.5, .5)), 's', .45)], [(1.9, dict(c='tierno', cab=(18, 6, 4), mira=(6, -14))), (2.4, dict(c='triste', cab=(20, -8, -6), mira=(-8, -16), comis=(-.4, -.4), cola=(-.3, 0, 0)), 's', .4), (3.0, dict(flor=1)), (3.3, dict(flor=.5))],
              [(g, dict(foto=tuya, mD=bo('D', .170, .690, .415), mI=lado('I', .30, .52, .20), cab=(2, 0, 8), mira=(0, 0), c='verguenza', comis=(.3, .3)), 's', .42), (g + .45, dict(mI=mano((-.150, .705, .455), 'raiz', (.9, -.15, -.1), (0, 0, -1), 'apunta', codo=(-1, -.5, .2))), 's', .28), *[(g + .60 + .16*i, dict(mI=mano((-.150 + .014*(i % 2), .705, .455), 'raiz', (.9, -.15, -.1), (0, 0, -1), 'apunta', codo=(-1, -.5, .2)))) for i in range(5)], (g + 1.5, dict(c='triste', mira=(0, -12), cab=(12, 0, 10)), 's', .3)],
              [(5.3, dict(mechita=None)), (5.62, dict(mechita=lugar('Cabeza', (-.215, .905, .215), (0, 40, 0), 1.0, arco=.10)), 's', .30), (5.72, dict(mbD=(120, 60), mbI=(120, 60), mfeliz=1, mcab=(0, 0, 16))), (5.85, dict(c='sorpresa', mira=(-18, 0)), 'r', .1), (6.2, dict(c='feliz', comis=(1, 1), cab=(4, 0, -12), foto=lugar('raiz', (.03, .640, .310), (-10, 0, 0), 1.25), mD=mano((.120, .640, .325), 'raiz', (-.9, .2, .1), (0, 0, -1), 'plana', codo=(1, -.5, 0)), mI=mano((-.060, .600, .325), 'raiz', (.9, .2, .1), (0, 0, -1), 'plana', codo=(-1, -.5, 0)), flor=1), 's', .34), (6.6, dict(cab=(4, 0, -8))), (7.2, dict(cab=(4, 0, -14)))], meche((2.4, dict(mcab=(24, 0, 0))), (3.2, dict(mant=-1)), (5.3, dict(mant=0, mcab=(0, 0, 0)))))
    return dict(K=K, fx=lambda t, C: une(lagrimas(t, 4.9, 6.1, .9), corazones_(t, 6.1, (-.10, 1.45, .20), 1.2)), pest=(.7, 2.2, 4.3))

@clip('Limpia_a_Margarita', 5.6, (1.55, 4.05), base=PARADO)
def _(M):
    a, b = M; AR = lugar('raiz', (.150, .560, .330), (-10, -78, 0)); tr = lambda i: mano((.028, .015, .06 + .16*(i % 2)), 'Arma', (-.3, -.8, .3), (-1, 0, 0), 'plana', codo=(-.8, -.4, .1)); TR = lugar('ManoI', (0, -.022, .030), (90, 0, 0))
    K = une_k([(0, dict(c='serio')), (.34, dict(arma=AR, mD=EMP, mI=mano((-.255, .420, .080), 'raiz', (0, -1, .1), (1, 0, 0), 'pinza'), cab=(16, 0, 0), mira=(0, -14)), 's', .34), (.36, dict(trapo=TR), 'p', .01)], *[[(.60 + .20*i, dict(mI=tr(i), cab=(16, 0, 3*(-1)**i), tam=0), 's', .18)] for i in range(5)], [(a, dict(c='concentra', boca=12, cab=(24, -10, 0), arma=lugar('raiz', (.130, .690, .340), (-10, -78, 0))), 's', .2), (a + .32, dict(boca=0, arma=AR, cab=(16, 0, 0)))], *[[(2.05 + .15*i, dict(mI=tr(i), cab=(18, 0, 3*(-1)**i), c='esfuerzo'), 's', .14)] for i in range(8)],
              [(3.42, dict(arma=lugar('raiz', (.100, .720, .330), (-24, -78, 0)), mI=mano((-.02, -.02, .235*L.A_), 'Arma', (.30, .10, 1), (1, .10, -.2), 'agarra', codo=(-.8, -.8, -.2)), trapo=lugar('Pecho', (-.20, .84, .02), (0, 0, 10)), c='ilusion', cab=(6, 0, 10)), 's', .32), (b - .1, dict(c='sereno', cab=(18, 0, 0), pec=(6, 0, 0), arma=lugar('raiz', (.110, .800, .350), (-10, -80, 0))), 's', .28), (b + .02, dict(cab=(24, 0, 0)), 'd', .1), (b + .35, dict(cab=(0, 0, 14), pec=(0, 0, 0), c='amor', comis=(1, 1), arma=lugar('Pecho', (.075, .580, .275), (10, -78, 6))), 'r', .28), (4.9, dict(cab=(0, 0, 6))), (5.3, dict(cab=(0, 0, 14)))],
              meche((1.0, dict(mcab=(20, 0, 0))), (3.4, dict(mcab=(0, 0, 0))), (b + .3, dict(mfeliz=1, mbD=(110, 70), mbI=(110, 70)))))
    return dict(K=K, fx=lambda t, C: une(corazones_(t, b + .10, (0, 1.42, .30), 1.4), golpe(0, t, 3.45, (.12, .82, .42), .7, gy=0), rubor(t, b, 5.6)))

@clip('Malabares', 5.4, (2.86, 3.02, 3.95), base=PARADO)
def _(M):
    mal, cae_, _f = M; T3 = .50; G3 = ('gn', 'gc', 'gh'); H = {1: V(.185, .585, .315), -1: V(-.185, .585, .315)}
    def lug(i, t):
        """Cascada de tres: cada granada cruza por arriba y espera un momento en la otra mano."""
        u = (t - .5)/T3 + i*(2/3.0); n = math.floor(u); f = u - n; s = 1 if (n % 2 == 0) else -1; A, B = H[s], H[-s]
        if f < .28: v = f/.28; return A + V(.055*s*math.sin(v*math.pi)*1.0, -.035*math.sin(v*math.pi), 0)
        v = (f - .28)/.72; return A*(1 - v) + B*v + Y*(3.3*v*(1 - v)) + Z*.02
    def ex(t, q):
        o = {}
        if .5 <= t < 4.2:
            for i, k in enumerate(G3):
                tt = min(t, mal) if i != 2 else t; p = lug(i, tt)
                if i == 2 and t >= mal:
                    p0 = lug(2, mal); v = (t - mal)/(cae_ - mal + .22); p = p0*(1 - min(1, v)) + V(.16, .02, .62)*min(1, v) + Y*.55*4*min(1, v)*(1 - min(1, v))*.35
                    if v >= 1: o[k] = [(1.0, NADA)]; continue
                if i != 2 and t >= mal:
                    l = 'D' if i == 0 else 'I'; o[k] = [(1.0, lugar('Mano' + l, (0, .002, .016), (0, 0, 0), 1.45))]; continue
                o[k] = [(1.0, lugar('raiz', tuple(p), (t*400 + 90*i, 0, 60), 1.45))]
        if .5 <= t < mal:
            for l, s in LADO: o['m' + l] = [(1.0, mano(tuple(H[s] + V(.03*s*math.sin(TAU*t/T3/2), -.035 + .030*math.cos(TAU*t/T3 + (0 if s > 0 else 0)), 0)), 'raiz', (-.2*s, .1, 1), (0, 1, 0), 'agarra', codo=(s, -.8, -.2)))]
            o['mira'] = (12*math.sin(TAU*t/T3/2), 24); o['cola'] = (0, .8*math.sin(TAU*t/T3/2), 0); o['+cad'] = (0, .010*math.cos(TAU*t/T3), 0)
        return o
    PM = lambda l: ld(l, mano((.185, .585, .315), 'raiz', (-.2, .1, 1), (0, 1, 0), 'agarra', codo=(1, -.8, -.2)))
    K = une_k([(0, dict(c='astuto', comis=(.7, .7))), (.45, dict(mD=PM('D'), mI=PM('I'), cab=(-12, 0, 0), carga=(0, 0, 1, 1, 0)), 's', .3), (.6, dict(c='feliz', feliz=0, boca=6)), (1.7, dict(c='sereno', comis=(1, 1))), (2.5, dict(c='sereno')), (mal, dict(c='sorpresa', boca=0, comis=(-.4, -.4), mD=PM('D'), mI=PM('I'), mira=(4, 12)), 'p', .02), (cae_ + .10, dict(mira=(4, -14), cab=(16, 6, 0), c='susto'), 's', .16), (cae_ + .16, dict(c='equis', equis=0, cab=(10, 0, 0), parp=1, pec=(16, 0, 0), cad=(0, -.05, 0), ore=((50, 0), (50, 0))), 'd', .08), (3.70, dict(parp=1)), (3.78, dict(parp=(0, 1), c='alerta', mira=(4, -16))), (_f, dict(parp=0, c='asco', cab=(6, 8, -10), pec=(0, 0, 0), cad=(0, -.012, 0), ore=((0, 0), (0, 0)), lengua=.5, boca=8), 's', .2)],
              [(4.22, dict(gn=NADA, gc=NADA, mD=lado('D'), mI=mano(tuple(V(*NARIZ)*V(0, 1, 1) + V(-.02, 0, .01)), 'Cabeza', (.8, .5, -.1), (.2, -.2, -1), 'pinza', codo=(-1, -.5, .2)), carga=(1, 1, 1, 1, 1)), 's', .26), (4.5, dict(c='verguenza', lengua=0, boca=0, mira=(-10, 0), comis=(.6, .6), cab=(0, -10, 6))), (5.3, dict(cab=(0, -10, 2)))], meche(*[(.8 + .42*i, dict(mcab=(-26, 26*(-1)**i, 0))) for i in range(5)], *ESCONDE(mal + .1), *BIEN(4.0), (4.3, dict(mcab=(0, 0, 18))), (4.6, dict(mcab=(0, 0, -18))), (4.9, dict(mcab=(0, 0, 18)))))
    return dict(K=K, extra=ex, fx=lambda t, C: une(golpe(0, t, cae_ + .22, (.16, .05, .62), .7, gy=0), {} if t < cae_ + .22 else {k: dict(v, s=tuple(np.array(v['s'])*1.0)) for k, v in charco(t, cae_ + .22, 5.39, .16, .62, .26).items()}, palabra_('FxFlop', t, cae_ + .24, (.42, .38, .70), .8, .6, gy=0), sudor(t, 3.1, 3.9), rubor(t, 4.5, 5.4)))

@clip('El_calcetin_formado', 5.6, (1.30, 2.75, 3.60), base=PARADO)
def _(M):
    a, b, d = M; EST = mano((.330, .600, .330), 'raiz', (.5, -.3, .8), (-.2, -1, .2), 'pinza', codo=(1, -.4, -.2)); NA = mano(tuple(V(*NARIZ) + V(-.022, 0, .01)), 'Cabeza', (.8, .5, -.1), (.2, -.2, -1), 'pinza', codo=(-1, -.5, .2)); C0 = lambda y=.105, gz=0, gx=0: lugar('piso', (.27, y, .50), (gx, -20, gz), 1.35)
    K = une_k([(0, dict(c='asco', mD=EST, calce=lugar('ManoD', (0, -.075, .03)), mI=NA, cab=(-4, -14, 8))), (.9, dict(mD=mano((.330, .520, .420), 'raiz', (.5, -.5, .8), (-.2, -1, .2), 'pinza', codo=(1, -.4, -.2)), cadg=(10, 0, 0)), 's', .4), (1.0, dict(mD=mano((.330, .520, .420), 'raiz', (.5, -.5, .8), (-.2, -1, .2), 'abierta', codo=(1, -.4, -.2))), 'd', .08), (1.0, dict(calce=lugar('ManoD', (0, -.075, .03)))), (a, dict(calce=C0()), 'a', .26), (a + .02, dict(mD=lado('D'), cadg=(0, 0, 0)), 's', .3), (a + .10, dict(calce=C0(.105, 14)), 's', .1), (a + .25, dict(calce=C0(.105, -9)), 's', .14), (a + .42, dict(calce=C0(.105, 4)), 's', .16), (a + .6, dict(calce=C0()), 's', .16)],
              [(a + .35, dict(c='sorpresa', mira=(12, -16), cab=(14, 12, 0)), 'r', .12), (2.15, dict(raiz=(.04, 0, .05), cadg=(18, 10, 0), c='alerta', cab=(12, 14, 0)), 's', .4), (2.5, dict(mI=lado('I')), 's', .24), (b, dict(raiz=(0, 0, 0), cadg=(0, 0, 0), pD=pie(.075, 0, 14), pI=pie(-.075, 0, -14), mD=venia(), pec=(-6, 0, 0), cad=(0, 0, 0), c='serio', cab=(4, 14, 0), mira=(8, -8)), 'r', .22)], [(d, dict(calce=C0(.100, 0, 34)), 's', .22), (d + .4, dict(calce=C0(.100, 0, 34))), (d + .62, dict(calce=C0()), 's', .2), (d + .30, dict(c='sorpresa', mira=(8, -10)), 'r', .1), (d + .8, dict(c='ilusion', comis=(.8, .8))), (d + 1.05, dict(mD=lado('D'), c='feliz', cab=(4, 14, 10), comis=(1, 1), boca=6), 's', .26), (5.5, dict(cab=(4, 14, 4)))],
              meche((.5, dict(mant=-1, mbD=(140, 60), mbI=(140, 60))), (b, dict(mant=1, mbD=(130, 40), mbI=(0, 0)), 'r', .16), (d + 1.0, dict(mbD=(0, 0), mfeliz=1, mant=0)), *SALTITO(d + 1.1, 3)))
    return dict(K=K, fx=lambda t, C: une(moscas(t, .0, 1.2, 'ManoD', (0, .02, .04), .13), moscas(t, 1.3, 5.6, 'mundo', (.27, .34, .50), .16) if t > 1.25 else {}, golpe(0, t, b + .02, (.0, .04, .08), .5, gy=0)))

@clip('Estornudo', 5.0, (1.72, 2.90), base=DESC)
def _(M):
    a, b = M
    K = une_k([(0, dict(c='normal')), (.35, dict(nariz=1, c='alerta', cab=(-6, 0, 0), mira=(0, 8))), (.70, dict(nariz=1, c='dolor', cab=(-18, 0, 0), pec=(-8, 0, 0), boca=12), 's', .3), (.90, dict(nariz=0, c='normal', cab=(-8, 0, 0), pec=(-3, 0, 0), boca=2), 's', .16), (1.25, dict(nariz=1, c='dolor', cab=(-30, 0, 0), pec=(-16, 0, 0), boca=22, cad=(0, .02, -.02), ore=((-10, 0), (-10, 0))), 's', .34), (a - .10, dict(cab=(-34, 0, 0), pec=(-18, 0, 0), cola=(0, 0, 0)))], [(a, dict(nariz=0, c='equis', equis=0, parp=1, cab=(34, 0, 0), pec=(26, 0, 0), cadg=(16, 0, 0), cad=(0, -.10, -.05), boca=30, cola=(1, 0, 0), pelu=1), 'a', .08), (a + .03, dict(raiz=(0, .05, .0)), 'd', .04), (a + .14, dict(raiz=(0, 0, .04)), 'a', .1), (a + .10, dict(boca=6)), (a + .55, dict(parp=1, boca=0)), (a + .62, dict(parp=0, c='alerta', mira=(0, 0), cab=(6, 0, 0), pec=(4, 0, 0), cadg=(0, 0, 0), cad=(0, -.012, 0), pelu=0, ore=((0, 0), (0, 0))), 's', .24), (a + .80, dict(mira=(18, 0))), (a + .98, dict(mira=(-18, 0)))],
              [(b, dict(c='orgullo', cab=(0, 16, 0), mira=(16, 0), mI=mano((-.160, 1.070, .180), 'Cabeza', (.15, .9, -.25), (.3, 0, -1), 'apunta', codo=(-1, -.2, .2)), arma=LISTA), 's', .3), (b + .3, dict(comis=(.5, .5), cola=(0, 0, 0))), *[(b + .3 + .16*i, dict(mI=mano((-.160, 1.070 + .02*(i % 2), .180), 'Cabeza', (.15, .9, -.25), (.3, 0, -1), 'apunta', codo=(-1, -.2, .2)))) for i in range(5)], (4.6, dict(c='verguenza', mira=(-14, 6), cab=(4, 10, 6), mI=FORE), 's', .34)], meche((.7, dict(mcab=(20, 0, 0))), (a, dict(me=(0, 0, 0, 0))), (a + .06, dict(me=(.10, 0, 0, 0), mant=-1, mbD=(150, 0), mbI=(150, 0)), 'd', .05), (a + .22, dict(me=(0, 0, 0, 0)), 'a', .14), (a + .6, dict(mbD=(140, 80), mbI=(140, 80), mcab=(10, 0, 0))), (b + .1, dict(mbD=(60, 0), mbI=(60, 0), mant=1, mcab=(-20, 0, 0)), 'r', .12), *[(b + .35 + .15*i, dict(mcab=(0, 34*(-1)**i, 0), me=(.02*(i % 2), 0, 0, 0))) for i in range(8)], (4.7, dict(mcab=(0, 0, 0), me=(0, 0, 0, 0)))))
    return dict(K=K, fx=lambda t, C: une(rubor(t, 4.3, 5.0), palabra_('FxPuaj', t, a + .40, (.40, 1.52, .20), .9, .7, gy=0), {} if t < a else petalo(3, t, a + .02, (-.27, 1.25, .30), 1.3, (.25, 0, .45))))

@clip('Recargar', 3.2, (.55, 1.0, 1.40, 1.80, 2.40))
def _(M):
    ab, g1, g2, g3, ci = M; AR = lugar('raiz', (.060, .580, .260), (34, -46, 26)); HU = mano((.020, .010, .150), 'Arma', (-.5, -.7, -.3), (-.3, -.6, .5), 'pinza', codo=(1, -.3, 0)); gr = lambda i: mano((Zg[i][0], Zg[i][1], Zg[i][2] + .035), 'Pecho', (-.6, .2, .1), (0, .1, -1), 'pinza', codo=(1, -.4, 0))
    from zorrillo_ataques import Zo_granada; Zg = [Zo_granada(i) for i in range(5)]
    K = une_k([(0, dict(c='serio')), (.40, dict(arma=AR, mI=mano((-.03, -.045, .10), 'Arma', (.4, 0, 1), (.7, .7, 0), 'agarra', codo=(-.8, -.7, 0)), tw=10, cab=(18, 0, 0), mira=(0, -14), c='concentra'), 's', .3), (ab - .02, dict(tam=0)), (ab + .3, dict(tam=300), 'd', .3)], *[[(g - .26, dict(mD=gr(i)), 's', .18), (g - .25, dict(gn=PALMA), 'p', .01), (g, dict(mD=HU), 's', .22), (g + .01, dict(gn=NADA), 'p', .01), (g + .02, dict(arma=lugar('raiz', (.060, .572, .256), (34, -46, 26))), 'd', .04), (g + .12, dict(arma=AR, tam=300 + 60*(j + 1)), 's', .1), (g - .24, dict(carga=tuple(0 if k in (4, 3, 2)[:j + 1] else 1 for k in range(5))), 'p', .01)] for j, (g, i) in enumerate(((g1, 4), (g2, 3), (g3, 2)))],
              [(ci - .30, dict(mD=EMP, tam=480), 's', .24), (ci - .12, dict(arma=lugar('raiz', (.060, .560, .240), (24, -60, 40))), 's', .16), (ci, dict(arma=lugar('raiz', (.080, .560, .260), (4, -20, 0)), tam=480), 'a', .10), (ci + .02, dict(cab=(4, 0, 0), mira=(0, 0), c='enojo'))], VUELVE(ci + .40, .32), [(ci + .3, dict(c='astuto', comis=(.7, .2))), (2.9, dict(carga=(1, 1, 0, 0, 0))), (3.1, dict(c='serio', comis=(0, 0), carga=(1, 1, 1, 1, 1)), 's', .2)], meche((.6, dict(mcab=(20, 0, 0))), *[(g, dict(mbD=(120, 40), me=(.012, 0, 0, 0)), 'd', .08) for g in (g1, g2, g3)], *[(g + .16, dict(mbD=(20, 0), me=(0, 0, 0, 0))) for g in (g1, g2, g3)], (ci + .1, dict(mcab=(0, 0, 0), mfeliz=1)), (3.1, dict(mfeliz=0, mbD=(0, 0)))))
    return dict(K=K, fx=lambda t, C: une(*[golpe(i, t, g, C[0].espacio('Arma')[1]((0, .01, .15)), .4, gy=0) for i, g in enumerate((g1, g2, g3))], golpe(3, t, ci, (.05, .60, .40), .8, gy=0), palabra_('FxClic', t, ci, (.42, .95, .35), .9, .45, gy=0)))

@clip('Cuerpo_a_tierra', 4.6, (.42, .98, 3.0), base=DESC)
def _(M):
    a, s0, r = M; TA = dict(mD=mano((.120, 1.165, -.020), 'Cabeza', (-.6, .3, -.5), (-.2, -1, 0), 'plana', codo=(1, .3, .1)), mI=mano((-.120, 1.165, -.020), 'Cabeza', (.6, .3, -.5), (.2, -1, 0), 'plana', codo=(-1, .3, .1)), pD=pata((.17, .10, -.02), (.4, -1, -.2), (0, -.2, -1), rod=(.4, 0, 1)), pI=pata((-.17, .10, -.02), (-.4, -1, -.2), (0, -.2, -1), rod=(-.4, 0, 1)))
    K = une_k([(0, dict(c='normal')), (.20, dict(ore=((-8, 24), (-8, 24)))), (a, dict(c='susto', cab=(-26, 0, 0), mira=(0, 20), raiz=(0, .02, 0), arma=CUELGA, mD=lado('D', .36, .66, .24, 'abierta'), mI=lado('I', .36, .66, .24, 'abierta')), 'r', .14), (a + .20, dict(cad=(0, -.10, 0), raiz=(0, 0, 0), cadg=(16, 0, 0)), 's', .16), (a + .19, dict(cae=0, gir=(0, 0, 0))), (a + .30, dict(raiz=(0, .16, .22), gir=(36, 0, 0), cadg=(0, 0, 0), cad=(0, 0, 0), pD=pata((.12, .10, -.20), (0, -.7, -.7), (0, .4, -1)), pI=pata((-.12, .06, -.24), (0, -.7, -.7), (0, .4, -1))), 'd', .12), (s0 - .06, dict(cae=1)), (s0, dict(raiz=(0, -.30, .42), gir=(84, 0, 0), bota=0, c='miedo', parp=1, cab=(-16, 0, 0), boca=0, **TA), 'a', .24), (s0 + .08, dict(bota=.04), 'd', .07), (s0 + .17, dict(bota=0), 'a', .08), (s0 + .1, dict(cola=(.55, 0, 0), ore=((50, 0), (50, 0))), 's', .3), (s0 + .7, dict(cola=(1.05, 0, 0)), 's', .5)],
              [(2.10, dict(parp=1)), (2.22, dict(parp=(0, 1), c='miedo', cab=(-40, 0, 0), mira=(14, 6)), 's', .2), (2.55, dict(mira=(-14, 6), parp=(1, 0))), (2.75, dict(parp=0, c='alerta', mira=(0, 0)))], [(r, dict(cae=1)), (r + .30, dict(cae=0, raiz=(0, -.20, .20), gir=(0, 0, 0), cadg=(34, 0, 0), pec=(10, 0, 0), cab=(-10, 0, 0), pD=pie(.14, .16, 10), pI=pie(-.14, -.10, -20, 34), mD=mano((.20, .10, .46), 'mundo', (0, -.2, 1), (0, -1, 0), 'abierta'), mI=mano((-.18, .30, .36), 'raiz', (0, -.3, 1), (0, -1, 0), 'suave'), cola=(0, 0, 0)), 's', .3), (r + .72, dict(raiz=(0, 0, 0), cadg=(0, 0, 0), pec=(0, 0, 0), cab=(0, 0, 0), pD=pie(.122, .012, 14), pI=pie(-.122, .012, -14), mD=lado('D'), mI=lado('I'), c='verguenza', mira=(-12, 0), ore=((0, 0), (0, 0))), 's', .34), *[(r + .95 + .14*i, dict(mD=mano((.120, .520 - .06*(i % 2), .240), 'raiz', (-.3, -.8, .3), (-.3, 0, -1), 'plana'), mI=mano((-.120, .460 + .06*(i % 2), .240), 'raiz', (.3, -.8, .3), (.3, 0, -1), 'plana'))) for i in range(4)], (4.5, dict(arma=LISTA, mD=EMP, mI=FORE, c='serio', mira=(0, 0)), 's', .26)], meche(*ESCONDE(.6), *BIEN(3.6)))
    return dict(K=K, fx=lambda t, C: une(palabra_('FxAlerta2', t, a, (0, 1.72, .05), 1.1, .5, gy=0), onda(0, t, s0, 0, .55, .9), palabra_('FxPaf', t, s0 + .02, (.42, .55, .60), .9, .5, gy=0), rubor(t, r + .6, 4.5)))

# ============================================================================== pelea
@clip('Golpe', .62)
def _(M): return dict(K=[(0, dict(c='serio')), (.05, dict(c='dolor', cab=(-18, 18, 0), pec=(-6, 0, 0), raiz=(0, 0, -.05), tw=30, ore=((44, 0), (44, 0)), flor=.6, me=(.03, 0, 0, 0), mbD=(140, 0), mbI=(140, 0)), 'd', .05), (.24, dict(c='enojo', me=(0, 0, 0, 0))), (.56, dict(c='serio', cab=(-1, -3, 0), pec=(6, 0, 0), raiz=(0, 0, 0), tw=46, ore=((0, 0), (0, 0)), flor=1, mbD=(0, 0), mbI=(0, 0)), 's', .34)], fx=lambda t, C: golpe(0, t, .03, (-.12, .98, .36), .9, gy=0))
@clip('Bloqueo', 1.0, (.16,))
def _(M):
    b = M[0]; CR = lugar('raiz', (.225, .735, .345), (0, -90, -8))
    return dict(K=[(0, dict(c='concentra')), (.13, dict(arma=CR, tw=0, cad=(0, -.10, -.02), cadg=(12, 0, 0), pec=(14, 0, 0), cab=(18, 0, 0), c='esfuerzo', parp=1, mI=mano((.02, -.03, .30*L.A_), 'Arma', (0, 1, .3), (.6, 0, -.8), 'agarra', codo=(-.9, -.6, .1)), ore=((40, 0), (40, 0))), 'd', .12), (b + .05, dict(raiz=(0, 0, -.06)), 'd', .06), (.52, dict(parp=0, c='enojo')), (.94, dict(zor(cad=(0, -.028, 0), cadg=(4, 0, 0), pec=(6, 0, 0), tw=46, cab=(-1, -3, 0), arma=APUNTA, mD=EMP, mI=FORE), c='serio', ore=((0, 0), (0, 0))), 's', .28)] + meche(*ESCONDE(.12), *BIEN(.8)), fx=lambda t, C: une(golpe(0, t, b, (-.02, .82, .42), 1.0, gy=0), palabra_('FxToc', t, b + .01, (.44, 1.10, .40), .8, .4, gy=0)))
@clip('Golpe_fuerte', 2.6, (.04, .58))
def _(M):
    h, s0 = M
    K = une_k([(0, dict(c='serio')), (.06, dict(c='dolor', cab=(-32, 18, 0), pec=(-16, 0, 0), cin=(-8, 0, 0), boca=18, ore=((50, 0), (50, 0)), flor=.4), 'd', .06), (.32, dict(raiz=(0, .20, -.28), gir=(-30, 0, 0), arma=CUELGA, pD=pata((.13, .24, .26), (.1, .5, 1)), pI=pata((-.12, .18, .28), (-.1, .4, 1)), mD=mano((.36, .88, .26), 'raiz', (.3, .4, 1), (0, -1, 0), 'abierta'), mI=mano((-.36, .84, .26), 'raiz', (-.3, .4, 1), (0, -1, 0), 'abierta'), tw=0), 'd', .26), (.54, dict(cae=0), 'l'), (s0, dict(raiz=(0, -.34, -.55), gir=(-40, 0, 0), cae=1, bota=0, boca=0, c='equis', equis=0, parp=1, arma=lugar('piso', (.42, .075, -.40), (0, 30, 84))), 'a', .24), (s0 + .08, dict(bota=.07), 'd', .08), (s0 + .19, dict(bota=0), 'a', .1), (s0 + .30, dict(gir=(-6, 0, 0), cin=(0, 0, 0), pec=(10, 0, 0), cab=(6, 0, 12), c='mareo', parp=0, pD=pata((.19, .10, .24), (.2, .4, 1), (0, -1, .4)), pI=pata((-.19, .10, .24), (-.2, .4, 1), (0, -1, .4)), mD=mano((.26, .33, -.10), 'raiz', (.3, -.2, -1), (0, -1, 0), 'plana'), mI=mano((-.26, .33, -.10), 'raiz', (-.3, -.2, -1), (0, -1, 0), 'plana')), 's', .24), (1.12, dict(cab=(6, 0, -14))), (1.36, dict(cab=(0, 0, 0), c='enojo')), (1.42, dict(cae=1)), (1.66, dict(cae=0, raiz=(0, -.18, -.40), gir=(0, 0, 0), cadg=(28, 0, 0), pD=pie(.14, -.22, 10), pI=pie(-.14, -.50, -20, 36), mD=mano((.20, .12, .02), 'mundo', (0, -.2, 1), (0, -1, 0), 'abierta')), 's', .26)], [(2.16, zor(0, -.34, cad=(0, -.028, 0), cadg=(4, 0, 0), pec=(6, 0, 0), tw=46, cab=(-1, -3, 0), arma=APUNTA, mD=EMP, mI=FORE, ore=((0, 0), (0, 0)), flor=1), 's', .4), (2.54, zor(0, 0), 's', .32), (2.5, dict(c='serio'))], meche((.08, dict(mechita=None)), (.10, dict(me=(.05, 0, 0, 0), mbD=(150, 0), mbI=(150, 0), mant=-1), 'd', .06), (.7, dict(me=(0, 0, 0, 0))), (1.3, dict(mbD=(0, 0), mbI=(0, 0), mant=0))))
    return dict(K=K, fx=lambda t, C: une(golpe(0, t, h, (0, .92, .38), 1.5, gy=0), onda(0, t, s0, 0, -.50, .9), aturdido(t, s0 + .3, 1.36, 'Cabeza', (0, 1.42, 0), .22)))
@clip('Aturdido_loop', 1.8, base=PARADO)
def _(M):
    def ex(t, q): a = TAU*t/1.8; return {'+cadg': (6*math.sin(a), 0, 7*math.cos(a)), '+pec': (4*math.sin(a + .6), 0, 5*math.cos(a + .6)), '+cab': (9*math.sin(a + 1.2), 0, 13*math.cos(a + 1.2)), '+cad': (.030*math.cos(a), 0, .020*math.sin(a)), 'mcab': (0, 0, 24*math.sin(a)), 'me': (0, 0, 0, 14*math.cos(a)), 'mD': [(1.0, lado('D', .32, .46 + .02*math.sin(a), .10 + .05*math.sin(a), 'floja'))], 'mI': [(1.0, lado('I', .32, .46 + .02*math.cos(a), .10 + .05*math.cos(a), 'floja'))], 'cola': (-.25, .8*math.sin(a), 0)}
    def gira(t, C):
        o = {}
        for i in range(5): a = TAU*(t/1.8 + i/5); o[f'FxGiro{i}'] = dict(p=V(math.sin(a)*.24, 1.45 + .022*math.sin(TAU*t/.9 + i*2), math.cos(a)*.24), en='Cabeza', gira=False, g=(0, 0, t*200 + 40*i), s=1.1)
        return o
    return dict(K=[(0, dict(c='mareo', cad=(0, -.06, 0), cadg=(8, 0, 0), boca=12, lengua=1, flor=.4, ore=((30, 24), (30, 24)), pD=pie(.15, .05, 14), pI=pie(-.15, -.03, -14), mant=-1))], extra=ex, fx=gira, vive=0)
@clip('Duerme_loop', 4.4, base=PARADO)
def _(M):
    AB = lambda l, k=0: ld(l, mano((.115, .640 + .012*k, .400), 'raiz', (-.8, .2, .3), (-.1, -.6, -.8), 'suave', codo=(1, -.7, 0)))
    def ex(t, q): a = TAU*t/4.4; r = math.sin(a); return {'+aire': 1.5*r, '+pec': (-2.6*r, 0, 0), '+cab': (3.0*math.sin(a - .4), 0, 0), 'cach': (.90 + .14*max(0, -math.cos(a)),)*2, 'boca': 3 + 4*max(0, r), 'mD': [(1.0, AB('D', r))], 'mI': [(1.0, AB('I', r))], 'nariz': pulso(t, 2.4, 2.5, 2.8, 2.9), 'ore': ((40 + 24*pulso(t, 1.2, 1.26, 1.32, 1.4), 0), (40, 0)), 'me': (0, 0, 0, 82), '+raiz': (0, .003*r, 0)}
    return dict(K=[(0, dict(SENTADO, c='sereno', comis=(.7, .7), cab=(16, 0, 14), pec=(14, 0, 0), cola=(0, 0, 0), abraza=1, sacos=piso_(0, -.52, 0, 0, s=.94), arma=piso_(.52, -.10, 0, .34, (-62, -30, 0)), mfeliz=1))], extra=ex, fx=lambda t, C: zetas(t, 4.4, (.24, 1.05, .10)), vive=0)
@clip('Victoria', 6.6, (.95, 3.10, 4.30), base=PARADO)
def _(M):
    a, ab, me_ = M; UP = lugar('raiz', (.130, .760, .120), (-84, 0, 0)); BR = lambda l, k=0: ld(l, mano((.440, .800 + .03*k, .220), 'raiz', (.8, .2, .5), (-.2, 0, 1), 'abierta', codo=(.8, -.7, -.3)))
    K = une_k([(0, dict(c='astuto', comis=(.7, .7), arma=LISTA, mD=EMP, mI=FORE)), (.50, dict(cad=(0, -.10, 0), cadg=(12, 0, 0), pec=(10, 0, 0), c='ilusion', arma=LISTA), 's', .3), (a - .06, dict(cad=(0, .02, 0), cadg=(-4, 0, 0), pec=(-8, 0, 0), raiz=(0, .10, 0), arma=UP, cab=(-20, 0, 0), c='feliz', boca=18, comis=(1, 1)), 'r', .22), (a + .05, dict(arma=lugar('raiz', (.130, .690, .110), (-84, 0, 0))), 'd', .05), (a + .20, dict(raiz=(0, 0, 0), arma=UP), 'a', .16)], *[[(1.30 + .36*i, dict(raiz=(.04*(-1)**i, .09, 0), cadg=(0, 0, 7*(-1)**i), cab=(-14, 0, -10*(-1)**i), cola=(.3, .45*(-1)**i, 0)), 'd', .15), (1.48 + .36*i, dict(raiz=(.04*(-1)**i, 0, 0), arma=UP), 'a', .15)] for i in range(4)],
              [(2.86, dict(raiz=(0, 0, 0), cadg=(0, 0, 0), arma=CUELGA, mD=lado('D'), mI=lado('I'), cab=(0, 0, 0), boca=6), 's', .26), (ab, dict(mD=BR('D'), mI=BR('I'), c='ilusion', comis=(1, 1), cola=(.2, 0, 0), cab=(-4, 0, 0)), 'r', .26), (3.55, dict(mira=(16, 0), cab=(-2, 18, 0))), (3.85, dict(mira=(-16, 0), cab=(-2, -18, 0))), (4.10, dict(c='triste', mira=(0, -6), cab=(8, 0, 0), comis=(-.4, -.4), boca=0, mD=BR('D', -5), mI=BR('I', -5), flor=.5), 's', .3)],
              [(me_, dict(mechita=lugar('Cabeza', (.020, .985, .335), (0, 180, 0), 1.0, arco=.22)), 's', .34), (me_ + .05, dict(mbD=(120, 70), mbI=(120, 70), mfeliz=1, mcab=(0, 0, 12))), (me_ + .12, dict(c='sorpresa', cab=(-4, 0, 0)), 'r', .1), (me_ + .55, dict(c='llora', comis=(1, 1), boca=5, flor=1, mD=cara_('D', .130, .900, .330, (-.7, .5, .1)), mI=cara_('I', .130, .900, .330, (-.7, .5, .1)), cab=(2, 0, 10), cola=(.2, .6, 0)), 's', .34), *[(5.2 + .28*i, dict(cab=(2, 0, 10*(-1)**i), raiz=(.018*(-1)**i, 0, 0))) for i in range(5)]], meche(*SALTITO(1.2, 6)))
    R_ = [(math.sin(i*2.4)*.55, 2.15 + .06*(i % 3), .10 + math.cos(i*2.4)*.45) for i in range(9)]
    return dict(K=K, fx=lambda t, C: une(fogon(0, t, a, C, 1.1), golpe(1, t, a + .34, (.13, 2.15, .15), 1.1, gy=0), *[petalo(i, t, a + .34 + .05*i, R_[i], 1.9 + .1*(i % 4), (.12*math.sin(i), 0, .10)) for i in range(9)], palabra_('FxPum', t, a + .36, (.45, 2.05, .15), .9, .6, gy=0), corazones_(t, me_ + .5, (0, 1.50, .25), 1.5, 4, .25), lagrimas(t, me_ + .6, 6.4, 1.0)))
@clip('Saludo', 3.0, (.50,), base=DESC)
def _(M):
    a = M[0]
    K = [(0, dict(c='serio')), (.24, dict(arma=lugar('Cadera', (.262, .430, .030), (78, 12, 0)), mI=lado('I', .235, .42, .03, 'plana'), mD=lado('D'), pD=pie(.075, 0, 14, arco=.05), pI=pie(-.075, 0, -14, arco=.05), cad=(0, 0, 0), pec=(-6, 0, 0)), 's', .22), (a, dict(mD=venia(), cab=(-6, 0, 0)), 'r', .20), (1.55, dict(mD=venia())), (1.15, dict(c='orgullo', comis=(.5, .5))), (1.80, dict(mD=lado('D')), 's', .22), (2.0, dict(c='tierno', comis=(.9, .9), cab=(0, 0, 8), pec=(0, 0, 0))), (2.15, dict(mD=ld('D', mano((.330, .880, .240), 'raiz', (.1, 1, .1), (0, 0, 1), 'abierta', codo=(.9, -.8, -.1)))), 's', .24), *[(2.25 + .13*i, dict(mD=ld('D', mano((.330 + .03*(-1)**i, .885, .240), 'raiz', (.1 + .2*(-1)**i, 1, .1), (0, 0, 1), 'abierta', codo=(.9, -.8, -.1))))) for i in range(4)], (2.92, dict(DESC, c='serio', comis=(0, 0)), 's', .28)] + meche((a + .06, dict(mbD=(130, 40), mbI=(0, 0), mant=1), 'r', .14), (1.6, dict(mbD=(130, 40))), (1.8, dict(mbD=(0, 0), mant=0)), *SALTITO(2.0, 3))
    return dict(K=K, fx=lambda t, C: une(golpe(0, t, .25, (0, .04, .10), .5, gy=0), golpe(1, t, a + .02, (.20, 1.24, .22), .45, gy=0)))
CAIDO = dict(raiz=(0, -.30, .34), gir=(86, 0, 0), cad=(0, 0, 0), cadg=(0, 0, 0), pec=(0, 0, 0), cin=(0, 0, 0), tw=0, cab=(-10, -74, -8), flojo=0, cae=1, mD=mano((.36, .92, .05), 'raiz', (.3, 1, 0), (0, 0, 1), 'floja', codo=(1, -.2, 0)), mI=mano((-.36, .84, .05), 'raiz', (-.4, 1, 0), (0, 0, 1), 'floja', codo=(-1, -.2, 0)), pD=pata((.15, .10, -.02), (.4, -1, -.2), (0, -.2, -1), rod=(.3, 0, 1)), pI=pata((-.15, .10, -.02), (-.3, -1, -.2), (0, -.2, -1), rod=(-.3, 0, 1)))
@clip('Muerte', 7.0, (.05, 1.05, 3.55, 4.90), base=None)
def _(M):
    h, ro, c1, c2 = M; pecho = mano((-.03, .620, .260), 'Pecho', (.6, .5, 0), (0, 0, -1), 'plana', codo=(-1, -.4, .1)); FL = tuple(np.array(L.LOMO)*0 + V(-.265, 1.271, .217)); CAE = [(1.55, 0), (1.72, 1), (1.88, 2), (2.02, 3), (2.16, 4), (2.30, 5), (2.44, 6), (2.58, 7)]
    K = une_k([(0, dict(c='serio')), (h + .05, dict(c='susto', cab=(-26, 10, 0), pec=(-14, 0, 0), raiz=(0, 0, -.06), boca=16, ore=((50, 0), (50, 0))), 'd', .06), (.36, dict(mI=pecho, arma=CUELGA, mD=lado('D', .30, .46, .10, 'floja'), c='dolor', cab=(10, 0, 0), pec=(16, 0, 0), raiz=(.06, -.03, -.08), pI=pie(-.16, -.18, -40, arco=.04), tw=0, boca=4), 's', .24), (.68, dict(raiz=(-.05, -.03, -.04), cadg=(8, 0, 6), pD=pie(.14, .06, 20, arco=.04), c='triste'), 's', .26), (ro, dict(raiz=(0, -.205, 0), cadg=(4, 0, 0), pD=pata((.13, .285, -.17), (.12, -.22, -1), (0, 1, -.22), rod=(.2, -.6, 1)), pI=pata((-.13, .285, -.17), (-.12, -.22, -1), (0, 1, -.22), rod=(-.2, -.6, 1)), pec=(10, 0, 0), cab=(12, 0, 0), cola=(-.35, 0, 0)), 'a', .26)],
              [(1.50, dict(petalos=9)), *[(t_ + .02, dict(petalos=8 - i), 'p', .02) for i, (t_, k) in enumerate(CAE)], (1.6, dict(cab=(-12, -16, 0), mira=(-12, 20), c='alerta', mI=lado('I', .28, .42, .10, 'floja')), 's', .3), (2.2, dict(c='triste', flor=1)), (2.7, dict(cab=(-4, 0, 6), mira=(0, 0), c='emocion', comis=(.3, .3), flor=.7), 's', .4), (3.05, dict(c='sereno', agua=1, comis=(.4, .4)), 's', .3)],
              [(c1 - .36, dict(cae=0, gir=(0, 0, 0)), 'l'), (c1 - .02, dict(cae=1), 's', .10), (c1, dict(CAIDO, bota=0, cae=1), 'a', .34), (c1 + .08, dict(bota=.05), 'd', .08), (c1 + .18, dict(bota=0), 'a', .1), (c1 + .1, dict(c='equis', lengua=1, boca=10, agua=0, comis=(0, 0), flor=.2)), (c1 + .15, dict(cola=(-.25, 0, 0)), 's', .1), (c1 + .60, dict(cola=(-.42, 0, 0)), 's', .4), *[(c1 + .60 + .24*i, dict(cola=(-.42, .75*(-1)**i, 0))) for i in range(4)], (c2 - .1, dict(cola=(-.42, 0, 0))), (c2 + .06, dict(cola=(-1.0, .5, 0)), 'a', .24)],
              [(c1 - .40, dict(mechita=None)), (c1 - .06, dict(mechita=piso_(-.42, .55, 60, arco=.42)), 'l', .32), (c1 + .4, dict(mant=-1, mbD=(140, 60), mbI=(140, 60))), (5.2, dict(mant=-1, mcab=(16, 0, 0), mbD=(140, 60), mbI=(140, 60))), (5.4, dict(mbD=(130, 40), mbI=(0, 0), mant=1, mcab=(-6, 0, 0)), 'r', .16), (6.9, dict(mbD=(130, 40)))])
    return dict(K=K, fx=lambda t, C: une(golpe(0, t, h, (0, .92, .36), 1.5, gy=0), onda(0, t, ro, 0, -.05, .6), *[petalo(k, t, t_, C[0].pos['Flor'] if t < t_ + .05 else (-.27, 1.02, .22), 1.3, (.10*math.sin(k*2), 0, .16)) if t < 6.9 else {} for t_, k in CAE], lagrimas(t, 2.9, c1 - .1), onda(1, t, c1, 0, .55, .9), palabra_('FxPaf', t, c1 + .01, (.44, .60, .60), .8, .4, gy=0), onda(2, t, c2 + .06, 0, -.35, .6), nube_triste(t, 5.5, 7.02, (0, 1.02, .35))))
@clip('Derrotado_loop', 3.0)
def _(M):
    def ex(t, q): a = TAU*t/3.0; k = abs(math.sin(TAU*t/.75)); return {'+aire': 1.0*math.sin(a), 'cola': (-1.0, .5 + .12*math.sin(a), 0), 'mbD': (130 - 50*k, 60), 'mbI': (130 - 50*k, 60), 'mcab': (18, 0, 10*math.sin(a)), 'me': (.004*math.sin(a), 0, 0, 0)}
    return dict(K=[(0, dict(CAIDO, c='equis', lengua=1, boca=10, flor=.2, petalos=1, arma=CUELGA, bota=0, mechita=piso_(-.42, .55, 60), mant=-1))], extra=ex, fx=lambda t, C: nube_triste_(t, 3.0, (0, 1.02, .35)), vive=0)
def nube_triste_(t, T, p):
    o = dict(FxNube=dict(p=np.asarray(p, float) + Y*.012*math.sin(TAU*t/T), g=(0, -30, 3*math.sin(TAU*t/T)), s=1.25))
    for i in range(6): v = (t*2 + i*.37) % 1.0; o[f'FxGota{i}'] = dict(p=np.asarray(p, float) + V(.045*(i - 2.5), -.06 - .30*v, .03*math.sin(i*2)), s=1.1*min(1, (1 - v)/.1))
    return o

# ------------------------------------------------------------------------------ armar
def recluta():
    """El rival de práctica, pero con una pinza de ropa en la nariz: ya sabe con quién le toca."""
    import recluta as Q, zorrillo as Zo; m = Q.construir(); p = Q.cara_(0, -5, .020); c = p + V(0, .004, .010); m.pieza('Pinza', c, 'Cabeza')
    for s in (1, -1): m.loft([biselada(c + V(s*(.024 + .010*k), 0, z), X, Y, w, .0095, .4) for k, z, w in ((0, -.012, .0055), (0, .022, .0070), (.5, .050, .0062), (1.2, .078, .0050))], lambda u, k, q, n: Zo.M0 if n[1] > -.2 else Zo.M1, 'Tela', jit=.04)
    m.tubo([c + V(math.cos(g)*.030, math.sin(g)*.0125, .030) for g in np.linspace(0, TAU, 13)], [.0026]*13, Zo.S1, 'Metal', n=4); return Q.montar(m)
def clips(solo=None):
    out = []
    for n, (T, f, b) in CLIPS.items():
        if solo and n not in solo: continue
        d = f(MARCAS[n]); ex = d.get('extra'); p = actuar(L, d['K'], ex, d.get('fx'), d.get('base', b), pestañea=d.get('pest', ()), vive=d.get('vive', 1.0)); out.append(Clip(n, T, p))
    return out
def todos(solo=None): import zorrillo_ataques as A; return clips(solo) + A.clips(solo)
def animar(m, solo=None):
    mr = recluta(); hornear(m, mr, todos(solo)); return mr
def estados():
    """Los segundos en que pega cada cosa, para el video y el sonido."""
    from zorrillo_ataques import IMP; import zorrillo_ataques2; return dict(MARCAS, **IMP)
